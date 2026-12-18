# React Native Upgrade Playbook

[Folder index](README.md) · [Version history](02-modern-release-history.md) · [Interview Q&A](../000-last-moment/14-versions-and-platform-choices-question-and-answer.md)

## 1. Capture the starting point

Record the installed React Native, React and Expo SDK versions, lockfiles, architecture flags where applicable, and native binary version. Inventory Node, Xcode, JDK, Gradle, Android Gradle Plugin, Kotlin, Android SDK and NDK, and the iOS dependency manager used by your app. List critical libraries for camera, notifications, payments, storage and navigation. Build and run the current app on real Android and iOS devices before upgrading. [React Native upgrade guide](https://reactnative.dev/docs/upgrading)

## 2. Pick a supported target and compatibility path

| Situation | Action |
| --- | --- |
| Expo app | Use the target SDK's matching React Native and React versions. Upgrade one Expo SDK at a time as advised, align dependencies with `npx expo install --fix`, and run `npx expo-doctor`. Rebuild the development and release binaries when native code or dependencies change. [Expo SDK upgrade guide](https://docs.expo.dev/workflow/upgrading-expo-sdk-walkthrough/) |
| Community CLI app | Read each relevant release's breaking changes. Compare the source and target templates in [Upgrade Helper](https://react-native-community.github.io/upgrade-helper/). Apply changes with your own signing, flavors, app extensions and existing native initialization in mind. [React Native upgrade guide](https://reactnative.dev/docs/upgrading) |
| Legacy Architecture app | Use an intermediate version such as 0.81 when you need to validate New Architecture compatibility separately. Confirm each critical module in a New Architecture release build before moving to 0.82 or later. [React Native 0.82 migration guidance](https://reactnative.dev/blog/2025/10/08/react-native-0.82) |
| Moving an iOS project to SwiftPM | Check whether each native dependency supports the intended integration. React Native 0.89 defaults new Community CLI projects to SwiftPM on macOS. Validate any migration of an existing CocoaPods app as its own change. [React Native 0.89 release](https://reactnative.dev/blog/2026/12/09/react-native-0.89) |

## 3. Test release behavior at three levels

- **Build and install.** Build clean release artifacts on CI, install them on both platforms, and start the app with bundled JavaScript. Check Hermes and native crash symbolication.
- **Upgrade with existing data.** Install the prior release, create representative offline data, sign in, and then install the new binary over it. Test database migrations, auth persistence, the unsent queue, permissions, and resume after background.
- **Exercise the OS boundaries.** Verify notifications, deep links after a cold start, camera or Bluetooth permissions, insets, keyboard behavior, accessibility, and process recreation. Verify the actual native libraries on supported Android ABIs and device configurations. [React Native testing overview](https://reactnative.dev/docs/testing-overview) · [Android 16 KB page size guidance](https://developer.android.com/guide/practices/page-sizes)

## 4. Roll out and define recovery

Compare crash-free sessions, startup p95, and success rates for the critical flows with a recent baseline by platform and app version. Release to an internal group first, then expand a monitored rollout. Define a stop condition based on traffic and the team's baseline. If a native regression reaches users, halt the rollout and prepare a corrected native binary. Plan for users who already installed the affected release. [Google Play staged rollouts](https://support.google.com/googleplay/android-developer/answer/6346149) · [Apple phased releases](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases/)

An OTA update can change JavaScript and assets within a compatible native runtime. A newly added native API, manifest permission or native library needs a matching binary. For EAS Update, set and verify a runtime version policy so old binaries only receive updates their installed native code can load. [Expo runtime version policy](https://docs.expo.dev/eas-update/runtime-versions/)

## Scenario answers for a senior interview

### Android works in debug and crashes from the store build

Reproduce with a release artifact and matching ABI, collect a symbolicated stack, and verify whether the issue occurs during native startup, module loading or JavaScript execution. Inspect the failing dependency, shrinker behavior, and binary packaging based on the stack. Run the same critical path using the fixed release artifact before expanding the rollout.

### A camera package breaks during an upgrade from 0.76 to 0.89

Check the package's actual support for the target, including New Architecture, codegen and the iOS dependency manager. Reproduce permission, preview, capture, and background/resume in a small release build. Test a compatible library release or replacement and document the fallback for affected screens.

### JavaScript calls a native method that some installed apps lack

Check the app build, runtime version and update ID for each report. Pause delivery of the incompatible update. Publish a correction for the affected runtime where appropriate, and distribute a new signed binary for the native capability. Replay both the old and new binary histories before resuming rollout.

**हिंदी में।** Upgrade से पहले versions और native dependencies की सूची बनाएँ। नए और पुराने binary पर login, local data migration, notifications और device features जाँचें। Release पहले छोटे समूह में दें। JavaScript का OTA update उसी native runtime को दें जिसमें उसकी ज़रूरी capabilities मौजूद हों।
