# Design verification record

7 October 2026. This record concerns the local design prototype only.

## Completed

- Read current native view/model code, daemon approval/review handlers, expiry/defer behavior, both requested handoffs and existing Warrant design direction. `source-manifest.json` records inspected source hashes and HEAD. No running native build was represented as matching that manifest.
- Headless browser walkthrough: conversation discovery → full review → back with composer preserved → edit/save/review → simulated submission → mail-service acceptance → durable-in-view conversation receipt. Final run exited 0 with no JavaScript page errors.
- Exceptional-state walkthrough: expired review, changed draft, offline/account recovery, authentication cancellation/success, unknown outcome with no resend action, evidence-entry validation, fresh review after failure, queue discovery and decline. Local test shim supplied the host's optional design controls. Run exited 0 with no JavaScript page errors. A final main-path run followed the small change to restore view position without restoring simulated send outcomes across loads.
- Layout checked at 1120/1024, 360 and 320 browser widths, plus light/dark views. At 360, preview content width/scroll width were 328/328; at 320, 288/288. A body longer than 20,000 characters rendered without horizontal overflow. This does not prove long-content native interaction.
- Visually inspected discovery, full review, accepted/compact receipt, narrow review and dark review captures. All mail and identities are invented.
- Changed only files within this new design directory, plus temporary preview/test files under `/tmp`. Application source, existing dirty design files, Git index and runtime configuration were not edited. No emails sent, real account reads, model runs, native builds or native tests performed.

## Prototype limitations and testing corrections

The first main-path test used an ambiguous receipt-text locator; it was narrowed to the actual receipt card. An asynchronous view-state echo could overwrite local prototype state during a simulated send; the prototype now ignores old state echoes after local interaction and restores only presentation location across loads. Simulated outcome/body are not treated as durable authority.

The standalone preview does not supply the host's Tweak controls, so exceptional-state tests used a temporary shim without changing the delivered fragment. The wrapper caps accepted frame-height updates at 10,000 pixels; collapsing a very long review and then clicking after resize exposed a preview click-coordinate issue. That combined browser transition is not claimed as passing. Compact editing was checked independently in a fresh preview. The full narrow screenshot uses the actual measured content height to avoid preview-frame clipping. The product design calls for a native scrolling content region with an action area outside it; this fragment deliberately grows with content instead of implementing native scrolling.

Native persistence, daemon races, exact-payload enforcement, authentication trust, delivery verification, keyboard focus restoration, VoiceOver, enlarged native text and the originating user's unaided approval remain **unverified**. Execute `ACCEPTANCE.md` after a separately authorized implementation.

## Screens

- [Discovery in the conversation](screens/discovery.png)
- [Full reply review](screens/review.png)
- [Mail-service acceptance](screens/accepted.png)
- [Compact receipt](screens/compact.png)
- [Narrow reply review](screens/review-320.png)
- [Dark reply review](screens/review-dark.png)

These are rendered concept screens, not screenshots of the shipping native app.
