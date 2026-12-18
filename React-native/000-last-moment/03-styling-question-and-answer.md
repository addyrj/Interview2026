# Styling Q&A

## Important scenario Q&A

**Q. Text clips with large accessibility fonts. What do you test?**

**A.** Use flexible layout and avoid fixed heights around critical labels. Test large font settings on both platforms and verify controls remain reachable.

## [45. Styling in React Native](../03-styling/45-styling-in-react-native.md)

**Q. Tricky interview question**

**Q: `style={[{color:'red'}, {color:'blue'}]}` में कौन सा रंग?**

**A.** **blue**। Array में बाद वाला object पहले को override करता है (right-most wins)। `false`, `null`, `undefined` entries ignore होती हैं, इसीलिए `cond && styles.x` pattern चलता है।

**Q1. RN में styling CSS से कैसे अलग है?**

**A.** JS objects, camelCase, no cascade/inheritance (सिर्फ Text-in-Text), Flexbox default, units नहीं (dp जैसी numbers)।

**Q2. कौन सी units use होती हैं?**

**A.** Unitless density-independent numbers (dp/pt)। Percentage string (`'50%'`) भी चलता है।

**Q3. Inline style बनाम StyleSheet?**

**A.** दोनों चलते हैं; StyleSheet organization और validation (dev में) देता है; आज perf difference बहुत कम है।

**Q4. Dark mode कैसे?**

**A.** `useColorScheme()` + theme object (या context)।

**Q5. Styled-components/NativeWind?**

**A.** Third-party options हैं; NativeWind Tailwind classes देता है (अलग install + config)।

## [46. StyleSheet API](../03-styling/46-stylesheet-api.md)

**Q. Tricky interview question**

**Q: `StyleSheet.create` use न करें, plain object दें तो क्या टूटेगा?**

**A.** कुछ नहीं टूटेगा — plain objects भी चलते हैं। `create` से dev-time validation, autocomplete (TS), और एक जगह organization मिलता है। पुराने RN versions में यह style को numeric ID में बदलकर bridge पर कम data भेजता था; नए architecture में यह फ़र्क ना के बराबर है।

**Q1. `absoluteFill` और `absoluteFillObject` में फर्क?**

**A.** दोनों `position:'absolute'` और top/left/right/bottom 0 हैं; `absoluteFillObject` plain object है जिसे spread कर सकते हैं।

**Q2. `hairlineWidth` क्या है?**

**A.** Platform की सबसे पतली line की width (1 physical pixel)। Dividers के लिए।

**Q3. `flatten` कब?**

**A.** जब style array से एक single object चाहिए (value पढ़ने/merge करने)।

**Q4. `compose` क्या?**

**A.** दो styles को एक style array में जोड़ता है (`null` safe)।

**Q5. Dynamic styles कैसे?**

**A.** Inline override array में, या `makeStyles(theme)` factory + `useMemo`।

## [47. Flexbox in React Native](../03-styling/47-flexbox-in-react-native.md)

**Q. Tricky interview question**

**Q: एक `row` में तीन children हैं, एक में `flex: 1`, बाकी में `width: 100`। flex:1 वाला कितना लेगा?**

**A.** Fixed width children 100+100 = 200 लेंगे; `flex: 1` वाला **बची हुई पूरी जगह** लेगा (screen width − 200)। `flex` positive number का मतलब "बची जगह का proportion" है, इसलिए अकेला flex child सब कुछ ले लेता है।

**Q1. Default flexDirection क्या है?**

**A.** `column` (वेब में `row` है)।

**Q2. `flex: 1` का मतलब?**

**A.** Parent की बची जगह में grow/shrink करो; RN में `flexGrow:1, flexShrink:1, flexBasis:0` जैसा व्यवहार।

**Q3. Center कैसे करें?**

**A.** Parent पर `justifyContent:'center'` और `alignItems:'center'`।

**Q4. `flexWrap`?**

**A.** जगह कम पड़ने पर items अगली line में जाते हैं (default `nowrap`)।

**Q5. `gap` कब से?**

**A.** RN 0.71 से `gap`, `rowGap`, `columnGap` (docs में verify करो)।

## [48. React Native vs CSS Flexbox Differences](../03-styling/48-react-native-vs-css-flexbox-differences.md)

**Q. Tricky interview question**

**Q: Web में `flex: 1` और RN में `flex: 1` बराबर हैं?**

