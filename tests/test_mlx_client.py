"""Unit tests for the MLX-backed LLM client.

These cover prompt rendering and output parsing without requiring a
loaded local model. Real MLX/Metal probes are run manually because they
depend on host GPU visibility and cached model weights.
"""

from __future__ import annotations

import asyncio
import sys
import threading
from importlib import import_module
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from capabledeputy.llm.mlx_client import (
    DEFAULT_MLX_MODEL,
    MLXLLMClient,
    _build_prompt,
    _messages_to_chat,
    _strip_reasoning_blocks,
    _try_parse_tool_calls,
    finalize_mlx_text,
    parse_mlx_response,
)
from capabledeputy.llm.types import FinishReason, Message, Role, ToolDescription


def test_parse_plain_text_response() -> None:
    response = parse_mlx_response("hello world", model=DEFAULT_MLX_MODEL)
    assert response.content == "hello world"
    assert response.tool_calls == ()
    assert response.finish_reason == FinishReason.STOP
    assert response.model == DEFAULT_MLX_MODEL


def test_parse_tool_call_response() -> None:
    response = parse_mlx_response(
        '{"tool_calls":[{"id":"c1","name":"memory.read","args":{"key":"labs"}}]}',
        model=DEFAULT_MLX_MODEL,
    )
    assert len(response.tool_calls) == 1
    assert response.tool_calls[0].name == "memory.read"
    assert response.tool_calls[0].args == {"key": "labs"}
    assert response.finish_reason == FinishReason.TOOL_CALLS


def test_parse_streamed_bundled_search_tool_call_response() -> None:
    response = parse_mlx_response(
        (
            '{"tool_calls": [{"id": "1", "name": "bundled-search.search.web", '
            '"args": {"query": "todays top news", "count": 5}}]}'
        ),
        model=DEFAULT_MLX_MODEL,
    )

    assert len(response.tool_calls) == 1
    assert response.tool_calls[0].name == "bundled-search.search.web"
    assert response.tool_calls[0].args == {"query": "todays top news", "count": 5}
    assert response.finish_reason == FinishReason.TOOL_CALLS


def test_try_parse_returns_none_for_non_json() -> None:
    assert _try_parse_tool_calls("hello") is None


def test_strip_reasoning_blocks_removes_think_variants() -> None:
    assert _strip_reasoning_blocks("<think>secret</think>\nfinal") == "final"
    assert _strip_reasoning_blocks("<thinking>secret</thinking>\nfinal") == "final"
    assert _strip_reasoning_blocks('<think>secret\n{"ok": true}') == '{"ok": true}'
    assert _strip_reasoning_blocks("<thinking>secret only") == ""


def test_parse_tool_call_response_ignores_reasoning_block() -> None:
    response = parse_mlx_response(
        (
            '<think>reasoning</think>{"tool_calls":'
            '[{"id":"c1","name":"memory.read","args":{"key":"labs"}}]}'
        ),
        model=DEFAULT_MLX_MODEL,
    )
    assert len(response.tool_calls) == 1
    assert response.tool_calls[0].name == "memory.read"
    assert response.finish_reason == FinishReason.TOOL_CALLS


def test_parse_tool_call_response_accepts_fenced_json() -> None:
    response = parse_mlx_response(
        '```json\n{"tool_calls":[{"name":"memory.read","args":{"key":"labs"}}]}\n```',
        model=DEFAULT_MLX_MODEL,
    )
    assert len(response.tool_calls) == 1
    assert response.tool_calls[0].name == "memory.read"
    assert response.finish_reason == FinishReason.TOOL_CALLS


def test_parse_strips_leading_tool_json_before_prose() -> None:
    response = parse_mlx_response(
        '{"tool_calls":[{"id":"1"}]}The summary.',
        model=DEFAULT_MLX_MODEL,
    )
    assert response.content == "The summary."
    assert response.tool_calls == ()
    assert response.finish_reason == FinishReason.STOP


def test_parse_tool_call_response_extracts_json_after_preface() -> None:
    response = parse_mlx_response(
        'Final answer:\n{"tool_calls":[{"name":"memory.read","args":{"key":"labs"}}]}',
        model=DEFAULT_MLX_MODEL,
    )
    assert len(response.tool_calls) == 1
    assert response.tool_calls[0].args == {"key": "labs"}


def test_build_prompt_includes_tools_and_history() -> None:
    prompt = _build_prompt(
        [
            Message(role=Role.SYSTEM, content="be careful"),
            Message(role=Role.USER, content="read the note"),
        ],
        [ToolDescription(name="memory.read", description="Read from memory")],
    )
    assert "memory.read" in prompt
    assert "Read from memory" in prompt
    assert "be careful" in prompt
    assert "read the note" in prompt
    assert "tool_calls" in prompt


