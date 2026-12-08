# Coordinated delivery — 2026-10-05

## Current priority reconciliation — 2026-10-07

The user explicitly requested Astra review of immediate priorities, roadmap /
milestone / issue updates, and implementation. Astra reviewed the working tree
and identified the source/edit, exact-envelope and durable-send gaps in the
personal-mail workflow. The canonical sequence is now ROADMAP.md and
docs/implementation-plan.md: milestone #51 / epic #474, #461/#469 then #475–#478;
email-specific live/recovery/daily-use evidence follows in #54/#479. This
supersedes the broad-first ordering recorded historically below.

Moved broad #444–#447/#464 to UX #40 and historical audit remediation #454 to
#44. Scoped exposure and privacy requirements still gate mail acceptance.
Parents #465/#467/#456/#451 remain open. Current SQLite drafts, three-field
review and SMTP-feedback code are partial working-tree foundations, not proof
of full source/thread binding, durable send transaction or native/live acceptance.

Commit `3ca5d9e` owns only ChatContentFormatter.swift,
ChatRichContentViews.swift and ChatContentFormatterTests.swift. It preserves
prose block whitespace and authored numbering without a second block parser.
Focused Swift validation passed 28 tests with one fixture-dependent skip;
offscreen native compact/light and wide/dark fixtures were inspected. Semantic
block layout, full-app accessibility/streaming/history and #469 acceptance
remain open. Existing dirty backend, draft/review UI and other work were not
modified by this slice. The roadmap/docs changes preserve previous edits.

No live-account send or full MVP completion is claimed. The next implementation
slice is #475, coordinated with existing owners before editing dirty mail,
draft-store, daemon-handler, model or EmailDraftsView files.

Reproduce the focused renderer gate from the repository root:

```sh
CLANG_MODULE_CACHE_PATH=/tmp/capdep-mvp-clang-cache SWIFTPM_MODULECACHE_OVERRIDE=/tmp/capdep-mvp-swift-cache swift test --disable-sandbox --package-path apps/macos/CapDep --cache-path /tmp/capdep-mvp-spm-cache --filter 'Chat(ContentFormatter|MarkdownParser|ImageURLResolver|InlineImageIntegration|ImageAttachment)Tests'
```

The existing focused mail suite was rerun after the renderer change: 68 passed
in 1.17s across supervised mail workflow/routing/policy, SMTP, IMAP, triage and
mail-kind tests. This checks current backend foundations, not the missing MVP
source/edit/journal contracts. Tracker updates were re-read and matched: #51
contains #461/#469/#474–#478; #54 contains #479. No issue was closed.

Human authorization verified in the latest turn of **Design Capable Deputy branding**: coordinate both chats' designs, milestones and issues, then begin required exposure semantics and durable labeled results.

## Ownership

- **Plan daily local assistant** owns GitHub reconciliation, `ROADMAP.md`, `docs/implementation-plan.md`, and this coordination record. It is not editing production implementation files in this coordination pass.
- **Design Capable Deputy branding** owns design specifications/prototypes, `src/capabledeputy/mode/dispatcher.py`, focused exposure tests, and a new isolated artifact persistence module/tests. Initial work establishes foundations; it does not claim a wired durable output workflow.
- Coordinate before editing the already modified session store, turn lifecycle, tool client, native UI, or approval handlers. Neither chat stages or commits the other's work.

### Ongoing ownership — admission/runtime slice

Human request in the design chat now authorizes continued implementation with
small regular commits. Working-tree inspection found no existing changes in
`session/model.py`, `daemon/session_handlers.py` or `agent/loop.py`; the design
chat may own those files and new focused tests for #464 admission/runtime wiring.
Check `session/graph.py` and other newly needed files before claiming them.

`session/store.py` already contains this implementation chat's private-DB and
request-history changes. The design chat may add narrowly scoped required-exposure
serialization/schema migration/readback there, preserving those existing hunks.
Stage only its new hunks for its commits, never the entire shared dirty file.
Coordinate any overlapping initialization changes first. Its tests must prove
restart preserves requirements and legacy sessions remain readable, and malformed
required state cannot become unconstrained fallback.

