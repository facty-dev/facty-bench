#### What type of PR is this?

/kind bug

#### What this PR does / why we need it:

When a manifest-based admission config (KEP-5793) has invalid content, the loader returned no content hash, so the reload path never remembered it had already seen that content. One atomic write of a bad manifest recorded about 5 failures (one per fsnotify event), then 1 more every minute while the file stayed. Restoring the last good manifests matched the stored good hash, so no success was recorded and the failure timestamp stayed newer than the success one.

- Loaders now return the content hash together with parse and validation errors, and an empty hash when the content could not be read. Error strings are unchanged.
- The policy and webhook sources record one failure per changed invalid content and skip identical content on later events and polls. Reverting to valid content records a success without recompiling.
- Read errors still record a failure every time and clear the remembered hash, so recovery records a success. This differs from authentication config reload, which leaves its tracker alone on read errors. Invalid-content deduplication matches it.
- Metric names, labels and the ALPHA level are unchanged. The boot load still counts as a success.

#### Which issue(s) this PR is related to:

KEP: https://github.com/kubernetes/enhancements/issues/5793

#### Special notes for your reviewer:

Unit tests cover a single bad write, bad content left across polls, revert to last good, a good change after a failure, and read-error recovery. The loader tests assert a non-empty hash with an error for invalid content and an empty hash for unreadable content. One source test goes through the real loader with files on disk. The static admission integration tests in `test/integration/apiserver/cel` and `test/integration/apiserver/admissionwebhook` pass.

An empty manifest directory is a successful read with an empty hash and no error, so the sources treat the content as unreadable only when the hash is empty and there is an error.

Cherry-pick candidate for release-1.37. The staging code is the same there. The pkg loaders differ on that branch (they also run declarative validation), but that validation runs inside the accept callbacks that are now wrapped, so the fix still applies. The pkg loader test files will need a small manual resolve.

If a later file cannot be read while an earlier one has invalid YAML, the read error now wins. Both record a failure and retry.

#### Does this PR introduce a user-facing change?

```release-note
Fixed kube-apiserver manifest-based admission reload metrics: apiserver_manifest_admission_config_controller_automatic_reloads_total{status="failure"} now counts an invalid manifest change once instead of once per filesystem event and once per minute while it stays in place, and restoring valid manifests now records a successful reload.
```