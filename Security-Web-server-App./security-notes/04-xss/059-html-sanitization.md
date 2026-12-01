# 059. HTML Sanitization

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Sanitize against an explicit rich-text policy. Apply URL scheme rules separately where needed.

**हिंदी में · इस सेक्शन का लक्ष्य** · अविश्वसनीय डेटा को ब्राउज़र में सुरक्षित तरीके से दिखाएँ।

## 🛡️ Defensive check

- [ ] Assert that allowed formatting survives while an unapproved element is removed.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 060](060-dompurify-library.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
