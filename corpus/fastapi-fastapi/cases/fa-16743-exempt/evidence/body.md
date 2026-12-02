Bumps [opentelemetry-api](https://github.com/open-telemetry/opentelemetry-python) from 1.45.1 to 1.45.2.
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/open-telemetry/opentelemetry-python/releases">opentelemetry-api's releases</a>.</em></p>
<blockquote>
<h2>Version 1.45.2/0.66b2</h2>
<p>This is a patch release on the previous 1.45.1/0.66b1 release, fixing the issue(s) below.</p>
<h3>Added</h3>
<ul>
<li><code>opentelemetry-sdk</code>, <code>opentelemetry-configuration</code>, <code>opentelemetry-exporter-prometheus</code>: enforce metric cardinality limits (default 2000) with the <code>otel.metric.overflow</code> attribute, configurable through <code>View(aggregation_cardinality_limit=...)</code>, reader <code>cardinality_limits</code> and declarative configuration (<a href="https://redirect.github.com/open-telemetry/opentelemetry-python/pull/5809">#5809</a>)</li>
</ul>
<h3>Fixed</h3>
<ul>
<li><code>opentelemetry-api</code>: limit <code>traceparent</code> header length to 512 characters in <code>TraceContextTextMapPropagator</code> during extraction (<a href="https://redirect.github.com/open-telemetry/opentelemetry-python/pull/5818">#5818</a>)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/open-telemetry/opentelemetry-python/blob/main/CHANGELOG.md">opentelemetry-api's changelog</a>.</em></p>
<blockquote>
<h2>Version 1.45.2/0.66b2 (2026-10-29)</h2>
<h3>Added</h3>
<ul>
<li><code>opentelemetry-sdk</code>, <code>opentelemetry-configuration</code>,
<code>opentelemetry-exporter-prometheus</code>: enforce metric cardinality limits
(default 2000) with the <code>otel.metric.overflow</code> attribute, configurable
through <code>View(aggregation_cardinality_limit=...)</code>, reader
<code>cardinality_limits</code> and declarative configuration
(<a href="https://redirect.github.com/open-telemetry/opentelemetry-python/pull/5809">#5809</a>)</li>
</ul>
<h3>Fixed</h3>
<ul>
<li><code>opentelemetry-api</code>: limit <code>traceparent</code> header length to 512 characters in
<code>TraceContextTextMapPropagator</code> during extraction
(<a href="https://redirect.github.com/open-telemetry/opentelemetry-python/pull/5818">#5818</a>)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/open-telemetry/opentelemetry-python/commit/ad755945ad69008219e661c33ff1d72ff1bbcb51"><code>ad75594</code></a> [release/v1.45.x-0.66bx] Prepare release 1.45.2/0.66b2 (<a href="https://redirect.github.com/open-telemetry/opentelemetry-python/issues/5862">#5862</a>)</li>
<li><a href="https://github.com/open-telemetry/opentelemetry-python/commit/78123a2755c907c602e02352aebed4be86aa5350"><code>78123a2</code></a> [release/v1.45.x-0.66bx] Backport metric cardinality limits and traceparent p...</li>
<li>See full diff in <a href="https://github.com/open-telemetry/opentelemetry-python/compare/v1.45.1...v1.45.2">compare view</a></li>
</ul>
</details>
<br />


[![Dependabot compatibility score](https://dependabot-badges.githubapp.com/badges/compatibility_score?dependency-name=opentelemetry-api&package-manager=uv&previous-version=1.45.1&new-version=1.45.2)](https://docs.github.com/en/github/managing-security-vulnerabilities/about-dependabot-security-updates#about-compatibility-scores)

Dependabot will resolve any conflicts with this PR as long as you don't alter it yourself. You can also trigger a rebase manually by commenting `@dependabot rebase`.

[//]: # (dependabot-automerge-start)
[//]: # (dependabot-automerge-end)

---

<details>
<summary>Dependabot commands and options</summary>
<br />

You can trigger Dependabot actions by commenting on this PR:
- `@dependabot rebase` will rebase this PR
- `@dependabot recreate` will recreate this PR, overwriting any edits that have been made to it
- `@dependabot show <dependency name> ignore conditions` will show all of the ignore conditions of the specified dependency
- `@dependabot ignore this major version` will close this PR and stop Dependabot creating any more for this major version (unless you reopen the PR or upgrade to it yourself)
- `@dependabot ignore this minor version` will close this PR and stop Dependabot creating any more for this minor version (unless you reopen the PR or upgrade to it yourself)
- `@dependabot ignore this dependency` will close this PR and stop Dependabot creating any more for this dependency (unless you reopen the PR or upgrade to it yourself)
You can disable automated security fix PRs for this repo from the [Security Alerts page](https://github.com/fastapi/fastapi/network/alerts).

</details>