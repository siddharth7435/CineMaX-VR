# TECH_DECISIONS — CINEMAX VR (Prompt 01.1 corrections)

> Each record states decision, evidence/source, alternatives, limitations/performance, and validation. These are **review-stage design decisions**, not experimentally validated implementations.

## TD-01 — Android build toolchain

- **Decision:** AGP 9.2.0 + Gradle wrapper 9.4.1 + JDK 17; compileSdk 36 / Build Tools 36.0.0; targetSdk 35; minSdk 26; AGP built-in Kotlin (KGP runtime 2.2.10) plus Compose compiler plugin 2.2.10; Compose BOM 2026.12.00; Media3 1.11.1; Cardboard v1.36.0 pinned tag; NDK 28.2.13676358 + CMake 3.22.1; GLES 3.0 minimum.
- **Evidence/source:** official AGP 9.2 release matrix specifies Gradle 9.4.1/JDK17/Build Tools36/KGP2.2.10; Cardboard v1.35 release note updated Android sample AGP 8.13.1→9.2.0; v1.36 Android sample uses compile/target35/min26; official Compose BOM map and Media3 release page establish chosen pins.
- **Alternatives:** AGP8.13.1/Gradle8.13; AGP9.2 with separate kotlin-android plugin; compile/target37; no native Cardboard.
- **Reasoning:** align the project with Cardboard's current Android sample baseline while applying the exact AGP compatibility matrix; avoid the previous AGP8.13 / Cardboard9.2 mismatch.
- **Performance:** build-only except native SDK size/startup effects; pinned NDK dependency adds build time/CI cache size, not runtime audio path.
- **Limitations/risks:** v1.36.0 SDK module may require sample Gradle migration; compile/target36 behavior and CMake compatibility are not proven. Pinned versions are proposals until CI clean build passes.
- **Validation:** Stage 02 clean CI build of app + Cardboard SDK using exact pins, tests/lint, then local Android Studio build; log exact tool versions.
- **Source:** `BUILD_TOOLCHAIN.md`.

## TD-02 — SDK levels and rendering capability

- **Decision:** minSdk 26 / compileSdk 36 / targetSdk 35; require GLES 3.0 at VR entry, use GLES 3.x renderer. Offer non-VR mode if runtime GLES/sensors are insufficient.
- **Evidence/source:** Cardboard Android quickstart min API26; Cardboard sample compile/target35; AGP 9.2 supports API37; GLES3.0 is compatible with AGP/API target and Cardboard sample documents GLES3 requirements.
- **Alternatives:** target36 immediately; minSdk30 (target-specific only); GLES2-only rendering.
- **Reasoning:** API26 preserves Cardboard floor; compile36 modern SDK; target35 matches Cardboard's current sample and avoids introducing API36 behavior changes without UI review. GLES3 is required for chosen video/scene pipeline.
- **Limitations:** target35 is a conservative first behavior pin, not a Play Store policy claim. Device GLES version is desk-researched, not queried on user's unit.
- **Validation:** Stage 02 install/launch on API30/31 and API36; Stage05 query actual GLES renderer/version and test GLES3 context.

## TD-03 — UI and renderer separation

- **Decision:** Compose/Material3 for 2D lobby/library/seat/controls; native GLES3 for VR environment; Media3 player state shared through repository/ViewModel boundaries.
- **Evidence/source:** Android Compose docs and Media3 PlayerSurface; Cardboard sample uses native rendering for stereo/distortion.
- **Alternatives:** Unity/Unreal; Compose-only VR; Views/XML; Vulkan.
- **Reasoning:** Compose is suitable for app UI; native GLES gives the per-eye and lens pipeline without shipping a game engine. Keep GL independent of UI state.
- **Performance:** UI should be quiescent in seated playback; GL must meet measured frame deadlines.
- **Limitations:** combined Compose/native lifecycle complexity; Vulkan not needed for first version.
- **Validation:** Stage03 non-VR screen, Stage05 stereo renderer, lifecycle recreation tests.

