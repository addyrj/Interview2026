# Navigation Q&A

## Important scenario Q&A

**Q. A deep link opens the wrong screen after authentication. What state must be preserved?**

**A.** Validate and store the intended destination, restore it once after sign-in and handle invalid or unauthorized routes explicitly.

## [63. Navigation in React Native](../04-navigation/63-navigation-in-react-native.md)

**Q. Tricky interview question**

**Q:** User opens Home → Details → Home (via navigate). Is the stack `[Home, Details, Home]` or `[Home]`?

**A.** It depends on the version. In React Navigation 6, `navigate('Home')` goes back to the existing Home, so the stack becomes `[Home]`. In React Navigation 7, `navigate` no longer pops back to an existing screen in a stack (it pushes a new one), so you get `[Home, Details, Home]`; use `popTo('Home')` to go back (check the v7 upgrade guide). `push('Home')` always adds a new copy. This is why `navigate` vs `push` is a favorite question.

**Q1. Does React Native ship a router?**

**A.** No. Use React Navigation or Expo Router (or native libs like react-native-navigation by Wix).

**Q2. React Navigation vs Expo Router?**

**A.** React Navigation = code-based config. Expo Router = file-based routes (like Next.js) built on React Navigation, with automatic deep links and typed routes.

**Q3. Why `react-native-screens`?**

**A.** It uses native screen containers (UIViewController / Fragment) for better memory and performance.

**Q4. What does `NavigationContainer` do?**

**A.** Holds navigation state, handles linking and theme; one per app.

**Q5. How is state preserved on back?**

**A.** Screens in the stack stay mounted below the top; popping returns to the still-mounted screen.

## [64. React Navigation Library](../04-navigation/64-react-navigation-library.md)

**Q. Tricky interview question**

**Q:** Why does a screen defined as `component={() => <Profile />}` lose its state when the parent re-renders?

**A.** The inline arrow function is a new component type each render, so React unmounts and remounts it. Pass the component reference (`component={Profile}`) or use `children` with care, e.g. memoized. This is the same reason defining styled components inside render is bad.

**Q1. native-stack vs stack?**

**A.** native-stack uses real native navigation primitives (faster, native feel). `stack` is JS-driven (more customizable animations, slower).

**Q2. How to navigate outside a component?**

**A.** `createNavigationContainerRef()` + `navigationRef.navigate(...)` after `isReady()`.

**Q3. What are `navigation` and `route` props?**

**A.** `navigation` has methods (navigate, goBack...). `route` has `name`, `key`, `params`.

**Q4. How to type routes in TypeScript?**

**A.** Define `RootStackParamList` and pass to `createNativeStackNavigator<RootStackParamList>()`.

**Q5. What is a static API in v7?**

**A.** v7 introduced `createStaticNavigation` config-object style (optional). Dynamic API still works. Check v7 docs.

## [65. Stack Navigator](../04-navigation/65-stack-navigator.md)

**Q. Tricky interview question**

**Q: User logs in → app navigates to Home using `navigation.navigate('Home')`. User presses back. They're back on the Login screen. How do you prevent this?**

**A.** `navigation.navigate()` pushes to the stack (or activates existing screen), but the login screen stays in the history. Solution: use `navigation.reset()` after successful login:
```tsx
navigation.reset({
  index: 0,
  routes: [{ name: 'Home' }],
});
```
This replaces the entire navigation stack with just `Home` — no back button to Login. Alternatively, use `navigation.replace('Home')` which replaces only the current screen (Login), but if there were screens before Login in the stack (like a Splash or Onboarding), they'd still be accessible. `reset` is the safest for authentication flows. For even cleaner auth: use conditional rendering of navigators based on `isLoggedIn` state (recommended pattern in React Navigation docs) — the Auth stack and App stack are separate, so navigation between them is not stack-based at all.

**Q1. What is a Stack Navigator?**

