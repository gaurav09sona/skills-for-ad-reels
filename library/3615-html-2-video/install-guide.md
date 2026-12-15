# Setup Guide

## Node.js (via nvm)

Recommend nvm over brew/system installs — cleaner version management, no permission issues.

- Install nvm: https://github.com/nvm-sh/nvm
- Then: `nvm install 22 && nvm use 22`
- Verify: `node -v`

## FFmpeg

- macOS: `brew install ffmpeg`
- Ubuntu/Debian: `sudo apt install ffmpeg`
- Verify: `ffmpeg -version`

## Playwright chromium

Installed automatically by the skill (`npx playwright install chromium`). If it fails, the user may need system dependencies — Playwright will tell them what's missing.

## Ensure dependencies are installed

If `${CLAUDE_SKILL_DIR}/node_modules` doesn't exist:

```bash
cd "${CLAUDE_SKILL_DIR}" && npm install && npx playwright install chromium
```

