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

`@Render('users')` with `views/users/index.ejs` gives 200 on Express and 500 on `NodeAdapter`, `ViewRenderer` only looks for `users.ejs`
Express looks for `<path>.<ext>` and then `<path>/index.<ext>`. It is not in their docs but they cover it with test (`should support index.<engine>` in `test/app.render.js`), so Express apps can depend on it when moving to Node

## What is the new behavior?

`resolveFile` looks for view file first and then for index file, in all view directores, same path checks for both

Everything that renders today renders same file. With several directories Express takes index from earlier directory over file from later one, I kept file first here so existing lookups do not change

Unit tests in `view-renderer.spec.ts` and shared Express/Node case in `integration/http-adapters` fail without the change

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

## Other information

Not full parity: `@Render('users/')` is 200 on Express and stays 500 here. Fastify has no such lookup either, `@fastify/view` also gives 500
