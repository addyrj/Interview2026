# 110. OAuth Common Vulnerabilities

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

OAuth integrations can fail through weak callback validation, broad grants or token leakage.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Test that an unexpected state, issuer or redirect destination is rejected.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 111](111-openid-connect-security.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
