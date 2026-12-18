# Device Features Q&A

## Important scenario Q&A

**Q. A camera permission is denied permanently. What does the UI do?**

**A.** Explain what is unavailable, offer a settings route where appropriate and keep alternate flows usable. Test denied and later-granted states.

## [100. Permissions Handling](../06-device-features/100-permissions-handling.md)

**Q. Tricky interview question**

On iOS the user denied location once. Your button calls `requestForegroundPermissionsAsync()` again. What happens?

**A.** Nothing visible — iOS shows the system prompt only **once**. The call returns `denied` immediately with `canAskAgain: false`. The only path is `Linking.openSettings()` and re-checking on return. (On Android a second deny also leads to the same "blocked" state.)

हिंदी: iOS prompt सिर्फ़ एक बार दिखाता है; दोबारा request करने पर तुरंत `denied` और `canAskAgain:false` मिलता है। अब सिर्फ़ Settings का रास्ता है।

**Q1. `denied` और `blocked` में क्या फ़र्क है?**

**A.** Denied = अभी मना किया पर `canAskAgain` true हो सकता है; blocked = `canAskAgain` false, prompt नहीं आएगा, Settings चाहिए।

**Q2. Permission कब माँगनी चाहिए?**

**A.** Just-in-time — feature की ज़रूरत पर, पहले "pre-permission" explanation screen के साथ।

**Q3. Settings खोलने का API?**

**A.** `Linking.openSettings()` (React Native core)।

**Q4. Android 13 में कौन सी नई permission आई?**

**A.** `POST_NOTIFICATIONS` runtime permission; साथ ही photo/video के granular media permissions।

**Q5. Expo में usage description कहाँ लिखते हैं?**

**A.** `app.json` में config plugin options (जैसे `cameraPermission`) या `ios.infoPlist`।

## [101. Contacts — expo-contacts](../06-device-features/101-contacts-expo-contacts.md)

**Q. Tricky interview question**

`getContactsAsync()` is called with no `fields`. You render `item.phoneNumbers[0].number`. What happens?

**A.** Only the base fields (like `id`, `name`) come back; `phoneNumbers` is `undefined` because it was not requested, so the app crashes with "cannot read property '0' of undefined". Fix: request `Contacts.Fields.PhoneNumbers` and use optional chaining.

हिंदी: `fields` न दें तो `phoneNumbers` आता ही नहीं, इसलिए `undefined[0]` पर crash होता है। Fields माँगें और `?.` इस्तेमाल करें।

**Q1. Contacts कैसे paginate करें?**

**A.** `pageSize` + `pageOffset` दें और `hasNextPage` देखें।

**Q2. iOS पर permission text कहाँ लिखते हैं?**

**A.** `NSContactsUsageDescription`; Expo में plugin option `contactsPermission`।

**Q3. नया contact जोड़ने के दो तरीके?**

**A.** `addContactAsync` (सीधे) और `presentFormAsync` (system form, user save करता है)।

**Q4. Contact data private क्यों है?**

**A.** यह third-party लोगों का personal data है; Play Store/App Store policies में स्पष्ट consent और कारण ज़रूरी है।

**Q5. Contact को नाम से कैसे खोजें?**

**A.** `getContactsAsync({ name: 'Raj' })`।

## [102. Calendar — expo-calendar](../06-device-features/102-calendar-expo-calendar.md)

**Q. Tricky interview question**

`createEventAsync` works on iOS but throws on Android with the same code. Why?

**A.** Common causes: (1) no `timeZone` (Android requires it), (2) the chosen calendar isn't writable / calendar id is iOS default fetched via `getDefaultCalendarAsync`, which doesn't exist on Android, (3) `WRITE_CALENDAR` permission not declared. Fix: pass `timeZone`, pick `allowsModifications` calendar, and guard iOS-only calls.

हिंदी: Android पर `timeZone` और writable calendar ज़रूरी है; iOS-only API (`getDefaultCalendarAsync`) वहाँ नहीं चलता।

**Q1. Calendar permission कैसे माँगते हैं?**

**A.** `Calendar.requestCalendarPermissionsAsync()`; reminders (iOS) के लिए `requestRemindersPermissionsAsync()`।

**Q2. Event delete कैसे करें?**

**A.** `Calendar.deleteEventAsync(eventId)`.

**Q3. Permission के बिना event जोड़ने का तरीका?**

**A.** `Calendar.createEventInCalendarAsync(details)` system UI खोलता है जहाँ user खुद save करता है।

**Q4. Alarm कैसे लगाएँ?**

**A.** Event में `alarms: [{ relativeOffset: -120 }]` (मिनटों में, event से पहले)।

**Q5. Reminders Android पर क्यों नहीं?**

**A.** Android में reminders का system API अलग से नहीं है; expo-calendar का Reminders feature iOS-only है।

## [103. Accelerometer + Gyroscope](../06-device-features/103-accelerometer-gyroscope.md)

**Q. Tricky interview question**

A phone lies still on a table. What values does the accelerometer report, and why is `z` not 0?

**A.** About `{x: 0, y: 0, z: ±1}` in g units. The accelerometer measures **proper acceleration including gravity**, so a resting device feels 1g upward from the table. A free-falling phone would read ~0. To get motion without gravity use `DeviceMotion` (`acceleration` vs `accelerationIncludingGravity`).

हिंदी: Accelerometer gravity समेत नापता है, इसलिए आराम में भी z लगभग ±1g आता है; free fall में ~0।

**Q1. Accelerometer vs Gyroscope?**

**A.** Accelerometer = रैखिक acceleration (+gravity); Gyroscope = घूमने की गति (rad/s)।

**Q2. Shake कैसे detect करते हैं?**

**A.** Magnitude `sqrt(x²+y²+z²)` threshold (~1.8g) से ज़्यादा + cooldown।

**Q3. Sensor availability कैसे जाँचें?**

**A.** `await Accelerometer.isAvailableAsync()`।

**Q4. Update interval क्यों मायने रखता है?**

**A.** कम interval = ज़्यादा smooth पर ज़्यादा battery/CPU; ज़रूरत भर रखें।

