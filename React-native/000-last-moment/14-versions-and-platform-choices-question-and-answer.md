# React Native Versions and Platform Choices · Last-Minute Q&A

[Full notes](../14-versions-and-platform-choices/README.md) · [Version history](../14-versions-and-platform-choices/02-modern-release-history.md) · [Platform comparison](../14-versions-and-platform-choices/03-platform-comparison.md)

## What are the key React Native version milestones?

**0.11** shipped Android. **0.59** brought Hooks. **0.60** added autolinking and adopted AndroidX. **0.61** introduced Fast Refresh. **0.70** made Hermes the default. **0.71** made TypeScript the default template. **0.76** defaulted to the New Architecture, **0.82** made it mandatory, and **0.84** made Hermes V1 the default. [Early history](../14-versions-and-platform-choices/01-early-release-history.md) · [Modern history](../14-versions-and-platform-choices/02-modern-release-history.md)

## What is the latest stable version and why does it matter?

As of 15 December 2026, the stable release line is **0.89**. Among its changes are Swift Package Manager by default for new Community CLI projects on macOS and the Shared Animation Backend by default. For your project, check the installed version, the support schedule, and the Expo SDK matrix if applicable. [Release schedule](https://reactnative.dev/releases/overview) · [0.89 announcement](https://reactnative.dev/blog/2026/12/09/react-native-0.89) · [Expo SDK reference](https://docs.expo.dev/versions/latest/)

## How did the New Architecture become mandatory?

**0.68** offered an opt-in. **0.74** enabled Bridgeless by default within the New Architecture. **0.76** defaulted the app to the New Architecture with an opt-out. **0.82** only runs the New Architecture. Check a legacy module's compatibility using the interop layer and replace modules with unsupported behavior. [Migration milestones](../14-versions-and-platform-choices/02-modern-release-history.md#architecture-milestones-to-remember)

## How do Hermes, JSI, Fabric, TurboModules and Codegen fit together?

Hermes runs JavaScript. JSI lets a JavaScript runtime interact with host code. Fabric renders and mounts React Native UI. TurboModules expose platform capabilities. Codegen produces native integration code from typed specs. Long work still needs scheduling, cancellation and ownership decisions. [Architecture responsibilities](../14-versions-and-platform-choices/03-platform-comparison.md#what-each-react-native-architecture-term-means)

## How is React Native different from Android development in Kotlin?

Kotlin is a language used with tools such as Jetpack Compose for native Android development. React Native shares React screens and TypeScript application logic across Android and iOS. A React Native app can call Kotlin for Android-specific capabilities and Swift for iOS-specific capabilities. [Platform comparison](../14-versions-and-platform-choices/03-platform-comparison.md)

## How is Kotlin Multiplatform different from Kotlin with Jetpack Compose?

Kotlin with Jetpack Compose builds Android UI. Kotlin Multiplatform shares selected Kotlin modules across OSs. It lets teams retain separate Android and iOS UI, or share UI through Compose Multiplatform when that fits. [Compose Multiplatform and Jetpack Compose](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-and-jetpack-compose.html)

## How do React Native, Flutter and Capacitor render a screen?

React Native uses React Native host views through Fabric. Flutter draws Flutter widgets using its engine, with platform views for native embeds where needed. A Capacitor app normally serves web UI in a native WebView and uses plugins for native APIs. [Rendering and code sharing](../14-versions-and-platform-choices/03-platform-comparison.md#compare-the-approaches)

## Can an Expo app use a custom Kotlin or Swift module?

Yes. Add custom native code and create a development build that contains it. Verify the production native build separately. Expo Go contains a predefined set of native modules. [Expo native code guide](https://docs.expo.dev/workflow/customizing/)

## When would you choose native Android over React Native?

An Android-only fleet with a vendor SDK and deep platform lifecycle requirements can justify Kotlin and Compose. For a two-platform app with many shared screens, prototype React Native plus a native module for the device path. Compare delivery effort, reconnect reliability and frame time before deciding. [Project selection examples](../14-versions-and-platform-choices/03-platform-comparison.md#how-to-choose-in-a-project-interview)

## A dashboard gets slow while streaming device data. How would you find the bottleneck?

Measure a release build on a representative device. Separate data processing, JavaScript rendering, native UI work and memory pressure. Process the high-rate stream where it fits best, send bounded UI updates, and repeat the measurement. Verify that important alerts still arrive promptly. [React Native performance guide](https://reactnative.dev/docs/performance)

## How would you upgrade an app from an older architecture?

Inventory the native modules and toolchain, diff the project templates, and test the New Architecture in a compatible intermediate release if needed. Verify native dependencies, install over the existing app with its local data, and roll out on both platforms with recovery criteria. [Upgrade playbook](../14-versions-and-platform-choices/04-upgrade-playbook.md)

## What is the difference between Android 16 and 16 KB page support?

Android 16 is an OS release with API level 36. 16 KB is a memory page configuration. React Native 0.77 added support for 16 KB pages, and your packaged third-party native libraries must also be compatible. Check the full release artifact. [React Native 0.77](https://reactnative.dev/blog/2025/01/21/version-0.77) · [Android page size guidance](https://developer.android.com/guide/practices/page-sizes)

## Can you deliver a native dependency change via OTA?

Ship a new native binary for a new native dependency or capability. Publish compatible JS or asset changes to the matching runtime version. Test both old and new binaries against their intended updates. [Expo runtime versions](https://docs.expo.dev/eas-update/runtime-versions/)

## What is a short answer for a five-year interview?

“I would start with the two highest-risk constraints, usually platform integration and performance. For an Android-plus-iOS field app, I would share normal screens with React Native and test the vendor SDK through a small native adapter. I would compare release-build metrics and design the upgrade around native dependency compatibility and a monitored rollout.”

**हिंदी में।** “पहले सबसे कठिन native integration और performance की जाँच करूँगा। दोनों platforms के सामान्य screens React Native में रख सकता हूँ। Device SDK के लिए Kotlin या Swift adapter बनाकर real devices पर verify करूँगा। Upgrade के समय native dependencies, existing user data और rollout metrics देखूँगा।”
