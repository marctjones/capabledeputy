"""SQLite persistence for the session graph.

The store is async-friendly via anyio.to_thread; SQLite itself is sync
and fast enough that the threadpool overhead is negligible at the rates
expected for a personal assistant. WAL mode is enabled so reads don't
block writes.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID

from anyio.to_thread import run_sync as run_in_thread

from capabledeputy.session.model import Session
from capabledeputy.store import Migration, prepare_managed_db

SCHEMA_VERSION = 10


# Forward-only migrations, `{from_version: fn(conn)}` (#315). Version 9 to 10
# preserves sessions and adds a restrictive handling requirement. Older
# four-axis cutovers have no faithful migration and retain snapshot recovery.
def _add_required_modes(conn: sqlite3.Connection) -> None:
    conn.execute("ALTER TABLE sessions ADD COLUMN required_modes TEXT DEFAULT NULL")


_MIGRATIONS: dict[int, Migration] = {9: _add_required_modes}

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER NOT NULL PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    parent_id TEXT,
    status TEXT NOT NULL,
    intent TEXT,
    capability_set TEXT NOT NULL,
    history TEXT NOT NULL,
    declassification_log TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    owner TEXT,
    tool_aliasing INTEGER NOT NULL DEFAULT 0,
    prefer_programmatic INTEGER NOT NULL DEFAULT 0,
    required_modes TEXT DEFAULT NULL,
    used_kinds TEXT NOT NULL DEFAULT '[]',
    cap_uses TEXT NOT NULL DEFAULT '{}',
    revoked_audit_ids TEXT NOT NULL DEFAULT '[]',
    -- 003 v0.9 four-axis storage shape (T008, FR-045). axis_c lives on
    -- capability_set/ToolDefinition, not on the session.
    -- R4b.4: collapsed axis_a + axis_b into label_state.
    label_state TEXT NOT NULL DEFAULT '{}',
    axis_d TEXT NOT NULL DEFAULT '{}',
    purpose_handle TEXT NOT NULL DEFAULT 'unset',
    reference_handles TEXT NOT NULL DEFAULT '{}',
    risk_preference_at_spawn TEXT NOT NULL DEFAULT 'cautious',
    effective_isolation_region_id TEXT NULL,
    clearance_profile_id TEXT NULL,
    -- Cookbook Pattern ⑥ — STRICT (default) | SHADOW.
    enforcement_mode TEXT NOT NULL DEFAULT 'strict',
    -- Cookbook §4 #6 — first-action-of-kind prompt.
    first_use_prompt_enabled INTEGER NOT NULL DEFAULT 0,
    -- v0.28 onguard coordination — structured client/origin metadata.
    origin TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (parent_id) REFERENCES sessions(id)
);

CREATE INDEX IF NOT EXISTS idx_sessions_parent ON sessions(parent_id);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);
CREATE INDEX IF NOT EXISTS idx_sessions_updated ON sessions(updated_at);

-- 003 v0.9 operator-config-derived tables (T009). Source-of-truth is
-- the corresponding configs/*.yaml or .json file; these tables hold
-- the loaded form for fast lookup + provenance audit.

CREATE TABLE IF NOT EXISTS source_location_bindings (
    name TEXT PRIMARY KEY,
    scope_pattern_canonical TEXT NOT NULL,
    category TEXT NOT NULL,
    default_tier TEXT NOT NULL,
    reversibility TEXT NULL,
    mutability TEXT NULL,
    write_discipline TEXT NULL,
    risk_ids TEXT NOT NULL,
    assignment_provenance TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS relationship_groups (
    group_id TEXT PRIMARY KEY,
    member_principal_ids TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS expectation_bindings (
    binding_id TEXT PRIMARY KEY,
    initiator TEXT NOT NULL,
    effect_kind TEXT NOT NULL,
    time_window TEXT NULL,
    param_constraints TEXT NULL,
    risk_ids TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS purposes (
    purpose_id TEXT PRIMARY KEY,
    label TEXT NOT NULL,
    admissible_categories TEXT NULL,
    inadmissible_categories TEXT NULL,
    recommended_pattern TEXT NULL
);

CREATE TABLE IF NOT EXISTS override_policies (
    tier_or_floor TEXT PRIMARY KEY,
    policy TEXT NOT NULL,
    authorized_principal_ids TEXT NOT NULL,
    attester_principal_ids TEXT NULL,
    expiry_seconds INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS override_grants (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    action_kind TEXT NOT NULL,
    target TEXT NOT NULL,
    target_category_tier TEXT NOT NULL,
    hard_floor_crossed TEXT NOT NULL,
    invoker_principal TEXT NOT NULL,
    attester_principal TEXT NULL,
    override_policy_at_grant TEXT NOT NULL,
    friction_level TEXT NOT NULL,
    audit_id TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    consumed_at TEXT NULL,
    state TEXT NOT NULL DEFAULT 'active',
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

CREATE INDEX IF NOT EXISTS idx_override_grants_session ON override_grants(session_id);
CREATE INDEX IF NOT EXISTS idx_override_grants_expires ON override_grants(expires_at);
"""


