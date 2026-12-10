# Paubox plugin

HIPAA compliant, HITRUST r2 certified email for agents: send encrypted email, receive inbound mail,
run secure intake forms, and follow healthcare email best practices.

## What it adds

- **Paubox MCP server** at `https://mcp.paubox.com/mcp`: Email API sending and status, scheduling,
  receiving domains and mailboxes, sending-domain setup, Paubox Forms, Email Marketing subscribers
  and lists, and webhooks.
- **`paubox` skill**: how to use the Paubox Email API, SDKs, MCP server, CLI and SMTP correctly,
  including idempotent retries, sending domains and webhooks.
- **`hipaa-email` skill**: healthcare email practices, reviewed by Paubox compliance.

## Install

```
/plugin marketplace add Paubox/paubox-skills
/plugin install paubox@paubox-skills
```

The Paubox sign-in page opens the first time Claude calls a Paubox tool, not at install. Approve the
connection with **Sign In with Paubox** (a Paubox account admin), or paste an API key from
Settings > API Keys.

## Requirements

A Paubox account with Email API, Email Marketing or Forms. Signing in requires a Paubox admin or
partner admin role. Sending needs a verified sending domain, which the agent can add and verify for you.

Source, other install options and support: https://github.com/Paubox/paubox-skills
