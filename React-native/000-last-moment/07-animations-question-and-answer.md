# Animations Q&A

## Important scenario Q&A

**Q. An animation is smooth until network results cause repeated renders. What should you profile?**

**A.** Compare UI and JS frame time, animated properties and rerender hot spots. Reduce measured work and compare release-mode frames.

## [121. Animations in React Native](../07-animations/121-animations-in-react-native.md)

**Q. Tricky interview question**

```jsx
Animated.timing(v, { toValue: 100, duration: 500, useNativeDriver: true }).start();
// v को width में use किया: <Animated.View style={{ width: v }} />
```
क्या यह काम करेगा?

**A.** नहीं, error आएगा। Native driver सिर्फ non-layout properties (transform, opacity) animate करता है। `width/height/top/left/margin` layout properties हैं जिन्हें native driver support नहीं करता। समाधान: `useNativeDriver: false` (JS thread पर), या `transform: [{ scaleX }]` use करो, या Reanimated जो layout props भी UI thread पर चला सकता है।

**Q1. Animated और Reanimated में फर्क?**

**A.** Animated core है और declarative values/native driver देता है; Reanimated UI thread पर worklets चलाता है, gestures के साथ बेहतर और layout props भी।

**Q2. `useNativeDriver` क्या करता है?**

**A.** Animation का description native side भेज देता है, इसलिए JS thread busy हो तब भी smooth।

**Q3. LayoutAnimation कब?**

**A.** जब list/view add-remove या size बदले और आप अपने-आप smooth transition चाहते हैं।

**Q4. Animation 60fps पर चले, इसके लिए?**

**A.** Native driver, transform/opacity, `InteractionManager`, भारी काम JS thread से हटाना।

**Q5. Interpolation क्या?**

**A.** Input range को output range में map करना (0..1 को 0deg..180deg)।

## [122. Animated API — React Native Built-in](../07-animations/122-animated-api.md)

**Q. Tricky interview question**

**Q: Why can't you use `useNativeDriver: true` with width, height, or backgroundColor animations?**

**A.** `useNativeDriver: true` sends animation to the native UI thread and the animation runs entirely in C++ on the UI thread — no JavaScript involved per frame. But `width`, `height`, `backgroundColor` and other layout properties require the Yoga layout engine to recalculate the layout tree — which is a JavaScript operation managed by React. The native thread doesn't know how to recalculate flexbox layout or interpolate color values by itself. **Supported with native driver**: `opacity`, `transform` (translateX, translateY, scale, rotate, skewX, skewY) — these are pure visual changes that don't affect layout. **Not supported**: any layout property (width, height, margin, padding), color properties (backgroundColor, color, borderColor). Solution for color/layout: use `useNativeDriver: false` (JS-driven) or switch to **Reanimated v3** which uses JSI to run on the UI thread with full layout/color support.

**Q1. What is `useNativeDriver` in Animated API?**

**A.** `useNativeDriver: true` tells React Native to run the animation on the native UI thread instead of the JavaScript thread. Without it, every animation frame requires a JS → Bridge → Native round trip. With it, the animation parameters are serialized once to the native thread; subsequent frames run in C++ at 60fps without any JS involvement. Supported properties: `transform`, `opacity`. Not supported: layout properties (`width`, `height`, `margin`, `padding`) and color properties. Always set it to `true` unless you're animating unsupported properties.

**Q2. What is the difference between `Animated.timing()` and `Animated.spring()`?**

**A.** `Animated.timing()`: linear or eased animation with a fixed duration. Input: `toValue`, `duration`, `easing`. Predictable, time-based. `Animated.spring()`: physics-based simulation — the value "springs" to its target, potentially overshooting and bouncing. Input: `toValue`, `friction` (damping, reduces oscillation), `tension` (spring stiffness). Not time-based — ends when physics settle. `timing` feels mechanical; `spring` feels natural and alive. iOS uses spring physics everywhere; use `Animated.spring()` to match iOS feel.

**Q3. What is `Animated.interpolate()`?**

**A.** `interpolate()` maps an Animated.Value's range to a different output range. The Animated.Value might go 0→1, but you want the opacity to go 0.3→1, or the Y position to go 50→0, or the rotation to go '0deg'→'360deg'. `animation.interpolate({ inputRange: [0, 1], outputRange: ['0deg', '360deg'] })` — as animation goes 0→1, the output goes 0deg→360deg. Extrapolation: by default, values outside inputRange are clamped to the endpoint. Can be set to `'extend'` (linear extrapolation) or `'clamp'`.

