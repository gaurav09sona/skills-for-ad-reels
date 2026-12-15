# Engines by job (what we used, what each is good and bad at)

Times were measured on an RTX 5070 Ti 16 GB, 32 GB RAM, Windows 11 (Nov 2026). Run `director.py preflight`
first: it shows what is free, what is running and what is missing. One GPU job at a time.

## Pictures (stills)
| Tool | What | Limits |
|---|---|---|
| Any strong image model (we use OpenAI's image generation through a ChatGPT plan; others work) | storyboard sheets, keyframes, character and wardrobe sheets, plates | one image per request, a pilot first; never ask for readable text |
| Code-painted art | painted or clay-like worlds with no image model | no faces from photos |
| BiRefNet (open model) or `rembg` | subject cutout from an image or video, alpha out | hair and glass edges need a look |
| SeedVR2 (ComfyUI, optional) | one-step restore/upscale of a small panel before LTX (`seedvr2_image.py`) | piloted on one panel only |

## Motion
| Engine | Use | Time | Notes |
|---|---|---|---|
| Code renderers (canvas, Remotion, HyperFrames, lemo-opuscar) | code films | minutes | frame-exact |
| `parallax.py` (this skill) | 2.5D camera on a still | ~2 s for a 3 s 540x960 shot, ~20 s per 4 s 1080x1920 shot, CPU | pixels stay on-model |
| LTX-2.5 22B distilled (Lightricks, open weights, ComfyUI) | image/text -> video **with sound**, first+last frame, cinemagraph, slow motion, Layout-To-Render | 61-66 s per 5 s at 704x1280; the example film's shots took about 80-110 s each | `ltx_run.py`; 576x1024 at `--mp 0.6`, 704x1280 at 0.9; physics slips late in the clip |
| LTX-2.5 IC-LoRAs (video-to-video) | 2x upscale, deblur, refine, add water, day-to-night, restore, alpha matte | ~2 min per 3-4 s | `ltx_v2v.py` |
| Blender / Unreal / three.js | true 3D, grey blockings for Layout-To-Render | long | |
| Cloud video models (Veo, Kling, Seedance) | when the user asks for them | manual | not part of this pipeline |

## Voice and ears
| Tool | Use | Notes |
|---|---|---|
| ElevenLabs (cloud) | stock voices, sound effects, music beds (all of the example film's sound) | measure every file's level before mixing |
| Any local TTS or voice clone | offline voices | clone only the user's own voice, with consent |
| Whisper / faster-whisper | read-back, word times | runs on CPU |
| Demucs | stems, voice vs music | |
| DeepFilterNet | noise removal | |

## Choosing an engine for one shot
| The shot | Engine |
|---|---|
| words, numbers, UI, exact sync | code |
| still with depth | `parallax.py` |
| real-world motion, needs its own sound | LTX-2.5 |
| a known character acts | LTX-2.5 i2v, keep the first 2-4 s |
| a character must hold still while one thing moves | LTX-2.5 cinemagraph |
| a transformation A -> B | LTX-2.5 `--end` (first+last frame) |
| a product must keep its exact shape on a camera move | Blender blocking -> Layout-To-Render, real logo layered on top |
| camera flies through a set | Blender / Unreal, or a code oner |
| a real face | footage + cutout |

## When something is missing or busy
- VRAM in use: another job is rendering. Wait, or build a code lane meanwhile; do not kill processes you did
  not start.
- No image budget left: move image needs to code-painted art, sheets you already have, or parallax on stills
  already made.
- A 3D tool or ComfyUI is down: say so, offer the nearest lane, do not pretend.
