# Agent execution guide for Vox Video

Use the `vox-video/` directory as an executable skill package, not as general reading material. The repository root contains a different Selects workflow, so do not follow the root `AGENTS.md` for a Vox Video request.

## When the user gives you this repository

1. Read `vox-video/install.sh` before executing it.
2. Read `vox-video/SKILL.md` completely, then read only the references it requires for the current stage.
3. Install the skill for the active runtime:
   - Claude Code: `./vox-video/install.sh --claude`
   - Codex: `./vox-video/install.sh --codex`
4. Continue immediately into the workflow in `vox-video/SKILL.md`. Installing or cloning the skill is not task completion.
5. Gather all required job inputs in one message, as directed by step 1 of the skill. Do not drip-feed questions.
6. Respect both hard approval gates: stop after the storyboard, and stop again after showing the verified render before placing it into a Selects draft.

If the runtime created its skills directory after the current session began, automatic discovery may require a restart. Do not stop only for that reason. Use the checked-out `vox-video/SKILL.md` and bundled files directly for the current task, while leaving the installed copy available for later sessions.

## Runtime and project adapters

- The Remotion component source is in `vox-video/remotion/`. Follow the Setup section in `vox-video/SKILL.md` to copy it into the user's Remotion project and install its dependencies.
- Use the runtime's live Selects MCP tool schemas when the user wants the result placed into Selects. Selects is optional for standalone renders.
- Never guess a Selects project, draft, frame rate, source path, evidence asset, or texture choice.
- Never place or replace a render in a Selects draft before the user approves the rendered video.

## Completion behavior

- Treat the style contract and verification steps in `vox-video/SKILL.md` as mandatory.
- Do not write scene code before storyboard approval.
- Render and sweep every frame for blanks, then visually inspect representative frames before presenting the video.
- Continue until the requested standalone render is delivered, the approved render is placed and verified in Selects, or a required approval or verified blocker is reached.

## First response after setup

Follow step 1 of `vox-video/SKILL.md`: ask once for the target Selects project/draft if applicable, the source material and its contents, and whether a texture pack exists. If the user already supplied an answer, do not ask for it again.
