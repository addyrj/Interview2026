# Networking Q&A

## Start here for a five-year interview

**Q. A mobile request fails as the app goes to the background. How do you recover?**

**A.** Keep user-visible operation state durable when work must survive app restarts. Retry only when the platform and network allow it, use an idempotency identifier for writes, and refresh authoritative state on resume. Test backgrounding, reconnect and duplicate submission on both platforms.

**Q. How do you stop cached mobile data from leaking between users?**

**A.** Partition client data by authenticated identity and reset or switch query and storage state on logout or account change. Enforce authorization on the server. Test a sign-out followed by sign-in as another fixture account.

## Important scenario Q&A

**Q. A mobile API request is retried after offline recovery and creates two records. What must persist?**

**A.** Persist a scoped operation ID with the queued write and deduplicate server-side. Test app restart between commit and acknowledgment.

## [143. Fetch API in React Native](../07b-networking/143-fetch-api-in-react-native.md)

**Q. Tricky interview question**

```js
fetch('https://api.example.com/missing')
  .then(() => console.log('A'))
  .catch(() => console.log('B'));
```
Server 404 देता है। क्या print होगा?

**A.** A**। fetch सिर्फ network failure पर reject होता है; 404 में भी response मिलता है, इसलिए `.then` चलता है। `res.ok` / `res.status` खुद check करना होता है।

**Q1. fetch और XMLHttpRequest में क्या फर्क?**

**A.** fetch Promise-based और modern है; XHR callback-based। RN में fetch अंदर से XHR-जैसे native networking पर बना है।

**Q2. Request cancel कैसे करें?**

**A.** `AbortController`; `signal` को fetch में दो, फिर `controller.abort()`।

**Q3. Timeout कैसे लगाएँ?**

**A.** fetch में built-in timeout नहीं; `AbortController` + `setTimeout` (ऊपर Advanced example)।

**Q4. Auth token कहाँ भेजें?**

**A.** `Authorization: Bearer <token>` header में; token को SecureStore/Keychain में रखो, plain AsyncStorage में नहीं।

**Q5. fetch vs axios?**

**A.** fetch built-in पर verbose; axios में interceptors, auto JSON, timeout, non-2xx पर auto throw (अगले topic में)।

## [144. Axios in React Native](../07b-networking/144-axios-in-react-native.md)

**Q. Tricky interview question**

axios में 404 आने पर `.then` चलेगा या `.catch`? और fetch में?

**A.** Axios में default `validateStatus` 2xx को ही success मानता है, इसलिए 404 पर **`.catch`** चलता है (`error.response.status === 404`)। fetch में `.then` चलता है। यही दोनों में मुख्य behavioural फर्क है।

**Q1. Interceptor क्या है?**

**A.** Request/response के रास्ते में चलने वाला function — token जोड़ना, logging, 401 handle करना।

**Q2. Axios instance क्यों?**

**A.** Shared baseURL, timeout, headers; अलग APIs के लिए अलग config।

**Q3. Request cancel कैसे?**

**A.** `AbortController` signal (axios 0.22+); पुराना CancelToken deprecated है।

**Q4. Upload progress कैसे मिलता है?**

**A.** `onUploadProgress` callback (अगले topics में)।

**Q5. fetch की जगह axios कब?**

**A.** जब interceptors, auto-JSON, timeout, progress चाहिए; वरना fetch काफी है।

## [145. API Error Handling](../07b-networking/145-api-error-handling.md)

**Q. Tricky interview question**

`try { const r = await fetch(url); const d = await r.json(); } catch(e) {}` — server 500 के साथ HTML error page देता है। क्या होगा?

**A.** `fetch` resolve होगा, फिर `r.json()` HTML को parse नहीं कर पाएगा और `SyntaxError` throw करेगा। यानी असली कारण (HTTP 500) छिप जाता है। सही तरीका: पहले `r.ok` जाँचो, फिर parse।

**Q1. Network error और HTTP error में फर्क?**

**A.** Network error में response ही नहीं मिलता (fetch reject); HTTP error में response मिलता है पर status 4xx/5xx।

**Q2. Exponential backoff क्यों?**

**A.** Server पर एक साथ load न पड़े; हर कोशिश के बीच delay दोगुना, साथ में jitter।

