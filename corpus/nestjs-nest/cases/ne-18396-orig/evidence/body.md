## PR Checklist
Please check if your PR fulfills the following requirements:

- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [x] Tests for the changes have been added (for bug fixes / features)
- [ ] Docs have been added / updated (for bug fixes / features)

## PR Type
What kind of change does this PR introduce?

- [ ] Bugfix
- [x] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [ ] Build related changes
- [ ] CI related changes
- [ ] Other... Please describe:

## What is the current behavior?

Issue Number: N/A

`NestNodeApplication` has no `setLocal()` while `NestExpressApplication` has it
MVC docs use it for hbs layout (`app.setLocal('layout', 'layouts/app')`) on same page as hint that same calls work with `NodeAdapter`, hint names only `res.render()` as missing
With `NestNodeApplication` type this is compile error, on plain `INestApplication` app crashes at bootstrap with `TypeError: app.setLocal is not a function`, so MVC app ported from Express does not start
Only way to get application wide value into views on Node is object form `setViewEngine({ engine, defaultContext })`, string form `setViewEngine('hbs')` from docs has nowhere to put it

## What is the new behavior?

`NodeAdapter.setLocal(key, value)` stores value in `ViewRenderer`, `render()` merges `{ ...defaultContext, ...locals, ...data }` so `res.locals` and handler data win over it, same order Express uses for `app.locals`
Seperate `locals` object, `setViewEngine()` does not reset it, so call before engine setup works like in docs, method returns `this` for chaining
Values only reach templates rendered with `@Render()`, `req.app.locals` stays unsupported on Node since `req.app` there is frozen settings stub with just `get()`
Unit test in `node-adapter.spec.ts` and shared Express/Node cases in `integration/http-adapters/e2e/views.spec.ts` (value in every view, `res.locals` wins over it) fail without the change

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

Method is new, without `setLocal()` call `render()` passes same object to engine as before

## Other information

Production cache keeps only compiled render function, data is passed per call, so `setLocal()` after first render takes efect too
MVC docs already show `app.setLocal()` in layout section, so no docs change here, list of `NestNodeApplication` methods in performance.md can get `setLocal()` in docs follow up
