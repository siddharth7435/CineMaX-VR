# RISK_REGISTER — CINEMAX VR (Prompt 01.1 update)

> Likelihood/Impact: **H** high · **M** medium · **L** low. No implementation risk is “resolved” until evidence exists.

| ID | Risk | L | I | Mitigation | Stage / Owner |
|---|---|---:|---:|---|---|
| R-01 | Sandbox cannot download Android SDK/Maven/Gradle; no local Android build | H | M | Explicit docs-vs-build CI workflow; Stage02 real hosted build; no docs-only run called APK success | 02 / Eng |
| R-02 | Adreno 612 may not sustain 60 Hz stereo theatre + video | M | H | Profile first; baked lighting; reduce theatre detail/shadows/reflections/postprocess first; preserve playback/stereo/tracking/sync | 05–08,15 / Graphics |
| R-03 | Target codecs/bitrates may not be supported by device decoder | M | M | Query MediaCodecList and test baseline H.264; graceful unsupported format error | 03,16 / Media |
| R-04 | Cardboard ES2 distortion renderer may not interoperate in GLES3 context | M | M | Stage05 single-context spike; fallback Cardboard mesh + validated GLES3 distortion; retain Cardboard tracking/profile | 05 / Graphics |
| R-05 | SurfaceTexture/Media3 GL thread ownership and frame freshness errors | M | H | One decoder, update on owning GL thread, trace timestamps; spike before theatre assets | 06 / Graphics |
| R-06 | HRTF processor CPU/group delay may break playback or AV sync | M | H | Media3 PCM processor only, off by default, bypass, no allocation/blocking; benchmark p99/underruns and AV offset before enable | 12 / Audio |
| R-07 | Widevine/protected media cannot be sampled by ordinary GL path | L | M | v1 local unprotected files; DRM explicitly out of scope | — / Architect |
| R-08 | Architecture remains desk-researched until build/device validation | H | H | Stage gates require actual CI/device traces; no status promotion absent evidence | 02–16 / All |
| R-09 | Target sensors may have drift, noise, or low rates | M | M | Cardboard sole tracker; recenter; measure drift and optical latency; fallback non-VR, no double fusion | 05–07,16 / VR |
| R-10 | Scripted aisle motion can cause discomfort | M | M | Fade/skip/teleport, adjustable speed; comfort review; clarify it is not physical tracking | 11 / UX |
| R-11 | HRTF quality/headphone fit varies | M | M | Optional/reversible, bypass, controlled listening across headphones; no guaranteed dialogue separation | 12 / Audio |
| R-12 | Thermal throttling or battery drain during long playback | M | H | 30/60-minute soak, status/battery logs, graphics-first degradation; no two-hour claim absent run | 15–16 / Perf |
| R-13 | MediaStore partial-access/permission differences across Android versions | L | M | API30/33/34/36 permission matrix and graceful empty/partial states | 04 / Media |
| R-14 | Release signing key loss | L | H | Secure encrypted/offline backup and access documentation; never commit key | 17 / Release |
| R-15 | Review finds architecture/API mismatch | M | M | Correct docs now, retain limitations, stage spike; issues track and review loop | All / Review |
| R-16 | Separate ambience AudioTrack timing differs from movie | M | M | Low-level optional layer, fade/disable on sync issues; explicit shared sink only if measured need | 03,12 / Audio |
| R-17 | Pinned AGP/Cardboard/NDK dependency set fails to build together | M | H | Exact clean CI build in Stage02; isolate failures; change one pin with decision evidence | 02 / Build |

## Highest current risks

1. **R-08 / R-17:** no actual app build or integration exists; AGP/Cardboard compatibility remains an untested exact-stack claim.
2. **R-02:** stereo GPU budget unknown; reduce environment complexity before harming the core cinema experience.
3. **R-06 / R-16:** custom audio DSP and independent ambience timing may add latency; keep both optional and bypassable.
