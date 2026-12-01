# 193. Cookie Best Practices in Next.js

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Keep cookie-setting logic server-side and check the response delivered by Next.js or its proxy.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Verify login, logout and expiry against the deployed host.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 194](194-signed-cookies.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
