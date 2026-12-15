# Audio-reactive feel — make visuals respond to live sound

The rest of this skill is about *playing* sound on an interaction. This file is
the inverse: driving visuals from **live audio** — a waveform that pulses with
the bass, particles that burst on a beat, a meter that tracks the music. It is
the engine behind a music visualizer, a voice-level ring, a beat-synced game.

Two pieces: an **analysis source** (turn audio into per-frame numbers) and a
**smoothing primitive** (turn jittery numbers into motion that feels good).

---

## The analysis source — AVAudioEngine tap → FFT → bins → onset/BPM

The standard on-device pipeline (no third-party deps):

1. Install a **tap** on `AVAudioEngine`'s input or mixer node — it hands you a
   raw `AVAudioPCMBuffer` per slice of audio.
2. Run an **FFT** per buffer with Accelerate's **`vDSP`** (the
   hardware-accelerated DSP framework; pull the exact `vDSP_DFT_zop_CreateSetup`
   / `vDSP_fft_zrip` setup from Apple's Accelerate docs — it's boilerplate that
   changes with the API, so don't memorize it).
3. **Bin** the magnitudes — e.g. **32 mel bins, normalized 0…1** — and derive
   `bass` / `mid` / `treble` band energies.
4. Detect an **onset** (`isBeatNow`) and a running **BPM** estimate.

Package each frame as one value type a renderer can consume. A clean, reusable
shape (battle-tested in a shipping visualizer):

```swift
struct AudioFrame {
    let time: TimeInterval
    let bass, mid, treble: Float        // band energies, 0…1
    let beatPulse: Float                // ALREADY an exp(-8*dt) onset envelope (see below)
    let bpm: Float
    let isBeatNow: Bool                 // onset flag this frame
    let magnitudes: [Float]             // 32 mel bins, 0…1
    let width, height: Float            // render target size, for shader uniforms
}
```

The flow is: `installTap` → vDSP FFT → mel-binned magnitudes + onset/BPM →
`AudioFrame` → EMA smooth (below) → drive the UI / shader uniforms.

**`beatPulse` is special:** it's *already* the onset detector's `exp(-8*dt)`
decay envelope — a punch that rises instantly on a beat and decays over a few
frames. Pass it **raw** to anything that should hit like a drum (a flash, a
particle burst, a scale-pop). Do NOT re-smooth it — see the raw/smoothed rule.

> Cleanup: the tap holds a reference and keeps running. Remove it in `deinit`
> (`node.removeTap(onBus:)`) and pair the engine with an active `AVAudioSession`
> — see the audio-session note in [haptics.md](haptics.md).

---

## The smoothing primitive — frame-rate-independent single-pole EMA

Raw audio levels jitter frame-to-frame; feeding them straight into a position or
scale looks twitchy. Smooth each channel with a single-pole exponential moving
average whose coefficient is derived from `dt`, so it behaves **identically at
60fps, 120fps, or after a frame hitch**:

```swift
// dtF = Float(dt); tau = "seconds to reach ~63% of a new value"
let k = 1.0 - expf(-dtF / tau)
state.smBass += (a.bass - state.smBass) * k
```

This is the one idiom to remember: `k = 1 - exp(-dt / tau)`. It is reusable for
*any* live-data-driven motion — a meter, a waveform, a particle parameter, a
spring target fed by sensor data — not just audio.

### Battle-tested tau constants

| Channel | tau (s) | Why |
|---|---|---|
| bass | 0.5 | slow enough for sustained rumble, fast enough to track drops |
| mid | 0.8 | longest — mids are the noisiest band, need the most smoothing |
| treble | 0.3 | fastest — drives fine detail, needs responsiveness |
| beat (smoothed) | 0.25 | retains onset punch while filtering frame jitter |

### Raw vs smoothed — the decision rule

- If audio drives an element's **primary, sustained motion** (a "breathing"
  scale, an ambient glow) → **smooth it** (tau ~0.25 s ≈ 250 ms feels alive).
- If it's an **accent that should hit like a drum** (a flash, a kick-burst, a
  pop) → **keep it raw** and let the onset detector's built-in `exp(-8*dt)`
  envelope (the `beatPulse` above) decay it. Re-smoothing an accent kills the
  attack — the punch turns into a mush.

### Perf cross-check

A `tau > 1.0` smooths so hard it can **mask frame drops** — the motion stays
buttery even as the frame rate collapses, hiding the problem. Always verify beat
response against a **staccato kick**: if the visual still pops crisply on a fast
kick drum, the smoothing isn't hiding a stall.
