from pathlib import Path
from uuid import uuid4

import pytest

from capabledeputy.policy.capabilities import Capability, CapabilityKind
from capabledeputy.policy.labels import CategoryTag
from capabledeputy.policy.tiers import Tier
from capabledeputy.session.graph import SessionGraph
from capabledeputy.session.model import (
    Session,
    SessionStatus,
    Turn,
    make_generated_image_artifact,
    session_artifacts_from_handles,
)
from capabledeputy.session.store import SCHEMA_VERSION, SessionStore


@pytest.fixture
def store_path(tmp_path: Path) -> Path:
    return tmp_path / "state.db"


async def test_initialize_creates_schema(store_path: Path) -> None:
    store = SessionStore(store_path)
    await store.initialize()
    assert store_path.exists()
    assert store_path.stat().st_mode & 0o777 == 0o600


async def test_request_evidence_is_durable_and_session_scoped(store_path: Path) -> None:
    store = SessionStore(store_path)
    snapshot = {"id": "request", "session_id": "session", "status": "completed"}
    event = {"turn_id": "request", "cursor": 1, "type": "completed"}
    await store.record_request_event(snapshot, event)
    reopened = SessionStore(store_path)
    assert await reopened.request_turns("session") == [snapshot]
    assert await reopened.request_turns("other") == []
    assert await reopened.request_events("request", 0, 2) == [event]
    assert await reopened.request_events("request", 1, 2) == []
    assert await reopened.request_events("other", 0, 2) == []


async def test_upsert_and_get_round_trip(store_path: Path) -> None:
    store = SessionStore(store_path)
    s = Session.new(owner="marc", intent="test")
    await store.upsert(s)
    loaded = await store.get(s.id)
    assert loaded == s


async def test_upsert_replaces_existing(store_path: Path) -> None:
    store = SessionStore(store_path)
    s = Session.new(intent="initial")
    await store.upsert(s)

    updated = s.with_status(SessionStatus.PAUSED)
    await store.upsert(updated)

    loaded = await store.get(s.id)
    assert loaded is not None
    assert loaded.status == SessionStatus.PAUSED


async def test_get_unknown_returns_none(store_path: Path) -> None:
    store = SessionStore(store_path)
    result = await store.get(uuid4())
    assert result is None


async def test_all_returns_in_creation_order(store_path: Path) -> None:
    store = SessionStore(store_path)
    a = Session.new(intent="first")
    await store.upsert(a)
    b = Session.new(intent="second")
    await store.upsert(b)
    c = Session.new(intent="third")
    await store.upsert(c)

    results = await store.all()
    assert [s.intent for s in results] == ["first", "second", "third"]


async def test_history_and_label_set_persist(store_path: Path) -> None:
    from capabledeputy.policy.labels import LabelState

    store = SessionStore(store_path)
    s = Session.new(
        label_state=LabelState(
            a=frozenset(
                {
                    CategoryTag("health", Tier.REGULATED, assignment_provenance="source-declared"),
                    CategoryTag(
                        "personal", Tier.REGULATED, assignment_provenance="source-declared"
                    ),
                }
            )
        ),
        capability_set=frozenset(
            {Capability(kind=CapabilityKind.READ_FS, pattern="/health/*")},
        ),
        history=(Turn(turn_id=0, role="user", content="hi"),),
    )
    await store.upsert(s)
    loaded = await store.get(s.id)
    assert loaded == s


async def test_initialize_is_idempotent(store_path: Path) -> None:
    s1 = SessionStore(store_path)
    await s1.initialize()
    await s1.initialize()
    s2 = SessionStore(store_path)
    await s2.initialize()


async def test_schema_version_mismatch_wipes(store_path: Path) -> None:
    """§R6 no-backwards-compat: a db at a foreign schema version is
    WIPED and recreated clean, not migrated and not raised on.
    Pre-existing sessions are gone; the version is reset to current."""
    import sqlite3

    s1 = SessionStore(store_path)
    await s1.initialize()
    sess = Session.new(owner="o")
    await s1.upsert(sess)
    assert await s1.get(sess.id) is not None

    # Stamp a foreign version (simulating an older on-disk schema).
    conn = sqlite3.connect(str(store_path))
    conn.execute("UPDATE schema_version SET version = 999")
    conn.commit()
    conn.close()

    s2 = SessionStore(store_path)
    await s2.initialize()  # wipes — does not raise
    assert await s2.get(sess.id) is None  # old data gone

    conn = sqlite3.connect(str(store_path))
    version = conn.execute("SELECT version FROM schema_version").fetchone()[0]
    conn.close()
    assert version == SCHEMA_VERSION


async def test_graph_persists_sessions_through_store(store_path: Path) -> None:
    store = SessionStore(store_path)
    g1 = SessionGraph(store=store)
    parent = await g1.new(intent="root")
    child = await g1.fork(parent.id, intent="branch")
    await g1.pause(child.id)

    g2 = SessionGraph(store=store)
    await g2.load()
    assert parent.id in g2
    assert child.id in g2
    assert g2.get(child.id).status == SessionStatus.PAUSED
    assert g2.get(child.id).parent == parent.id


