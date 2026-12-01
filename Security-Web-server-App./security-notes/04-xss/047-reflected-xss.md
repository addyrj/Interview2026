# 047. Reflected XSS

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Encode request-derived values at the response sink.

**हिंदी में · इस सेक्शन का लक्ष्य** · अविश्वसनीय डेटा को ब्राउज़र में सुरक्षित तरीके से दिखाएँ।

## 🛡️ Defensive check

- [ ] Render a harmless angle-bracket string and verify it appears as text.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 046](046-xss-complete.md) · [Next topic 048](048-stored-xss.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
