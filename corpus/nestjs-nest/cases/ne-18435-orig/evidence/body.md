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

`NestNodeApplication` has no `inject()`, `NestFastifyApplication` has it through light-my-request
So app moved from `FastifyAdapter` to `NodeAdapter` has to rewrite every `app.inject()` test to supertest on real socket, and code that calls own routes in process with `inject()` has nothing to switch to
Passing router to light-my-request by hand does not work either: router gives foreign request and response `NodeRequest`/`NodeResponse` prototypes, which drops `write()`/`end()` light-my-request keeps on its response prototype, so response comes back with empty body

## What is the new behavior?

`NodeAdapter.inject()` with same overloads as Fastify one, `inject(opts)` returns promise and `inject()` returns chain, also typed on `NestNodeApplication`
Dispatch puts own methods of light-my-request request and response on top of adapter request class and `NodeResponse` (prototype cached per class), so Express style helpers, `trustProxy` and `querystringParser` options and light-my-request stream overrides all work. Then request goes through `handleRequest()` like from server listner, so request hooks, middleware and filters run same way
`req.socket.server` points to adapter http server, so `res.sendFile()` errors reach Nest error handlers like on real socket
Only `app.init()` is needed, no `listen()`
`light-my-request` 6.8.0 added to platform-node deps, same pin as platform-fastify
`integration/http-adapters/e2e/inject.spec.ts` runs same cases on Fastify and Node (params, query, headers, JSON body, streamed body, exception, 404, chain API) plus Node only cases without listening (sendFile, range, sendFile error). Without prototype step 8 of them fail with empty body

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

Method is new, path from server listener is untouched

## Other information

Docs PR: nestjs/docs.nestjs.com#3739 (`inject()` in `NestNodeApplication` methods in `performance.md`, plus Node hint in `unit-testing.md`)