async def test_graph_session_artifacts_survive_store_reload(
    store_path: Path,
    tmp_path: Path,
) -> None:
    store = SessionStore(store_path)
    g1 = SessionGraph(store=store)
    session = await g1.new(intent="image-session")
    image_path = tmp_path / ".capdep" / "work" / "images" / "out.png"
    image_path.parent.mkdir(parents=True)
    image_path.write_bytes(b"image")
    artifact = make_generated_image_artifact(
        path=str(image_path),
        alt="prior generated image",
        origin_turn_id=1,
        origin_tool_name="bundled-image-generate.image.generate",
    )

    await g1.add_session_artifacts(session.id, [artifact])

    g2 = SessionGraph(store=SessionStore(store_path))
    await g2.load()
    artifacts = session_artifacts_from_handles(g2.get(session.id).reference_handles)
    assert len(artifacts) == 1
    assert artifacts[0]["path"] == str(image_path)
    assert artifacts[0]["alt"] == "prior generated image"


async def test_load_without_store_is_noop(store_path: Path) -> None:
    g = SessionGraph()
    await g.load()
    assert len(g) == 0


async def test_persisted_sessions_survive_full_state_change(store_path: Path) -> None:
    store = SessionStore(store_path)
    g1 = SessionGraph(store=store)
    s = await g1.new()
    await g1.pause(s.id)
    await g1.resume(s.id)
    await g1.abort(s.id)

    g2 = SessionGraph(store=store)
    await g2.load()
    assert g2.get(s.id).status == SessionStatus.ABORTED


# --- Time-bounded capabilities (feature 001, T009 / FR-008 / SC-004) -----


async def test_time_bounded_capability_survives_store_reload(
    store_path: Path,
) -> None:
    """A persisted absolute deadline is unchanged after a simulated
    runtime restart (a fresh SessionStore over the same DB), and a
    post-deadline decision still denies with capability-expired."""
    from datetime import UTC, datetime, timedelta

    from capabledeputy.policy.actions import Action
    from capabledeputy.policy.engine import (
        CAPABILITY_EXPIRED_RULE,
        decide,
    )
    from capabledeputy.policy.rules import Decision

    deadline = datetime(2026, 3, 1, 9, 0, 0, tzinfo=UTC)
    cap = Capability(
        kind=CapabilityKind.READ_FS,
        pattern="*",
        expires_at=deadline,
    )
    s = Session.new(intent="ttl", capability_set=frozenset({cap}))

    store = SessionStore(store_path)
    await store.upsert(s)

    # Simulate restart: brand-new store instance over the same file.
    reloaded_store = SessionStore(store_path)
    loaded = await reloaded_store.get(s.id)
    assert loaded is not None
    [loaded_cap] = list(loaded.capability_set)
    assert loaded_cap.expires_at == deadline  # absolute, unchanged

    # Past the original deadline → still denies, attributed to expiry.
    result = decide(
        loaded.capability_set,
        Action(kind=CapabilityKind.READ_FS, target="/x"),
        now=deadline + timedelta(hours=1),
    )
    assert result.decision == Decision.DENY
    assert result.rule == CAPABILITY_EXPIRED_RULE


async def test_revoked_audit_ids_survives_reload(store_path: Path) -> None:
    """002 T007/T009: the session-level revoked-set is additive,
    default-tolerant, and round-trips through the store."""
    from dataclasses import replace

    store = SessionStore(store_path)
    s = Session.new(intent="deleg")
    aid = uuid4()
    s = replace(s, revoked_audit_ids=frozenset({aid}))
    await store.upsert(s)
    loaded = await store.get(s.id)
    assert loaded is not None
    assert loaded.revoked_audit_ids == frozenset({aid})
    assert loaded == s


async def test_origin_metadata_survives_store_reload(store_path: Path) -> None:
    store = SessionStore(store_path)
    s = Session.new(
        owner="scheduler",
        origin={
            "kind": "onguard",
            "client_id": "onguard.digest.daily",
            "schedule_id": "daily-news",
            "command_id": "cmd-1",
            "proposed_by": "ai",
            "approved_by": "marc",
            "metadata": {"surface": "background"},
        },
    )
    await store.upsert(s)

    loaded = await store.get(s.id)

    assert loaded is not None
    assert loaded.origin.kind == "onguard"
    assert loaded.origin.client_id == "onguard.digest.daily"
    assert loaded.origin.schedule_id == "daily-news"
    assert loaded.origin.command_id == "cmd-1"
    assert loaded.origin.proposed_by == "ai"
    assert loaded.origin.approved_by == "marc"
    assert loaded.origin.metadata == {"surface": "background"}


async def test_legacy_session_dict_without_revoked_set(store_path: Path) -> None:
    s = Session.new(intent="legacy")
    d = s.to_dict()
    del d["revoked_audit_ids"]
    assert Session.from_dict(d).revoked_audit_ids == frozenset()
