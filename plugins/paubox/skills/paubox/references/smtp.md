# SMTP

Use SMTP for software you can't change but that has an outgoing mail server ("SMTP relay") setting: an EHR, a practice management system, WordPress, a scanner, or an app already using nodemailer.

| Setting | Value |
| :-- | :-- |
| Host | `smtp.paubox.com`. Never use an IP address; Paubox's IPs can change |
| Port | `587` with STARTTLS (recommended), or `25`; `465` for implicit SSL/TLS |
| Username | The literal string `apikey`, not the key |
| Password | The Paubox Email API key |
| Sender | The envelope sender (`MAIL FROM`) must be on the key's verified domain |

- A sender on any other domain is rejected with `550 5.1.7 Unauthorized sender domain`.
- To deliver a message as a Paubox Secure Message, add the `X-Force-Secure-Msg` header. The header name is case-sensitive.
- By default one IP can open up to 500 SMTP connections a minute. Past that, connections are refused with `421 4.7.0 Too many connections or commands. Try again later.` Wait, retry, and reuse connections.
- Check a pasted key for stray spaces or line breaks. SMTP is line-based, and one invisible character fails authentication.
- SMTP has no idempotency key. Let the sending system's own queue handle retries.

## nodemailer

```javascript
const transporter = nodemailer.createTransport({
  host: 'smtp.paubox.com',
  port: 587,
  auth: { user: 'apikey', pass: PAUBOX_API_KEY } // the key, loaded from the environment or a secrets manager,
});
```

Moving from SendGrid SMTP: change the host from `smtp.sendgrid.net` to `smtp.paubox.com` and swap the key. The port, the `apikey` username and the auth pattern stay the same.

Reference: https://docs.paubox.com/email-api/smtp.md
