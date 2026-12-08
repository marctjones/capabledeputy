# Local image generation: configuration and verification

## Operator configuration

CapDepMac Settings → Assistant → Local image generation has independent profile
and backend pickers. Backends are `configured` (profile/environment), `auto`
(local selection, fail closed on Apple Silicon without MLX/Metal), `mflux`, and
`diffusers` (explicit alternate runtime). The preference is saved through the
audited daemon `settings.update` operator RPC. It is not an agent tool, capability
grant, approval, or policy change. CLI parity: `capdep image backend mflux` and
`capdep image backend configured`; omit the argument to inspect the preference.
Use `capdep image readiness --json` to inspect the effective runtime.

Profile/environment configuration still supplies the model, LoRAs, dimensions,
and steps. Explicit backend preference overrides `CAPDEP_IMAGE_BACKEND`.
Explicit profile arguments and `CAPDEP_IMAGE_PROFILE` override the saved profile.
The managed generation MCP block does not pin profile/model/backend defaults,
so ordinary UI profile changes reach both chat tools and operator image jobs.
Older exact bundled Python-module commands resolve to the isolated image runtime.
Custom commands are not rewritten. Selecting another backend does not install
its runtime or download its models. Draw Things is not integrated.

## Deterministic boundary

Generation still goes through `decide()` for session tools. The local operator
image-job API remains a separate existing operator surface. Neither the model
nor the UI can replace the daemon's policy decision with a verification claim.

Generation uses a private staging directory under the configured output root.
A successful PNG must be a regular, non-symlinked file under that root, no larger
than 4 MiB, one frame, and fully decodable at the requested dimensions (bounded
to 4096×4096). Publication uses an exclusive hard link, never overwriting an
existing destination; staging artifacts are cleaned after success or failure.
The result includes dimensions, byte count, SHA-256, runtime identity, and elapsed
seconds. The daemon independently revalidates generated MCP output and replaces
its markdown with a reference to the single verified path. Generated attachment
events and native streaming-path admission require allowed, successful,
verified output; extra markdown paths are not admitted by that outcome.

Verification is structural, not semantic image-quality review or moderation.
It does not clear labels, create authority, or declassify sandbox/model output.
The hash describes the bytes at verification time; it is not a perpetual
attestation against later filesystem modification. Readiness checks asset presence
and runtime availability, not a full model checksum pass on every settings refresh.

## Validation on 2026-10-05

On the local 24-GB Apple-silicon computer, Hugging Face CLI downloaded and verified
all 21 assets of `filipstrand/Z-Image-Turbo-mflux-4bit`, revision
`b3a8f31115a11f2f9e2fa0bfbc8d78dcc3e6568b`. A partial snapshot containing only
preview images no longer passes the default Z-Image readiness check.

Through simulated native mouse/keyboard input, the backend picker selected MFLUX
and the CLI confirmed the persisted preference. A fresh Swift chat session asked
for a fox and panda in a bamboo forest, 512×512, nine steps. Qwen3-8B proposed
`bundled-image-generate.image.generate`; the daemon allowed the operation and
verified a 430,815-byte PNG. MFLUX generation took 32.509 seconds; prompt submission
to attachment took about 52 seconds including planner inference. The image was
visibly rendered inline. Its SHA-256 was
`6603b335e32468ed615856dcba7236be0d1d64b706f3224b7653697ac779ce38`.

The first live test caught MFLUX's existing-file rename behavior and missing
structured MCP results; both now have regression coverage. The later final reply
revealed that negated web-search wording forced an unnecessary fetch after
generation. That matcher is corrected with a regression test; the correction
was not followed by another completed live image turn. The combined image,
policy, chat, adapter, and settings suite passed 267 tests. Swift tests executed
62 successfully, with one additional test skipped. The new verification module
has 100% statement coverage and a dedicated coverage-ratchet floor.

Ruff and changed-path type checks pass. Whole-tree gates are not clean:
existing client-parity manifest failures, a sandboxed subprocess-termination
test failure, unrelated acceptance-test typing errors, and unrelated formatting
differences were observed. Focused validation is not full release evidence.
Raw model-download, test, launch, readiness, and test-turn traces are in ignored
`benchmark-results/image-*` / `benchmark-results/z-image-*` artifacts.
