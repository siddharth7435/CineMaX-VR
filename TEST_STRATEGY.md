# TEST_STRATEGY — CINEMAX VR

> **No test result is claimed without a build log, trace, screenshot or measurement.** Emulator tests validate application logic; only the physical Redmi Note 10 + actual viewer can qualify target performance, sensors, codecs, optics and comfort.

## 1. Levels and required evidence

| Level | Scope | Environment | Earliest |
|---|---|---|---|
| Docs validation | Required documents, headings, local links, workflow contract | GitHub Actions | Prompt 01.1 |
| Unit | Media state, repository, mapping/filter math; Cardboard conversions | JVM/CI | Stage02+ |
| Instrumented | Compose, permissions, MediaStore, Media3 playback | Emulator/device | Stage03+ |
| Integration | Gradle project + native Cardboard, GLES context, Media3 Surface | CI + device | Stage02/05+ |
| Performance | Frame pacing, decoder count, AV sync, processor timing, drift, thermal, battery | Physical device | Stage05+ |
| Subjective/optical | Lens distortion, comfort, audio quality | Actual viewer, phone, headphones | Stage05/11/12 |
| Soak | Sustained playback and thermal behavior | Physical device | Stage06/15 |

## 2. Gate matrix

| Gate | Proposed criterion (target, not current result) | Evidence required |
|---|---|---|
| Prompt 01.1 docs | Required docs exist and local references resolve; workflow distinguishes docs-only from APK build | Docs validation output and CI job summary |
| Stage02 | Actual `assembleDebug` succeeds; APK installs/launches | CI Gradle log + artifact + install/launch record |
| Stage03 | H.264 MP4 plays start-to-finish; seek/pause/resume; graceful corrupt/unsupported failure; identity processor equals bypass | Media3 analytics, playback test and processor trace |
| Stage04 | Library and permission/partial states correct on API30 and API33/34+ | Instrumented matrix, screenshots/logs |
| Stage05 | Viewer test grid optically correct; single Cardboard tracker; frame pacing reported over 5-min run | Device/viewer/version, image review, Perfetto trace |
| Stage06 | one decoder supplies both eyes; wired event A/V offset within ±40 ms; no unexplained stall over 30-min soak | Decoder logs, flash+click external capture, Media3/FrameTimeline trace |
| Stage07 | 10-min stationary pitch/roll drift ≤2° target; motion-to-photon p95 <50 ms target only if optically measured; lifecycle/recenter correct | High-speed camera/rig method, uncertainty, Cardboard/frame logs |
| Stage08–09 | Full scene meets documented frame target; environment degradations used before playback changes | Frame/GPU trace at each visual quality tier |
| Stage10–11 | Full flow reaches selected seat; comfort controls available and feedback recorded | Walkthrough and comfort form; scripted motion labeled virtual |
| Stage12 | Reversible bypass, no source-file mutation/upmix/dialogue-isolation claim; processor p99 <½ PCM block, zero underruns in 30 min; wired sync ±40 ms; Bluetooth independently measured | CPU/underrun counters, route IDs, AV captures, listening notes |
| Stage13–14 | Gaze/touch controls and non-VR parity pass; no hand detection | Interaction/parity matrix |
| Stage15 | 30-min warm and 60-min extended soak; no crash/severe thermal issue; metrics reported, no unmeasured FPS claim | Perfetto, thermal/memory/audio logs, fixed test conditions |
| Stage16 | Target hardware/device profile and all applicable tests documented | Signed report with device/build/route details and failures |
| Stage17 | Clean install/upgrade, release artifact hash verified | CI/release log and artifact hash |

## 3. Device/routes matrix

| Target | Validates | Notes |
|---|---|---|
| Emulator API30/API36 | UI, state, permissions, build/install smoke | Does not validate sensors, Cardboard optics, decoder behavior, latency or comfort |
| Any API26+ phone | Compatibility smoke | Not authoritative for target performance |
| Redmi Note 10 6 GB actual unit | Codec, GLES, sensor, audio routes, performance/thermal | Required for device qualification; none has been done |
| Cardboard-compatible viewer + actual QR/profile | Distortion, eye alignment, comfort | Viewer/profile currently unknown |
| Wired 3.5mm/USB-C headphones | Preferred A/V and optional processing path | Record route/device/sample rate |
| Bluetooth A2DP headphones | Compatibility and route-specific sync | Higher/variable latency expected; never assume low-latency mode |

## 4. Test assets and reproducibility

Use short known H.264 1080p test video with synchronized flash/click and timecode, longer H.264 soak clip, optional HEVC only if device advertises it, mono/SBS samples, and malformed/unsupported file. Record asset hashes and rights. Each result goes to Drive `07_TESTING` with UTC date, app commit, device build, viewer profile, source clip hash, route, brightness, thermal/battery conditions, tool versions, raw logs and uncertainty.

## 5. Not tested in Prompt 01.1

No Android project exists in this checkout. No compilation, emulator, physical phone, Cardboard viewer, Media3 PCM processor, audio sync, sensor, performance, thermal or battery test is claimed. Docs-only CI is documentation validation only. See `PROMPT_01_1_REVIEW_REPORT.md`.
