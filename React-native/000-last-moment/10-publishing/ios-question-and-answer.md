# Ios Q&A

## Important scenario Q&A

**Q. An iOS release crashes before JavaScript starts. What evidence comes first?**

**A.** Identify the build and read symbolicated crash diagnostics where available. Check native initialization and compare with a prior working build.

## [226. Apple Developer Account Setup ($99/year)](../../10-publishing/ios/226-apple-developer-account-setup.md)

**Q. Tricky interview question**

Q: क्या बिना $99 के real iPhone पर app चला सकते हैं?

**A.** हाँ, free Apple ID से Xcode के ज़रिए अपने device पर, पर profile 7 दिन में expire होती है, TestFlight/App Store नहीं मिलता और कई capabilities (Push, IAP आदि) बंद रहती हैं।

**Q1. Individual vs Organization में क्या फर्क?**

**A.** Individual में आपका नाम seller; Organization में company नाम, D-U-N-S चाहिए, team roles मिलते हैं।

**Q2. Team ID क्या है?**

**A.** 10-character ID जो आपके developer team को पहचानती है; signing में लगती है।

**Q3. Membership expire हो जाए तो?**

**A.** नए updates submit नहीं हो सकते और app store से हट सकता है।

**Q4. Fee waiver?**

**A.** कुछ nonprofits/शिक्षण संस्थाओं के लिए Apple waiver देता है — Apple की site पर देखें।

**Q5. Account roles?**

**A.** Account Holder, Admin, App Manager, Developer, Marketing आदि।

## [227. iOS App Signing — Complete Guide](../../10-publishing/ios/227-ios-app-signing-complete-guide.md)

**Q. Tricky interview question**

Q: Certificate valid है, फिर भी build में "No profile matching" error आ रहा है। क्यों?

**A.** Profile में bundle ID या certificate मेल नहीं खाता, या profile expire/revoked है, या capability (Push) profile में enabled नहीं है। Fix: portal में profile regenerate करो, सही cert attach करो और Xcode में refresh।

**Q1. Certificate और Provisioning Profile में फर्क?**

**A.** Certificate = developer की पहचान; Profile = app + cert + devices + entitlements को जोड़ने वाली अनुमति।

**Q2. CSR क्या है?**

**A.** Certificate Signing Request — Keychain Access में बनती है, जिससे Apple certificate जारी करता है।

**Q3. Automatic vs Manual signing?**

**A.** Automatic में Xcode/EAS सब बनाता है; Manual में आप खुद certs/profiles चुनते हैं (CI में अक्सर manual)।

**Q4. Entitlements क्या हैं?**

**A.** App की विशेष क्षमताएँ (Push, Sign in with Apple, App Groups) जो profile में allow होनी चाहिए।

**Q5. Certificate expire हो तो?**

**A.** पहले से बने app users के लिए चलता रहता है, पर नया build/update नए cert से करना होगा।

## [228. Certificates (Development + Distribution)](../../10-publishing/ios/228-certificates-development-distribution.md)

**Q. Tricky interview question**

Q: Certificate expire हो गया तो क्या App Store पर live app बंद हो जाएगा?

**A.** नहीं। Live app चलता रहता है। Expire होने से सिर्फ नए builds sign नहीं हो सकते। नया certificate बनाकर नई profile से अगला update भेजना होगा।

**Q1. Development और Distribution certificate में फर्क?**

**A.** Development test devices पर run करने के लिए; Distribution TestFlight/App Store/Ad Hoc के लिए।

**Q2. .cer और .p12 में फर्क?**

**A.** .cer सिर्फ public certificate; .p12 में certificate + private key दोनों होते हैं।

**Q3. CSR किसलिए?**

**A.** Apple को आपकी public key देने के लिए; certificate उसी से जारी होता है।

**Q4. Key खो गई तो?**

**A.** पुराना certificate revoke करके नया CSR/cert बनाओ।

**Q5. EAS क्यों आसान है?**

**A.** Certificates cloud में रखता है और अपने आप बनाता है।

## [229. App ID + Bundle ID](../../10-publishing/ios/229-app-id-and-bundle-id.md)

**Q. Tricky interview question**

Q: Release के बाद Bundle ID बदलना पड़े तो?

**A.** बदली नहीं जा सकती; नई Bundle ID = नया app। पुराने users, reviews, ratings, purchases नहीं जाते। इसलिए शुरू में ही सोचकर सही ID रखो।

**Q1. App ID और Bundle ID में फर्क?**

**A.** Bundle ID सिर्फ नाम है; App ID = Team ID prefix + Bundle ID + capabilities का portal record।

**Q2. Explicit vs Wildcard?**

**A.** Explicit एक app, पूरी capabilities; Wildcard कई apps, सीमित capabilities।

**Q3. Staging और production साथ कैसे चलाएँ?**

**A.** अलग Bundle IDs।

**Q4. Team ID prefix क्यों?**

**A.** App ID का पूरा रूप `TEAMID.bundle.id` है, जो keychain sharing आदि में काम आता है।

**Q5. Bundle ID कहाँ-कहाँ दिखती है?**

