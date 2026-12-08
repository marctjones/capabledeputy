# Flow selection and artifact boundaries

Design clarification, 2026-10-05. Proposed UX and daemon requirements; not an implementation claim. Companion to SESSION-ARTIFACT-LIFECYCLE.md and SESSION-WORKSPACE.md.

## Overall experience

The main loop becomes choose a deputy profile → start bounded work → inspect handling → review result/action → end session → reuse selected outputs. Sessions preserve temporary context and authority; the Outputs library preserves useful results. A follow-up creates fresh context rather than continuing indefinitely.

The composer shows “Handling: Automatic” and a concise planned exposure statement, such as “Planner receives references; source values withheld.” Details distinguish policy-required, user-requested, model-recommended, daemon-selected and actually observed handling. A completed flow records evidence; a planned flow is not evidence that protection occurred. Multiple steps can use different patterns.

“Use in session” previews the artifact, destination and resulting handling requirements. Classification review is separate from approving an action or changing permanent policy. Retained history is read-only; viewing it is itself subject to information-flow controls.

## Existing selection and documentation gap

The canonical use cases are in docs/llm-flow-patterns.md: raw tainted reasoning, quarantined field extraction, reference routing, code-mediated mechanical processing and sealed processing. Its meta-control section describes deterministic selection and manual preferences, but currently omits the posture-default branch present in src/capabledeputy/mode/dispatcher.py.

Current source precedence is restricted-tier floor → caller force_mode → session prefer_programmatic → configured posture defaults adjusted to achievable tools → legacy confidential/extractor heuristic. Restricted sessions require usable reference/sealed paths and otherwise fail closed. Nonrestricted defaults can fall back to raw-context handling; this remains output-gated but does not guarantee exposure minimization. A configured default is not an enforceable “never show raw” requirement. The design must not present those as equivalent.

## Choosing a flow

| Task needs | Candidate handling | Boundary |
| --- | --- | --- |
| Reason about source prose | Raw tainted context, only where allowed | Planner sees content; downstream egress remains gated |
| A small set of derived facts | Quarantined extraction with approved schema | Reader model sees raw data; planner sees validated projection; schema is not universal semantic safety |
| Route, file or insert a value | References | No raw value in planner; bind only at authorized destination |
| Mechanical calculation/transformation | Code-mediated processing | Audit program/tool effects; do not return protected values into planner context |
| Isolated processing requiring sandbox resources | Sealed processing | Authorize inputs/execution/output boundary; retained labels survive containment |

Choose per operation, based on data dependencies, task suitability, allowed tools, provider/model permissions and output destination. Patterns are not a universal safety ranking: a projection can disclose facts; a reference can route an entire secret to a sink. Less planner exposure does not automatically mean less destination disclosure.

## AI recommendation within deterministic enforcement

Allow the model to propose a typed handling plan using the task, authorized schema/tool descriptions and non-sensitive metadata before reading source content. Example: “Compute totals in sealed processing; return an artifact reference, not rows.” The proposal grants nothing and cannot directly set force_mode, capability state, labels or declassification policy.

The daemon validates the proposal against current policy, task/tool suitability, source/provider exposure constraints and a declared maximum-exposure envelope. It may accept an exposure-reducing plan without new human approval when all operations already fall within standing authority. It records recommendation and selected mode separately. This extends current deterministic selection without moving selection authority into the model.

Once accepted, “source values withheld” is a requirement for that operation, not a best-effort preference. If the required path is unavailable, stop and explain alternatives; never silently expose raw data. A request to widen exposure needs a new deterministic authorization check and human approval where policy requires it. The model cannot widen its own access.

A projection schema/declassifier must be approved independently of this recommendation. AI-generated schemas, programs and free-text requests cannot manufacture authority or claim that output guards make unrestricted model ingestion safe. A quarantined reader is still an AI model receiving sensitive information: provider authorization applies there too.

Access to a source is separate from materializing that source into model context. Recommending less exposure is most useful before the read. After raw content enters a context, changing modes does not erase it; preserve labels and use a fresh planner context for subsequent blind processing. Enforce labels on all artifacts, metadata and later destinations.

## Security-model interaction

These concepts remain inside the security models. An authorized release is a controlled declassification edge, not an escape from enforcement. Pure noninterference forbids high-to-low disclosure; an explicitly permitted release makes the relevant guarantee controlled/intransitive noninterference. A strict compartment cannot claim pure noninterference across a released output.

Dynamic taint remains on the source; capability grants stay session-scoped; ratification and separation-of-duty requirements remain on durable classification changes. Integrity is independent of confidentiality. Reference/sealed outputs preserve their source labels unless a distinct authorized declassifier applies. Hard floors and prohibited flows cannot be bypassed with a generic review button.

Artifacts become explicit, auditable edges between contexts. Examples: sealed calculation → labeled artifact → reviewed redacted derivative → fresh planning session → separately authorized send; reference routing → destination artifact without exposing raw content to planner. This enables useful compositions of existing patterns, rather than requiring a sixth pattern.

