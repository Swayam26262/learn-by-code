// Run: node NodeJS/examples/02-modules/esm/app.mjs
import multiply, { add, PI } from "./math.mjs";
import * as math from "./math.mjs";

console.log("add:", add(2, 3));           // 5
console.log("multiply:", multiply(2, 3)); // 6
console.log("PI:", PI, math.PI);          // 3.14 3.14

console.log("import.meta.dirname:", import.meta.dirname);
console.log("typeof __dirname:", typeof __dirname); // undefined in ESM
