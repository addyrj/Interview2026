# Android Q&A

## Important scenario Q&A

**Q. An Android release build installs but a protected feature fails only in release. What do you compare?**

**A.** Compare release configuration, permissions, signing-dependent service settings and device logs with the working build.

## [191. Android App Signing — Complete Guide](../../10-publishing/android/191-android-app-signing-complete-guide.md)

**Q. Tricky interview question**

आपने app Play App Signing के साथ publish किया। आज आपकी upload keystore खो गई। क्या app update कर पाएंगे?

**A.** हाँ। App signing key Google के पास है, upload key सिर्फ पहचान के लिए है। Play Console → Test and release → Setup → App signing → "Request upload key reset" से नई upload key का certificate (.pem) देकर request करते हैं; Google approve करता है (कुछ दिन लग सकते हैं), फिर नई keystore से upload कर सकते हैं। अगर Play App Signing नहीं था (पुराना self-signed app), तो key खोने पर update असंभव था।

**Q1. Upload key और App signing key में फर्क?**

**A.** Upload key = आप AAB sign करके Google को देते हो (पहचान)। App signing key = Google users के लिए APK sign करता है; app की असली identity।

**Q2. APK और AAB का signing अलग है?**

**A.** AAB upload key से sign होता है; Google APKs generate करके app signing key से sign करता है। सीधा APK sideload करने पर आपकी साइन की हुई key ही identity होती है।

**Q3. v1/v2/v3 signature schemes?**

**A.** v1 JAR signing, v2 पूरी APK पर (तेज़), v3 key rotation support, v4 incremental install। Modern AGP स्वतः लगाता है।

**Q4. Debug keystore क्या है?**

**A.** `~/.android/debug.keystore` — Android SDK अपने आप बनाता है; सिर्फ development के लिए, publish के लिए नहीं।

**Q5. Keystore का SHA-1 कहाँ ज़रूरी?**

**A.** Firebase (Google Sign-In, Phone Auth), Google Maps API key restriction, App Links (assetlinks.json में SHA-256)।

## [192. Android Keystore & App Signing](../../10-publishing/android/192-keystore-signing.md)

**Q. Tricky interview question**

**Q: Your teammate accidentally deleted the keystore file and you don't have a backup. Your app has 1 million users. What do you do?**

**A.** If **Play App Signing is enabled**: you can request a new upload key from Google. Go to Play Console → Setup → App Signing → Request upload key reset. Google verifies your identity and allows registering a new upload key. Your app continues seamlessly — users see nothing different. If **Play App Signing is NOT enabled**: devastating situation. You cannot update the app on Play Store with a different key. Options: (1) Contact Google Play Support — they have extremely limited ability to help, and only in cases of identity verification + extenuating circumstances. (2) Practically: you'd have to publish as a new app (`com.company.app2`), migrate users, and eventually deprecate the old app. This is why: (a) always enable Play App Signing, (b) always have multiple secure backups, (c) store keystore info in company documentation. This is also a senior interview question because it tests whether you know Play App Signing exists.

**Q1. What is a Keystore file and why is it critical?**

**A.** A keystore is a binary file containing a cryptographic private key used to sign Android APKs/AABs. Play Store uses this signature to verify app authenticity and that updates come from the original developer. Critical because: only one key can ever sign a specific app on Play Store — losing it means you can never push updates to that app listing, permanently. Google cannot recover or regenerate your signing key.

**Q2. What is the difference between APK and AAB?**

**A.** APK (Android Package): complete, self-contained app package that runs directly on devices. AAB (Android App Bundle): upload format for Play Store — Google's servers use it to generate optimized, device-specific APKs (correct screen density assets, correct ABI libraries). AAB results in 20-50% smaller download for users. Google now requires AAB for new app submissions. For direct installation (testing, beta, Firebase distribution): APK. For Play Store: AAB.

**Q3. What is Play App Signing and should you always enable it?**

**A.** Play App Signing means Google generates and securely stores the app signing key; you use a separate "upload key" to upload new builds. Benefits: (1) If you lose your upload key, you can request a new one from Google — app updates continue. (2) Google's key management is more secure than most developer setups. Yes, always enable it for new apps — it's the default for new Play Console apps created recently. It's in Play Console → Setup → App Signing.

**Q4. How do you sign an Android app in CI/CD (GitHub Actions)?**

**A.** Store the keystore as a Base64-encoded secret in CI: `base64 -i keystore.jks | pbcopy` → paste into GitHub Secret. In the CI workflow: decode it back to a file, then set the keystore path + passwords as environment variables, run `./gradlew bundleRelease`. Never commit the keystore or passwords to the repo — always use CI secrets. EAS Build is an alternative that handles keystore securely without manual CI setup.

**Q5. What does `./gradlew bundleRelease` produce?**

**A.** It builds a signed AAB (Android App Bundle) at `android/app/build/outputs/bundle/release/app-release.aab`. Requirements: `signingConfig` must be configured in `build.gradle` pointing to a valid keystore with correct password/alias. Also runs ProGuard/R8 code minification and shrinking if `minifyEnabled true`. For APK instead: `./gradlew assembleRelease` → `app-release.apk`.

## [193. Play Store Submission — Complete Guide](../../10-publishing/android/193-play-store-submission.md)

**Q. Tricky interview question**

**Q: You just published version 2.0.0 (versionCode 10) with a critical bug. You have a hotfix ready. What's the fastest path to get it to users?**

**A.** Two parallel tracks: (1) **OTA Update (if JS-only bug):** Run `eas update --branch production` — users get it on next app launch, typically within minutes. No store review needed. (2) **Play Store update:** Increment `versionCode` to 11, build new AAB, upload to Play Console as a new release. Use **internal testing** track to verify, then promote to production with a **10% rolling release** (not 100% immediately). Monitor the Android Vitals (crash rate) in Play Console. If crash rate improves, expand to 25%, 50%, 100%. If OTA doesn't cover it (native change), you need the store update route. Typical timeline: Play Store update from submit to live: 2-6 hours for apps with good history.

**Q1. What is a rolling release on Play Store?**

