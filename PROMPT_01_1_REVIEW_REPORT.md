# PROMPT_01_1_REVIEW_REPORT — Independent Technical Corrections & Architecture Validation

**Date:** 2026-12-10 UTC

**Branch:** `arena/a5076b0d-cinemax-vr`
**Scope:** review and documentation corrections only. No application implementation.

## Executive recommendation

**NOT READY for Prompt 02 yet.** The design review is complete, but final docs validation/CI, current-branch push, and Drive mirror verification still need to finish, and the user must review/approve the decisions. Once those gates pass, the recommendation is **READY for Prompt 02's project skeleton + first real build only**. This does not certify runtime performance or device compatibility.

No Prompt 02 work has started. No Android app has been compiled; no APK, emulator, physical phone, headset, audio route, benchmark, AV sync or tracking test has run.

## Findings and corrections

### 1. Movie audio: selected Media3 PCM processor path

- **Decision:** Media3 owns compressed-media demux/decode/buffering/seeking and the AV clock. Optional processing is inserted as a custom PCM `AudioProcessor` through `DefaultAudioSink.Builder` and a custom `DefaultRenderersFactory`. Processor is off by default, reversible, bypassable, format-aware and bounded; passthrough/offload/tunneling are disabled for its PCM path.
- **Why:** Media3 officially exposes the PCM processor extension. AAudio/Oboe provide PCM stream I/O, not compressed decoding; bridging ExoPlayer samples to Oboe would require a ring buffer, sink/clock handoff, route handling and explicit AV sync. That complexity is not justified for v1 movie playback.
- **Alternatives:** Android session `AudioEffect` (device-dependent, not deterministic custom HRTF); custom demux/decoder+Oboe output (rejected high complexity); OpenAL (needs PCM feed and does not solve the handoff).
- **Limits:** No processing result or HRTF quality has been tested. Preserve original soundtrack; no fabricated surround, no stereo upmix, no dialogue separation/positioning from mixed tracks. Theatre ambience is separate and a second player is not sample-accurately synchronized by guarantee. Bluetooth latency is variable; wired headphones recommended.
- **Validation:** identity/bypass first, then optional spatial processor; measure p99 CPU, underruns, filter delay and wired/Bluetooth AV offset externally. Disable processing/ambience if gates fail.

See `AUDIO_PIPELINE_DESIGN.md`, `TECH_DECISIONS.md` TD-07.

### 2. Tracking: one source, explicit 3DoF

- **Decision:** Cardboard v1.36 `CardboardHeadTracker` is the sole orientation provider. It owns its gyro+accelerometer fusion and predicted pose. No parallel Android rotation-vector or app-owned fusion; SensorManager is diagnostic presence-only. If tracker fails, leave VR or offer a clearly labeled fixed-pose diagnostic mode.
- **Scope:** orientation-only 3DoF. Ignore Cardboard neck-model position; scripted aisle locomotion is not physical positional tracking. No hand/camera tracking.
- **Limitations:** Target-device drift/latency unmeasured. Cardboard pose C API includes viewport orientation and uses boot-time timestamps. Quaternion array component order is intentionally left as a pre-implementation check against pinned source/sample; do not guess.
- **Validation:** known-axis mapping, 10-minute drift/recenter/lifecycle tests, and optical motion-to-photon measurement on the actual device.

See `HEAD_TRACKING_DESIGN.md`, `TECH_DECISIONS.md` TD-06.

### 3. Toolchain: compatible pins, first build remains required

Selected AGP 9.2.0 + Gradle 9.4.1 + JDK17; SDK/compile36, Build Tools36.0.0, target35/min26; AGP built-in Kotlin/KGP runtime2.2.10 and Compose compiler plugin2.2.10; Compose BOM2026.12.00; Media3 1.11.1; Cardboard v1.36.0; NDK28.2.13676358/CMake3.22.1; GLES3.0 minimum. AGP 9.2 release notes match Gradle9.4.1/JDK17; Cardboard v1.35 sample moved to AGP9.2 and v1.36 sample uses Java17/API35/min26. The complete project dependency graph is **not built**; Stage02 CI and Stage05 GLES interop spike are mandatory. TargetSdk35 is a conservative first behavior pin, not a Play compliance claim.

See `BUILD_TOOLCHAIN.md`.

### 4. Performance and quality

All thresholds are **proposed gates**, not results. Target is nominal 60 Hz; 16.67 ms display frame, stereo eye passes per frame. No 90 FPS or desktop graphics claim. Stable playback, correct stereo, tracking and sync outrank optional rendering. Reduce environment geometry/detail, shadows, reflections, screen glow/post effects and render scale first. Audio DSP is optional and bypassable.

`PERFORMANCE_VALIDATION.md` defines measurement protocols for decoder/drop counts, frame timing, CPU/GPU, memory, wired/Bluetooth AV sync, pose drift/optical latency, thermal and battery. No target-device measurements exist.

### 5. CI truthfulness

CI now distinguishes always-run docs validation from actual Android project build. `auto` builds only when a complete Gradle wrapper/settings/app module exists. Explicit `mode=android` fails if no build is possible; `mode=docs` never claims an APK. The previous run 48459050596 was a successful project-detection no-op, not a compiled artifact.

## Documents delivered

New technical docs: `AUDIO_PIPELINE_DESIGN.md`, `HEAD_TRACKING_DESIGN.md`, `BUILD_TOOLCHAIN.md`, `PERFORMANCE_VALIDATION.md`, `CI_STRATEGY.md`, plus this review report.

Updated integration: `ARCHITECTURE.md`, `TECH_DECISIONS.md`, `TECH_RESEARCH.md`, `PERFORMANCE_PLAN.md`, `DEVELOPMENT_ROADMAP.md`, `RISK_REGISTER.md`, `TEST_STRATEGY.md`, `KNOWN_ISSUES.md`, `TASK_STATUS.md`, `FINAL_RESEARCH_REPORT.md`, `README.md`, `.github/workflows/android-build.yml`, `DRIVE_INDEX.md`, `CHANGELOG.md`.

## Evidence status

- **Official sources inspected:** AGP 9.2 compatibility/release notes, Cardboard v1.36 header/sample/quickstart/head-tracker API, Media3 customization/audio processor API/example, AAudio, Compose BOM, Android sensors/audio effects.
- **Desk-researched decisions:** all selected architecture/toolchain choices.
- **Experimentally verified application behavior:** none.
- **Unknown:** exact Gradle project compatibility, target device codec/GLES/sensor values, audio processing and route sync, Cardboard visual/pose timing, performance/thermal/battery.

The full source list and research/detail are in `TECH_RESEARCH.md` and the design docs.

## Prompt 02 prerequisites

1. Local docs validator, Markdown lint and workflow syntax checks passed. GitHub Actions run [48554003798](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48554003798) passed docs validation and clearly did not attempt an APK build.
2. Changes are pushed as `af9a12c` on the **existing branch only** (`arena/a5076b0d-cinemax-vr`).
3. The Drive index has links for all six new documents; their destination folder listings are verified. The revised `TECH_DECISIONS.md` copy is verified. The existing Drive index file was updated in place and read back successfully.
4. Remaining revised Prompt 01 document copies are not synchronized. The Drive connector rate-limited further file uploads in this turn; no additional upload was sent after the explicit error. Resume remaining copies after the connector allows uploads again. Existing Drive root remains unchanged.
5. User reviews/approves the selected pins and architecture.

**Recommendation remains NOT READY for Prompt 02** until Drive sync is complete and the user approves. Then proceed to Stage02 only: create skeleton and compile the first debug APK. Do not infer device readiness from documentation or docs-only CI success.
