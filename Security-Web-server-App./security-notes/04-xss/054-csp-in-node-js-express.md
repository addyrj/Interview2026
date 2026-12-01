# 054. CSP in Node.js/Express

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

In Express, apply CSP on document responses through a supported middleware or explicit policy.

**हिंदी में · इस सेक्शन का लक्ष्य** · अविश्वसनीय डेटा को ब्राउज़र में सुरक्षित तरीके से दिखाएँ।

## 🛡️ Defensive check

- [ ] Test a per-response nonce against both its header and its rendered script tag.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 055](055-csp-in-nginx.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
