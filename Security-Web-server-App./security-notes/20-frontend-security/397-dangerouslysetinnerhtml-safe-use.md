# 397. dangerouslySetInnerHTML — Safe Use

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Intentionally rich HTML needs a vetted sanitizer and a clear allowlist.

**हिंदी में · इस सेक्शन का लक्ष्य** · ब्राउज़र तक पहुँचने वाला डेटा और स्क्रिप्ट सीमित रखें।

## 🛡️ Defensive check

- [ ] Verify supported formatting survives and unexpected markup is removed.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 059](../04-xss/059-html-sanitization.md) · [Next topic 398](398-href-javascript-attack.md) · [Reference](https://developer.mozilla.org/en-US/docs/Web/Security)
