# Day 1: What Node.js Is + npm

![Day 1 cheat sheet](sketches/01-what-is-node-and-npm.svg)

## 1. What is Node.js?

Node.js lets you run JavaScript **outside the browser** (on your laptop, on a server).

It is made of two main parts:

| Part | What it does |
|------|--------------|
| **V8** | Google's JS engine (same one in Chrome). It actually runs your JS code. |
| **libuv** | A C library that gives Node the **event loop** and **async I/O** (files, network, timers). It also has a **thread pool of 4 threads** for slow work like file reads, crypto and compression. |

So: **Node = V8 (runs JS) + libuv (does async stuff) + built-in modules (fs, http, path...)**

> Node is **not** a language and **not** a framework. It is a **runtime**.

## 2. Single thread: good at I/O, bad at heavy CPU

Your JS runs on **one main thread**. When you read a file or call a database, Node hands that job to libuv and moves on. When the job is done, the callback comes back through the event loop.

```js
const fs = require("node:fs");

console.log("1. start");

fs.readFile(__filename, "utf8", () => {
    console.log("3. file read done"); // comes back later
});

console.log("2. end"); // runs before the file is read
```

Output: `1. start`, `2. end`, `3. file read done`

**Good for:** APIs, chat apps, streaming, anything that waits on network/disk/database a lot.

**Bad for:** heavy CPU work (image processing, big loops, video encoding). A long loop **blocks** the only thread, so every other user waits.

```js
// BAD: blocks the thread for everyone
app.get("/slow", (req, res) => {
    let sum = 0;
    for (let i = 0; i < 5_000_000_000; i++) sum += i; // nobody else gets served now
    res.send(String(sum));
});
```

(Fix for heavy CPU work: `worker_threads`, or send the work to another service.)

## 3. Node vs Browser

| | Browser | Node |
|---|---------|------|
| `window`, `document`, DOM | Yes | **No** |
| `process`, `fs`, `require` | No | **Yes** |
| Global object | `window` | `global` |
| Works in both | `globalThis` | `globalThis` |
| Can read your files | No (sandboxed) | Yes |

```js
console.log(typeof window);     // "undefined" in Node
console.log(typeof process);    // "object"
console.log(globalThis === global); // true in Node
```

## 4. `process`: info about the running program

### process.argv: command line arguments

```js
// args.js
console.log(process.argv);
console.log(process.argv.slice(2)); // your actual args
```

```
node args.js build --fast
```

```
[ '/usr/bin/node', '/home/swayam/args.js', 'build', '--fast' ]
[ 'build', '--fast' ]
```

- index 0 = path to node
- index 1 = path to your file
- **your args start at index 2**

### process.env: environment variables

```js
// env.js
console.log(process.env.PORT);
console.log(typeof process.env.PORT);
console.log(process.env.PORT + 1);
console.log(Number(process.env.PORT) + 1);
```

```
PORT=5000 node env.js
```

```
5000
string
50001        <- string + number = string join!
5001
```

> **Env vars are ALWAYS strings** (or `undefined` if not set). Convert them yourself.

```js
const port = Number(process.env.PORT) || 3000; // common pattern
```

### `__dirname` vs `process.cwd()`

- `__dirname` = folder where **this file** lives. Never changes.
- `process.cwd()` = folder **you ran the command from**. Changes depending on where you are.

```js
// /home/swayam/project/src/paths.js
console.log(__dirname);
console.log(process.cwd());
```

```
cd /home/swayam
node project/src/paths.js
```

```
/home/swayam/project/src    <- __dirname (file's folder)
/home/swayam                <- cwd (where you typed the command)
```

> Use `__dirname` (with `path.join`) to load files next to your code, so it works no matter where the command is run from.

```js
const path = require("node:path");
const configPath = path.join(__dirname, "config.json");
```

## 5. REPL

Type `node` with no file to get an interactive prompt (Read, Eval, Print, Loop).

```
$ node
> 2 + 2
4
> const x = [1, 2, 3]
> x.map(n => n * 2)
[ 2, 4, 6 ]
> .exit
```

Handy for quickly testing a line of code. `_` holds the last result. `.help` lists commands.

## 6. npm and package.json

**npm** = Node Package Manager. It installs other people's code (packages) and runs your scripts.

```
npm init -y          # creates package.json
npm install express  # adds to dependencies
npm install -D jest  # adds to devDependencies
```

