<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/header-dark.svg"><img src="docs/img/header-light.svg" alt="CharAI: draw any person as data, direct them with a script" width="1280"></picture>
</p>

<p align="center"><a href="#get-started-in-three-steps"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/btn-quick-start-dark.svg"><img src="docs/img/btn-quick-start-light.svg" alt="Quick start"></picture></a><a href="#gallery"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/btn-gallery-dark.svg"><img src="docs/img/btn-gallery-light.svg" alt="Gallery"></picture></a><a href="#evidence-in-short"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/btn-evidence-dark.svg"><img src="docs/img/btn-evidence-light.svg" alt="Evidence"></picture></a><a href="docs/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/btn-docs-dark.svg"><img src="docs/img/btn-docs-light.svg" alt="Docs"></picture></a><a href="SKILL.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/btn-agent-skill-dark.svg"><img src="docs/img/btn-agent-skill-light.svg" alt="Agent skill"></picture></a></p>

<p align="center">
  <a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/badge-apache-2-dark.svg"><img src="docs/img/badge-apache-2-light.svg" alt="Apache 2.0"></picture></a>
  <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/badge-side-view-dark.svg"><img src="docs/img/badge-side-view-light.svg" alt="Side view"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/badge-no-dependencies-dark.svg"><img src="docs/img/badge-no-dependencies-light.svg" alt="No dependencies"></picture>
</p>

# CharAI: 2D character animation engine and AI agent skill

CharAI is an open-source 2D character animation engine and agent skill (a Claude Code skill, usable by any agent that can read a skill file and run Node). It is for people and AI agents who want text to animation for human characters: the agent draws any human as a small data file (a skeletal rig skin, SVG paths), directs it with a short `.char` script, and CharAI supplies motion, physics, moods, lip sync and speech, two-character contact and props. Characters only, side view only. Every frame is a pure function of time (`seek(t)`), so any tool with a clock can drive it. No runtime dependencies: one script file, `dist/char.js`, and a `<char-stage>` web component. Export MP4, transparent WebM and ProRes, PNG sequence, or animated SVG. Scenery is not drawn; the host supplies it.

## Try it live

<a href="https://riponcm.github.io/CharAI/playground/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/playground-dark.webp">
    <img src="docs/img/playground-light.webp" width="100%" alt="The CharAI playground in use: the bird is chosen, named Kiwi, and made to hop, peck and fly by clicking buttons.">
  </picture>
</a>

