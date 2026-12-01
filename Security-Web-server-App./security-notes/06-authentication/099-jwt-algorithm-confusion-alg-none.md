# 099. JWT Algorithm Confusion (alg:none)

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Pin accepted algorithms and keys to issuer policy. Token headers do not choose the verification policy.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Confirm unsigned and unsupported-algorithm tokens are rejected by the verifier.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 100](100-jwt-secret-key-best-practices.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