def test_messages_to_chat_injects_tool_instruction_into_system() -> None:
    chat = _messages_to_chat(
        [
            Message(role=Role.SYSTEM, content="be careful"),
            Message(role=Role.USER, content="read the note"),
        ],
        [ToolDescription(name="memory.read", description="Read from memory")],
    )
    assert chat[0]["role"] == "system"
    assert "be careful" in chat[0]["content"]
    assert "memory.read" in chat[0]["content"]
    assert "tool_calls" in chat[0]["content"]
    assert chat[1] == {"role": "user", "content": "read the note"}


def test_messages_to_chat_keeps_no_tools_prompt_clean() -> None:
    chat = _messages_to_chat(
        [
            Message(role=Role.SYSTEM, content="extract only json"),
            Message(role=Role.USER, content="schema here"),
        ],
        [],
    )
    assert chat == [
        {"role": "system", "content": "extract only json"},
        {"role": "user", "content": "schema here"},
    ]


def test_render_prompt_uses_chat_template_with_thinking_flag() -> None:
    client = MLXLLMClient(model=DEFAULT_MLX_MODEL)

    class _FakeTokenizer:
        chat_template = "stub"

        def __init__(self) -> None:
            self.calls: list[dict[str, object]] = []

        def apply_chat_template(self, messages, **kwargs):
            self.calls.append({"messages": messages, **kwargs})
            return "rendered"

    tokenizer = _FakeTokenizer()
    prompt = client._render_prompt(  # type: ignore[attr-defined]
        tokenizer,
        [Message(role=Role.SYSTEM, content="be careful"), Message(role=Role.USER, content="hi")],
        [ToolDescription(name="memory.read", description="read")],
    )
    assert prompt == "rendered"
    assert tokenizer.calls[0]["enable_thinking"] is False
    rendered_messages = tokenizer.calls[0]["messages"]
    assert isinstance(rendered_messages, list)
    assert "memory.read" in rendered_messages[0]["content"]


def test_render_prompt_can_enable_thinking() -> None:
    client = MLXLLMClient(model=DEFAULT_MLX_MODEL, enable_thinking=True)

    class _FakeTokenizer:
        chat_template = "stub"

        def __init__(self) -> None:
            self.calls: list[dict[str, object]] = []

        def apply_chat_template(self, messages, **kwargs):
            self.calls.append({"messages": messages, **kwargs})
            return "rendered"

    tokenizer = _FakeTokenizer()
    client._render_prompt(  # type: ignore[attr-defined]
        tokenizer,
        [Message(role=Role.USER, content="hi")],
        [],
    )
    assert tokenizer.calls[0]["enable_thinking"] is True


def _fake_mlx_lm(chunks: list[str]):
    class _StreamChunk:
        def __init__(self, text: str) -> None:
            self.text = text

    def fake_stream_generate(*_args, **_kwargs):
        for chunk in chunks:
            yield _StreamChunk(chunk)

    return type("mlx_lm", (), {"stream_generate": fake_stream_generate})()


def _install_streaming_stub(client: MLXLLMClient, *, chunks: list[str]):
    class _FakeTokenizer:
        chat_template = None

    client._load_model_sync = lambda: (object(), _FakeTokenizer())  # type: ignore[method-assign]
    return patch(
        "capabledeputy.llm.mlx_client.import_module",
        side_effect=lambda name: _fake_mlx_lm(chunks) if name == "mlx_lm" else import_module(name),
    )


async def test_client_respond_uses_streaming_helper() -> None:
    client = MLXLLMClient(model=DEFAULT_MLX_MODEL)
    with _install_streaming_stub(client, chunks=["scripted ", "answer"]):
        response = await client.respond(
            [Message(role=Role.USER, content="hi")],
            [],
        )
    assert response.content == "scripted answer"
    assert response.model == DEFAULT_MLX_MODEL


async def test_client_respond_streaming_yields_deltas() -> None:
    client = MLXLLMClient(model=DEFAULT_MLX_MODEL)
    with _install_streaming_stub(client, chunks=["hel", "lo"]):
        deltas = [
            chunk
            async for chunk in client.respond_streaming(
                [Message(role=Role.USER, content="hi")],
                [],
            )
        ]
    assert deltas == ["hel", "lo"]
    assert finalize_mlx_text("".join(deltas), [], model=DEFAULT_MLX_MODEL).content == "hello"


async def test_client_respond_extracts_tool_calls() -> None:
    client = MLXLLMClient(model=DEFAULT_MLX_MODEL)
    payload = '{"tool_calls":[{"id":"c1","name":"memory.read","args":{"k":"x"}}]}'
    with _install_streaming_stub(client, chunks=[payload]):
        response = await client.respond(
            [Message(role=Role.USER, content="please read")],
            [ToolDescription(name="memory.read", description="read")],
        )
    assert len(response.tool_calls) == 1
    assert response.tool_calls[0].name == "memory.read"
    assert response.finish_reason == FinishReason.TOOL_CALLS


