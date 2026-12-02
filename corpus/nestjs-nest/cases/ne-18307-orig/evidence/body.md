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

Follow up to #18063 - shadow point from my review there, fix is in core so it waited for merge

Core drops `shadow` from `routeConflictPolicy` when `isRouteOrderSensitive()` is false, since those adapters pick most specific route. But node adapter keeps routes that differ only by param names in one record and runs them in registraton order:

```ts
@Controller('accounts')
export class AccountsController {
  @Get(':id')
  byId() {}

  @Get(':username')
  byUsername() {} // never reached
}
```

With `routeConflictPolicy: { shadow: 'error' }` node app boots and nothing warns. Same app on express throws `RouteConflictException`, fastify fails at registration with its own `Method 'GET' already declared` error


## What is the new behavior?

On adapters that are not order-sensitive shadow policy applies again, but only to shadows between routes of same shape - path-to-regexp tokens are same once param and wildcard names are ignored. Other shadows stay dropped as those adapters resolve them by specificity, so `/users/me` next to `/users/:id` still boots with `shadow: 'error'`

On node `error` now throws `RouteConflictException` and `warn` logs one warning. On fastify `error` throws `RouteConflictException` before registration instead of fastify error

New unit cases for `pathsHaveSameShape()` and same-shape fixture in route-conflict integration for node and fastify, they fail on master and pass with fix


## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Node app with `shadow: 'error'` and such pair of routes now fails at startup, as same app on express does