**A.** Rolling release means releasing an update to a percentage of users first — e.g., 10% — before expanding to everyone. Allows monitoring crash rate, ANR rate, and reviews on the new version before full exposure. If something breaks, halt the rollout and fix. Play Console shows "Rollout stopped" if you pause. Recommended for major updates. For minor bug fixes: full rollout (100%) is fine.

**Q2. What is the difference between Internal Testing, Closed Testing, Open Testing, and Production tracks?**

**A.** Internal Testing**: up to 100 testers, available within minutes of upload (no review). **Closed Testing (Alpha)**: limited group, needs email list. **Open Testing (Beta)**: anyone can opt-in on Play Store. **Production**: public release, goes through review. Workflow: Internal → Closed → Open → Production. For fast iteration: upload to Internal first, verify, promote to Production. No need to re-upload the AAB — promote the same build between tracks.

**Q3. What is the Data Safety section and why is it critical?**

**A.** Google required since April 2022 that all apps declare what data they collect, why, how they share it, and whether it's encrypted. Users see this on the app's Play Store page. You fill it in Play Console → App Content → Data Safety. If your declarations don't match your actual privacy policy or app behavior, Google can remove the app. Common declarations: email/phone for login, analytics events, crash logs, location (if used). False or incomplete declarations = policy violation.

**Q4. Can you change a free app to paid after publishing?**

**A.** No — Google's policy doesn't allow changing a free app to paid. Once published as free, it must remain free. The workaround: publish a new paid app separately. You can switch from paid to free (but not back). This is why monetization strategy must be decided before first publish. Most apps use free + in-app purchases (IAP) rather than paid upfront.

**Q5. What are `versionCode` and `versionName` and what are the rules?**

**A.** `versionCode`: integer used internally by Play Store, must increment with every upload (including to any track — internal, alpha, beta, production). No maximum, but must be higher than previous. `versionName`: the user-visible version string ("2.1.0", "3.0", "1.0-beta") — no rules from Play Store, but follow semantic versioning. `versionCode` and `versionName` are independent: you can have `versionCode: 47, versionName: "2.0.0"`.

## [194. Build Types (debug vs release)](../../10-publishing/android/194-build-types-debug-vs-release.md)

**Q. Tricky interview question**

App debug में ठीक चलता है, पर release APK में start होते ही crash या API call fail होती है। 3 संभावित कारण?

**A.** (1) R8/ProGuard ने कोई class/reflection हटा दी (keep rules चाहिए)। (2) Cleartext HTTP traffic — debug में allow था, release में Android 9+ block (HTTPS या network security config)। (3) Release में Metro नहीं है और env/config गलत, या INTERNET permission सिर्फ debug manifest में है (debug/AndroidManifest.xml)। Debug के लिए `adb logcat` में release crash trace देखो और mapping.txt से deobfuscate करो।

**Q1. Debug build में JS कहाँ से आता है?**

**A.** Metro dev server से (network पर) — इसलिए hot reload, पर Metro बंद तो app load नहीं होगा।

**Q2. Release build में JS कहाँ?**

**A.** Build के समय bundle होकर assets में (index.android.bundle, Hermes में compile)।

**Q3. `applicationIdSuffix` क्यों?**

**A.** Debug/staging और prod एक phone पर साथ install करने के लिए अलग ID।

**Q4. Product flavors क्या हैं?**

**A.** build types के ऊपर variants (जैसे dev/prod या अलग brand) — हर flavor+buildType = variant (`devDebug`, `prodRelease`)।

**Q5. `debuggable true` release में खतरा क्यों?**

**A.** कोई भी debugger attach करके data/memory देख सकता है; Play Store भी release में debuggable build reject करता है।

## [195. Generate APK vs AAB](../../10-publishing/android/195-generate-apk-vs-aab.md)

**Q. Tricky interview question**

`bundleRelease` से बनी `.aab` को क्या आप सीधा phone में install कर सकते हैं?

**A.** नहीं। AAB publishing format है, installable नहीं। Play Store इससे device-specific APKs बनाता है। Local test के लिए `bundletool` से `.apks` बनाकर install करो, या सीधा `assembleRelease` से APK बनाओ। EAS पर `preview` profile में `buildType: apk` रखो।

**Q1. Universal APK क्या है?**

**A.** एक APK जिसमें सारे ABIs/densities/languages होते हैं — बड़ा, पर हर device पर चलता है। AAB से Play device-specific छोटा APK देता है।

**Q2. `versionCode` और `versionName`?**

**A.** versionCode integer (हर upload पर बढ़ना ज़रूरी, Play इसे compare करता है); versionName user को दिखने वाला string ("1.2.3")।

**Q3. APK छोटा कैसे करें?**

**A.** AAB use, `enableProguardInReleaseBuilds`/R8, `shrinkResources`, Hermes, ABI splits, images compress, unused libraries हटाओ।

**Q4. EAS local build कब?**

**A.** Build minutes बचाने या custom environment के लिए: `eas build --local`।

**Q5. Output file कहाँ मिलती है?**

**A.** `android/app/build/outputs/apk/release/` और `.../bundle/release/`; EAS में build page पर download link।

## [196. APK vs AAB — Difference](../../10-publishing/android/196-apk-vs-aab-difference.md)

**Q. Tricky interview question**

App का universal APK 60 MB है। Play पर AAB upload करने पर user का download कितना होगा — हमेशा आधा?

**A.** नहीं, "हमेशा" कुछ नहीं। Savings app के content पर निर्भर: अगर app में बहुत native libs (कई ABIs) और बहुत सारी भाषाएँ/densities के resources हैं तो बचत ज़्यादा (कभी 20-50%)। अगर app पहले से सिर्फ JS + सिर्फ एक ABI है तो बचत कम। असली अनुमान: Play Console → App bundle explorer / bundletool `get-size total`। AAB में एक user के लिए base + config splits मिलते हैं, पर कुल installed size में असर इतना बड़ा नहीं हो सकता जितना download size में।

**Q1. AAB क्यों अनिवार्य हुआ?**

**A.** छोटे downloads, dynamic features और Play App Signing के साथ बेहतर सुरक्षा; Google ने Aug 2021 से नए apps के लिए अनिवार्य किया।

**Q2. Split APKs क्या हैं?**

**A.** Base APK + config APKs (ABI, density, language) जो मिलकर एक app बनाते हैं; Play इन्हें हर device के लिए चुनता है।

