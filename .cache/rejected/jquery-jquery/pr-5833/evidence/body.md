This patch modifies `src/core/DOMEval.js` and `src/manipulation/domManip.js` to correctly propagate the `nonce` attribute during dynamic script creation, cloning, and evaluation.

### What it does:
When enforcing strict nonce-based Content Security Policies (CSP), dynamic scripts executed or injected by jQuery need to carry the `nonce` attribute. However, under certain browser conditions (or depending on how the element was created), the browser does not mirror the `<script nonce="...">` attribute to the `node.nonce` DOM property. Because jQuery's internal execution engine (`DOMEval`) and DOM manipulator (`domManip`) were exclusively relying on the `.nonce` DOM property, they would inadvertently strip the `nonce`, resulting in fatal CSP violations and blocked script execution.

### How it works:
The patch updates the attribute-checking logic to use a fallback mechanism: `node.nonce || node.getAttribute("nonce")`. 
1. In `DOMEval.js`, the loop that preserves critical script attributes was updated to check both the object property and the node attribute.
2. In `domManip.js`, the fallback evaluation inside `jQuery._evalUrl` was updated similarly for both `nonce` and `crossOrigin`.

### Security Impact:
By ensuring that nonces are reliably read and propagated, this patch eliminates an error-prone design pattern in the library. This directly supports the PR acceptance criteria of enabling **nonce-based Content Security Policy (CSP) adoption** in web applications. It allows developers to deploy strict, secure-by-default CSPs without losing compatibility with jQuery's DOM manipulation and global evaluation features.