**Q4. How do you run animations in sequence vs parallel?**

**A.** `Animated.sequence([anim1, anim2, anim3])` — runs one after another; anim2 starts when anim1 finishes. `Animated.parallel([anim1, anim2])` — all start simultaneously. `Animated.stagger(100, [anim1, anim2, anim3])` — like parallel but each starts 100ms after the previous. `Animated.delay(500)` — wait 500ms (useful in sequence). Combo: `Animated.sequence([Animated.delay(200), Animated.parallel([anim1, anim2])])` — wait 200ms, then run anim1 and anim2 together.

**Q5. What Animated components are available?**

**A.** React Native ships: `Animated.View`, `Animated.Text`, `Animated.Image`, `Animated.ScrollView`, `Animated.FlatList`. For custom components: `Animated.createAnimatedComponent(YourComponent)` wraps any component to accept Animated.Value styles. `Animated.FlatList` enables scroll-position-driven animations (sticky headers that fade, parallax effects). Note: components must accept a `style` prop to work with `Animated.createAnimatedComponent`.

## [123. Animated.Value](../07-animations/123-animated-value.md)

**Q. Tricky interview question**

```jsx
const v = useRef(new Animated.Value(0)).current;
Animated.timing(v, { toValue: 1, duration: 300, useNativeDriver: true }).start();
// बाद में उसी v पर:
Animated.timing(v, { toValue: 0, duration: 300, useNativeDriver: false }).start();
```
क्या होगा?

**A.** Error: एक बार किसी node को native driver से animate कर दिया तो उसे बाद में JS driver से animate नहीं कर सकते ("Attempting to run JS driven animation on animated node that has been moved to native earlier"). Native/JS mode value के लिए एक बार तय हो जाता है। समाधान: दोनों जगह एक ही mode, या अलग values।

**Q1. `Animated.Value` और state में फर्क?**

**A.** Value बदलने पर component re-render नहीं होता; view सीधे update होता है।

**Q2. `setOffset` और `flattenOffset`?**

**A.** `setOffset` base जोड़ता है (drag की पिछली position); `flattenOffset` offset को value में मिलाकर offset 0 कर देता है।

**Q3. `extrapolate: 'clamp'` क्यों?**

**A.** Input range से बाहर output को सीमा पर रोकता है (overscroll में अजीब values नहीं)।

**Q4. Current value कैसे पढ़ें?**

**A.** `addListener` से; `__getValue()` private API है, सावधानी से।

**Q5. `Animated.ValueXY` कब?**

**A.** जब x और y साथ में बदलें (drag, मूवमेंट); `getTranslateTransform()` से style।

## [124. Animated.timing](../07-animations/124-animated-timing.md)

**Q. Tricky interview question**

```jsx
Animated.loop(
  Animated.timing(v, { toValue: 1, duration: 1000, useNativeDriver: true })
).start();
```
Loop की दूसरी बार v कहाँ से शुरू होगा?

**A.** `loop` हर iteration से पहले animation को reset करता है (`resetBeforeIteration: true` default), इसलिए value फिर शुरुआती (0) से शुरू होती है और दोबारा 1 तक जाती है। अगर reset नहीं चाहिए (जैसे 0 -> 1 -> 0 ping-pong), तो sequence में दोनों दिशाएँ दो और `resetBeforeIteration: false` दो।

**Q1. `timing` और `spring` में फर्क?**

**A.** timing तय duration और easing curve से; spring physics (tension/friction) से, duration नहीं होती।

**Q2. Easing क्या है?**

**A.** रफ़्तार बदलने का वक्र: linear, ease, `Easing.bezier(...)`, bounce, elastic।

**Q3. Animation रोकना?**

**A.** animation object पर `stop()` या `value.stopAnimation(cb)`।

**Q4. Callback में `finished`?**

**A.** true अगर पूरी हुई, false अगर बीच में रोकी गई।

**Q5. दो animations साथ-साथ?**

**A.** `Animated.parallel([...])`; क्रम से: `Animated.sequence([...])`।

## [125. Animated.spring](../07-animations/125-animated-spring.md)

**Q. Tricky interview question**

