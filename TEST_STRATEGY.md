# TEST_STRATEGY — CINEMAX VR

> Principle: **no test result is claimed without a log, screenshot, or measurement behind it.** Emulator tests validate logic; only the physical Redmi Note 10 validates performance, sensors, codecs, and comfort.

---

## 1. Test levels

| Level | What | Where | From stage |
|---|---|---|---|
| Unit | Fusion math, distortion math, repository, state machines | JVM (CI) | 02+ |
| Instrumented | Compose UI, MediaStore, player session | Emulator + device (CI/local) | 03+ |
| Perf | Frame times, A/V sync, drift, latency, thermal, battery | Device (emulator only for logic) | 05+ |
| Subjective | Distortion correctness, comfort, HRTF quality, visual quality | Physical viewer + device + headphones | 05, 11, 12 |
| Soak | 30-min sustained playback | Physical device | 15 |

## 2. Pass/fail criteria (gates)

| Gate | Criterion |
|---|---|
| Stage 02 | CI `assembleDebug` green; APK installs + launches |
| Stage 03 | H.264 plays start-to-finish; seek OK; corrupt file → graceful error |
| Stage 04 | Library correct; permission grant/deny/partial handled |
| Stage 05 | Distortion: straight lines/right angles in viewer; 60 fps 5 min; p95 frame < 16.6 ms |
| Stage 06 | A/V offset ≤ ±40 ms; 60 fps 10 min with video |
| Stage 07 | 10-min pitch/roll drift < 2°; motion-to-photon < 50 ms; no rest jitter |
| Stage 08 | 60 fps stereo with full theatre + video; within draw-call/triangle budget |
| Stage 09 | 3 lighting states distinct; glow spill visible; 60 fps held |
| Stage 10 | Full flow both modes, no dead ends |
| Stage 11 | Walk reaches chosen seat; comfort check passed |
| Stage 12 | Bypass transparent; stereo stays stereo; sync held; HRTF subjective pass |
| Stage 13 | Controls operable by gaze + touch; lighting transitions correct |
| Stage 14 | Parity checklist complete |
| Stage 15 | 60 fps 30 min (or documented tier); no throttle crash |
| Stage 16 | Full matrix on Redmi Note 10; failures logged with severity |
| Stage 17 | Clean install + upgrade; versioning correct |

## 3. Device matrix

| Device | Purpose | Availability |
|---|---|---|
| Emulator (API 30/35, x86_64) | Logic, UI, CI smoke | Stage 02+ (CI/local) |
| Any API 26+ phone | Interim logic/perf sanity | As available |
| **Xiaomi Redmi Note 10 (6 GB)** | **Authoritative validation** | Stage 16 (physical device required) |
| Cardboard-compatible viewer + QR profile | Distortion/comfort validation | Stage 05+ |

## 4. Test assets

- Videos: H.264 MP4 (1080p), HEVC MP4, MKV, SBS stereo sample, short/long clips, corrupt file.
- Viewer: user's actual headset + QR/manual parameters.
- Headphones: user's actual headphones (HRTF is headphone-dependent).
- All results → Drive `07_TESTING` with date, build hash, device, and log/screenshot.

## 5. What is explicitly not tested in Prompt 01

Everything except repo/Drive/audit/network checks (FINAL_RESEARCH_REPORT §5). No code exists to test.
