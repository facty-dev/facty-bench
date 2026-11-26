### Summary ###
<!--
Describe what this PR does. All but trivial changes (e.g. typos)
should start with an issue. Mention the issue number here.
-->

~~**NOTE:** Please don't review the first commit; that one is #5196, it was just easier for me to depend on it.~~ (that PR landed)

Two changes have been applied:
* prefilters are now applied before data is converted to a string;
  this allows prefilters to disable such a conversion
* a prefilter for binary data is added; it disables data conversion
  for non-string non-plain-object `data`; for `FormData` bodies, it
  removes manually-set `Content-Type` header - this is required
  as browsers need to append their own boundary to the header

Ref gh-4150

`+39 bytes`. We should discuss whether we want this fully in core or just the small change of running prefilters early enough for this to be possible. It is quite generic, though, with the small exception of special `FormData` treatment - which, I think, is not necessarily desired in all cases? Unless it is - then the PR overhead would be `+20` bytes instead of `+39`.

### Checklist ###
<!--
Mark an `[x]` for completed items, if you're not sure leave them unchecked and we can assist.
-->

* [x] New tests have been added to show the fix or feature works
* [x] Grunt build and unit tests pass locally with these changes
* [x] If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com: https://github.com/jquery/api.jquery.com/issues/1220

<!--
Thanks! Bots and humans will be around shortly to check it out.
-->
