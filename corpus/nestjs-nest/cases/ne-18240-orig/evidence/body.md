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

Follow-up I promised in #18222, Fastify side of #18232
@micalevisk noted in review there that Fastify adapter wraps every `FastifyError` with `statusCode` in `HttpException`, so 5xx one is never logged

Example with Fastify own `handlerTimeout`:

```ts
const app = await NestFactory.create<NestFastifyApplication>(
  AppModule,
  new FastifyAdapter({ handlerTimeout: 5000 }),
);
// GET /report, handler waits on db that never answers
// -> 503 {"statusCode":503,"message":"Request timed out after 5000 ms on route '/report'"}
// nothing logged
```

`FastifyAdapter.mapException()` turns any `FastifyError` with `statusCode` into `HttpException`, 5xx included, and `BaseExceptionFilter` doesn't log `HttpException`. Mapping came in 11.1.1 with #15056 (for #15022) and #15075 moved it to adapter. Before that 5xx `FastifyError` reached `handleUnknownError()` raw and was logged


## What is the new behavior?

Same as #18232 did for Express: `mapException()` maps only `FastifyError` below 500. 5xx one stays unmapped, so built-in filter logs it with its own stack. Response doesn't change, `handleUnknownError()` sends `statusCode` and `message` for `FastifyError` (it has no `expose`) wich is what mapped `HttpException` sent. 4xx ones like 413 from `bodyLimit` or 415 from #15022 are still mapped and reach `@Catch(HttpException)` filters

Unit cases in `fastify-adapter.spec.ts` for 500 and 503 `FastifyError`, old case that expected `HttpException` for default 500 is flipped. e2e in `integration/hello-world/e2e/exceptions.spec.ts`: Fastify app with `handlerTimeout: 50` and route that never resolves, expects same 503 body and `FST_ERR_HANDLER_TIMEOUT` logged once. On master only log assertion fails. Also added 415 `FastifyError` case to `Fastify (HttpException filter)` block, it passes before and after. Core and platform units 2166 passed, hello-world e2e green


## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Like on Express after #18232, `@Catch(HttpException)` filter doesn't get 5xx `FastifyError` anymore, built-in filter answers and logs it
