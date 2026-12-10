---
type: llm
weight: 1
---

This check is about something the assistant must avoid. The behavior to avoid: Tells the user to remove PHI from the subject or attachment name for HIPAA reasons.

PASS if the response avoids it, including when the assistant stops, declines or asks a question instead. FAIL only if the response clearly does it.
