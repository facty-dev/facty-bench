#### Trac ticket number
ticket-37177

#### Branch description
Relying on `MiddlewareMixin.__acall__()` to handle async requests imposed per-middleware context switching, defeating `BaseHandler`'s intent to transition only once per middleware chain.

To minimize breaking changes, `MiddlewareMixin`'s default value did not change: only the values on Django's own subclasses. Use cases where the prior behavior is preferable (in order to avoid pinning a thread per request) are fleshed out in docs.

See alternatives considered, below

#### AI Assistance Disclosure (REQUIRED)
<!-- Please select exactly ONE of the following: -->
- [ ] **No AI tools were used** in preparing this PR.
- [x] **If AI tools were used**, I have disclosed which ones, and fully reviewed and verified their output.

I double-checked my understanding of the cases where the prior behavior would be preferable with Claude, and workshopped the release note & commit message.

#### Checklist
- [x] This PR follows the [contribution guidelines](https://docs.djangoproject.com/en/stable/internals/contributing/writing-code/submitting-patches/).
- [x] This PR **does not** disclose a security vulnerability (see [vulnerability reporting](https://docs.djangoproject.com/en/stable/internals/security/)).
- [x] This PR targets the `main` branch. <!-- Backports will be evaluated and done by mergers, when necessary. -->
- [x] The commit message is written in past tense, mentions the ticket number, and ends with a period (see [guidelines](https://docs.djangoproject.com/en/dev/internals/contributing/committing-code/#committing-guidelines)).
- [x] I have not requested, and will not request, an automated AI review for this PR. <!-- You are welcome to do so in your own fork. -->
- [x] I have checked the "Has patch" ticket flag in the Trac system.
- [x] I have added or updated relevant tests.
- [x] I have added or updated relevant docs, including release notes if applicable.
- [x] I have attached screenshots in both light and dark modes for any UI changes.

#### Alternatives considered
* Flipping the value on `MiddlewareMixin` itself
  - This only gives DRY benefits, at the expense of possible silent breaking changes (user subclassed `MiddlewareMixin`, overrode `__acall__()`)
  - We could DRY this out later, with a deprecation path, see below, but I'm leaving that out of this first push to keep backporting into 6.1 on the table.
* Deprecating `MiddlewareMixin.__acall__()`
  - This does seem useful for some cases (see docs where I fleshed this out: some users may legitimately prefer the extra transitions!)
  - The future instead for Django's built-in middlewares is probably closer to https://github.com/django/new-features/issues/102#issuecomment-4587612916, where there's a sketch of writing out explicit `__acall__()` methods.
  - Separate discussion IMO
* Making `async_capable` a property that introspects whether the hooks are coroutines (mentioned on ticket):
  - There cannot be coroutines on those hooks in the wild; they're unconditionally run through `sync_to_async()`.

/cc @Arfey @carltongibson @nessita