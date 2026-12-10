# CINEMAX VR

> **Premium Android VR cinema for phone-based headsets — one luxurious theatre, one massive curved screen, spatial headphone audio.**

CINEMAX VR turns a phone-based VR headset (Cardboard-compatible viewer) into a private cinema: browse your locally stored movies, pick a seat, walk down the aisle, sit down, and watch on an IMAX-inspired curved screen with head-tracked stereo rendering and spatial audio. A full non-VR cinema mode is included for ordinary viewing.

**Status: Prompt 01.1 — independent technical review corrections (documentation only). No application code or APK yet.** Prompt 02 remains gated on review, CI validation, Git push, and Drive sync. See [PROJECT_MASTER.md](PROJECT_MASTER.md), [PROMPT_01_1_REVIEW_REPORT.md](PROMPT_01_1_REVIEW_REPORT.md), and [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md).

---

## What this project is

| | |
|---|---|
| **Deliverable** | Installable Android APK (sideloaded; no Play Store dependency) |
| **Target device** | Xiaomi Redmi Note 10 — Snapdragon 678, Adreno 612, 6 GB RAM, 6.43″ AMOLED 2400×1080 @ 60 Hz |
| **VR mode** | Stereo rendering + lens-distortion correction + Cardboard-managed 3DoF orientation (sole tracker) |
| **Non-VR mode** | Full cinema UI + playback on the phone screen |
| **Video** | Local files via MediaStore, decoded once with Media3/ExoPlayer, texture reused for both eyes |
| **Audio** | Media3-managed movie audio; optional reversible PCM processing; separate ambience; no fabricated surround or dialogue isolation |
| **Interaction** | Gaze + head movement + touch (camera hand-tracking explicitly postponed) |
| **Language / UI** | Kotlin + Jetpack Compose (Material 3) |
| **Graphics** | OpenGL ES 3.x custom renderer (theatre + shared decoded video texture for both eyes) |

## What it is not

- Not an official IMAX product and not Dolby-certified. No such claims are made anywhere in this project.
- Not 6DoF positional tracking. Phone IMUs provide 3DoF orientation only; "walking down the aisle" is scripted locomotion, not tracked position.
- Not photorealistic desktop-class graphics. The nominal 60 Hz target is unmeasured; performance gates are provisional (see [PERFORMANCE_PLAN.md](PERFORMANCE_PLAN.md) and [PERFORMANCE_VALIDATION.md](PERFORMANCE_VALIDATION.md)).
- No fabricated surround channels. If the source is stereo, the output stays stereo (spatialized, not upmixed).

## Repository map

| File | Purpose |
|---|---|
| [PROJECT_MASTER.md](PROJECT_MASTER.md) | Single source of truth: vision, scope, principles, stage gates |
| [DEVICE_PROFILE.md](DEVICE_PROFILE.md) | Target-device verification (Redmi Note 10) and sandbox resource audit |
| [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md) | Evidence-graded research findings (official / verified / desk / unknown) |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture, module map, data flows, threading |
| [AUDIO_PIPELINE_DESIGN.md](AUDIO_PIPELINE_DESIGN.md) | Media3 PCM processing, alternatives, route/sync limitations |
| [HEAD_TRACKING_DESIGN.md](HEAD_TRACKING_DESIGN.md) | Single Cardboard tracker, 3DoF, coordinate/lifecycle validation |
| [BUILD_TOOLCHAIN.md](BUILD_TOOLCHAIN.md) | Pinned Android, Kotlin, Compose, Media3 and Cardboard versions |
| [PERFORMANCE_VALIDATION.md](PERFORMANCE_VALIDATION.md) | Measurable targets and device profiling protocol |
| [CI_STRATEGY.md](CI_STRATEGY.md) | Docs-only vs. actual APK CI semantics |
| [PROMPT_01_1_REVIEW_REPORT.md](PROMPT_01_1_REVIEW_REPORT.md) | Independent review decisions, limitations and Prompt02 gate |
| [TECH_DECISIONS.md](TECH_DECISIONS.md) | Every major decision with alternatives, evidence, risks, validation |
| [TECH_RESEARCH.md](TECH_RESEARCH.md) | Technology-by-technology research notes and source links |
| [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md) | The complete 18-stage roadmap with acceptance criteria |
| [PERFORMANCE_PLAN.md](PERFORMANCE_PLAN.md) | Frame budget, GPU/CPU/memory budgets, degradation ladder |
| [RISK_REGISTER.md](RISK_REGISTER.md) | Risks, likelihood, impact, mitigations, owners |
| [TEST_STRATEGY.md](TEST_STRATEGY.md) | Test levels, device matrix, pass/fail criteria |
| [TASK_STATUS.md](TASK_STATUS.md) | Live task tracker (Prompt 01.1 review status) |
| [KNOWN_ISSUES.md](KNOWN_ISSUES.md) | Known issues and blockers (incl. sandbox build impossibility) |
| [DRIVE_INDEX.md](DRIVE_INDEX.md) | Google Drive project folder structure and links |
| [CHANGELOG.md](CHANGELOG.md) | Version history |

## Build & run (from Prompt 02 onward)

The Android project skeleton is created in **Prompt 02**. Builds run on **GitHub Actions CI** (see `.github/workflows/android-build.yml`) because the Prompt 01 sandbox cannot reach Google's SDK/Maven hosts — see [DEVICE_PROFILE.md](DEVICE_PROFILE.md) §5 and [KNOWN_ISSUES.md](KNOWN_ISSUES.md) KI-001. On a local machine with Android Studio, open the project and run the `app` configuration; the APK installs on any API 26+ device.

## Project infrastructure

- **GitHub (source of truth):** https://github.com/siddharth7435/CineMaX-VR
- **Google Drive (reports, assets, builds, backups):** https://drive.google.com/drive/folders/1q2ZnHkgSLivDK6JVn_wSE22nLVVtLzXJ — structure in [DRIVE_INDEX.md](DRIVE_INDEX.md)

## Review workflow

ChatGPT acts as independent technical reviewer. After each stage: code + docs are committed here, copies are synced to Drive, and the commit hash + Drive link are handed over for review. Unresolved questions are listed openly in [KNOWN_ISSUES.md](KNOWN_ISSUES.md) and [RISK_REGISTER.md](RISK_REGISTER.md) — nothing is marked complete merely because a document exists.

---

*Evidence standard: every claim in this repository is graded as **officially documented**, **experimentally verified**, **desk-researched but untested**, or **unknown**. No physical-device testing has been performed yet; the Redmi Note 10 has not been connected to this project. See [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md) §1.*
