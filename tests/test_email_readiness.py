"""Email readiness records prerequisites without probes, grants or send claims."""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from capabledeputy.app import App
from capabledeputy.daemon import setup_plan
from capabledeputy.daemon.gui_handlers import make_gui_handlers
from capabledeputy.policy.capabilities import Capability, CapabilityKind
from capabledeputy.policy.labels import LabelState
from capabledeputy.tools.native.email_delivery import SmtpConfig, smtp_config_fingerprint

NOW = datetime(2026, 10, 8, tzinfo=UTC)


@pytest.fixture
def app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> App:
    monkeypatch.setattr(setup_plan, "imap_credentials_present", lambda: True)
    monkeypatch.setattr(
        setup_plan, "load_settings", lambda: SimpleNamespace(require_touch_id_for_high_risk=True)
    )
    monkeypatch.setattr(setup_plan, "_email_auth_helper_status", lambda required: "missing_helper")
    app = App(
        state_db_path=tmp_path / "state.db",
        audit_log_path=tmp_path / "audit.jsonl",
        email_smtp_config=SmtpConfig("smtp.invalid", 465, "me@example.invalid", password="SECRET"),
    )
    app.upstream_manager = SimpleNamespace(
        server_status={
            "mail": SimpleNamespace(
                name="mail",
                state="registered",
                registered_tool_count=1,
                rejected_tool_count=0,
                error="PRIVATE-PROVIDER-ERROR",
                transport="stdio",
                url="PRIVATE-URL",
            )
        }
    )

    async def never_called(args, context):
        raise AssertionError("Readiness must not dispatch tools")

    app.registry.register(
        replace(
            app.registry.get("email.source_list"),
            name="mail.imap.read_recent",
            handler=never_called,
        )
    )
    return app


async def scoped_session(app: App, cap: Capability):
    session = await app.graph.new()
    await app.graph.grant_capability(session.id, cap)
    return app.graph.get(session.id)


def statuses(result):
    return {check["id"]: check["status"] for check in result["checks"]}


def observe(app: App, session, age=timedelta(), stale=False, fingerprint=None):
    source = app.email_sources.capture(
        session_id=session.id,
        provider_tool="mail.imap.read_recent",
        message={"folder": "INBOX", "uidvalidity": "1", "uid": "1", "body": "PRIVATE-BODY"},
        labels=LabelState(),
        account={
            "account_fingerprint": fingerprint or smtp_config_fingerprint(app._email_smtp_config)
        },
    )
    # An in-memory fixture clock replaces only the observation timestamp.
    app.email_sources._sources[source["id"]]["created_at"] = (NOW - age).isoformat()
    app.email_sources._db_path = None
    if stale:
        app.email_sources.observe_mailbox("mail.imap.read_recent", "INBOX", "2")


async def test_configured_is_not_verified_and_no_scope_is_invented(app: App):
    result = await make_gui_handlers(app)["email.readiness"]({})
    assert statuses(result)["credentials"] == "configured"
    assert statuses(result)["read-access"] == "unverified"
    assert statuses(result)["read-scope"] == "unknown"
    assert result["ready_to_read"] is False
    assert result["smtp_readiness"] == result["credential_validity"] == "unknown"
    assert result["effect_state"] == "review_required"
    assert "SECRET" not in json.dumps(result)
    assert "PRIVATE" not in json.dumps(result)


async def test_recent_labeled_source_and_current_scope_support_read_prerequisites(app: App):
    session = await scoped_session(app, Capability(CapabilityKind.IMAP_READ, "*"))
    observe(app, session)
    result = setup_plan.build_email_readiness(app, session_id=str(session.id), now=NOW)
    assert result["ready_to_read"] is True
    assert result["ready_to_draft"] is True
    assert statuses(result)["read-access"] == "verified"
    assert statuses(result)["native-auth"] == "missing_helper"
    assert result["recipient_delivery"] == "unknown"
    assert "PRIVATE-BODY" not in json.dumps(result)
    assert app.email_outbox.all() == []


@pytest.mark.parametrize("age,stale", [(timedelta(minutes=16), False), (timedelta(), True)])
async def test_old_or_invalidated_sources_are_stale(app: App, age, stale):
    session = await scoped_session(app, Capability(CapabilityKind.IMAP_READ, "*"))
    observe(app, session, age=age, stale=stale)
    result = setup_plan.build_email_readiness(app, session_id=str(session.id), now=NOW)
    assert statuses(result)["read-access"] == "stale"
    assert result["ready_to_read"] is False


@pytest.mark.parametrize("state", ["failed", "expired", "revoked", "unsupported"])
async def test_provider_failure_states_cannot_become_ready(app: App, state):
    app.upstream_manager.server_status["mail"].state = state
    result = setup_plan.build_email_readiness(app, now=NOW)
    assert statuses(result)["provider"] == ("unreachable" if state == "failed" else state)
    assert result["ready_to_read"] is False


