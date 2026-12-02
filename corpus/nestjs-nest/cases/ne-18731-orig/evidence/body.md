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

`ApplicationConfig.enableVersioning()` drops duplicated versions by writing a new `defaultVersion` array into the options object it was given:

```ts
const defaultVersion = ['1', '2', '2'];
const versioning = { type: VersioningType.URI, defaultVersion };

app.enableVersioning(versioning);
versioning.defaultVersion === defaultVersion; // false: replaced with ['1', '2']
```

The caller's object changes behind its back, and frozen options (for example a config object returned with `Object.freeze()`) make `app.enableVersioning()` throw:

```
TypeError: Cannot assign to read only property 'defaultVersion' of object '#<Object>'
```

Issue Number: N/A


## What is the new behavior?

The deduplicated versions go into a copy of the options, which is what `getVersioning()` returns, so the caller's object is left alone and frozen options work. Options without an array `defaultVersion` are stored as before. This is the same kind of change as #18402, #18464, #18479 and #18597.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

Two tests in `packages/core/test/application-config.spec.ts`: one checks that the caller's options keep their own array, the other that frozen options are accepted. Both fail on `master` (`expected [ '1', '2' ] to be [ '1', '2', '2', '1' ]` and the `TypeError` above) and pass with the change; the existing versioning tests pass either way. With the change, all 2,161 tests in `packages/core` pass (110 files, run with `--testTimeout=60000` on my slow Windows laptop). `oxlint` reports nothing on the two files, and `tsc` reports no errors for `application-config.ts`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
