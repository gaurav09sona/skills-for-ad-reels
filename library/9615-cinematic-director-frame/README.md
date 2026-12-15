# Cinematic Director Frame

[简体中文](README.zh-CN.md) | English

Generate one original **2.35:1 cinematic film frame** from a scene or story beat. The skill translates a named director into controllable visual grammar—composition, lens, camera position, blocking, motivated light, color distribution, texture, and emotional behavior—without copying a recognizable film frame.

![Wes Anderson grammar reference](assets/reference-frames/wes-anderson.png)

## Features

- Exact 2.35:1 output with a crop-safe post-processing script.
- Strong auteur translation across seven visual axes, not only color grading.
- Director-compatible composition geometry: symmetry, golden section, layered depth, frame-within-frame, negative space, and more.
- Recognizable palette recipes with dominant, supporting, accent, neutral, and exposure logic.
- Director-specific lens ladders with 17 exact focal-length anchors from 18mm to 180mm.
- Precision production design covering architecture, surfaces, wardrobe, hero prop, atmosphere, and controlled wear.
- Originality safeguards against recognizable actors, sets, costumes, characters, and copied shots.
- Twenty-four bundled reference frames across two narrative tests for direct visual comparison.

## Included Director Grammars

Hirokazu Kore-eda · Wong Kar-wai · Yasujirō Ozu · Edward Yang · Hou Hsiao-hsien · Park Chan-wook · Stanley Kubrick · David Fincher · Wes Anderson · Christopher Nolan · Denis Villeneuve · Sofia Coppola · Akira Kurosawa · Andrei Tarkovsky · Ingmar Bergman · Federico Fellini · Alfred Hitchcock · Sergio Leone · Agnès Varda · Chantal Akerman · Bong Joon-ho · Pedro Almodóvar · Terrence Malick · Zhang Yimou

## Install

### Install directly in Codex (recommended)

Open a Codex task and send this message:

```text
Use $skill-installer to install this skill from:
https://github.com/zhu930824/cinematic-director-frame
```

Codex will download the repository into `$CODEX_HOME/skills/cinematic-director-frame`. The skill becomes available on your next turn. You can then invoke it with:

```text
Use $cinematic-director-frame to generate a Wes Anderson visual-grammar film frame:
one person waiting alone at a railway station.
```

If an older copy is already installed, remove or rename the existing `cinematic-director-frame` skill directory before installing again; the installer does not overwrite an existing skill directory.

### Manual installation

#### PowerShell

```powershell
git clone https://github.com/zhu930824/cinematic-director-frame.git "$env:USERPROFILE\.codex\skills\cinematic-director-frame"
```

#### macOS / Linux

```bash
git clone https://github.com/zhu930824/cinematic-director-frame.git "${CODEX_HOME:-$HOME/.codex}/skills/cinematic-director-frame"
```

If the skill does not appear immediately, use it on your next turn or open a new Codex task after installation.

## Usage

Invoke the skill explicitly with `$cinematic-director-frame`, then provide a director grammar and one visible dramatic instant.

### Basic frame

```text
Use $cinematic-director-frame to generate a Wes Anderson visual-grammar film frame:
one person waiting alone at a railway station.
```

### Strong director language

```text
Use $cinematic-director-frame at 90/100 director-language strength:
2 a.m. in a convenience store, two people who just broke up see each other through freezer glass.
Use Wong Kar-wai visual grammar.
```

### Director-compatible composition

```text
Use $cinematic-director-frame to create a Hirokazu Kore-eda visual-grammar frame:
during the rainy-season evening, a father quietly repairs his daughter's broken umbrella in the kitchen.
Choose the composition geometry that best fits the director and keep the result exactly 2.35:1.
```

### Exact lens and material design

```text
Use $cinematic-director-frame with Bong Joon-ho visual grammar:
a delivery worker waits in the service corridor of a luxury apartment building after the elevator stops.
Use one exact lens from the director lens ladder, layered vertical class geometry,
and specify architecture, surface wear, wardrobe fabric, hero prop, and motivated practical light.
```

### Split two influences

```text
Use $cinematic-director-frame with Edward Yang controlling composition, lens, and blocking,
and Wong Kar-wai controlling only night color and capture texture:
the last passenger waits beside a closed ticket window.
```

### Let the skill choose

```text
Use $cinematic-director-frame to choose a suitable director grammar for this scene:
at dawn, a nurse returns to an empty apartment and finds yesterday's breakfast untouched.
Explain the choice in the shot card.
```

## Output

Each run returns:

