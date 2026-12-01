# 277. SSRF Prevention

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Prefer predefined destinations and enforce address, redirect and egress policy where needed.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर API पर पहचान, दायरा और अनुमति की जाँच करें।

## 🛡️ Defensive check

- [ ] Check approved and disallowed fixture destinations without connecting to live targets.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 025](../02-owasp-top10/025-a10-server-side-request-forgery.md) · [Next topic 278](278-mass-assignment-in-apis.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
