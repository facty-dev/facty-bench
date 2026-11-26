### Summary ###
<!--
Describe what this PR does. All but trivial changes (e.g. typos)
should start with an issue. Mention the issue number here.
-->

Remove the workaround for a broken `:has` selector; we no longer test on any browser with a buggy `:has`.

Test on last three iOS versions on an iPhone, but on the last two iPadOS versions on an iPad.

Also, fix test issues on an iPad.

Ref gh-5715

Example test run: https://github.com/mgol/jquery/actions/runs/18667129966/job/53220687885

The Chrome & Edge failures are unrelated.

### Checklist ###
<!--
Mark an `[x]` for completed items, if you're not sure leave them unchecked and we can assist.
-->

* ~~New tests have been added to show the fix or feature works~~
* ~~If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com~~

<!--
Thanks! Bots and humans will be around shortly to check it out.
-->
