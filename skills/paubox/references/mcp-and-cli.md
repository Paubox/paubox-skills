# Paubox MCP server and CLI

## MCP server

- Hosted, streamable HTTP: `https://mcp.paubox.com/mcp`. This plugin registers it for you.
- Stdio alternative: `npx -y @paubox/mcp@latest` with `PAUBOX_API_KEY` in the environment. Needs Node.js 22 or later.
- Auth over HTTP: connecting opens a "Configure Paubox" page. The **person** clicks **Sign In with Paubox** and approves the connection in their Paubox account, choosing its scopes and sending domain, or pastes an existing key instead. Only an account admin can approve. Each approval creates an API key named for the connection, which the person can delete in Settings > API Keys to revoke access. Clients can also set the `x-paubox-api-key` header. No tool takes the key as a parameter, so it never passes through your context.
- 55 tools in these areas: Email (`send_secure_email`, `check_email_status`, `validate_credentials`), Sending domains (`list_sending_domains`, `add_sending_domain`, `get_sending_domain`, `verify_sending_domain`, `delete_sending_domain`), Scheduling (`schedule_email`, `get_scheduled_email`, `reschedule_email`, `cancel_scheduled_email`), Receiving (domains, mailboxes, `list_received_emails`, `get_received_email`, attachments), Forms (`get_form`, `submit_form`; managing forms needs a `forms`-scoped key), Email Marketing (subscribers, lists, campaign analytics), and Webhooks (`create_webhook_endpoint` and the rest).
- Full parameter reference: https://docs.paubox.com/mcp-server/tools.md

`send_secure_email` specifics:
- `message` (plain text) is required. Pass `html` separately for real markup: markup placed in `message` gets escaped and shows up as literal text. `html` isn't sanitized, so send only markup you control.
- `forceSecureNotification: true` delivers through the Paubox Secure Message Center no matter what the recipient's settings are.
- Always pass `idempotencyKey`, derived from the task (for example `<workflowId>-<contactId>-<step>`). If the call times out, retry with the same key: Paubox returns the original tracking ID instead of sending twice. Use a new key for each different message.
- `externalId` takes the recipient's record ID in the person's system. `check_email_status` returns it. Never put PHI in it.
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

Other commands:

| Command | What it does |
| :-- | :-- |
| `paubox schedule send` / `status` / `reschedule` / `cancel` | Schedule email for later delivery and manage it before it goes out |
| `paubox receiving domains` / `mailboxes` / `emails` | Manage receiving domains and mailboxes, and read inbound email |
| `paubox forms get` / `submit` | Public form fetch and submit; no key needed |
| `paubox forms list` / `submissions` / `export-csv` / `export-pdf` / `create` / `update` / `archive` / `copy` | Form management; needs the `forms`-scoped key |
| `paubox webhooks list` / `create` / `get` / `update` / `delete` | Webhook subscriptions. `create` prints the signing secret once; save it then |
| `paubox doctor` | Checks Node.js, where credentials are stored, base-URL overrides, and whether each API is reachable. Run it first when something fails in a way that isn't an API error |

For scripts and agents:
- Add `--json` to any command for machine-readable output. Results go to stdout and errors to stderr, even with `--json`, so stdout always parses.
- Exit codes are stable: `0` success, `2` auth, `3` validation (fix the command; nothing was sent), `4` API error, `5` network, `6` config.
- Every failure that reached Paubox prints a `Request ID: pbcli-…`. Report it to the person; support can find the request with it.
- `paubox send` (2.3.0 and later) sends an idempotency key every time and retries timeouts and `502`/`503`/`504` itself without sending twice. In scripts, pass `--idempotency-key` built from your own data (for example `results-$RECORD_ID`) so re-running the whole script is safe too, and `--external-id` for your record ID.
- Command reference: https://docs.paubox.com/cli/commands.md
