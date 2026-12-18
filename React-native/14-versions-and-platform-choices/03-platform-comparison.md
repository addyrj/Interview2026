# React Native vs Kotlin, Swift, Flutter and Web-Based Apps

[Folder index](README.md) · [Release history](02-modern-release-history.md) · [Interview Q&A](../000-last-moment/14-versions-and-platform-choices-question-and-answer.md)

**Kotlin is a programming language. React Native is a framework.** Compare a React Native app with an Android app built in Kotlin using Jetpack Compose or Android Views, then compare equivalent iOS delivery and maintenance. A React Native app can also use Kotlin for Android-specific implementation. [Jetpack Compose](https://developer.android.com/compose) · [React Native native platform APIs](https://reactnative.dev/docs/native-platform)

## Compare the approaches

| Option | Language and rendering | What you can share | When it fits and what to verify |
| --- | --- | --- | --- |
| **React Native** | TypeScript or JavaScript with React. Fabric renders the React tree and mounts native host views. | Screens, application state, validation, queries, and components where platform behavior aligns. | A React team delivers Android and iOS together. Verify native library compatibility, Android/iOS behavior, and the critical performance path. [Architecture overview](https://reactnative.dev/architecture/landing-page) |
| **Native Android** | Kotlin with Jetpack Compose or Android Views. The code uses Android SDK APIs and platform tooling directly. | Android modules and architecture within Android apps. Sharing with iOS calls for a separate strategy. | An Android-first product with hardware APIs, OEM SDKs, foreground services, or a large native codebase. Verify device variation and lifecycle requirements. [Android developer guides](https://developer.android.com/develop) · [Jetpack Compose](https://developer.android.com/compose) |
| **Native iOS** | Swift with SwiftUI or UIKit. The code uses Apple platform frameworks and Xcode. | Code across Apple platforms where APIs and product behavior align. | An Apple-first app with platform-specific UI, widgets or extensions. Estimate the Android delivery effort separately. [SwiftUI](https://developer.apple.com/documentation/swiftui) · [UIKit](https://developer.apple.com/documentation/uikit) |
| **Flutter** | Dart with the Flutter widget framework and rendering engine. Plugins and platform views integrate native SDKs or views where required. | UI and business logic across target platforms, with platform-specific code for certain integrations. | A product wants consistent custom UI and the team can maintain Dart and platform integrations. Prototype maps, camera, keyboard behavior and accessibility. [Flutter architectural overview](https://docs.flutter.dev/resources/architectural-overview) |
| **Kotlin Multiplatform** | Kotlin shared modules. Android can use Jetpack Compose and iOS can use SwiftUI. Compose Multiplatform is an option for sharing UI as well. | Networking, models, persistence and business logic as designed, with optional shared UI. | Native teams want to share logic and preserve platform ownership. Test Swift interoperability and platform-specific API boundaries. [Kotlin Multiplatform](https://kotlinlang.org/docs/multiplatform/get-started.html) · [Compose Multiplatform and Jetpack Compose](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-and-jetpack-compose.html) |
| **Ionic/Capacitor** | Web UI built with HTML, CSS and JavaScript in a native WebView. Capacitor plugins expose device capabilities. | Existing web screens, styles, and frontend logic. | An existing web app needs mobile distribution and a measured set of native capabilities. Prototype gestures, long lists, offline behavior and plugin flows on real devices. [Capacitor documentation](https://capacitorjs.com/docs) |

**React for the web** targets the browser through React DOM. React Native shares the React mental model and some TypeScript code with web apps. DOM elements, CSS and browser APIs typically need a platform implementation. Expo is a framework and tooling ecosystem on top of React Native. Expo development builds can include custom native code. [React DOM components](https://react.dev/reference/react-dom/components) · [React Native core components](https://reactnative.dev/docs/intro-react-native-components) · [Expo custom native code](https://docs.expo.dev/workflow/customizing/)

## What happens when a screen needs a device reading?

```text
React Native:  React screen -> typed module -> Kotlin/Swift adapter -> device SDK
Native Android: Compose UI  -> Kotlin service/repository          -> device SDK
Flutter:        Dart widget -> plugin/platform channel           -> device SDK
Capacitor:      web screen  -> Capacitor plugin                   -> device SDK
```

With React Native, keep device loading, permission handling and high-volume data processing close to the device SDK when the requirements call for it. Send the JS UI a bounded snapshot, such as the latest reading with timestamp, unit and status. A hybrid app can keep an existing native screen for live capture and use React Native for reviewing and submitting the capture. [React Native native platform APIs](https://reactnative.dev/docs/native-platform) · [Integrating React Native into an existing app](https://reactnative.dev/docs/integration-with-existing-apps)

### What each React Native architecture term means

| Term | Responsibility | Interview implication |
| --- | --- | --- |
| **Hermes** | Runs the app's JavaScript. | Engine changes can affect startup, language features and debugging. |
| **JSI** | C++ interface between JavaScript runtimes and host code. | Can expose host functions and objects. The implementation decides data ownership, conversion and threading. |
| **Fabric** | React Native renderer and mounting path. | Rendering and interaction behavior still depend on the work performed on the relevant threads. |
| **TurboModules** | Native module system for exposing platform capabilities, with typed specs and lazy loading support. | A camera or BLE API can still be asynchronous and can dispatch work on an appropriate native thread. |
| **Codegen** | Generates integration code from supported TypeScript or Flow specs. | Keep generated artifacts and native interfaces aligned with the framework version. |

[New Architecture overview](https://reactnative.dev/architecture/landing-page) · [Threading model](https://reactnative.dev/architecture/threading-model) · [Using Codegen](https://reactnative.dev/docs/the-new-architecture/using-codegen)

## How to choose in a project interview

1. **Start with constraints.** Which OSs and devices matter? Which features require native APIs, long-running work or an OEM SDK? What team skills and release deadlines are fixed?
2. **Prototype the riskiest path.** For a field measurement app, test pairing, reconnect, background transitions, and 20 minutes of live readings on an actual device.
3. **Measure equivalent release builds.** Compare cold start, p95 frame time during the critical interaction, memory, failed reconnects, and time to operate or debug the feature. Record device class and OS version.
4. **Choose the boundary.** Keep ordinary shared screens in React Native when both platforms benefit. Use a native module or screen for device-intensive functionality when that boundary meets the requirements. An Android-only fleet can justify Kotlin and Compose throughout.
5. **Explain the maintenance cost.** Count the shared features and the platform-specific build, test and release work. Two target platforms still need separate device verification. [React Native performance guide](https://reactnative.dev/docs/performance) · [React Native platform-specific code](https://reactnative.dev/docs/platform-specific-code)

**Example interview answer.** “For a field app on both Android and iOS, I would use React Native for the checklist, offline queue and review screens. I would prototype the vendor device SDK first. If its streaming path needs tighter control, a Kotlin and Swift adapter can own the device work and publish bounded updates. I would choose based on reconnect reliability, frame time and maintenance cost.”

**हिंदी में।** Kotlin Android की programming language है और Jetpack Compose उसका UI toolkit है। React Native से Android और iOS के screens और business logic साझा कर सकते हैं। Bluetooth या camera SDK के लिए Kotlin या Swift module जोड़ सकते हैं। Flutter Dart और अपने renderer पर चलता है। Kotlin Multiplatform में logic साझा करके platform की UI रख सकते हैं, या Compose Multiplatform से UI भी साझा कर सकते हैं। पहले सबसे कठिन feature का prototype बनाकर real devices पर तुलना करें।
