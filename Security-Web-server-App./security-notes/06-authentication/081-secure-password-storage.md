# 081. Secure Password Storage

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Use a salted adaptive password KDF and store the encoded verifier with parameters.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Confirm existing verifier formats can be upgraded on successful authentication.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 082](082-bcrypt-complete-guide.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
