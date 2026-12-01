# 402. Prototype Pollution in Frontend

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Unsafe merges can alter properties inherited by unrelated objects. Validate data before merging.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र तक पहुँचने वाला डेटा और स्क्रिप्ट सीमित रखें।

## 🛡️ Defensive check

- [ ] Reject unexpected keys and verify sensitive defaults remain intact.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 403](403-dependency-security-npm-audit.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
