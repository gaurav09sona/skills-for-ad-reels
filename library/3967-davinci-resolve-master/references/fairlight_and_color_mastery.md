# Fairlight Sound Design & Color Page Node Order

Distilled from *DaVinci Resolve Reference Manual* (`p.3469–3504`, `p.3999–4016`).

---

## 1. Fairlight Mixer Signal Path (`p.4011`)
1. **Input / Clip Gain** → **Fairlight FX / AU Plug-ins** (up to 6 slots) → **6-Band Parametric EQ** → **Dynamics** (Gate / Expander / Compressor / Limiter) → **Fader / Pan** → **Aux & Main Busses**.
2. **Voiceover DSP Standard:**
   - HPF at `80 Hz` (18 dB/oct), narrow notch `-3 dB` at `320 Hz` (remove boxy mud), broad `+2.5 dB` presence boost at `3.2 kHz`, `4:1` Compressor, Master Limiter ceiling `-1.0 dBFS`, `-14 LUFS` integrated loudness.
3. **Stem Separation (`A1–A3`):**
   - `A1`: Dialogue / Narration (Mono, routed to Dialogue Bus).
   - `A2`: Tactile UI Foley & Whooshes (Stereo, routed to SFX Bus).
   - `A3`: Music Score Bed (Stereo, sidechained/ducked `-3 to -6 dB` under `A1`).

---

## 2. Color Page Order of Operations (`p.3469`)
1. **Input Sizing / Camera Raw** → **Color Management (YRGB / ACEScct)** → **Node Graph** (Serial → Parallel → Layer Mixer) → **Output Sizing / Timeline Node Graph** → **Deliver**.
2. **Using Fusion Mattes in Color (`p.3493`):** Export auxiliary `MediaOut2`..`MediaOutN` from Fusion to feed alpha mattes directly into Color Page secondary nodes.
