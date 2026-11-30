#### What type of PR is this?

/kind bug
/sig node
/wg device-management

#### What this PR does / why we need it:

A negative counter value in a ResourceSlice (`spec.sharedCounters` or `spec.devices[*].consumesCounters`) makes the structured allocator compute extra available capacity, so devices can over-commit a shared counter set.

Declarative validation (`+k8s:minimum=0` on the counter values, added in #140084) now rejects negative values on create and update. Objects already stored are not revalidated, so this PR adds the remaining piece: the structured allocator (`internal/stable`, `internal/incubating`, `internal/experimental`) fails closed on stored ResourceSlices that contain negative counters, both in counter sets and in device counter consumption. Consumption entries using `valueFrom` have no static value and are skipped.

Includes an allocator test case for a negative device counter consumption.

#### Which issue(s) this PR fixes:

Fixes #141216

#### Special notes for your reviewer:

Reduced to the allocator checks after #140084 merged. To be rebased/targeted for 1.39 as discussed in review.

AI assistance disclosure: Claude Code was used to help with the rebase and with adapting the allocator checks to the current API (`CounterRequirement.Value` is now a pointer). I reviewed the changes and am responsible for them.

#### Does this PR introduce a user-facing change?

```release-note
The structured DRA allocator now treats ResourceSlices with negative counter values as invalid instead of over-committing the counter set.
```
