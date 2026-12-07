// ============================================================
// 10. POLYFILLS: map, filter, reduce, bind, Promise.all
// Run: node "JavaScript/10-polyfills.js"
// ============================================================
//
// A POLYFILL is your own version of a built-in feature.
// Originally: code that adds a missing feature to old browsers.
// In interviews: "write your own map / bind / Promise.all" to prove you
// understand exactly what the built-in does.
//
// Every polyfill follows the same recipe:
//   1. What does it take in?   (arguments, `this`)
//   2. What does it give back? (new array? a function? a promise?)
//   3. What are the edge cases? (empty array, holes, errors, initial value)
//
// We name them myMap, myBind... so we don't overwrite the real ones.
// A real polyfill would check first:  if (!Array.prototype.map) { ... }
//
// Uses: `this` + call/apply (file 06), prototypes (file 07),
//       closures (file 03), promises (file 05).


// ---------- 1. Array.prototype.map ----------
//
// map(callback) -> NEW array, same length, each item = callback(item, index, array)
// Inside a method on Array.prototype, `this` is the array it was called on.

Array.prototype.myMap = function (callback, thisArg) {
    if (typeof callback !== "function") {
        throw new TypeError(callback + " is not a function");
    }
    const result = new Array(this.length);
    for (let i = 0; i < this.length; i++) {
        if (i in this) {
            // skip "holes" in sparse arrays like [1, , 3], same as the real map
            result[i] = callback.call(thisArg, this[i], i, this);
        }
    }
    return result;
};

console.log("1. myMap:", [1, 2, 3].myMap((n) => n * 2)); // [ 2, 4, 6 ]
console.log("1. with index:", ["a", "b"].myMap((ch, i) => ch + i)); // [ 'a0', 'b1' ]


// ---------- 2. Array.prototype.filter ----------
//
// filter(callback) -> NEW array with only the items where callback returned truthy

Array.prototype.myFilter = function (callback, thisArg) {
    const result = [];
    for (let i = 0; i < this.length; i++) {
        if (i in this && callback.call(thisArg, this[i], i, this)) {
            result.push(this[i]);
        }
    }
    return result;
};

console.log("2. myFilter:", [1, 2, 3, 4, 5].myFilter((n) => n % 2 === 1)); // [ 1, 3, 5 ]


// ---------- 3. Array.prototype.reduce ----------
//
// reduce(callback, initialValue) -> ONE value
// callback(accumulator, item, index, array)
//
// The tricky part (interviewers love it):
//   - initialValue given?     -> acc starts at it, loop starts at index 0
//   - initialValue NOT given? -> acc starts at the FIRST item, loop starts at index 1
//   - empty array + no initialValue -> TypeError
// We use arguments.length, not `initialValue === undefined`,
// because someone may pass `undefined` on purpose.

Array.prototype.myReduce = function (callback, initialValue) {
    let i = 0;
    let acc;

    if (arguments.length >= 2) {
        acc = initialValue;
    } else {
        while (i < this.length && !(i in this)) i++; // skip leading holes
        if (i >= this.length) {
            throw new TypeError("Reduce of empty array with no initial value");
        }
        acc = this[i];
        i++;
    }

    for (; i < this.length; i++) {
        if (i in this) {
            acc = callback(acc, this[i], i, this);
        }
    }
    return acc;
};

console.log("3. sum:", [1, 2, 3, 4].myReduce((acc, n) => acc + n, 0)); // 10
console.log("3. no initial:", [1, 2, 3, 4].myReduce((acc, n) => acc + n)); // 10
console.log(
    "3. group by length:",
    ["hi", "yo", "hey"].myReduce((acc, w) => {
        (acc[w.length] ||= []).push(w);
        return acc;
    }, {})
); // { '2': [ 'hi', 'yo' ], '3': [ 'hey' ] }

try {
    [].myReduce((a, b) => a + b);
} catch (err) {
    console.log("3. empty, no initial:", err.message); // TypeError, same as the real one
}


// ---------- 4. Function.prototype.bind ----------
//
// bind(thisArg, ...presetArgs) -> a NEW function that, when called,
// runs the original with `this` fixed and the preset args in front.
// Inside a method on Function.prototype, `this` is the function itself.

