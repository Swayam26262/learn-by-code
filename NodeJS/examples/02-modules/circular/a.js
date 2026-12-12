// Run: node NodeJS/examples/02-modules/circular/a.js
exports.loaded = false;
const b = require("./b");
console.log("in a, b.loaded =", b.loaded); // true
exports.loaded = true;
