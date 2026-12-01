# 118. Broken Access Control — Deep Dive

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Enforce authorization on each action and resource under a server-derived principal.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर कार्रवाई और संसाधन पर सर्वर अनुमति जाँचे।

## 🛡️ Defensive check

- [ ] Use an actor/action/resource test matrix including denial across tenant boundaries.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 119](119-idor-insecure-direct-object-reference.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