```jsx
Animated.spring(v, { toValue: 1, duration: 2000, useNativeDriver: true }).start();
```
क्या यह 2 सेकंड में पूरी होगी?

**A.** नहीं। Spring में `duration` option नहीं है (RN docs में नहीं); यह physics (friction/tension, stiffness/damping/mass) से तय होता है कि कब ठहरेगा। Property अनदेखी हो जाएगी। फिक्स्ड समय चाहिए तो `Animated.timing` इस्तेमाल करो। (Reanimated के `withSpring` में अलग से duration-based config अलग version में उपलब्ध हो सकता है, docs देखो।)

**Q1. spring बनाम timing?**

**A.** spring physics और velocity-aware, उछाल देती है, duration नहीं; timing fixed duration/easing।

**Q2. Physics के तीन config sets?**

**A.** bounciness+speed; tension+friction; stiffness+damping+mass।

**Q3. `overshootClamping` क्या?**

**A.** True हो तो value target से आगे नहीं जाती (उछाल बंद)।

**Q4. Spring कब "रुकी" मानी जाती है?**

**A.** जब displacement और speed थ्रेशोल्ड (`restDisplacementThreshold`, `restSpeedThreshold`) से कम हों।

**Q5. Gesture के बाद velocity क्यों?**

**A.** ताकि छोड़ने की गति से animation जारी रहे, झटका न लगे।

## [126. Animated.decay](../07-animations/126-animated-decay.md)

**Q. Tricky interview question**

```jsx
Animated.decay(v, { velocity: 0, useNativeDriver: true }).start();
```
यह क्या करेगा?

**A.** velocity 0 है, इसलिए value आगे बढ़ेगी ही नहीं; animation तुरंत finished हो जाएगी और value वहीं रहेगी जहाँ थी। Decay का अंतिम स्थान `शुरुआती value + velocity/(1 - deceleration)` के सन्निकट होता है, इसलिए velocity के बिना कोई movement नहीं।

**Q1. decay और spring में फर्क?**

**A.** Decay में target नहीं, सिर्फ़ velocity घटती है; spring एक तय target की ओर खींचती है।

**Q2. `deceleration` का असर?**

**A.** 1 के जितना पास (0.999) उतना देर और दूर फिसलेगा; कम (0.9) जल्दी रुकेगा।

**Q3. Velocity कहाँ से?**

**A.** PanResponder `gestureState.vx/vy` से (px/ms)।

**Q4. Boundary कैसे?**

**A.** Listener में जाँचो और spring से लौटाओ, या Reanimated `withDecay({ clamp })`।

**Q5. FlatList/ScrollView में decay लिखनी चाहिए?**

**A.** नहीं, native scroll में momentum built-in है; custom draggables के लिए decay।

## [127. Animated.sequence + Animated.parallel](../07-animations/127-animated-sequence-parallel.md)

**Q. Tricky interview question**

```jsx
Animated.sequence([
  Animated.timing(a, { toValue: 1, duration: 500, useNativeDriver: true }),
  Animated.parallel([
    Animated.timing(b, { toValue: 1, duration: 300, useNativeDriver: true }),
    Animated.timing(c, { toValue: 1, duration: 800, useNativeDriver: true }),
  ]),
]).start();
```
Total duration?

**A.** 1300 ms**. Sequence: 500 + parallel. Parallel takes as long as its slowest child (800), not the sum (1100). So 500 + 800 = 1300.

**Q1. Difference between sequence and parallel?**

**A.** sequence = one after another (total = sum). parallel = together (total = max). Both return a composite animation with start/stop/reset.

**Q2. What does `stopTogether` do in parallel?**

**A.** Default `true`: if any child is stopped/interrupted, all stop. Pass `{ stopTogether: false }` to let others continue.

**Q3. Difference between stagger and sequence?**

**A.** `stagger(delay, anims)` starts each animation `delay` ms after the previous one *starts* (they overlap). sequence waits for the previous to *finish*.

**Q4. How to know animation completed?**

**A.** `.start(({ finished }) => ...)`. `finished` is false if stopped before the end.

**Q5. Can we animate width in a parallel with opacity natively?**

**A.** No. Layout props need the JS driver. Use Reanimated (topic 131+) or `LayoutAnimation`.

## [128. useAnimatedValue Hook](../07-animations/128-use-animated-value-hook.md)

