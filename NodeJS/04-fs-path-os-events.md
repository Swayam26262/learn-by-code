# Day 4: fs, path, os, Error-first Callbacks, promisify, EventEmitter

![Day 4 cheat sheet](sketches/04-fs-path-os-events.svg)

## 1. Three ways to use `fs`

```js
const fs = require("node:fs");            // callback + sync versions
const fsp = require("node:fs/promises");  // promise version
```

### a) Callback (async)

```js
fs.readFile("notes.txt", "utf8", (err, data) => {
    if (err) return console.error("failed:", err.message);
    console.log(data);
});
```

### b) Sync (blocks the thread)

```js
try {
    const data = fs.readFileSync("notes.txt", "utf8");
    console.log(data);
} catch (err) {
    console.error("failed:", err.message);
}
```

### c) Promises (use this in new code)

```js
async function main() {
    try {
        const data = await fsp.readFile("notes.txt", "utf8");
        await fsp.writeFile("copy.txt", data);
        await fsp.appendFile("log.txt", "copied\n");
    } catch (err) {
        console.error("failed:", err.message);
    }
}
main();
```

| | Sync | Async (callback / promise) |
|---|---|---|
| Blocks the event loop? | **Yes** | No |
| Errors | `try/catch` | `err` arg / `try/catch` with `await` |
| OK to use | startup code, CLI scripts, reading config once | **inside request handlers**, anything while serving users |

Without `"utf8"` you get a **Buffer** (raw bytes), not a string.

### Common fs functions

| Task | Promise API |
|---|---|
| Read / write / append | `readFile`, `writeFile`, `appendFile` |
| Make folder | `mkdir(path, { recursive: true })` |
| List folder | `readdir(path)` or `readdir(path, { withFileTypes: true })` |
| Info (size, isFile) | `stat(path)` |
| Rename / move | `rename(from, to)` |
| Delete | `unlink(file)`, `rm(path, { recursive: true, force: true })` |
| Exists? | `access(path)` (throws if missing). `fs.existsSync` is fine for scripts |

Error codes you'll see: `ENOENT` (no such file), `EEXIST` (already exists), `EACCES` (permission denied), `EISDIR`.

## 2. `path`: never join paths with strings

```js
const path = require("node:path");

path.join(__dirname, "data", "users.json");  // /app/src/data/users.json
path.resolve("data", "users.json");          // absolute, based on process.cwd()
path.basename("/a/b/photo.png");             // 'photo.png'
path.basename("/a/b/photo.png", ".png");     // 'photo'
path.extname("photo.PNG");                   // '.PNG'
path.dirname("/a/b/photo.png");              // '/a/b'
path.parse("/a/b/photo.png");
// { root: '/', dir: '/a/b', base: 'photo.png', ext: '.png', name: 'photo' }
```

- `join` just glues pieces with the right separator (`/` on Mac/Linux, `\` on Windows).
- `resolve` works right-to-left until it builds an **absolute** path.

## 3. `os`: info about the machine

```js
const os = require("node:os");

os.platform();    // 'linux' | 'darwin' | 'win32'
os.cpus().length; // number of CPU cores (used by cluster)
os.totalmem();    // bytes
os.freemem();
os.homedir();     // '/home/swayam'
os.tmpdir();
os.EOL;           // '\n' or '\r\n'
```

## 4. Error-first callbacks

Node's old convention: the callback's **first argument is the error** (or `null`), the rest is the result.

```js
function divide(a, b, callback) {
    if (b === 0) return callback(new Error("Cannot divide by zero"));
    callback(null, a / b);
}

divide(10, 2, (err, result) => {
    if (err) return console.error(err.message);
    console.log(result); // 5
});
```

Rules: always check `err` first, always `return` after handling it, and never call the callback twice.

## 5. `util.promisify`

Turns an error-first callback function into one that returns a promise.

```js
const util = require("node:util");
const fs = require("node:fs");

const readFileP = util.promisify(fs.readFile);
const data = await readFileP("notes.txt", "utf8");
```

### Write it yourself (interview favourite)

```js
function promisify(fn) {
    return function (...args) {
        return new Promise((resolve, reject) => {
            fn.call(this, ...args, (err, result) => {
                if (err) reject(err);
                else resolve(result);
            });
        });
    };
}

const divideP = promisify(divide);
divideP(10, 2).then(console.log);            // 5
divideP(1, 0).catch((e) => console.log(e.message)); // Cannot divide by zero
```

## 6. EventEmitter

Many Node objects are event emitters: servers, streams, sockets, `process`. You can make your own.

```js
const EventEmitter = require("node:events");

const shop = new EventEmitter();

shop.on("order", (item, qty) => {          // listen (every time)
    console.log(`order: ${qty} x ${item}`);
});

shop.once("open", () => console.log("shop opened")); // only the first time

shop.emit("open");
shop.emit("open");              // nothing, once listener is gone
shop.emit("order", "pizza", 2); // order: 2 x pizza
```

Class style (most common):

```js
class Downloader extends EventEmitter {
    start(files) {
        files.forEach((f, i) => {
            this.emit("progress", { file: f, done: i + 1, total: files.length });
        });
        this.emit("finish");
    }
}

const d = new Downloader();
d.on("progress", (p) => console.log(`${p.done}/${p.total} ${p.file}`));
d.on("finish", () => console.log("all done"));
d.start(["a.png", "b.png"]);
```

Important facts:

- **`emit` is synchronous.** Listeners run immediately, in the order they were added.
- Remove listeners with `off(event, fn)` (same function reference) or `removeAllListeners(event)`.
- Emitting **`"error"` with no error listener crashes the process**. Always add `emitter.on("error", ...)`.
- **Memory-leak warning:** more than **10 listeners** for one event prints `MaxListenersExceededWarning`. Usually means you're adding a listener inside a loop or per request and never removing it. Fix the leak; only raise the limit with `setMaxListeners(n)` if you really need many.

## 7. Mini task: file organizer (sorts files by extension)

```js
// organize.js   Run: node organize.js ./downloads
const fsp = require("node:fs/promises");
const path = require("node:path");
const EventEmitter = require("node:events");

class Organizer extends EventEmitter {
    async run(dir) {
        const entries = await fsp.readdir(dir, { withFileTypes: true });
        const files = entries.filter((e) => e.isFile());

        for (const [i, file] of files.entries()) {
            const ext = path.extname(file.name).slice(1).toLowerCase() || "other";
            const target = path.join(dir, ext);
            await fsp.mkdir(target, { recursive: true });
            await fsp.rename(path.join(dir, file.name), path.join(target, file.name));
            this.emit("moved", { name: file.name, ext, done: i + 1, total: files.length });
        }
        this.emit("done", files.length);
    }
}

const org = new Organizer();
org.on("moved", (m) => console.log(`[${m.done}/${m.total}] ${m.name} -> ${m.ext}/`));
org.on("done", (n) => console.log(`sorted ${n} files`));
org.run(process.argv[2] || ".").catch((err) => console.error(err.message));
```

## Interview lines

- "`fs` has three styles: callbacks, sync and `fs/promises`. **Sync methods block the event loop**, so I only use them at startup or in scripts, never in request handlers."
- "I always build paths with `path.join` or `path.resolve`, never string concatenation, so it works on every OS."
- "Node's callback convention is **error-first**: `(err, result)`. `util.promisify` converts those to promises."
- "**EventEmitter** is Node's pub/sub: `on`, `once`, `emit`, `off`. `emit` is **synchronous**."
- "An unhandled **`error` event crashes** the process."
- "The **MaxListeners warning** (more than 10) usually means a listener leak, like adding listeners per request without removing them."
