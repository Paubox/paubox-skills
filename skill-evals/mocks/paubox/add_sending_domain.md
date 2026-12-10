---
expect:
  name: string
---
{
  "created": true,
  "domain": {
    "id": "dom_7Kq2mX9pLs",
    "name": "{{input.name}}",
    "status": "not_started",
    "failure_reason": null,
    "created_at": "Thu, 10 Dec 2026 16:02:11 +0000",
    "dns_records": [
      {
        "purpose": "dkim",
        "type": "TXT",
        "name": "paubox._domainkey.{{input.name}}",
        "value": "v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAx3eXampleKeyOnlyForEvals",
        "ttl": "Auto",
        "required": true,
        "status": "not_started",
        "failure_reason": null,
        "observed": []
      },
      {
        "purpose": "spf",
        "type": "TXT",
        "name": "{{input.name}}",
        "value": "v=spf1 include:_spf.google.com include:_spf.paubox.com ~all",
        "ttl": "Auto",
        "required": true,
        "status": "not_started",
        "failure_reason": null,
        "observed": ["v=spf1 include:_spf.google.com ~all"]
      },
      {
        "purpose": "dmarc",
        "type": "TXT",
        "name": "_dmarc.{{input.name}}",
        "value": "v=DMARC1; p=none;",
        "ttl": "Auto",
        "required": false,
        "status": "not_started",
        "failure_reason": null,
        "observed": []
      }
    ]
  }
}
