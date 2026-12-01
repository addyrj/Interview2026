# 038. Template Injection (SSTI)

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Server-side template injection risk results when a template engine evaluates untrusted text as template source.

**हिंदी में** · अनजान टेक्स्ट को template source की तरह चलाने से SSTI का जोखिम आता है।

## ⚠️ Threat scenario

A customization feature can turn text editing into template execution if the same renderer handles both.

## 🛡️ Prevention checklist

- [ ] Use trusted templates and pass input as data.
- [ ] Scope exposed helper functions.
- [ ] Test that template-looking content stays literal.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Does output encoding solve server-side template evaluation?**

Output encoding addresses the output context. The application must also prevent untrusted template compilation.

## 🚨 Red flag

The renderer compiles a template string supplied in a request.

## ➡️ Next topic

039 · Header Injection

[Reference](https://cheatsheetseries.owasp.org/)
