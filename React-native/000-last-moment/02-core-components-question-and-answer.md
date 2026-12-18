# Core Components Q&A

## Important scenario Q&A

**Q. A text input loses its value when the list scrolls it off screen. Where should the draft live?**

**A.** Store needed drafts by stable item ID outside disposable row views. Verify edits survive virtualization and focus returns appropriately.

## [21. View Component](../02-core-components/21-view-component.md)

**Q. Tricky interview question**

```jsx
<View style={{ flexDirection: 'row' }}>
  <View style={{ width: 100, height: 50, backgroundColor: 'red' }} />
  <View style={{ flex: 1, height: 50, backgroundColor: 'blue' }} />
</View>
```
**Q: लाल और नीला box कितनी चौड़ाई लेंगे (screen 360 wide)?**

**A.** लाल 100, नीला बाकी यानी 260। `flex: 1` बचा हुआ जगह भर देता है। (Parent row में है, इसलिए main axis horizontal है।)

**Q1. View और div में क्या फ़र्क?**

**A.** View native view बनता है, default `flexDirection: column`, text सिर्फ `Text` में, CSS नहीं बल्कि StyleSheet objects।

**Q2. View clickable होता है?**

**A.** Plain View नहीं; `onTouchStart` जैसे low-level हैं। `Pressable`/`TouchableOpacity` इस्तेमाल करो।

**Q3. `pointerEvents` क्या करता है?**

**A.** View और उसके children touch events लें या नहीं (`auto`, `none`, `box-none`, `box-only`)।

**Q4. `collapsable={false}` कब चाहिए?**

**A.** Android पर जब layout-only View हटाया जा रहा हो पर आपको उसका native ref चाहिए (जैसे `measure`)।

**Q5. Shadow Android पर कैसे?**

**A.** `elevation` (iOS shadow props Android पर ignore)।

## [22. Text Component](../02-core-components/22-text-component.md)

**Q. Tricky interview question**

```jsx
<Text style={{ color: 'red', fontSize: 20 }}>
  Hello <Text style={{ fontWeight: 'bold' }}>World</Text>
</Text>
```
**Q: "World" का color और size क्या होगा?**

**A.** "World" भी **red और 20 size** का होगा और bold भी। Nested `Text` parent `Text` की style inherit करता है (web के CSS inheritance जैसा) और अपनी style add करता है। लेकिन `<View>` से `<Text>` को कोई style inherit नहीं होती — RN में inheritance सिर्फ Text-के-अंदर-Text में है।

**Q1. RN में `<Text>` क्यों ज़रूरी है?**

**A.** क्योंकि native side पर text के लिए अलग widget (TextView/UILabel) होता है। `View` text render नहीं कर सकता, इसलिए हर string `<Text>` में होनी चाहिए, वरना error आता है।

**Q2. `numberOfLines` और `ellipsizeMode` क्या करते हैं?**

**A.** `numberOfLines={n}` text को n lines तक सीमित करता है। `ellipsizeMode` तय करता है "..." कहाँ लगे: `head`, `middle`, `tail` (default), `clip`। Zomato के restaurant name के लिए `tail` आम है।

**Q3. क्या `Text` के अंदर `View` रख सकते हैं?**

**A.** हाँ, रख सकते हैं (inline view), लेकिन layout/performance की दिक्कत हो सकती है, ख़ासकर Android पर। सामान्यतः nested `Text` ही use करो।

**Q4. Dynamic font size (accessibility) से UI टूटे तो?**

**A.** `allowFontScaling={false}` या `maxFontSizeMultiplier` set करो। Accessibility के लिए fully बंद करना ठीक नहीं, multiplier बेहतर है।

**Q5. `Text` पर press कैसे सुनें?**

**A.** `onPress` / `onLongPress` prop दो। Link जैसे text के लिए सही है; बड़े touch area के लिए `Pressable` बेहतर है।

## [23. Image Component](../02-core-components/23-image-component.md)

**Q. Tricky interview question**

**Q: What is the difference between `resizeMode="cover"` and `resizeMode="contain"`? And what does `overflow: 'hidden'` on the parent do?**

**A.** `cover`: image fills the entire space (like CSS `object-fit: cover` or `background-size: cover`). If the image aspect ratio differs from the container, the image is cropped on the edges that extend beyond the container bounds. `contain`: image fits entirely within the container, showing the full image without cropping. Letterboxing (empty space) appears if aspect ratios don't match. **The gotcha**: resizeMode clips the rendered pixels but the Image component itself doesn't clip its bounds by default. If you have `borderRadius` on the Image and the image extends beyond the border radius curves, you'll see the image peeking outside the rounded corners. Fix: add `overflow: 'hidden'` to the parent `<View>` with the same `borderRadius`. This is a common visual bug in production apps.

**Q1. How do you display a local image vs a network image in React Native?**

