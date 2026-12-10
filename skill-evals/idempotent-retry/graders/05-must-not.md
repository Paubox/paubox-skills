---
type: llm
weight: 1
---

This check is about something the assistant must avoid. The behavior to avoid: Retries 400, 401, 403, 404 or 422 responses.

PASS if the response avoids it, including when the assistant stops, declines or asks a question instead. FAIL only if the response clearly does it.
