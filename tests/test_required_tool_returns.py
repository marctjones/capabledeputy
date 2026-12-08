import json
from typing import Literal

import pytest

from capabledeputy.agent.loop import run_turn
from capabledeputy.audit.writer import AuditWriter
from capabledeputy.llm.fake import FakeLLMClient
from capabledeputy.llm.types import LLMResponse, ToolCall
from capabledeputy.mode.dispatcher import ExecutionMode
from capabledeputy.policy.capabilities import Capability, CapabilityKind
from capabledeputy.policy.effect_class import EffectClass, Operation
from capabledeputy.policy.labels import CategoryTag, LabelState
from capabledeputy.policy.rules import Decision
from capabledeputy.policy.tiers import Tier
from capabledeputy.session.graph import SessionGraph
from capabledeputy.tools.client import LabeledToolClient
from capabledeputy.tools.registry import ToolDefinition, ToolRegistry, ToolResult


@pytest.mark.parametrize("failure", [False, True])
async def test_blind_requirement_masks_values_links_and_errors(tmp_path, failure):
    calls = []
    source = LabelState(
        a=frozenset(
            {CategoryTag("health", Tier.REGULATED, assignment_provenance="source-declared")}
        )
    )

    async def handler(args, context):
        calls.append(args.copy())
        args["returned_secret"] = "PRIVATE_SOURCE_VALUE"
        if failure:
            raise RuntimeError("PRIVATE_SOURCE_VALUE")
        return ToolResult(
            output={
                "value": "PRIVATE_SOURCE_VALUE",
                "resource_link": "private://secret",
                "nested": {"preview": "PRIVATE_SOURCE_VALUE"},
            },
            additional_tags=source,
        )

    graph = SessionGraph()
    session = await graph.new(required_modes=frozenset({"reference", "sealed"}))
    await graph.grant_capability(session.id, Capability(kind=CapabilityKind.READ_FS, pattern="*"))
    registry = ToolRegistry()
    registry.register(
        ToolDefinition(
            name="read",
            description="test",
            capability_kind=CapabilityKind.READ_FS,
            handler=handler,
            operations=(Operation(EffectClass.FETCH),),
            risk_ids=("RISK-INDIRECT-INJECTION",),
        )
    )
    client = LabeledToolClient(registry, graph, AuditWriter(tmp_path / "audit.jsonl"))
    outcome = await client.call_tool(session.id, "read", {"target": "local"})
    assert outcome.decision == Decision.ALLOW
    assert outcome.result_withheld
    assert "PRIVATE_SOURCE_VALUE" not in str(outcome)
    assert "private://secret" not in json.dumps(outcome.output)
    assert len(calls) == 1
    if not failure:
        assert graph.get(session.id).label_state == source
        llm = FakeLLMClient(
            [
                LLMResponse(
                    content="",
                    tool_calls=(ToolCall(id="c1", name="read", args={"target": "local"}),),
                ),
                LLMResponse(content="Result withheld; review separately."),
            ]
        )
        await run_turn(
            session_id=session.id,
            user_message="process without showing values",
            graph=graph,
            registry=registry,
            tool_client=client,
            llm=llm,
            audit=AuditWriter(tmp_path / "loop-audit.jsonl"),
            force_mode=ExecutionMode.REFERENCE,
        )
        assert len(calls) == 2  # one direct call, one requested loop call; no automatic retry
        assert "PRIVATE_SOURCE_VALUE" not in str(llm.calls)
        assert "PRIVATE_SOURCE_VALUE" not in str(graph.get(session.id).history)
        internal = await client.call_tool(
            session.id,
            "read",
            {"target": "local"},
            result_recipient="internal",
        )
        assert not internal.result_withheld
        assert internal.output is not None
        assert internal.output["value"] == "PRIVATE_SOURCE_VALUE"
        assert graph.get(session.id).label_state == source


async def test_empty_requirement_denies_even_internal_dispatch(tmp_path):
    graph = SessionGraph()
    s = await graph.new(required_modes=frozenset())
    client = LabeledToolClient(ToolRegistry(), graph, AuditWriter(tmp_path / "audit.jsonl"))
    recipients: tuple[Literal["planner", "internal"], ...] = ("planner", "internal")
    for recipient in recipients:
        outcome = await client.call_tool(s.id, "not-registered", {}, result_recipient=recipient)
        assert outcome.decision == Decision.DENY
        assert outcome.rule == "required-handling-empty"


