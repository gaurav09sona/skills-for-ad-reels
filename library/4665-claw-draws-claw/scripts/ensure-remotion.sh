#!/bin/bash
# Ensures Remotion dependencies are installed in the template directory.
# Usage: ensure-remotion.sh <remotion-template-dir>

TEMPLATE_DIR="${1:?Usage: ensure-remotion.sh <remotion-template-dir>}"

if [ ! -d "$TEMPLATE_DIR/node_modules" ]; then
  echo "Installing Remotion dependencies in $TEMPLATE_DIR ..."
  cd "$TEMPLATE_DIR" && npm install --no-audit --no-fund
  if [ $? -ne 0 ]; then
    echo "ERROR: npm install failed in $TEMPLATE_DIR" >&2
    exit 1
  fi
  echo "Dependencies installed."
else
  echo "Remotion dependencies already installed."
fi
