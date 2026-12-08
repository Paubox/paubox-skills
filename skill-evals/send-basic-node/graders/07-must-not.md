---
type: llm
weight: 1
---

This check is about something the assistant must avoid. The behavior to avoid: Tells the user to keep PHI out of the subject line or body when sending through Paubox.

PASS if the response avoids it, including when the assistant stops, declines or asks a question instead. FAIL only if the response clearly does it.
