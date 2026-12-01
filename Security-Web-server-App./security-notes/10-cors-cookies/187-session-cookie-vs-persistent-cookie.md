# 187. Session Cookie vs Persistent Cookie

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Persistent cookies specify expiry. Session cookies are typically tied to browser sessions, subject to restore behavior.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Confirm server-side expiry works regardless of browser restoration.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 188](188-cookie-theft-prevention.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
