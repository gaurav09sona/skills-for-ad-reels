# DaVinci Resolve Scripting Skill

Write Python scripts for DaVinci Resolve's scripting API using Claude Code.

## What It Does

This skill enables Claude Code to write production-ready Python scripts that automate DaVinci Resolve workflows:

- **Timeline automation** — create, modify, and export timelines programmatically
- **Media management** — import, organize, and batch-process media pool items
- **Color grading** — apply CDL values, LUTs, and manipulate color nodes
- **Render automation** — configure render settings and queue jobs
- **Fusion & Fairlight** — script compositions and audio workflows
- **Batch operations** — rename clips, set metadata, add markers at scale

## Installation

```bash
npx skills add https://github.com/not-lain/skills --skill davinci-resolve
```

## Requirements

- DaVinci Resolve 18+ with scripting enabled
- Python 3.6+ (64-bit)
- Resolve must be running for script execution

## Example Usage

Ask Claude Code things like:

- "Write a script to render all timelines in the current project as H.265 MP4s"
- "Create a script that imports all clips from a folder and creates a timeline"
- "Write a batch script to add markers at every scene cut"
- "Automate color grading by applying a LUT to all clips on track 1"
- "Export the current timeline as FCPXML"

## What's Included

| File | Purpose |
|------|---------|
| `SKILL.md` | Skill instructions, API patterns, and common recipes |
| `references/api-reference.md` | Complete API method listing for all Resolve classes |

## How It Works

When you ask Claude Code to write a DaVinci Resolve script, this skill provides:

1. The correct connection boilerplate for your platform
2. The full object hierarchy (Resolve > ProjectManager > Project > MediaPool > Timeline...)
3. API method signatures and return types
4. Common patterns and gotchas (1-based indexing, None checks, page context)
5. Render settings keys, export constants, and property names