**A.** Xcode, Info.plist (CFBundleIdentifier), App Store Connect, provisioning profile।

## [230. iOS Certificates & Provisioning Profiles](../../10-publishing/ios/230-ios-certificates-provisioning.md)

**Q. Tricky interview question**

**Q: Your iOS Distribution Certificate expires. What happens to existing App Store users? What do you need to do?**

**A.** Existing users are **not affected** — apps already installed on devices continue to work normally. The certificate is only used at build time to sign the IPA; once installed, iOS doesn't re-check the certificate expiry. However, you **cannot submit new builds** to TestFlight or the App Store with an expired certificate. You must: (1) Renew the certificate at developer.apple.com (or let EAS handle it) — this creates a new certificate. (2) Regenerate provisioning profiles that reference the old certificate — they become invalid. (3) Sign new builds with the new certificate. EAS Build handles certificate renewal automatically if you run `eas credentials` or on the next build. In Xcode, auto-signing handles this. For manual CI pipelines: add a certificate expiry check to your monitoring.

**Q1. What is an iOS Distribution Certificate?**

**A.** A Distribution Certificate is issued by Apple and proves your identity as an iOS developer. It's used to cryptographically sign your app for distribution via TestFlight or the App Store. Apple allows max 2 distribution certificates per developer account. The certificate + private key is exported as a `.p12` file. Expires after 1 year — must renew annually. Without it, you cannot submit builds.

**Q2. What is a Provisioning Profile?**

**A.** A provisioning profile links three things: (1) your App ID (bundle identifier), (2) your distribution certificate, (3) allowed devices (for development/ad hoc) or unlimited (App Store). Download as `.mobileprovision`. Types: Development (specific devices), Ad Hoc (up to 100 UDIDs), App Store (for submission). Must be regenerated when the certificate changes.

**Q3. What is Xcode's "Automatic Signing"?**

**A.** Xcode's automatic signing manages certificates and provisioning profiles for you. Enable in Project → Signing & Capabilities → "Automatically manage signing". Xcode creates/renews certificates and provisioning profiles as needed. Works well for individual developers. For teams (shared CI), manual signing or EAS Build is more reliable — automatic signing requires a logged-in Apple account on the build machine.

**Q4. What is EAS Credentials and how does it help?**

**A.** EAS (Expo Application Services) Credentials is a vault that stores your iOS certificates and provisioning profiles encrypted on Expo's servers. During `eas build`, EAS automatically uses the stored credentials to sign your iOS build — no need for a Mac with Xcode locally. Run `eas credentials` to manage them: view, download, upload new, or let EAS auto-generate from your Apple account via App Store Connect API key.

**Q5. What is the difference between App Store and Ad Hoc distribution?**

**A.** App Store**: signed for unlimited users via App Store (or TestFlight external testing). Submitted to App Store Connect. Requires Apple review for public distribution. **Ad Hoc**: signed for up to 100 specific device UDIDs registered in your Apple Developer account. Installed directly (no App Store). Used for beta testing with known testers. Testers must register their device UDID before you create the profile. For most teams: use TestFlight (App Store profile, internal testing, no UDID needed) instead of Ad Hoc.

## [231. TestFlight & App Store Submission](../../10-publishing/ios/231-testflight-app-store.md)

**Q. Tricky interview question**

**Q: Your iOS app gets rejected with "Guideline 3.1.1 — In-App Purchases". You have a subscription feature using Stripe. What do you do?**

**A.** Apple's guideline 3.1.1 requires that digital goods and subscriptions sold within iOS apps must use Apple In-App Purchases (IAP) — Apple takes 15-30%. This applies to: digital subscriptions, virtual currency, unlocking features, digital content. Stripe (or Razorpay, Paytm) is fine for physical goods and real-world services. Solution: (1) Implement `StoreKit` / `expo-in-app-purchases` for in-app subscription purchase on iOS. (2) If your service is also available on web/Android at a lower price (no Apple fee), Apple now allows mentioning your website for account management, but you cannot link to external purchase from within the iOS app. (3) If it's a cross-platform subscription (user pays on web), use the "reader" app exception — you can provide access but not prompt to purchase. This is a very common interview question because it's a painful real-world gotcha for Indian devs shipping on both Android + iOS.

**Q1. What is TestFlight and how is it different from App Store?**

**A.** TestFlight is Apple's beta testing platform. Upload a build to App Store Connect → it appears in TestFlight → distribute to testers. Internal testers (team members, up to 25): available immediately, no review. External testers (up to 10,000): requires Beta App Review (1-2 days), then invite via email or public link. Builds expire after 90 days. App Store: public release, full App Store Review, no expiry.

**Q2. What is `buildNumber` and how is it different from `version`?**

**A.** `version` (`CFBundleShortVersionString`): user-visible version string ("1.2.0") — shown on App Store page. `buildNumber` (`CFBundleVersion`): integer string, must increment for every TestFlight/App Store upload (even if version stays same). Apple rejects duplicate build numbers. You can have version "1.0.0" with buildNumbers 1, 2, 3... as you iterate. EAS `--auto-increment` automates this.

**Q3. What is phased release on App Store?**

