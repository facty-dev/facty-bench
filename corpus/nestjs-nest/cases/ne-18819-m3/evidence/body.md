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

The Fastify side of #18458 (Node) and #18816 (Express), which says "The Fastify adapter behaves the same way". With the Fastify adapter, the reply to a request still in flight when `app.close()` runs goes out with `Connection: keep-alive`. Its connection then goes idle, and closing the server waits for it until `keepAliveTimeout` runs out, which Fastify sets to 72 s by default. Replies sent while the shutdown hooks run also tell the client to reuse a connection that is about to close. Fastify only adds `Connection: close` itself for requests that arrive after its own `close()` has started.

Repro, the same as in #18816: a keep-alive agent, a route that takes 500 ms, and `app.close()` while it runs. On `master`, `app.close()` does not finish until the client drops the connection (more than 8 s in my run, with `keepAliveTimeout` raised to 60 s). Fastify's default `keepAliveTimeout` of 72 s is longer than a typical 30 s termination grace period on a deploy. The Express and Node adapters finish in about 0.4 s.

## What is the new behavior?

Once `beforeClose()` or `close()` has run, HTTP/1 replies sent through Fastify go out with `Connection: close`, so the connection of a request in flight closes with its reply. This is the same condition as #18458 and #18816. In the repro, `app.close()` now takes about 0.4 s (the rest of the 500 ms request), and a request sent while an `onModuleDestroy()` hook runs gets `Connection: close` too. Requests in flight still finish, unlike with `forceCloseConnections`.

Fastify runs its `onSend` hooks before it writes a reply's headers, so the adapter adds one `onSend` hook that sets `shouldKeepAlive = false` on the raw response while shutting down, as the Node and Express adapters do in `writeHead()`. The replies the adapter builds around raw responses (`createReplyForRawResponse()`, used for Nest middleware and the exception filters of its errors) have a route context of their own with no hooks, so the same function goes into their `onSend` list too. When not shutting down, it only checks two fields.

As in #18458 and #18816, this does not apply with `return503OnClosing`. There, requests that reuse a connection during shutdown are meant to get the 503 (e2e `should return 503 for NEW queued requests on existing connections during shutdown`), so that option behaves as before.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Tests, mirroring the ones from #18458 and #18816:
- `fastify-adapter.spec.ts`: `should close the connection of a reply sent once shutting down`, `should close the connection of a raw response replied to once shutting down` and `should close once the requests in flight are answered, without waiting for their connections to time out` (with `keepAliveTimeout` at 60 s).
- `integration/graceful-shutdown/e2e/fastify.spec.ts`: `should close the kept-alive connection of a request in flight once it is answered`.

All four fail on `master` (the reply says `keep-alive`) and pass with this change. The existing e2e `should return 503 for NEW queued requests on existing connections during shutdown` covers the `return503OnClosing` exception: without it, the queued request gets `ECONNREFUSED`. With the change, all 7,586 unit tests pass on Node 24, and so do the graceful-shutdown e2e specs for Fastify, Node and Express. `npm run build` and `npm run lint:ci` are clean.

On the cost of a hook on every reply: on a plain Fastify 5 server over kept-alive HTTP (client in the same process, 5 rounds of 20,000 requests), the same hook made no difference beyond the noise: 54,039 against 53,808 req/s at the median, with rounds between −3.5% and +1.6%.

Replies written straight to the raw response, such as a hijacked reply or Nest middleware ending `res` itself, skip `onSend`, so they keep the current behaviour. A handler that sets its own `Connection` header keeps it (Node lets an explicit `Connection: keep-alive` win over `shouldKeepAlive`), as on the Node and Express adapters. HTTP/2 has no `Connection` header, so nothing changes there.

The branch is based on `022c6dfef` and merges cleanly with `master`.
