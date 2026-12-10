# CHANGELOG — CINEMAX VR

All notable project changes are recorded here (UTC). No application build has shipped.

## [Unreleased] — Prompt 01.1 technical review corrections (2026-12-10)

### Added
- Audio path design selecting Media3-managed PCM processing; explicit comparison with platform AudioEffect, custom Oboe, and OpenAL options (`AUDIO_PIPELINE_DESIGN.md`).
- Cardboard-only head tracking contract, coordinate/lifecycle requirements, 3DoF scope and optical validation plan (`HEAD_TRACKING_DESIGN.md`).
- Version-pinned Android toolchain proposal with compatibility evidence (`BUILD_TOOLCHAIN.md`).
- Measurable performance target matrix and device profiling protocol (`PERFORMANCE_VALIDATION.md`).
- CI strategy distinguishing docs validation from actual Android APK assembly (`CI_STRATEGY.md`).
- Prompt 01.1 independent review report and Prompt 02 recommendation (`PROMPT_01_1_REVIEW_REPORT.md`).
- Repository docs validator (`scripts/validate_docs.py`).

### Changed
- Reconciled architecture, technical decisions, research, roadmap, performance plan, project master, risks, tests, known issues, status and README with selected media/tracking/toolchain ownership.
- Reworked Android Actions workflow to run documentation validation, explicitly report no-project docs-only state, fail an expected Android build without project files, and upload APK only after actual assembly.

### Evidence / not performed
- Official source references are recorded in the technical docs.
- Local docs validation, pinned markdownlint-cli2 0.18.1, workflow YAML parsing, and `git diff --check` passed.
- Final auto-mode workflow run [48574422214](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48574422214) passed docs validation/lint on `e38e47a`, found no complete project, and skipped APK assembly. Manual `mode=android` run [48574427467](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48574427467) failed as expected when no Gradle Android project was present. Neither run compiled an APK. Historical run `48459050596` was also only a project-detection no-op.
- Prior Prompt 01/01.1 branch history was preserved and the integrated changes were pushed to the existing branch. The existing Drive root was retained; current Prompt 01.1 document mirrors are linked in `DRIVE_INDEX.md`, and their names/IDs/destination parents were checked by Drive listing/search. The existing Drive index was refreshed in place and read back.
- No app source, Gradle project, APK, emulator run or physical-device test was added/performed. All performance/audio/tracking/device values remain targets or unknowns, not test results.

## Prompt 01 — Infrastructure, Research & Architecture (2026-12-10)

### Added
- Initial project vision, target-device profile, research, architecture, decision records, roadmap and support documents.
- Existing Drive root `CINEMAX-VR-PROJECT` and its 12 folders.
- Initial Android workflow scaffold.

### Verified at the time
- Earlier repository/Drive/resource/network checks are described in `FINAL_RESEARCH_REPORT.md` and `DEVICE_PROFILE.md`.
- The historical workflow run only tested checkout/project detection and did not compile an APK.
