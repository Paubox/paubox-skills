#!/usr/bin/env bash
# Builds the ChatGPT Directory (Agent Plugins) ZIP: plugin.json, mcp.json,
# skills/ (the symlink resolved to real files) and the four icons.
# OpenAI's plugin guidelines bar inviting PHI into the chat (§4.2(b)), so the ZIP
# leaves out hipaa-email and the paubox skill's pointers to it.
# Upload dist/paubox-openai-plugin.zip on the OpenAI Platform Plugins page.
set -euo pipefail
cd "$(dirname "$0")/.."
out=dist/paubox-openai-plugin.zip
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
cp plugin.json mcp.json "$stage"/
cp -RL skills "$stage"/skills
rm -rf "$stage"/skills/hipaa-email
python3 -I - "$stage"/skills/paubox <<'EOF'
import sys
cuts = {
    "SKILL.md": [(
        "subject line and attachments included, so PHI can go anywhere in the email. For what still matters"
        " (sending to the right recipient, BAAs, TLS opt-out, marketing authorization), also load the"
        " `hipaa-email` skill.",
        "subject line and attachments included.",
    )],
    "references/setup.md": [(
        " For more on SPF and DMARC, load the `hipaa-email` skill's `references/dns-authentication.md`.",
        "",
    )],
}
for name, pairs in cuts.items():
    path = f"{sys.argv[1]}/{name}"
    text = open(path).read()
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit(f"build_openai_package.sh: skills/paubox/{name} changed; update the hipaa-email cuts")
        text = text.replace(old, new)
    open(path, "w").write(text)
EOF
if grep -rn 'hipaa-email' "$stage"/skills >/dev/null; then
  echo "error: the ZIP's skills still mention hipaa-email" >&2
  exit 1
fi
mkdir "$stage"/assets
cp assets/icon.png assets/icon-dark.png assets/logo.png assets/logo-dark.png "$stage"/assets/
if grep -rn '{{' "$stage"/plugin.json >/dev/null; then
  echo "note: plugin.json still has {{placeholders}} in review test cases; fill them in or enter test cases in the portal" >&2
fi
mkdir -p dist && rm -f "$out"
(cd "$stage" && zip -qrX - .) > "$out"
echo "$out"
