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

`getOptionsProp(options, prop, defaultValue)` in `Server` and `ClientProxy` returns the default only when the property is missing (`prop in obj`). An option present but set to `undefined`, as options built from configuration often are, gets `undefined` in place of the default. For example, `new ClientKafka({ client, consumer: undefined })` throws `Cannot read properties of undefined (reading 'groupId')`, RMQ `noAck: undefined` consumes with manual acks in place of the default `true`, and Redis `retryDelay: undefined` stops reconnecting. See the issue for the full list.

Issue Number: #18768


## What is the new behavior?

`getOptionsProp()` returns the default when the value is `undefined`, whether the property is missing or set to `undefined`. Other values (`null`, `0`, `''`, `false`) are returned as given, as before.

## Does this PR introduce a breaking change?

- [ ] Yes
- [x] No


## Other information

One RMQ test expected a fanout server with `exchange: undefined` to consume its queue directly, unlike a server without `exchange`, which binds its queue to an exchange named after it. A client with `exchange: undefined` publishes to an `undefined` exchange, though, so those two never met. Now both sides use the exchange named after the queue, as when `exchange` is left out, and the test case moved to that group.
