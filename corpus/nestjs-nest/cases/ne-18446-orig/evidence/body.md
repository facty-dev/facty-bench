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

#18392 leaves out nil values after request only on request stream calls. Unary and response stream calls still pass them to grpc-js as is, and it does not skip them:
- `service.find(data, undefined, { deadline })` errors with `Incorrect arguments passed`
- `service.find(data, undefined)` errors with `Cannot read properties of undefined (reading 'interceptors')`, grpc-js takes `undefined` as call options
- `service.list(data, undefined, { deadline })` on response stream drops deadline silently

Metadata is optinal in client method signature, so `undefined` there is normal call, for example when caller passes metadata only sometimes

## What is the new behavior?

Unary and response stream calls pass request as is and filter rest with same `getArgumentsAfterRequest()` as request streams, so nil metadata is skipped and call options reach grpc-js. Calls without nil values get same arguments as before
Test in `client-grpc.spec.ts` next to #18392 ones

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

Only calls that failed or lost their options change

## Other information

Follow up to #18392