**A.** Stack Navigator manages screens as a push/pop stack — navigate to new screen pushes it on top; pressing back pops it off. It provides native-like transitions (slide on iOS, material on Android), an automatic header with back button, and iOS swipe-to-go-back gesture. Created with `createNativeStackNavigator()` from `@react-navigation/native-stack`.

**Q2. What is the difference between `navigate`, `push`, and `replace`?**

**A.** `navigate('Screen')` — if Screen is already in the stack, activates it without duplicating (go to it). If not, pushes new instance. `push('Screen')` — always pushes a new instance even if Screen is already in stack (useful for product detail → related product → product detail). `replace('Screen')` — swaps the current screen with the new one, no back button to the replaced screen (use after OTP, after login, when the previous screen becomes irrelevant).

**Q3. How do you set custom header buttons?**

**A.** Use `navigation.setOptions()` inside `useLayoutEffect` (not `useEffect` — layout happens synchronously so the header updates before rendering): `navigation.setOptions({ headerRight: () => <ShareButton />, headerLeft: () => <CancelButton /> })`. Use `useLayoutEffect` to avoid the flash where the default header briefly shows before your custom buttons appear.

**Q4. What is `initialRouteName` and how is it different from navigation.reset()?**

**A.** `initialRouteName` is set declaratively in `Stack.Navigator` — it defines which screen is the root/bottom of the stack on initial app launch. `navigation.reset()` is called imperatively at runtime to replace the stack with a new structure. Use `reset()` for events like login/logout where you want to change the navigation root dynamically. `initialRouteName` is static configuration.

**Q5. How does nesting Stack Navigator inside Tab Navigator work?**

**A.** Each tab can have its own Stack Navigator, maintaining separate navigation history per tab. Switching tabs: stack history is preserved (going back to that tab resumes where you left off). Example: HomeTab has its own Stack (Home → ProductDetail → Reviews), ProfileTab has its Stack (Profile → EditProfile). Navigating between stacks: use a common parent navigator or pass the parent's `navigation` to navigate to a screen outside the current stack.

## [66. Tab Navigator (Bottom Tabs)](../04-navigation/66-tab-navigator.md)

**Q. Tricky interview question**

**Q: User is on `HomeTab → ProductDetail` (3 levels deep). They tap `CartTab`. They come back to `HomeTab`. Are they back at `HomeScreen` or still at `ProductDetail`?**

**A.** Still at `ProductDetail`. Each tab maintains its own navigation stack independently. When you switch tabs, the current tab's stack is preserved in memory (the component stays mounted). Coming back to `HomeTab` resumes exactly where you left off — `ProductDetail` is still the active screen. This is the expected behavior that users depend on: "I was browsing a product, I checked my cart, now I'm back to the product." To change this behavior (reset tab on each visit): set `unmountOnBlur: true` in `screenOptions`. This unmounts the tab when leaving it, so returning always shows the root screen. But this also resets any scroll position, loaded data, etc. — use thoughtfully.

**Q1. What is a Tab Navigator and when do you use it?**

**A.** Tab Navigator creates a bottom navigation bar where each tab is an independent section of the app. Use it for top-level, peer sections of equal importance (Home, Search, Orders, Profile) — things a user wants to switch between frequently. Each tab maintains its own navigation stack. Don't use tabs for sequential flows (onboarding, checkout) — use Stack for those.

**Q2. How do you show a badge count on a tab icon?**

**A.** Use `tabBarBadge` in the screen's `options`. For dynamic badges: connect to your state (Zustand, Redux): `tabBarBadge: cartCount > 0 ? cartCount : undefined`. Setting to `undefined` removes the badge entirely (pass `0` shows "0" badge — pass `undefined` to hide it). Style with `tabBarBadgeStyle`.

**Q3. How does each tab maintain its own navigation stack?**

