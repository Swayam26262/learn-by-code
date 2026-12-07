# JavaScript Core Concepts: Revision Notes

Read them in order. Each file builds on the ones before it.

| # | File | One-line idea |
|---|------|---------------|
| 01 | [Execution context & call stack](01-execution-context-and-call-stack.js) | Every call gets a box; boxes stack up and pop off |
| 02 | [Hoisting & TDZ](02-hoisting-and-tdz.js) | JS notes variables before running; let/const stay locked until their line |
| 03 | [Closures & lexical scope](03-closures-and-lexical-scope.js) | Functions see where they were written and remember it |
| 04 | [Event loop](04-event-loop.js) | Sync, then all microtasks, then one macrotask, repeat |
| 05 | [Promises & async/await](05-promises-and-async-await.js) | A value that comes later; await pauses only that function |
| 06 | [this, call, apply, bind](06-this-call-apply-bind.js) | Regular: who called me? Arrow: where was I written? |
| 07 | [Prototypes & inheritance](07-prototypes-and-inheritance.js) | Missing property? Walk up the prototype chain |
| 08 | [Debounce & throttle](08-debounce-and-throttle.js) | Debounce waits for a pause; throttle keeps a steady pace |
| 09 | [Memory management & GC](09-memory-management-and-gc.js) | Unreachable = garbage; a leak is reachable but useless |
| 10 | [Polyfills](10-polyfills.js) | Write your own map, filter, reduce, bind, call, apply, Promise.all |
| 11 | [Currying](11-currying.js) | f(a, b, c) becomes f(a)(b)(c); closures remember the args so far |
| 12 | [Shallow vs deep copy](12-shallow-vs-deep-copy.js) | Spread copies the top level only; structuredClone copies everything |
| 13 | [Type coercion & == vs ===](13-type-coercion-and-equality.js) | == converts types before comparing; === never does |
| 14 | [Generators & iterators](14-generators-and-iterators.js) | function* pauses at yield; anything with Symbol.iterator works with for...of |

Run any file:

```
node "JavaScript/07-prototypes-and-inheritance.js"
```

File 09 shows more with `node --expose-gc "JavaScript/09-memory-management-and-gc.js"`.