**Q5. Angle कैसे निकालें?**

**A.** Gyroscope rate को dt से गुणा करके जोड़ें (drift होगा) या sensor fusion/`DeviceMotion`।

## [104. Biometric Authentication](../06-device-features/104-biometric-authentication.md)

**Q. Tricky interview question**

`authenticateAsync` returns `{ success: false, error: 'user_cancel' }`. Should you show "Wrong fingerprint"?

**A.** No. `user_cancel` means the user dismissed the prompt; a wrong fingerprint is `authentication_failed` (usually the OS retries inside the prompt). Cancel, lockout (`lockout`), not enrolled (`not_enrolled`) and fallback (`user_fallback`) each need different UX — e.g. show PIN login for `user_fallback`/`lockout`, do nothing for `user_cancel`.

हिंदी: `user_cancel` का मतलब user ने prompt बंद किया, गलत fingerprint नहीं। हर error code का अलग UX होना चाहिए।

**Q1. Biometric डेटा app को मिलता है?**

**A.** नहीं। OS सिर्फ़ success/failure बताता है; template secure hardware में रहता है।

**Q2. Biometric से token कैसे सुरक्षित रखें?**

**A.** Token `expo-secure-store` में रखें; पढ़ने से पहले biometric gate लगाएँ (या `requireAuthentication` option, platform support जाँचें)।

**Q3. Fallback कैसे दें?**

**A.** `disableDeviceFallback: false` (device PIN), या app का अपना PIN/password screen।

**Q4. Enrolled न हो तो?**

**A.** `isEnrolledAsync()` false -> user को Settings में biometric जोड़ने को कहें या PIN login दें।

**Q5. Android में weak vs strong biometric?**

**A.** `getEnrolledLevelAsync()` से पता चलता है; sensitive कामों के लिए strong चाहिए।

## [105. Face ID + Touch ID](../06-device-features/105-face-id-touch-id.md)

**Q. Tricky interview question**

`supportedAuthenticationTypesAsync()` returns `[2]` on an iPhone, but `isEnrolledAsync()` returns `false`. What does it mean and what do you show?

**A.** `[2]` = `FACIAL_RECOGNITION`: the hardware supports Face ID, but the user has **not set up** Face ID in iOS Settings. So you must not call it expecting success; show "Set up Face ID in Settings" (with `Linking.openSettings()`) or use the passcode/password login.

हिंदी: `[2]` यानी hardware Face ID का है, पर user ने enroll नहीं किया। उसे Settings जाने को कहें या password login दें।

**Q1. `AuthenticationType` के values क्या हैं?**

**A.** `FINGERPRINT = 1`, `FACIAL_RECOGNITION = 2`, `IRIS = 3`।

**Q2. Face ID की permission string क्यों चाहिए?**

**A.** iOS इसे privacy के लिए अनिवार्य करता है; बिना string के Face ID कभी काम नहीं करता या review में reject होता है।

**Q3. Face ID और Touch ID में कौन ज़्यादा सुरक्षित?**

**A.** Apple दोनों को secure मानता है (Secure Enclave); Face ID की false-match दर बहुत कम, पर पसंद/उपयोग-संदर्भ पर निर्भर।

**Q4. Fallback कैसे काम करता है?**

**A.** कुछ fail के बाद iOS device passcode माँगता है; `fallbackLabel` button का text बदलता है।

**Q5. Simulator में कैसे test करें?**

**A.** Xcode Simulator -> Features -> Face ID -> Enrolled, फिर "Matching Face" / "Non-matching Face"।

## [106. Barcode + QR Scanner](../06-device-features/106-barcode-qr-scanner.md)

**Q. Tricky interview question**

**Q: You set `setScanned(true)` inside `onBarcodeScanned` but the alert still shows twice. Why?**

**A.** `setState` is asynchronous/batched. Before the re-render happens, the camera already fired a second callback with the old `scanned === false` closure. Fix with a `useRef` flag (updates synchronously) — `if (lockRef.current) return; lockRef.current = true;`.

**Q1. Which package scans QR codes in modern Expo?**

**A.** `expo-camera` — `CameraView` with `onBarcodeScanned` and `barcodeScannerSettings`. `expo-barcode-scanner` is deprecated.

**Q2. How do you scan only QR codes?**

**A.** `barcodeScannerSettings={{ barcodeTypes: ['qr'] }}`.

**Q3. How do you handle denied permission?**

**A.** Check `permission.granted`; if `canAskAgain` is false, show a message and call `Linking.openSettings()`.

**Q4. How to scan a QR from a gallery image?**

**A.** `CameraView.scanFromURLAsync(uri, ['qr'])` is available in expo-camera (check docs for your SDK); pick the image with `expo-image-picker`.

**Q5. Scanner in CLI app without Expo?**

**A.** `react-native-vision-camera` with `useCodeScanner`, or install expo modules in the bare app and use `expo-camera`.

## [107. Audio + Video Playback](../06-device-features/107-audio-video-playback.md)

**Q. Tricky interview question**

**Q: In a Reels list of 50 videos, the app crashes with out-of-memory. Why and how to fix?**

**A.** Each `useVideoPlayer` holds a native decoder + buffers. Creating 50 players at once exhausts memory. Fix: render player only for the visible item (and maybe next one to preload), use `FlatList` with `windowSize` small, `removeClippedSubviews`, and release players of off-screen items.

**Q1. Why is expo-av deprecated?**

**A.** It was one big package for audio + video with many bugs. Replaced by focused `expo-audio` and `expo-video` (hook based). Check your SDK docs for the removal version.

**Q2. How to stream HLS video?**

**A.** Pass an `.m3u8` URL to `useVideoPlayer`; both ExoPlayer and AVPlayer support HLS.

**Q3. How to play audio in background?**

**A.** Configure plugin/background modes (iOS `audio` background mode, Android foreground service) and set audio mode to keep playing; for full lock-screen controls use `setActiveForLockScreen`. Not run here — needs a dev build.

**Q4. How to show a seek bar?**

