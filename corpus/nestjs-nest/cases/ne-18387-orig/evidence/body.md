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

Middleware written for Express often wraps `res.send()` or `res.json()` to log the body or put it in an envelope, and on `ExpressAdapter` it sees every reply since `reply()` goes through `response.json()` / `response.send()`
On `NodeAdapter` same middleware sees nothing: `reply()` serializes and writes with `writeBody()` straight to the socket, `render()` does the same, `NodeResponse.json()` calls `endWithBody()` directly and the `StreamableFile` error handler writes its 400 with `response.end()`
So after switching adapter the wrapper only fires for direct `res.send()` calls from user code, body logs and envelopes silently dissapear
Repro: `NestMiddleware` doing `const send = res.send; res.send = function (b) { log(b); return send.call(this, b) }` applied with `forRoutes()`, controller returns `{ hello: 'world' }`, on Express the log gets the body and on Node it stays empty, same for void handler with `@HttpCode(204)` where Express calls `send(undefined)`

## What is the new behavior?

`reply()` checks `response.send !== NodeResponse.prototype.send || response.json !== NodeResponse.prototype.json` and if a middleware replaced one of them replies through `response.json(body)` for objects and `response.send(String(body))` otherwise, like `ExpressAdapter.reply()` does
Empty reply (`isNil(body)`) goes through `response.send()` when `res.send` is wrapped so the wrapper gets `undefined` as on Express, `render()` sends HTML through `response.send(html)`, `NodeResponse.json()` hands serialized text to `this.send()` when it is wrapped, and the `StreamableFile` 400 shim calls `response.send(body)` instead of `end()`
Without wrappers nothing changes, its two prototype comparisons on the hot path and the single `writeHead()` fast path stays as it was
Buffers and typed arrays still go out as binary, `reply()` passes them to `send()` as is
Unit tests in `node-adapter.spec.ts` and `node-request.spec.ts` (object, string, number, reshaped body with its content length, empty 200 and 204, `StreamableFile` 400, `render()`) and shared Express/Node case in `integration/http-adapters` fail without the change

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

Express and Fastify untouched, on Node the new branch only runs when `res.send` or `res.json` is no longer the prototype one, so apps without such middleware get byte for byte same response

## Other information

`performance.md` lists `res.send()` / `res.json()` among supported methods and says most code written for Express adapter works unchanged, this makes that hold for wrappers too
Existing unit test with fake `{ statusCode, end }` response got `send: NodeResponse.prototype.send` so the `isNil` branch can compare it, assertions are unchanged
