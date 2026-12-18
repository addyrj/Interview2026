# Ota Cicd Q&A

## Start here for a five-year interview

**Q. Can this fix ship over the air or does it need a new store build?**

**A.** JavaScript and asset changes can ship to compatible installed runtimes. An incompatible native change needs a new build and matching runtime version. Stage the rollout and monitor crashes by runtime. [Expo runtime versions](https://docs.expo.dev/eas-update/runtime-versions/)

**Q. How do you respond to a bad OTA release?**

**A.** Stop expanding the rollout, identify its channel and runtime, and restore a known-good compatible update through the supported release process. Verify recovery on devices with and without the bad update.

## Important scenario Q&A

**Q. An OTA update worked on one native build but breaks another. How do you contain it?**

**A.** Stop rollout, identify affected runtime versions and restore a known compatible update. Test the same change against each supported runtime.

**Q. How do you distinguish an OTA JavaScript regression from a native build failure?**

**A.** Correlate error onset with update ID, build and runtime version. Reproduce the failing combination and verify a known-compatible update or native release separately.

## [258. OTA Updates — What + Why](../11-ota-cicd/258-ota-updates-what-why.md)

**Q. Tricky interview question**

You published an OTA that adds `expo-camera` usage, but the installed app (built last month) never had expo-camera. What happens?

**A.** The JS tries to load a native module that does not exist in the binary, so it crashes or errors. This is why runtimeVersion exists: the update should target only binaries that contain the needed native code, so you must ship a new build and bump runtimeVersion.

**Q1. What does OTA replace?**

**A.** JS bundle and assets only.

**Q2. When does the update apply?**

**A.** Downloaded at launch, applied on the next launch unless you reload manually.

**Q3. What is runtimeVersion?**

**A.** A compatibility label tying an update to binaries with matching native code.

**Q4. Is OTA allowed on iOS?**

**A.** Yes within the 2.5.2 limits (no change of primary purpose, no store-in-store).

**Q5. Name OTA solutions.**

**A.** EAS Update, CodePush (retired by Microsoft), Revopush, self-hosted expo-updates server.

## [259. Expo Updates (OTA)](../11-ota-cicd/259-expo-updates-ota.md)

**Q. Tricky interview question**

With `fallbackToCacheTimeout: 0` and `checkAutomatically: ON_LOAD`, when does a user first see your new update?

**A.** On the launch after the one that downloaded it. With 0, the app starts immediately using the cached/embedded bundle while the new one downloads in the background; it will be used on the next cold start (unless you call `reloadAsync`).

**Q1. Which hook gives update state?**

**A.** `Updates.useUpdates()`.

**Q2. How do you disable automatic checks?**

**A.** `updates.checkAutomatically: "NEVER"` and check manually.

**Q3. What is `Updates.updateId` for?**

**A.** Identifies the running update; useful in crash reports (Sentry tags).

**Q4. Why is `isEnabled` false in dev?**

**A.** Dev builds load JS from Metro, not from update bundles.

**Q5. What decides compatibility?**

**A.** `runtimeVersion`.

## [260. EAS Update — OTA Updates](../11-ota-cicd/260-eas-update-ota.md)

**Q. Tricky interview question**

**Q: A user has your app version 2.0.0 installed from 6 months ago. You've pushed 15 OTA updates since then. What happens when they open the app?**

**A.** They get the **latest OTA update** for their runtime version (version 2.0.0), not all 15 sequentially. EAS Update is not incremental — each update is a complete JS bundle. The app downloads the latest bundle in their channel/branch that matches their `runtimeVersion`. There's no "update chain" to walk through. However: if you released a new native build (version 2.1.0) with a new `runtimeVersion` between then and now, OTA updates published for version 2.1.0 won't apply to their old 2.0.0 install — those updates have a different `runtimeVersion`. The user would need to update through the store to get those changes.

**Q1. What is OTA update and how does EAS Update work?**

**A.** OTA (Over-The-Air) update pushes a new JavaScript bundle to users without requiring a new store submission. EAS Update: developer runs `eas update --branch production`, EAS bundles the JS, uploads to CDN. On the user's next app launch, the app checks for updates, downloads the new bundle, and applies it on next restart. No App Store/Play Store involvement for JS-only changes.

**Q2. What CANNOT be updated via OTA?**

**A.** Anything that requires native compilation: new native dependencies (pods/gradle packages), changes to AndroidManifest.xml or Info.plist (permissions, deep link schemes), native code (Kotlin/Swift/C++), app icon, splash screen, SDK major version upgrades. Rule: if you had to run `pod install` or change `build.gradle` → it's a native change requiring a full store build.

**Q3. What is a "runtime version" in EAS Update?**

**A.** Runtime version identifies which native build an OTA update is compatible with. An update will only apply if its `runtimeVersion` matches the installed app's `runtimeVersion`. This prevents a JS bundle from running on an incompatible native layer (e.g., a JS bundle that calls a native module that doesn't exist in the old build). Configure an explicit runtime version or choose a supported policy such as `fingerprint` or `appVersion`. Verify that native compatibility changes result in a new runtime version.

**Q4. What are EAS Update branches?**

