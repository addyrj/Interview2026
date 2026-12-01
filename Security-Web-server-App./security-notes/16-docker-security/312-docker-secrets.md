# 312. Docker Secrets

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Container secrets should reach the right workload through scoped runtime delivery.

**हिंदी में · इस सेक्शन का लक्ष्य** · कंटेनर की पहचान, फ़ाइल और नेटवर्क पहुँच सीमित रखें।

## 🛡️ Defensive check

- [ ] Check the secret is absent from layers and logs.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 313](313-environment-variables-in-docker.md) · [Reference](https://docs.docker.com/engine/security/)
