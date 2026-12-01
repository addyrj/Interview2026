# 195. Encrypted Cookies

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Authenticated encryption can conceal cookie data and detect modification. Server-side session references simplify revocation.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Test that stale or modified fixture ciphertext is rejected.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 196](../11-input-validation/196-input-validation-complete-guide.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
