# Prompts for generated stills

Only use these when no archival image exists, and always mark the frame
`AI illustration` in `CREDITS.md` and in the `caption`.

The goal is a still that sits next to a real 1890s photograph without breaking
the film. That means: photographic, unposed, slightly imperfect, and free of
the tells of generated images (perfect symmetry, plastic skin, gibberish text).

## Base look (append to every prompt)

```
documentary still, 35mm film, natural light, slight grain, muted colour,
imperfect framing, unposed, no text, no logos, no watermark,
shot on Portra 400, shallow depth of field
```

For anything before ~1960, use black and white instead:

```
archival photograph, black and white, silver gelatin print, 1920s,
soft contrast, dust and scratches, slightly uneven exposure, no text
```

## People

```
A lighthouse keeper in his sixties, wool coat, standing at the base of a
stone tower at dusk, looking away from camera, tired, [base look]
```

Rules: invented people only, never a named real person, no recognisable modern
faces in period scenes, no uniforms with readable insignia.

## Places

```
The interior of a lighthouse lantern room, 1950s, brass and glass,
condensation on the panes, a folded logbook on a shelf, empty,
[base look]
```

Empty rooms are the most useful generated image: they carry a documentary's
argument about absence without inventing a person or an event.

## Objects and documents

```
A weathered logbook page on a wooden table, handwritten entries illegible,
ink smudges, one corner curled, overhead light, [base look]
```

Do not generate readable text -- models produce plausible-looking gibberish and
it destroys trust. If the film needs real text, photograph or scan a real
document, or typeset it as a card.

## Abstracts (maps, diagrams, signals)

```
A hand-drawn 19th century nautical chart fragment, coastline in ink,
no lettering, aged paper, [base look]
```

These read as evidence without claiming to be a specific document. Caption them
`Illustration`.

## Checking a generated still

Reject if you see: extra fingers, merged hands, mirrored faces, text, a logo,
impossible architecture, a lighting direction that contradicts the shadows, or
a "photograph" that is too clean to be from the period.

## Aspect and scale

Generate at 16:9 or wider, at least 2048 px wide. The renderer crops to 16:9
and pushes up to 14% zoom, so keep the subject away from the edges.

## Batch discipline

One image per shot. Four to eight generated stills is a normal budget for a
three-minute film; more than that and the film stops feeling archival and starts
feeling synthetic. Mix: real material for the world, generated only for what
cannot be photographed -- the inside of a machine, a room that no longer exists,
a moment nobody photographed.
