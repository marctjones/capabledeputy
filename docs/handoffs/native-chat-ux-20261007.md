# Native chat UX continuation — 2026-10-07

Human requested a fresh smaller-context continuation; this lane yielded without starting more builds, GUI runs or commits. Work is **implemented in part, acceptance pending**. Do not report #470–#473 complete.

## Coordination and execution hold

- Coordinator: `01a114f8-2ee0-7443-9d4c-064cbc759bf5`, host local.
- Email/live daemon sibling: `01a11572-2e56-7ed0-a958-9d691cf7012e`, host local.
- The human explicitly authorized coordination messages between these chats.
- **Update after yield: email sibling released the live build/model hold.** Original runtime profile was restored, dedicated acceptance sessions aborted, and no active turn/workflow remains per sibling handoff. See `docs/handoffs/live-email-mvp-20261007.md`. This native lane remains yielded for a fresh continuation. Coordinate future inference/build windows through the coordinator. Email startup/recorder revision fingerprints previously rejected a run when HEAD advanced; notify the active acceptance owner before commits during future live runs.
- No model weights or synthetic daemon were launched by this lane. Xcode verification PID 49592 and compiler 50207 were terminated at sibling request to release memory. Swift tests already finished. Do not widen resource guard, change credentials/config, or restart production daemon.

## Scoped commits on shared `main`

- `d1912d4` — Render native chat Markdown with selectable TextKit blocks. Swift Markdown **exact 0.6.0**, swift-cmark **exact 0.9.0**; committed Package.resolved. New `ChatSemanticText.swift` turns cmark-gfm AST into one NSTextView for paragraphs/headings, authored ordered/nested lists, quotes/rules, inline/fenced/indented code, safe links, GFM NSTextTable cells/alignment, strike/task indicators/autolinks. Original-source Markdown and code-copy controls; native text enlargement. Shared fixture and semantic regressions. Capability contract in docs.
- `8589346` — Browse conversations and retain composer and reading intent. Searchable all-conversation browser, selected session ID, per-chat-view per-session drafts, disable switches/new-session during running turns, explicit follow intent/JUMP control and bottom/status sentinel. ChatScrollPosition and regressions.
- These were integrated through scoped shared-checkout commits, not a branch/worktree merge. Existing unrelated dirty work was preserved. No AppModel/Models/settings/backend changes by this lane.

## Owned uncommitted changes at yield

1. `apps/macos/CapDep/Sources/ChatRichContentViews.swift`: all its current dirty diff belongs to this lane. Follow-up compact copy-code menu replacing many horizontal buttons; caller-supplied copy identifier so assistant copy can be reached without selecting a user copy button.
2. `apps/macos/CapDep/Sources/ChatView.swift`: only these **additional** dirty hunks belong to this lane:
   - conversation browser uses existing `capdepBackgroundSafeSheet` for isolated nonactivating AX tests;
   - conversation search and each conversation button identifiers;
   - direct composer-footer Conversations button (`capdep.chat.browse-conversations`);
   - assistant `copyIdentifier: "capdep.chat.copy-response-markdown"`.
   All request/session inspectors, posture bar, request-run inspection callbacks, recent-session sorting/checkmarks, Console routing and associated structs are **preexisting dirty work**, not ours. Do not stage the whole file.
3. `docs/commonmark-client-capabilities.md`: historical dirty #469 section was preexisting. This lane corrected its stale `#469 remains open` claim to closed. New native contract and current matrix row are already committed; remaining historical dirty additions are shared/coordinator-owned. Coordinate before staging that history.
4. New untracked `scripts/native-chat-test-daemon.py`: synthetic no-weight streaming fixture, long-history and slow-stream responses; fresh required isolated socket/state, refusal to replace existing socket, no provider effects.
5. New untracked `scripts/test-native-chat-ux.py`: reuses email harness GUI/RPC helpers, creates unique background test bundle/defaults/socket, tests fixture AX + exact response Markdown clipboard, create/switch/reopen/drafts, reading earlier during stream, cancellation/JUMP, app-restored history. **Syntax checked only; never executed.** It does not synthesize global keyboard/mouse or foreground the app. Debug background panels cannot be key windows; real foreground keyboard/VoiceOver remains separate acceptance.

No staged changes at yield. All other dirty/untracked files belong to prior work or email sibling, including email harness/model/backend changes.

Baseline/review artifacts: `/tmp/capdep-native-baseline/start.diff`, original ChatView and capability docs, and index/patch files. Dirty ChatView/docs commits were constructed via baseline→HEAD three-way index merge, with conflicts manually resolved to exclude old inspector/posture/Console additions. Continue that technique or stage narrowly reviewed hunks; never reset/stash/switch branches or broadly stage.

