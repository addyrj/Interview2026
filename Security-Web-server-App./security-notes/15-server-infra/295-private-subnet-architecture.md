# 295. Private Subnet Architecture

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Private subnet design needs explicit routing and outbound access based on workload requirements.

**हिंदी में · इस सेक्शन का लक्ष्य** · सर्वर पर केवल ज़रूरी सेवाएँ और कनेक्शन खुले रखें।

## 🛡️ Defensive check

- [ ] Trace update and database traffic without assuming the workload is unreachable from every other segment.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 296](296-nginx-security-configuration.md) · [Reference](https://cheatsheetseries.owasp.org/)
