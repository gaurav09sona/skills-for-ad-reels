# Caption style guide

## Type

- **Weight:** bold or black for pop/karaoke; semibold for clean/boxed. Thin weights disappear when the video is compressed.
- **Font:** the brand font if it has a heavy weight; otherwise a geometric or grotesque sans (Inter, Montserrat, Poppins, Arial Black). Avoid scripts and condensed faces.
- **Case:** UPPERCASE for 1-3 word pop; sentence case for anything longer than one line.
- **Size:** about 8-9% of frame width for pop on 9:16; 5-6% of frame height for wide video. The burn script fits long pages down automatically.

## Colour

- White text with a black outline is readable on anything.
- One highlight colour for the active word, taken from the brand palette. It must contrast with both the footage and white (yellow `#FFE600`, lime `#7CFF6B`, cyan `#3DF5FF`, hot pink `#FF3DA8`).
- No more than two text colours on screen.

## Position

| Frame | Default centre | Avoid |
|---|---|---|
| 9:16 (1080x1920) | y = 0.68 (about 1300 px) | top 220 px, bottom 420 px (platform UI) |
| 4:5 / 1:1 | y = 0.80 | bottom 8% |
| 16:9 | y = 0.86 | the lower third when a name title is up |

## Timing

- Pages break at sentence ends and at pauses longer than 0.3-0.6 s, so text follows the rhythm of speech.
- Minimum on screen: 0.45 s for pop pages, 1 s for long subtitles.
- Pages never overlap. Each holds 0.15 s past its last word, unless the next page starts sooner.
- For beat-synced edits, cut on the beat but let captions follow the voice, not the beat.

## Common fixes

| Symptom | Fix |
|---|---|
| Brand name misspelt | `transcribe.py --script script.txt`, or `--prompt "BrandName"` |
| Captions lag the voice | transcribe the clean VO stem; check that the VO stem is not offset in the edit |
| Page too wide | lower `--max-chars`, or use `karaoke`/`long` to get two lines |
| Text hard to read on bright footage | `--style boxed`, or a darker `--stroke-color` |
| Captions cover the product | `--y 0.8` or `--y 0.25` |
