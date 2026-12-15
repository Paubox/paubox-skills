# Sending domain authentication

## Check before changing anything

Look up three things in DNS first:

- The domain's NS records, which tell you the DNS provider.
- Its TXT records, to find any existing SPF record (`v=spf1 ...`).
- The TXT record at `_dmarc.<domain>`, to find any existing DMARC policy.

Always get the person's approval before publishing a DNS change.

## SPF: merge, never duplicate

A domain may have **only one** `v=spf1` record. A second one makes SPF fail for every sender on the domain, which breaks their existing email as well as the new email.

If the provider gives you `include:spf.provider.example` and the domain already has

```
v=spf1 include:_spf.google.com ~all
```

publish a single merged record:

```
v=spf1 include:_spf.google.com include:spf.provider.example ~all
```

- Keep the existing qualifier at the end (`~all` or `-all`). Don't loosen it to `?all` or `+all`.
- SPF allows at most 10 DNS lookups (`include`, `a`, `mx`, `redirect`, `exists`). Count them after merging. If you're over the limit, tell the person instead of publishing.
- With Paubox, use the exact SPF value shown in Settings > Domains. Verification checks it.

## DKIM

When you add a sending domain, Paubox generates a DKIM key and gives you a DKIM TXT record to publish. It also proves you own the domain, so verification needs it. Publish it exactly as given, along with the SPF record. Get the records from Settings > Domains, the `add_sending_domain` MCP tool, or the Paubox CLI.

Mailbox providers expect both SPF and DKIM from bulk senders, and DMARC alignment usually depends on DKIM.

With other providers, publish any DKIM records they supply (CNAME or TXT at `<selector>._domainkey.<domain>`) exactly as given.

## DMARC: start in monitoring mode

If there's no record yet:

```
_dmarc.example.com  TXT  "v=DMARC1; p=none; rua=mailto:dmarc@example.com"
```

Once the reports show that all legitimate mail passes, move to `p=quarantine` and then `p=reject`. Mailbox providers expect bulk senders to have at least `p=none` in place.

## Subdomain strategy

- `notify.example.com` for patient transactional email (reminders, results notices)
- `news.example.com` for marketing
- Keep the root domain for staff mail

This keeps a marketing complaint spike from affecting appointment reminders, and it avoids touching the root domain's SPF, which is usually crowded already.

## Propagation

Most changes appear within minutes, but some take up to 48 hours. Poll with `dig` before retrying verification. Don't tell the person something is broken until it has had time to propagate.
