# The Reverse Motion System

Reverse-engineer any motion design video **from pixels alone**, then recreate it — or build your own original piece — through the [Higgsfield MCP](https://higgsfield.ai).

Not generated blind. **Measured.** Computer vision extracts every cut, camera move, shape and colour from a reference video into a `spec.json` contract, converts it into a structured JSON video prompt, and ships the render through Higgsfield.

By [@timkoda_](https://instagram.com/timkoda_).

## Install

```bash
npx skills add timkoda/reverse-motion-system
```

Or clone this repo and read `SKILL.md`.

**Requirements:** Python 3.10+ (`pip install opencv-python-headless numpy`) and the Higgsfield MCP:

```bash
claude mcp add --transport http --scope user higgsfield https://mcp.higgsfield.ai/mcp
```

## Quick start

```bash
# 1. Measure the reference — every frame, every move, every colour
python scripts/measure.py reference.mp4 -o spec.json

# 2. Convert the measured spec into a structured video prompt
python scripts/spec_to_prompt.py spec.json -o prompt.json --style "neon motion graphics on black"

# 3. Render it, inside Claude Code with the Higgsfield MCP:
#    "Read prompt.json and generate it on Higgsfield — Google Omni model
#     if available, otherwise Seedance 2.0. 9:16, 1080p."
```

Then flip it: edit the spec, mix beats from your own inspiration bank, add your custom shapes, fonts and camera moves — and render a piece that's entirely yours.

## How the measurement works

The method follows a full reverse-engineering study of a 254-frame motion-graphics sting (measured with computer vision and signal processing, rebuilt as deterministic code, scored against the original with SSIM):

| Pass | Technique |
|---|---|
| Structure | Frame-diff cuts scored as a ratio against the local median, fitted black-window and flat-white-flash detectors |
| Camera | Farneback optical flow on lit pixels, solved for a similarity transform with physical admissibility guards |
| Elements | Connected-component analysis at each beat's midframe: shape class, position, size |
| Palette | k-means over lit pixels per beat, locked hex values |

`spec.json` is a hard contract: once a measurement is written, nothing downstream re-derives a number from pixels.

## License

MIT
