#### What type of PR is this?
/kind cleanup

#### What this PR does / why we need it:
Replaces NewNodeLifecycleController's 13 positional parameters with an options struct across callers/tests; fixes swapped monitor/grace period comments in `lifecycle_test.go` and `taint_test.go`. Separating mechanical call-site churn keeps actual code diff for KEP-6371 focused on external mode logic.

#### Which issue(s) this PR is related to:
KEP: https://github.com/kubernetes/enhancements/issues/6371

#### Special notes for your reviewer:
N/A

#### Does this PR introduce a user-facing change?
```release-note
NONE
```

#### AI usage disclosure:
YES. Gemini AI was used to analyze codebase and produce this trivial refactor, so that implementation of KEP-6371 will be cleaner.

/assign @jpbetz
