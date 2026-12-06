# Paubox Skills

Distribution repo for Paubox agent skills and the Paubox plugin.

## Editing

- `skills/paubox/` and `skills/hipaa-email/` are authored here and safe to edit.
- Once synced skills are added (for example `skills/paubox-cli/` from the CLI repo), edit them in their source repo. A sync overwrites changes made here.

## Rules for skill content

- Every factual claim about Paubox (endpoints, limits, statuses, error codes) must match docs.paubox.com. When the docs change, update the skill in the same week.
- No PHI anywhere, including examples. Use made-up names and generic clinics ("Example Clinic").
- Never show an API key in an example other than as an env var or a placeholder.
- Keep SKILL.md short. Put detail in `references/` and load it only when it's needed.
- Bump `metadata.version` in SKILL.md and `version` in all three manifests on every release.

## Before merging

Run the evals in `skill-evals/` (see that folder's README) and compare the results with the last release.
