// ============================================================
// 13. TYPE COERCION and == vs ===
// Run: node "JavaScript/13-type-coercion-and-equality.js"
// ============================================================
//
// COERCION = JS converting a value from one type to another.
//   EXPLICIT: you ask for it.       Number("5"), String(5), Boolean(0)
//   IMPLICIT: JS does it silently.  "5" * 2, if ("hello"), 1 == "1"
//
// JS only ever converts to 3 types: STRING, NUMBER, or BOOLEAN.
//
// ===  (strict equality): same type AND same value. No conversion. Use this.
// ==   (loose equality):  if types differ, CONVERT first, then compare.
//
// Rule of thumb: always use ===.
// The one common exception: x == null  (true for both null and undefined).


// ---------- 1. Truthy and falsy ----------
//
// Only 8 values are FALSY. Everything else is truthy.
//   false, 0, -0, 0n, "", null, undefined, NaN

const falsy = [false, 0, -0, 0n, "", null, undefined, NaN];
console.log("1. all falsy?", falsy.every((v) => !v)); // true

// Surprising TRUTHY values:
console.log("1. truthy:", Boolean("0"), Boolean("false"), Boolean([]), Boolean({}), Boolean(" ")); // all true


// ---------- 2. To NUMBER ----------
//
// Happens with: - * / %, unary +, comparisons < >, and == (usually)

console.log("2.", Number(""), Number(" 42 "), Number("42px"), Number("0x1F")); // 0 42 NaN 31
console.log("2.", Number(true), Number(false), Number(null), Number(undefined)); // 1 0 0 NaN
console.log("2.", Number([]), Number([5]), Number([1, 2]), Number({})); // 0 5 NaN NaN
console.log("2. math:", "10" - 2, "10" * "2", "10" / 2, +"3"); // 8 20 5 3

// parseInt is different: reads digits until it hits something else
console.log("2. parseInt:", parseInt("42px"), Number("42px")); // 42 NaN


// ---------- 3. To STRING, and the special case of + ----------
//
// + is the odd one out: if EITHER side is a string, it CONCATENATES.
// Every other math operator converts to number.

console.log("3.", 1 + "2", "1" + 2, 1 + 2 + "3", "1" + 2 + 3); // 12 12 33 123
console.log("3.", "5" - 2, "5" + 2); // 3 52
console.log("3.", String(null), String([1, 2]), String({}), `${[]}`); // null 1,2 [object Object] (empty)

// Objects get turned into primitives first: valueOf() then toString()
// (for + and ==; for String() it's toString() first)
console.log("3.", [] + [], [] + {}, [1] + [2]); // "" "[object Object]" "12"

// You can control it yourself:
const price = {
    amount: 99,
    valueOf() {
        return this.amount;
    },
    toString() {
        return `Rs.${this.amount}`;
    },
};
console.log("3. custom:", price + 1, `${price}`); // 100 Rs.99


// ---------- 4. === strict equality ----------

console.log("4.", 1 === 1, 1 === "1", null === undefined); // true false false
console.log("4. objects by reference:", {} === {}, [] === []); // false false
console.log("4. NaN:", NaN === NaN); // false! NaN is never equal to anything

// Use Number.isNaN or Object.is for NaN
console.log("4. Number.isNaN:", Number.isNaN(NaN), Number.isNaN("abc")); // true false
console.log("4. old isNaN:", isNaN("abc")); // true (converts first, misleading)
console.log("4. Object.is:", Object.is(NaN, NaN), Object.is(0, -0), 0 === -0); // true false true


// ---------- 5. == loose equality: the actual rules ----------
//
// When the types are different, == follows these steps:
//   1. null == undefined -> true. They equal each other and NOTHING else.
//   2. number vs string  -> convert the string to a number
//   3. boolean vs anything -> convert the boolean to a number FIRST (true->1, false->0)
//   4. object vs primitive -> convert the object to a primitive (valueOf/toString)
//   5. NaN is never equal to anything

console.log("5. rule 1:", null == undefined, null == 0, undefined == 0, null == false); // true false false false
console.log("5. rule 2:", 1 == "1", 0 == "", 0 == "0"); // true true true
console.log("5. rule 3:", true == 1, true == "1", false == "0", true == "true"); // true true true false
console.log("5. rule 4:", [1] == 1, ["a"] == "a", [] == ""); // true true true

// Not transitive! 0 == "" and 0 == "0", but "" != "0"
console.log("5. not transitive:", 0 == "", 0 == "0", "" == "0"); // true true false


// ---------- 6. Famous interview puzzles, solved step by step ----------

// [] == ![]  -> true
//   ![]  -> [] is truthy, so ![] is false
//   [] == false -> boolean to number: [] == 0
//   [] -> "" -> 0, so 0 == 0 -> true
console.log("6. [] == ![]:", [] == ![]); // true

// "true" == true -> false
//   true -> 1, then "true" -> NaN, NaN == 1 -> false
console.log('6. "true" == true:', "true" == true); // false

// null >= 0 is true, but null == 0 is false
//   >= converts null to number (0), so 0 >= 0 is true
//   == has the special null rule: null only equals undefined
console.log("6. null:", null >= 0, null > 0, null == 0); // true false false

// [10, 1, 2].sort() -> sorts as STRINGS by default
console.log("6. sort:", [10, 1, 2].sort(), [10, 1, 2].sort((a, b) => a - b)); // [ 1, 10, 2 ] [ 1, 2, 10 ]

// 0.1 + 0.2 !== 0.3  (not coercion, floating point, but asked together)
console.log("6. float:", 0.1 + 0.2 === 0.3, Math.abs(0.1 + 0.2 - 0.3) < Number.EPSILON); // false true


// ---------- 7. Practical rules ----------

// a) Use === everywhere
// b) x == null is a neat check for "null OR undefined"
function greet(name) {
    if (name == null) return "Hi, stranger"; // catches null and undefined, but not "" or 0
    return `Hi, ${name}`;
}
console.log("7.", greet(), greet(null), greet("")); // Hi, stranger | Hi, stranger | Hi,

// c) || vs ?? : || replaces ANY falsy value, ?? only null/undefined
const count = 0;
console.log("7. || vs ??:", count || 10, count ?? 10); // 10 0  (?? keeps the real 0)

// d) Convert explicitly when reading input
const input = "42";
console.log("7. explicit:", Number(input) + 1, input + 1); // 43 "421"

// SUMMARY
// | Expression         | Result | Why                                      |
// |--------------------|--------|------------------------------------------|
// | 1 == "1"           | true   | string -> number                         |
// | 1 === "1"          | false  | different types, no conversion           |
// | null == undefined  | true   | special rule                             |
// | null == 0          | false  | null only == undefined                   |
// | NaN == NaN         | false  | NaN equals nothing; use Number.isNaN     |
// | "5" + 2 / "5" - 2  | "52"/3 | + concatenates if a string is involved   |
// | [] == ![]          | true   | ![] -> false -> 0, [] -> "" -> 0         |
// Use ===. Use == only for `x == null`.
