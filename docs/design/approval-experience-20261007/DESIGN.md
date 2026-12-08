# Approval as part of the task

Approved design · 7 October 2026 · **Email workflow implemented locally; acceptance in progress**

See [implementation and validation](IMPLEMENTATION.md) for the current scope, evidence and remaining gates.

## Decision

Keep the decision, the reviewed content, and the result in the task that produced them. A pending action becomes a persistent, application-rendered card in the conversation. **Review and send** expands that card into a focused review occupying the same task window. **Send this reply** authorizes and submits the exact displayed reply. The review becomes a durable receipt without opening another window or sending the user to another section.

This replaces the separate approval-window journey. Changing “Approve” to “Send” alone does not fix discovery, context loss, hidden controls, or the split between approval and execution history.

The local interactive concept is `approval-task-review.html`. Every identity and message is invented. Controls only change local demonstration state; they cannot contact CapDep or an email service. The prototype illustrates the proposed interactions, not native accessibility, enforcement, or delivery behavior. `ACCEPTANCE.md` defines the human and contract acceptance gate.

## What was verified

Reviewed the current dirty checkout at HEAD `7e86d3b`, not just the handoffs. The accompanying source manifest fingerprints the inspected files; this is not the identity of a running app build. No application code, daemon settings, credentials, models, or real account data was changed or exercised in this design session.

| Current evidence | Consequence for this design |
| --- | --- |
| `ChatView.swift`: global pending count opens the first pending approval; turn banner prints numeric IDs and opens `approval-card`. Inspector also offers ID-based buttons. | The originating task needs its own named, exact action. A global count must route to a queue, never silently select a possibly unrelated first action. |
| `CapDepAppModel.swift`: `presentApprovalPromptIfNeeded` selects Approvals and sets a separate approval window; `CapDepMacApp.swift` declares a minimum 640×520 window. | New approvals must not steal focus, change section, or spawn a second window. Notification and queue routes converge on the same task review. |
| `ApprovalDetailView.swift`: header is “Approval #…”, followed by action enum; email review precedes risk, flow, justification, labels, policy, duplicated payload, then buttons, all in one ScrollView. | A technically complete envelope is insufficient. Put decision-relevant fields first and actions outside the content scroll region. Move internal inspection behind one disclosure. |
| `EmailDraftsView.swift`: source selection, editing, saving, requesting review, and operation history are another route; versioned save and explicit provider reconciliation exist. | Reuse these semantics inside the task surface. Do not create a second draft store or mail runtime. |
| `CapDepAppModel.decide`: closes the approval window, refreshes, optionally adds a receipt to the currently selected matching conversation, and directs users to Email Replies. | Decision acknowledgement, dispatch, and final evidence need one durable, reconnectable record. A transient assistant message cannot be the receipt. |
| `approval_handlers.py`: source-bound v2 envelope, exact draft/version/source/account/content checks; operation list/status/reconcile; one-message review disables patterns. `approval/queue.py`: server expiry and Defer are real state changes. | Preserve these boundaries; distinguish dismissing a view from deferring or denying authority. Contract gaps below must be resolved before implementation claims. |

Read both requested handoffs. The live-email handoff's earlier “no SMTP attempt” checkpoint is superseded by the supplied fresh-session report: two real messages were read, a self-addressed source-bound reply was prepared, and a trusted RPC returned SMTP acceptance following explicit chat authorization. That is **reported evidence from the originating session**, not independently reproduced here. Native approval usability failed; semantic summary quality and recipient receipt were not established by that test. No private runtime files were read or copied. The native handoff records later 84-test/build success and partial GUI runs; it does not establish this approval experience or a completed native gate.

## The default journey

### 1. Discover the decision where the task happened

The conversation contains a native application card, visually distinct from assistant prose:

> **Ready for your review**  
> Reply to Alex Chen · alex@example.test · Yourself  
> Re: Test reply  
> Nothing has been sent.  
> **Review and send**

The sender account appears in the compact card when more than one account exists; it is always explicit in review. “Yourself” supplements the full address and is derived from configured account identity, never guessed from a display name. No security enum, approval number, or policy name appears here.

A persistent task-header **1 needs review** control reaches the same card when the user has scrolled away. It does not auto-scroll them away from what they are reading. Conversation rows carry the same state; the menu bar and Approvals queue aggregate unresolved decisions. Queue rows identify task, action, destination, time and expiry, and open the owning task's review. Notifications say “A reply is ready for review” by default, with private content suppressed. No notification offers Send.

