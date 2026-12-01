# 067. CSRF Attack Example

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Cookie-authenticated writes need a separate signal that the user intended the request from an approved context.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Test that a synthetic write with a valid session and missing CSRF proof is denied.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Apply topic 066](066-csrf-complete.md) · [Next topic 068](068-csrf-prevention-complete-guide.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
