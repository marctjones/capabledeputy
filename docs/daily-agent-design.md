# Practical Daily-Use Agent Design

**Status:** active delivery design, refreshed 2026-10-07. This document
supersedes optimistic historical descriptions of a "Google connection" as an
account-readiness claim. A configured credential is not a completed workflow.

## Product promise

CapableDeputy is a local, daily executive assistant whose model can propose
and summarize but never authorize an effect. The daemon is the trusted
reference monitor: every tool call, label transition, capability use,
declassification, approval, standing grant, policy decision, and audit record
passes through daemon-owned code.

The practical default is local MLX inference with the 8B daily profile. All
personal content stays local unless a deterministic policy allows a specific
egress. Draft-first is the usability default; it is not a substitute for an
authorization decision.

## Core-thesis workflow delivery — 2026-10-07

**Bounded email foundations are complete:** #474 and children #461/#469/#475–#478
remain closed for their recorded daemon, hostile-planner and synthetic native
scope. See [the verification record](supervised-email-mvp-evidence-2026-10-07.md).
Task-centered approval #497–#499 is implemented in the local working tree with
synthetic accepted, failed-before-submission and unknown/restart evidence, but
integration and unaided native acceptance #500 remain open. See
[the implementation record](design/approval-experience-20261007/IMPLEMENTATION.md).

The originating live-verification chat reported one self-addressed reply accepted
by SMTP and separately confirmed in the inbox; the original UI needed assistance.
That report is not an independently repeated test here or acceptance of the new
UI. Further send authorization was revoked. The corrected local 8B fixed corpus
passed, but broader factual quality, host-resource reliability and seven-day use
remain #479/#506/#507. Required native-auth helper enrollment and genuine OS
success/cancel are still unverified. A running app/daemon's current source identity
must be established through #503/#504; no daily-driver or release claim follows.

The current delivery sequence demonstrates useful completion and independently
bounded effects when the planner follows malicious instructions. CapDep owns
application-level authority, source labels/provenance, information-flow and
exact release decisions. Podman/VM providers supply lower-level isolation;
containment never declassifies output. Claims remain conditional on trusted
labels/policy, mediated paths and verified substrate contracts.

