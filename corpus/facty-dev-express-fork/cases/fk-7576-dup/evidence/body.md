Fixes #7510

`res.send()` recognizes DataView as an ArrayBuffer view, but `Buffer.from(DataView)` produces an empty Buffer. Detect DataView with `util.types.isDataView` (including cross-realm values) and copy only its selected byte range into a Buffer so the response body, Content-Length, and ETag reflect the actual bytes.

Adds regression tests for non-zero offsets, the generated ETag, and cross-realm DataViews.

Tests: `npm test` (1292 passing); `npx eslint lib/response.js test/res.send.js`.