**Q. Tricky interview question**

```jsx
function Box() {
  const x = new Animated.Value(0);        // A
  const y = useAnimatedValue(0);          // B
  // parent re-renders every second
}
```
Which one keeps animation progress?

**A.** B**. `A` creates a new Animated.Value each render, so the animation visually jumps back to 0 and the old node is detached. `B` returns the same stable object across renders.

**Q1. What does useAnimatedValue return?**

**A.** A stable `Animated.Value` instance, same as `useRef(new Animated.Value(init)).current`.

**Q2. Since which RN version?**

**A.** 0.71. Expo SDK 48 and newer include it.

**Q3. Can it hold an `Animated.ValueXY`?**

**A.** No, `useAnimatedValue` is for a single numeric value. For XY use `useRef(new Animated.ValueXY()).current`.

**Q4. Does it cause re-render when value changes?**

**A.** No. Animated values update native views directly, not through React state.

**Q5. Is it a replacement for Reanimated's `useSharedValue`?**

**A.** No. It is a convenience for the core Animated API only; `useSharedValue` (topic 131) is a different library.

## [129. Interpolation](../07-animations/129-interpolation.md)

**Q. Tricky interview question**

```jsx
const v = new Animated.Value(0);
const o = v.interpolate({ inputRange: [0, 1], outputRange: [0, 100] });
v.setValue(2);
```
What is `o` now?

**A.** 200** with default extrapolate (`'extend'`), the line continues beyond the range. With `extrapolate: 'clamp'` it would stay at 100.

**Q1. What does interpolate return?**

**A.** A new `Animated.AnimatedInterpolation` node linked to the parent value; it updates automatically.

**Q2. Extrapolate options?**

**A.** `'extend'` (default), `'clamp'`, `'identity'` (returns input as is).

**Q3. How to animate rotation?**

**A.** Interpolate to degree strings: `outputRange: ['0deg','360deg']` and use in `transform: [{ rotate }]`.

**Q4. Can interpolation run on native driver?**

**A.** Yes if final style is transform/opacity. Colors and layout need JS driver (core Animated).

**Q5. Difference from Reanimated `interpolate`?**

**A.** Reanimated's is a plain function called inside a worklet on the UI thread; it also supports colors via `interpolateColor` without JS-driver limits.

## [130. Reanimated v3 (react-native-reanimated)](../07-animations/130-reanimated-v3.md)

**Q. Tricky interview question**

**Q: What is a "worklet" in Reanimated v3, and what are its limitations?**

**A.** A worklet is a JavaScript function that Reanimated compiles to bytecode and runs on the UI thread instead of the JS thread. In Reanimated v3, `useAnimatedStyle`, `useAnimatedGestureHandler`, and `useDerivedValue` callbacks are automatically worklets — no need for the `'worklet'` directive inside them (though you still need it for custom functions called from these hooks). Limitations: (1) **Cannot call regular JS functions** — `console.log`, `setState`, `navigation.navigate` cannot be called directly from a worklet. Use `runOnJS(fn)(args)` to bridge back to JS thread. (2) **Closures capture values by copy at creation time**, not by reference — if a JS variable changes after the worklet is created, the worklet sees the old value. Use `sharedValues` for values that need to be current. (3) **Cannot use React hooks** inside worklets. (4) Not all third-party libraries work inside worklets — only those designed for it.

**Q1. What is the difference between Animated API and Reanimated v3?**

**A.** Animated API: `useNativeDriver: true` moves transform/opacity animations to the UI thread, but color/layout animations still run on JS thread. Gesture + animation have at least 1 frame lag due to Bridge. Reanimated v3: ALL animations and gestures run on the UI thread via JSI — no Bridge. Supports every CSS property on UI thread. Zero lag for gesture-driven animations. The trade-off: Reanimated has more setup (Babel plugin, GestureHandlerRootView) and a steeper learning curve.

**Q2. What is `useSharedValue`?**

**A.** `useSharedValue(initialValue)` creates a shared value — a C++ object accessible from both the JS thread and the UI thread simultaneously without serialization. Reading: `sharedValue.value`. Writing: `sharedValue.value = 1` (direct assignment triggers UI update). Used as the "animated variable" for Reanimated animations. Never use `useState` for animated values — state updates cause React re-renders; shared values update the UI directly without re-rendering.

**Q3. What is `useAnimatedStyle`?**

