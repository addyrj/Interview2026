# 111. OpenID Connect Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

OIDC adds identity claims to OAuth flows. Validate the ID token and correlate it to the login request.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Check issuer, audience, expiry and the expected nonce when required.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 112](112-sso-security-considerations.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
