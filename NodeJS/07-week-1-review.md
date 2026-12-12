# Day 7: Week 1 Review (Days 1 to 6)

![Day 7 cheat sheet](sketches/07-week-1-review.svg)

Read the one-line summaries, then do the practice test without looking. Answers are hidden under each question.

## Summary in 12 lines

1. Node = **V8** (runs JS) + **libuv** (event loop, async I/O, **4-thread pool**). Single JS thread: great for I/O, bad for CPU.
2. No `window`/`document`; you get `process`, `global`, `require`, `fs`. `globalThis` works everywhere.
3. `process.argv` args start at **index 2**. `process.env` values are **always strings**.
4. `^` = minor + patch, `~` = patch only. Commit the lockfile, use **`npm ci`** in CI.
5. CJS: `require` returns **`module.exports`**; never reassign `exports`. Modules are **cached** (singletons).
6. ESM: `import/export`, `.mjs` or `"type": "module"`, **live bindings**, `import.meta.dirname`.
7. Circular requires give a **half-finished** exports object. Fix with a third module.
8. Event loop phases: **timers -> pending -> poll -> check -> close**. Between callbacks: **nextTick queue, then promises**.
9. Inside I/O callbacks, `setImmediate` runs **before** `setTimeout(0)`.
10. `fs` sync methods **block**; use `fs/promises`. Use `path.join`. Error-first callbacks + `util.promisify`.
11. EventEmitter `emit` is **sync**; unhandled `'error'` event **crashes**; >10 listeners = leak warning.
12. Streams process **chunks**; backpressure via `write() === false` + `'drain'`; prefer **`pipeline`**. `req` is Readable, `res` is Writable.

## Practice test (15 questions)

**1.** What does libuv give Node?
<details><summary>Answer</summary>The event loop, async I/O, and the thread pool (default 4 threads) used for fs, crypto, zlib and dns.lookup.</details>

**2.** `PORT=8080 node -e "console.log(process.env.PORT + 1)"` prints?
<details><summary>Answer</summary><code>80801</code> (env values are strings).</details>

**3.** Which installs exactly what's in the lockfile and fails if package.json doesn't match?
<details><summary>Answer</summary><code>npm ci</code></details>

**4.** Does `^1.4.2` allow `1.9.0`? `2.0.0`? What about `~1.4.2` and `1.5.0`?
<details><summary>Answer</summary>Yes, no. <code>~1.4.2</code> does not allow 1.5.0 (patch only).</details>

**5.** File has `exports = { a: 1 }`. What does `require` of it return?
<details><summary>Answer</summary><code>{}</code>, because require returns module.exports, which was never changed.</details>

**6.** A file is required 3 times. How many times does its top-level code run?
<details><summary>Answer</summary>Once. After that it comes from the require cache.</details>

**7.** How do you get the current folder in an ES module?
<details><summary>Answer</summary><code>import.meta.dirname</code> (Node 20.11+), or <code>path.dirname(fileURLToPath(import.meta.url))</code>.</details>

**8.** Name the event loop phases in order.
<details><summary>Answer</summary>timers, pending callbacks, (idle/prepare), poll, check, close callbacks.</details>

**9.** Which runs first: a `process.nextTick` callback or a resolved promise's `.then`?
<details><summary>Answer</summary>nextTick.</details>

**10.** Why is `fs.readFileSync` inside an Express route bad?
<details><summary>Answer</summary>It blocks the event loop, so every other request waits until the file is read.</details>

**11.** What happens if you `emit('error')` with no error listener?
<details><summary>Answer</summary>The error is thrown and the process crashes.</details>

**12.** What does `writable.write()` returning `false` mean?
<details><summary>Answer</summary>Its buffer passed highWaterMark (backpressure). Stop writing and wait for the <code>drain</code> event.</details>

**13.** Why `pipeline` over `pipe`?
<details><summary>Answer</summary>pipeline forwards errors from any stream to one callback/promise and destroys all streams on failure, so nothing leaks.</details>

**14.** 401 vs 403?
<details><summary>Answer</summary>401: not authenticated (no or bad credentials). 403: authenticated but not allowed.</details>

**15.** Which HTTP methods are idempotent?
<details><summary>Answer</summary>GET, PUT, DELETE (also HEAD, OPTIONS). POST is not; PATCH isn't guaranteed.</details>

## Output puzzle

```js
const fs = require("node:fs");

console.log("A");
setTimeout(() => console.log("B"), 0);
Promise.resolve().then(() => console.log("C"));
process.nextTick(() => console.log("D"));

fs.readFile(__filename, () => {
    console.log("E");
    setTimeout(() => console.log("F"), 0);
    setImmediate(() => console.log("G"));
    process.nextTick(() => console.log("H"));
});

console.log("I");
```

<details><summary>Answer</summary>

```
A
I
D
C
B
E
H
G
F
```

Sync first (A, I), nextTick (D), promise (C), timers phase (B), then the file read finishes in poll (E), its nextTick (H), check phase (G), next round's timers (F). (B could in theory come after E if the file read were instant, but in practice the timer is ready first.)
</details>

## Streams coding task

Write `lines.js` that prints how many lines a file has, using a stream (not `readFile`).

<details><summary>Answer</summary>

```js
const fs = require("node:fs");

let lines = 0;
fs.createReadStream(process.argv[2])
    .on("data", (chunk) => {
        for (const byte of chunk) if (byte === 10) lines++; // 10 = '\n'
    })
    .on("end", () => console.log("lines:", lines))
    .on("error", (err) => console.error(err.message));
```
</details>

## Interview lines to re-read

Go back and read the "Interview lines" at the bottom of Days 1 to 6 out loud. If any line doesn't feel obvious, re-read that day's section.
