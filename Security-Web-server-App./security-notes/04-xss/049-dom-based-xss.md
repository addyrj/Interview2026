# 049. DOM-based XSS

**Risk level** · High where the affected path handles sensitive data or privileged actions.

## 🔵 Definition or control

Keep untrusted DOM data out of HTML parsing sinks.

**हिंदी में · इस सेक्शन का लक्ष्य** · अविश्वसनीय डेटा को ब्राउज़र में सुरक्षित तरीके से दिखाएँ।

## 🛡️ Defensive check

- [ ] Render a fragment with textContent and verify it creates no element.

## ⚫ Interview practice

Explain where you would enforce this control in your stack. Describe the expected result of the check above and the evidence you would record.

[Next topic 050](050-xss-vs-csrf-difference.md) · [Reference](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

## Browser example

Use a text sink for content that should stay text. This browser demonstration creates an element in memory and changes no existing UI.

```javascript
const element = document.createElement("span");
const displayName = "<sample>";
element.textContent = displayName;
console.assert(element.childElementCount === 0);
console.assert(element.textContent === displayName);
```