## TD-04 — Cardboard SDK ownership (tracking + viewer geometry)

- **Decision:** Pin Cardboard SDK v1.36.0 and use its head tracker, viewer profile parsing, eye/projection matrices and distortion mesh. Primary tracking is Cardboard only. Attempt its GLES2 distortion renderer in the single GLES3 context; if context/runtime behavior is incompatible, use Cardboard-provided eye/lens data and a GLES3 distortion pass derived from the returned mesh.
- **Evidence/source:** official Cardboard release notes (v1.36.0 current; v1.35 Android sample moved to AGP9.2); NDK quickstart documents tracker, pose, eye matrices and distortion renderer; GLES3 retains GLES2 API compatibility by specification.
- **Alternatives:** custom tracker + custom viewer QR parsing; Android rotation-vector primary; legacy GVR; always custom distortion shader.
- **Reasoning:** one maintained open SDK owns headset tracking and viewer-specific optical data; avoid two fusion sources and hand-reimplemented distortion/profile parsing.
- **Performance:** native tracker and mesh distortion should be lightweight but not measured; SDK/NDK increases build complexity.
- **Limitations:** old SDK release notes/sample do not prove the exact GLES3-context interop on target; API behavior on Redmi Note 10 unknown.
- **Validation:** Stage05 use Cardboard profile/test grid; assert exactly one tracker; inspect orientation continuity; distortion optical test through actual viewer; compare SDK distortion renderer and mesh fallback only if needed.

## TD-05 — Video decode once, draw for each eye

- **Decision:** One Media3 video decoder to one SurfaceTexture/OES texture; update on GL thread and sample the same current frame in left/right eye draws; Cardboard eye projection/distortion then presents.
- **Evidence/source:** Android `SurfaceTexture`/Media3 surface API; Cardboard NDK stereo sample; no API requires a second decoder for stereo viewports.
- **Alternatives:** separate decoder per eye; CPU-copy frames; use two full player instances.
- **Reasoning:** decoder is source media once; stereo is a render transform, not two video streams. Avoid duplicated decode cost and clocks.
- **Performance:** decode once; two scene/quad draws and distortion remain; total GPU work still must be measured.
- **Limitations:** OES texture sharing, frame timing, viewport/UV mapping and decoder count unverified on Adreno 612.
- **Validation:** Stage06 log one decoder instance, compare per-eye frame IDs/timestamps, verify mono/SBS eye mapping, A/V sync ±40 ms and 30-min playback.

## TD-06 — Tracking: Cardboard is the sole pose authority

- **Decision:** Cardboard `CardboardHeadTracker` (gyro + accelerometer fusion / predicted pose); no SensorManager rotation-vector fusion in parallel, no magnetometer correction. SensorManager presence query is diagnostics only. If unavailable, fallback to non-VR/fixed-pose debug mode.
- **Evidence/source:** Cardboard C API docs state accelerometer/gyro, Kalman fusion, timestamp-predicted quaternion, OpenGL coordinate frame and pause/resume/recenter; Android docs define rotation vector separately.
- **Alternatives:** Android `TYPE_ROTATION_VECTOR`; app-owned complementary/Kalman fusion; magnetic heading; blended systems.
- **Reasoning:** Cardboard tracker is synchronized with Cardboard viewer/rendering geometry and supports target-time prediction. One source avoids double rotation and incompatible coordinate frames.
- **Performance:** SDK filter is internal; app samples once per display frame; actual CPU/latency unknown.
- **Limitations:** no physical translation; Cardboard position output includes a neck model and is ignored in v1. Yaw drift/comfort on target unknown; no magnetometer correction.
- **Validation:** Stage07 axis-direction test, 10-minute drift, recenter, lifecycle pause/resume, motion-to-photon optical measurement. See `HEAD_TRACKING_DESIGN.md`.

## TD-07 — Audio: Media3 PCM processor, no Oboe movie bridge

