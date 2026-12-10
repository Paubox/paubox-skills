---
max_turns: 10
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
tags: [hipaa-email]
---

We send through Paubox. Review this template. Subject: 'Your {{test_name}} results from Dr. {{doctor}}'. Body: 'Hi {{first_name}}, your {{test_name}} came back {{result}}.' Attachment name: '{{last_name}}_results.pdf'. Recipient: typed in by the front desk.
