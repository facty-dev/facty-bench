Signed-off-by: Pannaga Rao Bhoja Ramamanohara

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
/sig apps                                                                                                                                                                                                        
/sig scheduling 


#### What this PR does / why we need it:

This PR integrates the Workload and PodGroup APIs with the Deployment and ReplicaSet controllers to support workload-aware scheduling for Deployments, as defined in KEP-6276. 

When the `WorkloadWithDeployment` feature gate is enabled, Deployments can express scheduling requirements through `.spec.scheduling`, including gang scheduling, topology constraints, disruption modes, and shared resource claims.

#### Which issue(s) this PR is related to:

- Enhancement: https://github.com/kubernetes/enhancements/issues/6276                                                                                                                                            
- Updated KEP: https://github.com/kubernetes/enhancements/pull/6455 

#### Special notes for your reviewer:

#### Does this PR introduce a user-facing change?
<!--
If no, just write "NONE" in the release-note block below.
If yes, a release note is required:
Enter your extended release note in the block below. If the PR requires additional action from users switching to the new release, include the string "action required".

For more information on release notes see: https://git.k8s.io/community/contributors/guide/release-notes.md
-->
```release-note
Added Alpha support for workload-aware scheduling in Deployments through `.spec.scheduling`, including gang scheduling, topology constraints, disruption modes, and shared resource claims. This functionality requires the `WorkloadWithDeployment` feature gate, which is disabled by default.
```

#### AI usage disclosure:
YES. AI assisted with reviewing this PR and writing and fixing unit tests. The author is responsible for all submitted changes.
