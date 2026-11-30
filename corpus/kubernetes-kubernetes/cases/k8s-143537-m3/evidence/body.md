#### What type of PR is this?
/kind feature

#### What this PR does / why we need it:
Third of four PRs splitting #143128. A resumed gang Job is scheduled as a new gang instead of reusing the PodGroup from before the suspend.

- On suspend, delete the PodGroup the Job controls, with a UID precondition, and emit a `PodGroupDeleted` event. This applies to both root and delegated Jobs. The Workload is kept, and a PodGroup the Job doesn't control is left alone.
- On resume, recreate the PodGroup from the retained Workload. Pod creation waits, with a requeue, while the old PodGroup is still terminating, so new pods never join the old gang. 
- A Job created suspended gets its Workload right away and its PodGroup when it is resumed.
- Scheduling objects are not touched while pod expectations are unsatisfied, the Job is being deleted, or it already has a SuccessCriteriaMet/FailureTarget condition.
- A gang resized while suspended updates the retained Workload first, so the PodGroup created on resume has the new minCount directly.
- A suspended delegated Job deletes its PodGroup even if the external Workload or template is gone.
- The PodGroup deletion is recorded in the controller's consistency store, so a quick resume waits for the informer to observe the terminating PodGroup instead of reusing it.
- A Workload is only created for a Job that has never run (no pods, no startTime, no finished pods); after that only the PodGroup can be recreated.

#### Which issue(s) this PR is related to:

KEP: https://github.com/kubernetes/enhancements/issues/5547

#### Special notes for your reviewer:
Stacked on #143536. Only the last commit is new in this PR.

#### Does this PR introduce a user-facing change?

```release-note
Suspending a Job deletes the PodGroup only, the Workload stays. On resume, the controller creates a new PodGroup before creating pods, so the Job is scheduled as a new gang.
```

#### AI usage disclosure:
"YES", it helped with code and tests while I updated, tested, and reviewed the code and added more tests.