# Claude Code instructions

Read `AGENTS.md` and `SKILL.md` completely before acting on this repository.

When the user asks you to pull this repository and run the workflow:

1. Inspect `install.sh`, then run `./install.sh --claude` unless the same skill is already installed.
2. Use the Claude Code runtime adapters in `AGENTS.md`: configure or verify Selects through `claude mcp`, and verify Claude in Chrome through `/chrome` and `/mcp`.
3. With Selects running, validate the installed files with `node scripts/validate-selects-tool-surface.mjs --live` plus the remaining commands in `README.md`.
4. Continue in the current session by following the checked-out `SKILL.md` directly. Do not stop after installation or only because skill discovery may require a restart.
5. Execute the workflow until it completes or reaches a human checkpoint or verified blocker defined by `SKILL.md`.
6. Resume after each user checkpoint from the recorded evidence in `job.json`.

The safety checkpoints in `SKILL.md` are mandatory. Do not automate Selects export clicks or YouTube local-file selection and drag-and-drop.
