#### Trac ticket number

ticket-37013

#### Branch description

When `Extract` and `Trunc` database functions are used in migrations (for
example as a `db_default`) with `USE_TZ = True` and the `tzinfo` argument is
omitted, the timezone is resolved from `settings.TIME_ZONE` at run time but is
not captured during migration serialization. If `TIME_ZONE` later changes, the
database-side value can silently diverge from what the migration recorded,
creating ambiguity.

This PR deprecates omitting `tzinfo` in that migration/serialization path. A
`RemovedInDjango71Warning` is raised from `deconstruct()` (the migration
serialization hook, and the only place the omission is ambiguous) when
`tzinfo` is `None` and `USE_TZ` is `True`. Normal queryset usage
(`annotate()`/`filter()`) is unaffected. At the end of the deprecation period,
`deconstruct()` will capture the current timezone into `kwargs` so it is
recorded in the migration; `get_tzname()` is left unchanged for query-time
usage.

Changes:
- `django/db/models/functions/datetime.py`: added `TimezoneMixin.deconstruct()`
  raising the deprecation warning, with a breadcrumb for the future end state.
- `docs/ref/models/database-functions.txt`, `docs/releases/6.2.txt`,
  `docs/internals/deprecation.txt`: documented the deprecation and its removal.
- `tests/db_functions/datetime/test_extract_trunc.py`: added tests for the
  warning being raised (and not raised when `tzinfo` is provided or
  `USE_TZ = False`).

#### AI Assistance Disclosure (REQUIRED)
<!-- Please select exactly ONE of the following: -->
- [ ] **No AI tools were used** in preparing this PR.
- [x] **If AI tools were used**, I have disclosed which ones, and fully reviewed and verified their output.

Used Claude (claude.ai/claude-code) for code generation, writing tests, and
drafting docs. All output was manually reviewed, run against the `db_functions`
test suite, and verified for correctness.

#### Checklist
- [x] This PR follows the [contribution guidelines](https://docs.djangoproject.com/en/stable/internals/contributing/writing-code/submitting-patches/).
- [x] This PR **does not** disclose a security vulnerability (see [vulnerability reporting](https://docs.djangoproject.com/en/stable/internals/security/)).
- [x] This PR targets the `main` branch. <!-- Backports will be evaluated and done by mergers, when necessary. -->
- [x] The commit message is written in past tense, mentions the ticket number, and ends with a period (see [guidelines](https://docs.djangoproject.com/en/dev/internals/contributing/committing-code/#committing-guidelines)).
- [x] I have not requested, and will not request, an automated AI review for this PR. <!-- You are welcome to do so in your own fork. -->
- [x] I have checked the "Has patch" ticket flag in the Trac system.
- [x] I have added or updated relevant tests.
- [x] I have added or updated relevant docs, including release notes if applicable.
- [ ] I have attached screenshots in both light and dark modes for any UI changes.
