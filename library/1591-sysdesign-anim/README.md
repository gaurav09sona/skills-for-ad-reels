# KodeKloud Animation Library

Animated, narrated **system-design explainer videos** in a KodeKloud-inspired style:
neon line-art icons on a near-black canvas, hand-lettered titles, and packets travelling
along thin arrows, with an AI voiceover timed to the animation. Built on
[Manim Community Edition](https://www.manim.community/).

It is also a **Claude Code skill** (`sysdesign-anim`). Drop it into `~/.claude/skills/` and
ask Claude to "animate how caching works" and it will script, animate, render and check
the video for you.

![Preview: a frame from the narrated load-balancing example](docs/preview.png)

> Personal learning project. Not affiliated with or endorsed by KodeKloud. It imitates a
> general visual and teaching *style*; it contains no KodeKloud assets, logos or course content.

## What's inside

| Path | What it is |
|---|---|
| `sdanim/` | The Python library: theme, ~30 line-art icons, connectors and packet animations, layouts, a base scene, narration |
| `sdanim/voice.py` | `NarratedScene` + `with self.say("..."):` for a voiceover synced to the animation (Microsoft Edge neural voices, word-level bookmarks) |
| `sdanim/pronounce.py` | Makes the voice say tech words right: API → "A P I", QR → "Q R", k8s → "Kubernetes", 50ms → "50 milliseconds" |
| `references/teaching.md` | Lesson shapes, script critique, visual experiments and topic-specific questions |
| `sdanim/experiment.py` | Changing values, event rows and a reproducible cache simulation |
| `references/style-guide.md` | The visual language: palette roles, typography, motion, pacing |
| `references/api.md` | Every helper with its signature |
| `references/recipes.md` | Visual storyboards for about 15 system-design topics |
| `examples/` | Complete scenes: load balancing (silent + narrated), cache-aside, read replicas, icon gallery |
| `SKILL.md` | Instructions Claude follows when used as a skill |

![Icon gallery](docs/icon_gallery.png)

## Setup

Requires Python 3.10+ and [ffmpeg](https://ffmpeg.org/) on your PATH. No LaTeX needed.

```bash
git clone https://github.com/AndrewW-coder/kodekloud-animation-library.git
cd kodekloud-animation-library
python -m venv .venv
.venv/Scripts/pip install -e ".[voice]"      # macOS/Linux: .venv/bin/pip
```

To use it as a Claude Code skill, clone it into your skills folder instead:

```bash
git clone https://github.com/AndrewW-coder/kodekloud-animation-library.git ~/.claude/skills/sysdesign-anim
```

## Start with a question

How many database reads do ten visits need? Run the narrated cache lesson to
compare ten visits to one photo with visits to ten different photos. Both runs
start empty. Then watch a cached like count fall behind the database.

```bash
.venv/Scripts/manim -ql examples/cache_aside_narrated.py CacheExperiment
```

Use [the cache lesson](examples/cache_aside_narrated.py) as a template for
controlled comparisons. For a failure investigation, see [the missing like](examples/read_replicas.py).
For a design trade-off, see [equal turns with unequal jobs](examples/load_balancer_narrated.py).

## Render an example

```bash
.venv/Scripts/manim -pql examples/load_balancer_narrated.py LoadBalancingNarrated   # 480p draft
.venv/Scripts/manim -pqh examples/load_balancer_narrated.py LoadBalancingNarrated   # 1080p
SDANIM_TTS=silent .venv/Scripts/manim -pql ...                                       # no audio, offline draft
```

## Write your own

```python
from manim import *
from sdanim import *

class CacheAside(NarratedScene):
    def construct(self):
        app, cache, db = Node("server", "App"), Node("cache", "Cache"), Node("database", "Database")
        tiers(app, [cache, db])
        to_cache, to_db = Connector(app, cache), Connector(app, db)

        with self.say("Your app checks the cache first. <bookmark mark='miss'/>On a miss, it asks the database."):
            self.show_title("Cache-aside")
            self.play(draw_all(app, cache, db, to_cache, to_db))
            self.play(send_packet(to_cache))
            self.wait_until_bookmark("miss")      # starts exactly on the word "On"
            self.play(send_packet(to_db))
```

Voice engines (`SDANIM_TTS`): `edge` (default; natural, needs internet), `gtts`, `pyttsx3`
(offline), `silent`. With `edge` and `gtts`, narration text is sent to Microsoft's or
Google's speech service.

## Licenses

- Code: [MIT](LICENSE).
- Fonts in `sdanim/fonts/`: Permanent Marker ([Apache 2.0](sdanim/fonts/PermanentMarker-LICENSE.txt)) and
  Caveat ([SIL Open Font License 1.1](sdanim/fonts/Caveat-OFL.txt)), from Google Fonts.
