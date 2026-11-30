## Summary

Adds a `ajaxConvert` guard for cross-domain responses that would be converted to `script` only when the caller did **not** set `dataType` (`!s.dataType`). This aligns with the historical [gh-2432 / CVE-2015-9251 class mitigation](https://github.com/jquery/jquery/commit/2546bb35b89413da5198d54a4539e4ed0aaf6e49) while keeping **explicit** `dataType: "script"` behavior (e.g. cross-domain script transport tests).

## Why `!s.dataType`

A plain port of `s.crossDomain && current === "script"` from the 2015 patch skips script conversion even when the application explicitly requests `dataType: "script"`, which breaks legitimate cross-domain script requests. Restricting the `continue` to `!s.dataType` limits the guard to **inferred** script conversion, which is the XSS-relevant case.

## Files

- `src/ajax.js` — primary change
- `test/data/jquery-3.7.1.js` — same logic in the bundled helper used by the test suite (`test/index.html`)

## Verification

```bash
npm run test:jsdom
```

**Result:** 14 passed, 1 skipped (JSDOM); `module=basic` suite completes successfully.

## Scope

Minimal: 5 lines added in each of the two files above (no dependency or build output changes; `dist/*` remains gitignored locally per `.gitignore`).

Made with [Cursor](https://cursor.com)