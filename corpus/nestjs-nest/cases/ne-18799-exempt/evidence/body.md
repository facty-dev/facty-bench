## PR Checklist
Please check if your PR fulfills the following requirements:

- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [ ] Tests for the changes have been added (for bug fixes / features)
- [ ] Docs have been added / updated (for bug fixes / features)


## PR Type
What kind of change does this PR introduce?

- [ ] Bugfix
- [ ] Feature
- [ ] Code style update (formatting, local variables)
- [ ] Refactoring (no functional changes, no api changes)
- [x] Build related changes
- [ ] CI related changes
- [ ] Other... Please describe:

## What is the current behavior?

Issue Number: N/A

`gulpfile.mjs` loads the TypeScript gulp tasks through the `ts-node/esm` loader. ts-node calls the TypeScript compiler API, and TypeScript 7 does not ship that API. So on TS 7 `tsc -b packages` compiles every package without an error, then the `postbuild` step (`gulp move:node_modules`) throws:

```
TypeError [Error]: Cannot read properties of undefined (reading 'fileExists')
    at readConfig (node_modules/ts-node/dist/configuration.js:91:33)
```

This is the failure in the `build` job of #17299, the Renovate update to TypeScript 7. Every later job (lint, unit tests, integration, samples) is then skipped.

## What is the new behavior?

`gulpfile.mjs` registers the tasks with `tsx/esm/api` instead. `tsx` is already a devDependency, and it strips types with esbuild without loading the installed `typescript`. So the gulp tasks load the same way on TS 5.9 and TS 7, and on Node 20.19, 22 and 24.

`ts-node` has no other user in the root package, so it is removed. The lockfile change is deletions only: ts-node and its 14 dependencies.

This PR does not change the TypeScript version.

### What was run

TS 7.0.2, installed with `npm i --no-save typescript@7.0.2` on top of master's lockfile:

| | master | this branch |
|---|---|---|
| `npm run build` | exit 1, the `TypeError` above | exit 0, no TS errors |
| `npm run test:types` | — | exit 0 |

TS 5.9.3, the current lockfile:

| | this branch |
|---|---|
| `npm run build` | exit 0 |
| `npm run test:types` | exit 0 |
| `gulp move:node_modules` on Node 20.19.0 | exit 0 |
| `gulp --tasks` on Node 20.19.0, 22.13.0 and 24.22.1 | all 12 tasks listed |

`prettier --check gulpfile.mjs` and `oxlint gulpfile.mjs` both pass.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

## Other information

🤖 Generated with [Claude Code](https://claude.com/claude-code)
