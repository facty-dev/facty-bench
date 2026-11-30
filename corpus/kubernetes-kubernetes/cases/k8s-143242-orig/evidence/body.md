
#### What type of PR is this?

/kind feature
/sig node
/wg device-management

#### What this PR does / why we need it:

Alpha v1.38 implementation of KEP-5677 (ResourcePoolStatusRequest):

- Fixes device availability accounting and handles allocations of unpublished devices.
- Returns terminal status for incomplete pools after bounded retries (~15s).
- Adds metrics, warning events, and retry observability.
- Expands unit, integration, and e2e test coverage.

#### Which issue(s) this PR is related to?

KEP: https://github.com/kubernetes/enhancements/issues/5677

#### Special notes for your reviewer:

- No API shape changes; only documentation comments and generated files.
- Follow-up commits will add `kubectl describe` support and TTL-sweep pacing.
- Tested with unit, integration, and e2e tests on kind, including status conflicts.

#### Does this PR introduce a user-facing change?

```release-note
ResourcePoolStatusRequest (alpha): Fixes device availability accounting and reports incomplete pools after bounded retries . Adds warning events and metrics for incomplete requests and processing duration.
````