**A.** `useAnimatedStyle(() => ({ transform: [...], opacity: ... }))` — a worklet that runs on the UI thread to compute styles based on shared values. The returned style object is applied to an `Animated.View` (or `Animated.Text`, `Animated.Image`). Whenever a shared value read inside this worklet changes, the worklet re-runs on the UI thread and the style updates instantly — no JS thread, no React render cycle.

**Q4. What is `runOnJS` and when do you need it?**

**A.** `runOnJS(fn)(args)` schedules a JS thread function call from the UI thread (worklet). Needed when: (1) updating React state after animation (`runOnJS(setIsVisible)(false)`), (2) navigating after animation completes (`runOnJS(navigation.navigate)('Home')`), (3) calling analytics/logging from a gesture handler. Without it, calling JS functions from worklets crashes. The opposite — `runOnUI(fn)(args)` — runs a worklet from the JS thread.

**Q5. What is `withSpring` vs `withTiming` in Reanimated?**

**A.** `withTiming(value, { duration, easing })` — duration-based, linear or eased. Predictable, good for UI transitions (fade, slide, expand). `withSpring(value, { damping, stiffness, mass })` — physics simulation, overshoots and settles naturally. Feels organic, good for gesture-released animations (card snap-back, drawer close). Spring has no fixed duration — it plays until the physics settle. Use timing for intentional UI animations, spring for anything that mimics physical objects.

## [131. useSharedValue](../07-animations/131-use-shared-value.md)

**Q. Tricky interview question**

```jsx
const count = useSharedValue(0);
const onPress = () => {
  count.value = count.value + 1;
  console.log(count.value);
};
```
Does the Text `<Text>{count.value}</Text>` update on press? What does console.log print?

**A.** console.log prints the new value (1, 2, ...) because the write is synchronous on the JS side. But the `<Text>` does **not** update, since no re-render is triggered and plain `Text` is not an animated component. Use `useState`, or `Animated` text with `useAnimatedProps` + `TextInput` trick.

**Q1. Difference between useSharedValue and useState?**

**A.** shared value: no re-render, UI-thread accessible, mutable via `.value`. state: re-render, JS-thread only.

**Q2. Difference from useRef?**

**A.** useRef is JS-only and not readable by worklets on the UI thread. Shared value is.

**Q3. What is a worklet?**

**A.** A function marked with the `'worklet'` directive (or auto-workletized in `useAnimatedStyle`, gesture callbacks) which Reanimated can run on the UI thread.

**Q4. How to call a JS function (setState) from a worklet?**

**A.** `runOnJS(fn)(args)`.

**Q5. What is useDerivedValue?**

**A.** A read-only shared value computed from other shared values, auto-updated on the UI thread.

## [132. useAnimatedStyle](../07-animations/132-use-animated-style.md)

**Q. Tricky interview question**

```jsx
const x = useSharedValue(0);
const s = useAnimatedStyle(() => ({ left: x.value }));
x.value = 100;           // in render body, directly
```
What happens?

**A.** It works, but it is a bad practice: writing a shared value during render is a side effect (Reanimated warns in strict mode). The view jumps to 100 with no animation. Write in event handlers, `useEffect`, or gesture callbacks, and use `withTiming` to animate.

**Q1. Where does the useAnimatedStyle callback run?**

**A.** On the UI thread, as a worklet, re-run when any shared value read inside changes.

**Q2. Do we need a dependency array?**

**A.** Usually no (auto-tracked via Babel plugin). Add one only when reading plain JS variables in some setups (e.g., web without plugin).

**Q3. Can it return any style prop?**

**A.** Any prop supported by the native view, including layout, color, and transform. Not everything is cheap: animating layout (width/height) triggers layout each frame.

**Q4. How do you combine static and animated styles?**

**A.** Array: `style={[styles.box, animatedStyle]}`.

**Q5. useAnimatedStyle vs useAnimatedProps?**

**A.** Style is for style props. `useAnimatedProps` animates non-style props (e.g., SVG `r`, TextInput `text`).

## [133. withTiming + withSpring](../07-animations/133-with-timing-with-spring.md)

**Q. Tricky interview question**

```jsx
sv.value = withTiming(100, { duration: 1000 });
setTimeout(() => { sv.value = withTiming(0, { duration: 1000 }); }, 500);
```
How long to return to 0, and from where does it start?

