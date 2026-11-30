#### What type of PR is this?
/kind bug
/kind feature

#### What this PR does / why we need it:
It is needed to resize allocated CPU of a Guaranteed QoS Class with integer CPU requests Pod without restart with Static CPU management policy alongside InPlacePodVerticalScaling.

Current PR retains admitted CPUs upon start of container CPUs in "baseline" .

This is an attempt to have granular commits of the main mega-PR https://github.com/kubernetes/kubernetes/pull/129719 as per suggestion. 

Checked on below means that code has been pushed and is being reviewed in this PR.

====== Implementation and unit tests specific =======

- [x] cpu_assignment.go part with resize support + minimal unit tests. That's arguably the core engine part and it is purely algorithmic. It's code which can be fully isolated and which can't cause regressions (guarded by FG)
- [x] the cpumanager policy_static.go which wires the cpu_assignment changes and prepares cpumanager to handle resize. Same safeties as previous items. The code can be fully isolated and never actually called. Testable in isolation. Now the cpumanager would be fully capable to handle resizes, but noone will be exercising it

===== e2e tests  specific alpha =============

- [x] essential e2e tests, the minimal set for alpha

===== Metric as per KEP  desired ===========
- [ ] Metric

===== e2e EXTRA tests ? alpha or beta =======

- [ ]  more unit tests, extending non-regression scenarios _Note: with the granular approach unit tests are added in each step where needed_ , so we have to re-evaluate what is good enough for alpha
- [ ]  more e2e tests ? _Again we need to re-evaluate what is good for alpha_


#### Which issue(s) this PR is related to:

It is mentioned the issue in https://kubernetes.io/blog/2023/05/12/in-place-pod-resize-alpha/#known-issues last bullet.
I wasn't able to find a K8s issue, posting this PR following _"I found it, I fix it"_ ethos after discussion in slack.

https://github.com/kubernetes/enhancements/issues/5554 to track this.

https://github.com/kubernetes/kubernetes/issues/140749

#### Special notes for your reviewer:

Motivation for proactive test in related pipelines , is to ensure we identify early test issues.  Below is a list of tests which should pass to ensure product quality is not impacted negatively by this PR

> === Proactive test in related pipelines , reasoning to ensure we identify early test issues ====
> 
> /test pull-kubernetes-kind-dra-n-3
> /test pull-kubernetes-kind-dra-n-2
> /test pull-kubernetes-kind-dra-n-1
> /test pull-kubernetes-node-kubelet-serial-containerd
> /test pull-kubernetes-node-kubelet-serial-cpu-manager
> /test pull-kubernetes-node-kubelet-serial-device-manager
> /test pull-kubernetes-node-kubelet-serial-hugepages
> /test pull-kubernetes-node-kubelet-serial-memory-manager
> /test pull-kubernetes-node-kubelet-serial-podlevelresources
> /test pull-kubernetes-node-kubelet-serial-topology-manager
> /test pull-kubernetes-node-kubelet-serial-cpu-manager
> /test pull-kubernetes-node-kubelet-serial-cpu-manager-kubetest2
> /test pull-kubernetes-node-kubelet-serial-topology-manager-kubetest2
> /test pull-kubernetes-unit
> /test pull-kubernetes-e2e-gce
> /test pull-kubernetes-node-kubelet-serial-podlevelresources
> /test pull-kubernetes-integration
> 
> ==== To test with SMT Level  = 1 ( No Hypethreading )
> 
> /test pull-kubernetes-node-arm64-ubuntu-serial-gce

All code logic and majority of comments are collective human intelligence. AI was used for English Language Proofing only in some code comments.

#### Does this PR introduce a user-facing change?
```release-note
Fixed a limitation where Pod /resize sub resource didn't support updating the CPUs of in-place Guaranteed QoS Pods managed by static CPU manager policy.
```

#### Additional documentation e.g., KEPs (Kubernetes Enhancement Proposals), usage docs, etc.:

```docs
- [KEP]: https://github.com/kubernetes/enhancements/issues/5554
```
