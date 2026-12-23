# Errors and retries

| Code | Meaning | Usual cause | Retry? |
| :-- | :-- | :-- | :-- |
| `400` | Bad Request | `from` domain not verified; empty `recipients`; an attachment missing `fileName`, `contentType` or `content` | No: fix the request |
| `401` | Unauthorized | Missing or invalid key | No: check how the key is loaded |
| `402` | Payment Required | The free plan's 1,000 emails a month are used up (resets at midnight UTC on the first day of the month) | No: wait for the reset, or upgrade to a paid plan |
| `403` | Forbidden | The key lacks the scope or domain for this action, or `Sandbox Recipient Not Allowed` (a send from `onboarding@paubox.dev` to anyone but the account's own address) | No: use the right key, or verify a domain and send from it |
| `404` | Not Found | Unknown tracking ID or `template_name` | No |
| `422` | Unprocessable | The `Idempotency-Key` was already used with a different request, or the template couldn't be rendered with `template_values` | No: use a new key for a new message, or fix the variables |
| `429` | Too Many Requests | Rate limit, or a daily limit: `Daily Message Limit Reached` (the sandbox sender's 100 a day) or the free plan's 100 a day. Daily limits reset at midnight UTC | A rate limit: yes, with backoff and the same idempotency key; switch to `/bulk_messages` for volume. A daily limit: no, wait for the reset or upgrade |
| `500` | Server error | Also returned when `content` is missing from a send | Check `content` first. Don't loop on it |
| `502` / `503` / `504` | Upstream, unavailable, timeout | Transient | Yes, with backoff and the same idempotency key; check https://status.paubox.com |

## Error body shapes

Most errors return a list:

```json
{ "errors": [ { "code": 400, "title": "Invalid from domain", "details": "..." } ] }
```

If a required field is missing or has the wrong type, the request is rejected before processing and returns a single object:

```json
{ "code": 400, "title": "Invalid Request", "details": { "title": "Missing required params", "details": "Expected 'data.message.recipients' with Array type.", "code": 400 } }
```

Handle both shapes.

## Retry policy to implement

- Send an `Idempotency-Key` header on every `POST /messages` and `POST /templated_messages`. If Paubox sees the same key again, it sends nothing new and returns the first request's `sourceTrackingId`.
- Build the key from the task so every retry produces the same key: `results-<record id>`, `<workflow id>-<contact id>-<step>`, or a UUID generated once and stored with the job. Never generate a new key per attempt.
- Keys are 1-255 printable ASCII characters with no spaces inside, scoped to the account, and honored for at least 30 days. Reusing a key for a different request returns `422`.
- With a key, retry timeouts, connection resets, `429` (a rate limit, not a daily limit), `502`, `503` and `504`. Exponential backoff with jitter: about 0.5s, 1s, 2s, 4s, then give up and alert.
- Don't retry `400`, `401`, `402`, `403`, `404` or `422`. On the free plan, a `402` or a daily-limit `429` keeps failing until the limit resets. Limits: https://docs.paubox.com/email-api/limits.md
- `POST /bulk_messages` and scheduled sends (`POST /schedule`) take no key yet. After an ambiguous failure there, don't auto-retry: check `message_receipt` or the scheduled status first. Never retry a whole bulk batch; resend only the messages that failed.
- Details: https://docs.paubox.com/email-api/idempotency.md
