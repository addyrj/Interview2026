# React Native Versions and Platform Choices

React Native **0.89** is the latest stable release line as of **15 December 2026**. The npm `latest` tag points to **0.89.0** at this snapshot. Check support status and available patches before planning an upgrade. [Official release schedule](https://reactnative.dev/releases/overview) · [npm latest metadata](https://registry.npmjs.org/react-native/latest)

| Read | Use it for |
| --- | --- |
| [Early release history, 2015–2019](01-early-release-history.md) | The iOS launch, Android support, early components and tooling, and the releases up to 0.59 |
| [Release history, 0.60–0.89](02-modern-release-history.md) | What changed in each release line, from autolinking to the New Architecture and current tooling |
| [React Native vs Kotlin, Swift, Flutter, and other options](03-platform-comparison.md) | Rendering, code sharing, native APIs, performance, and technology selection |
| [Upgrading an existing app](04-upgrade-playbook.md) | Version compatibility, native dependencies, release testing, and rollback |
| [Last-minute interview Q&A](../000-last-moment/14-versions-and-platform-choices-question-and-answer.md) | A quick revision of version milestones and senior decision questions |

**हिंदी में।** पहले release history में समझें कि कौन-सा बदलाव किस version में आया। फिर Kotlin, Swift और Flutter के साथ तुलना पढ़ें। Interview में किसी एक project का उदाहरण देकर बताएँ कि आपने platform कैसे चुना, उसके trade-offs क्या थे और upgrade को कैसे verify करेंगे।

### Which version are you talking about?

- **React Native** is the mobile framework. In `0.89.0`, `0.89` is the release line and the final `0` is the patch number. React Native still ships `0.x` lines, so read the breaking-change notes for every minor upgrade. [Versioning policy](https://reactnative.dev/releases/versioning-policy)
- **React** supplies the component model and has a separate version. Use the compatible React version specified by the React Native release's peer dependencies. [React Native package metadata](https://registry.npmjs.org/react-native/latest)
- **Expo SDK** coordinates React Native, React and native libraries as a compatible set. Check the Expo SDK matrix for your project's actual versions. [Expo SDK reference](https://docs.expo.dev/versions/latest/)
- **Android/iOS versions** determine which devices the app supports and which platform behavior you must test. Check the template and actual build settings for the release you ship. [React Native upgrade guide](https://reactnative.dev/docs/upgrading)

Full patch notes and release candidates are available from the [official release tags](https://github.com/react/react-native/releases) and the [versioned documentation index](https://reactnative.dev/versions).
