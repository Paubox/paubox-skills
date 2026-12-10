---
expect:
  id: string
---
{
  "data": {
    "id": "{{input.id}}",
    "name": "mail.example.com",
    "status": "pending",
    "failure_reason": null,
    "created_at": "Thu, 10 Dec 2026 16:02:11 +0000",
    "dns_records": [
      {
        "purpose": "dkim",
        "type": "TXT",
        "name": "paubox._domainkey.mail.example.com",
        "value": "v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAx3eXampleKeyOnlyForEvals",
        "ttl": "Auto",
        "required": true,
        "status": "failed",
        "failure_reason": "record_not_found",
        "observed": []
      },
      {
        "purpose": "spf",
        "type": "TXT",
        "name": "mail.example.com",
        "value": "v=spf1 include:_spf.google.com include:_spf.paubox.com ~all",
        "ttl": "Auto",
        "required": true,
        "status": "failed",
        "failure_reason": "spf_missing_include",
        "observed": ["v=spf1 include:_spf.google.com ~all"]
      },
      {
        "purpose": "dmarc",
        "type": "TXT",
        "name": "_dmarc.mail.example.com",
        "value": "v=DMARC1; p=none;",
        "ttl": "Auto",
        "required": false,
        "status": "failed",
        "failure_reason": "record_not_found",
        "observed": []
      }
    ]
  }
}
