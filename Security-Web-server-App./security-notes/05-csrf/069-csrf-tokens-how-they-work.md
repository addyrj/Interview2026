# 069. CSRF Tokens — How They Work

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

A synchronizer token is unpredictable and bound to session state. Validate it on writes.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Test missing, mismatched and wrong-session tokens with fixture sessions.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 070](070-samesite-cookie-attribute.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
