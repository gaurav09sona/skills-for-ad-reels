# remotionskill — Brand

## Identity

| Field | Value |
|---|---|
| Name | remotionskill |
| Short | remotionskill |
| Tagline | Creative direction for Remotion. |
| Descriptor | The director layer above technical skills. |
| Maintainer | Arjun Shah |

## Positioning

remotionskill is the taste and quality gate for code-driven film. Brief inference, brand adoption,
motion craft, sound, pre-flight.

The brand should feel like **Linear, Lovable, or Polar** — black, flat, precise, quiet confidence.
Not cinematic kitsch. Not startup gradient slop. Not gold, vermillion, or craft-beige.

## Voice

- Clear and restrained
- Product-native, not ad-agency
- Specific about craft without hype
- Short sentences. No exclamation marks.

Avoid: "revolutionary," "mind-blowing," purple mesh heroes, film-grain nostalgia, emoji.

## Logo — Flat mark

A minimal **corner frame** in single-weight stroke. No fill accents. No glow. No diagonal
"cut" drama. The mark reads as viewfinder + precision tool.

- **Files:** `brand/logo.svg`, `brand/logo.png`
- **On dark:** white stroke `#FAFAFA`
- **On light:** black stroke `#0A0A0A`
- **Clear space:** 1× mark height
- **Minimum size:** 24px SVG

## Color — Flat black system

```txt
Background     #000000   page canvas
Surface        #0A0A0A   nav, sections
Elevated       #111111   cards, panels
Border         rgba(255,255,255,0.08)
Border hover   rgba(255,255,255,0.14)

Text primary   #FAFAFA
Text secondary #A1A1AA
Text muted     #71717A

Accent         #FAFAFA   primary CTA fill (white pops on black)
Accent text    #000000   text on primary CTA
```

**Rules**

- One visual temperature: neutral cool gray on true black.
- No secondary accent color on marketing surfaces.
- No gradients on backgrounds (subtle radial glow behind hero optional, max 4% opacity).
- Primary buttons are **white on black** — that is the pop.

## Typography

| Role | Family | Notes |
|---|---|---|
| UI / Headlines | Inter | 400–600, tight tracking on headlines |
| Mono | Geist Mono or JetBrains Mono | install commands, labels |

## Install

```txt
npx skills add github:arjunkshah/remotion-design-director -g -y
```

GitLab:

```txt
npx skills add gitlab:arjunkshah/remotion-design-director -g -y
```

## Links

- GitHub: https://github.com/arjunkshah/remotionskill
- GitLab: https://gitlab.com/arjunkshah/remotion-design-director
- skills.sh: https://skills.sh/arjunkshah/remotion-design-director/remotionskill
