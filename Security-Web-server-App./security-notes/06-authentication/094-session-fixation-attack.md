# 094. Session Fixation Attack

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Session fixation is prevented by changing the session identifier at login and other trust transitions.

**हिंदी में · इस सेक्शन का लक्ष्य** · पहचान, सत्र, रीसेट और लॉगआउट की सीमाएँ अलग जाँचें।

## 🛡️ Defensive check

- [ ] Starting with an anonymous fixture session, confirm its ID cannot access the authenticated session.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 095](095-session-hijacking.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
