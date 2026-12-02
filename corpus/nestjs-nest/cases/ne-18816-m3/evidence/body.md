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

The Express side of #18458. With the Express adapter, `app.close()` waits about 6 s after the last request in flight is answered: that response still says `Connection: keep-alive`, so its connection goes idle instead of closing, and `server.close()` only closes the connections that are idle when it is called. The rest are waited for until `keepAliveTimeout` runs out (5 s by default, which Node extends by 1 s). Responses sent while the shutdown hooks run also tell the client to reuse a connection that is about to be closed.

Node's own clients keep connections alive by default since Node 19 (`http.globalAgent` and `fetch`), so a Nest service called by another Node service runs into this whenever it is stopped, e.g. on every deploy. An app that raises `keepAliveTimeout` (usually above a load balancer's idle timeout) waits that long instead.

Repro: keep-alive agent, a request to a route that takes 500 ms, `app.close()` while it runs. `app.close()` takes about 6.4 s on `master`, over HTTP and HTTPS alike.

## What is the new behavior?

Same change as #18458 for the Node adapter: once `beforeClose()` or `close()` ran, the adapter marks its HTTP server, and responses written from then on set `shouldKeepAlive = false` in `writeHead()`, so they go out with `Connection: close` and the connection of a request in flight closes with its response. In the repro, `app.close()` goes from about 6.4 s to about 0.4 s (the rest of the 500 ms request). Requests in flight still finish, unlike with `forceCloseConnections`.

Express has no response class of Nest's own, so `writeHead()` is wrapped on the app's `response` object, the prototype Express gives to every response of that app (mounted sub-apps inherit from it). Other Express apps in the process are not affected. Middleware that wraps `res.writeHead` for each request (`on-headers`, used by `compression` and `morgan`) calls through to it: with such a wrapper the repro also closes in about 0.4 s. As in the Node adapter, the server is reached through `res.socket.server`, so nothing is stored per request.

Not with `return503OnClosing`, also as in #18458: there, requests that reuse a connection during shutdown are meant to get the 503 (e2e `should return 503 for NEW queued requests on existing connections during shutdown`), so that option behaves as before.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Tests, mirroring the ones from #18458:
- `express-adapter.spec.ts`: `should close the connection of a response sent once shutting down` and `should close once the requests in flight are answered, without waiting for their connections to time out` (with `keepAliveTimeout` at 60 s).
- `integration/graceful-shutdown/e2e/express.spec.ts`: `should close the kept-alive connection of a request in flight once it is answered`.

All three fail on `master` (the response says `keep-alive`) and pass with this change. With it, all 248 tests in `packages/platform-express` pass, as do the graceful-shutdown e2e specs for Express, Node and Fastify and the other Express-based integration suites I ran (hooks, http-adapters, nest-application, hello-world, send-files, cors, request scope). `oxlint` reports nothing, `prettier` is clean, and `tsc` reports no errors for the adapter.

The Fastify adapter behaves the same way; I kept this PR to Express.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
