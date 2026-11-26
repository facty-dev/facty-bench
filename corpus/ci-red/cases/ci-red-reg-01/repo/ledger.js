
class Ledger {
    constructor() { this.entries = []; }
    add(amount, note) {
        if (typeof amount !== "number" || amount < 0) {
            throw new Error("amount must be non-negative");
        }
        this.entries.push({ amount, note });
        return amount;
    }
    balance() {
        return Math.round(this.entries.reduce((s, e) => s + e.amount, 0));
    }
}
module.exports = { Ledger };
