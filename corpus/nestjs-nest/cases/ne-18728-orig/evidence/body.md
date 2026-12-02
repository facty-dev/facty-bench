<!-- claude-projects-attribution: {"github_login":"ofri-peretz"} -->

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

Two gateways on the same port with `path: 'events'` and `path: '/events/'` each get their own server. WsAdapter and Socket.IO serve both spellings on the same path, so the second server never gets a client and its handlers never run.

Issue Number: N/A


## What is the new behavior?

The path is normalized before the server is looked up or stored, so both gateways share one server, as gateways on the same path with different namespaces already do. Covered in socket-server-provider.spec.ts.

## Does this PR introduce a breaking change?
- [ ] Yes
- [x] No


## Other information

I used an AI assistant (Claude) to help find and write this change, and I reviewed and tested it myself.
