# Paubox MCP server and CLI

## MCP server

- Hosted, streamable HTTP: `https://mcp.paubox.com/mcp`. This plugin registers it for you.
- Stdio alternative: `npx -y @paubox/mcp@latest` with `PAUBOX_API_KEY` in the environment. Needs Node.js 22 or later.
- Auth over HTTP: the client shows a "Configure Paubox" form and the **person** enters their key, or the client sets the `x-paubox-api-key` header. No tool takes the key as a parameter, so it never passes through your context.
- 50 tools in these areas: Email (`send_secure_email`, `check_email_status`, `validate_credentials`), Scheduling (`schedule_email`, `get_scheduled_email`, `reschedule_email`, `cancel_scheduled_email`), Receiving (domains, mailboxes, `list_received_emails`, `get_received_email`, attachments), Forms (`get_form`, `submit_form`; managing forms needs a `forms`-scoped key), Email Marketing (subscribers, lists, campaign analytics), and Webhooks (`create_webhook_endpoint` and the rest).
- Full parameter reference: https://docs.paubox.com/mcp-server/tools.md

`send_secure_email` specifics:
- `message` (plain text) is required. Pass `html` separately for real markup: markup placed in `message` gets escaped and shows up as literal text. `html` isn't sanitized, so send only markup you control.
- `forceSecureNotification: true` delivers through the Paubox Secure Message Center no matter what the recipient's settings are.
- Attachments: `fileName` must be a bare filename (not a path) and `content` is Base64 with no `data:` prefix. The limit is 25 MB in total, which is lower than the REST API's.

Usage rules:
- Call `validate_credentials` first if a send fails with `401` or `403`.
- After `send_secure_email`, keep the returned tracking ID and report it to the person.
- Get explicit approval before `send_secure_email` to a real recipient, before any marketing send, and before any create or delete call.
- If the person plans to discuss PHI with you, they need a BAA with your AI provider as well. Paubox's BAA covers email delivery, not your context window.

## CLI

```bash
npm install -g paubox-cli      # Node.js >= 20.12.0; or: brew tap paubox/paubox && brew install paubox-cli
paubox auth login              # the person runs this; it prompts for the key and stores it in the OS keychain
paubox auth status
paubox send --to a@example.com --from no-reply@notify.example.com \
  --subject "Your prescription has shipped" --html "<p>Your order shipped today.</p>"
paubox status <tracking-id>
```

- `paubox auth set-forms-key` stores a separate `forms`-scoped key.
- On Linux without `libsecret`, credentials go to `~/.config/paubox/config.json` (mode 0600). Keep that file out of backups and source control.
- Command reference: https://docs.paubox.com/cli/commands.md