async def test_client_respond_without_tools_does_not_parse_json_as_tool_calls() -> None:
    client = MLXLLMClient(model=DEFAULT_MLX_MODEL)
    payload = '{"medication_name":"lisinopril","dosage_mg":10,"frequency":"daily"}'
    with _install_streaming_stub(client, chunks=[payload]):
        response = await client.respond(
            [Message(role=Role.USER, content="extract")],
            [],
        )
    assert response.content == payload
    assert response.tool_calls == ()
    assert response.finish_reason == FinishReason.STOP


async def test_client_respond_without_tools_strips_reasoning_blocks() -> None:
    client = MLXLLMClient(model=DEFAULT_MLX_MODEL)
    with _install_streaming_stub(client, chunks=['<think>hidden</think>{"ok":true}']):
        response = await client.respond(
            [Message(role=Role.USER, content="extract")],
            [],
        )
    assert response.content == '{"ok":true}'


async def test_client_respond_without_tools_strips_json_fence() -> None:
    client = MLXLLMClient(model=DEFAULT_MLX_MODEL)
    with _install_streaming_stub(client, chunks=['```json\n{"ok":true}\n```']):
        response = await client.respond(
            [Message(role=Role.USER, content="extract")],
            [],
        )
    assert response.content == '{"ok":true}'


def test_client_rejects_empty_mlx_spec() -> None:
    with pytest.raises(ValueError, match="mlx/<repo-or-path>"):
        from capabledeputy.llm.factory import make_llm_client

        make_llm_client("mlx/")


def test_model_replacement_releases_previous_weights(monkeypatch) -> None:
    import weakref

    class Weights:
        pass

    loaded = []

    def load(name, **kwargs):
        # Previous weights must be gone before allocating the next model.
        assert not loaded or loaded[-1]() is None
        weights = Weights()
        loaded.append(weakref.ref(weights))
        return weights, object()

    clear_cache = Mock()
    monkeypatch.setattr(MLXLLMClient, "_loaded_models", {})
    monkeypatch.setattr(
        "capabledeputy.llm.mlx_client.import_module",
        lambda name: (
            SimpleNamespace(load=load)
            if name == "mlx_lm"
            else SimpleNamespace(clear_cache=clear_cache)
        ),
    )
    first = MLXLLMClient("first")
    first._load_model_sync()
    first._load_model_sync()
    assert len(loaded) == 1  # warm reuse
    MLXLLMClient("second")._load_model_sync()
    assert loaded[0]() is None
    assert len(loaded) == 2
    assert clear_cache.call_count == 2


async def test_closing_stream_stops_generation_at_next_token(monkeypatch) -> None:
    client = MLXLLMClient("test")
    release = threading.Event()
    finished = threading.Event()
    generated = []

    def stream(*args, **kwargs):
        try:
            yield SimpleNamespace(text="first")
            assert release.wait(5)
            for index in range(100):
                generated.append(index)
                yield SimpleNamespace(text="later")
        finally:
            finished.set()

    monkeypatch.setattr(client, "_load_model_sync", lambda: (object(), object()))
    monkeypatch.setattr(
        "capabledeputy.llm.mlx_client.import_module",
        lambda name: SimpleNamespace(stream_generate=stream),
    )
    response = client.respond_streaming([Message(role=Role.USER, content="hi")], [])
    try:
        assert await asyncio.wait_for(anext(response), 5) == "first"
        await response.aclose()
    finally:
        release.set()
    assert await asyncio.to_thread(finished.wait, 5)
    assert len(generated) <= 1


async def test_streaming_uses_bounded_prefill_without_changing_output(monkeypatch):
    from types import SimpleNamespace

    options = []
    client = MLXLLMClient(prefill_step_size=128)
    monkeypatch.setattr(
        client, "_load_model_sync", lambda: (object(), SimpleNamespace(chat_template=None))
    )

    def stream(*args, **kwargs):
        options.append(kwargs)
        yield SimpleNamespace(
            text="Complete response",
            prompt_tokens=6400,
            peak_memory=5.5,
            generation_tokens=2,
            unexpected="PRIVATE-CONTENT",
        )

    monkeypatch.setattr(
        "capabledeputy.llm.mlx_client.import_module",
        lambda _: SimpleNamespace(stream_generate=stream),
    )
    result = await client.respond([], [])
    assert result.content == "Complete response"
    assert options[0]["prefill_step_size"] == 128
    assert client.last_generation_metrics == {
        "prefill_step_size": 128,
        "prompt_tokens": 6400,
        "peak_memory": 5.5,
        "generation_tokens": 2,
    }
    with pytest.raises(ValueError):
        MLXLLMClient(prefill_step_size=0)


