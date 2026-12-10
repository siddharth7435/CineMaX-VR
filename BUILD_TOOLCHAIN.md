# BUILD_TOOLCHAIN — Pinned Android Toolchain Proposal

> **Status:** researched and version-pinned for the next implementation stage; not yet compiled in this repository. Compatibility is based on official AGP, Media3, Compose and Cardboard release documentation. The actual project build in Stage 02 is the first end-to-end compatibility check.

## Chosen pins (Prompt 01.1)

| Component | Pin | Reason / compatibility evidence |
|---|---:|---|
| Android Gradle Plugin | **9.2.0** | Current stable release notes report Gradle 9.4.1, JDK 17, Build Tools 36.0.0, max supported compile API 37.0, and KGP runtime 2.2.10. Cardboard v1.35.0 release notes specifically upgraded its Android sample from AGP 8.13.1 to 9.2.0. |
| Gradle wrapper | **9.4.1** | AGP 9.2.0 minimum/default in its official compatibility table. Wrapper distribution URL pinned to `https://services.gradle.org/distributions/gradle-9.4.1-bin.zip`. |
| JDK | **17** (Temurin in CI; Android Studio bundled JBR 17 locally) | AGP 9.2.0 minimum/default JDK 17. Use the same JDK for Studio and command-line builds. |
| Android SDK platform / `compileSdk` | **API 36** | Supported by AGP 9.2.0 (which supports through API 37); API 36 is the stable platform chosen for the first build. |
| Build Tools | **36.0.0** | AGP 9.2.0 default. |
| `targetSdk` | **35** (initial pin) | Matches Cardboard v1.36.0 Android sample. App is sideload-focused; API 36 target behavior changes are separately tested before raising this pin. This is a deliberate behavior baseline, not a claim of Play policy compliance. |
| `minSdk` | **26** | Cardboard Android NDK quickstart device floor (Android 8.0); target Redmi Note 10 is Android 11/12. |
| Kotlin | **2.2.10** | AGP 9.2.0 compatibility table lists KGP 2.2.10. Use AGP built-in Kotlin integration; do **not** also apply `org.jetbrains.kotlin.android` (avoids dual Kotlin plugin ownership). |
| Compose compiler plugin | **2.2.10** (`org.jetbrains.kotlin.plugin.compose`) | Compose compiler plugin version follows Kotlin compiler version for Kotlin 2.0+. Enable `buildFeatures.compose`. |
| Compose libraries | **Compose BOM 2026.12.00** | Official BOM mapping lists stable Compose UI/Foundation 1.13.1 and Material 3 1.5.0 in this BOM (as of 2026-12-10). Use BOM rather than individual Compose pins. |
| Media3 | **1.11.1** | Official Media3 release page lists 1.11.1 as stable on 2026-11-25. All Media3 artifacts use one version. |
| Cardboard SDK | **v1.36.0** | Current tagged SDK release (2026-10-14); Cardboard v1.35 Android sample uses AGP 9.2.0. Pin source/submodule to the tag, not a floating branch. |
| NDK | **28.2.13676358** | AGP 9.2.0 default NDK; Cardboard Android SDK is native C++ and therefore requires NDK/CMake in this integration. Pin `ndkVersion`. |
| CMake | **3.22.1** | Pin the Android external-native-build CMake version; verify Cardboard v1.36 CMake files accept it in Stage 02. |
| Native rendering API | **OpenGL ES 3.0 minimum** | Cardboard quickstart documents GLES 3.0 support at API 18+; CINEMAX renderer requires GLES 3.x. Target device is desk-researched as GLES 3.2-capable but not physically queried. Request/validate GLES 3.0; fallback to non-VR if unavailable. |
| Android Studio | **Panda (2025.3.x) or later** | Cardboard v1.35.0 release note says AGP 9.2.0 may require Android Studio Panda. The Cardboard generic quickstart's older Studio minimum is not sufficient evidence for this AGP release. |

## Why not retain AGP 8.13?

