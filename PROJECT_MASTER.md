# PROJECT_MASTER — CINEMAX VR

> Single source of truth for vision, scope, principles, and stage gates.
> **Current stage: Prompt 01.1 — independent technical corrections and validation.** Documentation decisions are prepared; CI, Git/Drive verification and user sign-off gate Prompt 02.
> No Android implementation has started. Do not start Prompt 02 until review is complete.

---

## 1. Vision

Build an exceptionally immersive, high-end Android VR cinema experience for a phone-based VR headset — one luxurious 3D theatre, one massive IMAX-inspired curved screen, premium spatial headphone audio, and a complete cinema journey from lobby to seat to playback — on a modest target device (Redmi Note 10, Snapdragon 678 / Adreno 612).

The final deliverable is an **installable Android APK** that runs in both **VR mode** (stereo, distortion-corrected, Cardboard-managed 3DoF orientation) and **non-VR mode** (ordinary cinema UI on the phone screen). These are design goals, not currently validated runtime behaviors.

## 2. Product definition

### 2.1 The theatre (one environment, done excellently)

- High-quality velvet/leather cinema seats (rows, aisles, seat numbers).
- Realistic carpet and acoustic wall panels.
- Premium architectural lighting: aisle lights, sconces, ceiling coves, exit signs.
- Convincing shadows, reflections, and materials within the Adreno 612 budget.
- Realistic screen glow and environmental illumination (screen light spills onto seats/floor).
- Massive curved screen (IMAX-inspired proportions, not an official IMAX product).
- Believable scale, depth, and immersion at 60 fps stereo.

### 2.2 The cinema journey

1. Launch into a cinematic lobby.
2. Browse locally available movies (MediaStore).
3. Select a movie.
4. Enter a polished seat-selection interface.
5. Choose a seat.
6. Virtually walk down the aisle (scripted locomotion).
7. Reach the selected seat; transition into seated viewing.
8. Dim theatre lighting when playback starts.
9. Floating playback controls (gaze/head/touch).
10. On pause/interval: restore suitable lighting + interval interface.
11. Resume playback; restore cinema lighting.

### 2.3 Audio

- Preserve the original movie soundtrack; do not fabricate surround channels or destructively rewrite source files.
- Media3 owns movie decode, buffering and AV clock. Optional processing uses a reversible, bypassable PCM `AudioProcessor` in `DefaultAudioSink`; no unvalidated Oboe bridge for movie playback.
- HRTF, if implemented, processes the complete available stereo mix; do not claim dialogue isolation/independent dialogue placement from mixed tracks.
- Theatre ambience is a separate, optional layer. Independent player timing is not assumed sample-accurate; measure and disable if needed.
- Measure AV sync and processing latency separately for wired and Bluetooth routes; Bluetooth latency is variable. See `AUDIO_PIPELINE_DESIGN.md`.

### 2.4 Head tracking (3DoF only)

- Cardboard `CardboardHeadTracker` is the single primary orientation source; it owns gyro+accelerometer fusion and pose prediction.
- Do not add a parallel SensorManager rotation vector or app fusion; sensor queries may diagnose presence only.
- Recenter and lifecycle behavior are explicit; if tracking is unavailable, offer non-VR/fixed-pose diagnostic fallback.
- **Never** presented as 6DoF positional tracking. Scripted aisle motion is virtual locomotion.

### 2.5 Explicitly out of scope (Prompt 01 decision)

- Camera-based hand detection / MediaPipe — **postponed**. Interaction is gaze + head + touch.
- Streaming/DRM (Widevine) — local files only in v1. Protected-content-in-GL is a known hard problem (see RISK_REGISTER R-07); not attempted in v1.
- Multiple theatre environments — one theatre, polished.
- Desktop-class photorealism, official IMAX/Dolby claims — never claimed.

## 3. Engineering principles

1. **Playback first.** Reliable movie playback outranks every visual effect. If performance is constrained, degrade the environment before touching playback or tracking (see PERFORMANCE_PLAN §6 degradation ladder).
2. **Decode once, render twice.** One Media3 decode → one `SurfaceTexture` → two eye viewports. Never decode twice.
3. **Evidence over claims.** Every technical claim is graded (official / verified / desk / unknown). No fabricated benchmarks, screenshots, or test results.
4. **Reversible processing.** Any audio/visual enhancement can be bypassed.
5. **Budget-driven graphics.** Every frame must fit the 16.6 ms stereo budget on the Adreno 612; effects are opt-in behind quality tiers.
6. **Testable from Stage 2.** CI builds from the first code commit; device testing starts as soon as the Redmi Note 10 is available.
7. **Reviewable.** GitHub is the authoritative source; Drive mirrors reports/assets/builds. ChatGPT reviews each stage.

