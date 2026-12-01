# 041. Path Traversal Prevention

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Path confinement needs canonical resolution plus operating-system controls against symlinks and unsafe concurrent changes.

**हिंदी में** · फ़ाइल सीमा के लिए canonical path और symlink की सुरक्षा भी ज़रूरी है।

## ⚠️ Threat scenario

A simple prefix comparison can mistake an adjacent directory for an allowed one.

## 🛡️ Prevention checklist

- [ ] Use server-owned file IDs where possible.
- [ ] Avoid trusting writable path components.
- [ ] Enforce permissions independently of string checks.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What is safer than implementing path checks in every route?**

Centralize storage access behind a scoped API with opaque file IDs and authorization.

## 🚨 Red flag

A lexical startsWith test is the only file access boundary.

## ➡️ Next topic

042 · Code Injection

[Reference](https://cheatsheetseries.owasp.org/)
