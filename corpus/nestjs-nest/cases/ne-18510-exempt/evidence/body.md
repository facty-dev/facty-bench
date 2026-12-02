## PR Checklist
Please check if your PR fulfills the following requirements:

- [x] The commit message follows our guidelines: https://github.com/nestjs/nest/blob/master/CONTRIBUTING.md
- [ ] Tests for the changes have been added (for bug fixes / features)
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

`sample/11-swagger` doesn't validate anything. `CreateCatDto` has `@IsString()` / `@IsInt()`, and the e2e test expects a 400 for `{ name: 123, age: 'not-a-number' }`, but that only passes because the test calls `app.useGlobalPipes(new ValidationPipe())` itself. `src/main.ts` never does, so the sample as started returns 201 and stores the cat.

Removing that line from the e2e setup shows it: `expected 400 "Bad Request", got 201 "Created"`.

Issue Number: N/A


## What is the new behavior?

`main.ts` registers the same global `ValidationPipe` the e2e setup uses, the way `sample/01-cats-app` does. No new test, since `should reject invalid cat data` already covers it.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

I ran into this while linting the samples with eslint-plugin-nestjs-security, which I maintain; its `no-missing-validation-pipe` rule flagged the controller.
