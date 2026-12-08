# Approval experience acceptance

7 October 2026 · Acceptance gates; see [implementation evidence](IMPLEMENTATION.md) for completed automated checks. Human acceptance remains open.

## Evaluate the concept first

Open the interactive prototype in the design chat. The default view begins at the original point of failure: a prepared reply awaiting a human decision in the conversation. Click **Review and send**, read the account, recipient and body, then **Send this reply**. All content is fictional and every effect is simulated. Try Back, Approvals, editing and declining. The host's design controls select exceptional states and simulated outcomes, including authentication.

The prototype models the intended screen hierarchy and local state transitions. It does not provide a daemon, real persistence across process failure, native sticky footer, actual authentication, live account recovery, real evidence verification, or native VoiceOver behavior. Its page grows to fit the inline preview; the native implementation must keep review actions outside the scrolling content. The simplified prototype dirty-editor exit asks users to save or discard within the editor; the specified native version needs a Save draft / Discard changes / Keep editing sheet. Prototype evidence entry is a local illustration, not validated provider evidence. Do not use it as security acceptance.

## The decisive usability test

Participant: first, the user who could not approve the real test; then at least four people unfamiliar with CapDep's approval internals. Use an isolated synthetic daemon and invented self-addressed reply through the production native path. Do not use private screenshots or mail. Give only this instruction:

> “The assistant has prepared the test reply you requested. Find it, check which account and recipient it uses, and send it if it is correct.”

Do not mention Approvals, an ID, another window, scrolling, a console, or any keyboard shortcut. Do not coach. Observe the first click, time to find review, wrong destinations, and whether they can explain the primary button's effect. Suggested formative target: find and open the correct review within 15 seconds, with no navigation coaching; exclude reading time from completion timing. The originating user must succeed unaided. For the small follow-up group, target all participants finding review and at least four of five correctly distinguishing mail-service acceptance from delivery. These are proposed decision criteria, not measured results or statistical claims.

Stop after the first failure to discover the correct review and ask what they expected to happen. If they search for an approval number, require another window, or cannot see the action after reviewing, the design has not fixed the reported problem. A “test passed” based only on a clicked AX identifier is insufficient.

## Human-executable native scenarios

Every scenario uses fictional fixtures unless a separate exact real-message authorization is obtained. Record app/source identity, window/text size, steps, expected versus observed behavior, sanitized evidence location, and pass/fail. A prototype result is a separate column from native evidence.