## 4. Target device (summary — full detail in DEVICE_PROFILE.md)

Xiaomi Redmi Note 10 (6 GB variant): Snapdragon 678 (11 nm, Kryo 460), Adreno 612 (OpenGL ES 3.2, Vulkan 1.0), 6.43″ AMOLED 2400×1080 @ 60 Hz, 6 GB LPDDR4X, UFS 2.2, Android 11 → 12 (MIUI 14), sensors: accelerometer, gyroscope, electronic compass, proximity, ambient light. **Desk-researched; the physical device has not been connected or tested.**

## 5. Recommended architecture (summary — full detail in ARCHITECTURE.md)

```text
Compose UI / ViewModels ── player intents/state ── Media3 ExoPlayer
                                                   ├─ video decoder once → SurfaceTexture/OES
                                                   │                       → GLES stereo eye draws
                                                   │                       → Cardboard projection/distortion
                                                   └─ audio decoder → PCM AudioProcessor (optional/bypass)
                                                                      → DefaultAudioSink/AudioTrack
                                                                      → Android audio route
Cardboard CardboardHeadTracker (sole pose source) ── predicted orientation → both eye views
Theatre ambience remains a separate optional asset/player.
```

## 6. Stage gates (18 stages — full detail in DEVELOPMENT_ROADMAP.md)

| # | Stage | Gate (must pass to proceed) |
|---|---|---|
| 01 | Infrastructure, research, architecture | This document set committed + Drive created + reviewed |
| 02 | Project skeleton + CI build | Exact pinned toolchain builds, APK installs and launches |
| 03 | Non-VR playback core | Local video plays/seek works; unsupported media fails gracefully |
| 04 | Movie library (MediaStore) | Library lists device videos with thumbnails/durations |
| 05 | VR renderer + stereo + distortion | Cardboard viewer geometry/eye mapping measured; frame data recorded |
| 06 | Video-in-VR (SurfaceTexture) | One decoder feeds both eye draws; wired AV sync measured against ±40 ms target |
| 07 | Head tracking (3DoF) | Cardboard sole tracker; drift/latency measured on target device |
| 08 | Theatre environment (static) | Full scene meets measured frame gate or graphics tier is reduced |
| 09 | Lighting, materials, screen glow | Lighting states (dim/bright) verified visually + perf |
| 10 | Lobby + seat selection UI | Full flow: lobby → library → seat map → seat chosen |
| 11 | Aisle walk + seated transition | Scripted walk reaches chosen seat, comfort-checked |
| 12 | Optional spatial audio (reversible PCM processing) | Processor/bypass and AV sync measured; no upmix or dialogue-isolation claims |
| 13 | Playback controls + interval | Floating controls + interval lighting/interface verified |
| 14 | Non-VR cinema mode parity | Non-VR mode matches VR features minus stereo/tracking |
| 15 | Performance + thermal tuning | 30/60-min device measurements recorded; graphics-first degradation ladder exercised |
| 16 | Device validation (Redmi Note 10) | Full checklist on physical device; results recorded |
| 17 | Release hardening + packaging | Signed release APK, versioning, release notes |
| 18 | Final review + handover | ChatGPT review closed; Drive + GitHub synchronized |

## 7. Quality priorities (in order)

1. Stable movie playback. 2. Correct stereo rendering. 3. Reliable head tracking. 4. Audio-video synchronization. 5. Optional audio processing. 6. Theatre effects. 7. Interaction. Reduce environment detail/shadows/reflections/post-processing before compromising items 1–4. Performance gates are provisional until measured; no 90 FPS or desktop-class graphics claim.

## 8. Review decisions and open questions

Prompt 01.1 selects Media3 PCM processing (not Oboe movie output), Cardboard as sole tracking source, and the pinned toolchain in `BUILD_TOOLCHAIN.md`. See `PROMPT_01_1_REVIEW_REPORT.md`, `AUDIO_PIPELINE_DESIGN.md`, and `HEAD_TRACKING_DESIGN.md`. Still unknown: exact all-module build, Cardboard GLES interop, quaternion component order at JNI, target phone codec/sensor/audio behavior, A/V sync, performance and thermal results. See `KNOWN_ISSUES.md` and `RISK_REGISTER.md`.