## Validation actually completed

- `/tmp/capdep-native-build.log`: initial Swift build exited 0, 117.76 seconds. This predates final follow-position/visual-test/compact-control additions.
- `/tmp/capdep-native-tests.log`: last completed Swift gate **81 executed, 1 preexisting generated-image-fixture skip, 0 failures**. Four initial semantic tests passed: authored numbers/Unicode/table attributes/strike/autolink/code, malformed fence/code whitespace, unsafe destinations/HTML/images inert, large readable fallback.
- The later native layout/selection visual test and two scroll-intent tests are committed but **not run yet**. Latest dirty UI/harness follow-ups are also uncompiled.
- First restricted Xcode product attempt failed accessing required user SwiftPM caches. Approved retry compiled dependency/app targets but was intentionally terminated for email memory exclusivity; **no actual Xcode app-product success yet**. Log: `/tmp/capdep-native-xcode.log`.
- Both new Python harness files passed `ast.parse`, no runtime evidence.
- `git diff --check` passed before newest uncommitted follow-ups. No native screenshot/AX interaction evidence generated by this lane yet.

## Pending execution after hold release

Run sequentially and coordinate native GUI driver windows with email sibling:

```sh
CAPDEP_NATIVE_RENDER_EVIDENCE=/tmp/capdep-native-render-evidence swift test --disable-sandbox --package-path apps/macos/CapDep --cache-path /tmp/capdep-native-spm-cache
xcodebuild -project apps/macos/CapDep/App/CapDep.xcodeproj -scheme CapDep -configuration Debug -derivedDataPath /tmp/capdep-native-xcode -clonedSourcePackagesDirPath /tmp/capdep-native-xcode-packages CODE_SIGNING_ALLOWED=NO build
.venv/bin/python scripts/test-native-chat-ux.py --artifacts /tmp/capdep-native-ux-evidence
```

Xcode needs approved access to its normal user caches. `swift test` should regenerate Package.resolved originHash after direct cmark exact constraint; inspect and stage only owned lock change. Keep successful build's final exit/count and source identity, not just intermediate compiler lines.

The optional Swift visual test writes TextKit PNGs at compact 380/light, wide 900/dark and 14/22pt. Inspect all with view_image. It verifies used width and cross-paragraph/list native selection copy on a unique pasteboard; **offscreen drawing is not full-app acceptance**.

New AX harness may need fixes. Expected response is `Native fixture follows.\n\n` plus shared fixture with final newline trimmed by normal model finalization; uses raw `pbpaste` output for exact comparison. Scrollbar helper assumes first native vertical AX scrollbar; inspect actual native tree if absent. Native interrupted status capitalization may differ; check actual model/AX rather than weakening acceptance. Searchable browser uses direct button and per-session ID controls. It reuses synthetic-only email helper module; no edits to sibling harness necessary.

After native gate, email sibling runs final combined email/native regression (`scripts/test-email-mvp-gui.py`, accepted/pre-submission failure/unknown outcomes as sibling directs). Its heading expectation was updated by sibling from literal `# Rendering Fixture` to semantic `Rendering Fixture`, and paragraph boundary checks from blank-line source syntax to native paragraph newline. Preserve exact SMTP envelope review bytes; no rendering changes to email review view.

## Scope, gaps and issue evidence

- #469 is CLOSED; `3ca5d9e` was readable whitespace fallback, not semantic block layout.
- #470 contract delivered in docs: finite dialect/deps/license/copy/size/budget/navigation mapping, synthetic fixture. Keep open until acceptance reconciled.
- #471 implemented bounded native text blocks/tables. Open: accurate heading/table VoiceOver/AX relationships (NSTextTable drawing is not proof of AX cell/header navigation), extreme-wide-table local horizontal scrolling, full native compact/light/dark/enlarged acceptance. Do not invent accessibility claims from typography.
- #472 implemented follow intent and contiguous text-only selection. Open: full app streaming/selection/copy verification, exact per-session restored anchors, image-spanning selection, long-history token latency/debounce budgets and foreground keyboard/VoiceOver.
- #473 explicitly deferred in this slice. Image-bearing Markdown messages retain existing separate code/prose/image views. No arbitrary paths/URLs gain authority; no raw HTML/scripts, implicit remote fetches or actionable task indicators. Preserve #453/#445 admission/acquisition boundaries. Do not infer figure wrapping from side-by-side layout.
- Rendering budget is 256,000 UTF-8 bytes; oversized text shows sanitized source without truncation. Unchanged native text avoids rebuilding storage. Streaming still reparses current message within budget; no proven throughput claim.

