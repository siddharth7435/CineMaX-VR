# KNOWN_ISSUES — CINEMAX VR

> Open issues remain visible until closed with evidence. Severity is context-specific; “planned” is not “resolved.”

## KI-001 — Android project/toolchain not built · High / open
- **What:** This checkout has no Gradle Android project. Sandbox lacks JDK/SDK/Gradle and egress to Android/Maven/Gradle artifact hosts is restricted.
- **Impact:** No APK, emulator or Android compilation result exists. Prior workflow run `48459050596` was a docs/project-detection no-op, not an APK build.
- **Mitigation:** `CI_STRATEGY.md` and workflow now distinguish docs validation from actual assembly; manual `mode=android` must fail when project absent. Stage02 adds real project/build.
- **Unblocks:** Stage02 successful actual `assembleDebug`, install and launch.

## KI-002 — Target device has not been physically tested · High for runtime claims
- **What:** Redmi Note 10 codec list, GLES driver, sensor accuracy/rate, audio routes/latency, thermal behavior, battery and fps remain unknown.
- **Mitigation:** `DEVICE_PROFILE.md` Stage16 checklist and `PERFORMANCE_VALIDATION.md` measurement plan. No benchmark/target-device result claimed.
- **Unblocks:** actual device and reproducible logs.

## KI-003 — Cardboard/GLES interop and distortion approach · Medium/High
- **What:** Whether Cardboard v1.36 distortion renderer works in selected GLES3 context is untested; quaternion component ordering at JNI boundary needs source/sample confirmation.
- **Mitigation:** pin v1.36.0; Stage05 spike; single tracker; fallback to SDK mesh in GLES3 only after optical validation.
- **Unblocks:** context, axis and optical grid tests on actual device/viewer.

## KI-004 — Media3 PCM processor and integration compatibility · Medium/High
- **What:** No code confirms exact pinned Media3 `DefaultRenderersFactory`/`DefaultAudioSink` integration or processor group delay/CPU. Offload/passthrough can bypass the processor.
- **Mitigation:** Stage03 identity processor + bypass; retain Media3 master; disable offload/passthrough/tunneling for processing; fail closed to bypass.
- **Unblocks:** compiled identity processor and measured audio route tests.

## KI-005 — Audio sync/latency across routes · High for processed/Bluetooth playback
- **What:** Wired and Bluetooth latency, Android route reconfiguration and separate ambience player alignment are unknown. Two AudioTracks are not assumed sample-accurate.
- **Mitigation:** measure wired and Bluetooth independently with flash+click; no guessed static delay; disable optional processing/ambience if sync gate fails; recommend wired headphones.
- **Unblocks:** route-specific physical measurements.

## KI-006 — Toolchain pins are documented, not build-proven · Medium
- **What:** AGP9.2.0/Gradle9.4.1/JDK17 and pinned Cardboard/NDK/CMake whole-project compatibility has not been tested. `targetSdk 35` is conservative, not Play policy certification.
- **Mitigation:** first Stage02 CI build; one-pin-at-a-time corrections with source and decision record.
- **Unblocks:** clean CI build and Android Studio comparison.

## KI-007 — Cardboard pose accuracy/latency and comfort unknown · Medium/High
- **What:** Selected sole source is Cardboard Head Tracker; selection is desk-researched. No target phone drift, motion-to-photon, axis, recenter or comfort result exists.
- **Mitigation:** fixed pose/non-VR fallback; measured drift and optical latency; no second sensor fusion.
- **Unblocks:** Stage07 target-device report.

## KI-008 — Viewer and test-media corpus absent · Medium for later stages
- **What:** Actual headset QR/profile, test clips and headphones are not provided in this workspace.
- **Mitigation:** collect before Stage05/06/12; maintain reproducible asset hashes.
- **Unblocks:** required hardware/assets become available.

## KI-009 — Performance and battery targets are provisional · Medium
- **What:** Frame, memory, thermal, audio and battery thresholds are planning gates, not measured capabilities. 60 Hz panel does not prove 60 fps app rendering.
- **Mitigation:** report traces, conditions and uncertainty; revise targets only with evidence; degrade theatre effects first.
- **Unblocks:** Stage05–16 device data.

## KI-010 — Mix semantics and HRTF scope · Medium
- **What:** A mixed soundtrack cannot yield independent dialogue. Full convolution HRTF and separate ambience mixing remain unimplemented.
- **Mitigation:** preserve source; optional full-stereo-bus processor only; no upmix or isolation claim; ambience separately controlled and disabled on sync issue.
- **Unblocks:** no blocker to Prompt02; any expanded audio promise needs new design and tests.

---

No issues above are experimentally resolved. Prompt 01.1 documentation is not an application implementation.
