# 148. OCSP Stapling

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

OCSP stapling can supply a signed status response with the handshake. Client behavior depends on policy.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर ज़रूरी कनेक्शन पर सही प्रमाणपत्र और पहचान जाँचें।

## 🛡️ Defensive check

- [ ] Check whether the server presents status information and how monitoring handles expiry.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 149](149-ssl-labs-testing.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html)
