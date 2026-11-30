Cherry pick of #142035 on release-1.37.

#142035: Don't set nf_conntrack_max if it's already larger than needed

For details on the cherry pick process, see the [cherry pick requests](https://git.k8s.io/community/contributors/devel/sig-release/cherry-picks.md) page.

#### What type of PR is this?
/kind bug
/kind regression


```release-note
kube-proxy no longer tries to set the `nf_conntrack_max` sysctl if its
value is already higher than the value kube-proxy wants it to be. This
fixes a regression in 1.36 on systems where kube-proxy does not have
permission to modify the sysctls, since the new maximum value for
`nf_conntrack_max` could cause kube-proxy to now want a different
(lower) value than it had before.
```