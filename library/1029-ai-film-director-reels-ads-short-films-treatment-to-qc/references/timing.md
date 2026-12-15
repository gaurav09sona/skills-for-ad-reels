# Timing: pace, reading time and the comedy clock

You cannot feel a beat; you can measure one. These numbers are starting points that held up on our
reels and in the editing-craft sources credited in our sister repo 2bft-video-editor.
Use them, then say which calls only a human eye or ear can confirm.

## The first three seconds
- Frame 1 already has the subject large and something **moving**. No logo, no fade from black.
- By 0.5 s: the first word is heard or the first big word is on screen.
- By 1.5 s: the viewer knows what this is about (a question, a number, a claim, a face mid-reaction).
- By 3 s: the first change of shot, size or scene. The scroll decision is made here.
- Hooks that worked for us: catching the viewer in the act ("you do this too"), a number
  that sounds wrong, a known face in an odd place.

## The clock comes from the voice
1. Generate or receive the voice. Measure word times (Whisper word timestamps).
2. Tighten gaps between sentences to 0.15-0.35 s; keep 0.5-0.9 s only where the pause is the point
   (before a reveal, after a heavy line).
3. Shot boundaries sit on word starts or on the beat grid, 2-4 frames **before** the word that
   motivates the cut (the eye needs a moment to land).
4. Reveal words and punch words get a slower delivery or a beat of silence before them, and the
   picture changes **on** the word, not after.

## Reading time (the viewer must finish)
- A caption chunk: 2-5 words, on screen at least as long as it is spoken + 0.3 s.
- Text that animates in and stays: hold `letters / 15 + 1.5` s (English or Roman Hinglish).
- A title card at least 2.5 s in a reel (4 s in long form). A number needs 1.2 s alone.
- Fast is made with **fewer words per screen**, not by cutting before people finish reading.
- Captions never cover a face or the subject; keep them out of the bottom 20% and the top 12% of a
  9:16 frame and away from the right-edge buttons.

## Shot length bands (reels, 24-30 fps)
| Section | Typical shot | Note |
|---|---|---|
| Hook | 0.8-1.5 s | 2-3 quick shots or one shot with a big move |
| Build | 1.5-3 s | every shot adds one piece of information |
| Breath | 3-5 s, once | the one long take or held frame; a film at one speed has failed |
| Acceleration | halve the length each cut: 2 -> 1 -> 0.5 -> 0.25 s | once, into the turn or the climax |
| Turn | hold 1-1.5 s on the moment itself | silence or near-silence just before |
| Button + sign-off | button 1-2 s, sign-off 1.5-2.5 s | end while it is still good |

A 30 s reel usually has 14-22 shots; a 60 s reel 25-40. Count them (`director.py qc` reports scene
changes): under 8 per 30 s is a slideshow unless the camera never stops moving.

## Animation inside a shot (why "richer" matters)
- Nothing is ever fully still: idle breathing, blink every 2-4 s, drifting camera, moving light,
  particles, cloth. A held pose still has a 1-2% scale drift.
- Anticipation -> action -> follow-through on every meaningful move; ease everything; pops only
  as a deliberate one-frame gag.
- Entrances overshoot and settle (about 8-12 frames); exits are faster than entrances.
- Two things do not start moving on the same frame: offset them by 2-4 frames.
- At key moments the subject fills at least a third of the frame height.

## The comedy clock
```
SETUP (clear, wide, no tricks) -> PAUSE (6-12 frames, music out) -> PUNCH (on a face or the object, full frame)
     -> REACTION (cut 2-4 frames after the punch word ends; hold 12-24 frames) -> BUTTON or next setup
```
- **Setup first.** If the viewer is still working out the situation, they cannot laugh. Give the
  setup clean staging and its full length; take the time back from everywhere else.
- **The pause is silence.** Stop the music, drop the ambience, freeze the idle motion. The first
  sound after the silence is the punch.
- **The punch is seen whole**: best angle, big, to its last frame. Never under a caption.
- **The reaction is often the real joke.** A blink, a slow turn to camera, a straight face. Hold it
  slightly longer than is comfortable, then cut hard.
- **Rule of three**: normal, normal, break. The third beat is shorter than the first two.
- **Reality check**: after an absurd image cut to a deadpan face or a wide shot. Two absurd things
  on top of each other read as noise.
- **Sound gags**: one small exact sound beats three loud ones. Vine boom, record scratch and sad
  trombone: use each at most once per reel.
- **The button**: the last laugh is the biggest; end there. For stand-up: cut to the comedian's real footage
  right after the punch and stay through the whole real laugh.
- **Protect the A-joke**: cut two weak jokes so the strong one has room.
- Two speakers: overlap the next line by 2-4 frames for banter; leave a clean gap before the one
  line that matters. Snap-zoom on the interrupt, not on the punch.
- You cannot hear the laugh. Mark each joke's setup/punch/reaction times in the delivery note and
  ask the user which did not land; change only those.

## Music grid
- Decide what drives the cuts: the voice (most reels), the beat (song reels, montage), or events.
- Beat-driven: get BPM and first beat (`scan.json` for the pack, or the lane's beat tools), put
  cuts on beats, big changes on bar 1, and do **not** cut on every beat: leave time to see.
- Voice-driven with music under: fit the track so a drop or a stop lands on the turn; time-stretch
  the music by up to 3% rather than moving the voice.

## Endings
- The last image echoes the first (same frame changed, the question answered).
- Sign-off: both handles, one call to action that names one thing, 1.5-2.5 s, music resolves or
  cuts on a downbeat. No slow fade.
- A reel that loops (last frame can cut to the first) is watched twice.

## Before picture lock, check
- Is the story clear with the sound off? Better with it on?
- Does every shot differ from its neighbours in size or angle?
- Where is the breath? Where is the acceleration? Where are the two silences?
- Is any caption shorter than its reading time? Any text under the UI zones?
