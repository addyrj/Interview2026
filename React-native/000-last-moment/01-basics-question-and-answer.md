# Basics Q&A

> **Version timeline.** RN 0.68 introduced the opt-in, 0.74 made Bridgeless default within the New Architecture, 0.76 enabled the architecture by default, and 0.82 made it the only runtime. Expo SDK 52 defaulted new apps to the New Architecture. SDK 54 was the last Expo line allowing the legacy architecture. Use the version-matched migration guide for older apps. [RN 0.76](https://reactnative.dev/blog/2024/10/23/release-0.76-new-architecture) · [RN 0.82](https://reactnative.dev/blog/2025/10/08/react-native-0.82) · [Expo migration](https://docs.expo.dev/guides/new-architecture/)


## Cyient interview follow-ups

**Q. What is Android?**

**A.** A Linux-kernel-based platform with a hardware abstraction layer, system services, native libraries, Android Runtime, and an application framework. AOSP is the open-source base. Android apps use platform APIs and run under sandbox and permission rules. [Android platform overview](../01-basics/android-platform.md)

**Q. How do APK and AAB differ?**

**A.** An APK is an installable package. An AAB is a publishing format from which Google Play generates APKs for supported devices. [Android platform overview](../01-basics/android-platform.md)

## Important scenario Q&A

**Q. A feature works in a development simulator but fails on devices. How do you scope it?**

**A.** Reproduce on the affected release build, OS and device. Compare permissions, native config and logs before attributing the issue to JavaScript.

## [01. What is React Native + Why Use It](../01-basics/01-what-is-react-native.md)

**Q. Tricky interview question**

**Q: If React Native uses JavaScript, why is it faster than Cordova/Ionic hybrid apps?**

**A.** Cordova renders an actual website inside a WebView — it's HTML/CSS/JS running in a browser engine. React Native does NOT use a WebView. It has a Bridge/JSI that communicates between JavaScript and the native layer. Each React Native component (`<View>`, `<Text>`) maps to an actual native widget. So the final UI is rendered by the platform's native rendering engine (same as Swift/Java apps), not by a browser. That's why React Native performance is near-native while Cordova feels slow.

**Q1. What is React Native and how is it different from regular React?**

**A.** React Native is a framework for building native mobile apps using JavaScript and React. React.js renders to the browser DOM using HTML elements (`div`, `p`, `span`). React Native renders to native mobile UI components (`View`, `Text`, `Image`) — no browser, no HTML, no CSS. React Native uses the same component model, JSX, hooks, and state management as React.js but with platform-specific components and APIs.

**Q2. What does "native" mean in React Native?**

**A.** "Native" means the UI is built with the platform's own rendering engine — the same one used by apps written in Swift (iOS) or Kotlin/Java (Android). A React Native `<View>` becomes an actual `UIView` on iOS and `android.view.View` on Android. This means the app looks, feels, and performs like a platform-native app, responds to device themes, respects accessibility, and uses native animations.

**Q3. What companies use React Native in production?**

**A.** Meta/Facebook (Instagram, Facebook), Microsoft (Outlook, Teams), Shopify (mobile app), Walmart, Discord, Pinterest, Bloomberg, and in India: Zomato, Swiggy, ShareChat, PhonePe, OYO, Myntra. These are large-scale, millions-of-users production apps — proving React Native's production readiness.

**Q4. What are the main advantages of React Native?**

**A.** (1) Code sharing — 60-90% code shared between Android and iOS. (2) Fast development — JavaScript devs can build mobile apps without learning Swift/Kotlin. (3) Hot Reload/Fast Refresh — see changes instantly. (4) Large ecosystem — npm packages, React knowledge transfers. (5) OTA updates — push JavaScript updates without going through app store review. (6) Near-native performance — real native UI, not WebView.

**Q5. What are the limitations of React Native?**

**A.** (1) Complex native features need native modules (Kotlin/Swift code). (2) Performance-critical animation/rendering is still slightly behind fully native. (3) Bridge architecture (old) had serialization overhead — JSI/New Architecture addresses this. (4) Debugging can be complex across JS and native layers. (5) Some libraries lack quality cross-platform support. (6) Large team updates (React Native releases) can cause breaking changes.

## [02. React Native vs Flutter vs Native](../01-basics/02-rn-vs-flutter-vs-native.md)

**Q. Tricky interview question**

**Q: Why did Airbnb move away from React Native back to native after 3 years?**

**A.** Airbnb's 2018 blog post cited: (1) **JavaScript bridge performance** for complex animations — the old Bridge (pre-JSI) caused frame drops in complex gesture-driven UIs. (2) **Initialization time** — JavaScript had to finish before the first screen appeared. (3) **Divergent native code** — they still maintained separate Android and iOS native code for complex features, making the codebase three codebases (JS + Android + iOS) instead of one. (4) **Developer experience** — React Native debugging tooling was less mature than Xcode/Android Studio at the time. **Note:** Most of these issues are fixed in the New Architecture (JSI, Hermes). Airbnb's experience was with the old Bridge architecture. In 2024, React Native's performance story is significantly better.

**Q1. What is the core difference between how React Native and Flutter render UI?**

**A.** React Native renders actual native UI components — `<View>` becomes a real `UIView` on iOS and a real `android.view.View` on Android. Flutter renders its own custom widgets using the Skia/Impeller graphics engine — Flutter draws pixels directly on a Canvas. Flutter's Text widget is NOT a UILabel; it's Flutter drawing text characters using its own font renderer. React Native UI feels exactly native because it IS native; Flutter UI looks native but isn't.

**Q2. When would you choose Flutter over React Native?**

**A.** Flutter is better when: (1) Need identical UI on Android + iOS + Web + Desktop (Flutter's "write once, render everywhere" advantage). (2) Complex custom animations and graphics — Flutter's Impeller is optimized for this. (3) Team knows Dart (or is willing to learn). (4) Need to target more than mobile (web, desktop, TV). (5) Custom design system that doesn't use native components. Choose React Native when team knows JavaScript, npm ecosystem matters, or true native look/feel on each platform is required.

**Q3. What language does Flutter use? How is it different from Dart in React Native?**

**A.** Flutter uses **Dart** — a language created by Google. React Native uses JavaScript/TypeScript. Dart is strongly typed (like TypeScript), compiled to native code via AOT for release builds, and has a simpler learning curve than Java/Kotlin. React Native doesn't use Dart — it uses JS/TS via the Hermes engine. The choice of language has implications: JavaScript has the world's largest package ecosystem (npm); Dart's pub.dev ecosystem is smaller but growing.

**Q4. What is the performance difference between React Native and Native apps?**

**A.** Old React Native (Bridge): 10-15% slower for complex UIs due to JS↔Native serialization overhead, dropped frames in animations. New Architecture React Native (JSI): performance gap is much smaller — close to native for most use cases. Remaining gap: (1) JS startup (Hermes mostly solves this), (2) Complex GC (Hermes optimized for mobile), (3) JS thread-heavy computation (can offload to native). In practice: for 95% of apps (CRUD, forms, lists, navigation), React Native performance is indistinguishable from native for users.

**Q5. Can React Native and Flutter be used in the same app?**

**A.** Technically yes — you can embed Flutter views inside a React Native app or vice versa via platform view APIs. But this is highly unusual, complex, and generally not recommended. Both frameworks can be "embedded" into native apps: React Native via the React Native View, Flutter via FlutterViewController (iOS) / FlutterFragment (Android). The practical use case is large apps migrating from native → RN/Flutter by embedding one in the other while migrating screen by screen.

## [03. React Native vs React.js — Key Differences](../01-basics/03-rn-vs-reactjs.md)

**Q. Tricky interview question**

**Q: If React Native and React.js use the same hooks (useState, useEffect), can I share custom hooks between a React web app and React Native app?**

**A.** YES! Custom hooks are pure JavaScript functions — they don't care about the platform. A `useFetch(url)` hook, `useDebounce(value)`, `useForm(fields)` — all work identically in both React.js and React Native. The only thing you CAN'T share is UI code (components with `<div>` vs `<View>`). Business logic, custom hooks, utility functions, API calls, Zustand/Redux stores — all shareable. This is why monorepos (sharing code between web and mobile) are powerful.

**Q1. What is the main architectural difference between React.js and React Native?**

**A.** React.js uses ReactDOM to render to a browser's DOM — the output is HTML/CSS. React Native uses a native renderer that communicates with iOS/Android native APIs via Bridge/JSI — the output is actual native widgets. The React layer (reconciliation, Virtual DOM, component model) is identical. Only the renderer and available components differ.

**Q2. Name 5 differences between React.js and React Native.**

**A.** (1) Elements: `div/p/button` vs `View/Text/Pressable`. (2) Styling: CSS classes vs `StyleSheet.create` (JS objects, camelCase). (3) Events: `onClick` vs `onPress`. (4) Layout: CSS `display: flex` vs default flexbox (column direction). (5) Navigation: React Router (`<Link>`, `useNavigate`) vs React Navigation (`navigation.navigate()`).

**Q3. Can I use CSS in React Native?**

**A.** No — React Native doesn't run in a browser, so there's no CSS engine. Use `StyleSheet.create()` with JavaScript objects. Properties are camelCase (`fontSize` not `font-size`). Not all CSS properties exist (no `float`, no `z-index` in all cases, no `display: grid`). Layouts use Flexbox (column direction by default, unlike web's row default).

**Q4. What React concepts work identically in React Native?**

**A.** Everything in the React core: `useState`, `useEffect`, `useContext`, `useReducer`, `useMemo`, `useCallback`, `useRef`, custom hooks, `React.memo`, Context API, error boundaries, the component lifecycle, JSX syntax, conditional rendering, list rendering with `.map()` + `key` prop, props, composition. React Native extends React — it doesn't replace its core model.

**Q5. Can I use npm packages from React.js in React Native?**

**A.** Pure JavaScript packages: YES (lodash, axios, date-fns, zustand, redux, etc.). Packages that touch the DOM or browser APIs: NO (`document`, `window`, `localStorage` don't exist). Packages with native code (camera, notifications): need React Native-specific versions. Rule: if a package uses browser/DOM APIs internally, it won't work in RN. Many popular libraries have RN-compatible versions (`react-navigation` vs `react-router`, `AsyncStorage` vs `localStorage`).

## [04. How React Native Works — Bridge / JSI](../01-basics/04-how-rn-works-bridge-jsi.md)

**Q. Tricky interview question**

**Q: Why does the user sometimes see janky animations in React Native even though they're using `Animated.timing`?**

**A.** `Animated.timing` (old API) drives animations from the **JS Thread** by default. If the JS Thread is busy (fetching data, parsing large JSON, re-rendering complex component trees), animation frames are dropped. The UI thread is waiting for values from JS, which never arrives on time. **Fix**: Use `useNativeDriver: true` on Animated (moves to UI thread) or better, use **Reanimated v3** (`withTiming`, `withSpring`) which uses JSI to run animations entirely on the UI thread — JS thread activity has zero impact.

**Q1. What is the Bridge in React Native?**

**A.** The Bridge is the old communication mechanism between the JavaScript thread and the Native thread. It serializes all messages to JSON, sends them asynchronously across the bridge, and deserializes on the other side. Problems: (1) All data must be serializable to JSON. (2) Communication is asynchronous only. (3) Large/frequent messages cause performance issues. (4) Can't hold references to native objects. It's been replaced by JSI in the New Architecture.

**Q2. What is JSI (JavaScript Interface)?**

**A.** JSI is the new architecture's communication layer. Instead of JSON messages, JSI allows the JavaScript engine to hold **direct C++ object references**. You can call C++ functions directly from JavaScript synchronously, without serialization overhead. JSI enables: TurboModules (lazy-loaded native modules via JSI), Fabric (new renderer), Reanimated v3 (UI thread animations), and makes React Native significantly faster.

**Q3. What are the three threads in React Native?**

**A.** (1) **JS Thread**: Runs JavaScript code — your business logic, state updates, React reconciliation. (2) **UI Thread (Main Thread)**: Renders native components, handles user touch input. Should never be blocked. (3) **Native Modules Thread**: Runs async native operations (camera, network, file system). With New Architecture, there's also a **Background Thread** for concurrency.

**Q4. Why are animations sometimes janky in React Native?**

**A.** Old `Animated` API drives animations from the JS Thread. If JS Thread is busy (data fetching, JSON parsing), animation frame updates are delayed → dropped frames → jank. Solutions: (1) `useNativeDriver: true` on Animated — moves to UI thread. (2) Reanimated v3 with `useSharedValue` + `withTiming/withSpring` — runs entirely on UI thread via JSI. (3) Keep JS Thread work minimal during animations.

**Q5. What is the New Architecture in React Native?**

**A.** New Architecture = JSI + Fabric + TurboModules. **JSI**: C++ runtime bindings that avoid the legacy bridge transport. **Fabric**: new synchronous renderer that changes the render, commit and mount pipeline — enables synchronous layout calculations and better concurrent React support. **TurboModules**: lazy-loaded native modules via JSI — only the modules you actually use get loaded at startup. Together: better performance, React 18 concurrent features support, synchronous capabilities.

## [05. Old Architecture vs New Architecture](../01-basics/05-old-vs-new-architecture.md)

**Q. Tricky interview question**

**Q. Why did teams migrate gradually, and how would you migrate today?**

**A.** Library compatibility and regression risk led teams to migrate gradually. RN 0.76 made the architecture the default and 0.82 requires it. Inventory native modules, use an RN 0.81 intermediate build when necessary, verify device and release behavior, and replace or fix incompatible dependencies.

**Q1. What are the 3 main changes in React Native's New Architecture?**

**A.** (1) **JSI (JavaScript Interface)**: host functions and objects enable sync or async interaction through a C++ runtime interface. (2) **Fabric**: new native renderer — changes the render, commit and mount pipeline, enables synchronous layout, supports React 18 concurrent features. (3) **TurboModules**: lazy-loaded native modules — only modules you use are initialized, improving startup time.

**Q2. What was the Bridge and why was it a problem?**

**A.** The Bridge was the only communication channel between JS Thread and Native Thread. Most calls traveled as batched, serializable argument values through an asynchronous bridge, with conversion on either side. Problems: (1) All data must be JSON-serializable (no typed arrays, etc.). (2) Everything is async — can't get sync results. (3) High overhead from double serialization. (4) Bottleneck at high message frequency (animations at 60fps). (5) Eager native module initialization could increase startup time.

**Q3. What is Fabric in React Native?**

**A.** Fabric is the New Architecture renderer for React Native host views. Old renderer used a separate Shadow Thread for layout calculations — results came back async. Fabric integrates layout calculation with the rendering pipeline and uses JSI for synchronous access. Key benefits: (1) Can render synchronously (useful for `<Suspense>` boundaries). (2) Supports React 18 concurrent features (startTransition, etc.). (3) Direct C++ access from JS via JSI.

**Q4. What are TurboModules?**

**A.** TurboModules are the New Architecture's native module system. The old runtime often initialized modules eagerly, depending on their configuration and platform. TurboModules: lazy-loaded, initialized only when first accessed via JSI. Result: faster startup time (only loads what you need), better memory usage, and synchronous access possible.

**Q5. How do you enable New Architecture in an Expo app?**

**A.** RN 0.68 introduced the opt-in, 0.74 made Bridgeless default within the New Architecture, 0.76 enabled the architecture by default, and 0.82 made it the only runtime. Expo SDK 52 defaulted new apps to the New Architecture. SDK 54 was the last Expo line allowing the legacy architecture. Use the version-matched migration guide for older apps. [RN 0.76](https://reactnative.dev/blog/2024/10/23/release-0.76-new-architecture) · [RN 0.82](https://reactnative.dev/blog/2025/10/08/react-native-0.82) · [Expo migration](https://docs.expo.dev/guides/new-architecture/) Expo Go supports its bundled New Architecture runtime. Custom native modules require a matching development or release build.

## [06. JSI — JavaScript Interface](../01-basics/06-jsi-javascript-interface.md)

**Q. Tricky interview question**

**Q:** "If JSI removes the Bridge, does it mean all native calls are now synchronous and the JS thread can never freeze?"

**A.** No.** JSI *allows* sync calls, but a library author chooses sync or async. A slow sync call (for example reading a huge file) **blocks the JS thread** and freezes the UI logic. JSI removes serialization cost, not the threading rules. Also, the interop adapts many legacy modules to the New Architecture; RN 0.82+ requires the New Architecture runtime.

**Q1. What is JSI?**

**A.** A C++ runtime interface exposing native-backed functions and objects to JavaScript. Host bindings can avoid the legacy serialized bridge, with explicit ownership, conversion and threading.

**Q2. How is JSI different from the Bridge?**

**A.** Bridge = async, batched, JSON messages. JSI = direct reference, sync or async, no serialization.

**Q3. Which engines support JSI?**

**A.** Hermes (default), JavaScriptCore, and V8 (via community builds). JSI is engine-agnostic by design.

**Q4. Name libraries built on JSI.**

**A.** react-native-reanimated 3, react-native-mmkv, react-native-skia, react-native-vision-camera, TurboModules, Fabric.

**Q5. Can JSI be used in Expo Go?**

**A.** Only for libraries already bundled in Expo Go (e.g. Reanimated). Custom JSI libs need a development build.

## [07. Hermes JavaScript Engine](../01-basics/07-hermes-engine.md)

**Q. Tricky interview question**

**Q: You're debugging a crash that only happens in production (Hermes bytecode) but never in development (Metro bundle, Hermes debug mode). What could be the cause?**

**A.** Several possibilities: (1) **Source maps mismatch** — production bytecode source maps aren't set up, so the crash stack trace points to wrong lines. Fix: ensure source maps are uploaded to your crash tracking service (Sentry, Bugsnag). (2) **Debug/Release build difference** — in debug, `__DEV__` is `true`, some code paths are skipped; in release, they run. Check conditional code using `__DEV__`. (3) **ProGuard/R8 on Android** — Java/Kotlin code gets obfuscated, breaking native module calls. Fix: add ProGuard keep rules. (4) **Bundle optimization** — Metro production mode tree-shakes more aggressively; unused export assumptions may break dynamic imports. Always test production builds before release with `expo build` or `npx react-native build-android --mode release`.

**Q1. What is Hermes and why was it created?**

**A.** Hermes is a JavaScript engine built by Meta specifically for React Native. Created to solve mobile startup performance — unlike V8/JSC which compile JS at runtime (JIT), Hermes pre-compiles JavaScript to bytecode at build time (AOT). When the app starts, bytecode is executed directly with no parse/compile step. Result: 50-70% faster Time to Interactive, smaller memory footprint, better battery usage on mobile devices.

**Q2. What is the difference between Hermes and V8?**

**A.** V8 (Google, used in Chrome/Node.js) is optimized for peak runtime performance — heavy JIT compilation, large memory caches, aggressive optimizations. Hermes is optimized for mobile startup and memory — AOT compilation to bytecode, compact GC, small memory footprint. V8 would be faster for long-running CPU-intensive workloads; Hermes is better for the mobile use case of "start fast, stay responsive, minimal memory." React Native uses Hermes; React for web uses V8 (Chrome) or SpiderMonkey (Firefox).

**Q3. How does Hermes handle debugging?**

**A.** Hermes implements the Chrome DevTools Protocol (CDP) via Hermes Inspector. You can debug with: (1) React DevTools (`npx react-devtools`) — component tree inspection, props, state. (2) Chrome DevTools — set breakpoints, inspect variables, call stack. (3) Flipper (Meta's mobile debugging tool) — Hermes plugin for React Native. Connect via: shake device → "Open Debugger" or `adb forward tcp:8081 localabstract:webview_devtools_remote_<pid>` on Android.

**Q4. Does Hermes support all modern JavaScript?**

**A.** Yes — Hermes supports ES2015+ (ES6+) including async/await, generators, arrow functions, destructuring, spread, classes, modules, optional chaining, nullish coalescing, and more. Hermes is regularly updated. Rare edge case: very new JS proposals (Stage 1-2) may not be in Hermes yet, but Babel transforms handle those in the React Native pipeline anyway, so in practice all common JS works.

**Q5. What is the difference between TTI and FPS in React Native performance?**

**A.** TTI (Time to Interactive)** = time from app launch to first interactive screen — Hermes improves this by 50-70% via bytecode. **FPS (Frames Per Second)** = animation and scroll smoothness — target is 60fps (16ms/frame). FPS is affected by JS Thread work during animations (use `useNativeDriver: true` or Reanimated v3 to move to UI thread) and by React re-renders (use `React.memo`, `useCallback`). Hermes helps TTI; FPS requires other optimizations.

## [08. Expo vs React Native CLI](../01-basics/08-expo-vs-cli.md)

**Q. Tricky interview question**

**Q: An Expo app can't access a native library that only has a React Native CLI version. What are your options?**

**A.** Three approaches: (1) **Check Expo SDK first** — often Expo has its own version (`expo-camera` covers most `react-native-camera` use cases). (2) **Expo Development Build** — instead of Expo Go, create a custom development client that includes your native library: `eas build --profile development`. This gives you Expo's workflow but with custom native modules. (3) **Expo Prebuild** — run `npx expo prebuild` to generate `android/` and `ios/` folders while keeping the Expo SDK and EAS. Install the library, configure native files, and use `npx expo run:android`. You keep Expo's convenience while getting full native access. Only if none of these work should you fully migrate to bare CLI.

**Q1. What is the main difference between Expo and React Native CLI?**

**A.** React Native CLI is the official tool that gives you full access to native Android/iOS code — you own the `android/` and `ios/` folders. Expo is a platform built on top that abstracts native complexity: EAS Build handles builds in the cloud (so iOS builds work on Windows), Expo SDK provides 80+ pre-built modules, and Expo Go lets you test without building. The final app is identical to the user — they can't tell which you used.

**Q2. Can you build an iOS app using Expo without a Mac?**

**A.** Yes — with **EAS Build**. You run `eas build --platform ios` from any OS (Windows, Linux, Mac). EAS sends your project to Expo's cloud servers which have Xcode installed, builds the IPA, and returns it. You can even submit directly to App Store with `eas submit --platform ios`. This is one of Expo's biggest advantages — small teams or Windows developers can ship iOS apps without owning a Mac.

**Q3. What is EAS and what does it stand for?**

**A.** EAS = **Expo Application Services**. Three main services: (1) **EAS Build** — cloud build service for Android + iOS, handles signing automatically, returns APK/AAB/IPA. (2) **EAS Submit** — submits directly to Google Play Store or Apple App Store. (3) **EAS Update** — OTA (Over The Air) updates — ship JS bundle changes instantly without going through store review (allowed by both stores for JS-only changes). EAS is the reason many teams choose Expo for production apps.

**Q4. What is Expo Go? What are its limitations?**

**A.** Expo Go is a pre-built app (on Play Store and App Store) that can load any Expo app by scanning a QR code — no build step needed for development. Limitation: Expo Go only supports Expo SDK modules. If you need a custom native library (say, `react-native-vision-camera` for camera ML features), Expo Go can't run it. Solution: create an **Expo Development Build** with `eas build --profile development` — a custom Expo Go that includes your native libraries.

**Q5. When would you choose React Native CLI over Expo for a new project?**

**A.** Choose CLI when: (1) Need custom C++/Java/Kotlin/Swift native modules not covered by Expo SDK. (2) Adding React Native to an existing native app (brownfield integration). (3) Specific enterprise security requirements (custom crypto, custom network layer). (4) Very large team with dedicated mobile engineers who are comfortable with native tooling. For most new projects (especially startups), Expo is the better choice for faster iteration. Even with custom native needs, Expo Prebuild lets you keep most of Expo's benefits.

## [09. When to Use Expo vs CLI](../01-basics/09-when-to-use-expo-vs-cli.md)

**Q. Tricky interview question**

**Q:** "Your Expo app needs a private payment SDK that has only an Android AAR and iOS framework. Must you rewrite in CLI?"

**A.** No.** Write a **config plugin** or local **Expo module** that adds the SDK during `prebuild`, then use a development build / EAS Build. You only fall back to CLI if the organization needs full manual control of native projects.

**Q1. Which one would you pick for a new startup app?**

**A.** Expo (with EAS and development builds), because setup, OTA updates and builds are faster.

**Q2. What is Continuous Native Generation?**

**A.** `android/` and `ios/` are generated from `app.json` + config plugins by `expo prebuild`, so they need not be committed.

**Q3. Can Expo apps use any npm native library?**

**A.** Yes with a development build and, if needed, a config plugin. Not inside Expo Go.

**Q4. When is CLI still better?**

**A.** Brownfield apps (RN inside an existing native app), heavy custom native build setups, strict internal tooling.

**Q5. Can I build iOS without a Mac?**

**A.** Yes with EAS Build (cloud). Submitting needs an Apple Developer account.

## [10. Setting Up Environment (Mac/Windows)](../01-basics/10-setting-up-environment-mac-windows.md)

**Q. Tricky interview question**

**Q:** "A developer on Windows says: 'I installed Expo and Xcode via WSL, why does iOS Simulator not open?'"

**A.** Xcode and the iOS Simulator run **only on macOS**. WSL cannot run them. Options: use a Mac, a cloud Mac, or **EAS Build** for builds and a real iPhone with Expo Go/dev build for testing.

**Q1. Which tools are mandatory for Expo Go development?**

**A.** Node.js and a phone with the Expo Go app (or an emulator). No Android Studio needed.

**Q2. Why is Watchman used?**

**A.** It watches files efficiently so Metro reloads quickly (recommended on macOS).

**Q3. What does ANDROID_HOME do?**

**A.** Tells Gradle/CLI where the Android SDK lives.

**Q4. What does `npx expo-doctor` do?**

**A.** Checks the project for dependency/config mismatches with the current SDK.

**Q5. Why nvm?**

**A.** To switch Node versions per project without conflicts.

## [11. Android Studio Setup](../01-basics/11-android-studio-setup.md)

**Q. Tricky interview question**

**Q:** "The emulator shows a red screen: 'Unable to load script. Make sure Metro is running', but Metro is running on your Mac. Why?"

**A.** The emulator cannot reach `localhost:8081` of your computer by itself. Run `adb reverse tcp:8081 tcp:8081` (or use `10.0.2.2:8081`, the emulator's alias for the host). Also check that a firewall is not blocking port 8081.

**Q1. What is adb?**

**A.** Android Debug Bridge, a command line tool to talk to devices/emulators (install apps, logs, port forward).

**Q2. Do I need to write code in Android Studio?**

**A.** No. VS Code is used for JS. Android Studio is for SDK, emulator and native debugging.

**Q3. What is `10.0.2.2`?**

**A.** In the Android emulator it points to the host computer's localhost.

**Q4. Where do you set the SDK path for Gradle?**

**A.** `ANDROID_HOME` env variable or `android/local.properties` (`sdk.dir=...`).

**Q5. How do you view native Android logs?**

**A.** `adb logcat` or Logcat window in Android Studio.

## [12. Xcode Setup (Mac only)](../01-basics/12-xcode-setup-mac-only.md)

**Q. Tricky interview question**

**Q:** "The build works in Simulator but fails on a real iPhone with 'Signing requires a development team'. Why?"

**A.** The Simulator does not need code signing, but a real device does. In Xcode -> Signing & Capabilities, choose your **Team** and keep a unique Bundle Identifier. With Expo, set `ios.bundleIdentifier` in `app.json` and let EAS manage credentials.

**Q1. Can you build iOS apps on Windows?**

**A.** Not locally. Use EAS Build or a cloud Mac.

**Q2. What is CocoaPods?**

**A.** iOS dependency manager; installs native libraries listed in the `Podfile`.

**Q3. .xcodeproj vs .xcworkspace?**

**A.** Workspace includes Pods; open it when using CocoaPods.

**Q4. How do you list simulators?**

**A.** `xcrun simctl list devices`.

**Q5. Is a paid account needed to test on a device?**

**A.** Not for personal device testing (free Apple ID with limits). It is needed for TestFlight / App Store.

## [13. Creating First App (Expo)](../01-basics/13-creating-first-app-expo.md)

**Q. Tricky interview question**

**Q:** "You scan the QR code and Expo Go says 'Could not connect to the server'. The app works in the emulator. What do you check?"

**A.** The phone cannot reach the laptop's LAN IP. Same Wi-Fi? Firewall or VPN blocking port 8081? Router "client isolation" (common on public/office Wi-Fi)? Fix: disable the VPN/firewall rule or use `npx expo start --tunnel`.

**Q1. What does create-expo-app generate?**

**A.** A project with `package.json`, `app.json`, TypeScript config, assets and example screens (expo-router by default).

**Q2. What is Expo Go?**

**A.** A prebuilt app that loads your JS bundle, with a fixed set of native modules.

**Q3. How is Fast Refresh triggered?**

**A.** Saving a file; Metro sends an update and the app re-renders changed components, keeping state when possible.

**Q4. How to make a blank project?**

**A.** `npx create-expo-app@latest MyApp --template blank`.

**Q5. What does `--tunnel` do?**

**A.** Exposes Metro through a public tunnel so devices on other networks can connect.

## [14. Creating First App (CLI)](../01-basics/14-creating-first-app-cli.md)

**Q. Tricky interview question**

**Q:** "`run-android` fails with 'SDK location not found'. Metro and emulator are fine. What is the fix?"

**A.** Gradle cannot find the Android SDK. Set `ANDROID_HOME` or create `android/local.properties` with `sdk.dir=/path/to/Android/sdk`. Metro is irrelevant here because the failure happens at the native build stage.

**Q1. What is in the CLI template that Expo's blank template hides?**

**A.** Real `android/` and `ios/` folders, Gradle/Podfile, MainActivity/AppDelegate.

**Q2. Why is `react-native init` deprecated?**

**A.** The community CLI is now invoked with its package name; the RN docs recommend frameworks like Expo.

**Q3. How do you pick the Android device?**

**A.** `npx react-native run-android --deviceId <id>` using ids from `adb devices`.

**Q4. What does Metro do?**

**A.** Bundles JS and serves it to the app; supports Fast Refresh.

**Q5. How can you set a custom app name?**

**A.** `app.json` "displayName" for the JS name, and strings.xml / Info.plist for the launcher name.

## [15. Project Structure — Complete Guide](../01-basics/15-project-structure-complete-guide.md)

**Q. Tricky interview question**

**Q:** "You changed the app name in `app.json`, reloaded the app, and the home-screen name did not change. Why?"

**A.** The launcher name is **native** config. A JS reload cannot change it. You need a new native build (`npx expo prebuild` + rebuild, or a new EAS build). Expo Go always shows "Expo Go".

**Q1. What is the role of `index.js` in a CLI project?**

**A.** It registers the root component with `AppRegistry.registerComponent`.

**Q2. What does `app.json` hold in Expo?**

**A.** App name, slug, icon, splash, platform IDs, permissions, plugins, extra values.

**Q3. Should `android/` and `ios/` be committed in an Expo project?**

**A.** Optional. With Continuous Native Generation they can be git-ignored and regenerated.

**Q4. Where do babel and metro configs live?**

**A.** Root: `babel.config.js`, `metro.config.js`.

**Q5. What is `.expo/`?**

**A.** Local Expo cache/state; do not commit it.

## [16. Running on Android Emulator](../01-basics/16-running-on-android-emulator.md)

**Q. Tricky interview question**

**Q:** "Your API works in the iOS simulator at `http://localhost:3000` but fails in the Android emulator. Same code. Why?"

**A.** In the Android emulator `localhost` refers to the emulator's own loopback, not your computer. Use `10.0.2.2` or `adb reverse`. In the iOS simulator `localhost` is the Mac, so it works there.

**Q1. How to open the dev menu on an emulator?**

**A.** Ctrl+M (Win/Linux) or Cmd+M (Mac), or `adb shell input keyevent 82`.

**Q2. How to see logs?**

**A.** `adb logcat` or Android Studio Logcat.

**Q3. How to wipe app data?**

**A.** Long-press app -> App info -> Storage -> Clear, or `adb shell pm clear <package>`.

**Q4. What does `adb reverse` do?**

**A.** Forwards a device port to the host port, so `localhost:PORT` on the device reaches your computer.

**Q5. Emulator vs real device for performance testing?**

**A.** Always final-check on a real mid-range device; emulators are faster/slower in different ways.

## [17. Running on iOS Simulator](../01-basics/17-running-on-ios-simulator.md)

**Q. Tricky interview question**

**Q: Simulator पर आपका push notification test क्यों काम नहीं कर रहा, जबकि Android emulator पर करता है?**

**A.** Remote push के लिए APNs token असली device से मिलता है; iOS simulator पर आमतौर पर remote push token नहीं मिलता (नए Xcode/macOS में सीमित local simulation संभव है, version-dependent)। इसलिए push, camera, biometrics (Face ID simulate हो सकता है) की असली जाँच real device पर करनी चाहिए।

**Q1. iOS Simulator Windows पर चल सकता है?**

**A.** नहीं, सिर्फ macOS पर (Xcode के साथ)।

**Q2. Simulator और Emulator में अंतर?**

**A.** Simulator host की architecture पर OS की नकल करता है (iOS); Emulator असली hardware को emulate करके असली OS image चलाता है (Android)।

**Q3. Expo में simulator कैसे खोलें?**

**A.** `npx expo start` फिर `i` दबाओ।

**Q4. खास iPhone model पर कैसे चलाएँ?**

**A.** CLI: `npx react-native run-ios --simulator="iPhone 15"`; Xcode में Window → Devices and Simulators से भी।

**Q5. Reload / Dev menu का shortcut?**

**A.** Reload: `R`; Dev menu: `Cmd + D` (या `Ctrl + Cmd + Z`)।

## [18. Running on Real Device](../01-basics/18-running-on-real-device.md)

**Q. Tricky interview question**

**Q: App Expo Go में बढ़िया चल रहा है, पर production build में crash कर रहा है। क्यों?**

**A.** Expo Go में debug mode, ज़्यादा permissions और pre-bundled modules होते हैं। Release build में Hermes bytecode, minification (ProGuard/R8), और असली native config (permissions, `app.json` plugins) लगते हैं। इसलिए release बनाकर (`eas build` / `--variant release`) real device पर test करो।

**Q1. QR scan के बाद "Could not connect to development server" क्यों?**

**A.** अलग Wi-Fi, firewall, या VPN। हल: एक network, firewall खोलो, या `--tunnel`।

**Q2. `adb devices` में device "unauthorized" दिखे तो?**

**A.** फोन पर "Allow USB debugging" prompt accept करो; ज़रूरत हो तो USB debugging बंद-चालू करो।

**Q3. iOS पर Mac के बिना real device पर कैसे test करें?**

**A.** Expo Go (App Store से) + QR scan; native build के लिए EAS Build।

**Q4. Expo Go और Dev Build में फ़र्क?**

**A.** Expo Go पहले से बना sandbox है; Dev Build आपके app की अपनी native code के साथ बनता है।

**Q5. असली device पर performance क्यों ज़रूरी?**

**A.** Low-end Android पर frame drops, memory की कमी आदि सिर्फ वहीं दिखते हैं।

## [19. Metro Bundler](../01-basics/19-metro-bundler.md)

**Q. Tricky interview question**

**Q: Metro bundler shows a "require cycle" warning. What is it, and is it a problem?**

**A.** A require cycle (circular dependency) is when module A imports module B, and module B (directly or indirectly) imports module A. Example: `Home.tsx` imports `UserContext` which imports a hook from `Home.tsx`. Metro warns about this because in JavaScript modules, when a cycle is detected during initialization, the first time a module is accessed in the cycle it may be `undefined` — leading to subtle bugs that are hard to find. Solution: (1) Break the cycle by extracting shared code into a third module. (2) If the cycle is safe (both modules only use the import AFTER initialization, not at module-level), the warning can be suppressed. For production apps, treat all cycle warnings seriously — they often indicate architectural issues that cause random `undefined is not a function` crashes.

**Q1. What is Metro bundler and what does it do?**

**A.** Metro is the JavaScript bundler for React Native, built by Meta. In development: it runs as a local server (port 8081), watches for file changes, transforms (TypeScript → JS, JSX → createElement), and serves the bundle to the app via WebSocket — enabling Fast Refresh. In production: it transforms, minifies, and tree-shakes all files into a single `index.android.bundle` / `index.ios.bundle` file that's embedded in the APK/IPA.

**Q2. What is Fast Refresh in React Native?**

**A.** Fast Refresh is Metro's hot-reload mechanism. When you save a file: Metro re-transforms only the changed module (not the whole bundle), sends the update via WebSocket to the running app, and React applies the change by re-rendering only the affected components — while preserving state in parent components. It's faster and more precise than the old "Hot Reloading" (which had issues with class components and hooks). Works with function components, hooks, and most modern React Native patterns.

**Q3. What does `npx expo start --clear` (or `--reset-cache`) do?**

**A.** It clears Metro's transformation cache. Metro caches the result of Babel transforming each file, so subsequent starts are faster. When the cache is stale (e.g., after upgrading a library, changing babel config, or after weird unexplained errors), cleared cache forces Metro to re-transform everything from scratch. This fixes about 40% of "mysterious" Metro errors. Always try cache clear before deep debugging.

**Q4. How is Metro different from Webpack (used in React.js)?**

**A.** Both are JavaScript bundlers, but tuned for different environments. Metro: optimized for React Native's mobile development workflow — Fast Refresh, source maps for mobile debugging, handles Hermes bytecode, watches native file extensions (.native.js, .android.js, .ios.js). Webpack: optimized for web — code splitting, tree shaking for web, CSS imports, browser compatibility. Conceptually similar but different plugins, configuration, and features. Vite (another web bundler) is to Webpack as Metro is to... nothing directly comparable yet in RN.

**Q5. What are platform-specific file extensions in Metro?**

**A.** Metro supports platform-specific file resolution. If you have:
```
Button.tsx           — default
Button.android.tsx   — Android-only
Button.ios.tsx       — iOS-only
Button.native.tsx    — both Android + iOS (vs web)
```
Metro automatically picks the right file based on the target platform. `Button.android.tsx` loads on Android, `Button.ios.tsx` on iOS, falling back to `Button.tsx` if no platform file exists. This lets you have different native implementations with the same import: `import Button from './Button'` — Metro resolves the right one.

## [20. Hot Reload vs Fast Refresh](../01-basics/20-hot-reload-vs-fast-refresh.md)

**Q. Tricky interview question**

```jsx
export const LIMIT = 5;
export default function Cart() { const [n, setN] = useState(0); /* ... */ }
```
**Q: इस file को edit करने पर state क्यों reset हो जाती है?**

**A.** File में component के साथ non-component export (`LIMIT`) है। Fast Refresh तब शर्त पूरी नहीं मानता और importers सहित module फिर से चलाता है, जिससे state reset हो सकती है। हल: constants अलग file में रखो।

**Q1. Fast Refresh और Live Reload में फ़र्क?**

**A.** Fast Refresh सिर्फ बदला हुआ हिस्सा बदलता है और state बचाता है; Live/Full Reload पूरा app restart करता है।

**Q2. Fast Refresh कब काम नहीं करता?**

**A.** Native code बदलने पर, नई native library जोड़ने पर, या कभी-कभी module-level side effects होने पर।

**Q3. `// @refresh reset` क्या करता है?**

**A.** उस file के components को हर edit पर remount करता है (state reset)।

**Q4. Fast Refresh में useEffect क्यों दोबारा चलता है?**

**A.** Edit के बाद effects फिर से चलाए जाते हैं, इसलिए cleanup सही लिखना ज़रूरी है।

**Q5. Fast Refresh बंद कैसे करें?**

**A.** Dev menu से "Fast Refresh" toggle off।
