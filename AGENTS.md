# Email Checker API

Validate an email address's format and check whether its domain accepts mail
via MX records.

## Endpoints

- `GET /api/check?email=<address>` — returns format validity, domain, MX
  records, and a deliverability guess (good / no_mail / unknown / invalid)
- `GET /api/quota` — tier + remaining calls

## Auth

`X-API-Key` header (demo keys: `demo-free`, `demo-pro`) or RapidAPI proxy secret.

## Workflow

```bash
cd /storage/emulated/0/AI-Projects/html-test/email-check-api
python -m pytest
git add . && git commit -m "msg" && git push
```

Push to GitHub `main` → Render auto-deploys. DNS uses public resolvers
(1.1.1.1 / 8.8.8.8) so it works everywhere.
