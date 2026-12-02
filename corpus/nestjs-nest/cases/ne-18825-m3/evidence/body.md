## PR Checklist

- [x] The commit message follows the contribution guidelines.
- [x] Tests for the changes have been added.
- [x] The resolver's documentation has been updated.

## PR Type

- [x] Bugfix

## What is the current behavior?

A registered request-scoped or transient factory returning a falsy value is rejected by `app.resolve()` and `ModuleRef.resolve()` with `UnknownElementException`. For example, a current-user factory returning `null` for an anonymous request succeeds with default scope but fails with request scope, even though the factory has completed.

Closes #18824.

## What is the new behavior?

I return the value produced by `loadPerContext()` without treating its truthiness as evidence of registration. The earlier provider lookup still rejects missing tokens, and factory failures still propagate. The regression tests exercise both resolution APIs with `null`, `undefined`, `false`, `0`, `''`, and `NaN` across all three scopes, including repeated resolution in the same context.

## Does this PR introduce a breaking change?

- [x] No

## Other information

I verified the public application reproduction before and after rebuilding the packages. The twelve request/transient regressions fail on the original source and pass with this fix. Validation: all 7,745 unit tests passed, the full package build passed, `lint:ci` passed with one existing websocket warning, and changed-file formatting and `git diff --check` passed.

