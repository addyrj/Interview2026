# 104. Refresh Token Rotation

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Replace refresh tokens atomically and define a replay response for a consumed token family.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Simulate simultaneous redemption and verify only one request can succeed.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 101](101-jwt-expiry-refresh-strategy.md) · [Next topic 105](105-multi-factor-authentication-mfa.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
