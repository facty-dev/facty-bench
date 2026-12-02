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

`@GrpcStreamMethod()` replaces the decorated method with an anonymous wrapper (it drains the buffer of the incoming stream after the call), so the function that `context.getHandler()` returns for a gRPC streaming handler has an empty `name`. `@GrpcMethod()` handlers keep theirs.

With a global interceptor that logs `` `${context.getClass().name}.${context.getHandler().name}` ``, calling `Sum` and then `SumStream` on the `GrpcController` of `integration/microservices` logs:

```
GrpcController.sum
GrpcController.
```

Logging, metrics or tracing interceptors that name a call after its handler get an empty name for every streaming method.

Issue Number: N/A


## What is the new behavior?

The wrapper gets the name of the method it wraps, so the second line above is `GrpcController.sumStream`. Nothing else about the wrapper changes, and the metadata it copies from the method is the same.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Test: `should keep the name of the decorated method` in `packages/microservices/test/decorators/message-pattern.decorator.spec.ts` fails on `master` (`expected '' to be 'test'`) and passes with the change. It also checks a method decorated with an explicit service and RPC name (`test3`), which keeps its own name.

With the change, all 1,999 tests in `packages/microservices` pass (73 files), and so do the six gRPC integration specs in `integration/microservices/e2e` (30 tests). The two log lines above come from a probe I did not commit: a global interceptor on that gRPC app, run on `master` and with the change. `oxlint` reports nothing on the two files, and `tsc` reports no errors for the decorator file.

Same kind of fix as #18568, which keeps the name of route handlers.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
