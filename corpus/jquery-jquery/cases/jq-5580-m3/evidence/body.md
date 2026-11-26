### Summary ###
<!--
Describe what this PR does. All but trivial changes (e.g. typos)
should start with an issue. Mention the issue number here.
-->

Those APIs have formally been deprecated since `3.0.0`, but they never made its way into the deprecated module.

`jQuery.expr[ ":" ]` has been removed when Sizzle got inlined into Core in gh-4395; this change restores it.

Ref gh-5570
Ref gh-4395

PR for `3.x-stable`: #5570

### Checklist ###
<!--
Mark an `[x]` for completed items, if you're not sure leave them unchecked and we can assist.
-->

* [x] New tests have been added to show the fix or feature works
* [ ] If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com

<!--
Thanks! Bots and humans will be around shortly to check it out.
-->
