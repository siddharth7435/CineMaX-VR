# DEVICE_PROFILE — Target Device & Resource Audit

> **Verification status: DESK-RESEARCHED ONLY.** The physical Redmi Note 10 has not been connected to this project. No device testing, benchmarks, or sensor measurements have been performed. Everything below is from official Xiaomi pages and GSMArena, cross-checked. Fields marked **UNKNOWN** require the physical device (see §7 checklist).

---

## 1. Xiaomi Redmi Note 10 — verified specifications

Sources: Xiaomi official specs (mi.com/global/product/redmi-note-10/specs, mi.com/in/redmi-note-10/specs) and GSMArena (xiaomi_redmi_note_10-10247). All three agree; no contradictions found.

| Subsystem | Specification | Evidence |
|---|---|---|
| SoC | Qualcomm Snapdragon 678 (SDM678, 11 nm) | Officially documented |
| CPU | Octa-core Kryo 460: 2× 2.2 GHz Gold + 6× 1.7 GHz Silver, 64-bit | Officially documented |
| GPU | Qualcomm Adreno 612 | Officially documented |
| GPU APIs | OpenGL ES 3.2, Vulkan 1.0, OpenCL 2.0 | Officially documented (Notebookcheck/Adreno 612) |
| Display | 6.43″ Super AMOLED, 2400×1080 (20:9), ~409 ppi, 60 Hz nominal | Officially documented |
| Display extras | 4,500,000:1 contrast, 700 nits typ / 1100 nits peak, DCI-P3, Gorilla Glass 3 | Officially documented |
| RAM | 4 GB or 6 GB LPDDR4X (project targets the 6 GB variant) | Officially documented |
| Storage | 64/128 GB UFS 2.2 + microSDXC (dedicated slot, up to 512 GB) | Officially documented |
| OS | Android 11 (MIUI 12) at launch; upgradable to Android 12 (MIUI 14) | Officially documented |
| Battery | 5000 mAh Li-Po, 33 W wired charging | Officially documented |
| Sensors | Accelerometer, gyroscope, electronic compass, proximity, ambient light | Officially documented |
| Audio | Stereo speakers, 3.5 mm jack, Hi-Res Audio (24-bit/192 kHz) | Officially documented |
| Connectivity | Wi-Fi 802.11 a/b/g/n/ac dual-band, Bluetooth 5.0, USB-C 2.0, **no NFC**, IR blaster | Officially documented |
| Dimensions / weight | 160.5 × 74.5 × 8.3 mm, 178.8 g | Officially documented |
| Camera video | 4K@30, 1080p@30/60 (relevant only as codec capability hint) | Officially documented |

### What this means for CINEMAX VR

- **Stereo budget:** 2400×1080 @ 60 Hz → two eye buffers of 1200×1080. The Adreno 612 is a **lower mid-range** GPU in third-party comparisons; no benchmark number is used as a CINEMAX measurement. The theatre scene must be budgeted as a low-poly, baked-lighting scene with a single dynamic screen-glow light, not a real-time global-illumination scene. See PERFORMANCE_PLAN.
- **Tracking:** gyro + accelerometer + compass present → 3DoF orientation tracking is feasible. No positional tracking hardware. Compass (magnetometer) exists but will be **off by default** for yaw (metal interference in headsets/rooms).
- **OS floor:** device ships Android 11 (API 30) / upgrades to Android 12 (API 31). The app's `minSdk` is set by the Cardboard SDK requirement (API 26), so the device is comfortably above the floor. `targetSdk`/`compileSdk` choice is TD-02.
- **Codecs:** device records 4K@30 H.264 and 1080p@60; decode capability for H.265/HEVC and high-bitrate files is **UNKNOWN** until `MediaCodecList` is queried on the device (Stage 16 checklist). The app must query codecs at runtime and degrade gracefully (see RISK_REGISTER R-03).

## 2. Provisional-spec corrections

The Prompt 01 brief listed "6 GB RAM, 6.43-inch AMOLED, 2400×1080, 60 Hz, gyroscope/accelerometer/compass" — **all confirmed correct** against official sources. No corrections needed. The brief's "nominal 60 Hz" is confirmed as the panel's standard refresh (no 90/120 Hz variant exists for this model).

## 3. Sandbox resource audit (Prompt 01 environment)

Audited 2026-12-10 in the Arena sandbox (`/home/user/CineMaX-VR`):

