# DEVELOPMENT_ROADMAP — The 18 Stages (Prompt 01.1 review revision)

> Each stage has an objective, dependency, work, deliverables, acceptance, tests, risks and evidence. Prompt 01.1 is architecture correction/review only; it does **not** implement the application. A stage is not complete without a build, test log, measurement or device result.

---

## Stage 01 — Infrastructure, Research & Architecture ✅ COMPLETE (Prompt 01; review corrections in Prompt 01.1)

- **Objective:** Establish repository/Drive, research base, architecture, and stage gates.
- **Deliverables:** Core documents, 18-stage roadmap, CI scaffold, Drive root `CINEMAX-VR-PROJECT` + existing subfolders. Prompt 01.1 adds audio/tracking/toolchain/performance/CI detail and corrected decision records.
- **Evidence:** Prompt 01 work was previously delivered; this review is a documentation correction. No app code or APK. Current Prompt 01.1 files, commit/push and Drive mirrors must be verified at handoff.
- **Gate:** Independent review of Prompt 01.1 package. Prompt 02 must not begin before explicit review/approval.

## Stage 02 — Project skeleton + CI build

- **Objective:** Compilable Android project and actual debug APK.
- **Dependencies:** Stage 01 review gate; pins in `BUILD_TOOLCHAIN.md`.
- **Work:** Create Gradle wrapper 9.4.1; AGP9.2.0, JDK17, SDK36/Build Tools36, min26/target35, built-in Kotlin2.2.10; Compose BOM2026.12.00, Media3 1.11.1, Cardboard v1.36.0, NDK28.2.13676358/CMake3.22.1; modules `:app`, `:ui`, `:media`, `:vr`, `:audio`, `:common` (no independent tracking-fusion module); Compose placeholder; CI exact build.
- **Acceptance:** Clean CI `test`/`lint`/`assembleDebug` succeeds; APK installs/launches on API30+; auto CI executes real build, not docs-only skip.
- **Evidence:** CI run URL + APK artifact in Drive `08_BUILDS`; exact tool versions logged.

## Stage 03 — Non-VR playback core

- **Objective:** Reliable local video playback with basic controls.
- **Work:** Media3 player wrapper; non-VR PlayerSurface; play/pause/seek/volume; player lifecycle/errors; identity PCM processor spike and clean bypass.
- **Acceptance:** H.264 MP4 plays start-to-finish and seeks; corrupt/unsupported content gives graceful error; bypass path causes no unintended processing.
- **Tests:** MP4/MKV, short/long, seek, app pause/resume; processor input format/reset tests. No Oboe movie route.

## Stage 04 — Movie library (MediaStore)

- **Objective:** Browse local movie content.
- **Work:** ContentResolver/MediaStore repository, content URIs, ContentObserver, metadata/thumbnails, partial-access and empty/denied states.
- **Acceptance:** Correct list and playback on API30 and API33+/34+ permission variants.
- **Evidence:** Permission matrix, screenshots and log in Drive `07_TESTING`.

## Stage 05 — Cardboard renderer, stereo + distortion spike

- **Objective:** Correct viewer-specific stereo and lens distortion on one GLES3 rendering context.
- **Work:** Cardboard v1.36 native init, viewer QR/profile, head tracker lifecycle wiring (one source), test grid, left/right projection, attempt Cardboard ES2 distortion renderer in GLES3 context; if incompatible, validate Cardboard mesh + GLES3 distortion pass.
- **Acceptance:** axis/projection order correct, straight lines and eye alignment through actual viewer; 60 Hz-frame target evaluated for 5 min, with p95 and missed-vsync logged (not claim 90 FPS).
- **Evidence:** Perfetto/FrameTimeline, viewer/profile details, optical notes in Drive `07_TESTING`.

## Stage 06 — Video-in-VR (SurfaceTexture pipeline)

- **Objective:** Movie on theatre screen with one decoder and correct AV sync.
- **Work:** Media3 → one SurfaceTexture/OES texture → one update per GL frame and two eye samples; mono/SBS UV logic; frame timestamps; AV flash+click measurement.
- **Acceptance:** one decoder verified; both eyes consume same current frame correctly; wired AV offset within ±40 ms; 30-minute playback results include dropped frames/thermal phase.
- **Evidence:** route, clip hash, AV measurement, decoder count, perf log.

## Stage 07 — Head tracking (3DoF, Cardboard only)

