#### What type of PR is this?

/kind feature

#### What this PR does / why we need it:

##### Problem

The resource managers allocate inside the Topology Manager admit handler, so a resize changes the
CPU Manager state before the other admit handlers decide and before the pod allocation is
persisted. If the resize is then rejected, the pod keeps running, nothing cleans the assignment up,
and the reconcile loop applies it anyway: the cpuset no longer matches the allocation, other pods
lose those CPUs, and after a kubelet restart the running pod can be rejected. Exclusive CPU resize
(KEP-5554, #140629) cannot be correct without fixing this.

##### Design

`SetAllocatedPod` stays the commit point. Admission works as today; the only addition is a
single call that tells the handlers the outcome:

1. **Admit:** the CPU Manager computes the resize on a scratch copy of its state, in memory only,
   so the real state, its checkpoint and the reconcile loop do not see it.
2. **Commit point:** the allocation manager persists the pod allocation.
3. **`CompleteAdmit(AdmitSuccess | AdmitFailure)`**, called exactly once per update admission when
   the outcome is final, on every transactional handler, also on one whose `Admit` was not called, or was called in dry run, because an earlier handler rejected the pod: on success the CPU Manager applies the CPU sets
   that the resize changes in one checkpoint write, otherwise it drops the scratch state; with
   nothing prepared it does nothing.
4. **Kubelet restart in between:** nothing about the transaction is persisted. The pod is admitted
   again with the persisted pod allocation, and the static policy handles a container whose CPU
   set size differs from its allocated request as a resize: the hints and the allocation of the
   added pod go through the resize path of the policy, in both the container and the pod scopes of
   the Topology Manager.

A resize therefore never takes effect unless its allocation is persisted.

Dry run (#144040) works with the transaction. After an update is rejected, other than as infeasible, the remaining handlers run in dry run: the Topology Manager only computes the hints, and the CPU Manager computes them on the scratch state, which CompleteAdmit(AdmitFailure) then drops. Dry run does not replace the transaction. It only tells handlers that the update is already rejected, so they must not cause side effects. It gives no point at which an admitted update can take effect. The transaction does: Admit prepares the assignment on the scratch state, and CompleteAdmit(AdmitSuccess) applies it with one checkpoint write, only after every handler has admitted the update and SetAllocatedPod has persisted it.

Update (Resize):
<img width="4006" height="8554" alt="resize_proposed_v3 2" src="https://github.com/user-attachments/assets/43e60570-34ea-457b-9d94-853c0e06e2bb" />

Pod addition (also readmission after a kubelet restart):
<img width="3810" height="5048" alt="add_proposed_v3 2" src="https://github.com/user-attachments/assets/08a4ec37-0818-4ca0-9871-c44b8f69cbf7" />

##### Accepted risk

A resize interrupted by a kubelet restart (step 4) is completed when its pod is admitted again. This
can fail, although the same resize was admitted before the restart, only if all of the following
happen:
1. the kubelet stops in the short window after the allocation manager persisted the pod allocation
   of the resize, and before `CompleteAdmit` committed it to the CPU Manager state;
2. a new pod, not admitted before the restart, appears on the node, for example from a new static
   pod manifest;
3. the new pod is admitted before the resized pod. #143755 admits the previously admitted pods
   before new pods within each batch from one pod source, so this needs either a new pod from
   another source that is handled first, or a source that does not deliver the resized pod in its
   first batch, for example a static pod whose manifest cannot be read at first
   (https://github.com/kubernetes/kubernetes/pull/143755#issuecomment-6610390035);
4. the new pod takes CPUs that the resize needs. Free CPUs do not have to run out: it is enough to
   take the CPUs on the NUMA node or the cores that the resize needs, including a NUMA node
   required by the hints of another hint provider, such as the Memory Manager.

The running pod is then rejected when it is admitted again, by the restricted and single-numa-node
Topology Manager policies or when the policy fails to allocate the resize, or it gets the resize
with a worse alignment. The new pod is admitted instead.

The ordering gap is not specific to exclusive CPUs, but it matters more here: the allocation
manager only counts CPUs, while the CPU Manager needs specific CPUs on specific NUMA nodes and
cores. Persisting the prepared resize and applying it on `Start`, before any pod is admitted, as
the previous revision of this PR did, closes the gap, at the cost of a checkpoint change and of
passing the pod allocation to the CPU Manager. Since all four conditions must happen at the same
time, this PR accepts the risk instead. The conditions and the consequences are also documented on
`resizeTransaction` in `pkg/kubelet/cm/cpumanager/admit_transaction.go`.

##### History

This PR first held a revision (v2) that kept the pending resize in the CPU Manager checkpoint and
resolved it on `Start`; the review comments made before the update refer to it.

v2 was a simplified version of #143202, which ran resize admission as a two-phase commit with three
calls (`StageAdmit`, `CommitAdmit`, `AbortAdmit`). Following its review
(summary: https://github.com/kubernetes/kubernetes/pull/143202#issuecomment-6408429549):
- the durable record moved from `StageAdmit` into `Admit`, and commit and abort became one call with
  a result;
- `CompleteAdmit` returns no error: after the commit point a failure can only be a bug, so it is
  logged;
- the checkpoint held a single pending resize instead of a map, as only one admission runs at a
  time.

The current revision (v3) follows the review of v2:
- the pending resize is no longer persisted, the scratch state is kept in memory only
  (https://github.com/kubernetes/kubernetes/pull/143400#discussion_r4395333435);
- a resize interrupted by a restart is completed when its pod is admitted again, instead of on
  `Start`, so the pod allocation is no longer passed to the CPU Manager on `Start`
  (https://github.com/kubernetes/kubernetes/pull/143400#discussion_r4395319989). #140629 does not
  need it either: its feasibility check now uses the CPU Manager state
  (https://github.com/kubernetes/kubernetes/pull/140629#discussion_r4273503536);
- the readmission order is fixed separately in #143755, which admits the previously admitted pods
  before new pods
  (https://github.com/kubernetes/kubernetes/pull/143400#discussion_r4445003146,
  https://github.com/kubernetes/kubernetes/pull/143400#discussion_r4448229091);
- `Policy.VerifyPendingResize` is gone: the policy decides about a readmitted pod in its resize
  path.

v3.1 is rebased on #143919, which renamed the resize operation to the update operation and the
pending resizes to pending allocations. The transaction now runs for every pod update, such as a
resize. An update that is not a resize does not change any CPU set, so nothing is written, and the
behavior does not change.

v3.2 is rebased on #144040, which added rejection types and dry run, and renamed `SetAllocatedResources` to `SetAllocatedPod`. The transaction logic does not change: a dry run always ends with `AdmitFailure`, so whatever it prepared is dropped.

##### Behavior on its own

The static and none policies skip the update operation today, so the scratch state stays unchanged
and nothing is applied. The checkpoint format does not change.

One case changes: with the static policy, a container whose CPU set size differs from its request
when the pod is admitted again (today after a kubelet restart following a resize admitted with
`InPlacePodVerticalScalingExclusiveCPUs` enabled) used to get empty hints, so the restricted and
single-numa-node Topology Manager policies rejected the running pod. It now gets no hint
preference and keeps its CPU assignment, as the other Topology Manager policies already did, in
both the container and the pod scopes.
Pod-level CPU sets are unchanged. The allocation of exclusive CPU resizes comes in #140629, on top
of this PR.

#### Which issue(s) this PR is related to:

KEP: https://github.com/kubernetes/enhancements/issues/5554

Related: #143755 (readmission order), #140629 (exclusive CPU resize, on top of this PR).

#### Special notes for your reviewer:

The PR is split into layers, one per commit (details in the commit messages):
1. _Add PodAdmitTransactionalHandler interface extending PodAdmitHandler_: the `lifecycle` interface
   and its contract.
2. _Run update admission as a transaction in the allocation manager_: `CompleteAdmit` after the
   commit point, and deferred on every other path, including a rejection with dry run.
3. _Forward the admit transaction to topology hint providers_: the Topology Manager forwards it to
   hint providers implementing `AdmitTransactionalHintProvider`.
4. _Prepare resizes on a scratch state in cpumanager_: the scratch state for a resize, and
   `State.CommitPendingResize`, which applies it with one checkpoint write.
5. _Handle a resized allocation as a resize when a pod is added again_: the static policy takes the
   resize path for a readmitted container whose CPU set size differs from its request, and the
   accepted risk is documented on `resizeTransaction`.

All changes are covered with unit tests.

#### Does this PR introduce a user-facing change?

```release-note
NONE
```

#### AI usage disclosure:

YES

This PR was developed with the help of AI, which was used to:
* draw sequence diagrams of the current and proposed flows;
* assist with the implementation and the unit tests;
* fix grammar and typos in commit messages, the PR description and comments.

I reviewed every change made by AI, and modified or rewrote the code, tests, naming and commit
messages where I disagreed. I take responsibility for all the submitted changes.