| Resource | Measured | Brief's assumption | Verdict |
|---|---|---|---|
| RAM | **3.9 GiB total** (3.7 GiB free at audit), no swap | ~2 GB | Better than assumed, still tight for Gradle + Android builds |
| Disk | **20 GiB available** on `/` (21 GiB total, 814 MiB used) | ~3 GB project storage | Ample for SDK + build cache |
| CPU | 2 vCPU (Intel Xeon @ 2.60 GHz, KVM) | — | Slow for full builds; CI preferred |
| OS | Debian 12 (bookworm), kernel 6.1 | — | — |
| Java | **Not installed** (`java: command not found`) | — | Blocker (see §5) |
| Gradle | **Not installed** | — | Blocker (see §5) |
| Android SDK / NDK | **Not installed** (`ANDROID_HOME` unset, no `sdkmanager`/`adb`) | — | Blocker (see §5) |
| Node / Python | Node v22.22.3, Python 3.11.2 | — | Available (not needed for Android build) |
| Git / gh | git 2.39.5, gh 2.23.0, authenticated | — | Working |

## 4. Sandbox network audit (the hard blocker)

Outbound egress from the sandbox is restricted to `github.com`, `codeload.github.com`, `api.github.com`, `registry.npmjs.org`, `pypi.org`, `files.pythonhosted.org`. Verified 2026-12-10:

| Host | Result |
|---|---|
| `github.com`, `api.github.com` | ✅ Reachable (HTTP 200) |
| `dl.google.com` (Android SDK downloads) | ❌ Blocked — `SSL_ERROR_SYSCALL` on TLS handshake |
| `maven.google.com` (AndroidX/Media3 artifacts) | ❌ Blocked (no response) |
| `repo.maven.apache.org` (Maven Central) | ❌ Blocked (no response) |
| `services.gradle.org` (Gradle distribution) | ❌ Blocked (no response) |
| `plugins.gradle.org` (Gradle plugins) | ❌ Blocked (no response) |
| `raw.githubusercontent.com` | ❌ Blocked (no response) |
| `deb.debian.org` (apt) | ❌ Unusable — apt lists dir permission denied; host not in allowlist |

## 5. Can a complete APK build be produced in this sandbox? **No.**

**Precise blocker:** even if a JDK were installed, the Android build toolchain cannot be provisioned — the SDK (`dl.google.com`), Gradle distribution (`services.gradle.org`), and all Maven dependencies (`maven.google.com`, `repo.maven.apache.org`) are unreachable from this sandbox. This is an egress-policy restriction, not a disk/RAM shortage (20 GiB disk and 3.9 GiB RAM would otherwise suffice for a minimal build).

**Historical estimate only (Prompt 01, not downloaded):** JDK 17 ≈ 190 MB download / ~320 MB extracted; cmdline-tools ≈ 130 MB; platform-35 ≈ 65 MB; build-tools ≈ 55 MB; NDK r27 ≈ 750 MB; Gradle 8.x ≈ 125 MB; Maven cache ≈ 300 MB. This estimate predates the Prompt 01.1 pins and is not an estimate for the selected toolchain (AGP 9.2.0 / Gradle 9.4.1 / SDK 36 / NDK 28.2). Disk is sufficient; network is not.

**Realistic alternative (adopted):** all APK builds run on **GitHub Actions** (`.github/workflows/android-build.yml`), which has full network access to Google/Maven hosts and preinstalled JDK + Android SDK. The sandbox is used for documentation, code authoring, and review — not for compilation. Local development on the user's machine with Android Studio is the second path. This is recorded as KNOWN_ISSUES KI-001 and RISK_REGISTER R-01.

## 6. What was NOT done (and why)

- No JDK/Gradle/SDK installed (would fail at download; avoided wasting time/storage).
- No emulator created (requires SDK + system images from `dl.google.com` — blocked).
- No device connected (Redmi Note 10 not physically available to this session).
- No benchmarks run; no benchmark score is quoted as a project result.

## 7. Physical-device verification checklist (for Stage 16)

When the Redmi Note 10 is available, record the following (with `adb` + a small probe app) before any performance claims are made:

1. `adb devices`, `adb shell getprop` (Android version, API level, build fingerprint).
2. `MediaCodecList` dump: H.264/HEVC decode profiles/levels, max resolution/fps, `FEATURE_SecurePlayback`.
3. Sensor list (`SensorManager.getSensorList`): gyro/accel/magnetometer presence, max rates, batching support.
4. Display: refresh rate (`Display.getRefreshRate`), size/density.
5. Audio: `AudioManager` sample rate, latency estimate, headphone detection.
6. Thermal: sustained 30-min playback temperature + frame-time log (Stage 15/16).
7. Viewer profile: Cardboard QR parameters for the user's actual headset (lens/IPD/screen-to-lens distance) — required for correct distortion (see TECH_RESEARCH §7).
