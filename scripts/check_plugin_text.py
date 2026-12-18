#!/usr/bin/env python3
"""Check plugins/paubox/ for text the Claude plugin directory has refused before.

The directory runs an automated text check on every plugin update. It has
refused v0.4.1, v0.4.2, v0.4.3 and v0.4.5 for wording that was harmless in
context: the bare word "install", package names, literal commands, env-var
reads, and new URLs. v0.4.4 is the last version that passed on its own.
This script fails on the patterns that caused those refusals, so they are
caught in the PR instead of in review.

    python3 scripts/check_plugin_text.py            # check the working tree
    python3 scripts/check_plugin_text.py some/dir   # check another plugin folder

It exits 1 and prints file:line: reason for each finding. Passing does not
guarantee approval (the directory's check is not public), but every pattern
here has caused a real refusal.

URLs must be listed in scripts/plugin-url-allowlist.txt. Adding one is
allowed but deliberate: a new URL is one of the things that triggers review,
so batch new links into one release and expect to explain them in an appeal.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PLUGIN = ROOT / "plugins" / "paubox"
ALLOWLIST = Path(__file__).resolve().parent / "plugin-url-allowlist.txt"

# Files the directory accepts from an organization that isn't Verified.
ALLOWED_FILES = [
    re.compile(r"^\.claude-plugin/plugin\.json$"),
    re.compile(r"^\.claude-plugin/icon\.png$"),
    re.compile(r"^README\.md$"),
    re.compile(r"^LICENSE$"),
    re.compile(r"^NOTICE$"),
    re.compile(r"^skills/[a-z0-9-]+/SKILL\.md$"),
    re.compile(r"^skills/[a-z0-9-]+/references/[A-Za-z0-9_.-]+\.md$"),
]

# Standard license text: not ours to reword, and it passed in v0.4.4.
SKIP_TEXT = {"LICENSE", ".claude-plugin/icon.png"}

FRONTMATTER_KEYS = {"name", "description", "license", "metadata"}

# (pattern, reason). Case-insensitive unless the pattern sets its own flags.
RULES = [
    (r"\binstall\w*", 'the word "install" (refused v0.4.2 and v0.4.3); link to the docs page instead'),
    (r"\b(npm|npx|yarn|pnpm|pipx?|brew|cargo|composer|nuget|apt-get|dotnet add|go get|go install|bundle add)\b",
     "package manager name (refused v0.4.2)"),
    (r"\b(curl|wget)\b", "shell download command (refused v0.4.2); use an HTTP block (POST /path) plus prose"),
    (r"@paubox/|paubox-node|paubox-cli|paubox_rails|paubox-python", "package name (refused v0.4.3)"),
    (r"\brequire\(", "require() of a package (refused v0.4.3)"),
    (r"""\bfrom\s+["'](?!node:)[^"']+["']""", "import of a non-builtin package (refused v0.4.3); node: builtins passed in v0.4.4"),
    (r"process\.env|os\.environ|\bgetenv\b|\bENV\[", "reads an env var (refused v0.4.3)"),
    (r"(^|[\s`'\"(])\.env\b", ".env file (refused v0.4.3)"),
    (r"\$schema", "$schema key (refused v0.4.3)"),
    (r"(?-i:\$\{?[A-Z_][A-Z0-9_]{2,}\}?)", "shell variable (refused v0.4.2)"),
    (r"(^|\s|`)--[a-z][a-z0-9-]+", "command-line flag (refused v0.4.2)"),
    (r"`paubox\s+[a-z]", "literal paubox CLI command (refused v0.4.2); describe the command in prose"),
    (r"^```\s*(bash|sh|shell|zsh|console|terminal|powershell|cmd)\b", "shell code block (refused v0.4.2)"),
    (r"~/|\.config/|claude_desktop_config|\.claude/", "local config path (refused v0.4.2)"),
]
RULES = [(re.compile(p, re.I | re.M), why) for p, why in RULES]

URL_RE = re.compile(r"https?://[^\s)>\"'`\]]+")


def normalize_url(url):
    """Drop the query string, placeholders and trailing punctuation."""
    url = re.split(r"[?#<]", url, maxsplit=1)[0]
    return url.rstrip(".,;:!").rstrip("/")


def load_allowlist(path=ALLOWLIST):
    urls = set()
    for line in path.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            urls.add(normalize_url(line))
    return urls


def frontmatter_keys(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    return {k for k in re.findall(r"^([A-Za-z_][\w-]*):", m.group(1), re.M)}


def check_text(rel, text, allowed_urls):
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for rx, why in RULES:
            if rx.search(line):
                findings.append((rel, lineno, why))
        for url in URL_RE.findall(line):
            if normalize_url(url) not in allowed_urls:
                findings.append((rel, lineno,
                                 f"URL not in scripts/plugin-url-allowlist.txt: {normalize_url(url)}"))
    if rel.endswith("SKILL.md"):
        keys = frontmatter_keys(text)
        if keys is None:
            findings.append((rel, 1, "SKILL.md has no frontmatter"))
        elif keys - FRONTMATTER_KEYS:
            extra = ", ".join(sorted(keys - FRONTMATTER_KEYS))
            findings.append((rel, 1, f"frontmatter key(s) not accepted by the directory: {extra}"))
    return findings


def check_plugin(plugin_dir, allowed_urls):
    findings = []
    for path in sorted(p for p in plugin_dir.rglob("*") if p.is_file()):
        rel = path.relative_to(plugin_dir).as_posix()
        if not any(rx.match(rel) for rx in ALLOWED_FILES):
            findings.append((rel, 0, "file type not accepted in the plugin folder (see AGENTS.md)"))
            continue
        if rel in SKIP_TEXT:
            continue
        findings.extend(check_text(rel, path.read_text(encoding="utf-8"), allowed_urls))
    return findings


def main(argv):
    plugin_dir = Path(argv[1]).resolve() if len(argv) > 1 else DEFAULT_PLUGIN
    findings = check_plugin(plugin_dir, load_allowlist())
    for rel, lineno, why in findings:
        print(f"{rel}:{lineno}: {why}")
    if findings:
        print(f"\n{len(findings)} finding(s). The Claude directory has refused updates for each of these.",
              file=sys.stderr)
        return 1
    print("Plugin text check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
