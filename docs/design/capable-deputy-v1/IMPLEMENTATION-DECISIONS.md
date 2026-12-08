# Design and architecture decisions

2026-10-05. Recommended direction, not approved runtime changes or a claim of shipped behavior. Supplements session lifecycle and flow-selection specifications. Existing checkout contains concurrent implementation work; this pass edits design files only.

## Product and visual hierarchy

Retain the Warrant identity and paper/charcoal theme. Change the information hierarchy rather than inventing another brand. Primary navigation: Sessions, Outputs, Deputy profiles; Connections and policy administration remain secondary. Active sessions are a working queue, not the durable archive. Ended sessions remain inspectable records linked from outputs/history.

Every active session shows purpose, execution/review state, handling promise and current authority scope. Selection highlight means “viewed”, not “running”. Classification chips use words and categories; status colors remain reserved for allowed/review/denied outcomes. Avoid a green overall “safe” badge.

A result card separates final/draft/partial, sensitivity, source integrity and destination release receipt. The finish surface offers Open output, Review handling and Continue in fresh session. No default “continue the conversation” affordance. Flow details show planned selection/reason, actual operation path, sequence/parallel branches and evidence scope. Formal model names are available in the Security models tab and optionally beside plain-language boundaries.

## Recommended implementation choices

1. Keep deterministic selection authority. Introduce AI recommendations only as typed, untrusted task-suitability proposals before source ingestion. Validate schemas, providers, tools, permissions and exposure requirements independently.
2. Split preferred handling from required maximum exposure. A preference may fall back with explicit disclosure; a promise to withhold data must stop when no compliant path exists. Do not label current best-effort posture selection as a guarantee.
3. Start with immutable artifact versions, conservative labels and exact destination release. Defer automatic label narrowing and broad permanent declassification until reliable derivation/ratification support is established.
4. End on bounded task completion, not every answer or a guessed message count. Persist final/partial results and receipts first. Expire review waits visibly. Keep short follow-up possible within the live bounded task; ended follow-up starts fresh.
5. Separate live context lifetime, grant/resource lifetime and retained-record lifetime. Completion must not revoke reusable profile configuration or erase audit history; it must prevent reuse of closed session authority.
6. Implement serial artifact reuse first. Claim parallel release/conflict guarantees only after shared accounting and concurrency tests exist. A missing required aggregate/conflict safeguard must refuse the affected operation or disclose a restricted supported scope, not imply assurance.
7. Preserve GUI/terminal parity with one daemon-owned contract. Do not maintain classification or release truth in UI state.

Exact idle durations, review expiry, retention and extension limits require workload evidence and policy configuration. Avoid universal hard-coded short timers. Defaults should make session ending normal without silently losing useful work.

## Daemon responsibility changes

Build on existing turn lifecycle, typed artifacts/hash-bound approval payloads, labels, mode selector, ratification and provenance. Existing artifact handlers prepare artifacts/approval payloads; that is not evidence of a durable access-controlled output catalog or complete transfer workflow.

Add or extend conceptual contracts for:

- Session terminal transition with idempotent cancellation, pending-review expiry, resource closure and persisted result identity.
- Artifact storage/versioning with protected discovery, preview/export admission, retention and dependency provenance.
- Destination-bound attach/release with reviewer eligibility, optional attestation, immutable reviewed bytes, policy revision reevaluation and atomic receipt/use consumption.
- Exposure planning with typed recommendation, enforced envelope, visible prerequisite failures and selected-versus-observed records.
- Relevant cross-session disclosure/conflict accounting and paged/batched inspector projections.

A release is a controlled edge within enforcement. It never clears original session labels, copies capabilities or exempts later sends. Avoid calling every label correction a declassification or every approval a release. Confidentiality, integrity, purpose/conflicts and action authority remain distinct.

## Assumptions to rethink

A session-wide “mode” is insufficient for mixed operation history. A single “active security model” field misrepresents conditional checks and formal approximations. A reusable skill is not an authorization grant. An artifact title/thumbnail is not harmless metadata. A sandbox result is not automatically public. A quarantined reader is still an AI exposure boundary. A reviewed artifact is not approved for every recipient. A clean fresh session is not evidence of global conflict independence.

Output guards cannot undo model ingestion. Redaction cannot certify absence of sensitive facts without an authorized review/declassifier. Approval after a source/version/policy change must not act on stale content. Concurrent summaries can defeat disclosure limits unless accounting composes. A decorative flow diagram cannot substitute for recorded materialization evidence.

## Delivery order and verification

First reconcile current mode-selection documentation and add required-exposure semantics, with branch fixtures including missing-tool/fallback cases. Next deliver bounded completion plus durable labeled results without downgrade. Then add exact reviewed transfer and fresh-session admission, including stale/hash/destination/expiry races. Add AI suitability proposals after enforcement exists. Introduce broader parallel composition only with real shared-state acceptance.

Update the HTML concept to demonstrate completion, protected Outputs, exact release and destination admission; current prototype demonstrates workspace switching and explanations only. Native implementation follows daemon contracts. Useful acceptance includes inaccessible metadata, result-save failure, restart during completion/release, two simultaneous consumers of a one-use receipt, unsafe fallback, unauthorized review and preservation of destination restrictions. Syntax checks on prototype code are not runtime security validation.

Coordinate with existing #453/#334 artifact, #456 review, #457 task, #462/#463 session/flow and #447 inspector slices. Implementation owner should reconcile issue scope before adding bounded lifecycle/exposure-contract slices. Do not duplicate the existing roadmap or claim implementation from this design document.