Function.prototype.myBind = function (thisArg, ...presetArgs) {
    const originalFn = this; // the function bind was called on

    if (typeof originalFn !== "function") {
        throw new TypeError("myBind must be called on a function");
    }

    function bound(...laterArgs) {
        // Edge case: a bound function used with `new` ignores thisArg
        // and builds a fresh object instead (the real bind does this too).
        const calledWithNew = this instanceof bound;
        return originalFn.apply(calledWithNew ? this : thisArg, [...presetArgs, ...laterArgs]);
    }

    // so objects made with `new bound()` still get the original's prototype methods
    if (originalFn.prototype) {
        bound.prototype = Object.create(originalFn.prototype);
    }
    return bound;
};

const person = { name: "Swayam" };
function introduce(greeting, punctuation) {
    return `${greeting}, I'm ${this.name}${punctuation}`;
}

const hello = introduce.myBind(person, "Hello"); // `this` + first arg locked in
console.log("4. myBind:", hello("!")); // Hello, I'm Swayam!

// Works with `new` too:
function Point(x, y) {
    this.x = x;
    this.y = y;
}
const PointAtX5 = Point.myBind(null, 5);
const pt = new PointAtX5(10);
console.log("4. with new:", pt.x, pt.y, pt instanceof Point); // 5 10 true

// Quick versions of call and apply, for completeness.
// Trick: temporarily put the function ON the object, so obj.fn() makes `this` = obj.
Function.prototype.myCall = function (thisArg, ...args) {
    const ctx = thisArg ?? globalThis; // null/undefined -> global (non-strict behaviour)
    const key = Symbol("fn"); // unique key, can't clash with real properties
    ctx[key] = this;
    const result = ctx[key](...args);
    delete ctx[key];
    return result;
};
Function.prototype.myApply = function (thisArg, args = []) {
    return this.myCall(thisArg, ...args);
};

console.log("4. myCall:", introduce.myCall(person, "Hi", ".")); // Hi, I'm Swayam.
console.log("4. myApply:", introduce.myApply(person, ["Hey", "?"])); // Hey, I'm Swayam?


// ---------- 5. Promise.all ----------
//
// Promise.all(iterable) -> ONE promise that:
//   - RESOLVES with an array of all results, IN THE ORIGINAL ORDER
//     (not the order they finished in)
//   - REJECTS as soon as ANY one rejects (fail fast)
//   - resolves straight away with [] for an empty input
//   - accepts plain values too (wrap each with Promise.resolve)

function promiseAll(items) {
    return new Promise((resolve, reject) => {
        const list = Array.from(items);
        const results = new Array(list.length);
        let done = 0;

        if (list.length === 0) {
            resolve([]);
            return;
        }

        list.forEach((item, index) => {
            Promise.resolve(item)
                .then((value) => {
                    results[index] = value; // by INDEX, so order is kept
                    done++;
                    if (done === list.length) resolve(results);
                })
                .catch(reject); // first rejection wins; later calls to reject do nothing
        });
    });
}

// Bonus: Promise.allSettled never rejects, it reports every outcome.
function promiseAllSettled(items) {
    return promiseAll(
        Array.from(items).map((item) =>
            Promise.resolve(item).then(
                (value) => ({ status: "fulfilled", value }),
                (reason) => ({ status: "rejected", reason })
            )
        )
    );
}

const wait = (ms, value, fail = false) =>
    new Promise((resolve, reject) => setTimeout(() => (fail ? reject(new Error(value)) : resolve(value)), ms));

async function promiseDemo() {
    console.log("\n--- 5. promiseAll ---");

    const results = await promiseAll([wait(300, "slow"), wait(100, "fast"), 42]);
    console.log("5. order kept:", results); // [ 'slow', 'fast', 42 ]  (not finish order)

    console.log("5. empty:", await promiseAll([])); // []

    try {
        await promiseAll([wait(200, "ok"), wait(50, "boom", true)]);
    } catch (err) {
        console.log("5. fail fast:", err.message); // boom (after ~50ms, doesn't wait for "ok")
    }

    const settled = await promiseAllSettled([wait(50, "ok"), wait(50, "nope", true)]);
    console.log(
        "5. allSettled:",
        settled.map((s) => s.status)
    ); // [ 'fulfilled', 'rejected' ]
}

promiseDemo();

// SUMMARY
// | Polyfill    | `this` is...      | Returns           | Edge case to mention                     |
// |-------------|-------------------|-------------------|------------------------------------------|
// | map         | the array         | new array         | skip holes, callback gets (item, i, arr) |
// | filter      | the array         | new array         | keep item when callback is truthy        |
// | reduce      | the array         | one value         | no initial value -> start from item 0    |
// | bind        | the function      | new function      | preset args + works with `new`           |
// | Promise.all | (static)          | one promise       | order by index, fail fast, [] -> []      |
