# Session workspace and security explanation

Design-ready proposal, 2026-10-05. Extends [The Warrant](DESIGN.md) and preserves
[implemented session/request inspection](../../request-inspector.md).
Interactive design example: [sessions.html](sessions.html). All examples are
local sample evidence; no session, permission, approval or tool is changed.

## Purpose and everyday questions

A user should be able to answer, without reading security theory:

1. Which session am I viewing, which request am I inspecting, and what else is running?
2. What authority was configured, for what targets and purpose?
3. What data has this session encountered, how sensitive is it, and where did it come from?
4. Did the planner see raw values, minimized fields, opaque references or no source values?
5. Which mechanism was actually used on this request/action, and what did policy decide?
6. Which approvals are pending, authorized, denied, expired, revoked or consumed—and what exactly do they cover?

No combined “safety score”, “trust percentage”, or clean/dirty ranking. Category,
sensitivity and source/provenance are separate dimensions; public sources can
be external-untrusted. “No recorded labels” is not proof of clean data.

## Surface 1: session list and switching

Use a persistent session rail in the expanded Work/Chat window. Compact Chat
keeps the existing session strip and recent-session menu; a task panel remains
bound to its own IDs. The rail gives each row:

- Name, short session ID and purpose.
- Actual execution/queue state, separate from selection styling.
- Highest recorded sensitivity plus category text; multiple categories expand.
- Concise observed handling pattern(s), with evidence scope/freshness.
- Pending approval count; an exact-scope authorization/consumed receipt is a
  separate fact, not a green general-send badge.

Selection changes the viewed workspace only. Preserve each session’s unsent
composer, attachments, selected detail section and scroll position. Runtime
work continues independently if the daemon reports it running. Do not infer
parallel execution from multiple open tabs or invent Plan Ledger scheduling.
Show per-session state: queued, running, paused, waiting for review, blocked,
failed, interrupted, completed, idle, unknown/stale.

Use session ID, request/turn ID and approval ID as distinct targets. Pending
review in B can open an origin-labeled review window while A stays selected;
it must not quietly retarget A’s composer or pinned task. An inspector opened
on a recorded request remains pinned to that request even if selection changes.
Indicate both “Viewing A” and “Inspecting request R in B” when they differ.

Production controls: New session; explicitly targeted pause/resume/cancel;
rename if supported; hide/archive from navigation separate from terminate.
No “merge sessions”, “clear taint”, clone-grants or universal approve control.
A new session shows its starting profile/purpose and daemon-provided grants;
“new” does not promise zero grants if the configured profile legitimately has
some. No previous content/labels/one-shot approvals are implicitly copied.

## Surface 2: four-fact security summary

Above results, retain the current session identity strip and give four groups:

| Group | Plain-language content | Drill-down |
| --- | --- | --- |
| Configured access | Action kinds, exact resource/recipient scope and origin | Existing capability details, expiry, use, revocation |
| Data and sources | Categories/tiers; separately external-untrusted/system-internal/principal-direct provenance | Label ingress, assignment source, propagation and underlying records |
| Planner visibility | Raw values / validated fields / references / source values withheld; observed operation scope | Recorded pattern and data-flow evidence |
| Action authority | Pending exact reviews; bounded standing authorization when reported; consumed/revoked/expired one-shots | Exact approval/decision/result, originating request and execution session |

Below these, a short **“What this means”** explanation ties facts to a recorded
consequence: “The reply is a draft. Sending needs exact-message authorization;
this source keeps its labels.” If no evaluated action exists, say so; grants
and labels alone do not predict allow/deny. Explanation templates derive from
typed daemon facts, never model-written reassurance.

These groups are summaries of existing inspection, not a parallel trust
system. Advanced IDs/raw event detail stay available through the current
Session details and Request details routes.

## Surface 3: information flow on an operation

Use a simple, inspectable path:

**Source → handling boundary → policy/authority decision → output/destination**

Every node shows what moved (or remained opaque), applicable labels, boundary,
planner visibility and recorded status. Select a request/action from its
history to inspect its actual path. Different operations within one session
can use different patterns. Mixed handling is shown explicitly, not reduced
to one session-wide mode or strongest-pattern badge.

Edges link to materialized provenance/audit evidence with actual IDs/times.
Missing or partial evidence gets “Not recorded” or “Partial evidence”; never
connect nodes by guessing from conversation text, matching titles or shared
handle counts. Current security snapshot beside historical request events is
labeled current, not reconstructed event-time security posture.