**A.** At 500 ms the value is partway (about 50 with linear easing; default easing is `Easing.inOut(Easing.quad)`, so ~50 too at the midpoint). The new animation starts **from the current value** and takes the **full 1000 ms** (not proportional). So return finishes at 1500 ms total.

**Q1. When prefer withSpring over withTiming?**

**A.** Interactive/physical UI (drag release, button press, sheets) because it keeps velocity and feels natural. withTiming for exact-duration effects (fade, progress).

**Q2. Key spring parameters?**

**A.** `damping` (resistance), `stiffness` (pull strength), `mass` (inertia), `overshootClamping` (no overshoot), `velocity`.

**Q3. What is the animation callback signature?**

**A.** `(finished?: boolean, current?: AnimatableValue) => void`, runs on UI thread.

**Q4. How to stop an animation?**

**A.** `cancelAnimation(sv)` or assign a plain number.

**Q5. Default easing of withTiming?**

**A.** `Easing.inOut(Easing.quad)` and default duration 300ms.

## [134. withSequence + withDelay](../07-animations/134-with-sequence-with-delay.md)

**Q. Tricky interview question**

```jsx
x.value = withRepeat(withTiming(100, { duration: 500 }), 3, true);
```
Where does x end, and how long does it take?

**A.** `numberOfReps = 3` with `reverse = true`: 0 -> 100 -> 0 -> 100 (3 legs), so it ends at **100**, total **1500 ms**. With an even count (e.g. 4) it would end back at 0.

**Q1. What does withDelay do?**

**A.** Delays the start of the wrapped animation; value holds until then.

**Q2. How to loop forever?**

**A.** `withRepeat(anim, -1, reverse)`.

**Q3. How is it different from Animated.sequence?**

**A.** Reanimated version works per shared value, declaratively, fully on UI thread. Animated.sequence composes animation objects for separate values on core Animated.

**Q4. How to stagger list items?**

**A.** Each item `withDelay(index * ms, ...)`. For layout enter/exit, `entering={FadeInDown.delay(index*100)}` layout animations.

**Q5. How to stop?**

**A.** `cancelAnimation(sv)`.

## [135. Gesture Handler Library (react-native-gesture-handler)](../07-animations/135-gesture-handler-library.md)

**Q. Tricky interview question**

```jsx
const single = Gesture.Tap().onEnd(() => console.log('single'));
const double = Gesture.Tap().numberOfTaps(2).onEnd(() => console.log('double'));
const g = Gesture.Simultaneous(single, double);
```
User double taps. What logs?

**A.** Both recognizers can be active together, so `single` logs on the first tap and `single` + `double` log again on the second (it is not exclusive). To make single wait for the double to fail, use `Gesture.Exclusive(double, single)`, which logs only `double`.

**Q1. Why not PanResponder?**

**A.** PanResponder runs in JS; RNGH recognizes natively and works with Reanimated worklets, so no round-trip lag.

**Q2. Gesture state lifecycle?**

**A.** UNDETERMINED -> BEGAN -> ACTIVE -> END (or FAILED/CANCELLED). Callbacks: onBegin, onStart, onUpdate, onEnd, onFinalize.

**Q3. Simultaneous vs Exclusive vs Race?**

**A.** Simultaneous: all can be active (pan + pinch). Exclusive: priority order, later waits for earlier to fail. Race: first to activate wins.

**Q4. How to use pan inside a ScrollView?**

**A.** `Gesture.Pan().activeOffsetX([-10, 10])` + `failOffsetY([-5, 5])`, or `.simultaneousWithExternalGesture(scrollGesture)`.

**Q5. Is RNGH used by React Navigation?**

**A.** Yes. Stack/drawer swipe gestures rely on it.

## [136. Pan Gesture (Drag)](../07-animations/136-pan-gesture-drag.md)

**Q. Tricky interview question**

A draggable box uses `.onUpdate(e => { x.value = e.translationX })`. The user drags 100px right, lifts, and drags again 20px right. Where is the box?

**A.** At **20px**, not 120. `translationX` resets to 0 at every gesture start, so the box jumps back to near origin at the start of the second drag. Fix by storing `start = x.value` in `onBegin` and setting `x.value = start + translationX`.

**Q1. translationX vs absoluteX?**

**A.** `translationX` = change since gesture started (relative). `absoluteX` = finger X in window coordinates.

