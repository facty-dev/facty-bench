## PR Checklist
Please check if your PR fulfills the following requirements:

- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [x] Tests for the changes have been added (for bug fixes / features)
- [ ] Docs have been added / updated (for bug fixes / features)

## PR Type
What kind of change does this PR introduce?

- [x] Bugfix
- [ ] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [ ] Build related changes
- [ ] CI related changes
- [ ] Other... Please describe:

## What is the current behavior?

Issue Number: N/A

On `NodeAdapter` `req.res` is `undefined`, Express sets it in `app.handle()` so code that only holds the request (request-scoped provider with `@Inject(REQUEST)`, GraphQL context `ctx.req`) breaks after switching adapter
Request-scoped service doing `this.request.res.setHeader('x-from-provider', 'yes')` gives 200 with the header on Express and 500 on Node
With a check like `if (req.res)` there is no error at all, cookie or header is just never set
`NodeRouter.handle()` only swaps prototypes of req and res, Node sets `res.req` itself but nothing links request back to response

## What is the new behavior?

`handle()` sets `req.res = res` before dispatch like Express `app.handle()` does, `NodeRequest` declares `res: NodeResponse` for types

Unit test in `node-router.spec.ts` and shared Express/Node case in `integration/http-adapters` (request-scoped provider sets header through `req.res`) fail without the change

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

Express and Fastify are untouched, on Node it only adds propery that Express always sets

## Other information

Inside `setOnRequestHook` `req.res` stays undefined on Node since hook runs before `handle()`, it gets `res` as arguement anyway
Docs say `NodeAdapter` becomes default in v13, so apps will hit this without opting in
