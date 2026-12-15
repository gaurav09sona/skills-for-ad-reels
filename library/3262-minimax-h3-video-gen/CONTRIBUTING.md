# Contributing

This repository is a focused EvoLink model repository.

## Scope

Accepted contributions:

- Fix API examples, response parsing, or task polling behavior.
- Improve documentation for MiniMax H3.
- Improve agent installation compatibility for Claude Code, Codex, OpenCode,
  Cursor, and OpenClaw.
- Fix security, error handling, or packaging issues.

Out of scope:

- Adding unrelated model APIs.
- Replacing the EvoLink endpoint with another provider.
- Committing API keys, generated private files, or local agent settings.

## Local Checks

Before opening a pull request:

```bash
npm test
npm run sync
git diff --exit-code
npm run pack:check
```

For API behavior changes, request explicit credit approval before a real smoke
test. Include the task ID and final result URL only when a paid test was
authorized and completed. If `GET /v1/models` does not list MiniMax H3, record
the availability blocker and do not submit a generation request.
