Ref https://github.com/kubernetes/enhancements/issues/6404

/kind cleanup

First part of https://github.com/kubernetes/enhancements/issues/6404. First step is replicating parts of optimistic concurrency logic from etcd3 to cacher. First stop is validating preconditions, if preconditions are failing the etcd3 will fetch data from etcd, which is exactly same behavior as cacher not passing the cachedObject. 

Next step would be to replicate whole precondition failing and fetching newest object, where difference would be etcd3 will be fetching it from etcd, while cacher will do a consistent get. Decided to start small with just precondition.

```release-note
NONE
```

/cc @wojtek-t

#### AI usage disclosure:

Yes