**Q3. Global error handling कहाँ?**

**A.** axios response interceptor, React Error Boundary (render errors), और `ErrorUtils.setGlobalHandler`।

**Q4. Error Boundary API error पकड़ता है?**

**A.** नहीं — सिर्फ render/lifecycle errors; async errors खुद catch करने होंगे।

**Q5. 401 कैसे संभालें?**

**A.** Token refresh → retry; fail पर logout/login screen।

## [146. Loading States Pattern](../07b-networking/146-loading-states-pattern.md)

**Q. Tricky interview question**

User search box में "pi", "piz", "pizza" जल्दी टाइप करता है। "pizza" का response पहले आ गया, "pi" का बाद में। UI में क्या दिखेगा और कैसे ठीक करें?

**A.** बिना guard के देर से आया "pi" का response "pizza" का result overwrite कर देगा (race condition)। हल: हर call का id रखकर सिर्फ latest स्वीकारो, या पुरानी request `AbortController` से cancel करो, और typing पर debounce लगाओ।

**Q1. Spinner बनाम skeleton?**

**A.** Skeleton layout का आभास देता है, perceived speed बेहतर; spinner छोटे/अनजान duration के लिए।

**Q2. Empty और error अलग क्यों?**

**A.** Empty = सफल पर data नहीं; error = fail। संदेश/action अलग हैं।

**Q3. Pull-to-refresh कैसे?**

**A.** `FlatList` का `refreshControl` / `refreshing` + `onRefresh`।

**Q4. Pagination footer loading?**

**A.** `ListFooterComponent` में spinner, `onEndReached` से अगला page, double-trigger से बचाओ।

**Q5. React Query से क्या मिलता है?**

**A.** `isPending/isError/isFetching/data` ready; caching, retry, refetch built-in।

## [147. Offline Support](../07b-networking/147-offline-support.md)

**Q. Tricky interview question**

User offline में 3 बार "Like" दबाता है (toggle)। Queue में 3 actions हैं। Online होने पर क्या भेजें?

**A.** तीनों भेजना बेकार/गलत हो सकता है (like→unlike→like)। बेहतर: **final state** (liked) को एक ही action में collapse करो, या actions को idempotent "set liked=true" रखो। Queue design में conflict resolution सोचना जरूरी है।

**Q1. Stale-while-revalidate क्या?**

**A.** पुराना cache तुरंत दिखाओ और पीछे से fresh लाकर update करो।

**Q2. AsyncStorage vs SQLite vs MMKV?**

**A.** AsyncStorage सरल key-value (async, धीमा); MMKV बहुत तेज़ key-value (native); SQLite structured/queryable data।

**Q3. Offline-first और cache में फर्क?**

**A.** Offline-first में local DB source of truth है और server से sync होता है; cache सिर्फ़ speed/backup।

**Q4. Conflict कैसे सुलझाएँ?**

**A.** Last-write-wins, version/timestamp, या server-side merge।

**Q5. TanStack Query से offline?**

**A.** `networkMode`, `persistQueryClient` + AsyncStorage persister, mutations queue — docs देखो (v5)।

## [148. NetInfo + Offline Detection](../07b-networking/148-netinfo-offline-detection.md)

**Q. Tricky interview question**

Phone wifi से जुड़ा है पर router में internet नहीं है। `isConnected` और `isInternetReachable` क्या देंगे?

**A.** `isConnected: true` (wifi से जुड़ा है) पर `isInternetReachable: false` (reachability test fail)। इसलिए सिर्फ़ `isConnected` से offline detection गलत होगी। शुरुआत में `isInternetReachable` `null` भी हो सकता है।

**Q1. NetInfo.fetch और addEventListener?**

**A.** `fetch` एक बार current state; `addEventListener` हर बदलाव पर callback।

**Q2. `useNetInfo` hook?**

**A.** Library `useNetInfo()` hook देती है जो state लौटाता है — सरल UI के लिए।

**Q3. Reachability कैसे जाँचता है?**

**A.** Configured URL (default Google का generate_204) पर request; `configure` से अपना health endpoint दें।

**Q4. Expo में `expo-network` से फर्क?**

**A.** `expo-network` सरल, कम events; NetInfo ज़्यादा features और listener।