- **Decision:** Media3 manages movie demux/decode/buffering/AV clock/AudioTrack. Add optional reversible PCM processing with `DefaultAudioSink.Builder.setAudioProcessors` through custom `DefaultRenderersFactory.buildAudioSink`. Keep movie processor off by default. Disable offload/passthrough/tunneling when processing is active. No Oboe/OpenAL on movie path.
- **Evidence/source:** official Media3 custom components and `DefaultAudioSink.Builder` docs; official Android AAudio docs state it is PCM stream input/output and does not decode; Android `AudioEffect` APIs are session/device-dependent.
- **Alternatives:** platform AudioEffect-only; custom `MediaExtractor`+`MediaCodec`+PCM ring+Oboe output; OpenAL Soft.
- **Reasoning:** supported PCM injection point preserves one Media3 playback clock and avoids a custom audio master. Oboe is useful for PCM output, not a drop-in ExoPlayer decoded-audio tap.
- **Performance:** app processor adds bounded CPU work; output uses framework AudioTrack routing. Oboe native dependency avoided. Bluetooth low-latency is not assumed.
- **Limitations:** HRTF implementation, processor group delay, exact channel handling, Bluetooth sync and ambience track alignment are unknown. Full dialogue separation impossible from a pre-mixed soundtrack.
- **Validation:** Stage03 identity processor/bypass; Stage12 HRTF A/B, allocation/CPU/underruns; wired/Bluetooth AV test start/mid/end and seek. See `AUDIO_PIPELINE_DESIGN.md`.

## TD-08 — Movie library: MediaStore only

- **Decision:** query `MediaStore.Video.Media` using ContentResolver; use content URIs, modern permission split and partial-access handling; cache metadata and refresh on change.
- **Evidence/source:** official MediaStore/scoped-storage API docs.
- **Alternatives:** raw file paths / all-files access; SAF-only library.
- **Reasoning:** permission-minimal scoped storage and good local-library UX.
- **Performance:** metadata query and async thumbnails; no media bytes loaded wholesale.
- **Limitations:** Android 13/14 permission variants require UI handling.
- **Validation:** Stage04 API30 + API33/34/36 permission and mixed-container tests.

## TD-09 — Build/test pipeline: explicit docs-only vs. real Android build

- **Decision:** GitHub Actions `CINEMAX CI` with always-run docs validation; separate conditional Android build. Auto mode builds only if valid project files exist; manual `mode=android` fails if project is absent; docs mode never calls itself an APK build. Upload APK only after successful `assembleDebug`.
- **Evidence/source:** previous smoke run 48459050596 passed while skipping all Android tasks; user review correctly identified it as misleading for build status. GitHub Actions supports conditions/job summaries.
- **Alternatives:** one workflow called “Android build” that silently skips; docs-only green check reported as APK; local-only builds.
- **Reasoning:** make check semantics auditable and avoid implying a build exists.
- **Performance:** N/A.
- **Limitations:** current docs-only check cannot validate AGP/SDK until Stage02; GitHub hosted runner has separate dependency/network behavior from sandbox.
- **Validation:** current run must show docs job pass and summary “no APK attempted”; explicit android dispatch without Gradle project must fail; Stage02 auto run must execute `./gradlew ... assembleDebug` and upload APK.
- **Source:** `CI_STRATEGY.md`.

## TD-10 — Interaction: gaze/head/touch, no hand tracking

- **Decision:** gaze dwell + head pointing + touch (and optional viewer button only if supported); no camera hand detection.
- **Evidence/source:** product scope; Cardboard viewer button interaction docs; no camera permission required.
- **Alternatives:** MediaPipe/camera hands (deferred); controller required; voice-only controls.
- **Reasoning:** uses existing phone/viewer interfaces and avoids camera/model cost and privacy scope.
- **Performance:** negligible; no CV inference.
- **Limitations:** gaze dwell comfort and clicker compatibility unknown.
- **Validation:** Stage13 usability/comfort tests with both VR and touch fallback.