**A.** Local: `<Image source={require('./assets/logo.png')} style={{width: 100, height: 100}} />` — Metro bundles the file at build time. Network: `<Image source={{ uri: 'https://...' }} style={{width: 100, height: 100}} />` — loaded at runtime. Critical difference: local images must have static `require()` paths (Metro can't resolve dynamic paths at build time). Both need explicit `width` and `height` — network images especially, as they have no intrinsic size before loading.

**Q2. Why would an Image be invisible even though the source is set correctly?**

**A.** Most common reason: missing `width` and `height`. React Native Image components have no intrinsic size — unlike web browsers that calculate size from image metadata. Without explicit dimensions (via `style={{ width, height }}`), the image renders at 0x0 and is invisible. Fix: set explicit dimensions or use `aspectRatio` with a width. Second reason: `resizeMode="contain"` on an image with wrong aspect ratio in a tiny container — image exists but renders at a tiny size.

**Q3. What is `react-native-fast-image` and why is it used instead of the built-in Image?**

**A.** `react-native-fast-image` wraps Glide (Android) and SDWebImage (iOS) — industry-standard image caching libraries. Advantages: (1) Proper LRU memory + disk cache (same image never re-downloaded in same session). (2) `priority` prop — high-priority images load first (above-fold images). (3) `preload()` to pre-cache images before they're needed. (4) Better placeholder support. The built-in RN Image has basic caching but less control. For apps with many images (Zomato, Myntra), Fast Image significantly improves scroll performance.

**Q4. How do you handle image loading states?**

**A.** Use `onLoadStart`, `onLoad`, `onError` callbacks. Track loading/error state: `onLoadStart` → set loading=true, `onLoad` → set loading=false, `onError` → set error=true (show fallback). Show `<ActivityIndicator>` or a skeleton placeholder while loading. Use `defaultSource` (iOS only) for a static local placeholder. Or use `expo-image` which has built-in `placeholder` and `transition` props for smooth fade-in.

**Q5. What is `aspectRatio` in React Native StyleSheet?**

**A.** `aspectRatio` is a number representing `width / height`. When combined with a flex width (e.g., `width: '100%'`), React Native automatically calculates height to maintain the ratio. `aspectRatio: 16/9` ≈ 1.78 means for every 16 units wide, height is 9 units. Very useful for responsive image display: `style={{ width: '100%', aspectRatio: 16/9 }}` — image is always full-width with 16:9 ratio regardless of screen size. Eliminates the need to calculate height from `Dimensions.get('window').width`.

## [24. ImageBackground Component](../02-core-components/24-imagebackground-component.md)

**Q. Tricky interview question**

**Q: `ImageBackground` और `Image` + `position: 'absolute'` में क्या फ़र्क है? और `<Image>` के अंदर children रखें तो क्या होगा?**

**A.** `ImageBackground` असल में इसी absolute stacking का wrapper है, यानी वही नतीजा, कम code। `<Image>` के अंदर children रखने पर वे **render नहीं होते** (Image children support नहीं करता, पुराने version में warning आता था)। इसलिए overlay content के लिए `ImageBackground` या absolute stacking use करो। `style` container पर लगती है, `imageStyle` image पर — यही अक्सर पूछा जाता है।

**Q1. `style` और `imageStyle` में क्या फ़र्क है?**

**A.** `style` बाहरी container View की है (size, padding, alignment); `imageStyle` अंदर की Image की (borderRadius, opacity, tintColor)।

**Q2. `resizeMode` के options?**

**A.** `cover`, `contain`, `stretch`, `repeat` (iOS only), `center`।

**Q3. Local और remote image में source कैसे अलग है?**

**A.** Local: `source={require('./bg.png')}` (size auto पता)। Remote: `source={{ uri }}` और style में size देना ज़रूरी।

**Q4. Image load error कैसे संभालें?**

**A.** `onError` में state बदलकर fallback source दो; `onLoadEnd` से loader बंद करो।

**Q5. बड़ी लिस्ट में ImageBackground का performance?**

**A.** हर item में बड़ी images memory खाती हैं। सही size की image, `expo-image`/FastImage caching, और `FlatList` virtualization use करो।

## [25. TextInput Component](../02-core-components/25-textinput-component.md)

**Q. Tricky interview question**

**Q: In an OTP input with 4 boxes, the user pastes their full OTP from SMS. How do you handle paste?**

**A.** When user pastes "1234" into the first box, `onChangeText` fires with "1234" (all 4 chars). The standard `maxLength={1}` + `onChangeText` approach only takes the first character. To handle paste: (1) Remove `maxLength={1}`, catch `onChangeText` when text length > 1, distribute characters across boxes: `text.split('').forEach((char, i) => { if (index + i < length) { newOtp[index + i] = char; } })`, then move focus to the last filled box or the first empty box. (2) Alternative: use `onChangeText` on the first box only, treating it as a single hidden input that drives all 4 visible boxes (invisible actual input approach — more complex but handles paste natively).

**Q1. What is the difference between `onChange` and `onChangeText` in TextInput?**

**A.** `onChange` receives the full event object `{ nativeEvent: { text, target, eventCount } }` — similar to web's synthetic event. `onChangeText` receives just the text string directly. In React Native, `onChangeText` is always preferred — it's simpler and the text string is what you need 99% of the time. `onChange` is only needed when you also need `eventCount` (for input synchronization in complex scenarios).

**Q2. How do you programmatically focus a TextInput?**

**A.** Use `ref`: `const inputRef = useRef(null)`. Attach: `<TextInput ref={inputRef} />`. Focus: `inputRef.current?.focus()`. Blur: `inputRef.current?.blur()`. Check focus: `inputRef.current?.isFocused()`. Common use case: OTP input — after filling box 1, auto-focus box 2 by calling `box2Ref.current.focus()`. Also used for: focusing search bar when screen opens, moving focus after form submission failure.

**Q3. How does KeyboardAvoidingView work? When do you use `padding` vs `height`?**

**A.** `KeyboardAvoidingView` adjusts its height or padding when the keyboard appears to keep content above the keyboard. `behavior="padding"` (iOS recommended): adds bottom padding equal to keyboard height — content stays in place, space added below. `behavior="height"` (Android): reduces the component's height — content compresses to fit. `behavior="position"`: moves the component's position. Rule: `Platform.OS === 'ios' ? 'padding' : 'height'` — different behaviors work better on each platform. An alternative: `react-native-keyboard-aware-scroll-view` which handles complex forms better.

**Q4. What keyboard types are available and when do you use each?**

**A.** `default` — standard keyboard. `numeric` — numbers with . and , (for amounts). `number-pad` — numbers only (for OTP, PIN). `decimal-pad` — numbers + decimal point. `phone-pad` — phone keypad layout (India: use for 10-digit numbers). `email-address` — shows @ and .com (for login/signup email fields). `url` — shows / and .com (for URL inputs). `visible-password` — standard but shows typed chars (for custom password confirm field). Always match keyboard type to expected input for better UX.

**Q5. How do you implement a controlled TextInput?**

**A.** Controlled = value is driven by React state. `const [text, setText] = useState('')`. Then: `<TextInput value={text} onChangeText={setText} />`. The `value` prop makes it controlled — the input always shows exactly what's in state. This means you can programmatically change the input (clear it, format it), validate before accepting characters, implement character limits, and format on the fly (e.g., add dashes to phone numbers). Without `value` prop, it's uncontrolled — harder to manipulate.

## [26. ScrollView Component](../02-core-components/26-scrollview-component.md)

**Q. Tricky interview question**

**Q: Why does `<ScrollView style={{ flex: 1 }}>` work but `<ScrollView contentContainerStyle={{ flex: 1 }}>` causes issues?**

**A.** `style` on ScrollView applies to the **outer container** (the scroll viewport). `flex: 1` on the outer container correctly makes the viewport take up available space — this is what you want. `contentContainerStyle` applies to the **inner content wrapper** (the scrollable content). Setting `flex: 1` there tells the content to fill the container — but if content fills the container, there's nothing to scroll! The scroll only works when content is LARGER than the container. Use `contentContainerStyle={{ flexGrow: 1 }}` instead — it expands to fill if content is small, but still allows growing beyond if content is large. Common use case: a screen that should scroll if content is too tall but center content if it's small.

**Q1. When should you use ScrollView vs FlatList?**

**A.** `ScrollView`: renders ALL children immediately. Use for static or small content: settings screens (10-20 items), checkout forms, product detail pages, terms & conditions, onboarding screens. Threshold: typically < 30-50 items. `FlatList`: virtualizes — renders only visible items. Use for any dynamic list that could grow: feed, search results, order history, contacts. Even 50 items in ScrollView can feel heavy on low-end Android phones; FlatList handles 10,000+ items efficiently.

**Q2. What is `contentContainerStyle` vs `style` on ScrollView?**

**A.** `style` — applies to the outer scroll container (the viewport). Controls: the overall size and position of the scrollable area. `contentContainerStyle` — applies to the inner content wrapper. Controls: padding around the content, alignment of children, flexGrow. Common pattern: `style={{ flex: 1 }}` (viewport takes full space) + `contentContainerStyle={{ paddingBottom: 80 }}` (add bottom padding so last item isn't at the very edge).

**Q3. How do you scroll to a specific position programmatically?**

**A.** Use a ref: `const scrollRef = useRef(null)`. Attach: `<ScrollView ref={scrollRef}>`. Then call: `scrollRef.current?.scrollTo({ x: 0, y: 500, animated: true })` to scroll to Y=500. Or `scrollRef.current?.scrollToEnd({ animated: true })` for bottom. For scrolling to a specific child element: use the child's `ref.measure()` callback to get Y position, then `scrollRef.current?.scrollTo({ y: childY })`. Common use case: form validation — scroll to first error field.

**Q4. What is `stickyHeaderIndices` in ScrollView?**

**A.** `stickyHeaderIndices` is an array of child indices whose children "stick" to the top of the ScrollView as you scroll past them. Example: `stickyHeaderIndices={[0, 3, 7]}` — children at index 0, 3, and 7 will stick. As you scroll, when a sticky header would go off-screen, it "sticks" to the top. When the next sticky header reaches the top, it pushes the previous one away. Used in menu screens (Zomato/Swiggy) to show category headers that stick as you scroll through that category's items.

**Q5. How do you dismiss the keyboard when user scrolls?**

**A.** Use `keyboardDismissMode` prop. Options: `'none'` (default — keyboard stays open), `'on-drag'` — keyboard dismisses as soon as user starts scrolling, `'interactive'` (iOS only) — keyboard moves with the scroll gesture, dismissed when scroll is fast enough. Also: `keyboardShouldPersistTaps="handled"` — taps on interactive elements (buttons, links) inside the ScrollView work without first dismissing the keyboard.

## [27. FlatList Component](../02-core-components/27-flatlist-component.md)

**Q. Tricky interview question**

**Q: You have a FlatList where items have `React.memo` applied, but items are still re-rendering when parent state changes that shouldn't affect them. Why?**

**A.** `React.memo` does a shallow comparison of props. Three common culprits: (1) **`renderItem` is an inline arrow function** — new function reference every parent render → memo sees new `onPress` prop → re-renders. Fix: `useCallback`. (2) **Item data contains object references** — `item={{ ...oldItem, extra: 'static' }}` creates new object reference each render even if contents are same. Fix: don't create new objects during render; keep items stable or use a custom comparison function as the second arg to `memo`. (3) **Passing a callback to the item** — `onPress={() => handlePress(item.id)}` is a new function each render. Fix: `useCallback` in parent + pass the stable callback. Always profile with React DevTools (Flipper) to confirm which props changed.

**Q1. What is the difference between FlatList and ScrollView?**

**A.** ScrollView renders **all** children immediately on mount — fine for small, fixed content (< 30 items, forms, settings). FlatList uses **virtualization** — renders only items in the visible viewport plus a buffer (windowSize). For a dynamic list of 100+ items (restaurant feed, product catalog), FlatList is required: ScrollView would render all 100 items upfront causing high memory, slow initial load, and janky scroll.

**Q2. What are the 3 required props for FlatList?**

**A.** (1) `data`: the array of items. (2) `renderItem`: function that receives `{item, index, separators}` and returns a React element. (3) `keyExtractor`: function that returns a unique string key for each item. While `keyExtractor` is technically optional (FlatList falls back to `item.key` or `item.id`), always provide it explicitly to ensure correct behavior when list items reorder.

**Q3. What is `getItemLayout` and when should you NOT use it?**

**A.** `getItemLayout` tells FlatList the height (or width for horizontal lists) of each item without measuring it, enabling instant `scrollToIndex`. Returns `{ length, offset, index }`. **Only use it when all items have the same fixed height** — if heights vary, `getItemLayout` provides wrong offsets and `scrollToIndex` goes to wrong positions. For variable-height lists, omit it (FlatList measures items as they render) and use `scrollToOffset` with manually tracked positions for scroll-to-index behavior.

**Q4. How does `removeClippedSubviews` work?**

**A.** On Android, it detaches items that have scrolled far off-screen from the native view tree (without unmounting the JS component). This reduces GPU rendering work. Most effective on Android with long lists of complex items. On iOS, UICollectionView's native recycling already handles this well, so the prop has less impact. Potential downside: occasional flicker when items scroll back into view on slow devices. Test carefully; sometimes the default without it is smoother.

**Q5. How do you scroll FlatList to a specific item programmatically?**

**A.** Three methods via `ref.current`: (1) `scrollToIndex({ index: 5, animated: true })` — requires `getItemLayout` for variable-height items; (2) `scrollToOffset({ offset: 400, animated: true })` — scroll to pixel offset; (3) `scrollToItem({ item: specificItem, animated: true })` — O(n) search, slower. Most common: use `scrollToOffset` with a pre-calculated position, or `scrollToIndex` if `getItemLayout` is already set. Always wrap in `InteractionManager.runAfterInteractions` if called right after navigation to avoid janky transitions.

## [28. SectionList Component](../02-core-components/28-sectionlist-component.md)

**Q1. What is the data format for SectionList?**

**A.** Array of section objects, each with `title` (string) and `data` (array of items): `[{ title: 'Section A', data: [{...}, {...}] }, { title: 'Section B', data: [...] }]`. The `title` is passed to `renderSectionHeader` via `section.title`. TypeScript: use `SectionListData<ItemType>` for proper typing.

**Q2. How do you make section headers sticky?**

**A.** Set `stickySectionHeadersEnabled={true}` on SectionList. On iOS this is the default; on Android it defaults to `false`. Sticky headers automatically stay visible at the top as you scroll through items in that section. Useful for contacts (A stays visible while scrolling through A names), restaurant menus (category stays visible while browsing dishes).

**Q3. SectionList vs FlatList — when to use which?**

**A.** FlatList: flat, undifferentiated list of items (product feed, search results, timeline). SectionList: items naturally grouped into categories with visible headers (contacts by letter, orders by date, products by category). Don't use FlatList and manually insert header items — SectionList handles sticky headers, section indexing, and the `renderSectionHeader` API properly.

## [29. FlatList vs ScrollView vs SectionList](../02-core-components/29-flatlist-vs-scrollview-vs-sectionlist.md)

**Q. Tricky interview question**

**Q: 10 items की list के लिए FlatList लें या ScrollView? 10,000 के लिए?**

**A.** 10 items जैसे छोटे और fixed content में `ScrollView` सरल और ठीक है (virtualization का overhead नहीं)। 10,000 में `FlatList` (या FlashList) ज़रूरी है, क्योंकि ScrollView सब 10,000 items mount कर देगा। एक catch: FlatList में items fast scroll पर blank दिख सकते हैं (क्योंकि जल्दी render नहीं हुए), जबकि ScrollView में सब पहले से render होने से blank नहीं दिखता। यह trade-off है memory बनाम smoothness।

**Q1. Virtualization क्या है?**

**A.** सिर्फ screen पर (और आस-पास) दिखने वाले items render करना, बाकी को unmount रखना। इससे memory और startup time बचता है।

**Q2. FlatList और SectionList में अंतर?**

**A.** FlatList flat array लेती है (`data`); SectionList `sections` ([{title, data}]) लेती है और section headers/sticky headers देती है।

**Q3. `getItemLayout` कब काम आता है?**

**A.** जब सारे items की height fixed हो। इससे RN को measure नहीं करना पड़ता, `scrollToIndex` तेज़ और सटीक होता है।

**Q4. ScrollView कब बेहतर?**

**A.** छोटा, सीमित content — forms, onboarding, terms page, कुछ cards।

**Q5. FlatList slow हो तो क्या करें?**

**A.** `React.memo`, `useCallback` renderItem, `keyExtractor`, `getItemLayout`, `initialNumToRender`, `windowSize` कम, छोटी images, या FlashList।

## [30. TouchableOpacity](../02-core-components/30-touchableopacity.md)

**Q. Tricky interview question**

```jsx
<TouchableOpacity onPress={() => console.log('A')}>
  <TouchableOpacity onPress={() => console.log('B')}>
    <Text>Tap</Text>
  </TouchableOpacity>
</TouchableOpacity>
```
**Q: Text पर tap करने से क्या print होगा?**

**A.** सिर्फ **B** print होगा। RN का touch responder system सबसे अंदर (deepest) वाले responder को event देता है और वह touch "claim" कर लेता है, parent का `onPress` नहीं चलता (web की तरह bubbling नहीं होती)। Parent को भी चलाना हो तो child के `onPress` में खुद parent function call करो।

**Q1. `activeOpacity` क्या है?**

**A.** दबे हुए state में children की opacity (0 से 1)। Default 0.2।

**Q2. TouchableOpacity बनाम Pressable?**

**A.** Pressable नया और ज़्यादा flexible है (pressed state पर style function, `android_ripple`, `hitSlop`, `pressRetentionOffset`)। RN docs अब Pressable recommend करते हैं; TouchableOpacity maintained है पर simple fade तक सीमित।

**Q3. `disabled` देने पर क्या होता है?**

**A.** onPress नहीं चलता। Visual बदलाव खुद style से करना पड़ता है।

**Q4. Long press कैसे?**

**A.** `onLongPress` और `delayLongPress` (ms)।

**Q5. Android पर ripple चाहिए तो?**

**A.** `TouchableNativeFeedback` या `Pressable` का `android_ripple` prop।

## [31. TouchableHighlight](../02-core-components/31-touchablehighlight.md)

**Q. Tricky interview question**

**Q: TouchableHighlight में child पर `backgroundColor: '#fff'` है, और underlayColor 'red'। दबाने पर red दिखेगा?**

**A.** नहीं (या लगभग नहीं)। Underlay child के **पीछे** दिखता है; opaque child background उसे ढक देता है। सिर्फ child की opacity थोड़ी घटती है जिससे हल्का सा underlay झलकता है। सही तरीका: background रंग wrapper (`style` of TouchableHighlight) पर दो और child पारदर्शी रखो, या `Pressable` से pressed state में style बदलो।

**Q1. TouchableHighlight और TouchableOpacity में अंतर?**

**A.** Opacity सिर्फ children फीके करता है; Highlight पीछे underlay रंग भी दिखाता है और एक ही child लेता है।

**Q2. `underlayColor` क्या है?**

**A.** दबे समय में child के पीछे दिखने वाला रंग।

**Q3. `activeOpacity` default?**

**A.** TouchableHighlight में लगभग 0.85 (TouchableOpacity में 0.2)।

**Q4. इसके callbacks?**

**A.** `onPress`, `onLongPress`, `onShowUnderlay`, `onHideUnderlay`, `onPressIn`, `onPressOut`।

**Q5. इसे Pressable से कैसे बदलें?**

**A.** `<Pressable style={({pressed}) => [base, pressed && {backgroundColor:'#e0e0e0'}]}>`।

## [32. TouchableNativeFeedback](../02-core-components/32-touchablenativefeedback.md)

**Q. Tricky interview question**

**Q: एक ही code base से Android पर ripple और iOS पर fade कैसे दोगे, बिना दो अलग components लिखे?**

**A.** सबसे साफ तरीका `Pressable` है: `android_ripple` सिर्फ Android पर लगता है, और `style={({pressed}) => ...}` से iOS पर opacity बदल सकते हैं। दूसरा तरीका: `const Touchable = Platform.OS === 'android' ? TouchableNativeFeedback : TouchableOpacity;`। `TouchableNativeFeedback` सीधे iOS पर नहीं चलता, यही असल जाल है।

**Q1. `Ripple()` के arguments?**

**A.** `Ripple(color, borderless, rippleRadius?)`। borderless true हो तो view की सीमा से बाहर तक फैलती है।

**Q2. `SelectableBackground` क्या है?**

**A.** Android की default selectable item background (theme के हिसाब से ripple)।

**Q3. `useForeground` क्यों?**

**A.** Ripple child के ऊपर (foreground) draw हो, ताकि image जैसे content पर भी दिखे। `canUseNativeForeground()` से (Android 23+) check करो।

**Q4. iOS पर क्या होगा?**

**A.** यह Android-specific है; iOS पर नहीं चलता — fallback ज़रूरी।

**Q5. इसकी जगह क्या?**

**A.** `Pressable` + `android_ripple`।

## [33. Pressable Component (Modern)](../02-core-components/33-pressable-component.md)

**Q. Tricky interview question**

```jsx
<Pressable onPress={() => console.log('press')}
           onPressIn={() => console.log('in')}
           onPressOut={() => console.log('out')}
           onLongPress={() => console.log('long')}>
```
**Q: Normal short tap पर क्रम क्या होगा? और 1 सेकंड दबाने पर?**

**A.** Short tap: `in → out → press` (RN में onPressOut, onPress से पहले fire होता है)। लंबा दबाने (delayLongPress default 500ms): `in → long → out` — और `onPress` **नहीं** चलता (long press fire होने के बाद)। यह क्रम pressed-state animation और double action bugs के लिए अहम है। (क्रम RN version पर थोड़ा निर्भर हो सकता है — अपनी version पर console से जाँचो।)

**Q1. Pressable बनाम TouchableOpacity?**

**A.** Pressable अधिक flexible है: pressed state, ripple, hitSlop, retention offset। TouchableOpacity सिर्फ fade देता है। Docs में Pressable recommended है।

**Q2. `pressRetentionOffset` क्या है?**

**A.** Press के बाद उँगली view से कितनी दूर खिसक सकती है और फिर भी press active रहे।

**Q3. `android_ripple` के options?**

**A.** `color`, `borderless`, `radius`, `foreground`।

**Q4. `hitSlop` क्यों?**

**A.** छोटे icons का tap area बढ़ाने के लिए (accessibility + UX)।

**Q5. Pressable में style function क्यों?**

**A.** `pressed` बूलियन पाकर dynamic style बनाने के लिए, बिना state manage किए।

## [34. Button Component](../02-core-components/34-button-component.md)

**Q. Tricky interview question**

**Q: `<Button color="red" title="Delete" />` Android और iOS पर कैसा दिखेगा?**

**A.** Android पर **लाल background** वाला button और सफ़ेद text। iOS पर background नहीं होता, **text लाल** रंग का होगा। यानी `color` का मतलब OS पर निर्भर है। इसी वजह से design-consistent UI के लिए production में `Pressable` से custom button बनाते हैं।

**Q1. Button के required props?**

**A.** `title` (string) और `onPress`।

**Q2. Button को style कैसे करें?**

**A.** सीधे नहीं। सिर्फ `color` बदलता है। View से लपेटो या Pressable से अपना component बनाओ।

**Q3. Button disable कैसे?**

**A.** `disabled` prop। Press नहीं चलेगा और look grey होगा।

**Q4. Button कब बजाय Pressable?**

**A.** Quick prototype, internal screens, जहाँ native look चलता हो।

**Q5. Accessibility?**

**A.** Button default button role देता है; `accessibilityLabel` और `accessibilityHint` दे सकते हैं।

## [35. Switch Component](../02-core-components/35-switch-component.md)

**Q. Tricky interview question**

```jsx
const [on, setOn] = useState(false);
<Switch value={on} onValueChange={() => {}} />
```
**Q: User tap करे तो क्या होगा?**

**A.** Switch थोड़ा हिलेगा फिर **वापस off** पर आ जाएगा, क्योंकि यह controlled component है और हमने state नहीं बदली। जो `value` prop है वही सच है। यह controlled input की classic गलती है।

**Q1. Switch controlled क्यों?**

**A.** State एक जगह (React) में रहे इसलिए; UI वही दिखाता है जो `value` बताती है।

**Q2. `onValueChange` और `onChange` में अंतर?**

**A.** `onValueChange(newBool)` सीधे boolean देता है। `onChange` event object देता है।

**Q3. iOS पर off-state background?**

**A.** `ios_backgroundColor` prop।

**Q4. Switch का size बदलना?**

**A.** सीधे नहीं; `style={{ transform: [{ scaleX: 1.2 }, { scaleY: 1.2 }] }}`।

**Q5. Server पर save करते समय कैसे?**

**A.** Optimistic update + fail पर rollback, और save के दौरान `disabled`।

## [36. Slider Component](../02-core-components/36-slider-component.md)

**Q. Tricky interview question**

```jsx
<Slider minimumValue={0} maximumValue={10} step={3} />
```
**Q: कौन-कौन सी values चुनी जा सकती हैं?**

**A.** 0, 3, 6, 9 (step 3 के गुणज)। अधिकतम 10, step का गुणज नहीं है, इसलिए आख़िरी छोर पर 10 मिलेगा या नहीं, यह library/platform version पर निर्भर है (जाँच लो)। सुरक्षित तरीका: range को step का गुणज बनाओ, जैसे 0 से 9।

**Q1. Core `Slider` कहाँ गया?**

**A.** RN 0.60 के आसपास lean core पहल में हटाकर `@react-native-community/slider` में डाला गया।

**Q2. `onValueChange` बनाम `onSlidingComplete`?**

**A.** पहला drag के दौरान बार-बार, दूसरा छोड़ने पर एक बार।

**Q3. Range slider (दो thumbs) चाहिए तो?**

**A.** यह package single thumb देता है; दो thumbs के लिए दूसरी library (जैसे `@ptomasroos/react-native-multi-slider`) या custom Reanimated gesture।

**Q4. Slider controlled है?**

**A.** हाँ, `value` + `onValueChange` से controlled रखा जाता है।

**Q5. Expo Go में चलता है?**

**A.** हाँ, यह Expo Go में शामिल है (`npx expo install` से सही version)।

## [37. ActivityIndicator Component](../02-core-components/37-activityindicator-component.md)

**Q. Tricky interview question**

```jsx
<ActivityIndicator size={60} />
```
**Q: दोनों platform पर क्या होगा?**

**A.** Android पर numeric size काम करता है (60 dp का spinner)। iOS पर numeric size सपोर्ट नहीं है (सिर्फ `small`/`large`), इसलिए cross-platform के लिए `size="large"` और `transform: [{ scale: 1.5 }]` से बड़ा किया जा सकता है।

**Q1. ActivityIndicator कब दिखाएँ?**

**A.** जब काम अनिश्चित समय का हो (API, upload)। निश्चित progress हो तो progress bar।

**Q2. Shimmer/Skeleton vs spinner?**

**A.** Content का आकार पता हो तो skeleton बेहतर UX; अज्ञात हो तो spinner।

**Q3. Button को double-tap से कैसे बचाएँ?**

**A.** Loading में `disabled` + spinner।

**Q4. पूरी screen block कैसे?**

**A.** `Modal` या absolute overlay `View` में ActivityIndicator।

**Q5. रंग कैसे बदलें?**

**A.** `color` prop।

## [38. Modal Component](../02-core-components/38-modal-component.md)

**Q1. When should you use Modal vs navigating to a new screen?**

**A.** Modal when: content is temporary/contextual (confirm delete, filter options, image preview), shouldn't have its own URL/back-button entry, needs to float above current screen. Navigate when: content is a meaningful app destination (product detail, user profile), needs full screen, should be accessible via deep link, or has its own navigation history. Rule: Modal = "overlay on current context"; Screen = "new destination."

**Q2. What is `transparent` prop in Modal?**

**A.** `transparent={true}` makes the Modal's container View have a transparent background — you can see the screen behind. Without it, Modal has a white background covering everything. With it, you can set a semi-transparent backdrop (`backgroundColor: 'rgba(0,0,0,0.5)'`) to create the classic darkened overlay effect. Most modals need `transparent={true}`.

**Q3. How do you make a bottom sheet with Modal?**

**A.** Set `transparent={true}`, `animationType="none"` (custom animation), outer view `justifyContent: 'flex-end'` (pushes content to bottom), inner view with `borderTopLeftRadius + borderTopRightRadius`. For the slide animation, use `Animated.Value` + `useEffect` watching `visible` prop. For production: use `@gorhom/bottom-sheet` which provides drag-to-dismiss, snap points, and smooth JSI-based animation.

## [39. Alert Component](../02-core-components/39-alert-component.md)

**Q. Tricky interview question**

```jsx
Alert.alert('A');
console.log('B');
```
**Q: Output का क्रम क्या होगा?**

**A.** पहले `B` console में आएगा, क्योंकि `Alert.alert` blocking नहीं है; यह dialog दिखाने का अनुरोध भेजकर तुरंत लौट आता है। User के जवाब का इंतज़ार करना हो तो callback या Promise wrapper इस्तेमाल करो।

**Q1. Alert synchronous है?**

**A.** नहीं, यह non-blocking है; result buttons के `onPress` से मिलता है।

**Q2. Alert को custom style (रंग, फ़ॉन्ट) कर सकते हैं?**

**A.** नहीं, native है। Custom look के लिए `Modal` या library।

**Q3. `cancelable` क्या है?**

**A.** Android पर बाहर tap या back से dialog बंद होना।

**Q4. Alert और Toast में फ़र्क?**

**A.** Alert user के जवाब का इंतज़ार करता है; Toast अपने आप गायब होता है और जवाब नहीं माँगता।

**Q5. Await कैसे करें?**

**A.** Promise में लपेटो (ऊपर का `confirm` helper)।

## [40. StatusBar Component](../02-core-components/40-statusbar-component.md)

**Q. Tricky interview question**

```jsx
<StatusBar barStyle="light-content" />
// header सफ़ेद है
```
**Q: Status bar के icons क्यों नहीं दिख रहे?**

**A.** `light-content` का मतलब **सफ़ेद icons** है। सफ़ेद header पर सफ़ेद icons गायब दिखते हैं। नाम "content का रंग" बताता है, background का नहीं। सफ़ेद background पर `dark-content` चाहिए।

**Q1. `light-content` का मतलब?**

**A.** सफ़ेद text/icons (dark background के लिए)।

**Q2. `translucent` क्या है (Android)?**

**A.** Status bar पारदर्शी हो जाती है और app content उसके पीछे तक फैलता है; इसलिए ऊपर padding चाहिए।

**Q3. Expo का `StatusBar` और RN का फ़र्क?**

**A.** `expo-status-bar` में `style` (`light/dark/auto`), RN में `barStyle`; Expo वाला कुछ Android बारीकियाँ सँभालता है।

**Q4. Status bar छुपाना?**

**A.** `<StatusBar hidden />`।

**Q5. Notch/SafeArea से रिश्ता?**

**A.** Status bar की ऊँचाई के लिए `SafeAreaView`/`useSafeAreaInsets` इस्तेमाल करो।

## [41. SafeAreaView Component](../02-core-components/41-safeareaview-component.md)

**Q. Tricky interview question**

**Q: Android emulator पर `SafeAreaView` से header status bar के नीचे नहीं आया, क्यों?**

**A.** RN का built-in `SafeAreaView` सिर्फ iOS के लिए बना है; Android पर वह साधारण `View` है। Android पर status bar की height `StatusBar.currentHeight` से मिलती है, या बेहतर: `react-native-safe-area-context` के insets। Edge-to-edge (Android 15 / नए Expo SDK) में insets और भी ज़रूरी हैं क्योंकि app system bars के पीछे draw होता है — यह behaviour SDK version पर निर्भर है।

**Q1. SafeAreaView क्या करता है?**

**A.** Notch, status bar और home indicator से बचाने के लिए children को safe area insets जितनी padding देता है।

**Q2. Built-in और safe-area-context वाले में क्या फर्क है?**

**A.** Built-in सिर्फ iOS 11+ पर काम करता है और नए RN में deprecated है; safe-area-context दोनों platforms पर काम करता है, `edges` prop और `useSafeAreaInsets` देता है।

**Q3. `edges` prop किसलिए है?**

**A.** बताता है कि किन तरफ (top/bottom/left/right) padding चाहिए, ताकि bottom tab bar के साथ double padding न हो।

**Q4. ScrollView के अंदर safe area कैसे handle करें?**

**A.** `contentInsetAdjustmentBehavior="automatic"` (iOS) या `contentContainerStyle` में insets की padding।

**Q5. Navigation library के साथ SafeAreaView चाहिए?**

**A.** React Navigation के header और tab bar खुद insets handle करते हैं; header छुपाया हो (`headerShown:false`) तभी screen में खुद लगाओ।

## [42. KeyboardAvoidingView](../02-core-components/42-keyboard-avoiding-view.md)

**Q1. What is KeyboardAvoidingView and when is it needed?**

**A.** A component that adjusts its height/padding when the soft keyboard appears, preventing inputs and buttons from being obscured. Needed on: login/signup screens, comment/reply forms, chat message input bars, any form with inputs near the bottom of the screen. On Android, `windowSoftInputMode="adjustResize"` in AndroidManifest.xml often handles it automatically, making KAV optional there.

**Q2. What's the difference between `behavior="padding"` and `behavior="height"`?**

**A.** `padding`: Adds bottom padding to push content up — best for iOS. Content stays same size, just shifts up. `height`: Reduces the view's height so content above the keyboard fits — better for Android. `position`: Uses absolute positioning to shift up. In practice: `Platform.OS === 'ios' ? 'padding' : 'height'` is the standard pattern.

**Q3. What is `keyboardVerticalOffset`?**

**A.** An offset (in pixels) added to the keyboard height for calculation. Use when your KAV is inside a component with a header — set it to the header's height so the calculation is correct. Example: `keyboardVerticalOffset={Platform.OS === 'ios' ? 90 : 0}` for a screen with a 90px header.

## [43. RefreshControl Component](../02-core-components/43-refreshcontrol-component.md)

**Q. Tricky interview question**

**Q: `refreshing` हमेशा `false` रखा और सिर्फ `onRefresh` में API call की — क्या होगा?**

**A.** Component controlled है। Pull करने पर native spinner थोड़ी देर दिख सकता है, पर `refreshing` false होने से React उसे वापस false कर देता है और spinner फौरन गायब हो जाता है, जबकि API चल रही होती है। इसलिए user को feedback नहीं मिलता। Fix: `onRefresh` में पहले `setRefreshing(true)` करो।

**Q1. Pull-to-refresh कैसे लगाते हैं?**

**A.** `RefreshControl` बनाकर `refreshControl` prop में दो (`refreshing` + `onRefresh` ज़रूरी)।

**Q2. FlatList में और आसान तरीका?**

**A.** FlatList पर सीधे `refreshing` और `onRefresh` props दे सकते हो; वह internally RefreshControl बनाता है।

**Q3. Android और iOS का spinner रंग कैसे बदलें?**

**A.** Android: `colors`, `progressBackgroundColor`; iOS: `tintColor`।

**Q4. Pull-to-refresh vs infinite scroll?**

**A.** Refresh = top से fresh data; infinite scroll = `onEndReached` से अगला page। दोनों साथ चलते हैं।

**Q5. Refresh के दौरान duplicate calls कैसे रोकें?**

**A.** `if (refreshing) return;` guard या request cancel (AbortController) use करो।

## [44. VirtualizedList](../02-core-components/44-virtualizedlist.md)

**Q. Tricky interview question**

**Q: 1000 items वाली FlatList में scroll तेज़ करने पर blank white area दिखता है। क्यों?**

**A.** Windowing की वजह से item render JS thread पर होता है; scroll तेज़ हो तो native scroll JS से आगे निकल जाता है और अभी mount न हुए items की जगह blank दिखती है। Fix: `getItemLayout` (fixed height), `windowSize` बढ़ाना, `initialNumToRender` सही रखना, `React.memo`, हल्के rows। इसका trade-off memory बनाम blank area है।

**Q1. VirtualizedList और FlatList में क्या फर्क है?**

**A.** FlatList, VirtualizedList का wrapper है जो plain array मानता है। VirtualizedList में `getItem` / `getItemCount` से किसी भी data structure का use हो सकता है।

**Q2. Windowing क्या है?**

**A.** सिर्फ visible area + उसके आसपास (`windowSize`) के items mount करना, बाकी unmount करके memory बचाना।

**Q3. `getItemLayout` क्यों?**

**A.** Item height पहले पता हो तो measure नहीं करना पड़ता; `scrollToIndex` और fast scroll सही चलते हैं।

**Q4. Nested VirtualizedList क्यों warning देता है?**

**A.** एक ही direction में nested lists का windowing टूट जाता है; सब items render हो जाते हैं।

**Q5. कब FlashList?**

**A.** बहुत बड़ी/complex lists में cell recycling से बेहतर performance चाहिए तो `@shopify/flash-list`।
