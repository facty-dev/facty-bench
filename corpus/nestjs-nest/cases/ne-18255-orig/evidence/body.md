Title: fix(microservices): report a nats connection that gave up reconnecting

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

Follow-up to micalevisk's note in #17861 review, status part of it (pending requests part went in with #17908)

Once nats client runs out of `maxReconnectAttempts` (default 10 tries 2s apart, so broker away for ~20s is enough) it closes for good and its `status()` iterator completes. Nothing in `ServerNats` reacts to that:

```ts
const app = await NestFactory.createMicroservice<MicroserviceOptions>(AppModule, {
  transport: Transport.NATS,
  options: { servers: ['nats://localhost:4222'] },
});
app.status.subscribe(status => console.log(status));
await app.listen();
// nats is down for 30s, then comes back
// handlers never get message again
// status stays "reconnecting", after NatsError "disconnect" only LOG NatsStatus "close" is printed
```

`ClientNats` resets itself after give-up since #17861, but its status also stays `reconnecting`. `ServerRedis` in same spot logs `Retry time exhausted` at ERROR


## What is the new behavior?

When status iterator completes and client is still current one, both emit `disconnected`. Server also logs error that connection won't be reopened (with hint to `maxReconnectAttempts`) and microservice no longer recieves messages

As noted in #17861 review, `close()` now drops `natsClient` (and `connectionPromise` on client) before awaiting `natsClient.close()`, so manual close is not taken for give-up and logs nothing new

Give-up cases in `server-nats.spec.ts` and `client-nats.spec.ts` fail on master and pass with fix, `close()` cases fail if reorder is reverted. Unit suite 4880 passed, oxlint clean. Also ran real `@nats-io/transport-node` 3.4.0 against broker stub that goes away (`maxReconnectAttempts: 2`): on master status stops at `reconnecting`, with fix it ends in `disconnected` with error logged, `app.close()` and `client.close()` print nothing extra


## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Other option for server would be reconnecting forever by default (`maxReconnectAttempts: -1`). Left it out since it changes behavior, can send it separately if you prefer that
