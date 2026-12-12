# Day 2: Modules (CommonJS + ES Modules)

![Day 2 cheat sheet](sketches/02-modules.svg)

Runnable code for this day is in [examples/02-modules/](examples/02-modules/).

## 1. What is a module?

**A module = one file.** Everything inside it is **private** by default.
Other files only see what you **export**.

```js
// math.js
const secret = 42;            // private, nobody outside can see it
function add(a, b) { return a + b; }
module.exports = { add };     // only add is public
```

Why? No global variable clashes, and each file has a clear job.

Node has **two module systems**:

| | CommonJS (CJS) | ES Modules (ESM) |
|---|---|---|
| Syntax | `require` / `module.exports` | `import` / `export` |
| Age | Node's original (2009) | Official JS standard (ES2015) |
| Loading | Synchronous, at runtime | Static, analysed before running |
| File types | `.js` (default), `.cjs` | `.mjs`, or `.js` with `"type": "module"` |

## 2. CommonJS: `require` and `module.exports`

```js
// greet.js
function hello(name) {
    return `Hello, ${name}`;
}
module.exports = { hello };
```

```js
// app.js
const { hello } = require("./greet");   // .js can be left out
console.log(hello("Swayam"));           // Hello, Swayam
```

Exporting one thing directly:

```js
// logger.js
module.exports = function log(msg) {
    console.log("[LOG]", msg);
};

// app.js
const log = require("./logger");
log("server started");
```

## 3. The `exports` vs `module.exports` trap

At the start of every file, Node does this for you:

```js
exports = module.exports = {};   // both point to the SAME object
```

**`require` always returns `module.exports`**, never `exports`.

```js
// OK: adding a property to the shared object
exports.add = (a, b) => a + b;

// OK: replacing module.exports
module.exports = { add };

// BROKEN: this only changes the local variable "exports".
// module.exports is still {}, so require() gets {}
exports = { add };
```

> Rule: use `exports.x = ...` to add things, or `module.exports = ...` to replace. **Never `exports = ...`**.

## 4. The module wrapper function

Why do `require`, `module`, `__dirname` exist in every file without importing them?
Because Node wraps each CJS file in a function before running it:

```js
(function (exports, require, module, __filename, __dirname) {
    // your file's code goes here
});
```

That's also why variables in a file are private: they're local to this function.

## 5. The require cache (modules are singletons)

A module's code runs **only the first time** it is required. After that, Node returns the **same cached object**.

```js
// counter.js
console.log("counter.js loaded");   // prints only ONCE
let count = 0;
module.exports = {
    inc: () => ++count,
};

// app.js
const a = require("./counter");
const b = require("./counter");
a.inc();
a.inc();
console.log(b.inc());   // 3  -> a and b are the SAME object
console.log(a === b);   // true
```

This is why a database connection file can be required everywhere and you still get **one** connection (singleton).

## 6. ES Modules: `export` and `import`

```js
// math.mjs
export const PI = 3.14;                       // named export
export function add(a, b) { return a + b; }   // named export
export default function multiply(a, b) {      // default export (one per file)
    return a * b;
}
```

```js
// app.mjs
import multiply, { add, PI } from "./math.mjs";   // extension is REQUIRED in ESM
import * as math from "./math.mjs";               // everything as one object

console.log(add(2, 3));       // 5
console.log(multiply(2, 3));  // 6
console.log(math.PI);         // 3.14
```

### How does Node know a file is ESM?

| File | Treated as |
|------|-----------|
| `file.mjs` | Always ESM |
| `file.cjs` | Always CommonJS |
| `file.js` | CommonJS by default, **ESM if package.json has `"type": "module"`** |

```json
{ "type": "module" }
```

### No `__dirname` in ESM

ESM files are not wrapped in that function, so there's no `__dirname`, `__filename`, `require`.

```js
// Node 20.11+ / 21.2+
console.log(import.meta.dirname);    // folder of this file
console.log(import.meta.filename);   // full path of this file

// Older way
import { fileURLToPath } from "node:url";
import path from "node:path";
const __dirname = path.dirname(fileURLToPath(import.meta.url));
```

Other ESM differences: top-level `await` works, and files run in **strict mode** automatically.

## 7. CJS gives a copy, ESM gives a live binding

```js
// counter.cjs
let count = 0;
function inc() { count++; }
module.exports = { count, inc };

// main.cjs
const { count, inc } = require("./counter.cjs");
inc();
console.log(count);   // 0  -> CJS copied the value 0 at export time
```

```js
// counter.mjs
export let count = 0;
export function inc() { count++; }

// main.mjs
import { count, inc } from "./counter.mjs";
inc();
console.log(count);   // 1  -> ESM import is a LIVE link to the variable
```

(Also: you can't assign to an imported variable in ESM. `count = 5` throws a TypeError. Imports are read-only.)

## 8. Circular dependencies

`a.js` requires `b.js`, and `b.js` requires `a.js`. Node does **not** crash or loop forever. Instead, the second file gets a **half-finished** `module.exports` of the first.

```js
// a.js
exports.loaded = false;
const b = require("./b");
console.log("in a, b.loaded =", b.loaded);
exports.loaded = true;

// b.js
const a = require("./a");            // a is only half done here!
console.log("in b, a.loaded =", a.loaded);
exports.loaded = true;
```

```
node a.js
in b, a.loaded = false     <- b saw a's exports before a finished
in a, b.loaded = true
```

Real bug this causes: `a.someFunction is not a function` because it wasn't exported yet.

**Fix:** move the shared code into a **third file** that both import. Then nothing points in a circle.

```
Before:  a.js  <-->  b.js

After:   a.js  -->  shared.js  <--  b.js
```

## 9. Three kinds of modules

| Kind | Example | How require finds it |
|------|---------|---------------------|
| **Built-in** (core) | `require("node:fs")`, `require("node:path")` | Comes with Node. The `node:` prefix makes it clear it's built-in. |
| **Third-party** | `require("express")` | No `./`, so Node looks in `node_modules/` (then parent folders' `node_modules/`) |
| **Local** (your files) | `require("./utils/db")` | Starts with `./` or `../`, so it's a file path |

```js
const fs = require("node:fs");          // built-in
const express = require("express");     // third-party (npm i express)
const db = require("./db");             // local
```

## 10. Practice task

1. Create `string-utils.js` (CommonJS) that exports `capitalize("swayam") -> "Swayam"`.
2. Use it in `app.js` with `require`.
3. Convert both to ESM (`.mjs`, `export` / `import`) and run again.

Solution: [examples/02-modules/practice/](examples/02-modules/practice/)

## Interview lines (say these out loud)

- "A module is a file with its own private scope. Only what's exported is visible to other files."
- "Node wraps every CommonJS file in a **function** with `exports, require, module, __filename, __dirname`. That's where those variables come from and why file variables are private."
- "`require` returns **`module.exports`**. `exports` is just a shortcut reference to it, so reassigning `exports` breaks the link."
- "Modules are **cached** after the first require, so they behave like **singletons**. The code runs once."
- "CommonJS is **synchronous and dynamic**, ESM is **static**, so it can be analysed ahead of time (tree-shaking) and supports **top-level await**."
- "Node treats `.mjs` as ESM, `.cjs` as CommonJS, and `.js` depends on the **`type`** field in package.json."
- "CJS exports a **copy** of a value; ESM imports are **live, read-only bindings**."
- "With **circular dependencies**, one module gets a **partially filled** exports object. I fix it by extracting the shared part into a third module."
- "Core modules are best imported with the **`node:` prefix**, third-party ones resolve from **node_modules**, and local ones use relative paths."
