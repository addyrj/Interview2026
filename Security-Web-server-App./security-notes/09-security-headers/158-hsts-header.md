# 158. HSTS Header

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

HSTS is honored over authenticated HTTPS connections.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र को मिलने वाले वास्तविक रिस्पॉन्स हेडर जाँचें।

## 🛡️ Defensive check

- [ ] Verify the deployed hostname sends the intended max-age.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 159](159-cross-origin-opener-policy-coop.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
