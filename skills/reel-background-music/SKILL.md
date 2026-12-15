---
name: reel-background-music
description: Arrange, extend and mix the included 120 BPM background music for narrated ads and reels.
---

# Music for short product videos

Use audio/Music from this repository. Pair Ad-music-15s.wav or Ad-music-27s.wav with its reference cut. Each file has volume changes timed to the original narration. Use Standalone for new dialogue, or build a custom bed from Loops. All WAV files are stereo at 48 kHz.

- At 120 BPM, each beat lasts half a second and a four-bar phrase lasts eight seconds. The reference ad starts its beat at 0.5 s. The loops start directly on the beat.
- Repeat Full-120bpm.wav for a seamless phrase, or line up Drums, Bass, Keys and Plucks at identical gain. Choose one method to avoid doubling. Try removing the drums before the price reveal and bringing them back under the product demonstration.
- For a custom pattern, use the WAV samples in Instruments. The MIDI numbers indicate notes or the lowest note in a chord. Keep the brightest notes clear of price and closing sound effects.
- Start the music about 10 dB below the measured voice level. Adjust around speech, then check on a phone speaker. The original complete ads averaged about −15 LUFS integrated. Check true peak after AAC encoding and listen for clipped transients.
- Keep the music and SFX stems separate. For a rebuild, copy audio to a work folder and review Source/make_audio.py. It rewrites the generated Music and SFX files. The script uses the included automation curves and pour sample.
