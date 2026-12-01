# 162. Cache-Control for Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Sensitive responses need deliberate browser and intermediary cache policy.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र को मिलने वाले वास्तविक रिस्पॉन्स हेडर जाँचें।

## 🛡️ Defensive check

- [ ] Check that private account details are never served from another user's cache entry.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 163](163-helmet-js.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
