# Day 5: Buffers and Streams

![Day 5 cheat sheet](sketches/05-buffers-and-streams.svg)

## 1. Buffer = raw bytes

JS strings are text. Files, images and network data are **bytes**. A `Buffer` is a fixed-size chunk of bytes (outside the V8 heap).

```js
const buf = Buffer.from("Hi!", "utf8");
console.log(buf);                 // <Buffer 48 69 21>   (hex bytes)
console.log(buf.length);          // 3 bytes
console.log(buf.toString());      // 'Hi!'
console.log(buf.toString("hex")); // '486921'
console.log(buf.toString("base64")); // 'SGkh'

Buffer.from("₹").length;          // 3  -> length is BYTES, not characters
"₹".length;                       // 1

const empty = Buffer.alloc(10);   // 10 zero bytes
```

Encodings you'll meet: `utf8` (default), `hex`, `base64`, `base64url` (used in JWT), `ascii`, `latin1`.

```js
// base64 encode / decode (e.g. Basic auth header)
Buffer.from("user:pass").toString("base64");          // 'dXNlcjpwYXNz'
Buffer.from("dXNlcjpwYXNz", "base64").toString();     // 'user:pass'
```

## 2. Why streams?

`fs.readFile` loads the **whole** file into memory. A 2 GB file = 2 GB of RAM (or a crash).

A **stream** handles data **chunk by chunk** (64 KB at a time for files). Memory stays small no matter how big the file is, and you can start working before everything arrives.

Real examples: reading big files, uploading/downloading, HTTP request and response bodies, video, compression.

## 3. The 4 stream types

| Type | What it does | Examples |
|---|---|---|
| **Readable** | you read data from it | `fs.createReadStream`, HTTP **request** (on the server), `process.stdin` |
| **Writable** | you write data to it | `fs.createWriteStream`, HTTP **response**, `process.stdout` |
| **Duplex** | both, independent sides | TCP socket |
| **Transform** | duplex where output = changed input | `zlib.createGzip()`, encryption, your uppercase stream |

All streams are **EventEmitters**.

### Reading

```js
const fs = require("node:fs");

const stream = fs.createReadStream("big.log", { encoding: "utf8" });

stream.on("data", (chunk) => console.log("got", chunk.length, "chars"));
stream.on("end", () => console.log("done"));
stream.on("error", (err) => console.error(err.message));
```

Modern way: readable streams are **async iterable**.

```js
for await (const chunk of fs.createReadStream("big.log", "utf8")) {
    // handle chunk
}
```

### Writing

```js
const out = fs.createWriteStream("out.txt");
out.write("line 1\n");
out.write("line 2\n");
out.end("last line\n");          // no more writes after end
out.on("finish", () => console.log("all written"));
```

## 4. Backpressure

Problem: reading is **fast** (disk), writing is **slow** (network/slow disk). If you keep reading, unwritten data piles up in memory.

**Backpressure** = the writable saying "slow down, I'm full".

- `writable.write(chunk)` returns **`false`** when its internal buffer is full (past `highWaterMark`).
- You should **stop writing** and wait for the **`"drain"`** event.

```js
// manual backpressure handling
reader.on("data", (chunk) => {
    const ok = writer.write(chunk);
    if (!ok) {
        reader.pause();                          // stop reading
        writer.once("drain", () => reader.resume()); // continue when emptied
    }
});
reader.on("end", () => writer.end());
```

You almost never write this yourself, because **pipe/pipeline do it for you**.

### highWaterMark

The buffer size threshold for a stream. Defaults: **64 KB** for `fs` read streams, **16 KB** for other streams, **16 objects** in object mode. It's a **threshold, not a hard limit**.

```js
fs.createReadStream("big.log", { highWaterMark: 1024 * 1024 }); // 1 MB chunks
```

## 5. pipe vs pipeline

```js
// pipe: connects streams and handles backpressure
fs.createReadStream("in.txt").pipe(zlib.createGzip()).pipe(fs.createWriteStream("in.txt.gz"));
```

Problem with `pipe`: if one stream **errors**, the others are **not closed** (leaks file handles) and errors must be handled on each stream.

```js
// pipeline: same thing, but errors + cleanup handled for you
const { pipeline } = require("node:stream/promises");
const fs = require("node:fs");
const zlib = require("node:zlib");

async function gzip(file) {
    await pipeline(
        fs.createReadStream(file),
        zlib.createGzip(),
        fs.createWriteStream(file + ".gz"),
    );
    console.log("compressed");
}
gzip("in.txt").catch((err) => console.error("failed:", err.message));
```

> **Use `pipeline`** in real code.

## 6. Transform streams

```js
const { Transform, pipeline } = require("node:stream");

const upper = new Transform({
    transform(chunk, encoding, callback) {
        callback(null, chunk.toString().toUpperCase()); // (error, output)
    },
});

pipeline(process.stdin, upper, process.stdout, (err) => {
    if (err) console.error(err);
});
// echo "hello" | node upper.js   ->  HELLO
```

Object mode lets streams carry JS objects instead of bytes: `new Transform({ objectMode: true, ... })`.

## 7. Task: count errors in a huge log with streams

```js
// make-log.js  -> creates a big file (about 500 MB with 10 million lines)
const fs = require("node:fs");
const out = fs.createWriteStream("big.log");
const LINES = Number(process.argv[2] || 10_000_000);
let i = 0;

function write() {
    let ok = true;
    while (i < LINES && ok) {
        const level = i % 10 === 0 ? "ERROR" : "INFO";
        ok = out.write(`2026-12-12T10:00:00Z ${level} request ${i} handled in 12ms\n`);
        i++;
    }
    if (i < LINES) out.once("drain", write); // backpressure!
    else out.end();
}
write();
```

```js
// count-errors.js
const fs = require("node:fs");
const readline = require("node:readline");

async function main() {
    const rl = readline.createInterface({ input: fs.createReadStream("big.log") });
    let errors = 0;
    for await (const line of rl) {
        if (line.includes(" ERROR ")) errors++;
    }
    console.log("errors:", errors);
    console.log("memory MB:", Math.round(process.memoryUsage().rss / 1024 / 1024));
}
main();
```

The stream version stays around **50 MB** of memory. `fs.readFile` on the same file needs **500+ MB** (and very large files fail because a string can't be bigger than about 512 MB to 1 GB).

## Interview lines

- "A **Buffer** is a fixed-size chunk of raw bytes. `length` counts bytes, not characters."
- "Streams process data **in chunks**, so memory stays constant even for huge files."
- "There are 4 types: **Readable, Writable, Duplex, Transform**. All are EventEmitters."
- "**Backpressure**: when `write()` returns false, the consumer is full; stop and wait for **`drain`**. `pipe` and `pipeline` handle it automatically."
- "I prefer **`stream.pipeline`** over `pipe` because it forwards errors and destroys all streams on failure."
- "**highWaterMark** is the buffer threshold: 64 KB for fs streams, 16 KB otherwise."
- "On an HTTP server, `req` is a Readable and `res` is a Writable."
