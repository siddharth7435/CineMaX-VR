# PERFORMANCE_VALIDATION — Measurable Targets & Test Plan

> **All numbers below are proposed engineering gates/guardrails, not measured Redmi Note 10 performance.** Target device hardware is desk-researched only. No APK, emulator, headset, or physical-device profiling has occurred. Do not report these targets as achieved results.

## Priorities (preserve this order)

1. Stable movie playback.
2. Correct left/right stereo rendering.
3. Reliable head tracking.
4. Audio/video synchronization.
5. Audio processing.
6. Theatre graphics and optional visual effects.

If constrained, first reduce theatre detail, shadows, reflections, render scale and post-processing. Do not drop, duplicate, swap, or compromise movie frames, eye correctness, tracking, or AV timing to preserve effects.

## Target hardware profile and qualification

Provisional Redmi Note 10 target: Snapdragon 678, Adreno 612, 6 GB variant, 2400×1080 AMOLED, nominal 60 Hz. Xiaomi and secondary specifications establish model capabilities only; actual unit Android build, API level, GLES version, codec support, refresh behavior, available RAM, sensor rates, thermal envelope and audio routes are **not verified**. Stage 16 must capture them from the actual unit before performance conclusions.

60 Hz implies a nominal 16.67 ms display frame interval, not that the renderer achieves that cadence. VR rendering draws both eye views within one display frame; stereo is not a promise of 120 FPS. No 90 FPS or desktop-class rendering is claimed.

## Initial measurable targets

| Domain | Stage gate / guardrail | How to measure | Status |
|---|---|---|---|
| Video decode & playback | Test 1080p H.264 baseline for 30 min; dropped video frames ≤0.1% target, no unexplained stalls; unsupported codec must produce clear error | Media3 `AnalyticsListener` decoder/drop counters, playback state and app timestamps; record codec name/profile via `MediaCodecList` | Not measured; codec support unknown |
| Frame presentation | 60 Hz content path: p95 frame interval ≤16.67 ms over 30-min soak, missed vsync ≤1% target; report p50/p95/p99 and thermal phase separately | Perfetto FrameTimeline/SurfaceFlinger + renderer frame markers; compare cold/warm phases | Not measured |
| Renderer CPU | GL render-thread CPU time p95 ≤8 ms initial budget (profiling target); no synchronous I/O/locks on render/audio threads | Perfetto thread slices, Android Studio CPU profiler; per-stage markers for scene/video/distortion | Not measured |
| GPU | GPU completion p95 ≤12 ms target to leave scheduling margin; if supported counters exist, sustained utilization below 85% target; frame deadline is primary pass criterion | Android GPU Inspector/Perfetto GPU counters on supported device; if unavailable, use frame timing + GPU completion, and explicitly report counters unavailable | Not measured; counter support unknown |
| Decode workload | One video decoder instance for mono video; both eye passes sample the same current decoded texture; no duplicate decode for left/right | Media3 analytics + `dumpsys media.codec` / codec instance inspection and GL trace | Architecture proposed; not tested |
| Audio processing | Processor p99 CPU time <50% of the active PCM block duration; zero processor underruns in 30-min soak; bypass available | AudioProcessor instrumentation (bounded counters/timing), AudioTrack underrun count / Oboe not used in movie route | Not measured |
| A/V sync | Wired output offset within ±40 ms at start/mid/end and after seek/pause/resume; Bluetooth reported separately with route ID and repeated tests | Flash+click test clip, external high-speed recording/loopback, Media3 timestamp and route logs | Not measured |
| Head tracking | Drift target ≤2° pitch/roll over 10-min stationary test; motion-to-photon p95 target <50 ms with optical measurement | Cardboard requested-time trace + controlled angular rig/high-speed camera; no emulator substitute for device sensor qualification | Not measured |
| Memory | App process PSS target ≤400 MB during 1080p VR playback; no monotonic leak across 30-min soak | `dumpsys meminfo`, Android Studio memory profiler; sample at 0/5/15/30 min | Not measured |
| Thermal | 30-min high-quality playback, then 60-min extended soak; no crash, sustained severe thermal throttling, or playback/tracking failure; report status/temp trend | `dumpsys thermalservice`, battery temperature if available, frame-time/codec logs; fixed room, brightness, case and charge state | Not measured; device thermal behavior unknown |
| Battery | Initial guardrail ≤30 percentage points/hour under fixed brightness, wired headphones, display on; report route/brightness and confidence (device battery % is coarse) | 60-min unplugged playback, BatteryManager/`dumpsys batterystats`; repeat runs. Refine after actual unit baseline | Not measured; budget is provisional |
| File/library memory | Metadata and thumbnails bounded; no full movie decoded into RAM | Memory profiler + large-library test | Not measured |

