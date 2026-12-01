# 155. X-XSS-Protection (deprecated)

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

X-XSS-Protection is a legacy browser feature. Modern defenses use safe rendering and CSP.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र को मिलने वाले वास्तविक रिस्पॉन्स हेडर जाँचें।

## 🛡️ Defensive check

- [ ] Review whether to explicitly disable obsolete filtering on supported browsers.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 156](156-referrer-policy.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
