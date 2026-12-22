# Sending

## Endpoints

| Endpoint | Use |
| :-- | :-- |
| `POST /messages` | One message (up to 100 recipients) |
| `POST /bulk_messages` | Many messages in one request (recommended max 50 per request) |
| `POST /templated_messages` | Send from a dynamic template with `template_name` and `template_values` |
| `POST /schedule` | Schedule a send up to 30 days ahead |

| Endpoint | `Idempotency-Key` header | `externalId` |
| :-- | :-- | :-- |
| `/messages`, `/templated_messages` | Yes | Yes |
| `/schedule` | Not yet | Yes |
| `/bulk_messages` | Not yet | Not yet |

All of these sit under `https://api.paubox.com/v1/email`. Full reference: https://docs.paubox.com/llms.txt

## Message shape

```json
{
  "data": {
    "message": {
      "recipients": ["a@example.com"],
      "externalId": "crm-contact-551",
      "cc": [],
      "bcc": [],
      "headers": {
        "subject": "...",
        "from": "Example Clinic <no-reply@notify.example.com>",
        "reply-to": "frontdesk@example.com"
      },
      "content": {
        "text/plain": "...",
        "text/html": "..."
      },
      "attachments": [
        {
          "fileName": "summary.pdf",
          "contentType": "application/pdf",
          "content": "<base64>"
        }
      ]
    }
  }
}
```

- `externalId` is your own ID for the recipient's record, up to 255 characters. It comes back from `message_receipt`, so you can match a message to its record without relying on the email address. It must be an opaque ID: never a name, MRN, date of birth or diagnosis, because it appears in logs and API responses that aren't treated as message content.
- `allowNonTLS: true` on a message turns off TLS enforcement and the Secure Message Center fallback. Use it only for messages with no PHI.
- If `reply-to` is different from `from`, it must also be on a verified domain.
- Every attachment needs `fileName`, `contentType` and `content`. Inline images also need `contentId` and an `image/*` content type.
- Request size is limited to 50 MB, Base64 included, which leaves roughly 37 MB of raw attachments.
- Keep the plain-text part. Some recipients and Secure Message Center views depend on it.

## Sandbox sender

Every account can send from `onboarding@paubox.dev` without a verified domain. It delivers for real, but only to the email address on the Paubox account (in `recipients`, `cc` and `bcc`), up to 100 emails a day (resets at midnight UTC), and needs a key that isn't restricted to a domain. It works on `/messages`, `/bulk_messages` and `/templated_messages`. Any other recipient returns `403 Sandbox Recipient Not Allowed`; past the limit, sends return `429 Daily Message Limit Reached`. Use it to prove an integration works while the sending domain is still verifying.

## Templates

- Template variables aren't rendered in the subject line. Put the final subject in `headers.subject` on each send.

- `404` means `template_name` doesn't exist.
- `422` means the template couldn't be rendered with the `template_values` you sent, usually because of a missing or misnamed variable.
- Before sending, render a test with made-up values and check that no `{{placeholder}}` is left unfilled.

## SDKs

| Language | Package / docs |
| :-- | :-- |
| Node.js | https://docs.paubox.com/node-sdk/quickstart.md |
| Python | https://docs.paubox.com/python-sdk/quickstart.md |
| Ruby / Rails | https://docs.paubox.com/rails-sdk/quickstart.md (Action Mailer delivery method; the tracking ID is on `delivery.source_tracking_id` after `deliver_now`) |
| PHP, Java, C#, Go, Perl, Rust | https://docs.paubox.com/sdks.md |

Server-side only. Never ship a key in browser or mobile code.

## Migrating from another provider

There are guides for SendGrid, Amazon SES, Mailgun, Postmark and Resend, linked from https://docs.paubox.com/llms.txt. The main differences to point out:

- Domain verification and scoped keys come first: one key per sending domain.
- Status lookups are by `sourceTrackingId`.
- Webhook deliveries are retried for 4 attempts and then dropped, so reconcile important messages with `message_receipt`.
- Put an `Idempotency-Key` on every send from the start, even if the old provider didn't need one.
