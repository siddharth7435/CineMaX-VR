# CI_STRATEGY — Documentation Validation vs. Android APK Builds

> The workflow is named **CINEMAX CI**, not “APK build”, because Prompt 01.1 still has no Android project. A green documentation check is never presented as evidence of a compiled APK.

## Two explicit states

### Documentation-only state (current Prompt 01.1)

On every push, pull request, or manual workflow dispatch, `docs-validation` runs:

1. Pinned Markdown lint (`markdownlint-cli2` 0.18.1, config in `.markdownlint-cli2.jsonc`).
2. `scripts/validate_docs.py`: required Prompt 01/01.1 files exist, headings are present, repository structure and workflow are present, no unexpected Android project claim/false APK evidence.
3. The `project-state` job records a visible job summary saying **documentation-only — no APK compilation was attempted** when no Gradle Android project is found.

In auto mode without Android project files, the Android build job is intentionally not scheduled. The workflow's name and job summary make that state clear. This is not an APK build result and must not be used as an APK status badge.

### Android build state (after Stage 02 adds an Android project)

When `settings.gradle(.kts)`, the Gradle wrapper, and an `:app` Android module are present in auto mode, or when an operator explicitly selects `mode=android`, `android-build` runs. It installs JDK 17, reads/pins the Gradle wrapper (9.4.1), provisions Android SDK platform 36 + Build Tools 36.0.0 and pinned NDK/CMake, then runs the actual Gradle checks and `assembleDebug`. It fails on wrapper/build/test/lint errors and uploads the APK **only after** successful assembly.

If `mode=android` is explicitly requested before a valid Android project exists, project detection **fails the job** rather than reporting success or silently skipping setup. `mode=docs` always runs documentation validation only and records that no APK was attempted.

## Workflow inputs and triggers

- Push and pull request: `mode=auto`; docs validation always, APK build iff the project structure exists.
- Manual dispatch: `mode=auto|docs|android` (default auto); `android` means the caller expects a build and therefore absence of Gradle files is an error.
- Do not use an “APK build passed” badge for the whole workflow. If adding badges later, label the docs and actual APK check separately.

## Failure semantics

- Markdown lint / required docs / repo structure failures fail `docs-validation`.
- Gradle project detection failure in explicit `android` mode fails `project-state` and blocks the workflow.
- Real Android build/test/lint failure fails `android-build`; APK upload does not run.
- Missing APK after a successful assemble task fails artifact upload.
- Documentation-only state never reports `assembleDebug` success.

## Current observed run and truthful status

Earlier Prompt 01 run `48459050596` returned success while skipping JDK/Gradle/SDK/APK steps. This was a misleading “successful workflow” for an Android build and is superseded by this two-state design. It was only a workflow no-op check, not an APK compilation. Prompt 01.1 will run docs validation; an Android build remains **not attempted** until Stage 02 introduces the project.

## Sources / rationale

- GitHub Actions job dependencies and conditions are used to separate validation and build states.
- The CI build uses the exact versions in `BUILD_TOOLCHAIN.md`, and the wrapper is the source of truth for Gradle.
- APK artifacts are published using `actions/upload-artifact` only after the real `assembleDebug` task succeeds.
