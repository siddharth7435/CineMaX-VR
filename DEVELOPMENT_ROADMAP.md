# DEVELOPMENT_ROADMAP — The 18 Stages

> Each stage: **Objective · Dependencies · Work breakdown · Deliverables · Acceptance criteria · Tests · Risks · Completion evidence.**
> Prompt 01 = Stage 01. No stage starts until the previous gate passes. "Complete" requires evidence (build log, measurement, or device result), not just documents.

---

## Stage 01 — Infrastructure, Research & Architecture ✅ COMPLETE (Prompt 01)

- **Objective:** Establish repo, Drive, research base, architecture, and this roadmap.
- **Dependencies:** None.
- **Work breakdown:** Repo inspection; Drive creation + verification; resource/network audit; 9-area desk research; architecture + 10 decisions; 15 documents; CI workflow scaffold.
- **Deliverables:** 15 root documents; `.github/workflows/android-build.yml`; Drive `CINEMAX-VR-PROJECT` + 12 subfolders; this roadmap.
- **Acceptance criteria:** All 15 files committed; Drive 12/12 verified; sandbox build impossibility documented with precise blocker; ChatGPT review requested.
- **Tests:** Repo/Drive/audit/network checks (FINAL_RESEARCH_REPORT §5).
- **Risks:** R-01 (sandbox build), R-08 (unvalidated architecture).
- **Completion evidence:** Commit hash + Drive URL in the Prompt 01 completion report. **Gate: user + ChatGPT review before Stage 02.**

## Stage 02 — Project skeleton + CI build

- **Objective:** Compilable Android project that builds an installable debug APK in CI.
- **Dependencies:** Stage 01 gate (review sign-off on TD-01/TD-02).
- **Work breakdown:** Gradle project (Kotlin 2.x, AGP 8.13, compile/target 35, min 26); module skeleton (`:app :ui :media :vr :audio :sensors :common`); Compose theme + placeholder lobby; CI workflow (JDK 17, SDK, `assembleDebug`, APK artifact); `.gitignore`, signing config stub.
- **Deliverables:** Building project; CI green; debug APK artifact.
- **Acceptance criteria:** Clean-checkout CI build succeeds; APK installs and launches to lobby placeholder on API 30+ emulator/device.
- **Tests:** CI build log; install/launch smoke test.
- **Risks:** AGP/Kotlin version friction; Cardboard NDK weight if TD-04 fallback triggers.
- **Completion evidence:** CI run URL + APK artifact link in Drive `08_BUILDS`.

## Stage 03 — Non-VR playback core

- **Objective:** Reliable local-video playback with basic controls (non-VR).
- **Dependencies:** Stage 02.
- **Work breakdown:** `:media` ExoPlayer wrapper; `PlayerSurface` Compose screen; play/pause/seek/volume; lifecycle handling; error states (unsupported codec, missing file).
- **Deliverables:** Playback screen; player session class.
- **Acceptance criteria:** H.264 MP4 plays start-to-finish; seek works; no crash on corrupt/unsupported file (graceful error).
- **Tests:** Manual test matrix (MP4/MKV, short/long, seek, rotate, background/foreground).
- **Risks:** Codec gaps on device (R-03).
- **Completion evidence:** Test matrix results in Drive `07_TESTING`.

## Stage 04 — Movie library (MediaStore)

- **Objective:** Browse locally available movies.
- **Dependencies:** Stage 03.
- **Work breakdown:** MediaStore repository + `ContentObserver`; library grid (thumbnail, name, duration, size); empty/permission-denied states; partial-access handling.
- **Deliverables:** Library screen; repository.
- **Acceptance criteria:** Device videos listed correctly; thumbnails load; permission flow works on API 30 and 33+.
- **Tests:** Library with mixed files; permission grant/deny/partial.
- **Risks:** Scoped-storage edge cases (TD-08).
- **Completion evidence:** Screenshots + test log in Drive `07_TESTING`.

## Stage 05 — VR renderer + stereo + distortion

- **Objective:** Stereo test scene with correct lens distortion at 60 fps.
- **Dependencies:** Stages 02, 04 (viewer profile input).
- **Work breakdown:** GLES 3.x context + stereo viewports; test scene (grid, text, known geometry); Brown-model distortion shader (TD-04); viewer-profile input (QR + manual); frame-time instrumentation.
- **Deliverables:** VR test scene; distortion shader; viewer-profile screen.
- **Acceptance criteria:** Straight lines/right angles through the actual viewer; 60 fps sustained 5 min on target GPU class; frame-time p95 < 16.6 ms.
- **Tests:** Distortion correctness (calibration criterion); perf log.
- **Risks:** R-02 (GPU budget), R-04 (context/distortion).
- **Completion evidence:** Perf log + viewer photo/test note in Drive `07_TESTING`.

