#### Trac ticket number
<!-- Replace XXXXX with the corresponding Trac ticket number. -->
<!-- Or delete the line and write "N/A - typo" for typo fixes. -->

ticket-36022

#### Branch description
This change implements DEP 16, to rename the django-admin command to django.

Wherever we reference the django-admin command in the docs, update it to reference `django` or “The django command”.

Renamed the `django-admin` directive to `django-cmd`, and the  `django-admin-option` directive to `django-cmd-option`. If we’re  comfortable with it, we can drop the `-cmd`, but it seemed better to  identify the places to change first.

Created a `djcmd` role to replace `djadmin`. The `djadmin` role remains for use in historical release notes, but pointing to the renamed docs file.

The instructions for generating the man page prefer the `django`  spelling, even for the `django-admin` man page.

Wherever we reference the django-admin command in the docs, updated it to reference `django` or “The django command”.

Added warning message to django-admin command, as specified in DEP 16.

#### AI Assistance Disclosure (REQUIRED)
<!-- Please select exactly ONE of the following: -->
- [ ] **No AI tools were used** in preparing this PR.
- [x] **If AI tools were used**, I have disclosed which ones, and fully reviewed and verified their output.

I used Copilot in vscode to help validate this work, and to help get me past my own mental blocks to finish the work.

I wrote the initial version entirely by hand many months ago, with the assistance of the standard find tool in vscode. Of course, I missed somethings and needed to test locally, so I spun up a devcontainer, and enabled Copilot to help me debug, evaluate my approach, and run the tests. It did suggest some changes, which I thoroughly reviewed and evaluated.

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
