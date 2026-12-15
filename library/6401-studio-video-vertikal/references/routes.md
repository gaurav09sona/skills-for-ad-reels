# Routes and Fallbacks

## Tool inventory (Step 0)

| Capability | How to check | Used for |
|---|---|---|
| Terminal / sandbox | run `echo ok` | all code routes |
| FFmpeg | `ffmpeg -version`, `ffprobe -version` | assemble, convert, QA |
| Python / Node | `python3 --version`, `node --version` | code animation |
| AI video / image / audio connectors | list the active connectors | AI clips, assets, voice-over |
| Vision (reading frames) | try viewing one frame | visual QA |
| Internet | try one URL | download libraries / assets |

## Fallbacks when something is missing

| Condition | What can still be done |
|---|---|
| No terminal and no video connector | Hand over a production pack: script, storyboard, per-shot prompts (ready to paste into Veo / Runway / Kling), `.srt` subtitles, asset list |
| AI video connector only | Route B (AI video); assembly via instructions for the user |
| Terminal without Blender | Route C (code animation) or B |
| No vision | Verify via metadata (`ffprobe`), frame brightness/histogram, and ask the user to check frames |

## Route choice

| Video type | Main route | Why |
|---|---|---|
| Realistic scenes (people, animals, nature), cinematic b-roll | **B. AI video** | hard to reach photographic realism otherwise |
| Combining clips, cutting, dubbing, subtitles, format change | **D. FFmpeg** | fast and deterministic |
| Video with narration | add **E. Audio & subtitles** | almost every short needs it |
| 3D product, rotating object, cinematic 3D scene, 3D visual explanation | **A. Blender** (option) | full control, consistent |
| Kinetic text, infographics, data, 2D educational explanation, quotes, listicles | **C. Code animation** (option) | sharp, fast, precise text |

## Route B: AI video via connector

- Applies to Veo, Sora, Runway, Kling, Luma, Pika, Wan, and similar (e.g. via fal.ai). Check which models the connector really offers; never invent model names or parameters.
- Prompt formula: subject + action + environment + camera + light + style + quality.
- Negative prompt when supported: `low poly, blocky, pixelated, flat shading, cartoonish, low resolution, jittery, deformed, text artifacts`.
- AI clips are usually short (about 4–10 s). Plan the video as several clips, then assemble with FFmpeg.
- Consistency: one reference image per character/location, then image-to-video; repeat the same style bible wording in every prompt.
- One action and one camera move per clip; long prompts with many actions often fail.
- Text inside AI video usually comes out broken: add text later via route C or FFmpeg.
- Generate 1 test clip first, check it, then the rest. Report estimated cost / call count before mass generation.
- Real people: never imitate a real person's face or voice or make misleading content. Wahyu's own face/voice with his own permission is the exception this skill is built for.

## Route D: FFmpeg (assembler and rescuer)

```bash
# PNG frames -> MP4
ffmpeg -framerate 30 -i frames/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 out.mp4

# Crop to 9:16 and scale 1080x1920 (from a wide video)
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy out.mp4

# Join clips (same format)
printf "file 'a.mp4'\nfile 'b.mp4'\n" > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
# Different formats: normalise first
ffmpeg -i a.mp4 -vf "scale=1080:1920,fps=30,format=yuv420p" -c:v libx264 -crf 18 -an a_norm.mp4

# Fade in/out (N = duration in seconds)
ffmpeg -i in.mp4 -vf "fade=t=in:st=0:d=0.5,fade=t=out:st=N-0.5:d=0.5" out.mp4

# Mix voice-over + music (music turned down)
ffmpeg -i v.mp4 -i voice.wav -i music.mp3 \
  -filter_complex "[2:a]volume=0.25[m];[1:a][m]amix=inputs=2:duration=first[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -shortest out.mp4

# Burn subtitles (needs libass)
ffmpeg -i in.mp4 -vf "subtitles=subs.srt:force_style='FontSize=18,Outline=2,Alignment=2'" out.mp4

# Loudness normalisation
ffmpeg -i in.mp4 -af loudnorm -c:v copy out.mp4

# Spec check and QA frame extraction
ffprobe -v error -show_entries stream=width,height,r_frame_rate,duration -of default=nw=1 out.mp4
ffmpeg -ss 00:00:01 -i out.mp4 -frames:v 1 qa_01.png
```

Always use `-pix_fmt yuv420p` and H.264 for platform compatibility.

## Route E: Audio, narration, subtitles

- **Narration script:** about 2–2.5 words per second in Bahasa Indonesia. Count so it fits the duration.
- **TTS:** use an available connector/tool (e.g. ElevenLabs, Piper, Kokoro, edge-tts). Pick a clear voice at a natural tempo; never imitate a real person's voice without permission.
- **Subtitles:** with Whisper, transcribe for per-sentence/per-word timing → `.srt`. Without it, compute timing from the script and audio duration. Split into short phrases (max ~2 lines).
- **Music / sound effects:** only files from the user or clearly royalty-free / CC0 sources; name the source. Background music at volume 0.2–0.35 under voice-over, fade in/out 0.5–1 s.
- No audio at all? Export without audio and tell the user.

## Route A (option): Blender 3D

- Run headless: `blender -b -P script.py`. Check the version first — APIs differ between versions.
- Anti low-poly (mandatory): Subdivision Surface, shade smooth / smooth by angle, bevel on hard edges, sphere/cylinder segments ≥ 64, Principled BSDF materials with deliberate roughness varied by noise/ColorRamp + small bump.
- Lighting: three-point (large key area light, weak fill, rim/back). View Transform AgX (or Filmic on older versions). Camera 35–85 mm, depth of field on, slow motivated movement (push-in, orbit, dolly). Keep the subject centred with ~12% safe zones top/bottom for UI and text.
- Animation: BEZIER interpolation with easing, anticipation, small overshoot, follow-through. Avoid LINEAR. Enable motion blur.
- Render to a PNG sequence, then assemble with FFmpeg (safer if rendering is interrupted). Test first: 1 still + 50% resolution preview before the full render.

## Route C (option): Code animation

- Pick by available tools: Remotion (React) for kinetic text/infographics; HTML/CSS/Canvas + headless browser, frame by frame, then FFmpeg; MoviePy for simple clip/text/image/audio joins; Manim for maths/science; Pillow/matplotlib + FFmpeg for simple infographics.
- Design rules: bold type, large size (headlines 90–140 px on a 1080-wide canvas), high contrast, max 6–8 words per screen. Ease in and out (ease-out in, ease-in out), never abrupt. One palette, one font family, at most 2 fonts. Safe zones: keep important elements away from the top 12% and bottom 18% (platform UI area). Backgrounds have depth (soft gradient, slowly moving shapes), never a flat colour.
