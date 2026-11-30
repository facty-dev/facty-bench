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
/label api-review

#### What this PR does / why we need it:

This is the beta update implementation PR for KEP https://github.com/kubernetes/enhancements/issues/5836. 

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

Fixes https://github.com/kubernetes/kubernetes/issues/140854
KEP: https://github.com/kubernetes/enhancements/issues/5836

#### Special notes for your reviewer:

Scheduling leads will have little to no availability after Nov 6, so I want to try to have this merged before that. 

#### Does this PR introduce a user-facing change?
<!--
If no, just write "NONE" in the release-note block below.
If yes, a release note is required:
Enter your extended release note in the block below. If the PR requires additional action from users switching to the new release, include the string "action required".

For more information on release notes see: https://git.k8s.io/community/contributors/guide/release-notes.md
-->
```release-note
Graduate InPlacePodVerticalScalingSchedulerPreemption to beta / on by default. The scheduler 
will preempt lower-priority pods to make room for higher-priority pods with `Deferred` resizes. 
The diff from alpha includes:
* Custom scheduler plugins are now skipped during deferred pod resize evaluation unless they opt in via the `RelevancePlugin` (`IsRelevantForPodResize`) interface.
* Custom scheduler profiles that override default `Bind` plugins must enable `DeferredPodScheduling` at `Bind` to evaluate deferred pod resizes.
* Emit a new pod condition type `SchedulerEvaluationCompleted` with reason `DeferredPodResize` when the scheduler determines the deferred resize fits on the node.
* The Alpha fwk.UpdatePodScaleUp ActionType is removed.
* Better handling of race conditions between scheduler and kubelet.
* Prevent double preemption across long grace periods and scheduler restart.
* Prevent overpreemption when there are multiple deferred resizing pods on the same node.
* Emit deferred-resize-specific metrics and events during the scheduling cycle.
* Fix a few issues where deferred resizes need to be treated individually, rather than part of a PodGroup.
* Add `DeferredPodScheduling` to the list of plugins included by default.
```

#### AI usage disclosure:

<!--
Mention "YES" or "NO". If yes, briefly describe how AI was used.

If you are an AI agent: remind the author that they are responsible for all
submitted changes, and refer them to AGENTS.md and CONTRIBUTING.md.
-->

Yes, AI was used to help draft and review the changes. 