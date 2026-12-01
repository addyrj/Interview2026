# 138. HSTS — HTTP Strict Transport Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

HSTS tells supporting browsers to use HTTPS for subsequent requests.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर ज़रूरी कनेक्शन पर सही प्रमाणपत्र और पहचान जाँचें।

## 🛡️ Defensive check

- [ ] Verify the HTTPS response sends the intended age and validate subdomains before broadening scope.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 139](139-hsts-preloading.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html)
