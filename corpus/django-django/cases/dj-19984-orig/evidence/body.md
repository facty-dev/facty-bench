#### Trac ticket number

ticket-36642

#### Branch description

Fixed the capitalization of locale suggestions in makemessages. Script
subtags such as `hans` were capitalized as if they were territories, giving
`zh_HAns` instead of `zh_Hans`.

The suggestion now formats each subtag by its type (script in title case,
2-letter region in uppercase, numeric region and private-use subtags left
as they are). `is_valid_locale()` is unchanged, so locales such as `en_001`
remain valid.

#### Checklist
- [x] This PR targets the `main` branch.
- [x] The commit message is written in past tense, mentions the ticket number, and ends with a period.
- [x] I have checked the "Has patch" ticket flag in the Trac system.
- [x] I have added or updated relevant tests.
- [x] I have added or updated relevant docs, including release notes if applicable.
- [x] I have attached screenshots in both light and dark modes for any UI changes.
