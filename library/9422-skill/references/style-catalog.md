# Style and typography catalog

The style ID controls the Remotion frame, image-generation prompt, palette, layout family, and font stacks. Generated images contain no text. Remotion renders every title and caption.

## Presets

| ID | Character | Layout | Heading font stack | Caption font stack | Good for |
|---|---|---|---|---|---|
| `warm-editorial` | warm paper, charcoal ink, restrained coral | editorial opener: large serif headline, generous art field, calm lower caption | Noto Serif SC, Source Han Serif SC, SimSun | Noto Sans SC, Microsoft YaHei | finance, habits, psychology |
| `modern-grid` | clean cream grid, black ink, cobalt accents | grid spotlight: top thesis, centered framed art card, bottom subtitle | DengXian, Noto Sans SC | Noto Sans SC, Microsoft YaHei | business, technology, systems |
| `notebook` | ruled paper, pen sketches, tape details | notebook diary: taped sketchbook page, casual handwritten heading, sticky-note caption | ZCOOL KuaiLe, KaiTi | Noto Sans SC, Microsoft YaHei | study, personal growth, tutorials |
| `ink-poster` | bold black brush shapes, vermilion seals | ink poster: oversized title, red number block, dense hero image, dark caption strip | Ma Shan Zheng, STKaiti, KaiTi | Noto Sans SC, Microsoft YaHei | culture, opinion, strong hooks |
| `watercolor-storybook` | soft watercolor washes and pencil | storybook plate: centered title, rounded picture plate, quiet inline caption | ZCOOL XiaoWei, Noto Serif SC | Noto Sans SC, Microsoft YaHei | history, nature, emotional stories |
| `calligraphy-scroll` | rice paper, ink wash, red seal accents | scroll centerpiece: centered title, hanging artwork, bottom subtitle, seal accent | Liu Jian Mao Cao, Long Cang, STKaiti | Noto Serif SC, SimSun | poetry, philosophy, traditional culture |
| `retro-newspaper` | aged newsprint, halftone, red markup | newspaper poster: centered masthead, large image block, bottom subtitle strip | Noto Serif SC, SimSun | Noto Sans SC, Microsoft YaHei | history, media, case studies |
| `chalk-classroom` | dark slate, chalk lines, dusty color | chalk lesson: board headline, full teaching diagram, high-contrast chalk caption | ZCOOL KuaiLe, Microsoft YaHei | Noto Sans SC, Microsoft YaHei | science and step-by-step lessons |
| `technical-blueprint` | blue graph paper, white pencil, orange marker | blueprint callout: blueprint grid, upper thesis, framed annotated diagram | Noto Sans SC, DengXian | Noto Sans SC, Microsoft YaHei | engineering, mechanisms, workflows |
| `playful-sticker` | bright paper cutouts and marker outlines | sticker stage: bordered title card, bold central sticker art, short paper label | ZCOOL KuaiLe, YouYuan | Noto Sans SC, Microsoft YaHei | children, light science, social shorts |

## Automatic selection

Use `warm-editorial` unless the topic strongly signals another preset:

- traditional culture, poetry, classics → `calligraphy-scroll` or `ink-poster`;
- hard science taught simply → `chalk-classroom`;
- engineering, software architecture, workflows → `technical-blueprint`;
- history, events, media analysis → `retro-newspaper`;
- children, playful facts, casual social content → `playful-sticker`;
- nature or emotional narrative → `watercolor-storybook`;
- study habits or journaling → `notebook`;
- business and product topics → `modern-grid`.

If two fit, choose the one that improves comprehension, not decoration.

## Font rules