| Order | Milestone and usable outcome | Exit evidence / issues |
|---|---|---|
| Completed foundation | [#51 supervised personal email](https://github.com/marctjones/capabledeputy/milestone/51) | #474, #461/#469 and #475–#478 closed for bounded source/edit/review/operation and synthetic daemon/native scope. Preserve that scope. |
| 1 — Now | [#57 usable email review on a reproducible build](https://github.com/marctjones/capabledeputy/milestone/57) | #503 integrate and identify the build; #504 running app/daemon identity; #508 email readiness; #505 saved edits/normal-quit protection; #497–#499 task-centered review/auth; #500 unaided native acceptance. |
| 2 — Reliable repetition | [#54 reliable daily email](https://github.com/marctjones/capabledeputy/milestone/54) | #506 deterministic summary coverage; #507 host-pressure diagnosis/recovery; #479 factual quality, recovery, scoped provider evidence and seven supervised days. |
| Alongside each increment | [#55 bounded authority and information-flow evidence](https://github.com/marctjones/capabledeputy/milestone/55) | #486/#480–#485 and #464. Relevant floors and actual effect/exposure observations gate the supported workflow; broad-program completion is not a blanket prerequisite for every UX improvement. |
| 3A — Useful local output | [#56 confidential documents](https://github.com/marctjones/capabledeputy/milestone/56) | #487 invoice totals CSV/table with protected exact versions (#465), persist-before-complete and restart/save-failure handling (#466). Accept this local outcome independently. |
| 3B — Exact approved routing | [#56 approved document routing](https://github.com/marctjones/capabledeputy/milestone/56) | #488/#467 exact artifact/destination/purpose review, observed opaque-handle withholding and effect-specific recovery. |
| 4 — Read-first breadth | [#52 retrieval and briefings](https://github.com/marctjones/capabledeputy/milestone/52) | #490 local/document retrieval, then #491 inbox/calendar preparation and #492 independent Drive lane. Add one accepted source/provider at a time. |

Reusable #481 is an early child of broad #451/#347; those parents stay in #44.
Closed assurance #264–#270 retain their historical scope. New follow-ups demand
stronger end-to-end evidence rather than reopen completed foundations. Planning
#370 compares equivalent **complete policy state**, including authority, purpose,
time, prior use and approvals; a fixed effect/destination/label triple alone
cannot imply invariance under state-changing reordering. #484/#481 work now
without requiring #366 Plan Ledger or #368 parallel execution.

Every accepted workflow records exact revision/working-tree patch identity,
configuration, fixture and lane, legitimate outcome, actual destination effects,
observed planner/provider exposure, decisions/audit correlation, approval cost,
recovery and limitations. Distinguish component, hermetic real-daemon, native UI,
live substrate, real provider and operational evidence. A DENY log alone is not
proof the effect did not happen; a selected mode is not proof of blindness.
A schema limits shape; reviewed release semantics govern permitted content.

#463 delivers a small source/exposure/destination/restriction/recovery explanation
slice early. Broad workspace/media/vision/planning/integration expansion follows
bounded workflow needs. Local-model measurements are scoped to those workflows;
quality never grants authority. No release date, Windows client or packaging
work is introduced. Default tests use synthetic data and controlled destinations;
tracker issues grant no live send or mutation authority.

#485 verifies the existing Podman adapter rather than reinventing isolation.
Only verified egress-free regions with bounded inputs and disposable storage may
claim reversibility by disposal. Persistent writable mounts and network effects
need separate declarations/gates. The 2026-10-07 focused check had 65 passes and
two live Podman failures; `podman info` confirmed an unreachable Linux runtime.
Live containment remains unverified in that environment.

The outcome sequence above is the active delivery order. Supporting versioned
milestones retain their scopes; their version numbers are not delivery dates.
Historical implementation notes below do not reopen completed foundations.

## Daily workflows and honest readiness

| Workflow | Current state | Required completion evidence | Authority for external effects |
|---|---|---|---|
| Inbox triage | Bounded source-linked IMAP workflow #461/#478 is complete; corrected 8B fixed-corpus run passed. Generalized factual quality and repeated-use reliability are unproven. | #508 truthful readiness, #506 deterministic coverage/source facts, #507 runtime recovery and #479 broader quality/provider/seven-day evidence. A configured credential is not readiness. | Reading follows source/flow policy; archive/mark-read need their declared mutation decision; send is approval-gated. |
| Calendar planning | Google Workspace MCP registers Calendar reads as `CALENDAR_READ`; the native calendar remains an in-memory deterministic demo. | Exact read-only OAuth posture plus real-provider read, proposed mutation, cancel, and recovery evidence. | Create/modify/delete/respond require approval unless an exact bounded standing authorization matches. |
| Drive/document work | Google Workspace MCP registers Drive reads as `CLOUD_FILE_READ`; source labels and strict tool mappings are present. | Exact read-only OAuth posture, reference-handle routing, and read/write acceptance tests. | Drive mutations and sharing are effect-gated; sharing/egress defaults to approval. |
| Protected local document output | Immutable storage/exposure foundations exist; no completed general protected-output workflow is claimed. | #487 useful local invoice CSV/table with #465/#466 exact protected persistence and restart/save-failure behavior; #488/#467 separately reviewed routing later. | Read and retained-output access are policy-gated; persistence never declassifies content or authorizes routing. |
| Research briefing | Local files and web read paths are available. | Real workflow evidence for citations, taint propagation, safe drafting, and egress refusal. | Read-only by default; external fetch/egress is destination- and label-gated. |
| Email drafting and sending | Bounded #475–#478 source/account/thread binding, versioned edits, exact review and durable claims/uncertainty are complete. Redesigned #497–#499 task review is locally implemented with synthetic evidence; integration and human/native acceptance remain open. | #503 integrated build, #504 identity, #505 quit-safe edits, #508 readiness, #500 unaided native/required OS-auth acceptance; #479 repeated-use evidence. Reported assisted live send/receipt does not establish the redesigned UI. | Explicit human review for this supervised personal-mail MVP; daemon policy and eligible exact release govern dispatch. No model/pattern auto-approval or blanket floor override. |
| GitHub work | Curated integration exists but account readiness is not yet proven. | Least-privilege PAT or OAuth setup, visible scope/readiness, and read/mutation acceptance tests. | Repository mutations, comments, PR actions, and token-scoped effects are individually gated. |

## Mandatory boundaries

1. `decide()` remains the deterministic, always-invoked chokepoint. Model
   confidence, prompt text, and model-selected tools are never authority.
2. The five flow patterns remain available: tainted context, quarantined
   extraction, reference handles, programmatic processing, and sealed
   execution. The deterministic mode selector chooses the minimum permitted
   exposure; restricted data requires handles or sealed execution and otherwise
   fails closed.
3. Sandboxing is containment and reversibility, not declassification. Sandbox
   outputs retain labels until a certified declassifier or one-shot human path
   applies.
4. Every real external or irreversible effect has exactly one authorization
   path: focused human approval, a bounded/revocable capability or standing
   grant, or a human-reviewed deterministic policy rule. Hard denials are not
   bypassed by ordinary approval.
5. Starlark is an optional, sandboxed decision-inspector escape hatch for
   operator-authored computational predicates. It has no I/O or ambient
   authority and its result is clamped by the engine's hard floors, capability
   bounds, and policy envelope; it does not write audit records or grant
   authority itself.

## Ownership split

The daemon owns credentials, source labels, flow-mode selection, capabilities,
policy and Starlark loading, approvals, standing grants, exact effect dispatch,
audit/provenance, recovery, and connector health. GUI, CLI, and TUI are
untrusted clients: they render authoritative daemon state, collect focused
human approval, and relay requests. They must not decide or execute effects
locally.

## Delivery sequence and exit criteria

1. **Usable native email (#57):** integrate #497–#499 via #503, expose running
   identity #504 and email readiness #508, retain edits with explicit Save draft
   and normal-quit handling #505, then satisfy unaided native acceptance #500.
   Demonstrate on invented mail/fake SMTP, including required genuine OS-auth
   success/cancel. Completed #51 and #319/#331–#333 remain foundations.
2. **Reliable daily email (#54):** #506 deterministic coverage and admitted source
   links, #507 host-pressure diagnosis/recovery, early #495 effective-profile/
   truncation evidence, then #479 factual/usefulness cases, expanded recovery,
   scoped provider evidence and seven supervised days. Record edits, unnecessary
   approvals, blocked legitimate work, latency and recovery effort. SMTP acceptance
   and recipient receipt remain distinct; unknown submission never auto-replays.
3. **Protected local output (#56 stage A):** #487 invoice totals with #465
   immutable labeled versions, protected discovery/content, and #466 persistence
   before completion plus explicit save-failure/restart/authority-closure states.
   A useful local result is independently acceptable without external routing.
4. **Exact approved routing (#56 stage B):** #488/#467 binds exact artifact,
   destination, purpose and bounded authority; observe withholding and actual
   effects. No source-session label laundering or implicit cross-session grants.
5. **Read-first breadth (#52):** #490 local/document retrieval, then #491
   inbox/calendar preparation and #492 independent Drive acceptance. #325/#328
   support least-privilege setup, with #448–#450 acceptance. Calendar/Drive/GitHub,
   reply-all, attachments, multiple accounts and business release are separate
   from the accepted personal-email lane. Write-scoped credentials are not a
   read-only-ready claim.
6. **Supporting design and full-product acceptance:** #40 native UX supports each
   increment. Model work moves from observability/resources to #493 context,
   #494 native interfaces/#495 explicit settings and #496 held-out comparisons;
   the 8B baseline is not an evidence-based winner. Sequential #366/#370 planning
   precedes cross-session/parallel work. #44/#346/#451/#452/#349 consumes scoped
   workflow evidence and retains full-product gates; v1.0 stays unscheduled.

#55 core evidence runs alongside each stage. Relevant #454 retention/privacy and
#464 exposure constraints apply before real-data use; broad parent completion
does not block every bounded UX slice. Default tests use controlled effects and
tracker items grant no real-send authority. The earlier live-send authorization
was revoked. Normal-quit edit protection does not claim force-kill recovery.
Distribution #43 remains deferred. SwiftUI/AppKit is macOS-only.

Use `scripts/test-capdep.sh core` for deterministic checks and
`scripts/test-capdep.sh live` for an intentional host-owned daemon and GUI
parity smoke. Live tests may use local credentials for read-only readiness but
must never perform unattended account mutations.

For the credential-gated Gmail, Calendar, and Drive read slice, run
`CAPDEP_GOOGLE_WORKSPACE_LIVE=1 .venv/bin/python
scripts/verify-google-workspace-read-only.py`. It proves exact read-only
credential posture, denied reads without the corresponding session capability,
bounded allowed reads, label/provenance propagation, and audit-output
minimization without rendering account content. It is evidence for the
read-only terminal path; GUI cancellation/recovery and mutation authorization
remain separate acceptance work.