Multiple pending actions remain individually named; the badge never means “approve everything.” If an originating conversation is unavailable, open a recovered task view with its trusted context and receipt. Do not substitute an empty queue or another action.

### 2. Review in the same window

An explicit click on Review and send expands the task's content region. The task title and **Back to conversation** remain visible. It is an in-window task mode, not a modal dialog, navigation to a console, or a second floating window. Returning restores reading position and composer text. The app's Work/Approvals shell remains usable.

Review order:

1. **Send this reply?** and “Nothing has been sent.” If time-bound, “Review available until 3:45 PM” with the user's timezone; warn shortly before expiry without an urgency animation.
2. **From:** human account name and full bound sending address. **To:** full exact recipient address, with display name secondary. Subject on its own selectable line. Current single-recipient plain-text support is explicit: “1 recipient · No attachments.” Future Cc, Bcc and attachments must all be rendered before enabling send.
3. Exact body, selectable, wrapping without omission. No model paraphrase, smart punctuation substitution, hidden tail, executable links, external images, or Markdown-generated control. Long content scrolls; essential envelope and action area remain available. Rendering completeness is a precondition for an enabled action; reaching the bottom is not used as proof of comprehension.
4. **Original message** disclosure with human-readable sender, subject, capture time and full retained source when authorized. This is a retained snapshot, not a promise of live mailbox freshness. A Reply-To mismatch or changed recipient is shown next to To, not buried here. Full addresses must wrap, never disappear behind truncation.
5. **Technical details** contains immutable revision/digest, source/thread identities, operation/approval IDs, policy explanation, labels and audit links. These support inspection but are not a required stop on the normal path.

The native action area stays outside the review ScrollView. It contains **Edit reply**, **Don't send**, and the primary **Send this reply**, plus: “Sends this message from Personal to alex@example.test. This message only. You cannot undo sending.” Back/dismiss is separate from these decisions. At narrow widths or enlarged text, controls wrap and the action area grows; it never covers the body or becomes horizontally clipped.

No default Return-to-send behavior and no composer shortcut may trigger this action. Keyboard users reach the clearly labeled control in normal focus order and activate it deliberately. There is no extra generic “Are you sure?” confirmation after a complete review. If strong authentication is required, the primary label becomes **Authenticate and send** and the native OS prompt names the specific action and recipient.

### 3. Edit, leave, or decline

**Edit reply** opens fields in the same task region. The source-bound sending account is read-only; changing accounts requires preparing a new bound reply through the daemon. **Save and review** performs a version-checked save followed by a fresh review. It never sends. Failure to save preserves local edits. If changes race with another client, preserve the local work and show the conflict; never silently overwrite or approve the newer version.

Entering edit mode requires the daemon to invalidate/supersede the old approval before editing becomes available. This prevents another client from sending the old version while the user thinks they are replacing it. Canceling edits returns to a fresh review of the retained version, not a revival of old authority. Leaving dirty editing offers Save draft / Discard changes / Keep editing; none sends.

**Back to conversation**, Escape, or closing the window leaves an unchanged pending review pending, with its original expiry. This is not `approval.defer`. **Don't send** denies this request and retains the draft, yielding “Not sent · You chose not to send this reply.” Starting a new review later is explicit. A rejection is not permission for the assistant to immediately propose the same send again.

After submission begins, replace cancellation controls with **Back to conversation**. Do not offer an “Undo send” or claim cancellation of an external side effect unless a future provider contract actually supplies that guarantee.

### 4. Submit and stay with the result

Clicking Send immediately disables repeat activation and shows **Sending reply…**. If authorization has been recorded but submission has not begun, say **Approved · Waiting to send**. A successful authorization response alone never becomes “Sent.” Query the durable operation using its stable identity on reconnect; a timeout never causes a resend.

| Evidence state | User-facing result | Available next step |
| --- | --- | --- |
| Policy accepted, no submission yet | Approved · Waiting to send | View progress; return to task |
| Submission in progress | Sending reply… | Return to task; follow the same operation |
| `smtp_accepted` | **Accepted by your mail service** · Recipient delivery isn't confirmed. | Back to conversation; View reply |
| Independently correlated receipt | **Receipt confirmed** · Received in [mailbox], [time], with evidence source. | View evidence; return to task |
| Proven failure before submission | **Not sent** · [specific recoverable cause]. | Fix connection if needed; Review again for fresh authorization |
| Timeout/ambiguous response | **Send outcome unknown** · The mail service may have received this reply. | Check status; Record provider evidence. No resend action. |
| Denied/cancelled before authorization | **Not sent** · You chose not to send it. | Return to task; Edit draft |

