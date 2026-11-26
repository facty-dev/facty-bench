Fixes gh-5377

### Summary ###
Don't try to remove a script element that has already removed itself.

With nearby improvements, +12 bytes to jquery.min.js (+1 gzipped).

### Checklist ###
* [x] New tests have been added to show the fix or feature works
* [x] If needed, a docs issue/PR was created at https://github.com/jquery/api.jquery.com