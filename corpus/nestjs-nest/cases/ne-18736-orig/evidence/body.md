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

`NestFastifyApplication` declares `listen(port, address, backlog, callback?)`, but `FastifyAdapter.listen()` takes the second argument after the port as the callback. The core appends its own callback last, so this call:

```ts
await app.listen(3000, '0.0.0.0', 511);
```

reaches the adapter as `listen(3000, '0.0.0.0', 511, callback)`, and fastify receives `511` as its callback:

- the backlog is dropped and the core's callback never runs, so the `app.listen()` promise never settles;
- once the server is bound, fastify calls `511(null, address)` from the `listening` event:

```
TypeError: cb is not a function
    at listenOptions.cb (node_modules/fastify/lib/server.js:96:9)
    at Server.wrap (node_modules/fastify/lib/server.js:242:21)
```

It is an uncaught exception, so the process exits. The Express adapter passes the same arguments to `http.Server#listen()`, which accepts them.

Issue Number: N/A


## What is the new behavior?

The adapter takes the callback from the last argument, where the core always puts it (as `HttpServer.listen()` documents), and passes a numeric backlog that follows the host on to fastify: `{ port: 3000, host: '0.0.0.0', backlog: 511 }`. Calls without a backlog get the same options and callback as before. The adapter also declares the overload, as `NestFastifyApplication` does.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Tests:

- `packages/platform-fastify/test/adapters/fastify-adapter.spec.ts`, in `describe('listen')`: the callback after the host (passes on `master` too, kept as a guard), the backlog with a callback, and the backlog without one. The last two fail on `master`: fastify gets `511` as its callback and no `backlog`.
- `integration/nest-application/listen/e2e/fastify.spec.ts`: `app.listen(3000, '127.0.0.1', 511)` resolves with the HTTP server. On `master` it times out, and Vitest reports the uncaught `TypeError` above.

With the change, all 512 tests in `packages/platform-fastify` pass (24 files), and so do the Fastify specs of the listen, get-url, graceful-shutdown and hello-world integration suites, except `should reject if there is an invalid host`, which fails on my Windows laptop for the Express, Fastify and Node adapters alike (`ENOTFOUND` instead of `EADDRNOTAVAIL`), with or without the change. A probe I did not commit checked that the backlog reaches `net.Server#listen()` as `{ port: 3001, host: '127.0.0.1', backlog: 511 }`. `oxlint` reports nothing on the three files, and `tsc` reports no errors for `fastify-adapter.ts`.

Same family as #18053, #18059 and #18226.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
