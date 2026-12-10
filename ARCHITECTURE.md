# ARCHITECTURE — CINEMAX VR (Prompt 01.1 review revision)

> Architecture remains planning-only: no app code exists and no end-to-end component has been compiled or run. The diagrams now describe concrete audio/tracking ownership. Decisions and evidence are in `TECH_DECISIONS.md`, `AUDIO_PIPELINE_DESIGN.md`, `HEAD_TRACKING_DESIGN.md`, and `BUILD_TOOLCHAIN.md`.

## 1. System overview

```text
Compose UI thread
  lobby / library / seat map / controls / interval / settings
  ViewModels + state + player commands
       │
       ├──── MediaStore repository ─────── content:// URI list
       │
       └──── playback state / player commands
                     │
Media3 ExoPlayer (single player master for movie A/V)
  MediaSource/extractor ── video decoder ── SurfaceTexture/OES ──────┐
  MediaSource/extractor ── audio decoder ── PCM AudioProcessor chain │
                                             │                      │
                                             ▼                      ▼
                                  DefaultAudioSink/AudioTrack   GL render thread
                                  AudioFlinger / Audio HAL      theatre + video quad
                                             │                  left and right eye
                                     output route               Cardboard distortion
                                                               └─► display

Native Cardboard SDK v1.36.0
  one CardboardHeadTracker: gyro+accelerometer fusion/prediction
  Cardboard viewer profile + eye/projection/distortion geometry
  no second SensorManager orientation stream
```

Theatre ambience is a separately controllable low-level asset. Initial option: a second Media3 audio-only player, with an explicit note that Android mixes two AudioTracks and does not guarantee a single sample-accurate in-app mixer. Do not route movie audio to Oboe or run a second tracking filter.

## 2. Project modules (planned)

| Module | Responsibility | Depends on |
|---|---|---|
| `:app` | Entry point, lifecycle, DI wiring, navigation, permissions | all app modules |
| `:ui` | Compose screens + ViewModels (lobby, library, seat map, controls, interval, settings) | `:media`, shared session state |
| `:media` | Media3 ExoPlayer session, MediaStore repository, player state/commands, AV-sync telemetry | Media3 1.11.1 |
| `:vr` | GLES 3.x scene, OES video quad, stereo eye render, Cardboard projection/distortion, head pose application | Cardboard v1.36.0 NDK |
| `:audio` | Media3 PCM `AudioProcessor` implementation, bypass/control, optional ambience-player wrapper | Media3 1.11.1; no Oboe movie route |
| `:common` | Shared models (Movie, Seat, TheatreState), logging, time utilities | — |

Sensor discovery is diagnostic only (check gyro/accel presence); no independent `:sensors` fusion module. Cardboard owns tracking and its lifecycle. If native ownership suggests one module is excessive at initial build, modules may be collapsed without changing API ownership boundaries.

**Dependency rule:** `:vr` does not import `:ui`; `:ui` does not call GL directly. Compose sends player/session intents; player state flows back through a shared state model. GL and audio processing are never blocked by UI work. Non-VR mode remains `:ui` + `:media` without the Cardboard tracker/render path.

## 3. Video rendering data flow (one decoder, two eyes)

1. Media3 sets its video output to a `Surface` backed by one `SurfaceTexture` attached to the GL context.
2. MediaCodec decodes the source once and queues frames to the producer/consumer SurfaceTexture pipeline.
3. `onFrameAvailable` only signals the GL thread; GL thread calls `updateTexImage()` once for the newest frame and reads its transform matrix.
4. Bind the one `GL_TEXTURE_EXTERNAL_OES` texture. Draw the screen/video quad in the left eye pass, then draw it again in the right eye pass with per-eye view/projection and source-layout UVs (mono repeats full image; SBS uses eye half as specified). The decoder is not duplicated.
5. Render each eye into Cardboard-compatible eye targets; Cardboard's viewer-derived lens mesh/distortion pass maps those to the phone display.
6. All texture access and eye rendering stays on the owning GL context/thread. No CPU copy of decoded video frames.

**Status:** Android documents SurfaceTexture/OES and Cardboard documents stereo/distortion APIs; this exact integration is desk-researched. Stage 06 must verify decoder count, current-frame reuse, timestamps and eye correctness on hardware.

