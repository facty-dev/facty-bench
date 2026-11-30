Cherry pick of #142607 on release-1.34.

#142607: apiserver: accept large identity header sets with Go 1.27

For details on the cherry pick process, see the [cherry pick requests](https://git.k8s.io/community/contributors/devel/sig-release/cherry-picks.md) page.

The three new files use `Copyright 2026 The Kubernetes Authors.` because release-1.34's boilerplate check requires the year. The change is otherwise identical to #142607.

#### What type of PR is this?
/kind bug
/kind regression

```release-note
kube-apiserver and other servers built on k8s.io/apiserver now accept up to 16384 request header values. Without this, Go 1.27's default of 500 rejects impersonated or proxied users with about 500 or more groups with HTTP 431. Releases built with Go 1.26 had no separate header-count limit.
```
