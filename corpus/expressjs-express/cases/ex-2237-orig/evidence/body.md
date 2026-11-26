This is a tracking issue for release 5.0.

**_5.0.0-beta.1 published on npm_**

I am trying to give better visibility for upcoming changes and so am trying out making a PR for a release here, pulling from the official next release branch into 4.x. This allows for the current pending changes to be easily visible.

**Please keep feature requests in their own issues**

I'm also leaving this PR unlocked so people can make comments/etc. and we'll see how it goes :) If you want to make a comment on a particular change, please make the comment in the "Files changed" tab so comments are not lost during a rebase (they will occur frequently has 4.x progresses).

The goal of Express 5 is to be API tweaks & the removal of all code from the Express repository, moving into components in the pillarjs project (https://github.com/pillarjs), providing at least basic support for promise-returning handlers and complete HTTP/2 functionality. Express 5 would become a "view into pillarjs" and would be an arrangement of these components.

List of changes for release:
- [x] Add support for Promises in all handlers #2259 (though `router@2.0.0-alpha.1`)
- [x] Add support for Promises in `app.param` (though `router@2.0.0-beta.2`)
- [x] Bring back `app.router` which is just generally useful for directly calling to the router
  - [ ] Make sure 3.x-style `app.use(app.router)` does not explode
- [ ] ~Fix views to resolve paths async #2653~
- [x] Make `query parser` option default to `'simple'` #3361
- [x] Make `bodyParser.urlencoded` default to `'simple'` (though `body-parser@2.0.0-beta.1`)
- [x] Make `req.host` actually return the host #2179
- [x] Make `req.query` a getter instead of added by middleware #2215
- [x] Make `res.render` always async callback, to hide sync view engines #2668
- [ ] ~Make `res.render` use the default engine even when an extension was found #2708~
- [ ] ~Make `res.sendFile` use the `"etag"` application setting #2294~
- [x] Make `res.status` throw on invalid argument type #4212 #2795 #2797 #3111 #3137 #3143
- [ ] ~Make `express.static` use the `"etag"` application setting #2317~
- [x] New path matching syntax #2057 #2173 #4321 (though `router@2.0.0-beta.1`)
- [ ] ~Provide separate locals and options to view engine #2648~
- [x] Remove Express 3.x middleware error stubs #3217
- [x] Use `mime-types` instead of `mime`
- [x] Use `path-is-absolute` module for absolute path detection #2620 

List of deprecated things removed:
- [x] Leading `:` in `name` for `app.param(name, fn)`
- [x] `app.del`
- [x] `app.param(fn)`
- [x] `req.acceptsCharset`
- [x] `req.acceptsEncoding`
- [x] `req.acceptsLanguage`
- [x] `res.json(obj, status)`
- [x] `res.json(status, obj)` #2939
- [x] `res.jsonp(obj, status)`
- [x] `res.jsonp(status, obj)` #2940
- [x] `req.param()`
- [x] `res.redirect(url, status)` #2941
- [x] `res.send(body, status)`
- [x] `res.send(status)`
- [x] `res.send(status, body)` #2942
- [x] `res.sendfile`
- [x] `res.vary()` (i.e. no arguments) #2943

List of things to refactor (still provided by `express`):
- [ ] ~Better `res.cookie` and general cookie reading/setting (new `keygrip` and `cookies` modules; new `req.cookies` or such)~
- [ ] ~Move prototype properties to own repo #2432~
- [x] Move `Router` to it's own repo #2411

**Testing this release**

If you want to try out this release, you can install it with the following command:

``` bash
$ npm install expressjs/express#5.0
```

Owners/collaborators: please do not merge this PR :)