**Q5. Offline पर क्या करना चाहिए?**

**A.** Banner, cached data, actions queue, retry on reconnect।

## [149. Background Fetch](../07b-networking/149-background-fetch.md)

**Q. Tricky interview question**

iOS पर user ने app को swipe up करके force-quit किया। क्या background fetch चलेगा?

**A.** नहीं — iOS पर force-quit के बाद app को background में जगाया नहीं जाता (जब तक user दोबारा न खोले)। Android पर `stopOnTerminate: false` से चल सकता है (OEM battery policy छोड़कर)। इसलिए time-critical updates के लिए push notification use करो।

**Q1. Background fetch और push notification में फर्क?**

**A.** Fetch — OS-controlled, अनियमित; Push — server तुरंत भेजता है (silent/data push भी)।

**Q2. Task global में क्यों?**

**A.** OS app को JS context के बिना जगा सकता है; task registry को app load पर ही तैयार होना चाहिए।

**Q3. Expo Go में चलेगा?**

**A.** भरोसेमंद नहीं; development build पर test करें।

**Q4. नए SDK में क्या बदला?**

**A.** `expo-background-task` आ रहा है/आ चुका (WorkManager/BGTaskScheduler आधारित); अपने SDK के docs देखो।

**Q5. Debugging कैसे?**

**A.** Android: `adb` से job trigger; iOS: Xcode में Debug → Simulate Background Fetch; `TaskManager.getRegisteredTasksAsync`।

## [150. WebSocket in React Native](../07b-networking/150-websocket-in-react-native.md)

**Q. Tricky interview question**

Chat screen में `useEffect(() => { const ws = new WebSocket(url); ws.onmessage = ...; })` (बिना dependency array और बिना cleanup) लिखा है। क्या होगा?

**A.** हर render पर नया WebSocket बनेगा और पुराना बंद नहीं होगा — कई connections, duplicate messages, memory leak। हल: `[]` dependency और `return () => ws.close()`।

**Q1. WebSocket vs HTTP polling?**

**A.** WebSocket persistent और दो-तरफ़ा; polling बार-बार नया request (महँगा)।

**Q2. WebSocket vs SSE?**

**A.** SSE सिर्फ server→client, HTTP पर; WebSocket दो-तरफ़ा binary/text।

**Q3. Socket.IO क्यों?**

**A.** Auto-reconnect, rooms, fallback, acknowledgements — पर server भी Socket.IO चाहिए (plain WebSocket से compatible नहीं)।

**Q4. Reconnect कब?**

**A.** `onclose` पर (जानबूझकर बंद न हो तो), backoff के साथ; AppState active पर भी।

**Q5. Heartbeat क्यों?**

**A.** Proxy/load balancer idle connection काट देते हैं; ping/pong से alive रखते हैं और dead connection पहचानते हैं।

## [151. GraphQL in React Native](../07b-networking/151-graphql-in-react-native.md)

**Q. Tricky interview question**

GraphQL server ने `{ "data": { "user": null }, "errors": [{ "message": "Not found" }] }` HTTP 200 में भेजा। Apollo में `useQuery` क्या देगा?

**A.** Default `errorPolicy: 'none'` में `error` set होगा (graphQLErrors में message) और `data` undefined; `errorPolicy: 'all'` में `data` और `error` दोनों मिलेंगे। HTTP 200 का मतलब सफल नहीं — `errors` हमेशा जाँचो।

**Q1. GraphQL vs REST?**

**A.** GraphQL में client fields चुनता है, एक endpoint, strongly typed schema; REST में fixed endpoints/responses।

**Q2. Query, Mutation, Subscription?**

**A.** Query पढ़ना, Mutation बदलना, Subscription real-time (WebSocket)।

**Q3. Apollo cache कैसे काम करता है?**

**A.** `__typename + id` से objects normalize करके store; एक जगह बदलाव सब queries में दिखता है।

**Q4. N+1 problem?**

**A.** Server-side resolver समस्या; DataLoader से batching।

**Q5. GraphQL के नुकसान?**

**A.** Caching (HTTP cache मुश्किल), complexity, query-cost attacks, बड़ा client bundle।

## [152. File Upload (Images/Videos)](../07b-networking/152-file-upload-images-videos.md)