**A.** Use `useAudioPlayerStatus` for `currentTime`/`duration`, a Slider, and `player.seekTo(value)`.

**Q5. Do these work in Expo Go?**

**A.** Basic playback works in Expo Go; background/PiP config plugins require a development build.

## [108. Video Recording](../06-device-features/108-video-recording.md)

**Q. Tricky interview question**

**Q: `const v = await cameraRef.current.recordAsync(); console.log('started')` — when does "started" print?**

**A.** Only after recording finishes (stop, maxDuration or error), because `recordAsync` resolves with the final file. So don't put "recording started" UI updates after the await — set state before it.

**Q1. How to record video in Expo?**

**A.** `CameraView` with `mode="video"` + `recordAsync()`/`stopRecording()`.

**Q2. How to limit duration/size?**

**A.** `recordAsync({ maxDuration, maxFileSize })`.

**Q3. Where is the file stored?**

**A.** In app cache (`uri` file://). Move with `expo-file-system` or save to gallery with `expo-media-library`.

**Q4. How to switch front/back camera?**

**A.** Change the `facing` prop ('front' | 'back').

**Q5. How to upload the video?**

**A.** Use `fetch` with `FormData` (`{ uri, name, type: 'video/mp4' }`) or a resumable upload to S3 with a pre-signed URL.

## [109. Background Tasks](../06-device-features/109-background-tasks.md)

**Q. Tricky interview question**

You registered a background fetch with `minimumInterval: 60` (1 min) and `stopOnTerminate: false`. On iPhone, after you swipe the app away, does it run every minute?

**A.** No. (1) `minimumInterval` is only a **minimum hint**; Android clamps to ~15 min and iOS chooses its own (often hours). (2) On iOS, if the user **force-quits** the app, the OS won't relaunch it for background fetch. (3) `stopOnTerminate` is Android-only. For real-time updates use **push notifications**, not background fetch.

हिंदी: न्यूनतम अंतराल सिर्फ़ संकेत है; iOS में swipe-kill के बाद task नहीं चलता; `stopOnTerminate` सिर्फ़ Android का है। Real-time के लिए push use करें।

**Q1. Background task और foreground service में फ़र्क?**

**A.** Background task OS के अनुसार कभी-कभी चलता है; foreground service (Android) notification के साथ लगातार चलती है (जैसे music, navigation)।

**Q2. `defineTask` global scope में क्यों?**

**A.** OS app को headless जगाता है; तब React tree नहीं बनता, सिर्फ़ JS bundle evaluate होता है, इसलिए task पहले से defined होना चाहिए।

**Q3. Background में location या download के लिए क्या?**

**A.** Location के लिए `Location.startLocationUpdatesAsync` (background permission) और downloads के लिए `expo-file-system` का background-capable download (platform सीमा के साथ)।

**Q4. SDK 53+ में क्या बदला?**

**A.** `expo-background-fetch` deprecated; `expo-background-task` आया, interval minutes में और task का return value ज़रूरी नहीं।

**Q5. Test कैसे करें?**

**A.** Android: adb से WorkManager job trigger; iOS: Xcode -> Debug -> Simulate Background Fetch।

## [110. App State (foreground/background)](../06-device-features/110-app-state-foreground-background.md)

**Q. Tricky interview question**

On iOS, the user taps "Allow" on a location permission dialog. Your `AppState` listener refetches whenever state becomes `active`. Why do you see an unexpected refetch?

**A.** When a system dialog appears, iOS moves the app `active -> inactive`, and after dismissal `inactive -> active`. Your handler treats that as "came to foreground" and refetches. Fix: refetch only on `background -> active` (track previous state in a ref) and debounce.

हिंदी: System dialog से iOS में `active -> inactive -> active` होता है, जो असली foreground नहीं है। सिर्फ़ `background -> active` पर refetch करें।

**Q1. AppState के कितने values हैं?**

**A.** `active`, `background`, `inactive` (iOS), और कभी-कभी `unknown`।

**Q2. AppState और navigation focus में फ़र्क?**

**A.** AppState पूरे app का lifecycle है; focus एक screen का (`useFocusEffect`)। App background से लौटे तो screen focus नहीं बदलता।

**Q3. Listener कैसे हटाएँ?**

**A.** `addEventListener` जो subscription लौटाता है उस पर `.remove()`।

**Q4. Background में timer चलता है?**

**A.** नहीं भरोसेमंद नहीं; OS JS को suspend कर सकता है। समय का हिसाब `Date.now()` के अंतर से लगाएँ।

**Q5. App lock कैसे बनाएँ?**

**A.** background होने का समय सहेजें; `active` पर अंतर threshold से ज़्यादा हो तो lock screen/biometric दिखाएँ।

## [111. NetInfo — Network State](../06-device-features/111-netinfo-network-state.md)

**Q. Tricky interview question**

The phone is on hotel WiFi that needs a login page (captive portal). What are `isConnected` and `isInternetReachable`?

**A.** `isConnected: true` (it is attached to the WiFi) but `isInternetReachable: false` (the reachability ping fails because the portal intercepts traffic). That's why only checking `isConnected` shows "online" while every API fails. (While the first check is running `isInternetReachable` may be `null`.)

हिंदी: Captive portal में `isConnected` true पर `isInternetReachable` false आता है। इसलिए दोनों जाँचें।

**Q1. `isConnected` और `isInternetReachable` में फ़र्क?**

**A.** पहला network से जुड़ाव, दूसरा असली internet पहुँच (reachability check)।

**Q2. `NetInfo.fetch` vs `addEventListener`?**

**A.** `fetch` एक बार की स्थिति देता है; `addEventListener` हर बदलाव पर callback देता है और unsubscribe function लौटाता है।

**Q3. WiFi vs cellular कैसे पहचानें?**

**A.** `state.type === 'wifi'` / `'cellular'`; cellular पर `details.cellularGeneration` और `details.isConnectionExpensive`।

**Q4. Offline-first app कैसे बनाएँ?**

**A.** Local cache (SQLite/MMKV), write को queue करें, online होते ही flush करें, React Query का `onlineManager` को NetInfo से जोड़ें।

**Q5. Reachability URL बदल सकते हैं?**

**A.** हाँ, `NetInfo.configure({ reachabilityUrl: 'https://yourapi/ping', reachabilityTest: async (r) => r.status === 204 })`।

## [112. Clipboard API](../06-device-features/112-clipboard-api.md)

**Q. Tricky interview question**

```jsx
Clipboard.setStringAsync('A');
const t = await Clipboard.getStringAsync();
console.log(t);
```
Is `t` guaranteed to be `'A'`?

**A.** Not guaranteed. `setStringAsync` returns a Promise and was **not awaited**, so `getStringAsync` may run before the write finishes and return the old clipboard value. Use `await Clipboard.setStringAsync('A')` first. (Also, clipboard content can be changed by other apps at any time.)

हिंदी: `setStringAsync` को await नहीं किया, इसलिए `get` पुरानी value दे सकता है। पहले `await` करें।

**Q1. React Native का built-in `Clipboard` कहाँ गया?**

**A.** Core से हटा दिया गया (lean core); अब `expo-clipboard` या `@react-native-clipboard/clipboard`।

**Q2. Clipboard में image copy हो सकती है?**

**A.** हाँ, `expo-clipboard` में `setImageAsync` / `getImageAsync` (base64) जैसे APIs हैं; platform सीमाएँ देखें।

**Q3. Paste से पहले `hasStringAsync` क्यों?**

**A.** Clipboard खाली है या नहीं पता चलता है और iOS 14+ में paste-banner से बचाव होता है।

**Q4. Clipboard में sensitive डेटा क्यों ख़तरनाक?**

**A.** कोई भी foreground app (या Universal Clipboard से दूसरे Apple devices) उसे पढ़ सकता है।

**Q5. Clipboard बदलाव कैसे सुनें?**

**A.** `Clipboard.addClipboardListener(cb)` — subscription पर `.remove()`; (iOS/Android पर सीमाएँ, docs देखें)।

## [113. Share API](../06-device-features/113-share-api.md)

**Q. Tricky interview question**

```jsx
const r = await Share.share({ message: 'Hi', url: 'https://x.com' });
console.log(r.action);
```
Android पर user ने WhatsApp चुना। Message में link आएगा क्या?

**A.** Android पर `url` ignore होता है, इसलिए सिर्फ "Hi" जाएगा। iOS पर link भी जाएगा। इसलिए cross-platform code में link को `message` में जोड़ना चाहिए। साथ ही Android पर `action` हमेशा `sharedAction` आ सकता है, चाहे user ने असल में भेजा हो या नहीं, इसे delivery proof न मानो।

**Q1. Share API क्या है?**

**A.** Core RN module जो OS की native share sheet खोलता है। Install नहीं चाहिए।

**Q2. Share.share के parameters क्या हैं?**

**A.** पहला: `{ message, url (iOS), title (Android) }`। दूसरा: `{ dialogTitle, subject, excludedActivityTypes, tintColor }` जैसे options।

**Q3. File कैसे share करोगे?**

**A.** Expo में `expo-sharing`, CLI में `react-native-share`। Core `Share` सिर्फ text/URL के लिए है।

**Q4. User ने cancel किया यह कैसे पता चलेगा?**

**A.** `result.action === Share.dismissedAction`; iOS पर भरोसेमंद, Android पर सीमित।

**Q5. Share sheet का style बदल सकते हैं?**

**A.** नहीं, यह OS की sheet है; सिर्फ कुछ options (iOS `tintColor`, Android `dialogTitle`) बदलते हैं।

## [114. Linking API (Open URLs, Maps, Phone)](../06-device-features/114-linking-api-open-urls-maps-phone.md)

**Q. Tricky interview question**

```jsx
const ok = await Linking.canOpenURL('whatsapp://send?text=Hi');
if (ok) Linking.openURL('whatsapp://send?text=Hi');
```
WhatsApp installed है फिर भी iOS पर `ok === false`। क्यों?

**A.** iOS custom scheme को `canOpenURL` से query करने के लिए Info.plist के `LSApplicationQueriesSchemes` में scheme declare करना होता है, privacy के कारण। Android 11+ पर भी package visibility (`<queries>`) चाहिए। Declare करने के बाद `true` आएगा। (Expo में app.json की `ios.infoPlist` से, और dev build rebuild करना पड़ता है।)

**Q1. Linking से क्या-क्या खोल सकते हैं?**

**A.** http(s), tel, mailto, sms, geo/maps, custom app schemes और app settings।

**Q2. `getInitialURL` और `addEventListener('url')` में फर्क?**

**A.** पहला app बंद होने पर जिस URL से खुला उसे देता है, दूसरा app चल रहा हो तब आने वाले URL सुनता है।

**Q3. `canOpenURL` क्यों fail होता है?**

**A.** iOS में Info.plist, Android 11+ में `<queries>` declaration नहीं है।

**Q4. `Linking` और `expo-linking` में फर्क?**

**A.** `expo-linking` में `createURL`, `parse` जैसे helpers हैं जो scheme/Expo Go का ध्यान रखते हैं।

**Q5. Web page app के अंदर खोलना हो तो?**

**A.** `expo-web-browser` (in-app browser) use करो; `Linking.openURL` बाहरी browser खोलता है।

## [115. Haptics (Vibration)](../06-device-features/115-haptics-vibration.md)

**Q. Tricky interview question**

```jsx
Vibration.vibrate([0, 500, 200, 500]);
```
यह Android और iOS पर क्या करेगा?

**A.** Android पर pattern `[wait, vibrate, wait, vibrate]` है: तुरंत शुरू, 500ms buzz, 200ms रुकना, 500ms buzz। iOS पर duration/pattern ignore होता है; सिर्फ एक fixed छोटा कंपन मिलता है (और pattern repeat जैसा व्यवहार नहीं)। इसीलिए cross-platform feedback के लिए `expo-haptics` बेहतर है।

**Q1. Haptics और Vibration में फर्क?**

**A.** Haptics छोटे, प्रकार वाले feedback (impact/notification/selection) देता है; Vibration सिर्फ motor को duration के लिए चलाता है।

**Q2. Haptics के प्रकार?**

**A.** Impact (Light/Medium/Heavy/Rigid/Soft), Notification (Success/Warning/Error), Selection।

**Q3. Device सपोर्ट न करे तो?**

**A.** Call चुपचाप कुछ नहीं करता, फिर भी try/catch रखना अच्छा है।

**Q4. Accessibility का ध्यान कैसे?**

**A.** Toggle दो और haptic को एकमात्र feedback मत बनाओ, visual भी रखो।

**Q5. Android permission?**

**A.** `VIBRATE` permission; Expo इसे खुद जोड़ता है, CLI में manifest में लिखो।

## [116. Brightness + Screen](../06-device-features/116-brightness-screen.md)

**Q. Tricky interview question**

`setBrightnessAsync(1)` बुलाने के बाद user app बंद करके home screen पर गया। Android और iOS पर brightness क्या रहेगी?

**A.** Android पर यह सिर्फ app window की brightness है, app छोड़ते ही system brightness लौट आती है। iOS पर यह system-wide value बदलती है, इसलिए app छोड़ने के बाद भी brightness 100% रह सकती है, जब तक आप खुद restore न करें (या user बदले)। इसीलिए iOS पर AppState/unmount में restore ज़रूरी है।

**Q1. `useKeepAwake` और `activateKeepAwakeAsync` में फर्क?**

**A.** पहला hook है (mount पर चालू, unmount पर बंद); दूसरा manual control देता है और tag से group कर सकते हैं।

**Q2. Brightness value range?**

**A.** 0 से 1 (float)।

**Q3. Orientation lock कब काम नहीं करता?**

**A.** app.json में `orientation: "portrait"` जैसी fixed value हो तो runtime unlock सीमित रहता है; "default" रखें।

**Q4. Keep awake का नुकसान?**

**A.** Battery drain और OLED burn-in; सिर्फ ज़रूरत पर लगाओ।

**Q5. Brightness permission क्यों?**

**A.** Android में system settings बदलने के लिए; app-level बदलाव के लिए Expo की permission API देखो और status handle करो।

## [117. Secure Storage (expo-secure-store)](../06-device-features/117-secure-storage-expo-secure-store.md)

**Q. Tricky interview question**

User app uninstall करके दोबारा install करता है। iOS पर पुराना token मिल गया और user logged-in दिखा। Android पर नहीं। क्यों?

**A.** iOS Keychain data app uninstall के बाद भी रह सकता है, जबकि Android पर app data के साथ हट जाता है। समाधान: पहली launch पर एक flag (AsyncStorage में) जाँचो और नहीं मिले तो Keychain के पुराने tokens साफ़ करो। साथ ही `WHEN_UNLOCKED_THIS_DEVICE_ONLY` इस्तेमाल से backup/restore का जोखिम कम होता है।

**Q1. SecureStore और AsyncStorage में फर्क?**

**A.** SecureStore encrypted (Keychain/Keystore) है और छोटे secrets के लिए; AsyncStorage plain text है और सामान्य data के लिए।

**Q2. Data types?**

**A.** सिर्फ strings; object के लिए JSON.stringify।

**Q3. Biometric से कैसे सुरक्षित करें?**

**A.** `requireAuthentication: true` option के साथ save।

**Q4. Web पर?**

**A.** Support नहीं; `Platform.OS === 'web'` पर fallback (जैसे memory/localStorage) रखो।

**Q5. Large data कहाँ?**

**A.** Encrypted SQLite/MMKV में रखो, और उसकी key SecureStore में।

## [118. SQLite in React Native](../06-device-features/118-sqlite-in-react-native.md)

**Q. Tricky interview question**

1000 rows insert करने हैं। (a) loop में 1000 `runAsync` बिना transaction, (b) एक transaction में 1000। कौन तेज़ और क्यों?

**A.** (b) बहुत तेज़। बिना transaction हर INSERT अपना अलग commit करता है और हर commit disk पर fsync कराता है, इसलिए धीमा। Transaction में सब writes एक commit में जाते हैं, और failure पर सब rollback होता है।

**Q1. SQLite vs AsyncStorage?**

**A.** SQLite structured, queryable, indexed, transactional है; AsyncStorage सरल key-value और बड़े data पर धीमा।

**Q2. SQL injection से कैसे बचें?**

**A.** Parameter binding (`?`), string concatenation कभी नहीं।

**Q3. Migration कैसे?**

**A.** `PRAGMA user_version` पढ़ो और version के हिसाब से ALTER/CREATE चलाओ।

**Q4. `getAllAsync`, `getFirstAsync`, `runAsync`, `execAsync` में फर्क?**

**A.** सब rows / पहली row / एक statement (insert/update, `lastInsertRowId`) / कई statements बिना params।

**Q5. Large datasets पर sync कैसे?**

**A.** Last-synced timestamp रखो, server से delta लाओ, transaction में upsert करो; बड़े sync के लिए WatermelonDB जैसी library।

## [119. Realm Database](../06-device-features/119-realm-database.md)

**Q. Tricky interview question**

```jsx
const tasks = useQuery(Task);
realm.write(() => { realm.create(Task, {...}); });
console.log(tasks.length);   // इसी line पर
```
`length` नई value दिखाएगा या पुरानी?

**A.** Realm collections live हैं, इसलिए write commit होते ही `tasks.length` में नई गिनती दिखती है। पर component का re-render अगले render cycle में होता है; इसलिए JSX में नई value बाद में दिखेगी। (Live होने का मतलब snapshot नहीं; loop में delete करते समय `.snapshot()` लेना चाहिए।)

**Q1. Realm vs SQLite?**

**A.** Realm object database है (SQL नहीं), live queries और कम boilerplate; SQLite SQL, ज़्यादा व्यापक tooling और स्थिर ecosystem।

**Q2. Live objects का क्या मतलब?**

**A.** Query results और objects DB से जुड़े रहते हैं; बदलने पर auto-update।

**Q3. Primary key क्या?**

**A.** Unique field (`_id`) जिससे object पहचाना और upsert होता है।

**Q4. Encryption कैसे?**

**A.** 64-byte key से AES-256; key को SecureStore में रखो।

**Q5. Sustainability जोखिम?**

**A.** MongoDB ने Device Sync/SDK deprecation बताई है; local-only उपयोग चलता है पर लंबी अवधि के लिए SQLite/WatermelonDB से तुलना करो।

## [120. WatermelonDB](../06-device-features/120-watermelondb.md)

**Q. Tricky interview question**

WatermelonDB में `database.get('products').query().fetch()` और `.observe()` में क्या फर्क है, और कब `fetch` ग़लत है?

**A.** `fetch()` एक बार की list देता है (snapshot) जो बाद में बदलाव पर अपडेट नहीं होती। `.observe()` Observable देता है जो हर बदलाव पर नई list emit करता है, इसलिए UI के लिए सही है। UI में `fetch` से state भरने पर data बदलने पर screen stale रहेगी; और बहुत बड़े table पर `fetch` सब कुछ memory में लाकर lazy-loading का फायदा खो देता है।

**Q1. WatermelonDB क्यों तेज़ है?**

**A.** Lazy loading, native thread पर SQLite और JSI adapter।

**Q2. SQLite से इसका संबंध?**

**A.** यह SQLite के ऊपर की layer है; storage SQLite ही है।

**Q3. Sync कैसे काम करता है?**

**A.** `pullChanges` (server से delta) और `pushChanges` (local बदलाव) के साथ `synchronize()`, `lastPulledAt` timestamp से।

**Q4. `withObservables` क्या करता है?**

**A.** Observable queries को component props से जोड़ता है ताकि डेटा बदलने पर component re-render हो।

**Q5. Realm और Watermelon में चुनाव?**

**A.** Realm: आसान API, पर vendor जोखिम; Watermelon: बहुत बड़े offline-first और custom sync के लिए, पर setup ज़्यादा।

## [91. Permissions in React Native](../06-device-features/91-permissions.md)

**Q. Tricky interview question**

**Q: A user denied camera permission twice on iOS. Now `request()` does nothing. How do you guide them to re-enable it?**

**A.** After the second denial on iOS, the permission is `BLOCKED` — `request()` silently does nothing (no dialog is shown). The ONLY way to fix this is: (1) Check status is `RESULTS.BLOCKED`. (2) Show a custom in-app dialog explaining WHY the camera is needed. (3) Provide a button that calls `Linking.openSettings()` (or `openSettings()` from react-native-permissions). This takes the user to the app's settings page where they can manually toggle camera access. (4) When the user comes back to the app (via `AppState` change), re-check the permission. This is the only flow — you cannot programmatically grant permissions. On Android, there's a third chance: "Never ask again" checkbox in the denial dialog; before that, `request()` works on the second attempt.

**Q1. What are the possible permission status values in React Native?**

**A.** Five values (from `react-native-permissions`): `GRANTED` — user allowed. `DENIED` — user denied (can still ask again, especially on Android). `BLOCKED` — user denied multiple times / selected "Never ask again" (only Settings can fix). `UNAVAILABLE` — feature doesn't exist on this device (e.g., camera on a device with no camera). `LIMITED` — iOS 14+ photo library partial access. In Expo modules, these map to `'granted'`, `'denied'`, `'undetermined'` (not yet asked), and need `Linking.openSettings()` when denied.

**Q2. What is the difference between foreground and background location?**

**A.** Foreground location** (`ACCESS_FINE_LOCATION` / `LOCATION_WHEN_IN_USE`): app can track location only while the user is actively using the app. **Background location** (`ACCESS_BACKGROUND_LOCATION` / `LOCATION_ALWAYS`): app can track location even when in background. Background location requires: (1) Additional permission declaration. (2) Google Play Store asks for a specific use case justification. (3) iOS requires `LOCATION_ALWAYS` permission + "Always" selected by user. (4) iOS 13+: user must first grant "While Using" then separately select "Always". Use case: delivery partner apps (Dunzo, Swiggy delivery side) need background tracking; Swiggy customer app only needs foreground.

**Q3. How do you declare permissions in an Expo app?**

**A.** In `app.json` under `expo.android.permissions` (array of Android permission strings) and `expo.ios.infoPlist` (object of iOS usage description keys). Example: `{ "expo": { "android": { "permissions": ["CAMERA", "ACCESS_FINE_LOCATION"] }, "ios": { "infoPlist": { "NSCameraUsageDescription": "To scan QR codes" } } } }`. EAS Build uses these to generate the correct native files. With `expo-*` modules, some permissions are added automatically when you install the module.

**Q4. Why is it bad practice to request all permissions at app startup?**

**A.** (1) Users see a barrage of permission dialogs before understanding the app's value — they click "Deny" reflexively. (2) Denied permissions at startup = feature broken when needed later, frustrating UX. (3) App stores penalize apps with excessive permissions (both Google Play and App Store review processes). (4) Users' trust: "Why does a calculator need my location?" Best practice: request permission exactly when the user triggers the feature — the context makes the request feel natural and justified.

**Q5. How do you handle the case where the user comes back from Settings after enabling a permission?**

**A.** Use `AppState` from React Native to detect when the app returns to the foreground. When `AppState.currentState` changes to `'active'` (from `'background'`), re-check the permission status. If it changed to `GRANTED`, proceed. Pattern: `const subscription = AppState.addEventListener('change', state => { if (state === 'active') { checkPermission().then(status => { if (status === RESULTS.GRANTED) proceedWithFeature(); }); } })`. Don't forget to `remove()` the subscription in cleanup.

## [92. Camera — react-native-vision-camera](../06-device-features/92-camera-react-native-vision-camera.md)

**Q. Tricky interview question**

```jsx
const device = useCameraDevice('back');
return <Camera device={device} isActive photo />;
```
Ye iOS simulator par crash/blank kyu hota hai?

**A.** Simulator me physical camera nahi hota, to `device` **`undefined/null`** aata hai aur `<Camera device={null}>` error deta hai. Hamesha `if (!device)` guard lagao aur real device par test karo.

**Q1. VisionCamera vs expo-camera?**

**A.** VisionCamera = zyada control + frame processors + performance, dev build zaroori. expo-camera = easy, Expo Go me chalta hai, basic features.

**Q2. Frame processor kya hai?**

**A.** Ek worklet function jo har camera frame par native thread par chalta hai (face detect, OCR). `react-native-worklets-core` / `useFrameProcessor` chahiye.

**Q3. Camera battery kaise bachayein?**

**A.** `isActive` ko screen focus + AppState se control karo; unmount par band.

**Q4. QR scan kaise?**

**A.** `useCodeScanner({ codeTypes: ['qr'], onCodeScanned })` aur `<Camera codeScanner={...} />`.

**Q5. Permission denied hone par?**

**A.** `Linking.openSettings()` se app settings kholo; dobara prompt nahi aata.

## [93. Location (GPS)](../06-device-features/93-location.md)

**Q1. What is the difference between foreground and background location?**

**A.** Foreground location: app is open and visible — location indicator shown in status bar. Requires `ACCESS_FINE_LOCATION` (Android) / `NSLocationWhenInUseUsageDescription` (iOS). Background location: app is minimized or screen is off — location updates continue. Requires separate `ACCESS_BACKGROUND_LOCATION` (Android 10+) / `NSLocationAlwaysAndWhenInUseUsageDescription` (iOS). App stores scrutinize background location closely — only approve if clearly justified (Ola, fitness tracking, delivery).

**Q2. What is `watchPositionAsync` vs `getCurrentPositionAsync`?**

**A.** `getCurrentPositionAsync` — one-time location fetch. Good for: "deliver to my location" (single point needed). Returns a promise with coordinates. `watchPositionAsync` — continuous tracking, fires callback on each update. Good for: real-time driver tracking, turn-by-turn navigation, fitness apps. Always call `.remove()` on the returned subscription when done — otherwise GPS keeps running, draining battery.

**Q3. What is reverse geocoding?**

**A.** Converting GPS coordinates (latitude, longitude) into a human-readable address (street, city, state). `Location.reverseGeocodeAsync({ latitude, longitude })` returns an array of address components. Forward geocoding: address → coordinates (`Location.geocodeAsync('MG Road, Bengaluru')`). Used in delivery apps: "Use my current location" → GPS coordinates → reverse geocoded address shown to user.

**Q4. Why might `getCurrentPositionAsync` return stale location?**

**A.** On Android, `getCurrentPositionAsync` may return the last cached GPS fix if `maximumAge` is set. Set `accuracy: Location.Accuracy.High` and allow `timeInterval: 5000` for a fresh fix. On iOS, first call to CoreLocation may use cached location. Using `watchPositionAsync` with a short interval gives fresher locations. For most delivery address cases, the default accuracy is fine — high accuracy (GPS satellite) takes 5-10 seconds to lock.

## [94. Push Notifications](../06-device-features/94-push-notifications.md)

**Q1. How do push notifications work in React Native?**

**A.** App registers → gets device token (FCM for Android, APNs for iOS) → sends token to your backend → your server calls FCM/APNs API with the token + notification payload → platform delivers to device even when app is closed. In the app: `expo-notifications` provides `addNotificationResponseReceivedListener` for tap handling and `getLastNotificationResponseAsync` for the killed-state launch case.

**Q2. What is the difference between FCM and APNs?**

**A.** FCM (Firebase Cloud Messaging) is Google's service for delivering push notifications to Android devices (also works for iOS via FCM). APNs (Apple Push Notification Service) is Apple's service for iOS. In production React Native apps: Expo Push Notifications or Firebase abstracts both — you send to one API and it routes to FCM/APNs automatically. Direct APNs requires an APNs auth key (p8 file) from Apple Developer portal.

**Q3. What are notification channels (Android)?**

**A.** Android 8+ (API 26+) requires notifications to be assigned to a channel. Channels let users control notification behavior per category (e.g., "Order Updates" can be high priority with sound; "Promotions" can be silent). Create with `Notifications.setNotificationChannelAsync('channelId', { name, importance, sound, vibration })`. Without a channel on Android 8+, notifications are silently dropped.

**Q4. How do you handle deep linking from a notification tap?**

**A.** In `addNotificationResponseReceivedListener`, read `response.notification.request.content.data` for your custom payload (e.g., `{ type: 'ORDER_UPDATE', orderId: '123' }`). Then use `navigation.navigate()` to go to the relevant screen. For the killed state, use `getLastNotificationResponseAsync()` — delay navigation with `setTimeout` to ensure the navigator is mounted. Pass the relevant ID as route params, not the full data object.

**Q5. What is a "silent" or "data-only" push notification?**

**A.** A push with no visible alert — just data payload sent to the app. App processes it in the background (sync data, update cache) without showing any notification to the user. Configured with `content-available: 1` (iOS) and no `notification` object (Android). Use case: background data sync (chat app reads new messages silently), invalidating a cache entry, updating a local database. iOS has strict limits on background execution time (~30 seconds).

## [95. Location — expo-location](../06-device-features/95-location-expo-location.md)

**Q. Tricky interview question**

```jsx
const loc = await Location.getCurrentPositionAsync();
// Android emulator par kabhi kabhi hang hota hai. Kyu?
```

**A.** Emulator par koi location fix nahi hota jab tak mock location set na ho; `getCurrentPositionAsync` fix ka intezaar karta hai. Real device par bhi indoors slow ho sakta hai. Solution: `getLastKnownPositionAsync()` fallback ya `timeout`/lower accuracy.

**Q1. Foreground vs background location?**

**A.** Foreground app dikhne par; background app band/minimize par bhi (extra permission, TaskManager, review rules strict).

**Q2. `getCurrentPositionAsync` vs `watchPositionAsync`?**

**A.** Pehla ek baar position; doosra continuous updates (subscription).

**Q3. Reverse geocoding kya hai?**

**A.** Coordinates → address. `reverseGeocodeAsync`. Reverse ki limits: platform geocoder rate-limit kar sakta hai.

**Q4. Battery kaise bachayein?**

**A.** Kam accuracy, `distanceInterval`, tracking tabhi jab screen needed, cleanup.

**Q5. Permission denied handle?**

**A.** `canAskAgain` check karo, false ho to `Linking.openSettings()`.

## [96. Maps — react-native-maps](../06-device-features/96-maps-react-native-maps.md)

**Q. Tricky interview question**

`initialRegion` vs `region` me kya fark? Marker move karte time kaun sahi?

**A.** `initialRegion` sirf pehli baar; user pan kare to map apni state rakhta hai. `region` controlled hai — har update par aapko `onRegionChangeComplete` me state set karni padegi warna map wapas snap hota hai. Driver marker ki movement ke liye camera ko `animateToRegion`/`animateCamera` se chalao, aur marker ka `coordinate` state se.

**Q1. Google Maps vs Apple Maps provider?**

**A.** Android me Google; iOS me default Apple, `PROVIDER_GOOGLE` se Google (extra setup).

**Q2. Marker performance?**

**A.** Custom marker view par `tracksViewChanges={false}`; clustering; image marker.

**Q3. Route draw kaise?**

**A.** Directions API se polyline decode karke `<Polyline coordinates>`.

**Q4. Map ko markers me fit?**

**A.** `fitToCoordinates` with `edgePadding`.

**Q5. Expo Go me kyun chalta?**

**A.** Expo Go me react-native-maps bundled hai; production me API key config zaroori.

## [97. Push Notifications — expo-notifications](../06-device-features/97-push-notifications-expo-notifications.md)

**Q. Tricky interview question**

App **killed** hai, user notification tap karta hai. `addNotificationResponseReceivedListener` kyun nahi chalta?

**A.** Listener tab register hota hai jab JS chalta hai; tap se app launch hone par listener tak event aa chuka hota hai. Isliye `getLastNotificationResponseAsync()` (ya `useLastNotificationResponse`) se launch notification padhte hain.

**Q1. Expo push token vs FCM token?**

**A.** Expo token Expo ka wrapper (ExponentPushToken) hai, Expo service route karti hai. FCM token directly Firebase ka device token hai.

**Q2. Foreground me notification kyun nahi dikhti?**

**A.** Default me suppress; `setNotificationHandler` me show karo.

**Q3. Local vs remote?**

**A.** Local app schedule karta hai (topic 99); remote server push bhejta hai.

**Q4. Android 13 me kya naya?**

**A.** Runtime permission `POST_NOTIFICATIONS`.

**Q5. Expo Go limitations?**

**A.** Android remote push Expo Go me SDK 53+ se supported nahi; dev build.

## [98. Push Notifications — Firebase (FCM)](../06-device-features/98-push-notifications-firebase-fcm.md)

**Q. Tricky interview question**

App is **killed**. Server sends a message containing both `notification` and `data`. Which handler runs — `onMessage` or `setBackgroundMessageHandler`? And what if it is **data-only**?

**A.** `onMessage` runs only in the **foreground**. With a `notification` payload and the app in background/killed, the **system tray shows it automatically** (no JS runs); tapping triggers `getInitialNotification` / `onNotificationOpenedApp`. A **data-only** message runs `setBackgroundMessageHandler` (headless JS) on Android; on iOS data-only needs `content-available` and the OS may throttle/skip it, and a force-quit (swiped) iOS app will not wake for silent push.

हिंदी: `onMessage` सिर्फ़ foreground में चलता है। Notification payload वाला message background/killed में system खुद दिखाता है। Data-only message पर `setBackgroundMessageHandler` चलता है। iOS में swipe-kill किए app को silent push नहीं जगाता।

**Q1. FCM token क्या है और कब बदलता है?**

**A.** Device+app instance की unique ID. App reinstall, data clear, restore, या FCM के rotate करने पर बदलता है; इसलिए `onTokenRefresh` सुनें।

**Q2. Notification message vs data message?**

**A.** Notification message system tray में खुद दिखता है (limited control). Data message हमेशा app code को मिलता है — custom UI/logic के लिए।

**Q3. FCM vs expo-notifications (Expo push)?**

**A.** Expo push एक wrapper है जो token + HTTP API देता है और पीछे FCM/APNs use करता है. Direct FCM में topics, analytics, full control मिलता है, पर dev build + native setup लगता है।

**Q4. iOS पर FCM कैसे काम करता है?**

**A.** FCM message APNs को देता है; इसलिए APNs `.p8` key Firebase में upload और capabilities चालू होनी ज़रूरी हैं।

**Q5. Topic क्या है?**

**A.** Server-side group; `subscribeToTopic('offers')` करने वाले सब devices को एक ही send से message जाता है।

## [99. Local Notifications](../06-device-features/99-local-notifications.md)

**Q. Tricky interview question**

You call `scheduleNotificationAsync` 100 times for the next 100 days on an iPhone. How many will fire?

**A.** iOS keeps only the **soonest 64** pending local notifications; the rest are dropped. Fix: schedule a rolling window (e.g. next 30), or use a `DAILY` repeating trigger, and re-schedule on app open.

हिंदी: iPhone सिर्फ़ 64 pending local notifications रखता है। इसलिए rolling window या repeating trigger रखें।

**Q1. Local vs push notification?**

**A.** Local को app खुद device पर schedule करता है (no server/internet); push server से token के ज़रिए आता है।

**Q2. `trigger: null` का क्या मतलब है?**

**A.** Notification तुरंत दिखती है।

**Q3. Scheduled notification cancel कैसे करें?**

**A.** `scheduleNotificationAsync` की लौटाई id से `cancelScheduledNotificationAsync(id)`, या `cancelAllScheduledNotificationsAsync()`।

**Q4. Foreground में notification कैसे दिखाएँ?**

**A.** `setNotificationHandler` में `handleNotification` से alert/banner flags true करें।

**Q5. Expo Go में local notifications चलते हैं?**

**A.** हाँ; Android के remote push SDK 53+ में Expo Go से हटे हैं, local नहीं।
