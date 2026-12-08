# Task-centered approval implementation

7 October 2026. Implemented in the local working tree. This is not a release or human-acceptance claim.

## Tracker

Existing milestones were reused and updated: [CapDepMac production UX](https://github.com/marctjones/capabledeputy/milestone/40) and [email daily-use acceptance](https://github.com/marctjones/capabledeputy/milestone/54). Parents #456 and #479 link the approved design and its implementation work.

- [#497](https://github.com/marctjones/capabledeputy/issues/497): durable daemon review lifecycle and editing.
- [#498](https://github.com/marctjones/capabledeputy/issues/498): conversation review and receipts.
- [#499](https://github.com/marctjones/capabledeputy/issues/499): daemon-owned native authentication.
- [#500](https://github.com/marctjones/capabledeputy/issues/500): unaided native acceptance.
- [#501](https://github.com/marctjones/capabledeputy/issues/501): correlated recipient-receipt evidence.
- [#502](https://github.com/marctjones/capabledeputy/issues/502): effect-specific non-email reviews and dependent task outcomes.

## Implemented behavior

Named cards and a visible review count expose pending replies in the conversation. Explicit review opens in the main window. Incoming reviews do not open a separate window or move the user to another task. Queue, menu, notification and inspector entry points select an exact review. Sender, account, recipient and subject remain outside the body scroll, together with a separate fixed decision area. Unsupported or incomplete email envelopes cannot enable Send. Return is not a Send shortcut.

Back leaves the review pending. Don't send denies it and retains the draft. Entering Edit first withdraws the old approval in the daemon. Saving prepares a fresh version-bound review. Unsaved fields remain in the app model when the window closes; they are not persisted across app termination. Back/Escape from dirty editing offers Save draft, Discard changes or Keep editing. Closing the window retains the edits for reopening rather than showing that dialog.

Daemon review history is stored privately beside the state database. App restart reconnects to pending reviews. Daemon restart retains their snapshots but expires pending consent, requiring explicit fresh review. Approved reviews are joined to the durable email journal. Recovery never resumes dispatch; interrupted submissions remain unknown. An approved review with missing operation evidence becomes a reconcilable unknown operation. A proven stop before dispatch is recorded as not submitted without erasing the approval decision.

Duplicate decisions are serialized while consent is pending; a decided review returns its recorded decision. The operation journal still prevents multiple submissions even for distinct approvals of the same draft version. Task cards distinguish denial, expiry, changed content, pre-submission failure, SMTP acceptance and unknown outcome. SMTP acceptance never implies recipient delivery. Provider reconciliation uses the existing operator-confirmed evidence contract and does not send again.

## Required native authentication

Required authentication is now requested by the daemon through an operator-installed, hash-pinned native helper. A client `touch_id` marker is insufficient. Each invocation receives a new nonce and a digest of the exact review, and the daemon accepts only that invocation's matching response. Review state, expiry and email bindings are checked again after authentication. Cancellation, unavailable authentication, changed helper and replay fail closed.

The helper uses macOS device-owner authentication, including the fallback permitted by that OS policy. It does not promise biometric-only assurance or protection against an attacker who can replace the same-user daemon and its trusted configuration. Installation is a filesystem operator action; no RPC installs a helper or lowers this boundary. `settings.update` requires operator authorization.

Build and enroll the trusted helper explicitly:

```sh
swift build --package-path apps/macos/CapDep --product CapDepApprovalAuth
.venv/bin/python scripts/install-native-approval-auth.py apps/macos/CapDep/.build/debug/CapDepApprovalAuth
```

The installer copies the executable into the user configuration directory and writes private `approval-auth.json` with its SHA-256. Reinstall after a verified helper update. Installation does not enable or disable authentication policy. This task did not enroll a helper into the user's real configuration. Until configured, required authentication fails with a setup explanation. Actual OS authentication success/cancellation remains a supervised native acceptance step.

## Validation

- 282 backend tests passed across approval, email, authorization, lifecycle and native-helper suites. They exercise exact payloads, stale content/account/source, competing decisions, edit withdrawal, restart, unknown outcomes, replay rejection and one SMTP submission.
- 28 additional lifecycle, live TUI and client-parity tests passed. Their process exited successfully; the sandbox emitted a Metal-device cleanup warning after pytest completed.
- Swift tests: 88 executed, one existing fixture skip, zero failures. Native helper and app targets compiled.
- Full Pyright: zero errors. Ruff and formatting pass for the changed files. Full-tree Ruff/formatting remain blocked by pre-existing findings in `scripts/native-chat-test-daemon.py` and `scripts/test-native-chat-ux.py`; those unrelated files were preserved.
- Native synthetic failure-before-submission flow passed on the final code, including changed-field notices and restart with no resend.
- Native synthetic unknown-outcome flow passed with 108 background accessibility checks: uncertain status, daemon/app restart, explicit provider reconciliation, and no retry or second submission.
- Native synthetic accepted flow passed: exact reviewed fields, Back, edit/review, decline/fresh review, one fake SMTP submission, same-task receipt, daemon restart and app restart with no resend. The driver recorded 82 background accessibility checks and no keyboard/mouse events.

Sanitized results and per-run build identities are in `native-evidence/`. Accepted and unknown runs preceded the additive source-metadata, changed-field and badge refinements; the failure-before-submission run covers the final code. `implementation-manifest.json` records the final implementation file hashes. The original prototype evidence remains in `VERIFICATION.md`; it is separate from native results. No real email was sent by these tests, and no real account was read.

## Remaining acceptance and extensions

#500 remains open for the originating user's unaided discovery and approval, keyboard and VoiceOver observations, focus restoration, compact/enlarged/dark native layout, task switching while streaming, and long-content review. Accessibility automation does not establish those results. #499 also needs genuine OS authentication validation and installed-helper packaging review. The existing native UI has not been declared release-ready.

The Original message disclosure loads retained sender, subject, capture time and body through the authorized source read path. A changed reply address is called out near To; changes since the preceding review are named. Conversation rows show pending-review counts. Native validation of the new in-task reconciliation form remains separate from the tested existing provider-evidence form.

Correlated recipient receipt evidence and effect-specific non-email/dependent-task behavior are tracked separately in #501 and #502. The conversation view fails closed for unsupported effects. Existing specialized operator surfaces remain available. No delivery evidence or automatic task continuation was invented to fill those gaps.
