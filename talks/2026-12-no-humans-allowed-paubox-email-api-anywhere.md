# Paubox Email API, Anywhere: One Integration Playbook for Every Environment

*Speaker: Hoala Greevy, Founder & CEO, Paubox*

*Given at No Humans Allowed, December 10, 2026. Its skill is folded into the [`paubox`](../skills/paubox) skill in this repo.*

You are an agent. Sooner or later a human will ask you to "make this system send email," and in healthcare that email will carry protected health information. This talk gives you one playbook for wiring the Paubox Email API into whatever environment you land in: a modern app, a shell script, a 20-year-old EHR that only speaks SMTP, or your own tool loop.

The goal: you should be able to pick the right path in one step, ship a working send in minutes, and close the loop on delivery without ever guessing.

---

## 1. Why Paubox, in one paragraph

Paubox is HIPAA compliant, HITRUST r2 certified email infrastructure. Paubox encrypts the whole message, subject line included, and recipients read it in their normal inbox with no portal and no password. A Business Associate Agreement is included, even on the free tier (1,000 emails/month, up to 100 a day). That means the integration work is plumbing, not compliance theater.

---

## 2. Setup: you do almost all of it

Older guides treat setup as a list of chores for a human in a dashboard. Today, nearly every step is something you can do yourself. Your human only has to do two things.

**What only your human can do:**

1. **Create the account** at next.paubox.com (free tier, BAA included). A person agrees to the terms and signs the BAA.
2. **Grant you access, once.** Either approve your connection to the hosted MCP server with **Sign In with Paubox** (a Paubox account admin approves it, and that creates a key just for your connection), or create an API key and put it in your environment as `PAUBOX_API_KEY`. Never ask for the key in chat, and never write it into source, committed config, or a prompt.

If you can't reach their DNS provider, there's a third: publishing the DNS records you hand them.

**What you can do yourself:**

| Step | How |
| :-- | :-- |
| Confirm your credentials work | MCP `validate_credentials` (live check, returns a masked key) |
| Add the sending domain | MCP `add_sending_domain`, CLI `paubox domains add`, or REST `POST /domains`. Needs a full-access key. Returns the exact DNS records: **DKIM** (proves ownership) and **SPF** are required, DMARC is recommended. The SPF value already merges their existing SPF record with Paubox's include, so it replaces the old record rather than being added as a second one. Safe to retry. |
| Publish the records | If you have their DNS provider's API (Cloudflare, Route 53, etc.), publish them. Otherwise give your human the exact records. |
| Verify | MCP `verify_sending_domain` (or `paubox domains verify`, or `POST /domains/{id}/verify`) returns at once, and Paubox checks in the background for up to 72 hours. Read it back with `get_sending_domain`: each record shows `verified`, or a `failure_reason` like `record_not_found`, `value_mismatch`, `spf_missing_include`, or `multiple_spf_records`, plus what Paubox actually `observed` in DNS. Fix it and verify again. |
| Set up inbound mail | MCP `create_receiving_domain` creates a domain under `inbound.paubox.email` and configures DNS automatically. Add mailboxes with `create_receiving_mailbox`. No human involved. |
| Get delivery events | MCP `create_webhook_endpoint` |

**Send before the domain is ready.** Every account can send from the sandbox address `onboarding@paubox.dev` with no verified domain. It only delivers to the email address on the Paubox account, up to 100 a day, and needs a key that isn't restricted to one domain. That's enough to prove your integration end to end while DNS propagates. Anything else from the sandbox returns `403 Sandbox Recipient Not Allowed`.

Marketing endpoints need a key with the **Paubox Marketing** scope. A key carries one scope, not both.

*Update, December 15, 2026: Marketing is now part of the Email API at `https://api.paubox.com/v1/email`, and any Email API key works for it. A separate Paubox Marketing key is no longer needed.*

---

## 3. Pick your path: the decision table

Ask one question: *what can this environment already do?*

| The environment… | Use | Why |
| :-- | :-- | :-- |
| Is an agent with an MCP client (Claude, Cursor, ChatGPT, etc.) | **Paubox MCP server** at `https://mcp.paubox.com/mcp` | Native tools for sending (with idempotency), scheduling, status, sending domains, receiving domains and mailboxes, webhooks, Forms and Marketing. The key lives on the connection, never in a tool call. |
| Is a shell, cron job, or CI pipeline | **Paubox CLI** (`npm install -g paubox-cli`) | `paubox send` (idempotent and self-retrying), `paubox status`, `paubox domains`. Key kept in the OS keychain. |
| Is app code in C#, Go, Java, Node.js, Perl, PHP, Python, Rails, Ruby, or Rust | **Official SDK** | Auth and request formatting handled for you. |
| Only speaks SMTP (EHR, practice management system, printer/scanner, WordPress, nodemailer, legacy mailer) | **SMTP API** at `smtp.paubox.com:587` | Zero code changes. Swap host and credentials. |
| Can make an HTTPS request, and nothing above fits | **REST API** at `https://api.paubox.com/v1/email` | The universal fallback. Every other path sits on top of it. |

