# 182. HttpOnly Flag

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

HttpOnly prevents script access to the cookie through normal cookie APIs.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Verify a session cookie is unavailable to script while still sent on intended requests.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 183](183-secure-flag.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
