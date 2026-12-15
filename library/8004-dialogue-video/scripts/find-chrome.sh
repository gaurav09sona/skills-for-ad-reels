#!/usr/bin/env bash
# Print path to a usable Chrome/Chromium binary, or empty if none found.
# Order: env var > Playwright cache > system Chrome > Edge > Chromium.app

set -e

if [ -n "$CHROME_PATH" ] && [ -x "$CHROME_PATH" ]; then
  echo "$CHROME_PATH"; exit 0
fi

# Playwright cache (most common on dev machines)
for p in "$HOME/Library/Caches/ms-playwright"/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell \
         "$HOME/Library/Caches/ms-playwright"/chromium_headless_shell-*/chrome-headless-shell-mac-x64/chrome-headless-shell \
         "$HOME/Library/Caches/ms-playwright"/chromium-*/chrome-mac/Chromium.app/Contents/MacOS/Chromium; do
  if [ -x "$p" ]; then echo "$p"; exit 0; fi
done

# Standard installs
for p in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
         "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
         "/Applications/Chromium.app/Contents/MacOS/Chromium" \
         "$(which google-chrome 2>/dev/null)" \
         "$(which chromium 2>/dev/null)"; do
  if [ -n "$p" ] && [ -x "$p" ]; then echo "$p"; exit 0; fi
done

echo ""
exit 0
