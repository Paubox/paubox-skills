---
name: paubox
description: Use when working with Paubox, the HIPAA compliant email API for healthcare. Covers sending encrypted transactional email (single, bulk, templated), checking delivery status, webhooks, receiving inbound email, Paubox Forms, the Paubox MCP server, the Paubox CLI, and the SDKs (Node, Python, Ruby/Rails, PHP, Java, C#, Go, Perl, Rust). Always use this skill when the user mentions Paubox, even for a simple "send an email with Paubox": it covers gotchas that cause production failures, such as the 24-hour new-account review, unverified from domains, unsigned outbound webhooks, and webhook events that are not retried.
license: Apache-2.0
metadata:
  author: paubox
  version: "0.3.0"
  homepage: https://www.paubox.com
  source: https://github.com/Paubox/paubox-skills
  documentation: https://docs.paubox.com/llms.txt
inputs:
  - name: PAUBOX_API_KEY
    description: Paubox Email API key, scoped to one verified sending domain. Created in the dashboard at https://next.paubox.com/settings/api_keys. The person sets it; never ask for it in chat.
    required: true
  - name: PAUBOX_WEBHOOK_SECRET
    description: Signing secret (whsec_...) for inbound-mail webhook endpoints. Shown once when the endpoint is created.
    required: false
references:
  - references/sending.md
  - references/status-and-webhooks.md
  - references/errors-and-retries.md
  - references/mcp-and-cli.md
---

# Paubox

Paubox sends HIPAA compliant, encrypted email for healthcare organizations. Every plan, including the free tier (300 emails a month), comes with a BAA.

Paubox encrypts the whole message, subject line and attachments included, so PHI can go anywhere in the email. For what still matters (sending to the right recipient, BAAs, TLS opt-out, marketing authorization), also load the `hipaa-email` skill.

Paubox's BAA covers email delivery, not your context window. If the person is about to give you PHI (a patient list, diagnoses, records), tell them first that they need a BAA with your AI provider. Do this before you ask for the data or point out anything else that's missing.

## Pick the interface

| Situation | Use |
| :-- | :-- |
| Chat app or IDE with the Paubox MCP server connected | MCP tools: `send_secure_email`, `check_email_status`, and the rest. See `references/mcp-and-cli.md` |
| Writing application code | The official SDK for the project's language, otherwise REST |
| Shell scripts, CI, a one-off send | The CLI: `paubox send`, `paubox status` |

Base URL: `https://api.paubox.com/v1/email`. Auth header: `Authorization: Bearer $PAUBOX_API_KEY`.

## Quick send (Node.js)

```javascript
// npm install paubox-node
// The SDK reads API_KEY from process.env (it does not load .env itself).
const pbMail = require('paubox-node');

const service = pbMail.emailService();
const message = pbMail.message({
  from: 'no-reply@notify.example.com',   // must be on a verified domain
  to: ['recipient@example.com'],
  subject: 'Your lab results from Example Clinic are ready', // PHI is fine: Paubox encrypts the subject too
  text_content: 'Your A1C result is 5.4%, within the normal range.',
});

const res = await service.sendMessage(message);
// Store this: it is the only handle for status checks and support.
const trackingId = res.sourceTrackingId;
```

## Quick send (REST)

```bash
curl --request POST \
  --url https://api.paubox.com/v1/email/messages \
  --header "Authorization: Bearer $PAUBOX_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "data": {
      "message": {
        "recipients": ["recipient@example.com"],
        "headers": {
          "subject": "Your lab results from Example Clinic are ready",
          "from": "no-reply@notify.example.com"
        },
        "content": {
          "text/plain": "Your A1C result is 5.4%, within the normal range.",
          "text/html": "<p>Your A1C result is 5.4%, within the normal range.</p>"
        }
      }
    }
  }'
```

A `200` with `"data": "Service OK"` means the message was accepted for delivery, not that it was delivered. Save `sourceTrackingId`.

## Gotchas that break production

1. **New accounts are reviewed for 24 hours.** Sends return `403` with title `Account Under Review`. That's not a bug and not a bad key, so don't rotate keys over it. Everything else can be set up during the review.
2. **The `from` address must be on a verified domain.** An unverified domain, or any `@gmail.com`-style address, returns `400 Invalid from domain`. Each dashboard-created key is tied to **one** sending domain.
3. **Always send `content`.** A request with no `data.message.content` returns `500`, not `400`. Include `text/plain`, `text/html`, or both.
4. **Accepted is not delivered.** Delivery status comes later from `GET /message_receipt?sourceTrackingId=...`, webhooks, `check_email_status` (MCP), or `paubox status <id>` (CLI).
5. **Recipients without TLS still get the email.** Paubox delivers those messages through the Paubox Secure Message Center. The API reports this with the status strings `TLS not offered`, `sending via Secure Portal` and `delivered via secure portal`, which are literal API values: match on them exactly, but call it the Secure Message Center when talking to people. These statuses are normal, not failures.
6. **Outbound webhooks are not retried and not signed.** If your endpoint is down when an outbound event (delivered, bounced, opened) fires, the event is lost. Reconcile important messages with `message_receipt`, and protect the endpoint at the network level. Inbound-mail webhooks *are* signed and retried; see `references/status-and-webhooks.md`.
7. **Webhooks are organization-wide.** Events from every domain in the organization go to every endpoint. Route by the `from` field (outbound) or `payload.data.domain` (inbound).
8. **Limits:** at most 100 recipients per message and 50 MB per request (Base64 adds about a third to attachment size). For volume, use `/bulk_messages` with 50 messages or fewer per request instead of looping over `/messages`.
9. **Don't set `allowNonTLS` on messages with PHI.** It turns off encryption and the Secure Message Center fallback for that message.
10. **Template variables aren't rendered in the subject.** With `/templated_messages`, put the final subject in `headers.subject`.
11. **Going over 300 emails a month on the free tier** moves the account to a paid tier automatically. Tell the person before running a large test or backfill.

## Retries (summary)

- `5xx` and timeouts: retry with exponential backoff and jitter. Retry `429` the same way.
- `4xx` (other than `429`): don't retry. Fix the request.
- Send an `Idempotency-Key` header, built from your own data (for example `results-<recordId>`), on every `/messages` and `/templated_messages` call. A retry with the same key returns the first send's `sourceTrackingId` instead of sending a second email, so a send that timed out is safe to retry. `/bulk_messages` and `/schedule` don't support the key yet. With them, a timed-out request may already have gone through, so check before retrying.

Details are in `references/errors-and-retries.md`.

## Credentials

- Never ask for an API key in chat, and never write one into code, logs, or a commit. If someone pastes a key, don't use it. Tell them to delete it in Settings > API Keys and make a new one.
- Application code reads `PAUBOX_API_KEY` (or `API_KEY` for the Node SDK) from the environment or a secrets manager.
- The MCP server takes the key only from the connection (the connector form, the `x-paubox-api-key` header, or `PAUBOX_API_KEY` for stdio). No tool has an `apiKey` parameter, so never try to pass a key in a tool call.
- Use a separate key for each environment and each sending domain, named for its purpose (`prod-app-sending`, `staging-app-sending`).

## Getting set up from nothing

Follow the agent setup guide: https://www.paubox.com/setup.md. It covers signup, connecting, domain verification (including SPF merging and DMARC), and testing, with approval gates for the person.

## When stuck

1. Check https://status.paubox.com
2. Match the status code and `errors[].title` against `references/errors-and-retries.md`
3. Look up the message by `sourceTrackingId`
4. Check the key's scope and domain (`validate_credentials` over MCP, or `paubox auth status`)
5. Draft a support request for the person to send to support@paubox.com. Start it with "Drafted by an AI agent" and include tracking IDs and UTC timestamps. Leave out PHI, message bodies, and keys.

To report a problem with this skill, the MCP server, or the CLI, email agent-feedback@paubox.com.
