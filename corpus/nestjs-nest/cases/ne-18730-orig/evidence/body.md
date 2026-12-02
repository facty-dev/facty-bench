
## PR Checklist
Please check if your PR fulfills the following requirements:

- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [x] Tests for the changes have been added (for bug fixes / features)
- [ ] Docs have been added / updated (for bug fixes / features)


## PR Type
What kind of change does this PR introduce?

<!-- Please check the one that applies to this PR using "x". -->
- [ ] Bugfix
- [ ] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [ ] Build related changes
- [ ] CI related changes
- [x] Other... Please describe: performance

## What is the current behavior?
<!-- Please describe the current behavior that you are modifying, or link to a relevant issue. -->

Issue Number: N/A

For a request that matches no route, the not-found handler throws a `NotFoundException` ([routes-resolver.ts#L160](https://github.com/nestjs/nest/blob/5b951172d0/packages/core/router/routes-resolver.ts#L160)) and V8 captures a stack trace for it. The frames are all Nest and adapter internals, and nothing reads them, since the built-in filters don't log HttpExceptions. With 10 frames to capture, creating the exception takes ~6 µs, against ~0.2 µs without a stack.

A public app gets these all the time (scanners, bots, `favicon.ico` on an API).

## What is the new behavior?

The 404 is created with `Error.stackTraceLimit` set to 0, and the limit is restored right after. Node sets it to 0 the same way around some of its own error constructors, behind the same check (`isErrorStackTraceLimitWritable()` in `lib/internal/errors.js`). When `Error.stackTraceLimit` is read-only, it's left alone and the exception gets a stack as before.

Both places in core that throw this 404 use it: the not-found handler, and the host filter when the adapter can't pass a request for another host on ([router-explorer.ts#L432](https://github.com/nestjs/nest/blob/5b951172d0/packages/core/router/router-explorer.ts#L432)). Exceptions thrown by user code keep their stack.

Server CPU time per 404, from `process.cpuUsage()` of the server over each run, autocannon with 100 connections in its own process. "before" is the same build with the helper bypassed, so the exception is created as on master. 6 rounds, before and after alternating, median, M5, Node 24.16:

| | before | after |
|---|---|---|
| Express | 21.9 µs | 15.5 µs |
| Fastify | 18.4 µs | 13.2 µs |
| Node | 17.5 µs | 12.6 µs |

After was lower in 6/6 rounds on each adapter. That's 39-44% more 404s per second, but only because the app has no middleware. `GET /hello`, which doesn't go through this code, stayed within noise (17.7 / 16.9, 12.4 / 12.3 and 12.4 / 12.4 µs).

Added tests for the helper (including a read-only `Error.stackTraceLimit`) and a check on the stack of both 404s.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

<!-- If this PR contains a breaking change, please describe the impact and migration path for existing applications below. -->


## Other information

The `stack` of this 404 is now only its first line (`NotFoundException: Cannot GET /missing`). A custom filter or logger that prints `exception.stack` for it gets that line instead of the internal frames.
