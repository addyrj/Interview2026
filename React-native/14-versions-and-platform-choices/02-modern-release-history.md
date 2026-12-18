# React Native Release History · 0.60–0.89

[Folder index](README.md) · [Earlier versions](01-early-release-history.md) · [Upgrade playbook](04-upgrade-playbook.md)

Each row highlights changes to remember and what they affect in an app. Follow the release link for patch details and the full list of breaking changes.

## Autolinking, debugging and Hermes · 2019–2022

| Version | What changed | Why it mattered |
| --- | --- | --- |
| [0.60](https://reactnative.dev/blog/2019/07/03/version-60) | Adopted AndroidX, made CocoaPods the iOS default, and added autolinking for native modules. | Native dependency setup became easier. Existing Android projects and libraries had to migrate together to AndroidX. |
| [0.61](https://reactnative.dev/blog/2019/09/18/version-0.61) | Fast Refresh combined live reloading and hot reloading behavior. | Many edits to function components could appear without losing local state. |
| [0.62](https://reactnative.dev/blog/2020/03/26/version-0.62) | Flipper was configured by default in new projects. | Debug builds gained integrated mobile inspection tools. That default belongs to this era. |
| [0.63](https://reactnative.dev/blog/2020/07/06/version-0.63) | Added `Pressable` and redesigned developer warnings and errors with LogBox. | Interaction states became easier to express and development errors easier to trace. |
| [0.64](https://reactnative.dev/blog/2021/03/12/version-0.64) | Added opt-in Hermes support on iOS. | Teams could evaluate Hermes in both iOS and Android builds. |
| [0.65](https://reactnative.dev/blog/2021/08/17/version-065) | Hermes gained Android `Intl` support and React Native shipped accessibility improvements. | Locale-aware formatting on Hermes improved, and teams could verify more accessibility behavior. |
| [0.66](https://reactnative.dev/blog/2021/10/01/version-066) | Improved support for iOS 15 and Android 12 and removed core Picker components. | Projects had new OS behavior to verify and had to migrate remaining Picker imports. |
| [0.67](https://reactnative.dev/blog/2022/01/19/version-067) | Updated Gradle and Kotlin, removed `DatePickerAndroid`, and kept Hermes 0.9.0. | Upgrade Android build tooling and replace calls to the removed date picker if your app uses it. |
| [0.68](https://reactnative.dev/blog/2022/03/30/version-068) | New Architecture became available as an opt-in in the app template. | Projects could pilot Fabric and TurboModules while checking dependency compatibility. |
| [0.69](https://reactnative.dev/blog/2022/06/21/version-069) | Added React 18 support and bundled a matched Hermes version with React Native. | Engine and framework versions were tested together. Concurrent features depended on the New Architecture. |
| [0.70](https://reactnative.dev/blog/2022/09/05/version-070) | Made Hermes the default engine and added Android New Architecture autolinking. | Custom library configuration and engine assumptions needed a fresh check. |

## TypeScript, Metro and the architecture transition · 2023–2024

| Version | What changed | Why it mattered |
| --- | --- | --- |
| [0.71](https://reactnative.dev/blog/2023/01/12/version-071) | TypeScript became the default app template. React Native shipped built-in types and initial Flexbox gap support. | New apps could use typed public APIs and gap-based spacing directly. |
| [0.72](https://reactnative.dev/blog/2023/06/21/0.72-metro-package-exports-symlinks) | Added beta Metro support for symlinks and package exports. | Workspaces and shared packages had a clearer path to resolving dependencies. |
| [0.73](https://reactnative.dev/blog/2023/12/06/0.73-debugging-improvements-stable-symlinks) | Stabilized Metro symlinks, switched the Android template to Kotlin, and added Android 14 support. | Monorepos had steadier resolution. Existing Java apps could keep their native source during upgrades. |
| [0.74](https://reactnative.dev/blog/2024/04/22/release-0.74) | Shipped Yoga 3.0, batched `onLayout` updates on the New Architecture, and defaulted to Bridgeless when the New Architecture was enabled. | Layout and event timing merited regression testing. The Bridgeless default was conditional on enabling the New Architecture. |
| [0.75](https://reactnative.dev/blog/2024/08/12/release-0.75) | Added percentage support for gap and translation with Yoga 3.1 on the New Architecture and improved the template and init workflow. | Responsive layouts gained options, and tooling changes affected new and upgraded projects. |
| [0.76](https://reactnative.dev/blog/2024/10/23/release-0.76-new-architecture) | Enabled the New Architecture by default, introduced React Native DevTools, and changed template and native build requirements. | Most apps entered the migration path by default. Apps could still opt out on this line. |

## React 19 and the end of the Legacy Architecture runtime · 2025

| Version | What changed | Why it mattered |
| --- | --- | --- |
| [0.77](https://reactnative.dev/blog/2025/01/21/version-0.77) | Added Android 16 KB memory page support, a Swift iOS template, and styling features. | Validate the whole Android binary, including third-party native libraries, on 16 KB devices. Memory page size and Android 16 are separate concepts. |
| [0.78](https://reactnative.dev/blog/2025/02/19/react-native-0.78) | Shipped React 19 and simplified enabling the optional React Compiler. | Check React peer dependencies, tests and component assumptions when upgrading. |
| [0.79](https://reactnative.dev/blog/2025/04/08/react-native-0.79) | Made Metro package exports resolution the default and improved tooling startup. | Audit packages that relied on resolving internal files through unexported paths. |
| [0.80](https://reactnative.dev/blog/2025/06/12/react-native-0.80) | Shipped React 19.1, deprecated deep imports, previewed the Strict TypeScript API, and froze the Legacy Architecture. | Move to public exports and plan to replace dependencies tied to legacy internals. |
| [0.81](https://reactnative.dev/blog/2025/08/12/react-native-0.81) | Supported Android 16, deprecated core `SafeAreaView`, and introduced experimental precompiled iOS builds. | Test edge-to-edge layout and migrate inset handling. This was the last line that could still run the Legacy Architecture. |
| [0.82](https://reactnative.dev/blog/2025/10/08/react-native-0.82) | Ran on the New Architecture exclusively and offered an experimental Hermes V1 path. | An old-architecture flag could no longer restore the old runtime. Test remaining compatible modules through the interop layer. |
| [0.83](https://reactnative.dev/blog/2025/12/10/react-native-0.83) | Shipped React 19.2 and added network and performance tooling to React Native DevTools. | Teams gained more ways to diagnose request and rendering delays with the framework's built-in tools. |

## Current generation · 2026

| Version | What changed | Why it mattered |
| --- | --- | --- |
| [0.84](https://reactnative.dev/blog/2026/02/11/react-native-0.84) | Made Hermes V1 the default, shipped precompiled iOS binaries by default, and continued legacy code removal. | Recheck JS runtime compatibility, native dependencies, and any custom iOS build steps. |
| [0.85](https://reactnative.dev/blog/2026/04/07/react-native-0.85) | Moved the Jest preset to a dedicated package. The Shared Animation Backend became available experimentally starting with 0.85.1. | Animation rollout had an opt-in path. Existing test configuration needed a preset migration. |
| [0.86](https://reactnative.dev/blog/2026/06/11/react-native-0.86) | Improved edge-to-edge behavior on Android 15+ and React Native DevTools. The project repository moved to the React GitHub organization. | Test system-bar insets, keyboard overlap and navigation on representative Android devices. |
| [0.87](https://reactnative.dev/blog/2026/08/11/react-native-0.87) | Made the Strict TypeScript API the default, added experimental Swift Package Manager support, and raised toolchain requirements including AGP 9 and Kotlin 2.0+. | Expect type errors around legacy definitions and build failures if CI still pins older Android tooling. |
| [0.88](https://reactnative.dev/blog/2026/10/19/react-native-0.88) | Defaulted to web-style event dispatch, added variable font support and introduced iOS `SceneDelegate` support. | Retest touch propagation, text rendering and lifecycle-dependent code on both platforms. |
| [0.89](https://reactnative.dev/blog/2026/12/09/react-native-0.89) | Made Swift Package Manager the default for newly generated Community CLI projects on macOS, enabled the Shared Animation Backend by default, and added `structuredClone` and `useAppState()`. | Verify existing module and CI compatibility before switching package managers. Existing CocoaPods projects can keep using CocoaPods. |

## Architecture milestones to remember

| Version | What to say in the interview |
| --- | --- |
| **0.68** | Apps could opt into the New Architecture. |
| **0.74** | Bridgeless became the default for apps using the New Architecture. |
| **0.76** | The New Architecture became the default for React Native apps. |
| **0.82** | The New Architecture became the only runtime option. Old runtime code was cleaned up in later releases. |
| **0.84** | Hermes V1 became the default JavaScript engine. The engine and the architecture describe different parts of the system. |

**हिंदी में।** 0.68 में New Architecture को चुन सकते थे। 0.76 में वह default बनी और 0.82 से वही runtime विकल्प रहा। Hermes JavaScript चलाता है, Fabric rendering संभालता है, और TurboModules native APIs उपलब्ध कराते हैं। [Architecture overview](https://reactnative.dev/architecture/landing-page)
