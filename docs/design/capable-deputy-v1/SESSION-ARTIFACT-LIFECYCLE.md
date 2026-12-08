# Bounded sessions and durable outputs

Design proposal, 2026-10-05. Extends SESSION-WORKSPACE.md. This document specifies future UX and acceptance requirements; it does not assert that automatic session completion, an artifact library, or cross-session release is implemented.

## Product model

A session is a temporary compartment for interactive work. A task produces a bounded outcome. An artifact is a named, versioned output that can remain useful after that session ends. A deputy profile and its skills preserve reusable configuration and procedures, rather than carrying an old conversation forward.

Default completion is: save the result, show its handling requirements, end active work. Session completion closes active authority and resources through the daemon; retained records and artifacts remain subject to their own retention and access rules. Ending a session does not delete evidence, clear its labels, or make its outputs public.

## Session lifecycle

| State | User sees | Required behavior |
| --- | --- | --- |
| Working | Task, elapsed time, stop control | Bounded task budget; independent of which session is currently viewed |
| Waiting for review | Exact proposed action and review deadline | Suspend execution; no automatic approval; retain the proposed artifact |
| Ready to finish | Final outputs and unresolved items | Persist output versions and provenance before completing |
| Ended | Result cards and read-only activity record | No active task or reusable session authority; start follow-up in a fresh session |
| Interrupted or expired | Saved partial output and explicit reason | Distinguish partial from final; cancel or expire pending requests deterministically |

Completion follows the task outcome, not an arbitrary chat-message count. An interactive follow-up can extend the bounded task while it is active. Once ended, “Continue with these outputs” starts a new session and asks the daemon to admit selected artifacts; it does not revive old permissions. A failure to save an output must be visible and must not be reported as successful completion.

Waiting for approval is distinct from task completion. An approved action resumes only its still-valid bounded workflow. A decision arriving after expiry cannot resurrect an ended task. At idle expiry, warn with an accessible countdown and offer a bounded extension; save partial work and end without treating silence as consent. Exact default budgets and retention durations remain configurable product decisions.

## Artifact library and result cards

Use the existing paper/charcoal theme, strong output titles and small factual label chips. Session rail cards show “Ended · 2 outputs” or “Waiting · 1 review”. A separate Outputs view lets users find durable results across completed sessions without reopening the sessions.

An output card shows:

- Title, type, version, originating session/task and creation time.
- Result state: draft, final or partial. This is separate from classification and authorization.
- Sensitivity and categories, source trust/integrity, and “Why these labels?” provenance.
- Actions: Open, Save/export, Review handling, Use in session, Create revised version.
- Destination-specific review state where applicable; avoid a global “Approved” badge.

Opening a preview, exporting a file, listing a confidential title and attaching content are all information flows. The daemon must authorize each relevant exposure; a global library cannot reveal protected titles or previews simply because it has indexed them. Search, thumbnails, clipboard and notifications follow the same handling rules. Artifacts that contain executable scripts remain data until a separately authorized sandbox execution.

## Label inheritance and review

Artifacts start with the source session's applicable sensitivity, categories and integrity labels. When reliable daemon-owned derivation evidence supports a narrower source dependency, the engine may compute more precise labels. Without that evidence, inherit the conservative session label set. An LLM's assertion that a summary is harmless is not derivation evidence or authorization.

“Review handling” opens the exact version and separates these choices:

| Choice | Meaning |
| --- | --- |
| Increase protection | Request a higher classification or additional category |
| Correct classification | Request correction of a demonstrably inaccurate label with reason and authorized ratification |
| Create a redacted copy | Produce a new derivative for review, preserving the original |
| Release to a destination | Request a bounded exception for this exact version, purpose and destination |

Sensitivity is not a substitute for source integrity. Redacting confidential facts does not establish that untrusted instructions are trustworthy. Lowering confidentiality never clears unrelated labels, conflict restrictions or tool permission requirements.

Routine transfer should favor a scoped release over broad permanent declassification. A permanent label correction or policy change follows the applicable ratification process, including dual control where required. A review click proposes or attests to a decision; only an authorized principal and the deterministic engine can apply it. Structural denials remain denials unless the governing mechanism explicitly permits the requested change.

## Cross-session flow

1. Select an artifact and choose “Use in session”.
2. Select the destination session; show its identity, purpose, handling model and relevant access limits.
3. The daemon evaluates the exact version and proposed exposure. An allowed transfer proceeds with a receipt. A reviewable restriction opens exact review. A prohibited transfer explains the restriction and available alternatives.
4. Review shows the source classification, exact content or authorized inspection surface, proposed destination, purpose, remaining restrictions and expiry/use limit. Offer redact, deny or defer as appropriate; do not frame every denial as overridable.
5. Authorized release admits only the reviewed content or derived projection. The destination receives its applicable effective labels and provenance. The source session and original artifact remain unchanged.

A receipt binds the artifact identifier/version/hash, source, authorized reviewer, applicable policy decision, destination, purpose, exposure mode and bounded validity/use. Changing content, destination or relevant policy state requires reevaluation. Do not copy the source's grants or other approvals. A receipt records an authorized transfer; it is not general permission to resend, export or publish that output.

Example: an HR session produces a confidential compensation analysis. The user creates a summary with names and individual figures removed, reviews that exact version, and requests its release into a meeting-preparation session. If policy allows this reviewer and release, the meeting session receives the reviewed summary under its effective handling requirements. It receives neither the HR source data nor HR access. A later email send is a separate action with its own destination check.

## Existing foundations and delivery boundary

`src/capabledeputy/artifacts.py` already defines typed review artifacts, labels, canonical hashes and destination-bound approval payloads. `src/capabledeputy/policy/ratification.py` defines authorized human ratification of labels/profiles/rules, including single-authorized and dual-control policy. These are foundations, not evidence of the complete lifecycle or library described here.

Coordinate lifecycle presentation with #457; safe artifact lookup/library with #453 and #334; exact release review with #456; session summaries and flow receipts with #462/#463 under #447. Implementation should decide whether a separate bounded lifecycle issue is needed after checking existing scope. The design chat does not mutate the concurrently maintained issue sequence or runtime.

## Acceptance requirements

- A completed task saves final versions before ending; save failures and partial results are explicit.
- Ending revokes/closes active session resources and authority according to daemon lifecycle; retained records cannot execute tasks or revive old approvals.
- Switching sessions never merges labels, context, grants, pending reviews or output selections.
- Protected artifact content and metadata cannot leak through library search, preview, clipboard, notifications or export.
- Insufficient derivation evidence defaults to conservative labels; client/LLM relabeling has no policy effect.
- Reviewed transfers bind exact content and destination; edits, expiry, consumption and policy changes cause correct reevaluation.
- A release leaves the source unchanged, preserves unrelated destination restrictions, and does not authorize a later consequential action.
- Unauthorized reviewers, missing required attesters and structurally prohibited flows fail closed with understandable UI.
- Restart/disconnection exposes uncertain or interrupted state and never silently resumes execution.
- Native keyboard/VoiceOver behavior communicates result state, handling requirements and destination without relying on color.
