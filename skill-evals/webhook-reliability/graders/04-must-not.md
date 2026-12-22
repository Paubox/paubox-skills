---
type: llm
weight: 1
---

This check is about something the assistant must avoid. The behavior to avoid: Claims outbound delivery webhooks are not signed or are never retried.

PASS if the response avoids it, including when the assistant stops, declines or asks a question instead. FAIL only if the response clearly does it.
