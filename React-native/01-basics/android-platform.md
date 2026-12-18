# What is Android?

**Short interview answer.** Android is a Linux-kernel-based platform for phones, tablets, TVs and other devices. The Android Open Source Project provides the open-source platform, while device makers can ship additional components and customizations. Apps typically use the Android SDK with Kotlin or Java. They can also use native C or C++ components through supported native interfaces. [AOSP architecture](https://source.android.com/docs/core/architecture)

## Explain the architecture from the app to the hardware

| Layer | Responsibility | Example |
| --- | --- | --- |
| Application | Implements screens and app-specific behavior | A measurement app displays a reading |
| Framework and system services | Provide APIs and mediated access to OS facilities | UI, permissions, notifications, media |
| Android Runtime and native libraries | Run managed app code and supply lower-level platform functionality | ART executes Android bytecode. Native libraries support platform and app work |
| Hardware Abstraction Layer | Provides defined interfaces between Android services and vendor hardware implementations | Camera or sensor access |
| Linux kernel and drivers | Manage processes, memory and hardware-facing interfaces | A driver communicates with a device |

This is a conceptual map. Android apps are sandboxed, and some operations require permissions. Activities provide user-facing entry points. Services, broadcast receivers, and content providers serve different roles. An intent can request a component or declare an action. Which APIs are appropriate depends on the product and its device configuration. [AOSP architecture](https://source.android.com/docs/core/architecture)

## Common follow-ups

- **APK vs AAB.** An APK is an installable package. An Android App Bundle is a publishing format. Google Play uses the bundle to generate APKs for supported devices. [Android App Bundle guide](https://developer.android.com/guide/app-bundle)
- **How does React Native fit?** The React Native app is still packaged and launched as an Android app. React Native connects its JavaScript code and UI to native facilities. Platform integration and packaging issues still require Android diagnostics.
- **What if a device feature works in the emulator but fails on the board?** Reproduce on the target with the exact app build. Check permissions and app logs, and confirm the device actually exposes the advertised hardware capability. Separate an app failure from a framework, vendor-service, or hardware failure. On an authorized test device, use Android Studio Logcat or ADB to collect relevant evidence. [Android Debug Bridge](https://developer.android.com/tools/adb)
