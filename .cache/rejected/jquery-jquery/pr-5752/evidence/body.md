### Summary ###
Fixes https://github.com/jquery/jquery/issues/5751
Unsets hasDataAttrs when calling `$.removeData()` or `$.fn.removeData()` with no key, so that subsequent calls to `.data()` will know to reread data- attributes.

### Checklist ###
<!--
Mark an `[x]` for completed items, if you're not sure leave them unchecked and we can assist.
-->

* [x] New tests have been added to show the fix or feature works
* [ ] If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com

You could make the case that the documentation is wrong and removeData() as it is now is correct. The data is removed, for sure. But the documentation is how I hoped and intuitively expected it would work.