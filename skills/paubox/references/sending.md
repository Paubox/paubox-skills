# Sending

## Endpoints

| Endpoint | Use |
| :-- | :-- |
| `POST /messages` | One message (up to 100 recipients) |
| `POST /bulk_messages` | Many messages in one request (recommended max 50 per request) |
| `POST /templated_messages` | Send from a dynamic template with `template_name` and `template_values` |

All of these sit under `https://api.paubox.com/v1/email`. Full reference: https://docs.paubox.com/llms.txt

## Message shape

```json
{
  "data": {
    "message": {
      "recipients": ["a@example.com"],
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

- `allowNonTLS: true` on a message turns off TLS enforcement and the Secure Message Center fallback. Use it only for messages with no PHI.
- If `reply-to` is different from `from`, it must also be on a verified domain.
- Every attachment needs `fileName`, `contentType` and `content`. Inline images also need `contentId` and an `image/*` content type.
- Request size is limited to 50 MB, Base64 included, which leaves roughly 37 MB of raw attachments.
- Keep the plain-text part. Some recipients and Secure Message Center views depend on it.

## Templates

- Template variables aren't rendered in the subject line. Put the final subject in `headers.subject` on each send.

- `404` means `template_name` doesn't exist.
- `422` means the template couldn't be rendered with the `template_values` you sent, usually because of a missing or misnamed variable.
- Before sending, render a test with made-up values and check that no `{{placeholder}}` is left unfilled.

## SDKs

| Language | Package / docs |
| :-- | :-- |
| Node.js | `paubox-node`, https://docs.paubox.com/node-sdk/quickstart.md |
| Python | https://docs.paubox.com/python-sdk/quickstart.md |
| Ruby / Rails | https://docs.paubox.com/rails-sdk/quickstart.md (Action Mailer delivery method; the tracking ID is on `delivery.source_tracking_id` after `deliver_now`) |
| PHP, Java, C#, Go, Perl, Rust | https://docs.paubox.com/sdks.md |

Server-side only. Never ship a key in browser or mobile code.

## Migrating from another provider

There are guides for SendGrid, Amazon SES, Mailgun, Postmark and Resend, linked from https://docs.paubox.com/llms.txt. The main differences to point out:

- Domain verification and scoped keys come first: one key per sending domain.
- Status lookups are by `sourceTrackingId`.
- Outbound webhooks aren't retried, so reconcile important messages with `message_receipt`.
- The 24-hour review applies to new accounts.