**Q2. What is withDecay?**

**A.** Animation that continues with initial velocity and slows by friction (like scroll inertia). Options: `velocity`, `deceleration`, `clamp`.

**Q3. How to make drag only horizontal?**

**A.** `.activeOffsetX([-10, 10]).failOffsetY([-10, 10])` so vertical movement fails the gesture, letting ScrollView take over.

**Q4. How to pass event data to JS?**

**A.** `runOnJS(fn)(e.translationX)`.

**Q5. Pan inside FlatList?**

**A.** Use activeOffset/failOffset or `simultaneousWithExternalGesture`; avoid blocking list scroll.

## [137. Pinch + Zoom Gesture](../07-animations/137-pinch-zoom-gesture.md)

**Q. Tricky interview question**

```jsx
Pinch.onUpdate(e => { scale.value = e.scale; })
// no onEnd
```
User pinches to 2x, lifts fingers, then pinches slightly bigger. What happens?

**A.** The image **snaps back to about 1x** at the start of the second pinch because `e.scale` restarts at 1. It also visually jumps. Fix: store `savedScale` on end and multiply.

**Q1. What does e.scale represent?**

**A.** Ratio of current finger distance to distance when the pinch began. Always starts at 1.

**Q2. How do we zoom around the focal point?**

**A.** Use `focalX/focalY`; translate so the point under fingers stays fixed: `tx += (focal - centre) * (1 - newScale/oldScale)`, or use a transform origin approach. Simple versions zoom around centre.

**Q3. Why Simultaneous?**

**A.** By default, recognizers can block each other. Simultaneous allows pan and pinch to be active together.

**Q4. How to stop Pan from stealing a one-finger scroll when not zoomed?**

**A.** Return early when `scale <= 1`, or enable the pan only when zoomed with `.enabled(...)` state.

**Q5. Does RN have built-in zoom?**

**A.** iOS `ScrollView` supports `maximumZoomScale`/`minimumZoomScale`; Android does not. So gesture-based is cross-platform.

## [138. Swipe to Delete](../07-animations/138-swipe-to-delete.md)

**Q. Tricky interview question**

After the swipe animation finishes you call `setItems(filter)`. The row below briefly "jumps" up. Why, and how to fix?

**A.** Because the removed row still occupied its height until React removed it, then layout changed instantly. Collapse the row's height to 0 with animation before removal (or use `layout={LinearTransition}` / `exiting` animations) so neighbours slide smoothly.

**Q1. How to avoid conflict with FlatList scroll?**

**A.** Pan with `activeOffsetX([-10,10])` and `failOffsetY([-10,10])`.

**Q2. What is velocity-based deletion?**

**A.** Check `e.velocityX` in onEnd; a fast flick deletes even if below threshold.

**Q3. Which components are ready-made?**

**A.** RNGH `ReanimatedSwipeable` (new) / `Swipeable` (older, deprecated).

**Q4. Why runOnJS for removal?**

**A.** Data lives in React state (JS thread); worklets run on UI thread.

**Q5. Why must keys be stable?**

**A.** Otherwise React reuses the wrong component instance, and shared values (x, h) belong to the wrong item.

## [139. Lottie Animations](../07-animations/139-lottie-animations.md)

**Q. Tricky interview question**

You use `<LottieView source={require('./a.json')} autoPlay loop={false} />` inside a modal that opens many times. The animation plays only the first time. Why?

**A.** If the component stays mounted (modal just hides), `autoPlay` runs only on mount. On reopen call `ref.current?.reset()` / `play()`, or give it a `key` that changes, or conditionally mount it only when visible.

**Q1. Lottie vs GIF?**

**A.** Lottie = vector, small, sharp at any scale, controllable. GIF = raster, large, 256 colours, no control.

**Q2. How to play only part of the animation?**

**A.** `play(startFrame, endFrame)` on ref, or drive `progress` between values.

**Q3. How to change colours at runtime?**

**A.** `colorFilters` prop (array of `{ keypath, color }`), supported in lottie-react-native; or ask designer for variants.

**Q4. Performance tips?**

**A.** Smaller JSON, fewer layers/masks, avoid unnecessary loop, set `renderMode="HARDWARE"` on Android where suitable, cache remote files.

**Q5. Can Lottie run in the JS thread?**

