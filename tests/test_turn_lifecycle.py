from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import anyio
import pytest

from capabledeputy.llm.fake import FakeLLMClient
from capabledeputy.llm.types import FinishReason, LLMResponse
from tests.daemon_integration import running_daemon


async def test_request_history_survives_manager_restart(tmp_path: Path) -> None:
    from capabledeputy.daemon.turn_lifecycle import TurnLifecycleManager

    async with running_daemon(tmp_path) as running:
        running.app.llm_client = FakeLLMClient(responses=[LLMResponse(content="history survives")])
        session_id = await _new_session(running)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello",
                "client_id": "test",
            },
        )
        turn_id = started["turn"]["id"]
        await _wait_for_status(running, turn_id, "completed")
        manager = TurnLifecycleManager(running.app, max_events_per_turn=1)
        restored = (await manager.get(turn_id))["turn"]
        assert restored["status"] == "completed"
        assert restored["live"] is False
        assert restored["result"]["content"] == "history survives"
        listed = await manager.list(session_id=__import__("uuid").UUID(session_id))
        assert any(t["id"] == turn_id for t in listed["turns"])
        first = await manager.events_since(turn_id, limit=2)
        assert len(first["events"]) == 2
        assert first["has_more"] is True
        rest = await manager.events_since(turn_id, cursor=first["next_cursor"], limit=500)
        assert all(e["cursor"] > first["next_cursor"] for e in rest["events"])
        assert any(e["type"] == "completed" for e in rest["events"])
        assert rest["has_more"] is False
        with pytest.raises(RuntimeError, match="not found"):
            await manager.get("missing")
        with pytest.raises(RuntimeError, match="not found"):
            await manager.cancel(turn_id)


def test_archived_active_request_is_interrupted_not_resumed() -> None:
    from capabledeputy.daemon.turn_lifecycle import TurnLifecycleManager

    snapshot = {"status": "running", "id": "archived"}
    restored = TurnLifecycleManager._archived_snapshot(snapshot)
    assert restored["status"] == "interrupted"
    assert restored["history_incomplete"] is True
    assert snapshot["status"] == "running"


async def test_request_history_rpc_survives_app_restart(tmp_path: Path) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = FakeLLMClient([LLMResponse(content="durable reply")])
        session_id = await _new_session(running)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello",
                "client_id": "test",
            },
        )
        turn_id = started["turn"]["id"]
        await _wait_for_status(running, turn_id, "completed")
    async with running_daemon(tmp_path) as restarted:
        restored = await restarted.client.call("session.turn.get", {"turn_id": turn_id})
        assert restored["turn"]["status"] == "completed"
        assert restored["turn"]["live"] is False
        events = await restarted.client.call("session.turn.events", {"turn_id": turn_id})
        assert any(e["type"] == "completed" for e in events["events"])
        assert restarted.app.turns.snapshot()["active_count"] == 0


class _SlowLLM:
    async def respond(self, messages, tools) -> LLMResponse:
        await anyio.sleep(10)
        return LLMResponse(content="too late", finish_reason=FinishReason.STOP)


class _TokenStreamingLLM:
    _model = "stream-test"

    async def respond_streaming(self, messages, tools, *, max_tokens=None):
        for piece in ("stream", "ed"):
            yield piece


class _ToolThenAnswerLLM:
    _model = "tool-then-answer"

    def __init__(self) -> None:
        self._calls = 0

    async def respond_streaming(self, messages, tools, *, max_tokens=None):
        self._calls += 1
        if self._calls == 1:
            yield '{"tool_calls": [{"id": "1", "name": "noop", "args": {}}]}'
            return
        for piece in ("answer", " text"):
            yield piece


class _SlowStreamingLLM:
    _model = "slow-stream"

    async def respond_streaming(self, messages, tools, *, max_tokens=None):
        yield "partial "
        await anyio.sleep(5)
        yield "answer"


class _UnreachableLLM:
    """`session.turn.start` never validates the session id up front, so a
    turn for an unknown session fails before ever reaching the LLM."""

    _model = "unreachable"

    async def respond_streaming(self, messages, tools, *, max_tokens=None):
        raise AssertionError("LLM should not be called for an unknown session")
        yield ""  # unreachable; keeps this an async generator function


async def _new_session(running, intent: str = "turn lifecycle") -> str:
    session = await running.client.call("session.new", {"intent": intent})
    return str(session["id"])


async def _wait_for_status(running, turn_id: str, status: str, timeout: float = 2.0) -> dict:
    deadline = anyio.current_time() + timeout
    last = {}
    while anyio.current_time() < deadline:
        last = await running.client.call("session.turn.get", {"turn_id": turn_id})
        if last["turn"]["status"] == status:
            return last
        await anyio.sleep(0.02)
    raise AssertionError(f"turn {turn_id} did not reach {status}; last={last}")