Comments posted with actual checkpoints and pending acceptance:
- #470: https://github.com/marctjones/capabledeputy/issues/470#issuecomment-6034229805
- #471: https://github.com/marctjones/capabledeputy/issues/471#issuecomment-6034230050
- #472: https://github.com/marctjones/capabledeputy/issues/472#issuecomment-6034230378
- #473: https://github.com/marctjones/capabledeputy/issues/473#issuecomment-6034230702

No issues closed. Update concrete evidence after native verification; send hashes/artifact paths to both coordinator and email sibling before combined acceptance. ROADMAP/CHANGELOG broad edits remain coordinated and untouched by this lane.

## Fresh continuation checkpoint — interrupted for live-email priority

The human reprioritized actual personal-account email workflow; fresh email owner
`01a11589-33cd-7453-a709-18a924e82fcf` requested immediate native stop. Native
resource window is **released**, synthetic children are gone, and the shared GUI
lock was verified available. No continuation commit was made. Owned native
staging was removed without altering working files; no native hunks are staged.

Verified during continuation:
- `/tmp/capdep-native-tests-approved.log`: Swift gate exit **0**, **84 executed,
  1 preexisting fixture skip, 0 failures**. Restricted pasteboard service access
  produced misleading copy failures; approved macOS service access passed.
- `/tmp/capdep-native-xcode-continuation.log`: actual Xcode `CapDep.app` product
  **BUILD SUCCEEDED, exit 0**, before the subsequent child-AX-container fix.
  Its final small incremental rebuild remains pending.
- `/tmp/capdep-native-source-identity.json`: Swift source fingerprint at that gate.
- All four PNGs under `/tmp/capdep-native-render-evidence` inspected: 380/900pt,
  14/22pt, light/dark. Full-app default dark and actual menu-selected 22pt rendering
  observed through CUA in synthetic run r3. Full-app width resize via AX did not
  produce the requested width; do not claim wide full-app acceptance.
- `/tmp/capdep-native-ux-evidence-r2` and `...-r4`: fixture AX, byte-exact response
  Markdown copy, conversation create/switch/reopen, independent in-view session
  drafts and long history succeeded before scroll-driver failure. Build manifests
  record Swift source hashes, binary hash, HEAD and dirty status. These are partial
  runs, **not** a completed GUI gate.

Owned additional changes:
- `ChatView.swift`: `.accessibilityElement(children: .contain)` immediately before
  **both** user and assistant message identifiers. Actual AX inspection found the
  bubble identifier overwrote all child identifiers without these containers;
  corrected tree preserves semantic text and distinct copy controls. These two
  hunks join the existing narrow-owned list above. All other dirty inspector/
  posture/recent-session/Console hunks remain unrelated.
- `ChatSemanticRendererTests.swift`: explicitly selectable/read-only test text,
  selection-range assertion and copy using `text.writablePasteboardTypes` via
  `writeSelection(to:types:)`. Approved gate validates cross-paragraph/list copy.
- `test-native-chat-ux.py`: shared email GUI-driver lock, real Swift build before
  launch, source/binary manifest, optional bounded fixture-inspection marker,
  `--scroll-only` focused mode, unique scrollbar-role driver. No sibling helper
  edits. Initial implementation relied on AXOrientation, which is unavailable;
  r5 still counted zero despite scrollbar in snapshot. Latest materialized AX
  element-list correction was **not verified**, as r6 was interrupted immediately
  for human priority. Do not weaken acceptance or infer native scroll success.

Run outcomes: r2/r4 exit 1 at scroll helper; r3 exit 1 at five-minute inspection
pause (CUA initial observation took 218 seconds); r5 exit 1 with scrollbar count0;
r6 exit **130** on requested SIGINT, finally cleanup confirmed, GUI lock free.

Narrow patch prepared at `/tmp/capdep-native-owned-ChatView.patch`; includes only
owned control/sheet/copy/container hunks relative to current committed native
baseline. No Package.resolved changes. Shared dirty docs remain unstaged.
Pending: correct/execute focused scroll/stream/cancel/restart gate, actual full-app
selection/foreground keyboard/VoiceOver, wide native app acceptance, incremental
Xcode build after AX fix, scoped commit and issue evidence. #470–#473 stay open;
no full AX/table-heading or figure-support claim. Do not restart native gates
until live-email owner releases its resource/fingerprint window.
