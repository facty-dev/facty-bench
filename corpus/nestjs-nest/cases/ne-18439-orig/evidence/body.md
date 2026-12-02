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

`req.route` is undefined on Node adapter, Express sets it to route being run and `performance.md` lists it among Express APIs Node does not have
Code that groups requests by route rather than URL reads `req.route.path`, on Node it gets nothing and has to fall back to raw URL with ids inside
Getting template from `PATH_METADATA` with `Reflector` misses global prefix and versioning, so it is not same thing

## What is the new behavior?

`NodeRouter.route()` builds `{ path, methods }` once per registered route and sets it as `req.route` before handler runs, same shape Express `Route` has: `path` as registered (`/api/cats/:id`), `methods` with `get: true`, and every method for `@All()` since Express `app.all()` lists them all
Set per handler, so handler reached through `next()` from other route sees its own, middleware before any route sees `undefined` like on Express
Cost is one property write and one extra call per handler, route object is made at registration
`NodeRequest` declares `route?`
Unit test in `node-router.spec.ts` fails without change, `integration/http-adapters/e2e/request-route.spec.ts` checks Express and Node give same `req.route` under global prefix and for `@All()`

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

Property is new, routing itself does not change

## Other information

Docs follow up after merge to drop `req.route` from list of missing Express APIs in `performance.md`
