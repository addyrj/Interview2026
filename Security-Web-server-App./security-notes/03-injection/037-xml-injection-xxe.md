# 037. XML Injection + XXE

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

An XML parser can resolve external resources when its policy permits them. Untrusted XML needs a constrained parser.

**हिंदी में** · अनजान XML में बाहरी संसाधन पढ़ने की सुविधा बंद रखें।

## ⚠️ Threat scenario

A parser configured for trusted documents can gain unnecessary filesystem or network access when reused for uploads.

## 🛡️ Prevention checklist

- [ ] Disable DTD and external resolution as supported.
- [ ] Bound input size.
- [ ] Test the installed parser with a harmless local fixture.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Where should a parser-specific default be verified?**

Check the selected library version and prove behavior with a regression test.

## 🚨 Red flag

The upload handler relies on unverified XML parser defaults.

## ➡️ Next topic

038 · Template Injection (SSTI)

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html)
