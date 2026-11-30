#### What type of PR is this?

/kind feature
/kind api-change

#### What this PR does / why we need it:

This PR implements [KEP-6063](https://github.com/kubernetes/enhancements/issues/6063): per-pod PID limits via `spec.resources.limits.pids,` gated behind the `PerPodPIDLimit` feature gate (Alpha, disabled by default).

- Node-level `--pod-pids-limit` today applies the same limit to every pod; a single misbehaving pod can consume PIDs up to that limit, affecting co-located workloads.
- This PR lets individual pods declare their own PID limit in the range [128, 16384]. The kubelet enforces min(node podPidsLimit, pod pids limit) on the pod cgroup.
- A `PIDLimitCapped` warning event is emitted when the pod's requested limit exceeds the node's.
- PIDs is limit-only: no requests.pids, no defaulting, no QOS/quota/scheduling impact.
- Requires `cgroupsv2;` fail-closed on cgroupsv1, Windows, and unsupported platforms.
- Rejected in LimitRange to avoid breaking normal workloads.
- Node Declared Features advertises capability for scheduler placement.

#### Which issue(s) this PR is related to:

Enhancements: kubernetes/enhancements#6063
KEP: kubernetes/enhancements#6064

#### Special notes for your reviewer:

- PIDs is the first pod-level resource that is limit-only. The `limitOnlyPodLevelResources` set and `hasAccountablePodLevelResource()` guards ensure pids-only pods don't enter pod-level CPU/memory code paths.

- `PodLevelResourcesFixKubeletQOSClass` dependency prevents incorrect QOS classification through the legacy kubelet QOS derivation path.

#### Does this PR introduce a user-facing change?

```release-note
Add per-pod PID limits (Alpha, PerPodPIDLimit feature gate). Users can set spec.resources.limits.pids to limit the total number of processes in a pod. The effective limit is min(node podPidsLimit, pod pids limit). Requires cgroupsv2 and the PodLevelResources feature gate.
```

/sig node
/cc @haircommander @ngopalak-redhat 