Composition still needs cross-session conflict handling and aggregate disclosure budgets. Individually approved summaries can jointly reveal protected facts. Per-session isolation alone does not establish a global Chinese Wall or whole-flow noninterference. Release review must account for applicable conflict and accumulated-disclosure state; missing support must be stated rather than implied.

## Daemon primitives needed or extended

These are conceptual contracts, not proposed live RPC names:

- Bounded session/task lifecycle: deadlines, review suspension/expiry, durable-result-before-completion ordering, cancellation, resource/grant closure and restart-safe terminal states.
- Durable artifact catalog: immutable versions/hash, labels, dependencies/provenance, retention, access-controlled metadata/preview/export and admitted attachment references.
- Review/release transaction: authorized principals/attesters, exact artifact/destination/purpose binding, policy reevaluation, bounded consumption, derived output and auditable receipt. Reuse existing approval/ratification foundations where valid; do not equate their existence with a complete artifact-transfer implementation.
- Exposure plan validation: untrusted proposal, deterministic selection, approved schemas/providers, enforceable maximum exposure, safe tool filtering and no silent widening fallback.
- Cross-session composition checks: relevant conflict/disclosure state and correlated materialized-flow evidence, without merging session grants or labels.

GUI and terminal render and request these operations. Neither becomes the authority for classification, release, lifecycle or flow selection.

## Acceptance additions

Test a useful blind plan, an invalid proposal, missing required tooling, a widening attempt, provider-denied quarantine, an already-exposed context and changed artifact/destination. Verify exposure promises before materialization, destination label admission after release, no scope inheritance, and accurate planned-versus-observed UI. Aggregate/conflict guarantees require actual shared-state tests before claiming support.

## Selection reachability and model-status display

Verified selector branches on 2026-10-05 (source, not end-to-end acceptance):

| Precedence | Matching condition | Selected handling |
| --- | --- | --- |
| 1 | At least one tag exactly at restricted tier | Reference if usable; otherwise sealed if usable; otherwise error. A forced reference/sealed choice must itself be usable; other forced modes are refused. |
| 2 | Caller supplies force_mode, outside preceding floor | Requested mode; dispatch/tool checks still apply |
| 3 | Session prefer_programmatic | Programmatic |
| 4 | Configured posture | Highest-tier default, adjusted by available tooling |
| 5 | No posture and category health, financial or personal, with registered quarantined extractor | Quarantined extraction |
| 6 | Remaining legacy cases | Turn-level labeled context |

Posture fallback is precise: programmatic returns programmatic; desired sealed uses sealed when usable, else references when usable, else extraction when registered, else turn-level. Desired reference tries references, extraction, turn-level. Desired extraction tries extraction, turn-level. Default posture tier mappings for none/sensitive/regulated are turn-level. Consequently a configured posture can replace the legacy confidential-category extraction heuristic rather than augment it. Current extractor checks use registry presence, not a capability-visible usable-extractor test; actual dispatch can still fail. The exact-restricted selector branch must not be described as covering all higher tiers without verifying their separate admission rules.

No mode is unreachable in this selector. But without posture/manual preferences, programmatic is never selected automatically; reference/sealed are reached through restricted handling; extraction needs both the specific legacy category match and registered extractor. Most ordinary unconfigured sessions therefore select turn-level. This is deterministic reachability, not proof that each real task has a working tool path. Add real fixtures for every branch and show unavailable prerequisites rather than making all five modes appear equally automatic.

The session strip should show configured default and current turn selection separately. Information flow details show operation-level paths and historical sequence; concurrent branches get separate request/action identities and status. Show “Mixed handling” rather than collapsing history into the most protective pattern. A mode.selected record is evidence of selection, not evidence of successful materialization/execution. A session can host sequential patterns; concurrent compositions are permitted only through supported orchestrated operations sharing the enforcement chokepoint, not through an assumption that one planner turn has multiple global execution modes. Planner blindness cannot be restored after raw exposure by switching a badge.

The Security models tab exposes formal names without requiring users to memorize them. Persistent summary can optionally show formal names beside ordinary boundary descriptions. Do not provide checkboxes to disable foundational enforcement. Status must distinguish supported mechanism, configured rule, evaluated on operation, not applicable, missing evidence and stale evidence.

The reference monitor/capability checks, label propagation and decision audit are foundational on relevant dispatch/materialization boundaries. Conflict rules apply when configured compartments are relevant; integrity rules apply to pertinent provenance/actions; approval/release checks apply where required; schema declassification applies to extraction; isolation guarantees apply only to evidenced sealed execution. Formal lineages such as Denning, BLP, Biba, Brewer–Nash and Clark–Wilson are descriptions of scoped mechanisms/approximations, not interchangeable selectable whole-system modes or claims that every theorem is enforced on every operation.