**A.** Rendering is native, so JS load does not stop it; but controlling via JS timing (Animated) is subject to normal JS-thread rules.

## [140. Skeleton Loading Animation](../07-animations/140-skeleton-loading-animation.md)

**Q. Tricky interview question**

Skeleton uses `Animated.loop` with `useNativeDriver: true` to animate `width` for a "growing" shimmer. What happens?

**A.** Error/warning: "Style property 'width' is not supported by native animated module". Native driver supports only non-layout props (transform, opacity). Animate `translateX` of a strip (as above) or use Reanimated.

**Q1. Skeleton vs spinner?**

**A.** Skeleton shows the content structure, reduces layout shift and improves perceived speed; spinner gives no layout hint. Spinners suit short/unknown, small actions.

**Q2. How to build shimmer cheaply?**

**A.** A single gradient strip translated across a clipped container (transform only, native/UI thread).

**Q3. Accessibility?**

**A.** Hide skeletons from screen readers, and announce loading state with `accessibilityLiveRegion`/`AccessibilityInfo.announceForAccessibility("Loading")`. Respect Reduce Motion.

**Q4. Ready libraries?**

**A.** `moti/skeleton`, `react-native-skeleton-placeholder`, `react-native-reanimated-skeleton` (verify maintenance/compat before using).

**Q5. How many placeholders to render?**

**A.** Enough to fill the viewport (e.g. 4-6), not hundreds.

## [141. Shared Element Transition](../07-animations/141-shared-element-transition.md)

**Q. Tricky interview question**

List में 50 items हैं और सब पर `sharedTransitionTag="photo"` है। Detail में भी `"photo"`। क्या होगा?

**A.** Tag unique होना चाहिए। Same tag वाले कई elements होने पर Reanimated को पता नहीं कौन सा source है; animation गलत element से शुरू हो सकता है या टूट सकता है। हर item को `photo-${id}` जैसा unique tag दो।

**Q1. Shared element transition क्या है?**

**A.** दो screens के बीच एक ही visual element का position/size animate होना, ताकि visual continuity बने।

**Q2. Reanimated में यह कैसे enable होता है?**

**A.** `Animated.View/Image` पर दोनों screens में same `sharedTransitionTag`। यह feature experimental है, New Architecture और native-stack पर depend करता है।

**Q3. Custom animation कैसे दें?**

**A.** `SharedTransition.custom((values) => { 'worklet'; return {...} })` और `sharedTransitionStyle` prop।

**Q4. Reduced-motion users के लिए क्या करें?**

**A.** `AccessibilityInfo.isReduceMotionEnabled()` check करके tag हटा दो ताकि सामान्य transition चले।

**Q5. Alternative क्या है अगर experimental feature stable नहीं?**

**A.** Manual approach: `measure()` से position लेकर overlay पर clone animate करना, या `react-native-shared-element` library।

## [142. React Navigation Animations](../07-animations/142-react-navigation-animations.md)

**Q. Tricky interview question**

`animation: 'slide_from_bottom'` लगाया, पर iOS पर फिर भी side-slide दिख रहा है। क्यों?

**A.** Screen पर `presentation: 'modal'`/`'card'` और animation का combination देखो। iOS पर कुछ presentation (जैसे `modal`) की अपनी native animation होती है और `animation` option सिर्फ `card`-जैसी presentation पर पूरी तरह लागू होता है (docs में version-wise check करो)। साथ ही option किसी दूसरे navigator पर लगा हो सकता है — screen को सीधे उसी navigator की `options` में दो।

**Q1. native-stack और stack में animation का फर्क?**

**A.** native-stack native UINavigationController/Fragment use करता है (तेज़, limited custom); stack JS में चलता है (पूरी तरह customizable, थोड़ा धीमा)।

**Q2. Modal कैसे दिखाएँ?**

**A.** `presentation: 'modal'` (या `'transparentModal'`) screen option में।

**Q3. Back swipe कैसे बंद करें?**

**A.** `gestureEnabled: false`; Android hardware back के लिए `beforeRemove` listener या `usePreventRemove`।

**Q4. Animation बिल्कुल बंद कैसे करें?**

**A.** `animation: 'none'` (native-stack)।

**Q5. Reanimated से कौन सा transition बनता है?**

**A.** Screen-level transition के लिए अलग; Reanimated का use element-level animation में (shared element, layout animations)।
