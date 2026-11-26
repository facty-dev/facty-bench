### Summary ###
<!--
Describe what this PR does. All but trivial changes (e.g. typos)
should start with an issue. Mention the issue number here.
-->

In IE (all versions), `focus` & `blur` handlers are fired asynchronously
but `focusin` & `focusout` are run synchronously. In other browsers, all
those handlers are fired synchronously.

Simulate `focus` via `focusin` & `blur` via `focusout` in IE to
avoid these issues.

Also, simplify `leverageNative` - With IE now using `focusin` to simulate
`focus` and `focusout` to simulate `blur`, we don't have to deal with
async events in `leverageNative`.

Fixes gh-4856
Fixes gh-4859
Fixes gh-4950

+58 bytes

All tests are passing in IE 9-11, I verified manually.

`main` (`4.x`) version of this PR: #5223

### Checklist ###
<!--
Mark an `[x]` for completed items, if you're not sure leave them unchecked and we can assist.
-->

* [x] New tests have been added to show the fix or feature works
* [x] Grunt build and unit tests pass locally with these changes
* [ ] If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com

<!--
Thanks! Bots and humans will be around shortly to check it out.
-->
