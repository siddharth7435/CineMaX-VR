# CINEMAX VR

> **A polished Android VR cinema for phone-based viewers:** one optimized theatre, local movie playback, optional reversible headphone processing, and non-VR viewing.

**Current state:** Prompt 01.1 independent technical review documentation is in progress. No Android app code, Gradle project or APK exists. Do not treat research or a docs-only CI run as a build or device validation. See [`PROMPT_01_1_REVIEW_REPORT.md`](PROMPT_01_1_REVIEW_REPORT.md).

## Product scope

| Area | Decision |
|---|---|
| Target | Xiaomi Redmi Note 10 (6 GB variant), specs desk-researched; physical unit not tested |
| VR | Cardboard-compatible viewer, stereo and lens distortion, **3DoF orientation only** |
| Tracking | One source: Cardboard SDK `CardboardHeadTracker`; no parallel SensorManager fusion |
| Video | Local files via MediaStore; Media3 owns playback; planned one decode sampled for both eye renders |
| Audio | Original soundtrack preserved; optional reversible Media3 PCM processor; no fabricated surround or dialogue isolation |
| Ambience | Separate optional layer; not assumed sample-accurately mixed with movie track |
| Interaction | Gaze/head/touch; camera-based hand detection explicitly deferred |
| UI/graphics | Kotlin + Compose; planned GLES 3.x renderer; toolchain is pinned in docs but not build-tested |

## Quality priorities

1. Stable movie playback.
2. Correct left/right stereo.
3. Reliable head tracking.
4. Measured audio/video sync.
5. Optional audio processing.
6. Theatre graphics and effects.

If performance is constrained, simplify theatre detail, shadows, reflections, render scale and post-processing first. No 90 FPS or desktop-graphics claim. “Decode once” describes one video decoder, not zero-cost stereo rendering.

## What it is not

- Not an official IMAX product or Dolby-certified.
- Not 6DoF positional tracking; phone IMU tracking is rotational 3DoF. Aisle travel is scripted virtual locomotion.
- Not a source of fabricated surround channels. A mixed soundtrack does not support dialogue isolation or independent dialogue placement.
- Not camera hand detection/MediaPipe. Hand detection remains deferred.
- Not yet an application implementation; no APK has been compiled.

## Repository map

| File | Purpose |
|---|---|
| [`PROJECT_MASTER.md`](PROJECT_MASTER.md) | Scope, principles and stage gates |
| [`PROMPT_01_1_REVIEW_REPORT.md`](PROMPT_01_1_REVIEW_REPORT.md) | Decisions, evidence, review outcome and Prompt 02 recommendation |
| [`AUDIO_PIPELINE_DESIGN.md`](AUDIO_PIPELINE_DESIGN.md) | Media3 PCM pipeline, alternatives, limitations and validation |
| [`HEAD_TRACKING_DESIGN.md`](HEAD_TRACKING_DESIGN.md) | Single Cardboard pose source, coordinates, lifecycle and test plan |
| [`BUILD_TOOLCHAIN.md`](BUILD_TOOLCHAIN.md) | Pinned Android toolchain proposal and official compatibility references |
| [`PERFORMANCE_VALIDATION.md`](PERFORMANCE_VALIDATION.md) | Measurable targets and profiling procedure; all targets are unmeasured |
| [`CI_STRATEGY.md`](CI_STRATEGY.md) | Docs-only validation versus actual APK build semantics |
| [`DEVICE_PROFILE.md`](DEVICE_PROFILE.md) | Target-device research and physical verification checklist |
| [`FINAL_RESEARCH_REPORT.md`](FINAL_RESEARCH_REPORT.md) | Prompt 01.1 evidence-graded summary |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Module ownership and system flows |
| [`TECH_DECISIONS.md`](TECH_DECISIONS.md) | Decisions, alternatives, limitations and validation |
| [`TECH_RESEARCH.md`](TECH_RESEARCH.md) | Evidence-graded technical findings and sources |
| [`DEVELOPMENT_ROADMAP.md`](DEVELOPMENT_ROADMAP.md) | 18 stages and acceptance gates |
| [`PERFORMANCE_PLAN.md`](PERFORMANCE_PLAN.md) | Priorities and degradation ladder |
| [`RISK_REGISTER.md`](RISK_REGISTER.md) | Risks and mitigations |
| [`TEST_STRATEGY.md`](TEST_STRATEGY.md) | Test levels and pass/fail gates |
| [`TASK_STATUS.md`](TASK_STATUS.md) | Live status |
| [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md) | Open issues/unknowns |
| [`DRIVE_INDEX.md`](DRIVE_INDEX.md) | Existing Drive root and document mirror links |
| [`.github/workflows/android-build.yml`](.github/workflows/android-build.yml) | CI: documentation validation and conditional real Android build |

## Build status

The sandbox has no Android SDK/JDK/Gradle and cannot reach the SDK/Maven artifact hosts. CI therefore has two explicit states: docs validation only when there is no Android project, or actual Gradle checks and `assembleDebug` once a project exists. Explicit manual `mode=android` fails if no project is present. A green documentation check is **not** an APK build. See [`CI_STRATEGY.md`](CI_STRATEGY.md) and [`BUILD_TOOLCHAIN.md`](BUILD_TOOLCHAIN.md).

## Project infrastructure

- GitHub (source of truth): https://github.com/siddharth7435/CineMaX-VR
- Existing Google Drive root: https://drive.google.com/drive/folders/1q2ZnHkgSLivDK6JVn_wSE22nLVVtLzXJ — see [`DRIVE_INDEX.md`](DRIVE_INDEX.md)

## Evidence standard

Every claim is labeled as officially documented, desk-researched, experimentally measured, or unknown. No physical-device testing, audio sync, HRTF, sensor behavior, performance, thermal, or battery result has been measured. Prompt 02 must not be started automatically; the review recommendation is in the report.
