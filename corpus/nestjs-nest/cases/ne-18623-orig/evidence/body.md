## PR Checklist

- [x] The commit message follows the [contribution guidelines](https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md)
- [x] Tests for the changes have been added
- [ ] Docs have been added / updated

## PR Type

- [ ] Bugfix
- [x] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [ ] Build related changes
- [ ] CI related changes
- [ ] Other

## What is the current behavior?

When a caller passes an HTTP adapter to `NestFactory.create()`, the return type defaults to `INestApplication`. Accessing adapter-specific methods such as `app.inject()` requires an explicit application type.

Closes #18616

## What is the new behavior?

`NestFactory.create(AppModule, new NodeAdapter())` infers `NestNodeApplication`. Express and Fastify infer their corresponding application types. Custom adapters can opt in through a fourth type argument to `AbstractHttpAdapter`. Existing calls with explicit application types, contextual return types, or untyped adapters keep their supported return types.

## Does this PR introduce a breaking change?

- [ ] Yes
- [x] No

## Other information

The change affects TypeScript declarations. The emitted executable JavaScript matches the pre-change build.

Local validation included the package build, the compiler check, all 7,449 unit tests, and 639 HTTP adapter integration tests. User-facing documentation updates are prepared separately for `nestjs/docs.nestjs.com`.
