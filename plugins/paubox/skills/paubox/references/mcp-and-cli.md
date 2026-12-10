# Paubox MCP server and CLI

## MCP server

- Hosted, streamable HTTP: `https://mcp.paubox.com/mcp`. This plugin registers it for you.
- Stdio alternative: the `@paubox/mcp` npm package, run with `PAUBOX_API_KEY` in the environment. Needs Node.js 22 or later. Setup: https://docs.paubox.com/mcp-server/quickstart
- Auth over HTTP: the client shows a "Configure Paubox" form and the **person** enters their key, or the client sets the `x-paubox-api-key` header. No tool takes the key as a parameter, so it never passes through your context.
- Auth with Sign In with Paubox: on the Configure Paubox page, a Paubox account admin approves the connection, which creates a key just for it.
- 55 tools in these areas: Email (`send_secure_email`, `check_email_status`, `validate_credentials`), Scheduling (`schedule_email`, `get_scheduled_email`, `reschedule_email`, `cancel_scheduled_email`), Sending domains (`add_sending_domain`, `verify_sending_domain`, `get_sending_domain`, `list_sending_domains`, `delete_sending_domain`; adding and deleting need a full-access key), Receiving (domains, mailboxes, `list_received_emails`, `get_received_email`, attachments), Forms (`get_form`, `submit_form`; managing forms needs a `forms`-scoped key), Email Marketing (subscribers, lists, campaign analytics), and Webhooks (`create_webhook_endpoint` and the rest).
- Full parameter reference: https://docs.paubox.com/mcp-server/tools.md

`send_secure_email` specifics:
- `message` (plain text) is required. Pass `html` separately for real markup: markup placed in `message` gets escaped and shows up as literal text. `html` isn't sanitized, so send only markup you control.
- `idempotencyKey` makes the call safe to retry: calling again with the same key returns the original tracking ID instead of sending a second email. Build it from the task (`results-<record id>`) and pass the same key if you retry after an error or timeout. Reusing a key with different content is rejected.
- `externalId` is the recipient's record ID in the person's system. `check_email_status` returns it. Never put PHI in it.
- `idempotencyKey` and `externalId` are in `@paubox/mcp` 2.4.0 and later. If your connection's `send_secure_email` doesn't list `idempotencyKey`, it's an older server: don't auto-retry an ambiguous failure, check status first. `schedule_email` takes no key.
- `forceSecureNotification: true` delivers through the Paubox Secure Message Center no matter what the recipient's settings are.
- Attachments: `fileName` must be a bare filename (not a path) and `content` is Base64 with no `data:` prefix. The limit is 25 MB in total, which is lower than the REST API's.

Usage rules:
- Call `validate_credentials` first if a send fails with `401` or `403`.
- After `send_secure_email`, keep the returned tracking ID and report it to the person.
- Get explicit approval before `send_secure_email` to a real recipient, before any marketing send, and before any create or delete call.
- If the person plans to discuss PHI with you, they need a BAA with your AI provider as well. Paubox's BAA covers email delivery, not your context window.

## CLI

```bash
# Install the CLI as shown at https://docs.paubox.com/cli/installation (Node.js >= 20.12.0 or Homebrew)
paubox auth login              # the person runs this; it prompts for the key and stores it in the OS keychain
paubox auth status
paubox send --to a@example.com --from no-reply@notify.example.com \
  --subject "Your prescription has shipped" --html "<p>Your order shipped today.</p>" \
  --idempotency-key "shipped-$ORDER_ID" --external-id "$RECORD_ID"
paubox status <tracking-id>
```

- `paubox auth set-forms-key` stores a separate `forms`-scoped key.
- On Linux without `libsecret`, credentials go to `~/.config/paubox/config.json` (mode 0600). Keep that file out of backups and source control.

Other commands:

| Command | What it does |
| :-- | :-- |
| `paubox domains list` / `add` / `get` / `verify` / `delete` | Manage sending domains. `add` prints the DKIM, SPF and DMARC records to publish and is safe to retry; `add` and `delete` need a full-access key |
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
- From `paubox-cli` 2.3.0, every `paubox send` carries an idempotency key (a new one per run unless you pass `--idempotency-key`) and retries timeouts, connection errors, `429`, `502`, `503` and `504` on its own without sending twice.
- In scripts, cron and CI, pass `--idempotency-key` built from your own data, so re-running the whole script is safe too. If a run gives up on a network error, run it again with the same key.
- `paubox schedule send` takes no key. After a timed-out schedule, check with `paubox schedule status` before trying again.
- Command reference: https://docs.paubox.com/cli/commands.md
