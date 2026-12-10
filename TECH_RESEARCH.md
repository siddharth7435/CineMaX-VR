# TECH_RESEARCH — Technical Findings and Corrections (as of 2026-12-10)

> Evidence grades: **[OFFICIAL]** officially documented · **[VERIFIED]** experimentally verified in this project · **[DESK]** desk-researched but untested · **[UNKNOWN]** requires validation.
> **No Android app code has been compiled or run. There are no [VERIFIED] device/application findings.** The earlier Prompt 01 recommendations for AGP 8.13, app-owned sensor fusion and Oboe movie output are superseded by the records below.

## 1. Build toolchain: AGP/Cardboard compatibility

- **[OFFICIAL]** Android Gradle Plugin 9.2.0 release notes set minimum/default Gradle 9.4.1, JDK 17, SDK Build Tools 36.0.0; max supported API 37.0; KGP runtime dependency 2.2.10.
- **[OFFICIAL]** Cardboard v1.35.0 release notes state its Android Gradle Plugin was upgraded from 8.13.1 to 9.2.0 and note Android Studio Panda 2025.3.x may be required. Cardboard v1.36.0 is the current tag checked on the review date; its Android sample uses compileSdk/targetSdk 35, minSdk 26, Java 17 and `:sdk` native module.
- **Correction:** do not pair AGP 9.2.0 with Gradle 8.13. The pinned stack is AGP 9.2.0 / Gradle 9.4.1 / JDK17. Full rationale and all pins: `BUILD_TOOLCHAIN.md`.
- **[DESK]** Use AGP built-in Kotlin and avoid applying `org.jetbrains.kotlin.android`; pin Compose compiler plugin 2.2.10, BOM 2026.12.00, Media3 1.11.1, Cardboard v1.36.0, NDK 28.2.13676358 and CMake 3.22.1. This exact whole-project dependency graph remains unbuilt.

## 2. Jetpack Compose

- **[OFFICIAL]** Compose library stable versions in the 2026.12.00 BOM include UI/Foundation 1.13.1 and Material3 1.5.0; Kotlin 2.0+ uses the `org.jetbrains.kotlin.plugin.compose` compiler plugin aligned to Kotlin. Source: official Compose release and BOM mapping pages.
- **[OFFICIAL]** Media3 provides Compose/UI surface APIs; regular phone playback can use the lifecycle-aware Player surface. CINEMAX VR's stereo scene remains a GLES renderer, not a composable canvas.
- **[DESK]** Compose is for lobby/library/seat map/settings/controls/interval UI; immutable state/intents bridge to player and native renderer.

## 3. Media3 / ExoPlayer: movie clock and decoded PCM

- **[OFFICIAL]** Media3 stable line on the review date is 1.11.1; ExoPlayer delegates to injected MediaSource, renderers, sinks and LoadControl components.
- **[OFFICIAL]** `DefaultAudioSink.Builder.setAudioProcessors()` accepts processors for PCM audio. The sink can be installed by overriding `DefaultRenderersFactory.buildAudioSink()`. Media3 docs explicitly restrict processing chains to PCM playback, not offload/passthrough; this is the supported integration layer for app-owned sample processing.
- **[OFFICIAL]** Media3 audio-offload preferences are configurable in TrackSelectionParameters; offload and tunnelled/passthrough paths can bypass application PCM processing. Disable them when the processor path is active and retain the same PCM route for bypass.
- **[DESK]** Select Media3 as the movie AV master: it owns demux, codec scheduling, buffers, presentation timestamps, seeks and the standard AudioTrack sink. Do not duplicate its movie audio on Oboe. The processor has not been implemented; group delay and actual output route behavior need measured tests.
- **[OFFICIAL]** Android `AudioEffect` attaches to an audio session but availability/control/behavior is platform and effect dependent; it is not a deterministic custom HRTF engine. Use only as optional future capability, not a product requirement.

