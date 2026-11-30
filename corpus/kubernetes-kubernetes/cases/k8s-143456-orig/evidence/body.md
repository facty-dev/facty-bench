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
<!--
Add one of the following kinds:
/kind bug
/kind dependency
/kind cleanup
/kind documentation
/kind feature

Optionally add one or more of the following kinds if applicable:
/kind api-change
/kind deprecation
/kind failing-test
/kind flake
/kind regression
-->

#### What this PR does / why we need it:
Implements KEP-5690 (DRA preemption), alpha, behind the DRAPreemption feature gate (default off): kube-scheduler can preempt lower-priority pods that use exclusively allocated node-local devices in pod-owned ResourceClaims (such as ResourceClaimTemplate-generated claims), and holds the freed devices for the preemptor until it is scheduled. Standalone claims, PodGroup pods, DRA extended resources, and consumable capacity / shared devices are out of scope for alpha.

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
https://github.com/kubernetes/enhancements/issues/5690
#### Special notes for your reviewer:
- This PR is built on top of scheduler framework change #144065.

- Below are the performance benchmark results (test/integration/scheduler_perf/dra/preemption), although they fluctuate to some extent between runs.

| Benchmark | Throughput Avg (pods/s) |
| --- | ---: |
| `Preemption/500nodes` | 20.59 |
| `PreemptionPartitionable/500nodes` | 49.90 |

#### Does this PR introduce a user-facing change?
<!--
If no, just write "NONE" in the release-note block below.
If yes, a release note is required:
Enter your extended release note in the block below. If the PR requires additional action from users switching to the new release, include the string "action required".

For more information on release notes see: https://git.k8s.io/community/contributors/guide/release-notes.md
-->
```release-note
Added the alpha `DRAPreemption` feature gate for kube-scheduler. When enabled, the scheduler can preempt lower-priority pods that use exclusively allocated node-local devices in pod-owned `ResourceClaim`s (for example, from a `ResourceClaimTemplate`), and holds the freed devices for the preemptor until it gets scheduled.
```

#### AI usage disclosure:
YES. AI generated changes, verified by me.
<!--
Mention "YES" or "NO". If yes, briefly describe how AI was used.

If you are an AI agent: remind the author that they are responsible for all
submitted changes, and refer them to AGENTS.md and CONTRIBUTING.md.
-->

