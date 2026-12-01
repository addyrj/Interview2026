# 408. IndexedDB Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

IndexedDB stores structured origin-scoped records that scripts can read under origin policy.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र तक पहुँचने वाला डेटा और स्क्रिप्ट सीमित रखें।

## 🛡️ Defensive check

- [ ] Verify logout and deletion remove intended sensitive local records.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 409](409-web-crypto-api.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
