# reel.json reference

One JSON file describes the whole video. Run `npm run lint` after every change.
Unknown keys are ignored. Colours are 6-digit hex. Times are seconds.

## Top level

| Key | Purpose |
| --- | --- |
| `meta` | Brand and text info (below). |
| `video` | `width`, `height`, `fps`, `tail`. Must be 9:16 with even numbers. Default 1080 x 1920, 30 fps, tail 1.2 s after the last line. 720 x 1280 also works and renders faster. |
| `theme` | Colours, logo, font (below). |
| `captions` | `style`: `"pop"` (words appear one by one, default) or `"line"` (whole line at once). `size`: starting font size in grid units, default 15. |
| `sync` | Optional: `lead` (0.4 s before the first voice), `gap` (0.35 s between lines), `wps` (words per second used for estimates, 2.4), `musicVolume` (0.18), `loudness` (target LUFS, -14). |
| `tts` | Optional: `voice`, `rate`, `pitch` used by `npm run tts`. |
| `lines` | The script. One entry per spoken line. |
| `scenes` | The visuals. Each scene covers one or more lines. |

## meta

`brand` (shown on the end card), `handle`, `language` (informational), `kind` (`"organic"` or `"ad"`; `"ad"` prints a policy checklist when linting), `disclaimer` (small line shown on every frame, use it when an outcome is dramatised), `audioDir` (default `audio`), `title`.

## theme

`bg`, `ink` (main text), `dim` (secondary text), `accent` (captions outline, highlights, buttons), `good`, `bad`, `logo` (PNG path, default `assets/logo.png`), `logoPosition` (`top-right`, `top-left`, `none`), `font` (CSS font stack, default `Poppins, PoppinsDev, ...`), `fontFiles` (extra fonts, see below).

Pick a dark `bg` and a bright `accent` for the best contrast. The button text colour is chosen automatically.

## lines

```json
{ "say": "Spoken text for TTS or recording.", "cap": "Caption with an *accent* word.", "start": 0.3, "end": 2.6 }
```

- `cap` is required. Wrap words in `*asterisks*` to colour them with the accent. At most 2 rows fit; keep it to about 6 to 9 words.
- `say` is the spoken text (used by TTS, the estimate and the pacing check). Write numbers and prices in words here, show the symbol in `cap`.
- `start` and `end` are optional. Without them, times are estimated from word counts. After `npm run sync` they come from the real audio and the spec values are ignored.
- Speaking pace guide: about 2 to 2.5 words per second. The linter warns above 3.2.

## scenes

Common keys: `type`, `lines` (`[first, last]` zero-based inclusive, or one number), optional `at` and `delays`.

- Scenes must be in order and their line ranges must not overlap. Every line should belong to a scene.
- Items inside a scene appear one per line by default. `at: [3, 3, 4]` sets the line index for each item. `delays: [0, 0.8, 1.7]` adds seconds to each item's appearance, which lets several items appear during one long line.
- Scene content lives in the area between 132 and 468 grid units; the linter fails if anything runs into the caption area or outside the safe zone.

Tones (for `tone`): `neutral`, `accent`, `good`, `bad`.

| type | required | optional |
| --- | --- | --- |
| `title` | `text` (supports `*accent*`) | `sub`, `icon` (`"logo"`), `size` (default 30) |
| `bubble` | `text` | `stars` (0 to 5), `tone` (default accent) |
| `cards` | `items` (1 to 4) | each item: `title` (required), `label`, `note`, `badge`, `tone` |
| `compare` | `left`, `right` (item objects as above) | `result`: `{ "text": "...", "tone": "good" }` |
| `steps` | `items` (2 to 5) | each item: `title` (required), `note` |
| `bigtext` | `big` | `small`, `chips` (list of short strings) |
| `cta` | `button` | `headline` (supports `*accent*`), `handle` (shown under the button), `image` (path, for example a QR code PNG you supply) |

`examples/all-scenes.json` shows every scene type and prop. `reel.json` and `examples/hindi.json` are complete short videos.

## Extra fonts and scripts

Bundled: Poppins Latin and Poppins Devanagari (Hindi, Marathi, Nepali; includes the rupee sign). For another script, add a TTF or OTF file to `fonts/` and declare it:

```json
"theme": {
  "fontFiles": [{ "path": "fonts/NotoSansArabic-Medium.ttf", "family": "NotoAr" }],
  "font": "Poppins, PoppinsDev, NotoAr, sans-serif"
}
```

Use only fonts whose licence you have (for example SIL OFL fonts such as the Noto family). The word wrapper breaks on spaces, so Chinese, Japanese and Thai captions must be kept very short. Right-to-left layout is not implemented.

## Assets

`assets/logo.png` is a placeholder mark. Replace it with a square PNG (transparent background works best). Put QR codes or other images in `assets/` and reference them from a `cta` scene with `image`. Only supply QR codes that really work; do not ship the placeholder as a QR.

## Files the tools write

`timings.json` (from sync or estimate), `out/<name>.mp4`, `out/<name>.audio.wav`, `out/<name>.cover.png`, `stills/<name>/NN.png` and `contact.png`. `<name>` is the spec file name without `.json`. A spec in `examples/` keeps its own `<name>.timings.json` next to it.