**Q3. AAB local में कैसे चलाएँ?**

**A.** `bundletool build-apks` + `install-apks`, या Play internal testing track से install।

**Q4. कब APK ही चाहिए?**

**A.** Sideload/QA, non-Play stores, enterprise distribution, Firebase App Distribution (APK/AAB दोनों support)।

**Q5. AAB में on-demand features कैसे?**

**A.** Dynamic feature modules (Play Feature Delivery) — RN में सामान्य नहीं, native modules में संभव।

## [197. app.json + app.config.js Setup](../../10-publishing/android/197-app-json-app-config-js-setup.md)

**Q. Tricky interview question**

आपने `app.config.js` में `android.permissions` में `CAMERA` जोड़ा और OTA update (`eas update`) भेजा। क्या users के phone में permission आ जाएगी?

**A.** नहीं। Permissions/package/native config **native build** का हिस्सा हैं; OTA सिर्फ JS bundle और assets बदलता है। नया native build (नया AAB) बनाकर Play पर release करना पड़ेगा। Update चलाने के लिए `runtimeVersion` policy से यह भी तय होता है कि कौन सा OTA किस native build पर चलेगा।

**Q1. app.json vs app.config.js?**

**A.** app.json static JSON; app.config.js JS है — env vars, conditions, computed values। दोनों हों तो app.config.js को app.json की config `config` argument में मिलती है।

**Q2. `slug` और `name` का फर्क?**

**A.** name = user को दिखने वाला; slug = Expo project का URL-safe identifier (EAS/Updates से जुड़ा)।

**Q3. `expo-constants` से config कैसे पढ़ें?**

**A.** `Constants.expoConfig.extra` (पुराना `Constants.manifest` deprecated)।

**Q4. Config plugin क्या है?**

**A.** JS function जो prebuild के समय native files (manifest/Info.plist/gradle) को बदलती है, ताकि native folders हाथ से edit न करने पड़ें।

**Q5. `runtimeVersion` क्यों?**

**A.** OTA updates को compatible native builds तक सीमित करता है (policy: appVersion / fingerprint — SDK के अनुसार, docs देखो)।

## [198. AndroidManifest.xml — Important Settings](../../10-publishing/android/198-androidmanifest-xml-important-settings.md)

**Q. Tricky interview question**

"App works in debug build but all API calls fail in release. No code changed. Why?"

**A.** The **debug** manifest (`android/app/src/debug/AndroidManifest.xml`) adds `INTERNET` and allows Metro connection. If the main manifest lacks `INTERNET`, release builds have no network. Another cause: release blocks HTTP (cleartext) traffic from API 28+ — use HTTPS or set `usesCleartextTraffic` deliberately.

**Q1. What is `android:exported`?**

**A.** It says whether other apps/OS can start the component. From Android 12 (API 31) it must be set explicitly for components with an intent-filter.

**Q2. Difference between `versionCode` and `versionName`?**

**A.** `versionCode` is an integer Play Store uses to order releases (must increase each upload). `versionName` is the human-readable string like "1.4.2".

**Q3. How are manifests merged?**

**A.** Gradle manifest merger combines app + library manifests; conflicts are resolved with `tools:` attributes (`replace`, `remove`, `merge`).

**Q4. How to change permissions in Expo managed workflow?**

**A.** `android.permissions` / `blockedPermissions` in `app.json`, or via a library's config plugin.

**Q5. What does `launchMode="singleTask"` do?**

**A.** Keeps one instance of the Activity, so a deep link reuses the running app rather than opening a second copy.

## [199. App Permissions in Android](../../10-publishing/android/199-app-permissions-in-android.md)

**Q. Tricky interview question**

"You call `PermissionsAndroid.request(POST_NOTIFICATIONS)` on Android 12 device. What result?"

**A.** `POST_NOTIFICATIONS` is a runtime permission only on Android 13+ (API 33). On Android 12 and below notifications are allowed by default, so there is no dialog to show; the call's result is not meaningful there. Guard it: `Platform.OS === 'android' && Platform.Version >= 33`, otherwise skip the request.

**Q1. Normal vs dangerous permissions?**

**A.** Normal (INTERNET, VIBRATE) are granted at install. Dangerous (CAMERA, LOCATION, CONTACTS) need runtime consent.

**Q2. How do you detect "never ask again"?**

**A.** `PermissionsAndroid.RESULTS.NEVER_ASK_AGAIN` or Expo's `canAskAgain === false`.

**Q3. What happens to permissions if the user does not use the app for months?**

**A.** Android 11+ auto-resets permissions of unused apps.

**Q4. How to remove a permission a library added?**

**A.** `blockedPermissions` in `app.json` or `tools:node="remove"` in the manifest.

**Q5. Can you request multiple permissions together?**

**A.** Yes, `PermissionsAndroid.requestMultiple([...])`.

## [200. App Icons Setup (Android)](../../10-publishing/android/200-app-icons-setup-android.md)

**Q. Tricky interview question**

"You updated `icon.png` and published an OTA update with `eas update`. Users still see the old icon. Why?"

**A.** Icons are part of the native binary resources. OTA updates only replace JS bundle and JS-loaded assets. A new store build is required.

**Q1. Which size does Expo expect for icon?**

**A.** 1024x1024 PNG.

**Q2. What is `roundIcon`?**

**A.** A circular version used by some launchers (Android 7.1); adaptive icons made it largely unnecessary.

**Q3. What are mipmap folders?**

**A.** Resource folders per density; launcher icons go into `mipmap` (not `drawable`) so launchers can scale them.

**Q4. How to have different icons for dev and prod builds?**

**A.** Use `app.config.js` with env variable and distinct package names.

**Q5. What icon does Play Store need?**

**A.** 512x512 PNG (32-bit, up to 1024 KB) in the store listing — different from the in-app icon.

## [201. Splash Screen Setup (Android)](../../10-publishing/android/201-splash-screen-setup-android.md)

**Q. Tricky interview question**

"Why do users see TWO splash screens on Android 12+ in an older RN app?"

**A.** The OS shows its automatic system splash (app icon on window background), then your legacy custom splash Activity/layout appears. Fix: adopt the SplashScreen API (`Theme.SplashScreen`) and remove the custom splash Activity/long-lived image view.

