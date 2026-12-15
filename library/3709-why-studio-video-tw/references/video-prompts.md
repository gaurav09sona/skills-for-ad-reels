# Video prompts: multi-shot clips

One video prompt per clip. Each clip is **8 seconds, 16:9**, made with a video model that accepts reference images
(for example Google Flow / Veo "Ingredients to video", up to 3 references).

## Rules
1. **Every clip has 2–3 shots** separated by hard cuts. Never a single static shot.
2. **Mix shot sizes inside every clip.** Use at least two different sizes. Full body is the default; close-ups are
   for emotion; wides are for setting the place; object/concept inserts for facts.
   - WIDE: the whole place, characters small
   - FULL BODY: the character head to feet, background visible
   - MEDIUM: waist up
   - CLOSE-UP: face or hands, for a reaction
   - INSERT: an object card or concept card (shot types B and C in the style bible)
3. **Frozen characters, moving camera** (the reference video is still pictures): every shot is a still illustration;
   characters and background never move. The only motion is one slow push-in, pull-out or pan per shot. Describe
   actions as frozen moments ("caught mid-step", "holding up a fur"), never as movement ("walks", "waves").
4. **The pictures follow the narration** for that clip, in the same order as the words.
5. **References:** list exactly which character reference images to upload for the clip. Maximum 3. Only characters
   who appear in the clip. Object and concept-only clips need no references.
6. **No speech from the video model.** The narrator is added later. Ask for "no dialogue, no voice, no music,
   soft ambient sound only" (the sound is muted in the edit anyway).
7. **Text** only on concept/object cards: 1–3 words or one number, in quotes. Everything else: "no text".
8. Keep each prompt under about 180 words so the model follows it.

## Format
```
CLIP 07 · 0:48–0:56 · References: MAYA, DR. ADA
Narration: "Body lice are different. They don't really live on your body at all. They live in your clothes."

PROMPT:
[SHORT STYLE BLOCK]
Shot 1 (0–3s), FULL BODY: Dr. Ada frozen in a bright lab, holding a magnifying glass up to a folded grey shirt, slow push-in.
Shot 2 (3–5s), CLOSE-UP: Maya's face frozen in surprise, eyebrows raised, pink blush, slow pull-out.
Shot 3 (5–8s), INSERT: flat dark navy background, a simple cartoon louse hiding in the seam of a white-outlined shirt, slow zoom in. Hand-lettered white text "SEAMS".
Static characters, no character animation, no blinking, no lip movement, camera movement only. No dialogue, no voice, no music. No subtitles.
```

## Timing math
- Clip start time = (clip number − 1) × 8 seconds (the edit trims each clip to its narration later).
- Narration per clip: about 20 words, maximum 22.
- Shot lengths inside a clip: 3+5, 4+4, 3+2+3, or 2+3+3 seconds.

## Good shot patterns
- Statement about people → FULL BODY of the character doing it → CLOSE-UP reaction.
- New place or era → WIDE establishing → FULL BODY character in it.
- A fact or number → FULL BODY character reacting → INSERT concept card with the number.
- A list ("Hide. Fur. Grass. Bark.") → INSERT object cards one after another, 2 seconds each.
- Chapter change → INSERT chapter card (THE CATCH / THE TURN) → WIDE of the new setting.