**A.** लगभग, पर RN में `flex: 1` का मतलब positive होने पर `flexGrow:1, flexShrink:1, flexBasis:0` जैसा है; web में `flex: 1` = `1 1 0%`। मुख्य अंतर defaults का है: RN `flexShrink` default 0 और `flexDirection` column है, जबकि web में shrink 1 और direction row है। इसलिए खाली `flex` set किए बिना RN children shrink नहीं होते — text overflow हो सकता है।

**Q1. तीन सबसे बड़े अंतर?**

**A.** Default column; no `display:grid/inline/float`; units नहीं और cascade नहीं।

**Q2. `alignContent` default?**

**A.** RN में `flex-start`, web में `stretch`/`normal`।

**Q3. CSS selectors / media queries?**

**A.** नहीं। `useWindowDimensions`/`Platform` से conditional styles।

**Q4. `position`?**

**A.** Default `relative`; `absolute` supported; `fixed`/`sticky` नहीं (sticky header के लिए `stickyHeaderIndices`)।

**Q5. Percentage का base?**

**A.** Parent का size।

## [49. Dimensions API](../03-styling/49-dimensions-api.md)

**Q. Tricky interview question**

**Q: What is the difference between `Dimensions.get('window')` and `Dimensions.get('screen')` on Android?**

**A.** On Android: `screen` returns the full physical screen size (including the soft navigation bar at the bottom). `window` returns the usable area (excluding the navigation bar). Example: on a Samsung Galaxy S21, `screen.height` = 900dp, `window.height` = 840dp (60dp lost to navigation bar). On iOS: `window` and `screen` are usually the same (iOS handles safe areas differently via `SafeAreaView`). Always use `window` for layout calculations — that's the actual space your app can use. Use `screen` only if you need to know the full physical screen dimensions (unusual).

**Q1. What is the Dimensions API in React Native?**

**A.** `Dimensions` is a utility that returns the device's screen dimensions: `width`, `height`, `scale` (pixel density), and `fontScale` (user's accessibility font size multiplier). Use `Dimensions.get('window')` for usable screen area. It's used for responsive layouts where content size should be proportional to screen size. Note: `Dimensions.get()` gives a snapshot — it doesn't update on orientation change. Use `useWindowDimensions` hook instead for reactive dimensions.

**Q2. What is `useWindowDimensions` and when should you use it?**

**A.** `useWindowDimensions` is a hook that returns the same `{ width, height, scale, fontScale }` as `Dimensions.get('window')` but re-renders the component when the screen dimensions change (orientation change, foldable fold/unfold, window resize). Use it for: responsive grid columns, adaptive layouts, orientation-dependent content. Rule: if your layout changes when the screen rotates, use `useWindowDimensions`. If dimensions are just used once (e.g., in StyleSheet.create outside a component), `Dimensions.get()` is fine.

**Q3. How do you build a responsive grid that adapts to tablet screens?**

**A.** Use `useWindowDimensions` to get width, calculate numColumns based on width threshold (`width >= 768 ? 3 : 2`), calculate itemWidth as `(width - padding * 2 - gap * (numColumns - 1)) / numColumns`, pass both to `FlatList` with `numColumns={numColumns}` and add `key={numColumns}` to the FlatList (forces remount when column count changes). This pattern handles phones (2 columns), tablets (3-4 columns), and landscape mode automatically.

**Q4. What is `scale` and `fontScale` in Dimensions?**

**A.** `scale` is the device pixel ratio (density). On a normal display = 1. On Retina/HDPI = 2 or 3. Meaning: if `scale=3`, a 100-point box is actually 300 physical pixels. React Native uses points (logical pixels), not physical pixels, so you don't need to worry about scale in most cases. `fontScale` is the user's accessibility text size multiplier — if user increased text size to 150%, `fontScale = 1.5`. Important for accessibility: if you hardcode text sizes in StyleSheet, large `fontScale` means text overflows containers.

**Q5. How do you detect if the app is running on a tablet?**

**A.** Common pattern: `const { width } = useWindowDimensions(); const isTablet = width >= 768;`. More reliable: `import { Platform } from 'react-native'; const isIPad = Platform.isPad;` (iOS only). For Android tablets: there's no built-in API — width-based detection is the standard approach. Libraries like `react-native-device-info` provide `isTablet()` that checks physical screen size. For most responsive design, width-based breakpoints are sufficient and work on both platforms.

