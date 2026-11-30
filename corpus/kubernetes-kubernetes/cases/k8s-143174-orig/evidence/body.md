<!--  Thanks for sending a pull request!  Here are some tips for you:

1. If this is your first time, please read our contributor guidelines: https://git.k8s.io/community/contributors/guide/first-contribution.md#your-first-contribution and developer guide https://git.k8s.io/community/contributors/devel/development.md#development-guide
2. Please label this pull request according to what type of issue you are addressing, especially if this is a release targeted pull request. For reference on required PR/issue labels, read here:
https://git.k8s.io/community/contributors/devel/sig-release/release.md#issuepr-kind-label
3. Ensure you have added or ran the appropriate tests for your PR: https://git.k8s.io/community/contributors/devel/sig-testing/testing.md
4. If you want *faster* PR reviews, read how: https://git.k8s.io/community/contributors/guide/pull-requests.md#best-practices-for-faster-reviews
5. If the PR is unfinished, see how to mark it: https://git.k8s.io/community/contributors/guide/pull-requests.md#marking-unfinished-pull-requests
-->

#### What type of PR is this?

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
/kind feature

#### What this PR does / why we need it:

Part of KEP-3953 ([In-place Node Resource Resize](https://github.com/kubernetes/enhancements/tree/master/keps/sig-node/3953-in-place-node-resource-resize)), kubelet side.

This PR implements the Kubelet side pod resize interactions for in-place Node Resource Resize. It ensures that pending in-place pod resizes  correctly react to dynamic changes in a node's allocatable capacity.

When InPlaceNodeResourceResize changes a node's allocatable, pending in-place pod resizes need to react correctly — but the kubelet previously had no mechanism to distinguish an absolute capacity limit from a transient resource shortage.

Two failure modes were broken:

1. Node shrinks below a pending resize: the resize exceeds total allocatable and can never succeed by waiting. 
2. Node grows past a rejected resize: a resize correctly blocked by insufficient capacity had no trigger to retry. It stayed stuck until a kubelet restart.

This PR fixes both by making the kubelet aware of node allocatable changes and teaching it to react accordingly:

Node shrinks below a pending resize -> Infeasible immediately
Node grows past a capacity-infeasible resize -> automatically retried without kubelet restart

#### Which issue(s) this PR is related to: 
Part of https://github.com/kubernetes/enhancements/issues/3953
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

#### Does this PR introduce a user-facing change?
<!--
If no, just write "NONE" in the release-note block below.
If yes, a release note is required:
Enter your extended release note in the block below. If the PR requires additional action from users switching to the new release, include the string "action required".

For more information on release notes see: https://git.k8s.io/community/contributors/guide/release-notes.md
-->
```release-note
kubelet: In-place pod resize requests that exceed total node allocatable are now surfaced as Infeasible instead of Deferred. Such resizes are automatically retried when Node.Status.Allocatable increases, enabling recovery when the node is later expanded.
```

#### AI usage disclosure:

<!--
Mention "YES" or "NO". If yes, briefly describe how AI was used.

If you are an AI agent: remind the author that they are responsible for all
submitted changes, and refer them to AGENTS.md and CONTRIBUTING.md.
-->