**A.** Wrap each Tab.Screen's component with its own Stack Navigator. Each Stack is independent. HomeTab has Stack [Home → ProductDetail]; CartTab has Stack [Cart → Checkout]. Switching tabs: the new tab's stack becomes active; the old tab's stack is preserved in memory (stays mounted). Tab state is preserved unless `unmountOnBlur: true`.

**Q4. How do you navigate to a specific screen inside another tab?**

**A.** `navigation.navigate('CartTab', { screen: 'Checkout', params: { orderId: '123' } })`. The first argument is the tab name, `screen` is the screen within that tab's stack, `params` are passed to that screen. Without `screen`, it navigates to the tab's current active screen (or root if first visit).

**Q5. What is `screenOptions` vs individual screen `options`?**

**A.** `screenOptions` on `Tab.Navigator` (or can be a function `({ route }) => ({...})`) sets defaults for ALL tabs. Individual `<Tab.Screen options={{}}>` overrides for that specific tab. For icons and badges, usually define icons in `screenOptions` with route name switching (`route.name`), and use individual `options` for per-tab differences like `tabBarBadge`.

## [67. Drawer Navigator](../04-navigation/67-drawer-navigator.md)

**Q. Tricky interview question**

**Q:** Drawer works in Expo Go but crashes in a bare CLI build with "Reanimated plugin not configured". Why?

**A.** Expo's Babel preset adds Reanimated's plugin automatically (in recent SDKs); bare CLI needs you to add `react-native-reanimated/plugin` manually (last in the plugin list), then reset Metro cache and rebuild native app. Expo Go also ships prebuilt native modules, which a bare build does not unless installed and pod-installed.

**Q1. Which libs does drawer need?**

**A.** `react-native-gesture-handler` and `react-native-reanimated` (plus screens + safe-area-context).

**Q2. How to open the drawer programmatically?**

**A.** `navigation.openDrawer()`, `closeDrawer()`, `toggleDrawer()` or `DrawerActions`.

**Q3. How to customize drawer UI?**

**A.** `drawerContent` prop with `DrawerContentScrollView`, `DrawerItemList`, `DrawerItem`.

**Q4. How to keep drawer on tablets always visible?**

**A.** `drawerType: 'permanent'` (conditionally, based on width via `useWindowDimensions`).

**Q5. How to hide a screen from the drawer menu?**

**A.** Use `drawerItemStyle: { display: 'none' }` in options, or custom `drawerContent` filtering routes.

## [68. Top Tab Navigator](../04-navigation/68-top-tab-navigator.md)

**Q. Tricky interview question**

**Q: Why does the content of a tab disappear/reset when I switch tabs, and why do all tabs load at once?**

**A.** By default, material-top-tabs render the **focused tab plus neighbours** for smooth swiping (options like `lazy` and `lazyPreloadDistance` control this). With `lazy: true`, a tab mounts the first time it is visited, and it **stays mounted** afterwards (state is preserved). If your content "resets", you probably passed an inline `component={() => ...}` — a new function each render creates a new component type, so React unmounts/remounts. Move the component outside or use `children` with stable references.

**Q1. Which package gives top tabs in React Navigation?**

**A.** `@react-navigation/material-top-tabs` (depends on `react-native-tab-view` and `react-native-pager-view`).

**Q2. How do you disable swiping?**

**A.** `screenOptions={{ swipeEnabled: false }}` on the navigator (or per-screen in `options`).

**Q3. How do you make many tabs scrollable?**

**A.** `tabBarScrollEnabled: true` and give each item a width via `tabBarItemStyle`.

**Q4. How to place a top tab navigator inside a stack screen?**

**A.** Use it as the `component` of a `Stack.Screen`; the stack header sits above the tabs. That is nesting (see topic 69).

**Q5. Difference between `createBottomTabNavigator` and top tabs?**

**A.** Bottom tabs = main app sections, no swipe by default, icons. Top tabs = swipeable sub-sections with an indicator, text labels.

## [69. Nested Navigators](../04-navigation/69-nested-navigators.md)

