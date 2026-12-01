# 169. Accept Header Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Negotiate supported Accept values deliberately and avoid echoing them as response metadata.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र को मिलने वाले वास्तविक रिस्पॉन्स हेडर जाँचें।

## 🛡️ Defensive check

- [ ] Return an explicit outcome for an unsupported media type.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 170](170-custom-headers-security.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
