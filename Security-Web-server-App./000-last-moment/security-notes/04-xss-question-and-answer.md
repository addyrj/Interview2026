# Xss Q&A

## Important scenario Q&A

**Q. A help page needs rich formatting from users. How do you render it safely?**

**A.** Use a vetted sanitizer with a defined policy for HTML and URLs. Verify approved formatting survives and unsupported content remains inert.

## [046. XSS — What + How it Works (Complete Guide)](../../security-notes/04-xss/046-xss-complete.md)

**Q. What should you remember about XSS — What + How it Works (Complete Guide)?**

**A.** Render untrusted content using context-appropriate text or output encoding. Sanitize intentionally rich HTML and use CSP as a second layer.

## [047. Reflected XSS](../../security-notes/04-xss/047-reflected-xss.md)

**Q. What should you remember about Reflected XSS?**

**A.** Encode request-derived values at the response sink.

**Q. How would you verify the defense?**

**A.**

- Render a harmless angle-bracket string and verify it appears as text.

## [048. Stored XSS](../../security-notes/04-xss/048-stored-xss.md)

**Q. What should you remember about Stored XSS?**

**A.** Apply output safeguards every time stored content is read.

**Q. How would you verify the defense?**

**A.**

- Save a fixture comment and verify all readers display it as text.

## [049. DOM-based XSS](../../security-notes/04-xss/049-dom-based-xss.md)

**Q. What should you remember about DOM-based XSS?**

**A.** Keep untrusted DOM data out of HTML parsing sinks.

**Q. How would you verify the defense?**

**A.**

- Render a fragment with textContent and verify it creates no element.

## [050. XSS vs CSRF — Difference](../../security-notes/04-xss/050-xss-vs-csrf-difference.md)

**Q. What should you remember about XSS vs CSRF — Difference?**

**A.** XSS concerns executing content in an origin. CSRF concerns browser-attached authority on unwanted requests.

**Q. How would you verify the defense?**

**A.**

- Explain which control protects rendering and which protects a cookie-authenticated state change.

## [051. XSS Prevention — Complete Guide](../../security-notes/04-xss/051-xss-prevention-complete-guide.md)

**Q. What should you remember about XSS Prevention — Complete Guide?**

**A.** Prefer safe sinks, context-specific encoding and vetted sanitization for intentionally rich HTML.

**Q. How would you verify the defense?**

**A.**

- Review text, attribute, URL and rich-text rendering separately.

## [052. Content Security Policy (CSP)](../../security-notes/04-xss/052-content-security-policy-csp.md)

**Q. What should you remember about Content Security Policy (CSP)?**

**A.** CSP restricts permitted sources and script execution as defense in depth.

**Q. How would you verify the defense?**

**A.**

- Review a staging policy in report-only mode before enforcing it.

## [053. CSP Headers — Complete Guide](../../security-notes/04-xss/053-csp-headers-complete-guide.md)

**Q. What should you remember about CSP Headers — Complete Guide?**

**A.** Use deliberately chosen CSP directives. Pair script restrictions with object-src and base-uri where suitable.

**Q. How would you verify the defense?**

**A.**

- Verify the actual document response contains the intended policy.

## [054. CSP in Node.js/Express](../../security-notes/04-xss/054-csp-in-node-js-express.md)

**Q. What should you remember about CSP in Node.js/Express?**

**A.** In Express, apply CSP on document responses through a supported middleware or explicit policy.

**Q. How would you verify the defense?**

**A.**

- Test a per-response nonce against both its header and its rendered script tag.

## [055. CSP in Nginx](../../security-notes/04-xss/055-csp-in-nginx.md)

**Q. What should you remember about CSP in Nginx?**

**A.** Set CSP at the owning Nginx layer and account for header inheritance.

**Q. How would you verify the defense?**

**A.**

- Check both a normal page and an error response after a config test.

## [056. XSS in React — How React Helps](../../security-notes/04-xss/056-xss-in-react-how-react-helps.md)

**Q. What should you remember about XSS in React — How React Helps?**

**A.** React renders ordinary text interpolation as text. URL and raw HTML contexts need separate policy.

**Q. How would you verify the defense?**

**A.**

- Render a plain string and inspect that it does not become markup.

## [057. dangerouslySetInnerHTML — Risks](../../security-notes/04-xss/057-dangerouslysetinnerhtml-risks.md)

**Q. What should you remember about dangerouslySetInnerHTML — Risks?**

**A.** Raw HTML rendering requires explicit trust or a maintained sanitizer.

**Q. How would you verify the defense?**

**A.**

- Review every raw HTML sink and prove untrusted content takes the sanitization path.

## [058. XSS in Next.js](../../security-notes/04-xss/058-xss-in-next-js.md)

**Q. What should you remember about XSS in Next.js?**

**A.** Review server rendering, serialized state and client sinks in Next.js.

**Q. How would you verify the defense?**

**A.**

- Inspect the emitted document and verify untrusted content stays in its intended context.

## [059. HTML Sanitization](../../security-notes/04-xss/059-html-sanitization.md)

**Q. What should you remember about HTML Sanitization?**

**A.** Sanitize against an explicit rich-text policy. Apply URL scheme rules separately where needed.

**Q. How would you verify the defense?**

**A.**

- Assert that allowed formatting survives while an unapproved element is removed.

## [060. DOMPurify Library](../../security-notes/04-xss/060-dompurify-library.md)

**Q. What should you remember about DOMPurify Library?**

**A.** DOMPurify performs HTML sanitization. Keep it current and avoid unsafe mutations after sanitization.

**Q. How would you verify the defense?**

**A.**

- Test a supported formatting fixture using the same DOM environment as production.

## [061. Input Validation vs Sanitization](../../security-notes/04-xss/061-input-validation-vs-sanitization.md)

**Q. What should you remember about Input Validation vs Sanitization?**

**A.** Validation checks the business contract. Sanitization transforms content to a permitted subset.

**Q. How would you verify the defense?**

**A.**

- Decide which is needed for an integer identifier and which for a rich-text bio.

## [062. Output Encoding](../../security-notes/04-xss/062-output-encoding.md)

**Q. What should you remember about Output Encoding?**

**A.** Encode according to the exact output context, as HTML text and URL data have different grammars.

**Q. How would you verify the defense?**

**A.**

- Use a fixture containing ampersands and quotes and inspect the resulting DOM.

## [063. XSS Filter Bypass Techniques](../../security-notes/04-xss/063-xss-filter-bypass-techniques.md)

**Q. What should you remember about XSS Filter Bypass Techniques?**

**A.** Treat denylist filters as weak controls and review the final parser context after decoding.

**Q. How would you verify the defense?**

**A.**

- Verify the application uses safe rendering even when a harmless fixture contains unfamiliar syntax.

## [064. XSS in JSON APIs](../../security-notes/04-xss/064-xss-in-json-apis.md)

**Q. What should you remember about XSS in JSON APIs?**

**A.** JSON should be served as JSON and rendered through safe client sinks.

**Q. How would you verify the defense?**

**A.**

- Verify the MIME type and confirm a returned string is displayed as text.

## [065. XSS in File Uploads](../../security-notes/04-xss/065-xss-in-file-uploads.md)

**Q. What should you remember about XSS in File Uploads?**

**A.** Keep untrusted uploads separate from trusted document origins and serve with deliberate content headers.

**Q. How would you verify the defense?**

**A.**

- Check that a fixture download is delivered as an attachment from the intended boundary.
