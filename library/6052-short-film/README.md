# promo-vid-but-sweet

A Claude Code skill (`short-film`) for making a short film with Claude that doesn't look
generated. It is the process behind this 40-second film:

<a href="media/film.mp4"><img src="media/film-poster.jpg" alt="The film made with this method (40 s, click to play)" width="720"></a>

*Click to play (40 s, sound on). Made for [sweet-search](https://github.com/mrsladoje/sweet-search),
built in [fframes](https://github.com/dmtrKovalenko/fframes).*

**The reference it learned from:** [a 20-second piece by Jordan Watkins (@jordanarchivess)](https://x.com/jordanarchivess/status/2107536262894915762).
Watch it first. It is not copied here; it belongs to its creator. The method studies a reference like
that one in detail, then makes something of its own rather than a clone.

Most AI-made videos look the same: flat cards, everything fades in, music laid under it at the
end, one version of each idea. This skill is slow on purpose: seven stages, and the human picks
at the end of each one.

## The flow

1. **Find a reference you love.** One real film by a human motion designer or editor. It sets
   the bar. Study it; never reuse its assets.
2. **Break it down with Claude, in painful detail.** Every shot, cut, sound, word, colour and
   texture, with times. Claude can't hear, so it measures: frame differences for cuts,
   Demucs for stems, librosa for onsets and tempo, a small local speech-to-text model for the
   voice. 2-3 audio models label the sounds; your ear settles the disagreements. You end up
   with a document that says things like "13 of 17 cuts land within 2 frames of a music hit"
   and "the music is very wet and thin until the drop".
3. **Idea, then hook.** The hook has three layers — visual, on-screen text, spoken — all in
   the first 0.5 s, giving context plus one open question.
4. **~50 options for the spoken part, each with a play button.** In families: real archival
   recordings, historical metaphors, famous words, parodies, character voices, straight
   lines. Quotes checked against primary sources, rights noted per card.
5. **Generate the chosen one** with whatever speech model is best right now (search at this
   step; local if it's good enough). Keep a whole read from one generation instead of
   patching lines.
6. **Design the music.** The effects go ON the music — level rides, reverb throws and washes,
   filter sweeps, a speed push into the drop, a near-silent break before the climax — not
   stacked "spaceship" sound effects. Compare versions side by side in a player, check the
   voice is audible on a phone speaker, master to about -14 LUFS.
7. **Only when the sound is locked, build the picture** in [fframes](https://github.com/dmtrKovalenko/fframes),
   scene by scene: ~5 versions per scene on one page, pick one, merge it, move on.

Two rules run through everything: **every choice is a page of playable options and the human
picks**, and **every rejection goes into a decision log** so the same mistake doesn't happen
twice.

## Install

```bash
git clone https://github.com/mrsladoje/promo-vid-but-sweet ~/.claude/skills/short-film
npx skills add https://fframes.studio                  # the fframes-video skill, for stage 7
pip install numpy scipy librosa soundfile pillow pedalboard matplotlib
pip install demucs faster-whisper praat-parselmouth    # optional, for stems / transcripts / vowels
```

You also need `ffmpeg`. Then tell Claude Code: *"I want to make a short film; here's a
reference I love: ref.mp4"*.

## What's inside

```
SKILL.md                    the 7 stages, the gates, the rules
references/01-reference.md  stages 1-2: choosing and breaking down the reference
references/03-hook.md       stage 3: idea, hook rule, timing sheet
references/04-voice-options.md  stage 4: ~50 scripts in families, rights checks, options page
references/05-voice.md      stage 5: generating, checking and cutting the voice
references/06-music.md      stage 6: editing the music itself, mixing for phone speakers
references/07-picture.md    stage 7: scene-by-scene build, delivery
scripts/frames_and_cuts.py  frames, labelled contact sheets, cut candidates
scripts/audio_events.py     tempo, beats, onsets, listening windows, music automation plot
scripts/music_fx.py         automation on the music: level, filters, reverb send, varispeed, loudness
scripts/speech_margin.py    is the voice loud enough over the music in the speech band?
media/                      the example film and its poster (not part of the skill)
```

## Licence

The skill text and scripts are MIT. The film in `media/` is not: it is shown as an example and
contains third-party material (Grace Hopper footage: NSA; song: Poslednja Igra Leptira,
"Nataša"; Clawd: Anthropic). Don't reuse it.
