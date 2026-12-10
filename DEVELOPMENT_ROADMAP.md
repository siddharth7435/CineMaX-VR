# DEVELOPMENT_ROADMAP — CINEMAX VR (18 stages)

> **Prompt 01.1 corrects technical ownership and build/test gates.** A stage is complete only with evidence (build log, measurement, or device result), not because its design document exists. Prompt 02 may begin only after user accepts the Prompt 01.1 review report.

## Stage 01 — Infrastructure, research and architecture (Prompt 01)
- **Objective/deliverables:** repository and Drive setup, product scope, research, architecture, 18-stage plan and initial CI scaffold.
- **Acceptance/evidence:** original Prompt 01 docs and run history preserved; Prompt 01.1 corrections are documented separately in this branch.
- **Status:** prior work exists; current checkout/ref history differs from earlier recorded commit. See report. Not an application implementation.

## Stage 01.1 — Independent technical review corrections (current)
- **Objective:** reconcile audio/tracking/toolchain/performance/CI decisions and make source/evidence grade explicit.
- **Deliverables:** `AUDIO_PIPELINE_DESIGN.md`, `HEAD_TRACKING_DESIGN.md`, `BUILD_TOOLCHAIN.md`, `PERFORMANCE_VALIDATION.md`, `CI_STRATEGY.md`, `PROMPT_01_1_REVIEW_REPORT.md`; integrated project docs and workflow.
- **Acceptance:** consistency audit, doc validation, CI docs-only path truthfully reported, branch push, Drive copy update and verification.
- **Status:** documentation review work; no app build/test. Pending final validation, push and Drive sync.

## Stage 02 — Project skeleton + real CI build
- **Objective:** first compilable Android app and debug APK.
- **Dependencies:** Prompt 01.1 user gate; pinned proposal in `BUILD_TOOLCHAIN.md`.
- **Work:** Gradle wrapper 9.4.1, AGP9.2.0/JDK17, Kotlin built-in, app/UI/media/VR/audio/common boundaries (collapse if useful), Compose placeholder, Cardboard v1.36.0 integration spike, CI toolchain provisioning.
- **Deliverables:** installable debug APK and CI artifact.
- **Acceptance:** clean-checkout CI runs actual Gradle checks and `assembleDebug`; APK installs/launches on API30+ emulator/device. Manual `mode=android` must fail if no Gradle project exists.
- **Tests/evidence:** CI job log and APK artifact; exact tool versions. No documentation-only green result counts.

## Stage 03 — Non-VR playback + audio insertion spike
- **Objective:** stable local movie path before VR complexity.
- **Work:** Media3 wrapper, Player surface, play/pause/seek/volume, lifecycle/errors; identity `AudioProcessor` installed through custom `DefaultRenderersFactory`/`DefaultAudioSink` and a true bypass. Disable offload/passthrough for processor path.
- **Acceptance:** H.264 MP4 plays, seek/track changes work, corrupt/unsupported media fails gracefully; processor identity matches bypass, no underrun.
- **Evidence:** test matrix, Media3/AudioTrack logs; no HRTF claim.

## Stage 04 — Movie library (MediaStore)
- **Work:** ContentResolver repository, content URIs, ContentObserver, metadata/thumbnail cache, API-specific permission and partial access UX.
- **Acceptance:** list/thumbnail/empty/error states correct on API30 and API33+ (including API34+ selected-media case).
- **Evidence:** permission matrix and screenshots/logs.

## Stage 05 — Cardboard renderer, stereo and distortion
- **Objective:** optical/pose geometry spike on a single GLES context.
- **Work:** Cardboard v1.36.0 viewer profile/eye/projection/distortion mesh and sole tracker; GLES3 scene; test grid; determine whether SDK ES2 distortion renderer shares GLES3 context or use Cardboard mesh in GLES3 shader. One tracker only.
- **Acceptance:** viewer-aligned grid visually correct through actual viewer; stable frame timing recorded. Proposed frame target p95 ≤16.67 ms over 5 min, not a presumed result.
- **Evidence:** phone/viewer details, trace, optical review. Emulator does not validate optics/sensors.