**A.** Phased release gradually delivers an update over 7 days: 1% → 2% → 5% → 10% → 20% → 50% → 100% of auto-update users per day. Useful for monitoring crash rate on new versions before full exposure. You can pause the rollout at any stage. Note: users who manually check for updates always get the new version regardless of phased rollout percentage. Different from Play Store's rolling release (you control %).

**Q4. How do you handle the App Tracking Transparency (ATT) requirement?**

**A.** iOS 14.5+ requires apps to show an ATT prompt before tracking users across apps/websites (e.g., Facebook Ads, AppsFlyer). Add `NSUserTrackingUsageDescription` to Info.plist, use `expo-tracking-transparency` or `react-native-tracking-transparency` to show the prompt at the right time (after onboarding, not at launch). If user denies: don't track. IDFA becomes zeros. Failure to implement when tracking = App Store rejection.

**Q5. What are the screenshot requirements for App Store submission?**

**A.** Required device sizes (2024): iPhone 6.7" (1290×2796 px, iPhone 15 Pro Max) and iPhone 5.5" (1242×2208 px, iPhone 8 Plus) are minimum required. iPad Pro 12.9" required if app supports iPad. Min 2 screenshots, max 10 per device. PNG or JPEG, no transparency. Must accurately represent the app — fake UI or competitor screenshots = rejection. App Store Preview videos (optional) can increase conversion.

## [232. Xcode Setup for Publishing](../../10-publishing/ios/232-xcode-setup-for-publishing.md)

**Q. Tricky interview question**

Q: Archive menu grey है, क्यों?

**A.** Selected destination simulator है, या scheme/Release config सही नहीं। "Any iOS Device (arm64)" चुनें और सही scheme। साथ ही signing errors भी Archive रोक सकती हैं।

**Q1. Windows पर iOS build कैसे?**

**A.** EAS Build (cloud Mac) या किराये का Mac/CI macOS runner।

**Q2. Workspace vs Project?**

**A.** Workspace में Pods भी जुड़े होते हैं; RN के लिए हमेशा workspace।

**Q3. Automatic signing क्या करता है?**

**A.** Xcode अपने आप cert, App ID, profile बनाता/अपडेट करता है।

**Q4. Version और Build में फर्क?**

**A.** Version (CFBundleShortVersionString) user को दिखता है; Build (CFBundleVersion) हर upload पर अलग होना चाहिए।

**Q5. Organizer क्या है?**

**A.** Archives देखने, validate और distribute करने की window।

## [233. Info.plist — Important Settings](../../10-publishing/ios/233-info-plist-important-settings.md)

**Q. Tricky interview question**

Q: `Linking.canOpenURL('whatsapp://')` iOS पर हमेशा false देता है, Android पर true। क्यों?

**A.** iOS में `LSApplicationQueriesSchemes` में scheme whitelist होना ज़रूरी है (privacy)। जोड़ने के बाद app rebuild करो। Android 11+ पर भी `<queries>` चाहिए होता है।

**Q1. Info.plist क्या है?**

**A.** iOS app की metadata/config XML फ़ाइल।

**Q2. Expo में कैसे बदलें?**

**A.** `app.json` → `ios.infoPlist`।

**Q3. ITSAppUsesNonExemptEncryption क्या?**

**A.** Export compliance flag; सिर्फ standard HTTPS हो तो `false` रखने से हर बार सवाल नहीं पूछा जाता।

**Q4. CFBundleVersion vs CFBundleShortVersionString?**

**A.** पहला build number, दूसरा user-visible version।

**Q5. Permission string न दें तो?**

**A.** iOS app को crash कर सकता है और App Store rejection होगा।

## [234. App Permissions in iOS](../../10-publishing/ios/234-app-permissions-in-ios.md)

**Q. Tricky interview question**

Q: User ने "Don't Allow" दबाया। आपने फिर `request...Async()` बुलाया, पर popup नहीं आया। क्यों?

**A.** iOS पहली बार के बाद popup नहीं दिखाता; status `denied` और `canAskAgain=false` आता है। बदलने का एक ही तरीका: user Settings में खुद बदले, इसलिए `Linking.openSettings()`।

**Q1. Usage description क्यों ज़रूरी?**

**A.** Apple अनिवार्य करता है; बिना इसके crash/rejection।

**Q2. Location के कितने levels?**

**A.** When In Use, Always, (और Precise vs Approximate)।

**Q3. Permission status कैसे बिना popup जाँचें?**

**A.** `get...PermissionsAsync()`।

**Q4. Settings कैसे खोलें?**

**A.** `Linking.openSettings()`।

**Q5. Expo Go में permission test?**

**A.** चलता है, पर Expo Go के नाम से कारण दिखता है; final test development/production build पर।

## [235. App Icons Setup (iOS)](../../10-publishing/ios/235-app-icons-setup-ios.md)

**Q. Tricky interview question**

Q: App Store Connect "Invalid large app icon" दिखाता है जबकि image 1024×1024 है। कारण?

**A.** सबसे आम कारण alpha channel (transparency) है। Image को alpha हटाकर export करो; कभी colour profile या format (PNG न होना) भी कारण होता है।

