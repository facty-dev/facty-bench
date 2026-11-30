Cherry pick of #141563 on release-1.34.

#141563: scheduler: Fix negative namespace selector evaluation

For details on the cherry pick process, see the [cherry pick requests](https://git.k8s.io/community/contributors/devel/sig-release/cherry-picks.md) page.

#### What type of PR is this?
/kind bug
/kind regression

```release-note
Fixed a 1.34+ regression in kube-scheduler evaluation of pod affinity and anti-affinity namespace selectors using negative operators, so pods in excluded namespaces no longer affect node filtering or scoring.
```