- **Objective:** Stable Cardboard-managed orientation.
- **Work:** Cardboard `CardboardHeadTracker` only; timestamp domain CLOCK_BOOTTIME; per-frame target-time pose; one known-axis quaternion test; recenter/lifecycle; no SensorManager fusion or magnetometer toggle.
- **Acceptance:** 10-min pitch/roll drift target ≤2°; motion-to-photon p95 target <50 ms if optically measurable; invalid/stale pose fallback to non-VR; record unknowns honestly.
- **Evidence:** sensor/pose logs, controlled motion/optical measurement, device/build/profile.

## Stage 08 — Theatre environment (static)

- **Objective:** One theatre with baked/static environment.
- **Work:** Low-poly seats, panels, carpet, screen, baked lighting/AO, batching/LOD.
- **Acceptance:** full theatre + video meets measured frame/power gates or quality tier degrades per `PERFORMANCE_PLAN.md`.

## Stage 09 — Lighting, materials & screen glow

- **Objective:** Playback/lobby/interval lighting states and screen glow.
- **Work:** Lightweight materials; dim/bright/interval presets; glow quality tier; no costly reflections by default.
- **Acceptance:** visually distinct states while frame and thermal gates remain; reduce graphics before touching playback/tracking.

## Stage 10 — Lobby + seat selection UI

- **Objective:** Pre-show flow in VR and non-VR.
- **Work:** lobby, library, seat map/seat state, gaze/touch/viewer-button only where supported.
- **Acceptance:** lobby → library → seat → playback with no dead ends in both modes.

## Stage 11 — Scripted aisle walk + seated transition

- **Objective:** Optional virtual walk to selected seat.
- **Work:** scripted scene/camera path, fade/skip/teleport/comfort controls.
- **Acceptance:** comfortable usability review. This is virtual locomotion, not 6DoF position tracking.

## Stage 12 — Optional spatial audio (PCM processor, reversible)

- **Objective:** Optional headphone presentation that preserves source and AV sync.
- **Work:** Media3 `DefaultAudioSink` PCM processor; identity/bypass; format/layout handling; only then low-cost stereo HRTF experiment; separate ambience player/control; route/AV measurements. Movie audio does not move to Oboe.
- **Acceptance:** processor optional/reversible; no invented surround, no dialogue-separation claim; wired AV offset ±40 ms; CPU p99 below half block; zero underruns; Bluetooth results separate; bypass if failure.
- **Evidence:** processor traces, source/format, route, blind/controlled listening notes in Drive `06_AUDIO`/`07_TESTING`.

## Stage 13 — Playback controls + interval

- **Objective:** Gaze/head/touch controls and interval experience.
- **Work:** controls, pause/interval/resume, lighting state, skip/volume/brightness.
- **Acceptance:** gaze and touch path usable; no camera/hand tracking. Head movement alone may point at UI but is not a second tracker.

## Stage 14 — Non-VR cinema mode parity

- **Objective:** Share content and controls without VR-only stereo/tracking.
- **Work:** normal Media3 surface, theatre framing, library/seat/control parity.
- **Acceptance:** checklist complete; tracker is paused and no sensor loop runs outside VR.

## Stage 15 — Performance/thermal tuning

- **Objective:** Sustained playback with measured quality tiers.
- **Work:** 30-minute warm soak + 60-minute extended run, Perfetto, thermal/memory/audio/battery traces, apply graphics-first degradation ladder.
- **Acceptance:** measured frame/drop/audio/thermal/battery data; no crash or hidden sync/tracking failure. 60 Hz target evaluated; not a 90 FPS promise.

## Stage 16 — Physical Redmi Note 10 validation

- **Objective:** Full validation on actual target phone/viewer/headphones.
- **Dependencies:** Build and playback stages; physical hardware.
- **Work:** device fingerprint/GLES/codec/sensor query, wired + Bluetooth, lens profile, all AV/tracking/performance tests.
- **Acceptance:** every pass criterion in `TEST_STRATEGY.md` met or deviations logged with severity/plan.
- **Evidence:** signed report with raw logs in Drive `07_TESTING`.

## Stage 17 — Release hardening + packaging

- **Objective:** Versioned signed release APK.
- **Work:** signing, R8, release notes, clean-install/upgrade, APK hash and GitHub Release. Store signing secrets securely; never commit keys.

## Stage 18 — Final review + handover

- **Objective:** Close review findings and synchronize docs/assets.
- **Work:** independent code/research review, resolve/defer issues, verify GitHub/Drive mirrors, final status.
- **Acceptance:** all findings addressed or explicit deferred reason; final commit and Drive index verified.

---

*Prompt 01/01.1 cover research and architecture only. Stages 02–18 are planned and not started. Do not begin Prompt 02 until the user accepts the review.*
