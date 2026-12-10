# PROJECT_MASTER — CINEMAX VR

> Authoritative product scope, principles and stage gates. **Prompt 01.1 technical review corrections are complete in documentation; Prompt 02 has NOT started.** Recommendation and open gates are in `PROMPT_01_1_REVIEW_REPORT.md`.

## 1. Vision

Build a polished Android VR cinema for a phone-based Cardboard-compatible viewer: one carefully optimized theatre, one large curved screen, local movie playback, optional reversible headphone processing, and a complete lobby-to-seat journey. Target device is the Redmi Note 10 (Snapdragon 678 / Adreno 612), but no physical-device validation has occurred.

The final deliverable is an installable Android APK with VR (stereo, distortion-corrected, 3DoF head orientation) and non-VR viewing modes.

## 2. Product scope and boundaries

### 2.1 Theatre and journey

One theatre environment with seats, aisles, screen, acoustic panels, simple materials and baked lighting. Journey: lobby → local library → seat selection → optional scripted aisle transition → seated playback → controls/interval → resume. Do not promise photorealism or desktop graphics. Use comfort choices (skip/fade/slow movement).

### 2.2 Playback and audio

- Local files via MediaStore/content URIs; Media3 manages movie demux, decode, buffering, seeking, clock and output.
- One video decode is sampled for both eye renders; this integration must be validated.
- Preserve source soundtrack. Optional processing is reversible, disabled by default, and must not destructively alter source files.
- No fabricated surround from ordinary stereo. No dialogue-isolation or independent dialogue positioning claim for a pre-mixed soundtrack.
- Use Media3 PCM `AudioProcessor` insertion for optional processing; no assumed Media3-to-Oboe bridge. See `AUDIO_PIPELINE_DESIGN.md`.
- Theatre ambience is a distinct, controllable asset. A separate player is not a sample-accurate single mixer; disable it if sync/routing is problematic.
- Measure AV sync and processing delay; wired and Bluetooth outputs reported separately. Bluetooth latency is variable and never corrected by an unmeasured fixed guess.

### 2.3 Head tracking

- **One primary orientation source:** Cardboard SDK `CardboardHeadTracker` v1.36.0, using Cardboard-managed gyro/accelerometer fusion and timestamp prediction. No parallel SensorManager rotation-vector or app-owned fusion.
- Product is **3DoF orientation only**, not 6DoF. Returned neck-model position is ignored. Aisle movement is scripted virtual locomotion.
- If tracker/sensors unavailable, offer non-VR playback or explicitly labeled fixed-pose diagnostic mode; no silent second-source fallback.
- No camera hand detection/MediaPipe; interaction remains gaze/head/touch (optional viewer button if available).

### 2.4 Explicitly out of scope

Streaming/DRM, multiple theatres, true positional tracking, camera-based hand detection, fabricated channels/dialogue stems, official IMAX/Dolby claims, and desktop-class graphics.

## 3. Engineering principles

1. **Playback first:** stable movie, correct stereo, reliable tracking, AV sync, processing, then theatre effects.
2. **One owner:** Media3 owns movie playback clock/output; Cardboard owns head orientation. No casually bridged second audio or tracking engine.
3. **Decode once, render twice:** one decoder/texture; each eye is a separate draw, not a separate decode.
4. **Reversible processing:** bypass/default identity; never modify source.
5. **Evidence over claims:** distinguish documented, desk-researched, measured, and unknown. A green docs job is not an APK build.
6. **Quality degrades safely:** reduce environment detail/shadows/reflections/post-processing first; never sacrifice playback, stereo correctness, tracking or AV sync.
7. **Reviewable:** GitHub is source of truth; Drive mirrors current documents and later test evidence.

## 4. Toolchain and evidence status

Pinned proposal: AGP 9.2.0 / Gradle 9.4.1 / JDK 17 / compileSdk 36 / Build Tools 36.0.0 / targetSdk 35 / minSdk 26 / Kotlin 2.2.10 built-in / Compose BOM 2026.12.00 / Media3 1.11.1 / Cardboard v1.36.0 / NDK 28.2.13676358 / CMake 3.22.1 / GLES 3.0 minimum. These pins are source-researched, not proven by an actual project build. See `BUILD_TOOLCHAIN.md`.

## 5. Quality priorities

1. Stable movie playback.
2. Correct stereo and video frame reuse.
3. Reliable head tracking.
4. Measured audio/video synchronization.
5. Optional audio processing.
6. Theatre ambience and graphics.

The display's nominal 60 Hz yields a 16.67 ms frame interval, not a claim of achieved FPS. No 90 FPS claim. Performance targets and tests are in `PERFORMANCE_VALIDATION.md`.

## 6. Stage gates

| # | Stage | Gate |
|---|---|---|
| 01 | Infrastructure/research/architecture | Docs and review gates recorded; no application code |
| 02 | Project skeleton + CI | Real debug APK assembled by CI; install/launch smoke test |
| 03 | Non-VR Media3 playback | Local H.264 clip, seek and graceful failure tested |
| 04 | MediaStore library | Permissions, partial access and thumbnails tested |
| 05 | Cardboard/GLES renderer | Viewer profile, stereo, distortion and frame timing tested |
| 06 | Video in VR | One decode/two-eye reuse and AV sync measured |
| 07 | Cardboard head tracking | Axis/recenter/lifecycle/drift/latency measured; 3DoF only |
| 08–09 | Theatre and lighting | Scene quality within measured budgets |
| 10–11 | Lobby/seat/locomotion | Flow and comfort validated; virtual movement only |
| 12 | Optional audio processing | Identity/bypass, processor budget and route-specific sync pass |
| 13–14 | Controls/interval/non-VR parity | Interaction and parity matrices pass |
| 15–16 | Performance/device qualification | Soak and full physical Redmi Note 10 report |
| 17–18 | Release/handover | Hardened APK, documented release, synchronized docs |

Detailed dependencies and acceptance criteria are in `DEVELOPMENT_ROADMAP.md` and `TEST_STRATEGY.md`.

## 7. Open gates

- Prompt 01.1 recommendation is **READY WITH GATES** for beginning Prompt 02 (not for release or technical claims); see review report.
- Exact pinned project build and Cardboard/GLES interop need Stage 02/05 spikes.
- Actual device codec, tracking, performance, audio routing and comfort are unknown.
- Physical viewer profile/test assets are required for later stages, not for the project skeleton.
