# Capable Deputy: The Warrant

Design proposal, 5 October 2026. These are reviewable design artifacts, not changes to the shipping GUI. All prototype data and controls are local examples.

## Idea and historical basis

The name answers Norman Hardy’s *The Confused Deputy*, published in 1988, describing a roughly 1977 Tymshare incident. A compiler used its own directory authority to overwrite a billing file designated by a caller. The capability solution attached authority to the particular resource and invocation. The branding interprets that distinction as **a deputy carrying a specific warrant**. “Warrant” is a visual metaphor for scoped authorization, not a legal warrant or a term that must replace capability in the software.

Primary source: https://people.cs.vt.edu/~kafura/cs6204/Readings/ConfusedDeputy.pdf
Reference site: https://skpt.cl/
Repository product basis: README.md, docs/gui-greenfield-design.md, apps/macos/CapDep/README.md.

## Identity

The mark is a bold D: deputy and delegation. Its square counter represents a carried credential; its narrow opening represents a specified passage through a boundary. This is symbolic, not a diagram of the enforcement implementation. Use the same silhouette on paper, inverted in the app icon, and in the menu bar. It should convey competent service and accountable authority.

Avoid literal sheriff stars, police badges, guns, hats, shields, padlocks, robots, and AI sparkles. The analogy’s origin is computer security, and the product serves the principal rather than claiming general authority.

Keep the canonical name CapableDeputy in technical identifiers. The visual wordmark may use Capable Deputy for readability. Retain the existing tagline: “A capable deputy, never a confused one.” Proposed secondary line: “Capable action. Clear authority.”

Assets: logo.svg (editable mark), wordmark.svg (live text, font fallback), app-icon.svg (512-unit scalable concept). Clear space: at least the square counter width on all sides. App icon: charcoal tile with ivory mark; export through platform asset tooling before production. Use a tested optical variant for 16–20 px menu-bar sizes, widening the passage and simplifying the counter if needed. SVG text is not outlined; final distribution must account for font availability. No trademark clearance has been performed.

## Theme

From skpt.cl: charcoal structural areas, warm paper work surfaces, monospaced uppercase labels, editorial serif headings, restrained rules and sparse ornament. Make the desktop UI more readable than the reference’s subdued navigation.

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| Background | #F5F4EE | #191C19 | Workspace backdrop |
| Surface | #FFFEF9 | #232823 | Task content |
| Primary text | #20211F | #EEEFE7 | Content and headings |
| Secondary text | #60665E | #B0B8AC | Supporting information |
| Rule | #D9DDD2 | #3D453C | Separators |
| Allowed / approved | #3F624A | #B9D0B4 | Sage; always paired with text |
| Needs review | #785318 | #E7C57F | Amber; always paired with text |
| Denied / failure | #993D34 | #F0AAA1 | Distinct text and icon |

Native body text: system sans, 14–16 px. Display headings: Georgia in the prototype; evaluate New York for the native macOS implementation. SF Mono for timestamps, identifiers and compact labels. Serif is for orientation and branding, not dense controls. Use 4/8 px spacing increments, 6–8 px control radii, larger radius only for panels. Motion should be brief state feedback and respect reduced motion. Avoid continuously animated “thinking” decoration.

## Desktop interface

Preserve the repository’s menu-bar-first supervisory shell: menu bar status, command palette, small task panels, then dashboard. The prototype shows the dashboard for review; it is not intended as a mandatory full-screen chatbot.

- Work: task state, useful results, drafts, attached context, next action.
- Approvals: pending, exact consequential effects. Count only unresolved approvals.
- Activity: action, decision, time, and authority source. Open deeper policy/provenance detail on demand.
- Connections: per-connection scopes and status; connection is not permission to do everything.
- Settings: appearance, provider/model selection, and daemon-owned policy configuration.

The command palette accepts intent and explicit context. It must not silently harvest foreground content. The floating task panel should have the same status and approval semantics as the dashboard.

## Approval interaction

The review panel shows the exact payload, recipient, effect, sources, included data and authorization scope together. Use action-specific wording: **Approve this send**, **Deny**. No default-selected approval or blanket “always allow” path. An individual action approval does not globally declassify the originating session or create future authority. Existing daemon-owned declassification flows may release the exact reviewed payload to its authorized destination in a fresh scoped session; preserve those semantics. Structural denials remain denials even when a user expresses approval.

Production approval must be bound to the immutable daemon-issued action/version, destination, payload and current policy state. A changed payload invalidates the visible approval; expired/stale/replayed requests cannot authorize execution. Approval can still be rejected by the daemon. Render pending → submitting → daemon-confirmed decision → separate execution result; never label a send completed merely because approval was clicked. Show denied/failed/cancelled states in plain language with available recovery actions.

