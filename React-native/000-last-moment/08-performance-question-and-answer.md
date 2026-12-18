# Performance Q&A

## Start here for a five-year interview

**Q. A list stutters for users. How do you find the cause?**

**A.** Reproduce in a release build on a representative device. Check JS and UI frame times separately, then profile row renders, image work and update frequency. Measure dropped frames and memory after the fix.

**Q. What should you know about the New Architecture?**

**A.** Fabric handles rendering and TurboModules expose native modules through JSI. Explain which layer affects the workload under investigation. React Native 0.82 runs only on the New Architecture. Label older migration behavior by version. [React Native 0.82](https://reactnative.dev/blog/2025/10/08/react-native-0.82)

**Q. How do you replay an offline edit safely?**

**A.** Persist the edit with an operation ID and base version, then replay it after reconnect. Deduplicate on the server and apply a domain-specific conflict rule. Test restart, repeated delivery and two-device conflicts.

## Important scenario Q&A

**Q. Memory grows when users visit image-heavy screens. What do you measure?**

**A.** Observe image cache, decoded sizes and retained screen state on representative devices. Verify memory returns to a stable range after repeated navigation.

## [155. React Native Performance Issues](../08-performance/155-react-native-performance-issues.md)

**Q. Tricky interview question**

"Button दबाने पर 1 सेकंड बाद response आता है, पर FPS monitor में UI thread 60 दिखा रहा है। क्यों?"

**A.** Touch events JS thread पर handle होते हैं। UI thread खाली है पर JS thread किसी भारी loop/re-render में फँसा है, इसलिए JS FPS गिरा हुआ है। Fix: काम को छोटा करो, `InteractionManager`, memoization, या worker/native module में shift करो। (Reanimated worklets animation को UI thread पर चलाते हैं, पर onPress logic फिर भी JS में है।)

**Q1. React Native में 60 FPS का मतलब?**

**A.** हर frame 16.6 ms में बनना चाहिए, JS और UI दोनों threads के लिए।

**Q2. JS FPS और UI FPS का अंतर?**

**A.** JS FPS = React code/state की गति; UI FPS = native drawing की गति। दोनों अलग मापे जाते हैं।

**Q3. सबसे आम कारण क्या हैं?**

**A.** अनावश्यक re-renders, बड़ी lists बिना virtualization, बड़ी images, भारी JS computation, production में logs।

**Q4. Performance कैसे मापते हैं?**

**A.** React DevTools Profiler, Perf Monitor, Hermes sampling profiler, Android Studio Profiler, Xcode Instruments।

**Q5. New Architecture का क्या फ़ायदा?**

**A.** JSI enables native interop and Fabric is the rendering system. React Native 0.82 runs only on the New Architecture. Older React Native and Expo projects had version-specific migration settings.

## [156. FlatList Optimization](../08-performance/156-flatlist-optimization.md)

**Q. Tricky interview question**

**Q: You have a FlatList where items have dynamic heights (comments with different text length). How do you still use `scrollToIndex`?**

**A.** `scrollToIndex` requires `getItemLayout` OR a fallback `viewabilityConfig`. Without `getItemLayout` on variable-height items, React Native must measure each item to calculate the offset — O(n) operation. Solutions: (1) **Approximate heights** — use `getItemLayout` with an average height. Items may be slightly off-position but scrollToIndex works. (2) **`onScrollToIndexFailed`** callback — when scrollToIndex fails, it provides a fallback index you can handle: scroll to approximate position, let items render, then scroll again more precisely. (3) **Flatten to fixed height** — redesign items to have a max height and use `numberOfLines` to truncate long text. (4) **Virtual layout manager** — measure item heights as they render and cache them in a `Map`, build a custom offset table. This is complex but enables exact scrolling.

**Q1. Why is it important to memoize renderItem in FlatList?**

**A.** FlatList's parent component often re-renders (state changes, context updates). Without memoization, `renderItem` is a new function reference on every render. Even if `React.memo` is on the item component, the new function reference means the item sees a new `renderItem` prop — it re-renders. With `useCallback(() => ..., [])`, the function reference is stable. Combined with `React.memo` on the item component, items only re-render when their own data changes.

**Q2. What is `getItemLayout` and when should you use it?**

**A.** `getItemLayout` is an optimization for FlatLists where items have a known, fixed height. It returns `{ length, offset, index }` for any given index without measuring. Benefits: (1) `scrollToIndex`/`scrollToOffset` works instantly — no item measuring needed. (2) Faster initial rendering. (3) Better performance overall. Use ONLY when items have identical heights. If heights vary, skip it or accept approximate values.

**Q3. What is the difference between `windowSize`, `initialNumToRender`, and `maxToRenderPerBatch`?**

**A.** `initialNumToRender`: number of items rendered on the first render (for first screen view). `maxToRenderPerBatch`: number of additional items rendered per batch as user scrolls. `windowSize`: total viewport-height units to keep in memory (5 = 2 above + current + 2 below viewports, roughly). Smaller `windowSize` = less memory, more blank rows on fast scroll. Larger = smoother but uses more memory. Default `windowSize=10` is a good balance for most lists.

**Q4. What is `removeClippedSubviews` and when should you use it?**

**A.** `removeClippedSubviews={true}` (Android) instructs the native layer to unmount views that are outside the visible window. This can reduce memory usage by ~20-40% for large lists with images. However, it can cause flashes (briefly unmounted items re-mounting) and has known bugs with nested FlatLists. Recommended: enable on Android for long lists with images; be cautious with iOS where it can cause issues. Not a substitute for `windowSize` management — use both together.

**Q5. How do you implement infinite scroll (pagination) with FlatList?**

**A.** Use `onEndReached` (fires when scroll position reaches near the end) and `onEndReachedThreshold` (0.5 = trigger when 50% from the bottom — so more data loads before hitting the real end). Pattern: `onEndReached={() => { if (!loading && hasMore) { setPage(p => p + 1); fetchNextPage(); } }}`. Prevent duplicate fetches with a `loading` flag. Show loading indicator in `ListFooterComponent`. Append new items to existing data: `setItems(prev => [...prev, ...newItems])`. Don't reset the whole array (causes full re-render).

## [157. memo, useMemo, useCallback — Performance](../08-performance/157-memo-usememo-performance.md)

**Q. Tricky interview question**

**Q: You have `React.memo` on a component but it keeps re-rendering. Why?**

**A.** The most common cause: **the parent passes an object, array, or function created inline**. `memo` does shallow comparison — `{}` and `{}` are different references even with same content. Solutions: (1) `useCallback` for functions passed as props; (2) `useMemo` for objects/arrays passed as props; (3) lift the object/array outside the component if it's static; (4) move the value into state/ref. Other causes: `useContext` with a frequently-changing context value (component subscribes to whole context), or a custom comparison function returning false unnecessarily.

**Q1. What is the difference between `memo`, `useMemo`, and `useCallback`?**

**A.** `React.memo(Component)` — HOC that memoizes a component, skips re-render if props are shallowly equal. For components. `useMemo(() => expensiveCalc(), [deps])` — memoizes a computed value, recomputes only when deps change. For values. `useCallback(() => fn(), [deps])` — memoizes a function reference, new reference only when deps change. For functions (especially passed as props to memoized children or used as FlatList handlers).

**Q2. When should you NOT use memo/useMemo/useCallback?**

**A.** Don't use them by default — they add overhead (comparison cost). Skip them for: (1) Components that always re-render anyway (their props always change), (2) Simple components where re-render cost < comparison cost, (3) Components that are rarely rendered. Use them only when profiling shows unnecessary re-renders are causing measurable jank. React DevTools (Flipper) and the React Profiler can identify which components are re-rendering unnecessarily.

**Q3. Why must `useCallback` be used with `React.memo` for it to work?**

**A.** `memo` does shallow prop comparison. If parent passes a function `onPress={() => handlePress(id)}`, a new function object is created every render — even if the logic is identical. `memo` sees a new object reference = props changed = re-render. With `useCallback`, the same function reference is returned between renders (unless deps change) — `memo` comparison finds same reference = no re-render. They must be used together; `memo` alone doesn't help if props include unstable function references.

**Q4. What is the stale closure problem with `useCallback`?**

**A.** When `useCallback` has empty deps `[]`, the callback captures the values of all external variables at creation time and never updates. If the callback uses `count` and `count` changes, the callback still sees the old `count`. Fix: (1) Add `count` to deps array (new callback when count changes), or (2) Use functional update pattern `setState(prev => prev + 1)` which doesn't need the current state value.

## [158. useCallback + useMemo in RN](../08-performance/158-usecallback-usememo-in-rn.md)

**Q. Tricky interview question**

```jsx
const [n, setN] = useState(0);
const log = useCallback(() => console.log(n), []);
<Pressable onPress={() => { setN(5); log(); }} />
```
`log()` क्या print करेगा, और बाद में tap पर?

**A.** `0` print होगा — हर बार। deps `[]` हैं, इसलिए `log` पहले render के `n=0` को capture किए हुए है (stale closure)। Fix: deps में `[n]` दो, या `useRef` में latest value रखो। (और `setN(5)` के तुरंत बाद भी `n` उसी render में पुराना ही रहता है।)

**Q1. useCallback और useMemo में अंतर?**

**A.** useCallback function लौटाता है; useMemo value। `useCallback(fn, d)` = `useMemo(() => fn, d)`।

**Q2. कब नहीं लगाना चाहिए?**

**A.** सस्ते calculation और ऐसे components पर जो memo नहीं हैं; overhead (compare + memory) फ़ायदे से ज़्यादा हो सकता है।

**Q3. Stale closure क्या है?**

**A.** Function पुराने render की variables याद रखे हुए है क्योंकि deps अपडेट नहीं हुए।

**Q4. FlatList में renderItem को useCallback क्यों?**

**A.** Stable reference से FlatList/rows बेकार re-render नहीं होते; पर असली फ़ायदा memoized row के साथ मिलता है।

**Q5. React Compiler के बाद ज़रूरत?**

**A.** Compiler auto-memoize करता है, इसलिए manual hooks कम चाहिए; पर यह opt-in है और हर पैटर्न पर काम नहीं करता — पुराने projects में अभी भी ज़रूरी।

## [159. FlatList Performance Optimization](../08-performance/159-flatlist-performance-optimization.md)

**Q. Tricky interview question**

"FlatList में `extraData` न देने पर selected item का highlight क्यों नहीं बदलता, जबकि `selectedId` state बदल गई?"

**A.** FlatList `PureComponent` है; सिर्फ `data` और अन्य props की shallow तुलना करता है। `selectedId` renderItem के closure में है, props में नहीं, इसलिए FlatList को बदलाव नहीं दिखता। Fix: `extraData={selectedId}` दो। साथ ही `renderItem` को `useCallback` करो तो deps में `selectedId` रखो।

**Q1. FlatList ScrollView से कैसे बेहतर?**

**A.** Virtualization — सिर्फ visible (और window के) items render; बाकी unmount → कम memory।

**Q2. `initialNumToRender` क्या करता है?**

**A.** पहले render में कितने items बनें। सिर्फ पहली screen भर रखो; ज़्यादा = धीमा first paint।

**Q3. `onEndReachedThreshold` क्या है?**

**A.** End से कितनी दूरी (visible length का गुणक) पर `onEndReached` चले। 0.5 = आधी screen पहले।

**Q4. FlatList vs FlashList?**

**A.** FlashList (Shopify) cell recycling करता है, इसलिए तेज़ है; `estimatedItemSize` चाहिए (v1)। नए version के docs जाँचो।

**Q5. Blank cells क्यों दिखते हैं?**

**A.** तेज़ scroll पर JS नई rows जल्दी render नहीं कर पाता। Fix: row हल्की करो, memo, `getItemLayout`, `windowSize` बढ़ाओ।

## [160. getItemLayout](../08-performance/160-getitemlayout.md)

**Q. Tricky interview question**

"`getItemLayout` दिया, पर `ListHeaderComponent` भी है, और `scrollToIndex({index: 3})` थोड़ा ऊपर-नीचे पहुँचता है। क्यों?"

**A.** `getItemLayout` सिर्फ data items का layout बताता है। Header की height अलग है, इसलिए offset में उसका योगदान हो सकता है; ऐसे में `viewOffset` या offset में header height जोड़कर देखो। ठीक व्यवहार RN version पर निर्भर हो सकता है, इसलिए device पर test करो।

**Q1. getItemLayout कब ज़रूरी है?**

**A.** `scrollToIndex`, `initialScrollIndex` और बहुत तेज़ scroll वाली fixed-height lists में।

**Q2. इसमें `index` क्यों लौटाते हैं?**

**A.** Return object का shape `{length, offset, index}` है जो VirtualizedList इस्तेमाल करता है।

**Q3. Dynamic height पर क्या करें?**

**A.** Layout पहले से compute करो (known heights) या इसे न दो और `onScrollToIndexFailed` लगाओ; या FlashList।

**Q4. Performance कैसे बढ़ता है?**

**A.** Layout measure (async) बचता है, scroll position गणना O(1) होती है।

**Q5. ग़लत value देने पर क्या?**

**A.** Rows overlap, blank gaps या scroll jumps — कोई error नहीं आता, इसलिए सावधान।

## [161. keyExtractor](../08-performance/161-keyextractor.md)

**Q. Tricky interview question**

"List की हर row में `TextInput` है और key = index है। Item #0 delete करने पर बचे हुए items में text ग़लत जगह क्यों दिखता है?"

**A.** Delete के बाद पुराना item #1 अब index 0 पर है और उसकी key `0` हो गई। React key `0` की पुरानी row (पुराने item #0 का component और उसकी internal TextInput state) reuse करता है, इसलिए नया data पुरानी state के साथ मिल जाता है। Stable unique id key बनाओ।

**Q1. keyExtractor न दें तो क्या होगा?**

**A.** FlatList पहले `item.key`, फिर `item.id` इस्तेमाल करता है; दोनों न हों तो index और warning।

**Q2. Key string क्यों होनी चाहिए?**

**A.** VirtualizedList key को string की तरह इस्तेमाल करता है (cell tracking में); number लौटाने पर warning/ग़लत व्यवहार संभव। `String()` सुरक्षित है।

**Q3. Index key कब ठीक है?**

**A.** जब list static हो, कभी reorder/insert/delete न हो और rows में state न हो।

**Q4. keyExtractor में performance cost?**

**A.** हर item पर चलता है, इसलिए हल्का रखो और `useCallback` से stable function दो।

**Q5. Duplicate key का नतीजा?**

**A.** Warning, rows का duplicate/ग़ायब दिखना, state mix।

## [162. removeClippedSubviews](../08-performance/162-removeclippedsubviews.md)

**Q. Tricky interview question**

"`removeClippedSubviews` चालू किया, फिर भी JS heap कम नहीं हुआ। क्यों?"

**A.** यह prop सिर्फ **native** views detach करता है; React elements/fibers JS में रहते हैं। JS memory घटाने के लिए `windowSize`, `maxToRenderPerBatch`, `initialNumToRender` से render window छोटी करो (virtualization), या हल्की rows बनाओ।

**Q1. removeClippedSubviews क्या करता है?**

**A.** Visible area के बाहर की native child views को parent से detach करता है।

**Q2. Default value?**

**A.** FlatList में Android पर `true`, iOS पर `false`। (core `View` में default `false`; docs जाँचो।)

**Q3. Risk क्या है?**

**A.** Content कभी-कभी ग़ायब/blank दिख सकता है, खासकर iOS या transform/absolute views में।

**Q4. windowSize से अंतर?**

**A.** windowSize तय करता है कि कितने items React-level पर render रहें; removeClippedSubviews native level पर views हटाता है।

**Q5. कब बंद करें?**

**A.** जब glitches दिखें, या rows में animations/overlays हों।

## [163. windowSize + maxToRenderPerBatch](../08-performance/163-windowsize-maxtorenderperbatch.md)

**Q. Tricky interview question**

"`windowSize` घटाने के बाद memory घटी, पर तेज़ scroll पर सफ़ेद खाली जगह दिखती है। बिना windowSize बढ़ाए इसे कैसे कम करें?"

**A.** Blank इसलिए है कि JS नई rows जल्दी नहीं बना पा रहा। Row को हल्की बनाओ, `React.memo`, `getItemLayout` (measure बचे), images छोटी, `maxToRenderPerBatch` थोड़ा बढ़ाओ और `updateCellsBatchingPeriod` घटाओ। या FlashList जैसा recycling list।

**Q1. windowSize 21 का मतलब?**

**A.** 10 viewport ऊपर + 1 visible + 10 नीचे = कुल 21 screens render।

**Q2. initialNumToRender vs windowSize?**

**A.** पहली render में कितने items बनें बनाम चलते समय window कितनी बड़ी रहे।

**Q3. maxToRenderPerBatch क्या नियंत्रित करता है?**

**A.** हर incremental render batch में items की अधिकतम संख्या।

**Q4. Memory और blank का संबंध?**

**A.** उल्टा — window छोटी = कम memory, ज़्यादा blank।

**Q5. Defaults क्या हैं?**

**A.** windowSize 21, maxToRenderPerBatch 10, updateCellsBatchingPeriod 50, initialNumToRender 10।

## [164. Image Optimization](../08-performance/164-image-optimization.md)

**Q. Tricky interview question**

"Image फ़ाइल सिर्फ 200 KB है, फिर भी 30 ऐसी images वाली screen पर Android पर OOM crash क्यों?"

**A.** File size (compressed) और memory size अलग हैं। Decode होकर हर pixel ≈ 4 bytes लेता है। 200 KB की 4000×3000 JPEG decode होकर ≈ 48 MB बनती है; 30 × 48 MB ≈ 1.4 GB। Fix: सही resolution की image लो (display size × pixel ratio), thumbnails इस्तेमाल करो, और list virtualization रखो।

**Q1. RN के `<Image>` और `expo-image` में क्या अंतर?**

**A.** `expo-image` में बेहतर disk/memory caching, blurhash placeholders, transitions, AVIF/WebP/SVG support और recycling है; core Image में ये सीमित हैं।

**Q2. Blurhash क्या है?**

**A.** छोटा string (~20-30 chars) जिससे client एक blurry preview बना देता है जब तक असली image लोड हो।

**Q3. `resizeMode`/`contentFit` क्या करता है?**

**A.** Image को box में कैसे fit करें: cover (भरो+crop), contain (पूरी दिखे), stretch आदि।

**Q4. Lazy loading कैसे?**

**A.** FlatList virtualization से सिर्फ visible rows की images load होती हैं; बाकी prefetch/placeholder।

**Q5. Memory कैसे घटाएँ?**

**A.** सही resolution, CDN resize, WebP, कम concurrent images, `windowSize` घटाना, पुरानी images का cache clear (`Image.clearMemoryCache`)।

## [165. Hermes Engine Benefits](../08-performance/165-hermes-engine-benefits.md)

**Q. Tricky interview question**

"Hermes पर app का RAM उपयोग घटा, पर peak CPU वही। क्यों Hermes फिर भी 'तेज़' माना जाता है?"

**A.** Hermes का मुख्य लाभ steady-state raw JS throughput नहीं, बल्कि **startup (TTI) और memory** है। कोई JIT नहीं होता, इसलिए लंबे चलने वाले tight loops में JSC/V8 आगे हो सकते हैं। पर mobile apps में startup और memory ही उपयोगकर्ता अनुभव तय करते हैं।

**Q1. Hermes क्या है?**

**A.** React Native के लिए Meta का open-source JS engine, जो AOT bytecode compile करता है।

**Q2. Hermes में JIT क्यों नहीं?**

**A.** JIT memory और startup बढ़ाता है और iOS में JIT की अनुमति सीमित है; Hermes bytecode interpreter + छोटा footprint चुनता है।

**Q3. Hermes के मुख्य फ़ायदे?**

**A.** तेज़ startup (TTI), कम memory, छोटा app size (खासकर Android), बेहतर GC।

**Q4. Hermes चालू है यह कैसे जाँचें?**

**A.** `global.HermesInternal` की जाँच।

**Q5. Bytecode क्या है?**

**A.** JS का पहले से compiled रूप (.hbc) जिसे engine को parse करने की ज़रूरत नहीं।

## [166. RAM Bundles](../08-performance/166-ram-bundles.md)

**Q. Tricky interview question**

"आपने `React.lazy` से 10 screens lazy कीं, पर APK का size नहीं बदला। क्यों?"

**A.** React Native में Metro पूरा JS एक ही bundle में डालता है (web की तरह code-splitting chunks नहीं)। `lazy`/inline-require सिर्फ यह टालते हैं कि module कब **execute** हो, इसलिए startup तेज़ होता है, पर bundle/APK size वही रहता है। Size घटाने के लिए unused libraries हटाओ, Hermes, Proguard/R8 और asset compression।

**Q1. RAM bundle क्या है?**

**A.** JS modules का ऐसा packaging जिसमें modules on-demand load होते हैं।

**Q2. Indexed vs File RAM bundle?**

**A.** Indexed = एक file + index (iOS); File = हर module अलग file (Android)।

**Q3. Hermes के साथ RAM bundle की ज़रूरत क्यों नहीं?**

**A.** Hermes bytecode mmap होता है, पूरा parse नहीं करना पड़ता, इसलिए लाभ पहले ही मिल जाता है।

**Q4. RAM bundle किसके साथ सबसे अच्छा?**

**A.** Inline requires (167) के साथ।

**Q5. Lazy loading RN में code-splitting है?**

**A.** नहीं; execution lazy है, bundle एक ही रहता है।

## [167. Inline Requires](../08-performance/167-inline-requires.md)

**Q. Tricky interview question**

"Inline requires चालू करने के बाद एक library का global listener register ही नहीं हो रहा। क्यों?"

**A.** वह library import होते ही side-effect (listener लगाना) करती थी। Inline requires से उसका `require` तब तक टल गया जब तक value इस्तेमाल न हुई — और आपने value कभी इस्तेमाल ही नहीं की, इसलिए वह execute ही नहीं हुई। Fix: ऐसी library को entry (`index.js`) में side-effect import (`import 'lib/register'`) से रखो या `nonInlinedRequires` में डालो।

**Q1. Inline requires क्या है?**

**A.** Metro transform जो require() को उपयोग की जगह ले जाकर module execution टालता है।

**Q2. फ़ायदा?**

**A.** कम startup काम और कम शुरुआती memory।

**Q3. Hermes के साथ भी उपयोगी?**

**A.** हाँ — Hermes parse बचाता है; inline requires module *execution* टालते हैं। दोनों अलग-अलग लाभ।

**Q4. जोखिम?**

**A.** Import-time side effects और initialization-order पर निर्भर code टूट सकता है।

**Q5. चालू कैसे?**

**A.** `metro.config.js` में `transformer.getTransformOptions → transform.inlineRequires: true`।

## [168. Flipper Debugging](../08-performance/168-flipper-debugging.md)

**Q. Tricky interview question**

"RN 0.73+ पर Flipper plugin ढूँढ रहे हैं पर app में Flipper दिख ही नहीं रहा। क्या app ग़लत है?"

**A.** नहीं। RN ने default templates से Flipper integration हटा दिया (Flipper का maintenance Meta ने घटाया और RN DevTools को प्राथमिकता दी)। Flipper चाहिए तो manual integration, पर recommend नहीं; React Native DevTools (Metro में `j`), Reactotron और native profilers इस्तेमाल करो।

**Q1. Flipper क्या है?**

**A.** Meta का desktop debugging platform: Logs, Network, Layout, DB, Hermes debugger आदि plugins।

**Q2. अब Flipper का status?**

**A.** RN 0.73+ में default से हटा; RN DevTools प्राथमिक है। (अपने version के release notes देखो।)

**Q3. Network requests कहाँ देखें आज?**

**A.** Reactotron, Proxyman/Charles, या Android Studio Network profiler। RN DevTools का Network panel version-dependent है — docs जाँचो।

**Q4. Re-render कैसे ढूँढें?**

**A.** React DevTools Profiler, "Highlight updates", या `why-did-you-render`।

**Q5. Production में debugging?**

**A.** Sentry/Firebase Crashlytics/Performance, न कि Flipper।

## [169. React Native Performance Monitor](../08-performance/169-react-native-performance-monitor.md)

**Q. Tricky interview question**

**Q: Perf Monitor shows JS fps = 60 but UI fps = 25 while scrolling. Will adding `useMemo` help?**

**A.** No. The **JS thread is healthy**; the **UI (main) thread** is slow. `useMemo` only reduces JS work. Look for native cost: too many nested views, large un-resized images, heavy shadows/blur, `overflow: hidden` with `borderRadius` on many items, or complex layouts. Fix with smaller images (`expo-image`/FastImage), flatter hierarchies, `removeClippedSubviews`, and FlatList tuning.

**Q1. What two FPS numbers does Perf Monitor show?**

**A.** UI FPS (main/native thread drawing frames) and JS FPS (thread running your React code). Both should stay near 60.

**Q2. How do you profile React renders?**

**A.** Use React DevTools Profiler (flamegraph, "why did this render") or the `<Profiler>` component with `onRender`.

**Q3. How do you find slow JavaScript functions?**

**A.** Record a Hermes sampling profile (Dev Menu / Chrome DevTools via Hermes inspector) and look at the heaviest call stacks.

**Q4. What is InteractionManager for?**

**A.** It lets you run work after animations/gestures finish, so heavy tasks do not drop frames during transitions.

**Q5. Why is a release build mandatory for benchmarking?**

**A.** Dev builds run un-minified JS with warnings, remote debugging overhead and no optimizations; numbers are not representative.

## [170. Avoiding Re-renders in RN](../08-performance/170-avoiding-re-renders-in-rn.md)

**Q. Tricky interview question**

**Q: `Row` is wrapped in `React.memo` but still re-renders every time. Code: `<Row data={{id: 1}} />`. Why?**

**A.** `{id: 1}` is a **new object each render**, so shallow comparison (`Object.is`) says props changed. Fix: `useMemo(() => ({id: 1}), [])`, hoist a constant outside the component, or pass primitives (`id={1}`). Same for functions: use `useCallback`.

**Q1. Does a child re-render when its parent re-renders?**

**A.** Yes by default, even if props are equal. `React.memo` stops this when props are shallow-equal.

**Q2. useMemo vs useCallback?**

**A.** `useMemo` caches a computed value; `useCallback(fn, deps)` caches the function itself (it is `useMemo(() => fn, deps)`).

**Q3. What is state colocation?**

**A.** Keep state as close as possible to where it is used, so updates re-render a small subtree.

**Q4. Why split Context?**

**A.** All consumers re-render when the Context `value` changes. Separate contexts (state vs dispatch) or selector libraries limit that.

**Q5. Does React Compiler remove the need for memo?**

**A.** It auto-memoizes many cases at build time, but you should still understand why re-renders occur and profile; support depends on your SDK/RN version.
