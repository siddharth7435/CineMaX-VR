# KNOWN_ISSUES — CINEMAX VR

> Open issues are **not hidden**. Each item: severity, impact, mitigation, and what unblocks it. Nothing here is marked resolved without evidence.

---

## KI-001 — Sandbox cannot compile Android (egress restriction) · Severity: High (for this environment) / Mitigated

- **What:** The Prompt 01 sandbox cannot download the Android SDK (`dl.google.com`), Gradle (`services.gradle.org`), or Maven dependencies (`maven.google.com`, `repo.maven.apache.org`). No JDK/Gradle/SDK is installed. A local APK build is impossible here.
- **Evidence:** Network probes 2026-12-10 (DEVICE_PROFILE §4). Disk (20 GiB) and RAM (3.9 GiB) are sufficient; network is the blocker.
- **Mitigation:** All builds run on GitHub Actions CI (`.github/workflows/android-build.yml`); local Android Studio is the second path. Sandbox is used for docs/code authoring only.
- **Unblocks when:** Stage 02 CI build goes green (expected — CI has full network).

## KI-002 — No physical-device validation yet · Severity: High (for performance claims)

- **What:** The Redmi Note 10 has never been connected to this project. Codec list, sensor rates/noise, audio latency, thermal behaviour, and all fps numbers are **unknown**.
- **Mitigation:** DEVICE_PROFILE §7 checklist; Stage 16 gate; no performance claims made until then.
- **Unblocks when:** Device + viewer + test videos are available (Stage 16; interim checks from Stage 05).

## KI-003 — Cardboard NDK vs. custom distortion (TD-04) undecided · Severity: Medium

- **What:** TD-04 recommends Cardboard params+tracker with a custom GLES 3.x distortion shader, but the NDK integration weight (CMake, NDK ~750 MB in CI) and shader correctness are both untested.
- **Mitigation:** Stage 05 spike decides; fallback is full Cardboard NDK.
- **Unblocks when:** Stage 05 distortion test passes (or fallback triggers).

## KI-004 — HRTF implementation path (TD-07) is the largest effort risk · Severity: Medium

- **What:** Convolution HRTF in an Oboe thread is significant DSP work; CPU cost on Kryo 460 unmeasured.
- **Mitigation:** Staged (panning → convolution); bypass always available; ambience separable.
- **Unblocks when:** Stage 12 measurements + subjective evaluation.

## KI-005 — Compile/target SDK pin (TD-02) needs reviewer sign-off · Severity: Low

- **What:** `compileSdk/targetSdk 35` recommended; 36 is newer. Sideloaded APK has no Play enforcement, but behaviour changes still apply.
- **Unblocks when:** ChatGPT review + Stage 02.

## KI-006 — Viewer profile unknown · Severity: Medium (for Stage 05)

- **What:** The user's actual headset (lens/IPD/screen-to-lens distance, QR profile) is unknown. Distortion cannot be validated without it.
- **Mitigation:** Manual parameter entry as fallback; QR scanning optional in v1.
- **Unblocks when:** User provides viewer model/QR (needed by Stage 05).

## KI-007 — Test video corpus missing · Severity: Low (for Prompt 01)

- **What:** No H.264/HEVC/MKV/SBS test files exist yet.
- **Unblocks when:** User provides files or Stage 03 creates fixtures (needed by Stages 03–06).

---

*Resolved issues will be moved to CHANGELOG.md with evidence. None resolved yet — Prompt 01 has no code.*
