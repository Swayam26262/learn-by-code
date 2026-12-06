// ============================================================
// 09. MEMORY MANAGEMENT & GARBAGE COLLECTION
// Run:            node "JavaScript/09-memory-management-and-gc.js"
// Better (shows GC in action):
//                 node --expose-gc "JavaScript/09-memory-management-and-gc.js"
// ============================================================
//
// Every value you create takes up memory. Memory goes through 3 steps:
//   1. Allocate -> JS grabs memory when you create a value (automatic)
//   2. Use      -> you read and write it
//   3. Release  -> the GARBAGE COLLECTOR (GC) frees it when it's no longer needed (automatic)
//
// In languages like C you free memory yourself. In JS, the GC does it.
// Your job is just to not ACCIDENTALLY keep things alive.
//
// WHERE VALUES LIVE (simple mental model):
//   STACK -> primitives (number, string, boolean, null, undefined) and references.
//            Small, fast, cleaned up automatically when a function returns.
//   HEAP  -> objects, arrays, functions. Big and flexible. Cleaned up by the GC.
//   A variable holding an object only holds a REFERENCE (an address) to the heap.


// ---------- 1. Primitives are copied, objects are shared ----------

let a = 10;
let b = a; // copies the VALUE
b = 20;
console.log("1. primitives:", a, b); // 10 20 (separate)

const obj1 = { score: 10 };
const obj2 = obj1; // copies the REFERENCE (both point to the same heap object)
obj2.score = 99;
console.log("1. objects:", obj1.score, obj2.score); // 99 99 (same object!)


// ---------- 2. How the GC decides: REACHABILITY ----------
//
// The GC uses "MARK AND SWEEP":
//   1. Start from the ROOTS: global variables + variables in the current call stack.
//   2. MARK everything you can reach by following references from the roots.
//   3. SWEEP (delete) everything that wasn't marked.
//
// Key word: REACHABLE. Not "used". If you can still reach it, it stays.
// If nothing can reach it, it's garbage.

let user = { name: "Swayam" }; // reachable through `user`
user = null; // now nothing points to that object -> the GC can free it
console.log("\n2. user set to null: the old object is now garbage");


// ---------- 3. Circular references are fine ----------

function makePair() {
    const x = {};
    const y = {};
    x.friend = y; // x -> y
    y.friend = x; // y -> x
}
makePair();
// After makePair returns, x and y still point at each other,
// but nothing from the ROOTS reaches them -> both get freed.
// (Old browsers used "reference counting" and leaked here. Mark and sweep doesn't.)
console.log("3. circular pair created and dropped: no leak");


// ---------- 4. Seeing the GC work (needs --expose-gc) ----------

const mb = () => (process.memoryUsage().heapUsed / 1024 / 1024).toFixed(1) + " MB";

if (global.gc) {
    global.gc();
    console.log("\n4. heap at start:      ", mb());

    let bigArray = new Array(5_000_000).fill(7); // roughly 40 MB
    console.log("4. after big array:    ", mb());

    bigArray = null; // drop the only reference
    global.gc(); // ask the GC to run now (normally it decides by itself)
    console.log("4. after null + gc():  ", mb()); // back down
} else {
    console.log("\n4. (skipped) run with: node --expose-gc to watch memory go up and down");
}


// ============================================================
// MEMORY LEAKS
// A leak = memory you DON'T need any more but is still REACHABLE,
// so the GC is not allowed to free it. Memory keeps growing over time.
// ============================================================


// ---------- Leak 1: accidental globals ----------

function makeAccidentalGlobal() {
    // leakyVar = "oops";  // no let/const -> becomes a global and lives forever
    let safeVar = "fine"; // local -> freed when the function returns
    return safeVar;
}
makeAccidentalGlobal();
// Fix: always use let / const. Add "use strict" to make the mistake an error.


// ---------- Leak 2: forgotten timers ----------

const logs = [];
let ticks = 0;
const intervalId = setInterval(() => {
    logs.push(new Array(1000).fill("data")); // keeps growing...
    ticks++;
    if (ticks === 3) {
        clearInterval(intervalId); // FIX: always clear intervals you don't need
        console.log("\nLeak 2: interval cleared after 3 ticks (otherwise it grows forever)");
        afterTimers();
    }
}, 50);


// ---------- Leak 3: closures holding more than they need ----------

function createLeakyHandler() {
    const bigData = new Array(1_000_000).fill("x"); // big
    return function () {
        return bigData.length; // keeps ALL of bigData alive as long as this function lives
    };
}

function createFixedHandler() {
    const bigData = new Array(1_000_000).fill("x");
    const size = bigData.length; // keep only what you need
    return function () {
        return size; // bigData can now be freed
    };
}


// ---------- Leak 4: caches that never forget -> use WeakMap ----------
//
// Map     -> holds its keys STRONGLY. Object stays alive as long as it's in the map.
// WeakMap -> holds its keys WEAKLY. If nothing else points to the key object,
//            the GC can free it and the entry disappears by itself.

const strongCache = new Map();
const weakCache = new WeakMap();

function getProfile(person, cache) {
    if (!cache.has(person)) {
        cache.set(person, { shout: person.name.toUpperCase() }); // "expensive" work
    }
    return cache.get(person);
}

function afterTimers() {
    const leaky = createLeakyHandler();
    const fixed = createFixedHandler();
    console.log("Leak 3: both handlers return", leaky(), "and", fixed(), "but only the leaky one holds the big array");

    let guest = { name: "Riya" };
    getProfile(guest, strongCache);
    getProfile(guest, weakCache);
    guest = null;
    // strongCache STILL holds Riya's object (leak if this happens a lot).
    // weakCache lets it go once GC runs.
    console.log("Leak 4: strongCache size after guest = null:", strongCache.size); // 1, still there!
    console.log("        weakCache can't even be counted: entries vanish when their key is collected");
}

// Other common leaks (browser):
//   - Event listeners never removed -> use removeEventListener when done
//   - Detached DOM nodes -> removed from the page but still saved in a JS variable

// SUMMARY
// - JS allocates and frees memory for you. The GC frees what is UNREACHABLE.
// - Mark and sweep: start at the roots, mark what's reachable, delete the rest.
// - A leak = reachable but useless. Common causes: globals, uncleared timers,
//   closures holding big data, ever-growing caches, forgotten event listeners.
// - Fixes: let/const, clearInterval/clearTimeout, keep closures small,
//   set references to null when done, use WeakMap for caches keyed by objects.
