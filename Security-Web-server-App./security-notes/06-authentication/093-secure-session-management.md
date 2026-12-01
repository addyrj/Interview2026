# 093. Secure Session Management

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Use unpredictable session IDs, expiration and secure cookies, and rotate sessions at privilege changes.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Verify login reissues the cookie and invalidates its prior value.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 094](094-session-fixation-attack.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
