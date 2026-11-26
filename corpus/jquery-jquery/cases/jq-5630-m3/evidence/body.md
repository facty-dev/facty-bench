### Summary ###
<!--
Describe what this PR does. All but trivial changes (e.g. typos)
should start with an issue. Mention the issue number here.
-->

Changes:
1. Fix measurements of `<col span="2">` elements in Firefox.
2. Fix measurements of all implicitly sized `<col>` elements in Safari.
3. ~~Don't try to show elements hidden via `display: none` before measuring their width or height. The styles we used to apply included `position: absolute` which could influence the styles anyway, so this was never reliable.~~ backed out

Firefox always reports computed width as if `span` was 1. In Safari, computed
width for columns is always 0. Work around both issues by using `offsetWidth`.

In IE/Edge, `<col>` computed width is `"auto"` unless `width` is set explicitly
via CSS so measurements there remain incorrect. Because of the lack of a proper
workaround, we accept this limitation.

Fixes gh-5628

Size diff:
<strike>
```
main @667321eb2d1c4328b993c25fbe2342a01ec4f87f
   raw     gz     br Filename
   -44    -30     -2 dist/jquery.min.js
   -39     -6    -14 dist/jquery.slim.min.js
   -44    -30    +45 dist-module/jquery.module.min.js
   -39     -8    +30 dist-module/jquery.slim.module.min.js
```
</strike>

```
main @7c123dec4b96e7c3ce5f5a78e828c8aa335bea98
   raw     gz     br Filename
  +204    +51    +49 dist/jquery.min.js
  +209    +78   +134 dist/jquery.slim.min.js
  +204    +50    -20 dist-module/jquery.module.min.js
  +209    +76    +81 dist-module/jquery.slim.module.min.js
```

### Checklist ###
<!--
Mark an `[x]` for completed items, if you're not sure leave them unchecked and we can assist.
-->

* [x] New tests have been added to show the fix or feature works
* ~~If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com~~

<!--
Thanks! Bots and humans will be around shortly to check it out.
-->
