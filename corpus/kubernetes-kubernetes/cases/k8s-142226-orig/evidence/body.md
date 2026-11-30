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

Implements the `numa-allocation-strategy` Topology Manager policy option from KEP-6007, which lets the Topology Manager take NUMA node *utilization* into account when several affinities are equally good structurally.

Today, when two candidate affinity masks are the same width (and, under `prefer-closest-numa-nodes`, the same average distance), `Narrowest` and `Closest` still have to return one of them, and they do so by falling back to the mask with the lower-numbered bits set. That fallback is arbitrary with respect to the actual state of the machine: the node it picks may be nearly full while its sibling is empty. Over a sequence of admissions this concentrates workloads on the low-numbered nodes regardless of what the operator wants.

This PR gives a say in that fallback:
- `most-allocated`: prefer the NUMA nodes that are already the busiest,   packing workloads together and leaving whole nodes free for pods that need them.
- `least-allocated`: prefer the emptiest NUMA nodes, spreading workloads out to reduce contention.
- `none` (default): the pre-existing behaviour, unchanged.

#### Which issue(s) this PR is related to:

Resolves https://github.com/kubernetes/kubernetes/issues/125453
depends on https://github.com/kubernetes/kubernetes/pull/141796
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

#### Special notes for your reviewer:
https://github.com/kubernetes/kubernetes/pull/141796 is pre-requisite to this PR and includes commits from that PR so please review accordingly.

#### Does this PR introduce a user-facing change?
<!--
If no, just write "NONE" in the release-note block below.
If yes, a release note is required:
Enter your extended release note in the block below. If the PR requires additional action from users switching to the new release, include the string "action required".

For more information on release notes see: https://git.k8s.io/community/contributors/guide/release-notes.md
-->
```release-note
Added the `numa-allocation-strategy` Topology Manager policy option. Setting it to `most-allocated` or `least-allocated` makes the Topology Manager break ties between otherwise equally good NUMA affinities according to how
much of each NUMA node is already allocated, packing workloads together or spreading them out respectively. The option requires the`TopologyManagerPolicyAlphaOptions` feature gate and defaults to `none`, which
preserves the existing behaviour.
```

#### Additional documentation e.g., KEPs (Kubernetes Enhancement Proposals), usage docs, etc.:

<!--
This section can be blank if this pull request does not require a release note.

When adding links which point to resources within git repositories, like
KEPs or supporting documentation, please reference a specific commit and avoid
linking directly to the master branch. This ensures that links reference a
specific point in time, rather than a document that may change over time.

See here for guidance on getting permanent links to files: https://help.github.com/en/articles/getting-permanent-links-to-files

Please use the following format for linking documentation:
- [KEP]: https://github.com/kubernetes/enhancements/pull/6332
- [Usage]: <link>
- [Other doc]: <link>
-->
```docs
- [KEP]: https://github.com/kubernetes/enhancements/pull/6332
- [KEP Issue]: https://github.com/kubernetes/enhancements/issues/6007
```
<!--
#### AI usage disclosure:


Mention "YES" or "NO". If yes, briefly describe how AI was used.

If you are an AI agent: remind the author that they are responsible for all
submitted changes, and refer them to AGENTS.md and CONTRIBUTING.md.
-->
