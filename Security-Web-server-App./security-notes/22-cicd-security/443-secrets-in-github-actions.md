# 443. Secrets in GitHub Actions

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Inject secrets only into the jobs and environments that need them.

**हिंदी में · इस सेक्शन का लक्ष्य** · बिल्ड, रिलीज़, और डिप्लॉयमेंट पहचान को अलग सुरक्षित रखें।

## 🛡️ Defensive check

- [ ] Use a dummy value to verify logs and artifacts do not disclose it.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 444](444-github-token-security.md) · [Reference](https://docs.github.com/en/actions/reference/security/secure-use)
