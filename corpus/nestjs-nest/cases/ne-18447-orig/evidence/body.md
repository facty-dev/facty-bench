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

`mapException()` keeps original error as `cause` for http-errors ones (#18214, #18239), but not for others it maps:
- Express and Node: `SyntaxError` (invalid JSON body) and `URIError` (bad percent encoding) become `BadRequestException(error.message)` without `cause`
- Fastify: 4xx `FastifyError` (`FST_ERR_CTP_INVALID_MEDIA_TYPE`, `FST_ERR_CTP_BODY_TOO_LARGE`, `FST_ERR_CTP_INVALID_JSON_BODY` etc) becomes `HttpException` without `cause`

So exception filter can only look at English message to tell invalid JSON from other 400, while body parsers and Fastify put stable `type` / `code` on their errors

## What is the new behavior?

Same exceptions, same message and status, with orignal error as `cause`, so filter can read `exception.cause.type` (`entity.parse.failed`) or `exception.cause.code` (`FST_ERR_CTP_INVALID_JSON_BODY`)
Unit tests in each adapter spec

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No

`cause` is not part of response body

## Other information
