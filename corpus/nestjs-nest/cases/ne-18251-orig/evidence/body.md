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

Issue Number: N/A

Platform packages 12.2.0 keep `^12.0.0` peer range for `@nestjs/core` and `@nestjs/websockets`, but import helpers that exist only since 12.2.0 of those packages:

- `isRejectedByPipes` from `@nestjs/core/internal` in `@nestjs/platform-express` and `@nestjs/platform-fastify` (its `/multipart` entry too)
- `DEFAULT_MAX_CONCURRENT_MESSAGES` and `mergeMapBounded` from `@nestjs/websockets/internal` in `@nestjs/platform-ws` and `@nestjs/platform-socket.io`

Missing named export is a link error in ESM, so with core or websockets 12.0.x or 12.1.x adapter does not load at all. App exits with "No driver (HTTP) has been selected" (or "No driver (WebSockets)" for gateways on default adapter), or with link error itself when it imports platform package directly, e.g. for `FileInterceptor` or `WsAdapter`. npm installs such mix without any peer warning

```
$ npm i @nestjs/core@12.1.3 @nestjs/common@12.1.3 @nestjs/platform-express@12.2.0
$ node main.mjs
ERROR [PackageLoader] No driver (HTTP) has been selected. In order to use the default driver, please, install the "@nestjs/platform-express" package ($ npm install @nestjs/platform-express).
$ node -e "import('@nestjs/platform-express')"
SyntaxError: The requested module '@nestjs/core/internal' does not provide an export named 'isRejectedByPipes'
```

Same thing was settled for media type versioning helper in #17905 (697ff89e0 keeps a copy in each platform package so neither depends on a newer core), and 11.2.8 does it for both of these helpers in a69d9868e and 6177c9ab0. That part doesnt exist on master yet

## What is the new behavior?

Forward-ports 11.2.8 approach:

- router marks request whose pipes rejected it under `Symbol.for('nestjs:rejected-by-pipes')`, same as `rejected-by-pipes.ts` on 11.2.8. `isRejectedByPipes()` reads that symbol and stays exported from `@nestjs/core/internal`
- express and fastify upload interceptors read symbol themselves, so there is no named import from core anymore
- core 12.2.0 keeps its record in a WeakSet, where symbol check can't see it, so interceptors also call its `isRejectedByPipes()` when core has one. It is read off `import * as` namespace, which loads fine with older core. Without it core 12.2.0 with newer adapter would silently keep rejected uploads again
- `@nestjs/platform-ws` and `@nestjs/platform-socket.io` get their own copy of `mergeMapBounded()` (same file as in websockets) with its spec, and default limit of 1000 as local constant, like on v11

With core 12.0.x or 12.1.x adapters load again. Uploads of a request rejected by pipes stay in storage with such core, as before 12.2.0, since it records nothing. Same version installs behave as before

Matrix with published packages and `npm pack` of this branch, plain `npm i` without `--legacy-peer-deps`. First column is `@nestjs/core` version, common and websockets were installed at same one. Upload column is files left in `dest` after `FileInterceptor` route answered 400 from `ParseIntPipe`, last column is handlers started for 1200 messages whose handlers never complete:

| core | platform packages | adapters load | upload left (express, fastify) | handlers (ws, socket.io) |
|---|---|---|---|---|
| 12.0.4 | 12.2.0 | no | | |
| 12.1.3 | 12.2.0 | no | | |
| 12.0.4 | this PR | yes | 1, 1 | 1000, 1000 |
| 12.1.3 | this PR | yes | 1, 1 | 1000, 1000 |
| 12.2.0 | this PR | yes | 0, 0 | 1000, 1000 |
| 12.2.0 | this PR without core 12.2.0 fallback | yes | 1, 1 | 1000, 1000 |
| this PR | this PR | yes | 0, 0 | 1000, 1000 |
| this PR | 12.2.0 | yes | 0, 0 | 1000, 1000 |
| 12.2.0 | 12.2.0 | yes | 0, 0 | 1000, 1000 |

Inside monorepo every package has same version, so load failure itself only shows with published packages. Specs pin contract instead: `router-execution-context.spec.ts` checks symbol on rejected request, and `multer.utils.spec.ts` (express) and `file.interceptor.spec.ts` (fastify) mark request only by symbol and expect file removed. All of them fail on master. Whole unit suite and `file-upload` integration (100/100) are green, tsc and oxlint clean

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

<!-- If this PR contains a breaking change, please describe the impact and migration path for existing applications below. -->

Same version installs work as before. `isRejectedByPipes` in `@nestjs/core/internal` and `mergeMapBounded` with `DEFAULT_MAX_CONCURRENT_MESSAGES` in `@nestjs/websockets/internal` stay exported, published 12.2.0 adapters still import them

## Other information

Fallback to core's `isRejectedByPipes()` only matters for core 12.2.0 and can go in next major. If you prefer exact 11.2.8 port, it is a few lines per interceptor to drop

Core has a similar import of its own: `SSE_OPTIONS_METADATA` from `@nestjs/common/internal`, so core 12.2.0 does not load with common 12.1.x. Left it out here since core and common are normally upgraded together