## Stage 06 — Video-in-VR (SurfaceTexture pipeline)

- **Objective:** Movie plays on the curved screen in VR with A/V sync.
- **Dependencies:** Stages 03, 05.
- **Work breakdown:** ExoPlayer → `SurfaceTexture` → OES texture → video quad (TD-05); curved-screen geometry; mono + SBS handling; A/V sync measurement.
- **Deliverables:** In-VR playback; sync measurement harness.
- **Acceptance criteria:** Movie plays on curved screen; A/V offset within ±40 ms; 60 fps sustained 10 min.
- **Tests:** Sync test (clap/flash pattern or frame-step comparison); perf log.
- **Risks:** R-05 (threading), R-02.
- **Completion evidence:** Sync measurement + perf log in Drive `07_TESTING`.

## Stage 07 — Head tracking (3DoF)

- **Objective:** Stable, comfortable head look-around.
- **Dependencies:** Stage 05.
- **Work breakdown:** `:sensors` gyro+accel complementary fusion (TD-06); recenter; calibration; latency + drift logging; optional magnetometer toggle.
- **Deliverables:** Head-tracking camera; drift/latency metrics.
- **Acceptance criteria:** 10-min drift < 2° (pitch/roll); motion-to-photon latency logged and < 50 ms target; no jitter at rest.
- **Tests:** Drift test (fixed pose, 10 min); latency measurement; comfort check.
- **Risks:** R-09 (sensor quality on this device).
- **Completion evidence:** Drift/latency logs in Drive `07_TESTING`.

## Stage 08 — Theatre environment (static)

- **Objective:** The one luxurious theatre, static geometry + baked lighting.
- **Dependencies:** Stages 05–07.
- **Work breakdown:** Theatre model (seats, carpet, panels, screen, architecture); baked lighting/AO; LOD + draw-call budget; asset pipeline (Drive `05_GRAPHICS`).
- **Deliverables:** Theatre scene; asset list with budgets.
- **Acceptance criteria:** 60 fps stereo with video playing (Stage 06 scene + theatre); draw calls / triangles within PERFORMANCE_PLAN budget.
- **Tests:** Perf log with full scene; visual review.
- **Risks:** R-02 (budget overrun — degrade per ladder, never touch playback).
- **Completion evidence:** Perf log + screenshots in Drive `07_TESTING` / `05_GRAPHICS`.

## Stage 09 — Lighting, materials & screen glow

- **Objective:** Premium lighting states (dim/bright) + screen glow spill.
- **Dependencies:** Stage 08.
- **Work breakdown:** Material set (velvet, leather, carpet, panels); dynamic screen-glow light; lighting state machine (lobby/bright, playback/dim, interval/medium); shadows/reflections within budget.
- **Deliverables:** Lighting states; material library.
- **Acceptance criteria:** Three lighting states visually distinct; glow spills onto seats/floor; 60 fps maintained.
- **Tests:** Visual review; perf log per state.
- **Risks:** R-02.
- **Completion evidence:** Screenshots per state + perf log.

## Stage 10 — Lobby + seat selection UI

- **Objective:** Full pre-show flow in VR and non-VR.
- **Dependencies:** Stages 04, 08.
- **Work breakdown:** VR lobby; library in VR; seat map (rows, availability, numbers); seat selection state; handoff to aisle walk.
- **Deliverables:** Lobby + seat-selection flow.
- **Acceptance criteria:** Lobby → library → seat map → seat chosen, in both modes, without dead ends.
- **Tests:** Flow walkthrough; edge cases (no videos, all seats taken simulation).
- **Risks:** VR UI legibility (text size, dwell targets).
- **Completion evidence:** Walkthrough notes + screenshots.

## Stage 11 — Aisle walk + seated transition

- **Objective:** Scripted walk down the aisle to the chosen seat.
- **Dependencies:** Stages 07, 08, 10.
- **Work breakdown:** Aisle path + camera animation; seat-approach + sit transition; comfort options (speed, fade, teleport alternative); arrival detection.
- **Deliverables:** Locomotion system; seated view.
- **Acceptance criteria:** Walk reaches the chosen seat; transition is comfortable (no vection sickness reports in test); user can skip/adjust.
- **Tests:** Comfort check; path correctness for edge seats (front/back/aisle).
- **Risks:** Motion sickness (R-10).
- **Completion evidence:** Comfort test notes in Drive `07_TESTING`.

## Stage 12 — Spatial audio (HRTF, reversible)

