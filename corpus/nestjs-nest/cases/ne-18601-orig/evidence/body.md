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

With URI versioning and a `defaultVersion`, controllers without a version are served under that version (`/v1/cats/...`), and `forRoutes('cats')` is mounted at both `/cats` and `/v1/cats`. An exclusion given without a version is not:

```ts
app.enableVersioning({ type: VersioningType.URI, defaultVersion: '1' });

consumer
  .apply(LoggerMiddleware)
  .exclude({ path: 'cats/unnamed', method: RequestMethod.GET })
  .forRoutes(CatsController);
```

`GET /v1/cats/unnamed` still runs the middleware, because the exclusion only matches `/cats/unnamed`. `exclude(CatsController)`, `{ path, method, version: '1' }`, and an exclusion without a version under header, media type or custom versioning all skip it.

`enableCsrfProtection({ exclude })` resolves its routes the same way, so a cross-site `POST /v1/...` to an excluded path gets a 403.

Issue Number: N/A


## What is the new behavior?

A path given without a version, either a string or `{ path, method }`, now also covers the routes of the default version(s). The bare path of version-neutral routes stays covered too. This matches `forRoutes()`, and it applies to both `MiddlewareConsumer.exclude()` and the `exclude` option of `enableCsrfProtection()`.

The following are unchanged:
- exclusions with a version;
- paths that start with a wildcard;
- header, media type and custom versioning;
- URI versioning with no default version, or with `VERSION_NEUTRAL` as the default.

An exclusion with `version: VERSION_NEUTRAL` still covers only the version-neutral route.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

<!-- If this PR contains a breaking change, please describe the impact and migration path for existing applications below. -->


## Other information

The change is one line in `RouteInfoPathExtractor.extractPathFrom()`, the path both kinds of exclusion go through. A route without a version gets the versions that `forRoutes()` already uses for it, after the early return for a path that starts with a wildcard. The JSDoc of `MiddlewareConfigProxy.exclude()` now says which versions an exclusion without a version covers.

An app that excludes a path to skip only its version-neutral route, while a default-version route at the same path should keep the middleware, needs `version: VERSION_NEUTRAL` after this change.

Tests:
- **e2e** (Express, Fastify and the Node adapter): default version `'1'` and `['1', '2']`, a route of another version, neutral and default routes at the same path, the `VERSION_NEUTRAL` opt-out, the global prefix with a route excluded from it, the CSRF option, a `VERSION_NEUTRAL` default, and no default version.
- **Unit:** extractor, builder and CSRF exclusions.
- The existing unit test that expected `extractPathFrom()` to leave out the default version is inverted.
