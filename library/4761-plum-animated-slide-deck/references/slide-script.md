# Slide script format

A plain text file. One `# DECK` block, then one `## SLIDE` block per slide. Lines are `key: value`; bullet points start with `- `. A line that is neither continues the previous field. Lines starting with `//` are comments.

```
# DECK
title: Deck title (browser tab, first slide)
author: Karen G. Strouse
transition: walker            walker (a lineman walks across between slides) or fade
design: Free-text design notes: what the world on screen should look like, which
  objects or media to take cues from, mood, motifs. Claude reads this to choose
  and write scenes; it is not shown on any slide.

## SLIDE
layout: bullets               title | section | bullets | chart | timeline | compare | statement | quote | image
num: III.B                    optional section number, set in plum beside the title
kicker: Small line above the title
title: The slide's headline
body: A paragraph. Repeat body: for more paragraphs.
- A point (keep to five, each one line or two)
scene: poles                  which animated scene draws beside / behind the text
region: side                  optional: side | right | band | full (defaults suit each layout)
dark: yes                     optional: deep plum ground (title and section slides are dark by default)
notes: Speaker notes, shown with the N key. As long as you like.
```

Layout-specific fields:

| Layout | Fields |
|---|---|
| title | `kicker`, `title`, `subtitle`, `byline` |
| section | `num` (shown large), `title`, `kicker`, `body` |
| statement | `statement` (one big sentence), `source`, `body` |
| quote | `quote`, `attrib` |
| chart | `chart: unit=% \| caption=Source: ... \| 1956: 40 \| 1959: -47 \| ...` (label: value pairs; negatives hang below the line), plus `title`, `body`, points |
| timeline | `timeline: 1984 \| Divestiture takes effect` - one line per event, 3 to 7 events |
| compare | `left: Heading \| point; point; point` and `right: Heading \| point; point` |
| image | `image: images/file.jpg \| alt text (required) \| caption \| right` (or `left`) |

Inline emphasis: `*italic*`, `**bold**`.

## Built-in scenes

| Scene | What moves |
|---|---|
| `poles` | telephone poles receding, wires swaying; a lineman climbs the first pole, works at the top, climbs down |
| `exchange` | a central office with lines out to houses; calls light lines and send a dot along them |
| `switchboard` | a jack field; patch cords connect and release |
| `fiber` | strands thicken from thin slate copper to plum fiber, carrying more and more data packets |
| `network` | towers broadcasting signal arcs over a mesh; packets travel the links |
| `ledger` | a grid with a line chart drawing itself (uses the slide's chart data if any) |
| `bars` | automatic on chart slides: bars grow in and sway slightly, values labeled |
| `timeline` | automatic on timeline slides: the line draws, dots appear, the lineman walks to the end |
| `none` | nothing |

Deck-specific scenes go in the deck's `custom-scenes.js` (see SKILL.md).
