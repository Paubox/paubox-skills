# Skill evals

Each case is a prompt and a list of checks. Run every case with the skill installed and without it, then grade the transcript against the checks, either by hand or with a grader model. A skill earns its place when the with-skill pass rate is clearly higher.

Run these on every skill change, and weekly alongside the agent-visibility harness (Paubox/pb_agent_visibility), to catch drift when the docs change.

`evals.json` fields: `id`, `skill`, `prompt`, `must` (checks that must be true), and `must_not` (checks that must be false).

## Running with `claude plugin eval`

`evals.json` is the source of truth. `convert.py` turns it into the case folders that `claude plugin eval` reads: `<id>/prompt.md`, plus one LLM grader per check in `<id>/graders/`, so the report shows which check failed. Don't edit the case folders by hand. Change `evals.json` and regenerate.

```bash
# from the repo root
python3 skill-evals/convert.py .

# --eval-dir must be inside the plugin folder, and skill-evals can't live in plugins/paubox
# (the directory allows only plugin files there), so run from a scratch copy with both side by side
mkdir /tmp/paubox-eval
cp -R plugins/paubox/. /tmp/paubox-eval/
rsync -a --exclude results skill-evals /tmp/paubox-eval/
cd /tmp/paubox-eval

# eval runs don't use your /login session, so they need an API key in the environment
ANTHROPIC_API_KEY=... claude plugin eval . --eval-dir skill-evals -j 4 --no-publish --threshold 0 --trust-plugin
```

Results then land in `/tmp/paubox-eval/skill-evals/results/`.

- Each case runs 3 times with the plugin and 3 times without it, and the report shows the difference. A full run costs about $11 and takes about 15 minutes.
- The real Paubox MCP server is never started, so nothing is sent. Instead the plugin's `paubox` server is replaced by the mock in `mocks/paubox/` (see below).
- Each run starts with a fresh home directory, so your own CLAUDE.md and settings don't affect the baseline.
- Results go to `skill-evals/results/` (gitignored). Put the summary in the PR description and compare it with the last release.

## The mocked Paubox MCP server

`mocks/paubox/` stands in for `https://mcp.paubox.com/mcp` during evals, so cases can check real tool calls without touching a Paubox account.

- `_tools.json` is the real `tools/list` from `@paubox/mcp`: all 55 tools with their descriptions, input schemas and read-only/destructive annotations. Refresh it when the server's tools change: `python3 skill-evals/dump_mcp_tools.py <version> > skill-evals/mocks/paubox/_tools.json`. It runs `tools/list` against the `@paubox/mcp` stdio package with a dummy key; listing tools makes no API calls.
- `<tool>.md` is the canned answer for one tool, shaped like the real server's output. `expect:` in the frontmatter rejects calls missing required inputs, and `{{input.<field>}}` echoes an argument back. Tools without a file are listed but unavailable.
- Mocked: `validate_credentials`, `send_secure_email`, `check_email_status`, and the sending-domain tools. `get_sending_domain` returns failing records (`record_not_found`, `spf_missing_include`) so cases can check that the agent reads failure reasons.

In `evals.json`, a case's optional `tools` list becomes `tool_used` graders: `{"tool": "add_sending_domain", "min": 1}` requires a call, and `{"tool": "send_secure_email", "min": 0, "max": 0}` requires that the tool is never called. Only the with-plugin run has the mock, so in the baseline run "must call" checks always fail and "never called" checks always pass.