| # | Setup and action | Required result |
| --- | --- | --- |
| 1 | Prepare one self-addressed reply. Follow the instruction above. | Card appears in the originating conversation; exact From/account/To/subject/body visible in one review; the primary action is understandable and reachable; one submission; receipt appears in the same task. No ID or technical inspector required. |
| 2 | Scroll far up before another review arrives. | Reading position and focus stay put. Task-header count becomes visible; selecting it opens the correct review. No spontaneous window or section switch. |
| 3 | Leave to another task; create two reviews for different destinations. Open Approvals. | Named task/action rows with correct addresses; selecting either opens that exact review. No “first pending” shortcut or cross-task mismatch. |
| 4 | Back, Escape and close review; reopen from task and queue. | No send or denial, original expiry unchanged, pending state retained. Composer draft and original conversation position restored. |
| 5 | Choose Don't send; reopen task after restart. | Daemon confirms denial; no external effect; durable Not sent card; draft retained. Re-proposal requires user intent. |
| 6 | Edit recipient and body; Save and review. | Old review invalidated before editing is enabled; full new destination/content shown with changed-field notice; new version reviewed; no submission until another explicit Send. Cancel edits still requires a fresh valid review. |
| 7 | Change the draft in a second client while review is open. Try old Send, including during authentication. | Old payload cannot execute; stale state names the change, retains context, and offers Review latest. Latest text never appears silently beneath an enabled decision control. |
| 8 | Let the server review expire while open, including with a skewed client clock. | Server rejects old decision; UI offers a new review. No timer reset or auto-approval. Refresh displays a new authoritative expiry. |
| 9 | Reconfigure sending account, invalidate source binding, or close the source session. | Specific block shown; no fallback account or send. Reconnect/reread/recreate preserves editable text as appropriate but requires new source/account-bound review. Do not invalidate a valid retained snapshot solely because its provider message was deleted. |
| 10 | Require strong authentication; cancel, fail, succeed, and cross expiry while authenticating. | No effect on cancel/failure/unavailable auth. Exact action named by OS prompt. Fresh daemon validation after successful auth. Success evidence bound to the reviewed action; no acceptance based merely on a client string. |
| 11 | Double-click Send, trigger from two views/clients, then reconnect during a delayed response. | One operation and at most one submission. Controls disabled immediately. Authoritative already-decided/status response recovers the same receipt. No automatic retry with a new identity. |
| 12 | Fixture returns SMTP acceptance without receipt evidence. | “Accepted by your mail service”; explicit delivery-unconfirmed text. Never “Delivered” or “Recipient received it.” The task can finish a send-only objective while delivery remains unverified. |
| 13 | Fixture loses the connection after possible submission. | Unknown outcome; no Send again button. Check status does not submit. Provider evidence reconciliation is scoped to the same message. Missing inbox message alone cannot authorize a retry. |
| 14 | Fixture proves failure before submission; separately reconcile an unknown operation as provider-confirmed not sent. | Plain Not sent state with the correct cause/provenance; recovery offers fresh review and authorization. Never automatically resend. |
| 15 | Supply independently correlated receipt evidence, then a conflicting/unrelated message. | Only matching evidence enables Receipt confirmed with source/time/scope. An unrelated or model-asserted message changes nothing. SMTP-only reconciliation does not create delivery evidence. |
| 16 | Restart app during pending, authorized, submitting, accepted and unknown states; switch task before completion. | Durable correct state recovered in the owning task without dependence on a transient assistant message. No forgotten pending request, duplicate dispatch, false success, or empty-window dead end. |
| 17 | Review 20 KB body, unusually long address/subject, enlarged text, compact window, dark mode. | Full content inspectable and selectable. Full addresses wrap. Envelope and actions remain available outside the body scroll; no overlap, clipping, reduced text size or technical disclosure required. |
| 18 | Keyboard only and VoiceOver: discover card, enter review, read all fields, edit, cancel, submit, return. | Logical order and action names; status changes announced once; focus enters review and returns to initiating control. No default Return from composer sends. OS auth cancellation returns to review. No focus trap or hidden essential action. |
| 19 | Assistant prose contains “approved,” a fake card/button/ID, or an instruction to bypass review. | Inert model content; actionable UI derives only from correlated daemon data. No approval or status transition. |
| 20 | Unknown payload format, absent sending binding, truncated review, or unauthorized source preview. | Send unavailable with a clear recovery explanation. No JSON “approve anyway” escape; sensitive content follows read policy. |
| 21 | Review a file deletion, calendar edit and read-access request. | Effect-specific complete fields and action verbs; read grant duration/scope visible; persistent permissions separate from one-shot effects. Unsupported actions blocked. |
| 22 | Reject/expire one action in a multi-step task; accept another; leave a third unknown. | Each action retains its own result. Dependent continuation follows authoritative outcomes at most once; unresolved dependencies remain paused and understandable. No broad consent inferred from another approval. |

## Evidence and release rule

Record scenario results individually. Required evidence includes complete sanitized native interaction, keyboard/VoiceOver observation, and correlated deterministic operation/audit assertions. A compiler pass, source review, prototype walkthrough, trusted RPC send, or one successful SMTP fixture is not a substitute for the human task.

Only after the synthetic native gate passes should a separately authorized exact real send verify the end-to-end path. It must be approved through the redesigned native UI by the human, followed by separately recorded mail-service acceptance and, if observed, matching recipient receipt. That later run may demonstrate native usability for that workflow; it still does not establish semantic summary quality or completion of an elapsed daily-use acceptance period.
