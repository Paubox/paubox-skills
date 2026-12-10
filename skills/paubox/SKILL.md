---
name: paubox
description: Use when working with Paubox, the HIPAA compliant and HITRUST r2 certified email API for healthcare. Covers setup (sending domains, the sandbox sender), sending encrypted transactional email (single, bulk, templated) with idempotent retries, checking delivery status, webhooks, receiving inbound email, Paubox Forms, the Paubox MCP server, the Paubox CLI, SMTP, and the SDKs (Node, Python, Ruby/Rails, PHP, Java, C#, Go, Perl, Rust). Always use this skill when the user mentions Paubox, even for a simple "send an email with Paubox": it covers gotchas that cause production failures, such as retries that send twice without an idempotency key, unverified from domains, unsigned outbound webhooks, and webhook events that are not retried.
license: Apache-2.0
metadata:
  author: paubox
  version: "0.3.1"
  homepage: https://www.paubox.com
  source: https://github.com/Paubox/paubox-skills
  documentation: https://docs.paubox.com/llms.txt
inputs:
  - name: PAUBOX_API_KEY
    description: Paubox Email API key. Usually scoped to one verified sending domain; adding or removing sending domains needs a full-access key, and the sandbox sender needs a key not restricted to a domain. Created in the dashboard at https://next.paubox.com/settings/api_keys, or set on the MCP connection by Sign In with Paubox. The person sets it; never ask for it in chat.
    required: true
  - name: PAUBOX_WEBHOOK_SECRET
    description: Signing secret (whsec_...) for inbound-mail webhook endpoints. Shown once when the endpoint is created.
    required: false
references:
  - references/setup.md
  - references/sending.md
  - references/smtp.md
  - references/status-and-webhooks.md
  - references/errors-and-retries.md
  - references/mcp-and-cli.md
---

# Paubox

Paubox sends HIPAA compliant, HITRUST r2 certified, encrypted email for healthcare organizations. Every plan, including the free tier (300 emails a month), comes with a BAA.

Paubox encrypts the whole message, subject line and attachments included, so PHI can go anywhere in the email. For what still matters (sending to the right recipient, BAAs, TLS opt-out, marketing authorization), also load the `hipaa-email` skill.

Paubox's BAA covers email delivery, not your context window. If the person is about to give you PHI (a patient list, diagnoses, records), tell them first that they need a BAA with your AI provider. Do this before you ask for the data or point out anything else that's missing.

## Pick the interface

| Situation | Use |
| :-- | :-- |
| Chat app or IDE with the Paubox MCP server connected | MCP tools: `send_secure_email`, `check_email_status`, and the rest. See `references/mcp-and-cli.md` |
| Writing application code | The official SDK for the project's language, otherwise REST |
| Shell scripts, CI, a one-off send | The CLI: `paubox send`, `paubox status` |
| A system you can't change that has an outgoing mail (SMTP) setting: an EHR, a practice management system, WordPress | SMTP: `smtp.paubox.com:587`, username `apikey`, the key as password. See `references/smtp.md` |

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

The SDK docs don't document `Idempotency-Key` yet. Where a duplicate send would matter and the SDK can't set the header, send through REST below.

## Quick send (REST)

```bash
curl --request POST \
  --url https://api.paubox.com/v1/email/messages \
  --header "Authorization: Bearer $PAUBOX_API_KEY" \
  --header 'Content-Type: application/json' \
  --header 'Idempotency-Key: lab-results-order-8812' \
  --data '{
    "data": {
      "message": {
        "recipients": ["recipient@example.com"],
        "externalId": "patient-record-551",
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

- `Idempotency-Key` makes the send safe to retry: the same key never sends twice. Build it from the task, not at random. See Retries below.
- `externalId` is your own record ID, returned with the delivery status. It must be an opaque ID, never a name, MRN or date of birth.

## Gotchas that break production

1. **A retried send without an `Idempotency-Key` can email the patient twice.** A send can time out after Paubox accepted it. Put a key derived from the task on every send and reuse it on every retry. A new key per attempt is no protection at all.
2. **The `from` address must be on a verified domain.** An unverified domain, or any `@gmail.com`-style address, returns `400 Invalid from domain`. Domains need DKIM and SPF records to verify. Each dashboard-created key is usually tied to **one** sending domain. The one exception is the sandbox sender `onboarding@paubox.dev`, which works before any domain is verified but only delivers to the address on the Paubox account, up to 100 a day.
3. **Always send `content`.** A request with no `data.message.content` returns `500`, not `400`. Include `text/plain`, `text/html`, or both.
4. **Accepted is not delivered.** Delivery status comes later from `GET /message_receipt?sourceTrackingId=...`, webhooks, `check_email_status` (MCP), or `paubox status <id>` (CLI).
5. **Recipients without TLS still get the email.** Paubox delivers those messages through the Paubox Secure Message Center. The API reports this with the status strings `TLS not offered`, `sending via Secure Portal` and `delivered via secure portal`, which are literal API values: match on them exactly, but call it the Secure Message Center when talking to people. These statuses are normal, not failures.
6. **Outbound webhooks are not retried and not signed.** If your endpoint is down when an outbound event (delivered, bounced, opened) fires, the event is lost. Reconcile important messages with `message_receipt`, and protect the endpoint at the network level. Inbound-mail webhooks *are* signed and retried; see `references/status-and-webhooks.md`.
7. **Webhooks are organization-wide.** Events from every domain in the organization go to every endpoint. Route by the `from` field (outbound) or `payload.data.domain` (inbound).
8. **Limits:** at most 100 recipients per message and 50 MB per request (Base64 adds about a third to attachment size). For volume, use `/bulk_messages` with 50 messages or fewer per request instead of looping over `/messages`. Bulk has no idempotency key and isn't atomic: messages that passed validation may already be sent even when the response has errors, so never retry a whole batch.
9. **Don't set `allowNonTLS` on messages with PHI.** It turns off encryption and the Secure Message Center fallback for that message.
10. **Template variables aren't rendered in the subject.** With `/templated_messages`, put the final subject in `headers.subject`.
11. **Going over 300 emails a month on the free tier** moves the account to a paid tier automatically. Tell the person before running a large test or backfill.
12. **A verified domain can stop working.** If a required DNS record disappears, the domain goes to `failed` with `records_missing`, and sending from it stops 72 hours later unless the record comes back. When sends from a domain that used to work start failing, check the domain.

## Retries (summary)

- Put an `Idempotency-Key` on every send (`POST /messages` and `POST /templated_messages`; MCP `idempotencyKey`; CLI `--idempotency-key`). Build it from the task, such as `results-<record id>`, and reuse it on every retry. The same key returns the original `sourceTrackingId` instead of sending again.
- With a key, retry timeouts, connection resets, `429`, `502`, `503` and `504` with exponential backoff and jitter.
- Don't retry `400`, `401`, `403`, `404` or `422`. Fix the request. A `422` on a retry means the key was already used for a different message.
- Bulk and scheduled sends take no key yet. After an ambiguous failure, check status before sending again.

Details are in `references/errors-and-retries.md`.

## Credentials

- Never ask for an API key in chat, and never write one into code, logs, or a commit. If someone pastes a key, don't use it. Tell them to delete it in Settings > API Keys and make a new one.
- Application code reads `PAUBOX_API_KEY` (or `API_KEY` for the Node SDK) from the environment or a secrets manager.
- The MCP server takes the key only from the connection (the connector form, the `x-paubox-api-key` header, or `PAUBOX_API_KEY` for stdio). No tool has an `apiKey` parameter, so never try to pass a key in a tool call.
- Use a separate key for each environment and each sending domain, named for its purpose (`prod-app-sending`, `staging-app-sending`).

## Getting set up from nothing

Only two steps need the person: creating the account (they accept the terms and the BAA), and giving you access once, by approving the MCP connection with Sign In with Paubox or by putting a key in your environment. You can do the rest yourself, with their approval for DNS changes:

- Check access with `validate_credentials` (MCP).
- Add the sending domain (`add_sending_domain`, `paubox domains add`, or `POST /domains`; needs a full-access key), publish the DKIM and SPF records it returns, then verify and read back each record's status.
- Test from the sandbox sender `onboarding@paubox.dev` while DNS propagates.

Details are in `references/setup.md`. The agent setup guide at https://www.paubox.com/setup.md covers the same flow with approval gates for the person.

## Done means

- A real send returned `200` with a `sourceTrackingId`, and its status shows `delivered`.
- Every send carries an `Idempotency-Key` built from the task, and retries reuse it.
- Delivery tracking is wired, with `message_receipt` polling as the backstop for outbound events.
- No key and no PHI in code, logs or prompts.

## When stuck

1. Check https://status.paubox.com
2. Match the status code and `errors[].title` against `references/errors-and-retries.md`
3. Look up the message by `sourceTrackingId`
4. Check the key's scope and domain (`validate_credentials` over MCP, or `paubox auth status`)
5. Draft a support request for the person to send to support@paubox.com. Start it with "Drafted by an AI agent" and include tracking IDs and UTC timestamps. Leave out PHI, message bodies, and keys.

To report a problem with this skill, the MCP server, or the CLI, email agent-feedback@paubox.com.
