Fixed #33113 — Documented usage and caveats of HTML5 date input in DateInput widget.

Trac ticket number
ticket-33113

Branch description
This PR revives ticket #33113 and merges the intent of PRs #14905 and #17327, as suggested by @nessita. It adds a usage example for overriding DateInput to use input_type='date', enabling native browser date pickers. It also includes a warning explaining why Django defaults to type="text"—due to localization inconsistencies across browsers.

The warning references tickets #16630 and #34853, which document real-world formatting issues. This aims to prevent confusion and redundant PRs in the future.

Thanks to @dennisvang and @blue-hexagon for their original contributions, and to @nessita for guiding the consolidation.

Checklist
[ ] This PR targets the main branch.

[ ] The commit message is written in past tense, mentions the ticket number, and ends with a period.

[ ] I have checked the "Has patch" ticket flag in the Trac system.

[ ] I have added or updated relevant tests.

[ ] I have added or updated relevant docs, including release notes if applicable.

[ ] I have attached screenshots in both light and dark modes for any UI changes.