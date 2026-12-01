# 175. Preflight Requests Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Preflight evaluates a browser's requested method and headers. The actual request still needs authorization.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Check a permitted preflight followed by a rejected unauthorized write.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 176](176-cors-in-express-nestjs.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
