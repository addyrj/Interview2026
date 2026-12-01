# 501. Implement 2FA (TOTP)

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Enroll TOTP under verified identity and enforce attempts and replay controls.

**हिंदी में · इस सेक्शन का लक्ष्य** · रक्षा नियंत्रण बनाकर उसके पास और फ़ेल दोनों केस जाँचें।

## 🛡️ Defensive check

- [ ] Test valid, expired and repeated fixture codes without real user secrets.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 106](../../06-authentication/106-totp-how-it-works-google-auth.md) · [Next topic 502](../502-implement-secure-password-reset/notes.md) · [Reference](https://cheatsheetseries.owasp.org/)
