# 398. href="javascript:" Attack

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Treat navigation destinations as structured URLs and enforce approved schemes.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र तक पहुँचने वाला डेटा और स्क्रिप्ट सीमित रखें।

## 🛡️ Defensive check

- [ ] Reject an unsupported protocol in a local fixture without navigating.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 399](399-clickjacking-attack.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