async def _consume_next(agen) -> None:
    await agen.__anext__()


async def test_llm_token_events_update_partial_content(tmp_path: Path) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = _TokenStreamingLLM()  # type: ignore[assignment]
        session_id = await _new_session(running)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello",
                "client_id": "cli-test",
                "heartbeat_enabled": False,
            },
        )
        turn_id = started["turn"]["id"]
        done = await _wait_for_status(running, turn_id, "completed")
        assert done["turn"]["result"]["content"] == "streamed"
        events = await running.client.call("session.turn.events", {"turn_id": turn_id})
        token_events = [event for event in events["events"] if event["type"] == "llm_token"]
        assert [event["payload"]["text"] for event in token_events] == ["stream", "ed"]
        assert token_events[-1]["payload"]["partial_content"] == "streamed"


async def test_streaming_turn_completes_and_records_events(tmp_path: Path) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = FakeLLMClient(
            [LLMResponse(content="streamed hello", finish_reason=FinishReason.STOP)],
        )
        session_id = await _new_session(running)

        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello",
                "client_id": "cli-test",
                "heartbeat_enabled": False,
            },
        )
        turn_id = started["turn"]["id"]

        done = await _wait_for_status(running, turn_id, "completed")

        assert done["turn"]["result"]["content"] == "streamed hello"
        events = await running.client.call("session.turn.events", {"turn_id": turn_id})
        assert [event["type"] for event in events["events"]]
        assert any(event["type"] == "completed" for event in events["events"])


async def test_turn_heartbeat_timeout_interrupts_slow_turn(tmp_path: Path) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = _SlowLLM()  # type: ignore[assignment]
        session_id = await _new_session(running)

        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "wait",
                "client_id": "cli-test",
                "heartbeat_interval_seconds": 0.05,
                "heartbeat_timeout_seconds": 0.12,
            },
        )
        turn_id = started["turn"]["id"]

        interrupted = await _wait_for_status(running, turn_id, "interrupted")

        assert interrupted["turn"]["cancel_reason"] == "heartbeat_timeout"


async def test_turn_subscription_disconnect_cancels_registered_turn(tmp_path: Path) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = _SlowLLM()  # type: ignore[assignment]
        session_id = await _new_session(running)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "wait",
                "client_id": "cli-test",
                "heartbeat_enabled": False,
            },
        )
        turn_id = started["turn"]["id"]
        stream_name = started["turn"]["stream"]

        agen = await running.client.subscribe(
            [stream_name],
            cancel_turns_on_disconnect=[turn_id],
        )
        async with anyio.create_task_group() as tg:
            tg.start_soon(_consume_next, agen)
            await anyio.sleep(0.05)
            tg.cancel_scope.cancel()
        await agen.aclose()  # pyright: ignore[reportAttributeAccessIssue]

        interrupted = await _wait_for_status(running, turn_id, "interrupted")

        assert interrupted["turn"]["cancel_reason"] == "client_disconnect"


async def test_cancelled_turn_emits_streamed_partial_content(tmp_path: Path) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = _SlowStreamingLLM()  # type: ignore[assignment]
        session_id = await _new_session(running)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello",
                "client_id": "cli-test",
                "heartbeat_enabled": False,
            },
        )
        turn_id = started["turn"]["id"]
        deadline = anyio.current_time() + 2.0
        while anyio.current_time() < deadline:
            observed = await running.client.call("session.turn.get", {"turn_id": turn_id})
            if observed["turn"]["partial_content"] == "partial ":
                break
            await anyio.sleep(0.02)
        else:
            raise AssertionError("turn never accumulated streamed partial content")
        await running.client.call(
            "session.turn.cancel",
            {"turn_id": turn_id, "reason": "test-cancel"},
        )
        interrupted = await _wait_for_status(running, turn_id, "interrupted")
        assert interrupted["turn"]["partial_content"] == "partial "
        events = await running.client.call("session.turn.events", {"turn_id": turn_id})
        terminal = [event for event in events["events"] if event["type"] == "interrupted"][-1]
        assert terminal["payload"]["partial_content"] == "partial "


async def test_turn_ack_rejects_non_owner(tmp_path: Path) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = FakeLLMClient(
            [LLMResponse(content="ok", finish_reason=FinishReason.STOP)],
        )
        session_id = await _new_session(running)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello",
                "client_id": "owner",
                "heartbeat_enabled": False,
            },
        )

        with pytest.raises(Exception, match="owned by owner"):
            await running.client.call(
                "session.turn.ack",
                {"turn_id": started["turn"]["id"], "client_id": "other"},
            )


