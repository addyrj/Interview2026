# 048. Stored XSS

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Apply output safeguards every time stored content is read.

**हिंदी में · इस सेक्शन का लक्ष्य** · अविश्वसनीय डेटा को ब्राउज़र में सुरक्षित तरीके से दिखाएँ।

## 🛡️ Defensive check

- [ ] Save a fixture comment and verify all readers display it as text.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 049](049-dom-based-xss.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
