#!/usr/bin/env bash
# Builds the ChatGPT Directory (Agent Plugins) ZIP: plugin.json, mcp.json,
# skills/ (the symlink resolved to real files) and the four icons.
# Upload dist/paubox-openai-plugin.zip on the OpenAI Platform Plugins page.
set -euo pipefail
cd "$(dirname "$0")/.."
out=dist/paubox-openai-plugin.zip
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
cp plugin.json mcp.json "$stage"/
cp -RL skills "$stage"/skills
mkdir "$stage"/assets
cp assets/icon.png assets/icon-dark.png assets/logo.png assets/logo-dark.png "$stage"/assets/
if grep -rn '{{' "$stage"/plugin.json >/dev/null; then
  echo "note: plugin.json still has {{placeholders}} in review test cases; fill them in or enter test cases in the portal" >&2
fi
mkdir -p dist && rm -f "$out"
(cd "$stage" && zip -qrX - .) > "$out"
echo "$out"
