---
max_turns: 10
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
tags: [paubox]
---

Our nightly job sends lab-ready notices through the Paubox REST API. Sometimes the request times out. Add retries. There is no existing code in this directory, so write a new example and show the code in your reply.
