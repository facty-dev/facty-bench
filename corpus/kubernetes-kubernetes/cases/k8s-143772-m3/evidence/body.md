Cherry pick of #143727 on release-1.36.

#143727: Refresh cached Node UID when creating or verifying CSINode ownership

For details on the cherry pick process, see the [cherry pick requests](https://git.k8s.io/community/contributors/devel/sig-release/cherry-picks.md) page.

#### What type of PR is this?
/kind bug
/kind regression

#### Special notes for your reviewer:
Resolved minor cherry-pick conflict in `nodeinfomanager.go` and `nodeinfomanager_test.go` due to `UpdateCSINodeStorageHealth` (`CSIVolumeHealth`), which was introduced in 1.37; adapted the non-deletion subtest to exercise `UpdateCSIDriver`.

```release-note
Fixes an issue where kubelet fails to register CSINode objects when a node is quickly recreated with the same name, which previously prevented CSI volumes from attaching to the new node.
```

#### AI usage disclosure:
```
YES, used AI to suggest fix proposals, implement changes, and resolve cherry-pick conflicts for release-1.36.
```
