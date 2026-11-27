
#### Trac ticket number
<!-- Replace XXXXX with the corresponding Trac ticket number. -->
<!-- Or delete the line and write "N/A - typo" for typo fixes. -->

ticket-37140

#### Branch description
This PR documents a pitfall when using subqueries on the right-hand side of `__in` lookups. Due to SQL's three-valued logic, if the subquery returns any `NULL` values, executing `exclude(field__in=subquery)` translates to `NOT IN` in SQL and will evaluate to `UNKNOWN` for all rows, silently returning an empty queryset.

Following feedback from core ORM developers on the ticket, this PR:
* Adds a warning under the `in` lookup reference in `docs/ref/models/querysets.txt` describing the `NULL` logic pitfall.
* Documents the recommended workaround: explicitly excluding `NULL` values from the subquery using `filter(inner_field__isnull=False)`.
* Adds a cross-reference note under the `exclude()` method documentation pointing to the new warning.
* Followes Django's 80-character documentation line-wrapping guidelines.

#### AI Assistance Disclosure (REQUIRED)
<!-- Please select exactly ONE of the following: -->
- [x] **No AI tools were used** in preparing this PR.
- [ ] **If AI tools were used**, I have disclosed which ones, and fully reviewed and verified their output.

#### Checklist
- [x] This PR follows the [contribution guidelines](https://docs.djangoproject.com/en/stable/internals/contributing/writing-code/submitting-patches/).
- [x] This PR **does not** disclose a security vulnerability (see [vulnerability reporting](https://docs.djangoproject.com/en/stable/internals/security/)).
- [x] This PR targets the `main` branch. <!-- Backports will be evaluated and done by mergers, when necessary. -->
- [x] The commit message is written in past tense, mentions the ticket number, and ends with a period (see [guidelines](https://docs.djangoproject.com/en/dev/internals/contributing/committing-code/#committing-guidelines)).
- [x] I have not requested, and will not request, an automated AI review for this PR. <!-- You are welcome to do so in your own fork. -->
- [x] I have checked the "Has patch" ticket flag in the Trac system.
- [ ] I have added or updated relevant tests.
- [x] I have added or updated relevant docs, including release notes if applicable.
- [ ] I have attached screenshots in both light and dark modes for any UI changes.
