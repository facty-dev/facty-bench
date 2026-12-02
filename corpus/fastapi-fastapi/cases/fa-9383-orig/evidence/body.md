Fixes https://github.com/tiangolo/fastapi/discussions/9364

It appears that the value list extracted from the `FormData` is not necessarily composed of only `UploadFile` instances.

OP said that it was happening when using the Swagger UI, I haven't tested without. ~~Let me know if you'd like a test for this issue.~~ seems to be required for coverage, I'll take a deeper look