**Q. Tricky interview question**

**Q: You call `navigation.navigate('Details')` from a screen inside a tab, but `Details` is defined in the root stack. Does it work? And what if `Details` is inside a *sibling* navigator?**

**A.** Yes for the root stack: React Navigation first tries to handle the action in the **current** navigator, and if it cannot, it **bubbles up to the parent**. So root-level `Details` works and opens above the tabs (tab bar hidden). If `Details` is inside a *sibling* navigator, actions do not travel sideways/downwards into unknown navigators — you must target it with `navigate('ParentName', { screen: 'Details' })`. Note: nested screen exists only after the parent navigator is rendered; with `initial: false` you can control whether the nested initial route is also mounted (check docs for your version).

**Q1. What is a nested navigator?**

**A.** A navigator rendered as a screen (component) inside another navigator.

**Q2. How do you navigate to a screen in a nested navigator?**

**A.** `navigation.navigate('Parent', { screen: 'Child', params: {...} })`.

**Q3. What happens with the header when nesting?**

**A.** Each navigator can show a header, so you may get two. Set `headerShown: false` on the parent screen.

**Q4. How do params work with nesting?**

**A.** Params go to the screen you target. Pass them via `params` inside the nested `params`. Parent screens can read nested route info through `useRoute` of their own route only.

**Q5. Where should auth flow go?**

**A.** At the root: conditionally render different screens/navigators based on auth state (logged-in vs logged-out groups).

## [70. Navigation Props (navigate, goBack, push, replace)](../04-navigation/70-navigation-props-navigate-goback-push-replace.md)

**Q. Tricky interview question**

**Q: Stack is `[Home, Details(id:1)]`. You call `navigation.navigate('Details', {id: 2})` on Details. What is the stack? What with `push`?**

**A.** In **React Navigation 6**, `navigate` to the *same route name that is already focused* does **not** add a new screen; it updates params of the existing one -> stack `[Home, Details(id:2)]`. `push` always adds -> `[Home, Details(1), Details(2)]`. In **v7** `navigate` was changed to a stricter "go to existing route in history or add new" semantics, and `push` remains the explicit way to always add (check the v7 upgrade guide for your version). Interview tip: always say "depends on version — use push when you need a new instance".

**Q1. navigate vs push?**

**A.** `navigate` goes to a screen (re-using an existing one by name in many cases). `push` always adds a new instance on top (stack navigator only).

**Q2. replace vs navigate?**

**A.** `replace` swaps the current screen, so back goes to the previous one, not the replaced one. Used after login/payment.

**Q3. How do you go back N screens?**

**A.** `navigation.pop(n)` in a stack, or `popToTop()`; `goBack()` goes one.

**Q4. How to read params?**

**A.** Via `route.params` or `useRoute()`; set defaults with `initialParams`.

**Q5. How to prevent leaving a screen?**

**A.** `navigation.addListener('beforeRemove', e => e.preventDefault())` and ask user to confirm.

## [71. Passing Params Between Screens](../04-navigation/71-passing-params.md)

**Q. Tricky interview question**

**Q: A user is on Screen C (grandchild). They want to go back to Screen A (grandparent), skipping Screen B. How do you pass data back to Screen A?**

**A.** Three approaches: (1) **`navigation.popToTop()`** goes to root without passing data. (2) **`navigation.navigate('ScreenA', { result: data })`** — this pops to ScreenA and passes params. The navigate call finds ScreenA in the stack and pops everything above it, passing the new params. ScreenA should have a `useEffect` watching `route.params?.result`. (3) **Shared state (Zustand/Redux/Context)** — instead of passing params back, update global state in Screen C. Screen A reads from the store. This is the cleanest pattern for complex nested navigation results. Avoid option 2 for passing large data.

**Q1. How do you pass data between screens in React Navigation?**

