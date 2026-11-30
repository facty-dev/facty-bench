#### What type of PR is this?

/kind feature

#### What this PR does / why we need it:

Adds a new certificate signer for Kubernetes services.

#### Which issue(s) this PR is related to:

KEP: https://github.com/kubernetes/enhancements/issues/6283

#### Special notes for your reviewer:

#### Does this PR introduce a user-facing change?
```release-note
A new signer is added to the platform - `kubernetes.io/service-serving`. This signer can be used to automatically sign serving certificates for Pods. A pod can request its own FQDN to be added to the certificate's DNS SAN, or it can refer service(s) whose FQDNs will be used as certificate DNS SANs, or both.

Useful for components that can benefit from broad in-cluster serving trust, like webhooks and APIServices.

Feature-gated by `KubeServingCertificatesSigner`.
```

#### AI usage disclosure:

YES, I populated unit test cases with AI after I've prepared all the skeletons and utility functions for it, and reviewed the test cases afterwards.
