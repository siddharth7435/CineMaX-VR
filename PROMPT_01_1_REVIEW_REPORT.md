# PROMPT_01_1_REVIEW_REPORT — Independent Technical Review Corrections

**Review date:** 2026-12-10 (UTC)

**Repository:** `siddharth7435/CineMaX-VR`

**Active branch:** `arena/a5076b0d-cinemax-vr`

**Prompt scope:** documentation, architecture validation and CI semantics only. No application implementation.

## Executive verdict

**Recommendation: READY WITH GATES — suitable to begin Prompt 02 after the user accepts this review.**

The previous documentation contained material conflicts: it proposed Oboe as the movie spatializer despite Media3 owning decode/clock/output; described a second sensor fusion path alongside Cardboard; and referred to AGP 8.13 while the selected Cardboard Android sample had moved to AGP 9.2. It also had performance numbers without sufficiently explicit measurement qualifiers and a workflow whose successful no-project run could be misread as an APK build.

Prompt 01.1 resolves those design conflicts, provides concrete alternatives and measurement plans, and makes CI status explicit. The package is **not ready for implementation claims, release, or performance guarantees**. Full pinned build compatibility, GL/native integration, audio processing, target-device behavior and every runtime target remain unverified.

## Decisions made

### 1. Audio pipeline

**Selected:** Media3 owns movie demux, decode, buffering, playback clock, seek and standard Android output. Optional processing enters as an app-owned PCM `AudioProcessor` through `DefaultAudioSink.Builder` supplied by a custom `DefaultRenderersFactory`; processing is reversible/off by default, with identity bypass. Keep the same PCM route when enabling/bypassing and disable offload/passthrough/tunneling for processor mode.

**Rejected for v1 movie output:** Oboe/AAudio bridge, custom decoder + Oboe, and OpenAL. They do not automatically receive Media3 decoded PCM or share its playback clock; an explicit ring buffer, sink/routing and AV-clock integration would be necessary. Android `AudioEffect` remains an optional future compatibility layer, not deterministic custom HRTF.

**Content constraints:** preserve original soundtrack; no stereo upmix/fabricated surround; no dialogue isolation or separate dialogue positioning for a pre-mixed track. Ambience is a separately controlled asset. Two independent player tracks are not assumed sample-accurate; disable ambience if sync/routing fails. Bluetooth latency is route-dependent; recommend wired headphones and measure independently rather than applying a guessed correction.

Full rationale, diagrams, limits and experiments: [`AUDIO_PIPELINE_DESIGN.md`](AUDIO_PIPELINE_DESIGN.md).

### 2. Head tracking

**Selected:** Cardboard v1.36.0 `CardboardHeadTracker` is the only primary orientation source. Do not register a second SensorManager rotation-vector or app-owned fusion source. SensorManager can only diagnose gyro/accelerometer presence. Use Cardboard pose for both eye passes, with boot-time timestamps and one coordinate conversion. Ignore returned neck-model position. The app has 3DoF rotation only; virtual aisle locomotion is scripted. If tracker/pose fails, offer non-VR or explicitly labeled fixed-pose diagnostic mode, not a silent alternate tracker. Camera hand detection remains deferred.

Full axes, API lifecycle, fallback and optical validation: [`HEAD_TRACKING_DESIGN.md`](HEAD_TRACKING_DESIGN.md).

### 3. Toolchain

Pinned proposal: AGP 9.2.0 / Gradle 9.4.1 / JDK17; compileSdk36 / Build Tools36.0.0; targetSdk35 / minSdk26; Kotlin2.2.10 via AGP built-in support; Compose compiler plugin2.2.10 / BOM2026.12.00; Media3 1.11.1; Cardboard v1.36.0; NDK28.2.13676358 / CMake3.22.1; GLES3.0 minimum. Official AGP compatibility and Cardboard sample/release sources support the pairing. The complete application + Cardboard project has **not** been compiled; Stage02 must prove it. If it fails, change pins with documented compatibility evidence, one variable at a time.

Full version record and limitations: [`BUILD_TOOLCHAIN.md`](BUILD_TOOLCHAIN.md).

### 4. Performance and validation

Frame, decode, processor CPU/underrun, A/V sync, head drift/latency, memory, thermal and battery gates now have measurement procedures. All numerical values are **proposed targets**, not measurements. The display's nominal 60 Hz is not proof of 60 FPS. No 90 FPS or desktop-class performance claim is made. One video decoder is expected to feed a SurfaceTexture sampled by each eye; the app must verify decoder count, frame freshness, two-eye correctness, frame timing and sync.

