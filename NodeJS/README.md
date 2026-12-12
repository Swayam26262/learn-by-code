# Node.js: Revision Notes

One file per day. Read them in order.

| Day | File | One-line idea |
|-----|------|---------------|
| 01 | [What Node is + npm](01-what-is-node-and-npm.md) | Node = V8 + libuv; one thread, great at I/O; npm installs packages and runs scripts |
| 02 | [Modules (CommonJS + ESM)](02-modules.md) | A file is a private module; require/module.exports vs import/export |

Run the Day 2 examples from the repo root:

```
node NodeJS/examples/02-modules/cjs/app.js
node NodeJS/examples/02-modules/esm/app.mjs
node NodeJS/examples/02-modules/live-binding/main.cjs
node NodeJS/examples/02-modules/live-binding/main.mjs
node NodeJS/examples/02-modules/circular/a.js
node NodeJS/examples/02-modules/practice/app.js
node NodeJS/examples/02-modules/practice/app.mjs
```
