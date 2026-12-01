# 298. Nginx SSL Configuration

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

TLS termination needs correct certificate chains, renewal automation and upstream policy.

**हिंदी में · इस सेक्शन का लक्ष्य** · सर्वर पर केवल ज़रूरी सेवाएँ और कनेक्शन खुले रखें।

## 🛡️ Defensive check

- [ ] Verify externally visible chains and decide which upstream hops require TLS.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 299](299-nginx-headers-configuration.md) · [Reference](https://cheatsheetseries.owasp.org/)
