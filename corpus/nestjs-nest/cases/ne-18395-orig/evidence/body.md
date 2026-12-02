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

`ViewRenderer` docblock lists eta and `DEFAULT_EXTENSIONS` has art-template, but with `setViewEngine({ engine: { ... } })` on node adapter these real engines dont render:

- Eta: 500, `compile()` template needs its instance as `this` and renderer calls it without one
- liquidjs: request hangs, `renderFile()` ignores the callback and returns promise. Bad template hangs too with unhandled rejection
- art-template: request hangs, engine ignores the callback and returns the html

Simple Eta and liquidjs templates render on Fastify, function engine in the docblock is only workaround


## What is the new behavior?

Engine may answer with string or with promise of string, any other result leaves answer to the callback so engines wich call back later work as before
`compile()` template runs with engine as `this` and the file in its options, Eta needs that for relative includes, without it `include('./near')` from subfolder takes file from views root

Real engines over HTTP on node adapter:

| | master | this PR |
|---|---|---|
| Eta, simple template | 500 | 200 |
| Eta `new Eta({ views })`, layout and include | 500 | 200 |
| Eta `include('./near')` from subfolder | 500 | 200, right file |
| liquidjs, template, layout, partial | hangs | 200 |
| liquidjs, bad template | hangs | 500 |
| art-template | hangs | 200 |
| ejs, handlebars, hbs, pug, dot, express-handlebars | 200 | 200 |

5 new tests in `view-renderer.spec.ts`, 4 fail on master, 5th keeps async engine whose promise settles before its callback working


## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

Engines wich already work go same way, result is used only when it's string or promise of string


## Other information

Not fixed here on purpose, both need code for one engine:

- nunjucks stays 500, `(file, data, cb) => env.render(file, data, cb)` as function engine works and keeps filters
- `new Eta()` without `views` still fails on `layout()` with `Views directory is not defined`, simple template is fine
