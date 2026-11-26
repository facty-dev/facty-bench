### Summary ###
Continue searching for the next positioned offsetParent (or the document) when calculating `position()`.

This fixes the seemingly inconsistent behaviour that occurred when calling `position()` on elements inside tables; for which the [offsetParent](https://developer.mozilla.org/en-US/docs/Web/API/HTMLElement/offsetParent) changes based on its `position` css property. e.g
```
<div id="positioned-container" style="position: relative;">
    <table>
        <tr>
            <td>
                <span id="static"></span>
                <span id="relative" style="position: relative;"></span>
                <span id="absolute" style="position: absolute;"></span>
            </td>
        </tr>
    </table>
</div>

The offsetParent of #static is td
The offsetParent of #relative and #absolute is #positioned-container
```

Previously `$('#static').position()` was returning the position relative to the containing `<td>` element, while `$('#relative').position()` was returning the position relative to `#positioned-container`

Now, both elements return their position relative to the containing `#positioned-container`

### Checklist ###
<!--
Mark an `[x]` for completed items, if you're not sure leave them unchecked and we can assist.
-->

* [x] All authors have signed the CLA at https://cla.js.foundation/jquery/jquery
* [x] New tests have been added to show the fix or feature works
* [x] Grunt build and unit tests pass locally with these changes
* [x] If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com

<!--
Thanks! Bots and humans will be around shortly to check it out.
-->
