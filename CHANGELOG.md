# CHANGELOG — CINEMAX VR

All notable project changes are recorded here. Dates use UTC. This project has not yet shipped an application build.

## [Unreleased] — Prompt 01.1: Independent Technical Review (2026-12-10)

### Added

- Audio pipeline architecture choosing Media3-managed playback with optional PCM `AudioProcessor`; documented alternatives, route limitations and validation.
- Head-tracking design selecting Cardboard `CardboardHeadTracker` as sole 3DoF orientation source.
- Pinned Android toolchain proposal and measurable performance-validation plan.
- CI strategy explicitly separating docs validation from a real APK build; explicit Android build expectation fails if project is absent.
- Independent review report and cross-document validation script.

### Changed

- Updated architecture, decision records, research, performance plan, roadmap, risk/test strategy, known issues, task status, final report, project master and README to remove contradictory Oboe movie output / dual sensor tracking recommendations.
- Updated GitHub Actions workflow for honest docs-only and Android build states.
- Updated Drive index with Prompt 01.1 sync destinations; Drive links remain pending until verified uploads.

### Validation

- Local consistency validator passed: 19 required paths, internal links and architecture decision markers.
- Markdown lint passed with pinned markdownlint-cli2 0.18.1; workflow YAML parsed successfully.
- Local consistency/Markdown/YAML checks passed. GitHub Actions run [48554003798](https://github.com/siddharth7435/CineMaX-VR/actions/runs/48554003798) passed docs validation; no Android project was detected and no APK was attempted.
- Six new Drive docs and revised `TECH_DECISIONS.md` uploaded and destination listings verified; the existing Drive index was updated in place and read-back verified. Remaining revised document copies are pending after the connector upload rate limit.
- No Android build, APK, device experiment or performance test has run.

## [Unreleased] — Prompt 01: Infrastructure, Research & Architecture (2026-12-10)

### Added
- Project vision, scope boundaries, quality priorities, and evidence policy (`PROJECT_MASTER.md`).
- Target-device profile and sandbox resource/network audit (`DEVICE_PROFILE.md`).
- Evidence-graded technical research with primary-source links (`TECH_RESEARCH.md`, `FINAL_RESEARCH_REPORT.md`).
- System architecture and 10 decision records, each including alternatives, evidence, reasoning, performance implications, risks, and validation (`ARCHITECTURE.md`, `TECH_DECISIONS.md`).
- Complete 18-stage development roadmap with objectives, dependencies, work, deliverables, acceptance, tests, risks, and completion evidence (`DEVELOPMENT_ROADMAP.md`).
- Performance budgets/degradation ladder, risk register, test strategy, live status, known issues, and Drive index.
- Google Drive root `CINEMAX-VR-PROJECT` and 12 verified subfolders.
- GitHub Actions Android build workflow scaffold (actual builds begin in Stage 02 once Gradle project files are present).

### Changed
- Replaced placeholder README with project overview and document map.

### Verified
- Repository history/branches/files inspected before edits.
- Drive credentials validated; root and all 12 subfolders created and enumerated.
- Sandbox RAM/disk/toolchain inventory and outbound-network probes completed.
- GitHub Actions workflow manual smoke run succeeded (checkout/project-detection only); toolchain and APK steps were correctly skipped because no Gradle project exists yet. Run: https://github.com/siddharth7435/CineMaX-VR/actions/runs/48459050596.
- No Android APK build, emulator run, physical-device test, or benchmark was performed.

### Pending
- Independent ChatGPT review; Prompt 02 must wait for that review.
- Stage 02 CI build to validate the actual Android toolchain and workflow.
