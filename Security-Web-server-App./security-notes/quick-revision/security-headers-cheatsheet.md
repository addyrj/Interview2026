# HTTP security headers quick revision

Use these checks to explain the control, its boundary, and how you would verify it in an interview.

- Use CSP to control script, object and framing policy. Use an isolated staging page to verify expected scripts and framing. [Topic 152](../09-security-headers/152-content-security-policy-csp.md)
- Set the intended MIME type and add nosniff where applicable. Test a document and a static asset. [Topic 153](../09-security-headers/153-x-content-type-options.md)
- Choose a referrer policy that preserves needed navigation while limiting URL disclosure. [Topic 156](../09-security-headers/156-referrer-policy.md)
- Set HSTS over HTTPS after confirming certificate coverage and subdomain readiness. [Topic 158](../09-security-headers/158-hsts-header.md)
- Set caching according to data sensitivity. Shared caches must never serve one account’s private response to another. [Topic 162](../09-security-headers/162-cache-control-for-security.md)
- Inspect headers at the browser-facing response for documents, assets, redirects and errors. [Topic 167](../09-security-headers/167-testing-security-headers.md)
