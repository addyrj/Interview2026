# 101. JWT Expiry + Refresh Strategy

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Use bounded access-token lifetimes and define how a refresh is authorized, rotated and rejected.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Test expiry and ensure a refresh cannot widen privileges.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 102](102-jwt-revocation-strategies.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