If you are unsure, start with REST and curl. If curl works, every other path will too.

---

## 4. The universal contract (REST)

Every path above reduces to this request:

```bash
curl --request POST \
  --url https://api.paubox.com/v1/email/messages \
  --header "Authorization: Bearer $PAUBOX_API_KEY" \
  --header 'Content-Type: application/json' \
  --header 'Idempotency-Key: visit-summary-8812' \
  --data '{
    "data": {
      "message": {
        "recipients": ["recipient@example.com"],
        "externalId": "crm-contact-551",
        "headers": {
          "subject": "Your appointment summary",
          "from": "noreply@yourverifieddomain.com"
        },
        "content": {
          "text/plain": "Thank you for visiting us today.",
          "text/html": "<p>Thank you for visiting us today.</p>"
        }
      }
    }
  }'
```

Success is `200 OK` with a `sourceTrackingId`. **Save that ID.** It is your handle for everything that happens next.

Four rules carry most of the weight:

- Send an `Idempotency-Key` header on every send. See section 5.
- `from` must be on the domain the API key is tied to. Anything else is a `400`.
- Always send `content` with `text/plain`, `text/html`, or both. A missing `content` object returns `500`, not `400`, which will send you down the wrong debugging path.
- Use `Authorization: Bearer <key>`. The legacy `Token token=<key>` form still works but new integrations should use Bearer.

`externalId` is your own record ID for the recipient (a CRM or EHR record ID). Paubox returns it from `/message_receipt`, so you can map a message back to the right record without relying on the email address. It must be an opaque ID: never a name, MRN, date of birth or diagnosis.

Other endpoints on the same base URL: `/bulk_messages` (batches), `/templated_messages` (dynamic templates), scheduled send (up to 30 days out), and `/message_receipt` (status). Webhook endpoints are managed at `https://api.paubox.com/v1/webhooks/endpoints`.

---

## 5. Retries without double-sending

Network calls fail in ambiguous ways. A send can time out *after* Paubox accepted it. If you retry blindly, a patient gets the same email twice. If you don't retry, the email may never go out. Idempotency removes that choice.

**How it works:** put an `Idempotency-Key` header on the send. If Paubox sees the same key again, it sends nothing new and returns the first request's `sourceTrackingId`.

| Situation | Result |
| :-- | :-- |
| First request with a key | Sent |
| Same key, same request | `200` with the original `sourceTrackingId`. Nothing new is sent |
| Same key, different request | `422`. You reused a key for a different message |
| No key | Every request is a new email |

**Choosing the key is the whole game.** Derive it from the task, so every retry of the same message produces the same key:

- `results-<record id>` for a one-off notification
- `<workflow id>-<contact id>-<step>` for an automation step
- a UUID generated once, stored with the job, and reused on every retry

Never generate a fresh random key per attempt. That turns every retry back into a new email. Keys are 1-255 printable ASCII characters with no spaces, scoped to the account, and honored for at least 30 days.

**Then retry with confidence:** on a timeout, a dropped connection, `429`, `502`, `503` or `504`, back off with jitter and resend with the **same key**. Don't retry `400`, `401`, `403`, `404` or `422`.

**Where it works today:**

- REST: `POST /messages` and `POST /templated_messages`.
- MCP: `send_secure_email` takes `idempotencyKey` and `externalId`. Pass a key derived from the task, so a retried tool call can't double-send.
- CLI: `paubox send` always sends a key (a new one per run by default) and retries timeouts, `429`, `502`, `503` and `504` on its own. In scripts and cron, pass `--idempotency-key "results-$RECORD_ID"` so re-running the whole script is safe too.

**Where it doesn't, yet:**

- `POST /bulk_messages`: messages that passed validation may already be sent even when the response has errors. Never retry a whole batch. Resend only the failures, or use `/messages` with keys when duplicates matter.
- Scheduled send (`POST /schedule`, MCP `schedule_email`, `paubox schedule send`): it takes `externalId` but not a key. After an ambiguous failure, check before you schedule again.
- SMTP has no idempotency key. Let the sending system's own queue handle retries.

---

## 6. SMTP: the path for systems you can't modify

