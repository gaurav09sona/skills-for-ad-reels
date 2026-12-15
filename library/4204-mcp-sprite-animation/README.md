# MCP Sprite Animation

A reusable **Agent Skill for Codex and Claude Code** that turns a character reference and a short motion clip into transparent game sprites.

Remote generation and background removal use **MCP requests**. Local Python and FFmpeg handle frame inspection, pose selection, slicing, timing, and packaging. No browser automation is part of the skill.

![Angry monkey walking sprite preview](examples/monkey/preview.gif)

**Reference → motion clip → selected poses → transparent sprite sheet**

The included monkey example contains 12 poses, 128×128 transparent cells, native-resolution frames, timing JSON, and previews. The checkerboard in the GIF is for viewing; the PNGs have real alpha.

[Download the example sprite pack](examples/monkey/sprite-pack.zip) · [View the sprite sheet](examples/monkey/walk-right-sheet.png) · [Read the skill](SKILL.md)

## What it does

- Creates or reuses a character reference and verifies transparency.
- Generates a short animation through a connected MCP provider.
- Inspects decoded frames and selects a complete gait or one-shot action.
- Removes the background through MCP, preserving a common canvas.
- Exports individual PNGs, row-major atlases, JSON timings, and previews.

The skill starts from an existing clip too. It is an agent workflow plus local utilities, **not an MCP server**, an automatic cycle detector, or an engine-specific importer. The agent still needs to inspect the motion and choose useful poses.

## Install the skill

Both clients read the same `SKILL.md`, scripts, and references. Use the installation for your client; the MCP account connection is configured separately.

### Codex

```sh
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/isabellagreco1997/mcp-sprite-animation.git \
  "$HOME/.agents/skills/mcp-sprite-animation"
```

Invoke with:

```text
Use $mcp-sprite-animation to create a cute angry monkey, animate it walking,
and export transparent game sprites. Use MCP for remote operations.
```

Current Codex documentation uses `~/.agents/skills`. A host that explicitly lists `~/.codex/skills` as its skill directory can install the same folder there instead. Install only once to avoid duplicate discovery.

### Claude Code

```sh
mkdir -p "$HOME/.claude/skills"
git clone https://github.com/isabellagreco1997/mcp-sprite-animation.git \
  "$HOME/.claude/skills/mcp-sprite-animation"
```

Invoke with:

```text
/mcp-sprite-animation Create a cute angry monkey, animate it walking,
and export transparent game sprites using Magnific MCP.
```

These instructions target **Claude Code with local script execution**. Claude Desktop/web MCP alone does not provide the local Python/FFmpeg environment; use a compatible execution environment to run the export stages.

### Local dependencies

Install Python 3.10+ and FFmpeg/ffprobe 5.1+ on PATH. In the installed skill folder:

```sh
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Tell your agent to use that environment's Python executable. The helper depends only on Pillow and external FFmpeg binaries; it does not read credentials or make network requests.

## Connect Magnific MCP

Magnific is the documented provider for this skill. Its current tool schemas and model catalog are authoritative.

**Codex:**

```sh
codex mcp add magnific --url https://mcp.magnific.com
codex mcp login magnific
```

**Claude Code:**

```sh
claude mcp add --transport http --scope user magnific https://mcp.magnific.com
```

Then use `/mcp` in Claude Code to authenticate. OAuth may open a browser for you to sign in; generation is performed through MCP tool calls.

Check an actual read-only tool call after connecting. A saved server entry or successful login does not prove the tools loaded into the current session. If they are absent, use the client's supported reconnect/reload flow or restart. If an old client reports an OAuth issuer/callback error, update the client; do not disable authentication validation.

Generations and background removal may consume provider credits. The agent checks current balance, model capabilities, and cost before paid work. No API keys, signed URLs, user account data, or authentication-storage adapters are bundled here.

Official setup: [Codex skills](https://developers.openai.com/codex/skills), [Codex MCP](https://developers.openai.com/codex/mcp), [Claude Code skills](https://code.claude.com/docs/en/skills), [Claude Code MCP](https://code.claude.com/docs/en/mcp), [Magnific MCP](https://docs.magnific.com/modelcontextprotocol).

## Run the local stages yourself

From the repository or installed skill folder:

```sh
python scripts/sprite_pipeline.py inspect \
  --video examples/monkey/angry-monkey-walk-6s.mp4 --out work/inspection

python scripts/sprite_pipeline.py prepare \
  --inspection work/inspection/inspection.json \
  --frames 26,28,30,32,35,37,39,41,44,46,48,50 \
  --end-frame 52 --columns 4 --out work/selection

# For new footage, remove the source sheet's background through MCP first.
# The demo includes that completed transparent sheet, so this reproduction is offline.
python scripts/sprite_pipeline.py package \
  --manifest work/selection/selection.json \
  --alpha-sheet examples/monkey/transparent-sheet-native.png \
  --name walk-right --cell 128 --origin 76,113 --out work/monkey-export
```

The example uses zero-based decoded frame indices. `--end-frame` is exclusive. Choose new indices and an appropriate shared origin for other characters; the helper does not infer a gait or a gameplay pivot. To change playback cadence, use `--fps 12`; source timing is retained by default. For a one-shot action, add `--no-loop`.

[Export formats and validation](references/export.md) · [Motion guidance](references/motion.md) · [Magnific tool workflow](references/magnific.md)

## Validation and limitations

```sh
python -m unittest discover -s tests -v
```

Tests exercise variable timing, chronological order, transparency holes, unused grid cells, uniform scaling, source-frame preservation, origin labeling, one-shot playback metadata, and overwrite protection. The full local pipeline was also run on the included monkey video.

The portable skill format and connection instructions follow both clients' documentation. The remote upload, background-removal, retrieval, analysis, and retiming stages were exercised against Magnific MCP. A fresh end-to-end video generation in Claude Code has **not** been run. The initial demo video's provenance is recorded [here](examples/monkey/README.md); it is not evidence that the initial video generation used MCP.

Generated motion can contain shape variation, sliding feet, or a bad loop join. Real alpha and valid atlas dimensions do not prove animation quality. Review actual playback and test in the target engine. Use nearest/point texture filtering and one shared pivot. Native frames are included for manual pixel cleanup.

## License

Code, skill instructions, and included examples are provided under the [MIT License](LICENSE), to the extent applicable rights are held. Example artwork is AI-generated; no exclusivity is asserted. Your own assets and service usage remain subject to their applicable rights and provider terms.