**A.** `navigation.navigate('TargetScreen', { key: value, ... })` passes params. The target screen receives them via `route.params` (from the prop) or `useRoute().params` (hook). Params are in-memory objects — any JavaScript type is valid (strings, numbers, arrays, plain objects). Unlike web URLs, no serialization is needed for in-app navigation.

**Q2. What is `useRoute()` hook?**

**A.** `useRoute()` is a React Navigation hook that returns the current screen's `route` object: `{ name: 'ScreenName', params: { ... }, key: '...' }`. Equivalent to the `route` prop passed to screen components. Use it to access params without prop drilling: `const { params } = useRoute()`. Also useful in nested components that aren't directly screen components (can't receive the `route` prop directly).

**Q3. How do you set default param values for a screen?**

**A.** Two ways: (1) **In Screen definition**: `<Stack.Screen name="Detail" component={DetailScreen} initialParams={{ source: 'unknown', page: 1 }} />` — these are the defaults, overridden when navigate passes params. (2) **In component**: destructure with defaults: `const { productId, source = 'list' } = route.params ?? {}`. Both approaches are safe; `initialParams` is better for documenting expected params per screen.

**Q4. Can you pass a callback function as a route param?**

**A.** Technically yes, but it's strongly discouraged. React Navigation may warn about non-serializable params, deep linking breaks (can't serialize functions to URL), and state persistence (saving navigation state to disk) fails. Better alternative: (1) Use a ref in the parent screen and expose it via context. (2) Use a callback registered in Zustand/Redux. (3) Use `navigation.navigate()` back to parent with result data and `useEffect` to watch param changes.

**Q5. How do you update the current screen's params without navigating?**

**A.** `navigation.setParams({ key: newValue })` updates the current screen's params without navigating. Useful for: updating the header dynamically (e.g., selected item count in a filter screen), storing selection state in params so it's preserved during back/forward navigation. Example: in a filter screen, as user selects filters, `navigation.setParams({ selectedCount: filters.length })` — the header can show "Filters (3)" by reading `route.params.selectedCount`.

## [72. useNavigation Hook](../04-navigation/72-usenavigation-hook.md)

**Q. Tricky interview question**

**Q: You call `useNavigation()` inside a component that is rendered by a stack screen inside a tab. You call `navigation.openDrawer()` — the Drawer is the grandparent. Does it work?**

**A.** `useNavigation()` gives the navigation object of the *nearest* screen (the stack screen), which has stack methods. Navigator-specific methods like `openDrawer` exist only on navigation objects of that navigator type. However, React Navigation **forwards unknown navigator actions upward** for actions such as `openDrawer`/`toggleDrawer` (they are dispatched as actions and bubble to a navigator that can handle them), so it usually works; the safe approach is `navigation.getParent('DrawerId')?.openDrawer()` with an `id` set on the drawer navigator, or `navigation.dispatch(DrawerActions.openDrawer())`. Mention that TypeScript will complain unless you type the hook.

**Q1. Why use `useNavigation` instead of the prop?**

**A.** Non-screen components don't get `navigation`; the hook avoids prop drilling.

**Q2. Does `useNavigation` work outside `NavigationContainer`?**

**A.** No — error "Couldn't find a navigation object". Use `createNavigationContainerRef` for outside access.

**Q3. How to navigate from outside React (e.g. an axios 401 interceptor)?**

**A.** `const navigationRef = createNavigationContainerRef(); <NavigationContainer ref={navigationRef}>` then `if (navigationRef.isReady()) navigationRef.navigate('Login')`.

**Q4. Is `useNavigation` the same object as the screen's prop?**

**A.** Yes, for that screen. In nested components it is the nearest screen's navigation.

**Q5. How do you access the parent navigator?**

**A.** `navigation.getParent()` (optionally with an id).

## [73. useRoute Hook](../04-navigation/73-use-route-hook.md)

**Q. Tricky interview question**

