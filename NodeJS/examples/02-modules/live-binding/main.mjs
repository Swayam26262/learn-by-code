// Run: node NodeJS/examples/02-modules/live-binding/main.mjs
import { count, inc } from "./counter.mjs";
inc();
console.log("ESM count:", count); // 1 (live binding)