**Q1. How to keep splash while loading data?**

**A.** `SplashScreen.preventAutoHideAsync()` early, `hideAsync()` when ready.

**Q2. Can splash be changed via OTA update?**

**A.** No, it is native config; new build needed.

**Q3. Which Android version introduced the system splash?**

**A.** Android 12 (API 31); AndroidX core-splashscreen backports it.

**Q4. What is `resizeMode`?**

**A.** `contain`, `cover` or `native` — how the image fits the splash (mostly relevant to iOS / older Android).

**Q5. Why shouldn't splash last too long?**

**A.** Hurts perceived performance; keep loading under ~1-2s and prefer skeleton UI after.

## [202. Adaptive Icons (Android)](../../10-publishing/android/202-adaptive-icons-android.md)

**Q. Tricky interview question**

"Why does your logo look tiny in the adaptive icon even though it filled the PNG?"

**A.** Only 72 of 108 dp (66%) is guaranteed visible and the logo must live in the 66dp safe zone, so launcher/design guidelines require padding around the logo. Design with padding, not edge-to-edge.

**Q1. Adaptive icon canvas size?**

**A.** 108x108 dp per layer; visible area 72x72 dp.

**Q2. Min Android version?**

**A.** Android 8.0 (API 26); older uses the legacy `icon`.

**Q3. What is monochrome layer?**

**A.** Android 13+ themed icon that tints with user's wallpaper palette.

**Q4. Can the adaptive icon be changed by OTA?**

**A.** No — native resource.

**Q5. Which Expo keys?**

**A.** `android.adaptiveIcon.foregroundImage`, `backgroundColor`, `backgroundImage`, `monochromeImage`.

## [203. Build Release APK (Expo)](../../10-publishing/android/203-build-release-apk-expo.md)

**Q. Tricky interview question**

"You built an APK with the `development` profile and it shows 'No development servers found' on launch. Why?"

**A.** `developmentClient: true` builds include the dev launcher UI and need Metro. For a standalone app use a `preview`/`production` profile without `developmentClient`.

**Q1. APK vs AAB?**

**A.** APK is a full installable package; AAB is a publishing format Google Play converts into optimized per-device APKs.

**Q2. Where do I get the APK from EAS?**

**A.** The build page on expo.dev or the URL printed in terminal.

**Q3. Who holds the keystore?**

**A.** EAS stores it; view/download with `eas credentials`.

**Q4. Can I build without EAS?**

**A.** `eas build --local` or `npx expo prebuild` + `./gradlew assembleRelease`.

**Q5. What does `distribution: internal` mean?**

**A.** Build is for direct sharing (link/QR), not store submission.

## [204. Build Release AAB (Expo)](../../10-publishing/android/204-build-release-aab-expo.md)

**Q. Tricky interview question**

"Your AAB is 40 MB but Play Console shows 'download size 22 MB'. Why?"

**A.** Play shows the compressed, device-optimised download. Split APKs exclude other ABIs, densities and languages, and use compression — so the download is smaller than the bundle file.

**Q1. Why AAB over APK?**

**A.** Smaller downloads, Play App Signing, dynamic features, and it is mandatory for new apps (since Aug 2021).

**Q2. How is `versionCode` managed in EAS?**

**A.** `autoIncrement` with remote `appVersionSource` or set it in `app.json`.

**Q3. Can I use an existing keystore?**

**A.** Yes: `eas credentials` → Android → upload your keystore.

**Q4. What is the upload key?**

**A.** Key you sign the AAB with; Google verifies it and re-signs with the app signing key.

**Q5. Which command builds AAB locally in Expo?**

**A.** `eas build -p android --profile production --local` (or prebuild + `./gradlew bundleRelease`).

## [205. Build Release AAB (CLI)](../../10-publishing/android/205-build-release-aab-cli.md)

**Q. Tricky interview question**

"Release build works but images/JS look old after code change."

**A.** Stale caches. Run `./gradlew clean`, and delete `android/app/build`; for JS bundle also `npx react-native start --reset-cache`. The release build embeds `index.android.bundle` created at build time, so you must rebuild for any JS change.

**Q1. Why minify/shrink?**

**A.** Smaller size and light obfuscation (R8).

**Q2. Where is the AAB?**

**A.** `android/app/build/outputs/bundle/release/app-release.aab`.

**Q3. Which JDK?**