async def test_cancel_before_scope_registration_skips_model_and_allows_next_turn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async with running_daemon(tmp_path) as running:
        llm = _ToolThenAnswerLLM()
        running.app.llm_client = llm  # type: ignore[assignment]
        session_id = await _new_session(running)
        coordinator = running.app.session_coordinator
        original = type(coordinator).acquire_turn
        waiting = anyio.Event()
        proceed = anyio.Event()

        async def gated_acquire(self, sid):
            waiting.set()
            await proceed.wait()
            return await original(self, sid)

        monkeypatch.setattr(type(coordinator), "acquire_turn", gated_acquire)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello",
                "client_id": "cancel-race",
                "heartbeat_enabled": False,
            },
        )
        with anyio.fail_after(2):
            await waiting.wait()
        turn_id = started["turn"]["id"]
        await running.client.call(
            "session.turn.cancel",
            {
                "turn_id": turn_id,
                "reason": "stop-before-start",
            },
        )
        proceed.set()
        interrupted = await _wait_for_status(running, turn_id, "interrupted")
        assert interrupted["turn"]["cancel_reason"] == "stop-before-start"
        assert llm._calls == 0
        running.app.llm_client = _TokenStreamingLLM()  # type: ignore[assignment]
        next_turn = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello again",
                "client_id": "cancel-race",
                "heartbeat_enabled": False,
            },
        )
        done = await _wait_for_status(running, next_turn["turn"]["id"], "completed")
        assert done["turn"]["result"]["content"] == "streamed"


async def test_late_subscriber_receives_completed_turn(tmp_path: Path) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = _TokenStreamingLLM()  # type: ignore[assignment]
        session_id = await _new_session(running)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "instant",
                "client_id": "late-client",
                "heartbeat_enabled": False,
            },
        )
        turn_id = started["turn"]["id"]
        await _wait_for_status(running, turn_id, "completed")
        events = await running.client.subscribe([started["turn"]["stream"]])
        try:
            with anyio.fail_after(2):
                event = await events.__anext__()
            assert event["data"]["type"] == "completed"
            assert event["data"]["payload"]["result"]["content"] == "streamed"
        finally:
            await events.aclose()


@pytest.mark.parametrize("terminal", ["interrupted", "error"])
async def test_late_subscriber_receives_non_success_terminal_state(
    tmp_path: Path, terminal: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = _SlowStreamingLLM()  # type: ignore[assignment]
        session_id = await _new_session(running)
        original_emit = running.app.turns._emit

        async def checked_emit(turn_id, event_type, payload):
            if event_type == "interrupted":
                observed = await running.app.turns.get(turn_id)
                assert observed["turn"]["status"] == "interrupted"
            await original_emit(turn_id, event_type, payload)

        monkeypatch.setattr(running.app.turns, "_emit", checked_emit)
        if terminal == "error":

            async def fail_acquire(self, session_id):
                raise RuntimeError("scripted startup failure")

            monkeypatch.setattr(type(running.app.session_coordinator), "acquire_turn", fail_acquire)
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": session_id,
                "message": "hello",
                "client_id": "late-terminal",
                "heartbeat_enabled": False,
            },
        )
        turn_id = started["turn"]["id"]
        if terminal == "interrupted":
            await _wait_for_status(running, turn_id, "running")
            await running.client.call(
                "session.turn.cancel",
                {
                    "turn_id": turn_id,
                    "reason": "late-stop",
                },
            )
        await _wait_for_status(running, turn_id, terminal)
        events = await running.client.subscribe([started["turn"]["stream"]])
        try:
            with anyio.fail_after(2):
                event = await events.__anext__()
            assert event["data"]["type"] == terminal
            if terminal == "interrupted":
                assert event["data"]["payload"]["reason"] == "late-stop"
            else:
                assert "scripted startup failure" in event["data"]["payload"]["message"]
        finally:
            await events.aclose()


async def test_task_group_error_is_unwrapped_to_real_exception(tmp_path: Path) -> None:
    """`_run_turn` runs the turn body inside `anyio.create_task_group()`, so a
    failure there (e.g. the session lookup in `run_turn_streaming` raising
    `SessionNotFoundError` for a session unknown to the daemon) arrives at
    `_finish_error` wrapped in a `BaseExceptionGroup`. The surfaced turn error
    must be the real exception, not anyio's generic 'unhandled errors in a
    TaskGroup' wrapper message."""
    async with running_daemon(tmp_path) as running:
        running.app.llm_client = _UnreachableLLM()  # type: ignore[assignment]
        unknown_session_id = uuid4()
        started = await running.client.call(
            "session.turn.start",
            {
                "session_id": str(unknown_session_id),
                "message": "hello",
                "client_id": "unwrap-test",
                "heartbeat_enabled": False,
            },
        )
        turn_id = started["turn"]["id"]
        observed = await _wait_for_status(running, turn_id, "error")
        error = observed["turn"]["error"]
        assert "SessionNotFoundError" in error
        assert str(unknown_session_id) in error
        assert "TaskGroup" not in error
