# 136. Self-Signed Certificates — Risks

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

A self-signed certificate requires explicit trust distribution. Keep client verification enabled.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर ज़रूरी कनेक्शन पर सही प्रमाणपत्र और पहचान जाँचें।

## 🛡️ Defensive check

- [ ] Use an isolated test CA and verify the client refuses an unrelated certificate.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 137](137-let-s-encrypt-setup.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html)