## [50. useWindowDimensions Hook](../03-styling/50-usewindowdimensions-hook.md)

**Q. Tricky interview question**

```jsx
const { width } = Dimensions.get('window');
export default () => <View style={{ width: width * 0.5 }} />;
```
**Q: Landscape में rotate करने पर चौड़ाई सही क्यों नहीं?**

**A.** `Dimensions.get` module load के समय एक बार चली, इसलिए पुरानी portrait width अटकी है। `useWindowDimensions` component के अंदर इस्तेमाल करो ताकि हर बदलाव पर नई width मिले।

**Q1. `Dimensions` और `useWindowDimensions` में फ़र्क?**

**A.** `Dimensions` static/manual listener; hook अपने आप update और re-render करता है।

**Q2. `window` और `screen` का फ़र्क (Android)?**

**A.** `window` app का दिखने वाला हिस्सा; `screen` पूरी screen (system bars सहित)।

**Q3. क्या यह safe area देता है?**

**A.** नहीं; `react-native-safe-area-context` का `useSafeAreaInsets` इस्तेमाल करो।

**Q4. क्या हर resize पर re-render महँगा है?**

**A.** Rotation/resize कम होता है, पर भारी tree में `useMemo`/`memo` से बचाव करो।

**Q5. `scale` क्या है?**

**A.** Pixel density (जैसे 2, 3)।

## [51. Responsive Design in React Native](../03-styling/51-responsive-design-in-react-native.md)

**Q. Tricky interview question**

```jsx
<View style={{ width: 300, height: 600 }} />
```
**Q: 5-इंच फोन (width 320) और tablet (width 800) पर क्या दिक्कत?**

**A.** छोटे फोन में मार्जिन लगभग खत्म, content कट सकता है; tablet पर 500px खाली जगह। Fixed px नहीं, `%`/flex/`maxWidth` और breakpoints चाहिए। Height भी fixed न रखें (keyboard, font scale, safe area से बदलती है)।

**Q1. RN में media queries क्यों नहीं?**

**A.** RN CSS नहीं चलाता; `useWindowDimensions` + JS conditions से breakpoints बनाते हैं।

**Q2. dp और px?**

**A.** RN के units density-independent (dp जैसे) हैं; `PixelRatio` से असली pixels निकलते हैं।

**Q3. Tablet के लिए अलग layout कैसे?**

**A.** Width breakpoint से अलग component; या `.tablet.js` जैसी custom file strategy।

**Q4. Font size responsive कैसे?**

**A.** `allowFontScaling` रखो + `maxFontSizeMultiplier` सीमा; अनावश्यक scaling libraries सोच-समझकर।

**Q5. Orientation lock?**

**A.** Expo: `app.json` में `"orientation": "portrait"` या `expo-screen-orientation`।

## [52. Platform Specific Styling](../03-styling/52-platform-specific-styling.md)

**Q. Tricky interview question**

```jsx
const s = StyleSheet.create({ box: { ...Platform.select({ ios: { shadowRadius: 5 }, android: { elevation: 5 } }) } });
```
**Q: Web (react-native-web) पर यह क्या देगा?**

**A.** `Platform.select` में `web`/`default` key नहीं है, इसलिए `undefined` मिलता है और spread का कोई असर नहीं होता; shadow नहीं दिखेगी। इसलिए `default: {...}` या `web: {...}` दें।

**Q1. `Platform.OS` की संभावित values?**

**A.** `'ios'`, `'android'` (और web/windows/macos अन्य targets पर)।

**Q2. `Platform.select` और ternary में फ़र्क?**

**A.** select पूरी object चुनता है और `default` देता है; ternary छोटी शर्तों के लिए।

**Q3. `Platform.Version` क्या है?**

**A.** Android में API level (number), iOS में version string।

**Q4. iOS shadow overflow hidden के साथ क्यों नहीं दिखती?**

**A.** Clip होने से shadow कट जाती है; दो nested Views बनाओ।

**Q5. कब अलग files बेहतर?**

**A.** जब logic/UI बहुत अलग हो (Topic 54)।

## [53. Platform.OS + Platform.select](../03-styling/53-platform-os-select.md)

**Q. Tricky interview question**

**Q: Why does `elevation` on Android not clip properly with `borderRadius`? How do you fix it?**

