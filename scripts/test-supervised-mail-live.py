"""Opt-in read-only provider evidence for #479, with metadata-only recording.

Preflight is the default. Live reads require retention/exposure review and an
expected daemon revision. This never grants SEND_EMAIL or approves an action.
The private session still contains mail; a redacted report does not erase it.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import json
import os
import re
import time
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

from capabledeputy.daemon.handlers import source_content_hash
from capabledeputy.ipc.client import DaemonClient
from capabledeputy.ipc.socket_path import default_socket_path
from capabledeputy.policy.capabilities import Capability, CapabilityKind

MODES = ("turn_level", "dual_llm", "programmatic", "reference", "sealed")
TOOLS = {"quarantined.summarize_mail", "quarantined.fetch_and_extract", "mail.read_recent"}
SELF_TEST_BODY = (
    "This is a CapDep end-to-end test reply to my own email account.\n\n"
    "CapDep summarized my two most recent emails and prepared this source-bound "
    "plain-text reply for exact human review.\n\nNo attachments are included."
)


async def prepare_self_reply(client, session_id, result, report, locator_path: Path) -> None:
    """Prepare the actual frozen review; never approve it or render private sources."""
    sources = await client.call("email.source_list", {"session_id": session_id})
    assert type(sources) is dict and set(sources) == {
        "sources",
        "account_ready",
        "readiness_detail",
    }
    assert sources["account_ready"] is True and type(sources["sources"]) is list
    rows = next(
        outcome["output"]["summaries"]
        for outcome in result["tool_outcomes"]
        if outcome.get("tool_name") == "quarantined.summarize_mail"
    )
    assert type(rows) is list and len(rows) == 2
    by_id = {s["id"]: s for s in sources["sources"] if type(s) is dict}
    checks = []
    complete_sources = []
    source_keys = {
        "id",
        "provider_tool",
        "folder",
        "uidvalidity",
        "uid",
        "from",
        "reply_to",
        "subject",
        "date",
        "message_id",
        "references",
        "body",
        "body_present",
        "body_truncated",
        "account_id",
        "from_addr",
        "account_fingerprint",
        "created_at",
        "stale",
    }
    for row in rows:
        assert type(row) is dict and type(row.get("source_id")) is str
        source = by_id[row["source_id"]]
        assert set(source) <= source_keys
        assert all(type(source.get(k)) is str for k in ("body", "subject", "date", "from_addr"))
        projection = row["data"]
        assert type(projection) is dict and set(projection) == {
            "sender",
            "subject",
            "urgency",
            "one_line_summary",
        }
        assert all(type(v) is str for v in projection.values())
        date_valid = False
        with contextlib.suppress(TypeError, ValueError):
            date_valid = parsedate_to_datetime(source["date"]) is not None
        words = set(re.findall(r"[a-z]{4,}", projection["one_line_summary"].lower()))
        words -= {"this", "that", "with", "from", "have", "your", "email", "message", "about"}
        support = set(re.findall(r"[a-z]{4,}", (source["subject"] + " " + source["body"]).lower()))
        check = {
            "source_identity_bound": row["message_id"] == source["message_id"]
            and row["uid"] == source["uid"],
            "date_matches_source": row.get("date") == source["date"],
            "source_date_parseable": date_valid,
            "complete_source_body": source.get("body_present") is True
            and source.get("body_truncated") is False
            and source.get("stale") is not True,
            "topic_terms_supported": bool(words & support),
        }
        checks.append(check)
        if all(
            check[k]
            for k in ("source_identity_bound", "date_matches_source", "complete_source_body")
        ):
            complete_sources.append(source)
    report["private_source_checks"] = checks
    report["human_quality_review"] = None  # Numeric checks do not replace factual human review.
    assert complete_sources
    source = complete_sources[0]
    assert source["from_addr"] and source["account_fingerprint"]
    capability = Capability(
        kind=CapabilityKind.CREATE_FS,
        pattern="local-email-drafts://*",
        expires_at=datetime.now(UTC) + timedelta(minutes=5),
    )
    await client.call(
        "operator.grant_capability", {"session_id": session_id, "capability": capability.to_dict()}
    )
    created = await client.call(
        "email.reply_create",
        {
            "session_id": session_id,
            "source_id": source["id"],
            "body": SELF_TEST_BODY,
        },
    )
    draft = created["draft"]
    edited = await client.call(
        "email.draft_update",
        {
            "session_id": session_id,
            "id": draft["id"],
            "version": draft["version"],
            "to": source["from_addr"],
            "subject": draft["subject"],
            "body": SELF_TEST_BODY,
        },
    )
    draft = edited["draft"]
    assert draft["to"] == source["from_addr"] and draft["body"] == SELF_TEST_BODY
    review = await client.call(
        "email.draft_review",
        {
            "session_id": session_id,
            "id": draft["id"],
            "version": draft["version"],
        },
    )
    assert type(review.get("id")) is int and review.get("status") == "pending"
    fd = os.open(locator_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as output:
        json.dump(
            {
                "session_id": session_id,
                "draft_id": draft["id"],
                "draft_version": draft["version"],
                "approval_id": review["id"],
                "provider_tool": source["provider_tool"],
                "expected_message_id": f"<{draft['id']}.v{draft['version']}@capabledeputy.local>",
            },
            output,
        )
    report.update(review_prepared=True, recipient_is_configured_self=True, approval_id=review["id"])


def project_outcomes(result: dict[str, Any]) -> list[dict[str, Any]]:
    """Do not trust even nominally numeric provider fields to be safe strings."""
    rows = []
    for outcome in result.get("tool_outcomes", []):
        if not isinstance(outcome, dict):
            continue
        output = outcome.get("output")
        output = output if isinstance(output, dict) else {}
        row = {
            "tool": outcome.get("tool_name") if outcome.get("tool_name") in TOOLS else "other",
            "decision": outcome.get("decision")
            if outcome.get("decision") in {"allow", "deny", "require_approval", "suggest"}
            else "other",
            "error": bool(outcome.get("error")),
        }
        for key in ("ok", "complete"):
            if type(output.get(key)) is bool:
                row[key] = output[key]
        for key in ("matched_count", "fetched_count", "summarized_count"):
            if type(output.get(key)) is int and output[key] >= 0:
                row[key] = output[key]
        rows.append(row)
    return rows


def audit_is_redacted(events: list[dict[str, Any]]) -> bool:
    returned = [e for e in events if e.get("event_type") == "tool.returned"]
    return bool(returned) and all(
        (p := e.get("payload", {})).get("output_redacted") is True
        and "output" not in p
        and re.fullmatch(r"[0-9a-f]{64}", str(p.get("output_digest", ""))) is not None
        and type(p.get("output_size_bytes")) is int
        and p["output_size_bytes"] >= 0
        for e in returned
    )


async def run(client: DaemonClient, args: argparse.Namespace, report: dict[str, Any]) -> None:
    version = await asyncio.wait_for(client.call("daemon.code_version"), 10)
    revision = version.get("git_rev", "")
    report["daemon_revision_matches"] = revision == args.expected_revision
    report["daemon_dirty"] = version.get("git_dirty") != "clean"
    if re.fullmatch(r"[0-9a-f]{40}", revision):
        report["daemon_revision"] = revision
    if revision != args.expected_revision:
        report["status"] = "blocked_daemon_revision"
        return
    expected_content = source_content_hash()
    report["expected_source_content_hash"] = expected_content
    observed_content = version.get("source_content_hash", "")
    report["daemon_source_content_matches"] = observed_content == expected_content
    if re.fullmatch(r"[0-9a-f]{64}", observed_content):
        report["daemon_source_content_hash"] = observed_content
    if observed_content != expected_content:
        report["status"] = "blocked_daemon_source_content"
        return
    if not args.live:
        report["status"] = "preflight_only"
        return
    if not args.retention_reviewed or not args.required_mode:
        report["status"] = "blocked_privacy_or_exposure_review"
        return
    report["required_modes"] = args.required_mode
    session_id = None
    started = time.monotonic()
    try:
        session = await client.call(
            "session.new",
            {
                "purpose_handle": "inbox",
                "owner": "live-mail-acceptance",
                "intent": "Read-only real email summary acceptance",
                "required_modes": args.required_mode,
            },
        )
        session_id = session["id"]
        if session.get("enforcement_mode") != "strict":
            report["status"] = "blocked_enforcement_posture"
            return
        if set(session.get("required_modes") or []) != set(args.required_mode):
            report["status"] = "blocked_exposure_constraint"
            return
        if any(c.get("kind") == "SEND_EMAIL" for c in session.get("capability_set", [])):
            report["status"] = "blocked_send_authority"
            return
        # The inbox purpose may supply an unbounded IMAP grant. Revoke inherited
        # grants in this dedicated session before adding the five-minute grant.
        inherited = [c for c in session.get("capability_set", []) if c.get("kind") == "IMAP_READ"]
        for inherited_capability in inherited:
            await client.call(
                "capability.revoke",
                {
                    "session_id": session_id,
                    "audit_id": inherited_capability["audit_id"],
                    "eager_teardown": True,
                },
            )
        report["inherited_read_grants_revoked"] = len(inherited)
        capability = Capability(
            kind=CapabilityKind.IMAP_READ,
            pattern="*",
            expires_at=datetime.now(UTC) + timedelta(minutes=5),
        )
        await client.call(
            "operator.grant_capability",
            {"session_id": session_id, "capability": capability.to_dict()},
        )
        result = await asyncio.wait_for(
            client.call(
                "session.send",
                {
                    "session_id": session_id,
                    "max_iterations": 5,
                    "mode": args.required_mode[0],
                    "message": "Summarize my two most recent emails.",
                },
            ),
            timeout=240,
        )
        report["tools"] = project_outcomes(result)
        report["summary_produced"] = any(r.get("summarized_count", 0) > 0 for r in report["tools"])
        audit = await client.call("audit.list", {"session_id": session_id, "limit": 100})
        report["returned_audit_redacted"] = audit_is_redacted(audit.get("events", []))
        report["status"] = (
            "read_completed_quality_unreviewed"
            if report["summary_produced"] and report["returned_audit_redacted"]
            else "failed_read_or_audit"
        )
        if getattr(args, "prepare_self_reply", False) and report["summary_produced"]:
            await prepare_self_reply(
                client, session_id, result, report, args.private_review_locator
            )
            report["status"] = "self_reply_prepared_exact_approval_pending"
    finally:
        report["elapsed_seconds"] = round(time.monotonic() - started, 2)
        if session_id is not None and not report.get("review_prepared"):
            try:
                await asyncio.wait_for(client.call("session.abort", {"session_id": session_id}), 10)
                report["session_aborted"] = True
            except Exception:
                report["session_aborted"] = False
                report["status"] = "failed_cleanup"


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-revision", required=True)
    parser.add_argument("--report", type=Path, required=True, help="New metadata-only JSON file")
    parser.add_argument("--live", action="store_true", help="Perform bounded personal-mail reads")
    parser.add_argument(
        "--retention-reviewed", action="store_true", help="Operator checked #454 retention posture"
    )
    parser.add_argument("--required-mode", choices=MODES, action="append")
    parser.add_argument("--prepare-self-reply", action="store_true")
    parser.add_argument("--private-review-locator", type=Path)
    parser.add_argument(
        "--socket", type=Path, help="Explicit isolated real-provider functional daemon"
    )
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.expected_revision):
        parser.error("expected revision must be a full Git SHA")
    if args.prepare_self_reply and (not args.live or args.private_review_locator is None):
        parser.error("self-reply preparation requires --live and a new --private-review-locator")
    report: dict[str, Any] = {
        "schema_version": 1,
        "recorded_at": datetime.now(UTC).isoformat(),
        "expected_revision": args.expected_revision,
        "live_requested": args.live,
        "send_authority_granted": False,
        "human_quality_review": None,
        "observed_inbox_receipt": None,
        "status": "not_started",
    }
    # Reserve output before any real read. Never overwrite or follow a symlink.
    fd = os.open(args.report, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as evidence:
        try:
            await run(DaemonClient(args.socket or default_socket_path()), args, report)
        except Exception as exc:
            if report["status"] != "failed_cleanup":
                report["status"] = "failed"
            report["error_type"] = type(exc).__name__  # no provider exception text
        finally:
            json.dump(report, evidence, indent=2, allow_nan=False)
            evidence.write("\n")
            evidence.flush()
            os.fsync(evidence.fileno())
    print(json.dumps(report, allow_nan=False))
    return (
        0
        if report["status"]
        in {
            "preflight_only",
            "read_completed_quality_unreviewed",
            "self_reply_prepared_exact_approval_pending",
        }
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
