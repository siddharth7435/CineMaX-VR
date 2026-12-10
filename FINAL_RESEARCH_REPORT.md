# FINAL_RESEARCH_REPORT — CINEMAX VR Prompt 01.1

> **Evidence standard:** [OFFICIAL] documented by a primary source · [DESK] research/design only · [EXPERIMENT] test performed with method/log · [UNKNOWN] unresolved. In this review, there are no application [EXPERIMENT] results: no Android project has been built, no device connected and no runtime benchmark performed.

## 1. Executive summary

Prompt 01.1 resolves three conflicting recommendations in the Prompt 01 package: movie audio will remain under Media3 with an optional PCM `AudioProcessor` in its sink; Cardboard `CardboardHeadTracker` is the one primary pose source; and the proposed Android build uses a matched AGP 9.2.0 / Gradle 9.4.1 / JDK 17 toolchain. It replaces ambiguous performance claims with measurable targets and makes CI distinguish documentation checks from actual APK assembly.

**Conclusion:** the architecture is coherent enough to begin Prompt 02 after the user accepts the review package. This is **not** evidence that the application will build, meet performance gates, provide HRTF, or work on the Redmi Note 10. Those remain open validation gates.

## 2. Decisions and evidence grades

| Area | Decision | Evidence status / limitation |
|---|---|---|
| Movie audio | Media3-managed decode/clock/output; optional reversible PCM processor via `DefaultAudioSink` injection; no Oboe movie bridge | [OFFICIAL] Media3 supports PCM AudioProcessors; [OFFICIAL] AAudio/Oboe is PCM I/O, not compressed decoder; [DESK] chosen integration; no processor tested. |
| Audio semantics | Preserve original mix; no stereo-to-surround fabrication; no dialogue isolation/independent dialogue placement in a mixed soundtrack; theatre ambience separately controlled | Scope decision. Two separate AudioTracks are not assumed sample-accurate; disable ambience if sync/routing fails. |
| Head tracking | One Cardboard v1.36.0 `CardboardHeadTracker`; no parallel SensorManager fusion; orientation-only 3DoF; no camera hands | [OFFICIAL] SDK API documents gyro/accel fusion, predicted pose and lifecycle; [DESK] app choice; no phone drift/latency test. |
| Toolchain | AGP9.2.0 + Gradle9.4.1 + JDK17; SDK36/build-tools36; target35/min26; Kotlin2.2.10 built-in; Compose BOM2026.12.00; Media3 1.11.1; Cardboard1.36; NDK28.2/CMake3.22.1 | Official compatibility/release docs; complete project compatibility [UNKNOWN] until clean CI build. |
| Video | One Media3 decoder to SurfaceTexture/OES, reused by each eye draw | API architecture is documented; end-to-end Adreno/Cardboard integration [DESK] only. |
| Performance | Explicit targets for frame pacing, sync, processor time, drift, memory, thermal and battery with measurement procedures | All figures are targets, not results; see `PERFORMANCE_VALIDATION.md`. |
| CI | Docs validation always distinct from conditionally executed real Android build; explicit expected build without project fails | Workflow implementation is reviewed in-repo; no APK can be built until Stage02 adds Gradle project. |

## 3. Main technical documents

- `AUDIO_PIPELINE_DESIGN.md` — full path, Media3/AudioEffect/custom PCM/Oboe/OpenAL alternatives, limitations, Bluetooth and AV validation.
- `HEAD_TRACKING_DESIGN.md` — single Cardboard tracker, frame clock, coordinates, lifecycle, fallback and optical measurement.
- `BUILD_TOOLCHAIN.md` — explicit version pins and compatibility rationale.
- `PERFORMANCE_VALIDATION.md` — measurable targets, instrumentation, decode-once/two-eye validation and degradation priorities.
- `CI_STRATEGY.md` — docs-only vs APK semantics.
- `TECH_DECISIONS.md`, `ARCHITECTURE.md`, `TECH_RESEARCH.md`, `PROJECT_MASTER.md`, roadmap, tests and risks integrate the choices.

## 4. Source-backed findings

### Android build

