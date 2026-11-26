This relates to #4212 and actually does two things. First, it uses `res.status` everywhere that the `this.statusCode = N` was previously used in `res`. That _shouldn't_ be a breaking change. It allows us to check the status codes in order to deprecate. The changes related to using `res.status` internally are copied from #4212.  

Wanted to open this as an option for inclusion in v4 to warn folks about breaking changes coming in v5 for their app. 

The goal here is to only print a deprecation message for behavior which will throw under v5 but does not currently throw under v4. Specifically I want to avoid users seeing a deprecation about something throwing soon, and then immediately after also seeing the Node.js throw error for bad statuses. I can already see the Github issues if that were the case.

There are two dep messages, in order to hopefully help folks understand specifically what is happening and how the behavior will change. 

The two cases where a dep message will print:
* String values in range of what Node.js accepts as valid, i.e. `'200'` and `'304.5'`. All strings throw under v5
* Non integer values in range of what Node.js accepts as valid i.e. `200.5`.
