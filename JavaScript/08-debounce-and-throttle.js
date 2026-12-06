// ============================================================
// 08. DEBOUNCING & THROTTLING
// Run: node "JavaScript/08-debounce-and-throttle.js"
// ============================================================
//
// THE PROBLEM:
// Some events fire VERY often: typing, scrolling, resizing, mouse moving.
// A scroll can fire 50+ times a second. If each one does heavy work
// (an API call, a big calculation), the app gets slow and the server gets spammed.
//
// Both techniques WRAP your function so it runs LESS often.
//
// DEBOUNCE: "Wait until they STOP, then run ONCE."
//   Every new call cancels the previous timer and starts a fresh one.
//   Only when nobody calls for `delay` ms does the function finally run.
//   Analogy: a lift door. Every new person resets the timer.
//            It only closes once nobody has come in for a few seconds.
//   Use for: search box suggestions, auto-save, form validation, window resize end.
//
// THROTTLE: "Run at most ONCE every X ms, no matter how often it's triggered."
//   The first call runs. Calls during the cooldown are ignored.
//   Analogy: a gun with a reload time. Pull the trigger 100 times,
//            it still fires only once per reload.
//   Use for: scroll position, infinite scroll, mouse move, game controls, resize while dragging.
//
// One-line difference:
//   Debounce -> waits for a PAUSE   (runs after the action ends)
//   Throttle -> keeps a steady PACE (runs during the action, at fixed gaps)
//
// Both are built with CLOSURES (file 03): the wrapper remembers its timer
// between calls. And they use APPLY (file 06) to keep `this` and the arguments.


// ---------- The debounce function ----------

function debounce(fn, delay) {
    let timer; // remembered between calls (closure)

    return function (...args) {
        clearTimeout(timer); // cancel the previous plan
        timer = setTimeout(() => {
            fn.apply(this, args); // run the real function with the right `this` + args
        }, delay);
    };
}


// ---------- The throttle function ----------

function throttle(fn, interval) {
    let lastRun = 0; // remembered between calls (closure)

    return function (...args) {
        const now = Date.now();
        if (now - lastRun >= interval) {
            // enough time has passed -> allowed to run
            lastRun = now;
            fn.apply(this, args);
        }
        // otherwise: still cooling down -> ignore this call
    };
}
// Note: this simple throttle ignores the very LAST call if it lands in a cooldown.
// Libraries like lodash have options to also run that "trailing" call.


// ---------- Demo helpers ----------

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));


// ---------- Demo 1: debounced search box ----------

async function debounceDemo() {
    console.log("--- Debounce: search box (delay 300ms) ---");

    let apiCalls = 0;
    const search = debounce((query) => {
        apiCalls++;
        console.log(`   -> API call for "${query}"`);
    }, 300);

    // Simulate typing "hello" fast: one letter every 100ms
    let typed = "";
    for (const letter of "hello") {
        typed += letter;
        console.log(`typed: ${typed}`);
        search(typed);
        await sleep(100); // faster than 300ms, so the timer keeps resetting
    }

    await sleep(400); // user stops typing -> now the debounced call fires
    console.log(`5 keystrokes, only ${apiCalls} API call\n`);
}


// ---------- Demo 2: throttled scroll handler ----------

async function throttleDemo() {
    console.log("--- Throttle: scroll handler (once per 300ms) ---");

    const start = Date.now();
    let handled = 0;

    const onScroll = throttle(() => {
        handled++;
        console.log(`   -> handled scroll at ~${Math.round((Date.now() - start) / 50) * 50}ms`);
    }, 300);

    // Simulate a scroll event every 50ms for 1 second (20 events)
    for (let i = 0; i < 20; i++) {
        onScroll();
        await sleep(50);
    }

    console.log(`20 scroll events, only ${handled} handled (about one every 300ms)`);
}


async function main() {
    await debounceDemo();
    await throttleDemo();
}

main();

// HOW YOU'D USE THEM IN A BROWSER:
//   searchInput.addEventListener("input", debounce((e) => fetchResults(e.target.value), 300));
//   window.addEventListener("scroll", throttle(() => checkScrollPosition(), 200));

// SUMMARY
// | Technique | Runs when?                         | Good for               |
// |-----------|------------------------------------|------------------------|
// | Debounce  | once, after calls STOP for `delay` | search, auto-save      |
// | Throttle  | at most once every `interval`      | scroll, resize, mouse  |