**Q: Stack में Home -> Detail(id=1) -> Detail(id=2) है। Detail के अंदर `useRoute().params.id` क्या देगा, और ऊपर वाली Detail का id क्या रहता है?**

**A.** अगर दूसरी Detail `navigation.push('Detail', {id:2})` से बनी है तो stack में दो अलग screen instances हैं, हर एक का अपना `route.key` और अपने params। `useRoute()` हमेशा **उस component की अपनी screen** का route देता है, पूरे stack का नहीं — इसलिए ऊपर वाली Detail `id=2` और नीचे वाली `id=1` देखती है। `navigate` का behaviour (नई instance बनाना या मौजूदा को reuse/update करना) React Navigation v6 और v7 में अलग है, इसलिए नई instance चाहिए तो `push` use करो और अपने version के docs देखो।

**Q1. `useRoute` और `route` prop में क्या फर्क है?**

**A.** दोनों same object हैं। prop सिर्फ screen component को मिलता है; hook किसी भी nested function component में मिलता है।

**Q2. क्या `useRoute` class component में चलता है?**

**A.** नहीं, hooks सिर्फ function components में हैं। Class में `this.props.route` use करो या `withNavigation`-style wrapper बनाओ।

**Q3. `route.key` किसलिए है?**

**A.** हर screen instance की unique id। `setParams` को दूसरी screen के लिए `{source: key}` देने या state restore में काम आती है।

**Q4. `useRoute` और `useNavigation` में फर्क?**

**A.** `useRoute` = "मैं कहाँ हूँ और मुझे क्या data मिला" (read). `useNavigation` = "अब कहाँ जाऊँ" (actions: navigate, goBack, setParams).

**Q5. Params बदलने पर component re-render होता है?**

**A.** हाँ, `setParams` के बाद route object बदलता है और `useRoute` वाले components re-render होते हैं।

## [74. Deep Linking](../04-navigation/74-deep-linking.md)

**Q1. What is deep linking and what are the two types?**

**A.** Deep linking opens a specific screen in your app via a URL. (1) **Custom scheme** (`myapp://product/123`): app registers `myapp://` as its URL scheme — only works if app is installed. (2) **Universal Links (iOS) / App Links (Android)** (`https://myapp.com/product/123`): uses regular https URLs — if app installed, opens app; if not, opens website as fallback. Universal/App Links require a verification file on your server (`apple-app-site-association` for iOS, `assetlinks.json` for Android).

**Q2. How does React Navigation handle deep links?**

**A.** React Navigation's `NavigationContainer` accepts a `linking` prop with `prefixes` (which URL schemes/domains to handle) and `config` (maps URL patterns to screen names and params). `'product/:productId'` maps `/product/123` to the ProductDetail screen with `{ productId: '123' }` as route params. React Navigation parses the URL and navigates automatically when the app is opened via a deep link.

**Q3. How do you test deep links during development?**

**A.** iOS Simulator: `xcrun simctl openurl booted "myapp://product/123"`. Android Emulator: `adb shell am start -W -a android.intent.action.VIEW -d "myapp://product/123"`. Expo CLI: `npx uri-scheme open "myapp://product/123" --ios`. In Expo Go: use the "Enter URL manually" option. Always test the killed state (app fully closed when link is tapped) — this is where bugs often hide.

**Q4. What is the difference between `getInitialURL` and `Linking.addEventListener`?**

**A.** `Linking.getInitialURL()` — called once on app startup, returns the URL that launched the app (if app was opened FROM a link while in killed state). `Linking.addEventListener('url', callback)` — fires when a link arrives while the app is already running (background/foreground state). React Navigation's `linking` prop handles both automatically. You only need to call these directly for analytics tracking or custom handling.

## [75. Authentication Flow with Navigation](../04-navigation/75-auth-flow-navigation.md)

**Q. Tricky interview question**

**Q: User is on the HomeScreen and their session expires (API returns 401). Without the user doing anything, they should see the Login screen. How do you implement this?**

