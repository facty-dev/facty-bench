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

When Kafka message handler returns stream that emits and completes after its reply was already produced, requester gets extra `null` at the end

```ts
@MessagePattern('stream')
stream() {
  return concat(of('first'), timer(500).pipe(ignoreElements()));
}

// requester
await lastValueFrom(client.send('stream', {}).pipe(toArray())); // ['first', null]
await lastValueFrom(client.send('stream', {})); // null
```

Once reply queue is drained, `Server#send` sends completion as packet of its own (`{ isDisposed: true }`). On other transports packet is JSON envelope, `response` is just absent there and `createObserver()` completes. Kafka puts response into record value and everything else into headers, and record cant leave value out, so completion goes out as `value: null` with `kafka_nest-is-disposed` header. `KafkaResponseDeserializer` returns that null as `response`, and since 443c8ea51 `createObserver()` emits every response that is not `undefined`, so null reaches requester

Same result against real broker (apache/kafka 3.9), handler above gives `['first', null]` on master

## What is the new behavior?

`ServerKafka` sets new `kafka_nest-no-response` header (`KafkaHeaders.NEST_NO_RESPONSE`) on disposed record without response, and `KafkaResponseDeserializer` returns no `response` for such record, so requester just completes. Same handler gives `['first']` and `lastValueFrom()` resolves to `'first'`

Client alone has no way to fix it: on master this completion is byte for byte same record as last `null` of `of('first', null)`, so server has to tell them apart

Records that carry response stay as they are, so `null` returned by handler or emitted as last value still reaches requester as `null`. Requester of handler that returns nothing still gets `null` too. Stream that completes without emitting also keeps `null` reply like before (`defaultIfEmpty(undefined)` on reply stream). Other transports complete it without value, but changing that here looked out of scope

Added specs for server (completion after produced reply gets header, reply of empty or void handler does not) and for deserializer. Header ones fail on master, empty and void ones pin current reply. Whole microservices suite is green

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

<!-- If this PR contains a breaking change, please describe the impact and migration path for existing applications below. -->

Header is additive. Older clients ignore it and keep getting trailing null, older servers do not send it, so mixed versions work like today (checked all four server/client combos against broker). Only new server with new client changes, and only by dropping that null

## Other information

If empty stream should complete without value like on TCP, it is one line to drop in `handleMessage`
