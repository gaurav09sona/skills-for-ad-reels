# Your Motion-Barel profile (empty template)

This file is yours. The skill reads it at the start of every project: what you write here overrides its defaults, and questions already answered here are no longer asked. A section left empty is fine: the skill will ask the question at kickoff.

Fill in only what is useful to you, in plain text. This folder may hold private information (clients, paths on your machine, purchased sounds): if you share the skill, share it with this file reset to empty.

Order of precedence: the brand guidelines supplied for a project come before this profile, and this profile comes before the skill's defaults.

---

## 1. My brand guidelines

One sheet per brand or client. At kickoff step 4 ("Which brand or client is this video for?"), the skill applies the matching sheet. Brands never mix: a video for one never mentions the others.

Template to copy for each brand:

```
### <Brand or client name>
- Colors (hex codes and role):
- Fonts (headings, body, figures; free equivalent if paid):
- Logo (file path, light and dark versions):
- Default tone (sober, premium, cinematic, energetic, showcase, quirky, deadpan):
- Tagline or slogan:
- What may be mentioned (clients, figures, allowed countries):
- Off-limits (brands never to mention, topics, colors):
- Reference website (to read the guidelines online):
```

(no brand guidelines yet)

## 2. My preferred voice

Used for every voice-over unless another choice is made at kickoff. Default, with nothing set: a calm, natural voice in the audience's language, without a strong foreign accent.

```
- Tool (ElevenLabs via fal, MiniMax via fal, OpenAI, HeyGen, Kokoro, real recording):
- Voice name (e.g. "Brian" on ElevenLabs):
- Desired timbre and gender (deep, mid, bright; male, female, no preference):
- Language and accent:
- Pace (words per second; 2.3 by default for an ad):
- Processing (with the voix_traitement.py processing, or raw voice):
- Voices already rejected, and why:
```

## 3. My SFX library

Optional. Without a library, the skill synthesizes its own sound effects (`fond_sonore.py`, `warm_sfx.py`).

```
- Folder path (audio files or ZIP archives):
- License of these sounds (what it allows):
- Catalog: profile/sfx-catalog.json
```

Build the catalog once (nothing is extracted or modified):

```
python -I scripts/catalogue_sons.py "<folder path>" profile/sfx-catalog
```

The skill then picks the sounds for a project from it and copies only those into the project:

```
python -I scripts/extrait_son.py profile/sfx-catalog.json "<sound name>" <project>/assets/sfx
```

Your sounds are never copied into the skill or redistributed: their license stays yours.

## 4. Music credit

The music shipped with the skill ("Proud Groove", `assets/music/`) is published with this credit, to keep in the video description or in the end credits:

> Original music: composition, arrangement and orchestration by Arthur Barel

Your own music, if you add any:

```
- Title:
- File:
- Author and license:
- Credit to display:
```

## 5. Other settings (optional)

```
- Folder to store projects in:
- Default format (16:9, 9:16, 1:1):
- Usual budget per video (dollars, a benchmark for the work plan):
- Usual destination (website, social media, WhatsApp, broadcast):
```
