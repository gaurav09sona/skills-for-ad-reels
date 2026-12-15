# safety and constraints

seedance 2.0's content filter uses an LLM to evaluate prompts — it reads context, not keywords. 37% of prompts fail the filter, mostly due to ambiguous context rather than actual policy violations.

## how the filter works

the filter interprets your entire prompt as a scene. it does not scan for individual words.

- a word like "rifle" won't auto-flag your prompt
- but a rifle in ambiguous/threatening context might
- the goal is not to remove words — it's to build context that reads as clearly non-harmful

## face detection (image inputs)

**faces are the #1 rejection reason for image uploads.**

seedance actively detects faces in uploaded images and rejects them before the LLM reads your prompt.

workarounds:
- crop to show character from behind (back of head, shoulders, clothing)
- use wide shots where the figure is small enough that facial features aren't detectable
- replace photo reference with illustration — illustrated faces pass more often than photographic ones

## character descriptions (image inputs)

when using image input as a reference frame, the image already carries visual identity. your prompt describes action and scene — never character age.

seedance has strict minor protection filters. the moment the LLM interprets a character as a child, the entire prompt gets scrutinized at a higher threshold.

**avoid**: "young boy", "girl", "child", "kid", "young" — these push the filter into high-sensitivity mode

**use instead**: refer to the character by their role ("a rider", "a figure", "a traveler")

example:
- ❌ a young boy riding a horse through snowy mountains
- ✅ a rider on a gray horse moving through snowy mountains, wearing a colorful striped poncho and leather boots

## building safe context

don't strip your prompt down — build it up. give the filter enough context to understand intent.

example (same action, different context):
- ❌ a person fires a rifle into the sky
  (isolated, no scene/story, filter has nothing to work with)
- ✅ a rider on a horse galloping through a vast snowy mountain landscape, poncho whipping in the wind, the rider raises an old rifle overhead and fires once into the gray sky as a signal, the sound echoing across the empty valley, cinematic, 35mm film grain
  (cinematic journey, cultural setting, clear purpose, film aesthetic)

## cinematic language as context anchor

prompts that read like film direction (camera angles, lens specs, lighting, aspect ratios) are interpreted as creative/cinematic production context.

this context is inherently safer. films depict all kinds of dramatic scenes. the filter is more permissive when it reads a prompt as a shot description rather than a real-world scenario.

example:
- ❌ a person on a horse fires a gun in the mountains
- ✅ cinematic wide shot, 35mm film grain, 2.39:1 anamorphic, a rider on horseback in a vast snowy landscape, overcast diffused light, the rider raises a rifle and fires once into the sky as a signal, smoke rising, sound echoing, muted desaturated tones

**principle**: film language = creative context = higher filter tolerance

## prompt density discipline

every sentence should either:
1. describe what the camera sees, or
2. anchor the scene as creative/cinematic

if a sentence does neither, cut it. the filter doesn't care about backstory, emotional narration, political references, or character motivations — only what the camera sees.

be dense, not long.

## json prompt structure

seedance accepts json prompts. this structure keeps everything organized and intentional:

```json
{
  "visual_world": {
    "light": "overcast flat snow light, no direct sun, soft diffused shadows",
    "color": "muted desaturated naturals, cold whites and grays",
    "film": "35mm grain, vintage Cooke lenses, soft halation, 2.39:1 anamorphic",
    "atmosphere": "quiet, vast, isolated"
  },
  "sequence": {
    "duration": "10 seconds",
    "pacing": "starts still, builds to rapid cuts, ends in sudden stillness",
    "shots": {
      "shot_1": {
        "duration": "3 seconds",
        "camera": "static, locked off, no movement",
        "action": "rider in colorful striped poncho sitting on gray horse beside an icy stream",
        "transition": "SMASH CUT"
      }
    }
  }
}
```

## input constraints

- max 9 images: `@Image1..@Image9`
- max 3 videos: `@Video1..@Video3`
- max 3 audio: `@Audio1..@Audio3`

## quality constraints

- tiny text realism is fragile: design for big type and zoomed ui
- complex choreography can destabilize motion: keep camera moves simple
- avoid celebrity likeness

## restricted content

- avoid violent/explicit content (even with cinematic framing, some content will still be blocked)
- do not depend on real-person selfies/portraits

## the core idea

seedance's filter reads your prompt the way a person would.

- if it reads like a filmmaker describing a shot → it passes
- if it reads like something ambiguous with no creative context → it gets flagged

don't fight the filter. give it a story it can understand.