| Pattern | Everyday name | What the planner sees | Boundary to explain |
| --- | --- | --- | --- |
| ① | Labeled context | Raw source values | Source labels accumulate; onward effects still face policy |
| ② | Quarantined extraction | Schema-validated minimized fields | Tool-less reader sees raw input; the schema is the bounded declassifier |
| ③ | References | Opaque handles | Runtime binds values only at approved insertion; reference is not declassification |
| ④ | Programmatic processing | Task/program and permitted summaries | Bounded interpreter processes values; preview is advisory, dispatch enforces |
| ⑤ | Sealed processing | Task and permitted artifact/reference metadata | Isolated execution; source labels remain on output; release is separately governed |

Canonical names and caveats come from [llm-flow-patterns.md](../../llm-flow-patterns.md).
Human approval is a separate authorization boundary, not a sixth handling
pattern. Sandbox/isolated-actuation evidence alone does not prove Pattern ⑤’s
complete sealed-effect conditions. Stored handles alone do not prove Pattern ③
was used on the displayed action. Quarantine metadata must identify the actual
bounded projection; never claim schema validation proves semantic truth.

After approved release, display the exact reviewed payload/destination and
source → one-shot execution-session link, with authorization and execution
result separate. The originating source session’s labels remain visible.
Further reads/re-taint do not inherit a sticky release marker. Concurrent
approved releases do not establish aggregate disclosure-budget compliance
unless that is explicitly enforced and evidenced.

## Surface 4: security models in use

Lead with ordinary questions, then formal lineage and scope:

| Everyday boundary | Formal lineage | Useful evidence | Honesty limit |
| --- | --- | --- | --- |
| What can act, and on what? | Object capabilities / reference monitor | Matched capability, target, purpose, rule and outcome | Selected/registered tool is not an authorization |
| Where can this data go? | Denning / dynamic Bell–LaPadula | Source label propagation and evaluated read/egress decision | Dynamic approximation, not static MLS certification |
| How are untrusted sources handled? | Scoped Biba | Provenance and applicable integrity/egress rule | No full Biba no-read-down claim |
| What conflicts or purpose limits apply? | Brewer–Nash / decision context | Declared purpose, actual conflict/read-admissibility decision | Session-scoped conflict state does not prove global concurrent-session isolation |
| Who authorized this change or release? | Clark–Wilson core / controlled declassification | Exact human/standing authorization, effect and execution record | Approval is scoped; not blanket future authority or source-label erasure |
| Why did this decision happen? | AAA audit / materialized provenance | Decision inputs/rule and materialized source/destination events | Observable decisions/flows, not hidden cognition or token-level lineage |

Show status vocabulary with its scope: **Mechanism available**, **Configured
for this session**, **Recorded on request R/action D**, **Not recorded**,
**Evidence incomplete**, **Stale**. These are distinct facts; they are not
all “active”. A model may be part of the baseline even without a relevant
operation in the current request. Show supported approximation/limitations
from [security-models.md](../../security-models.md) in progressive detail.

## Surface 5: compare sessions

Compare 2–4 selected sessions side by side (larger selections can scroll), with
rows for purpose, execution state, category/sensitivity, provenance, configured
scope, planner visibility, observed patterns, exact approvals and limitations.
Each column identifies session and snapshot time/freshness. Comparison must
not combine source data, grants or label state or imply that the snapshots were
atomic if gathered separately. Open a column into its preserved workspace.

A “Move context” action, if later added, is a separate, daemon-evaluated
cross-session transfer proposal showing source, destination, resource/handle,
labels, purpose and permitted path. Never implement it as copy/paste of a
restricted source or a “clean session” shortcut. It is not needed for initial
read-only comparison and switching acceptance.

## State and accessibility requirements

Normal: identify viewed/inspected IDs and scope. Empty: distinguish no session,
no matching evidence, no labels recorded and genuinely queried-empty result.
Loading: show snapshot fetch/refresh without invented progress. Denied: give
recorded rule/reason and supported recovery, no allow button for structural
DENY. Approval: exact scoped review, source session and recipient; no default
high-risk Return approval. Failed: separate failed inspection/dispatch/execution
and preserve permitted artifacts. Disconnected: cached snapshots labeled stale;
consequential controls disabled; no automatic approve or interrupted resumption.

Keyboard: native Control-Tab / Control-Shift-Tab cycle sessions in the app;
provide a discoverable menu equivalent and MRU picker with names/IDs. The browser
prototype uses ordinary focusable session buttons rather than overriding browser
tab shortcuts. Return activates the explicitly focused session, not an approval.
Preserve focus and per-session draft/section on switching; Escape dismisses
inspection/review and restores origin. Default session navigation does not
read document bodies or attach foreground context.

