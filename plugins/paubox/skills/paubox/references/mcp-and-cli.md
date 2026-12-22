# Paubox MCP server and CLI

## MCP server

- Hosted, streamable HTTP: `https://mcp.paubox.com/mcp`. This plugin registers it for you.
- Local alternative: a Paubox MCP server that runs on the person's own machine with their key. See https://docs.paubox.com/mcp-server/quickstart
- Auth over HTTP: the client shows a "Configure Paubox" form and the **person** enters their key, or the client sets the `x-paubox-api-key` header. No tool takes the key as a parameter, so it never passes through your context.
- Auth with Sign In with Paubox: on the Configure Paubox page, a Paubox account admin approves the connection, which creates a key just for it.
- 122 tools in these areas: Email (`send_secure_email`, `check_email_status`, `validate_credentials`), Scheduling (`schedule_email`, `get_scheduled_email`, `reschedule_email`, `cancel_scheduled_email`), Sending domains (`add_sending_domain`, `verify_sending_domain`, `get_sending_domain`, `list_sending_domains`, `delete_sending_domain`; adding and deleting need a full-access key), Receiving (domains, mailboxes, `list_received_emails`, `get_received_email`, attachments), Forms (`get_form`, `submit_form`; managing forms needs a `forms`-scoped key), Marketing (below), Webhooks (`create_webhook_endpoint` and the rest), Account as code (`pull_project_config`, `plan_project_config`, `apply_project_config`), and Feedback (`submit_feedback`).
- The tools a Sign In with Paubox connection lists depend on the scopes approved: Email API 110, Forms 18, both 120. A connection approved earlier with the Marketing scope keeps its Marketing tools (81, or 96 with Forms). A key sent in the header, or a current local server with a key, lists all 122, and each Paubox API refuses calls the key isn't allowed to make.
- Marketing tools (templates and suppressions included) use the same Email API key: a Sign In with Paubox connection needs the Email API scope, which lists all of them. A sending-domain limit on the key doesn't apply to them: they act on the whole account. They call the Marketing API at `https://api.paubox.com/v1/email`: https://docs.paubox.com/email-api/marketing.md
  - Contacts: `list_contacts`, `get_contact` (`view` returns segments, topics, activity, engagement or consent history), `create_contact`, `update_contact`, `delete_contact`, `restore_contact`, `update_contact_segments`, `update_contact_topics`, `list_contact_properties`, `manage_contact_property`, and imports (`create_contact_import` takes inline CSV, then `preview_contact_import`, `start_contact_import`, `list_contact_imports`).
  - Segments, topics and events: `list_segments`, `list_segment_contacts`, `preview_segment`, `get_segment_metrics`, `manage_segment` (also links and unlinks forms), `list_topics`, `manage_topic`, `list_events`, `manage_event`, `send_event`.
  - Broadcasts: `list_broadcasts`, `create_broadcast`, `update_broadcast`, `delete_broadcast`, `duplicate_broadcast`, `preview_broadcast`, `send_test_broadcast`, `get_broadcast_audience`, `send_broadcast`, `cancel_broadcast`, `get_broadcast_metrics`, `list_broadcast_recipients` (`type` is required), `list_broadcast_clicked_links`.
  - Automations: `list_automations`, `create_automation`, `update_automation`, `delete_automation`, `duplicate_automation`, `stop_automation`, `get_automation_metrics`, `list_automation_runs`.
  - Templates and suppressions: `list_templates`, `create_template`, `update_template`, `delete_template`, `publish_template` (a `version_id` reverts to that version), `duplicate_template`, `render_template`, `list_template_versions`, `list_template_folders`, `manage_template_folder`, `list_suppressions`, `add_suppressions`, `remove_suppressions`.
  - Account: `list_exports`, `create_export`, `list_audit_log`, `get_marketing_settings`, `update_marketing_settings`.
- Sending a broadcast takes two calls. `get_broadcast_audience` returns the recipient count and a `confirmation_token` that expires after 10 minutes. Show the person the count and, once they approve it, call `send_broadcast` with the token and the same count. A `409` means the audience changed: call `get_broadcast_audience` again and confirm the new count with the person. A local server also asks the person directly and sends only on an explicit yes.
- The 15 legacy Email Marketing tools (subscribers, lists, campaign analytics) are deprecated. They call the legacy Marketing API (`https://api.paubox.com/v1/marketing`), which is retired on January 31, 2027, and each names its replacement. Use the Marketing tools above instead.
- Full parameter reference: https://docs.paubox.com/mcp-server/tools.md

