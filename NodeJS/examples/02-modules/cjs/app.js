// Run: node NodeJS/examples/02-modules/cjs/app.js
const { hello } = require("./greet");
console.log(hello("Swayam"));

const a = require("./counter");
const b = require("./counter"); // no second "loaded" log
a.inc();
a.inc();
console.log("b.inc() =", b.inc()); // 3
console.log("a === b:", a === b);  // true

console.log("__dirname:", __dirname);
