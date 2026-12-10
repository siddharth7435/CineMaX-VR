# KNOWN_ISSUES — CINEMAX VR (Prompt 01.1 review state)

> Open issues are explicit. Nothing is resolved without evidence. Prompt 01.1 is documentation/architecture only; no application build or device experiment has occurred.

## KI-001 — No Android project/build exists in current stage · Severity: High / Not blocking docs review

- **What:** The checkout has no Gradle Android project, JDK/SDK toolchain is unavailable in the restricted sandbox, and Android SDK/Maven/Gradle hosts are not reachable there. No APK has been compiled.
- **Evidence:** workspace inspection and Prompt 01 sandbox network audit documented in `DEVICE_PROFILE.md`.
- **Mitigation:** Prompt01.1 CI is explicit about docs-only vs real build; Stage02 hosted CI uses pinned toolchain. Prior run 48459050596 was a successful no-op/project-detection run, not APK build evidence.
- **Unblocks when:** Stage02 has an actual Android project and `assembleDebug` artifact.

## KI-002 — No physical Redmi Note 10 qualification · Severity: High

- **What:** No codec/GLES/sensor/audio route, latency, thermal, battery, comfort, or sustained frame performance has been measured on the target phone.
- **Mitigation:** use detailed test plan and maintain UNKNOWN status until Stage16/earlier physical spikes.
- **Unblocks when:** physical unit and Cardboard viewer are tested with logs.

## KI-003 — Exact Android/Cardboard toolchain unbuilt · Severity: Medium

- **What:** Proposed AGP9.2.0/Gradle9.4.1/JDK17/SDK36/Kotlin2.2.10/Cardboard1.36/NDK28.2.13676358/CMake3.22.1 has not been compiled together. Cardboard sample migration and GLES renderer compatibility remain unknown.
- **Mitigation:** clean CI project spike at Stage02; change one pin at a time and record rationale; Stage05 tests shared GLES3 context.
- **Unblocks when:** exact clean build and native renderer integration logs exist.

## KI-004 — Cardboard quaternion JNI component order not confirmed · Severity: Medium

- **What:** Public pose parameter comment specifies a four-float quaternion but does not label its component ordering. Do not assume x,y,z,w or w,x,y,z.
- **Mitigation:** inspect pinned v1.36.0 source/sample and add a known-axis unit/instrumentation test before applying pose.
- **Unblocks when:** implementation pins and verifies the SDK-specific component order.

## KI-005 — Target viewer profile unknown · Severity: Medium

- **What:** Headset lens/IPD/screen-to-lens profile and comfort characteristics unknown; distortion cannot be validated generically.
- **Mitigation:** Cardboard viewer QR/profile, actual viewer test; do not promise optical correction before then.
- **Unblocks when:** viewer profile is available and Stage05 grid test passes.

## KI-006 — Audio processor/HRTF and route latency unknown · Severity: High for optional spatial audio

- **What:** Media3 extension is officially supported for PCM, but app processor is not implemented. CPU, group delay, supported layouts, wired/Bluetooth AV sync and sound quality unknown.
- **Mitigation:** identity/bypass first, low-cost processor experiment only after baseline; disable offload/passthrough for PCM processing; never use Oboe as an unvalidated second movie sink; measure external AV sync.
- **Unblocks when:** Stage03/12 tests show bounded processing, no underruns, and route-specific AV results.

## KI-007 — Theatre ambience alignment unknown · Severity: Medium

- **What:** A separate Media3 player is independently buffered and routed; Android mixing does not promise app-level sample-accurate synchronization.
- **Mitigation:** ambience is optional, low level, independently muted/faded; disable on timing/route issue. Design shared sink only if evidence requires it.
- **Unblocks when:** Stage12 alignment/route test.

## KI-008 — Device codecs and sample corpus missing · Severity: Medium

- **What:** Target decoder list and licensed test clips are unavailable; HEVC/MKV/SBS support is not known.
- **Mitigation:** H.264 baseline plus query actual `MediaCodecList`; unsupported input has clear error; source/test asset licenses recorded.
- **Unblocks when:** Stage03/16 device matrix.

## KI-009 — 3DoF drift and motion-to-photon not measured · Severity: Medium

- **What:** Cardboard is the sole selected orientation source, but target sensor quality/optical latency are unknown. No true positional tracking exists.
- **Mitigation:** recenter, single tracker, fallback non-VR; optical rig at Stage07. Scripted aisle path is not 6DoF.
- **Unblocks when:** measured Stage07 results.

## KI-010 — Performance/thermal/battery figures are targets only · Severity: High for claims

- **What:** 60 Hz frame budgets, processor cost, PSS, thermal and battery targets are not measurements. No 90 FPS or full-film runtime claim.
- **Mitigation:** `PERFORMANCE_VALIDATION.md` protocol; graphics-first degradation; log actual run conditions.
- **Unblocks when:** physical 30/60-min soak and profiling reports exist.

## KI-011 — Camera hand detection is deliberately deferred · Severity: None / scope decision

- **What:** No camera hand tracking, MediaPipe, or hand model in Prompt01/01.1 or v1 plan.
- **Mitigation:** gaze/head pointing/touch and supported viewer button only.
- **Unblocks when:** not in current scope; requires a future explicit product decision.

---

*No Android implementation issue is marked resolved. Prompt02 remains gated on user review/approval of the Prompt01.1 architecture and toolchain pins.*
