# 071. SameSite vs CSRF Token

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

SameSite reduces cross-site cookie use. CSRF tokens explicitly prove possession of required request state.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Explain why a sibling origin can matter even when requests are same-site.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 072](072-csrf-in-rest-apis.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
