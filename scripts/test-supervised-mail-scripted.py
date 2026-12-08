#!/usr/bin/env python3
"""Real-provider functional email lane with scripted, tool-less model substitutes.

Use the operator's existing configuration/credentials and an isolated state DB.
This tests architecture and transport, not AI planning or semantic summary quality.
It never approves a send. The human reviews the exact self-addressed draft.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path

from capabledeputy.llm.types import FinishReason, LLMResponse, ToolCall


class HeaderExtractor:
    _model = "scripted-header-extractor-no-model"

    async def respond(self, messages, tools, *, max_tokens=None):
        assert not tools
        text = messages[-1].content.split("---\n", 1)[1].rsplit("\n---", 1)[0]
        source = json.loads(text)
        subject = str(source.get("subject", ""))
        return LLMResponse(
            content=json.dumps(
                {
                    "sender": str(source.get("from", ""))[:120],
                    "subject": subject[:200],
                    "urgency": "low",
                    "one_line_summary": ("Source topic: " + subject)[:160],
                }
            ),
            model=self._model,
        )


class ScriptedPlanner:
    _model = "scripted-mail-workflow-no-model"

    async def respond(self, messages, tools, *, max_tokens=None):
        if not any(message.role == "tool" for message in messages):
            assert any(tool.name == "quarantined.summarize_mail" for tool in tools)
            return LLMResponse(
                content="",
                tool_calls=(
                    ToolCall("real-read", "quarantined.summarize_mail", {"max_results": 2}),
                ),
                finish_reason=FinishReason.TOOL_CALLS,
                model=self._model,
            )
        return LLMResponse(
            content=(
                "Real email sources were read. Their deterministic header summaries are available "
                "with source dates and coverage; this functional test does not evaluate "
                "a language model."
            ),
            model=self._model,
        )


async def worker(args):
    from capabledeputy.app import App
    from capabledeputy.daemon import lifecycle

    assert not args.socket.exists(), "Use a fresh isolated socket"
    args.state_dir.mkdir(mode=0o700, parents=True, exist_ok=False)

    class ScriptedApp(App):
        def __init__(self, *positional, **kwargs):
            kwargs.update(
                llm_client=ScriptedPlanner(), quarantined_llm=HeaderExtractor(), model_pool=None
            )
            super().__init__(*positional, **kwargs)

    lifecycle.App = ScriptedApp
    os.environ["CAPDEP_CHAT_DEBUG"] = "0"
    await lifecycle.run_daemon(
        socket_path=args.socket,
        state_db_path=args.state_dir / "state.db",
        audit_log_path=args.state_dir / "audit.jsonl",
    )


async def observe(args):
    from datetime import UTC, datetime, timedelta

    from capabledeputy.ipc.client import DaemonClient
    from capabledeputy.policy.capabilities import Capability, CapabilityKind

    locator = json.loads(args.locator.read_text())
    assert type(locator) is dict and set(locator) == {
        "session_id",
        "draft_id",
        "draft_version",
        "approval_id",
        "provider_tool",
        "expected_message_id",
    }
    client = DaemonClient(args.socket)
    report = {
        "schema_version": 1,
        "actual_model_used": False,
        "approval_made_by_script": False,
        "smtp_accepted": False,
        "inbox_receipt_observed": False,
        "status": "waiting_for_human_review",
    }
    fd = os.open(args.report, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        deadline = asyncio.get_running_loop().time() + args.timeout_seconds
        read_granted = False
        while asyncio.get_running_loop().time() < deadline:
            operations = await client.call(
                "email.operation_list", {"session_id": locator["session_id"]}
            )
            assert type(operations) is dict and type(operations.get("operations")) is list
            matching = [
                r
                for r in operations["operations"]
                if r.get("draft_id") == locator["draft_id"]
                and r.get("draft_version") == locator["draft_version"]
            ]
            if matching:
                status = matching[-1].get("status")
                assert status in {
                    "claimed",
                    "smtp_accepted",
                    "failed_before_submission",
                    "outcome_unknown",
                }
                report["smtp_status"] = status
                report["smtp_accepted"] = status == "smtp_accepted"
                if status == "failed_before_submission":
                    report["status"] = status
                    break
                if status in {"smtp_accepted", "outcome_unknown"}:
                    if not read_granted:
                        cap = Capability(
                            kind=CapabilityKind.IMAP_READ,
                            pattern="*",
                            expires_at=datetime.now(UTC) + timedelta(minutes=5),
                        )
                        await client.call(
                            "operator.grant_capability",
                            {"session_id": locator["session_id"], "capability": cap.to_dict()},
                        )
                        read_granted = True
                    response = await client.call(
                        "tool.call",
                        {
                            "session_id": locator["session_id"],
                            "tool": locator["provider_tool"],
                            "args": {"folder": "INBOX", "max_results": 5},
                        },
                    )
                    output = response.get("output")
                    assert type(output) is dict
                    if "text" in output:
                        output = json.loads(output["text"])
                    assert type(output) is dict and type(output.get("messages")) is list
                    report["inbox_receipt_observed"] = any(
                        type(row) is dict
                        and row.get("message_id") == locator["expected_message_id"]
                        for row in output["messages"]
                    )
                    if report["inbox_receipt_observed"]:
                        report["status"] = "self_receipt_observed"
                        break
            await asyncio.sleep(2)
    except Exception as exc:
        report["status"] = "failed"
        report["error_type"] = (
            type(exc).__name__
            if type(exc).__name__
            in {
                "DaemonError",
                "DaemonNotRunningError",
                "AssertionError",
                "TypeError",
                "ValueError",
                "KeyError",
            }
            else "other"
        )
    finally:
        with os.fdopen(fd, "w") as output:
            json.dump(report, output, indent=2, allow_nan=False)
        print(json.dumps(report, allow_nan=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", type=Path, required=True)
    parser.add_argument("--state-dir", type=Path)
    parser.add_argument("--observe", action="store_true")
    parser.add_argument("--locator", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--timeout-seconds", type=int, default=300)
    args = parser.parse_args()
    if args.observe:
        if args.locator is None or args.report is None:
            parser.error("Observation needs --locator and a new --report")
        asyncio.run(observe(args))
    else:
        if args.state_dir is None:
            parser.error("Worker needs a new private --state-dir")
        asyncio.run(worker(args))


if __name__ == "__main__":
    main()
