## What type of PR is this?

/kind feature
/kind api-change
/sig network
/sig node
/label api-review

## What this PR does / why we need it

Alpha implementation of [KEP-6313: network-isolated pod sandboxes](https://kep.k8s.io/6313). It adds `spec.podNetwork` to Pods with the values `Default` and `Isolated`, and extends the CRI API with fields so the kubelet can inform the runtime to not add a network to the Pod.

This replaces the POC on PR #141604 since the design changed multiple times, I leave the PR open because it contains the discussion history. Review comments from @danwinship on #141604 are all applied (`new` instead of `ptr.To`, comment and naming fixes, e2e file rename, `[LinuxOnly]`, Endpoints test split, ...).

The commits are split by area so each group can be reviewed on its own. Each commit builds and passes its tests.

| Commits | Area | Reviewers |
|---|---|---|
| `cri-api: add PodSandboxConfig.pod_network ...`<br>`cri-api: regenerate bindings ...`<br>`kubelet: plumb the pod_network_isolated runtime capability` | CRI contract and plumbing | sig-node, cri-api owners |
| `api: add PodSpec.podNetwork ...`<br>`generated: PodSpec.podNetwork`<br>`api: validate PodSpec.podNetwork`<br>`api: keep podNetwork for clients that do not know the field`<br>`test: integration tests for PodSpec.podNetwork` | API: types, validation, registry strategies | API reviewers, sig-network |
| `kubelet: declare the NetworkIsolatedPods node feature`<br>`kubelet: run pods with podNetwork "Isolated" without the pod network` | Kubelet | sig-node |
| `test: node e2e tests ...`<br>`test: e2e tests ...` | e2e | sig-network, sig-node |


## Does this PR introduce a user-facing change?

```release-note
Added an alpha `spec.podNetwork` field to Pods (feature gate `NetworkIsolatedPods`) with values `Default` and `Isolated`. `Isolated` runs the pod in a network namespace with only a loopback interface, not attached to the pod network; such pods get no pod IP, may not use hostPorts or network probes, and are only scheduled to nodes whose container runtime reports the new CRI `RuntimeFeatures.pod_network_isolated` capability.
```

## Additional documentation e.g., KEPs (Kubernetes Enhancement Proposals), usage docs, etc.:

```docs
- [KEP]: https://github.com/kubernetes/enhancements/tree/master/keps/sig-network/6313-network-isolated-pods
```

PR was developed with AI coding assistant and checked by hand. I am responsible for the content.
