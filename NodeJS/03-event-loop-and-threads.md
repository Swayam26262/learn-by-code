# Day 3: Node's Event Loop, nextTick, Thread Pool, Worker Threads

![Day 3 cheat sheet](sketches/03-event-loop-and-threads.svg)

> Your [JavaScript/04-event-loop.js](../JavaScript/04-event-loop.js) covered the browser version (sync, microtasks, macrotask). Node adds **phases** and **process.nextTick** on top of that.

## 1. The big picture

1. Node runs your file top to bottom (all the **sync** code).
2. Then it enters the **event loop** and keeps going round while there is still work waiting (timers, open sockets, file reads...).
3. When nothing is left, the process exits.

## 2. The 6 phases (in order)

```
   ┌──────────────► timers          setTimeout / setInterval callbacks
   │                pending         some system errors from last round (e.g. TCP errors)
   │                idle/prepare    internal only, ignore
   │                poll            waits for I/O, runs I/O callbacks (fs, network)
   │                check           setImmediate callbacks
   └─────────────── close           'close' events, e.g. socket.on('close')
```

The 5 you name in interviews: **timers -> pending -> poll -> check -> close**.

- **timers:** runs `setTimeout`/`setInterval` callbacks whose time is up. The delay is a **minimum**, not a promise.
- **poll:** the main phase. Gets new I/O events and runs their callbacks. If nothing else is scheduled, Node **waits here** for I/O.
- **check:** runs `setImmediate` callbacks, right after poll.
- **close:** cleanup callbacks like `socket.on("close")`.

## 3. Microtasks in Node: nextTick first, then promises

Between **every callback** (Node 11+), Node empties two queues:

1. **process.nextTick queue** (all of it)
2. **promise microtask queue** (all of it, `.then`, `await` continuations, `queueMicrotask`)

```js
console.log("1 sync");
setTimeout(() => console.log("5 timeout"), 0);
setImmediate(() => console.log("6 immediate"));
Promise.resolve().then(() => console.log("4 promise"));
process.nextTick(() => console.log("3 nextTick"));
console.log("2 sync");
```

Output:

```
1 sync
2 sync
3 nextTick
4 promise
5 timeout
6 immediate
```

> `nextTick` is not really part of the event loop. It means "run this **before anything else**, right after the current operation".

### Danger: nextTick starvation

```js
function loop() {
    process.nextTick(loop); // keeps adding to the nextTick queue forever
}
loop();
setTimeout(() => console.log("never runs"), 0);
```

The nextTick queue never empties, so the loop never reaches the timers phase. I/O and timers **starve**. Recursive promises can do the same. Prefer `setImmediate` for "do this later" in a loop.

## 4. setImmediate vs setTimeout(fn, 0)

**In the main file:** the order is **not guaranteed**. It depends on how fast the process starts (whether 1 ms has passed when the loop reaches timers).

```js
setTimeout(() => console.log("timeout"), 0);
setImmediate(() => console.log("immediate"));
// could print either order
```

**Inside an I/O callback:** `setImmediate` **always** runs first, because after poll comes check, and timers come only in the next round.

```js
const fs = require("node:fs");

fs.readFile(__filename, () => {
    setTimeout(() => console.log("timeout"), 0);
    setImmediate(() => console.log("immediate"));
});
// immediate
// timeout   (always this order)
```

## 5. Puzzle with nested queues

```js
Promise.resolve().then(() => {
    console.log("A promise");
    process.nextTick(() => console.log("B tick inside promise"));
}).then(() => console.log("C promise 2"));

process.nextTick(() => {
    console.log("D tick");
    Promise.resolve().then(() => console.log("E promise inside tick"));
});
```

Output:

```
D tick                   <- nextTick queue first
A promise                <- then the promise queue
E promise inside tick    <- added while draining, same promise queue
C promise 2              <- same promise queue keeps draining
B tick inside promise    <- nextTick added during promises waits until promise queue is empty
```

## 6. The libuv thread pool

Your JS is on one thread, but some work **can't be done asynchronously by the OS**, so libuv runs it on a **thread pool** (default **4 threads**):

| Uses the thread pool | Does NOT use the pool (OS does it async) |
|---|---|
| `fs` (most file operations) | Network: TCP, HTTP, sockets |
| `crypto.pbkdf2`, `scrypt`, `randomBytes` | Timers |
| `zlib` compression | |
| `dns.lookup` | |

```js
const crypto = require("node:crypto");
const start = Date.now();

for (let i = 1; i <= 6; i++) {
    crypto.pbkdf2("pass", "salt", 100000, 64, "sha512", () => {
        console.log(`hash ${i}: ${Date.now() - start} ms`);
    });
}
// hashes 1-4 finish around the same time, 5-6 take about twice as long
// because only 4 threads are available
```

Change the size (before the pool is used): `UV_THREADPOOL_SIZE=8 node app.js` (max 1024).

## 7. Blocking the event loop

Anything heavy in **your JS code** blocks the single thread. No other request, timer or callback can run.

Common blockers: big `for` loops, `JSON.parse` on huge strings, sync functions (`fs.readFileSync`, `crypto.pbkdf2Sync`) inside a request handler, bad regexes (ReDoS), sorting huge arrays.

```js
// measure it
const start = Date.now();
setTimeout(() => console.log("timer late by", Date.now() - start - 10, "ms"), 10);

let sum = 0;
for (let i = 0; i < 2e9; i++) sum += i; // ~1-2 seconds of blocking
// the 10 ms timer fires about 1-2 seconds late
```

## 8. worker_threads: real parallel JS for CPU work

Each worker has its **own V8 instance and event loop**. They talk by **messages**.

```js
// worker-demo.js
const { Worker, isMainThread, parentPort, workerData } = require("node:worker_threads");

if (isMainThread) {
    console.log("main: starting worker");
    const worker = new Worker(__filename, { workerData: 2e9 });

    worker.on("message", (sum) => console.log("main: got result", sum));
    worker.on("error", (err) => console.error(err));

    // main thread stays free
    const timer = setInterval(() => console.log("main: still responsive"), 300);
    worker.on("exit", () => clearInterval(timer));
} else {
    let sum = 0;
    for (let i = 0; i < workerData; i++) sum += i;
    parentPort.postMessage(sum);
}
```

| | worker_threads | cluster / child_process |
|---|---|---|
| What | threads inside one process | separate processes |
| Memory | can share (`SharedArrayBuffer`) | separate |
| Use for | CPU-heavy JS (image resize, parsing) | using all CPU cores for a web server |

In real apps use a pool (e.g. `piscina`) instead of creating a worker per request.

## Interview lines

- "The Node event loop has phases: **timers, pending callbacks, poll, check, close**. Poll handles I/O, check runs `setImmediate`."
- "Between callbacks Node drains the **nextTick queue first, then the promise microtask queue**."
- "`setImmediate` vs `setTimeout(0)`: order is random in the main module, but inside an I/O callback **setImmediate always wins**."
- "Recursive `process.nextTick` can **starve** the event loop because the queue never empties."
- "libuv's **thread pool (4 by default)** handles fs, crypto, zlib and dns.lookup. Network I/O doesn't use it. Size is set with `UV_THREADPOOL_SIZE`."
- "CPU-heavy code blocks the event loop for all users. I'd move it to **worker_threads** or a separate service."
- "Workers are threads with their own event loop that communicate with messages; cluster forks processes to use all cores."
