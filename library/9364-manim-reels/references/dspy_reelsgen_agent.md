# DSPy + Manim ReelsGen Agent Pattern

Use this reference when the user asks for an end-to-end agent that generates vertical Manim reels with DSPy.

## Durable pattern

Build a small package/CLI rather than a one-off script:

- `pyproject.toml` with explicit build package selection, especially for src-layout packages:
  - `[tool.hatch.build.targets.wheel] packages = ["src/<package_name>"]`
- `src/<package>/agent.py` containing:
  - request dataclass: topic, audience, tone, duration, handle, style
  - plan dataclasses: hook, beats, CTA, voice persona, palette
  - DSPy `Signature` for hook / beats JSON / CTA / voice persona
  - deterministic fallback planner when no API key/model is configured
  - artifact writer for `context.md`, `plan.json`, `script.md`, `voice_persona.txt`, `subtitles.srt`, `reel.py`, `render_manifest.json`
- `src/<package>/cli.py` with `--topic`, `--audience`, `--tone`, `--duration`, `--handle`, `--style`, `--out`, `--render`, `--no-render`, `--force-fallback`
- tests that verify files are generated, vertical config is present, subtitles start at `00:00:00,000`, and beat durations stay mobile-safe.

## DSPy integration

Prefer modern DSPy provider configuration:

```python
lm = dspy.LM(os.getenv("REELSGEN_MODEL", "openai/gpt-4o-mini"), temperature=0.7, max_tokens=1800)
dspy.configure(lm=lm)
planner = dspy.ChainOfThought(GenerateReelPlanSignature)
```

Only attempt LLM planning if a relevant key exists (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`). Otherwise fall back to deterministic planning so the pipeline remains runnable and testable.

## Render verification

After rendering, verify with ffprobe:

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate \
  -show_entries format=duration,size \
  -of json runs/<name>/final_reel.mp4
```

Expected for this class of reel: width `1080`, height `1920`, frame rate `30/1` or `60/1`.

## Qwen TTS command generation

When creating generated shell scripts on Windows/Git-Bash, normalize Windows backslashes to forward slashes before writing bash commands:

```python
qwen_dir_s = str(qwen_dir).replace("\\", "/")
lines.append(f"cd {shlex.quote(qwen_dir_s)}")
```

Generate a `qwen_tts_commands.sh` artifact rather than automatically running CPU-heavy Qwen cloning. Include:

- persona from the reel plan
- reference sentence = hook
- `--text` values for all beat voice lines
- commented ffmpeg mux command for `final_reel.mp4` + `audio/combined_voice.wav` -> `final_reel_voiced.mp4`

## Common pitfall

Do not stop at scaffolding. For this class of task, verify all three levels when possible:

1. unit tests pass;
2. CLI generates a real artifact directory;
3. Manim renders at least a short smoke video and ffprobe confirms 9:16 output.
