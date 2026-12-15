# Shot list (`shots.json`)

One array, in film order. Each object is one shot. Duration is computed from the
narration audio, so `line` controls the edit -- not a `duration` field.

```json
{
  "shots": [
    { "id": "s01", "kind": "card", "text": "The Last Lightkeeper",
      "sub": "A job that vanished in twelve years", "hold": 4.5 },

    { "id": "s02", "line": "For two hundred years, someone had to stay awake.",
      "img": "work/img/cape-byron-1891.jpg", "motion": "zoom-in",
      "caption": "Cape Byron, 1891" },

    { "id": "s03", "line": "So that ships could find the shore.",
      "img": "work/img/keeper-portrait.jpg", "motion": "static" }
  ]
}
```

## Fields

| field | required | meaning |
|---|---|---|
| `id` | yes | stable, unique, lowercase (`s01`, `s02`...). Used for cache filenames. |
| `kind` | no | `"image"` (default) or `"card"`. |
| `line` | image shots | narration, verbatim from the script, in order. |
| `img` | image shots | path relative to the project, or absolute. |
| `motion` | no | `zoom-in` (default), `zoom-out`, `pan-left`, `pan-right`, `pan-up`, `pan-down`, `static`. |
| `caption` | no | small evidence line drawn in the lower third: place, year, source. Under 6 words. |
| `hold` | cards | seconds on screen. Cards have no narration. |
| `text` | cards | the big word or number. Rendered uppercase, wraps at ~18 characters. |
| `sub` | cards | one line under it. |
| `bg`, `fg` | cards | hex colours, e.g. `"0x0E0D0B"`. Default is near-black paper and bone white. |

## Choosing the motion

The move should mean something. Same move on every shot reads as a template.

| motion | use for | avoid |
|---|---|---|
| `zoom-in` | a face, a detail the narrator is explaining | wide landscapes (feels claustrophobic) |
| `zoom-out` | consequence, a reveal, an ending | text documents (you lose the words) |
| `pan-left` / `pan-right` | landscapes, long documents, crowds | portraits |
| `pan-up` / `pan-down` | buildings, towers, lists, charts | faces |
| `static` | portraits, text, a photograph that is already perfect | more than 5 s |

## Rhythm

- **Hold 3.5 -- 6 s.** Under 2.5 s the eye cannot land; over 8 s it starts reading the furniture.
- **Never two identical motions in a row.** Alternate push, hold, drift.
- **Cut on the sentence, not inside it.** One `line` = one shot. If a line needs two images, split the line in the script.
- **Silence earns a shot.** After a big number, hold one beat with no narration before the next line (add a card, or a `hold` shot).
- **Order:** establish (wide) -> detail (close) -> consequence (wide, changed). The last shot should rhyme with the first.

## Cards

A card is a chapter break, a number, or the closing line. Two to four per three
minutes is plenty.

- Title card: 3.5 - 5 s.
- Number card: 2.5 - 3.5 s, one number, no sentence.
- Closing card: hold 3 - 4 s **after** the narration ends.

If a card carries a fact, the fact must be in `research.md`.

**Style note.** In `vox`, cards use a rotating bright palette and a coloured
accent bar unless `bg` is set; text is bold sans and wraps at 12 characters. In
`archival`, cards default to near-black with serif text. `fg` overrides the
title colour in both styles.

## Captions

Captions are the film's footnotes and the reason a viewer believes you.

- `Cape Byron, 1891` / `Library of Congress` / `1,247 keepers, 1900`
- Put the caption on the shot that shows the thing, not the shot after.
- Never caption an AI-generated image as if it were archival. Write `Reconstruction` or `AI illustration`.
- In `vox`, the caption is a yellow chip that slides in from the left. In
  `archival`, it is a quiet grey line on a translucent black box. Both sit just
  above the subtitle line when `--subs` is on.

## Example: a 90-second structure

```
s01 card    title
s02 wide    the world before            zoom-in
s03 detail  a person inside that world  static
s04 card    1985
s05 wide    the machine arrives         pan-right
s06 detail  the mechanism               zoom-in
s07 stat    the number                  card, 3 s
s08 wide    the cost                    zoom-out
s09 portrait the last keeper            static
s10 card    the closing line            hold 4 s
```
