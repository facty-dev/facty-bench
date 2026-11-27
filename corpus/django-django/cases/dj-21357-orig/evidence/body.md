#### Trac ticket number
ticket-37118

#### Branch description
This PR implements the accepted feature from [new-features#115](https://github.com/django/new-features/issues/115) to allow dynamic formatting in the `{% now %}` tag.

Previously, the `now` tag relied on a hardcoded string slice (`[1:-1]`) to strip quotes, which prevented passing context variables and caused silent, malformed output when quotes were missing. 

By migrating to `parser.compile_filter()`, the tag now natively supports resolving template variables dynamically from the context. It correctly preserves the existing behavior for hardcoded strings and handles the `as` assignment syntax properly.

**Changes:**
- Updated `def now()` to use `parser.compile_filter()`.
- Updated `NowNode.render()` to `resolve()` the format object.
- Added tests for context variable resolution and variable assignment (`as` syntax).
- Updated the tag's docstring to document variable usage.

#### AI Assistance Disclosure (REQUIRED)
- [ ] **No AI tools were used** in preparing this PR.
- [x] **If AI tools were used**, I have disclosed which ones, and fully reviewed and verified their output.
*(Used Gemini for codebase navigation and formatting. Code manually tested.)*

#### Checklist
- [x] This PR follows the [contribution guidelines](https://docs.djangoproject.com/en/stable/internals/contributing/writing-code/submitting-patches/).
- [x] This PR **does not** disclose a security vulnerability (see [vulnerability reporting](https://docs.djangoproject.com/en/stable/internals/security/)).
- [x] This PR targets the `main` branch. 
- [x] The commit message is written in past tense, mentions the ticket number, and ends with a period (see [guidelines](https://docs.djangoproject.com/en/dev/internals/contributing/committing-code/#committing-guidelines)).
- [x] I have not requested, and will not request, an automated AI review for this PR.
- [x] I have checked the "Has patch" ticket flag in the Trac system.
- [x] I have added or updated relevant tests.
- [x] I have added or updated relevant docs, including release notes if applicable.
- [ ] I have attached screenshots in both light and dark modes for any UI changes.