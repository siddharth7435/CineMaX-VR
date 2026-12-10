# RISK_REGISTER — CINEMAX VR

> Likelihood/Impact: **H** high · **M** medium · **L** low. Status updated per stage.

| ID | Risk | L | I | Mitigation | Stage / Owner |
|---|---|---|---|---|---|
| R-01 | Sandbox cannot build Android (egress blocks SDK/Maven/Gradle) — no local compilation | H | M | GitHub Actions CI is the build path (TD-09); sandbox for docs/code only | 02 / Eng |
| R-02 | Adreno 612 cannot sustain 60 fps stereo theatre + video | M | H | Strict budgets (PERFORMANCE_PLAN); baked lighting; degradation ladder; measure from Stage 05 | 05–08, 15 / Graphics |
| R-03 | Device codec gaps (HEVC/high-bitrate MKV unsupported) | M | M | Runtime `MediaCodecList` query; graceful error; test matrix incl. HEVC/MKV | 03, 16 / Media |
| R-04 | Cardboard GLES 2.0 distortion vs. GLES 3.x theatre context conflict | M | M | TD-04: custom GLES 3.x distortion shader, Cardboard for params+tracker only; fallback full NDK | 05 / Graphics |
| R-05 | `SurfaceTexture.updateTexImage()` threading / OES shader issues | M | M | GL-thread-only updates; Stage 06 spike before theatre work | 06 / Graphics |
| R-06 | HRTF convolution DSP effort + CPU cost | M | H | Staged (panning → convolution); bypass guarantees fallback; measure in Stage 12 | 12 / Audio |
| R-07 | Protected content (Widevine) in GL needs OEM extensions — v1 scope risk | L | M | v1 is local unprotected files only; DRM explicitly out of scope | — / Architect |
| R-08 | Architecture unvalidated (all [DESK] until Stages 02–07) | H | M | Stage gates require measurements; no claims upgraded without evidence | 02–07 / All |
| R-09 | Redmi Note 10 sensor quality (noise/drift/rates) unknown | M | M | Stage 07 measurement; recenter + optional magnetometer; Kalman upgrade path | 07, 16 / Sensors |
| R-10 | Motion sickness from aisle walk (vection) | M | M | Comfort options (speed, fade, teleport); skip; comfort testing | 11 / UX |
| R-11 | HRTF sounds wrong on user's headphones / headphone variance | M | L | Multiple HRTF profiles; bypass; subjective testing | 12 / Audio |
| R-12 | Thermal throttling during long films | M | M | Stage 15 soak; render-scale tiers; battery guidance | 15 / Perf |
| R-13 | Scoped-storage / partial-access permission edge cases | L | M | TD-08 design; permission matrix tests | 04 / Media |
| R-14 | Signing-key loss (release APK) | L | H | Key backup in Drive `10_BACKUPS` + offline copy; documented in Stage 17 | 17 / Release |
| R-15 | ChatGPT review finds architectural flaws | M | M | Open-issues policy (KNOWN_ISSUES); corrections loop per stage | All / Review |

## Top 3 risks (Prompt 01 view)

1. **R-08 — unvalidated architecture.** Everything is desk research. The stage gates exist precisely to convert [DESK] → [VERIFIED] with measurements.
2. **R-02 — GPU budget.** The Adreno 612 is the binding constraint; the degradation ladder protects playback/tracking at the cost of environment effects.
3. **R-06 — HRTF DSP.** Largest single engineering effort; staged approach + bypass caps the downside.