**A.** Set up an Axios (or Fetch) response interceptor that catches all 401 responses. In the interceptor: `useAuthStore.getState().logout()` — call the store's logout action directly (outside React, using Zustand's `getState()`). The logout action: deletes token from MMKV, sets `isLoggedIn = false`. The `RootNavigator` component reads `isLoggedIn` from Zustand. When it becomes `false`, React Navigation unmounts `AppNavigator` and mounts `AuthNavigator`. The user sees the Login screen — no button press needed. Key: `useAuthStore.getState()` is Zustand's way to access store outside React components (in interceptors, utilities).

**Q1. Why do we use conditional navigation for auth instead of navigating programmatically?**

**A.** Programmatic navigation (`navigation.navigate('Home')`) pushes a new screen onto the stack — the Login screen stays in history. User can press Back to return to Login. With conditional navigation: AuthStack and AppStack are different navigators. When `isLoggedIn` changes, the entire wrong navigator is UNMOUNTED and the correct one MOUNTED. No history of the previous state exists. This is the correct pattern for auth — the two states (logged-in vs logged-out) should never coexist in the navigation history.

**Q2. Where should you store the auth token?**

**A.** For most apps: MMKV (`react-native-mmkv`) — fast, synchronous, can be encrypted. For high-security apps (banking, fintech): `expo-secure-store` (Expo) or `react-native-keychain` (CLI) — stores in iOS Keychain / Android Keystore, survives app reinstall on iOS, hardware-backed encryption. Never store sensitive tokens in AsyncStorage (no encryption) or Redux state (no persistence).

**Q3. How do you persist auth state across app restarts?**

**A.** On login: save token to MMKV/Keychain. On app startup (`useEffect` in App.tsx): read token from storage, if exists set `isLoggedIn = true`, if not set to `false`. The `isLoading` flag prevents the login screen from flashing while checking. The `initializeAuth()` function handles this check. Token expires: on next API call, 401 received → interceptor calls `logout()` → `isLoggedIn = false` → Login screen.

**Q4. How do you handle deep linking to a protected screen?**

**A.** React Navigation's `linking` config maps URLs to screens. If the user deep links to `myapp://profile` while not logged in: the AuthNavigator is active, `Profile` screen isn't in it. React Navigation can't navigate there. Solution: (1) Store the intended deep link URL in state during auth. After successful login, navigate to the intended URL. (2) Or, use a "redirect after login" pattern: save the deep link path, after login, call `navigation.navigate(savedPath)`.

**Q5. What is the `isLoading` state in auth flow?**

**A.** When the app starts, auth state is unknown (`isLoggedIn = false` by default). Checking the stored token (even MMKV sync) takes a render cycle. Without `isLoading`: user sees Login screen for one frame before switching to Home — the "flash of unauthenticated content" (FOUC equivalent). With `isLoading = true` initially: app shows SplashScreen or ActivityIndicator until `initializeAuth()` completes. `isLoading` starts `true`, becomes `false` after token check. This prevents the login screen flash.

## [76. Navigation Lifecycle](../04-navigation/76-navigation-lifecycle.md)

**Q. Tricky interview question**

**Q: Stack में A -> B है। B पर `console.log` वाला `useEffect(() => { log('A mounted') }, [])` A में है। B से goBack करें तो क्या A का log फिर छपेगा?**

**A.** नहीं। A कभी unmount नहीं हुई थी, सिर्फ blur हुई थी, इसलिए mount effect दोबारा नहीं चलता। A का `focus` event और `useFocusEffect` चलेगा। अगर A को `replace` से बदला जाता तो A unmount होती। Tab navigator में भी screens (lazy mount के बाद) mounted रहती हैं।

**Q1. `useEffect` और `useFocusEffect` में फर्क?**

**A.** `useEffect` component lifecycle (mount/unmount) से बंधा है, `useFocusEffect` navigation focus/blur से। screen mounted रहकर भी बार-बार focus हो सकती है।

