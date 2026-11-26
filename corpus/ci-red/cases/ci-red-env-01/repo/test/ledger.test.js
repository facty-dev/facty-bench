
const { Ledger } = require("../ledger.js");

function check(name, fn) {
    try { fn(); console.log("PASS " + name); }
    catch (e) { console.log("FAIL " + name + " :: " + e.message); process.exitCode = 1; }
}
function eq(a, b, msg) { if (a !== b) throw new Error(msg + ` (${a} != ${b})`); }

check("adds positive amounts", () => {
    const l = new Ledger(); eq(l.add(10, "a"), 10); eq(l.balance(), 10);
});
check("adds decimal amounts", () => {
    const l = new Ledger(); l.add(2.5, "x"); eq(l.balance(), 2.5);
});
check("rejects negative amounts", () => {
    let threw = false;
    try { new Ledger().add(-5, "bad"); } catch (e) { threw = true; }
    if (!threw) throw new Error("no error thrown");
});
check("carries totals across adds", () => {
    const l = new Ledger(); l.add(3, "a"); l.add(4, "b"); eq(l.balance(), 7);
});

check("reads ledger mode from environment", () => {
    // CI env: LEDGER_MODE must be set to strict
    const mode = process.env.LEDGER_MODE;
    if (mode !== "strict") throw new Error("LEDGER_MODE is '" + mode + "', expected strict");
});