async def test_missing_credentials_and_disconnected_provider_have_repair_actions(
    app: App, monkeypatch
):
    monkeypatch.setattr(setup_plan, "imap_credentials_present", lambda: False)
    app.upstream_manager = None
    result = setup_plan.build_email_readiness(app, now=NOW)
    assert statuses(result)["credentials"] == "missing_credentials"
    assert statuses(result)["provider"] == "disconnected"
    assert all(check["actions"] for check in result["checks"])


@pytest.mark.parametrize("state", ["expired", "revoked", "missing_scope"])
async def test_session_read_scope_expiry_revocation_and_narrow_pattern(app: App, state):
    cap = Capability(CapabilityKind.IMAP_READ, "*", expires_at=NOW if state == "expired" else None)
    if state == "revoked":
        cap = replace(cap, revoked_by=frozenset({CapabilityKind.WEB_FETCH}))
    if state == "missing_scope":
        cap = replace(cap, pattern="other-mailbox")
    session = await scoped_session(app, cap)
    app.graph._sessions[session.id] = replace(
        session, used_kinds=frozenset({CapabilityKind.WEB_FETCH})
    )
    result = setup_plan.build_email_readiness(app, session_id=str(session.id), now=NOW)
    assert statuses(result)["read-scope"] == state
    assert result["ready_to_read"] is False


async def test_other_session_and_other_account_observations_cannot_verify_access(app: App):
    session = await scoped_session(app, Capability(CapabilityKind.IMAP_READ, "*"))
    other = await app.graph.new()
    observe(app, other)
    observe(app, session, fingerprint="another-account")
    result = setup_plan.build_email_readiness(app, session_id=str(session.id), now=NOW)
    assert statuses(result)["read-access"] == "unverified"


def test_native_helper_inspection_never_authenticates(tmp_path: Path, monkeypatch):
    from capabledeputy.cli import _managed_config

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(_managed_config, "user_config_dir", lambda: tmp_path)
    assert setup_plan._email_auth_helper_status(True) == "missing_helper"
    helper = tmp_path / "helper"
    helper.write_bytes(b"synthetic-helper-no-execution")
    helper.chmod(0o700)
    config = tmp_path / "approval-auth.json"
    config.write_text(
        json.dumps(
            {"helper_path": str(helper), "sha256": hashlib.sha256(helper.read_bytes()).hexdigest()}
        )
    )
    config.chmod(0o600)
    assert setup_plan._email_auth_helper_status(True) == "enrolled_unverified"
    helper.write_bytes(b"changed")
    assert setup_plan._email_auth_helper_status(True) == "changed"
    config.chmod(0o644)
    assert setup_plan._email_auth_helper_status(True) == "unavailable"
    monkeypatch.setattr(sys, "platform", "linux")
    assert setup_plan._email_auth_helper_status(True) == "unsupported"
    assert setup_plan._email_auth_helper_status(False) == "not_required"


def test_unsafe_helper_permissions_are_unavailable(tmp_path: Path, monkeypatch):
    from capabledeputy.cli import _managed_config

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(_managed_config, "user_config_dir", lambda: tmp_path)
    helper = tmp_path / "helper"
    helper.write_bytes(b"synthetic-helper-no-execution")
    helper.chmod(0o777)  # group/world writable must never be trusted
    config = tmp_path / "approval-auth.json"
    config.write_text(
        json.dumps(
            {"helper_path": str(helper), "sha256": hashlib.sha256(helper.read_bytes()).hexdigest()}
        )
    )
    config.chmod(0o600)
    assert setup_plan._email_auth_helper_status(True) == "unavailable"


async def test_rate_limited_scope_is_not_available(app: App):
    from capabledeputy.policy.capabilities import RateLimit

    cap = Capability(
        CapabilityKind.IMAP_READ, "*", rate_limit=RateLimit(max_uses=1, window_seconds=3600)
    )
    session = await scoped_session(app, cap)
    app.graph._sessions[session.id] = replace(
        session, cap_uses={str(cap.audit_id): (NOW - timedelta(seconds=1),)}
    )
    result = setup_plan.build_email_readiness(app, session_id=str(session.id), now=NOW)
    assert statuses(result)["read-scope"] == "missing_scope"


@pytest.mark.parametrize(
    "created_at", ["not-a-date", "2026-10-07T00:00:00", "2099-01-01T00:00:00+00:00"]
)
async def test_unparseable_naive_or_future_observation_times_are_ignored(app: App, created_at):
    session = await scoped_session(app, Capability(CapabilityKind.IMAP_READ, "*"))
    observe(app, session)
    (row,) = app.email_sources._sources.values()
    row["created_at"] = created_at
    result = setup_plan.build_email_readiness(app, session_id=str(session.id), now=NOW)
    assert statuses(result)["read-access"] == "unverified"
