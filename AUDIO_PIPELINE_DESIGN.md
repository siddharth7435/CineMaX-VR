# AUDIO_PIPELINE_DESIGN — CINEMAX VR

> **Decision status:** selected architecture is desk-researched against Media3/Android APIs, not yet compiled or measured. No Redmi Note 10 audio tests have been performed. The exact `DefaultRenderersFactory`/`DefaultAudioSink` hook and a reversible processor are implementation spikes for Prompt 02/Stage 03 and Stage 12.

## Decision in brief

Use **Media3-managed decoding, buffering, clocking, and output**, with a custom PCM `AudioProcessor` chain inserted into Media3's `DefaultAudioSink`. The sink writes to Android's `AudioTrack`, which routes through AudioFlinger/Audio HAL to the currently selected wired, Bluetooth, USB, or built-in output. Do **not** send the movie soundtrack to Oboe in v1. Oboe is an output-stream API; it does not decode media and does not provide a supported tap into ExoPlayer's decoded PCM. Bridging ExoPlayer PCM to a separate Oboe stream would require a custom hand-off ring buffer and replacing Media3's audio sink/clock integration, with significant sync and routing risk.

Movie soundtrack processing is **off by default**, reversible at runtime, format-aware, and limited to transformations that preserve the available source channels. No dialogue extraction, fabricated channels, or multichannel upmix is planned. A stereo mix remains a stereo mix; any optional headphone virtualization treats its left/right channels as a stereo presentation, not as separately addressable dialogue and effects.

## End-to-end movie-audio path (selected)

```text
local content:// URI
   │
   ▼
Media3 MediaSource / extractor ── parses container and timestamps
   │ compressed audio access units
   ▼
MediaCodec audio decoder (platform decoder where supported)
   │ decoded PCM buffers + presentation timestamps
   ▼
Media3 MediaCodecAudioRenderer
   │ AudioProcessor chain (PCM only; app-owned, reversible)
   │  1) optional format/channel normalization (no implicit upmix)
   │  2) optional low-cost stereo-bus HRTF/virtual-speaker processor
   │     with immutable pose/config snapshots; bypass is bit-transparent
   ▼
DefaultAudioSink ── PCM mode, audio offload/passthrough/tunneling disabled
   │
   ▼
Android AudioTrack ── audio session + AudioAttributes(USAGE_MEDIA, CONTENT_TYPE_MOVIE)
   │
   ▼
AudioFlinger / AudioPolicy / vendor Audio HAL / selected output route
   │
   ├── wired 3.5 mm headphones (preferred for VR)
   ├── USB-C audio DAC/headphones
   └── Bluetooth A2DP headset (higher and variable latency; not preferred)
```

**Integration point:** Media3 documents custom `AudioProcessor`s in `DefaultAudioSink.Builder.setAudioProcessors(...)`, with the sink supplied by overriding `DefaultRenderersFactory.buildAudioSink(...)`. Processing is only supported for PCM playback; encoded passthrough and offload bypass the app processor chain. Therefore CINEMAX VR must explicitly disable audio offload and tunneled playback for the movie player whenever spatial processing is enabled (and use PCM mode for the processor path). Even in bypass mode, use the same decode/PCM route to avoid switching pipeline modes while playing. The official Media3 API and sample validate that this is a supported extension point; they do not validate our HRTF algorithm or timing on the target phone.

### Processing contract

- Processor input format can change between tracks (sample rate, channel count, PCM encoding). `configure`/flush must reset state; unsupported layouts are passed through/bypassed, not guessed.
- The callback/processing path must be bounded, allocation-free after configure, and free of blocking locks/I/O. Mutable head pose is published as a small immutable snapshot; audio processing never waits for the render thread.
- The processor is an insert in the movie track. Keep a direct identity/bypass mode and an immediate bypass control; do not overwrite source files.
- Stage 1: no processing plus gain/mute controls. Stage 2: optional stable low-cost stereo spatial filter only after measured A/V synchronization and CPU headroom. Full partitioned-convolution HRTF is a later experiment, not a Prompt 01 guarantee.
- Any known processor group delay is measured and recorded. Choose zero/low-latency filters where possible; if residual A/V error exceeds the gate, bypass or compensate only with measured, bounded video/audio timing changes.

