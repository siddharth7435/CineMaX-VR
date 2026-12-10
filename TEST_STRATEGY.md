# TEST_STRATEGY — CINEMAX VR (Prompt 01.1 corrections)

> Principle: **No test result without a build log, raw trace, screenshot or measurement.** CI validates code/build; only the physical Redmi Note 10 + actual viewer/audio route validates device sensors, codecs, comfort and latency. Prompt 01.1 has not built or run the app.

## 1. Test levels

| Level | What | Where | From stage |
|---|---|---|---|
| Documentation | Markdown lint, required files, CI mode and evidence-link consistency | GitHub Actions | Prompt01.1 |
| Unit | Models, player state, permission logic, audio processor format/bypass, coordinate transforms | JVM CI | 02+ |
| Instrumented | Compose, MediaStore, Media3 session/lifecycle, native tracker creation/release | Emulator + device | 02+ |
| Rendering/perf | OES texture, both eye mapping, frame deadlines, decoder count | Physical device + viewer; emulator logic only | 05+ |
| Audio/sync | Identity/bypass, processor p99/underrun, AV flash+click, wired/Bluetooth routes | Physical device + capture rig/headphones | 03,06,12+ |
| Tracking | axis mapping, recenter, drift, pose timing and motion-to-photon | Physical Redmi Note 10 + viewer + high-speed capture | 05–07 |
| Subjective | optical distortion, comfort, sound quality, controls | physical viewer/device/users | 05,11–13 |
| Soak | playback, thermal, memory, battery | physical device | 15–16 |

## 2. Test gates / proposed criteria

| Gate | Criterion (target, not current result) |
|---|---|
| Prompt01.1 docs | Required docs exist; Markdown and consistency validator pass; workflow labels docs-only honestly |
| Stage02 | Real clean CI `./gradlew test lint assembleDebug` (or exact project tasks) succeeds; install/launch; build artifact exists |
| Stage03 | Baseline H.264 MP4 plays start-to-finish; seek/pause/resume; corrupt/unsupported gives graceful error; processor identity/bypass is tested |
| Stage04 | MediaStore content/permission/partial-access matrix works on API30, 33, 34+ |
| Stage05 | Cardboard profile, single tracker, coordinate axes/eye order, viewer distortion; record frame p50/p95/p99 for 5 min |
| Stage06 | One decoder verified; same current source frame sampled in both eyes; wired AV offset within ±40 ms at start/middle/end/seek; 30-min playback trace |
| Stage07 | Proposed pitch/roll drift ≤2° over 10 min; motion-to-photon p95 <50 ms if objectively measured; invalid/stale pose fallback works |
| Stage08/09 | Full scene meets measured frame gate or documented lower graphics tier; movie/eyes/tracking/sync unchanged |
| Stage10/11 | Full flow; scripted walk has skip/fade/comfort option and no physical-6DoF claim |
| Stage12 | Reversible processor; no surround upmix/dialogue extraction; p99 processing <half block; zero underruns; wired AV offset ≤±40 ms; Bluetooth reported independently |
| Stage13/14 | Gaze + touch controls work; non-VR playback parity; tracker paused outside VR |
| Stage15 | 30-min warm + 60-min extended soak, no crash; frame/thermal/memory/battery figures with run conditions |
| Stage16 | Full physical-device matrix; all exceptions recorded, no unsupported codec assumption |
| Stage17 | Signed package installs clean and upgrades; hash/release notes recorded |

## 3. Audio validation specifics

- Compare unprocessed baseline with processor identity/bypass, then optional spatial mode. Bypass must be immediate and must not modify any source file.
- Use a test clip with visible flash/timecode and synchronized click/clap. Measure external output timing; a listening impression alone cannot establish milliseconds of sync.
- Repeat at least 10 events at start/mid/end, after pause/resume/seek, across wired and Bluetooth routes. Report each output route, sample rate/format, route-change handling and capture uncertainty.
- Verify format changes, mono/stereo/recognized multichannel inputs, processor reset/release, audio focus, activity recreation and route change. Do not claim mixed-track dialogue isolation.
- Ambience remains separate; test and report its alignment; disable if independent player timing is audible or unstable.

## 4. Tracking validation specifics

- Cardboard is the only pose source. Verify no app SensorManager orientation stream is active during VR.
- Unit test quaternion/vector mapping against known-axis reference and the pinned SDK's verified quaternion ordering before device use.
- On physical device, run 10-minute stationary drift, yaw/pitch/roll sweeps, recenter, pause/resume, display-orientation change, headset exit/re-entry; record Cardboard profile and Android build.
- Optical motion-to-photon requires controlled motion and high-speed camera or equivalent. Perfetto timestamps alone are not an optical measurement.
- Emulator tests do not establish physical sensor quality, drift, comfort or optical latency.

## 5. Device/content matrix

| Environment | Purpose | Availability / evidence |
|---|---|---|
| Emulator API30 and API35/36 | logic, UI, permissions, CI smoke; not performance authority | Stage02+ |
| API26+ interim phone | API floor / compatibility | As available |
| Redmi Note 10, exact 4/6 GB variant and build fingerprint recorded | authoritative target codec/GLES/sensor/audio/thermal validation | Stage16 physical access required |
| Actual Cardboard-compatible viewer + QR/profile | stereo, lens distortion, comfort | Stage05+ |
| Wired 3.5 mm / USB-C + Bluetooth headphones | route-specific audio and AV sync | Stage03/06/12 |

Test clips: 1080p H.264 MP4 baseline; HEVC only if advertised; MKV/container sample; mono and SBS samples; long clip; corrupt file; flash+click AV clip. Keep test assets and raw results in Drive `07_TESTING` or `06_AUDIO` as appropriate with file hash/license details.

## 6. Evidence capture

Each run records app commit, CI workflow/run URL or APK hash, Gradle/JDK/SDK pins, device fingerprint/API/GLES/codec, Cardboard viewer profile, clip hash/format, output route/headphones, brightness, battery/thermal state, start/end time, raw traces/logs and measurement uncertainty. Summaries must distinguish official API behavior, desk research, experiment, and unknown. Never upgrade a target into a result without stored evidence.

## 7. Prompt 01 / 01.1 actual validation status

No application code compiled or run; no APK, emulator, Cardboard viewer, Redmi Note 10, audio route, motion rig, benchmark or AV sync measurement has been used. Earlier workflow run `48459050596` succeeded by skipping Android build tasks because no Gradle project existed; it was not an APK build. Prompt01.1 CI should validate documents only and state “APK not attempted.”