**A.** Branches are named channels that your app build tracks. Similar to git branches. A production build tracks the `production` branch; a staging build tracks `staging`. When you run `eas update --branch production`, only users on production builds receive it. Allows separate update streams for different user groups. Use `eas channel:list` to see all channels and which build profiles point to them.

**Q5. Can you use OTA updates with a vanilla React Native CLI project (no Expo)?**

**A.** Yes, with additional setup. Install `expo-updates` and `expo-modules-core`, configure AppDelegate and MainActivity, update metro config. Alternatively: use CodePush (Microsoft/App Center) — another OTA solution for bare React Native projects that doesn't require Expo toolchain. Both work similarly: push JS bundle to CDN, app checks on launch and applies. EAS Update is simpler for Expo projects; CodePush works better in fully native-integrated projects.

## [261. CodePush (Microsoft — deprecated)](../11-ota-cicd/261-codepush-microsoft-deprecated.md)

**Q. Tricky interview question**

Your old app version (CodePush-based, no expo-updates) is in many users' hands. You migrated to EAS Update in version 5.0. Can you push EAS updates to users still on 4.x?

**A.** No. Old binaries do not contain expo-updates, so they cannot receive EAS updates. Users must install 5.0 from the store first (use forced-update prompts). Until then, those users cannot get OTA fixes.

**Q1. Is CodePush still available?**

**A.** The hosted App Center service was retired on 31 March 2025; check community/self-hosted options.

**Q2. Can Expo managed workflow use CodePush?**

**A.** Not in the classic managed workflow; Expo has its own Updates.

**Q3. What replaced it for most teams?**

**A.** EAS Update.

**Q4. What did `installMode` control?**

**A.** When the downloaded update was applied (immediate, on restart, on resume).

**Q5. What risk remains with any OTA?**

**A.** Native/JS mismatch; ensure compatible runtimeVersion.

## [262. When OTA Update is Enough](../11-ota-cicd/262-when-ota-update-is-enough.md)

**Q. Tricky interview question**

You upgrade `zustand` (pure JS) from 4 to 5 and also change a splash image in app.json. OTA enough?

**A.** Not entirely. The zustand upgrade is JS (OTA-able), but the splash image configured in app.json is baked into the native binary (native splash resources), so changing it needs a new build. An OTA can still deliver the JS part but the splash change will not appear.

**Q1. Is changing an image used inside a screen OTA-able?**

**A.** Yes, if it is a JS-required asset; it ships with the update.

**Q2. Is adding `expo-camera` OTA-able?**

**A.** No; it is a native module.

**Q3. Is changing the API URL via `Constants.expoConfig.extra` OTA-able?**

**A.** Values in `extra` come from the app config embedded in the update manifest, so they can change via OTA; verify with your setup.

**Q4. Safest way to know?**

**A.** Fingerprint policy + staging test.

**Q5. Can OTA fix a crash on startup?**

**A.** Only if the app can still launch long enough to fetch it (or the bad update triggers fallback); otherwise users must update from the store.

## [263. When Full Build is Required](../11-ota-cicd/263-when-full-build-is-required.md)

**Q. Tricky interview question**

You added `NSFaceIDUsageDescription` to app.json and ran `eas update`. Face ID prompt still crashes the app. Why?

**A.** Info.plist strings are compiled into the binary at build time. An OTA update changes only JS/assets, so the installed app still lacks the key, and iOS terminates it when Face ID is requested. You need a new iOS build (and review).

**Q1. Does changing app name need a build?**

**A.** Yes for the home-screen name (native). Some in-app text is JS.

**Q2. Does an Expo SDK upgrade need a build?**

**A.** Yes.

**Q3. What if both JS and native changed?**

**A.** Build and release the binary first; OTA targets the new runtimeVersion afterward.

**Q4. Can you build iOS without a Mac?**

**A.** Yes via EAS Build (cloud).

**Q5. How to reduce build frequency?**

**A.** Use dev client with common native modules pre-included, and batch native changes into planned releases.

## [264. CI/CD for React Native](../11-ota-cicd/264-cicd-for-react-native.md)

**Q. Tricky interview question**

CI passes, but the production app crashes on launch from your release build. Why might CI not catch it?

**A.** Unit tests run in Node/Jest, not on a real device with Hermes, ProGuard/R8 or release-only code paths. Missing env vars, minification or native config problems appear only in a release build. Add a smoke test: build a preview/release binary and run an E2E (Maestro/Detox) flow on an emulator/simulator.

**Q1. CI vs CD?**

**A.** CI validates code; CD builds and delivers it.

**Q2. Why `npm ci`?**

**A.** Uses the lockfile exactly and is faster/cleaner for CI.

**Q3. How do you handle iOS signing in CI?**

**A.** EAS manages it, or Fastlane match with a secure repo.

**Q4. Where do secrets live?**

**A.** CI secret store (GitHub Secrets) and EAS secrets; never in git.

**Q5. What gate before merge?**

**A.** Lint, types, tests, review.

## [265. GitHub Actions for RN Build](../11-ota-cicd/265-github-actions-for-rn-build.md)

**Q. Tricky interview question**

