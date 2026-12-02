When model with computed field is used for both, input and output validation, and this model is included as nested into response model, generated openapi schema is wrong (reference to `input` schema is used in response model schema).

The reason is that `_has_computed_fields` only checks the current model has computed fields, but we need to also check if any nested models has computed fields.

See: https://github.com/fastapi/fastapi/discussions/14489

## Note

Reviewed changes with Codex and it pointed to a use case with `dataclass` with `computed_field`.
I only handled and added a regression test for **single** dataclass (not nested inside a list), because my original implementation actually broke that case.
The case with a list of dataclasses doesn't work on `master`, so I think it can be addressed separately (the fix that Codex suggested is a bit too complex, didn't want to make this PR heavier).