```json
{
  "name": "my-api",
  "version": "1.0.0",
  "scripts": {
    "start": "node index.js",
    "dev": "nodemon index.js",
    "test": "jest"
  },
  "dependencies": {
    "express": "^4.19.2",
    "mongoose": "~8.4.0"
  },
  "devDependencies": {
    "jest": "^29.7.0",
    "nodemon": "^3.1.0"
  }
}
```

### dependencies vs devDependencies

| | dependencies | devDependencies |
|---|---|---|
| Needed when the app **runs** in production? | Yes | No |
| Examples | express, mongoose, bcrypt, dotenv | jest, eslint, nodemon, prettier |
| Install command | `npm i pkg` | `npm i -D pkg` |

Quick test: *"Would the app crash in production without it?"* Yes -> dependency. No -> devDependency.

## 7. Semver: `^` vs `~`

Version = `MAJOR.MINOR.PATCH`, e.g. `4.19.2`

- **MAJOR** = breaking changes
- **MINOR** = new features, nothing breaks
- **PATCH** = bug fixes

| Symbol | Example | Allows | Range |
|--------|---------|--------|-------|
| `^` (caret) | `^4.19.2` | minor + patch updates | `>=4.19.2 <5.0.0` |
| `~` (tilde) | `~4.19.2` | patch updates only | `>=4.19.2 <4.20.0` |
| none | `4.19.2` | exactly this | `4.19.2` |

Memory trick: **caret ^ = "go up" more, tilde ~ = "a tiny bit"**.

(Note: for `0.x` versions, `^0.2.3` only allows `0.2.x`, because a 0.x minor bump counts as breaking.)

## 8. package-lock.json and `npm ci`

`package.json` says "express ^4.19.2" (a range). Two people running `npm install` on different days could get different versions.

**package-lock.json** records the **exact version of every package** (including packages of packages). Same lockfile = same `node_modules` on every machine.

| | `npm install` | `npm ci` |
|---|---|---|
| Reads | package.json (+ lock) | **package-lock.json only** |
| Can change the lockfile? | Yes | **Never** |
| Deletes node_modules first? | No | **Yes** |
| If package.json and lock don't match | Updates the lock | **Fails with an error** |
| Use it for | Day-to-day dev, adding packages | **CI pipelines, Docker, deploys** |

> **Commit package-lock.json to Git.** Use `npm ci` in CI/CD for reproducible, exact installs.

## 9. npm scripts

```
npm start          # works without "run"
npm test           # works without "run" (also: npm t)
npm run dev        # any other script needs "run"
npm run build -- --watch   # everything after -- is passed to the script
```

If `"build": "vite build"`, then `npm run build -- --watch` runs `vite build --watch`.

Scripts can use tools from `node_modules/.bin` directly (e.g. `"test": "jest"` works without a global jest install).

## 10. npx, nvm and .nvmrc

**npx** runs a package's command **without installing it globally**:

```
npx create-vite@latest my-app
npx eslint .
```

**nvm** (Node Version Manager) lets you switch Node versions per project:

```
nvm install 22
nvm use 22
```

**.nvmrc** file in your project root holds the Node version:

```
22
```

Then anyone on the team just runs `nvm use` and gets the right version.

## 11. node_modules does NOT go in Git

`node_modules` is huge and can be rebuilt any time from `package.json` + `package-lock.json`.

```
# .gitignore
node_modules/
.env
```

## Interview lines (say these out loud)

- "Node.js is a JavaScript **runtime** built on Chrome's **V8** engine and **libuv**, which gives it an event loop and non-blocking I/O."
- "Node runs JS on a **single thread**, so it's great for I/O-heavy work like APIs, but a CPU-heavy task blocks the event loop for every request. For that I'd use worker threads or offload it."
- "libuv has a **thread pool (default 4)** for things like file system, DNS, crypto and zlib."
- "Node has no `window` or `document`; instead it has `process`, `global`, and modules like `fs`. `globalThis` works in both."
- "`process.argv` user args start at **index 2**, and **`process.env` values are always strings**."
- "`__dirname` is the folder of the current file, `process.cwd()` is where the process was started."
- "**dependencies** are needed at runtime, **devDependencies** only during development and testing."
- "`^` allows minor and patch updates, `~` allows only patch updates."
- "**package-lock.json** locks the exact dependency tree so installs are reproducible. In CI we use **`npm ci`**, which installs strictly from the lockfile and fails if it doesn't match package.json."
- "`npm start` and `npm test` don't need `run`; to pass extra args use `npm run script -- args`."