- AGP 9.2.0 release notes specify Gradle 9.4.1, JDK17, Build Tools36.0.0 and KGP2.2.10 compatibility: https://developer.android.com/build/releases/agp-9-2-0-release-notes
- Cardboard v1.35 release notes move its Android sample to AGP9.2.0; v1.36.0 is pinned. The v1.36.0 sample uses Java17, compile/target35, min26: https://github.com/googlevr/cardboard/releases ; https://github.com/googlevr/cardboard/blob/v1.36.0/hellocardboard-android/build.gradle
- Official Compose BOM map lists 2026.12.00 and aligned Compose UI/Foundation/Runtime 1.13.1, Material3 1.5.0: https://developer.android.com/jetpack/compose/bom/bom-mapping
- Media3 release page lists stable 1.11.1: https://developer.android.com/jetpack/androidx/releases/media3

### Media3 and PCM audio

- Media3 supports custom renderers/sinks and `AudioProcessor` injection; official example overrides `DefaultRenderersFactory.buildAudioSink`: https://developer.android.com/media/media3/exoplayer/customization ; https://developer.android.com/media/implement/editing-app ; https://developer.android.com/reference/androidx/media3/exoplayer/audio/DefaultAudioSink.Builder
- PCM processing can be bypassed by offload/passthrough; exact behavior and target-version config must be tested. Android AAudio is PCM stream I/O, not compressed decoding: https://developer.android.com/ndk/guides/audio/aaudio/aaudio
- Thus a Media3-to-Oboe movie bridge is not assumed; it would require explicit PCM transfer, routing and clock synchronization. Wired/Bluetooth latency is unknown.

### Cardboard tracking

- Cardboard API includes viewport orientation in pose call and documents pose timestamp, pause/resume/recenter; Android must use boot-time timestamps. C header: https://github.com/googlevr/cardboard/blob/v1.36.0/sdk/include/cardboard.h ; API: https://developers.google.com/cardboard/reference/c/group/head-tracker
- This confirms an API capability, not our app's chosen axes, JNI quaternion order, optical latency or target-device drift. The app must verify those during implementation.

## 5. Repository/workflow state and completed validation

- Active branch: `arena/a5076b0d-cinemax-vr`; initial workspace base `3660291476ba147eefc80b588b48495ca1a96eda`.
- A non-fast-forward push exposed existing remote Prompt 01/01.1 history (`818bcd0`, `8809d4c`, `af9a12c`, `ffe25e9`). These commits and their useful work were inspected and preserved by merging remote history. Current corrections and the final CI mode fix were pushed on the same branch through `e38e47a`.
- Local checks passed: `python3 scripts/validate_docs.py`, `markdownlint-cli2` 0.18.1, YAML parse of all workflow jobs, and `git diff --check`.
- Final auto-mode run [48574422214](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48574422214) succeeded: docs validation and Markdown lint passed; project detector reported no complete Android project and APK assembly was skipped. Manual expected-build run [48574427467](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48574427467) correctly failed project detection because the Android project is absent. Both are docs/project-state checks, not APK builds. Earlier run `48459050596` was likewise a no-op.
- Existing Drive root is unchanged. Current Prompt 01.1 document copies and verification status are cataloged in `DRIVE_INDEX.md`; Drive listing/search is used to verify names, IDs and destination parents. No build/APK artifact is present.

## 6. Not completed / not claimed

- No Android app code, Gradle project, APK, install, emulator or target-device test.
- No Redmi Note 10 sensor/codec/GLES/audio route/performance/battery/thermal measurements.
- No Cardboard optical distortion, motion-to-photon or comfort validation.
- No actual audio DSP/HRTF implementation, dialogue extraction, ambience sync, or AV sync measurement.
- No result is described as experimentally verified. Proposed numerical thresholds are planning targets only.

## 7. Recommendation for Prompt 02

**READY WITH GATES to begin Prompt 02**, after user accepts the review report. Prompt 02 should first make the pinned build reproducible and compile the smallest Android skeleton plus Cardboard native dependency in CI. If exact pins fail, revise with official compatibility evidence and update `BUILD_TOOLCHAIN.md`/decision records. Do not promise an APK until an `assembleDebug` artifact exists. Prompt 02 does not include the later performance/audio/tracking validation, and none of those results are implied by this recommendation.

**Do not start Prompt 02 automatically.** The user's next decision is whether to accept this review and proceed.
