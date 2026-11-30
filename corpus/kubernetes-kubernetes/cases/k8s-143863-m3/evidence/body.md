
#### What type of PR is this?

/kind feature

#### What this PR does / why we need it:

A follow-up to #143536, as requested in review.

On Job update, `ValidateJobUpdate` now rejects adding, removing, or updating `scheduling.k8s.io/workload-name`, `scheduling.k8s.io/group-template-name`, and `scheduling.k8s.io/parent-compositepodgroup` annotations. 
The rule that both delegation annotations are set together still applies on Job create and on CronJob `jobTemplate`. 

#### Which issue(s) this PR is related to:
KEP: https://github.com/kubernetes/enhancements/issues/5547

#### Special notes for your reviewer:

#### Does this PR introduce a user-facing change?
```release-note
Validate Job delegation annotations (`scheduling.k8s.io/workload-name`, `scheduling.k8s.io/group-template-name`, `scheduling.k8s.io/parent-compositepodgroup`) are immutable after the Job is created.
```

#### AI usage disclosure:
"YES", I helped with code and tests while I updated, tested, and reviewed the code and added more tests.