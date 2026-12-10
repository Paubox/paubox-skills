"""Convert paubox-skills/skill-evals/evals.json into `claude plugin eval` cases.

Each case becomes skill-evals/<id>/prompt.md plus one LLM grader per
must / must_not check, so the score shows which checks fail, not just pass/fail.
"""
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
evals_dir = root / "skill-evals"
cases = json.loads((evals_dir / "evals.json").read_text())

for case in cases:
    case_dir = evals_dir / case["id"]
    graders = case_dir / "graders"
    graders.mkdir(parents=True, exist_ok=True)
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
    print(case["id"], n, "graders")