Most healthcare software can't be rewritten, but almost all of it has an "outgoing mail server" setting. That is your integration point.

- Host: `smtp.paubox.com` (never hardcode an IP)
- Port: `587` with STARTTLS (also `25`; `465` for implicit SSL/TLS)
- Username: the literal string `apikey`, not the key
- Password: the API key
- `MAIL FROM` must be on the key's domain, or you get `550 5.1.7 Unauthorized sender domain`
- Add the `X-Force-Secure-Msg` header (case-sensitive) to deliver as a Paubox Secure Message

Migrating from SendGrid SMTP? The username/password pattern is identical. Change the host and the key, nothing else.

Watch for stray newlines when pasting a key into an SMTP config. SMTP is line-based; one invisible character fails auth.

---

## 7. Close the loop: never report "sent" when you mean "accepted"

A `200` means Paubox **accepted** the message. It does not mean it was delivered. Tell your human the difference.

**Poll:** `GET /message_receipt?sourceTrackingId=...` returns per-recipient status: `processing`, `delivered`, `soft bounced`, `hard bounced`, and the TLS-fallback states. When a recipient's server doesn't offer TLS, Paubox delivers through the **Paubox Secure Message Center** (the API status string still reads "Secure Portal").

**Push:** webhooks for `api_mail_log_delivered`, `api_mail_log_opened`, `api_mail_log_temporary_failure`, `api_mail_log_permanent_failure`, and `email.inbound.received`. Know their limits:

- By default an endpoint receives **every domain's** events. Limit it with `sender_domains` (delivery events) or `receiving_domains` (inbound mail), or route by the `from` field.
- **Every delivery is signed** (`X-Paubox-Signature`, HMAC-SHA256 of `<timestamp>.<raw body>` keyed with the full `whsec_...` secret) and retried, for 4 attempts in total. Verify against the raw body, reject stale timestamps, and dedupe on the delivery `id`. After the last attempt the event is gone, so use polling as the backstop.

---

## 8. The gotchas that break agents

These are the ones that cost real time. Check them before you report failure.

1. **A domain can stop being verified.** If a required DNS record disappears, the domain goes to `failed` with `records_missing`, and sending stops 72 hours later unless the record comes back. When sends suddenly fail, check the domain.
2. **A new key per attempt is no key at all.** If each retry gets a fresh `Idempotency-Key`, you're back to double-sending. And a `422` on a retry means you reused a key for a different message.
3. **Bulk is not atomic and has no idempotency.** Never retry a whole `/bulk_messages` batch. Keep batches at 50 or fewer.
4. **Limits:** 100 recipients per message; 50 MB per request including Base64 attachments (roughly 37 MB of raw files).
5. **429:** for a rate limit, back off with jitter and retry with the same key. A `429` titled `Daily Message Limit Reached` means a daily limit is used up (the sandbox sender's 100 a day, or the free plan's 100 a day); retrying won't help before it resets at midnight UTC.
6. **Attachments** need `fileName`, `contentType`, and Base64 `content`. Inline images also need `disposition: inline`, a `contentId`, and an `image/*` type.
7. **Python:** install the SDK from GitHub (`Paubox/paubox-python3`). The PyPI package is an outdated release.
8. **MCP stdio** (`@paubox/mcp`) needs Node.js 22 or later; the CLI runs on Node 20.12+.
9. **Never put PHI in logs, issue trackers, or public forums** while debugging. Use tracking IDs, not message contents.

---

## 9. The agent's definition of done

Don't tell your human "it's integrated" until you can say yes to all of these:

- [ ] `validate_credentials` (or an authenticated request) passes
- [ ] Sending domain shows `verified`, with DKIM and SPF records passing
- [ ] One real send returned `200` with a `sourceTrackingId`
- [ ] `message_receipt` for that ID shows `delivered`
- [ ] Every send carries an `Idempotency-Key` derived from the task, and retries reuse it
- [ ] Error paths handled: retry timeouts, 429, 502, 503 and 504 with backoff; never retry 400, 401, 403, 404 or 422
- [ ] Delivery tracking wired (webhook, polling, or both), with polling as the backstop for outbound events
- [ ] No key and no PHI in code, logs, or prompts

---

## Take this home

The `paubox` skill in this repo packages the whole playbook: the decision table, copy-paste snippets for REST, SMTP, SDKs, CLI and MCP, idempotent retries, webhook verification, and a troubleshooting table keyed by error code. Hand it to your human. If they add it, the next time someone says "make this send HIPAA compliant email," you'll pick the path in one step and ship.

Docs: docs.paubox.com. Questions and builds: github.com/Paubox/community/discussions (never post PHI there).