def test_source_content_hash_detects_bytes_not_only_mtime(tmp_path):
    import os

    from capabledeputy.daemon.handlers import source_content_hash

    module = tmp_path / "module.py"
    module.write_text("value = 1")
    before = module.stat()
    digest = source_content_hash(tmp_path)
    module.write_text("value = 2")
    os.utime(module, ns=(before.st_atime_ns, before.st_mtime_ns))
    assert source_content_hash(tmp_path) != digest


def test_resource_trace_exports_only_numeric_counters_to_private_file(tmp_path, monkeypatch):
    import json
    import time

    secret = "PRIVATE-CONTENT"
    path = tmp_path / "metrics.jsonl"
    monkeypatch.setenv("CAPDEP_MLX_RESOURCE_METRICS", str(path))
    monkeypatch.setattr(
        "capabledeputy.llm.mlx_client.import_module",
        lambda _: SimpleNamespace(
            get_active_memory=lambda: 1024,
            get_cache_memory=lambda: secret,
            get_peak_memory=lambda: True,
        ),
    )
    client = MLXLLMClient(model=secret)
    client._resource_trace(
        "prefill",
        time.monotonic(),
        prompt_tokens=12,
        output=secret,  # type: ignore[arg-type]
    )
    row = json.loads(path.read_text())
    assert set(row) == {"stage", "time", "elapsed_seconds", "prompt_tokens", "active_memory_bytes"}
    assert row["prompt_tokens"] == 12 and row["active_memory_bytes"] == 1024
    assert secret not in path.read_text()
    assert path.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("unsafe", ["symlink", "public"])
def test_resource_trace_refuses_unsafe_destination(tmp_path, monkeypatch, unsafe):
    import time

    target = tmp_path / "target"
    target.write_text("preserve")
    path = tmp_path / "metrics"
    if unsafe == "symlink":
        path.symlink_to(target)
    else:
        path.write_text("preserve")
        path.chmod(0o644)
    monkeypatch.setenv("CAPDEP_MLX_RESOURCE_METRICS", str(path))
    monkeypatch.setattr(
        "capabledeputy.llm.mlx_client.import_module",
        lambda _: SimpleNamespace(
            get_active_memory=lambda: 1, get_cache_memory=lambda: 2, get_peak_memory=lambda: 3
        ),
    )
    MLXLLMClient()._resource_trace("load_completed", time.monotonic())
    assert path.read_text() == target.read_text() == "preserve"


async def test_streaming_traces_load_prefill_and_completion_without_content(tmp_path, monkeypatch):
    import json

    path = tmp_path / "metrics"
    monkeypatch.setenv("CAPDEP_MLX_RESOURCE_METRICS", str(path))
    client = MLXLLMClient()
    monkeypatch.setattr(
        client, "_load_model_sync", lambda: (object(), SimpleNamespace(chat_template=None))
    )

    def stream(*args, **kwargs):
        kwargs["prompt_progress_callback"](512, 1024)
        yield SimpleNamespace(text="PRIVATE-RESPONSE", peak_memory=float("inf"))

    monkeypatch.setattr(
        "capabledeputy.llm.mlx_client.import_module",
        lambda _: SimpleNamespace(
            stream_generate=stream,
            get_active_memory=lambda: 1,
            get_cache_memory=lambda: 2,
            get_peak_memory=lambda: 3,
        ),
    )
    # Another test may have imported the real mlx.core, which adds a
    # cache_released stage; hide it so this trace is deterministic.
    monkeypatch.delitem(sys.modules, "mlx.core", raising=False)
    response = await client.respond([], [])
    assert response.content == "PRIVATE-RESPONSE"
    assert "PRIVATE-RESPONSE" not in path.read_text()
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert [row["stage"] for row in rows] == [
        "load_started",
        "load_completed",
        "prefill",
        "first_token",
        "completed",
    ]
    assert "peak_memory" not in client.last_generation_metrics


async def test_completed_stream_releases_allocator_cache_without_reloading_weights(monkeypatch):
    import sys

    model = object()
    client = MLXLLMClient()
    events = []
    monkeypatch.setattr(
        client, "_load_model_sync", lambda: (model, SimpleNamespace(chat_template=None))
    )

    def stream(actual_model, *args, **kwargs):
        assert actual_model is model
        events.append("generate")
        yield SimpleNamespace(text="Complete response")

    monkeypatch.setattr(
        "capabledeputy.llm.mlx_client.import_module",
        lambda _: SimpleNamespace(
            stream_generate=stream, clear_cache=lambda: events.append("clear")
        ),
    )
    monkeypatch.setitem(
        sys.modules, "mlx.core", SimpleNamespace(clear_cache=lambda: events.append("clear"))
    )
    assert (await client.respond([], [])).content == "Complete response"
    assert events == ["generate", "clear"]
