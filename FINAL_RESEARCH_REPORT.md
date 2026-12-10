# FINAL_RESEARCH_REPORT — CINEMAX VR Prompt 01.1

> **Scope:** independent technical review corrections and architecture validation. No Android app was implemented or built. Evidence grades: **[OFFICIAL]** authoritative API/release documentation; **[DESK]** reasoned design based on sources, untested; **[EXPERIMENT]** actually run with evidence; **[UNKNOWN]** remains unvalidated. This repository contains no Android implementation experiment or target-device result. Repository/CI/Drive operations may be verified separately by their logs.

## 1. Executive decision

The corrected architecture is **technically coherent enough to proceed to Prompt 02 after user review**, but it is **not device-validated and not a build-ready implementation**. Prompt 01.1 selects: Media3-owned movie playback with optional reversible PCM `AudioProcessor`; Cardboard SDK as the single orientation source; pinned AGP/Gradle/JDK/SDK/Kotlin/Compose/Media3/Cardboard native toolchain; explicit performance/AV/sensor validation and honest docs-only CI semantics.

**Recommendation: NOT READY for Prompt 02 at this moment.** This is a process gate, not a claim of technical infeasibility: Prompt 01.1 must first complete its self-audit, docs CI, branch push, and Drive mirror verification, and the user must review/approve the architecture and pins. Once those are done, recommend **READY to start Stage 02 only** (project skeleton and actual build), not ready to claim performance, tracking, audio, or product readiness.

No Prompt 02 implementation is started here.

## 2. Corrected architecture decisions

### 2.1 Movie audio path

**Selected:** Media3 owns compressed-media demux/decode, buffering, seek and presentation clock. A custom `AudioProcessor` is injected through `DefaultAudioSink.Builder` in a custom `DefaultRenderersFactory`. Processing is PCM-only; offload/passthrough/tunneling must be disabled in the processing path. Processor is off by default, reversible and bypassable; it must be real-time-safe and its group delay, CPU and route AV sync measured.

**Rejected for v1:** custom Media3-to-Oboe audio bridge / custom decoder because Oboe/AAudio do not decode compressed tracks, and a second output stream would require explicit PCM handoff, buffering, output route and AV-clock integration. Android `AudioEffect` is optional/vendor-dependent, not the chosen custom DSP. OpenAL also needs a PCM feed and does not solve the clock/handoff.

**Content limits:** preserve original soundtrack; no fabricated surround, no upmix from stereo, no dialogue isolation/independent dialogue positioning for a mixed track. Theatre ambience remains a separate optional asset. Two player tracks do not promise sample-accurate synchronization; disable or replace with an explicit shared sink if measured alignment fails. Bluetooth has variable route latency; wired headphone route is recommended and each route must be measured separately.

Details, alternatives, path and test protocol: `AUDIO_PIPELINE_DESIGN.md`.

### 2.2 Tracking and degrees of freedom

**Selected:** Cardboard SDK `CardboardHeadTracker` is the only orientation source. It owns gyro/accelerometer fusion and requested-time pose prediction. No parallel Android `TYPE_ROTATION_VECTOR`, app fusion, or magnetometer blend. SensorManager may check sensor presence diagnostically only. Use 3DoF orientation; ignore the SDK neck-model position for camera translation; scripted aisle walk is virtual locomotion, not tracked position. If tracking fails, offer non-VR or a clearly identified fixed-pose diagnostic mode.

The Cardboard C pose API takes viewport orientation, returns quaternion/position, and requires Android boot-time timestamps. The exact quaternion component order at the native boundary must be confirmed from pinned v1.36 source/sample before implementation; it is not guessed here. Recenter, lifecycle, drift and optical latency have not been tested.

Details and measured plan: `HEAD_TRACKING_DESIGN.md`.

### 2.3 Toolchain pins

- AGP 9.2.0 / Gradle 9.4.1 / JDK 17
- SDK platform 36 / Build Tools 36.0.0 / compileSdk 36 / targetSdk 35 / minSdk 26
- AGP built-in Kotlin, Kotlin/KGP runtime 2.2.10; Compose compiler plugin 2.2.10
- Compose BOM 2026.12.00 (Compose UI/Foundation 1.13.1, Material3 1.5.0)
- Media3 1.11.1; Cardboard v1.36.0
- NDK 28.2.13676358 / CMake 3.22.1; GLES 3.0 minimum

AGP 9.2.0 release notes give Gradle 9.4.1/JDK17/Build Tools36/KGP2.2.10; Cardboard v1.35 sample moved from AGP8.13.1 to 9.2.0; v1.36 sample uses Java17 and SDK35. This exact project set is still unbuilt. Cardboard module migration and GLES3-context interop require Stage02/05 tests. Full pin/source matrix: `BUILD_TOOLCHAIN.md`.

## 3. Performance requirements (targets, not claims)

