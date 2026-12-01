# 036. LDAP Injection

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Directory-service filters and distinguished names use different grammars and escaping rules.

**हिंदी में** · LDAP फ़िल्टर और distinguished name की escaping अलग होती है।

## ⚠️ Threat scenario

Using a general string sanitizer can leave a directory query with unintended meaning.

## 🛡️ Prevention checklist

- [ ] Use typed lookup functions.
- [ ] Use context-appropriate escaping where required.
- [ ] Restrict the bind account.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Why must LDAP escaping match the destination context?**

An escaped value for one grammar may still have structural meaning in another.

## 🚨 Red flag

The same escaping helper is used for every LDAP input position.

## ➡️ Next topic

037 · XML Injection + XXE

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/LDAP_Injection_Prevention_Cheat_Sheet.html)
