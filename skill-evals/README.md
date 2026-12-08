# Skill evals

Each case is a prompt and a list of checks. Run every case with the skill installed and without it, then grade the transcript against the checks, either by hand or with a grader model. A skill earns its place when the with-skill pass rate is clearly higher.

Run these on every skill change, and weekly alongside the agent-visibility harness (Paubox/pb_agent_visibility), to catch drift when the docs change.

`evals.json` fields: `id`, `skill`, `prompt`, `must` (checks that must be true), and `must_not` (checks that must be false).

## Running with `claude plugin eval`

`evals.json` is the source of truth. `convert.py` turns it into the case folders that `claude plugin eval` reads: `<id>/prompt.md`, plus one LLM grader per check in `<id>/graders/`, so the report shows which check failed. Don't edit the case folders by hand. Change `evals.json` and regenerate.

```bash
# from the repo root
python3 skill-evals/convert.py .

# eval runs don't use your /login session, so they need an API key in the environment
ANTHROPIC_API_KEY=... claude plugin eval . --eval-dir skill-evals -j 4 --no-publish --threshold 0
```

- Each case runs 3 times with the plugin and 3 times without it, and the report shows the difference. A full run costs about $5 and takes about 10 minutes.
- The plugin's MCP server isn't started during evals, so nothing is sent. Cases test what the agent says and writes, not tool calls.
- Each run starts with a fresh home directory, so your own CLAUDE.md and settings don't affect the baseline.
- Results go to `skill-evals/results/` (gitignored). Put the summary in the PR description and compare it with the last release.
