#### What type of PR is this?

/kind feature

#### What this PR does / why we need it:
The last and fourth PR splitting #143128. Adds metric for the Job controller's Workload and PodGroup API calls, and e2e coverage for the whole feature.

- job_scheduling_object_syncs_total: the number of Workload and PodGroup create, update and delete calls made by the Job controller.
- e2e tests

#### Which issue(s) this PR is related to:

KEP: https://github.com/kubernetes/enhancements/issues/5547

#### Special notes for your reviewer:
Stacked on #143537. Only the last commit is new in this PR.

#### Does this PR introduce a user-facing change?
```release-note
Added the `job_scheduling_object_syncs_total` metric to the Job controller. It counts the Workload and PodGroup create, update, and delete API calls made by the controller, labeled by kind, action, and result.
```

#### AI usage disclosure:
"YES", helped with code and tests while I updated, tested, and reviewed the code and added more tests.