# Monetization Q&A

## Important scenario Q&A

**Q. A purchase succeeds in the store but access is missing in the UI. How do you recover?**

**A.** Verify entitlement through the trusted purchase flow and reconcile pending or restored purchases. Test app restart and duplicate receipts in a sandbox.

## [269. In-App Purchases (Android)](../12-monetization/269-in-app-purchases-android.md)

**Q. Tricky interview question**

**Q:** A user buys "100 coins" but kills the app right after paying. Next launch coins are missing, yet the user was charged. How do you prevent this?

**A.** The purchase is stored by Play as *pending acknowledgement*. On every launch, `initConnection()` and the purchase listener re-deliver unfinished purchases (or call `getAvailablePurchases`). Your handler must be **idempotent**: verify the token on the server, credit coins once (store token), then consume. Never rely on in-memory state. If you never finish within 3 days, Google refunds the user.

**Q1. Consumable vs non-consumable?**

**A.** Consumable (coins) can be bought repeatedly and must be consumed; non-consumable (remove ads) is bought once and acknowledged.

**Q2. Why verify on server?**

**A.** Client can be hacked/rooted; fake purchases are common. Server calls Google API with the token.

**Q3. Can we use Razorpay/UPI for digital goods in an Android app?**

**A.** Google policy requires Play Billing for in-app digital goods in apps distributed via Play (with limited regional exceptions/programs — check current policy). Physical goods/services (Zomato order) can use other gateways.

**Q4. Does it work in Expo Go?**

**A.** No — native module; use a dev build.

**Q5. Where do I see test purchases?**

**A.** Play Console → Setup → License testing adds tester Gmail accounts; they are not charged.

## [270. In-App Purchases (iOS)](../12-monetization/270-in-app-purchases-ios.md)

**Q. Tricky interview question**

**Q:** `getProducts` returns an empty array on iOS even though the product exists. List causes.

**A.** (1) Paid Apps Agreement not active; (2) product status "Missing Metadata"/not ready; (3) wrong Product ID or bundle ID mismatch; (4) in-app purchase capability missing; (5) using simulator without StoreKit config / network issue; (6) products created minutes ago (propagation delay up to hours). Check each in this order.

**Q1. Why does Apple demand Restore Purchases?**

**A.** Users reinstall/switch devices; non-consumables and subscriptions must be recoverable.

**Q2. StoreKit 1 vs 2?**

**A.** StoreKit 2 is Swift-async with signed JWS transactions and simpler verification; libraries wrap whichever they support — check library notes.

**Q3. How to verify?**

**A.** Server calls App Store Server API (or validates JWS signature) — never trust client.

**Q4. How are IAPs reviewed?**

**A.** First IAP must be submitted with a new app version; later ones can go with any version.

**Q5. Can Razorpay be used for a digital subscription on iOS?**

**A.** Generally no — must use IAP (with narrow exceptions by region/program).

## [271. Subscriptions Setup](../12-monetization/271-subscriptions-setup.md)

**Q. Tricky interview question**

**Q:** A user cancelled yesterday but still sees premium today. Bug?

**A.** No. Cancelling only turns off *auto-renew*; the user paid until the period end, so access continues until `expiresAt`. Revoke access only on EXPIRED (or REFUND/REVOKE) events, not on CANCELED.

**Q1. Auto-renewing vs non-renewing?**

**A.** Auto-renewing charges every period; non-renewing is a fixed-term pass you must re-sell manually.

**Q2. What is a grace period?**

**A.** Extra days after a failed payment where access continues while the store retries.

**Q3. Free trial abuse?**

**A.** Stores allow a trial once per user/account (Apple per group); server must not grant extra trials.

**Q4. How to restore subscriptions?**

**A.** iOS Restore button / `getAvailablePurchases`; Android queries Play on launch.

**Q5. Why a backend?**

**A.** Cross-device access, fraud resistance, web/Android/iOS entitlement sync.

## [272. react-native-iap Library](../12-monetization/272-react-native-iap-library.md)

**Q. Tricky interview question**

**Q:** Why can the purchase listener fire twice for one purchase and double-credit coins?

