# 087. Rainbow Table Attack

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Precomputed password tables lose reuse when salts are unique. Adaptive KDFs make guesses more expensive.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Explain why a random salt complements a strong KDF.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 088](088-brute-force-attack.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
