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
<!-- Please describe the current behavior that you are modifying, or link to a relevant issue. -->

Issue Number: N/A

When a client sends a malformed multipart part whose headers lack a terminating blank line and disconnects, `@fastify/busboy` never finishes parsing and `@fastify/multipart` leaves `req.parts()` pending.

`processMultipart()` handles this via `rejectWhenDisconnected(req.raw)` and `Promise.race(...)`, but `processStream()` (used by `FileStreamInterceptor`) awaits `iterator.next()` without watching connection close. As a result, `FileStreamInterceptor.intercept()` hangs indefinitely after the client disconnects instead of rejecting with `BadRequestException('Multipart: Unexpected end of form')`.

## What is the new behavior?
- Watch `req.raw` with `rejectWhenDisconnected(req.raw)` inside `processStream()`, race each `iterator.next()` call against `disconnection.disconnected` while searching for the file part, and call `disconnection.stop()` in a `finally` block so `'close'` listeners are always cleaned up when the stream is handed over, when no matching file is found, or on error.
- Add unit tests in `packages/platform-fastify/test/multipart/interceptors/file-stream.interceptor.spec.ts` covering client disconnection while a form stalls and listener cleanup across handoff and non-file forms.
- Add a Fastify integration test in `integration/file-upload/e2e/fastify.spec.ts` verifying streamed uploads fail with `Multipart: Unexpected end of form` when the client disconnects before a part header ends.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

<!-- If this PR contains a breaking change, please describe the impact and migration path for existing applications below. -->


## Other information
