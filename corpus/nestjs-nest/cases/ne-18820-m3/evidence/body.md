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

`LegacyRouteConverter` turns the last wildcard of a legacy route into `{*path}` and an earlier `*` segment into a named wildcard (#18780). An earlier `(.*)` segment is left as written. That is the case #18780 says it leaves unsupported (`/a/(.*)/b/*`), and the one its review points out (`/a/(.*)/b/(.*)`, https://github.com/nestjs/nest/pull/18780#discussion_r4728895866).

So an app that brings such a path over from Express 4 fails to start, whether the path is a controller route (`@Get('files/(.*)/download')`, `@Get('a/(.*)/b/*')`) or a string given to `forRoutes()` or `exclude()`. On `platform-express` and `platform-node`:

```
TypeError: Unexpected ( at index 7: /files/(.*)/download
```

On `platform-fastify` a controller route with it fails with `Wildcard must be the last character in the route`, and `forRoutes()` / `exclude()` with the `TypeError` above.

## What is the new behavior?

An earlier `(.*)` segment is converted like an earlier `*` segment: to `*path` followed by the offset of its slash, as mid-path `*` segments already are.

| master | this PR |
| --- | --- |
| `/files/(.*)/download` | `/files/*path6/download` |
| `/a/(.*)/b/(.*)` | `/a/*path2/b/{*path}` |
| `/a/(.*)/b/*` | `/a/*path2/b/{*path}` |

On `platform-express` and `platform-node` these paths now boot and route from all three places (controller route, `forRoutes()`, `exclude()`). `GET /a/p/b/q/r` on `@Get('a/(.*)/b/*')` returns `{"path2":["p"],"path":["q","r"]}`. The same paths written with `*` instead of `(.*)` already behave this way, with the same params.

## Does this PR introduce a breaking change?
```
- [ ] Yes
- [x] No
```

## Other information

On `platform-fastify` the change is smaller: a path with `(.*)` now behaves like the same path with `*`. find-my-way still rejects a controller route with a wildcard that is not last (`Wildcard must be the last character in the route`), so `@Get('a/(.*)/b/*')` fails to boot there the way `@Get('a/*/b/*')` does. `forRoutes('files/(.*)/download')` and `exclude('files/(.*)/download')` boot and match, as they do with `files/*/download`.

Tests: three cases in `legacy-route-converter.spec.ts` and one for `exclude()` in `middleware/utils.spec.ts`. Each of the four fails on master.

No issue was reported for this; it comes from the review of #18780. Converting these segments is also part of what #17519 did, which was closed unmerged. This PR only extends the conversion #18780 already makes.