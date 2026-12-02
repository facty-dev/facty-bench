## PR Checklist

- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [x] Tests for the changes have been added (for bug fixes / features)
- [ ] Docs have been added / updated (for bug fixes / features)

## PR Type

- [x] Bugfix
- [ ] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [ ] Build related changes
- [ ] CI related changes
- [ ] Other... Please describe:

## What is the current behavior?

Issue Number: N/A

On Express, when `StreamableFile` stream fails after first chunk is already out (read error, remote source drops), default error handler calls `res.end()`. With chunked encoding that writes terminating chunk, so client gets normal 200 and keeps truncated file like it was complete. With `length` set client gets fewer bytes than `Content-Length` and waits on keep-alive socket untill server times it out. Error is not logged either

```
express  GET /chunked      200 complete=true  got=11B after 5 ms
express  GET /with-length  200 complete=false got=11B after 6003 ms
fastify  GET /chunked      ECONNRESET after 2 ms
fastify  GET /with-length  ECONNRESET after 1 ms
```

`headersSent` branch came with #10882 for `ERR_HTTP_HEADERS_SENT` crash from #10681. Before 11.1.1 `pipeline()` at least logged error and cut `Content-Length` response right away, #15010 dropped pipeline and since then nothing is logged

## What is the new behavior?

When headers are already sent default handler logs error with file's logger and calls `res.destroy()`, so client sees broken transfer. Same thing Fastify does in `sendStream()`, and Express own finalhandler also destroys socket when error comes after headers

`StreamableHandlerResponse` gets optional `destroy()`. Response without it still gets `end()`, so 3rd party adapters keep working. Handlers from `setErrorHandler()` are not touched, and client disconnect still logs nothing since #17973 destroys source without error

New e2e in send-files (`file/fails/midway`) and unit spec fail on master and pass with fix

## Does this PR introduce a breaking change?

- [ ] Yes
- [x] No

Only changes what client sees after file already failed midway

## Other information

Streaming docs say response is ended in this case, I can send docs PR once this is in. Node adapter from #18063 would need `destroy` in its handler response wraper to get same behavior