Visual quality degrades first: reflections/dynamic shadows, theatre detail, glow/post-processing, then render scale. Playback, stereo, tracking and AV sync are protected. See [`PERFORMANCE_VALIDATION.md`](PERFORMANCE_VALIDATION.md) and [`PERFORMANCE_PLAN.md`](PERFORMANCE_PLAN.md).

### 5. CI semantics

`CINEMAX CI` always runs required-doc/local-link validation. In auto mode with no complete Gradle Android project it writes **documentation-only — no APK compilation was attempted** and skips assembly. With an Android project, it runs Android checks and `assembleDebug`, then uploads APK only on success. Manual `mode=android` fails if the project is absent; `mode=docs` never claims to build an APK. A successful docs job is not a build result.

The historical run [48459050596](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48459050596) passed project detection but skipped Android toolchain/build steps; it did not compile an APK. Run [48554003798](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48554003798) passed docs validation and pinned Markdown lint and skipped APK assembly on an earlier version of the workflow. The latest local workflow adds equivalent lint plus stricter project detection; it passed local documentation validation, markdownlint-cli2 0.18.1 and YAML parsing, but still needs its own GitHub Actions run after push.

## Files delivered/integrated

**New technical documents:**
- [`AUDIO_PIPELINE_DESIGN.md`](AUDIO_PIPELINE_DESIGN.md)
- [`HEAD_TRACKING_DESIGN.md`](HEAD_TRACKING_DESIGN.md)
- [`BUILD_TOOLCHAIN.md`](BUILD_TOOLCHAIN.md)
- [`PERFORMANCE_VALIDATION.md`](PERFORMANCE_VALIDATION.md)
- [`CI_STRATEGY.md`](CI_STRATEGY.md)
- [`PROMPT_01_1_REVIEW_REPORT.md`](PROMPT_01_1_REVIEW_REPORT.md)

**Updated integration set:** `ARCHITECTURE.md`, `TECH_DECISIONS.md`, `TECH_RESEARCH.md`, `PERFORMANCE_PLAN.md`, `DEVELOPMENT_ROADMAP.md`, `RISK_REGISTER.md`, `TEST_STRATEGY.md`, `KNOWN_ISSUES.md`, `TASK_STATUS.md`, `FINAL_RESEARCH_REPORT.md`, `PROJECT_MASTER.md`, `README.md`, `DRIVE_INDEX.md`, `CHANGELOG.md`, `.github/workflows/android-build.yml`.

## Evidence, audit and honest limitations

- **Official documentation/release notes:** AGP 9.2 compatibility; Media3 PCM processor extension points; AAudio PCM I/O/no compressed decode; Cardboard pose API and clock/lifecycle; Compose BOM mapping; Cardboard sample settings. Source URLs are preserved in the design/research files.
- **Desk research/design:** selected integration architecture, one decoder/two eye sampling, processor strategy, Cardboard as the app's single tracking source, target metrics and toolchain assembly.
- **Experimentally verified:** none in this repository for app/build/runtime behavior. No Android project or actual APK exists.
- **Unknown:** exact Gradle project compatibility, Cardboard/GLES context and optical correctness, quaternion JNI ordering until pinned sample is checked, media codec support, DSP CPU/group delay, wired/Bluetooth AV offsets, sensor drift/latency, frame pacing, thermal behavior, battery use and comfort on the target device.
- **Drive/Git state:** the existing remote branch contained Prompt 01/01.1 history (`818bcd0`, `8809d4c`, `af9a12c`, `ffe25e9`), discovered after a non-fast-forward push rejection. Those commits were inspected and preserved by merging remote history into the active local branch. Existing Drive root is unchanged. Six new design/review docs plus revised `TECH_DECISIONS.md` were already uploaded and verified; additional revised document copies and the workflow snapshot were uploaded in the current continuation and their names/IDs/parents verified by Drive search. Final review/status/changelog/index sync plus integrated Git push and latest CI are still pending.

## Prompt 02 gate

**Recommendation: READY WITH GATES.** Once the user accepts, Prompt 02 may create the smallest project and first real CI APK. The first implementation milestone is a clean build of the pinned toolchain plus Cardboard native SDK, followed by an identity Media3 processor and renderer/context spikes. Any failure returns to the relevant decision record. This report does not authorize claiming performance, HRTF quality, device compatibility or an APK before actual evidence exists.

**Do not begin Prompt 02 as part of Prompt 01.1.**
