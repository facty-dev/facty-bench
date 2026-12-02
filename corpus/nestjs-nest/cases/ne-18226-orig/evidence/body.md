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

With systemd socket activation app gets already bound socket as fd 3 and listens on it with `listen({ fd: 3 })`. Plain `fastify.listen({ fd: 3 })` takes it fine and so does Express adapter, but Fastify adapter throws:

```ts
// socket from systemd .socket unit comes in as fd 3
const app = await NestFactory.create<NestFastifyApplication>(AppModule, new FastifyAdapter());
await app.listen({ fd: 3 } as any);
// RangeError: Options.port should be >= 0 and < 65536. Received NaN.
```

`FastifyAdapter.listen()` passes options object through only when one of address keys from #10627 is set, and `fd` is not one of them. So `{ fd: 3 }` ends up as `{ port: NaN }` and port check from #18059 throws. Workaround today is `{ fd: 3, host: '0.0.0.0' }` - Node ignores host for fd, it only gets object past that check. `fd` is also missing from `FastifyListenOptions`, hence `as any`


## What is the new behavior?

Object with `fd` goes to `fastify.listen()` as is, same as one with `path`. Fastify hands options to `server.listen()` and Node listens on that descriptor. `NestFastifyApplication.listen()` takes `NestFastifyListenOptions` now (`FastifyListenOptions` plus `fd`), so no cast needed

Unit case in `fastify-adapter.spec.ts` checks that `fastify.listen()` gets `{ fd: 3 }` untouched. New e2e `integration/nest-application/listen/e2e/fastify-fd.spec.ts` binds `net.Server` on port 0 and spawns app with that socket as fd 3, like systemd does. Then it requests app on that port. App runs in child process because process cant listen on descriptor its own event loop already watches (EEXIST). Child is plain JS file run without jiti, since under `--import jiti/register` Fastify fails to load on Node 22.16 (`Reply.buildReply is not a function`). Both fail on master with RangeError above and pass with fix, e2e is skipped on win32. `platform-fastify` unit 327 passed


## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Express runs `{ fd: 3 }` fine already, only `listen()` typing of `NestExpressApplication` and `INestApplication` (`port: number | string`) wants cast there. Kept it out to stay on Fastify, can send follow-up if you want it
