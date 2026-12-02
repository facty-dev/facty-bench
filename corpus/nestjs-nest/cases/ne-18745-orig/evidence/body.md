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

Gateways that share a socket.io server each report every disconnect to the same stream, and `subscribeDisconnectEvent()` dropped the repeats with `distinctUntilChanged`, which only compares a client with the one reported last. socket.io emits `disconnect` synchronously, so when a `handleDisconnect` hook disconnects other clients (e.g. the host of a room leaves and the guests are kicked), their reports come in between the reports of the first client, and its `handleDisconnect` runs twice.

Issue Number: #18740


## What is the new behavior?

Each gateway's subscription remembers the clients it has handled (in a `WeakSet`), so a client is handled once however the reports interleave. A client that is not an object, which a custom adapter could report, is still only compared with the last one.

Tests: a unit test with interleaved reports, and an e2e test with two socket.io gateways where the first or the second gateway's hook kicks the other client. Both fail on master (`room: host` is handled twice).


## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Closes #18740
