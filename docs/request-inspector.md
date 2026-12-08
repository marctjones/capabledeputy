# Request and session inspection

CapDepMac has two inspection levels. Both render daemon-owned facts; neither
grants authority, clears taint, or reconstructs model reasoning.

## Current session

The persistent strip above chat identifies the session by intent, short ID and
purpose. Its badges show configured email-read grants, sensitive categories,
external-untrusted taint, registered tool count, enforcement mode and pending
approvals. A disconnected or failed refresh is marked unavailable/stale instead
of presenting cached badges as live permission.
The conversation menu lists recently updated sessions with short IDs and a
current-session checkmark; the Console provides access to all sessions.

**Session details** opens the full session ID and snapshot time, workflow
preferences, searchable registered tools and the latest recorded planner tool
selection. It also exposes capability scope/expiry, usage and revocation,
decision context, label-ingress history, deterministic policy decisions,
security-model and flow-pattern evidence, provenance, saved reference-handle
keys and session artifacts. The Console uses the same security-context renderer.

The summary and catalog are additive fields on `session.security_context`, so
other clients can render the same facts. A configured grant, registered MCP tool,
planner-selected tool, authenticated account and allowed action are **different
facts**. Kind-level grant presence is not an authorization prediction: target,
purpose, labels, expiry, prior use and rules are evaluated at dispatch. The view
does not probe accounts or dereference saved handles. Workflow participation is
shown from recorded evidence, not inferred from the conversation's prose.

## Individual requests

Click the status icon beside a user prompt or its queue entry. The inspector
shows live/completed state, elapsed time, the selected model, tool proposals,
daemon decisions/results and the processing timeline. Heartbeats are liveness
evidence, not evidence that a tool succeeded. No percentage or finish time is
invented. Token/heartbeat noise and any model-emitted reasoning are optional.
An absent trace is reported as absent; no hidden chain of thought is fabricated.

The current request can be cancelled through the existing daemon cancellation
path. Pending approvals link to the existing focused approval UI; inspection
does not approve them. Security context in this request view is explicitly the
**current** session snapshot, not a reconstructed historical posture.

Turn snapshots and cursor-addressed events are transactionally persisted in
auxiliary SQLite tables. Event pagination survives memory-ring eviction and
daemon restart. Previously active requests are reported interrupted after a
restart and are never automatically resumed. Pre-feature prompts without a
request ID have an explicit unavailable-history state.

The local state database and existing SQLite sidecars are owner-only (`0600`).
Traces may contain personal prompts and tool arguments; credential-shaped keys
are redacted in rendered JSON, but free-text secret detection is not guaranteed.
Durable trace retention is currently unbounded. Retention/export/purge controls
are follow-up work; these records are observability, not authorization or audit
authority.

## Gmail diagnosis, 2026-10-05

Existing IMAP configuration authenticated successfully: a policy-gated,
read-only `mail.imap.list_folders` returned 18 folders. No message bodies were
read and no email was modified in this diagnostic. Reconfiguring credentials
or granting broader permissions is not the first fix.

Recent GUI turns showed three distinct usability failures:

- Mail-summary/access questions were sent with zero tools. Intent routing
  recognizes singular `email` but misses plural `emails` in those prompts.
- An inbox request called the native demo `inbox.list`, returned an empty demo
  result and described it as the user's real inbox.
- Another reply promised an IMAP folder check but never executed a tool.

Recommended next implementation: preserve relevant mail tools for plural and
follow-up intents; provide a generic operator-selected mail connector preference;
exclude or clearly identify demo tools in daily-use routing; add a read-only
inbox-summary shortcut; and distinguish not-queried, denied, account failure and
genuinely empty results. This must remain provider-neutral. Sending, deletion
and other consequential effects retain deterministic approval/standing-grant
requirements. These mail-routing changes are recommendations, not implemented
by the inspector work.

## Validation

Focused tests cover persisted history across a new daemon App, bounded event
pagination, interruption, cancellation, session isolation, security projection,
credential-key redaction and prompt-to-turn association. Native UI inspection
verified a running request becoming completed, model/timeline display, and
request icons opening the correct history, including recovery of a pre-restart
request after rebuilding/reloading the GUI and daemon. Session badges and
searchable IMAP grant/selection rows were inspected in the native GUI.
GUI cancellation was visible but
the test request finished before the click; it is not claimed as an end-to-end
cancellation success. Full daily-driver and seven-day dogfooding gates remain
separate from these focused checks.
