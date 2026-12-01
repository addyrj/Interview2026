# 098. JWT Common Vulnerabilities

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

JWT acceptance depends on signature, trusted keys, algorithm and claim policy.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Include rejected fixtures for invalid signature, expired token and incorrect audience.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 097](097-jwt-security.md) · [Next topic 099](099-jwt-algorithm-confusion-alg-none.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
