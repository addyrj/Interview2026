# 040. Path Traversal Attack

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Path traversal risk arises when an untrusted selector escapes its intended file boundary.

**हिंदी में** · फ़ाइल चयन को तय directory की सीमा के अंदर रखें।

## ⚠️ Threat scenario

A download service that accepts filesystem paths may expose files belonging to another project or tenant.

## 🛡️ Prevention checklist

- [ ] Prefer opaque IDs.
- [ ] Map them to records the principal may access.
- [ ] Isolate storage and test denied paths.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Does a normalized path establish user authorization?**

No. Normalization addresses path interpretation. The application must still check access to the selected object.

## 🚨 Red flag

File download routes accept arbitrary disk paths.

## ➡️ Next topic

041 · Path Traversal Prevention

[Reference](https://cheatsheetseries.owasp.org/)
