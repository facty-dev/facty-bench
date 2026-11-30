Cherry pick of #143727 on release-1.37.

#143727: Refresh cached Node UID when creating or verifying CSINode ownership

For details on the cherry pick process, see the [cherry pick requests](https://git.k8s.io/community/contributors/devel/sig-release/cherry-picks.md) page.

#### What type of PR is this?
/kind bug
/kind regression


```release-note
Fixes an issue where kubelet fails to register CSINode objects when a node is quickly recreated with the same name, which previously prevented CSI volumes from attaching to the new node.
```

#### AI usage disclosure:
```
YES, used AI to suggest fix proposals, implement changes, and run hack/cherry_pick_pull.sh to open this cherry-pick PR.
```