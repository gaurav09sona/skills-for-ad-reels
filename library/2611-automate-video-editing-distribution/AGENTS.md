# Agent execution guide

Use this repository as an executable workflow, not as reading material.

## When the user gives you this repository

1. Read `install.sh` before executing it.
2. Read `SKILL.md` completely, then read every reference it requires for the current stage.
3. Install the skill for the active runtime:
   - Claude Code: `./install.sh --claude`
   - Codex: `./install.sh --codex`
4. Select the runtime adapters described below.
5. With Selects running, validate the installed copy with `node scripts/validate-selects-tool-surface.mjs --live` plus the remaining commands in `README.md`. Do not treat installation as task completion.
6. Continue immediately into the workflow in `SKILL.md` using the source paths and direction supplied by the user.

If Claude Code created `~/.claude/skills` after the current session started, automatic skill discovery may require a restart. Do not stop only for that reason: use the checked-out `SKILL.md` and its bundled files directly for the current task, while leaving the installed copy available for later sessions.

## Runtime adapters

Use the runtime's native tool surface without weakening the workflow contract.

- Selects MCP in Claude Code: inspect `claude mcp get Selects` and `/mcp`. If it is not configured, use the signed app's bundled stdio proxy only after verifying the path exists:

  ```bash
  claude mcp add --transport stdio --scope user Selects -- \
    node /Applications/Selects.app/Contents/Resources/mcp-stdio-proxy.mjs
  ```

- Selects MCP in Codex: inspect `codex mcp list` and use the Selects connection created from the app's Profile surface.
- Browser control in Claude Code: require a connected Claude in Chrome session. Check it with `/chrome` and `/mcp`; do not assume it is connected merely because Chrome is open.
- Browser control in Codex: invoke and follow `$browser:control-in-app-browser` before browser actions.
- Require a connected, nonempty Selects MCP surface at preflight. Resolve Selects capabilities from the live tool schemas when each phase is reached; a missing preferred name is advisory, and only the absence of a safe compatible capability blocks that phase. Visible browser control remains a setup dependency.

Regardless of runtime, never use browser or computer-control tools to choose, drag, or drop local YouTube upload files. The user owns that action.

## Completion behavior

- Continue through preflight, source staging, sync, project creation, editing, validation, export reconciliation, rendering, and YouTube scheduling as far as the available tools and user approvals permit.
- Stop only for a checkpoint explicitly required by `SKILL.md`, missing source or authority, a failed validation gate, a setup dependency that is genuinely unavailable, a phase capability that remains unavailable after live discovery, or another verified blocker.
- When the user completes a checkpoint, resume from the earliest unmet evidence-backed phase in `job.json`; do not restart the workflow or select an unrelated incomplete job.
- Never bypass the multicamera sync review, manual Selects export, or manual YouTube file-drop checkpoints.
- Never guess paths, Prep identifiers, draft identity, account identity, or upload state.
- Never hard-code a username. Resolve the current user's home and the canonical job directory at runtime.

## First response after setup

If the user already supplied authorized source paths and edit direction, begin dependency preflight immediately. If source paths are missing, ask only for the source folder or absolute media paths and then continue. If editing authority is ambiguous, ask for confirmation before ingesting media.

Keep working until the full requested outcome is complete or a required user checkpoint or verified blocker is reached.
