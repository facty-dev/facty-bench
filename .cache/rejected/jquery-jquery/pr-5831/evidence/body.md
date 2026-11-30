### Summary

Automatically propagates the page’s CSP nonce to dynamically executed scripts.

Under strict Content Security Policy (`script-src 'nonce-...'`), dynamically
inserted scripts (e.g., via `jQuery.globalEval` or `$.getScript`) may fail to
execute unless a nonce is explicitly provided. This patch ensures the nonce is
applied automatically when available.

Key points:
- Adds a small helper to read the nonce from the current execution context
- Applies nonce in `DOMEval` for inline script execution
- Applies nonce in `ajaxPrefilter("script")` only when script-tag transport is already used
- Preserves existing behavior (no transport changes, no API changes)

---

### Checklist

* [x] New tests have been added to show the fix works
* [ ] If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com