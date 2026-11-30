Add regression test coverage in `test/res.redirect.js` for the deprecation warnings emitted by `res.redirect()` when called with missing or invalid arguments:

- Omitted url argument emits `Provide a url argument` and `Url must be a string`
- Non-string url argument emits `Url must be a string`
- Non-number status code argument emits `Status must be a number`

The tests attach a listener to `process.on('deprecation', ...)` to verify that `depd` emits the expected warning messages and clean up the listener in the completion callback.

All 1,293 tests pass (`npm test`), line coverage across `lib/response.js` is 100%, and `npm run lint` passes with zero errors.

