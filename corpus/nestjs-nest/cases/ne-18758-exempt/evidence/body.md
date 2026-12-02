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

`packages/core` imports `StandardSchemaV1` from `@standard-schema/spec` (`helpers/context-utils.ts`, `router/router-execution-context.ts`), and the type ends up in the published declarations (`ParamProperties` in `helpers/context-utils.d.ts`, re-exported from `@nestjs/core/internal`). The package is only declared by `@nestjs/common`, so `@nestjs/core` resolves it through hoisting. With strict layouts (pnpm without hoisting, Yarn PnP) the import from `@nestjs/core` cannot be resolved.

Issue Number: N/A


## What is the new behavior?

`@standard-schema/spec` is declared in `packages/core/package.json` with the same pinned version as `@nestjs/common` (`1.1.0`). The lockfile is updated accordingly. Since the version matches, npm dedupes it and installs nothing new.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information
