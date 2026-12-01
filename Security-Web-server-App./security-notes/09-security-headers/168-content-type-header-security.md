# 168. Content-Type Header Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Correct Content-Type separates data formats and browser interpretation.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र को मिलने वाले वास्तविक रिस्पॉन्स हेडर जाँचें।

## 🛡️ Defensive check

- [ ] Send JSON with the intended MIME type and serve user files as appropriate attachments.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 169](169-accept-header-security.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
