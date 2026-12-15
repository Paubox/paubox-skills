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
- No install commands (`npm install`, `npx`, `brew install`) in skills: link to the docs page that shows them.
- No real keys, and no instructions to read a key from the user's machine. The MCP server signs in through the connection.

Run the directory's validation on a branch before releasing a change to this folder.

## Gemini CLI extension

`gemini-extension.json`, `GEMINI.md` and the `skills` symlink (to `plugins/paubox/skills`) make the repo root a Gemini CLI extension. Keep the symlink relative and don't replace it with a copy. Check changes with `gemini extensions validate .`.

## Rules for skill content

- Every factual claim about Paubox (endpoints, limits, statuses, error codes) must match docs.paubox.com. When the docs change, update the skill in the same week.
- No PHI anywhere, including examples. Use made-up names and generic clinics ("Example Clinic").
- Never show an API key in an example other than as an env var or a placeholder.
- Keep SKILL.md short. Put detail in `references/` and load it only when it's needed.
- Bump `metadata.version` in SKILL.md and `version` in all five manifests (`plugin.json`, `.cursor-plugin/plugin.json`, `plugins/paubox/.claude-plugin/plugin.json`, `gemini-extension.json`, `.gemini-plugin/plugin.json`) on every release.

## Before merging

Run the evals in `skill-evals/` (see that folder's README) and compare the results with the last release.