AGP 8.13.1 is a coherent alternative with Gradle 8.13/JDK 17 and could be built with an older toolchain, but it does **not** match Cardboard v1.35's explicitly updated Android sample. AGP 9.2.0 release notes give the exact Gradle 9.4.1/JDK 17 combination; therefore we select that line and update the wrapper accordingly, rather than mixing AGP 9.2 with Gradle 8.13. The upgrade is not accepted merely because a release note mentions it: Stage 02 must compile the project plus pinned Cardboard SDK in CI.

## Gradle configuration conventions

- Declare plugin versions in `settings.gradle.kts` / root plugin catalog and dependency versions in a version catalog; no dynamic `+` versions.
- Set `android { compileSdk = 36; defaultConfig { minSdk = 26; targetSdk = 35 } }`.
- Set `android { ndkVersion = "28.2.13676358"; externalNativeBuild.cmake.version = "3.22.1" }` only on the Cardboard-native module/application that uses CMake.
- Use `JavaVersion.VERSION_17` for source/target compatibility; set Kotlin/JVM target 17 where required. The JDK running Gradle remains JDK 17.
- Use Compose BOM `2026.12.00` and Media3 `1.11.1` from `google()` Maven. Pin Cardboard source to tag `v1.36.0`.
- Avoid OpenAL and Oboe dependencies in v1 audio until the chosen Media3 custom PCM-processor path has been prototyped; no unnecessary native library is pulled into the APK.
- OpenGL ES renderer requests GLES 3.0; use Cardboard viewer lens/projection APIs and one documented view transform. No GLES 2-only scene fallback is promised.

## Compatibility decision record

- **Decision:** AGP 9.2.0 + Gradle 9.4.1 + JDK 17, SDK platform 36/Build Tools 36.0.0, min 26/target 35, Kotlin 2.2.10 (AGP built-in Kotlin), Compose BOM 2026.12.00, Media3 1.11.1, Cardboard v1.36.0, NDK 28.2.13676358 + CMake 3.22.1, GLES 3.0 minimum.
- **Alternatives:** AGP 8.13.1/Gradle 8.13; AGP 9.2.0 with plugin-based Kotlin; API 37 compile/target; no Cardboard NDK + custom tracking/distortion.
- **Evidence:** official AGP 9.2 compatibility page; Cardboard v1.35/v1.36 release notes and sample; Compose BOM map; Media3 release page; Cardboard quickstart.
- **Limitations:** Cardboard sample is Groovy and may need migration to Kotlin DSL / AGP built-in Kotlin. AGP 9.2 compatibility does not guarantee the Cardboard source module builds with these exact CMake settings. `targetSdk 35` is a conservative first behavior pin and requires later API 36 behavior review.
- **Validation:** clean CI build of app + Cardboard SDK with exact pins; unit/lint tests; compare local Android Studio build; record Gradle dependency lock and CI log. If a compatibility failure occurs, change one pin at a time and record the evidence in a follow-up decision entry.

## Official sources

- AGP 9.2.0 compatibility: https://developer.android.com/build/releases/agp-9-2-0-release-notes
- AGP 8.13 comparison / past releases: https://developer.android.com/build/releases/past-releases
- JDK selection: https://developer.android.com/build/jdks
- Cardboard release notes: https://github.com/googlevr/cardboard/releases
- Cardboard v1.36.0 Android sample build file: https://github.com/googlevr/cardboard/blob/v1.36.0/hellocardboard-android/build.gradle
- Compose version/BOM mapping: https://developer.android.com/jetpack/compose/bom/bom-mapping
- Kotlin/Compose compiler plugin: https://developer.android.com/jetpack/androidx/releases/compose
- Media3 releases: https://developer.android.com/jetpack/androidx/releases/media3
- Cardboard Android NDK quickstart: https://developers.google.com/cardboard/develop/c/quickstart

**Evidence grade:** release compatibility and pins are officially documented; actual all-module compatibility is not experimentally verified yet.