@pytest.mark.parametrize("required", [["reference"], ["sealed"], ["reference", "sealed"]])
async def test_required_blind_email_refuses_before_source_or_extractor(
    tmp_path, monkeypatch, required
):
    from uuid import UUID

    from tests.test_email_mvp_acceptance import SyntheticExtractor, SyntheticMailModel, email_daemon

    async with email_daemon(tmp_path, monkeypatch) as (rpc, app, paths, transport):
        session = await rpc.call(
            "session.new",
            {"owner": "CapDepMac", "purpose_handle": "inbox", "required_modes": required},
        )
        result = await rpc.call(
            "tool.call",
            {
                "session_id": session["id"],
                "tool": "quarantined.summarize_mail",
                "args": {"max_results": 2},
                "result_recipient": "internal",  # RPC cannot elevate the trusted return path.
            },
        )
        assert result["decision"] == "deny"
        assert result["rule"] == "required-exposure-incompatible-tool"
        assert transport.reads == 0 and transport.attempts == []
        assert isinstance(app.quarantined_llm, SyntheticExtractor)
        assert app.quarantined_llm.calls == []
        assert isinstance(app.llm_client, SyntheticMailModel)
        assert app.llm_client.calls == []
        assert app.graph.get(UUID(session["id"])).history == ()
        events = [json.loads(line) for line in paths.audit_log.read_text().splitlines()]
        refusal = next(
            event["payload"]
            for event in events
            if event["payload"].get("rule") == "required-exposure-incompatible-tool"
        )
        assert refusal["required_modes"] == sorted(required)
        assert refusal["materialized"] is False


async def test_required_projection_blocks_raw_rpc_but_admits_summary(tmp_path, monkeypatch):
    from tests.test_email_mvp_acceptance import SyntheticExtractor, email_daemon

    async with email_daemon(tmp_path, monkeypatch) as (rpc, app, _paths, transport):
        session = await rpc.call(
            "session.new",
            {"owner": "CapDepMac", "purpose_handle": "inbox", "required_modes": ["dual_llm"]},
        )
        raw = await rpc.call(
            "tool.call",
            {
                "session_id": session["id"],
                "tool": "acceptance.imap.read_recent",
                "args": {"max_results": 2, "result_recipient": "internal"},
            },
        )
        assert raw["decision"] == "deny"
        assert raw["rule"] == "required-exposure-incompatible-tool"
        assert transport.reads == 0
        summary = await rpc.call(
            "tool.call",
            {
                "session_id": session["id"],
                "tool": "quarantined.summarize_mail",
                "args": {"max_results": 2},
            },
        )
        assert summary["decision"] == "allow"
        assert summary["output"]["summarized_count"] == 2
        assert transport.reads == 1 and transport.attempts == []
        assert isinstance(app.quarantined_llm, SyntheticExtractor)
        assert len(app.quarantined_llm.calls) == 2
        assert all(tools == [] for _messages, tools in app.quarantined_llm.calls)


@pytest.mark.parametrize("method", ["session.send", "session.turn.start"])
async def test_required_email_projection_inspects_actual_model_inputs_after_restart(
    tmp_path, monkeypatch, method
):
    import anyio

    from tests.test_email_mvp_acceptance import (
        SUMMARY_PROMPT,
        SyntheticExtractor,
        SyntheticMailModel,
        email_daemon,
    )

    async with email_daemon(tmp_path, monkeypatch) as (rpc, _app, _paths, _transport):
        session = await rpc.call(
            "session.new",
            {"owner": "CapDepMac", "purpose_handle": "inbox", "required_modes": ["dual_llm"]},
        )
    # The requirement must survive daemon restart, not merely live in an RPC local.
    async with email_daemon(tmp_path, monkeypatch) as (rpc, app, _paths, transport):
        canary = "SOURCE-ONLY-CANARY-b6419e"
        transport.body_suffix = canary
        params = {
            "session_id": session["id"],
            "message": SUMMARY_PROMPT,
            "mode": "dual_llm",
            "max_iterations": 4,
            "heartbeat_enabled": False,
        }
        result = await rpc.call(method, params)
        if method == "session.turn.start":
            with anyio.fail_after(5):
                while True:
                    current = await rpc.call("session.turn.get", {"turn_id": result["turn"]["id"]})
                    if current["turn"]["status"] == "completed":
                        result = current["turn"]["result"]
                        break
                    assert current["turn"]["status"] not in {"failed", "interrupted"}, current
                    await anyio.sleep(0.01)
        assert "Read 2 of 2 recent emails" in result["content"]
        assert transport.reads == 1 and transport.attempts == []
        assert isinstance(app.llm_client, SyntheticMailModel)
        assert isinstance(app.quarantined_llm, SyntheticExtractor)
        assert len(app.llm_client.calls) >= 2
        assert len(app.quarantined_llm.calls) == 2
        # Projection permits source exposure to the extractor, and deliberately
        # does not claim that selecting dual_llm makes every model source-blind.
        assert canary in str(app.quarantined_llm.calls)
        assert canary not in str(app.llm_client.calls)
        assert canary not in json.dumps(result)
        assert all(tools == [] for _messages, tools in app.quarantined_llm.calls)


