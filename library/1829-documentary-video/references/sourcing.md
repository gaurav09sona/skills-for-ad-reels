# Sourcing stills, footage and music

Real material is what separates a documentary from a narration over stock art.

## Where to look, in order

| collection | what is there | licence |
|---|---|---|
| [Wikimedia Commons](https://commons.wikimedia.org) | everything, unevenly described | mixed, per file; PD and CC mostly |
| [Library of Congress](https://www.loc.gov/free-to-use/) | US photography, maps, prints | mostly no known restrictions |
| [Smithsonian Open Access](https://www.si.edu/openaccess) | objects, portraits, specimens | CC0 |
| [Europeana](https://www.europeana.eu) | European archives | mixed, filter by rights |
| [NASA Image Library](https://images.nasa.gov) | space, earth, aeronautics | public domain (mostly) |
| [Internet Archive](https://archive.org) | film, radio, books | mixed; check item rights |
| [NYPL Digital Collections](https://digitalcollections.nypl.org) | US city life, maps | public domain items marked |

Use `DOC archive <project> --query "..." --n 3` for Wikimedia. For the others,
search in a browser, download, then record the item page, author and licence in
`CREDITS.md`.

## Licence rules for a published film

- **Safe:** public domain, CC0, CC BY, CC BY-SA, "no known copyright restrictions".
- **Risky:** CC BY-NC (no commercial use), CC BY-ND (no edits -- and grading and
  cropping count as edits), "editorial use only", "free for personal use".
- **Ask the user** before using anything you cannot name a licence for.
- A film on YouTube with ads, or a paid client, is **commercial**. When in doubt,
  assume commercial.

Attribution is not optional even when the licence is permissive. Keep the format:

```
Title -- Author (Licence) -- Source URL
```

`DOC archive` writes this automatically to `CREDITS.md`.

## Caption the evidence

A still with no caption is decoration. Add `caption` in `shots.json`:

- place + year: `Cape Byron, 1891`
- collection: `Library of Congress`
- number: `1,247 keepers, 1900`
- for a generated frame: `Reconstruction` or `AI illustration`

## Images that survive the edit

- **Large enough.** At least 2200 px on the long edge, because the camera move
  scales up to 2x. Small images will look soft at 1080p.
- **Clean edges.** A subject on a plain background cuts better than a busy photo.
- **Aspect ratio.** Anything works; the renderer crops to 16:9, so keep the
  subject near the centre and expect the top and bottom to be trimmed.
- **One subject.** A crowd photo at 1080p becomes texture, not information.

## Music

Ask before adding it. Most "cinematic" tracks people find online are not
licensed for video. Options that are actually safe:

- YouTube Audio Library (filter: no attribution required)
- Free Music Archive (check each track's licence)
- Kevin MacLeod / Incompetech (CC BY, credit required)
- a track the user owns

Put it at `public/music/bed.mp3`. The build loops it, holds it at ~14% and ducks
it under the voice. **Silence is a valid choice** and often the stronger one.

## Sound design without a library

The bundled tools can make three honest sounds from the picture itself: none.
Do not fake archive audio. If the film needs the sound of a place, say the film
is silent by design, or ask the user for a recording.

## What you must never do

- Present a generated image as a photograph of a real event.
- Use a still of a real, identifiable person in a context they were not in.
- Crop a watermark or a credit line out of an image.
- Ship a film whose `CREDITS.md` is missing an entry for anything on screen.