Use “Delivered” only if a provider supplies delivery evidence with defined scope; SMTP acceptance or existence in Sent does not establish recipient delivery. A user-confirmed inbox observation is labeled as such. Current reconciliation supports accepted/not-sent, not a delivered state; receipt confirmation needs a new evidence contract.

The receipt replaces the pending card in the original conversation and remains in Activity after restart. It always belongs to the originating task even if the user is elsewhere. Dependent steps resume at most once following the workflow's authoritative result contract. They cannot treat authorization as delivery. Rejection, expiry, or unknown outcome pauses dependent work with an explicit next step. Unrelated tasks remain usable.

## Exceptional states

| Trigger | Behavior |
| --- | --- |
| Review expires | “This review expired. Nothing was sent by this request.” Disable Send; **Prepare fresh review** revalidates current facts and shows them before a new decision. Do not reset the clock client-side. If status is uncertain, use unknown rather than claiming nothing sent. |
| Draft changes elsewhere | Freeze the reviewed snapshot; “The draft changed while you were reviewing it.” Show changed fields and **Review latest draft**. Never swap text underneath an enabled Send button. |
| Account/config/source/policy binding invalidates | Explain the relevant cause and route to reconnect, reread, or recreate. No silent account fallback, source rebind, or inherited approval. A retained same-epoch snapshot can still be valid even if the provider later deleted its message; do not invent invalidation on deletion alone. |
| Authentication cancelled/failed/unavailable | No authorization or send; retain review. Give Try again or Back. Any fallback must be OS/daemon-policy permitted, never a GUI bypass. Revalidate revision and expiry after authentication. |
| Disconnected before decision | Show last known state and freshness. Disable Send; Reconnect and revalidate. |
| Disconnected after decision | Reconcile the same operation. Show checking/unknown until evidence returns. Never expose a second Send button. |
| Another client decides | Replace controls with the authoritative decision and operation result. Do not claim success from an “already decided” response alone. |
| Unsupported or incomplete payload | No generic approve button. “This action can't be fully reviewed here.” Offer an authorized compatible review surface or cancellation. A truncated preview plus a hash is insufficient consent. |

## State and authority contract

```mermaid
stateDiagram-v2
    [*] --> Preparing
    Preparing --> Pending: daemon provides complete review
    Pending --> Reviewing: user opens card
    Reviewing --> Pending: back or close
    Reviewing --> Editing: revoke old review first
    Editing --> Reviewing: save revision and prepare new review
    Reviewing --> Stale: changed or expired
    Stale --> Reviewing: explicit fresh review
    Reviewing --> NotSent: don't send
    Reviewing --> Authenticating: required by policy
    Authenticating --> Reviewing: cancelled or failed
    Authenticating --> Authorizing: success then revalidate
    Reviewing --> Authorizing: explicit send
    Authorizing --> Stale: validation rejects
    Authorizing --> Authorized: decision persisted
    Authorized --> Submitting
    Submitting --> Accepted
    Submitting --> NotSent: proven before submission
    Submitting --> Unknown: outcome ambiguous
    Unknown --> Accepted: correlated provider evidence
    Unknown --> NotSent: confirmed not submitted
    Accepted --> ReceiptConfirmed: independent receipt evidence
```

Authorizing is a client request state, not an assumed recorded decision. Lost authorization responses trigger status reconciliation, not retry-as-new. Pending, review-open, and editing presentation do not mint authority. All security facts come from the daemon; the LLM may propose content but cannot produce an actionable review control, classify its own risk away, approve itself, or supply trusted outcome text.

The review identity must bind the originating task/session, immutable payload and revision, full destination, account identity/fingerprint, source snapshot/thread, applicable expiry, authorization scope, and operation. The daemon validates these again at decision/dispatch, enforces hard policy floors and source labels, consumes bounded authority, and records effects. GUI state is not the authority. Do not expand the original session's egress or create a reusable grant when authorizing this one message.

### Reuse versus required contract work

