This is a tracking issue for release 4.18.

**Please keep feature requests in their own issues**

If you want to make a comment on a particular change, please make the comment in the "Files changed" tab so comments are not lost during a rebase.

List of changes for release:
- [x] Add "root" option to `res.download` #4834 #4855 
- [x] Allow `options` without `filename` in `res.download`
- [x] Deprecate non-integer status codes in `res.status` #4223
- [x] Fix behavior of non-number `maxAge` in `res.cookie` #3935 #3936
- [x] Fix handling very large stacks of sync middleware #4891 
- [x] Ignore `Object.prototype` values in settings through `app.set`/`app.get` #4802 #4803
- [x] Invoke default with same arguments as types in `res.format` #3587
- [x] Support Node.js 15.x #4767
- [x] Support Node.js 16.x #4767
- [x] Support Node.js 17.x
- [x] Support Node.js 18.x
- [x] Support proper 205 responses using `res.send` #4592 #4596
- [x] Use `http-errors` for `res.format` error
- [x] Upgrade `body-parser` to 1.20.0
- [x] Upgrade `cookie` to 0.5.0
- [x] Upgrade `depd` to 2.0.0 #4174
- [x] Upgrade `finalhandler` to 1.2.0
- [x] Upgrade `send` to 0.18.0
- [x] Upgrade `serve-static` to 1.15.0
- [x] Upgrade `statuses` to 2.0.1 #4336

**Testing this release**

If you want to try out this release, you can install it with the following commands:

``` bash
$ npm cache clean express
$ npm install expressjs/express#4.18
```

Owners/collaborators: please do not merge this PR :)