- Protect stable playback, correct stereo, tracking and AV sync before optional environment quality.
- Nominal panel assumption is 60 Hz (~16.67 ms/frame); stereo means two eye renderings per display frame, not 120 FPS. No 90 FPS claim.
- Proposed gates include dropped video frames ≤0.1% over a 30-minute 1080p H.264 run; p95 frame interval ≤16.67 ms; processor p99 under half its PCM block and zero underruns; wired AV offset ±40 ms; motion-to-photon p95 <50 ms if optically measured; memory, thermal and battery protocol.
- All numbers are unmeasured. Query actual device codec/GLES/sensor details and record runs. Reduce shadows/reflections/detail/post-processing/render scale first; never alter source playback, eye correctness, tracking or sync to save graphics.

Protocols and status table: `PERFORMANCE_VALIDATION.md`; summary budgets: `PERFORMANCE_PLAN.md`.

## 4. CI semantics

CI has two honest states: docs lint/structure checks always run; Android build runs only if an Android Gradle project exists in auto mode. Manual `mode=android` means an APK is expected and fails if project/wrapper/app module are absent. A docs-only run states “no APK compilation was attempted” and is never presented as APK evidence. The earlier run `48459050596` was a successful no-op/project detection, not an APK build. Prompt 01.1 must validate documentation CI; Stage02 must produce the first actual `assembleDebug` artifact.

## 5. Deliverables in this review

New docs: `AUDIO_PIPELINE_DESIGN.md`, `HEAD_TRACKING_DESIGN.md`, `BUILD_TOOLCHAIN.md`, `PERFORMANCE_VALIDATION.md`, `CI_STRATEGY.md`, `PROMPT_01_1_REVIEW_REPORT.md`.

Revised integration docs: `ARCHITECTURE.md`, `TECH_DECISIONS.md`, `TECH_RESEARCH.md`, `PERFORMANCE_PLAN.md`, `DEVELOPMENT_ROADMAP.md`, `RISK_REGISTER.md`, `TEST_STRATEGY.md`, `KNOWN_ISSUES.md`, `TASK_STATUS.md`, `FINAL_RESEARCH_REPORT.md`, `README.md`, `.github/workflows/android-build.yml`, and `DRIVE_INDEX.md`.

## 6. Validation performed vs outstanding

### Performed (research, not app experiments)

- Official AGP 9.2 compatibility, Cardboard v1.36 header/sample, Media3 PCM processor API/sample, AAudio scope, Compose BOM mapping and Android sensor/audio API references were inspected.
- Read-only local repository/branch/history/worktree inventory completed before edits.
- Documentation content was revised to avoid the earlier Oboe/custom-fusion/toolchain conflicts.
- Local consistency validator, pinned markdownlint, and workflow YAML syntax checks passed.

### Not performed

- No Android compile, APK, emulator, app installation, physical Redmi Note 10 test, Cardboard viewer test, audio-route capture, AV-sync test, HRTF listening test, motion-to-photon measurement, benchmark, thermal or battery measurement.
- GitHub Actions run [48554003798](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48554003798) passed docs validation/project detection and explicitly skipped APK assembly because there is no Android project. It is not an APK build.
- Exact pinned dependency graph and Cardboard renderer/context integration remain unverified.
- Six new documents plus the revised `TECH_DECISIONS.md` copy were uploaded and destination listings verified; the existing Drive index was updated in place and read back successfully. Remaining revised Prompt 01 document copies are pending because the Drive connector rate-limited further file uploads during this turn.
- Commit `af9a12c` is pushed to the existing branch `arena/a5076b0d-cinemax-vr`.

## 7. Evidence and primary sources

- AGP compatibility: https://developer.android.com/build/releases/agp-9-2-0-release-notes
- Cardboard release/quickstart/head tracker: https://github.com/googlevr/cardboard/releases ; https://developers.google.com/cardboard/develop/c/quickstart ; https://developers.google.com/cardboard/reference/c/group/head-tracker
- Media3 custom components/audio processing: https://developer.android.com/media/media3/exoplayer/customization ; https://developer.android.com/media/implement/editing-app ; https://developer.android.com/reference/androidx/media3/exoplayer/audio/DefaultAudioSink.Builder
- AAudio: https://developer.android.com/ndk/guides/audio/aaudio/aaudio
- Compose BOM: https://developer.android.com/jetpack/compose/bom/bom-mapping
- Android sensors/audio effects: https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion ; https://developer.android.com/reference/android/media/audiofx/AudioEffect

## 8. Prompt 02 gate

Proceed only after: (1) docs audit/CI passes; (2) all files are pushed on the existing branch; (3) Drive copies and index links are uploaded and verified; (4) the user reviews/approves the architecture and pin choices. Then Prompt02 scope is only project skeleton + first real APK build. Performance/audio/tracking quality remain unknown until their specific tests.