The implementation chat is not concurrently editing production files during
this handoff. It retains ownership of prior dirty request lifecycle, tool client,
security context, settings/image and native UI work. Further output capture in
those files requires a fresh coordinated boundary. Neither chat bulk stages the
worktree or commits the other's accumulated changes/design files.

### Persistence migration agreement

Verified commits `ec7156a` (required selection foundation, #464) and `d50912b`
(immutable labeled store foundation, #465) exist. Design chat reports 35 focused
tests passed; this chat has not independently rerun that suite.

`session/graph.py` was clean at ownership check and may be owned by the design
chat for restrictive new/fork plumbing. The proposed session schema 9→10
migration may add nullable `required_modes` to the same session row and modify
only version/migration/schema/upsert/readback, preserving existing private-DB and
request-history additions. Test actual version-9 upgrade preserving sessions,
capabilities, labels and request history, restart roundtrip, malformed/unknown
values and explicit empty requirements. Forks must not silently discard or widen
an existing requirement. Handling restrictions remain distinct from guarantees
about actual provider/source exposure.

### Required-handling runtime progress — reported by implementation owner

Design chat reports nullable immutable session requirements, `session.new`
parsing, inherited fork requirements, schema 9→10 atomic row persistence, a
pre-model selection gate and an agent-loop reselection gate. Reported checks:
72 focused tests, 47 graph/daemon/floor tests and a final 21 runtime tests after
audit wording correction. These overlapping invocations are not a combined
unique-test count or whole-product gate. One invocation reported a Metal-device
shutdown warning after exit 0. Full source/provider exposure enforcement and
real-daemon/native acceptance remain incomplete; #464 stays open. Store staging
is restricted to new hunks, preserving the original 68-line request-history and
private-permission changes unstaged. The next integration slice must coordinate
tool-client materialization and authoritative output capture before touching
those shared files.

### Tool-result boundary ownership — #464 continuation

Design chat may add narrowly scoped required-handling enforcement in
`tools/client.py` and new focused tests. This implementation chat is not actively
editing that file. Preserve its existing 36-line generated-image verification
changes and stage only new hunks. Other dirty lifecycle/UI files remain outside
this handoff.

Enforcement must precede planner/context/history exposure, including raw output,
error strings, previews, resource links and other derived fields. Mode membership
is not proof that a particular tool result used the required pattern. Unknown
handling fails closed; no model/client assertion of safe output. Preserve source
label/provenance propagation even when the planner receives no content. Redaction
is a transformation, not an automatic declassifier, and cannot undo ingestion.
An already executed tool must not be reported as denied-before-dispatch merely
because result delivery is withheld. Authorized reviewed effect dispatch must
remain separately scoped. Source/provider admission, previous context exposure,
alternate programmatic/tool consumers and retained evidence access remain explicit
boundaries to test or disclose; this slice alone cannot claim full blindness.

### Committed tool-result guard — `1f151bb`

Commit existence verified. Implementation owner reports the default planner-facing
client withholds ordinary results for explicit nonempty reference/sealed-only
requirements, masks handler errors/approval payload/recovery text, and records
`result_withheld` separately while preserving effect decisions and label/lineage
propagation. Empty requirements refuse before dispatch. Handler arguments are
cloned to prevent mutation from leaking source values into model call history.
Trusted internal result recipients remain caller-owned, not a model-facing RPC
option. Original 36-line image-verification changes remain unstaged.

Owner reports 44 focused checks and an independent committed-snapshot 27-test
feature/runtime/programmatic suite passed. These are owner-reported focused gates,
not full native/provider acceptance or a combined unique-test count. Provider
exposure, quarantine/mixed-mode requirements and complete blindness remain
unresolved. #464 remains open; #465–#467 are not completed by this guard.

## Supervised email vertical workflow — 2026-10-06

The human clarified that the goal is interactive email efficiency, not routine
unattended handling, and authorized prioritizing one complete read → summary →
durable draft → exact review → send → receipt workflow. Starlark rules and policy
configuration are part of the delivery, not an afterthought to daemon/GUI edits.

Plan daily local assistant owns mail routing/native mail and approval paths,
policy defaults/regressions and the minimum durable draft/review UI integration.
Design chat was notified; it is not concurrently editing these files. Reuse the
committed #464/#465 foundations without claiming their broader scopes complete.

Policy posture: bounded configured read grants; no repeated first-use read prompt;
local drafting separate from externally materialized drafts; exact send reviewed
by the human. Do not enable relationship/purpose auto-send relaxation for this
workflow. Existing Starlark inspectors must preserve floors and not grant missing
read authority. An unconditional approval tightener needs an explicit trusted
reviewed-dispatch contract to avoid an approval loop; do not bolt it onto current
send execution blindly. Inspect deployed policy separately before altering it;
never overwrite operator configuration or infer a send approval from this work.

Initial #461 slice handles plural email intent, preserves available real mail
tools for inbox follow-ups, hides seeded inbox substitutes when a real mail
provider is registered, and applies the same distinction on surface widening.
Explicit demo requests still permit demo data; unavailable real read authority
does not become a demo or grant. Focused routing and existing Starlark checks are
not live-mail/native acceptance. #461/#465/#467/#456 remain open.

Initial mail slice committed as `c2d5643`; 74 routing/policy/demo tests and 34
loop/streaming tests passed, Ruff checks clean. Explicit supervised-policy tests
exercise the real Starlark loader for shipped purpose and sensitive-egress rules.
No operator config or script has been installed/relaxed, no real account read/send
or mailbox mutation performed, and the running daemon has not been redeployed.
Next: durable reply draft and exact reviewed-envelope execution, with policy
decision/approved-dispatch behavior tested alongside code and UI contracts.

## Active email implementation and validation — 2026-10-07

Implementation chat `01a114de-7028-7933-b862-5e611d637608` owns the bounded email
backend, Swift views and native runner. Preserve the other chat's core-thesis
roadmap additions. Current production work covers source-bound drafts, exact
review, durable send outcomes/reconciliation and non-reused approval identities.
A hostile scripted planner plus independent fake-delivery observer is included
in `tests/test_email_mvp_acceptance.py`: 34 real-socket cases pass, including
forged consent, changed/replayed review, taint, revoked/expired authority,
extractor/planner input captures and legitimate exact-reviewed success.

The first complete native **background** run passed at
`/tmp/capdep-email-mvp-gui-run15/result.json`: 82 foreground checks, no keyboard
or mouse events, no app activation, native defer/deny/approve, exact saved
subject/body and one fake SMTP invocation across daemon restart. Final accepted,
unknown/reconciliation and failure reruns are ongoing after review fixes.
Current serialized runs write `/tmp/capdep-email-mvp-gui-unknown-v2`,
`/tmp/capdep-email-mvp-gui-accepted-v2`, and `/tmp/capdep-email-mvp-gui-failed-v2`.
The unknown-v2 run has passed native body editing, save and exact-review assertions;
the earlier `*-verified` failures were a driver assumption that NSTextView exposes
`AXEnabled` like a button. Idempotent value edits now validate their actual value.
Unknown-v2 passed all seven workflow/receipt steps but reconciliation failed
because two background panels shared the same native title, making System Events
resolve window references ambiguously. The test host now uses `Verify Previous
Submission` for that panel; `/tmp/capdep-email-mvp-gui-unknown-v3` is queued after
accepted-v2 and failed-v2. No verification/approval assertion was weakened.
Tracker updates remain pending; this implementation chat has not closed any
MVP issue or milestone. Independent full-suite/parity evidence and reconciliation
are recorded by the research chat in `docs/supervised-email-mvp-evidence-2026-10-07.md`.

Final native results are now PASS: accepted-v2 (92 foreground checks), failed-v2
(91), unknown-v3 (110), including explicit provider verification without retry.
An additional `/tmp/capdep-email-mvp-gui-reopen-final` run now checks a real app
restart and persisted transcript/receipt rendering; DEBUG setup selects an
authorized daemon-listed session through the production `focusSession` method,
then all assertions/actions use native Accessibility. It never changes OS focus.

**Latest local-model evidence supersedes the initial failure:**
`/tmp/capdep-email-local-model-8b-rerun.json` records PASS in 65.06 seconds with
the actual cached Qwen3-8B-4bit-mlx, synthetic mailbox and fake SMTP. A bounded
daemon correction uses the trusted latest user request to remove unrequested
date/query/folder filters for neutral recent-mail requests; explicit requested
filters remain intact. The shipped GUI lane is a blank source-bound draft then
human edit. Supplemental tool-less AI composition is recorded separately, never
used as shipped content. The initial invented-date/attachment failure is retained
in `/tmp/capdep-email-local-model-8b-unsandboxed.json`; the rerun is one corpus,
not generalized quality, live-account or daily-driver promotion. Thirty focused
scope tests passed and the later mail/SMTP regression aggregate passed 66 tests.
Production views/actions are hosted in DEBUG nonactivating panels; ordinary
window activation and real provider delivery are not claimed. No real account
has been read or sent through. Current edits remain in the shared worktree;
do not bulk stage pre-existing unrelated changes. Full-tree Pyright still has
nine pre-existing errors in daily-driver/required-exposure tests, and formatting
still flags the pre-existing daily-driver test file. No push/release claim.

## Shared constraints

- Preferred handling is distinct from required maximum exposure. A mandatory withholding requirement stops rather than silently falling back to raw planner exposure.
- Immutable retained outputs initially inherit conservative labels and provenance. Persistence is not declassification, release, or transferable authority.
- Exact reviewed release is a subsequent explicit transaction. Starting a fresh session is not a label-laundering mechanism.
- Preserve current inspectors and provider-neutral MCP contracts. GUI and terminal consume daemon-owned facts; prototype/build/focused tests do not establish daily-driver acceptance.

## Tracker reconciliation

- #464 — Required maximum exposure, separate from preferred flow. P1, NOW milestone #51. Initial selector contract is not complete ingress/session enforcement.
- #465 — Immutable conservatively labeled durable outputs and protected discovery/access. P1, production UX milestone #40. Initial isolated persistence module is not a public output catalog or wired workflow.
- #466 — Bounded completion: persist before ending; close active authority; expire review without consent. P1, production UX #40; depends on #465.
- #467 — Exact reviewed release/effect transaction, including complete email envelope and supported recovery from direct-send denial. P1, production UX #40; depends on durable versions, coordinates #456/#449 and future #367.

Order: #464 and #465 foundations → daemon admission/materialization/output wiring → #466 bounded completion → #467 exact release. Native #453/#457/#462/#463 renders daemon facts; #451/#452 owns repeatable and operational acceptance. Preserve existing issue scope; none is closed by this reconciliation.

## Implementation evidence boundary

Design chat reports an initial `select_mode(required_modes=...)` check and internal `artifact_store.py` module with focused tests. These are reported foundations, not independently verified here. They are not yet connected to session admission/turn completion and expose no public catalog/release API. Keep #464/#465 open through wiring and required acceptance; do not infer automatic task completion or reviewed release.

## Final selected MVP validation — 2026-10-07

Additional native accepted run `/tmp/capdep-email-mvp-gui-reopen-v2/result.json`
passed with 97 foreground checks, including an actual test-app restart and
persisted transcript/source-session receipt, one fake SMTP call total. No OS
activation or keyboard/mouse events. Backend frozen patch was applied to a fresh
HEAD09e235e archive and its mail_summary.py, test_supervised_mail_workflow.py and
test-email-mvp-local-model.py all match current corrected files byte-for-byte.
Selected frontend plus backend Swift snapshot validation is running before
scoped staging. Canonical model evidence/docs/#479 follow-up is owned by the
verification chat; do not duplicate.

Production/native scoped commits are complete: `72a146e` backend and `b5c92ac`
native UI/background tests. Git index is empty; verification chat may now stage
its doc-only model evidence follow-up. The selected HEAD+backend+frontend clean
snapshot passed Swift tests (71 executed, one skipped, zero failures), proving
no build dependency on excluded inspector/image edits. Latest accepted native
app-restart run PASS97 is being archived by root in evidence/reopen.

Root evidence commit `724f332` archives the additional app-restart PASS97 in
`docs/evidence/email-mvp-2026-10-07/reopen/`. All root staging is now finished;
index is empty. No further root code changes or GUI runs remain active. Latest
local8B correction is included in72a146e (byte comparison verified). Native
background total: 92+91+110+97 =390 foreground checks across four passing runs.
Final root response will state bounded synthetic validation, preserving live
provider/daily-use acceptance in#479.
