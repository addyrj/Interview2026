# Rate Limiting Dos Q&A

## Important scenario Q&A

**Q. Login throttling inconveniences everyone behind one office gateway. How do you improve fairness?**

**A.** Combine appropriate account-level and source-level budgets, and keep independent capacity limits. Simulate shared-network users and measure false positives.

## [216. DoS vs DDoS Attack](../../security-notes/12-rate-limiting-dos/216-dos-vs-ddos-attack.md)

**Q. What should you remember about DoS vs DDoS Attack?**

**A.** Denial of service exhausts resources. Distributed incidents involve multiple sources.

**Q. How would you verify the defense?**

**A.**

- Map limits for connections, queue work and expensive operations.

## [217. Rate Limiting — DDoS, Brute Force, API Abuse Prevention](../../security-notes/12-rate-limiting-dos/217-rate-limiting.md)

**Q. What should you remember about Rate Limiting — DDoS, Brute Force, API Abuse Prevention?**

**A.** Use quotas keyed by the appropriate trusted identity and apply separate work or concurrency limits where needed.

## [218. Rate Limiting in Express](../../security-notes/12-rate-limiting-dos/218-rate-limiting-in-express.md)

**Q. What should you remember about Rate Limiting in Express?**

**A.** Configure Express rate limits with trustworthy principal or proxy-derived keys.

**Q. How would you verify the defense?**

**A.**

- Check allowed, exhausted and reset states with a controlled clock.

## [219. Rate Limiting in NestJS](../../security-notes/12-rate-limiting-dos/219-rate-limiting-in-nestjs.md)

**Q. What should you remember about Rate Limiting in NestJS?**

**A.** Make NestJS throttling explicit for controllers and sensitive routes.

**Q. How would you verify the defense?**

**A.**

- Verify global defaults and intentional per-route overrides.

## [220. Rate Limiting in Nginx](../../security-notes/12-rate-limiting-dos/220-rate-limiting-in-nginx.md)

**Q. What should you remember about Rate Limiting in Nginx?**

**A.** Nginx can limit requests before they reach the app.

**Q. How would you verify the defense?**

**A.**

- Validate configuration and check staging burst and rejection behavior.

## [221. Rate Limiting with Redis](../../security-notes/12-rate-limiting-dos/221-rate-limiting-with-redis.md)

**Q. What should you remember about Rate Limiting with Redis?**

**A.** Distributed counters require atomic updates and a clear expiry policy.

**Q. How would you verify the defense?**

**A.**

- Run concurrent fixture requests and check that quota accounting stays consistent.

## [222. IP-based Rate Limiting](../../security-notes/12-rate-limiting-dos/222-ip-based-rate-limiting.md)

**Q. What should you remember about IP-based Rate Limiting?**

**A.** IP limits depend on trusted forwarding and can affect users behind shared networks.

**Q. How would you verify the defense?**

**A.**

- Test direct and proxied paths with documented trusted hops.

## [223. User-based Rate Limiting](../../security-notes/12-rate-limiting-dos/223-user-based-rate-limiting.md)

**Q. What should you remember about User-based Rate Limiting?**

**A.** Use an authenticated user or tenant key for fairness after identity is known.

**Q. How would you verify the defense?**

**A.**

- Confirm one tenant exceeding quota leaves another unaffected.

## [224. API Rate Limiting](../../security-notes/12-rate-limiting-dos/224-api-rate-limiting.md)

**Q. What should you remember about API Rate Limiting?**

**A.** Budget API work by endpoint, identity and cost, with useful retry feedback.

**Q. How would you verify the defense?**

**A.**

- Verify an allowed request succeeds after the advertised recovery interval.

## [225. Sliding Window Rate Limit](../../security-notes/12-rate-limiting-dos/225-sliding-window-rate-limit.md)

**Q. What should you remember about Sliding Window Rate Limit?**

**A.** Sliding windows track recent activity rather than only calendar buckets.

**Q. How would you verify the defense?**

**A.**

- Check requests around a window boundary under a fake clock.

## [226. Token Bucket Rate Limit](../../security-notes/12-rate-limiting-dos/226-token-bucket-rate-limit.md)

**Q. What should you remember about Token Bucket Rate Limit?**

**A.** A token bucket supports controlled bursts and refills at a defined rate.

**Q. How would you verify the defense?**

**A.**

- Simulate depletion and refill without relying on real sleep.

## [227. Brute Force Protection](../../security-notes/12-rate-limiting-dos/227-brute-force-protection.md)

**Q. What should you remember about Brute Force Protection?**

**A.** Protect sign-in, reset and token endpoints with layered attempt controls.

**Q. How would you verify the defense?**

**A.**

- Exercise account and source quotas and confirm responses avoid enumeration.

