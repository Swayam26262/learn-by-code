// ============================================================
// 04. EVENT LOOP, MICROTASKS & MACROTASKS
// Run: node "JavaScript/04-event-loop.js"
// ============================================================
//
// JS is single-threaded: ONE call stack, ONE thing at a time (file 01).
// So how does a setTimeout or fetch not freeze everything?
//
// -> Slow work (timers, network, files) is handed to the environment
//    (the browser or Node). JS keeps going.
// -> When that work is done, its callback is put into a QUEUE.
// -> The EVENT LOOP moves callbacks from the queue onto the stack,
//    but ONLY when the stack is empty.
//
// There are 2 queues:
//   MICROTASK queue (VIP line):
//       Promise .then / .catch / .finally, code after `await`, queueMicrotask
//   MACROTASK queue (normal line):
//       setTimeout, setInterval, setImmediate (Node), I/O, click events
//
// THE RULE:
//   1. Run all normal (sync) code until the stack is empty
//   2. Run ALL microtasks (even new ones added while doing this)
//   3. Run ONE macrotask
//   4. Go back to step 2
//
// Short version:  SYNC  ->  ALL MICRO  ->  ONE MACRO  ->  ALL MICRO -> ...


// ---------- Example 1: the basic order ----------

console.log("--- Example 1 ---");
console.log("1. sync start");

setTimeout(() => console.log("5. macrotask: setTimeout 0"), 0);

Promise.resolve().then(() => console.log("3. microtask: promise.then"));

queueMicrotask(() => console.log("4. microtask: queueMicrotask"));

console.log("2. sync end");

// setTimeout(fn, 0) does NOT mean "run now".
// It means "run after at least 0ms, once the stack AND microtasks are clear".


// ---------- Example 2: tasks that add more tasks ----------

setTimeout(() => {
    console.log("\n--- Example 2 ---");
    console.log("A. sync");

    setTimeout(() => console.log("E. macrotask"), 0);

    Promise.resolve().then(() => {
        console.log("C. microtask");

        // added from inside a microtask:
        setTimeout(() => console.log("F. macrotask added by a microtask"), 0);
        Promise.resolve().then(() => console.log("D. microtask added by a microtask"));
        // D still runs before E, because ALL microtasks finish first.
    });

    console.log("B. sync");
}, 50);


// ---------- Example 3: blocking the stack delays everything ----------

setTimeout(() => {
    console.log("\n--- Example 3 ---");
    const start = Date.now();

    setTimeout(() => {
        console.log(`setTimeout(0) actually ran after ${Date.now() - start}ms`);
    }, 0);

    while (Date.now() - start < 200) {
        // busy for 200ms. The stack is never empty, so the event loop can't help.
    }
    console.log("heavy sync work done");
    // This is why heavy loops freeze a web page: clicks and timers all wait.
}, 100);

// SUMMARY
// - JS hands slow work to the environment and keeps going.
// - Finished callbacks wait in queues.
// - Event loop: when the stack is empty -> ALL microtasks -> ONE macrotask -> repeat.
// - Promises (micro) always beat setTimeout (macro).
// - Long sync code blocks everything, including timers.
