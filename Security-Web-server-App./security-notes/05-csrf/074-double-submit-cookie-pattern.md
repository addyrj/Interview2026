# 074. Double Submit Cookie Pattern

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

A signed double-submit scheme binds the token to session context and verifies both representations.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Check token replay across two fixture sessions is rejected.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 075](075-csrf-in-node-js-express.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
