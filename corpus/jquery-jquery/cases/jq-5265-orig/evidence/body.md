Fixes https://github.com/jquery/jquery/issues/5264.

Size comparison, if written as minimal diff (add conditional branch):
```                              
   +54     +8 dist/jquery.js                                                   
   +19     +5 dist/jquery.min.js   
```

Size comparison, as submitted (rewritten without "else if"):
```
   raw     gz Compared to 3.x-stable @ 992a66538b535d24c9ba46c3a4492665943b40c7
   +50     +4 dist/jquery.js                                                   
    +4     +1 dist/jquery.min.js  
```

### Checklist ###
* [x] New tests have been added to show the fix or feature works
