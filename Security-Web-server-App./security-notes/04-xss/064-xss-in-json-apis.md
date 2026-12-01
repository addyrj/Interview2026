# 064. XSS in JSON APIs

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

JSON should be served as JSON and rendered through safe client sinks.

**हिंदी में · इस सेक्शन का लक्ष्य** · अविश्वसनीय डेटा को ब्राउज़र में सुरक्षित तरीके से दिखाएँ।

## 🛡️ Defensive check

- [ ] Verify the MIME type and confirm a returned string is displayed as text.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 065](065-xss-in-file-uploads.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
