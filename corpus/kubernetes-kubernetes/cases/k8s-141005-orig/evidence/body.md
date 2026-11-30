Cherry pick of #140882 on release-1.35.

#140882: kubelet: detach probe workers from the pod sync context

For details on the cherry pick process, see the [cherry pick requests](https://git.k8s.io/community/contributors/devel/sig-release/cherry-picks.md) page.

#### Not a clean pick

The fix itself (`prober_manager.go`) is unmodified. The regression test needed one adaptation, in its own commit so it is easy to review separately: `cleanup()` takes `*testing.T` on this branch rather than `ktesting.TB`, so the `SyncTest` wrapper does not compile. The test now calls `ktesting.Init(t)` directly, which is how every other test in that file is already written here.

Verified on this branch: `go test ./pkg/kubelet/prober/...` passes with the fix and fails without it (`Probe errored ... err="context canceled"`), so the regression test is meaningful here and not vacuously green.

v1.35.x is affected for the entire release series.

```release-note
Fixed a 1.35+ regression where exec readiness probes stopped executing (failing with "context canceled") once a pod began graceful termination, leaving the pod's Ready condition frozen during shutdown.
```
