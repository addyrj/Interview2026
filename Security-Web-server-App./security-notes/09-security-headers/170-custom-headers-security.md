# 170. Custom Headers Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Custom headers need an owner, limited semantics and safe redaction.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र को मिलने वाले वास्तविक रिस्पॉन्स हेडर जाँचें।

## 🛡️ Defensive check

- [ ] Check that an application never trusts client-supplied internal identity headers.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 171](../10-cors-cookies/171-cors-security.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
