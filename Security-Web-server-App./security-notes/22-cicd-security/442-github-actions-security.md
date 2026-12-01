# 442. GitHub Actions Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Treat workflow inputs as untrusted, pin dependencies deliberately and scope job permissions.

**हिंदी में · इस सेक्शन का लक्ष्य** · बिल्ड, रिलीज़, और डिप्लॉयमेंट पहचान को अलग सुरक्षित रखें।

## 🛡️ Defensive check

- [ ] Verify an untrusted pull request cannot reach deployment secrets.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 443](443-secrets-in-github-actions.md) · [Reference](https://docs.github.com/en/actions/reference/security/secure-use)
