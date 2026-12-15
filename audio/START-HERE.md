# Tulsi Universal Resin • Claude handoff

## Prompt to paste into Claude

> Read ../skills/tulsi-resin-ad/SKILL.md and its edit map. Use these as the style reference for my next vertical ad. Inspect the footage I supply, match the captions and effects to the spoken words and use the included original music. Keep the product label clear. For a new duration use the 120 BPM loop and individual sound effects. Use my current offer and verified product claims. If rendering is available, export a full edit and a shorter cut with H.264 video and AAC audio. Otherwise give me an edit plan and a script I can run locally.

## Choose your audio

- To match either ad, start Music/Ad-music-27s.wav and SFX/Ad-effects-27s.wav together at zero, or use both 15s files. These retain the original gain changes, including breathing space for speech. Add dialogue separately. The original edited videos already contain mixed audio.
- For a new voiceover use Music/Standalone-27s.wav or Standalone-15s.wav. These have no speech-driven volume changes and peak at −3 dBFS. Turn the music down under speech. The opening half-second and breaks are deliberate.
- For other durations, repeat Music/Loops/Full-120bpm.wav at 8-second intervals. Alternatively combine Drums, Bass, Keys and Plucks at equal gain. The four parts sum to the full loop. Use one approach to avoid doubling. This new four-bar loop uses the instruments and groove of the ad.
- Music/Instruments contains 23 single sounds. The MIDI numbers in the names identify pitches or the lowest note of a chord. These are WAV samples.
- SFX/One-shots contains 30 sounds including alternate whooshes, a price chime, two bubble pops, the gloss accent and the closing chime. They peak at −3 dBFS for reuse. The cue CSV files give start samples, seconds and gains for both versions. A whoosh filename marks its target frame. Start the sound earlier as specified in the CSV. Trim the final tail to the ad length.
- All WAV files are 48 kHz, stereo, 16-bit PCM. No voiceover, finished videos or raw camera files are bundled.

## Sources

The music and effects were synthesized for this ad using Python, NumPy and SciPy. The resin pour is a short sound from Woman_pouring_epoxy_resin_30d90e1e_1080p.mp4 in your footage. No external music or sound effects catalog was used.

Source/make_audio.py rebuilds Music and SFX from the included gain curves and pour sample. Run it on a copy if you want to change the sounds. It writes over matching filenames in the parent Music and SFX folders. The generator was tested with Python 3.12, NumPy 2.3.5 and SciPy 1.18.1. It needs no API keys.

Guides contains the four original reference guides. The skills folder contains a newly written portable version for this campaign. The original guides mention host-specific tools that Claude may not have.
