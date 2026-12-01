# 072. CSRF in REST APIs

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Cookie-authenticated REST writes still need CSRF controls. A deliberately attached bearer header has a different request model.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Check credential mode and reject unsupported content types before dispatch.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 073](073-csrf-in-spas-react-next-js.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
