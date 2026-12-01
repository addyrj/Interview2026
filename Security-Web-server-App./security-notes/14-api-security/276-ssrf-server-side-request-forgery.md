# 276. SSRF — Server Side Request Forgery

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Server-side fetches cross an application network boundary and need controlled destinations.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर API पर पहचान, दायरा और अनुमति की जाँच करें।

## 🛡️ Defensive check

- [ ] Use a local stub endpoint to confirm only declared providers are reachable.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 025](../02-owasp-top10/025-a10-server-side-request-forgery.md) · [Next topic 277](277-ssrf-prevention.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
