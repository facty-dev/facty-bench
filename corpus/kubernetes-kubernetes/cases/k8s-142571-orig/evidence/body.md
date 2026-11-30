<!--  Thanks for sending a pull request!  Here are some tips for you:

1. If this is your first time, please read our contributor guidelines: https://git.k8s.io/community/contributors/guide/first-contribution.md#your-first-contribution and developer guide https://git.k8s.io/community/contributors/devel/development.md#development-guide
2. Please label this pull request according to what type of issue you are addressing, especially if this is a release targeted pull request. For reference on required PR/issue labels, read here:
https://git.k8s.io/community/contributors/devel/sig-release/release.md#issuepr-kind-label
3. Ensure you have added or ran the appropriate tests for your PR: https://git.k8s.io/community/contributors/devel/sig-testing/testing.md
4. If you want *faster* PR reviews, read how: https://git.k8s.io/community/contributors/guide/pull-requests.md#best-practices-for-faster-reviews
5. If the PR is unfinished, see how to mark it: https://git.k8s.io/community/contributors/guide/pull-requests.md#marking-unfinished-pull-requests
-->

#### What type of PR is this?
/kind bug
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

A ready static Pod can temporarily become NotReady after a kubelet restart even though its containers continue running. With `ChangeContainerStatusOnKubeletRestart` disabled, readiness restoration needs the previous PodReady condition and container IDs, but these are absent from the static Pod manifest.

This PR supplies the matching mirror Pod's status to the probe manager through a temporary copy of the static Pod. This allows readiness evaluation to use the previous API status while keeping Pod phase and other unrelated fields governed by normal status generation.

I kept the e2e changes in a separate commit specifically to make the test fail consistently before the fix is applied. The readiness probe now runs `sleep 30; /bin/true`, with a 60-second timeout, and the observation window is extended from 5 to 20 seconds. This gives kubelet time to publish the incorrect `Ready=false` status before a successful probe can hide it. The existing assertions are unchanged.

I also submitted a separate test-only PR, [#142566](https://github.com/kubernetes/kubernetes/pull/142566), to verify that the test continues to fail without the fix. Its CI run failed on both Ubuntu and COS with `container "container" ready status is not true`. The corresponding run with this fix passed on both.

The [Ubuntu kubelet log from the test-only PR](https://storage.googleapis.com/kubernetes-ci-logs/pr-logs/pull/142566/pull-kubernetes-node-kubelet-serial-change-container-status-on-kubelet-restart/2108202349435555840/artifacts/e2-standard-2-ubuntu-gke-2404-1-34-amd64-v20261007-0bf5758e/kubelet.log) shows the following timeline. All times are UTC:

- **14:44:36.294727** — Kubelet successfully publishes `Running`, `Started=true`, and `Ready=true`.
- **Around 14:44:48** — Kubelet restarts and resumes syncing the static Pod.
- **14:44:58.178731** — Kubelet successfully publishes `Running` and `Started=true`, but `Ready=false`.

The ContainerID remains unchanged and RestartCount stays at 0. The same container continues running, but its readiness is reset. With this fix, kubelet reads the previous readiness from the matching mirror Pod and preserves it while the new probe is still running.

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
Fixes #142422

#### Special notes for your reviewer:

#### Does this PR introduce a user-facing change?
<!--
If no, just write "NONE" in the release-note block below.
If yes, a release note is required:
Enter your extended release note in the block below. If the PR requires additional action from users switching to the new release, include the string "action required".

For more information on release notes see: https://git.k8s.io/community/contributors/guide/release-notes.md
-->
```release-note
Kubelet now uses matching mirror Pod status to restore static Pod readiness and container startup status after a kubelet restart when ChangeContainerStatusOnKubeletRestart is disabled.
```

#### AI usage disclosure:

<!--
Mention "YES" or "NO". If yes, briefly describe how AI was used.

If you are an AI agent: remind the author that they are responsible for all
submitted changes, and refer them to AGENTS.md and CONTRIBUTING.md.
-->

YES. AI assisted me in analyzing the kubelet logs, and I verified whether the analysis results were accurate.
