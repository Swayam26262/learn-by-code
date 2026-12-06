// ============================================================
// 05. PROMISES & ASYNC / AWAIT
// Run: node "JavaScript/05-promises-and-async-await.js"
// ============================================================
//
// PROMISE = an object that stands for a value that will come LATER.
// Like the token you get when you order food: not food yet, but a promise of food.
//
// A promise is always in ONE of 3 states:
//   pending   -> still waiting
//   fulfilled -> success, has a value      (you called resolve(value))
//   rejected  -> failed, has an error      (you called reject(error))
// Once fulfilled or rejected, it never changes again.
//
// Before promises we had "callback hell": callbacks inside callbacks inside
// callbacks. Promises let us write a flat chain instead.
//
// ASYNC / AWAIT = a nicer way to write promise code.
//   async function -> always returns a promise
//   await promise  -> pause THIS function until the promise settles,
//                     then give back its value (or throw its error)
//   It does NOT block JS. Other code keeps running while this function waits.


// A fake "slow" task that returns a promise
function orderFood(item, ms, shouldFail = false) {
    return new Promise((resolve, reject) => {
        setTimeout(() => {
            if (shouldFail) {
                reject(new Error(`${item} is out of stock`));
            } else {
                resolve(`${item} is ready`);
            }
        }, ms);
    });
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));


// ---------- 1. .then / .catch / .finally ----------

function demoThen() {
    console.log("--- 1. then / catch / finally ---");

    return orderFood("Pizza", 100)
        .then((msg) => console.log("then:", msg)) // runs on success
        .then(() => orderFood("Burger", 100, true)) // this one fails
        .then(() => console.log("this line is SKIPPED because of the error"))
        .catch((err) => console.log("catch:", err.message)) // runs on failure
        .finally(() => console.log("finally: runs either way"));
}


// ---------- 2. Chaining: each .then gets what the previous one returned ----------

function demoChain() {
    console.log("\n--- 2. chaining ---");

    return Promise.resolve(2)
        .then((n) => n * 10) // 20
        .then((n) => n + 1) // 21
        .then((n) => console.log("result:", n)); // 21
}


// ---------- 3. Running many promises together ----------

async function demoCombinators() {
    console.log("\n--- 3. Promise.all / allSettled / race / any ---");

    // all: wait for ALL. If ANY one fails, the whole thing fails.
    const all = await Promise.all([orderFood("Tea", 100), orderFood("Coffee", 50)]);
    console.log("all:", all); // results stay in the SAME order you gave them

    // allSettled: wait for all, never fails, tells you each one's status
    const settled = await Promise.allSettled([orderFood("Tea", 50), orderFood("Cake", 50, true)]);
    console.log("allSettled:", settled.map((r) => r.status)); // ['fulfilled', 'rejected']

    // race: the FIRST one to finish wins (success OR failure)
    const race = await Promise.race([orderFood("Slow", 200), orderFood("Fast", 50)]);
    console.log("race:", race);

    // any: the first one to SUCCEED wins (failures are ignored unless all fail)
    const any = await Promise.any([orderFood("Bad", 10, true), orderFood("Good", 100)]);
    console.log("any:", any);
}


// ---------- 4. async / await with try / catch ----------

async function demoAsyncAwait() {
    console.log("\n--- 4. async / await ---");

    try {
        const pizza = await orderFood("Pizza", 100); // waits here
        console.log(pizza);

        const burger = await orderFood("Burger", 100, true); // throws
        console.log(burger); // never runs
    } catch (err) {
        console.log("caught:", err.message);
    } finally {
        console.log("finally: done ordering");
    }
}


// ---------- 5. Sequential vs parallel ----------

async function demoTiming() {
    console.log("\n--- 5. sequential vs parallel ---");

    let start = Date.now();
    await wait(200); // wait 200...
    await wait(200); // ...then ANOTHER 200
    console.log(`sequential: ~${Math.round((Date.now() - start) / 100) * 100}ms`); // ~400

    start = Date.now();
    await Promise.all([wait(200), wait(200)]); // both start at the same time
    console.log(`parallel:   ~${Math.round((Date.now() - start) / 100) * 100}ms`); // ~200

    // Rule: if tasks don't depend on each other, start them together with Promise.all.
}


// ---------- 6. An async function ALWAYS returns a promise ----------

async function getNumber() {
    return 42; // automatically wrapped: Promise.resolve(42)
}

async function demoReturn() {
    console.log("\n--- 6. async returns a promise ---");
    console.log("without await:", getNumber()); // Promise { 42 }
    console.log("with await:", await getNumber()); // 42
}


// Run the demos one after another so the output doesn't mix
async function main() {
    await demoThen();
    await demoChain();
    await demoCombinators();
    await demoAsyncAwait();
    await demoTiming();
    await demoReturn();
}

main();

// SUMMARY
// - Promise = a value that comes later. States: pending -> fulfilled / rejected.
// - .then for success, .catch for errors, .finally for always.
// - all (all must pass), allSettled (report all), race (first done), any (first success).
// - async/await = same promises, reads top to bottom. Use try/catch for errors.
// - Independent tasks? Run them in parallel with Promise.all.
// - .then and code after await run as MICROTASKS (see file 04).
