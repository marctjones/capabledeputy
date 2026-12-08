# Design → implementation handoff

Updated 2026-10-05. Design chat owns specifications, assets, interaction/copy and
accessibility requirements. “Plan daily local assistant” owns production
Swift/Python, daemon/RPC contracts, tests, native verification and implementation
status. This is a design-ready queue, not a replacement delivery schedule.

## Start here

- [Canonical visual/interaction specification](DESIGN.md), [editable mark](logo.svg),
  [wordmark](wordmark.svg), [app icon](app-icon.svg), [concept board](concept-board.png).
- [Epic #460](https://github.com/marctjones/capabledeputy/issues/460) and its five
  slices below contain full scope and acceptance. All five were OPEN in the
  live tracker on this handoff date; “ready” below means design requirements
  are usable, not implemented, tested or owner-approved in every detail.
- [Current session/request inspection contract](../../request-inspector.md).
  Retain this working functionality and use its existing renderer/contracts.
- [GUI product posture](../../gui-greenfield-design.md),
  [delivery sequence](../../implementation-plan.md), [roadmap](../../../ROADMAP.md).

Only this handoff is changed by this coordination pass. Do not overwrite,
reset or stage unrelated files in the shared dirty checkout. Design changes
remain in this directory; desired production changes go to the implementation
chat through the linked issue requirements.

## Approval level and boundaries

**Owner-endorsed baseline:** the Warrant concept board and logo, with skpt.cl
inspiration. The owner also authorized issue alignment for visual and workflow
changes. Detailed criteria in those issues are design recommendations ready
for implementation review; that authorization is not evidence that every
new interaction or wording choice was individually approved.

**Preferred copy:** retain “A capable deputy, never a confused one.” Proposed
replacement for the board’s ambiguous “Same judgment. More bandwidth.” is
“Capable action. Clear authority.” Do not claim the model reproduces the
principal’s judgment. The retained generated board has incidental copy and
sample provider/date details; it is not the production specification.

`decide()` remains the effect chokepoint. Views neither grant authority nor
clear taint nor manufacture audit/provenance. Keep connection, configured
capability, registered/selected tool, deterministic authorization and execution
success distinct. Preserve existing exact-payload/destination declassification
paths; they do not give the source session blanket egress authority.

## Current implementation to preserve

Source inspected: `ChatView.swift`, `CapDepAppModel.swift`, `Models.swift` and
`DashboardView.swift` under `apps/macos/CapDep/Sources/`.

- Persistent chat session strip: intent, short ID, purpose, grant/label/tool/
  enforcement/approval badges, unavailable/stale state and Session details.
- Recent-session menu with IDs and current-session indication; Console access
  to all sessions and selection-safe history loading.
- Session details: full ID and snapshot time, workflow configuration, searchable
  tools and recorded planner selection, capability/label/policy/flow evidence,
  saved handles and artifacts. Reuse `SecurityContextSummaryView` and
  `SessionArtifactInspectorView` across surfaces rather than fork their facts.
- Prompt/queue status icons open request-scoped live/persisted history through
  daemon turn lookup/events. Retain model/timeline information, optional noise
  and model-emitted trace display, approval routing and cancellation path.
- Current session snapshot inside request inspection is explicitly current;
  it must not be presented as historical security posture at request time.
- Restart-interrupted, incomplete history and older prompts without request IDs
  remain explicit. Never fabricate hidden reasoning or resume interrupted work
  automatically. Observability records are not authorization/audit authority.

These are observed source features, not a new verification claim from design.
The implementation chat reports 63 focused backend tests and 68 native tests
(one skipped, no failures), plus native running/completed-history and restart
checks. It reports five pre-existing Pyright errors and a format-check failure
in `tests/test_daily_driver_acceptance.py`; design has not rerun these checks.
Do not claim the entire product is green or that GUI cancellation was verified
end-to-end: the documented test request completed before the cancellation click.

## Design-ready queue

Take these in the project delivery order agreed by the implementation chat.
Contract gaps are resolved daemon-first; readiness is not permission to guess
new backend facts. Full acceptance lives in the linked issues.

| Slice | Design readiness | Affected surfaces | Acceptance focus |
| --- | --- | --- | --- |
| [#455 Identity/theme](https://github.com/marctjones/capabledeputy/issues/455) | Ready for incremental native adoption; optical icon variants and native font choice remain reviewable | Menu bar, palette, chat/session strip, task panel, review, dashboard, onboarding/settings | Consistent semantic components; legible icon/text; native light/dark/compact/accessibility evidence; precise connection copy |
| [#456 Action review](https://github.com/marctjones/capabledeputy/issues/456) | Ready for interaction implementation; audit current freshness/result contract before extending it | Existing focused approval window, chat/task links, dashboard review | Exact payload/recipient/scope; separate persistent permission changes; explicit submitting/daemon result/execution result; stale/duplicate/reconnect/strong-auth cases |
| [#457 Work/task panels](https://github.com/marctjones/capabledeputy/issues/457) | Ready for durable-goal/correlation work; navigation rollout can be staged | Work dashboard, pinned task panels, chat/session/request links | Submitted goal survives composer clearing; two-task isolation; correct context/artifact/approval linkage; recovery without invented plan state |
| [#458 Palette/context](https://github.com/marctjones/capabledeputy/issues/458) | Ready; inspect metadata-versus-content capture boundary and existing queued-reference contract first | Palette, workflow launchers, context chips, compact task/result route | Explicit/fresh attachment; removed chips absent from consumed inputs; frozen queued context; focus/keyboard behavior; required approval with Chat closed |
| [#459 Connections](https://github.com/marctjones/capabledeputy/issues/459) | Ready to consolidate existing readiness/scopes; provider readiness stays evidence-gated | Connections/setup/settings, workflow tiles, links to existing session details | Connection ≠ capability ≠ allowed action; honest configured/unverified/read-only/revoked/demo states; daemon remediation and CLI/TUI parity |

## Tracker reconciliation and direct inspection access

The implementation chat owns GitHub issue/milestone mutations for this
reconciliation; design will not edit them concurrently. Agree with retaining
#455–#460 in production UX milestone #40, preserving the existing ladder and
linking relevant blockers from NOW rather than moving every design slice into
that sprint. Refresh stale milestone descriptions from live closed foundations
and the documented IMAP evidence without implying broader mail readiness.

Agree with the proposed milestone #52 name,
“Real assistant integrations — MCP accounts and workflows (credential-gated)”,
as a provider-neutral framing. Keep Google Workspace/GitHub acceptance examples
and current scope in #325/#328/#448–#450; renaming is not a promise to implement
all providers or require a Google account. Preserve locally configured IMAP
and supported app-specific routes in readiness presentation; do not infer that
“MCP” means an account must use a particular remote service.

Agree with a **separate p1 mail-routing bug issue**, linked to #459/#448:
plural/follow-up intent tool selection, demo inbox masquerading as real mail,
and promises without tool execution need implementation/behavior evidence.
Keep #459’s Connections/readiness presentation scope intact. That bug should
require provider-neutral routing and observed query-result distinctions,
without adding credentials/scopes or consequential-effect permissions merely
to repair read-only tool selection. Design is not creating a duplicate issue.

**Keep inspection directly accessible from everyday Chat, Work and task panels.**
Chat retains the persistent session strip and prompt/queue Request details
entry points. Work/task panels expose the displayed task’s Session details,
Request details, artifacts and action review without requiring an advanced
Console detour. A compact panel may use a clear Details action rather than
show every badge; its target IDs must remain bound to that panel’s task.

**Keep #447 open** for remaining cross-surface progressive inspection and
acceptance. Record the existing session/request native slice as implemented
with focused evidence, not completion of all issue acceptance. Restyle/reuse
its shared components and preserve the current-versus-historical distinction.
No disagreement with the proposed milestone placement. Required ordering is
contract/correlation before cross-surface state claims; missing daemon facts
before GUI rendering; native/real-daemon acceptance before completion claims.
Identity work may proceed alongside those prerequisites.

## Required interaction states

Apply the shared meanings below to every slice; keep source identity and task/
request/approval IDs bound through transitions. Do not derive state from model
promises or the presence of a green badge.

| State | Required meaning and behavior |
| --- | --- |
| Normal | Display the actual task/request/session or connection and its purpose; retain access to existing details and artifacts |
| Empty | Specific absence: no task, no recorded evidence, no matching tools or no configured connection; absence is not denial or a queried-empty inbox |
| Loading | State what is being fetched/prepared; label cached values and freshness; no invented completion percentage/ETA or optimistic authority |
| Denied | Plain-language daemon reason and supported next step; structural denial has no Approve control; an allowed draft can remain available |
| Approval | Exact action/target/data/scope plus label-safe payload; deliberate action-specific approve, Deny and Defer; separate persistent/group authority changes |
| Failed | Distinguish capture/lookup/authentication/dispatch/execution failure; preserve context/output when allowed; retry does not broaden authority |
| Disconnected | Mark cached inspection stale, preserve known IDs/history, disable consequential submissions until fresh authoritative state is available; recovery never auto-approves or auto-resumes interrupted work |

Per-slice application of all seven states:

- **#455:** use semantic tokens for every state, text + symbol rather than color
  alone; empty/loading are neutral, denied/error distinct from review amber.
  Connected is a connectivity fact, not “protected” or a global safety claim.
- **#456:** normal is a specific review/result; empty means no pending item;
  loading/submitting blocks duplicate decisions; denial retains permitted draft;
  approval is pending exact scope; failure distinguishes rejected authorization
  from failed execution; disconnected invalidates any claim cached review is live.
- **#457:** normal shows the retained submitted goal and outputs; empty offers
  New task; loading identifies queued/preparing/running; denial links safe
  recovery; approval links the exact originating request; failure/cancellation
  is terminal unless explicitly retried; disconnected preserves pinned identity.
- **#458:** normal shows chosen purpose and selected input sources; empty means
  no attached content; loading marks capture or submission; denied capture
  explains permission/source restriction; effect approval uses existing review;
  failed/empty capture clears or marks old context stale; offline cannot silently
  send a queued prompt with changed inputs on reconnect.
- **#459:** normal shows verified facts with scope/freshness; empty offers
  existing daemon setup; loading is checking readiness; denied means a scope/
  policy restriction; permission expansion uses explicit separate review; failed
  authentication/provider access differs from not queried or genuinely empty;
  disconnected/revoked disables unavailable workflows and explains repair.

## Keyboard and VoiceOver contract

All slices: native focus order, visible focus, meaningful accessible names,
text scaling, Increase Contrast and Reduce Motion. State changes must be
available to assistive technology without announcing every heartbeat/token.
Preserve focus on incremental updates; after closing a sheet/panel return it
to the originating control/app. Do not use an icon or hover as the sole route
for essential detail.

- **#455:** template icon has a name; compact badges have readable full labels;
  theme follows system unless explicitly overridden; truncation preserves
  accessible full text/ID. Final font/icon exports require native review.
- **#456:** opening review does not arm an accidental Return-to-approve; deliberate
  approval remains keyboard accessible. Escape closes/defers according to a
  clearly communicated native behavior, never approves. Deny and Defer are
  distinct accessible actions; pending/submitting/result is announced once.
- **#457:** Work/task navigation and existing Session details/Request details
  remain keyboard reachable. Pinning does not change the inspected task.
  Stop/pause/resume names identify their task and daemon-confirmed state.
- **#458:** discoverable app-scoped Command-K and configurable global summon;
  Escape dismisses and restores origin; attachment/removal is accessible;
  Enter submits only valid reviewed input, not an approval. Capture failure
  is announced and does not leave invisible old context.
- **#459:** each card reads connection, readiness and scope as distinct fields;
  connect/repair/disconnect/inspect actions have specific accessible names.
  Scope-expansion review stays separate from ordinary status inspection.

## Conflicts and open choices to resolve during implementation

1. **Prototype is less complete than production inspection.** Do not replace
   the session strip, request status icons, searchable tool catalog or persisted
   history with static mockup counts or model prose. Restyle and route into
   existing inspection; unify components where appropriate, not evidence types.
2. **Current and historical evidence differ.** A historical request may open
   persisted events alongside a current session snapshot. Preserve that label;
   reconstructing historical posture needs a separate supported backend design.
3. **Work/pinned task versus current session.** #457 must retain immutable target
   IDs for its panel. Existing chat details follow current session; a task panel
   must not silently retarget those details when another session is selected.
   Exact navigation grouping and inspector presentation are implementation-time
   choices; preserving capabilities and deep links is required.
4. **Request cancellation targeting.** Current inspector calls the existing
   current-turn cancellation path. Before exposing the action from a pinned or
   historical request, prove it targets the displayed live turn; otherwise omit/
   disable with a reason. Design does not authorize guessed turn-cancel RPCs.
5. **Artifact lookup partly exists already.** `session.artifacts` and its shared
   safe renderer are in the inspected source. #453 is OPEN but must be reviewed
   against this implementation; finish missing parity/full-review/recovery
   acceptance rather than build a second lookup or trust model-supplied paths.
6. **Mail diagnosis is routing, not blanket credential failure.** Implementation
   reports a policy-gated read-only IMAP folder listing succeeded. Pending
   provider-neutral mail-tool selection, demo-inbox exclusion and unexecuted
   promise fixes remain recommendations in [request-inspector.md](../../request-inspector.md).
   Design copy must distinguish not queried, tool unavailable, denied,
   authentication failure, demo data and genuinely empty queried results.
   No credential values belong in assets, issues, handoffs or screenshots.
7. **Detailed design choices remain open.** Native serif/font availability,
   small-size optical mark, progressive inspector layout, default result-panel
   presentation, global shortcut conflict handling and configuration preference
   placement can be reviewed incrementally. None may weaken explicit capture,
   scoped authority, accessibility or accurate state/result feedback.

## Evidence and acceptance ownership

Keep [#447](https://github.com/marctjones/capabledeputy/issues/447) and
[#453](https://github.com/marctjones/capabledeputy/issues/453) aligned with the
implemented inspectors/renderers; implementation decides whether remaining
acceptance is satisfied. [#451](https://github.com/marctjones/capabledeputy/issues/451)
owns repeatable real-daemon/native cases; [#452](https://github.com/marctjones/capabledeputy/issues/452)
owns seven-day operational evidence. Design reviews readability, states,
copy and accessibility against their results; it does not declare these gates
passed. Keep live-provider evidence separate from hermetic and GUI evidence.

## Session-workspace extension — 2026-10-05

Latest owner request: explain security-model/flow-pattern use per session and
make different concurrently running sessions easy to manage. The design-ready
spec is [SESSION-WORKSPACE.md](SESSION-WORKSPACE.md), with an interactive local
sample in [sessions.html](sessions.html). It extends the Warrant identity and
retains existing direct session/request inspection. New behavior is proposed,
not accepted native implementation. Production and GitHub changes remain with
the implementation chat.

Reviewed [#462](https://github.com/marctjones/capabledeputy/issues/462) and
[#463](https://github.com/marctjones/capabledeputy/issues/463): their bounded
split matches this design; no disagreement or new broad backlog is required.
#462 owns switching/comparison/isolated navigation; #463 owns operation-level
model/pattern explanation; #457 retains pinned-task correlation. #447 stays open
for integrated progressive inspection and acceptance. Neither slice is #368.

Additional implementation-ready requirements beyond generic “active” badges:

- Separate mechanism support, configuration, observed historical use and actual
  current operation. `SecurityContextItem` currently collapses `implemented`
  and `active`; do not directly use it to claim a model was checked or a pattern
  is currently running. Current flow projection includes non-taxonomy signals;
  stored handles or sandbox effect alone cannot prove Patterns ③ or ⑤ on an action.
- Preserve each session’s draft/attached references/detail selection and scroll;
  approvals/request inspection/pause/cancel remain bound to exact originating IDs.
  Selected, running and inspected sessions must be separately identified.
- Separate sensitivity/category from provenance/integrity; no single taint or
  safety score. Mixed patterns belong to specific requests/operations and need
  evidence/freshness, not a most-secure-pattern session badge.
- Prefer bounded/batched/paged daemon summaries. Current projection scans all
  audit history per session; multiplying that by an open-session list is a
  responsiveness risk, not a reason for client-side reconstruction.
- Show exact approval/authorization lifecycle and source → scoped execution
  session → result linkage. Source labels persist; scoped release is not sticky
  future authority. Current snapshots are not historical posture.

The spec supplies seven interaction states, keyboard/VoiceOver behavior,
comparison and management requirements, model/pattern mapping limits, contract
gaps and real-daemon/native acceptance. Open visual choices remain pane sizing,
MRU presentation and comparison limits. Browser checks establish only prototype
interaction; no native accessibility, parallel-runtime or release gate was run.

## 2026-10-05: bounded sessions and durable artifacts

User clarified automatic session ending and persistent outputs with reviewable
classification and human-reviewed reuse across session boundaries. New design:
[SESSION-ARTIFACT-LIFECYCLE.md](SESSION-ARTIFACT-LIFECYCLE.md).

Sessions close active work/authority after saving bounded results. Records and
artifacts retain separate access/retention rules. Pending review suspends, then
expires explicitly; silence never approves. Follow-up creates fresh context.
Outputs inherit conservative labels absent reliable derivation evidence.
Review separates correction/ratification, redacted derivatives and exact
scoped destination release. Original labels remain; grants do not transfer;
source integrity and unrelated restrictions survive. Artifact versions/hashes,
destinations, policy checks and receipts remain daemon-owned.

Existing typed-artifact/hash and ratification code are foundations only. Suggested
coordination: #457 lifecycle, #453/#334 output library, #456 exact review,
#462/#463 session summaries/flow receipts. Implementation owner should assess a
separate lifecycle slice without duplicating issues. No tracker/runtime changes
or prototype lifecycle claims were made by this design update.

## Flow-selection clarification

Added FLOW-SELECTION-AND-ARTIFACT-BOUNDARIES.md: overall result-oriented UX,
current selector precedence including posture defaults, proposed pre-ingestion
AI advice to minimize exposure, enforceable no-widening envelope, and daemon
lifecycle/artifact/release/composition requirements. docs/llm-flow-patterns.md
currently omits the posture branch; reconcile canonical documentation in the
implementation-owned pass. No runtime/GUI or issue changes in this update.

## Selector reachability and formal-model scope

Clarification adds exact selection precedence/fallbacks, reachability of all five
modes and rare automatic branches, registry-only extractor availability caveat,
and exact-restricted branch caveat. Prototype Information flow now includes
expandable selection and composition explanations; Security models clarifies
conditional checks versus foundational enforcement. Existing operation-scoped
sample diagrams/formal-name details remain. JavaScript syntax validated; this
addition is explanatory and has not received fresh native/real-daemon acceptance.

## Architecture and implementation decisions

IMPLEMENTATION-DECISIONS.md consolidates the new output-centered navigation,
required-versus-preferred exposure, bounded task completion, immutable artifacts,
exact release, daemon contracts and staged acceptance. Recommendations remain
proposed; no production files or tracker state changed in this design pass.

## First implementation foundation — 2026-10-05

Human authorized cross-chat coordination and implementation start. Ownership is
recorded in COORDINATION.md. This chat added select_mode(required_modes=...) as
a restrictive post-selection gate: incompatible fallback raises before callers
receive a selected mode. It grants nothing and does not select a compliant
alternative or assert actual execution/provider exposure. None retains legacy
behavior; empty/invalid requirements fail closed.

New artifact_store.py is internal-only persistence keyed by source session,
task and canonical labeled artifact hash. It joins trusted source labels,
retains immutable versions across reopen, scopes lookup to source/task and
checks hashes against stored bytes. No externally authorized catalog/list,
preview/export, label correction or release API exists. Owner-only DB required.
Caller must supply daemon-owned source labels, not client claims.

Validation: 35 focused tests passed (required exposure, artifact store, selector,
v0.9 selector and floor invariants); Ruff format/check passed. No full-suite,
native, real-provider or end-to-end completion claim. Next: persist required
handling in trusted session/task admission and pass through runtime selector;
wire trusted result save before terminal completion, surface store failures,
and add authorization around all external discovery/read paths. Coordinate
before editing the other chat's dirty lifecycle/session/tool/UI files.

## Regular implementation commits and runtime admission

User requested continuing work with regular commits. Reviewed commits:
- ec7156a: required-mode selector restriction (#464).
- d50912b: immutable source-labeled internal result persistence (#465).
- 875f1d6: session.new required_modes parsing, immutable serialization, fork
  inheritance, additive session schema 9→10 migration, and runtime selection
  enforcement before model call plus reselection on label changes (#464).

NULL preserves legacy preferences; an explicit empty requirement refuses work.
Unknown/malformed requirements fail closed, including persisted readback.
Migration preserves existing sessions and unrelated retained tables. Only new
store hunks were committed; the other chat's original 68 lines remain unstaged.

Validation: 72 focused session/store/agent/selector tests; 47 graph/daemon/floor
checks; final 21 runtime checks after audit wording adjustment. Counts overlap.
The 47-test command exited 0 with a Metal-device atexit warning. Separately,
all 9 new feature tests passed against git-archive HEAD using snapshot source,
confirming the commits do not depend on unrelated dirty production changes.
Ruff checks and staged whitespace checks passed. No full-suite/native/live
provider acceptance, issue closure, push or release claim.

Still required: policy/profile-defined maximum exposure and enforcement on
actual materialization/provider boundaries; mode membership alone cannot prove
blindness. #465 still needs trusted output capture before completion and
protected external access. Coordinate before modifying dirty tool-client,
turn-lifecycle and other production owner files.

## Planner-return boundary continuation

Commit 1f151bb adds default planner-facing tool-return withholding for explicit
nonempty required_modes subsets of reference/sealed. All ordinary output,
handler error text, resolved approval payload and recovery text are withheld;
original decision/effect status remains, with result_withheld and a non-retry
notice. Input args are copied before handlers so handler mutations cannot
inject returned secrets into existing ToolCall/message history. Labels and
materialized provenance remain propagated. Empty required_modes denies before
dispatch, including internal calls. A planner_result.withheld event records
the boundary; empty-set refusal records a policy decision without raw args.

result_recipient=internal is a trusted caller-only path, not a tool argument or
forwarded tool.call RPC field. It requires separate later exposure enforcement;
no public general-purpose permission to reveal content is added. Existing
programmatic-mode behavior is unchanged; programmatic consumers under strict
blind requirements are not claimed fully supported. No name-based extraction
certification, mixed/dual-mode guarantee or provider input-admission claim.

44 focused tests passed in shared checkout; 27 feature/runtime/programmatic
checks passed against git-archive committed source. Ruff and whitespace checks
passed. The other chat's 36-line image verifier baseline remains unstaged.
Next #464: certified projection/provider/source admission and existing-context
limits. #465 output capture, external access gates and #466 persist-before-close
remain open and require coordinated dirty lifecycle ownership.
