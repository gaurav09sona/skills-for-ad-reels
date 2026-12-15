# Voice, speech and TTS

Use when: the audio is a spoken script (human voice-over or TTS), alone or over music. Craft guidance [B/V]; wpm and pause values are [I] starting points. Reconciled with the HyperFrames skills installed on this machine (Apache-2.0 engine) and Remotion's captions docs.

## 1. Who is the clock
When there is a voice, **the voice is the clock**: it never waits for the visuals; visuals land on spoken cues. A music-led piece does the reverse ([beat sync](beat-sync.md)). Say which, in `direction.md`. With both, the voice leads and music sits under it.

## 2. Write the script around the product
- **Open on the viewer's problem or the product doing its thing.** Never "Hi, we are [brand]" or a generic company line [B]. The first 3 to 5 seconds carry one hook: a pain, a startling fact, a question, or the product's own action.
- **One promise.** The claim lands by the second beat; later lines are its evidence. Use a simple arc: problem, product, proof, payoff, call to action (variants: before and after; demo loop; feature to benefit).
- **The product's verbs drive the words.** A folding product says fold, hinge, flat, under. Each sentence is one idea that the picture can show.
- **Write discrete cues, not one breath.** Short lines with clear phrase breaks give each on-screen element its moment ("Small. Light. Under a desk.").
- **Length:** finished video runs about 125 to 150 words per minute; slow down for technical or detailed visuals [B]. Words = wpm x seconds / 60 (about 30 to 35 words for 14 s).
- Verify names, numbers and units out loud; a mispronounced product name ends the illusion.

## 3. Generate and keep a timing file
Generate **per line**, so one line can be redone without moving the rest. Keep `voice.json`: `{"lines":[{"id","text","start","end","shot","words":[{"id","text","start","end"}]}]}` in **seconds** (caption types in milliseconds must be divided by 1000). Then set the storyboard and cue map from it.
- **Local and free (default):** `python3 tools/speak.py script.txt --out voice` reads the script with Kokoro on the computer's own processor and writes `voice.wav` and `voice.json` with word times (English only). Default voice George, speed 1.1. Edit a line and run again: only that line is re-spoken. Not installed? `node tools/voice-setup.mjs` shows the folder and size; **ask, then** add `--yes`. Never swap voices silently.
- **The user's recording, or audio exported from any service:** `python3 tools/align.py audio.wav script.txt --out voice.json` finds each word and lists what differs from the script (setup needs `--align`). Its times are looser than Kokoro's own: about 0.1 s, worse on soft starts. Some services (HeyGen, ElevenLabs) can return timings themselves.
- A new take needs new timings. Both tools mark a time they had to guess with `"guess": true`: never land a key action on one without checking.
- **Rights:** use a voice you may use; cloned voices need the owner's consent; say when a voice is synthetic where required [I].
- Run `node tools/voice-check.mjs voice.json` for pace, run-on lines, breaths, overlap and lines outside their shot.

## 4. Pacing and direction
- Punctuation sets rhythm: commas are short breaks, periods are thoughts. When not enough, add explicit breaks: about 120 to 300 ms for a phrase, 400 to 700 ms for a dramatic pause [B vendor; syntax differs by provider, test a line].
- Direct the read in words ("warm, unhurried") or by speed; keep delivery notes out of the spoken text and listen for accidental directions read aloud.
- Slow down for the claim, speed up for the reveal; one stressed word per line.

## 5. Put the voice on screen
- **Reveal each element when the voice names it**, spread across the later half of a shot; do not dump everything in the first quarter. Fewer things, each on its word [V: HyperFrames doctrine].
- Use `findCue(words, "folds flat")` (in `tools/voice-check.mjs`) for the frame of a phrase; show the product just **before or as** its name is said.
- **Land the cut in the pause** between phrases; never cut mid-word. A J-cut (voice starts before the picture changes) smooths a join.
- **Captions** from the word times: word highlight for the key word, one emphasised word per line, two lines at most, inside the safe area, at most about 20 characters per second ([kinetic type](kinetic-type.md)). Full-screen type only for the one word that carries the claim.
- **Intro:** start in the product's action, let the voice enter on the first visual beat or the first impact; or open in silence and let the first word be the first hit.
- **Progress:** one idea per line; escalate scale or energy toward the payoff; end on the claim with a held visual.

## 6. Mix
Music under the voice: duck by carving or sidechain, depth by ear (a starting point is about 12 dB, never masking the voice [V]). TTS often arrives far below a mastered track: **measure before ducking.** Gentle compression evens a voice; hiss in the source cannot be fixed in the mix. **Listen to the voice track alone, without picture**, then in the mix ([sound](sound.md)). Measure the final loudness.

## Check
`voice.json` exists with word times; `tools/voice-check.mjs` is clean; transcript matches script; each reveal has a named cue; the voice-only listen was done. Unlistened items are `unverified`.
