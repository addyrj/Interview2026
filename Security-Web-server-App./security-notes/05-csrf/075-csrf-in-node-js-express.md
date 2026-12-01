# 075. CSRF in Node.js/Express

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Install CSRF checks before Express write handlers and align them with cookie/session middleware.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Verify a valid token permits a document update and an absent token prevents storage changes.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 076](076-csurf-package-deprecated.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