**Q1. iOS icon का सही size?**

**A.** 1024×1024 PNG, no alpha।

**Q2. Rounded corners कौन देता है?**

**A.** iOS खुद।

**Q3. Icon बदलने के लिए OTA चलेगा?**

**A.** नहीं, native asset है।

**Q4. Android से फर्क?**

**A.** Android adaptive layers; iOS एक image।

**Q5. Icon कहाँ बनता है?**

**A.** Images.xcassets/AppIcon।

## [236. Splash Screen Setup (iOS)](../../10-publishing/ios/236-splash-screen-setup-ios.md)

**Q. Tricky interview question**

Q: Splash बदला पर simulator पर पुराना ही दिख रहा है। क्यों?

**A.** iOS launch screen snapshot cache करता है, और splash native है इसलिए OTA से नहीं बदलता। App uninstall/reinstall और नया build चाहिए।

**Q1. Splash में JS चल सकती है?**

**A.** नहीं, वह native है; JS सिर्फ उसे रोक/हटा सकती है।

**Q2. Splash बहुत देर दिख रहा है, क्यों?**

**A.** `hideAsync()` नहीं बुलाया या JS में error/hang।

**Q3. OTA से splash बदलेगा?**

**A.** नहीं, नया build चाहिए।

**Q4. App Store पर splash की ज़रूरत?**

**A.** Launch screen अनिवार्य है (storyboard), नहीं तो iPhone पर letterbox दिखता है।

**Q5. Bare CLI में?**

**A.** LaunchScreen.storyboard edit करो।

## [237. Build Release IPA (Expo)](../../10-publishing/ios/237-build-release-ipa-expo.md)

**Q. Tricky interview question**

Q: EAS build सफल रहा, पर TestFlight में build नहीं दिख रहा। क्यों?

**A.** Build बनना और upload अलग हैं — `eas submit` चलाना होगा। Upload के बाद Apple processing में 10-30 मिनट लगते हैं; export compliance या missing metadata सवाल हो तो build "Missing Compliance" दिखा सकता है।

**Q1. IPA क्या है?**

**A.** iOS app archive जो device/Store पर install होता है।

**Q2. Mac के बिना IPA कैसे?**

**A.** EAS Build।

**Q3. preview और production profile?**

**A.** preview internal testers (Ad Hoc), production App Store के लिए।

**Q4. `eas submit` क्या करता है?**

**A.** IPA को App Store Connect पर upload करता है।

**Q5. Credentials कहाँ रहते हैं?**

**A.** EAS server पर (remote) या local credentials.json।

## [238. Build Release IPA (CLI)](../../10-publishing/ios/238-build-release-ipa-cli.md)

**Q. Tricky interview question**

Q: Debug में app चल रहा है, Release Archive में white screen आती है। संभावित कारण?

**A.** Release में Metro नहीं होता; JS bundle embed होना चाहिए। कारण: bundle script fail, runtime error जो debug में छिपा था (जैसे सिर्फ `__DEV__` में चलने वाला code), missing env/config, या ProGuard-जैसे optimization का असर। Xcode build log और device console (Console.app) देखो।

**Q1. Debug और Release में फर्क?**

**A.** Release optimized, JS embedded (Hermes), dev tools बंद।

**Q2. Archive क्या है?**

**A.** Release build का पैकेज जिससे IPA export/upload होता है।

**Q3. Validate क्यों?**

**A.** Upload से पहले Apple की checks चलाता है।

**Q4. Fastlane क्या है?**

**A.** Build/sign/upload automate करने वाला tool।

**Q5. CLI vs EAS कब?**

**A.** Native control/Mac हो तो CLI; सरलता/CI/Mac-रहित हो तो EAS।

## [239. EAS Build for iOS](../../10-publishing/ios/239-eas-build-for-ios.md)

**Q. Tricky interview question**

"मैंने Windows पर `eas build -p ios` चलाया, build success हुई, लेकिन iPhone पर install नहीं हो रही। क्यों?"

**A.** `.ipa` तभी install होता है जब (a) store distribution है → सिर्फ TestFlight/App Store से, या (b) internal/ad-hoc है → device का UDID provisioning profile में registered हो। Unregistered device पर install fail होगा। Fix: `eas device:create`, फिर build दोबारा करो (profile regenerate होती है)।

**Q1. EAS Build क्या है?**

**A.** Expo की cloud build service; Android/iOS binaries बनाती है, credentials manage करती है।

**Q2. Mac के बिना iOS build कैसे बनाएं?**

**A.** `eas build -p ios` — build Expo के Mac servers पर होती है। Apple Developer account फिर भी चाहिए।

**Q3. `preview` और `production` profile में क्या फर्क?**

**A.** preview = internal/ad-hoc distribution (registered devices); production = store distribution (TestFlight/App Store)।

**Q4. `appVersionSource: "remote"` क्या करता है?**

**A.** Build number EAS server पर track होता है; `autoIncrement` से हर build पर अपने-आप बढ़ता है।

**Q5. Local में EAS build चला सकते हैं?**

**A.** `eas build --local` से — लेकिन iOS के लिए Mac और Xcode चाहिए।

