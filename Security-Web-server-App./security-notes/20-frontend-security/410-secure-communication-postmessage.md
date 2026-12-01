# 410. Secure Communication (postMessage)

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

postMessage receivers must validate the sender and the payload. Send to the expected target origin.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र तक पहुँचने वाला डेटा और स्क्रिप्ट सीमित रखें।

## 🛡️ Defensive check

- [ ] Assert messages from an unexpected fixture origin are ignored.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 411](411-iframe-security.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
