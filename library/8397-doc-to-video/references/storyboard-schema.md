# Storyboard Schema Reference (`storyboard.json`)

Top-level fields:
- `slug` (string, required): lowercase alphanumeric + hyphens (matches folder name).
- `title` (string, required): human-readable video title.
- `subtitle` (string, optional)
- `channelName` (string, optional): defaults to `branding.channelName` in `studio.config.json`.
- `aspect`: `"9:16"` (`1080x1920`, TikTok/Reels/Shorts) | `"16:9"` (`1920x1080`, YouTube) | `"1:1"` (`1080x1080`).
- `fps`: `30` (recommended).
- `voice` (string, optional): one of the 10 built-in VieNeu-TTS voices:
  - Male: `"Hải Đăng"` (default), `"Thiện Minh"`, `"Thiền Tâm Đức"`, `"Quang Sơn"`, `"Adam bựa"`
  - Female: `"Ngọc Huyền"`, `"Mai Anh"`, `"Thùy Dung"`, `"Trúc Ly"`, `"Ngọc Trân"`
- `refAudioPath` (string | null, optional): path to a 3–5s WAV/MP3 sample for VieNeu-TTS voice cloning.
- `defaultTheme`: one of:
  - `"warm-folk"` (apricot sky + olive terraced hills)
  - `"night-mystery"` (starry night + crescent moon)
  - `"sunburst-amber"` (golden rotating sunburst)
  - `"forest-highland"` (soft green sky + cartoon pine forest)
  - `"royal-finale"` (vibrant purple sunburst + gold accent)
  - `"paper-editorial"` (warm cream grid paper)
  - `"ocean-breeze"` (fresh sky-blue gradient)
  - `"heat-coral"` (warm sunlit orange/coral)
  - `"tech-mint"` (clean mint grid paper)
- `bgm` (optional): `{ "file": "bgm/track.mp3", "volume": 0.12 }` (place file in `assets/` or `<project>/public/bgm/`).
- `scenes` (array, required): ordered list of scenes.

## Scene Types & Specific Fields

| `type` | Best Used For | Key Optional Fields |
|---|---|---|
| `intro-hook` | Opening curiosity hook | `heading`, `pill`, `illustration` (defaults to `mystery`) |
| `title-hero` | Title card & channel intro | `heading`, `subheading`, `illustration` |
| `narrative` | Core storytelling beat | `pill`, `stamp`, `illustration`, `stats[]`, `showHouse` |
| `timeline-flow` | History, migration, step-by-step | `pill`, `flow: { badge, items[], caption }`, `illustration` |
| `split-compare` | Pros/cons, cold vs hot, A vs B | `pill`, `compare: { left, right }` (`tone`: `good`/`warn`/`cool`/`warm`) |
| `showcase-swatches` | Cycling variants, colors, categories | `pill`, `illustration`, `swatches: [{ label, color, tag?, variant? }]` |
| `milestone-trophy` | Big milestone, award, record | `pill`, `trophy: { year?, rank?, badge? }`, `illustration` |
| `outro-poll` | Ending engagement question | `poll: { question, optionA, optionB }` |

## Background Types (`background`)
`"sunburst"` | `"terraced-hills"` | `"night-hill"` | `"forest"` | `"paper-grid"` | `"solid-gradient"`

## Built-in Cartoon Icons (`icon`)
`"pin"`, `"clock"`, `"star"`, `"heart"`, `"trophy"`, `"ruler"`, `"flame"`, `"snowflake"`, `"sun"`, `"moon"`, `"book"`, `"lightbulb"`, `"sparkles"`, `"question"`, `"check"`, `"warning"`, `"compass"`, `"globe"`, `"coffee"`, `"bolt"`, `"shield"`, `"chart"`, `"leaf"`, `"arrow-right"`

## Built-in Fallback Illustrations (`illustration`)
`"lightbulb"`, `"book"`, `"trophy"`, `"globe"`, `"mystery"` — plus every key exported from `<projectsDir>/<slug>/illustrations.tsx`!