## Stage 06 — Video in VR (SurfaceTexture)
- **Work:** one Media3 decoder → one SurfaceTexture/OES texture; GL-thread update; same frame sampled in left/right eye passes; mono/SBS mapping; frame ID and timestamp instrumentation.
- **Acceptance:** decoder count confirms one; both eyes correct; wired AV event offset within ±40 ms; playback and frame timing over 30-min soak (initial short smoke before full soak).
- **Evidence:** flash+click capture, codec/frame logs, Perfetto trace.

## Stage 07 — Head tracking (Cardboard 3DoF)
- **Work:** Cardboard `CardboardHeadTracker` only; timestamp from boot-time domain; axis test, lifecycle, recenter, stale pose fallback, diagnostic sensor presence.
- **Acceptance targets:** 10-min pitch/roll drift ≤2°; optical motion-to-photon p95 <50 ms if measurable; no identity/stale pose during motion; no 6DoF claim.
- **Evidence:** high-speed camera/rig method and uncertainty, logs. No second SensorManager fusion or magnetometer switch.

## Stage 08 — Static theatre environment
- **Work:** theatre geometry/materials, baked lighting/AO, instancing/LOD.
- **Acceptance:** scene + playback meet measured frame deadline; if not, reduce detail per performance ladder.

## Stage 09 — Lighting/materials/screen glow
- **Work:** playback/lobby/interval lighting states and restrained screen glow.
- **Acceptance:** visibly distinct states and frame timings within gate; reflections/dynamic shadows are first to cut.

## Stage 10 — Lobby + seat selection
- **Work:** lobby/library/seat map state and flow in VR and non-VR.
- **Acceptance:** no dead ends, readable gaze/touch targets, permission and empty-library states covered.

## Stage 11 — Scripted aisle transition
- **Work:** virtual camera animation, speed/fade/skip/teleport alternative.
- **Acceptance:** reaches selected seat; comfort feedback collected; explicitly virtual locomotion, no positional-tracking claim.

## Stage 12 — Optional audio processing and ambience
- **Objective:** user-selectable reversible sound enhancement, not mandatory HRTF promise.
- **Work:** after AV sync baseline, evaluate stereo-bus processor; identity bypass, bounded allocation-free processing; separately controlled ambience. No fabricated surround or dialogue isolation. Oboe is not the movie output path.
- **Acceptance:** processor p99 < half PCM block duration, zero underruns in 30-min test, measured group delay and AV sync within ±40 ms on wired route; Bluetooth separately reported. If not met, ship bypass-only and disable ambience.
- **Evidence:** per-route synchronization captures, CPU/underrun log, subjective listening notes.

## Stage 13 — Controls + interval
- **Work:** gaze/head/touch controls, playback states, lighting transition, optional viewer button only if supported.
- **Acceptance:** operability and pause/resume test matrix passes; no hand camera detection.

## Stage 14 — Non-VR parity
- **Work:** ordinary screen playback, library/controls/interval and shared settings.
- **Acceptance:** all applicable features operate without Cardboard tracking/stereo renderer.

## Stage 15 — Performance/thermal tuning
- **Work:** profile 30-minute warm soak and 60-minute extended run; apply degradation order; record battery and thermal status.
- **Acceptance:** stable playback with documented frame/drop/thermal metrics; no unsupported 90 FPS or full-film battery claim. Full targets live in `PERFORMANCE_VALIDATION.md`.

## Stage 16 — Redmi Note 10 device qualification
- **Dependencies:** physical 6 GB target phone, Cardboard viewer/profile, test clips/headphones.
- **Work:** verify actual API/build/GLES/MediaCodec/sensors/route/thermal; run test strategy.
- **Acceptance:** all pass/fail results documented; failed gates remain visible with severity/remediation.

## Stage 17 — Release hardening
- **Work:** signing/release config, version, R8, clean install/upgrade, release notes and hash.
- **Acceptance:** signed APK verified; signing secrets are not committed or pasted to chat.

## Stage 18 — Final review and handover
- **Work:** independent review, resolve/defer findings, synchronize source/docs and Drive, final status.
- **Acceptance:** review closed, hashes/links recorded, no unsupported claims.

**Scope invariant for every stage:** no hand detection; no 6DoF claim; original soundtrack preserved; no upmix of stereo; do not sacrifice stable playback, correct stereo, tracking or AV sync to preserve effects.