## [240. TestFlight — Complete Guide](../../10-publishing/ios/240-testflight-complete-guide.md)

**Q. Tricky interview question**

"Build upload हुई लेकिन TestFlight में testers को नहीं दिख रही, status 'Missing Compliance' है।"

**A.** Apple export compliance (encryption) answer के बिना build tester को नहीं देता। App Store Connect में build के पास warning icon पर click करके सवाल का जवाब दो, या `ITSAppUsesNonExemptEncryption=false` Info.plist में डालो ताकि आगे से पूछे ही नहीं।

**Q1. TestFlight में internal और external testers का फर्क?**

**A.** Internal = App Store Connect users (max 100), कोई review नहीं। External = कोई भी (max 10,000), Beta App Review चाहिए।

**Q2. Build कितने दिन valid रहती है?**

**A.** 90 दिन।

**Q3. UDID चाहिए क्या?**

**A.** नहीं। TestFlight में UDID register नहीं करना पड़ता (ad-hoc में करना पड़ता है)।

**Q4. Public link क्या है?**

**A.** External group के लिए link बनता है जिससे कोई भी (limit तक) join कर सकता है — email नहीं चाहिए।

**Q5. EAS से TestFlight कैसे भेजें?**

**A.** `eas submit -p ios` या build के साथ `--auto-submit`।

## [241. Upload to TestFlight](../../10-publishing/ios/241-upload-to-testflight.md)

**Q. Tricky interview question**

"`eas submit` success बोला, पर TestFlight में 1 घंटे बाद भी build नहीं दिखी। कारण?"

**A.** Upload और processing अलग चीज़ें हैं। Apple बाद में validation करता है (icon alpha channel, missing Info.plist keys, invalid binary)। Fail होने पर Apple email भेजता है ("Invalid Binary" + reason) और build कभी list नहीं होती। Email (Apple ID inbox) और ASC Activity tab देखो।

**Q1. `.p8` file क्या है?**

**A.** App Store Connect API Key की private key; सिर्फ एक बार download होती है।

**Q2. `ascAppId` क्या है?**

**A.** ASC में app का numeric Apple ID (App Information → General Information में)।

**Q3. Upload के तीन तरीके?**

**A.** `eas submit`, Transporter app, Xcode Organizer (और fastlane)।

**Q4. CI के लिए Apple ID password क्यों नहीं?**

**A.** 2FA की वजह से; API key बेहतर और secure है।

**Q5. Processing में कितना टाइम?**

**A.** आमतौर पर 10-30 मिनट, कभी ज़्यादा।

## [242. Internal Testing on TestFlight](../../10-publishing/ios/242-internal-testing-on-testflight.md)

**Q. Tricky interview question**

"Client का PM TestFlight link माँग रहा है, पर वह आपकी ASC team में नहीं है। क्या internal group में डाल सकते हैं?"

**A.** नहीं। Internal testers सिर्फ ASC team users होते हैं। उसे या तो ASC user बनाओ (limited role, जैसे Marketing/Customer Support) या External group में email/public link से जोड़ो (Beta App Review के बाद)।

**Q1. Internal tester limit?**

**A.** 100।

**Q2. Review चाहिए?**

**A.** नहीं।

**Q3. Auto-distribution क्या है?**

**A.** नई processed build group को अपने-आप मिलती है।

**Q4. Role कौन से ठीक रहते हैं?**

**A.** App Manager/Developer/Marketing — ज़रूरत के हिसाब से; least privilege रखो।

**Q5. Tester कैसे install करता है?**

**A.** TestFlight app से, उसी Apple ID से।

## [243. External Testing on TestFlight](../../10-publishing/ios/243-external-testing-on-testflight.md)

**Q. Tricky interview question**

"External group को build 1.0.0 (5) approve हो गई। अब 1.0.0 (6) डाली — क्या फिर से review लगेगा?"

**A.** आमतौर पर नहीं — same version (1.0.0) की नई build बिना full Beta Review के external testers को मिल सकती है। लेकिन version बदलकर 1.1.0 करो तो पहली build पर फिर review लगता है। (Apple बड़े बदलाव पर फिर review माँग सकता है — नियम बदल सकते हैं।)

**Q1. External limit?**

**A.** 10,000 testers।

**Q2. Beta App Review क्या है?**

**A.** Apple की हल्की जाँच (policy/crash), App Store review से कम सख़्त।

**Q3. Public link का फायदा?**

**A.** बिना email collect किए कोई भी जुड़ सकता है (limit तक)।

**Q4. Tester जुड़ने के लिए क्या चाहिए?**

**A.** iPhone/iPad + TestFlight app + Apple ID।

**Q5. Build कब expire होती है?**

**A.** 90 दिन बाद।

## [244. App Store Connect — Complete Guide](../../10-publishing/ios/244-app-store-connect-complete-guide.md)

**Q. Tricky interview question**

"ASC में app status 'Prepare for Submission' है, build upload भी हो गई, पर 'Add for Review' बटन disabled है। क्यों?"

**A.** कोई required field बाकी है: screenshots, description, privacy policy URL, App Privacy answers, age rating, price tier/availability, या build select नहीं हुई। ASC पर लाल warning/"Missing" badge वाले सेक्शन देखो।

