# prompt templates (segment mini montages)

these templates assume you will cut the first 6s as the final segment. all prompts use cinematic language to establish creative context and improve filter pass rates.

## core principles

1. **lead with cinematic framing** — camera angle, lens, aspect ratio
2. **describe what the camera sees** — no backstory, no motivation
3. **build context around any sensitive elements** — wrap in narrative/film language
4. **be dense, not long** — every sentence earns its place

## segment template (ui app)

```text
15s mini montage. cinematic product film. 35mm film grain. 16:9.

visual_world:
  light: soft diffused studio light, no harsh shadows
  color: clean whites, subtle brand accent colors
  film: crisp modern digital, minimal grain
  atmosphere: professional, polished, confident

sequence:
  00:00-00:06 (keeper): slow dolly-in on @Image1 (home). ui elements slide in smoothly. legible ui, stable layout. camera respects screen edges.

  00:06-00:10 (coverage): clean cut to @Image2 (workflow). gentle zoom into primary action.

  00:10-00:15 (coverage): cut to @Image3 (result). subtle parallax, clean hold.

constraints: no tiny text. no real-person faces. stable layout throughout.
```

## segment template (cli / library)

```text
15s mini montage. clean tech film. 60fps.

visual_world:
  light: dark mode aesthetic, syntax highlighting as light source
  color: terminal greens and blues on dark background
  film: crisp digital, screen-optimized
  atmosphere: precise, technical, elegant

sequence:
  00:00-00:06 (keeper): @Image1 (terminal/editor) typing the key command. highlight the exact line. stable layout. camera locked on code.

  00:06-00:12 (coverage): @Image2 (output) scrolls cleanly. camera pans to result.

  00:12-00:15 (coverage): title card with product name. clean fade.

constraints: no tiny text. legible code blocks only.
```

## segment template (narrative / motion graphics)

use this when the prompt might contain sensitive elements. the cinematic wrapper provides safe context.

```text
15s mini montage. cinematic narrative. 35mm film grain. 2.39:1 anamorphic.

visual_world:
  light: natural overcast, soft diffused shadows, no direct sun
  color: muted desaturated naturals, warm tones on skin and fabric only
  film: vintage Cooke lenses, soft halation on highlights
  atmosphere: contemplative, vast, cinematic

sequence:
  00:00-00:06 (keeper): wide shot. @Image1 (character/environment). slow dolly or static hold. clear focal point.

  00:06-00:12 (coverage): cut to medium. @Image2 (action moment). camera respects the scene.

  00:12-00:15 (coverage): return to wide. hold. clean outro.

constraints: describe characters by role (rider, figure, traveler), never by age. no real-person faces. build context around any action.
```

## context-building example (sensitive content)

when your scene contains something that might trigger the filter:

❌ weak context:
```
a person fires a rifle into the sky
```

✅ cinematic context:
```
cinematic wide shot, 35mm film grain, 2.39:1 anamorphic. a rider on horseback in a vast snowy mountain landscape, poncho whipping in the wind, overcast diffused light. the rider raises an old rifle overhead and fires once into the gray sky as a signal, smoke rising, sound echoing across the empty valley. muted desaturated tones.
```

same action. the cinematic framing tells the LLM: this is a movie, not a threat.
