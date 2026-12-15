# Generation tools (launch step 5)

The user picks the tools **before** any work starts (their preferences can be recorded in `profile/README.md`). Offer the options below with the recommendation first, along with the cost. Costs are ballpark figures to confirm at the time of the call (prices noted in October 2026, to be checked).

## 1. Voice-over

| Option | Quality (tested in French) | How | Indicative cost |
|---|---|---|---|
| **ElevenLabs via fal** (recommended) | Natural; held up best in French during testing ("Brian" voice: deep, slight accent possible) | MCP `fal-ai` → `run_model`, model `fal-ai/elevenlabs/tts/multilingual-v2`, `voice: "<profile voice, e.g. Brian>"`, `stability: 0.55`, `similarity_boost: 0.8`, `style: 0.35`, `language_code: "fr"` (set to the script's language code) | A few cents per line |
| MiniMax via fal | Native French voices (`French_MaleNarrator`, `French_Male_Speech_New`) | `fal-ai/minimax/speech-02-hd`, `voice_setting.voice_id`, `pitch` -2 to -3, `language_boost: "French"` (set to the script's language) | A few cents per line |
| ElevenLabs, other voices | Varies | Same fal model, `voice: "Daniel"`, `"George"`…; run a test | Same |
| OpenAI TTS | Strong English accent in French, thin voice: not recommended for an ad | `gpt-4o-mini-tts` (OpenAI key) | Cents |
| HeyGen (via HyperFrames) | Many native voices | HeyGen account required: `npx -y hyperframes@0.8.143 auth login` (the user signs in themselves) | HeyGen subscription |
| Kokoro, local | Weak French (a single female voice) | `pip install kokoro-onnx soundfile` (installation needs the user's approval) | Free |
| Real recording | The best way to stand out | File supplied by the user (voice-over artist) | Talent fee |

Rule: play 2 to 4 takes of the same sentence for the user before generating the whole script, unless the user named a voice at step 5 or in their profile. Voice names (Brian, Daniel, George, `French_MaleNarrator`...) must be checked against the provider's list at the time of the call.

## 2. Visuals: logo, background removal, images, video shots

| Need | Options | Notes |
|---|---|---|
| **Cut out** a logo or a photo | 1. HyperFrames local background removal (`media-use` → background removal); 2. fal (`fal-ai/birefnet`, `fal-ai/imageutils/rembg`); 3. GPT Image (edit) | Local is free and nothing leaves the machine |
| **Redraw** a logo (vectorize, clean up) | 1. Hand-drawn SVG redraw by the skill (simple shapes); 2. GPT Image (`gpt-image-1`, OpenAI); 3. fal (Flux, Recraft for vector); 4. Gemini (MCP `gemini_generate_image`) | Never without approval: a redrawn logo must be signed off by the user before use |
| **Create an image** (backdrop, illustration) | GPT Image, fal (Flux), Gemini | No identifiable real person, no generated face presented as real, no third-party logo |
| **Generate a video shot** (music video) | fal (video models: Kling, Veo, LTX…), MCP `gemini_generate_video` | Expensive: state the cost per shot; keep the prompts in `GENERATED-SHOTS.md` |
| **Upscale** an image that is too small | fal (upscale) | A 256 px logo enlarged beyond 320 px: plan an upscale or a vector version |

## 3. Music

| Option | Notes |
|---|---|
| Music supplied by the user | Rights to be confirmed |
| The skill's library (`assets/music/`, compositions by Arthur Barel, cue sheets) | Cleared for publication with the credit "Original music: composition, arrangement and orchestration by Arthur Barel" |
| Synthesized music bed (`scripts/fond_sonore.py`) | Royalty-free, understated; proven in production |
| Sound effects: `warm_sfx.py`, `fond_sonore.py` | Free |
| Sound effects: your own library (path in the profile, catalog built by `catalogue_sons.py`) | Subject to your sounds' license; never copied into the skill or redistributed |
| AI generation (fal: Stable Audio, MiniMax Music…) | Paid; check the commercial license; MusicGen (CC-BY-NC) is not allowed for commercial use |
| HeyGen (music library) | HeyGen account required |

## 4. Transcription and checks

- Whisper via OpenAI (`scripts/verif_voix.py`, OpenAI key) or via fal (`fal-ai/whisper`, word-level timestamps to time the picture to the words).

## 5. What leaves the machine

In the plan, tell the user what gets sent to a service: the voice script (fal), images to cut out (fal or OpenAI), the reference video (nothing sent: `analyse_reference.py` works locally, the audio goes to Whisper only if the `--whisper` option is given).