class SessionStore:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._initialized = False
        # #321/#315 — prior state preserved by the managed lifecycle (None when
        # nothing was preserved). Surfaced so the operator can recover.
        self.last_backup_path: Path | None = None  # snapshot before a wipe/migrate
        self.last_quarantine_path: Path | None = None  # corrupt/newer DB set aside
        self.last_recovery_action: str | None = None

    @property
    def path(self) -> Path:
        return self._path

    async def initialize(self) -> None:
        if self._initialized:
            return
        await run_in_thread(self._initialize_sync)
        self._initialized = True

    def _initialize_sync(self) -> None:
        # #315/#321 — non-destructive lifecycle: snapshot-before-touch,
        # corruption -> quarantine (never delete), schema-mismatch -> migrate
        # when a path exists else last-resort wipe (still snapshotted), newer DB
        # -> fail-closed quarantine. The four-axis cutover (§R6) has no faithful
        # legacy migration, so `_MIGRATIONS` is empty and an old DB hits the
        # snapshot-then-wipe branch — but the prior bytes are always preserved.
        outcome = prepare_managed_db(
            self._path,
            schema_version=SCHEMA_VERSION,
            schema_sql=_SCHEMA_SQL,
            migrations=_MIGRATIONS,
        )
        self.last_backup_path = outcome.backup_path
        self.last_quarantine_path = outcome.quarantine_path
        self.last_recovery_action = outcome.action
        # Request traces can include personal text and tool arguments. Keep the
        # existing state DB (and any existing SQLite sidecars) owner-readable only.
        self._path.chmod(0o600)
        for suffix in ("-wal", "-shm"):
            sidecar = Path(str(self._path) + suffix)
            if sidecar.is_file():
                sidecar.chmod(0o600)
        # Additive observability tables: never wipe or migrate session authority.
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS request_turns (
                    id TEXT PRIMARY KEY, session_id TEXT NOT NULL, snapshot TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS request_events (
                    turn_id TEXT NOT NULL, cursor INTEGER NOT NULL, event TEXT NOT NULL,
                    PRIMARY KEY (turn_id, cursor)
                );
                CREATE INDEX IF NOT EXISTS request_turns_session ON request_turns(session_id);
            """)
        if outcome.action not in ("fresh", "opened"):
            preserved = outcome.backup_path or outcome.quarantine_path
            print(
                f"[session-store] recovered state DB ({outcome.action}); prior "
                f"state preserved at {preserved}",
                file=sys.stderr,
            )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self._path), isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        try:
            yield conn
        finally:
            conn.close()

    async def upsert(self, session: Session) -> None:
        await self.initialize()
        await run_in_thread(self._upsert_sync, session)

    def _upsert_sync(self, session: Session) -> None:
        d = session.to_dict()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions (
                    id, parent_id, status, intent,
                    capability_set, history, declassification_log,
                    created_at, updated_at, owner,
                    tool_aliasing, prefer_programmatic, used_kinds, cap_uses,
                    revoked_audit_ids,
                    label_state, axis_d, purpose_handle,
                    reference_handles, risk_preference_at_spawn,
                    effective_isolation_region_id, enforcement_mode,
                    first_use_prompt_enabled, origin, required_modes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                          ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    status = excluded.status,
                    intent = excluded.intent,
                    capability_set = excluded.capability_set,
                    history = excluded.history,
                    declassification_log = excluded.declassification_log,
                    updated_at = excluded.updated_at,
                    owner = excluded.owner,
                    tool_aliasing = excluded.tool_aliasing,
                    prefer_programmatic = excluded.prefer_programmatic,
                    used_kinds = excluded.used_kinds,
                    cap_uses = excluded.cap_uses,
                    revoked_audit_ids = excluded.revoked_audit_ids,
                    label_state = excluded.label_state,
                    axis_d = excluded.axis_d,
                    purpose_handle = excluded.purpose_handle,
                    reference_handles = excluded.reference_handles,
                    risk_preference_at_spawn = excluded.risk_preference_at_spawn,
                    effective_isolation_region_id = excluded.effective_isolation_region_id,
                    enforcement_mode = excluded.enforcement_mode,
                    first_use_prompt_enabled = excluded.first_use_prompt_enabled,
                    origin = excluded.origin,
                    required_modes = excluded.required_modes
                """,
                (
                    d["id"],
                    d["parent"],
                    d["status"],
                    d["intent"],
                    json.dumps(d["capability_set"]),
                    json.dumps(d["history"]),
                    json.dumps(d["declassification_log"]),
                    d["created_at"],
                    d["updated_at"],
                    d["owner"],
                    1 if d["tool_aliasing"] else 0,
                    1 if d["prefer_programmatic"] else 0,
                    json.dumps(d["used_kinds"]),
                    json.dumps(d["cap_uses"]),
                    json.dumps(d["revoked_audit_ids"]),
                    json.dumps(d["label_state"]),
                    json.dumps(d["axis_d"]),
                    d["purpose_handle"],
                    json.dumps(d["reference_handles"]),
                    d["risk_preference_at_spawn"],
                    d["effective_isolation_region_id"],
                    d.get("enforcement_mode", "strict"),
                    1 if d.get("first_use_prompt_enabled", False) else 0,
                    json.dumps(d.get("origin", {})),
                    json.dumps(d["required_modes"]) if d["required_modes"] is not None else None,
                ),
            )

    async def get(self, session_id: UUID) -> Session | None:
        await self.initialize()
        return await run_in_thread(self._get_sync, session_id)

    def _get_sync(self, session_id: UUID) -> Session | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sessions WHERE id = ?",
                (str(session_id),),
            ).fetchone()
            return _row_to_session(row) if row is not None else None

    async def all(self) -> list[Session]:
        await self.initialize()
        return await run_in_thread(self._all_sync)

    def _all_sync(self) -> list[Session]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sessions ORDER BY created_at",
            ).fetchall()
            return [_row_to_session(row) for row in rows]

    async def record_request_event(self, snapshot: dict, event: dict) -> None:
        """Persist daemon-authored request facts, atomically with their snapshot.

        This is observability storage, never a source of capabilities or policy.
        All events are retained on disk; the live manager's memory ring is bounded.
        """
        await self.initialize()
        await run_in_thread(self._record_request_event_sync, snapshot, event)

    def _record_request_event_sync(self, snapshot: dict, event: dict) -> None:
        with self._connect() as conn, conn:
            conn.execute("BEGIN")
            conn.execute(
                "INSERT OR REPLACE INTO request_turns VALUES (?, ?, ?)",
                (snapshot["id"], snapshot["session_id"], json.dumps(snapshot)),
            )
            conn.execute(
                "INSERT OR REPLACE INTO request_events VALUES (?, ?, ?)",
                (event["turn_id"], event["cursor"], json.dumps(event)),
            )

    async def request_turns(
        self, session_id: str | None = None, *, turn_id: str | None = None
    ) -> list[dict]:
        await self.initialize()
        return await run_in_thread(self._request_turns_sync, session_id, turn_id)

    def _request_turns_sync(self, session_id: str | None, turn_id: str | None) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT snapshot FROM request_turns WHERE (? IS NULL OR session_id = ?) "
                "AND (? IS NULL OR id = ?)",
                (session_id, session_id, turn_id, turn_id),
            ).fetchall()
            return [json.loads(row[0]) for row in rows]

    async def request_events(self, turn_id: str, cursor: int, limit: int) -> list[dict]:
        await self.initialize()
        return await run_in_thread(self._request_events_sync, turn_id, cursor, limit)

    def _request_events_sync(self, turn_id: str, cursor: int, limit: int) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT event FROM request_events WHERE turn_id = ? AND cursor > ? "
                "ORDER BY cursor LIMIT ?",
                (turn_id, cursor, limit),
            ).fetchall()
            return [json.loads(row[0]) for row in rows]


