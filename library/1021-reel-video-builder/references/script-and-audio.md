# Script and audio guide

## Script table (one job and one visual per line)

| # | Time | Visual (scene type) | Voiceover (`say`) | Emotion | Caption (`cap`, with `*accent*`) |
| --- | --- | --- | --- | --- | --- |

- 5 to 7 lines for 30 seconds, 10 to 12 lines for 50 to 60 seconds. Short spoken lines, one idea each.
- Hook in the first 3 seconds: show the problem or a question in the viewer's own voice, not a logo.
- Natural speech (for example Hindi with English words), not formal language. Write prices as words in `say` and show the symbol in `cap`.
- Describe only real behaviour of the product. If unsure what the product really does, ask.
- Dramatised outcomes need `meta.disclaimer` or a real case supplied by the owner.
- The call to action names the action and the reward (keyword and offer), never "learn more".
- Pacing: about 2 to 2.5 spoken words per second. Count words per line against its seconds before approving. Leave a 0.35 s gap between lines.

## Voiceover: free options

You need one audio file per line, named `01`, `02` ... `NN` (any common extension: wav, mp3, m4a, ogg), saved in `audio/`. Then `npm run sync`.

1. Record your own voice on a phone. Free, most authentic, no licence questions. Record one line per file, quiet room, phone 15 cm from your mouth. Leading and trailing silence is trimmed automatically.
2. Open-source `edge-tts` (Python package, free, no API key, needs internet). `pip install edge-tts`, then `npm run tts -- --voice hi-IN-SwaraNeural` writes `audio/01.mp3` ... from the `say` text. `npm run tts -- --list` lists voices. It is an unofficial client of an online service, so check its current terms and the voice licence before commercial use, and expect it to change. The helper was tested against a stand-in only, not against the live service.
3. Offline open-source engines such as Piper. Voice availability per language varies; check the project's voice list and each voice's licence.
4. Any other TTS or recording tool you already have. Free tiers often limit characters per month or commercial use; read the terms.

Emotion notes per line (calm, curious, urgent, warm, excited) guide how you record or which voice and speed you choose. Do not invent TTS tags: most free engines have none. Controls that commonly exist are voice, speaking rate and pitch, and punctuation changes delivery (a question mark rises, an exclamation mark adds energy, an ellipsis adds a pause). Generate two or three takes of emotional lines and keep the best.

If the total is too long, raise the speaking rate slightly or shorten the script.

## Silent video (captions only)

No voice is needed. `npm run estimate` times the lines from word counts, `npm run render` makes a silent MP4 with captions. Re-time by editing `sync.wps` in `reel.json` or give explicit `start` and `end` and delete `timings.json`.

## Music (optional)

Put one file named `music.mp3` (or wav, m4a, ogg) in `audio/` before `npm run sync`. It is looped, lowered to `sync.musicVolume` (default 18 percent) and ducked under the voice. Use only music you have the right to use on the target platform; many platforms offer a free licensed library. Voice and music are normalised to about -14 LUFS.

## Timing flow

`say` and `cap` text, optional `start`/`end`, then either `npm run estimate` (no audio) or `npm run sync` (real audio), then `npm run render`. If you change the number of lines, run sync or estimate again; the tools refuse a stale `timings.json`.
