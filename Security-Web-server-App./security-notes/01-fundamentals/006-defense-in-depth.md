# 006. Defense in Depth

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

Defense in depth uses independent controls so one failed check does not automatically cause full exposure.

**हिंदी में** · कई स्वतंत्र सुरक्षा जाँचें रखें ताकि एक के विफल होने पर बाकी सुरक्षा काम करे।

## ⚠️ Threat scenario

If an edge check fails, an application with no object policy can expose records.

## 🛡️ Prevention checklist

- [ ] Authenticate at the entry.
- [ ] Authorize per resource in the application.
- [ ] Scope database access and log denials.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**How do you test independent layers?**

In a trusted fixture, exercise the application policy directly and verify the data boundary also enforces scope.

## 🚨 Red flag

All protection depends on one gateway rule.

## ➡️ Next topic

007 · Principle of Least Privilege

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
