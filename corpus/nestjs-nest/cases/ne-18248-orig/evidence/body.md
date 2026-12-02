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

Router part for #18063, one commit per fix

- wildcard after text (`v-*rest`, `ab*cd`): `GET /files/v-` runs handler with route middleware skipped (express 404) and value keeps text, `['v-abc', 'def']`, wildcard after param of same segment (`/tags/:id-*rest`) never matches
- `@All('*')` fallback in AppModule serves `GET /cats` of imported CatsModule, `@All` routes have own tree merged by registration order
- controller catch-all `@Get('*')` (`/files/{*path}`) loses to any tree route, `GET /files/readme` goes to `:section/:id` and `GET /api/users` to SPA `{*path}` declared before `@All('api/*')`
- when most specific route leaves param empty lookup stops there, `:file{.:ext}` gives 404 on `GET /ext/.gitignore` while express gives `{ file: '.gitignore' }`, same for `GET /docs/.env` with `/docs/*path` next to `/docs/:name.:ext`
- middleware from `forRoutes(...controllers)` runs matcher of every layer on every request, `lookupRest()` does same for every route on version miss
- route table calls `decodeURIComponent()` for each param and wildcard segment, also wihout `%`


## What is the new behavior?

Each commit has own specs, red on `feat/platform-node` head and green with fix

Units of platform-node and core, e2e specs of #18063, tsc, oxlint and prettier are green

Numbers on this branch (M4 Pro, Node 24.16, wrk -t4 -c100, 6 paired rounds, req/s)

| | before | after |
|---|---|---|
| `forRoutes()` on 100 controllers | 30.1k | 69.4k |
| version miss, 1000 routes | 19.6k | 48.9k |
| `forRoutes()` on 1 controller, request to it | 98.3k | 97.7k |
| plain route | 115.2k | 114.9k |
| wildcard route with 5 segments (decode commit) | 104.0k | 109.3k |

With `@All('*path')` registered last `GET /users/42` goes from 106.0k to 114.5k req/s, lookup itself from 437 to 89 ns


## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

With one tree per method explicit `@Head('*')` next to `@Get('cats')` answers `HEAD /cats` with GET route, same as fastify

When find-my-way's route leaves param empty, first route path-to-regexp matches in registration order answers, like express, and prefix skipping keeps that cheap on big tables