- Decorative handwriting and calligraphy are for short headings only. Never use them for multi-line captions.
- Keep at least one fallback likely to exist on Windows, macOS, and Linux. The template adds `sans-serif` or `serif` last.
- Prefer openly licensed families such as Noto/Source Han, Ma Shan Zheng, Long Cang, Liu Jian Mao Cao, and ZCOOL. Download them from their official repositories or Google Fonts when redistribution is required.
- Do not copy fonts from a user's operating system into a shared skill. Do not package proprietary fonts such as Microsoft YaHei, SimSun, KaiTi, YouYuan, or DengXian.
- For reproducible offline delivery, place an OFL-licensed `.ttf`/`.otf` in `public/fonts/`, add a top-level `@font-face`, and record its license in the project README.
- If a decorative heading font is missing, fall back to Noto Serif SC for literary styles or Noto Sans SC for technical styles.

## Typography moods

When the user asks for more font variety, choose one of these moods and set `style.headingFont` and `style.bodyFont` in the plan. Keep body/caption fonts plain and readable.

| Mood | Heading font direction | Body font direction | Use for |
|---|---|---|---|
| `serif-editorial` | Noto Serif SC, Source Han Serif SC | Noto Sans SC | calm knowledge, finance, habits |
| `humanist-sans` | Noto Sans SC, Source Han Sans SC, DengXian | Noto Sans SC | business, product, systems |
| `handwritten-note` | ZCOOL KuaiLe, KaiTi | Noto Sans SC | learning notes, creator journals |
| `brush-poster` | Ma Shan Zheng, STKaiti | Noto Sans SC | strong hooks, opinions, culture |
| `soft-literary` | ZCOOL XiaoWei, Noto Serif SC | Noto Sans SC | emotional stories, history |
| `calligraphy-title` | Liu Jian Mao Cao, Long Cang | Noto Serif SC | classical ideas, philosophy |
| `newspaper-serif` | Noto Serif SC, SimSun | Noto Sans SC | reports, cases, media topics |
| `chalk-marker` | ZCOOL KuaiLe, Microsoft YaHei | Noto Sans SC | classroom teaching |
| `technical-grotesk` | Noto Sans SC, DengXian | Noto Sans SC | engineering, workflow, analysis |
| `rounded-playful` | ZCOOL KuaiLe, YouYuan | Noto Sans SC | light social shorts |

## Layout rules

- Treat layout as information design, not decoration. Pick the preset that best clarifies the scene's idea.
- Do not force long headlines into narrow rails. If a heading wraps more than three lines, shorten the headline or use `editorial-opener`, `storybook-plate`, or `chalk-lesson`.
- Avoid left-right split defaults. Prefer a top title, centered image, and bottom subtitle flow. Side notes are allowed only when the user explicitly asks for split-screen or magazine-sidebar layouts.
- Keep generated images text-free. All titles, numbers, callouts, and captions must be rendered by Remotion.
- Use one dominant focal image per scene. Add frames, rules, seals, and notes only to support that focal image.

## Motion presets

Each visual style has a default motion preset. Override with `motion.id` only when the user explicitly asks for a different motion mood.

| Style ID | Default motion | Motion feel |
|---|---|---|
| `warm-editorial` | `editorial-drift` | calm paper drift and soft camera push |
| `modern-grid` | `grid-scan` | centered grid card, scan line, top thesis entrance |
| `notebook` | `notebook-flip` | page lift, casual note movement |
| `ink-poster` | `poster-snap` | fast poster snap and stamp accent |
| `watercolor-storybook` | `watercolor-float` | soft floating storybook motion |
| `calligraphy-scroll` | `scroll-reveal` | centered scroll reveal and ink-wipe accent |
| `retro-newspaper` | `newspaper-press` | press-like masthead drop and poster motion |
| `chalk-classroom` | `chalk-write` | chalk dust and classroom writing feel |
| `technical-blueprint` | `blueprint-scan` | blueprint scan, grid drift, technical reveal |
| `playful-sticker` | `sticker-pop` | sticker pop and playful breathing |

Motion must support readability first. If captions blur, overlap, or move too much, reduce movement and preserve the static layout.

## Guided style preview

When the user asks to choose visually, create a four-tile preview using the same sample headline and subject. Recommend three topic-appropriate presets plus `warm-editorial`; do not display all ten unless requested. Name the font mood as well as the style ID.
