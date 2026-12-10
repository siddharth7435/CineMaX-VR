# PERFORMANCE_PLAN — Frame, Playback, Audio and Thermal Budgets

> **Targets only, not benchmark results.** Current device data are desk-researched. Use `PERFORMANCE_VALIDATION.md` for precise instrumentation, routes and pass criteria. No Redmi Note 10 test has been completed.

## 1. Priorities

1. Stable movie playback. 2. Correct stereo. 3. Reliable head tracking. 4. AV sync. 5. Audio processing. 6. Theatre graphics/effects. Environment detail is degraded first; playback, eye correctness, tracking and sync are protected.

## 2. Frame model

- The target panel is nominally 60 Hz: one frame deadline is about **16.67 ms**. Stereo means both eye images are generated for a display frame; it does not mean 120 FPS.
- Initial pass target: p95 presented-frame interval ≤16.67 ms, missed-vsync ≤1% during 30-minute warm soak. Record p50/p95/p99 and cold/warm/thermal phases. This is a gate proposal, not a verified capability.
- Initial GPU completion p95 ≤12 ms target and render-thread CPU p95 ≤8 ms target provide scheduling margin. If vendor counters cannot be read, use FrameTimeline and renderer pass times; do not fabricate utilization percentages.
- Motion-to-photon p95 <50 ms is a target only; optical measurement on the physical device is required.

## 3. Media and GPU workload

- One Media3 video decoder → one `SurfaceTexture`/OES video frame → sample once for left eye, once for right eye. One decoder is expected; two-eye rasterization and distortion still cost GPU time. Verify codec count/frame freshness in Stage06.
- 1080p H.264 baseline: hardware MediaCodec where available; do not assume H.265/HEVC, 4K or high bitrate support until `MediaCodecList` is queried on the phone.
- Initial geometry/textures are authoring budgets, not evidence: keep seats instanced/batched; aim for under 120 draw submissions and 300k triangles/frame as ceilings to be revised from first profiling. Bake static lighting/AO; no dynamic shadow maps or global illumination in v1.
- Initial app PSS target ≤400 MB while playing; theatre GPU assets target ≤100 MB; thumbnail cache ≤50 MB. Measure PSS/GPU allocations and revise after real builds; decoder buffers are device-controlled.

## 4. CPU, audio and tracking

- Decode remains in Media3/MediaCodec; log decoder names, dropped frames and playback errors. No assertion of “near-zero CPU.”
- Tracking uses one Cardboard tracker; no app fusion loop. Record pose query/render timestamps, dropped vsync and measurable optical latency.
- Media3 PCM processor must allocate only at configure time, not block or perform I/O in buffer processing, and keep p99 processing time under half of the input block duration with zero underruns. Movie route is Media3 AudioTrack, not Oboe.
- AudioProcessor/group delay and wired/Bluetooth route AV sync are measured separately. Movie audio remains authoritative; disable/ bypass optional DSP if sync or processing budget fails.

## 5. Memory, thermal and battery

- App PSS ≤400 MB is a starting ceiling for the 6 GB target variant, not a measured allocation.
- 30-minute warm soak plus 60-minute extended run, fixed brightness and unplugged; report Android thermal status, battery temperature where available, frame timing, decoder errors, battery percentage and route. Target no crashes/severe thermal state; battery guardrail initially ≤30 percentage points/hour, subject to baseline and repeatability.
- No claims about full-film runtime or battery life until a physical 2-hour test is recorded. Do not compare runs with different brightness, room temperature, charge state, case, route or source clip without labeling them.

## 6. Graphics quality ladder

1. Disable dynamic reflections and shadows; use baked lighting/AO.
2. Reduce nonessential theatre props, detail/LOD, material complexity and draw submissions.
3. Reduce screen glow/postprocess quality.
4. Reduce render scale in controlled steps (1.0 → 0.85 → 0.70) without changing viewer distortion or stereo alignment.
5. Disable optional HRTF processing then ambience if CPU/audio timing requires it.
6. Do not degrade playback, left/right image correctness, Cardboard pose, or AV sync.

## 7. Detailed validation

`PERFORMANCE_VALIDATION.md` covers video decode, both eye renders, GPU/CPU profiling, memory, thermal, sensor latency, audio DSP, Bluetooth and battery. Stage gates require raw traces/logs on the actual Redmi Note 10. Until then, all numbers in this plan are provisional engineering targets, not runtime facts.