Targets are deliberately labeled provisional; the team may revise them after documenting a reproducible target-device baseline. Changes must retain the priority order above and explain why a gate was changed.

## Decode once, use the texture twice

**Proposed pipeline:** one Media3 video decoder outputs to one `Surface` backed by `SurfaceTexture`, imported as `GL_TEXTURE_EXTERNAL_OES`. The GL thread calls `updateTexImage()` once for each available frame, applies `getTransformMatrix()`, and samples that current decoded texture in two eye renders. Left and right eye draw calls use independent eye view/projection matrices and appropriate mono/SBS UV mapping. The distortion step then maps each eye to the viewer/display.

This is technically feasible without a second decoder; it does not imply zero rendering cost. The source video frame is decoded once, but the screen is shaded for each eye (and distortion adds work). Validate the single decoder instance, texture freshness, eye order, frame pacing and synchronization on device in Stage 06. The Media3 `SurfaceTexture`/OES API details are officially documented; the end-to-end Cardboard renderer path on Adreno 612 is desk-researched until that test passes.

## Profiling protocol

1. Record exact build commit, device model/variant, Android build fingerprint/API, viewer profile, codec/profile, source clip (hash/resolution/frame rate/bitrate), output route, screen brightness, battery, room temperature and phone case/charging state.
2. Run the same 30-minute H.264 baseline in non-VR then VR. Only change one quality option per run. Record warm-up and each 5-minute interval.
3. Capture Media3 dropped-frame/decoder data, Perfetto FrameTimeline, GL pass timings, CPU thread times, memory, audio underruns, thermal status and battery change. Keep raw trace files in Drive `07_TESTING`; summarize using scripts checked into GitHub.
4. Exercise 1080p H.264, a known HEVC clip only if supported by device MediaCodec, mono and side-by-side samples, pause/resume/seek, track changes, wired and Bluetooth output. Unsupported formats are expected graceful errors, not failures of rendering.
5. Repeat a short run after thermal warm-up and a 60-minute soak before calling performance stable. Do not infer long-film reliability from a cold 5-minute demo.

## Degradation order

1. Disable real-time reflections and dynamic shadows; use baked occlusion/lightmaps.
2. Reduce material/texture detail, seat/prop LOD and nonessential geometry/draw calls.
3. Reduce screen-glow sampling/quality and post-processing.
4. Reduce render scale in measured steps; keep lens geometry correct.
5. Disable optional spatial processing, then ambience if audio budget is exceeded (never alter original source file).
6. Never trade playback continuity, correct stereo, head tracking, or AV sync for graphics quality.

## Evidence labels

- **Officially documented:** API capabilities and timing interfaces (Media3, Cardboard, Android performance/thermal APIs).
- **Desk-researched:** decode-once OES reuse; expected Adreno-class constraints; initial target numbers in this file.
- **Experimentally verified:** none in this repository.
- **Not yet verified:** all actual frame/decode/audio/sensor/memory/thermal/battery results on Redmi Note 10.
