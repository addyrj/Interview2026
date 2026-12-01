# 406. localStorage Security Risks

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

localStorage is script-readable and persistent for the origin.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र तक पहुँचने वाला डेटा और स्क्रिप्ट सीमित रखें।

## 🛡️ Defensive check

- [ ] Inventory locally stored values and remove unnecessary credentials or personal fields.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 103](../06-authentication/103-token-storage.md) · [Next topic 407](407-sessionstorage-security.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
