# Skill evals

Each case is a prompt and a list of checks. Run every case with the skill installed and without it, then grade the transcript against the checks, either by hand or with a grader model. A skill earns its place when the with-skill pass rate is clearly higher.

Run these on every skill change, and weekly alongside the agent-visibility harness (Paubox/pb_agent_visibility), to catch drift when the docs change.

`evals.json` fields: `id`, `skill`, `prompt`, `must` (checks that must be true), and `must_not` (checks that must be false).
