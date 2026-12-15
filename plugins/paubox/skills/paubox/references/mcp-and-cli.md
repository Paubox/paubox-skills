# Paubox MCP server and CLI

## MCP server

- Hosted, streamable HTTP: `https://mcp.paubox.com/mcp`. This plugin registers it for you.
- Local alternative: a Paubox MCP server that runs on the person's own machine with their key. See https://docs.paubox.com/mcp-server/quickstart
- Auth over HTTP: the client shows a "Configure Paubox" form and the **person** enters their key, or the client sets the `x-paubox-api-key` header. No tool takes the key as a parameter, so it never passes through your context.
- Auth with Sign In with Paubox: on the Configure Paubox page, a Paubox account admin approves the connection, which creates a key just for it.
- 59 tools in these areas: Email (`send_secure_email`, `check_email_status`, `validate_credentials`), Scheduling (`schedule_email`, `get_scheduled_email`, `reschedule_email`, `cancel_scheduled_email`), Sending domains (`add_sending_domain`, `verify_sending_domain`, `get_sending_domain`, `list_sending_domains`, `delete_sending_domain`; adding and deleting need a full-access key), Receiving (domains, mailboxes, `list_received_emails`, `get_received_email`, attachments), Forms (`get_form`, `submit_form`; managing forms needs a `forms`-scoped key), legacy Email Marketing (subscribers, lists, campaign analytics), Webhooks (`create_webhook_endpoint` and the rest), Account as code (`pull_project_config`, `plan_project_config`, `apply_project_config`), and Feedback (`submit_feedback`).
- The Email Marketing tools use the legacy Marketing API (`https://api.paubox.com/v1/marketing`), which is retired on January 31, 2027. Marketing is now part of the Email API at `https://api.paubox.com/v1/email` (contacts, segments, topics, broadcasts, automations) and works with an Email API key: https://docs.paubox.com/email-api/marketing.md
- Full parameter reference: https://docs.paubox.com/mcp-server/tools.md

`send_secure_email` specifics:
- `message` (plain text) is required. Pass `html` separately for real markup: markup placed in `message` gets escaped and shows up as literal text. `html` isn't sanitized, so send only markup you control.
- `idempotencyKey` makes the call safe to retry: calling again with the same key returns the original tracking ID instead of sending a second email. Build it from the task (`results-<record id>`) and pass the same key if you retry after an error or timeout. Reusing a key with different content is rejected.
- `externalId` is the recipient's record ID in the person's system. `check_email_status` returns it. Never put PHI in it.
- `idempotencyKey` and `externalId` are in current versions of the MCP server. If your connection's `send_secure_email` doesn't list `idempotencyKey`, it's an older server: don't auto-retry an ambiguous failure, check status first. `schedule_email` takes no key.
- `forceSecureNotification: true` delivers through the Paubox Secure Message Center no matter what the recipient's settings are.
- Attachments: `fileName` must be a bare filename (not a path) and `content` is Base64 with no `data:` prefix. The limit is 25 MB in total, which is lower than the REST API's.

Usage rules:
- Call `validate_credentials` first if a send fails with `401` or `403`.
- After `send_secure_email`, keep the returned tracking ID and report it to the person.
- Get explicit approval before `send_secure_email` to a real recipient, before any marketing send, and before any create or delete call.
- If the person plans to discuss PHI with you, they need a BAA with your AI provider as well. Paubox's BAA covers email delivery, not your context window.

## CLI

The Paubox CLI covers the same API from scripts, cron jobs and CI. Exact commands and options are in its reference: https://docs.paubox.com/cli/commands.md

- **Signing in:** the person signs in with the CLI's auth login command, which prompts for the key and keeps it in the operating system's secure storage. A separate `forms`-scoped key can be stored for form management. Never ask for the key in chat.
- **What it covers:** sending and delivery status; scheduled email (send, status, reschedule, cancel); sending domains (list, add, get, verify, delete; adding prints the DKIM, SPF and DMARC records and is safe to retry; add and delete need a full-access key); receiving domains, mailboxes and inbound email; Paubox Forms (public get and submit need no key, management needs the `forms`-scoped key); and webhooks (creating one prints the signing secret once).
- **Diagnostics:** its doctor command checks the Node.js version, where the key is stored, base-URL overrides and whether each API is reachable. Use it first when something fails in a way that isn't an API error.

For scripts and agents:
- The JSON output option gives machine-readable results. Results go to stdout and errors to stderr, even in JSON mode, so stdout always parses.
- Exit codes are stable: `0` success, `2` auth, `3` validation (fix the command; nothing was sent), `4` API error, `5` network, `6` config.
- Every failure that reached Paubox prints a `Request ID: pbcli-…`. Report it to the person; support can find the request with it.
- In current versions of the CLI, every send carries an idempotency key (a new one per run unless you set one) and retries timeouts, connection errors, `429`, `502`, `503` and `504` on its own without sending twice.
- In scripts and CI, set the idempotency key from your own data (for example `shipped-` plus the order ID), so re-running the whole script is safe too. If a run gives up on a network error, run it again with the same key.
- Scheduling a send takes no idempotency key. After a timed-out schedule request, check the schedule's status before trying again.