| Reuse existing mechanism | Required design work before shipping |
| --- | --- |
| Source-bound v2 reviews, version-checked saves, `approval.approve/deny`, exact payload validation, expiry, email operation status/reconciliation | Typed, complete review projection with task and operation correlation, friendly account/destination/source descriptors, renderable effect and permitted next actions; fail closed for legacy/unbound production mail. Proposed schema, not an existing RPC claim. |
| Queue and operation records | Unified durable task action projection across pending, superseded, decided, dispatched and reconciled states; reconnect and duplicate-decision semantics must be proven. No second GUI database of authority. |
| Stale version rejected at approval | Atomic begin-edit/supersede semantics and conflict recovery. Current draft update/version rejection alone does not establish this editing guarantee. |
| OS device-owner authentication invoked by current GUI | Bind policy-required authentication to this exact review and fresh challenge through a daemon-verifiable trusted channel. Current source passes a `touch_id` string marker; this design does not claim cryptographic proof, or equate the marker with an attestation. Evaluate that boundary before declaring strong-auth acceptance. |
| `email.operation_reconcile` for provider-verified accepted or not sent | Separate correlated receipt evidence with provenance/time/scope if receipt confirmation is offered. Do not synthesize delivery from the legacy `delivered` Boolean, which the current UI maps to SMTP acceptance. |
| `approval.defer` | Keep it out of normal close/back flow. Current defer transitions to DEFERRED; a future “Remind me later” requires explicit resumable semantics and unchanged expiry. |

These are the implementation dependencies approved by the owner. Native widgets may reuse the current email presentation parser, but it must be strengthened to require complete bound fields for this production send path.

## Apply the structure to other decisions

Keep one common lifecycle: named pending action → exact effect review → explicit action → durable outcome. Specialize the review instead of dumping JSON.

| Decision | Exact review content | Primary action |
| --- | --- | --- |
| Share a document | Document/version, account, full recipients, access level, link visibility, included data | Share with 2 people |
| Delete files | Exact items/paths, count, affected location, recoverability | Move 3 files to Trash / Permanently delete 3 files |
| Change an event | Calendar/account, before/after time and timezone, attendees, notifications | Update event and notify 4 people |
| Purchase | Merchant, items, quantity, total/currency, payment and delivery identity | Place order for $42.00 |
| Allow reading | Resource, purpose, duration, frequency and scope | Allow reading for this task |
| Policy exception | Precisely bounded exception, eligible approvers, expiry, required independent decisions | Request second approval / Authorize this exception |

One-shot effects and enduring access must remain different. Never put “always allow,” relationship changes, or policy-pattern creation next to Send. Those are separate settings reviews. Hard-denied actions do not gain a normal approval route. Batch decisions require daemon-defined membership, complete per-item review, clear total consequences and partial-outcome receipts; mail remains one reply per review initially.

## Why this design

The original failure is addressed by a findable task card, one review surface, visible full addresses and content, a persistent consequence-named button, and a result that stays in place. Removing IDs alone would leave four of those five problems unsolved.

A modal sheet would make the action obvious but block the parent task and interrupt other work. An always-open side inspector preserves context but gives long email and enlarged text too little width. The recommended in-window review uses the whole task content region and keeps a clear return point. The Approvals queue remains a recovery and cross-task view, not the default journey. This is a scoped change to task navigation, not a mandate to rebuild the whole shell.

Retain the current owner-approved Warrant palette and native typography: warm paper, charcoal, restrained amber for pending and sage for acknowledged progress, with explicit text for every state. Serif is reserved for orientation headings. Application cards use consistent native chrome; assistant Markdown cannot impersonate those controls. Platform reference: Apple's [Sheets guidance](https://developer.apple.com/design/human-interface-guidelines/sheets) distinguishes focused modal tasks from workflows needing parent interaction, and [Buttons guidance](https://developer.apple.com/design/human-interface-guidelines/buttons) supports clear action roles. The in-window choice here is a product judgment, not an Apple requirement.

## Delivery and review boundary

First test this prototype with the user who could not find the real approval. Then implement a vertical slice covering pending → review → edit/review → submit → accepted/unknown → restored receipt, using synthetic services and the production deterministic boundary. Only after the native scenarios in `ACCEPTANCE.md` pass should a separately authorized exact real send be attempted. No new real send is authorized by this design.

Do not close existing GUI or email-readiness work from a prototype review. This proposal supersedes the older approval-card content hierarchy and default separate-window route **only if accepted**; it leaves canonical dirty design documents and all application changes untouched.
