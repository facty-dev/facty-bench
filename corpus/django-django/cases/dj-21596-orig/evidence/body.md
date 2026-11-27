#### Trac ticket number(s)

ticket-37154 
ticket-37149

#### Branch description
This project aims to modernize Django’s integration testing by introducing Playwright as an alternative to Selenium. The work includes integrating Playwright with Django’s test framework, migrating existing browser-based tests, and ensuring compatibility with Django’s CI infrastructure. The goal is to improve test reliability, performance, and developer experience for Django core contributors.


Forum discussion: https://forum.djangoproject.com/t/switch-to-playwright-tests-for-integration-testing/45257/
new-features discussion: https://github.com/django/new-features/issues/13

#### Changes:
* Added Playwright options to the test runner.
* Created base classes for Playwright.
* Added Playwright to the test requirements and set up the CI workflows.
* Translated selenium tests.
* Selenium code deletion (tests, base classes, CI, docs).
* Playwright documentation.





