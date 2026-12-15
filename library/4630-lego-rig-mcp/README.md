# LegoRigMCP

AI-driven LEGO minifigure rigging, facial animation, and animation automation for Blender 5.1 —
a FastMCP server that wraps MecaFig (primary), EpicFigRig (secondary), and a face-print
expression system into 21 bounded, validated MCP tools with structured JSON returns.

```
Claude Code / any MCP client
        ↓ stdio MCP
lego-rig-mcp (FastMCP, this repo)         ← validation, presets, structured errors
        ↓ TCP 9876 (null-delimited {"type":"execute",...})
official Blender Lab MCP addon
        ↓ bpy
Blender 5.1  ├─ MecaFig (rig backend #1, paid, installed)
             ├─ EpicFigRig (rig backend #2, GPL-3, fetched separately — see Install)
             └─ MecaFace (face backend, paid — print-swap fallback until installed)
```

## Layout

- `server/server.py` — MCP server (21 tools)
- `server/bridge.py` — socket bridge, official Blender Lab protocol
- `server/presets.py` — color IDs, confirmed bone data, preset metadata
- EpicFigRig is **not vendored** (GPL-3); fetch it yourself — see Install
- `SKILL.md` — Claude skill doc + gotchas

## Run / register

```
claude mcp add lego-rig --scope user -- python "C:\Users\lyoko\.claude\skills\lego-rig-mcp\server\server.py"
```

Requires: Python 3.10+, `pip install fastmcp`, system ffmpeg (for mp4 previews),
Blender 5.1 running with the Lab MCP addon on port 9876.

## Licensing notes (for eventual release)

- This server only calls addon operators over the Blender MCP socket; it does not
  bundle or redistribute MecaFig/MecaFace (paid, Mecabricks) in any release build.
- EpicFigRig is GPL-3; vendor copy is for local install convenience — have end
  users install it themselves from github.com/BlenderBricks/EpicFigRig.

## Install

Blender 5.1 with the official Blender Lab MCP addon enabled, plus at least one
rig backend.

**EpicFigRig (free, GPL-3)** — not redistributed here. Download it from its own
repository and install the zip via Blender's Preferences → Add-ons → Install.

**MecaFig / MecaFace** — commercial; install per their own instructions.

Then point your MCP client at `server/server.py`:

```json
{ "mcpServers": { "lego-rig": {
    "command": "python",
    "args": ["C:\path\to\lego-rig-mcp\server\server.py"] } } }
```

## License

MIT for this server's own code. Rig and face backends carry their own licenses.
