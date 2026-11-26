### Summary ###
<!--
Describe what this PR does. All but trivial changes (e.g. typos)
should start with an issue. Mention the issue number here.
-->

Summary of the changes:
* add the `--esm` option to `grunt custom`, generating jQuery as an ECMAScript module
* define the `exports` field in `package.json`
* expand `node_smoke_tests` to test the slim & ESM builds and their various combinations
* add details about ESM usage to the release package README

I published a test version of jQuery with these changes using `jquery-release` at:
https://www.npmjs.com/package/@mgol/jquery-exports-test-do-not-use-v7
I also pushed the `jquery-dist` repo at `4.0.0` with these changes to my fork:
https://github.com/mgol/jquery-dist/tree/exports-test

I also added a test repo using this package to make sure it works:
https://github.com/mgol/jquery-exports-test

Fixes gh-4592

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
