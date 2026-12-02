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

Issue Number: #18782

A `@MessagePattern()` handler that returns a Mongoose document answers over Kafka with the `toString()` text of the document, `{ name: 'Ada', ... _id: new ObjectId('...') }`. That text is not JSON, so the client receives a string instead of an object. The same happens for a document passed to `send()` or `emit()`.

`KafkaRequestSerializer.encode()` uses `JSON.stringify` only for a plain object, an array or an object without a `toString()` of its own. A Mongoose document has its own `toString()`, so it is sent as that text and its `toJSON()` is never called. TCP, NATS and MQTT send `JSON.stringify` of the packet, which calls `toJSON()`, so the same handler gives an object over those transports. A document nested in a plain object (`{ user }`) is already sent as JSON over Kafka.

I reproduced it on master (50e2c1928) with a real broker (Kafka 3.9, KRaft) and a real `ServerKafka` and `ClientKafka`: a document returned by a handler, sent with `send()`, sent with `emit()` and sent as the `value` of a `{ key, value }` message all arrived as a string.

## What is the new behavior?

A value whose `toJSON()` returns an object or an array is sent as that JSON, as on the other transports. `toJSON()` is called once, with `''` as the key, as `JSON.stringify` calls it. A `toJSON()` that returns a primitive (a `Date`, an `ObjectId`) keeps the `toString()` text, and so does a class with only a `toString()`. Plain objects, arrays, strings, numbers and Buffers do not reach the new branch.

Checked with:

- 9 new specs in `kafka-request.serializer.spec.ts`. Without the change, the 6 that expect JSON fail. The other 3 (a `Date`, a `toJSON()` that returns a string or `null`) pin today's behavior.
- The tests of `packages/microservices` (2007) and the whole unit suite (7698) pass, and so do `tsc -b packages`, oxlint and Prettier.
- Mongoose 9.12.2 documents, single nested and array subdocuments, populated documents, and schemas with `toJSON` options (virtuals, transform, getters): the value sent equals `JSON.stringify(doc)`. An `ObjectId`, a `Date`, a `MongooseArray`, a Mongoose `Map`, a Buffer and a BigInt are sent as before.
- The broker setup above: the four cases arrive as objects. A plain object, a string, a number, a `Date` and an `ObjectId` arrive as before.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

<!-- If this PR contains a breaking change, please describe the impact and migration path for existing applications below. -->

One case changes on purpose: a value with a `toString()` of its own and a `toJSON()` that returns an object is sent as JSON instead of text. `encode()` also runs for message keys, so this applies to such a key too. Besides documents, this covers a top-level bson `Decimal128` or `Timestamp` (`{"$numberDecimal":"12.34"}` rather than `12.34`), as the other transports send them. As there, `JSON.stringify` throws if the object from `toJSON()` holds a `BigInt` or a cycle.

## Other information

The approach is the one suggested in the issue.

I did not add an integration spec, as the Kafka ones are skipped in CI. The Kafka docs say values are stringified "by using `JSON.stringify()` or the `toString()` prototype method" (`content/microservices/kafka.md`), which may need a word about `toJSON()`.
