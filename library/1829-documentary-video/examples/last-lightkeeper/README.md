# The Last Lightkeeper -- worked example

A complete 3-minute shot plan. Copy the JSON into a fresh project with
`DOC new last-lightkeeper --title "The Last Lightkeeper"` and swap the `img`
paths for your own stills.

## The angle

Automation is usually told as progress. This film tells it as an accounting
decision: a machine replaced a job, and the job had been the last thing keeping
a person on that coast at night.

## The script (verbatim source for `line`)

```
## I. the world before
For two hundred years, someone had to stay awake so that ships could find the shore.
The light did not turn itself. A clockwork motor had to be wound, by hand, every two hours.
The keeper climbed a hundred and seventeen steps, twice a night, with a bucket of kerosene.

## II. the mechanism
In 1985, the Australian government began replacing the keepers with a box.
A photoelectric cell read the sky and switched the lamp on when it got dark.
A radio reported faults to an office four hundred kilometres away.
The box did not sleep. It did not need a house, or a school, or a road.

## III. the cost
Six hundred and forty families lived on those stations.
By 1997, the last keeper had walked down the stairs for good.
The towns that grew around the lights lost their reason to exist.

## IV. the echo
The light still turns.
Nobody is watching it.
```

## `shots.json`

```json
{"shots": [
  {"id": "s01", "kind": "card", "text": "The Last Lightkeeper",
   "sub": "1985 -- 1997", "hold": 4.5},

  {"id": "s02", "line": "For two hundred years, someone had to stay awake so that ships could find the shore.",
   "img": "work/img/cape-byron-station-1900.jpg", "motion": "zoom-in",
   "caption": "Cape Byron, 1900"},

  {"id": "s03", "line": "The light did not turn itself. A clockwork motor had to be wound, by hand, every two hours.",
   "img": "work/img/clockwork-motor.jpg", "motion": "pan-right",
   "caption": "Weight-driven clockwork, 1891"},

  {"id": "s04", "line": "The keeper climbed a hundred and seventeen steps, twice a night, with a bucket of kerosene.",
   "img": "work/img/stairwell.jpg", "motion": "pan-up",
   "caption": "Cape Byron, interior"},

  {"id": "s05", "kind": "card", "text": "1985", "hold": 3.0},

  {"id": "s06", "line": "In 1985, the Australian government began replacing the keepers with a box.",
   "img": "work/img/control-box.jpg", "motion": "zoom-in",
   "caption": "Automated lamp controller"},

  {"id": "s07", "line": "A photoelectric cell read the sky and switched the lamp on when it got dark.",
   "img": "work/img/cell-detail.jpg", "motion": "static"},

  {"id": "s08", "line": "A radio reported faults to an office four hundred kilometres away.",
   "img": "work/img/radio-room.jpg", "motion": "pan-left",
   "caption": "Brisbane, 1986"},

  {"id": "s09", "line": "The box did not sleep. It did not need a house, or a school, or a road.",
   "img": "work/img/empty-house.jpg", "motion": "zoom-out",
   "caption": "Keeper's quarters, vacant"},

  {"id": "s10", "kind": "card", "text": "640", "sub": "families on station", "hold": 3.0},

  {"id": "s11", "line": "Six hundred and forty families lived on those stations.",
   "img": "work/img/family-portrait.jpg", "motion": "static",
   "caption": "Keeper's family, 1954"},

  {"id": "s12", "line": "By 1997, the last keeper had walked down the stairs for good.",
   "img": "work/img/last-keeper.jpg", "motion": "zoom-out",
   "caption": "Cape Byron, 1997"},

  {"id": "s13", "line": "The towns that grew around the lights lost their reason to exist.",
   "img": "work/img/main-street.jpg", "motion": "pan-right",
   "caption": "Southport, 1999"},

  {"id": "s14", "line": "The light still turns.",
   "img": "work/img/lamp-still.jpg", "motion": "static"},

  {"id": "s15", "line": "Nobody is watching it.",
   "img": "work/img/empty-lantern.jpg", "motion": "zoom-in"},

  {"id": "s16", "kind": "card", "text": "Nobody is watching it.",
   "sub": "Sources: AMSA heritage reports; Cape Byron Trust", "hold": 4.5}
]}
```

## What to notice

- The last two shots are 2.5 s each on purpose: the shortest shots in the film
  carry the punch line.
- `640` is a card, not narration, so the number lands twice -- once as a word,
  once as a picture.
- The final card repeats the last spoken line and holds after the voice stops.
  The film ends in silence, not on a fade to black with music.
- Every image is a still of a *place* or an *object*, except two portraits.
  That keeps the film from feeling like a slideshow of faces.
