# 073. CSRF in SPAs (React/Next.js)

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

A SPA must send application CSRF proof on protected writes when browser-managed credentials apply.

**हिंदी में · इस सेक्शन का लक्ष्य** · सत्र वाली लिखने की रिक्वेस्ट पर यूज़र की मंशा का प्रमाण जाँचें।

## 🛡️ Defensive check

- [ ] Verify the request wrapper attaches the proof and the server rejects requests without it.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 074](074-double-submit-cookie-pattern.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