## [228. Slow Loris Attack](../../security-notes/12-rate-limiting-dos/228-slow-loris-attack.md)

**Q. What should you remember about Slow Loris Attack?**

**A.** Slow partial traffic can tie up connections and worker capacity.

**Q. How would you verify the defense?**

**A.**

- Review idle budgets and record the resources held per unfinished request.

## [229. Slow Loris Prevention](../../security-notes/12-rate-limiting-dos/229-slow-loris-prevention.md)

**Q. What should you remember about Slow Loris Prevention?**

**A.** Use idle timeouts, minimum progress expectations where supported and admission limits.

**Q. How would you verify the defense?**

**A.**

- Verify a benign stalled fixture is closed automatically.

## [230. Connection Limiting in Nginx](../../security-notes/12-rate-limiting-dos/230-connection-limiting-in-nginx.md)

**Q. What should you remember about Connection Limiting in Nginx?**

**A.** Connection limits cap active work independently of request-rate policy.

**Q. How would you verify the defense?**

**A.**

- Confirm a local fixture reaches the cap and frees capacity on close.

## [231. Request Timeout Configuration](../../security-notes/12-rate-limiting-dos/231-request-timeout-configuration.md)

**Q. What should you remember about Request Timeout Configuration?**

**A.** Configure read, upstream and overall time budgets deliberately.

**Q. How would you verify the defense?**

**A.**

- Trace a slow dependency and verify timeout status and cleanup.

## [232. Body Size Limiting](../../security-notes/12-rate-limiting-dos/232-body-size-limiting.md)

**Q. What should you remember about Body Size Limiting?**

**A.** Set body limits at compatible proxy and application boundaries.

**Q. How would you verify the defense?**

**A.**

- Verify over-limit requests do not enter the handler.

## [233. Cloudflare DDoS Protection](../../security-notes/12-rate-limiting-dos/233-cloudflare-ddos-protection.md)

**Q. What should you remember about Cloudflare DDoS Protection?**

**A.** An edge protection service can absorb or filter traffic while the origin still needs controlled access.

**Q. How would you verify the defense?**

**A.**

- Review whether the origin is protected independently of public DNS.

## [234. AWS Shield](../../security-notes/12-rate-limiting-dos/234-aws-shield.md)

**Q. What should you remember about AWS Shield?**

**A.** AWS Shield addresses selected DDoS risks. Evaluate coverage and response ownership for deployed resources.

**Q. How would you verify the defense?**

**A.**

- Inventory protected entry points and define escalation responsibilities.

## [235. WAF — Web Application Firewall](../../security-notes/12-rate-limiting-dos/235-waf-web-application-firewall.md)

**Q. What should you remember about WAF — Web Application Firewall?**

**A.** A WAF filters requests at an edge or service boundary. Application controls still enforce semantics.

**Q. How would you verify the defense?**

**A.**

- Review one monitored rule with both normal and denied fixture traffic.

## [236. WAF Rules + Configuration](../../security-notes/12-rate-limiting-dos/236-waf-rules-configuration.md)

**Q. What should you remember about WAF Rules + Configuration?**

**A.** Deploy WAF changes with staged observation, explicit exceptions and change review.

**Q. How would you verify the defense?**

**A.**

- Verify expected traffic remains unaffected after tightening a rule.

## [237. Bot Detection](../../security-notes/12-rate-limiting-dos/237-bot-detection.md)

**Q. What should you remember about Bot Detection?**

**A.** Bot signals guide risk decisions and require false-positive monitoring.

**Q. How would you verify the defense?**

**A.**

- Compare accessibility tools, trusted crawlers and abnormal rates in synthetic cases.

## [238. CAPTCHA Strategies](../../security-notes/12-rate-limiting-dos/238-captcha-strategies.md)

**Q. What should you remember about CAPTCHA Strategies?**

**A.** Use CAPTCHA selectively and verify responses on the server.

**Q. How would you verify the defense?**

**A.**

- Test challenge failure, replay and accessible alternatives.

## [239. Honeypot Technique](../../security-notes/12-rate-limiting-dos/239-honeypot-technique.md)

**Q. What should you remember about Honeypot Technique?**

**A.** A defensive decoy is useful only with isolation, ownership and safe alert handling.

**Q. How would you verify the defense?**

**A.**

- Trigger a benign internal canary and check that the alert reaches the owner.

## [240. Geo-blocking](../../security-notes/12-rate-limiting-dos/240-geo-blocking.md)

**Q. What should you remember about Geo-blocking?**

**A.** Location policy can reduce exposure but is an imperfect proxy for identity.

**Q. How would you verify the defense?**

**A.**

- Test documented coverage and permit approved exceptions safely.
