# 058. XSS in Next.js

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Review server rendering, serialized state and client sinks in Next.js.

**हिंदी में · इस सेक्शन का लक्ष्य** · अविश्वसनीय डेटा को ब्राउज़र में सुरक्षित तरीके से दिखाएँ।

## 🛡️ Defensive check

- [ ] Inspect the emitted document and verify untrusted content stays in its intended context.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 059](059-html-sanitization.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
