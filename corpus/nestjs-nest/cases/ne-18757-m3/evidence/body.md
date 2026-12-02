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

A `StreamableFile` whose stream was destroyed without an error before `reply()` runs never gets a response on the `NodeAdapter` and the `ExpressAdapter`. One way to get there is `fs.ReadStream#close()` while an interceptor awaits.

`reply()` only checks `stream.errored`, which stays `null` in this case. So it sets the headers and pipes a stream that will never emit `data`, `end` or `error`. The HEAD branch waits for `readable` or `end`, which don't come either. The client waits until it gives up.

```ts
@Get('file')
async file() {
  const stream = createReadStream(path);
  stream.close();
  await new Promise(resolve => setTimeout(resolve, 10));
  return new StreamableFile(stream);
}
```

| | GET | HEAD |
|---|---|---|
| NodeAdapter | no response | no response |
| ExpressAdapter | no response | no response |
| FastifyAdapter | 500 | 200 |

`res.send(stream)` on the `NodeAdapter` already answers a destroyed stream with a 500 since #18702. The `StreamableFile` path in `reply()` didn't get the same check.

Issue Number: N/A


## What is the new behavior?

`reply()` hands a stream that was destroyed before it ended to the `StreamableFile` error handler, with a premature close error (`ERR_STREAM_PREMATURE_CLOSE`). That's the same path a stream that failed already takes, so a custom handler set with `setErrorHandler()` decides the answer. The default handler sends a 400, as it does for a failed stream. A stream that has already ended is sent as before.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

The new tests time out on master and pass with this change. The Fastify adapter isn't touched here, since #18411 already covers its streamable file errors.