The prototype intentionally stops at **Approved in demo** or **Denied in demo**, records an example event, and sends nothing. It does not implement the daemon contract. Calendar and email sample cards are illustrative workflows, not claims about currently accepted integrations.

Disconnected or recovering state must replace the connectivity label; disable consequential actions until fresh daemon state is available. Do not use a green indicator as a claim that the model, content, or entire system is safe. Say what is connected or allowed, and under which scope.

## Artifacts and validation

Open index.html directly or serve this directory locally. It includes navigation, light/dark themes, a keyboard-accessible command palette (Command/Ctrl K), an exact-message preview, and a local approval/denial demonstration. Refresh resets sample decisions. No remote scripts, fonts, analytics, or account connections are used.

concept-board.png is an AI-generated mood board. Its typography, copy, dates, and incidental details are exploratory. The SVG assets, token table, and HTML prototype are the editable design proposal and take precedence over generated-image details.

Before native adoption: verify icon recognition at 16/20/32/64 px; validate dynamic type, VoiceOver, focus order, contrast, reduced motion and compact widths; map every control to the existing daemon-owned RPC/event semantics. Keep CLI/TUI/GUI authorization parity. This proposal does not certify native accessibility or production behavior.

Verified in the browser: theme switching, command-palette selection, navigation, sample approval recording, pending-count update, activity entry, and sample denial. All three SVGs parse as XML. Native integration and accessibility acceptance remain future work.

## Owner review and delivery tracking — 5 October 2026

The owner endorsed the concept board and logo, and asked for issue alignment. The logo is primarily D, with a useful C/D reading. The metaphor communicates bounded delegation; it does not imply general governmental or police authority.

The generated board’s “Same judgment. More bandwidth.” line is not approved functional copy. It ambiguously implies replication of the principal’s judgment. Replace it in production with “Capable action. Clear authority.” The original image is retained as a mood board, so its incidental copy does not override this correction.

Delivery parent: [#460](https://github.com/marctjones/capabledeputy/issues/460).

| Slice | Implementation issue | Main change |
| --- | --- | --- |
| Identity and theme | [#455](https://github.com/marctjones/capabledeputy/issues/455) | Editable mark, native tokens/components, readable light/dark/accessibility, precise status copy |
| Action review | [#456](https://github.com/marctjones/capabledeputy/issues/456) | Exact scope/payload review, persistent permission changes separated, authorization and execution distinct |
| Work and task panels | [#457](https://github.com/marctjones/capabledeputy/issues/457) | Durable submitted goal, task identity, correlated context/output/state, useful compact panels |
| Palette and context | [#458](https://github.com/marctjones/capabledeputy/issues/458) | Explicit fresh capture, frozen submitted attachments, compact result routing |
| Connections | [#459](https://github.com/marctjones/capabledeputy/issues/459) | Readiness and scopes separated from runtime authority |

Existing issues aligned: #334/#453 safe cross-surface artifacts; #447 progressive authority inspection; #451 automated real-daemon/native evidence; #452 seven-day usability evidence; #349 honest operator docs. Integration evidence remains #448/#449/#450. Closed #281/#319/#331/#332/#333/#91 retain their completed scope and behavior.

These issues describe future implementation. No native GUI behavior has been changed by this design pass. The HTML’s local approval recording and concept connection cards remain demonstration-only; do not use them as the production implementation.

## Session security workspace extension

The 2026-10-05 session-management request is specified in
[SESSION-WORKSPACE.md](SESSION-WORKSPACE.md) and explored in
[sessions.html](sessions.html). It adds readable session switching/comparison,
four-fact security summaries and operation-level model/pattern explanations.
Delivery is split into #462/#463 under #447, coordinated with #457/#456; see
[HANDOFF.md](HANDOFF.md). This is an extension to existing inspectors, not a
replacement runtime or a claim that the new native UX has shipped.

## Bounded sessions and durable outputs

[SESSION-ARTIFACT-LIFECYCLE.md](SESSION-ARTIFACT-LIFECYCLE.md) specifies automatic
completion, persistent labeled outputs, classification review and exact
cross-session release. Active sessions are temporary; artifacts and records
have separate retention. Human review can authorize a permitted scoped release
without clearing source-session labels or copying its permissions. This is a
future design extension; the existing HTML prototype does not demonstrate it.

Flow-selection UX and daemon boundaries are clarified in
[FLOW-SELECTION-AND-ARTIFACT-BOUNDARIES.md](FLOW-SELECTION-AND-ARTIFACT-BOUNDARIES.md).
It distinguishes automatic policy selection, manual preferences and untrusted
AI recommendations to withhold data; the daemon remains selection authority.

The recommended visual hierarchy, daemon responsibilities, implementation
tradeoffs and delivery order are consolidated in
[IMPLEMENTATION-DECISIONS.md](IMPLEMENTATION-DECISIONS.md).