## 4. Oboe/AAudio/OpenAL and why they are not the movie audio pipeline

- **[OFFICIAL]** AAudio is a PCM stream API. Android docs explicitly list compressed-audio decoding as a function it does not perform. Oboe wraps AAudio when available and falls back to OpenSL ES; Android docs deprecate OpenSL ES for new designs. Low-latency paths use a high-priority data callback, queried stream format/rate, and bounded buffers.
- **[OFFICIAL]** Oboe/AAudio low latency depends on device, format, callback and route; Bluetooth may not support the low-latency performance mode. Actual stream parameters must be queried after open, and device route changes can change sample rate/buffer.
- **[DESK]** Oboe is not a plug-compatible sink for Media3 decoded audio. A Media3-to-Oboe bridge needs a copied/owned PCM ring buffer, backpressure/underflow behavior, output route management and a clock/AV sync solution. A full custom audio decoder/MediaExtractor + MediaCodec + Oboe route is technically possible but too high-risk for the playback-first v1.
- **[DESK]** OpenAL Soft also consumes application-fed audio buffers; it does not solve Media3's decoded-sample handoff or playback clock, and adds native dependency/route integration. Not selected.
- Detailed, tested-path alternatives and Bluetooth implications: `AUDIO_PIPELINE_DESIGN.md`.

## 5. Head tracking: one pose authority

- **[OFFICIAL]** Cardboard Head Tracker API documentation says it consumes accelerometer and gyroscope, fuses with a Kalman filter, predicts a pose at the requested timestamp, returns a quaternion, and exposes `pause`, `resume`, and `recenter`. Android timestamps must use boot-time clock. Its right-handed OpenGL world is +X right, +Y up, +Z backward; forward is −Z.
- **[OFFICIAL]** Android also provides `TYPE_ROTATION_VECTOR` and raw gyro/accel via SensorManager. That is an alternative, not something to add to the Cardboard pose simultaneously.
- **Correction:** select Cardboard's tracker as the sole VR orientation source. Do not run or blend a separate app fusion/rotation-vector pipeline. SensorManager presence query may diagnose sensors only. If tracking unavailable, use non-VR/fixed-pose diagnostic fallback; do not silently switch filters.
- **[OFFICIAL]** Cardboard's returned pose may include a neck-model position adjustment; it is not physical translation. CINEMAX v1 consumes orientation only. The product is 3DoF, not 6DoF.
- **[UNKNOWN]** exact quaternion array ordering at JNI boundary must be verified against pinned v1.36.0 sample/header before use; SDK API comment states four floats for quaternion but omits component labels. Redmi Note sensor quality, drift and optical latency are unknown.
- Full single-source contract/test plan: `HEAD_TRACKING_DESIGN.md`.

## 6. Video texture and stereo reuse

- **[OFFICIAL]** Media3 supports Surface, SurfaceView, TextureView and GL-related output paths; Android SurfaceTexture uses a producer BufferQueue and GL_TEXTURE_EXTERNAL_OES. `updateTexImage()` and transform matrix are applied on the GL thread owning the texture.
- **[DESK]** One Media3 decoder can output one SurfaceTexture frame that the renderer samples once in each eye draw. This reuses the same decoded frame and avoids a second decoder; it does not avoid two-eye rasterization or Cardboard distortion costs. Need validate with decoder-instance and frame-id logs on target hardware.
- **[OFFICIAL]** Cardboard NDK exposes per-eye projection and eye-from-head matrices, distortion mesh, distortion renderer, and OES eye texture support on Android. Cardboard v1.36.0 quickstart uses a native renderer and GL path.
- **[UNKNOWN]** end-to-end GLES3 scene + Cardboard ES2 distortion renderer on one context and Media3 OES SurfaceTexture path has not been exercised. Stage05/06 spikes are mandatory.

## 7. Sensors and degrees of freedom

