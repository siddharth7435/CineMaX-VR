# TECH_RESEARCH — Technology-by-Technology Findings

> Evidence grades: **[OFFICIAL]** officially documented · **[VERIFIED]** experimentally verified in this project · **[DESK]** desk-researched but untested · **[UNKNOWN]** requires validation.
> No item in this project is [VERIFIED] yet — no code has been compiled or run. Anything claiming otherwise would be fabrication.

---

## 1. Kotlin & Android SDK

- **[OFFICIAL]** Kotlin is the standard Android language; AGP 9.x (2026) ships built-in Kotlin support (KGP 2.2.10+ runtime, default 2.4.20 in AGP 9.6+). AGP 8.13 (Sep 2025) requires Gradle 8.13, API 36.1. AGP 9.0 (Jan 2026) requires Gradle 9.1.0. Sources: developer.android.com (Kotlin support matrix; migrate-to-built-in-kotlin; AGP release notes).
- **[DESK]** Recommendation: **AGP 8.13 + Gradle 8.13 + Kotlin 2.x** for Prompt 02 (stable, well-documented, matches Cardboard SDK v1.35/v1.36 build tooling which moved to AGP 9.2.0 — see §7; if Cardboard NDK is adopted, align AGP to the Cardboard sample's version). Final pin is TD-01/TD-02.
- **[OFFICIAL]** `minSdk` floor: Cardboard SDK quickstart requires **Android 8.0 / API 26+**. Target device runs API 30/31, so this is safe.

## 2. Jetpack Compose (UI toolkit)

- **[OFFICIAL]** Compose BOM 2025.05.01 (Google I/O 2025) is the current stable line; Material 3 is the design system. Compose is the recommended UI toolkit for new Android apps.
- **[OFFICIAL]** `media3-ui-compose` provides `PlayerSurface` / `ContentFrame` composables that bind a Media3 `Player` to a `SurfaceView`/`TextureView` lifecycle-aware — the idiomatic way to embed video in Compose. Source: developer.android.com/media/media3/ui/surface.
- **[DESK]** CINEMAX VR uses Compose for all 2D UI (lobby, library, seat map, controls, settings, interval screen). The VR theatre itself is **not** Compose — it is a custom OpenGL ES scene (Compose cannot do stereo distortion-corrected 3D). The two worlds communicate via ViewModels + a shared player/session state. See ARCHITECTURE §3.

## 3. AndroidX Media3 / ExoPlayer (playback core)

- **[OFFICIAL]** Media3 (current 1.8.x line) is the maintained successor to ExoPlayer. Four surface entry points: `setVideoSurface`, `setVideoSurfaceHolder`, `setVideoSurfaceView`, `setVideoTextureView`. `SurfaceView` is preferred over `TextureView` for power, frame timing, HDR, and DRM. Source: developer.android.com/media/media3/ui/surface.
- **[OFFICIAL]** Media3 `effect` package (`androidx.media3.effect`, v1.2.0+) provides GPU video effects (contrast/brightness/saturation via `GlEffect`) processed on GLES 3.0+ hardware — useful for future screen-glow/tonemapping passes without a custom pipeline. **[DESK]** CINEMAX VR will primarily use its own GLES renderer for the VR path; Media3 effects are a fallback for the non-VR path.
- **[DESK]** Local-file playback via `MediaItem.fromUri(contentUri)` from MediaStore; HLS/DASH not needed for v1 (local files only).

## 4. OpenGL ES & the Media3 → SurfaceTexture pipeline (core architecture)

- **[OFFICIAL]** `SurfaceTexture` is a surface + GLES texture pair: the producer (MediaCodec decoder) queues buffers; the app calls `updateTexImage()` on the GL thread to acquire the latest frame as a `GL_TEXTURE_EXTERNAL_OES` texture; the transform matrix from `getTransformMatrix()` must be applied when sampling. Source: Android SDK `SurfaceTexture` reference; AOSP SurfaceTexture architecture docs.
- **[OFFICIAL]** Android supports GPU post-processing of video content (including protected content with `EGL_EXT_protected_content` / `GL_EXT_protected_textures`, OEM-dependent) — the foundation for VR video rendering. CINEMAX VR v1 uses **unprotected local files**, so this extension is not required.
- **[DESK]** **Decode-once, render-twice is feasible and is the standard technique:** one ExoPlayer → one `SurfaceTexture` → one OES texture; the GLES renderer binds that texture and draws it twice (left-eye viewport with left-half UVs, right-eye viewport with right-half UVs) plus the distortion pass. No second decode, no frame copy. This is the central performance decision (TD-05). It must be experimentally verified in Stage 06 (frame-time + A/V sync measurement) — until then it remains [DESK], not [VERIFIED].
- **[OFFICIAL]** OES textures require `#extension GL_OES_EGL_image_external : require` and `samplerExternalOES` in GLSL ES 1.0 shaders; GLES 3.0 shaders use the same sampler type with the extension directive. The Adreno 612 supports GLES 3.2, so GLES 3.x shaders are safe.

## 5. Android sensors & 3DoF head tracking

- **[OFFICIAL]** `SensorManager` exposes `TYPE_GYROSCOPE` (calibrated angular velocity), `TYPE_ACCELEROMETER`, `TYPE_MAGNETIC_FIELD`, and `TYPE_ROTATION_VECTOR` (fused quaternion from gyro+accel+magnetometer). `SENSOR_DELAY_GAME` is the appropriate rate for VR.
- **[OFFICIAL/DESK]** Gyro integration drifts (bias + noise accumulate; ~0.01°/s bias → 0.6°/min → 36°/hour). The standard fix is fusion: accelerometer gravity reference corrects pitch/roll (complementary filter: `angle = α·(angle + gyro·dt) + (1−α)·accel_angle`, α≈0.98), magnetometer anchors yaw. Stanford EE267 course notes and Meta's sensor-fusion blog document this thoroughly.
- **[DESK]** For VR, magnetometer yaw correction is **harmful** in many environments (metal in headsets, rooms, furniture perturbs magnetic north). CINEMAX VR will fuse gyro+accel for pitch/roll and leave yaw to gyro integration with a user "recenter" action (TD-06). `TYPE_ROTATION_VECTOR` (which includes magnetometer) will be available as an option but not the default.
- **[OFFICIAL]** This is **3DoF orientation only**. No positional tracking exists on this hardware. All "walking" is scripted locomotion (Stage 11).

## 6. MediaStore (local movie library)

- **[OFFICIAL]** Query `MediaStore.Video.Media` via `ContentResolver` with projection (`_ID`, `DISPLAY_NAME`, `DURATION`, `SIZE`, `DATE_ADDED`); build content URIs with `ContentUris.withAppendedId`. Permissions: `READ_MEDIA_VIDEO` (API 33+) + `READ_MEDIA_VISUAL_USER_SELECTED` (partial access, API 34+); `READ_EXTERNAL_STORAGE` with `maxSdkVersion=32` for older APIs. Thumbnails via `ContentResolver.loadThumbnail` (API 29+). Source: developer.android.com + widely-used MediaStore patterns (2025 tutorials).
- **[DESK]** CINEMAX VR queries once on launch (and on `ContentObserver` change), caches metadata in a repository, and never holds a cursor open. Scoped-storage-safe: only `content://` URIs are passed to ExoPlayer, never raw paths.

## 7. Stereo VR rendering, lens distortion & the Cardboard SDK

- **[OFFICIAL]** The **open-source Cardboard SDK** (github.com/googlevr/cardboard, open-sourced Nov 2019 after Google ended active GVR SDK development) is **still maintained**: v1.35.0 (31 Aug 2026), v1.36.0 (Oct 2026). It provides Android NDK, iOS, and Unity paths. The legacy GVR SDK (incl. `VrPanoramaView`) is deprecated/archived since 2019 and must not be used.
- **[OFFICIAL]** Cardboard NDK quickstart: `CardboardLensDistortion` (eye matrices, projection, distortion meshes), `CardboardOpenGlEs2DistortionRenderer` (GLES 2.0 distortion pass), `CardboardHeadTracker` (pose from IMU). Requires Android 8.0/API 26+. Distortion model: Brown's radial model (k1, k2 coefficients) + viewer profile (screen-to-lens distance, IPD, FOV angles). Source: developers.google.com/cardboard/develop/c/quickstart.
- **[DESK]** CINEMAX VR needs the Cardboard SDK for (a) correct lens distortion per the user's viewer and (b) head-tracker pose. The distortion renderer is GLES 2.0; the theatre renderer will be GLES 3.x — the two must share an EGL context or use `SurfaceTexture.attachToGLContext` carefully (see ARCHITECTURE §5, RISK R-04). Alternative: implement the Brown-model distortion as a custom GLES 3.x shader and skip the NDK entirely (TD-04 weighs both).
- **[OFFICIAL]** Viewer pairing uses a QR code (screen parameters encoded in the QR). The app must support manual entry of viewer parameters as a fallback (QR scanning needs CameraX + ML Kit — optional in v1).

## 8. Binaural audio / HRTF

- **[OFFICIAL]** **Oboe** (Google's C++ wrapper over AAudio, AGDK Libraries) is the recommended low-latency audio path; **OpenSL ES is deprecated** — do not use it for new work. AAudio exclusive mode achieves 3–8 ms round-trip on flagships; mid-tier devices add 10–20 ms. Source: developer.android.com/games/sdk/oboe; developer.android.com/ndk/guides/audio.
- **[DESK]** Android has **no built-in HRTF/binaural API**. Options: (a) custom convolution-based HRTF in an Oboe audio thread (full control, reversible, but significant DSP work); (b) ExoPlayer `AudioProcessor` chain for simpler spatial effects (gain/pan-based, less convincing); (c) third-party spatial audio libraries (licensing + size cost). CINEMAX VR recommends (a) with a bypass toggle, staged: Stage 12 starts with (b)-style screen-anchored panning and graduates to (a) convolution HRTF if the budget allows (TD-07). **No surround upmixing** — stereo sources stay stereo.
- **[DESK]** Theatre ambience is a separate ExoPlayer instance (or second audio track) mixed at the Oboe layer, so movie audio and ambience can be ducked independently.

## 9. Video texture integration (summary)

The full pipeline — ExoPlayer → MediaCodec → SurfaceTexture → OES texture → GLES 3.x shader (with transform matrix) → stereo viewports → Cardboard distortion pass → screen — is documented in ARCHITECTURE §5. Every link is [OFFICIAL] except the end-to-end integration on the Adreno 612, which is [DESK] until Stage 06 measures it.

## 10. What was not researched (explicitly)

- MediaPipe / hand tracking — postponed by brief; not researched, not downloaded.
- Streaming protocols (HLS/DASH), DRM/Widevine — out of scope for v1 local-files-only.
- Vulkan renderer — Adreno 612 supports Vulkan 1.0, but GLES 3.x is sufficient and better documented for this pipeline; Vulkan is a future option, not v1.
- Unity/Unreal — rejected (see TD-03); native Kotlin + GLES keeps APK size and build complexity minimal.

## 11. Source list (primary)

1. developers.google.com/cardboard/develop/c/quickstart — Cardboard NDK quickstart.
2. github.com/googlevr/cardboard/releases — Cardboard SDK release history (v1.36.0).
3. developer.android.com/media/media3/ui/surface — Media3 surface types.
4. developer.android.com (SurfaceTexture reference; AOSP SurfaceTexture arch) — OES texture pipeline.
5. developer.android.com/games/sdk/oboe; developer.android.com/ndk/guides/audio — Oboe/AAudio, OpenSL ES deprecation.
6. developer.android.com/build/kotlin-support; developer.android.com/build/migrate-to-built-in-kotlin — AGP/Kotlin matrix.
7. android-developers.googleblog.com (2025-05, Compose BOM 2025.05.01) — Compose status.
8. web.stanford.edu/class/ee267/notes/ee267_notes_imu.pdf — IMU fusion theory.
9. developers.meta.com/vr/blog/sensor-fusion-keeping-it-simple — drift correction practice.
10. mi.com/global/product/redmi-note-10/specs; gsmarena.com/xiaomi_redmi_note_10-10247 — device specs.
11. notebookcheck.net (Adreno 612) — GPU capability + third-party benchmark aggregation.