**A.** Listener registered multiple times (re-render without cleanup, React StrictMode double effects), or the purchase is re-delivered because it was never finished. Make the handler idempotent (store processed transaction ids/tokens, server credits once) and always remove listeners in cleanup.

**Q1. Hook vs functions?**

**A.** `useIAP` manages connection/state for you; functions give control outside components.

**Q2. Why does it not work in Expo Go?**

**A.** Custom native code not bundled in Expo Go.

**Q3. What does `finishTransaction` do per platform?**

**A.** Android: consume (consumable) or acknowledge; iOS: finish the StoreKit transaction.

**Q4. react-native-iap vs RevenueCat?**

**A.** IAP lib = client wrapper only; RevenueCat = wrapper + backend validation, entitlements, analytics (fee).

**Q5. How to test locally?**

**A.** Android: license testers + Play-installed build; iOS: sandbox account or StoreKit configuration file.

## [273. RevenueCat — Subscription Management](../12-monetization/273-revenuecat-subscription-management.md)

**Q. Tricky interview question**

**Q:** A user subscribed on iPhone and then opens your Android app, logged in. They are not Pro. Why, and how to fix it?

**A.** Each install got a different anonymous RevenueCat App User ID. Subscription is attached to the iPhone's anonymous id. Fix: call `Purchases.logIn(yourUserId)` on both platforms so purchases are merged under one ID; entitlements then show everywhere (Apple/Google subscriptions themselves remain store-specific; RevenueCat merges the entitlement).

**Q1. Entitlement vs offering vs package?**

**A.** Entitlement = access level; offering = set of products to show; package = one purchasable item in an offering.

**Q2. Why use RevenueCat?**

**A.** No backend validation, cross-platform sync, analytics, experiments; trade-off = fee after revenue threshold and vendor dependency.

**Q3. Does it replace Play Billing/StoreKit?**

**A.** No — it wraps them; users still pay through the stores.

**Q4. How to know purchases on your backend?**

**A.** Webhooks or REST API.

**Q5. Expo Go support?**

**A.** Only preview mode; real purchases need a dev build.

## [274. Ads Integration (AdMob)](../12-monetization/274-ads-integration-admob.md)

**Q. Tricky interview question**

**Q:** Your banner is blank in production but works with TestIds. Why?

**A.** Usually: new ad units take a few hours to start serving; app not yet published/verified in AdMob; low fill in your region; wrong platform's unit id used; payment/policy review pending. Test IDs always fill, so they prove the code works, not the account setup.

**Q1. Banner vs interstitial vs rewarded?**

**A.** Banner = small persistent strip; interstitial = full-screen at transitions; rewarded = opt-in video for in-app reward.

**Q2. Why test ads?**

**A.** Clicking your own live ads is invalid traffic and can disable the account.

**Q3. Is `expo-ads-admob` usable?**

**A.** No — removed; use `react-native-google-mobile-ads` with a dev build.

**Q4. What is eCPM?**

**A.** Earnings per 1000 impressions.

**Q5. How to be GDPR compliant?**

**A.** Show UMP consent form before loading ads.

## [275. Stripe Payments in RN](../12-monetization/275-stripe-payments-in-rn.md)

**Q. Tricky interview question**

**Q:** User paid successfully but the app crashed before showing success. Order never created. How should the system avoid this?

**A.** Order fulfilment must not depend on the client. The Stripe webhook (`payment_intent.succeeded`) reaches your server independent of the app; it marks the order paid. On next launch, the app fetches order status from the server. Add idempotency keys so retries don't double-charge.

**Q1. PaymentIntent?**

**A.** Stripe object tracking one payment lifecycle; its `client_secret` lets the client confirm it.

**Q2. Why an ephemeral key?**

**A.** Gives the app temporary scoped access to a customer's saved payment methods.

**Q3. Publishable vs secret key?**

**A.** Publishable = client-safe; secret = server only.

**Q4. How is 3D Secure handled?**

**A.** Payment Sheet presents authentication automatically.

**Q5. Razorpay vs Stripe in India?**

**A.** Razorpay supports UPI, netbanking, wallets natively; Stripe is better for international cards — pick by audience.
