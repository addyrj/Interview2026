# 001. What is Security + Why it Matters

**Risk level** · Depends on the affected assets, exposure, and privileges.

## 🔵 Simple definition

Security protects data and operations against unauthorized access, change, and disruption.

**हिंदी में** · सुरक्षा डेटा और सेवाओं को अनधिकृत पहुँच, बदलाव और रुकावट से बचाती है।

## ⚠️ Threat scenario

A public API can expose private records when it treats a valid session as permission for every operation.

## 💀 Real-world incident

Equifax disclosed a 2017 breach affecting around 147 million people. It is an example of the scale a confidentiality failure can reach. [FTC Equifax settlement](https://www.ftc.gov/enforcement/refunds/equifax-data-breach-settlement)

## 🛡️ Prevention checklist

- [ ] List the data and actions that matter.
- [ ] Place a server-side policy check before each protected action.
- [ ] Exercise a permitted and a denied request.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What should you secure first?**

Start with high-impact assets and the boundaries that can expose or modify them.

## 🚨 Red flag

A logged-in user can reach another customer's data.

## ➡️ Next topic

002 · CIA Triad

[Reference](https://cheatsheetseries.owasp.org/)
