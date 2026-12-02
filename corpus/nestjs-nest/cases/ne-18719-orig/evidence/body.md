## PR Checklist
Please check if your PR fulfills the following requirements:

- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [x] Tests for the changes have been added (for bug fixes / features)
- [ ] Docs have been added / updated (for bug fixes / features)


## PR Type
What kind of change does this PR introduce?

<!-- Please check the one that applies to this PR using "x". -->
- [x] Bugfix
- [ ] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [ ] Build related changes
- [ ] CI related changes
- [ ] Other... Please describe:

## What is the current behavior?

A follow-up to #18681, which made the Fastify adapter's `redirect()` handle the raw response that Nest middleware, and the exception filters of its errors, receive. `render()` still calls `response.view()` on that response and throws `response.view is not a function`. With an async filter the rejection is unhandled and the process exits.

A middleware that throws `UnauthorizedException`, with a global filter that calls `httpAdapter.status(res, 401)` and then `httpAdapter.render(res, 'denied', { message })` (`@fastify/view` with ejs on Fastify, built from master `5b951172d`):

| Adapter | Error thrown in the handler | Error thrown in a middleware |
| --- | --- | --- |
| Express | 401, the rendered page | 401, the rendered page |
| Node | 401, the rendered page | 401, the rendered page |
| Fastify | 401, the rendered page | `TypeError: response.view is not a function` |

Issue Number: N/A


## What is the new behavior?

For a raw response, `render()` builds the reply with `createReplyForRawResponse()`, as `reply()` and `redirect()` already do, and calls `@fastify/view`'s own `view` reply decorator on it. That reply is built from Fastify's base `Reply` class, so it doesn't have the decorator itself; the decorator is read from the instance's Reply class (`instance[kReply].prototype`). The plugin still renders the page, sets the Content-Type with its configured charset, and sends a rendering error to the error handler. `@fastify/view` reads `request.routeOptions.url`, so the synthetic request gets an empty `routeOptions` for this call only. A raw response has no route, so `@fastify/view` sees no route URL. `createReplyForRawResponse()` itself is unchanged, and a normal reply is handled as before.

The middleware case above now answers 401 with the rendered page on Fastify as well. I also checked it with handlebars and `charset: 'iso-8859-1'`, which gives `text/html; charset=iso-8859-1` in both cases.

Tests: rendering on a raw response, a rendering error reaching the error handler, rendering on a reply, and the real `@fastify/view` (its handlebars renderer, which reads `routeOptions`) with a custom charset. The three raw-response tests fail without the fix. Build, `lint:ci`, the unit suite (7,631 tests) and the 507 `platform-fastify` tests pass on Node 24.

## Does this PR introduce a breaking change?

- [ ] Yes
- [x] No


## Other information

The `view` name is fixed here, just as it is on the existing reply path (`response.view(...)`), so a custom `propertyName` isn't supported on either path. As with `reply()` and `redirect()` on a raw response, the route's `onSend` hooks don't run, because there is no route.
