# 070. SameSite Cookie Attribute

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

SameSite controls cookie inclusion across sites. Select Strict, Lax or None based on legitimate flows.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Test login redirects and cross-site requests in the supported browsers.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 071](071-samesite-vs-csrf-token.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
