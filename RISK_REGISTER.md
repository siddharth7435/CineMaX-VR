# RISK_REGISTER — CINEMAX VR (Prompt 01.1 update)

> Likelihood/Impact: **H** high · **M** medium · **L** low. Every architecture item remains unvalidated until the listed experiment completes.

| ID | Risk | L | I | Mitigation / evidence gate | Stage / Owner |
|---|---|---|---|---|---|
| R-01 | Sandbox cannot provision Android SDK/Gradle/Maven | H | M | CI is build path; workflow states docs-only vs APK explicitly; actual build begins Stage02 | 02 / Build |
| R-02 | Adreno 612 cannot sustain stereo scene + video | M | H | Measured budgets; reduce environment detail/shadows/reflections/postprocessing first, preserve playback/stereo/tracking/sync | 05–09,15 / Graphics |
| R-03 | Target phone lacks required codec/profile | M | M | Query MediaCodecList; H.264 baseline; graceful unsupported-media error | 03,16 / Media |
| R-04 | Cardboard ES2 distortion interop with GLES3 context fails | M | H | Stage05 spike; try SDK renderer in single context, fallback to Cardboard mesh+GLES3 distortion only after optical comparison | 05 / VR |
| R-05 | SurfaceTexture threading/frame freshness or eye mapping bug | M | H | GL-thread-only update, one decoder/frame ID in both eye passes, instrument timestamps | 06 / VR |
| R-06 | PCM processor CPU cost/group delay causes underrun or AV error | M | H | Media3 remains master; identity bypass, bounded processor; disable processing if budget/sync gate fails | 03,12 / Audio |
| R-07 | Protected content in custom GL path unavailable | L | M | v1 local unprotected files only; DRM explicitly out of scope | — / Media |
| R-08 | Proposed toolchain / Cardboard module does not clean-build as pinned | M | H | Actual CI assemble with pinned wrapper/JDK/SDK/NDK; change one pin at a time with source/evidence record | 02 / Build |
| R-09 | Cardboard sensor drift, jitter, axis or latency unacceptable | M | H | One tracker only; timestamp/frame traces, recenter, optical measurement; non-VR fallback | 05,07,16 / VR |
| R-10 | Scripted aisle motion causes discomfort | M | M | Skip/fade/slow/teleport alternatives; comfort feedback; no forced motion | 11 / UX |
| R-11 | HRTF/virtualization unsuitable for headphones or mixed content | M | M | Optional/off by default; stereo-bus processing only; no dialogue extraction; bypass guaranteed | 12 / Audio |
| R-12 | Thermal throttling or battery drain during long playback | M | M | 30/60-min soak, fixed conditions, log thermal status; degrade visual extras first | 15,16 / Perf |
| R-13 | MediaStore permission/partial access varies by Android version | M | M | API30/33/34+ permission matrix and explicit empty/partial UX | 04 / Media |
| R-14 | Bluetooth output latency/routing breaks AV sync | H | M | Wired preferred; route-specific measurement; no guessed delay; allow bypass ambience/DSP | 03,06,12,16 / Audio |
| R-15 | Prompt 01 docs contain stale or conflicting architecture claims | M | M | Prompt 01.1 consistency audit, report and docs validation; Drive mirror verified | 01.1 / Review |
| R-16 | Signing key loss or exposure | L | H | Offline backup; do not commit key or disclose secret; release workflow uses managed secrets | 17 / Release |

## Priority risks

1. **R-08/R-04:** exact Gradle + native Cardboard + GLES context integration is not compiled.
2. **R-02/R-05:** one-decode/two-eye renderer and actual target GPU performance are not measured.
3. **R-06/R-14:** PCM processing and route-specific audio sync are untested, especially Bluetooth.
4. **R-09:** head tracking has no physical-device axis/drift/latency evidence.

## Residual risk policy

“Documented” means an API or release note describes a capability; it does not prove this app. Desk research cannot close a test risk. If an acceptance target is not met, mark it failed or revised with new evidence; do not silently weaken a requirement or claim success.