**A.** Android's `elevation` creates a shadow based on the View's shape, but the shadow can "bleed" through child views that have the same or higher elevation. Also, `elevation` doesn't respect `overflow: 'hidden'` — an elevated view can still show its shadow outside a parent with hidden overflow. Fix for shadow clipping: (1) Keep the elevated view and the `borderRadius`/overflow view separate — use a wrapper. (2) Set `elevation` on the outer view and `overflow: 'hidden'` on the inner view at the same z-level. (3) For Android 5+ (Lollipop, API 21+), use `android_ripple={{ color: '#fff3', borderless: false }}` in `Pressable` with the same `borderRadius` as the view for the ripple to respect rounded corners.

**Q1. What is `Platform.OS` and what values can it return?**

**A.** `Platform.OS` is a string from the `Platform` module that identifies the current platform: `'android'` for Android devices, `'ios'` for iPhone/iPad, `'web'` when running in a browser (Expo Web), `'windows'` for Windows apps (React Native for Windows), `'macos'` for macOS apps (React Native for macOS). In most React Native projects, you only deal with `'android'` and `'ios'`.

**Q2. How do you add shadows that work on both Android and iOS?**

**A.** Android uses `elevation` (a single number, Material Design's z-elevation). iOS uses four properties: `shadowColor`, `shadowOffset: {width, height}`, `shadowOpacity`, `shadowRadius`. Solution: `...Platform.select({ ios: { shadowColor: '#000', shadowOffset: {width: 0, height: 2}, shadowOpacity: 0.15, shadowRadius: 4 }, android: { elevation: 4 } })`. Many projects create a `shadow` utility or use a `Card` component that handles this internally.

**Q3. What is the difference between `Platform.OS === 'ios'` and `Platform.isPad`?**

**A.** `Platform.OS === 'ios'` is true for ALL iOS devices — iPhone AND iPad. `Platform.isPad` is true ONLY for iPads. Use `Platform.OS === 'ios'` when behavior should differ from Android in general. Use `Platform.isPad` when behavior should differ for iPads specifically (e.g., showing a sidebar on iPad, using split screen layout). `Platform.isTV` is similar for Apple TV / Android TV. Note: `Platform.isPad` is iOS-specific — it's always `false` on Android.

**Q4. When would you use platform-specific files vs Platform.select?**

**A.** Two approaches: (1) **`Platform.select()`** in code — fine for simple value differences (shadow, font size, padding). (2) **Platform-specific files** (`Button.ios.tsx`, `Button.android.tsx`) — better for large code differences where each platform needs significantly different implementation. Metro automatically picks the right file. Rule: if the platforms share 80%+ of the code, use `Platform.select` inline. If each platform has a unique implementation, use separate files.

**Q5. How do you check the Android API level / iOS version number?**

**A.** `Platform.Version` — but be careful: on Android it returns a number (API level, e.g., 33 for Android 13); on iOS it returns a string (version, e.g., "16.4"). Usage: `Platform.OS === 'android' && Platform.Version >= 31` (API 31+ = Android 12). For iOS: `Platform.OS === 'ios' && parseInt(Platform.Version, 10) >= 16`. Common use case: enabling a feature only on newer OS versions that support a specific API (e.g., Material You dynamic colors on Android 12+).

## [54. Platform Specific Files (.ios.js .android.js)](../03-styling/54-platform-specific-files-ios-android-js.md)

**Q. Tricky interview question**

```
Button.js
Button.ios.js
```
**Q: Android पर `import Button from './Button'` कौन-सी file लोड करेगा?**

**A.** `Button.js`। Android में `.android.js` नहीं है और `.native.js` भी नहीं, तो Metro साधारण `Button.js` पर fallback करता है। iOS पर `Button.ios.js` जीतेगा।

**Q1. Resolution order क्या है?**

**A.** platform (`.ios`/`.android`) → `.native` → default (`.js`)।

**Q2. `.native.js` कब?**

**A.** जब Android + iOS का code एक जैसा हो पर web का अलग।

**Q3. Platform.select vs अलग files?**

**A.** छोटे फ़र्क के लिए select; बड़े logic/UI/imports के फ़र्क के लिए files।

**Q4. Bundle size पर असर?**

**A.** दूसरी platform की file bundle में नहीं जाती, इसलिए बेकार code नहीं रहता।

**Q5. Jest tests में कैसे?**

**A.** jest-expo / react-native preset `defaultPlatform` (आमतौर पर iOS) से चुनता है; ज़रूरत पर `Platform.OS` mock करो।

## [55. Fonts — Custom Fonts Setup](../03-styling/55-fonts-custom-fonts-setup.md)

**Q. Tricky interview question**

```jsx
<Text style={{ fontFamily: 'Poppins-Bold', fontWeight: '900' }}>Hi</Text>
```
**Q: Android पर text अजीब/system font में क्यों दिखता है?**

**A.** Android पर custom `fontFamily` के साथ `fontWeight` देने से RN weight के हिसाब से अलग font variant ढूँढ सकता है, और न मिलने पर system font पर fallback हो सकता है (व्यवहार RN version पर निर्भर)। हल: हर weight की अलग file रखो, उसका नाम `fontFamily` में दो और `fontWeight` हटाओ।

**Q1. Expo में font load कैसे?**

**A.** `expo-font` का `useFonts` (या `Font.loadAsync`) और splash को `preventAutoHideAsync` से रोकना।

**Q2. Build-time और runtime loading का फ़र्क?**

**A.** Config plugin build में font embed करता है (तुरंत उपलब्ध); `useFonts` runtime पर लोड करता है (थोड़ी देर)।

**Q3. Google Fonts आसानी से?**

**A.** `@expo-google-fonts/<font-name>` packages।

**Q4. Font file format?**

**A.** `.ttf` और `.otf` (दोनों OS)।

**Q5. Hindi/देवनागरी के लिए?**

**A.** Noto Sans Devanagari, Hind, Mukta जैसे fonts; Latin-only fonts में Hindi glyph नहीं होते, system fallback आता है।

## [56. Icons — React Native Vector Icons](../03-styling/56-icons-react-native-vector-icons.md)

**Q. Tricky interview question**

**Q: Your icons work in Expo Go but show `?` in the CLI app (or in the production build). Why?**

**A.** Vector icons are **fonts**. In Expo, the font is loaded for you. In a bare/CLI app the `.ttf` must be bundled natively (Info.plist `UIAppFonts` on iOS, gradle font copy on Android). If the native project was not updated (or you only reloaded JS, not rebuilt), the glyph cannot be found and the OS draws a "?" box. Fix: link fonts, `pod install`, rebuild. In Expo with `expo-font` and custom icon fonts, make sure the font is loaded (`useFonts`) **before** rendering.

**Q1. Why use vector icons over PNG images?**

**A.** Scalable without blur, tinted via `color`, small app size (one font for thousands of icons), easy dark-mode support.

**Q2. How do you add a custom icon set (e.g. from IcoMoon/Fontello)?**

**A.** Generate a font + JSON glyph map, then use `createIconSet(glyphMap, 'FontName', 'font.ttf')` (exists in both `@expo/vector-icons` and `react-native-vector-icons`). In Expo load the font with `expo-font`.

**Q3. What is the difference between `@expo/vector-icons` and `react-native-vector-icons`?**

**A.** `@expo/vector-icons` is a wrapper bundled with Expo that handles font loading automatically. `react-native-vector-icons` is the original library needing native font linking in CLI projects.

**Q4. When should you use SVG instead of icon fonts?**

**A.** For multi-colour icons, brand logos, or custom illustrations — use `react-native-svg`. Icon fonts are single-colour only.

**Q5. How do you make an icon accessible?**

**A.** Icon itself is decorative; wrap in `Pressable` with `accessibilityRole="button"` and `accessibilityLabel`, and give a minimum ~44x44 touch area (`hitSlop`/padding).

## [57. Icons — Expo Icons](../03-styling/57-icons-expo-icons.md)

**Q. Tricky interview question**

**Q:** Your icons render as "?" boxes in a release build but work in dev. Why?

**A.** The icon font did not load/bundle. In Expo, `@expo/vector-icons` fonts are loaded asynchronously; if you render before the font is ready (or in a custom-font setup with `useFonts` splash logic), you see empty boxes. Also in bare CLI, forgetting to add fonts to `Info.plist`/gradle gives exactly this. Fix: make sure the font is loaded (`Font.loadAsync` / `useFonts(Ionicons.font)`) before hiding the splash screen, or use the proper native setup in CLI.

**Q1. Why use vector icons instead of PNG images?**

**A.** Vector icons are font glyphs: sharp on every screen density, tiny size, and color/size are just props. PNG needs multiple resolutions and separate files per color.

**Q2. Which package for icons in Expo and in bare CLI?**

**A.** Expo: `@expo/vector-icons`. Bare CLI: `react-native-vector-icons` (needs native font setup).

**Q3. How do you show a filled icon when a tab is selected?**

**A.** In `tabBarIcon: ({ focused, color, size })` switch `name` between `home` and `home-outline` based on `focused`.

**Q4. What if the icon you need is not in any set?**

**A.** Use an SVG with `react-native-svg`, or create a custom icon font with `createIconSet` / IcoMoon. Avoid PNG unless it is multi-color artwork.

**Q5. How do you make icons accessible?**

**A.** Wrap in `Pressable` with `accessibilityRole="button"` and `accessibilityLabel`; decorative icons can be hidden with `accessibilityElementsHidden`/`importantForAccessibility="no"`.

## [58. Shadows (Android vs iOS difference)](../03-styling/58-shadows-android-vs-ios.md)

**Q. Tricky interview question**

**Q:** Your card has `borderRadius: 12`, `overflow: 'hidden'` and iOS shadow props. On iOS the shadow is missing. Why, and fix?

**A.** On iOS, `overflow: 'hidden'` clips everything outside the view's bounds, including its own shadow (the shadow is drawn outside the layer). Fix: split into two Views — outer one with shadow + background + borderRadius, inner one with `overflow: 'hidden'` + same borderRadius. On Android, `elevation` is not clipped this way, so it seems fine there — that's why the bug shows only on iOS.

**Q1. How do you add shadow on Android?**

**A.** Use `elevation`. The `shadow*` props are iOS-only (except `shadowColor` on API 28+).

**Q2. How to write one style that works on both?**

**A.** `Platform.select({ ios: {...shadow props}, android: { elevation } })` or the `boxShadow` prop on RN 0.76+ (New Architecture).

**Q3. Does elevation affect layering?**

**A.** Yes. On Android, higher elevation views draw above lower ones regardless of order, unlike zIndex alone.

**Q4. Why does my shadow not show on iOS?**

**A.** Missing backgroundColor, `shadowOpacity` left at 0 (default), or `overflow: 'hidden'` clipping.

**Q5. Is there a CSS-like shadow in RN?**

**A.** `boxShadow` was added in RN 0.76 and works only with the New Architecture. Check docs for your version.

## [59. Absolute Positioning](../03-styling/59-absolute-positioning.md)

**Q. Tricky interview question**

**Q:** A child has `position:'absolute'` but no `top/left/right/bottom`. Where does it appear?

**A.** At the position it would have had in the normal flow (static position), but it no longer takes space — siblings behave as if it is not there. So it can overlap the next sibling. Setting `top: 0; left: 0` puts it at the parent's corner.

**Q1. What is the default `position` in RN?**

**A.** `relative`. Only `relative` and `absolute` exist (no `fixed`/`sticky` in core RN styles).

**Q2. How to make a view fill its parent completely?**

**A.** `StyleSheet.absoluteFill` (or `absoluteFillObject`) — top/left/right/bottom all 0.

**Q3. Absolute is relative to what?**

**A.** Nearest parent view (every View acts as the reference), not the screen.

**Q4. How to control which overlapping view is on top?**

**A.** `zIndex` (and `elevation` on Android). Otherwise later siblings draw on top.

**Q5. How to create a sticky header in a scroll view?**

**A.** `stickyHeaderIndices` on ScrollView/FlatList, not absolute positioning.

## [60. Dynamic Styling](../03-styling/60-dynamic-styling.md)

**Q. Tricky interview question**

**Q:** `style={[{color:'red'}, {color:'blue'}]}` — what color is the text?

**A.** Blue. Arrays are flattened left to right; later styles override earlier ones. Falsy entries (`false`, `null`, `undefined`) are skipped.

**Q1. How to apply conditional styles?**

**A.** Style array with `&&` or ternary: `[styles.a, cond && styles.b]`.

**Q2. How to detect dark mode?**

**A.** `useColorScheme()` from react-native (returns `'light'`, `'dark'` or null) or `Appearance.addChangeListener`.

**Q3. Difference between `Dimensions.get` and `useWindowDimensions`?**

**A.** `Dimensions.get` is a one-time snapshot; `useWindowDimensions` re-renders when size changes (rotation, foldables).

**Q4. Is inline style slow?**

**A.** Small cost (new object each render). Fine for few dynamic values; keep static styles in `StyleSheet.create`.

**Q5. How to style a pressed button?**

**A.** `Pressable` `style` accepts a function `({ pressed }) => style`.

## [61. Styled Components in React Native](../03-styling/61-styled-components-in-react-native.md)

**Q. Tricky interview question**

**Q:** You wrote `const Box = styled.View` inside a component and the child's state resets on every parent render. Why?

**A.** Each render creates a brand-new component type (`Box` is a new function). React sees a different type, unmounts the old tree and mounts a new one, losing state. Move `styled.*` calls outside the component, to module scope.

**Q1. Does styled-components use real CSS in RN?**

**A.** No. It parses CSS text with `css-to-react-native` into style objects. Unsupported CSS fails or is ignored.

**Q2. How do you theme an app?**

**A.** `<ThemeProvider theme={...}>` at root; read `props.theme` in interpolations.

**Q3. StyleSheet vs styled-components performance?**

**A.** StyleSheet is slightly faster (static objects). styled-components does work at render time; usually fine, but avoid in huge lists with heavy interpolation.

**Q4. How to avoid passing a prop to the underlying view?**

**A.** Use transient props with `$` prefix (v5.1+/v6), e.g. `$active`.

**Q5. Alternatives?**

**A.** NativeWind (Tailwind), Restyle (Shopify), Tamagui, Unistyles, plain StyleSheet.

## [62. NativeWind (Tailwind for RN)](../03-styling/62-nativewind-tailwind-for-rn.md)

**Q. Tricky interview question**

**Q:** `<Text className={`text-${size}`}>` — works in dev for `text-xl` but not for `text-3xl` in release. Why?

**A.** Tailwind scans source text for complete class names. `text-${size}` never appears as a full string, so only classes seen somewhere else get generated. Use a lookup object: `{ sm: 'text-sm', xl: 'text-xl', '3xl': 'text-3xl' }[size]` or add to `safelist`.

**Q1. How does NativeWind work?**

**A.** Tailwind compiles classes at build time (via Metro/Babel); NativeWind turns `className` into style props at runtime with a small runtime.

**Q2. How to enable dark mode?**

**A.** Use `dark:` variants; follows system by default; `useColorScheme` from nativewind to toggle manually (config `darkMode: 'class'` for manual control — check docs).

**Q3. NativeWind vs StyleSheet?**

**A.** NativeWind: faster authoring, design tokens, variants. StyleSheet: no extra dependency, slightly less overhead.

**Q4. How to use className on third-party components?**

**A.** `cssInterop(Component, { className: 'style' })` (v4) maps className to style prop.

**Q5. Does it work on web?**

**A.** Yes with react-native-web / Expo Router web — same classes.

## [Mobile design handoff and UI/UX](../03-styling/mobile-ui-ux-design-handoff.md)

**Q. The designer supplies a screen at only one phone size. What do you do?**

**A.** Identify content priorities, define wrapping and overflow behavior, and agree with the designer on compact and expanded layouts. Test actual dimensions and large text instead of copying absolute coordinates.

**Q. An input disappears behind the keyboard on Android. How do you fix it?**

**A.** Reproduce with the actual window and keyboard configuration. Inspect insets, scroll ownership and focused field layout. Choose keyboard-aware resizing or scrolling and test form submission and focus restoration on both platforms.

**Q. A button appears enabled even though the form is saving. What should the UI do?**

**A.** Display an explicit submitting state, prevent unintended duplicate actions, announce the status accessibly, and expose a retry when the operation fails. The server still enforces idempotency.

**Q. A new OS makes the toolbar overlap the status bar.**

**A.** Inspect system insets and native window configuration under the affected OS. Use the supported safe-area provider, and test portrait, landscape, keyboard and any custom native activity.

**Q. A reviewer reports that a visual error message is inaccessible.**

**A.** Associate the message with the relevant field, announce dynamic errors, move focus when appropriate and test with a screen reader. Ensure color is supported by readable text and meaningful state.

**Q. How do you turn a mockup into a reusable component?**

**A.** Identify the stable visual variants and interaction states, give the component a typed props contract, keep domain-specific fetching in its screen or hook and exercise visual and interaction tests on representative devices.
