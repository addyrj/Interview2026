# 095. Session Hijacking

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Limit session theft impact with protected transport, safe storage, short lifetimes and revocation.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Verify a revoked fixture session cannot be reused after logout.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 096](096-session-security-best-practices.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
