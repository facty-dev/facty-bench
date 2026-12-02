## PR Checklist
- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [x] Tests for the changes have been added (for bug fixes / features)
- [ ] Docs have been added / updated (for bug fixes / features)

## PR Type
```
- [x] Bugfix
- [ ] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [ ] Build related changes
- [ ] CI related changes
- [ ] Other... Please describe:
```

## What is the current behavior?

Issue Number: N/A

Fastify parses an urlencoded body with `fast-querystring`, which returns an object whose prototype has no prototype of its own, so its chain has no `toString` (noted in `packages/platform-fastify/adapters/fastify-adapter.ts`: `"fast-querystring" returns an object without a prototype`). Forwarding such a body with `client.emit()` or `client.send()` over the Kafka transport throws `TypeError: value.toString is not a function`, because `KafkaRequestSerializer.encode()` falls back to `value.toString()`. The other transports serialize the same value as JSON.

## What is the new behavior?

A value whose `toString` is not a function is serialized as JSON, as a value with the default `toString` already is. The body above is sent as `{"name":"Ada","age":"36"}`. Values with a `toString` of their own and values with `toJSON` are unchanged.

## Does this PR introduce a breaking change?
```
- [ ] Yes
- [x] No
```

## Other information

Adds one test next to the "complex object without .toString()" case; the object is built inline because `fast-querystring` is not a dependency of `@nestjs/microservices`. #18544 edits the same condition for bigint payloads; the two changes are independent, but it will need a small rebase.