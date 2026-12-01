# 056. XSS in React — How React Helps

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

React renders ordinary text interpolation as text. URL and raw HTML contexts need separate policy.

**हिंदी में · इस सेक्शन का लक्ष्य** · अविश्वसनीय डेटा को ब्राउज़र में सुरक्षित तरीके से दिखाएँ।

## 🛡️ Defensive check

- [ ] Render a plain string and inspect that it does not become markup.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 057](057-dangerouslysetinnerhtml-risks.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
