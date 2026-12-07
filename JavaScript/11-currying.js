// ============================================================
// 11. CURRYING (and partial application)
// Run: node "JavaScript/11-currying.js"
// ============================================================
//
// CURRYING turns a function that takes many arguments at once
// into a chain of functions that take them ONE AT A TIME.
//
//   normal:  add(1, 2, 3)
//   curried: add(1)(2)(3)
//
// Why it works: CLOSURES (file 03). Each inner function remembers
// the arguments given to the outer ones.
//
// Why bother?
//   - Make specialised functions from general ones:
//       const withTax = multiply(1.18);  withTax(100) -> 118
//   - Fix the "config" arguments early, pass the "data" argument later
//     (handy with map/filter: prices.map(withTax))
//
// PARTIAL APPLICATION is the cousin: fix SOME arguments now, pass the rest later,
// in any grouping. bind (file 06) does partial application:
//   const double = multiply.bind(null, 2);


// ---------- 1. Curry by hand ----------

function addNormal(a, b, c) {
    return a + b + c;
}

function addCurried(a) {
    return function (b) {
        return function (c) {
            return a + b + c; // a and b are remembered by closure
        };
    };
}

// Same thing with arrows (how you'll often see it written):
const addArrow = (a) => (b) => (c) => a + b + c;

console.log("1. normal: ", addNormal(1, 2, 3)); // 6
console.log("1. curried:", addCurried(1)(2)(3)); // 6
console.log("1. arrow:  ", addArrow(1)(2)(3)); // 6


// ---------- 2. Why it's useful: build specialised functions ----------

const multiply = (a) => (b) => a * b;
const double = multiply(2);
const addGst = multiply(1.18);

console.log("2. double:", [1, 2, 3].map(double)); // [ 2, 4, 6 ]
console.log("2. with GST:", [100, 200].map(addGst)); // [ 118, 236 ]

// A more real example: a logger where the level is fixed early
const log = (level) => (module) => (message) => `[${level}] ${module}: ${message}`;
const errorLog = log("ERROR");
const authError = errorLog("auth");
console.log("2.", authError("token expired")); // [ERROR] auth: token expired


// ---------- 3. A generic curry() (the classic interview question) ----------
//
// Turn ANY function into a curried one.
// Idea: keep collecting arguments. Once we have as many as the original
// function expects (fn.length), call it. Otherwise return a function
// that collects more.
//
// This version is flexible: you can pass one or several args per call.
//   sum(1)(2)(3), sum(1, 2)(3), sum(1)(2, 3), sum(1, 2, 3) all work.

function curry(fn) {
    return function curried(...args) {
        if (args.length >= fn.length) {
            return fn.apply(this, args); // got enough -> run it
        }
        return function (...more) {
            return curried.apply(this, [...args, ...more]); // not enough -> keep collecting
        };
    };
}

const sum3 = curry((a, b, c) => a + b + c);
console.log("3. sum3(1)(2)(3):", sum3(1)(2)(3)); // 6
console.log("3. sum3(1, 2)(3):", sum3(1, 2)(3)); // 6
console.log("3. sum3(1)(2, 3):", sum3(1)(2, 3)); // 6
console.log("3. sum3(1, 2, 3):", sum3(1, 2, 3)); // 6

// Gotcha: fn.length doesn't count default params or ...rest.
//   ((a, b = 2) => {}).length  -> 1
//   ((...args) => {}).length   -> 0
// So curry() can't know when to stop for those. That's why the next one exists.
console.log("3. fn.length gotcha:", ((a, b = 2) => {}).length, ((...args) => {}).length); // 1 0


// ---------- 4. Infinite currying: sum(1)(2)(3)...() ----------
//
// Another favourite: "sum(1)(2)(3)(4)() should return 10".
// No fixed number of args, so an EMPTY call () means "stop now".

function infiniteSum(a) {
    return function next(b) {
        if (b === undefined) return a; // () -> done, give back the total
        return infiniteSum(a + b); // keep going with the running total
    };
}

console.log("4. infiniteSum:", infiniteSum(1)(2)(3)(4)()); // 10
console.log("4. just one:", infiniteSum(5)()); // 5


// ---------- 5. Currying vs partial application ----------

function volume(l, w, h) {
    return l * w * h;
}

// Partial application with bind: fix the first arg, pass the REST together
const volumeLen10 = volume.bind(null, 10);
console.log("5. partial (bind):", volumeLen10(2, 3)); // 60

// Generic partial helper
const partial = (fn, ...preset) => (...later) => fn(...preset, ...later);
console.log("5. partial helper:", partial(volume, 10, 2)(3)); // 60

// Currying: always one (or a few) at a time, until all are in
console.log("5. curried:", curry(volume)(10)(2)(3)); // 60


// ---------- 6. Composing curried functions ----------
//
// Curried one-argument functions snap together nicely with compose/pipe.
// pipe(f, g, h)(x) === h(g(f(x)))  -> runs left to right

const pipe = (...fns) => (x) => fns.reduce((value, fn) => fn(value), x);

const add = (a) => (b) => a + b;
const priceAfterDiscountAndTax = pipe(add(-50), multiply(1.18), Math.round);
console.log("6. pipe:", priceAfterDiscountAndTax(550)); // (550 - 50) * 1.18 = 590

// SUMMARY
// | Term                | What it means                                      | Example               |
// |---------------------|----------------------------------------------------|-----------------------|
// | Currying            | f(a, b, c) -> f(a)(b)(c), one arg at a time        | add(1)(2)(3)          |
// | Partial application | fix SOME args now, pass the rest later             | volume.bind(null, 10) |
// | curry(fn)           | collect args until fn.length, then call fn         | sum3(1, 2)(3)         |
// | Infinite curry      | keep going until an empty call ()                  | sum(1)(2)(3)()        |
// Built on: closures. Each returned function remembers the args so far.
