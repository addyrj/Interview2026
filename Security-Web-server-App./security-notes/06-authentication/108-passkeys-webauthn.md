# 108. Passkeys + WebAuthn

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

WebAuthn uses public-key assertions bound to a relying party and origin.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Verify challenge freshness, expected origin and binding to the intended account.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 109](109-oauth-2-0-security.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