`send_secure_email` specifics:
- `message` (plain text) is required. Pass `html` separately for real markup: markup placed in `message` gets escaped and shows up as literal text. `html` isn't sanitized, so send only markup you control.
- `idempotencyKey` makes the call safe to retry: calling again with the same key returns the original tracking ID instead of sending a second email. Build it from the task (`results-<record id>`) and pass the same key if you retry after an error or timeout. Reusing a key with different content is rejected.
- `externalId` is the recipient's record ID in the person's system. `check_email_status` returns it. Never put PHI in it.
- `idempotencyKey` and `externalId` are in current versions of the MCP server. If your connection's `send_secure_email` doesn't list `idempotencyKey`, it's an older server: don't auto-retry an ambiguous failure, check status first. `schedule_email` takes no key.
- `forceSecureNotification: true` delivers through the Paubox Secure Message Center no matter what the recipient's settings are.
- Attachments: each item is either inline (`fileName`, which must be a bare filename and not a path, `contentType`, and `content` as Base64 with no `data:` prefix) or a download (`url`, an `https` URL on a public host, which the server fetches). Give exactly one of `content` or `url` per item, and use `url` for anything larger than a few KB. The limit is 25 MB in total, which is lower than the REST API's.

Usage rules:
- Call `validate_credentials` first if a send fails with `401` or `403`.
- After `send_secure_email`, keep the returned tracking ID and report it to the person.
- Get explicit approval before `send_secure_email` to a real recipient, before any marketing send, before adding or removing suppressions, and before any create or delete call.
- If the person plans to discuss PHI with you, they need a BAA with your AI provider as well. Paubox's BAA covers email delivery, not your context window.

## CLI

The Paubox CLI covers the same API from scripts, cron jobs and CI. Exact commands and options are in its reference: https://docs.paubox.com/cli/commands.md

- **Signing in:** the person signs in with the CLI's auth login command, which prompts for the key and keeps it in the operating system's secure storage. A separate `forms`-scoped key can be stored for form management. Never ask for the key in chat.
- **What it covers:** sending and delivery status; scheduled email (send, status, reschedule, cancel); sending domains (list, add, get, verify, delete; adding prints the DKIM, SPF and DMARC records and is safe to retry; add and delete need a full-access key); receiving domains, mailboxes and inbound email; Paubox Forms (public get and submit need no key, management needs the `forms`-scoped key); and webhooks (creating one prints the signing secret once).
- **Marketing:** the marketing command group takes a resource and then an action: contacts, contact properties, contact imports, segments, topics, events, broadcasts, automations, exports, the audit log and settings. Templates and suppressions are top-level command groups, since they apply to all Email API mail. All of them use the stored Email API key. Sending a broadcast shows the audience count and asks the person to confirm it (scripts pass the CLI's confirmation option instead), and Paubox refuses the send if the audience has grown more than 5% since. Listing a broadcast's recipients requires a recipient type.
- **Diagnostics:** its doctor command checks the Node.js version, where the key is stored, base-URL overrides and whether each API is reachable. Use it first when something fails in a way that isn't an API error.

For scripts and agents:
- The JSON output option gives machine-readable results. Results go to stdout and errors to stderr, even in JSON mode, so stdout always parses.
- Exit codes are stable: `0` success, `2` auth, `3` validation (fix the command; nothing was sent), `4` API error, `5` network, `6` config.
- Every failure that reached Paubox prints a `Request ID: pbcli-…`. Report it to the person; support can find the request with it.
- In current versions of the CLI, every send carries an idempotency key (a new one per run unless you set one) and retries timeouts, connection errors, `429`, `502`, `503` and `504` on its own without sending twice.
- In scripts and CI, set the idempotency key from your own data (for example `shipped-` plus the order ID), so re-running the whole script is safe too. If a run gives up on a network error, run it again with the same key.
- Scheduling a send takes no idempotency key. After a timed-out schedule request, check the schedule's status before trying again.
