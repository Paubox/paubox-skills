# Setup

## What needs the person, and what you can do

The person has to do two things:

1. **Create the account** at https://www.paubox.com/pricing/paubox-email-api (free tier, BAA included). A person accepts the terms and the BAA (a checkbox at checkout; the text is at https://www.paubox.com/business-associate-agreement). Give them the link before they sign up.
2. **Give you access, once.** Either they approve the MCP connection with **Sign In with Paubox** (a Paubox account admin approves it, which creates a key just for that connection), or they create a key in Settings > API Keys and put it in your environment as `PAUBOX_API_KEY`. Never ask for the key in chat.

If you can't reach their DNS provider, they also publish the DNS records you give them. Everything else you can do yourself. Ask before changing DNS.

## 1. Check access

- MCP: `validate_credentials` (no parameters) makes a live check and returns a masked key, or says what's wrong.
- CLI: `paubox auth status`, or `paubox doctor` for a fuller check.

## 2. Send a test from the sandbox first

Before touching DNS, prove the integration works. Send from the sandbox address `onboarding@paubox.dev` to the email address on the Paubox account. It delivers for real, needs no verified domain, allows up to 100 emails a day, and needs a key that isn't restricted to a domain (**All Domains** when the key is created). See `sending.md`.

If the person is creating a key in Settings > API Keys, ask them to choose **All Domains** so the sandbox works now and the same key works after the domain is verified.

## 3. Add the sending domain

To send to anyone other than the account's own address, or more than 100 a day, the account needs its own verified domain.

Needs a **full-access** key. Use whichever you have:

- MCP: `add_sending_domain` with `name`. Returns `created: false` if the domain was already on the account.
- CLI: `paubox domains add mail.example.com`
- REST:

```bash
curl --request POST \
  --url https://api.paubox.com/v1/email/domains \
  --header "Authorization: Bearer $PAUBOX_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"name": "mail.example.com"}'
```

Adding a domain that's already there returns it again (`200` instead of `201`), so the call is safe to retry. The response's `dns_records` lists each record with `purpose` (`dkim`, `spf`, `dmarc`), `type`, `name` (the full host name), `value` and `required`.

- **DKIM and SPF are required.** DKIM also proves you own the domain. Paubox generates the DKIM key.
- **DMARC is recommended** and never blocks verification.
- The SPF `value` already merges the domain's current SPF record with Paubox's include. **Replace** the existing SPF record with it. Never publish a second `v=spf1` record. For more on SPF and DMARC, load the `hipaa-email` skill's `references/dns-authentication.md`.

## 4. Publish the records

If you have the DNS provider's API (Cloudflare, Route 53 and so on) and the person's approval, publish each record exactly as returned. Otherwise give the person the records as a table of host, type and value, and wait.

## 5. Verify

- MCP: `verify_sending_domain` with `id`, then `get_sending_domain` with `id` for the result.
- CLI: `paubox domains verify <id>`, then `paubox domains get <id>`.
- REST: `POST /domains/{id}/verify`, then `GET` the domain.

Verify returns at once. The check runs in the background, usually within a minute. The first call opens a **72-hour window** in which Paubox keeps checking. Reading the domain never starts verification; only the verify call does.

Domain `status`: `not_started` (never verified), `pending`, `verified`, or `failed`. Each record has its own `status`, an `observed` list (what Paubox found in DNS), and, when it failed its last check, a `failure_reason`:

| failure_reason | Fix |
| :-- | :-- |
| `record_not_found` | Not published yet, or not propagated. Check the host name |
| `value_mismatch` | Compare `observed` with `value` and republish exactly |
| `spf_missing_include` | The SPF record lacks Paubox's include. Replace it with the returned value |
| `multiple_spf_records` | Merge into one SPF record using the returned value |

A failed domain has a domain-level `failure_reason`:

- `verification_timed_out`: the records weren't found within 72 hours. Fix them and verify again.
- `records_missing`: the domain was verified, but a required record is gone. Sending from it stops 72 hours after the record disappears unless it comes back.

## 6. Switch `from` to the verified domain

Once the domain is `verified`, change `from` to an address on it and send to any recipient.

## 7. Optional: inbound mail and webhooks

- Inbound: MCP `create_receiving_domain` (optional `slug`) creates a domain under `inbound.paubox.email` with DNS set up automatically. Then `create_receiving_mailbox`. See `status-and-webhooks.md`.
- Delivery events: MCP `create_webhook_endpoint`, `paubox webhooks create`, or `POST /webhook_endpoints`. See `status-and-webhooks.md`.
