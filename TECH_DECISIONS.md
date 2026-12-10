# TECH_DECISIONS — CINEMAX VR

> Each decision: **Decision · Alternatives · Evidence · Reasoning · Performance implications · Risks · Required validation.**
> Status: all decisions are **Prompt 01 recommendations (desk-researched)** pending ChatGPT review + experimental validation in the stages noted.

---

## TD-01 — Language & build toolchain

- **Decision:** Kotlin 2.x, AGP 8.13, Gradle 8.13, JDK 17. (If Cardboard NDK is adopted, align AGP to the Cardboard sample's AGP 9.2.0 line — see TD-04.)
- **Alternatives:** AGP 9.x + built-in Kotlin (newer, less field history); Java (rejected — Kotlin is the Android standard).
- **Evidence:** [OFFICIAL] AGP/Kotlin compatibility matrix (developer.android.com); Cardboard v1.35/v1.36 release notes (AGP 8.13.1 → 9.2.0).
- **Reasoning:** AGP 8.13 is the most battle-tested stable line matching the Cardboard samples; JDK 17 is the LTS Android Studio bundles.
- **Performance:** No runtime impact (build-time only).
- **Risks:** AGP 9 built-in Kotlin changes DSL (`kotlin-android` plugin removal) — avoid until the ecosystem settles.
- **Validation:** Stage 02 CI build must succeed on the pinned versions.

## TD-02 — SDK levels

- **Decision:** `minSdk 26` (Android 8.0, Cardboard floor), `compileSdk 35`, `targetSdk 35`. Revisit `targetSdk 36` after Play-policy check (sideloaded APK — no Play enforcement, but `targetSdk` still governs behaviour changes).
- **Alternatives:** `compileSdk/targetSdk 36` (newest); `minSdk 30` (device floor — rejected, needlessly excludes API 26–29 devices and Cardboard sample compatibility).
- **Evidence:** [OFFICIAL] Cardboard quickstart (API 26+); AGP 8.13 supports API 36.1.
- **Reasoning:** API 26 floor maximizes device coverage; 35 is stable and fully documented.
- **Performance:** None.
- **Risks:** Android 15/16 behaviour changes (edge-to-edge, photo picker) — handle in Stage 02.
- **Validation:** Stage 02 install + launch on API 30/31 device/emulator.

## TD-03 — UI toolkit & engine

- **Decision:** Jetpack Compose (Material 3) for all 2D UI; custom OpenGL ES 3.x renderer for the VR theatre. No game engine.
- **Alternatives:** Unity (rejected: +30 MB runtime, C# toolchain, slower iteration for a cinema app); Views/XML (rejected: Compose is the recommended toolkit); Vulkan (rejected for v1: GLES 3.x suffices, better docs for this pipeline).
- **Evidence:** [OFFICIAL] Compose BOM 2025.05.01; `media3-ui-compose` `PlayerSurface`.
- **Reasoning:** Compose gives a polished lobby/library/seat-map fast; a custom GL renderer gives full control of the stereo/distortion budget.
- **Performance:** Compose UI is idle during VR playback (no recomposition cost in the GL loop).
- **Risks:** Two-world complexity (Compose + GL) — mitigated by the module boundary (ARCHITECTURE §2).
- **Validation:** Stages 03 (Compose playback) and 05 (GL stereo) independently.

## TD-04 — VR SDK: Cardboard (open-source) vs. custom-only

- **Decision (recommended):** Adopt the **open-source Cardboard SDK v1.36** for **lens parameters + head tracker**, but implement the **distortion pass as a custom GLES 3.x shader** (Brown model) inside the theatre renderer, rather than using Cardboard's GLES 2.0 distortion renderer. Fallback: full Cardboard NDK integration if the custom shader proves incorrect.
- **Alternatives:** (a) Full Cardboard NDK incl. its GLES 2.0 renderer (simplest correct distortion, but forces GLES 2.0 theatre or dual-context complexity); (b) fully custom (no Cardboard — must reimplement viewer profiles, QR pairing, head tracking; high effort, high error risk); (c) legacy GVR SDK (rejected — deprecated 2019).
- **Evidence:** [OFFICIAL] Cardboard quickstart (NDK API: `CardboardLensDistortion`, `CardboardHeadTracker`, `CardboardOpenGlEs2DistortionRenderer`); release history v1.36.0 (Oct 2026) proves maintenance.
- **Reasoning:** The distortion math (Brown k1/k2 + FOV normalization) is well-specified and shader-friendly; keeping one GLES 3.x context avoids the dual-context risk (R-04). Cardboard still gives us tested head tracking and viewer-profile parsing.
- **Performance:** Custom shader distortion = one fullscreen pass per eye (negligible vs. scene). NDK head tracker is lightweight.
- **Risks:** Custom distortion bugs (wrong coefficients, FOV mapping) — mitigated by Stage 05 test scene with known-good Cardboard parameters; NDK integration weight (CMake, NDK r27 ~750 MB in CI) — CI has disk/network, sandbox does not.
- **Validation:** Stage 05 must show straight lines / right angles through the actual viewer (Cardboard calibration criterion).

## TD-05 — Video pipeline: decode once, render twice

- **Decision:** Single Media3 ExoPlayer → single `SurfaceTexture` → single OES texture, sampled by both eye viewports in the GLES renderer.
- **Alternatives:** Dual decoders (rejected: 2× decode CPU/GPU, A/V sync nightmare); CPU frame copy to two textures (rejected: bandwidth + latency); `TextureView` (rejected: higher power, worse timing than `SurfaceView`/`SurfaceTexture` path).
- **Evidence:** [OFFICIAL] `SurfaceTexture` + OES texture docs; Media3 surface-type docs; AOSP protected-content-in-GL notes (unprotected path needs no special extensions).
- **Reasoning:** This is the only architecture that fits the Adreno 612 budget while keeping A/V sync trivially correct (one clock, one decode).
- **Performance:** Decode cost paid once; second eye costs one textured quad draw. Transform matrix applied per frame.
- **Risks:** `updateTexImage()` threading (R-05); OES shader compile issues on some drivers — mitigated by Stage 06 spike before theatre work.
- **Validation:** Stage 06: movie on curved screen in VR, frame-time log, A/V sync within ±40 ms (TEST_STRATEGY).

## TD-06 — Head tracking: gyro+accel fusion, magnetometer off by default

- **Decision:** Complementary fusion of gyroscope (short-term) + accelerometer gravity (long-term pitch/roll); yaw from gyro integration; user recenter action; magnetometer **off** by default (available as a settings option).
- **Alternatives:** `TYPE_ROTATION_VECTOR` as-is (rejected as default: includes magnetometer, yaw jumps near metal); raw gyro only (rejected: unbounded drift); Kalman/Madgwick (deferred: complementary filter is sufficient for 3DoF cinema; upgrade if Stage 07 drift exceeds budget).
- **Evidence:** [OFFICIAL] SensorManager types; Stanford EE267 IMU notes; Meta sensor-fusion blog (drift correction via gravity when |a|≈9.8 and rotation slow).
- **Reasoning:** Cinema viewing is seated and slow — pitch/roll stability matters more than absolute yaw; recenter fixes yaw drift without magnetometer interference.
- **Performance:** Fusion math is trivial (<0.1 ms/frame). `SENSOR_DELAY_GAME` rate.
- **Risks:** Yaw drift over a 2-hour film (mitigated by recenter + optional magnetometer); sensor noise on this specific device (unknown until Stage 07).
- **Validation:** Stage 07: 10-minute drift < 2°, motion-to-photon latency logged, comfort check.

## TD-07 — Audio: Oboe spatializer, reversible HRTF, no upmixing

- **Decision:** Oboe/AAudio audio thread with convolution-based HRTF (screen-anchored), bypass toggle, separate ambience mixer. Staged: Stage 12 starts with processor-chain panning, graduates to convolution HRTF.
- **Alternatives:** OpenSL ES (rejected — deprecated); ExoPlayer `AudioProcessor` only (simpler, less convincing — acceptable as Stage 12 step 1); third-party spatial libraries (rejected for v1: licensing/size); no spatialization (rejected: brief requires premium spatial audio).
- **Evidence:** [OFFICIAL] Oboe docs (AAudio wrapper, lowest latency); OpenSL ES deprecation notice; AAudio latency figures (3–8 ms flagship, +10–20 ms mid-tier).
- **Reasoning:** Oboe is the only maintained low-latency path; convolution HRTF is the only way to get convincing binaural cinema audio without fabricating channels.
- **Performance:** HRTF convolution at 48 kHz stereo is feasible on Kryo 460 if implemented with partitioned convolution; must be measured (Stage 12). Bypass guarantees zero cost when off.
- **Risks:** DSP implementation effort (largest single engineering risk in the project — R-06); headphone variance; A/V sync if spatializer buffers grow.
- **Validation:** Stage 12: bypass A/B (no audible degradation when bypassed), sync held, subjective HRTF evaluation.

## TD-08 — Movie library: MediaStore, scoped-storage-safe

- **Decision:** `MediaStore.Video.Media` query via `ContentResolver`, `content://` URIs only, `READ_MEDIA_VIDEO` (+ partial-access permission), cached repository with `ContentObserver` refresh.
- **Alternatives:** Raw file paths / `MANAGE_EXTERNAL_STORAGE` (rejected: Play-policy-hostile, fragile on Android 11+); SAF picker only (rejected as sole method: poor library UX — keep as fallback for user-picked folders).
- **Evidence:** [OFFICIAL] MediaStore + scoped storage docs; `READ_MEDIA_VIDEO` (API 33+), `READ_MEDIA_VISUAL_USER_SELECTED` (API 34+).
- **Reasoning:** Standard, permission-minimal, survives Android 11+ storage changes.
- **Performance:** One query per launch; thumbnails via `loadThumbnail` (async, cached).
- **Risks:** Partial-access mode (user grants subset) — UI must handle gracefully.
- **Validation:** Stage 04 on device with mixed library (MP4/MKV, long/short names).

## TD-09 — Build & release: GitHub Actions CI, sideloaded signed APK

- **Decision:** All builds in GitHub Actions (`.github/workflows/android-build.yml`); release APK signed with a key stored outside the repo; versioning via `versionCode`/`versionName` in Gradle.
- **Alternatives:** Local-only builds (rejected: sandbox cannot build — KI-001; single-machine bus factor); Play Store (rejected for v1: sideload is the brief's deliverable).
- **Evidence:** [VERIFIED] Sandbox egress blocks all Android build hosts (DEVICE_PROFILE §4).
- **Reasoning:** CI is the only environment that can actually compile this project today; it also gives every future stage a reproducible build.
- **Performance:** N/A.
- **Risks:** CI minutes/cost; signing-key loss (mitigated: key backup in Drive `10_BACKUPS`, Stage 17).
- **Validation:** Stage 02: CI produces an installable debug APK from a clean checkout.

## TD-10 — Interaction: gaze + head + touch (no hand tracking)

- **Decision:** Gaze dwell + head-pointing + touch fallback. No camera, no MediaPipe, no hand models.
- **Alternatives:** Camera hand tracking (postponed by brief); controller (no hardware); voice (rejected: unreliable in cinema context).
- **Evidence:** Brief §4E; Cardboard magnet-button input is deprecated (Google recommends against magnets).
- **Reasoning:** Works with the actual hardware (phone + viewer + optional Bluetooth clicker), zero privacy cost.
- **Performance:** Negligible.
- **Risks:** Gaze dwell fatigue — mitigated by generous dwell targets + touch alternative (Stage 13).
- **Validation:** Stage 13 usability pass.