**Q1. ASC क्या है?**

**A.** Apple का portal जिसमें app listing, builds, TestFlight, pricing, review होता है।

**Q2. Bundle ID और SKU में फर्क?**

**A.** Bundle ID app की unique technical identity; SKU सिर्फ आपका internal reference (user को नहीं दिखता)।

**Q3. Roles कौन से हैं?**

**A.** Account Holder, Admin, App Manager, Developer, Marketing, Sales, Customer Support, Finance etc.

**Q4. ASC API key कहाँ बनती है?**

**A.** Users and Access → Integrations।

**Q5. Version और Build में फर्क?**

**A.** Version = users को दिखने वाला (1.2.0); Build = हर upload का counter (42)।

## [245. Create App in App Store Connect](../../10-publishing/ios/245-create-app-in-app-store-connect.md)

**Q. Tricky interview question**

"ASC में App बनाया पर Bundle ID dropdown में आपका ID नहीं दिख रहा, जबकि Xcode में प्रोजेक्ट चल रहा है।"

**A.** ID Apple Developer portal में registered नहीं है (Xcode simulator build पर register नहीं करता) या वह दूसरी team के under है। Certificates, Identifiers & Profiles → Identifiers में explicit App ID बनाओ, या एक बार `eas build -p ios` चलाओ जो इसे register कर देगा। फिर ASC refresh करो।

**Q1. Bundle ID बाद में बदल सकते हैं?**

**A.** नहीं, app बनने के बाद नहीं।

**Q2. SKU क्या है?**

**A.** Internal unique string; reports में दिखती है।

**Q3. App name की limit?**

**A.** 30 characters।

**Q4. App ID (numeric) कहाँ मिलता है?**

**A.** App page → General → App Information → Apple ID।

**Q5. Explicit और Wildcard App ID?**

**A.** Explicit = एक app; Wildcard = कई apps पर (push/IAP नहीं चलते)।

## [246. App Information Setup](../../10-publishing/ios/246-app-information-setup.md)

**Q. Tricky interview question**

"Name 'FoodApp' देने पर 'name already in use' आया। आप क्या करेंगे?"

**A.** App Store पर नाम unique होता है (दूसरे developer का हो सकता है)। Name बदलो (जैसे "FoodApp - Order Biryani"), या दूसरे नाम से record बनाओ। Home screen पर दिखने वाला नाम (`CFBundleDisplayName`) ASC name से अलग रखा जा सकता है।

**Q1. Name और subtitle की limit?**

**A.** दोनों 30 characters।

**Q2. Age rating कैसे तय होती है?**

**A.** Questionnaire के जवाबों से Apple automatically निकालता है।

**Q3. Primary/Secondary category क्यों?**

**A.** Search और browse के लिए; Primary ज़्यादा ज़रूरी।

**Q4. Content Rights क्या है?**

**A.** Third-party content (जैसे music, news) का अधिकार है या नहीं।

**Q5. Info सभी versions पर लागू है?**

**A.** Name/subtitle/category आदि app-level हैं; description/screenshots version-level।

## [247. Pricing + Availability](../../10-publishing/ios/247-pricing-and-availability.md)

**Q. Tricky interview question**

"App को पहले free launch किया, अब ₹499 करना है। पुराने users का क्या होगा?"

**A.** Price बदलने से पहले download किए users app रखते हैं और नए users को price लगता है। iOS पर free ↔ paid बदलना संभव है, पर पहले से free users से पैसे नहीं लिए जाते। इसलिए आमतौर पर free + In-App Purchase/subscription मॉडल अपनाते हैं।

**Q1. Price कैसे तय होती है?**

**A.** Base country में price point चुनो; Apple बाकी देशों में convert करता है।

**Q2. Paid app के लिए क्या ज़रूरी?**

**A.** Paid Apps Agreement + tax + bank।

**Q3. Apple commission?**

**A.** Standard 30%; Small Business Program में 15% (शर्तें docs में)।

**Q4. Pre-order क्या है?**

**A.** Release से पहले users order कर लेते हैं और release पर auto download।

**Q5. देश कैसे रोकें?**

**A.** App Availability में countries unselect करो।

## [248. App Privacy Setup](../../10-publishing/ios/248-app-privacy-setup.md)

**Q. Tricky interview question**

"आप Firebase Analytics इस्तेमाल करते हैं, user login नहीं है। क्या 'Data Not Collected' चुन सकते हैं?"

**A.** नहीं। Firebase device identifiers और usage data collect करता है, जो purpose "Analytics" में आता है। सही उत्तर: Usage Data + Identifiers (Device ID) चुनो; "linked to user" आपकी setup पर निर्भर (user ID न हो तो often "not linked"), "tracking" तब Yes जब data ads/data brokers के लिए cross-app इस्तेमाल हो।

**Q1. Privacy label क्या है?**

**A.** App Store पेज पर दिखने वाला data-collection summary।

**Q2. ATT क्या है?**

**A.** App Tracking Transparency; cross-app tracking से पहले user की अनुमति का system prompt।

**Q3. Privacy manifest क्या है?**

