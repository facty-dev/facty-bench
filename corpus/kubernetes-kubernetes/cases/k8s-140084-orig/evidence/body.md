<!--  Thanks for sending a pull request!  Here are some tips for you:

1. If this is your first time, please read our contributor guidelines: https://git.k8s.io/community/contributors/guide/first-contribution.md#your-first-contribution and developer guide https://git.k8s.io/community/contributors/devel/development.md#development-guide
2. Please label this pull request according to what type of issue you are addressing, especially if this is a release targeted pull request. For reference on required PR/issue labels, read here:
https://git.k8s.io/community/contributors/devel/sig-release/release.md#issuepr-kind-label
3. Ensure you have added or ran the appropriate tests for your PR: https://git.k8s.io/community/contributors/devel/sig-testing/testing.md
4. If you want *faster* PR reviews, read how: https://git.k8s.io/community/contributors/guide/pull-requests.md#best-practices-for-faster-reviews
5. If the PR is unfinished, see how to mark it: https://git.k8s.io/community/contributors/guide/pull-requests.md#marking-unfinished-pull-requests
-->

#### What type of PR is this?
/kind feature
/kind api-change

#### What this PR does / why we need it:

This PR implements KEP-5941 for DRA shared consumable capacity.

It adds API support for expressing shared counter consumption in `ResourceSlice` objects, updates the DRA scheduler allocator to account for request-driven shared counters across already-allocated claims, and adds validation, strategy handling, unit tests, integration coverage, and focused e2e coverage for the new behavior.

#### Which issue(s) this PR is related to:
<!--
Please link relevant issues to help with tracking.

To automatically close the linked issue(s) when this PR is merged,
add the word "Fixes" before the issue number or link.
Do not use "Fixes" if the PR is of kind `failing-test` or `flake`.

Reference KEPs when applicable in addition to specific issues.

Examples:
Fixes #<issue number>
<issue link> (issue in a different repository)
KEP: https://github.com/kubernetes/enhancements/issues/<kep-issue-number>

If there is no associated issue, then write "N/A".
-->

KEP: https://github.com/kubernetes/enhancements/issues/5941

#### Special notes for your reviewer:

This PR is easiest to review commit-by-commit:
1. `KEP-5941: add shared consumable capacity API`
2. `KEP-5941: regenerate shared consumable capacity API artifacts`
3. `KEP-5941: account for shared counter consumption in DRA scheduling`
4. `KEP-5941: add e2e coverage for shared consumable capacity`

Key implementation points:
- `CounterRequirement.ValueFrom` expresses request-driven counter consumption; `Counter.ConsumptionPolicy` controls default selection, rounding and permitted amounts.
- Resolved `ValueFrom` amounts are stored in each allocation result's `ConsumedCounters`. Fixed consumption is reconstructed from current `ResourceSlice` definitions once per allocated device.
- The scheduler maintains derived usage, including in-flight allocations, and supplies it to the allocator through `AllocatedState.ConsumedCounters`.
- Unit, integration and E2E tests cover counter exhaustion, release and recovery, including mixed fixed/request-driven usage and shared-device release order.

AI assistance was used for implementation, review fixes, rebasing and local validation.

#### Does this PR introduce a user-facing change?
<!--
If no, just write "NONE" in the release-note block below.
If yes, a release note is required:
Enter your extended release note in the block below. If the PR requires additional action from users switching to the new release, include the string "action required".

For more information on release notes see: https://git.k8s.io/community/contributors/guide/release-notes.md
-->
```release-note
Added alpha support for DRA shared consumable capacity behind the `DRASharedConsumableCapacity` feature gate. `ResourceSlice` counters can now model request-driven shared counter consumption via `valueFrom`, and the DRA scheduler now accounts for shared consumable counters across existing allocations.
```