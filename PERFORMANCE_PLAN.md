# PERFORMANCE_PLAN — Budgets & Degradation Ladder

> All budgets are **targets (desk-researched)** until measured in Stages 05–08/15. No benchmark has been run in this project. The Adreno 612 is a lower mid-range GPU — this plan assumes it and budgets accordingly.

---

## 1. Frame budget (60 fps stereo)

| Item | Budget | Notes |
|---|---|---|
| Frame interval | 16.6 ms | 60 Hz panel |
| CPU (main + media) | ≤ 8 ms | ExoPlayer decode + fusion + logic |
| GPU (scene + video + distortion) | ≤ 12 ms | Must overlap CPU; total frame ≤ 16.6 ms |
| Motion-to-photon (sensor → pixels) | < 50 ms target | Logged in Stage 07 |
| Eye buffers | 2 × (1200×1080) | Half of 2400×1080 per eye |
| Render scale | 1.0 default; 0.85 / 0.7 fallbacks | First degradation lever (§6) |

## 2. GPU budget (Adreno 612, GLES 3.2)

| Item | Budget | Notes |
|---|---|---|
| Triangles / frame | ≤ 300k (target) | Theatre is low-poly + baked lighting |
| Draw calls / frame | ≤ 120 | Batch static geometry; seats instanced |
| Textures | ≤ 40 bound / frame | Atlas where possible |
| Dynamic lights | 1 (screen glow) + baked ambient | No per-pixel multi-light |
| Shadows | Baked AO only (no dynamic shadow maps in v1) | Biggest saver |
| Video quad | 2 draws (one per eye) + distortion 2 passes | Decode paid once (TD-05) |

## 3. CPU budget (Kryo 460)

| Item | Budget |
|---|---|
| Video decode (H.264 1080p) | Hardware decoder (MediaCodec) — CPU near-zero |
| Sensor fusion | < 0.1 ms/frame |
| HRTF convolution (48 kHz stereo) | Partitioned convolution; measured in Stage 12; bypass = 0 |
| Compose UI during playback | Idle (no recomposition in GL loop) |

## 4. Memory budget (6 GB device)

| Item | Budget |
|---|---|
| App PSS | ≤ 400 MB target |
| Video decoder buffers | Bounded by MediaCodec (1080p ≈ tens of MB) |
| Theatre assets | ≤ 100 MB (textures atlased, geometry low-poly) |
| Thumbnail cache | ≤ 50 MB (Coil/disk cache) |

## 5. Battery & thermal

- 5000 mAh battery; 60 fps stereo + decode + HRTF is the worst case. Stage 15 measures drain over 30 min; target: full film (2 h) without thermal throttle. Mitigations: render-scale tiers, ambience/HRTF bypass, brightness guidance.

## 6. Degradation ladder (in order — never compromise playback/tracking first)

1. Render scale 1.0 → 0.85 → 0.7.
2. Screen-glow light quality (fewer glow samples).
3. Theatre detail (hide non-essential props; LOD).
4. HRTF convolution → processor-chain panning → bypass.
5. Ambience layer off.
6. **Never degraded:** video decode/playback, stereo correctness, head tracking, A/V sync.

## 7. Measurement plan

- Frame-time instrumentation from Stage 05 (p50/p95/p99 + dropped-frame count).
- A/V sync measurement in Stage 06 (±40 ms gate).
- Drift + latency logs in Stage 07.
- 30-min soak + thermal + battery in Stage 15.
- All logs to Drive `07_TESTING`; no numbers quoted without a log behind them.
