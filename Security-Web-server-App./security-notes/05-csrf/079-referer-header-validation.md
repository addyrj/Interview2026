# 079. Referer Header Validation

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

If using Referer as fallback, parse it and compare its origin against a known configuration.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Verify malformed and absent values follow a deliberate failure policy.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 080](080-csrf-file-upload.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
