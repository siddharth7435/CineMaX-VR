# HEAD_TRACKING_DESIGN — CINEMAX VR

> **Decision status:** Cardboard SDK `CardboardHeadTracker` is the single primary orientation source. This is based on current SDK/API documentation and is not yet run on the target phone. No sensor latency, drift or comfort test has been performed.

## Selected design

Use **Cardboard-managed tracking only** in VR mode: Cardboard `CardboardHeadTracker` receives device gyroscope and accelerometer events internally, runs its documented Kalman-based fusion and pose prediction, supports pause/resume/recenter, and returns a predicted pose for the requested display timestamp. CINEMAX VR does not run a second `SensorManager` fusion filter and does not combine the Cardboard quaternion with `TYPE_ROTATION_VECTOR`. Doing either would risk double rotation, inconsistent axes and duplicated drift correction.

`SensorManager` may be queried only at startup for diagnostic presence of `TYPE_GYROSCOPE` and `TYPE_ACCELEROMETER`; it is not registered as a second live pose feed. If required sensors/pose are unavailable, disable head-tracked VR and offer ordinary non-VR playback or a clearly labeled fixed-pose diagnostic mode. Do not silently switch to an unvalidated second tracker.

## Cardboard vs. Android options

| Option | Documented behavior | Advantages | Limitations / risk | Decision |
|---|---|---|---|---|
| Cardboard-managed `CardboardHeadTracker` | SDK consumes gyro + accelerometer, uses a Kalman filter, returns predicted pose for a supplied timestamp; pause/resume/recenter APIs | Designed for Cardboard viewer timing/orientation, integrates with the same SDK used for eye projection/viewer profile, explicit timestamp prediction and lifecycle controls | Requires native Cardboard SDK integration and NDK; device-specific sensor rate, drift, orientation mapping and prediction still need tests. API's neck-model position is synthetic, not positional tracking | **Primary** |
| Android `TYPE_ROTATION_VECTOR` | Fused orientation sensor; may be hardware/software and can include magnetometer reference | Simple Android API and platform fusion; implementation easier | Yaw/magnetic behavior varies by sensor vendor; output timing/prediction must be built for VR; cannot combine with Cardboard head tracker | Not primary; possible future alternative after measured Cardboard defect |
| App-owned gyro + accel fusion | App integrates gyroscope with gravity correction/complementary or Kalman filter | Full control and tuning | Must implement sensor clock, coordinate remap, filtering, bias/drift handling, prediction and lifecycle; duplicates Cardboard responsibility | Rejected while Cardboard tracker is selected |
| Optional magnetometer correction | `TYPE_MAGNETIC_FIELD` can provide heading correction | Could stabilize absolute yaw in a clean magnetic environment | Headset/room metal and device-specific calibration cause heading jumps; Cardboard primary uses gyro+accelerometer per its docs | Not used in primary path; no magnetometer fusion |

## Coordinate system and pose contract

- **World frame:** right-handed OpenGL convention documented by Cardboard: +X right, +Y up, +Z backwards; the nominal forward view is along **−Z**.
- **Orientation representation:** Cardboard returns a four-float quaternion for the head pose. Treat it as the Cardboard SDK's quaternion convention at the JNI boundary; convert once to the renderer's documented quaternion/matrix convention and test a known-axis rotation before using it. The C API documents “4 floats for quaternion” but does not state component order in that parameter comment; confirm exact order from the pinned v1.36.0 source/sample before coding (not guessed here).
- **Per-eye view:** use the same Cardboard head orientation for both eyes. Apply Cardboard `eye_from_head` / projection matrices (or equivalent SDK matrices) exactly once; do not add a second Android sensor rotation. Eye separation is projection/viewer geometry, not positional tracking.
- **Position:** Cardboard's head pose can include a neck-model position derived from orientation. CINEMAX v1 consumes **orientation only** for the tracking camera and ignores returned position. Scripted aisle locomotion changes the virtual scene/camera path as an app interaction, not a measured physical translation.
- **Degrees of freedom:** phone IMUs measure orientation only: **3DoF rotational tracking** (yaw, pitch, roll). There is no camera, external tracker, or true translation tracking. Neck-model offset and scripted locomotion do not make it 6DoF.

## Update strategy and prediction

1. Create/initialize Cardboard once with the Android VM/context as required by the NDK quickstart; create one head tracker for the active VR session.
2. Render from the GL loop synchronized to display frame callbacks. Each frame, request pose at the anticipated presentation time, not at an arbitrary worker-thread timestamp.
3. On Android, Cardboard requires its `timestamp_ns` in system boot-time (`CLOCK_BOOTTIME`) domain. Use `SystemClock.elapsedRealtimeNanos()`-compatible timestamps and verify any chosen frame-callback timestamp uses the same domain; never pass a wall-clock timestamp.
4. Read one returned pose snapshot and use it for both eye passes. Log requested target time, render start/end, frame presentation/missed-vsync data, and pose age where the API/trace exposes it.
5. Respect viewport-orientation enum (normally landscape or reverse-landscape) and re-evaluate it after display configuration changes. CINEMAX VR should lock the VR renderer to the chosen landscape orientation unless the viewer flow explicitly handles another orientation.