1. one generated cinematic frame;
2. a shot card describing translation strength, composition, palette, lens, camera, light, texture, and ratio;
3. the final five-paragraph image-generation prompt;
4. a short reading of the visible dramatic instant.

## Reference Gallery

The gallery covers all 24 supported director grammars. The first 12 frames use the original railway-station test; the 12 later-added directors use a new shared scene: at dawn after a town festival, a lone street cleaner pauses in an empty square as wind lifts rows of white paper lanterns and leaves one red lantern at their feet.

### Original railway-station test

| | |
|---|---|
| **Hirokazu Kore-eda**<br>![Hirokazu Kore-eda](assets/reference-frames/hirokazu-koreeda.png) | **Wong Kar-wai**<br>![Wong Kar-wai](assets/reference-frames/wong-kar-wai.png) |
| **Yasujirō Ozu**<br>![Yasujirō Ozu](assets/reference-frames/yasujiro-ozu.png) | **Edward Yang**<br>![Edward Yang](assets/reference-frames/edward-yang.png) |
| **Hou Hsiao-hsien**<br>![Hou Hsiao-hsien](assets/reference-frames/hou-hsiao-hsien.png) | **Park Chan-wook**<br>![Park Chan-wook](assets/reference-frames/park-chan-wook.png) |
| **Stanley Kubrick**<br>![Stanley Kubrick](assets/reference-frames/stanley-kubrick.png) | **David Fincher**<br>![David Fincher](assets/reference-frames/david-fincher.png) |
| **Wes Anderson**<br>![Wes Anderson](assets/reference-frames/wes-anderson.png) | **Christopher Nolan**<br>![Christopher Nolan](assets/reference-frames/christopher-nolan.png) |
| **Denis Villeneuve**<br>![Denis Villeneuve](assets/reference-frames/denis-villeneuve.png) | **Sofia Coppola**<br>![Sofia Coppola](assets/reference-frames/sofia-coppola.png) |

### New post-festival square test

| | |
|---|---|
| **Akira Kurosawa**<br>![Akira Kurosawa](assets/reference-frames/akira-kurosawa.png) | **Andrei Tarkovsky**<br>![Andrei Tarkovsky](assets/reference-frames/andrei-tarkovsky.png) |
| **Ingmar Bergman**<br>![Ingmar Bergman](assets/reference-frames/ingmar-bergman.png) | **Federico Fellini**<br>![Federico Fellini](assets/reference-frames/federico-fellini.png) |
| **Alfred Hitchcock**<br>![Alfred Hitchcock](assets/reference-frames/alfred-hitchcock.png) | **Sergio Leone**<br>![Sergio Leone](assets/reference-frames/sergio-leone.png) |
| **Agnès Varda**<br>![Agnès Varda](assets/reference-frames/agnes-varda.png) | **Chantal Akerman**<br>![Chantal Akerman](assets/reference-frames/chantal-akerman.png) |
| **Bong Joon-ho**<br>![Bong Joon-ho](assets/reference-frames/bong-joon-ho.png) | **Pedro Almodóvar**<br>![Pedro Almodóvar](assets/reference-frames/pedro-almodovar.png) |
| **Terrence Malick**<br>![Terrence Malick](assets/reference-frames/terrence-malick.png) | **Zhang Yimou**<br>![Zhang Yimou](assets/reference-frames/zhang-yimou.png) |

These are original generated benchmarks. Use them to compare visual grammar, not as frames to reproduce.

## Repository Structure

```text
cinematic-director-frame/
├── SKILL.md
├── agents/openai.yaml
├── assets/reference-frames/
├── references/
│   ├── composition-geometry.md
│   ├── director-color-signatures.md
│   ├── director-grammars.md
│   ├── lens-optics-and-focus.md
│   ├── production-design-and-texture.md
│   ├── reference-gallery.md
│   └── style-amplification.md
└── scripts/crop_to_scope.py
```

## 作者与社交媒体

作者：深海

- 小红书：[**K同学**](https://www.xiaohongshu.com/user/profile/5f83eaa5000000000100457b)
- 抖音：[**Kismet**](https://www.douyin.com/user/MS4wLjABAAAAlna6iIIWJPHlo_9m0O0xwXwMkRuFT5DhVd7aixyTSxc)
- [X（Twitter）@mylittlecoka](https://x.com/mylittlecoka)
- 微信公众号：**LatentSpace成长小站**

<p align="center">
  <img src="assets/doc/latentspace-wechat-qrcode.png" width="640" alt="微信公众号 LatentSpace成长小站二维码" />
</p>

