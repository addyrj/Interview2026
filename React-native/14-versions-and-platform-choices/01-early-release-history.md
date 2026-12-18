# Early React Native Release History · 0.1–0.59

[Folder index](README.md) · [Versions 0.60 onward](02-modern-release-history.md)

React Native launched publicly for iOS in March 2015. Android arrived in September 2015, and the early releases added core mobile components, improved the developer workflow, and reduced the amount of functionality maintained in core. [Public launch](https://reactnative.dev/blog/2015/03/26/react-native-bringing-modern-web-techniques-to-mobile) · [Android launch](https://reactnative.dev/blog/2015/09/14/react-native-for-android)

Each row represents a minor release line. A dash marks a historical entry whose enhancement summary could not be verified from the available notes. The archive and changelogs provide the release references and patch-level detail that is available. [React Native Archive](https://archive.reactnative.dev/versions) · [React Native 0.5x changelog](https://github.com/react/react-native/blob/main/CHANGELOG-0.5x.md)

## The first releases

| Version | Selected change or release detail | Source |
| --- | --- | --- |
| 0.1 | Public iOS release with React components and native mobile views. | [Launch announcement](https://reactnative.dev/blog/2015/03/26/react-native-bringing-modern-web-techniques-to-mobile) · [Early release log](https://gist.github.com/chirag04/f16d22b2fae3188dd931) |
| 0.2 | Early setup and packaging fixes, including an asset-root fix in 0.2.1. | [Early release log](https://gist.github.com/chirag04/f16d22b2fae3188dd931) |
| 0.3 | The 0.3.x notes show fixes around images, touchable text, and sample app behavior. | [Early release log](https://gist.github.com/chirag04/f16d22b2fae3188dd931) |
| 0.4 | Fixed issues around navigation, project creation, and developer tooling in the 0.4.x line. | [Early release log](https://gist.github.com/chirag04/f16d22b2fae3188dd931) |
| 0.5 | — | [Archive index](https://archive.reactnative.dev/versions) |
| 0.6 | — | [Archive index](https://archive.reactnative.dev/versions) |
| 0.7 | — | [Archive index](https://archive.reactnative.dev/versions) |
| 0.8 | Introduced the Animated library and moved the development tooling to io.js for this release. | [0.8.0 notes](https://github.com/react/react-native/releases/tag/v0.8.0) |
| 0.9 | — | [Archive index](https://archive.reactnative.dev/versions) |
| 0.10 | Fixed a flex layout case that could peg CPU usage. | [0.10.0 notes](https://github.com/react/react-native/releases/tag/v0.10.0) |
| 0.11 | Shipped the initial Android implementation and supported Node 4. | [0.11.0 notes](https://github.com/react/react-native/releases/tag/v0.11.0) |
| 0.12 | The release links to the 0.11-to-0.12 commit history for individual changes. | [0.12.0 notes](https://github.com/react/react-native/releases/tag/v0.12.0) |
| 0.13 | Centralized distribution through npm while retaining a Podspec for native integration. | [0.13.0 notes](https://github.com/react/react-native/releases/tag/v0.13.0) |
| 0.14 | The 0.14.2 patch fixed loading the Node Version Manager setup script. | [0.14.2 notes](https://github.com/react/react-native/releases/tag/v0.14.2) |
| 0.15 | Added Android geolocation and exposed Android intents for opening other apps. iOS builds moved to Xcode 7. | [0.15.0 notes](https://github.com/react/react-native/releases/tag/v0.15.0) |
| 0.16 | Added early Android pull-to-refresh and view shadows, plus Babel improvements. | [0.16.0 notes](https://github.com/react/react-native/releases/tag/v0.16.0) |
| 0.17 | Added Android WebView and a cross-platform Alert API. | [0.17.0 notes](https://github.com/react/react-native/releases/tag/v0.17.0) |
| 0.18 | Adopted the npm React package and improved ListView layout and content-size callbacks. | [0.18.0 notes](https://github.com/react/react-native/releases/tag/v0.18.0) |
| 0.19 | Added a ListView `scrollTo` method and a map option for following the user's location. | [0.19.0 notes](https://github.com/react/react-native/releases/tag/v0.19.0) |

## Core APIs, layouts and development workflow

| Version | Selected change or release detail | Source |
| --- | --- | --- |
| 0.20 | Added WebSocket connection options and ETag handling in the packager. | [0.20.0 notes](https://github.com/react/react-native/releases/tag/v0.20.0) |
| 0.21 | Distributed Android binaries through npm and added early NavigationExperimental. | [0.21.0 notes](https://github.com/react/react-native/releases/tag/v0.21.0) |
| 0.22 | Allowed a custom ScrollView implementation in ListView. | [0.22.0 notes](https://github.com/react/react-native/releases/tag/v0.22.0) |
| 0.23 | Added Android Modal support and expanded performance instrumentation. | [0.23.0 notes](https://github.com/react/react-native/releases/tag/v0.23.0) |
| 0.24 | Fixed event coalescing for iOS touches and scrolling. | [0.24.0 notes](https://github.com/react/react-native/releases/tag/v0.24.0) |
| 0.25 | Deprecated obtaining React APIs through React Native before 0.26 required the separate React import. | [0.25.0 tag](https://github.com/react/react-native/releases/tag/v0.25.0) · [0.26.0 migration notes](https://github.com/react/react-native/releases/tag/v0.26.0) |
| 0.26 | Required importing React APIs from the `react` package. | [0.26.0 notes](https://github.com/react/react-native/releases/tag/v0.26.0) |
| 0.27 | Removed the deprecated NavigationLegacyNavigator. | [0.27.0 notes](https://github.com/react/react-native/releases/tag/v0.27.0) |
| 0.28 | Removed old Android pull-to-refresh APIs and revised some Flexbox behavior. | [0.28.0 notes](https://github.com/react/react-native/releases/tag/v0.28.0) |
| 0.29 | Removed the old `password` TextInput prop in favor of `secureTextEntry`. | [0.29.0 notes](https://github.com/react/react-native/releases/tag/v0.29.0) |
| 0.30 | Changed Android Activity event handling and moved NavigationExperimental toward the transitioner API. | [0.30.0 notes](https://github.com/react/react-native/releases/tag/v0.30.0) |
| 0.31 | Fixed issues in the swipeable list data source and task cancellation. | [0.31.0 notes](https://github.com/react/react-native/releases/tag/v0.31.0) |
| 0.32 | Updated to React 15.3 and revised the NavigationExperimental header API. | [0.32.0 notes](https://github.com/react/react-native/releases/tag/v0.32.0) |
| 0.33 | Passed the Activity to the Android `onActivityResult` listener. | [0.33.0 notes](https://github.com/react/react-native/releases/tag/v0.33.0) |
| 0.34 | Fixed a MessageQueue memory leak and layout issues with absolutely positioned children. | [0.34.0 notes](https://github.com/react/react-native/releases/tag/v0.34.0) |
| 0.35 | — | [Archive index](https://archive.reactnative.dev/versions) |
| 0.36 | Introduced Headless JS on Android and a Keyboard API. | [0.36 announcement](https://reactnative.dev/blog/2016/10/25/0.36-headless-js-the-keyboard-api-and-more) |
| 0.37 | Modernized older Clipboard and NetInfo calls to return Promises and fixed Flexbox behavior. | [0.37.0 notes](https://github.com/react/react-native/releases/tag/v0.37.0) |
| 0.38 | — | [Archive index](https://archive.reactnative.dev/versions) |
| 0.39 | The tagged package includes a Jest preset and configuration for testing React Native modules. | [0.39.0 package manifest](https://raw.githubusercontent.com/facebook/react-native/v0.39.0/package.json) |
| 0.40 | Started a monthly release cadence and moved iOS native headers into the React namespace. | [0.40.0 notes](https://github.com/react/react-native/releases/tag/v0.40.0) |
| 0.41 | Introduced experimental Android Nodes UI implementation with more efficient view hierarchy generation. | [0.41.0 notes](https://github.com/react/react-native/releases/tag/v0.41.0) |
| 0.42 | — | [0.42.0 tag](https://github.com/react/react-native/releases/tag/v0.42.0) |
| 0.43 | Introduced the FlatList, SectionList, and VirtualizedList family as a more scalable approach to long lists. | [List component announcement](https://reactnative.dev/blog/2017/03/13/better-list-views) |
| 0.44 | The 0.44.0 package pins a React 16 alpha peer dependency, an important compatibility detail for that line. | [0.44.0 package manifest](https://raw.githubusercontent.com/facebook/react-native/v0.44.0/package.json) |
| 0.45 | — | [0.45.0 tag](https://github.com/react/react-native/releases/tag/v0.45.0) |
| 0.46 | — | [0.46.0 tag](https://github.com/react/react-native/releases/tag/v0.46.0) |
| 0.47 | — | [0.47.0 tag](https://github.com/react/react-native/releases/tag/v0.47.0) |
| 0.48 | The initial release points to its 0.48.4 patch notes. | [0.48.0 tag](https://github.com/react/react-native/releases/tag/v0.48.0) |
| 0.49 | Changed aspect ratio layout behavior and documented the migration for affected layouts. | [0.49.0 notes](https://github.com/react/react-native/releases/tag/v0.49.0) |

## Build stability and a smaller core

| Version | Selected change or release detail | Source |
| --- | --- | --- |
| 0.50 | Removed nested content from the core Image component and directed those layouts to ImageBackground. Metro also changed how it looked up Babel configuration. | [0.50.0 notes](https://github.com/react/react-native/releases/tag/v0.50.0) |
| 0.51 | Added styling options and included rendering fixes. | [0.51.0 notes](https://github.com/react/react-native/releases/tag/v0.51.0) |
| 0.52 | Improved Yoga internals and accessibility label handling. | [0.52.0 notes](https://github.com/react/react-native/releases/tag/v0.52.0) |
| 0.53 | Added CLI port support for iOS and improved Android API parity with ScrollView snapping and TextInput key events. | [0.53.0 notes](https://github.com/react/react-native/releases/tag/v0.53.0) |
| 0.54 | Expanded Blob support, enabled sticky headers for inverted lists, and added `space-evenly` layout support. | [0.54.0 notes](https://github.com/react/react-native/releases/tag/v0.54.0) |
| 0.55 | Moved React Native to the MIT license and added Android TV support. | [0.55.0 changelog](https://github.com/react/react-native/blob/main/CHANGELOG-0.5x.md#v0550) |
| 0.56 | Adopted Babel 7 prerelease tooling and modernized Android build requirements. | [0.56 announcement](https://reactnative.dev/blog/2018/07/04/releasing-react-native-056) |
| 0.57 | Supported stable Babel 7, added `WKWebView` support to iOS WebView, and expanded accessibility APIs. | [0.57.0 changelog](https://github.com/react/react-native/blob/main/CHANGELOG-0.5x.md#v0570) |
| 0.58 | Improved Flow typing and changed how some ScrollView and other component methods were bound. | [0.58.0 notes](https://github.com/react/react-native/releases/tag/v0.58.0) |
| 0.59 | Added React Hooks, updated Android JSC with 64-bit support, and continued the lean-core and CLI separation efforts. | [0.59 announcement](https://reactnative.dev/blog/2019/03/12/releasing-react-native-059) |

**हिंदी में।** शुरुआत iOS से हुई और 0.11 में Android आया। 0.43 में FlatList और SectionList जैसे components आए, और 0.59 में React Hooks मिले। आगे 0.60 में native dependencies के लिए autolinking आया। [0.60 और बाद के बदलाव](02-modern-release-history.md)
