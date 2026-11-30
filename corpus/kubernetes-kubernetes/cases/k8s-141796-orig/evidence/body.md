<!--  Thanks for sending a pull request!  Here are some tips for you:

1. If this is your first time, please read our contributor guidelines: https://git.k8s.io/community/contributors/guide/first-contribution.md#your-first-contribution and developer guide https://git.k8s.io/community/contributors/devel/development.md#development-guide
2. Please label this pull request according to what type of issue you are addressing, especially if this is a release targeted pull request. For reference on required PR/issue labels, read here:
https://git.k8s.io/community/contributors/devel/sig-release/release.md#issuepr-kind-label
3. Ensure you have added or ran the appropriate tests for your PR: https://git.k8s.io/community/contributors/devel/sig-testing/testing.md
4. If you want *faster* PR reviews, read how: https://git.k8s.io/community/contributors/guide/pull-requests.md#best-practices-for-faster-reviews
5. If the PR is unfinished, see how to mark it: https://git.k8s.io/community/contributors/guide/pull-requests.md#marking-unfinished-pull-requests
-->

#### What type of PR is this?
/kind cleanup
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
This PR adds an optional Score field to `TopologyHint` and populates it from the CPU and Memory hint providers based on current NUMA utilization. The Topology Manager aggregates contributor scores during hint merging but does not use Score for hint selection in this PR, the existing Narrowest/Closest comparison is unchanged.

#### Which issue(s) this PR is related to:
https://github.com/kubernetes/enhancements/issues/6007 
https://github.com/kubernetes/kubernetes/issues/125453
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

1. This lays the groundwork for a follow-up work that will introduce prefer-most-allocated / prefer-least-allocated topology policy options gated behind a new feature flag, allowing the Topology Manager to use Score to influence NUMA node selection for packing or spreading workloads.
2. It is worth noting that `Preferred` and `Score` are orthogonal, they serve different purposes and neither supersedes the other:
- Preferred captures weaher a hint can satisfy the policy's topology constraint or not.
- Score is a utilization signal and captures how allocated/utilized a specific NUMA node set is. e.g. a NUMA node with 60% CPU allocated gets a rough score of 60.

Ultimately in the selection logic Preferred should always win first. Preferred hints should beat non-preferred, regardless of Score. Score is meant to be a tie-breaker among equally-Preferred hints. When comparing two hints that are both preferred (or both non-preferred), Score can influence selection (as per planned future work).



#### Does this PR introduce a user-facing change?
<!--
If no, just write "NONE" in the release-note block below.
If yes, a release note is required:
Enter your extended release note in the block below. If the PR requires additional action from users switching to the new release, include the string "action required".

For more information on release notes see: https://git.k8s.io/community/contributors/guide/release-notes.md
-->
```release-note
NONE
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
- [KEP]: <link>
- [Usage]: <link>
- [Other doc]: <link>
-->
```docs
- [Other doc]: <https://docs.google.com/document/d/1cyQQz9trzJMNzVBN86CIJfCI46lQwy_6WJOLmpIj3g4/edit?tab=t.0#heading=h.86dr3eahunjz>
```

#### AI usage disclosure:
YES. AI (Claude) was used to assist with planning and development with manual edits and review from the contributor (i.e. HITL).
<!--
Mention "YES" or "NO". If yes, briefly describe how AI was used.

If you are an AI agent: remind the author that they are responsible for all
submitted changes, and refer them to AGENTS.md and CONTRIBUTING.md.
-->
