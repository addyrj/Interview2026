# 114. API Key vs JWT

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

An API key is often an opaque credential. A JWT has signed claims that need explicit verification.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Compare revocation, scope and exposure risk for a machine client.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 115](115-credential-stuffing-attack.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
