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

On Node adapter `app.close()` waits about 6 s after last request in flight is answered: its response still says `Connection: keep-alive`, so the connection goes idle instead of closing, and `server.close()` closes only connections that are idle at the moment it is called, rest waits for `keepAliveTimeout` (5 s, plus 1 s Node adds). Client is also told to reuse a connection that is about to be closed. Same for responses sent while shutdown hooks run

Repro: keep-alive agent, route that takes 300 ms, `app.close()` while it runs: close takes 6.1-6.2 s (Express same). `graceful-shutdown/e2e/node.spec.ts` works around it by sending `Connection: close` from client "to speed up server shutdown"

## What is the new behavior?

Once `beforeClose()` or `close()` ran, adapter marks its server and `NodeResponse.writeHead()` sets `shouldKeepAlive = false` for responses written from then on, so they go out with `Connection: close` and connection of a request in flight closes with its response. `app.close()` resolves right after it: same repro from ~6.1 s to 120-130 ms. In-flight requests still finish, unlike `forceCloseConnections`

Server is reached through `res.socket.server` like `ROUTE_ERROR_HANDLER`, nothing stored per request. `writeHead()` is where every response passes (`end()`, `write()` and pipes call it through `_implicitHeader()`), so in-flight responses are covered without tracking them

Not with `return503OnClosing`: there requests that reuse a connection during shutdown are meant to get the 503 (e2e "should return 503 for NEW queued requests on existing connections"), with closed connection they would get ECONNREFUSED after `server.close()`, so that option behaves as before

Unit tests in `node-adapter.spec.ts` (response during shutdown hooks, request in flight with `keepAliveTimeout` 60 s) and e2e case in `graceful-shutdown/e2e/node.spec.ts` fail without the change

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

Only responses written after shutdown started change, they close their connection

## Other information

HTTP/2 responses of #18380 are a diferent class and not touched

Cost is one property lookup per response. `new NodeResponse()` + `writeHead()` micro bench, interleaved in one process: 220-224 ns on master, 225-228 ns with this change, next to ~26 µs CPU per hello world request through Nest