**A.** `PrivacyInfo.xcprivacy` file जिसमें collected data और required-reason API usage घोषित है।

**Q4. Label बदलना हो तो?**

**A.** ASC में कभी भी edit/publish कर सकते हैं — नई version submit किए बिना।

**Q5. Third-party SDK का manifest?**

**A.** Apple की list वाले SDKs को अपना manifest और signature देना होता है।

## [249. Store Listing (iOS)](../../10-publishing/ios/249-store-listing-ios.md)

**Q. Tricky interview question**

"Release के बाद typo मिली। क्या नई build/review के बिना description ठीक कर सकते हैं?"

**A.** नहीं — Description, keywords, screenshots बदलने के लिए नई version submit + review चाहिए। सिर्फ **Promotional Text** (170 chars) कभी भी बिना review बदल सकते हो। इसलिए important announcements promo text में रखो।

**Q1. Keywords limit?**

**A.** 100 characters, comma-separated, space की ज़रूरत नहीं।

**Q2. Promo text की खासियत?**

**A.** Review के बिना edit हो सकता है।

**Q3. Support URL ज़रूरी है?**

**A.** हाँ, required।

**Q4. ASO क्या है?**

**A.** App Store Optimization — name/subtitle/keywords/screenshots से discoverability बढ़ाना।

**Q5. Localization कैसे?**

**A.** ASC में language जोड़ो और हर के लिए text भरो।

## [250. Screenshots + Preview Video](../../10-publishing/ios/250-screenshots-and-preview-video.md)

**Q. Tricky interview question**

"6.9\" screenshots upload किये, पर 6.5\" वाले tab में 'Missing'। क्या दोबारा सब बनाएँ?"

**A.** अगर ASC बड़े size के set से छोटे sizes auto-scale कर देता है, तो अलग से जरूरी नहीं (current spec देखो)। अगर tab required है तो उसी set से सही pixel size export करो। नियम Apple बदलता रहता है, इसलिए ASC के "required" marker पर भरोसा करो।

**Q1. कितने screenshots?**

**A.** 1 से 10 प्रति device size।

**Q2. Preview video की length?**

**A.** 15-30 सेकंड, अधिकतम 3।

**Q3. Alpha क्यों नहीं?**

**A.** ASC transparent images reject करता है।

**Q4. पहले screenshots क्यों ज़रूरी?**

**A.** Search results में पहले 2-3 ही दिखते हैं।

**Q5. Simulator से screenshot कैसे?**

**A.** `xcrun simctl io booted screenshot file.png` या Cmd+S।

## [251. Submit for App Review](../../10-publishing/ios/251-submit-for-app-review.md)

**Q. Tricky interview question**

"Rejected: Guideline 2.1 — 'We were unable to sign in'। आप क्या करेंगे?"

**A.** Resolution Center में Apple का message पढ़ो; demo account की validity/OTP सत्यापित करो (server पर demo user permanently active रखो, IP/geofence block न हो)। Review Notes अपडेट करो, नई build ज़रूरी नहीं हो तो उसी build पर "Reply" करके resubmit करो। Reviewers अमेरिका से test करते हैं — India-only geofence हो तो वह खोलो।

**Q1. Review में कितना समय?**

**A.** आमतौर पर 24-48 घंटे; कभी ज़्यादा।

**Q2. Metadata Rejected क्या है?**

**A.** सिर्फ listing में समस्या; नई build ज़रूरी नहीं।

**Q3. Phased release?**

**A.** Auto-update users को 7 दिन में धीरे-धीरे release।

**Q4. Rejected के बाद क्या?**

**A.** Resolution Center → fix → resubmit/reply।

**Q5. Expedited review?**

**A.** Critical bug के लिए Apple से request; हर बार मंज़ूर नहीं।

## [252. App Review Process (iOS)](../../10-publishing/ios/252-app-review-process-ios.md)

**Q. Tricky interview question**

Your app was "In Review" for 5 days and nothing happened. What do you do?

**A.** Do not resubmit (you lose queue position). First check Resolution Center for a message asking for info. If none, wait ~48-72 hrs, then use Apple's "Contact Us" > App Review > "Request status update". For urgent bugs, request Expedited Review. Never cancel and re-add unless Apple asks.

**Q1. Does an OTA update (EAS Update) need App Review?**

**A.** Not for JS/asset-only changes, as long as the app's primary purpose does not change (Guideline 2.5.2). Native changes need a new build + review.

**Q2. What is a Metadata Rejected?**

**A.** Only text/screenshots/privacy answers are wrong. You edit them and resubmit without uploading a new binary.

**Q3. Who is the audience for review notes?**

**A.** The human reviewer. Include demo account, how to reach hidden features, hardware needs, and region-specific steps.

**Q4. Can you appeal a rejection?**

**A.** Yes. Reply in Resolution Center, or use the App Review Board appeal from the Apple Developer site if you believe the guideline was misapplied.

**Q5. What is Expedited Review?**

**A.** A request form for critical bug fixes or time-sensitive events (e.g. IPL release). Apple may accept it, but it is not guaranteed.

