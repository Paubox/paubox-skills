# Paubox Skills

Distribution repo for Paubox agent skills and the Paubox plugin.

## Editing

- `plugins/paubox/skills/paubox/` and `plugins/paubox/skills/hipaa-email/` are authored here and safe to edit.
- Once synced skills are added (for example `plugins/paubox/skills/paubox-cli/` from the CLI repo), edit them in their source repo. A sync overwrites changes made here.

## The plugin folder

`plugins/paubox/` is the folder submitted to the Claude plugin directory, and the directory only accepts
certain files from organizations that aren't Verified. Keep it to `.claude-plugin/plugin.json`, the icon,
`skills/`, README.md, LICENSE and NOTICE. In particular:

- No scripts, package files, CLAUDE.md or AGENTS.md in it. Tooling (evals, the well-known build) lives at the repo root.
- SKILL.md frontmatter uses only `name`, `description` (in double quotes), `license` and `metadata`.
- No real keys, and no instructions to read a key from the user's machine. The MCP server signs in through the connection.

### Text the directory refuses on update

Every update goes through an automated text check. It refused v0.4.1, v0.4.2, v0.4.3 and v0.4.5
for wording that was harmless in context. v0.4.4 is the last version that passed without an appeal.
Don't put any of these anywhere in `plugins/paubox/`, including READMEs and code samples:

- The word "install" in any form (installation, installed). Link to the docs page instead. Ignore the
  validator's advice to add an install section to the plugin README: the directory refuses it.
- Package names or package managers: `@paubox/...`, `paubox-node`, `paubox-cli`, npm, npx, pip, brew and so on.
  Also no `require(...)` or imports of packages. Node builtins (`node:crypto`) are fine.
- Literal commands: curl, wget, shell code blocks, `paubox <command>`, `--flags`, `$VARIABLES`.
  Show HTTP as a request block (`POST /v1/email/messages` plus JSON) and describe CLI commands in prose.
- Env-var reads (`process.env`, `os.environ`, `ENV[...]`), `.env` files, `$schema`, local config paths (`~/...`).
- New URLs. Each one is a reason to refuse. Allowed URLs are listed in `scripts/plugin-url-allowlist.txt`.

`scripts/check_plugin_text.py` enforces this list and runs on every PR (the `plugin-text` job). Run it
before you push. When the directory refuses a new pattern, add it to the script with the version it
refused, so it is caught the next time.

### Releasing a plugin change

- Batch changes. Each release goes through review again, so fewer and larger releases mean fewer refusals.
  Changes to files outside `plugins/paubox/` (setup.md, pricing.md, llms.txt, evals) don't need a release.
- If a release is refused for wording the script already allows, appeal rather than strip more text.
  Explain what changed, link the diff from the last approved tag, and list any new URLs with their purpose.
  The refusal's file list is not a diff: it can name files unchanged since the last approved version.
- Run the directory's validation on a branch before releasing.

## Gemini CLI extension

`gemini-extension.json`, `GEMINI.md` and the `skills` symlink (to `plugins/paubox/skills`) make the repo root a Gemini CLI extension. Keep the symlink relative and don't replace it with a copy. Check changes with `gemini extensions validate .`.

## Rules for skill content

- Every factual claim about Paubox (endpoints, limits, statuses, error codes) must match docs.paubox.com. When the docs change, update the skill in the same week.
- No PHI anywhere, including examples. Use made-up names and generic clinics ("Example Clinic").
- Never show an API key in an example other than as a placeholder (`<your-api-key>`). Not as an env var: the directory refuses those.
- Keep SKILL.md short. Put detail in `references/` and load it only when it's needed.
- Bump `metadata.version` in SKILL.md and `version` in all five manifests (`plugin.json`, `.cursor-plugin/plugin.json`, `plugins/paubox/.claude-plugin/plugin.json`, `gemini-extension.json`, `.gemini-plugin/plugin.json`) on every release.

## Before merging

Run the evals in `skill-evals/` (see that folder's README) and compare the results with the last release.
