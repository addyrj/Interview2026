# 247. Stored Procedures Security

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Stored procedures require the same parameterization and privilege review as application code.

**हिंदी में · इस सेक्शन का लक्ष्य** · डेटाबेस की पहचान, अनुमति, प्रश्न और बैकअप सुरक्षित रखें।

## 🛡️ Defensive check

- [ ] Inspect dynamic SQL and verify the calling role has only required execution grants.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 248](248-database-encryption-at-rest.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html)
