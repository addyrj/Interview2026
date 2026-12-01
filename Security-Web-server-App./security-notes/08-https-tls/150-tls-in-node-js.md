# 150. TLS in Node.js

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

In Node.js keep hostname and chain verification enabled, and configure custom trust only for intended peers.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर ज़रूरी कनेक्शन पर सही प्रमाणपत्र और पहचान जाँचें।

## 🛡️ Defensive check

- [ ] Verify a local client accepts its designated test CA and rejects an unrelated one.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 151](../09-security-headers/151-security-headers-why-important.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html)
