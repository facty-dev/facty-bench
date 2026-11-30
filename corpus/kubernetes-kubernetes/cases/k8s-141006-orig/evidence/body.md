Cherry pick of #140882 on release-1.36.

#140882: kubelet: detach probe workers from the pod sync context

For details on the cherry pick process, see the [cherry pick requests](https://git.k8s.io/community/contributors/devel/sig-release/cherry-picks.md) page.

#### Not a clean pick

The fix itself (`prober_manager.go`) is unmodified. The regression test needed one adaptation, in its own commit so it is easy to review separately: `cleanup()` takes `*testing.T` on this branch rather than `ktesting.TB`, so the `SyncTest` wrapper does not compile. The test now calls `ktesting.Init(t)` directly, which is how every other test in that file is already written here.

Verified on this branch: `go test ./pkg/kubelet/prober/...` passes with the fix and fails without it (`Probe errored ... err="context canceled"`), so the regression test is meaningful here and not vacuously green.

Affected range on this branch is v1.36.3 and later. v1.36.0 through v1.36.2 happen to be unaffected: they allocated a fresh sync context per sync, so the context the probe worker captured in AddPod was not the one pod_workers.go cancelled at teardown. #140066 (cherry-pick of #139850) restored context reuse and re-armed this bug along with it.

```release-note
Fixed a 1.35+ regression where exec readiness probes stopped executing (failing with "context canceled") once a pod began graceful termination, leaving the pod's Ready condition frozen during shutdown.
```