## Re-centering, drift, calibration

- Provide a visible/actionable **Re-center view** control (gaze/touch/button). Call `CardboardHeadTracker_recenter`; documented behavior aligns tracker orientation to zero yaw. Do not call recenter every frame or silently modify raw pose.
- On initial headset insertion, ask the user to hold the phone/headset in a comfortable forward viewing pose, then recenter. Provide repeated recenter access for long films.
- Cardboard fuses gyro and accelerometer; it does not require app calibration of raw sensor biases. If the user reports tilted horizon or drift, recenter first and log the condition. Do not apply an undocumented second gravity correction.
- Magnetometer correction is not part of the selected path. There is no promised absolute-north yaw or 6DoF position.
- Validation gate: stationary 10-minute horizon/yaw drift and controlled yaw/pitch/roll arcs; proposed acceptance is pitch/roll drift ≤2° over 10 minutes and no large orientation discontinuity during ordinary head motion. These are design targets pending measurements, not current results.

## Sensor availability and fallback

- Before entering VR, inspect for accelerometer + gyroscope presence; Cardboard remains the only pose provider.
- If either is missing, tracker creation/pose is invalid, or pose remains identity/stale through a controlled motion check, show a clear unavailable message and offer non-VR mode. Fixed orientation may exist only as an explicitly labeled developer/test option.
- No fallback to Android rotation vector is automatic. A future switch would be an explicit architecture change requiring its own axis, timing, drift and comfort validation.
- Do not request camera permission or implement camera hand tracking. Hand detection remains deferred; gaze/head/touch fallback remains in scope.

## Lifecycle

| Lifecycle / event | Required behavior |
|---|---|
| VR session starts / Activity resumes | Create tracker if absent; call `CardboardHeadTracker_resume`; reset frame timing and discard stale predicted samples |
| Activity pauses, screen off, headset removed, VR exits | Stop rendering and call `CardboardHeadTracker_pause` to stop underlying sensor polling |
| Activity destroyed / native renderer released | Call `CardboardHeadTracker_destroy` exactly once; release Cardboard JNI/native state on owning thread |
| Viewer QR/profile changes | Pause tracker/rendering; reload Cardboard viewer parameters and lens geometry; resume; no change to tracking source |
| Display rotation/viewport changes | Update viewport orientation and projection; maintain a single pose source |
| Non-VR mode | Pause Cardboard tracking; do not poll sensors unnecessarily |

## Motion-to-photon validation plan

**Target:** report motion-to-photon latency with p50/p95 and test setup; initial gate p95 <50 ms for wired/phone display if objectively measurable. This is a target only, not a fact about the Redmi Note 10.

1. Add Perfetto/trace markers for frame callback, `getPose` call/return, GL begin/end, swap/present, and FrameTimeline missed-vsync events. Keep all clocks in the monotonic/boot-time domain.
2. Use a controlled angular motion rig with a visible external reference (or high-speed camera) and a screen marker whose position follows the head pose. Capture physical motion and display response with a high-frame-rate camera; estimate latency from motion-to-image onset across repeated trials.
3. Separately measure static drift (10 minutes), step response/overshoot, jitter at rest, display-orientation remapping and recenter repeatability.
4. Run on the physical Redmi Note 10 in the actual Cardboard viewer. Emulator results are not accepted as phone-sensor or optical latency results.
5. Record Android build, app commit, viewport, viewer QR/profile, camera frame rate, method uncertainty, battery/thermal state, and all raw logs. If optical measurement cannot be done, mark latency unverified.

## Evidence and sources

- Cardboard v1.36.0 release/tag and Android quickstart: https://github.com/googlevr/cardboard/releases/tag/v1.36.0 ; https://developers.google.com/cardboard/develop/c/quickstart
- Cardboard C API head tracker: https://developers.google.com/cardboard/reference/c/group/head-tracker
- Cardboard v1.36.0 public header: https://github.com/googlevr/cardboard/blob/v1.36.0/sdk/include/cardboard.h
- Android motion sensor coordinate/type documentation (for diagnostic/fallback research only): https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion

**Evidence grading:** API/coordinate/lifecycle details above are officially documented for Cardboard; selecting Cardboard as primary is a desk-researched design decision; no pose, drift, axis, latency or comfort behavior is experimentally verified on the target device.