- **[OFFICIAL]** Android SensorManager exposes accelerometer, gyroscope, magnetometer, rotation vector; sensor values and coordinate definitions are documented. Cardboard already owns the selected app tracking fusion.
- **[DESK]** Magnetic yaw can be disturbed by metal objects; no magnetometer correction is used in primary Cardboard mode. This is not a claim that Cardboard has perfect absolute yaw.
- **[OFFICIAL]** accelerometer/gyro phone tracking provides orientation, not true position. Scripted aisle locomotion is a virtual camera animation only.

## 8. MediaStore/local files

- **[OFFICIAL]** `MediaStore.Video.Media`/ContentResolver provide video metadata and content URIs; API 33+ uses `READ_MEDIA_VIDEO`; API34+ may include selected-media partial access; API≤32 may need `READ_EXTERNAL_STORAGE` with maxSdkVersion. `loadThumbnail` exists on API29+.
- **[DESK]** Query/cursor lifetime, partial permission, async thumbnails and content-URI playback need Stage04 tests across API30, 33, 34/36.

## 9. Audio semantics, spatialization and synchronization

- **[OFFICIAL]** Media3 processors operate on decoded PCM, not compressed passthrough. Android audio output routing and session/effect APIs are documented, but not a guarantee of identical effect support across OEMs.
- **[DESK]** Optional HRTF should process the complete movie stereo bus as a stereo presentation/virtual speaker pair. It cannot independently position dialogue buried in a mixed soundtrack; no channel upmix or fake dialogue stem. Identity/bypass keeps processing reversible. Processor CPU cost and group delay need measurement.
- **[DESK]** Theatre ambience must remain a separate audio asset/control. Two Media3 tracks may be mixed by Android but are not guaranteed a shared sample-accurate in-app clock; if test fails, disable ambience or implement an explicit shared sink/mixer.
- **[UNKNOWN]** wired and Bluetooth route-specific latency, sample rate, buffer and AV offset on Redmi Note 10. Bluetooth is not assumed low-latency; recommend wired headphones and measure routes separately.
- Full processing path, options, limitations and experiment: `AUDIO_PIPELINE_DESIGN.md`.

## 10. Explicit non-goals preserved

- No MediaPipe, hand models or camera hand tracking.
- No streaming/DRM in v1; local files only.
- No fabricated surround channels; no independent dialogue positioning claim from mixed program audio.
- No official IMAX certification or Dolby certification claims.
- No 6DoF positioning; one high-quality theatre remains the visual target.

## 11. Primary source list

1. AGP 9.2.0 compatibility: https://developer.android.com/build/releases/agp-9-2-0-release-notes
2. Cardboard releases and v1.36.0 source: https://github.com/googlevr/cardboard/releases
3. Cardboard Android NDK quickstart: https://developers.google.com/cardboard/develop/c/quickstart
4. Cardboard C head tracker: https://developers.google.com/cardboard/reference/c/group/head-tracker
5. Cardboard v1.36.0 sample: https://github.com/googlevr/cardboard/blob/v1.36.0/hellocardboard-android/build.gradle
6. Compose release/BOM: https://developer.android.com/jetpack/androidx/releases/compose ; https://developer.android.com/jetpack/compose/bom/bom-mapping
7. Media3 release history: https://developer.android.com/jetpack/androidx/releases/media3
8. Media3 custom components: https://developer.android.com/media/media3/exoplayer/customization
9. Media3 audio processor integration sample: https://developer.android.com/media/implement/editing-app
10. DefaultAudioSink API: https://developer.android.com/reference/androidx/media3/exoplayer/audio/DefaultAudioSink.Builder
11. Android AAudio: https://developer.android.com/ndk/guides/audio/aaudio/aaudio
12. Android audio effects: https://developer.android.com/reference/android/media/audiofx/AudioEffect
13. Android sensors: https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion
14. Redmi Note 10 official specs: https://www.mi.com/global/product/redmi-note-10/specs/