**[Open the playground](https://riponcm.github.io/CharAI/playground/)**: nothing to install, it runs in your browser.

<sub>**Things to try:** choose `bird`, name it Kiwi, then click hop, peck and fly · add a second character and click hug, or pair a tiger with a deer and click chase · type in the script box and the film replays · misspell `walk` to see the checker's hint · pick a ready scene from "Start from a ready script" · click "Copy share link" to send your scene to someone.</sub>

## Get started in three steps

Needs Node 18 or newer. For pictures and video also Chrome or Edge, and ffmpeg for MP4.

**With Claude Code (the skill).** Only Claude models have been tried.

1. `git clone https://github.com/riponcm/CharAI .claude/skills/charai`
2. `cd .claude/skills/charai && npm install`
3. Ask Claude Code: "Use CharAI to draw a character, a tall grandmother with a silver bun and a green cardigan, and show me her cast sheet."

**By yourself, with the engine.**

1. `git clone https://github.com/riponcm/CharAI && cd CharAI && npm install`
2. `node tools/check.cjs examples/hello.char`
3. `node tools/render.cjs examples/hello.char hello.mp4` and watch eight seconds of a girl walking in and waving.

Your own page, a video editor, making a character, and what to do when a step fails: [`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md).

<table>
  <tr>
    <td align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/feature-any-body-from-numbers-dark.webp"><img src="docs/img/feature-any-body-from-numbers-light.webp" alt="Any body from numbers: six very different bodies jump for joy" width="280"></picture></td>
    <td align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/feature-physics-that-settles-dark.webp"><img src="docs/img/feature-physics-that-settles-light.webp" alt="Physics that settles: hair and scarf swing and settle after a stop" width="280"></picture></td>
    <td align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/feature-moods-change-the-walk-dark.webp"><img src="docs/img/feature-moods-change-the-walk-light.webp" alt="Moods change the walk: happy, sad and angry" width="280"></picture></td>
  </tr>
  <tr>
    <td align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/feature-speech-and-lip-sync-dark.webp"><img src="docs/img/feature-speech-and-lip-sync-light.webp" alt="Speech and lip sync: a close-up of a baker talking" width="280"></picture></td>
    <td align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/feature-characters-that-touch-dark.webp"><img src="docs/img/feature-characters-that-touch-light.webp" alt="Characters that touch: a hug" width="280"></picture></td>
    <td align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/feature-one-line-of-script-dark.webp"><img src="docs/img/feature-one-line-of-script-light.webp" alt="One line of script: the line is typed while the character does it" width="280"></picture></td>
  </tr>
</table>

## The .char script

A film is plain text. This one is complete:

```
film "Hello" 6s
actor Kai = skin kai at 160
0.0 Kai: walk(to=700), face(happy)
2.0 Kai: say("Nice to meet you.", for=2)
```

Each line is a time, an actor and calls such as `walk`, `face`, `say`, `hug`. More single-file examples: [`examples/`](examples/). Full syntax: [`docs/AUTHORING.md`](docs/AUTHORING.md).

## With and without CharAI

"Without" means an agent hand-codes each film; the measured baseline is the Lemo-Opuscar style-library workflow.

| | Without CharAI | With CharAI |
| --- | --- | --- |
| A character | re-coded inside every film | one skin file of 1.3 to 2.2 KB, reused unchanged |
| Two 30-second episodes, Claude Sonnet | 667,202 tokens, 74 minutes | 425,057 tokens, 25 minutes |
| Two 30-second episodes, Claude Opus | 532,368 tokens, 39 minutes | 477,333 tokens, 33 minutes |
| A new action | key poses inside the film's code | a 0.4 to 0.7 KB file, about 8,200 Sonnet tokens |
| On a smaller model | cost more than the larger model | the cheapest run of all |
| Changing one moment | regenerate; the rest may change | edit one script line and render again; only what follows from the edit changes |
| A scenery-rich one-off film (silhouette, Opus) | 318,987 tokens, 24.7 minutes, better-looking | 391,611 tokens, 35.7 minutes: CharAI lost |
| Views and 3D | anything the agent can code | side view only, no 3D |

Single runs; the baseline's setup and the engine's build cost are not counted. Full table, when to use it and when not: [`docs/COMPARISON.md`](docs/COMPARISON.md).

## Works with

- **Claude Code and Claude models.** Built with them (see the FAQ). Only Claude models have been tried; any agent that can read a skill file and run Node can use it.
- **Hosts.** Plain HTML pages: tested (`examples/host.html`, `examples/page.html`). Remotion, HyperFrames and GSAP: snippets in [`docs/HOSTS.md`](docs/HOSTS.md), not yet tested.
- **Style libraries** such as Lemo-Opuscar: meant as a character layer beside them. There is no integration code.
- **As an agent skill:** [`SKILL.md`](SKILL.md) sends the agent to one document for each of three jobs: draw a character ([`docs/CHARACTER.md`](docs/CHARACTER.md)), write a film ([`docs/AUTHORING.md`](docs/AUTHORING.md)), add an action ([`docs/ACTIONS.md`](docs/ACTIONS.md)).

## Evidence in short

Figures from [`docs/EVIDENCE.md`](docs/EVIDENCE.md); each case was run once.

- A character skin: 1.3 to 2.2 KB, about 41,800 tokens and about 40 s each (6 characters, Claude Sonnet).
- An action: about 8,200 tokens and 9 s each (36 actions, all passed the checker).
- A 20 s scene, two characters, moods, 3 own actions: 98,844 tokens, 2.4 minutes.
- Two 30 s episodes against the style-library workflow, both on Sonnet: 425,057 tokens against 667,202, 25 minutes against 74.
- **Where CharAI lost:** a 30 s silhouette film on Opus cost 391,611 tokens and 35.7 minutes against 318,987 and 24.7, and the other film looked better. Not re-run.

## Gallery

Click a preview for the MP4, or a name for its recipe and script. All clips on one page: [`gallery/index.html`](gallery/index.html).

<p align="center">
<a href="media/cast-lineup.mp4"><img src="media/cast-lineup.webp" alt="Six people in a line-up" width="32%"></a>
<a href="media/toddler-and-captain.mp4"><img src="media/toddler-and-captain.webp" alt="A toddler and a captain" width="32%"></a>
<a href="media/together.mp4"><img src="media/together.webp" alt="A hug, a handover, a scuffle" width="32%"></a>
<a href="media/talk-voice.mp4"><img src="media/talk-voice.webp" alt="A voiced talking scene" width="32%"></a>
<a href="media/gallery-moods.mp4"><img src="media/gallery-moods.webp" alt="One walk in four moods" width="32%"></a>
<a href="media/gallery-actions.mp4"><img src="media/gallery-actions.webp" alt="Ten actions on three bodies" width="32%"></a>
</p>

**From the experiments.** Made with an earlier engine, from the measured tests in the evidence page:

<p align="center">
<a href="media/kai-the-bridge.mp4"><img src="media/kai-the-bridge.webp" alt="Kai, episode 1, the bridge" width="32%"></a>
<a href="media/kai-the-cave.mp4"><img src="media/kai-the-cave.webp" alt="Kai, episode 2, the cave" width="32%"></a>
<a href="media/first-jump.mp4"><img src="media/first-jump.webp" alt="First Jump, a silhouette film" width="32%"></a>
</p>

- **Kai, the bridge:** Claude Sonnet, 203,205 tokens, 10.9 minutes.
- **Kai, the cave:** Claude Sonnet, 221,852 tokens, 13.9 minutes.
- **First Jump:** Claude Opus, 391,611 tokens, 35.7 minutes. CharAI lost this comparison on cost and looks, and it has not been re-run.

## Motion library

Thirty five-second clips, each with a short recipe and the complete script that made it: watch one, copy it, change a skin or a number, and check it. Click a preview for the MP4.

**Walking**

<table>
<tr><td align="center" width="25%"><a href="media/cases/stroll.mp4"><img src="media/cases/stroll.webp" alt="Relaxed stroll" width="100%"></a><br><a href="docs/cases/stroll.md"><b>Relaxed stroll</b></a></td><td align="center" width="25%"><a href="media/cases/hurry.mp4"><img src="media/cases/hurry.webp" alt="Hurrying, late" width="100%"></a><br><a href="docs/cases/hurry.md"><b>Hurrying, late</b></a></td><td align="center" width="25%"><a href="media/cases/trudge.mp4"><img src="media/cases/trudge.webp" alt="Tired trudge" width="100%"></a><br><a href="docs/cases/trudge.md"><b>Tired trudge</b></a></td><td align="center" width="25%"><a href="media/cases/carry.mp4"><img src="media/cases/carry.webp" alt="Carrying a heavy box" width="100%"></a><br><a href="docs/cases/carry.md"><b>Carrying a heavy box</b></a></td></tr>
</table>

**Hands**

<table>
<tr><td align="center" width="25%"><a href="media/cases/count.mp4"><img src="media/cases/count.webp" alt="Counting one, two, three" width="100%"></a><br><a href="docs/cases/count.md"><b>Counting one, two, three</b></a></td><td align="center" width="25%"><a href="media/cases/pinch.mp4"><img src="media/cases/pinch.webp" alt="Pinch and examine" width="100%"></a><br><a href="docs/cases/pinch.md"><b>Pinch and examine</b></a></td><td align="center" width="25%"><a href="media/cases/point-beckon.mp4"><img src="media/cases/point-beckon.webp" alt="Point, then beckon" width="100%"></a><br><a href="docs/cases/point-beckon.md"><b>Point, then beckon</b></a></td><td align="center" width="25%"><a href="media/cases/explain.mp4"><img src="media/cases/explain.webp" alt="Explaining with both hands" width="100%"></a><br><a href="docs/cases/explain.md"><b>Explaining with both hands</b></a></td></tr>
</table>

**Talking**

<table>
<tr><td align="center" width="25%"><a href="media/cases/calm.mp4"><img src="media/cases/calm.webp" alt="Calm explanation" width="100%"></a><br><a href="docs/cases/calm.md"><b>Calm explanation</b></a></td><td align="center" width="25%"><a href="media/cases/excited.mp4"><img src="media/cases/excited.webp" alt="Excited announcement" width="100%"></a><br><a href="docs/cases/excited.md"><b>Excited announcement</b></a></td><td align="center" width="25%"><a href="media/cases/whisper.mp4"><img src="media/cases/whisper.webp" alt="Whisper" width="100%"></a><br><a href="docs/cases/whisper.md"><b>Whisper</b></a></td><td align="center" width="25%"><a href="media/cases/disagree.mp4"><img src="media/cases/disagree.webp" alt="Disagreeing" width="100%"></a><br><a href="docs/cases/disagree.md"><b>Disagreeing</b></a></td></tr>
</table>

**Animals: four-legged**

<table>
<tr><td align="center" width="25%"><a href="media/cases/animal-dog-trot.mp4"><img src="media/cases/animal-dog-trot.webp" alt="Dog: walk, trot, sit" width="100%"></a><br><a href="docs/cases/animal-dog-trot.md"><b>Dog: walk, trot, sit</b></a></td><td align="center" width="25%"><a href="media/cases/animal-dog-bark.mp4"><img src="media/cases/animal-dog-bark.webp" alt="Dog: sniff, bark, lie down" width="100%"></a><br><a href="docs/cases/animal-dog-bark.md"><b>Dog: sniff, bark, lie down</b></a></td><td align="center" width="25%"><a href="media/cases/animal-cat-stretch.mp4"><img src="media/cases/animal-cat-stretch.webp" alt="Cat: walk, stretch, sit" width="100%"></a><br><a href="docs/cases/animal-cat-stretch.md"><b>Cat: walk, stretch, sit</b></a></td><td align="center" width="25%"><a href="media/cases/animal-tiger-stalk.mp4"><img src="media/cases/animal-tiger-stalk.webp" alt="Tiger: stalk, freeze, pounce" width="100%"></a><br><a href="docs/cases/animal-tiger-stalk.md"><b>Tiger: stalk, freeze, pounce</b></a></td></tr>
<tr><td align="center" width="25%"><a href="media/cases/animal-deer-graze.mp4"><img src="media/cases/animal-deer-graze.webp" alt="Deer: graze, startle, bound away" width="100%"></a><br><a href="docs/cases/animal-deer-graze.md"><b>Deer: graze, startle, bound away</b></a></td><td align="center" width="25%"><a href="media/cases/animal-lion-walk-roar.mp4"><img src="media/cases/animal-lion-walk-roar.webp" alt="Lion: walk in, roar, look around" width="100%"></a><br><a href="docs/cases/animal-lion-walk-roar.md"><b>Lion: walk in, roar, look around</b></a></td><td align="center" width="25%"><a href="media/cases/animal-zebra-trot.mp4"><img src="media/cases/animal-zebra-trot.webp" alt="Zebra: walk, trot, graze" width="100%"></a><br><a href="docs/cases/animal-zebra-trot.md"><b>Zebra: walk, trot, graze</b></a></td><td align="center" width="25%"><a href="media/cases/animal-camel-walk.mp4"><img src="media/cases/animal-camel-walk.webp" alt="Camel: pacing, then slow and stop" width="100%"></a><br><a href="docs/cases/animal-camel-walk.md"><b>Camel: pacing, then slow and stop</b></a></td></tr>
</table>

**Animals: other bodies**

<table>
<tr><td align="center" width="25%"><a href="media/cases/animal-bird-hop.mp4"><img src="media/cases/animal-bird-hop.webp" alt="Bird: hop, peck, flutter" width="100%"></a><br><a href="docs/cases/animal-bird-hop.md"><b>Bird: hop, peck, flutter</b></a></td><td align="center" width="25%"><a href="media/cases/animal-bird-flight.mp4"><img src="media/cases/animal-bird-flight.webp" alt="Eagle: take off, fly, glide, land" width="100%"></a><br><a href="docs/cases/animal-bird-flight.md"><b>Eagle: take off, fly, glide, land</b></a></td><td align="center" width="25%"><a href="media/cases/animal-snake-slither.mp4"><img src="media/cases/animal-snake-slither.webp" alt="Snake: slither, coil, rear, flick" width="100%"></a><br><a href="docs/cases/animal-snake-slither.md"><b>Snake: slither, coil, rear, flick</b></a></td><td align="center" width="25%"><a href="media/cases/animal-frog-hop.mp4"><img src="media/cases/animal-frog-hop.webp" alt="Frog: croak, two hops, a long leap" width="100%"></a><br><a href="docs/cases/animal-frog-hop.md"><b>Frog: croak, two hops, a long leap</b></a></td></tr>
<tr><td align="center" width="25%"><a href="media/cases/animal-elephant-walk.mp4"><img src="media/cases/animal-elephant-walk.webp" alt="Elephant: walk in, flap, trumpet" width="100%"></a><br><a href="docs/cases/animal-elephant-walk.md"><b>Elephant: walk in, flap, trumpet</b></a></td><td align="center" width="25%"><a href="media/cases/animal-monkey-play.mp4"><img src="media/cases/animal-monkey-play.webp" alt="Monkey: lope in, sit, scratch, pick up, stand" width="100%"></a><br><a href="docs/cases/animal-monkey-play.md"><b>Monkey: lope in, sit, scratch, pick up, stand</b></a></td></tr>
</table>

**Animals: encounters**

<table>
<tr><td align="center" width="25%"><a href="media/cases/animal-tiger-deer-chase.mp4"><img src="media/cases/animal-tiger-deer-chase.webp" alt="Tiger and deer: stalk, startle, chase" width="100%"></a><br><a href="docs/cases/animal-tiger-deer-chase.md"><b>Tiger and deer: stalk, startle, chase</b></a></td><td align="center" width="25%"><a href="media/cases/animal-snake-frog.mp4"><img src="media/cases/animal-snake-frog.webp" alt="Snake and frog: the strike that misses" width="100%"></a><br><a href="docs/cases/animal-snake-frog.md"><b>Snake and frog: the strike that misses</b></a></td><td align="center" width="25%"><a href="media/cases/animal-lion-elephant.mp4"><img src="media/cases/animal-lion-elephant.webp" alt="Lion and elephant: a standoff" width="100%"></a><br><a href="docs/cases/animal-lion-elephant.md"><b>Lion and elephant: a standoff</b></a></td><td align="center" width="25%"><a href="media/cases/animal-dog-child.mp4"><img src="media/cases/animal-dog-child.webp" alt="A dog and a child" width="100%"></a><br><a href="docs/cases/animal-dog-child.md"><b>A dog and a child</b></a></td></tr>
</table>

All thirty are also on [`gallery/cases.html`](gallery/cases.html), with copy buttons for the script and for a ready prompt for your agent. The index with the notes, films and open faults is [`docs/cases/README.md`](docs/cases/README.md).

What the library added, with the exact call:

- **Walk styles:** `walk(to=2200, gait=stroll)`; also `hurry`, `trudge`, `carry`; per call `cadence=0.7, lean=-6`.
- **Finger poses:** `count(n=3)`, `pointbeckon(times=2)`, `pluck(ahead=1.3, up=-0.9)` then `examine(for=1.3)`.
- **Speaking styles:** `say("Psst.", for=2.8, style=whisper)`; also `calm`, `excited`, `firm`.
- **Animals:** `puppet Rex = dog at 300`, then `Rex: trot(to=900)` and `Rex: sit(wag=1)`; the same puppet line works for `cat`, `tiger` (`Tig: pounce(to=780)`), `deer` (`Doe: bound(to=1450)`), `lion` (`Leo: roar()`), `zebra` (`Zed: trot(to=300)`), `camel` (`Cam: trot(to=1800, speed=540)`, a pace), `snake` (`Sable: coil()`), `frog` (`Fern: leap(to=785)`), `elephant` (`Tembo: trumpet()`), `monkey` (`Miko: pickup(for=1.5)`) and `eagle` (`Aru: fly(to=560, height=220, speed=380)`). The states are in `docs/ANIMALS.md`, `docs/ANIMALS-OTHER.md` and `docs/ANIMALS-MORE.md`.

## Character library

Every character in CharAI is here to reuse: 20 people and 15 animals, free under Apache 2.0. Click a picture for its file, a name for its catalogue entry.

<!-- characters:grid -->
<table>
<tr><td align="center" width="20%"><a href="skins/mannequin.js"><img src="docs/img/characters/mannequin.png" width="100%" alt="mannequin"></a><br><a href="docs/CHARACTERS.md#mannequin">mannequin</a></td><td align="center" width="20%"><a href="skins/tess.js"><img src="docs/img/characters/tess.png" width="100%" alt="tess"></a><br><a href="docs/CHARACTERS.md#tess">tess</a></td><td align="center" width="20%"><a href="skins/kai.js"><img src="docs/img/characters/kai.png" width="100%" alt="kai"></a><br><a href="docs/CHARACTERS.md#kai">kai</a></td><td align="center" width="20%"><a href="skins/ren.js"><img src="docs/img/characters/ren.png" width="100%" alt="ren"></a><br><a href="docs/CHARACTERS.md#ren">ren</a></td><td align="center" width="20%"><a href="skins/tot.js"><img src="docs/img/characters/tot.png" width="100%" alt="tot"></a><br><a href="docs/CHARACTERS.md#tot">tot</a></td></tr>
<tr><td align="center" width="20%"><a href="skins/toddler.js"><img src="docs/img/characters/toddler.png" width="100%" alt="toddler"></a><br><a href="docs/CHARACTERS.md#toddler">toddler</a></td><td align="center" width="20%"><a href="skins/teen.js"><img src="docs/img/characters/teen.png" width="100%" alt="teen"></a><br><a href="docs/CHARACTERS.md#teen">teen</a></td><td align="center" width="20%"><a href="skins/nora.js"><img src="docs/img/characters/nora.png" width="100%" alt="nora"></a><br><a href="docs/CHARACTERS.md#nora">nora</a></td><td align="center" width="20%"><a href="skins/skye.js"><img src="docs/img/characters/skye.png" width="100%" alt="skye"></a><br><a href="docs/CHARACTERS.md#skye">skye</a></td><td align="center" width="20%"><a href="skins/vera.js"><img src="docs/img/characters/vera.png" width="100%" alt="vera"></a><br><a href="docs/CHARACTERS.md#vera">vera</a></td></tr>
<tr><td align="center" width="20%"><a href="skins/tallwoman.js"><img src="docs/img/characters/tallwoman.png" width="100%" alt="tallwoman"></a><br><a href="docs/CHARACTERS.md#tallwoman">tallwoman</a></td><td align="center" width="20%"><a href="skins/athlete.js"><img src="docs/img/characters/athlete.png" width="100%" alt="athlete"></a><br><a href="docs/CHARACTERS.md#athlete">athlete</a></td><td align="center" width="20%"><a href="skins/titan.js"><img src="docs/img/characters/titan.png" width="100%" alt="titan"></a><br><a href="docs/CHARACTERS.md#titan">titan</a></td><td align="center" width="20%"><a href="skins/baker.js"><img src="docs/img/characters/baker.png" width="100%" alt="baker"></a><br><a href="docs/CHARACTERS.md#baker">baker</a></td><td align="center" width="20%"><a href="skins/bigman.js"><img src="docs/img/characters/bigman.png" width="100%" alt="bigman"></a><br><a href="docs/CHARACTERS.md#bigman">bigman</a></td></tr>
<tr><td align="center" width="20%"><a href="skins/captain.js"><img src="docs/img/characters/captain.png" width="100%" alt="captain"></a><br><a href="docs/CHARACTERS.md#captain">captain</a></td><td align="center" width="20%"><a href="skins/duchess.js"><img src="docs/img/characters/duchess.png" width="100%" alt="duchess"></a><br><a href="docs/CHARACTERS.md#duchess">duchess</a></td><td align="center" width="20%"><a href="skins/gramps.js"><img src="docs/img/characters/gramps.png" width="100%" alt="gramps"></a><br><a href="docs/CHARACTERS.md#gramps">gramps</a></td><td align="center" width="20%"><a href="skins/gran.js"><img src="docs/img/characters/gran.png" width="100%" alt="gran"></a><br><a href="docs/CHARACTERS.md#gran">gran</a></td><td align="center" width="20%"><a href="skins/oldman.js"><img src="docs/img/characters/oldman.png" width="100%" alt="oldman"></a><br><a href="docs/CHARACTERS.md#oldman">oldman</a></td></tr>
<tr><td align="center" width="20%"><a href="extras/puppets/dog.js"><img src="docs/img/characters/dog.png" width="100%" alt="dog"></a><br><a href="docs/CHARACTERS.md#dog">dog</a></td><td align="center" width="20%"><a href="extras/puppets/cat.js"><img src="docs/img/characters/cat.png" width="100%" alt="cat"></a><br><a href="docs/CHARACTERS.md#cat">cat</a></td><td align="center" width="20%"><a href="extras/puppets/tiger.js"><img src="docs/img/characters/tiger.png" width="100%" alt="tiger"></a><br><a href="docs/CHARACTERS.md#tiger">tiger</a></td><td align="center" width="20%"><a href="extras/puppets/lion.js"><img src="docs/img/characters/lion.png" width="100%" alt="lion"></a><br><a href="docs/CHARACTERS.md#lion">lion</a></td><td align="center" width="20%"><a href="extras/puppets/deer.js"><img src="docs/img/characters/deer.png" width="100%" alt="deer"></a><br><a href="docs/CHARACTERS.md#deer">deer</a></td></tr>
<tr><td align="center" width="20%"><a href="extras/puppets/zebra.js"><img src="docs/img/characters/zebra.png" width="100%" alt="zebra"></a><br><a href="docs/CHARACTERS.md#zebra">zebra</a></td><td align="center" width="20%"><a href="extras/puppets/camel.js"><img src="docs/img/characters/camel.png" width="100%" alt="camel"></a><br><a href="docs/CHARACTERS.md#camel">camel</a></td><td align="center" width="20%"><a href="extras/puppets/elephant.js"><img src="docs/img/characters/elephant.png" width="100%" alt="elephant"></a><br><a href="docs/CHARACTERS.md#elephant">elephant</a></td><td align="center" width="20%"><a href="extras/puppets/bear.js"><img src="docs/img/characters/bear.png" width="100%" alt="bear"></a><br><a href="docs/CHARACTERS.md#bear">bear</a></td><td align="center" width="20%"><a href="extras/puppets/lamb.js"><img src="docs/img/characters/lamb.png" width="100%" alt="lamb"></a><br><a href="docs/CHARACTERS.md#lamb">lamb</a></td></tr>
<tr><td align="center" width="20%"><a href="extras/puppets/bird.js"><img src="docs/img/characters/bird.png" width="100%" alt="bird"></a><br><a href="docs/CHARACTERS.md#bird">bird</a></td><td align="center" width="20%"><a href="extras/puppets/snake.js"><img src="docs/img/characters/snake.png" width="100%" alt="snake"></a><br><a href="docs/CHARACTERS.md#snake">snake</a></td><td align="center" width="20%"><a href="extras/puppets/frog.js"><img src="docs/img/characters/frog.png" width="100%" alt="frog"></a><br><a href="docs/CHARACTERS.md#frog">frog</a></td><td align="center" width="20%"><a href="extras/puppets/monkey.js"><img src="docs/img/characters/monkey.png" width="100%" alt="monkey"></a><br><a href="docs/CHARACTERS.md#monkey">monkey</a></td><td align="center" width="20%"><a href="extras/puppets/eagle.js"><img src="docs/img/characters/eagle.png" width="100%" alt="eagle"></a><br><a href="docs/CHARACTERS.md#eagle">eagle</a></td></tr>
</table>
<!-- /characters:grid -->

Use one by name in any film (`actor Baker = skin baker at 500`, `puppet Rex = dog at 300`), or customise it: [`gallery/characters.html`](gallery/characters.html) has a copy button for the script line and one for a ready prompt for your AI agent, and [`docs/CHARACTERS.md`](docs/CHARACTERS.md) has the catalogue and six tested recipes (recolour, body, clothes and hair, markings). You can still draw your own.

## FAQ

**What is CharAI?**
CharAI is an open-source 2D character animation engine and agent skill. An AI agent or a person draws any human as a small skin data file and directs it with a short `.char` script; the engine supplies skeleton, motion, physics, moods, lip sync, two-character contact and props.

**How do I animate a character with Claude Code?**
Put this repository in `.claude/skills/charai/` and ask Claude Code to draw a character or write a film. It reads `SKILL.md`, follows the document for the job, then loops: write, run the check (`node tools/check.cjs films/x`), look at the picture, fix.

**Does it work with HyperFrames, Remotion or GSAP?**
The frame is a pure function of time (`seek(t)`), the contract those timelines use, and `docs/HOSTS.md` has a snippet for each. Those three snippets are untested; HyperFrames is "snippet provided, not yet tested". Two plain-HTML host examples in `examples/` are tested.

**How does it compare with Lemo-Opuscar?**
Lemo-Opuscar is a style library for code-made films. On two 30 s episodes on Sonnet, CharAI used 425,057 tokens against 667,202; on a 30 s silhouette film on Opus it lost, at 391,611 against 318,987, and looked worse. These are single runs, and CharAI is meant to complement style libraries as their character layer.

**Why use CharAI when new models can animate freehand?**
Code-made animation by frontier models is improving fast, but those films are generated from scratch each time, so the cost is paid again for every film and every change, and characters are re-drawn each time. CharAI does the repeated part once, which is what the table above measures. It has been tried only with the Claude models named in the evidence page and has not been compared with any unreleased or newer model (see `docs/COMPARISON.md`, November 2026).

**Which models built it?**
It was built with Claude Code. Claude Fable 5.2 was architect and reviewer, Claude Opus 5.5 wrote the engine code, and Claude Sonnet wrote characters, actions, scenes, tools and packaging from the documents alone. Only Claude models have been tried.

**What does it cost in tokens?**
Claude Sonnet wrote a character in about 41,800 tokens, an action in about 8,200, and a 20 s two-character scene in 98,844. Each figure is one run; see `docs/EVIDENCE.md`.

**What can't it do?**
Side view only (no three-quarter or front view), flat cartoon styles, no scenery, no 3D, simple hands, and spring physics for hair and cloth rather than simulation. Lip sync matches the speech but is not polished. Known faults are in `docs/KNOWN-ISSUES.md`.

**Does it need an artist or motion capture?**
No. The agent writes a skin as numbers plus a few SVG paths, and motion comes from the engine's actions, which are a few key poses each. There is a library of 35 example characters (20 people and 15 animals), free to reuse and customise under Apache 2.0 (`docs/CHARACTERS.md`), and you can still draw your own.

**What licence is it under?**
Apache License 2.0; see `LICENSE` and `NOTICE`. It has no runtime dependencies.

**How do I add a new action?**
Write a small file of key poses in body terms, register it in `CharActions`, and check it with `node tools/actioncheck.cjs actions/x.js`. See it with `node tools/action.cjs x out.png`. The format is in `docs/ACTIONS.md`.

## Limits and status

Known faults: [`docs/KNOWN-ISSUES.md`](docs/KNOWN-ISSUES.md). Agents wrote all of the code; no person has reviewed it line by line yet. Next: three-quarter and front views.

## Contribute

Draw a character, add an action, write an example film, fix a known issue, or try a host. Start with [`CONTRIBUTING.md`](CONTRIBUTING.md); share what you make in [Discussions](https://github.com/riponcm/CharAI/discussions).

<p align="center">
  <a href="CONTRIBUTING.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/contribute-dark.webp"><img src="docs/img/contribute-light.webp" alt="Make CharAI better: draw a character, add an action, write an example film, fix a known issue" width="1280"></picture></a>
</p>

Licence: Apache 2.0, [`LICENSE`](LICENSE), [`NOTICE`](NOTICE).
