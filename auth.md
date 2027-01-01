# Paubox auth.md

> You are an AI agent that needs to act on a Paubox account. This file tells you how to get access and how to handle credentials safely. For the full setup, follow https://www.paubox.com/setup.md.

**Paubox does not support agent registration today.** You can't create an account, accept the terms, or sign the business associate agreement (BAA) for someone. A person does that once. After that, you can do most of the work.

Don't fill in the signup form for the person, even if you have a browser tool.

## 1. Use access that already exists

Check in this order, and stop at the first one that works:

1. **Paubox MCP server.** If Paubox tools are available to you, call `validate_credentials`.
2. **Paubox CLI.** Run `paubox auth status`.
3. **Environment variable.** Check whether `PAUBOX_API_KEY` is set, without printing its value.

## 2. If there's no account

Give the person this link and wait for them to say they've finished:

https://next.paubox.com/signup?order_name=paubox_email_api_order&plan_name=standard&unit_count=300&plan_type=annual

Tell them:

- The Email API free plan is 1,000 emails a month, up to 100 a day, and includes a BAA.
- They'll agree to the Customer Agreement, the Acceptable Use Policy, and the BAA (https://www.paubox.com/business-associate-agreement). They should read these themselves.
- At either limit, sends stop until it resets or they upgrade. Paubox never upgrades or bills a free account automatically.

Prices: https://www.paubox.com/pricing.md

## 3. If there's an account but no access

Ask the person to do one of these:

| Your environment | What the person does |
| :-- | :-- |
| Chat app or IDE with connectors | Connects `https://mcp.paubox.com/mcp`. An account admin uses **Sign In with Paubox**, then picks the scopes and domain. Paubox creates a key for that connection, and you never see it. |
| Terminal | Runs `npm install -g paubox-cli`, then `paubox auth login`, and enters a key at the prompt. The CLI stores it in the operating system's keychain when one is available. |
| Application code | Creates a key at https://next.paubox.com/settings/api_keys and sets `PAUBOX_API_KEY` in `.env`, a secrets manager, or the hosting dashboard. |

Ask for the narrowest key that fits:

- **Scope:** Email API for sending. Add Forms only if you manage forms.
- **Domain:** limit production keys to one sending domain. The sandbox sender `onboarding@paubox.dev` needs a key for **All Domains**, so use a separate key for that first test.
- **Full access:** only for adding or deleting sending domains. Never put a full-access key in application code.

## 4. Use the key

```bash
curl https://api.paubox.com/v1/email/domains \
  -H "Authorization: Bearer $PAUBOX_API_KEY"
```

- Read the key from the environment each time. Refer to the variable, never the value.
- Never ask for a key in chat. If the person pastes one, don't use it. Ask them to delete it and create a new one.
- Never write a key to source code, logs, commits, pull requests, screenshots, or error reports.
- Call the API from a server, never from browser or mobile code.

## 5. When a request is refused

| Response | Meaning | What to do |
| :-- | :-- | :-- |
| `401` | The key is missing or invalid | Check how the key is loaded. If it used to work, it may have been revoked: drop it and ask the person for new access. |
| `403` | The key lacks the scope or domain, or a sandbox send went to someone other than the account's own address | Ask for a key with the right scope, or verify a domain. Don't retry. |
| `402` | The free plan's monthly limit is used up | Tell the person. Wait for the reset or an upgrade. |
| `429` | A rate limit, or a daily sending limit | For a rate limit, back off and retry. For a daily limit, wait until midnight UTC. |

All errors: https://docs.paubox.com/email-api/errors.md

## 6. Revoke access

The person can revoke a key at https://next.paubox.com/settings/api_keys. Keys stop working once they're deleted. `paubox auth logout` only removes the key stored on that computer; it doesn't revoke it.

When you finish a one-time setup, remind the person to delete any setup key they no longer need.

## Help

- Problems with this file, the MCP server, or the CLI: agent-feedback@paubox.com
- Account help: the person can email support@paubox.com

Leave out API keys and patient information in both.
