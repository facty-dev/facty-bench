#### What type of PR is this?

/kind bug
/kind cleanup

#### What this PR does / why we need it:

We call `IsPodLevelResourcesSet` in a bunch of places where it's not necessary. In some cases it's just used where we just need a nil-check to guard an accessor. In other places, it's unnecessary because it's already factored in to resource aggregation.

A few other notable cases:
- GetResourceRequestQuantity used the check to determine whether to read from PLRs, but this causes it to return 0 for resources that aren't set in PLRs. This is particularly noticeable in the case of EphemeralStorage eviction, which calls this method to get EphemeralStorage limits, but ephemeral storage can't (currently) be set in PLRs.
- Quota: Left as is. See https://github.com/kubernetes/kubernetes/issues/143861
- These cases shouldn't ever occur with the new defaulting rules:
    - HPA: if the pod sets pod-level memory, cpu calculations change rules.
    - Scheduler: whether containers without a cpu request get the default depends on whether the pod sets pod-level memory.

#### Which issue(s) this PR is related to:

https://github.com/kubernetes/kubernetes/pull/143777#discussion_r4484212800

#### Special notes for your reviewer:

#### Does this PR introduce a user-facing change?
```release-note
Fixed kubelet eviction ranking and critical-pod preemption treating pods with pod-level resources as requesting zero for resources not set at the pod level (e.g. ephemeral-storage).
```

#### AI usage disclosure:

YES: AI written, human reviewed

/sig node
/assign @ndixita
/cc @liggitt 