## 4. Audio flow and master clock

- Media3 owns demux, decode, buffering, seek, pause/resume and presentation timestamps for movie video and movie audio.
- When processing is enabled, decoded audio goes through `DefaultAudioSink`'s custom `AudioProcessor` chain in PCM mode, then Android `AudioTrack` and the active output route. Offload/passthrough/tunneling are disabled for the processing path because they can bypass the processor.
- Movie ExoPlayer remains the AV master. The processor does not create a second wall clock or output stream. Its latency/group delay must be measured; if sync exceeds ±40 ms, bypass processing or add a validated timing correction.
- Optional ambience is a separate track/player with its own gain/mute, not mixed into the soundtrack. If it causes timing or route issues, disable it or build an explicit shared Media3 sink/mixer—do not assume Oboe syncs automatically.
- See `AUDIO_PIPELINE_DESIGN.md` for concrete API integration and alternatives.

## 5. Head pose ownership and render timing

- One `CardboardHeadTracker` instance is the only head orientation source in VR. Its implementation fuses accelerometer + gyroscope and predicts pose for a requested timestamp. SensorManager is queried only for presence diagnostics; it is not registered for a second live orientation feed.
- On each display frame, request Cardboard pose for predicted presentation time in the Android boot-time clock domain. Convert that single pose to the GL camera convention and apply once to both eye passes.
- Use Cardboard viewer profile eye/projection data and distortion geometry. Consume orientation only in v1; ignore Cardboard neck-model position. Scripted aisle walk changes virtual scene state and is not measured 6DoF movement.
- Pause/resume tracker with VR Activity lifecycle; release once on destroy; stop tracking in non-VR mode. If sensor/pose invalid, leave VR mode or show a fixed-pose diagnostic mode; never silently blend a second tracker.
- Full coordinate contract and measurement plan: `HEAD_TRACKING_DESIGN.md`.

## 6. OpenGL/Cardboard integration

Cardboard v1.36.0 NDK supplies viewer profile parsing, head tracker, eye matrices/projections and distortion mesh/renderer. The planned scene context requests GLES 3.0; GLES 3.x is backward-compatible with GLES 2 calls, but Cardboard's `CardboardOpenGlEs2DistortionRenderer` running in the same GLES 3 context must be validated in Stage 05. It is not acceptable to silently create a second tracker or use an unrelated context. If the SDK distortion renderer cannot share the selected context reliably, use Cardboard's eye/lens data and implement a GLES 3 distortion pass from its mesh/UV geometry (fallback only after optical validation).

## 7. Threading / real-time rules

| Thread | Work | Must never block on |
|---|---|---|
| Main (Compose) | UI composition, interaction, player commands | GL, decoder, disk, network |
| GL/render thread | SurfaceTexture update, theatre draws, per-eye render, distortion | UI, filesystem, player blocking calls |
| Media3 playback thread(s) | demux, codec scheduling, AudioProcessor path and sink writes | GL, main-thread locks |
| Cardboard internal sensor thread(s) | SDK-owned sensor fusion/prediction | app-owned waiting/secondary fusion |
| Optional audio-processor callback context | bounded PCM transform, fixed-size state | allocation, I/O, blocking locks, UI calls |

## 8. Non-VR mode

Use the same Media3 movie player and Compose UI; connect the player to the normal `PlayerSurface`/SurfaceView path. Do not start Cardboard tracking or GL stereo renderer. The movie processor can be bypassed or used identically. Library, playback, seek, interval, ambience control and seat choice can remain shared; stereo, lens distortion and head tracking are VR-only.

## 9. Explicitly avoided architectures

- No Media3 → arbitrary Oboe bridge assumed. A custom ring buffer + one clock/sink architecture would be required (AUDIO_PIPELINE_DESIGN Option B).
- No two decoders for left/right eye.
- No Cardboard head pose combined with SensorManager rotation vector or home-grown fusion.
- No 6DoF claim, camera hand tracking, MediaPipe, or hand models.
- No OpenAL dependency merely to claim spatial audio.
- No DRM/protected-content-in-GL promise in v1.
