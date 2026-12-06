// ============================================================
// 02. HOISTING & TEMPORAL DEAD ZONE (TDZ)
// Run: node "JavaScript/02-hoisting-and-tdz.js"
// ============================================================
//
// HOISTING = in the memory phase (file 01), JS already notes down your
// variables and functions BEFORE running any line. So it feels like
// they were "lifted" (hoisted) to the top.
//
// What each one gets during the memory phase:
//   function declaration -> the WHOLE function  -> usable before its line
//   var                  -> undefined           -> usable, but value is undefined
//   let / const / class  -> reserved but LOCKED -> using it = ReferenceError
//
// TEMPORAL DEAD ZONE (TDZ) = the time from the start of the scope until
// the line where a let/const is declared. Touch it during that time -> error.


// ---------- 1. Function declaration: fully hoisted ----------

console.log("1.", sayHi()); // works, even though sayHi is written below

function sayHi() {
    return "Hi!";
}


// ---------- 2. var: hoisted as undefined ----------

console.log("2. before:", a); // undefined (no error, just empty)
var a = 10;
console.log("2. after:", a); // 10


// ---------- 3. let / const: hoisted but locked (TDZ) ----------

try {
    console.log(b); // b is in the TDZ here
} catch (err) {
    console.log("3. Error:", err.message); // Cannot access 'b' before initialization
}
let b = 20; // TDZ for b ends on this line
console.log("3. after:", b); // 20


// ---------- 4. Function EXPRESSION with var: only the var is hoisted ----------

console.log("4. typeof greet:", typeof greet); // "undefined" (it's just a var right now)
try {
    greet();
} catch (err) {
    console.log("4. Error:", err.message); // greet is not a function
}
var greet = function () {
    return "hello";
};
// Same with arrow functions: `var x = () => {}` is hoisted as undefined.
// With let/const instead of var, you would get the TDZ error.


// ---------- 5. TDZ is about TIME, not position ----------

function showC() {
    return c; // written ABOVE the let, but that's fine...
}
// calling showC() right here would throw, because c is still in its TDZ
let c = 30;
console.log("5.", showC()); // 30. By the time we CALL it, c is ready.


// ---------- 6. Two different errors ----------

try {
    console.log(notDeclaredAnywhere);
} catch (err) {
    console.log("6. Never declared:", err.message); // ... is not defined
}
// vs "Cannot access 'b' before initialization" from example 3.
// Different message = proof that JS DID know about `b` early.
// It just refused to let you touch it.


// WHY DOES TDZ EXIST?
// Using a variable before giving it a value is almost always a bug.
// var hides that bug (silently gives undefined).
// let/const shout about it (error). That's why we prefer let/const.

// SUMMARY
// | Declared with        | Hoisted? | Value before its line  |
// |----------------------|----------|------------------------|
// | function declaration | yes      | the full function      |
// | var                  | yes      | undefined              |
// | let / const / class  | yes      | locked (TDZ -> error)  |
