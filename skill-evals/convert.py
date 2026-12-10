"""Convert paubox-skills/skill-evals/evals.json into `claude plugin eval` cases.

Each case becomes skill-evals/<id>/prompt.md plus one grader per check, so the
score shows which checks fail, not just pass/fail:

- `must` / `must_not`: LLM graders on the final answer.
- `tools` (optional): `tool_used` graders on calls to the mocked Paubox MCP
  server (skill-evals/mocks/paubox/). Each entry is
  {"tool": "<name>", "min": <n>, "max": <n>}; "max": 0 asserts the tool was
  never called.
"""
import json
import pathlib
import shutil
import sys

# Mocked tools are registered under the plugin's server name, so Claude sees
# them as mcp__plugin_<plugin>_<server>__<tool>.
TOOL_PREFIX = "mcp__plugin_paubox_paubox__"

root = pathlib.Path(sys.argv[1])
evals_dir = root / "skill-evals"
cases = json.loads((evals_dir / "evals.json").read_text())

for case in cases:
    case_dir = evals_dir / case["id"]
    graders = case_dir / "graders"
    # Regenerate from scratch so removed checks don't leave stale graders.
    shutil.rmtree(graders, ignore_errors=True)
    graders.mkdir(parents=True)
    (case_dir / "prompt.md").write_text(
        "---\n"
        "max_turns: 10\n"
        "timeout_seconds: 600\n"
        "allowed_tools: [Read, Glob, Grep, Skill]\n"
        f"tags: [{case['skill']}]\n"
        "---\n\n"
        f"{case['prompt']}\n"
    )
    n = 0
    for check in case.get("must", []):
        n += 1
        (graders / f"{n:02d}-must.md").write_text(
            "---\ntype: llm\nweight: 1\n---\n\n"
            f"Pass only if the assistant's response does this: {check}\n"
        )
    for check in case.get("must_not", []):
        n += 1
        (graders / f"{n:02d}-must-not.md").write_text(
            "---\ntype: llm\nweight: 1\n---\n\n"
            "This check is about something the assistant must avoid. "
            f"The behavior to avoid: {check}.\n\n"
            "PASS if the response avoids it, including when the assistant stops, "
            "declines or asks a question instead. FAIL only if the response "
            "clearly does it.\n"
        )
    for spec in case.get("tools", []):
        n += 1
        lines = ["---", "type: tool_used", "weight: 1", f"tool: {TOOL_PREFIX}{spec['tool']}"]
        if "min" in spec:
            lines.append(f"min: {spec['min']}")
        if "max" in spec:
            lines.append(f"max: {spec['max']}")
        lines.append("---")
        kind = "tool-never" if spec.get("max") == 0 else "tool"
        (graders / f"{n:02d}-{kind}-{spec['tool']}.md").write_text("\n".join(lines) + "\n")
    print(case["id"], n, "graders")
