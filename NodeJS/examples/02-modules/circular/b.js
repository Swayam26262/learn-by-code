const a = require("./a"); // a is only half finished here
console.log("in b, a.loaded =", a.loaded); // false
exports.loaded = true;
