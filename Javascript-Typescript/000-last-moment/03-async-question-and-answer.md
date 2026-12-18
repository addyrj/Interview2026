# Async Q&A

## Start here for a five-year interview

**Q. Why can a request handler written with async still delay unrelated requests?**

**A.** Marking a function async does not offload synchronous work. Measure event-loop lag and profile JSON parsing, CPU-heavy loops and synchronous I/O. Use async I/O for waits and bounded workers for CPU-heavy tasks. Compare p95 and event-loop lag after the change. [Node.js event-loop guidance](https://nodejs.org/learn/asynchronous-work/dont-block-the-event-loop)

**Q. How would you process 10,000 async jobs without overwhelming an API?**

**A.** Use a bounded worker pool or queue. Maintain separate controls for concurrency and requests per time window. Apply deadlines and retry only eligible failures with backoff, while collecting individual outcomes. Test peak in-flight work and cancellation.

## Interview follow-ups

**Q. Does Promise.all cancel other work when one promise rejects?**

**A.** No. Promise.all rejects its aggregate as soon as one input rejects, while other operations can continue. Use allSettled when you need every outcome and any when you need the first fulfillment. Use an AbortSignal with operations that support cancellation.

**Q. How do you prevent stale async results and swallowed failures?**

**A.** Cancel superseded fetches with AbortController and guard against outdated results before updating state. Treat intentional cancellations separately, and await or return the promise so real failures reach the caller. Also check response.ok because HTTP error statuses do not by themselves reject fetch.

**Q. When would you use queueMicrotask rather than setTimeout?**

**A.** queueMicrotask schedules work after the current stack clears, at the microtask checkpoint before the next task. A timer schedules a later task with a minimum delay. Keep microtasks short because recursively queuing them can delay rendering and other tasks.

**Q. When would you choose an Observable or an async iterator over a Promise?**

**A.** A Promise settles once. An Observable can deliver multiple pushed values and normally has an unsubscribe mechanism. An async iterator exposes successive values to the consumer through for await...of. Choose based on push or pull requirements, cancellation and backpressure.

**Q. How does an async generator differ from a synchronous generator?**

**A.** An async generator can await I/O and yields values through an async iterator whose next method returns a promise. Consume it with for await...of and design cleanup so early termination releases connections or streams.

## Important scenario Q&A

**Q. A service launches 500 fetches inside Promise.all and starts getting rate-limited. How do you change it?**

**A.** Limit concurrency and request rate separately. Cancel surplus work at the deadline and compare error rate and p95 with the same workload.

## [70. Synchronous vs Asynchronous](../03-async/70-synchronous-vs-asynchronous.md)

**Q1. Synchronous और asynchronous code में मुख्य फर्क क्या है?**

**A.** Synchronous code में हर statement अपनी बारी पर पूरा होने तक अगला statement रुकता है। Asynchronous code में long-running काम background में चलता है और main flow आगे बढ़ता है। JavaScript single-threaded है, इसलिए async model से ही I/O के दौरान UI या server responsive रहता है।

**Q2. क्या JavaScript single-threaded होते हुए भी async हो सकती है?**

**A.** हाँ। JavaScript engine (जैसे V8) एक समय में एक ही call stack चलाता है, पर waiting वाला काम (timers, network, file I/O) runtime (browser या Node.js) के दूसरे threads/APIs संभालते हैं। Callback या Promise बाद में वापस आकर main thread पर चलता है।

**Q3. `setTimeout(fn, 0)` का मतलब क्या है?**

**A.** इसका मतलब है "जितनी जल्दी हो सके, लेकिन current sync code खत्म होने के बाद"। यह 0 ms पर तुरंत चलने की guarantee नहीं देता। Node.js में minimum delay लगभग 1 ms होता है।

**Q4. `async` function कैसे काम करता है और क्या लौटाता है?**

**A.** `async` function हमेशा एक Promise लौटाता है। अंदर `await` लिखने पर function उस point पर pause होता है, पर पूरा program नहीं रुकता। Return value Promise को resolve करती है, और throw हुआ error Promise को reject करता है।

**Q5. Async code में server का performance कैसे बेहतर होता है?**

**A.** जब एक request database का इंतज़ार करती है, तब event loop दूसरी requests के handlers चला सकता है। इसलिए कम threads में भी हज़ारों concurrent connections संभाले जा सकते हैं। Blocking code (जैसे `readFileSync` या लंबा loop) यह फायदा खत्म कर देता है।

**Q. Tricky interview question**

```javascript
function getData() {
  let result;                                  // local variable, starts as undefined
  setTimeout(() => {                           // callback runs LATER (async)
    result = "data from server";               // assigned only after the timer fires
  }, 0);
  return result;                               // returned BEFORE the timer callback runs
}

console.log(getData());                        // what will this print?
```

**A.** `undefined`. `getData` को `return` करते समय `result` अभी भी `undefined` है, क्योंकि `setTimeout` का callback तब तक नहीं चलता जब तक call stack खाली न हो। `return` पहले होता है, timer बाद में। इसीलिए async काम का result सीधे return करना काम नहीं करता। Fix: Promise लौटाओ या callback में result भेजो।

```javascript
// Fix: return a Promise so the caller can await the value
function getDataFixed() {
  return new Promise((resolve) => {
    setTimeout(() => resolve("data from server"), 0); // resolve when data is ready
  });
}
getDataFixed().then((value) => console.log(value));    // data from server
```

## [71. Call Stack](../03-async/71-call-stack.md)

**Q1. Call stack क्या है और यह LIFO क्यों है?**

**A.** Call stack वह structure है जो बताता है कि कौन-सा function अभी चल रहा है और उसे खत्म होने पर किस caller पर लौटना है। आखिरी call सबसे पहले खत्म होती है, इसलिए यह Last In, First Out है।

**Q2. Stack overflow कब होता है?**

**A.** जब recursion या nested calls इतने गहरे हो जाएँ कि stack की limit पार हो। V8 इसे `RangeError: Maximum call stack size exceeded` के रूप में throw करता है। Fix: base case सही करो, या loop/iteration का इस्तेमाल करो।

**Q3. क्या async callback call stack पर सीधे चलता है?**

**A.** नहीं। Async callback तभी stack पर आता है जब call stack पूरी तरह खाली हो और event loop उसे queue से उठाए। इसलिए callback के stack में उसका original caller नहीं होता।

**Q4. `try/catch` और call stack का क्या संबंध है?**

**A.** `try/catch` केवल उसी call stack के sync frames में थ्रो हुए errors को पकड़ता है। Timer या promise callback में बाद में होने वाला error उस `try` के stack से बाहर होता है, इसलिए उसे अलग से handle करना पड़ता है।

**Q5. Recursion कब इस्तेमाल करें और कब loop?**

**A.** Tree, nested menu या graph जैसी bounded structures में recursion साफ़ और सही है। बहुत बड़े या unbounded input के लिए loop बेहतर है, क्योंकि उसमें हर step पर नया frame नहीं जुड़ता और overflow का खतरा नहीं रहता।

**Q. Tricky interview question**

```javascript
function f() {
  try {
    console.log("inside try");
    return "from try";                 // return value is decided here
  } finally {
    console.log("finally runs");       // finally runs BEFORE the frame is popped
  }
}

console.log(f());                      // what will be printed, and in what order?
```

**A.** पहले `inside try`, फिर `finally runs`, और आख़िर में `from try`। `return` का value तय हो जाता है, पर `finally` block उसी frame के अंदर पहले चलता है। Frame तभी pop होता है जब `finally` खत्म हो। अगर `finally` में `return` लिख दो, तो वही value बदल जाएगी। यही stack frame lifecycle का असली रूप है।

```javascript
// Bonus: a return inside finally overrides the earlier return value
function g() {
  try {
    return "try value";
  } finally {
    return "finally value";           // this wins and the try value is discarded
  }
}
console.log(g());                      // finally value
```

## [72. Web APIs](../03-async/72-web-apis.md)

**Q1. Web APIs क्या हैं और JavaScript engine इन्हें क्यों इस्तेमाल करता है?**

**A.** Web APIs runtime (browser या Node.js) द्वारा दी गई सुविधाएँ हैं, जैसे timers, network और file I/O। Engine में ये नहीं होते, इसलिए engine इन्हें runtime को सौंपता है ताकि main thread busy न हो।

**Q2. `setTimeout` के callback को तुरंत क्यों नहीं चलाया जाता?**

**A.** Timer शुरू होने के बाद callback को callback queue में रखा जाता है। वह तभी चलता है जब call stack खाली हो और event loop उसे उठाए। इसलिए delay कम से कम उतना होता है, ठीक उतना नहीं।

**Q3. Node.js में browser के Web APIs का equivalent क्या है?**

**A.** Timers और I/O के लिए libuv और उसके ऊपर Node के APIs (`timers`, `fs`, `net`) हैं। Global `fetch` भी उपलब्ध है, जो Web Fetch standard के अनुसार है। Concept एक जैसा है, implementation अलग है।

**Q4. `AbortController` का use क्या है?**

**A.** `AbortController` किसी async काम को बाहर से cancel करने देता है। `signal` को `fetch` या `timers/promises` में pass करके `abort()` करने पर वह काम `AbortError` के साथ reject हो जाता है।

**Q5. `fetch` कब reject होता है?**

**A.** केवल network failure, DNS error, या abort होने पर। HTTP 404 या 500 पर `fetch` resolve होता है, इसलिए `response.ok` खुद चेक करना होता है।

**Q. Tricky interview question**

```javascript
const start = Date.now();                              // remember when we started

setTimeout(() => {
  // Timer asked for 100 ms, but it can only run after the main thread is free
  console.log("sync finished:", Date.now() - start >= 300);
  console.log("timer ran:", true);
}, 100);

// Block the main thread for about 300 ms with synchronous work
while (Date.now() - start < 300) {}

console.log("sync done");                              // what gets printed, and in which order?
```

**A.** पहले `sync done` आता है, फिर `sync finished: true`, और फिर `timer ran: true`। Web API ने 100 ms का timer तो शुरू किया, पर callback तभी चल सकता है जब call stack खाली हो। Loop 300 ms तक main thread रोकता है, इसलिए timer की "100 ms" वाली मंशा पूरी नहीं होती और callback 300 ms के बाद ही चलता है। Timer delay की guarantee देता है कि "कम से कम इतनी देर बाद", ठीक समय की नहीं।

## [73. Callback Queue (Task Queue)](../03-async/73-callback-queue-task-queue.md)

**Q1. Callback queue और call stack में क्या फर्क है?**

**A.** Call stack वह जगह है जहाँ code अभी चल रहा है। Callback queue वह लाइन है जहाँ पूरे हो चुके async callbacks चलने का इंतज़ार करते हैं। Event loop तभी queue से callback उठाता है जब stack खाली हो।

**Q2. Callback queue FIFO क्यों है?**

**A.** FIFO (First In, First Out) से callbacks उसी क्रम में चलते हैं जिस क्रम में वे ready हुए। यह predictability देता है, और एक ही delay वाले timers का क्रम स्थिर रहता है।

**Q3. Event loop callback कब उठाता है?**

**A.** जब call stack पूरी तरह खाली हो। Microtasks (promises, queueMicrotask) का queue इससे पहले पूरी तरह खाली किया जाता है, जो topic 75 में विस्तार से है।

**Q4. Queue में एक लंबा callback बाकी कामों पर क्या असर डालता है?**

**A.** वह callback पूरा होने तक stack पर रहता है, इसलिए पीछे के सभी callbacks और UI updates रुक जाते हैं। इसे blocking कहते हैं, और इससे बचने के लिए काम को छोटे हिस्सों में बाँटते हैं।

**Q5. `setImmediate` और `setTimeout(0)` में फर्क कब मायने रखता है?**

**A.** Main module में उनका क्रम अनिश्चित हो सकता है। I/O callback के अंदर `setImmediate` हमेशा पहले चलता है, क्योंकि check phase, timers phase से पहले आता है।

**Q. Tricky interview question**

```javascript
const fs = require("fs");

fs.readFile(__filename, () => {              // this callback runs in the I/O phase
  setTimeout(() => console.log("timeout"), 0);  // queue a timer
  setImmediate(() => console.log("immediate")); // queue an immediate
});
// What is printed, and in what order?
```

**A.** पहले `immediate`, फिर `timeout`। I/O callback के अंदर event loop poll phase में है, और `setImmediate` का callback check phase में उसी loop चक्र में चलता है। `setTimeout(0)` का callback अगले timers phase में चलता है, जो अगले चक्र में आता है। इसलिए I/O callback के अंदर `setImmediate` हमेशा `setTimeout(0)` से पहले चलता है। यह गारंटी केवल I/O callback के अंदर है। Main module में दोनों का क्रम बदल सकता है।

## [74. Event Loop — Complete Guide](../03-async/74-event-loop-complete-guide.md)

**Q1. Event loop क्या है?**

**A.** Event loop वह चक्र है जो देखता है कि call stack खाली है या नहीं, और खाली होने पर queues से अगला callback उठाकर चलाता है। इसी से single-threaded JavaScript एक साथ कई async कामों को संभालती है।

**Q2. Node.js के event loop के phases कौन-से हैं?**

**A.** Timers, pending callbacks, poll, check (setImmediate), और close callbacks। हर phase का अपना callback queue होता है, और चक्र इसी क्रम में दोहराया जाता है।

**Q3. `process.nextTick` और Promise microtask में क्या फर्क है?**

**A.** दोनों microtask हैं, पर nextTick queue, promise queue से पहले खाली होती है। इसलिए जब दोनों एक साथ queue हों, nextTick पहले चलता है।

**Q4. Event loop कब block होता है?**

**A.** जब कोई synchronous काम (लंबा loop, `readFileSync`, heavy JSON parse) call stack को लंबे समय तक रोक दे। तब timers और I/O callbacks देर से चलते हैं।

**Q5. `setImmediate` और `setTimeout(0)` का अंतर event loop के संदर्भ में क्या है?**

**A.** `setTimeout(0)` timers phase में चलता है, और `setImmediate` check phase में। Main module में उनका क्रम अनिश्चित है, पर I/O callback के अंदर `setImmediate` हमेशा पहले चलता है।

**Q. Tricky interview question**

```javascript
console.log("start");

setTimeout(() => {
  console.log("timeout 1");
  Promise.resolve().then(() => console.log("promise inside timeout 1"));
  process.nextTick(() => console.log("nextTick inside timeout 1"));
}, 0);

setTimeout(() => console.log("timeout 2"), 0);

Promise.resolve().then(() => console.log("promise"));
console.log("end");
```

**A.** `start`, `end`, `promise`, `timeout 1`, `nextTick inside timeout 1`, `promise inside timeout 1`, `timeout 2`।

- पहले सारा sync code: `start`, `end`।
- फिर microtasks: `promise` (main module के microtasks)।
- Timers phase में पहला callback `timeout 1` चलता है।
- Node 11+ में हर timer callback के बाद microtasks पूरे खाली होते हैं। इनमें पहले `nextTick` queue, फिर promise queue आती है, इसलिए `nextTick inside timeout 1` पहले और `promise inside timeout 1` बाद में।
- आख़िर में `timeout 2`, जो उसी timers phase में अगला callback है।

## [75. Microtask Queue vs Macrotask Queue](../03-async/75-microtask-queue-vs-macrotask-queue.md)

**Q1. Microtask और macrotask में मुख्य फर्क क्या है?**

**A.** Microtasks (promise callbacks, queueMicrotask, nextTick) हर macrotask के बाद तुरंत और पूरे drain होते हैं। Macrotasks (timers, I/O, setImmediate) event loop के phases में एक-एक करके चलते हैं।

**Q2. `process.nextTick` और Promise में कौन पहले चलता है?**

**A.** nextTick queue, promise queue से पहले drain होती है। दोनों microtasks हैं, पर Node में nextTick का अपना higher-priority queue है।

**Q3. क्या microtask queue में नए microtasks जुड़ सकते हैं और कब चलते हैं?**

**A.** हाँ। Drain के दौरान जुड़े नए microtasks भी उसी drain में चलते हैं, जब तक queue खाली न हो। इसीलिए बहुत लंबी microtask chain timers और I/O को रोक सकती है।

**Q4. Long-running काम को microtask में क्यों नहीं डालना चाहिए?**

**A.** Microtasks macrotask की तरह बीच में नहीं रुकते। एक लंबा काम पूरी event loop को तब तक रोक देगा जब तक वह खत्म न हो। Chunks में बाँटकर `setImmediate` से yield करो।

**Q5. `queueMicrotask` का use कब करें?**

**A.** जब किसी callback को बस इतनी जल्दी चलाना हो कि वह मौजूदा sync code के बाद, पर अगले macrotask से पहले चले। Promise के बिना सीधा microtask schedule करने के लिए यह standard API है।

**Q. Tricky interview question**

```javascript
setTimeout(() => console.log("T1"), 0);

Promise.resolve().then(() => {
  console.log("P1");
  setTimeout(() => console.log("T2"), 0);
  return Promise.resolve().then(() => console.log("P2"));
}).then(() => console.log("P3"));

queueMicrotask(() => console.log("Q1"));

console.log("sync");
// What is the exact order of the output?
```

**A.** `sync`, `P1`, `Q1`, `P2`, `P3`, `T1`, `T2`।

- Sync code: `sync` print होता है, और T1 timer व दो microtasks queue में जाते हैं (P1 का callback, फिर Q1)।
- Microtask drain: `P1` print होता है, `T2` timer जुड़ता है, और inner `P2` callback microtask queue में जाता है। P1 का return value एक promise है, इसलिए resolution में दो extra microtask ticks लगते हैं।
- Queue में अब `Q1`, `P2`, और promise resolution का job है। `Q1` चलता है, फिर `P2`।
- Resolution पूरा होने पर `P3` चलता है, यह सब अभी उसी microtask drain में है।
- Drain खत्म होने पर timers: `T1` पहले (पहले queue हुआ), फिर `T2`।

## [76. setTimeout + setInterval](../03-async/76-settimeout-and-setinterval.md)

**Q1. `setTimeout` और `setInterval` में क्या फर्क है?**

**A.** `setTimeout` callback को एक बार, तय समय के बाद चलाता है। `setInterval` उसे हर तय अंतराल पर बार-बार चलाता है, जब तक `clearInterval` न हो।

**Q2. `setTimeout` का delay क्या guarantee करता है?**

**A.** कम से कम उतना delay। Call stack या event loop व्यस्त हो तो callback देर से चलता है। Node में 0 ms को 1 ms माना जाता है।

**Q3. Timer को cancel कैसे करें?**

**A.** `setTimeout` या `setInterval` का लौटाया handle `clearTimeout` या `clearInterval` को देकर। Handle सही जगह रखना ज़रूरी है, वरना timer बंद नहीं होगा।

**Q4. `setInterval` के बजाय recursive `setTimeout` कब बेहतर है?**

**A.** जब callback async हो और उसका समय अनिश्चित हो। Recursive `setTimeout` अगला run तभी schedule करता है जब पिछला पूरा हो, इसलिए overlap नहीं होता।

**Q5. Node.js में timer का return value क्या है?**

**A.** Node में `setTimeout` एक `Timeout` object लौटाता है, जो `clearTimeout` में जाता है। Browser में यह number होता है। Node में `timer.unref()` से timer process को जिंदा नहीं रखता।

**Q. Tricky interview question**

```javascript
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log("var:", i), 0);   // var is function-scoped (one shared i)
}

for (let j = 0; j < 3; j++) {
  setTimeout(() => console.log("let:", j), 0);   // let makes a new j for each iteration
}
// What is printed?
```

**A.** `var: 3`, `var: 3`, `var: 3`, फिर `let: 0`, `let: 1`, `let: 2`।

- `var i` पूरे function में एक ही variable है। Timers बाद में चलते हैं, तब तक loop खत्म होकर `i` 3 हो चुका होता है।
- `let j` हर iteration के लिए नया binding बनाता है। हर callback अपनी iteration का `j` पकड़ता है।
- यह closure और scope का सवाल है, पर timers के async होने से यह दिखता है।

## [77. Callbacks](../03-async/77-callbacks.md)

**Q1. Callback क्या है?**

**A.** Callback वह function है जिसे किसी दूसरे function को argument के रूप में दिया जाता है, ताकि async काम पूरा होने पर उसे बुलाया जाए।

**Q2. Error-first convention क्या है?**

**A.** Node.js callbacks का पहला argument error होता है (सफल होने पर `null`), और बाकी arguments result होते हैं। इससे caller हमेशा पहले error जाँच सकता है।

**Q3. Callbacks से promises की ओर बदलाव क्यों हुआ?**

**A.** Callbacks में nested pyramid बनता है, error handling बिखरता है, और return value नहीं मिलता। Promises chain लिखने, एक जगह error पकड़ने, और `await` से sequential code देने में आसान हैं।

**Q4. `util.promisify` क्या करता है?**

**A.** यह error-first callback वाले function को Promise लौटाने वाले function में बदल देता है। Node के built-in APIs में इसका उपयोग आम है, जैसे `util.promisify(fs.readFile)`।

**Q5. Callback को दो बार call होने से कैसे रोकें?**

**A.** `return` लिखो, या एक guard flag (जैसे `called`) रखो। Library APIs में यह ज़रूरी है, क्योंकि दो बार चला callback अक्सर अजीब state बनाता है।

**Q. Tricky interview question**

```javascript
function getOrder(id, cb) {
  if (!id) cb(new Error("missing id"));      // no return here
  cb(null, { id, total: 100 });              // runs even after the error call
}

getOrder(undefined, (err, order) => {
  console.log(err ? "err" : "ok", order);    // what gets printed, and how many times?
});
```

**A.** दो lines छपती हैं:
```
err undefined
ok { id: undefined, total: 100 }
```
`cb` को दो बार बुलाया गया। पहली बार `err` set था, इसलिए `err ? "err" : "ok"` `"err"` बना, और `order` `undefined` था। दूसरी बार `err` `null` था, तो `"ok"` छपा। `if` के बाद `return` न होने के कारण callback दो बार चला। Fix: `return cb(...)` लिखो।

## [78. Callback Hell (Pyramid of Doom)](../03-async/78-callback-hell-pyramid-of-doom.md)

**Q1. Callback hell क्या है?**

**A.** Dependent async steps को एक-दूसरे के callback के अंदर nest करना। इससे code दाईं ओर बढ़ता है, पढ़ना कठिन होता है, और error handling बिखर जाता है।

**Q2. Callback hell को कैसे सुधारें?**

**A.** हर step को नाम वाला function बनाकर flat रखें, helper (जैसे `series`) से tasks को sequence में चलाएँ, या promises और async/await इस्तेमाल करें।

**Q3. Callback hell में error handling क्यों मुश्किल है?**

**A.** हर level पर अलग `if (err)` चाहिए, और कोई error ऊपर के `try/catch` तक नहीं पहुँचता, क्योंकि callback बाद में अलग stack पर चलता है।

**Q4. Promises callback hell को कैसे हल करते हैं?**

**A.** Promise chain में हर step `then` में flat रहता है, और error एक `catch` तक bubble करता है। `async/await` इसे sync जैसा पढ़ने लायक बनाता है।

**Q5. क्या हर nested callback बुरा है?**

**A.** नहीं। एक या दो स्तर का nesting ठीक है, खासकर event listeners या array callbacks में। Problem तब है जब dependent async steps गहराई में जाते रहें।

**Q. Tricky interview question**

```javascript
function step(name, cb) {
  setTimeout(() => cb(null, name), 0);      // result comes later, asynchronously
}

try {
  step("A", (err, a) => {
    step("B", (err2, b) => {
      throw new Error("boom in B");          // thrown inside a timer callback
    });
  });
  console.log("try finished");
} catch (e) {
  console.log("caught:", e.message);         // is this line ever printed?
}
```

**A.** `try finished` छपता है, पर `caught: boom in B` कभी नहीं। `try` block केवल उसी sync call stack को cover करता है जो उसके अंदर चला। `step` का callback बाद में timer queue से चलता है, उस समय `try` कब का खत्म हो चुका है। `boom in B` एक uncaught exception बन जाता है, और Node process error के साथ बंद हो जाता है (exit code 1)। यही कारण है कि callback-based nested code में error handling हर level पर ज़रूरी है।

## [79. Promises — Complete Guide](../03-async/79-promises-complete-guide.md)

**Q1. Promise क्या है?**

**A.** Async काम के भविष्य के result का object। State `pending` से शुरू होकर `fulfilled` या `rejected` बनती है, और एक बार settle होने पर बदलती नहीं।

**Q2. `then`, `catch`, `finally` में क्या फर्क है?**

**A.** `then` fulfilled value पर चलता है, `catch` rejection पर, और `finally` दोनों हालात में बिना value के। तीनों नया Promise लौटाते हैं, इसलिए chain बनती है।

**Q3. `Promise.all`, `allSettled`, `race`, `any` में क्या फर्क है?**

**A.** `all` सब fulfilled होने पर array देता है, पर एक reject होते ही reject। `allSettled` हर outcome देता है। `race` पहले settle होने वाले को लेता है। `any` पहले fulfilled को लेता है, और सब reject हों तो `AggregateError` देता है।

**Q4. Promise constructor के अंदर throw हो तो क्या होता है?**

**A.** Executor के अंदर sync throw हो तो Promise उसी error से reject हो जाता है। उसे `.catch` या `await` के try/catch से पकड़ा जा सकता है।

**Q5. Promise chain में error कहाँ पकड़ा जाता है?**

**A.** Error अगले उपलब्ध `.catch` तक bubble करता है। जब तक कोई catch न हो, वह unhandled rejection बनता है। इसलिए chain के अंत में एक catch रखना अच्छा अभ्यास है।

**Q. Tricky interview question**

```javascript
Promise.resolve(1)
  .then((x) => x + 1)                         // 1 + 1 = 2
  .then((x) => {
    throw new Error("boom " + x);             // throws with message "boom 2"
  })
  .catch((e) => {
    console.log(e.message);                   // handles the error
    return 10;                                // returning a value recovers the chain
  })
  .then((x) => console.log("value", x));      // what is printed here?
```

**A.** पहले `boom 2` छपता है, फिर `value 10`। `throw` होते ही chain रुक जाती है और अगला `.then` skip होता है। `.catch` error पकड़ता है, उसके अंदर log होता है, और `return 10` से chain को "recover" करता है। इसलिए बाद का `.then` fulfilled value `10` के साथ चलता है। अगर `catch` में `return` न होता, तो `x` `undefined` होता।

## [80. Promise States (pending, fulfilled, rejected)](../03-async/80-promise-states-pending-fulfilled-rejected.md)

**Q1. Promise की तीन states कौन-सी हैं?**

**A.** `pending` (result अभी नहीं आया), `fulfilled` (सफल, एक value के साथ), और `rejected` (असफल, एक reason के साथ)।

**Q2. Settled promise का state कब बदल सकता है?**

**A.** कभी नहीं। एक बार `fulfilled` या `rejected` होने पर वह हमेशा वही रहता है। बाद की resolve/reject calls ignore होती हैं।

**Q3. `fulfilled` और `rejected` में अंतर के लिए handlers कौन-से हैं?**

**A.** `.then(onFulfilled, onRejected)` या `.then(...).catch(...)`। `await` के साथ try/catch भी rejection पकड़ता है।

**Q4. Promise state सीधे code से पढ़ी जा सकती है?**

**A.** JavaScript में standard API नहीं है। `console.log` में दिखता है, पर code से पढ़ने के लिए tracker (जैसे ऊपर का `track`) या custom Deferred बनाना पड़ता है।

**Q5. Pending promise से बचने के लिए क्या करें?**

**A.** Timeout के साथ `Promise.race` लगाएँ, या cancellation signal (AbortController) इस्तेमाल करें। Pending promise अनिश्चित समय तक रह सकता है, इसलिए उसे बिना सीमा के await न करें।

**Q. Tricky interview question**

```javascript
const p = new Promise((resolve, reject) => {
  resolve("first");                          // this settles the promise
  reject(new Error("second"));               // ignored: already fulfilled
  resolve("third");                          // ignored too
});

p.then((v) => console.log(v))                // what is printed?
 .catch((e) => console.log("caught", e.message));
```

**A.** `first`। Promise पहली `resolve("first")` से fulfilled हो गया। उसके बाद `reject` और दूसरा `resolve` ignore हुए, क्योंकि settle होने के बाद state नहीं बदलती। इसलिए `.catch` कभी नहीं चलता, और `.then` को `"first"` मिलता है। यही "settle once" नियम है।

## [81. Promise Chaining](../03-async/81-promise-chaining.md)

**Q1. What does `.then()` return?**

**A.** A brand-new Promise. It is not the same promise it was called on. That new promise resolves with whatever the callback returns, or waits if the callback returns a promise.

**Q2. What happens if a `.then()` callback throws an error?**

**A.** The promise returned by that `.then()` is rejected with the error. The next `.then()` with no error handler is skipped, and the chain continues until a `.catch()` or `.then(_, onError)` handles it.

**Q3. Why do we return a promise inside `.then()` instead of calling it and ignoring it?**

**A.** If you return it, the chain waits for it and gets its resolved value, and errors in it are caught by the chain. If you don't return it, the next step runs immediately with `undefined`, and the error becomes an unhandled rejection.

**Q4. What is the difference between `.then(a).catch(b)` and `.then(a, b)`?**

**A.** `.then(a, b)` handles a rejection only from the previous promise, not from `a` itself. `.then(a).catch(b)` also catches errors thrown inside `a`. Usually `.then(a).catch(b)` is what you want.

**Q5. Does `.finally()` change the value passed down the chain?**

**A.** No. `.finally()` runs the callback with no arguments and passes the original value or error through. The only exception: if the `finally` callback itself throws or returns a rejected promise, that error replaces the original result.

**Q. Tricky interview question**

```javascript
console.log("start");

Promise.resolve(1)
  .then((x) => {
    console.log("A", x);       // step A runs first (after sync code)
    return x + 1;              // next value is 2
  })
  .then((x) => {
    throw new Error("boom " + x); // throws with message "boom 2"
  })
  .catch((e) => {
    console.log("B", e.message);  // catch receives the error
    return 10;                    // recovers: next value is 10
  })
  .then((x) => console.log("C", x))  // runs with 10
  .finally(() => console.log("D"));  // runs at the end, no value

console.log("end");
```

**A.**

```
start
end
A 1
B boom 2
C 10
D
```
**Why:** `console.log("start")` and `console.log("end")` are synchronous, so they print first. Promise callbacks are microtasks that run after the current script finishes, in chain order. The second `.then` throws, which rejects the chain. The `.catch` handles the error and returns `10`, which turns the chain back into a fulfilled state, so `C 10` prints. `.finally` runs last and receives no value.

## [82. Promise Methods (all, allSettled, race, any)](../03-async/82-promise-methods-all-allsettled-race-any.md)

**Q1. What is the difference between `Promise.all` and `Promise.allSettled`?**

**A.** `all` fails fast: it rejects on the first rejection and discards other results. `allSettled` waits for every promise and always fulfills with an array of `{status, value}` or `{status, reason}` objects, so you can see every outcome.

**Q2. Does `Promise.all` keep the order of results?**

**A.** Yes. The result array is in the same order as the input array, not the order in which the promises finished. That is why destructuring `const [a, b] = await Promise.all([...])` is safe.

**Q3. How is `Promise.race` different from `Promise.any`?**

**A.** `race` settles with the first promise to settle, whether it fulfills or rejects. `any` ignores rejections and settles with the first promise to fulfill. `any` only rejects if every promise rejects, and then it throws an `AggregateError`.

**Q4. When would you use `Promise.race` in real code?**

**A.** Mainly for timeouts: race the real request against a timer that rejects. The first one to settle wins. This is the standard `withTimeout` pattern.

**Q5. What happens to the other promises after `Promise.race` or `Promise.all` has already settled?**

**A.** They are not cancelled. Each promise keeps running to completion. A rejected one that nobody handles can cause an unhandled rejection, so `allSettled` or a `.catch` on each is safer. To actually cancel network work, use `AbortController` (topic 88).

**Q. Tricky interview question**

```javascript
// Edge cases with empty arrays
const a = Promise.all([]);           // empty input: resolves right away with []
const b = Promise.race([]);          // empty input: NEVER settles (pending forever)
const c = Promise.any([]);           // empty input: rejects with AggregateError (no fulfilled)

a.then((v) => console.log("a:", v));                    // a: []
c.catch((e) => console.log("c:", e.constructor.name, e.errors.length)); // c: AggregateError 0
b.then(() => console.log("b fulfilled"), () => console.log("b rejected")); // never prints

console.log("sync");                                     // runs first, before any callback
```

**A.**

```
sync
a: []
c: AggregateError 0
```
**Why:** `console.log("sync")` is synchronous, so it prints first. `Promise.all([])` and `Promise.any([])` settle immediately when they are created (`all` fulfills with `[]`, `any` rejects with an `AggregateError` whose `errors` array is empty). Their `.then` and `.catch` callbacks are queued as microtasks in the order they were attached, so `a:` prints before `c:`. `Promise.race([])` has no promise to settle from, so it stays pending forever and its callbacks never run. Node exits because nothing keeps the event loop alive.

## [83. async/await — Complete Guide](../03-async/83-async-await-complete-guide.md)

**Q1. What does an `async` function return?**

**A.** Always a Promise. If the body returns a plain value, that value resolves the promise. If the body throws, the promise rejects.

**Q2. Does `await` block the whole Node.js process?**

**A.** No. It pauses only the async function it is inside. The event loop keeps handling other requests and timers while that function waits.

**Q3. What is the difference between `await` in sequence and `await` with `Promise.all`?**

**A.** Sequential awaits start each call only after the previous one finishes, so times add up. `Promise.all` starts all the calls first and waits for them together, so the total time is about the slowest call.

**Q4. How do you handle errors with `async`/`await`?**

**A.** Wrap the `await` in `try/catch`. A rejected promise throws at the `await` line, so the catch block receives it. Remember that a `return promise` without `await` inside `try` is not caught.

**Q5. Can you use `await` at the top level of a file?**

**A.** Only in ES modules (`.mjs` or `"type": "module"` in package.json) and in some runtimes. In a plain CommonJS `.js` file, wrap the code in an `async` function, as in the examples above.

**Q. Tricky interview question**

```javascript
async function f() {
  console.log(1);                  // runs synchronously when f() is called
  await null;                      // pauses f; the rest becomes a microtask
  console.log(2);                  // runs later, after the current sync code
  return 3;                        // resolves the promise returned by f()
}

console.log(0);                    // sync
f().then((v) => console.log("v", v)); // attach a callback to f's promise
console.log(4);                    // sync
```

**A.**

```
0
1
4
2
v 3
```
**Why:** Code runs top to bottom until something must wait. `console.log(0)` prints first. Calling `f()` runs its body up to `await null`, so `1` prints. `f()` then returns a pending promise, and `console.log(4)` runs. Only then does the microtask queue run: `f` resumes, prints `2`, and returns `3`, which resolves the promise. The `.then` callback is queued and prints `v 3`. The key point is that `await` always yields, even when it awaits a plain value like `null`.

## [84. Error Handling in async/await](../03-async/84-error-handling-in-async-await.md)

**Q1. How does `await` report a rejected promise?**

**A.** It throws the rejection reason at the line of the `await`. You catch it with `try/catch` like any other thrown error.

**Q2. Why does `return promise` inside `try` skip the catch?**

**A.** Because `return` without `await` does not wait inside the `try`. The `try` block completes normally and the rejected promise is handed to the caller. Use `return await` to catch it locally.

**Q3. What is an unhandled rejection and why does it matter?**

**A.** It is a rejected promise with no `.catch` or `try/catch` attached. Node.js emits `unhandledRejection`, and in modern Node versions the default behavior is to crash the process. This is why every promise chain should end in a handler.

**Q4. What is the purpose of `finally` in `async` code?**

**A.** `finally` runs cleanup code (closing connections, releasing locks, stopping spinners) whether the `try` succeeded or failed. It does not swallow the error unless you add a `return` inside it.

**Q5. How do you attach a cause to a re-thrown error?**

**A.** Use `new Error(message, { cause: originalError })` (ES2022). The original error stays available as `err.cause`, which keeps the stack trace useful for debugging.

**Q. Tricky interview question**

```javascript
async function a() {
  try {
    return Promise.reject(new Error("oops"));  // returned WITHOUT await
  } catch (e) {
    console.log("caught in a");                // is this printed?
    return "from catch";
  }
}

a()
  .then((v) => console.log("ok:", v))         // is this called?
  .catch((e) => console.log("outer:", e.message));
```

**A.**

```
outer: oops
```
**Why:** `return Promise.reject(...)` does not throw inside `try`. It returns a rejected promise, and the `try/catch` has already finished its job by the time that rejection is handled. The async function therefore resolves its own promise with that rejected promise, which makes the outer promise reject with `oops`. The `catch` block never runs, so `caught in a` is never printed, and the `.then` is skipped. Adding `await` before `Promise.reject(...)` fixes this.

## [85. Fetch API](../03-async/85-fetch-api.md)

**Q1. Does `fetch` reject when the server returns 500?**

**A.** No. It rejects only for network-level failures (DNS, offline, CORS, abort). HTTP error statuses still resolve, so check `response.ok`.

**Q2. What does `response.ok` mean?**

**A.** It is `true` when the status is in the range 200 to 299, and `false` otherwise.

**Q3. How do you send JSON with `fetch`?**

**A.** Set `method` to `"POST"` (or PUT/PATCH), set the header `Content-Type: application/json`, and pass `body: JSON.stringify(data)`.

**Q4. Can you call `response.json()` twice?**

**A.** No. The body is a stream that can be read once. Store the result in a variable if you need it more than once, or use `response.clone()` before reading.

**Q5. How do you add a timeout to `fetch`?**

**A.** Pass `signal: AbortSignal.timeout(ms)` (Node 17.3+ and modern browsers). The request aborts after `ms` milliseconds. Topic 88 covers `AbortController` in depth.

**Q. Tricky interview question**

```javascript
// A Response built locally (same class fetch returns) with status 404
const res = new Response(JSON.stringify({ id: 1 }), { status: 404 });

console.log("ok?", res.ok, "status:", res.status);  // what is printed?

(async () => {
  console.log(await res.json());                    // first read: works
  try {
    await res.json();                               // second read: ?
  } catch (err) {
    console.log("error name:", err.name);           // what is the error name?
  }
})();
```

**A.**

```
ok? false status: 404
{ id: 1 }
error name: TypeError
```
**Why:** `res.ok` is `false` because the status is 404, which is outside 200–299. That is the same check you must do with real `fetch`, because `fetch` would resolve with this response instead of rejecting. The body is a stream, and it can be consumed only once. The first `res.json()` reads it and returns `{ id: 1 }`. The second call finds the body already used and throws a `TypeError` ("Body is unusable").

## [86. XMLHttpRequest (legacy)](../03-async/86-xmlhttprequest-legacy.md)

**Q1. What are the four states of `readyState`?**

**A.** 0 UNSENT (object created), 1 OPENED (`open()` called), 2 HEADERS_RECEIVED (headers arrived), 3 LOADING (body arriving), and 4 DONE (complete). Some interviews only ask for 0, 1, and 4.

**Q2. What is the difference between `onload` and `onerror`?**

**A.** `onload` fires whenever the response arrives, including 404 and 500. `onerror` fires only for network-level failures (no response at all). So you must check `status` inside `onload`.

**Q3. Why is XHR called "legacy"?**

**A.** It uses callbacks instead of promises, is verbose, and has been replaced by `fetch`, which works with `async`/`await`, streams, and `AbortController`. XHR is still needed for upload progress events, which `fetch` does not expose.

**Q4. What is the difference between XHR and `fetch` on HTTP errors?**

**A.** Both deliver 404 and 500 responses without throwing. In both cases you must check the status yourself. The difference is that `fetch` uses promises, and XHR uses callbacks.

**Q5. What is the default for `xhr.timeout`?**

**A.** 0, which means no timeout. Set it to a number of milliseconds to make the request fail with `ontimeout` after that time.

**Q. Tricky interview question**

```javascript
// Same FakeXHR as the examples: readyState and events follow the real XHR order.
class MiniXHR {
  constructor() { this.readyState = 0; this.log = []; } // starts UNSENT, no events yet
  open() { this.readyState = 1; this.onreadystatechange?.(); } // fires synchronously
  send() {
    setTimeout(() => {                    // response is always asynchronous
      this.readyState = 4;
      this.onreadystatechange?.();        // DONE event
      this.onload?.();                    // load event after the state change
    }, 0);
  }
}

const x = new MiniXHR();
x.onreadystatechange = () => console.log("rsc:", x.readyState); // state change handler
x.onload = () => console.log("load");     // load handler

console.log("A:", x.readyState);          // what is printed here?
x.open();                                 // open fires readystatechange immediately
console.log("B:", x.readyState);          // and here?
x.send();                                 // response comes later
console.log("C");                         // and this?
```

**A.**

```
A: 0
rsc: 1
B: 1
C
rsc: 4
load
```
**Why:** Before `open()`, the state is 0 (UNSENT), so `A: 0` prints. `open()` changes the state to 1 and fires `onreadystatechange` synchronously, so `rsc: 1` prints right inside `open()`, before `B: 1`. `send()` schedules the response with `setTimeout`, so it does not finish immediately. `C` prints next. Later the timer runs, the state becomes 4, `onreadystatechange` prints `rsc: 4`, and then `onload` prints `load`. The key idea is that `open()` is synchronous and the response is always asynchronous.

## [87. AJAX](../03-async/87-ajax.md)

**Q1. Is AJAX an API?**

**A.** No. AJAX is a technique: send an HTTP request from JavaScript in the background and update part of the page. The APIs used for it are `XMLHttpRequest` and `fetch`.

**Q2. What does the "X" in AJAX stand for, and is it still relevant?**

**A.** XML. It is historical. Most AJAX today uses JSON, though the name stayed the same.

**Q3. What is a race condition in AJAX?**

**A.** When responses arrive in a different order from the requests, an older response can overwrite a newer one. The fix is to track the latest request and ignore the others, or to cancel old requests with `AbortController`.

**Q4. Why is AJAX better than a full page reload for search?**

**A.** It sends only the data needed, avoids repainting the whole page, keeps the user's typed text and scroll position, and feels faster.

**Q5. Does AJAX work without JavaScript?**

**A.** No. The request and the update both need JavaScript. Pages that must work without JavaScript use normal form submissions and full page responses.

**Q. Tricky interview question**

```javascript
const results = [];                                  // what the page would show, in order

function search(term, delayMs) {                     // no guard, just a timer as "network"
  setTimeout(() => results.push(term), delayMs);     // render when the response arrives
}

search("a", 100);                                    // slow response for the first keystroke
search("ab", 10);                                    // fast response for the second keystroke

setTimeout(() => console.log(results), 200);         // what is printed?
```

**A.**

```
[ 'ab', 'a' ]
```
**Why:** Both requests run at the same time. The response for `"ab"` arrives at 10ms, so it is pushed first. The response for `"a"` arrives at 100ms, so it is pushed second and overwrites what the user sees with stale data. The order of responses is decided by network timing, not by the order of the requests. The fix is to remember which request is newest and ignore the others, as in the advanced example.

## [88. AbortController](../03-async/88-abortcontroller.md)

**Q1. What is an `AbortController` and what does it contain?**

**A.** An object with one property, `signal` (an `AbortSignal`), and one method, `abort(reason)`. Calling `abort` marks the signal as aborted and dispatches an `abort` event.

**Q2. How do you cancel a `fetch`?**

**A.** Pass `signal: controller.signal` in the options. Calling `controller.abort()` makes `fetch` reject with an `AbortError`.

**Q3. Can an aborted signal be reset?**

**A.** No. Create a new controller for each new operation.

**Q4. What does `AbortSignal.timeout(ms)` do?**

**A.** It returns a signal that aborts automatically after `ms` milliseconds, with a `TimeoutError` as its reason. You do not need to create a controller or timer yourself.

**Q5. What does `AbortSignal.any([...])` do?**

**A.** It returns one signal that aborts when any of the input signals aborts, and it uses that input's reason. This is how you combine a timeout with a user cancel.

**Q. Tricky interview question**

```javascript
const c = new AbortController();                             // a fresh controller

c.signal.addEventListener("abort", () => console.log("listener 1")); // listener before abort
c.abort("network lost");                                     // abort with a custom reason

console.log("aborted:", c.signal.aborted, "reason:", c.signal.reason); // what is printed?

c.abort("second call");                                      // second abort: any effect?
c.signal.addEventListener("abort", () => console.log("listener 2")); // added after abort

console.log("done");
```

**A.**

```
listener 1
aborted: true reason: network lost
done
```
**Why:** `c.abort("network lost")` runs synchronously and fires the `abort` event right away, so `listener 1` prints before the next line. The reason is stored on the signal, so the log shows `reason: network lost`. The second `abort("second call")` does nothing, because a signal can be aborted only once, and the reason stays `"network lost"`. `listener 2` is added after the abort event has already been dispatched, so it never runs.

## [89. Async Generators](../03-async/89-async-generators.md)

**Q1. What is the difference between a generator and an async generator?**

**A.** A generator (`function*`) is synchronous and each `next()` returns `{ value, done }` directly. An async generator (`async function*`) returns a promise from `next()`, so each step can `await` I/O.

**Q2. What does `for await...of` do?**

**A.** It calls `next()` on the async iterable, awaits each returned promise, and runs the loop body with `value` until `done` is `true`. It works with async generators and with arrays of promises.

**Q3. What happens when you `break` out of a `for await` loop?**

**A.** JavaScript calls the iterator's `return()` method. For an async generator, that resumes it with a return, so its `finally` blocks run. This is the way to release resources when a consumer stops early.

**Q4. Is an async generator lazy?**

**A.** Yes. Nothing runs until the first `next()` call, and each step runs only when the consumer asks for it. This is why paginated APIs fetch the next page only when needed.

**Q5. When would you prefer a stream or an async generator over `Promise.all`?**

**A.** When the data is large, arrives over time, or should be processed as it comes. `Promise.all` waits for everything and holds all results in memory, while an async generator yields one value at a time.

**Q. Tricky interview question**

```javascript
async function* gen() {
  console.log("start");          // runs only when next() is first called
  yield 1;                       // pause here and give 1
  console.log("after yield");    // runs when the next value is requested
  yield 2;                       // pause again and give 2
}

const it = gen();                // creates the generator: body has NOT run
console.log("created");           // printed first

(async () => {
  console.log(await it.next());  // what is printed, and in which order?
  console.log("between");
  console.log(await it.next());  // what now?
})();
```

**A.**

```
created
start
{ value: 1, done: false }
between
after yield
{ value: 2, done: false }
```
**Why:** Calling `gen()` only creates the generator object, so nothing in the body runs and `created` prints first. The IIFE then calls `it.next()`, which starts the body synchronously: `start` prints, and the body reaches `yield 1`. The first `next()` promise resolves with `{ value: 1, done: false }`, and `await` lets the IIFE print it. The loop then prints `between`. The second `next()` resumes the body after the first `yield`, so `after yield` prints. Then `yield 2` resolves the second promise. The generator stays paused between values, which is what makes it lazy.

## [90. Concurrency vs Parallelism](../03-async/90-concurrency-vs-parallelism.md)

**Q1. What is the difference between concurrency and parallelism?**

**A.** Concurrency is managing many tasks in overlapping time, switching when one waits. Parallelism is running tasks at the same instant on multiple cores. Node.js is concurrent on one thread by default.

**Q2. Is Node.js single-threaded?**

**A.** The JavaScript code runs on one main thread, but Node uses other threads internally (libuv thread pool for file system, DNS, and crypto work). You get true JS parallelism only with `worker_threads` or `cluster`.

**Q3. Why does `Promise.all` not make CPU work faster?**

**A.** Each CPU-bound function runs to completion on the same thread before the next one starts. `Promise.all` only helps when the tasks spend time waiting for I/O.

**Q4. When should you use worker threads?**

**A.** For CPU-heavy work that would block the event loop: image processing, encryption, large parsing, or heavy calculations. Avoid them for I/O, since I/O is already concurrent.

**Q5. What is the difference between `worker_threads` and `cluster`?**

**A.** `cluster` starts multiple processes that share a server port, mainly for handling more HTTP requests across cores. `worker_threads` runs JS in threads inside one process and can share memory through `SharedArrayBuffer`.

**Q. Tricky interview question**

```javascript
const start = Date.now();

setTimeout(() => console.log("A", Date.now() - start >= 50), 50);  // due at 50ms

while (Date.now() - start < 200) {}                 // busy 200ms on the main thread

setTimeout(() => console.log("B"), 0);              // due at about 200ms + 1ms
Promise.resolve().then(() => console.log("C"));     // microtask
console.log("D");                                   // synchronous
```

**A.**

```
D
C
A true
B
```
**Why:** `D` is synchronous code, so it prints first. After the script finishes, Node runs microtasks before any timer, so `C` prints next. Then the event loop runs timers. Both timers are overdue by the time the loop gets to them, because the busy loop blocked the thread for 200ms. Node runs expired timers in order of their due time: `A` was due at 50ms, and `B` was scheduled after the busy loop, so it is due at about 201ms. Therefore `A true` prints before `B`. Blocking the thread delays every timer, but it does not change the order in which they were due.
