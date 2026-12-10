# ARCHITECTURE — CINEMAX VR

> Status: **Prompt 01 architecture (desk-researched, untested)**. Every integration point must be experimentally validated in Stages 02–07. No code exists yet.

---

## 1. System overview

```
┌─────────────────────────────────────────────────────────────────────┐
│  APP PROCESS (single process, multiple threads)                     │
│                                                                     │
│  ┌─ Compose UI thread ──────────────────────────────────────────┐   │
│  │ Lobby · Library · SeatMap · Controls · Interval · Settings   │   │
│  │ ViewModels (StateFlow) · Navigation-Compose                  │   │
│  └──────────────────────────────┬───────────────────────────────┘   │
│                                 │ session/player state              │
│  ┌──────────────────────────────▼───────────────────────────────┐   │
│  │ Media layer (background thread)                                │   │
│  │  Media3 ExoPlayer ──► MediaCodec ──► SurfaceTexture ──┐        │   │
│  │  MediaStore repository (library metadata)               │        │   │
│  └───────────────────────────────────────────────────────┼────────┘   │
│                                                          │ OES tex  │
│  ┌───────────────────────────────────────────────────────▼────────┐   │
│  │ GL thread (dedicated)                                          │   │
│  │  Theatre scene (GLES 3.x) + video quad + stereo eyes           │   │
│  │  Cardboard distortion pass ──► screen (2400×1080)              │   │
│  └──────────────────────────────▲─────────────────────────────────┘   │
│                                 │ head pose                         │
│  ┌──────────────────────────────┴─────────────────────────────────┐   │
│  │ Sensor layer (SensorManager, SENSOR_DELAY_GAME)                │   │
│  │  Gyro + accel fusion (complementary) · recenter · calibration  │   │
│  └────────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌─ Audio: ExoPlayer track ──► Oboe/AAudio spatializer ──► out ──┐   │
│  │         Ambience player (separate) ──► mixer ──► out           │   │
│  └────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

## 2. Module map (Gradle modules, created in Prompt 02)

| Module | Responsibility | Depends on |
|---|---|---|
| `:app` | Entry point, DI wiring, navigation, theme | all below |
| `:ui` | Compose screens + ViewModels (lobby, library, seat map, controls, interval, settings) | `:media`, `:vr` (session state) |
| `:media` | ExoPlayer wrapper, MediaStore repository, playback session, A/V clock | Media3, AndroidX |
| `:vr` | GLES 3.x renderer, theatre scene, video quad, stereo/distortion, head-tracking camera | Cardboard SDK (TD-04), `:media` (texture) |
| `:audio` | Oboe spatializer (HRTF), ambience mixer, bypass control | Oboe/AAudio (NDK), `:media` (clock) |
| `:sensors` | Sensor fusion, calibration, recenter, drift metrics | Android SensorManager |
| `:common` | Shared models (Movie, Seat, TheatreState), utils, logging | — |

**Dependency rule:** `:vr` never imports `:ui`; `:ui` never touches GL. Communication is via immutable state + intents (see §4). This keeps the GL thread free of UI work and makes the non-VR mode (Stage 14) a pure `:ui` + `:media` composition.

## 3. Key data flows

### 3.1 Video (decode once, render twice)

1. `:media` sets `ExoPlayer.setVideoSurface(surfaceFromSurfaceTexture)`.
2. MediaCodec decodes → `SurfaceTexture` buffer queue → `onFrameAvailable` (GL thread).
3. GL thread calls `updateTexImage()`, reads `getTransformMatrix()`, binds OES texture.
4. Renderer draws the video quad **twice**: left viewport (UV u∈[0,0.5] for SBS, or full frame for mono-in-VR) and right viewport. One texture, two draws, zero copies.
5. Cardboard distortion pass remaps both eye buffers to the screen.

### 3.2 Head pose

`SensorManager` gyro+accel events → `:sensors` complementary fusion → quaternion → `:vr` camera matrix (per frame, latest pose). Recenter resets yaw. Pose timestamp is used for motion-to-photon latency logging (Stage 07).

### 3.3 Audio

ExoPlayer audio track → Oboe input → HRTF convolution (screen-anchored) → mixer (movie + ambience) → AAudio output. Bypass toggle routes movie audio directly (reversible, TD-07). ExoPlayer position is the A/V master clock; the spatializer never re-times audio.

### 3.4 Library

`MediaStore` query (once + on change) → repository → `StateFlow<List<Movie>>` → library UI. Only `content://` URIs flow to ExoPlayer.

## 4. Threading model

| Thread | Work | Must never block on |
|---|---|---|
| Main (Compose) | UI composition, input | GL, decode, I/O |
| GL thread | `updateTexImage`, scene draw, distortion | UI, disk, network |
| Media thread | ExoPlayer, MediaStore queries | GL |
| Audio thread (Oboe, realtime priority) | HRTF + mix | allocation, I/O, locks |
| Sensor callback | Fusion math (tiny) | GL, UI |

## 5. Critical integration risks (architecture-level)

- **R-04 (EGL context sharing):** Cardboard's distortion renderer is GLES 2.0; the theatre is GLES 3.x. Both must render into the same window surface. Options: (a) single GLES 3.x context + custom distortion shader (no Cardboard renderer, only Cardboard lens params + head tracker); (b) Cardboard NDK with its renderer and theatre as GLES 2.0. TD-04 recommends (a) — see TECH_DECISIONS.
- **R-02 (frame budget):** theatre + video + distortion must fit 16.6 ms on Adreno 612. Mitigated by baked lighting, low-poly geometry, single dynamic light (PERFORMANCE_PLAN).
- **R-05 (SurfaceTexture threading):** `updateTexImage()` must run on the GL thread owning the texture; `onFrameAvailable` arrives on an arbitrary thread — marshal via handler, never call directly.

## 6. Non-VR mode

Same `:media` player, same `:ui` screens, `PlayerSurface` composable instead of the GL renderer. No stereo, no distortion, no head tracking. Feature parity except VR-only capabilities (Stage 14).

## 7. Security / privacy

Local files only; no network calls in v1; no analytics; no camera use (hand-tracking postponed). MediaStore access is read-only with the minimum permission set (§6 of TECH_RESEARCH). APK is sideloaded; release signing key is stored outside the repo (Stage 17).

## 8. What this architecture deliberately avoids

- No Unity/Unreal (APK size, build complexity, licensing — TD-03).
- No second video decode for the second eye (TD-05).
- No OpenSL ES (deprecated — TD-07).
- No legacy GVR SDK (dead since 2019 — TD-04).
- No magnetometer-dependent yaw by default (TD-06).
