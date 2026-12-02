## What

`Test.createTestingModule()` accepts `instrument`, the same option `NestFactory.create()` takes:

```ts
const moduleRef = await Test.createTestingModule(
  { imports: [AppModule] },
  { instrument: ObserveInstrument },
)
  .overrideProvider(PasswordHasher)
  .useValue(fastHasher)
  .compile();
const app = moduleRef.createNestApplication(new NodeAdapter());
```

- `instrument.instanceDecorator` decorates the module's providers, including overridden ones, through the testing injector.
- The option is stored in the container's context options, so module refs, gateways (`SocketModule`) and microservice handlers pick it up the same way they do in an app built by `NestFactory`.
- `createNestApplication()` and `createNestMicroservice()` use the module's `instrument` unless their own options set one. The caller's options object isn't changed.

## Why

There was no way to run an app under test the way it runs in production with instrumentation. `TestingModuleOptions` only allowed `moduleIdGeneratorAlgorithm`, and the testing injector was built without an instance decorator. With NestJS Observe, a gateway test logs `Operation "ChatGateway:message" produced no spans - the "instrument" option is still missing from NestFactory` for every event: 27 errors in one run of the docs' real-time chat tutorial tests. With this change, and `instrument` passed to `createTestingModule`, it logs none.

## Also: `fix(core)`

`NestApplicationContext` created its own injector without the instance decorator, so instances created by `resolve()` (request-scoped and transient providers) were never decorated, both in a testing module and in `NestFactory.createApplicationContext()`. `ModuleRef` and `NestApplication` already pass the container's decorator; the context now does too. `preview` stays `false`, as before.

## Tests

- **testing:**
  - providers, overridden providers and request-scoped providers (through `resolve()`) are decorated;
  - nothing is decorated without the option;
  - an app inherits the module's `instrument`, and its own `instrument` wins;
  - a microservice inherits it without its options object being changed.
- **core:** `NestApplicationContext.resolve()` decorates a request-scoped provider with the container's `instrument`.
- Each new test fails without the source change, except the two that check nothing changes: no decoration without the option, and the app's own `instrument` winning.
- Unit suites for core, testing, websockets and microservices: 4550 passed.
- End to end: the docs' real-time chat tutorial tests (Socket.IO gateway, Observe 0.3.27) on 12.6.2 with these files overlaid. Without the change: 27 "produced no spans" errors. With it: 0.
