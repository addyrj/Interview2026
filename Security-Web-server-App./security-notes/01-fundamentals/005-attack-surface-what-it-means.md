# 005. Attack Surface — What it Means

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

The attack surface includes reachable interfaces, exposed data paths, and permissions that allow effects.

**हिंदी में** · अटैक सर्फेस में उपलब्ध API, नेटवर्क रास्ते, और काम करने की अनुमतियाँ आती हैं।

## ⚠️ Threat scenario

Unused administrative routes and public diagnostics expose interfaces that still need maintenance.

## 🛡️ Prevention checklist

- [ ] Inventory externally reachable endpoints.
- [ ] Remove unnecessary interfaces.
- [ ] Validate access at the deployed boundary.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Does an internal URL remove the need for authorization?**

Internal services still need controls commensurate with the data and actions they expose.

## 🚨 Red flag

Debug routes appear in a production route inventory.

## ➡️ Next topic

006 · Defense in Depth

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
