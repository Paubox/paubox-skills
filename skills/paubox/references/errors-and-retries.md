# Errors and retries

| Code | Meaning | Usual cause | Retry? |
| :-- | :-- | :-- | :-- |
| `400` | Bad Request | `from` domain not verified; empty `recipients`; an attachment missing `fileName`, `contentType` or `content` | No: fix the request |
| `401` | Unauthorized | Missing or invalid key | No: check how the key is loaded |
| `403` | Forbidden | `Account Under Review` (the account is less than 24 hours old), or the key lacks the scope or domain for this action | No: wait out the review, or use the right key |
| `404` | Not Found | Unknown tracking ID or `template_name` | No |
| `422` | Unprocessable | The template couldn't be rendered with `template_values` | No: fix the variables |
| `429` | Too Many Requests | Rate limit | Yes, with backoff; switch to `/bulk_messages` for volume |
| `500` | Server error | Also returned when `content` is missing from a send | Check `content` first, then retry with backoff |
| `502` / `503` / `504` | Upstream, unavailable, timeout | Transient | Yes, with backoff; check https://status.paubox.com |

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

- Exponential backoff with jitter: about 1s, 2s, 4s, 8s, then give up and alert.
- Retry only `429`, `5xx` and network timeouts.
- There's no documented idempotency key, so a send that timed out may still have been accepted. For patient-facing messages, keep retries to a small number, log every attempt with your own correlation ID in a custom header, and say plainly in the report to the person that duplicates are possible.