## Ambience and the single-mix decision

Theatre ambience is a distinct, low-level, app-authored asset and control. The initial implementation may use a second Media3 audio-only player with its own volume/mute and media session, allowing the ambience to be faded independently while Android mixes its `AudioTrack` with the movie player's track. This gives a separate layer, but **not** a shared sample-accurate application mixer: the two tracks can have independent buffering, route, and latency. Keep ambience simple, start/stop/fade on player state transitions, and disable it on any underrun or sync issue.

If later testing demonstrates unacceptable timing or routing between players, replace the ambience path with a purpose-built shared mixer and custom sink *inside the Media3 audio-rendering path* (one output `AudioTrack`, movie PCM + ambience PCM mixed before output). That is a scoped engineering change; do not assume a second Oboe stream is synchronized with Media3. The ambience is never mixed into the movie source file.

## Alternatives evaluated

| Option | Technical shape | Feasibility / latency | Sync and compatibility | Complexity / resources | Decision |
|---|---|---|---|---|---|
| **A1: Media3 + Android `AudioEffect`** | Media3 decodes and writes to `AudioTrack`; attach supported Android `AudioEffect` implementations to the audio session | Feasible for vendor/system EQ, bass, reverb, virtualizer where present; effect availability, controls and DSP are device-dependent | Media3 retains its native playback position and AV clock. Effect latency and route behavior remain OEM-dependent | Low app DSP cost; limited control; not a deterministic custom HRTF interface and cannot assume same effects exist | Not primary. Keep no system effect dependency; optional future user-facing compatibility hook only |
| **A2: Media3 + custom `AudioProcessor` in `DefaultAudioSink`** | ExoPlayer decode → PCM → app processor(s) → Media3 sink → `AudioTrack` | Officially supported for PCM. No second decode/output engine. Processor adds known processing cost and any filter delay | Media3 retains presentation timestamps and sink clock; disable offload/passthrough/tunneling for PCM processing. Re-measure AV sync with each route | Moderate DSP/JNI effort; processor must avoid allocations and respect real-time deadlines | **Selected.** Best balance: explicit PCM access, one playback clock, supported integration, reversible processing |
| **B: custom demux/decode + Oboe output** | `MediaExtractor`/custom source → `MediaCodec` audio decoder → bounded lock-free PCM ring → Oboe/AAudio callback → HRTF/mix → system output | Technically feasible; Oboe provides low-latency PCM output callbacks, but is not a decoder and the callback must meet deadline. Bluetooth may not provide low-latency mode | Media3 would no longer own audio playback timing; must synchronize custom audio clock to Media3 video, handle seek/format changes/route changes, and implement underflow policy | High complexity: custom media pipeline, JNI, CMake/NDK, ring buffers, clock drift correction, audio route/reconnect handling, tests across codecs; more CPU and failure surface | Rejected for v1. Reconsider only if measured Media3 processor path cannot meet a defined requirement |
| OpenAL Soft / other OpenAL | OpenAL source/buffer API fed by app-owned decoded PCM | A 3D audio API, not an integrated Media3 decoder; needs a PCM feed and likely custom native routing | Same handoff and sync problem as B; Android output backend, Bluetooth, library ABI/build must be validated | Extra native dependency and mixer; no free integration with ExoPlayer | Not selected; does not solve the PCM/clock/sink gap |

## Why Oboe is not the movie output path

Oboe/AAudio accepts PCM buffers on output streams; Android's AAudio documentation explicitly says AAudio does not decode compressed audio. Media3's `AudioTrack` output already supplies playback timestamps and AV synchronization. Running both would mean either (1) intercept PCM and tee it to Oboe while silencing Media3, with two output/clock systems and a custom audio master clock, or (2) bypass Media3 audio decoding and create a complete custom audio renderer. Neither is a trivial adapter. Oboe remains relevant if a later standalone low-latency procedural ambience engine is proven necessary, but that engine must be synchronized/merged by design—not attached casually to the movie path.

