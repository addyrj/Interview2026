# 177. CORS in Nginx

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

If Nginx owns CORS, avoid duplicate policies in the upstream application.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र की origin नीति और cookie के दायरे को अलग जाँचें।

## 🛡️ Defensive check

- [ ] Read the final browser-facing response and verify only one intended origin value appears.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 178](178-cors-bypass-techniques.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