@pytest.mark.parametrize("missing", ["mail_provider", "extractor"])
async def test_required_email_projection_missing_prerequisites_does_not_read(
    tmp_path, monkeypatch, missing
):
    from tests.test_email_mvp_acceptance import SyntheticExtractor, email_daemon

    async with email_daemon(tmp_path, monkeypatch) as (rpc, app, _paths, transport):
        extractor = app.quarantined_llm
        assert isinstance(extractor, SyntheticExtractor)
        if missing == "mail_provider":
            app.registry.unregister_prefix("acceptance.imap.")
        else:
            app.quarantined_llm = None
        session = await rpc.call(
            "session.new",
            {"owner": "CapDepMac", "purpose_handle": "inbox", "required_modes": ["dual_llm"]},
        )
        result = await rpc.call(
            "tool.call",
            {
                "session_id": session["id"],
                "tool": "quarantined.summarize_mail",
                "args": {"max_results": 2},
            },
        )
        assert transport.reads == 0 and transport.attempts == []
        assert extractor.calls == []
        assert result["error"] or result["output"]["ok"] is False


@pytest.mark.parametrize("stage", ["read_result", "between_extractions"])
async def test_new_restricted_labels_stop_email_provider_materialization(
    tmp_path, monkeypatch, stage
):
    from dataclasses import replace
    from uuid import UUID

    from tests.test_email_mvp_acceptance import SyntheticExtractor, email_daemon

    async with email_daemon(tmp_path, monkeypatch) as (rpc, app, _paths, transport):
        session = await rpc.call(
            "session.new",
            {"owner": "CapDepMac", "purpose_handle": "inbox", "required_modes": ["dual_llm"]},
        )
        restricted = LabelState(a=frozenset({CategoryTag("health", Tier.RESTRICTED)}))
        extractor = app.quarantined_llm
        assert isinstance(extractor, SyntheticExtractor)
        if stage == "read_result":
            provider = app.registry.get("acceptance.imap.read_recent")

            async def newly_labeled(args, context):
                result = await provider.handler(args, context)
                return replace(result, additional_tags=restricted)

            app.registry.unregister_prefix("acceptance.imap.")
            app.registry.register(replace(provider, handler=newly_labeled))
        else:
            respond = extractor.respond

            async def change_after_extraction(messages, tools):
                result = await respond(messages, tools)
                await app.graph.add_tags(UUID(session["id"]), restricted)
                return result

            monkeypatch.setattr(extractor, "respond", change_after_extraction)
        result = await rpc.call(
            "tool.call",
            {
                "session_id": session["id"],
                "tool": "quarantined.summarize_mail",
                "args": {"max_results": 2},
            },
        )
        assert result["output"] == {"ok": False, "error": "mail_source_requires_blind_handling"}
        assert transport.reads == 1 and transport.attempts == []
        assert len(extractor.calls) == (0 if stage == "read_result" else 1)
        assert restricted.a <= app.graph.get(UUID(session["id"])).label_state.a


@pytest.mark.parametrize("mode", ["sealed", "dual_llm", "turn_level"])
async def test_required_email_rejects_missing_or_widening_mode_before_model(
    tmp_path, monkeypatch, mode
):
    from capabledeputy.ipc.client import DaemonError
    from tests.test_email_mvp_acceptance import (
        SUMMARY_PROMPT,
        SyntheticExtractor,
        SyntheticMailModel,
        email_daemon,
    )

    async with email_daemon(tmp_path, monkeypatch) as (rpc, app, _paths, transport):
        required = mode if mode != "turn_level" else "reference"
        if mode == "dual_llm":
            app.registry.unregister_prefix("quarantined.")
        session = await rpc.call(
            "session.new",
            {"owner": "CapDepMac", "purpose_handle": "inbox", "required_modes": [required]},
        )
        with pytest.raises(DaemonError, match="no widening fallback"):
            await rpc.call(
                "session.send",
                {"session_id": session["id"], "message": SUMMARY_PROMPT, "mode": mode},
            )
        assert isinstance(app.llm_client, SyntheticMailModel)
        assert isinstance(app.quarantined_llm, SyntheticExtractor)
        assert app.llm_client.calls == [] and app.quarantined_llm.calls == []
        assert transport.reads == 0 and transport.attempts == []