**Q. Tricky interview question**

`form.append('file', { uri, name, type })` — यह web के `FormData` में क्यों नहीं चलेगा पर RN में चलता है?

**A.** Web में `append` को `Blob/File` चाहिए; RN का FormData polyfill ऐसे plain object `{uri, name, type}` को पहचानकर native layer को file path देता है, ताकि file JS memory में लोड हुए बिना stream हो। यह RN-specific extension है (TypeScript में cast की जरूरत पड़ सकती है)।

**Q1. Upload progress कैसे दिखाएँ?**

**A.** axios का `onUploadProgress`। RN का `fetch` upload progress नहीं देता (XHR `upload.onprogress` या axios)।

**Q2. Large video कैसे upload करें?**

**A.** Presigned URL से सीधे storage पर, chunked/resumable (tus), background-capable library; server पर direct मत भेजो।

**Q3. Image compress कैसे?**

**A.** Picker `quality`, `expo-image-manipulator` resize/compress।

**Q4. Upload cancel?**

**A.** AbortController signal।

**Q5. Multiple files?**

**A.** कई `form.append('files', ...)`; picker में `allowsMultipleSelection: true`।

## [153. Download Files](../07b-networking/153-download-files.md)

**Q. Tricky interview question**

Download के बाद PDF खुल नहीं रहा, file size 2KB है। कारण?

**A.** Server ने शायद error (401/404) का HTML/JSON लौटाया और `downloadAsync` ने उसे फ़ाइल की तरह सेव कर दिया — `downloadAsync` HTTP error पर throw नहीं करता, `status` देता है। हल: `res.status === 200` जाँचो, auth headers `options.headers` में दो, और fail पर file हटाओ।

**Q1. documentDirectory बनाम cacheDirectory?**

**A.** Documents स्थायी (backup में जा सकता है); cache अस्थायी, OS हटा सकता है।

**Q2. Progress कैसे?**

**A.** `createDownloadResumable` का callback: `totalBytesWritten / totalBytesExpectedToWrite`।

**Q3. Pause/resume?**

**A.** `pauseAsync()`, `savable()` से state सहेजो, `resumeAsync()`; server को Range requests समर्थित होनी चाहिए।

**Q4. Private (auth) file कैसे?**

**A.** `options.headers: { Authorization: ... }` या short-lived signed URL।

**Q5. Background में download?**

**A.** Expo FileSystem में सीमित (`sessionType: BACKGROUND` iOS पर विकल्प, docs देखो); भरोसेमंद के लिए native libs (react-native-blob-util DownloadManager)।

## [154. Certificate Pinning](../07b-networking/154-certificate-pinning.md)

**Q. Tricky interview question**

"आपने pinning लगाया, app Play Store पर गया। 3 महीने बाद server team ने certificate renew किया और app सबके phone पर 'Network error' देने लगा। क्यों, और fix क्या?"

**A.** Renew में key pair भी बदली, इसलिए नया SPKI hash pinned hash से match नहीं हुआ। Fix के लिए नया app release चाहिए, जो users के update करने तक काम नहीं करेगा — यही pinning का सबसे बड़ा risk है। Prevention: backup pin पहले से ship करो, key को renew पर वही रखो (same key CSR), या pins को signed remote config से भेजो और kill-switch रखो।

**Q1. Certificate pinning क्या है?**

**A.** App का सिर्फ अपने server के known certificate/public key पर भरोसा करना, ताकि MITM fake certificate reject हो।

**Q2. Certificate pinning vs public key pinning?**

**A.** Certificate pin पूरा cert hash करता है (renew पर टूटता है); public key pin सिर्फ key hash करता है, इसलिए same key पर renew होने से बचता है।

**Q3. Pinning कब fail हो सकती है production में?**

**A.** Cert/key rotation, corporate proxy, ग़लत hash, backup pin न होना।

**Q4. क्या pinning bypass हो सकता है?**

**A.** हाँ, rooted/jailbroken device पर Frida, objection, या patched APK से। इसलिए root detection और server-side checks भी चाहिए।

**Q5. Expo Go में pinning चलेगी?**

**A.** नहीं। Native module चाहिए, इसलिए dev build / EAS build ज़रूरी है।