**A.** JDK 17 for RN 0.73+ (check your RN version's docs).

**Q4. How to keep secrets out of repo?**

**A.** Global gradle.properties or CI secret + base64 keystore.

**Q5. How to test the AAB before upload?**

**A.** bundletool `build-apks` + `install-apks`.

## [206. EAS Build — Expo Application Services](../../10-publishing/android/206-eas-build-expo-application-services.md)

**Q. Tricky interview question**

"Build passes locally with `npx expo run:android` but fails on EAS with a dependency error. Why?"

**A.** EAS builds from a clean environment with your lockfile. Local node_modules may hide missing/mismatched deps (e.g. peer deps, wrong SDK version). Fix by `npx expo install --check`, `npx expo-doctor`, and committing the lockfile.

**Q1. What is EAS?**

**A.** Expo's cloud services: Build, Submit, Update, Metadata, Credentials.

**Q2. Can EAS build non-Expo projects?**

**A.** Yes, bare React Native projects work with `eas build`.

**Q3. What is a development build?**

**A.** A custom dev client (`developmentClient: true`) with your native modules; replaces Expo Go.

**Q4. How is the build authenticated in CI?**

**A.** `EXPO_TOKEN` environment variable.

**Q5. EAS Build vs EAS Update?**

**A.** Build makes a new binary; Update ships JS/asset changes OTA without store review.

## [207. EAS Build Setup + Configuration](../../10-publishing/android/207-eas-build-setup-configuration.md)

**Q. Tricky interview question**

"After `eas build:configure` you notice `eas.json` has `appVersionSource`. What does `remote` mean for `versionCode` in `app.json`?"

**A.** With `remote`, EAS stores the version code on its servers and increments it (with `autoIncrement`). The `android.versionCode` in `app.json` is ignored for builds (in that mode). With `local`, the values in your project files are used.

**Q1. Which command links the project to EAS?**

**A.** `eas init` (adds `extra.eas.projectId`).

**Q2. What does `extends` do in eas.json?**

**A.** A profile inherits values from another profile.

**Q3. How do I use env vars?**

**A.** `env` in a profile, EAS environment variables/secrets, read in `app.config.js` via `process.env`.

**Q4. What is `expo-doctor`?**

**A.** A tool that checks project config and dependency compatibility.

**Q5. How do I pin Node version?**

**A.** `"node": "20.x.x"` in the build profile.

## [208. eas.json Configuration](../../10-publishing/android/208-eas-json-configuration.md)

**Q. Tricky interview question**

"Production profile has `channel: production`, but OTA updates published to branch `main` don't reach users. Why?"

**A.** Builds listen to a *channel*; updates are published to a *branch*. You must link them (`eas channel:edit production --branch main`) — otherwise the channel points to a different branch. Also `runtimeVersion` must match between update and build.

**Q1. `development` vs `preview` vs `production`?**

**A.** Dev client with Metro / internal APK for testers / store build.

**Q2. What does `autoIncrement` do?**

**A.** Increments `versionCode`/`buildNumber` on every build.

**Q3. What is `appVersionSource`?**

**A.** `remote` (EAS stores versions) or `local` (project files).

**Q4. Where do I set Play track?**

**A.** `submit.<profile>.android.track`.

**Q5. Can profiles inherit?**

**A.** Yes, via `extends`.

## [209. EAS Submit to Play Store](../../10-publishing/android/209-eas-submit-to-play-store.md)

**Q. Tricky interview question**

"`eas submit` says 'Only draft apps can be created via API' or similar release status error. What does it mean?"

**A.** Google rejects non-draft releases when the app is still in draft state (store listing/content forms incomplete, or no completed release yet). Use `releaseStatus: "draft"` or finish the app setup in Play Console, then submit.

**Q1. What is a service account?**

**A.** A non-human Google identity used for API calls with a JSON key.

**Q2. Which API must be enabled?**

**A.** Google Play Android Developer API.

**Q3. Tracks in Play?**

**A.** internal, alpha (closed), beta (open), production.

**Q4. How to avoid managing keys manually?**

**A.** EAS can store the service account key (`eas credentials`), so you don't need the file locally.

**Q5. How to ship gradually?**

**A.** `releaseStatus: inProgress` with `rollout` fraction, or staged rollout in Play Console.

## [210. Google Play Console — Complete Guide](../../10-publishing/android/210-google-play-console-complete-guide.md)

**Q. Tricky interview question**

"You uploaded a new AAB with the same `versionCode` after fixing a bug. Play Console refuses. How do you fix it?"

**A.** Each upload needs a strictly higher `versionCode`, even if the previous release was never published. Increase it (`autoIncrement` with EAS remote versioning or edit `android.versionCode`), rebuild, upload. You also cannot delete a used versionCode.

**Q1. Difference between internal, closed and open testing?**

**A.** Internal: up to 100 testers, instant availability. Closed: invited testers via email lists/Google Groups. Open: anyone can join from the store listing.

**Q2. What is Play App Signing?**

**A.** Google holds the app signing key; you sign uploads with an upload key, which can be reset if lost.

**Q3. What is the Data safety section?**

**A.** A mandatory form disclosing data collection, sharing, encryption and deletion options, shown on the listing.

**Q4. How to stop a bad release?**

**A.** Halt the staged rollout in Production; release a fixed build with higher versionCode.

**Q5. What are Android vitals?**

**A.** Crash/ANR/battery/startup metrics Google collects; bad numbers reduce visibility.

## [211. Create Developer Account (Play Store)](../../10-publishing/android/211-create-developer-account-play-store.md)

**Q. Tricky interview question**

**Q: Client ne ek Play account banaya aur aapko "Admin" access diya. Kya aap us app ke owner ho gaye?**

**A.** Nahi. **Owner** account holder (jisne register kiya) hota hai. Aap "Users and permissions" me invited user ho — aapke paas jo permissions diye gaye wahi chalenge (release manager, admin etc.). App, uska package name aur data account se bandha hai. Isliye agencies ko client ke account me access lena chahiye, apne account me client ka app publish nahi karna chahiye — warna baad me transfer ka jhanjhat.

**Q1. Play Developer account ki fee kitni hai?**

**A.** USD 25, one-time. iOS ki tarah yearly renewal nahi hota.

**Q2. Personal aur Organization account me kya fark hai?**

**A.** Organization me D-U-N-S number aur company details/website verify hoti hai; store par company name dikhta hai. Personal me aapka legal naam aur address verify hota hai. Naye personal accounts par closed-testing requirement lag sakti hai (current policy check karo).

**Q3. Kya ek account se multiple apps publish ho sakte hain?**

**A.** Haan, ek account me bahut saari apps ban sakti hain, har app ka unique package name hota hai.

**Q4. Verification fail ho jaye to kya karein?**

**A.** Console ka message padho — usually naam mismatch ya blur document hota hai. Sahi documents dobara upload karo ya Play support se contact karo.

**Q5. Team members ko access kaise dein?**

**A.** Play Console → Users and permissions → Invite new users. Role-based permissions (app-level ya account-level) dete hain.

## [212. Create New App in Play Console](../../10-publishing/android/212-create-new-app-in-play-console.md)

**Q. Tricky interview question**

**Q: Aapne galti se `com.test.app` se production app upload kar diya aur ab users aa gaye. Package name kaise badlenge?**

**A.** Badal nahi sakte. Package name app ki identity hai. Naya package name = naya app entry. Existing users ko naye app par migrate karne ke liye purani app me message/redirect dena padega, aur reviews/downloads reset ho jayenge. Isliye pehle hi sahi `applicationId` fix karo. Expo me `android.package` aur bare me `applicationId` — dono same hone chahiye release se pehle.

**Q1. App aur Game me choose karne se kya farak padta hai?**

**A.** Category aur kuch policy sections (jaise ratings questions) alag hote hain. Baad me category Store listing se badli ja sakti hai, par shuru ka declaration sochkar do.

**Q2. Package name kab lock hota hai?**

**A.** Pehla AAB (kisi bhi track me) upload karte hi lock ho jata hai.

**Q3. Kya app delete ho sakti hai?**

**A.** Unpublish kar sakte ho; Play Console se app ka entry permanently delete aam taur par nahi hota. Package name dobara use nahi ho sakta.

**Q4. Default language kya hoti hai?**

**A.** Store listing ki base language. Doosri languages ke liye translations add kar sakte ho.

**Q5. Ek hi package name se do apps ban sakti hain?**

**A.** Nahi, package name Google Play par globally unique hai.

## [213. App Content Rating](../../10-publishing/android/213-app-content-rating.md)

**Q. Tricky interview question**

**Q: Aapki app me koi violence nahi, phir bhi rating "Teen" aa gayi. Kyon?**

**A.** IARC me sirf violence nahi, **user interaction** (chat, UGC), **location sharing**, **in-app purchases**, gambling-simulation, ya "digital purchases" jaise elements bhi labels/rating par asar daal sakte hain. Questionnaire ke jawab dobara check karo; sahi hone par rating accept karo. Appeal karna ho to Play Console se IARC ko rating dispute bhej sakte ho.

**Q1. IARC kya hai?**

**A.** International Age Rating Coalition — ek questionnaire se alag-alag deshon ki rating systems (ESRB, PEGI, etc.) ke liye ratings deta hai.

**Q2. Kya rating ke bina app publish ho sakti hai?**

**A.** Nahi; rating complete hone par hi release publish ho paata hai. Bina rating wali apps hat sakti hain.

**Q3. Rating baad me badal sakti hai?**

**A.** Haan, content change par questionnaire dobara bharte ho.

**Q4. Content rating aur Target audience me fark?**

**A.** Rating = content kitna mature hai; Target audience = kis age group ke liye hai. Bachhon ko target karne par Families policy aur extra rules lagte hain.

**Q5. Galat jawab dene par kya hota hai?**

**A.** Google app ki rating badal sakta hai, app suspend/remove ya account par action le sakta hai.

## [214. Privacy Policy — Required](../../10-publishing/android/214-privacy-policy-required.md)

**Q. Tricky interview question**

**Q: Aapki app me login nahi hai, koi analytics bhi nahi. Kya privacy policy phir bhi chahiye?**

**A.** Haan, practically chahiye. Ads SDK, crash reporting, ya device ID jaisi cheezein bhi data collection hain. Agar sach me kuch collect nahi hota, tab bhi Google generally privacy policy URL maangta hai (khaaskar jab sensitive permissions ya target audience me bachche ho). Safe rasta: ek chhoti policy likho jo clearly bataye "hum kuch collect nahi karte" aur Data safety form me "No data collected" declare karo — par tabhi jab har SDK check kar liya ho.

**Q1. Privacy policy kahan add hoti hai?**

**A.** Play Console → App content → Privacy policy; store listing ke contact section me bhi, aur app ke andar Settings me.

**Q2. Policy aur Data safety form me kya fark hai?**

**A.** Policy = poora legal document. Data safety = Console me bhara hua structured summary. Dono me contradiction nahi hona chahiye.

**Q3. India me kaun-sa kanoon relevant hai?**

**A.** Digital Personal Data Protection (DPDP) Act, 2023 — consent aur data principal rights. Detail ke liye legal advice lo.

**Q4. Free generator se policy bana sakte hain?**

**A.** Haan starting point ke liye, par content ko apni app ke actual behaviour ke hisaab se edit karna padega.

**Q5. Account deletion requirement kya hai?**

**A.** Agar app me user account bana sakta hai, to in-app delete option aur web par deletion request ka link dena hota hai (Google policy).

## [215. Store Listing (Title, Description, Screenshots)](../../10-publishing/android/215-store-listing-title-description-screenshots.md)

**Q. Tricky interview question**

**Q: App ka rank gir gaya, kya karoge — sirf screenshot badal dena kaafi hai?**

**A.** Nahi. Rank ke factors: installs/retention, crash rate (Android vitals), ratings, listing relevance. Screenshots **conversion** badhate hain. Plan: (1) Android vitals/crash fix, (2) title/short description me relevant keywords natural tarah se, (3) A/B testing — Console ke "Store listing experiments" se icon/screenshots/description test, (4) ratings prompt (in-app review API). Sirf creative badalna incomplete hai.

**Q1. Short description kitni lambi hoti hai?**

**A.** 80 characters; search results aur listing ke upar dikhti hai.

**Q2. Feature graphic kya hai?**

**A.** 1024x500 banner jo featured jagahon aur video preview ke upar dikhta hai.

**Q3. Kitne screenshots chahiye?**

**A.** Phone ke liye min 2, max 8. Tablet aur Wear/TV ke alag requirements ho sakte hain.

**Q4. Store listing experiments kya hain?**

**A.** A/B test: icon, screenshots, descriptions ke variants kuch % users ko dikhao aur install conversion compare karo.

**Q5. Listing translate karna kyun zaroori hai?**

**A.** India jaisi multilingual market me local language listing se conversion badhta hai.

## [216. Upload AAB to Play Console](../../10-publishing/android/216-upload-aab-to-play-console.md)

**Q. Tricky interview question**

**Q: AAB upload ho gaya par "You uploaded an APK or Android App Bundle signed with wrong key" aaya. Kya hua?**

**A.** Play App Signing ke saath Google ko **upload key** ka certificate register hota hai. Agar aapne alag keystore se sign kiya, ya EAS credentials badal diye, to fingerprint match nahi karega. Fix: sahi upload keystore use karo. Agar upload key kho gayi, to Play Console → Setup → App signing me "Request upload key reset" kar sakte ho (Google support process). Isliye keystore ka backup rakho (EAS credentials ya secure vault).

**Q1. AAB aur APK me fark?**

**A.** APK installable file hai; AAB publishing format. Google AAB se device-specific APKs banata hai — chhota download.

**Q2. Play App Signing kya hai?**

**A.** Google final app signing key rakhta hai; aap upload key se sign karte ho. Upload key kho jaye to reset ho sakti hai, app signing key nahi.

**Q3. `eas submit` ke liye kya chahiye?**

**A.** Play service account JSON key (release permissions), existing app entry, aur pehla manual upload ho chuka ho.

**Q4. Release notes kahan likhte hain?**

**A.** Release screen me language tags (`<en-US>...</en-US>`) ke saath.

**Q5. Same AAB ko tracks ke beech move kar sakte hain?**

**A.** Haan, "Promote release" se bina dubara upload kiye.

## [217. Internal Testing Track](../../10-publishing/android/217-internal-testing-track.md)

**Q. Tricky interview question**

**Q: Internal track par build install nahi ho raha ("Item not found") — kya wajah ho sakti hai?**

**A.** Common reasons: (1) tester ne opt-in link accept nahi kiya, (2) tester ka Google account email list me nahi hai, (3) device ka Play Store usi account se login nahi hai, (4) release abhi "Draft" hai — "Start rollout" nahi hua, (5) device un countries/devices me nahi hai jo release me supported hain, (6) minSdk device se zyada hai. Console me "Releases" me status check karo aur tester se opt-in dobara karwao.

**Q1. Internal testing me review hota hai kya?**

**A.** Aam taur par full review nahi hota, isliye minutes me available hota hai (policy checks background me ho sakte hain).

**Q2. Kitne testers?**

**A.** Lagbhag 100 tak (Console ka limit dekho).

**Q3. Promote kaise karte hain?**

**A.** Internal testing → Release page par "Promote release" → Closed testing / Production; same AAB reuse hota hai.

**Q4. Internal testing se Android vitals milte hain?**

**A.** Crash/ANR data testers ke sessions se aata hai; chhote sample ke kaaran limited hota hai.

**Q5. Internal track par pehla upload kaise?**

**A.** Console me manual; baad me `eas submit` track `internal`.

## [218. Closed Testing (Alpha)](../../10-publishing/android/218-closed-testing-alpha.md)

**Q. Tricky interview question**

**Q: Closed testing me 20 testers add kiye par "Apply for production" disabled hai. Kyon?**

**A.** Possible reasons: (1) testers ne opt-in nahi kiya ya kuch ne baad me opt-out kar diya, jisse count kam ho gaya; (2) 14 din ka continuous period abhi poora nahi hua; (3) build review me ya draft state me hai; (4) account personal nahi, organization hai (rule alag); (5) rule/wording update hua ho — Console help dekho. Solution: testers ko dobara opt-in link do, count aur dates dashboard me verify karo.

**Q1. Internal aur Closed testing me fark?**

**A.** Internal: ~100 testers, minutes me, aam taur par no review. Closed: bade invite-only groups, Google review hota hai, Google Groups support.

**Q2. Alpha aur Beta naam kya Google force karta hai?**

**A.** Alpha = closed testing ka default track; Beta = open testing track. Aap custom closed tracks bhi bana sakte ho.

**Q3. Closed testing kaun use karta hai?**

**A.** Stakeholders, friendly customers, beta groups; aur naye personal accounts production access ke liye.

**Q4. Feedback kaise lete hain?**

**A.** Feedback email/URL Console me set karo; Play Console me tester reviews private feedback ki tarah aate hain.

**Q5. Promote kaise?**

**A.** Release page → Promote release → Open testing ya Production.

## [219. Open Testing (Beta)](../../10-publishing/android/219-open-testing-beta.md)

**Q. Tricky interview question**

**Q: Beta me 10 lakh users aa gaye aur backend crash. Beta ko turant band kaise karte hain?**

**A.** Play Console → Open testing → "Pause track" ya track ko "Stop testing"/release halt karo; naye users join nahi kar payenge. Pehle se install log wo build rakhenge — unhe server side se **kill switch/remote config** se feature band karna padega ya force-update dena padega. Isliye cap + kill switch + rate-limiting pehle se rakhte hain. Tester cap launch se pehle hi set karna sahi hai.

**Q1. Open testing me kaun join kar sakta hai?**

**A.** Koi bhi Play Store user (countries jo aapne select kiye).

**Q2. Open testing me review hota hai?**

**A.** Haan, Google review hota hai.

**Q3. Beta users production me automatically update hote hain?**

**A.** Jab production release newer versionCode se rollout hota hai, beta users bhi use paa sakte hain (versionCode ordering par depend).

**Q4. Tester limit kyun lagate hain?**

**A.** Server load control aur controlled feedback ke liye.

**Q5. Beta ko production me kaise le jaate hain?**

**A.** "Promote release" → Production, same AAB.

## [220. Production Release](../../10-publishing/android/220-production-release.md)

**Q. Tricky interview question**

**Q: Production me release ke baad pata chala "versionCode 20" me bug hai. Kya aap versionCode 19 wapas live kar sakte ho?**

**A.** Nahi, versionCode kabhi kam nahi ja sakta. "Rollback" ka matlab: purane **code/build ko naye, bade versionCode (21)** se dobara build/release karna. Ya agar bug JS-only hai to `eas update` se purani JS bundle push (agar EAS Update configured ho aur runtimeVersion compatible ho). Staged rollout me halt karke naya fix tezi se release karte hain. Isliye staged rollout + kill switch recommend hai.

**Q1. Production release se pehle kya check karte ho?**

**A.** Dashboard checklist (rating, privacy, data safety, listing), versionCode, targetSdk, crash-free test, release notes.

**Q2. Managed publishing kya hai?**

**A.** Approval ke baad automatically live nahi hota; aap manually "Publish" karte ho — timing control.

**Q3. Release ke baad kya monitor karte ho?**

**A.** Android vitals (crash/ANR), Crashlytics, ratings, uninstall rate, backend errors.

**Q4. Production tak kitna time lagta hai?**

**A.** Updates aam taur par kuch ghante-din; new apps/accounts me zyada.

**Q5. Promote vs naya upload?**

**A.** Promote same tested AAB ko aage le jaata hai — recommended.

## [221. Staged Rollout](../../10-publishing/android/221-staged-rollout.md)

**Q. Tricky interview question**

**Q: 10% rollout par users ke 50% ko naya version kyun mila?**

**A.** "Rollout percentage" users ke us hisse par lagta hai jinhe Play update offer karta hai; par kuch users **manually Play Store kholkar update** karte hain, ya jo "Early access"/testing tracks me hain, ya device jo update check karta hai. Isliye exact adoption % rollout % se mel na khaye. Staged rollout ko "exposure cap" samjho, exact number nahi. Metrics hamesha version-wise (Crashlytics/Android vitals filter by version) dekho.

**Q1. Staged rollout kyun?**

**A.** Risk kam, real crash data, halt option.

**Q2. Halt kab karte hain?**

**A.** Crash rate/ANR spike, payment/order drop, critical bug reports.

**Q3. Rollout ko kam kar sakte hain?**

**A.** Nahi, sirf halt ya badhana.

**Q4. Hotfix ke liye kya?**

**A.** Naya versionCode, build, aur sahi percentage; JS-only bug me OTA update.

**Q5. Staged rollout me backend ko kya dhyan rakhna chahiye?**

**A.** Backward compatible APIs, feature flags, kill switches.

## [222. App Review Process (Android)](../../10-publishing/android/222-app-review-process-android.md)

**Q. Tricky interview question**

**Q: App approve ho gayi, 2 hafte baad "policy violation" se remove ho gayi. Kaise?**

**A.** Review sirf pehla gate hai. Google live apps ko bhi continuously scan karta hai (automated + user reports). Possible reasons: updated SDK ne naya data collect kiya jo Data safety me declare nahi hua, policy change (jaise target API/permission rule) ke baad non-compliance, user reports, ya remote config se behaviour badal diya jo review ke waqt dikha nahi (deceptive behavior). Console Inbox me exact policy hota hai — fix, resubmit ya appeal. Isliye "review pass hua = sab safe" mat maano.

**Q1. Android review kaise hota hai?**

**A.** Automated scans + zarurat par human review, policy center ke rules ke hisaab se.

**Q2. Review me kitna time?**

**A.** Aam updates ghante-din; naye apps/accounts me ek hafta ya zyada.

**Q3. Rejection aaye to kya karein?**

**A.** Email me policy padho, fix karo, naya build/release bhejo ya galat laga to appeal.

**Q4. Review team ko app test kaise karne denge?**

**A.** App access section me test credentials aur instructions.

**Q5. Remote code/behaviour change ka risk?**

**A.** Review ke baad deceptive behaviour change policy violation hai; OTA updates sirf JS fixes, policy ke andar.

## [223. Common Rejection Reasons (Android)](../../10-publishing/android/223-common-rejection-reasons-android.md)

**Q. Tricky interview question**

**Q: App "Zomato jaisi" hai aur Zomato jaise logo/colors use kiye, kya problem hai?**

**A.** **Impersonation / Intellectual Property** policy violation. Kisi doosre brand ka naam, logo, ya misleading similarity reject/removal ka karan hai. Fix: apna original branding, title me kisi dusre brand ka naam nahi, screenshots me apni UI. Agar authorised partner ho to written permission/evidence appeal me do.

**Q1. Sabse common rejection reasons?**

**A.** Privacy/Data safety issues, restricted permissions, crashes/login problems, misleading metadata, payments policy, targetSdk, account deletion.

**Q2. Digital goods ke liye UPI chalega?**

**A.** In-app digital goods/subscriptions ke liye Google Play Billing zaroori hai; physical goods/services me external payments allowed (policy exceptions ke saath — current policy check karo).

**Q3. Restricted permission chahiye to?**

**A.** Permissions Declaration form, core-functionality justification, kabhi video.

**Q4. Galat rejection ho to?**

**A.** Appeal form (evidence ke saath), ya fix aur resubmit.

**Q5. Rejection se bachne ka best tareeka?**

**A.** Pre-launch report, release build test, honest declarations, demo credentials, up-to-date targetSdk.

## [224. App Updates — How to Push](../../10-publishing/android/224-app-updates-how-to-push.md)

**Q. Tricky interview question**

Q: आपने `eas update` से fix भेजा पर user के phone पर पुराना code चल रहा है। क्यों?

**A.** (1) Default में update download होता है पर **अगले launch** पर apply होता है। (2) User का binary अलग runtimeVersion पर है। (3) Build का channel और आपके update का branch mapped नहीं हैं। (4) Dev build पर OTA नहीं चलता। Fix: runtimeVersion/channel check करो, या `fetchUpdateAsync` + `reloadAsync` से तुरंत apply करो।

**Q1. OTA update और Store update में क्या फर्क है?**

**A.** OTA सिर्फ JS bundle/assets बदलता है और minutes में पहुँचता है। Store update पूरा binary बदलता है, review चाहिए।

**Q2. runtimeVersion क्यों ज़रूरी है?**

**A.** ताकि नया JS सिर्फ उसी native binary पर चले जो उसके साथ compatible है। वरना missing native module से crash होगा।

**Q3. Rollback कैसे करें?**

**A.** पुराना update दोबारा publish करें (`eas update:republish`) या branch को पिछले update पर point करें। Details EAS docs में check करें।

**Q4. Staged rollout क्या है?**

**A.** नया version पहले 5-10% users को दें, crash rate देखें, फिर बढ़ाएँ।

**Q5. Force update कैसे करेंगे?**

**A.** Android में in-app immediate update; iOS में server से min-version लें और पुराने version पर blocking screen दिखाकर App Store खोलें।

## [225. In-App Updates](../../10-publishing/android/225-in-app-updates.md)

**Q. Tricky interview question**

Q: User ने Flexible update download कर लिया, पर app बंद किया बिना restart किए। क्या update install हुआ?

**A.** Flexible update download के बाद **install** के लिए `completeUpdate` (restart) चाहिए। Play अक्सर app के बंद होने पर install कर देता है, पर guaranteed नहीं — इसलिए download पूरा होने पर "Restart to update" prompt दिखाना best practice है।

**Q1. Flexible और Immediate में क्या फर्क है?**

**A.** Flexible background download, app चलता रहता है; Immediate full-screen blocking जब तक पूरा न हो।

**Q2. In-app update Expo Go में क्यों नहीं चलता?**

**A.** यह native module है जो Expo Go में bundled नहीं; development build चाहिए।

**Q3. iOS पर क्या करेंगे?**

**A.** iTunes Lookup API या अपने backend से latest version लेकर custom prompt और App Store link खोलेंगे।

**Q4. Priority कहाँ set होती है?**

**A.** Play Developer API / Console में हर release के लिए (0-5)।

**Q5. OTA update और in-app update में क्या फर्क?**

**A.** OTA JS bundle बदलता है; in-app update नया **binary** Play से install करवाता है।
