### Summary ###
<!--
Describe what this PR does. All but trivial changes (e.g. typos)
should start with an issue. Mention the issue number here.
-->

Apart from the existing API:

```js
function( status, statusText, responses, headers ) {}
```
a new API is now available:
```js
function( { status, statusText, responses, headers } ) {}
```

This makes it possible to add new parameters in the future without relying on
their order among parameters and being able to provide them selectively.

Ref gh-4405

~~+37 bytes.~~
Size diffs:
```
main @d1ff507a6ad9ec99e10f88f1e57cb2ebe49990ec
   raw     gz     br Filename
  +134    +29    +42 dist/jquery.min.js
     0      0      0 dist/jquery.slim.min.js
  +134    +40    +76 dist-module/jquery.module.min.js
     0      0      0 dist-module/jquery.slim.module.min.js
```

Not changing existing transports would make that smaller but we'll need to change the XHR one anyway to land #4405 and then the build gets smaller if we update it in all the places I modified in the PR.

*Note:* This still needs tests. That said, we don't have any direct tests for [`jQuery.ajaxTransport`](https://api.jquery.com/jQuery.ajaxTransport/), its only implicitly tested by the virtue of two core transports using this API. Therefore, before landing this I'd like to write a few tests for the API first. I'm opening this draft PR now to gain feedback whether this is a direction in which we'd like to go.

### Checklist ###
<!--
Mark an `[x]` for completed items, if you're not sure leave them unchecked and we can assist.
-->

* [x] All authors have signed the CLA at https://cla.js.foundation/jquery/jquery
* [x] New tests have been added to show the fix or feature works
* [x] Grunt build and unit tests pass locally with these changes
* [x] If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com: https://github.com/jquery/api.jquery.com/pull/1300

<!--
Thanks! Bots and humans will be around shortly to check it out.
-->
