# 245. Database Connection Pooling Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Connection pooling can retain session state across requests.

**हिंदी में · इस सेक्शन का लक्ष्य** · डेटाबेस की पहचान, अनुमति, प्रश्न और बैकअप सुरक्षित रखें।

## 🛡️ Defensive check

- [ ] Verify tenant and transaction state are reset or locally scoped when connections return.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 246](246-parameterized-queries.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html)
