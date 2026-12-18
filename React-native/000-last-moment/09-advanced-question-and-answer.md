# Advanced Q&A

> **Version timeline.** RN 0.68 introduced the opt-in, 0.74 made Bridgeless default within the New Architecture, 0.76 enabled the architecture by default, and 0.82 made it the only runtime. Expo SDK 52 defaulted new apps to the New Architecture. SDK 54 was the last Expo line allowing the legacy architecture. Use the version-matched migration guide for older apps. [RN 0.76](https://reactnative.dev/blog/2024/10/23/release-0.76-new-architecture) · [RN 0.82](https://reactnative.dev/blog/2025/10/08/react-native-0.82) · [Expo migration](https://docs.expo.dev/guides/new-architecture/)


## Important scenario Q&A

**Q. A newly added native module works on iOS but fails on Android. Where do you start?**

**A.** Check code generation, native registration, platform implementation and the actual build. Reproduce with a minimal call on the failing platform.

## [171. New Architecture (Fabric + TurboModules)](../09-advanced/171-new-architecture-fabric-turbomodules.md)

**Q. Tricky interview question**

**Q: After enabling the New Architecture, one old library crashes on launch. The app uses Bridgeless mode. What is likely wrong and what can you do?**

**A.** The library may access `NativeModules` / bridge APIs (`RCTBridge`, `ReactContext.getCatalystInstance`) that do not exist in Bridgeless mode. Options: upgrade to a version with New Architecture support, rely on the interop layer if it works, patch with `patch-package`, or temporarily use the legacy architecture on a historically compatible RN 0.81 / Expo SDK 54 migration build. On RN 0.82+ upgrade, replace or fix the library.

**Q1. What replaces the Bridge?**

**A.** JSI (JavaScript Interface) — a C++ API letting JS hold references to native objects and call them directly.

**Q2. Name the four pillars.**

**A.** JSI, Fabric (renderer), TurboModules (native modules), Codegen (generates type-safe bindings).

**Q3. Why does startup get faster?**

**A.** TurboModules load lazily instead of all at launch, and no bridge initialization is needed in Bridgeless mode.

**Q4. What can Fabric do that the old renderer could not?**

**A.** Synchronous layout reads, concurrent rendering features (Suspense, transitions), and better interop with the host platform's layout.

**Q5. Is the old Bridge removed completely?**

**A.** In Bridgeless mode it is not initialized; an interop layer lets many legacy modules still work. Check release notes for what your RN version supports.

## [172. Fabric Renderer](../09-advanced/172-fabric-renderer.md)

**Q. Tricky interview question**

**Q: In Fabric a `<View>` with only `padding` and children disappears from the Android Layout Inspector. Is it a bug?**

**A.** No. It is **view flattening**: layout-only views (no background, border, touch handling, etc.) are not materialized natively; their effect is folded into children positions. To force a native view, add `collapsable={false}`.

**Q1. What is a shadow tree?**

**A.** An immutable C++ tree of nodes holding props and layout; Fabric diffs successive trees to know what native views to change.

**Q2. Who calculates layout in Fabric?**

**A.** Yoga, the C++ flexbox engine, running in the shared core.

**Q3. What are the render, commit and mount phases?**

**A.** Render = React builds the tree; Commit = Fabric lays out and promotes the tree; Mount = UI thread applies mutations to native views.

**Q4. Why is synchronous layout useful?**

**A.** You can measure and position UI (tooltips, popovers) before paint, avoiding flicker.

**Q5. What is view flattening?**

**A.** Optimization that removes layout-only views from the native hierarchy to reduce memory and speed up drawing.

## [173. TurboModules](../09-advanced/173-turbomodules.md)

**Q. Tricky interview question**

**Q: Your TurboModule spec declares `getName(): string`. In JS it returns instantly, but the native code needs 200 ms (disk read). What should you change?**

**A.** Do not keep it synchronous: sync calls block the JS thread. Change it to `getName(): Promise<string>` and do the work on a background thread in native. Use sync methods only for tiny, fast reads.

**Q1. How are TurboModules different from NativeModules?**

**A.** Lazy loaded, call via JSI (no JSON bridge), typed by Codegen specs, and can have sync methods.

**Q2. What is `TurboModuleRegistry.getEnforcing`?**

**A.** Returns the module or throws if missing. `get` returns `null` instead.

**Q3. Where does the spec live?**

**A.** In a TypeScript/Flow file, `NativeXxx.ts`, in the folder from `codegenConfig.jsSrcsDir`.

**Q4. When are they created?**

**A.** On first access from JS.

**Q5. Can you still use old native modules?**

**A.** Many work through the interop layer, but new code should use TurboModules or the Expo Modules API.

## [174. JSI Deep Dive](../09-advanced/174-jsi-deep-dive.md)

**Q. Tricky interview question**

**Q: JSI calls are "synchronous and fast", so should every native call be a JSI sync function?**

**A.** No. Sync calls block the JS thread until native returns, freezing UI logic if the work is slow (network, disk). Use sync only for tiny, non-blocking reads (e.g., MMKV get). For anything slow, return a Promise and run work on another thread.

**Q1. What is JSI?**

**A.** A C++ API between the JS engine and native code enabling direct, synchronous calls and shared object references.

**Q2. What is a HostObject?**

**A.** A C++ object exposed to JS where property reads/writes call C++ code.

**Q3. JSI vs Bridge?**

**A.** Bridge = JSON messages async; JSI exposes host functions and objects through runtime bindings and avoids the legacy bridge transport. Conversion and scheduling depend on the implementation.

**Q4. Is JSI tied to Hermes?**

**A.** No, it abstracts the engine; Hermes is the default in RN.

**Q5. Which libraries use JSI?**

**A.** MMKV, Reanimated worklets, Skia, WatermelonDB (JSI adapter), TurboModules.

## [175. Native Modules](../09-advanced/175-native-modules.md)

**Q. Tricky interview question**

**Q: When would you choose to write a Native Module vs using `react-native-webview` to load a web SDK?**

**A.** `WebView` with a web SDK is a valid option for: (1) SDKs that are web-only (no mobile SDK exists). (2) When native performance isn't critical. (3) Quick integration without native code. **Native Module is better when**: (1) The SDK is specifically provided as `.aar` (Android) or `.framework` (iOS) — Java/Kotlin APIs only, no web version. (2) Performance is critical (biometrics, encryption, real-time audio). (3) Need access to device hardware directly (custom Bluetooth device, NFC). (4) WebView cost depends on the platform, integration and workload. Measure app size, startup, memory and responsiveness on supported devices. (5) The feature involves security — WebView's JS context has a larger attack surface. Rule: prefer existing community npm packages → Expo SDK → WebView SDK → Native Module (most expensive, but most powerful).

**Q1. What is a Native Module in React Native?**

**A.** A Native Module bridges JavaScript and platform-native code (Java/Kotlin for Android, Objective-C/Swift for iOS). It allows calling platform-specific APIs or third-party SDKs from JavaScript. Use cases: proprietary device SDKs, custom crypto, OS-level features not exposed by React Native, hardware integration. You write the native class, annotate callable methods, register the module, and call it via `NativeModules.ModuleName.methodName()` from JavaScript.

**Q2. How do you pass a result back from a Native Module to JavaScript?**

**A.** Two mechanisms: (1) **Promise** (`Promise` parameter) — `promise.resolve(result)` on success, `promise.reject(code, message)` on failure. Awaited in JS with `async/await`. (2) **Callback** — `Callback` parameters for success and error. Avoid callbacks in favor of Promises. For events (spontaneous notifications from native to JS), use `RCTDeviceEventEmitter.emit(eventName, data)` — subscribe in JS with `DeviceEventEmitter.addListener(eventName, handler)`.

**Q3. What is a TurboModule?**

**A.** TurboModule is the New Architecture's replacement for the old Native Module system. Old modules loaded all at startup via the Bridge (slow). TurboModules: lazy-loaded (only initialized when first called), accessed via JSI (no Bridge, no serialization), can make synchronous calls (old modules could only be async). Require a TypeScript spec file (Codegen generates the C++ interface automatically). Are backwards-compatible with old modules in bridge mode. React Native 0.74+ projects should prefer writing TurboModules.

**Q4. What is `@ReactMethod` annotation on Android?**

**A.** `@ReactMethod` marks a public method of a `ReactContextBaseJavaModule` as callable from JavaScript. Rules: (1) Must be `public void` or use `Promise`/`Callback` for return values (can't return directly). (2) Parameters must be serializable types: `String`, `Boolean`, `Integer`, `Double`, `ReadableArray`, `ReadableMap`, or `Promise`/`Callback`. (3) The method executes on a background thread by default (not the JS thread or UI thread). Add `isBlockingSynchronousMethod = true` for synchronous access — but this blocks the JS thread!

**Q5. How do you send events from Native to JavaScript (not in response to a JS call)?**

**A.** Android: `reactContext.getJSModule(DeviceEventManagerModule.RCTDeviceEventEmitter::class.java).emit("MyEvent", params)`. iOS: `[self sendEventWithName:@"MyEvent" body:@{@"value": @42}]` (in an `RCTEventEmitter` subclass). JavaScript listener: `const subscription = DeviceEventEmitter.addListener('MyEvent', (data) => { ... })`. Cleanup: `subscription.remove()` in `useEffect`'s return. Use case: Bluetooth state changes, background download progress, push notification received while app is in foreground.

## [176. Native Modules (iOS — Objective-C/Swift)](../09-advanced/176-native-modules-ios.md)

**Q. Tricky interview question**

**Q: `NativeModules.Haptics` is `undefined` in JS although the Swift file compiles. Why?**

**A.** Typical causes: (1) missing `Haptics.m` with `RCT_EXTERN_MODULE`; (2) Swift class lacks `@objc(Haptics)`; (3) no bridging header; (4) app not rebuilt after adding files; (5) running in Expo Go, which does not include your native code.

**Q1. What does `RCT_EXPORT_MODULE()` do?**

**A.** Registers the class with RN so JS can find it by name.

**Q2. How do you return a Promise?**

**A.** Use `RCT_REMAP_METHOD` with `resolver:` and `rejecter:` blocks and call `resolve(...)` or `reject(...)`.

**Q3. Why `requiresMainQueueSetup`?**

**A.** Tells RN whether initialization must be on the main thread (needed if the module touches UIKit in `init`).

**Q4. Swift or Objective-C?**

**A.** Both work; Swift needs an ObjC shim file (or use Expo Modules API which is Swift-native).

**Q5. How does this differ with the New Architecture?**

**A.** Use a TurboModule spec + Codegen for typed, lazy modules; old-style modules still run via the interop layer.

## [177. Native UI Components](../09-advanced/177-native-ui-components.md)

**Q. Tricky interview question**

**Q: Your native component renders on iOS but shows blank on Android with no error. First thing to check?**

**A.** Check that the ViewManager is registered in a `ReactPackage` (`createViewManagers`) and the package is added to the app (autolinking for libraries); also confirm the view has non-zero size. Name mismatch usually throws a red box, so blank often means a size/registration problem.

**Q1. Native Module vs Native UI Component?**

**A.** Module exposes functions/data; UI component exposes a visible view you place in JSX.

**Q2. How do events go native -> JS?**

**A.** Native dispatches a direct event; JS gets it via a prop like `onBoxTap` and reads `event.nativeEvent`.

**Q3. What is `codegenNativeComponent`?**

**A.** A helper used in a typed spec file; Codegen generates native props/state classes for Fabric.

**Q4. Why wrap a native map instead of using WebView?**

**A.** Native maps give 60fps gestures, offline tiles and platform integration.

**Q5. Is `requireNativeComponent` still used?**

**A.** It is the legacy approach; works through interop but new code should use Codegen spec.

## [178. Codegen](../09-advanced/178-codegen.md)

**Q. Tricky interview question**

**Q: You add a new method to the spec, build succeeds on iOS but fails on Android. Why is that actually good?**

**A.** Codegen generated an abstract method in the Java base class; the Android implementation does not override it yet, so the compiler fails. That is the whole point: the spec forces both platforms to implement every method, catching missing code at build time instead of runtime.

**Q1. What does Codegen consume and produce?**

**A.** Consumes typed spec files; produces native interfaces, C++ props/events and module glue.

**Q2. Where is it configured?**

**A.** `codegenConfig` in `package.json`.

**Q3. What does `type` accept?**

**A.** `modules`, `components`, or `all`.

**Q4. When does it run?**

**A.** During native builds (Gradle / `pod install`) when New Architecture is on.

**Q5. Does Codegen need Flow or TypeScript?**

**A.** Either; both are supported spec languages.

## [179. C++ in React Native](../09-advanced/179-cpp-in-react-native.md)

**Q. Tricky interview question**

**Q: Your C++ function works on iOS but crashes on Android with `UnsatisfiedLinkError`. What happened?**

**A.** The shared library (`.so`) was not built or loaded: missing `CMakeLists.txt` entry, wrong library name in `System.loadLibrary`, or unsupported ABI. iOS statically links so it does not need that step.

**Q1. Why use C++ in RN?**

**A.** Shared performance-critical logic across platforms, reuse of existing libs.

**Q2. What parts of RN itself are C++?**

**A.** Hermes, JSI, Yoga, Fabric core, and TurboModule infrastructure.

**Q3. C++ TurboModule vs platform TurboModule?**

**A.** C++ one is written once and shared; platform one is separate Kotlin/Swift code per OS.

**Q4. How to avoid blocking JS?**

**A.** Offload to a thread and return a Promise using `CallInvoker`.

**Q5. Biggest risk of C++?**

**A.** Memory safety bugs crash the whole app (no JS try/catch protects against segfaults).

## [180. React Native for Web](../09-advanced/180-react-native-for-web.md)

**Q. Tricky interview question**

**Q: `<Text>` on web wraps in a `<div>`, and `View` inside `Text` breaks layout. Why do text styles not inherit like CSS?**

**A.** RN style inheritance is limited: only nested `Text` inherits text styles from parent `Text`, not from `View`. RNW follows RN semantics (flexbox default `display:flex`, `position: relative`, no CSS cascade), so styling must be explicit; that keeps behaviour same on all platforms.

**Q1. How does RNW render `View`?**

**A.** As a `div` with default flex styles (`display:flex; flex-direction:column`).

**Q2. How do you write web-specific code?**

**A.** `Platform.OS === 'web'`, `Platform.select`, or `.web.js` files.

**Q3. Does AsyncStorage work on web?**

**A.** The community package uses `localStorage` on web.

**Q4. How to handle responsive design?**

**A.** `useWindowDimensions`, media-query libs, or flexible layouts.

**Q5. Can you do SSR?**

**A.** Yes, with Next.js + RNW or Expo Router static/server rendering.

## [181. Monorepo (RN + Web sharing code)](../09-advanced/181-monorepo-rn-web-sharing-code.md)

**Q. Tricky interview question**

**Q: "Invalid hook call" appears only after moving to a monorepo. Code is fine. Why?**

**A.** Two different copies of `react` are loaded (e.g., `apps/mobile/node_modules/react` and root `node_modules/react`), so hooks from one copy run with the renderer of the other. Fix: one version at the root, dedupe with overrides/resolutions, and configure Metro `nodeModulesPaths`/`disableHierarchicalLookup`.

**Q1. What is a workspace?**

**A.** A package manager feature that links local packages together and installs dependencies once.

**Q2. Why Turborepo/Nx?**

**A.** Task orchestration and caching so only changed packages rebuild/test.

**Q3. Metro needs what for monorepos?**

**A.** `watchFolders` for shared packages and resolver paths for hoisted modules (automatic in recent Expo SDKs).

**Q4. How do you share navigation between web and mobile?**

**A.** Use Expo Router (file-based, works on web) or Solito + React Navigation/Next.js.

**Q5. Downsides?**

**A.** Tooling complexity, bigger CI, dependency-hoisting issues, native build config.

## [182. Micro Frontends in RN](../09-advanced/182-micro-frontends-in-rn.md)

**Q. Tricky interview question**

**Q: A remote mini-app uses a new native library (e.g., a new camera SDK). Can you ship it by just deploying the remote bundle?**

**A.** No. Module Federation delivers **JavaScript only**. The native code must be in the host app binary (installed from the store). So you must release a new host build first; after that, remotes can use the library through JS.

**Q1. What is a host and a remote?**

**A.** Host = shell app that loads others; remote = independently built mini-app exposing modules.

**Q2. Why `singleton` shared deps?**

**A.** Two React copies break hooks and context.

**Q3. Alternatives to Module Federation?**

**A.** Monorepo with feature packages, OTA updates (EAS Update/CodePush-style), or native "brownfield" modules.

**Q4. Does Metro support Module Federation?**

**A.** Not natively; Re.Pack (webpack/Rspack) does.

**Q5. Biggest risks?**

**A.** Version compatibility, security of remote URLs, startup latency, harder debugging, store policy.

## [183. Testing in React Native (Jest + RNTL)](../09-advanced/183-testing-jest-rntl.md)

**Q. Tricky interview question**

```jsx
test('x', () => {
  render(<Counter />);
  fireEvent.press(screen.getByText('Increase'));
  fireEvent.press(screen.getByText('Increase'));
  expect(screen.getByText('Count: 2')).toBeTruthy();
});
```
Q: यह pass क्यों होता है जबकि setState async है?

**A.** RNTL का `fireEvent` React के `act()` में wrap होता है। `act` सारे state updates और effects flush करके ही वापस आता है, इसलिए हर press के बाद UI updated है। अगर आप खुद `act` के बाहर state change करेंगे तो "not wrapped in act(...)" warning आएगी। Network/timers वाले async updates के लिए `waitFor/findBy` चाहिए।

**Q1. Jest और RNTL में क्या फर्क है?**

**A.** Jest runner + assertion + mocking है। RNTL React components render करने और user-style queries (getByText, getByRole) देने की library है। दोनों साथ चलते हैं।

**Q2. Enzyme क्यों नहीं use करते?**

**A.** Enzyme maintained नहीं है और React 18+ को support नहीं करता। यह internals (state/instance) test करता था; RNTL behaviour test करता है।

**Q3. Native module को कैसे mock करें?**

**A.** `jest.mock('module-name', () => ({ ... }))` या `jest.setup.js` में (`setupFiles`/`setupFilesAfterEach`). Expo modules के लिए `jest-expo` बहुत से mocks देता है।

**Q4. `getBy`, `queryBy`, `findBy` का फर्क?**

**A.** `getBy` न मिले तो error फेंकता है; `queryBy` null देता है (absence check: `expect(queryByText('x')).toBeNull()`); `findBy` async है और timeout तक wait करता है।

**Q5. Custom hook कैसे test करें?**

**A.** RNTL का `renderHook(() => useCart())`, फिर `result.current` पढ़ो और बदलाव `act(() => result.current.add(item))` में करो।

## [184. E2E Testing (Detox)](../09-advanced/184-e2e-testing-detox.md)

**Q. Tricky interview question**

Detox test locally pass होता है पर CI पर कभी-कभी fail होता है "element not visible"। App में 1 सेकंड वाला `setInterval` polling चल रहा है। क्या कारण हो सकते हैं?

**A.** Detox synchronization बाकी pending timers/network को track करता है। लगातार चलता `setInterval` या loop वाली animation app को "busy" रखती है, तो Detox wait करता रहता है या timeout होता है। CI की slow machine पर यह timing issue ज़्यादा दिखता है। Fix: test build में polling बंद करो/बड़ा interval करो, `withTimeout` बढ़ाओ, और जरूरी हो तो उस step के आसपास `device.disableSynchronization()` फिर `enableSynchronization()`।

**Q1. Detox gray-box क्यों कहलाता है?**

**A.** क्योंकि यह app के अंदर native side से activity (network, timers, animations) monitor करता है, सिर्फ बाहर से UI नहीं देखता।

**Q2. Detox और Appium में फर्क?**

**A.** Appium black-box और cross-language है, ज़्यादा flaky; Detox RN-focused है, auto-synchronization देता है, JS में लिखते हैं।

**Q3. Detox Expo Go में चलेगा?**

**A.** नहीं। Custom native build (dev client/prebuild/EAS Build) चाहिए।

**Q4. E2E tests कितने लिखें?**

**A.** सिर्फ critical journeys (login, checkout, payment); बाकी Jest/RNTL में — E2E महँगे और धीमे हैं।

**Q5. Maestro क्या है?**

**A.** YAML-based mobile E2E tool; setup आसान, Expo/EAS के साथ लोकप्रिय; Detox ज़्यादा JS-control और sync देता है।

## [185. Accessibility in React Native](../09-advanced/185-accessibility.md)

**Q. Tricky interview question**

```jsx
<View accessible accessibilityLabel="Card">
  <Pressable onPress={buy} accessibilityLabel="Buy now"><Text>Buy</Text></Pressable>
</View>
```
Q: Screen reader user "Buy now" button तक पहुँच पाएगा?

**A.** नहीं (आम तौर पर)। parent `accessible` है, तो वह एक single focusable unit बन जाता है और children को screen reader अलग से focus नहीं देता — खासकर iOS पर nested button unreachable हो जाता है। Fix: parent से `accessible` हटाओ, या parent को सिर्फ grouping के लिए रखो और button अलग accessible element रखो, या `accessibilityActions` से parent पर ही action दो।

**Q1. `accessibilityLabel` और `accessibilityHint` का फर्क?**

**A.** Label = element क्या है/नाम; Hint = दबाने पर क्या होगा। Label ज़रूरी है, hint optional।

**Q2. `accessible={true}` क्या करता है?**

**A.** View को screen reader के लिए एक focusable element बनाता है और उसके children को group कर देता है।

**Q3. Dynamic content (toast) की घोषणा कैसे?**

**A.** `AccessibilityInfo.announceForAccessibility(msg)` (दोनों platform) या Android पर `accessibilityLiveRegion`.

**Q4. Large font support कैसे जाँचें?**

**A.** Device settings में font size/Display size बढ़ाओ; text clip न हो; `allowFontScaling` default true रखो; ज़रूरत हो तो `maxFontSizeMultiplier`।

**Q5. Reduce motion कैसे respect करें?**

**A.** `AccessibilityInfo.isReduceMotionEnabled()` / event सुनो और animations हटाओ/छोटी करो (Reanimated में भी `useReducedMotion`).

## [186. Internationalization (i18n) in RN](../09-advanced/186-internationalization-i18n.md)

**Q. Tricky interview question**

```jsx
const { t } = useTranslation();
const label = t('welcome');            // module-level पर नहीं, component के अंदर
i18n.changeLanguage('hi');
console.log(label);
```
Q: `label` में कौन सी भाषा होगी?

**A.** पुरानी भाषा (English)। `t('welcome')` call के समय का string लौटाता है — वह plain string है, reactive नहीं। UI तभी बदलता है जब `useTranslation()` hook वाला component re-render हो और `t` दोबारा call हो। इसलिए `t()` को render के अंदर call करो; module-level constants (जैसे `const TITLE = t('x')`) में भाषा बदलने पर update नहीं होता।

**Q1. i18n और l10n में फर्क?**

**A.** i18n = app को multi-language के लिए तैयार करना (architecture); l10n = किसी specific भाषा/region का actual translation और formatting।

**Q2. Device की भाषा कैसे पता करें?**

**A.** Expo: `expo-localization` का `getLocales()`; CLI: `react-native-localize`। पुराने `Localization.locale` की जगह `getLocales()` use करें (check current docs)।

**Q3. RTL कैसे support करें?**

**A.** Logical style props (start/end), `I18nManager.forceRTL`, और layout बदलने के लिए app restart।

**Q4. भाषा चुनाव persist कैसे?**

**A.** AsyncStorage/MMKV में save करो और startup पर `i18n.init` से पहले पढ़ो।

**Q5. Translation files बड़ी हों तो?**

**A.** Namespaces में बाँटो और lazy load (`i18next-http-backend` या dynamic import); OTA translations के लिए server/Expo Updates।

## [187. TypeScript in React Native](../09-advanced/187-typescript-in-react-native.md)

**Q. Tricky interview question**

```ts
type Status = 'idle' | 'loading' | 'done';
function f(s: Status) {
  switch (s) {
    case 'idle': return 1;
    case 'loading': return 2;
  }
}
const x: number = f('done');
```
Q: क्या compile होगा?

**A.** `strict` में नहीं। `f` का return type `1 | 2 | undefined` infer होता है क्योंकि `'done'` case handle नहीं है (noImplicitReturns/strict के साथ error "not all code paths return a value" भी आ सकता है)। `number` में `undefined` assign नहीं होगा → error। Fix: `default` में `never` exhaustiveness check (`const _x: never = s`) लगाओ ताकि नया status जोड़ने पर compiler बताए।

**Q1. `interface` vs `type`?**

**A.** दोनों object shapes के लिए चलते हैं; `interface` extend/merge होता है, `type` union/intersection/mapped types के लिए बेहतर। Props में कोई भी चलता है, team convention रखो।

**Q2. `unknown` और `any` का फर्क?**

**A.** `any` checks बंद कर देता है; `unknown` use से पहले narrowing माँगता है — सुरक्षित।

**Q3. Navigation को type-safe कैसे करें?**

**A.** `ParamList` type + `NativeStackScreenProps`; या global `declare global { namespace ReactNavigation { interface RootParamList extends RootStackParamList {} } }` (v6/v7 dynamic API)। v7 की static API में auto-infer होता है (check current docs)।

**Q4. TS runtime पर चलता है क्या?**

**A.** नहीं। Babel types हटाता है; सिर्फ JS चलती है। इसलिए API response का runtime validation अलग चाहिए।

**Q5. `Pick`, `Omit`, `Partial` कब?**

**A.** Existing type से नया type: `Omit<User,'password'>` public profile, `Partial<Settings>` update payload।

## [188. React Native + WebView](../09-advanced/188-react-native-webview.md)

**Q. Tricky interview question**

```jsx
<WebView source={{ html: '<h1>Hi</h1>' }} />
```
Q: Android पर text बहुत छोटा दिखता है — क्यों?

**A.** HTML में viewport meta tag नहीं है, इसलिए WebView desktop-width (~980px) मानकर page को scale-down करता है। Fix: `<meta name="viewport" content="width=device-width, initial-scale=1">` जोड़ो (या `scalesPageToFit` — पुराना, अब Android के लिए मुख्यतः viewport meta)। यह web-side का issue है, RN का नहीं।

**Q1. WebView security risks क्या हैं?**

**A.** Untrusted URLs से XSS/phishing, JS bridge abuse, mixed content, cookie leak। Mitigation: HTTPS only, whitelist, `originWhitelist`, bridge में message validate, sensitive tokens URL में न दो।

**Q2. Page और RN में data कैसे भेजें?**

**A.** Page → RN: `window.ReactNativeWebView.postMessage(str)` + `onMessage`. RN → page: `injectJavaScript` या `ref.postMessage` + page में `message` listener।

**Q3. WebView vs `Linking.openURL` vs in-app browser?**

**A.** WebView app के UI में embed, पूरा control, पर risk ज़्यादा। `Linking.openURL` external browser। `expo-web-browser` (Chrome Custom Tabs/SFSafariViewController) secure OAuth/payment के लिए बेहतर।

**Q4. Login cookies कैसे share करें?**

**A.** `sharedCookiesEnabled`, या token को `injectedJavaScriptBeforeContentLoaded` से set; पर token exposure सोचकर।

**Q5. Performance खराब हो तो?**

**A.** Heavy pages avoid, `cacheEnabled`, lazy load, native screens में critical flows बनाओ, WebView को list items में न रखो।

## [189. React Native + Stripe Payments](../09-advanced/189-react-native-stripe-payments.md)

**Q. Tricky interview question**

User ने payment किया, sheet ने success दिया, पर app बंद हो गया (crash) इससे पहले server को बताने का मौका मिला। Order का क्या होगा?

**A.** Webhook की वजह से order फिर भी confirm होगा — Stripe सीधे server को `payment_intent.succeeded` भेजता है, app पर निर्भर नहीं। इसीलिए "client success = paid" नहीं मानते। Edge case: webhook delay — app खुलने पर server से order status poll करो। Webhook handler idempotent रखो क्योंकि Stripe retry कर सकता है।

**Q1. PaymentIntent क्या है?**

**A.** Stripe object जो एक payment का lifecycle track करता है (created → requires_payment_method → processing → succeeded)। Client secret से app उसे confirm करता है।

**Q2. Publishable key और secret key में फर्क?**

**A.** Publishable (pk_) public है, app में; secret (sk_) server पर, charge बनाने की शक्ति।

**Q3. PaymentSheet vs CardField?**

**A.** PaymentSheet पूरा prebuilt flow (card, wallets, saved methods)। CardField सिर्फ card input, UI और confirmPayment खुद संभालना।

**Q4. 3D Secure / SCA कैसे?**

**A.** SDK अपने आप authentication screen दिखाता है; automatic_payment_methods और PaymentIntent से।

**Q5. Subscription के लिए?**

**A.** Server पर Customer + Subscription/ Checkout; app में SetupIntent से card save; Ephemeral key + customerId sheet को दो।

## [190. React Native + Firebase Complete](../09-advanced/190-react-native-firebase-complete.md)

**Q. Tricky interview question**

Firestore में 1 chat room के 10,000 messages हैं। `onSnapshot(collection('messages'))` से हर user सब सुन रहा है। क्या दिक्कत है और fix?

**A.** Listener पहली बार सारे 10,000 docs पढ़ता है — हर doc read = बिल + धीमा startup, और memory भारी। Fix: `orderBy('createdAt','desc'), limit(30)` से सिर्फ latest, पुराने के लिए `startAfter` pagination। हर नया message सिर्फ बदलाव (docChanges) के रूप में आता है (incremental), पूरा dataset दोबारा नहीं। साथ में composite index और Security Rules में query constraints।

**Q1. Firestore vs Realtime Database?**

**A.** Firestore documents/collections, बेहतर queries और scaling, per-read pricing। Realtime DB एक बड़ा JSON tree, बहुत low-latency, सरल पर queries सीमित।

**Q2. Security Rules क्यों ज़रूरी?**

**A.** Client app सीधे DB से बात करता है; rules server-side enforce करते हैं कि कौन क्या पढ़/लिख सकता है। Rules न हों तो कोई भी data चुरा/बदल सकता है।

**Q3. React Native Firebase बनाम Firebase JS SDK?**

**A.** RNFirebase native SDKs use करता है — बेहतर performance, push, Crashlytics, पर dev build चाहिए। JS SDK pure JS, Expo Go में चलता है, पर कई native features नहीं।

**Q4. FCM notification vs data message?**

**A.** Notification message OS खुद दिखाता है (background में); data message app का handler चलाता है (iOS में limited/silent push rules)।

**Q5. Offline support?**

**A.** Firestore में local cache default — offline reads/writes queue होते हैं और online होने पर sync।
