**What this PR does / why we need it**:

WorkloadControlledSwap (KEP-5359) for API shape for swap.

1. **`api`** : `resources.limits.swap` at container and pod level as a limit-only resource. `requests.swap` is disallowed.
2. **`kubelet`** : new `swapBehavior: WorkloadControlledSwap`. `effectiveSwapLimit` derives `memory.swap.max` from API if specified by user for both container creation and resize. Swap is also a first-class resource for in-place-resize.
3. The feature is off-by-default behind the `WorkloadControlledSwap` feature gate (alpha).

**Design Notes:**

**In-place resize decisions**

- Target limit derivation:
  * `effectiveSwapLimit(pod, container)` handles in the following order of precedence:
<table>
  <tr>
    <td>container `limits.swap` > pod `limits.swap` > node-mode  (eg: proportional calculation by LimitedSwap). </td>
  </tr>
</table>

  * `resourceRequirements.swapLimit` holds the *effective* value, so a LimitedSwap memory-request change shows up as an ordinary swap delta that is ordered and validated like any other resource.
 
- Ordering:
  * In `doPodResizeAction`: 2a swap increases (pod cgroup, then containers) -> 2b memory (unchanged) -> 2c swap decreases (containers, then pod cgroup). Reclaim from a tighter `memory.max` needs swap headroom, so no intermediate state is tighter than both endpoints.

- Validation:
  * `validateMemoryResizeAction` defers while any memory *or swap* limit (declared or recalculated) would land at or below current usage. 
  * The synthetic container in `updatePodContainerResources` pins `limits.swap`; this is needed as otherwise a cpu-only update will re-derive swap and resets it.
  * `allocation/handlers.go`: the blanket "no resize with swap" check becomes the single non-convergent case (LimitedSwap recalculating to 0 when `requests.memory == limits.memory`).

More details: see the KEP ([keps/sig-node/5359-swap-awareness-api](https://github.com/kubernetes/enhancements/blob/master/keps/sig-node/5359-swap-awareness-api/README.md).

**Testing:**

Tested as kube-env2:


| Test case | Action | Verified outcome |
| :--- | :--- | :--- |
| **1. Pod admission, defaulting, QoS** | Created `swap-guaranteed-pod` (`pod.spec.resources.limits.swap: 128Mi`, `app` `limits.swap: 64Mi`, `sidecar` without `limits.swap`) | `status.qosClass: Guaranteed`, `requests.swap` not defaulted (`<none>`), `limits.swap` persisted in `etcd` |
| **2. Negative API validation** | Submitted invalid manifests via `kubectl create` | Rejected `requests.swap` (`swap may only be specified in limits, not requests`), `overhead[swap]` (`swap may not be specified in overhead`), `initContainer` swap `256Mi > pod 128Mi`, Windows pod with `limits.swap` (`cannot be set for a windows pod`), `LimitRange[swap]`, and `ResourceQuota[swap]` |
| **3. Initial cgroup v2 actuation** | Created pod cgroup via [`cm.CgroupManager.Create`](file:///usr/local/google/home/ajaysundar/workspace/src/k8s.io/kubernetes/pkg/kubelet/cm/cgroup_manager_linux.go#L384-L426) and started containers via [`kubeGenericRuntimeManager.SyncPod`](file:///usr/local/google/home/ajaysundar/workspace/src/k8s.io/kubernetes/pkg/kubelet/kuberuntime/kuberuntime_manager.go#L1150-L1250) | Kernel `/sys/fs/cgroup/.../memory.max = 268435456` (`256Mi`), kernel `memory.swap.max = 134217728` (`128Mi`), `GetCgroupConfig(ResourceSwap) = 134217728`, `app` CRI `memory.swap.max = 67108864` (`64Mi`), `sidecar` CRI `memory.swap.max = 134217728` (`128Mi` inherited from pod) |
| **4. Live `/resize` scale-up (`2a`)** | `kubectl patch pod swap-guaranteed-pod --subresource=resize --type=strategic` (`pod: 128Mi -> 256Mi`, `app: 64Mi -> 192Mi`) | Pod cgroup raised first (`memory.swap.max = 268435456`), then `app` (`201326592`) and `sidecar` (`268435456` via inherited pod limit fan-out); `qosClass: Guaranteed` preserved |
| **5. Live `/resize` removal guard** | Patched `spec.resources.limits.swap: null` on `/resize` | Rejected by apiserver (`Forbidden: pod-level resource limits cannot be removed`) |
| **6. Live `/resize` scale-down guard (`2c` deferred)** | Patched `app: 192Mi -> 32Mi`, `pod: 256Mi -> 64Mi` while active swap usage is `100Mi` (`104857600`) | Refused with `attempting to set pod swap limit (67108864) below current swap usage (104857600)` and `attempting to set container "app" swap limit (33554432) below current swap usage (104857600)`; kernel `memory.swap.max` stayed at `268435456` and `IsPodResizeInProgress == true` |
| **7. Live `/resize` scale-down completion (`2c`)** | Dropped swap usage to `8Mi` and re-ran `SyncPod` | Container CRI limits lowered first (`app = 33554432`, `sidecar = 67108864`), then kernel pod `memory.swap.max = 67108864` (`64Mi`); `IsPodResizeInProgress == false` |

Follow up PR on e2e tests here: #143588

**What type of PR is this?**

/kind feature
/kind api-change


**Which issue(s) this PR is related to**:

KEP: kubernetes/enhancements#5359


AI disclosure: implementation and description drafted with an AI coding assistant from the KEP design; But reviewed by humans.

**Does this PR introduce a user-facing change?**

```release-note
Added the `WorkloadControlledSwap` alpha feature. When enabled, pods can declare `resources.limits.swap` at container and pod level and swap limits can be changed in place through the pod `resize` subresource.
```

**Additional documentation e.g., KEPs (Kubernetes Enhancement Proposals), usage docs, etc.**:

```docs
- [KEP-5359]: https://github.com/kubernetes/enhancements/tree/master/keps/sig-node/5359-swap-awareness-api
```