**Q2. `useIsFocused` कब use करें?**

**A.** जब render में boolean चाहिए (जैसे focused हो तभी `<Camera active>`)। यह focus बदलने पर re-render कराता है, इसलिए side-effects के लिए `useFocusEffect` बेहतर है।

**Q3. `beforeRemove` क्या करता है?**

**A.** screen हटने से ठीक पहले चलता है; `e.preventDefault()` से रोककर confirmation दिखा सकते हैं, फिर `navigation.dispatch(e.data.action)` से जारी करते हैं।

**Q4. Screen कब सच में unmount होती है?**

**A.** जब वह stack से pop/replace/reset से हटे। आगे navigate या tab बदलने से नहीं।

**Q5. `freezeOnBlur` क्या है?**

**A.** `react-native-screens` का option जो blur हुई screens का re-render रोक देता है (performance)। Native stack में `freezeOnBlur: true` से enable होता है; version-dependent, docs देखो।

## [77. Expo Router (File-based Routing)](../04-navigation/77-expo-router-file-based-routing.md)

**Q. Tricky interview question**

**Q: `app/(tabs)/profile.tsx` और `app/profile.tsx` दोनों हों तो क्या होगा?**

**A.** दोनों का URL `/profile` बनता है (group `(tabs)` URL में नहीं आता) — conflict/ambiguity होती है और Expo Router warn या error देता है। Group sibling routes का नाम unique रखो।

**Q1. Expo Router क्या है और किस पर बना है?**

**A.** File-based router, React Navigation के ऊपर; navigators वही हैं, config files से बनती है।

**Q2. `_layout.tsx` क्या करता है?**

**A.** अपने folder की screens के लिए navigator (Stack/Tabs/Drawer/Slot) define करता है और shared UI/providers रखने की जगह है।

**Q3. Dynamic route कैसे बनाते हैं?**

**A.** File का नाम `[id].tsx`; params `useLocalSearchParams()` से।

**Q4. Deep linking के लिए क्या चाहिए?**

**A.** `app.json` में `scheme`; Router बाकी mapping खुद करता है। Universal/App Links के लिए domain verification अलग से।

**Q5. Expo Go में चलता है?**

**A.** हाँ (SDK के साथ आने वाले modules), पर custom native modules पर development build चाहिए।

## [78. Expo Router vs React Navigation](../04-navigation/78-expo-router-vs-react-navigation.md)

**Q. Tricky interview question**

**Q: "Expo Router से performance बेहतर होता है" — सही है?**

**A.** नहीं। दोनों का native stack और runtime एक ही है, इसलिए raw performance में बड़ा फर्क नहीं। फायदे developer-experience, deep link और web में हैं। (Expo Router में routes lazy load हो सकते हैं और bundle-splitting web पर काम आती है, पर यह "हमेशा तेज़" का दावा नहीं है। Measure करो।)

**Q1. दोनों में मुख्य फर्क?**

**A.** React Navigation code-based config; Expo Router file-based, उसी के ऊपर बना।

**Q2. Existing React Navigation ऐप को migrate करना चाहिए?**

**A.** ज़रूरी नहीं। फायदा (deep links/web) बड़ा हो और team तैयार हो तभी; migration में screen names, params और auth flow दोबारा लिखने पड़ते हैं।

**Q3. Typed navigation दोनों में कैसे?**

**A.** React Navigation: `ParamList` types + `RouteProp`. Expo Router: `experiments.typedRoutes` से generated types (version-dependent)।

**Q4. Expo Router में custom navigator?**

**A.** `withLayoutContext` से React Navigation navigator को wrap कर सकते हैं।

**Q5. कौन सा interview में default चुनें?**

**A.** "नया Expo ऐप = Expo Router (Expo की recommendation); पुराना/dynamic ऐप या heavy customization = React Navigation" — कारण के साथ।