- **Objective:** Premium spatial headphone audio without fabricating channels.
- **Dependencies:** Stages 03, 06 (A/V clock).
- **Work breakdown:** Oboe thread + mixer (TD-07); step 1 processor-chain panning; step 2 convolution HRTF; bypass toggle; ambience layer; sync verification.
- **Deliverables:** Spatializer; ambience mixer; bypass control.
- **Acceptance criteria:** Bypass A/B transparent; stereo source stays stereo; A/V sync held; screen-anchored dialogue verified subjectively.
- **Tests:** Bypass test; sync test; subjective HRTF evaluation (multiple listeners/headphones).
- **Risks:** R-06 (DSP effort), R-11 (headphone variance).
- **Completion evidence:** Test notes + sync log in Drive `07_TESTING` / `06_AUDIO`.

## Stage 13 — Playback controls + interval

- **Objective:** Floating controls + interval experience.
- **Dependencies:** Stages 06, 10, 12.
- **Work breakdown:** Gaze/head/touch controls (TD-10); pause → lighting restore + interval interface; resume → dim; chapter/skip; volume/brightness.
- **Deliverables:** Controls; interval screen.
- **Acceptance criteria:** All controls operable by gaze and touch; pause/interval/resume lighting transitions correct.
- **Tests:** Control operability matrix; lighting-state verification.
- **Risks:** Gaze fatigue (TD-10).
- **Completion evidence:** Test matrix in Drive `07_TESTING`.

## Stage 14 — Non-VR cinema mode parity

- **Objective:** Non-VR mode matches VR features minus stereo/tracking.
- **Dependencies:** Stages 03, 04, 10, 13.
- **Work breakdown:** Non-VR theatre view (single eye, no distortion); library/seat/controls parity; settings shared.
- **Deliverables:** Non-VR cinema mode.
- **Acceptance criteria:** Every VR feature except stereo/distortion/tracking works in non-VR.
- **Tests:** Parity checklist.
- **Risks:** Low.
- **Completion evidence:** Parity checklist in Drive `07_TESTING`.

## Stage 15 — Performance + thermal tuning

- **Objective:** Sustained 60 fps + thermal stability over a full film.
- **Dependencies:** Stages 08–14.
- **Work breakdown:** Profile frame times; exercise degradation ladder (PERFORMANCE_PLAN §6); thermal test (30+ min); battery measurement; quality-tier settings.
- **Deliverables:** Tuning report; quality tiers.
- **Acceptance criteria:** 60 fps sustained 30 min (or documented tier fallback); no thermal throttle crash; battery within budget.
- **Tests:** 30-min soak; thermal log; battery log.
- **Risks:** R-02, R-12 (thermal).
- **Completion evidence:** Soak/thermal/battery logs in Drive `07_TESTING`.

## Stage 16 — Device validation (Redmi Note 10)

- **Objective:** Full validation on the physical target device.
- **Dependencies:** Stages 02–15; physical device + viewer + test videos.
- **Work breakdown:** DEVICE_PROFILE §7 checklist (codecs, sensors, display, audio, thermal); full TEST_STRATEGY device matrix; bug fixes.
- **Deliverables:** Device validation report.
- **Acceptance criteria:** All TEST_STRATEGY pass criteria met on the device (or failures logged with severity + fix plan).
- **Tests:** Entire test strategy on device.
- **Risks:** Device-specific surprises (R-03, R-09).
- **Completion evidence:** Signed validation report in Drive `07_TESTING`.

## Stage 17 — Release hardening + packaging

- **Objective:** Signed, versioned release APK.
- **Dependencies:** Stage 16.
- **Work breakdown:** Release signing (key in Drive `10_BACKUPS`); versioning; ProGuard/R8; release notes; APK in Drive `09_RELEASES`; GitHub Release.
- **Deliverables:** Release APK; release notes.
- **Acceptance criteria:** Release APK installs cleanly; versionCode/Name correct; notes published.
- **Tests:** Clean-install test; upgrade test.
- **Risks:** Signing-key loss (mitigated by backup).
- **Completion evidence:** Release URL + APK hash.

## Stage 18 — Final review + handover

- **Objective:** Independent review closed; project handed over clean.
- **Dependencies:** Stage 17; ChatGPT review.
- **Work breakdown:** ChatGPT full-repo review; corrections implemented; docs synchronized (GitHub ↔ Drive); final TASK_STATUS/KNOWN_ISSUES update.
- **Deliverables:** Review closure note; synchronized docs.
- **Acceptance criteria:** All review findings addressed or explicitly deferred with reasons; Drive mirrors GitHub.
- **Tests:** N/A (process gate).
- **Risks:** Low.
- **Completion evidence:** Review thread + final commit hash.

---

*Prompt 01 covers Stage 01 only. Stages 02–18 are planned, not started.*