Your workflow runs `eas build ...` without `--no-wait`. It succeeds in 25 minutes but you are billed 25 GitHub runner minutes. How to avoid?

**A.** Add `--no-wait` so the runner only queues the build on EAS and exits in seconds. The build then runs on Expo's infrastructure (billed under your EAS plan). Poll status or use webhooks/EAS notifications for the result.

**Q1. Where is the workflow file?**

**A.** `.github/workflows/<name>.yml`.

**Q2. What does expo-github-action do?**

**A.** Installs Node tooling (expo/eas CLI) and authenticates using your token.

**Q3. How do you trigger on tags?**

**A.** `on: push: tags: ['v*']`.

**Q4. How to run manually?**

**A.** Add `workflow_dispatch:` under `on:`.

**Q5. Cache dependencies how?**

**A.** `actions/setup-node` with `cache: npm`, or `actions/cache`.

## [266. EAS Build in CI/CD](../11-ota-cicd/266-eas-build-in-ci-cd.md)

**Q. Tricky interview question**

**Q:** Your CI job shows green in 40 seconds, but QA says "no new build available". Why?

**A.** You probably used `--no-wait`. The GitHub job only *queues* the build on EAS and exits; the real build runs later on EAS servers and may even fail there. A green CI tick means "request submitted", not "build succeeded". Fix: remove `--no-wait` for release pipelines, or add a webhook/notification on EAS build completion.

**Q1. Why use EAS Build instead of building on GitHub runners?**

**A.** No macOS runner cost, managed credentials, consistent environments, build caching, and iOS builds without owning a Mac.

**Q2. How does CI authenticate with EAS?**

**A.** With a personal/robot access token stored as the `EXPO_TOKEN` secret; `expo-github-action` exposes it to `eas-cli`.

**Q3. What do build profiles in eas.json do?**

**A.** They define variants (development, preview, production) — distribution type, build type (apk vs aab), env vars, channel, auto-increment.

**Q4. How do you build only when native code changes, and use OTA otherwise?**

**A.** Use a fingerprint check (`@expo/fingerprint`) in CI; if the fingerprint is unchanged publish `eas update`, otherwise run `eas build`. Check current EAS Workflows docs for the built-in fingerprint/repack features.

**Q5. How do you auto-increment versions?**

**A.** `"autoIncrement": true` in the profile with `appVersionSource: remote` — EAS bumps Android `versionCode` and iOS `buildNumber`.

## [267. Fastlane for React Native](../11-ota-cicd/267-fastlane-for-react-native.md)

**Q. Tricky interview question**

**Q:** CI builds the iOS app fine, but `upload_to_testflight` says "build number already used". The Fastfile has `increment_build_number`. What went wrong?

**A.** `increment_build_number` without a value only adds +1 to the number *in the local Xcode project*, which is the same on every CI run (the change is never committed). Use `latest_testflight_build_number + 1` (queries Apple) or commit the bump back to git, or keep numbers in an external counter like `$GITHUB_RUN_NUMBER`.

**Q1. What is a lane?**

**A.** A named Ruby function in the Fastfile that chains actions, e.g. `lane :beta`.

**Q2. What does `fastlane match` do?**

**A.** Stores certificates/profiles in an encrypted git repo or cloud bucket so the whole team and CI share the same signing identity.

**Q3. Fastlane vs EAS?**

**A.** EAS is a hosted build service (builds in cloud). Fastlane is a local automation tool (builds on your machine/runner). They can complement: EAS builds, Fastlane handles metadata/screenshots.

**Q4. How do you upload Android releases?**

**A.** `upload_to_play_store` with a service-account JSON key and a track (`internal`, `beta`, `production`).

**Q5. How to run Fastlane in CI for iOS?**

**A.** macOS runner, `setup_ci`, `match readonly`, API key auth, then `build_app` and `upload_to_testflight`.

## [268. Automated Screenshots](../11-ota-cicd/268-automated-screenshots.md)

**Q. Tricky interview question**

**Q:** Screenshots from CI look fine in English but Hindi text is cut off and shows boxes (□□□). Why?

**A.** Emulator/simulator image lacks a Devanagari font or locale is not actually switched, so glyphs fall back to missing-glyph boxes; also longer Hindi strings overflow fixed-width layouts. Fix: use a system image with full fonts, set the locale properly (`languages` in Snapfile / `locales` in screengrab), and design layouts with flexible widths (no fixed `width` on text containers).

**Q1. Why automate screenshots?**

**A.** Many sizes x languages x screens; automation keeps them consistent and current.

**Q2. Maestro vs Detox?**

**A.** Maestro: black-box YAML flows, no native setup, quick. Detox: gray-box JS tests synchronized with RN, more code, stronger for deep E2E.

**Q3. What is `testID`?**

**A.** A prop that exposes a stable identifier to automation tools.

**Q4. How to add device frames and captions?**

**A.** Fastlane `frameit` or design tools; screenshots can also be uploaded raw.

**Q5. Where do screenshots go in stores?**

**A.** App Store Connect → app version → media; Play Console → Store listing → Graphics. `deliver`/`supply` can upload them.
