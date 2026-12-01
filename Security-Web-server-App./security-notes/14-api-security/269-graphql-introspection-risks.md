# 269. GraphQL Introspection — Risks

**Risk level** · Assess exposure and impact in the deployed service.

## 🔵 Definition or control

Introspection reveals schema details and can be limited where appropriate. Resolver authorization remains essential.

**हिंदी में · इस सेक्शन का लक्ष्य** · हर API पर पहचान, दायरा और अनुमति की जाँच करें।

## 🛡️ Defensive check

- [ ] Verify an unprivileged fixture cannot read restricted fields.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 270](270-graphql-depth-limiting.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)