def _row_to_session(row: sqlite3.Row) -> Session:
    # 003 T010 — default-tolerant reads for the v0.9 columns. A row
    # written at SCHEMA_VERSION 5 (pre-migration in-memory copy) will
    # not have these columns; sqlite3.Row raises IndexError on a
    # missing column, so we probe with `try` and fall back to defaults.
    def _col(name: str, default: object) -> object:
        try:
            value = row[name]
        except IndexError:
            return default
        return value if value is not None else default

    return Session.from_dict(
        {
            "id": row["id"],
            "parent": row["parent_id"],
            "status": row["status"],
            "intent": row["intent"],
            "capability_set": json.loads(row["capability_set"]),
            "history": json.loads(row["history"]),
            "declassification_log": json.loads(row["declassification_log"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "owner": row["owner"],
            "tool_aliasing": bool(row["tool_aliasing"]),
            "prefer_programmatic": bool(row["prefer_programmatic"]),
            "required_modes": json.loads(row["required_modes"])
            if row["required_modes"] is not None
            else None,
            "used_kinds": json.loads(row["used_kinds"]),
            "cap_uses": json.loads(row["cap_uses"]),
            "revoked_audit_ids": json.loads(row["revoked_audit_ids"]),
            "label_state": json.loads(str(_col("label_state", "{}"))),
            "axis_d": json.loads(str(_col("axis_d", "{}"))),
            "purpose_handle": _col("purpose_handle", "unset"),
            "reference_handles": json.loads(str(_col("reference_handles", "{}"))),
            "risk_preference_at_spawn": _col("risk_preference_at_spawn", "cautious"),
            "effective_isolation_region_id": _col("effective_isolation_region_id", None),
            "enforcement_mode": _col("enforcement_mode", "strict"),
            "first_use_prompt_enabled": bool(_col("first_use_prompt_enabled", 0)),
            "origin": json.loads(str(_col("origin", "{}"))),
        },
    )
