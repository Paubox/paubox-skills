---
max_turns: 10
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
tags: [paubox]
---

Our Node job sends results-ready emails through the Paubox Email API. Sometimes the request times out and we can't tell whether the email went out. How should we retry without patients getting it twice?
