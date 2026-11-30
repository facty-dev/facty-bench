#### What type of PR is this?

/kind bug

#### What this PR does / why we need it:

On a failed SPDY upgrade (e.g. `kubectl exec` into a non-running container), `NewConnection` closes `resp.Body` but never the raw conn dialed in `RoundTrip`, leaking a socket in `CLOSE_WAIT` per attempt. This closes it on the failure path only; the success path is unchanged.

Continues stale #135257 by @novahe (co-author). The regression test now asserts `net.ErrClosed` with a read deadline, so it fails fast instead of hanging when the conn leaks.

#### Which issue(s) this PR is related to:

Fixes #135245
Supersedes #135257

#### Special notes for your reviewer:

Re #136256: SPDY is still used for older kubelets, clusters with `ExtendWebSocketsToKubelet` disabled, `kubectl port-forward`, and client-go's SPDY executor.

#### Does this PR introduce a user-facing change?

```release-note
Fixed a socket leak when a SPDY upgrade fails (e.g. `kubectl exec` into a non-running container), which left connections in CLOSE_WAIT on kube-apiserver.
```

#### AI usage disclosure:

YES an AI assistant helped investigate the issue and tighten the test.
All changes reviewed and verified by me.