## [253. Common Rejection Reasons (iOS)](../../10-publishing/ios/253-common-rejection-reasons-ios.md)

**Q. Tricky interview question**

You get rejected for 4.8 because you offer "Login with Google" only. Can you just add Facebook login?

**A.** No. The requirement is an equivalent login service that limits data collection to name/email, lets users hide email, and does not track for ads. Sign in with Apple satisfies it; Facebook does not. (Apple's wording was updated in 2024 — read the current 4.8 text.) Expo: `expo-apple-authentication`.

**Q1. Most common reason for rejection?**

**A.** 2.1 App Completeness — crashes, broken features, and missing demo accounts.

**Q2. Why does a missing usage description matter?**

**A.** The OS terminates the app when it accesses a protected API without the key, and review flags it.

**Q3. Can food-delivery apps use Razorpay?**

**A.** Yes. Physical goods/services are exempt from IAP. Digital goods inside the app are not.

**Q4. What is a privacy manifest?**

**A.** A `PrivacyInfo.xcprivacy` file declaring data collection and required-reason API use; Apple requires it for certain SDKs.

**Q5. Metadata rejected vs binary rejected?**

**A.** Metadata: edit text and resubmit, no new build. Binary: upload a new build.

## [254. App Review Guidelines](../../10-publishing/ios/254-app-review-guidelines.md)

**Q. Tricky interview question**

Is it allowed to download and execute JS from your server after App Review?

**A.** Yes, with limits. Guideline 2.5.2 allows interpreted code (JavaScript run by WebKit/JavaScriptCore) as long as it does not change the app's primary purpose, create a store-within-a-store, or bypass signing/security. That is why EAS Update/OTA is accepted, but turning a quiz app into a casino by OTA is a violation.

**Q1. Name the five sections.**

**A.** Safety, Performance, Business, Design, Legal.

**Q2. Where do IAP rules live?**

**A.** Business, 3.1.1 (and 3.1.3 for exceptions).

**Q3. What is guideline 4.2?**

**A.** Minimum functionality — the app must offer more than a repackaged website.

**Q4. Which rule requires account deletion?**

**A.** 5.1.1(v).

**Q5. What if you disagree with a rejection?**

**A.** Reply in Resolution Center, then appeal via App Review Board.

## [255. Production Release (iOS)](../../10-publishing/ios/255-production-release-ios.md)

**Q. Tricky interview question**

You paused the phased release at day 3, but users still report the new version. Why?

**A.** Phased release limits automatic updates only. Users who open the App Store and tap Update, or who already downloaded it, still get the new version. Pausing prevents further auto-updates; it is not a rollback. Fix with a new build or an OTA JS fix.

**Q1. Can you roll back an iOS release?**

**A.** Not directly. You release a new version with the fix (or removal from sale).

**Q2. What are the release options?**

**A.** Manual, automatic after approval, or automatic after approval no earlier than a chosen date.

**Q3. How long can a phased release be paused?**

**A.** Up to 30 days.

**Q4. Does `eas submit` publish to users?**

**A.** No. It uploads to App Store Connect; you still submit for review and release.

**Q5. What is the best hotfix path?**

**A.** JS-only: EAS Update. Native change: new build + review (request expedited if critical).

## [256. App Updates (iOS)](../../10-publishing/ios/256-app-updates-ios.md)

**Q. Tricky interview question**

You shipped version 2.5.0 (build 57), found a typo in the App Store metadata only. Do you need a new build?

**A.** No. Metadata edits on a version not yet released need no new binary; for an already-live version you can edit some fields (like description, keywords, screenshots) only via a new version submission, while certain fields (e.g. promotional text) can be changed without review. Check App Store Connect for which fields are editable.

**Q1. Version vs build number?**

**A.** Version is what users see; build number must be unique per upload.

**Q2. How to force users to update?**

**A.** Backend minimum version + gate screen linking to the App Store.

**Q3. Can you update an app without review?**

**A.** JS/asset changes via OTA, within Apple's rules.

**Q4. What does "Missing Compliance" mean?**

**A.** Export compliance (encryption) question unanswered for that build.

**Q5. Is there an iOS in-app update API?**

**A.** No official one like Android's; use a prompt and deep link.

## [257. App Store Optimization (ASO)](../../10-publishing/ios/257-app-store-optimization-aso.md)

**Q. Tricky interview question**

You called `StoreReview.requestReview()` but no dialog appeared in production. Bug?

**A.** Not necessarily. iOS limits how often the prompt appears (a few times per 365 days) and the OS decides; it never tells you if the user rated. Never attach it to a button that promises a dialog; use `?action=write-review` link for an explicit "Rate us" button.

**Q1. Does iOS use the description for ranking?**

**A.** No; title, subtitle and keywords field matter. Play indexes the description.

**Q2. What is conversion rate in ASO?**

**A.** Product page views that become downloads.

**Q3. Why localise?**

**A.** Each locale has its own keyword indexing and trust; Hindi helps in India.

**Q4. Which metadata can change without review on iOS?**

**A.** Promotional text (and some others); check console.

**Q5. What are the top ranking factors?**

**A.** Keywords, download velocity, ratings, retention, and conversion.
