// Run: node NodeJS/examples/02-modules/live-binding/main.cjs
const { count, inc } = require("./counter.cjs");
inc();
console.log("CJS count:", count); // 0 (copy)
