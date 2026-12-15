---
name: reel-sound-effects
description: Design and synchronize one-shot effects for short product videos with the included Tulsi SFX library.
---

# Sound effects for reels

Find audio/SFX in the repository root. Use Ad-effects-15s.wav or Ad-effects-27s.wav at time zero for the corresponding reference cut. For a new edit, build a fresh track from One-shots. Using both at once doubles the same sounds.

1. Mark the hook, product reveal, offer, demonstration and closing action against the spoken track. Pick a few events that deserve emphasis. Let dialogue carry the other cuts.
2. Try Hook-impact under the first frame and Hook-pop a few milliseconds later. Lead into a major cut with a Whoosh. In the supplied 24 fps files, the filename marks the target frame and the sound begins 0.29 seconds earlier.
3. Align Price-chime to the spoken amount. The two Bubble cues are 125 ms apart. Place Gloss-sparkle on the reflection and Closing-chime at the end card. Resin-pour is a recording from the original product footage.
4. The one-shots peak near −3 dBFS. Use the gain column in Cues-15s.csv or Cues-27s.csv as a starting point. For precise placement use the sample column at 48 kHz. A start sample divided by 48000 gives seconds. Match timing to the new picture and protect consonants in the speech.
5. Check the mix in mono and stereo, listen for clicks and trim effect tails with short fades. Export the effects separately, starting at zero and ending with the picture. Report any missing source files.