VoiceOver: announce “Viewing [name], [ID], [purpose]” after selection; do not
announce all background heartbeat/token updates. Name each status/label and
approval origin. Focusable path nodes have linear text equivalents and evidence
links; comparison uses row/column headers. Color never encodes state alone.
At compact widths use a session picker/horizontal cards and stacked summary;
no essential meaning depends on hover, diagram geometry or color. Respect
text scaling, contrast and reduced motion.

## Implementation fit and gaps

Retain `SessionPostureBar`, `ChatSessionInspectorView`, `RequestInspectorView`,
`SecurityContextSummaryView`, `SessionArtifactInspectorView` and recent-session
routing. Refactor their presentation/data adapters incrementally; preserve
persisted request history, optional model-emitted traces and source-keyed caches.

Specific gap found in current source: `SecurityContextItem` maps both
`implemented` and `active` into one Boolean. The daemon’s model rows use
`implemented`; flow rows mix session activity/history/handle existence and
non-taxonomy entries (human approval, shadow rollout). They cannot truthfully
power a “pattern currently running” badge or model checked-on-this-action claim.
Split support/configuration from observed-use/current-operation/evidence state
in an additive daemon projection before exposing those claims. Do not map
turn-level chokepoint to Pattern ① or sandbox effect to Pattern ⑤ by name alone.

Design asks for: per-session summary/freshness; exact request/action/pattern
and model-check evidence correlation; multiple-pattern display; approval
scope/lifecycle/result/execution-session linkage; task/session controls with
explicit IDs. Existing contract evidence is reused where sufficient. A bounded paged/batched
summary is needed for multi-session polling; the current per-session projection
reads all audit history, so do not multiply that work by the number of tabs. New RPCs,
parallel execution promises and historical reconstruction need implementation
review; this document does not claim they exist.

## Ready queue and acceptance

[#462](https://github.com/marctjones/capabledeputy/issues/462) (multi-session workspace) and
[#463](https://github.com/marctjones/capabledeputy/issues/463) (action-level explanation),
bounded children of #447: ready for design/contract review
and implementation slices, coordinated with #457’s task/pinned-panel identity,
#456’s action review and #455’s accessible components. Implementation chat owns
GitHub mutations and production code; this design turn creates no duplicate
issue. It is not #368’s Plan Ledger parallel orchestrator. Open choices: native
pane sizing, MRU picker details, comparison selection limit and component
extraction; the state/authority distinctions above are required behavior.

Acceptance through #451/#452:

- Switch repeatedly between at least three simultaneously active/queued
  sessions; draft, attachments, section, scroll, history and approvals stay
  keyed correctly, including out-of-order refresh responses.
- A public/untrusted session and restricted-reference session are clearly
  different without a misleading single “taint level”. Show all five patterns
  from real fixtures, mixed patterns and no/partial/stale evidence.
- Inspect a historical request while current session state changes: time scope
  remains explicit; no invented historical posture or current-step use.
- Review B’s approval while viewing A; exact IDs/target/payload remain B’s.
  Authorization, consumption, revocation, expiration and execution failure are
  distinct; source labels do not disappear after release.
- Pause/cancel a displayed live request in B cannot operate on A or an old
  request; disabled state explains absent backend targeting support.
- Reconnect preserves selection/known IDs, labels stale caches and marks
  interrupted requests without auto-resuming them.
- Pattern/model explanations match daemon evidence and documented limitations;
  keyboard, VoiceOver, compact layout and contrast checks pass natively.

## Prototype verification scope

`sessions.html` demonstrates switching, per-session draft/section preservation,
comparison, flow explanation, formal-model details, exact sample review,
pause/resume, disconnected state and new sample session. Refresh resets sample
state. No remote assets/scripts, tool calls, data transfers or account probing.
Browser checks demonstrate the design interaction only, not native/daemon or
provider acceptance.

Browser verification on 2026-10-05: per-session draft and detail-section restoration;
comparison columns/rows; exact-origin/payload review and authorization separated
from execution; other-session state unchanged; restricted-reference/sealed path;
light/dark rendering; disconnected pause/submission disabled; empty new-session
evidence without an invented flow; sample pause affecting only its target. Desktop and compact
layouts were inspected. Native accessibility, real runtime concurrency and all
five real pattern fixtures remain implementation acceptance.

## Lifecycle extension

The subsequent product clarification is specified in
[SESSION-ARTIFACT-LIFECYCLE.md](SESSION-ARTIFACT-LIFECYCLE.md): sessions end after
bounded work, while versioned labeled outputs persist. Follow-up starts a fresh
session with daemon-admitted artifacts. Classification correction, redacted
derivatives and destination-specific release are separate review actions.
The current prototype remains a workspace interaction study and does not yet
model automatic ending, artifact retention or real cross-session release.