## HRTF, source preservation, and positioning limits

- Default: exact stereo channel presentation with spatial DSP bypassed.
- Optional: stereo speaker virtualization may encode a defined pair of virtual speaker directions through HRTFs. It processes the **complete stereo mix**; it cannot know which components are dialogue, music, or effects once mixed.
- If an input contains 5.1/7.1, v1 preserves supported source layout to the standard output path or uses an explicitly documented, standards-based downmix. It does not turn stereo into 5.1, nor invent discrete speakers from absent channels. HRTF mode may be disabled for unimplemented layouts.
- Screen-anchored sound means the stereo presentation's virtual image is oriented relative to the screen/head pose; it does **not** mean dialogue is independently positioned unless dialogue is a separate source track with explicit metadata (not assumed for local movie files).
- Any room/seat ambience is a separate layer. No claim of Dolby or certified HRTF is made.

## Bluetooth and wired output

Bluetooth A2DP latency is codec, device, route and buffering dependent and is typically materially higher and more variable than wired output; do not assume a fixed correction. AAudio/Oboe low-latency mode may not be available on Bluetooth. Android may reroute/reconfigure output and resample; query actual `AudioDeviceInfo`/stream properties after route changes. The UI should recommend wired 3.5 mm/USB-C headphones for head-tracked viewing, keep playback functional over Bluetooth, and avoid applying a guessed global delay. On route change: observe it, let Media3 recreate/reconfigure its sink as needed, clear/reconfigure DSP state, check audio/video offset, and offer a test/calibration only if a per-route delay can be measured and stored safely.

## A/V sync and latency validation

**Targets (not results):** audio/video event offset within ±40 ms for wired output; report Bluetooth separately and do not count it as pass unless it meets the same measured threshold; processor callback p99 below half of its audio callback/buffer interval with zero underruns in a 30-minute soak. Actual route-specific values are unknown.

1. Build a local test clip with a synchronized flash + click/clap pattern and visible timecode; record the phone display and headphone output with an external high-speed camera/microphone or loopback setup. Do not use wall-clock estimates.
2. Compare unprocessed Media3 baseline, processor identity/bypass, spatial mode, and route change; record route, sample rate, channel count, output mode, buffer/underrun counters, device/build hash and video timestamps.
3. Measure wired and Bluetooth independently; repeat at least 10 flash/click events at start, middle and end, and after pause/seek/resume.
4. Verify processor state reset on seek, format change, pause, focus loss, route change, player release and activity recreation.
5. If no reproducible capture rig is available, mark sync “not verified”; do not upgrade the claim based only on listening.

## Sources

- Media3 custom components: https://developer.android.com/media/media3/exoplayer/customization
- Media3 Transformer/ExoPlayer audio processors and custom `DefaultAudioSink`: https://developer.android.com/media/implement/editing-app
- `DefaultAudioSink.Builder` API: https://developer.android.com/reference/androidx/media3/exoplayer/audio/DefaultAudioSink.Builder
- AAudio scope, PCM streams and low-latency callbacks: https://developer.android.com/ndk/guides/audio/aaudio/aaudio
- Android high-performance audio / Oboe guidance: https://developer.android.com/ndk/guides/audio
- Android audio effects and audio-session caveats: https://developer.android.com/reference/android/media/audiofx/AudioEffect
- Oboe FAQ (PCM only, device latency modes incl. Bluetooth caveat): https://github.com/google/oboe/blob/main/docs/FAQ.md

## Evidence status

- **Officially documented:** Media3 supports custom PCM `AudioProcessor`s through `DefaultAudioSink`; AAudio/Oboe move PCM to/from streams and do not decode compressed media; Android audio effects attach to sessions and are platform-dependent.
- **Desk-researched:** chosen Media3 processor architecture is technically compatible and minimizes split clocks; effect quality and latency are not known for this device.
- **Experimentally verified:** none.
- **Not yet verified:** exact callback format/CPU, HRTF sound, route-latency/sync (wired/Bluetooth), ambience mixing, PCM behavior for every target codec, and release build.
