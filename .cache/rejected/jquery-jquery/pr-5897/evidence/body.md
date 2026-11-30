Bumps [undici](https://github.com/nodejs/undici) to 7.29.0 and updates ancestor dependency [release-it](https://github.com/release-it/release-it). These dependencies need to be updated together.

Updates `undici` from 7.28.0 to 7.29.0
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/nodejs/undici/releases">undici's releases</a>.</em></p>
<blockquote>
<h2>v7.29.0</h2>
<h2>⚠️ Security fixes</h2>
<h3>High severity</h3>
<ul>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-4cwx-7wf7-3272">GHSA-4cwx-7wf7-3272</a>: malformed qualified <code>private</code> Cache-Control directives could cause cross-user information disclosure in shared caches or a parse-time crash. The cache parser now treats empty qualified directives conservatively and safely handles mixed qualified and unqualified directives. Fixed by <a href="https://github.com/nodejs/undici/commit/9f10f1e9bfcc68b5c8b53d0459cb6d9562008fcd">9f10f1e9</a>, with regression coverage in <a href="https://github.com/nodejs/undici/commit/466e99d123b452c9ac56dea8b03ec4dcd0d98ad5">466e99d1</a>.</li>
</ul>
<h3>Medium severity</h3>
<ul>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-m8rv-5g2x-5cg5">GHSA-m8rv-5g2x-5cg5</a>: a malicious <code>type</code> property on a duck-typed blob-like HTTP/1.1 request body could inject CRLF sequences into the generated <code>content-type</code> header. Undici now coerces and validates the value before adding it to the request. Fixed by <a href="https://github.com/nodejs/undici/commit/33928bc24f742ea8422ed90d17f2e0cc83e4d09d">33928bc2</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-jr45-8vmc-qm54">GHSA-jr45-8vmc-qm54</a>: optional whitespace around <code>=</code> in qualified <code>no-cache</code> and <code>private</code> directives could bypass shared-cache restrictions and disclose authenticated data across users. Cache-Control parsing now normalizes these forms and applies conservative cache decisions. Fixed by <a href="https://github.com/nodejs/undici/commit/98011a862a248bb43c1bc5a2edcf4ee787948e95">98011a86</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-8xcm-r25x-g524">GHSA-8xcm-r25x-g524</a>: the retry interceptor could expose a stale <code>Content-Length</code> after resuming a partial response, potentially causing downstream response desynchronization, hangs, or corruption. Undici now rejects partial responses whose <code>Content-Length</code> is inconsistent with <code>Content-Range</code>. Fixed by <a href="https://github.com/nodejs/undici/commit/1b5a5312c3a7d7a30c31bf0d000b39a8a2531e1c">1b5a5312</a>, with corrected fixtures in <a href="https://github.com/nodejs/undici/commit/4a9dafb16ff43880cf590e6d9c2aeee25fbff6d7">4a9dafb1</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-v3r7-h72x-cjcm">GHSA-v3r7-h72x-cjcm</a>: unsanitized <code>domain</code> and <code>unparsed</code> values passed to <code>setCookie()</code> could inject cookie attributes. Undici now validates cookie domains, paths, and unparsed attributes more strictly. Fixed by <a href="https://github.com/nodejs/undici/commit/3bf91ddb493e853957f3a58e155326a668ab8aef">3bf91ddb</a>.</li>
</ul>
<p><strong>Full Changelog</strong>: <a href="https://github.com/nodejs/undici/compare/v7.28.0...v7.29.0">https://github.com/nodejs/undici/compare/v7.28.0...v7.29.0</a></p>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/nodejs/undici/commit/9e38fc121d2eb26086d41c7d9379b47a6fada1c5"><code>9e38fc1</code></a> Bumped v7.29.0 (<a href="https://redirect.github.com/nodejs/undici/issues/5590">#5590</a>)</li>
<li><a href="https://github.com/nodejs/undici/commit/d887e3433a939422c8858aa3892e2e478316a7d1"><code>d887e34</code></a> fix: validate coerced header values for CRLF (<a href="https://redirect.github.com/nodejs/undici/issues/5579">#5579</a>)</li>
<li><a href="https://github.com/nodejs/undici/commit/33928bc24f742ea8422ed90d17f2e0cc83e4d09d"><code>33928bc</code></a> fix: validate blob body content type</li>
<li><a href="https://github.com/nodejs/undici/commit/98011a862a248bb43c1bc5a2edcf4ee787948e95"><code>98011a8</code></a> fix(cache): harden cache directive parsing</li>
<li><a href="https://github.com/nodejs/undici/commit/4a9dafb16ff43880cf590e6d9c2aeee25fbff6d7"><code>4a9dafb</code></a> test(retry): correct broken content-range fixtures in retry-handler.js</li>
<li><a href="https://github.com/nodejs/undici/commit/1b5a5312c3a7d7a30c31bf0d000b39a8a2531e1c"><code>1b5a531</code></a> fix(retry): reject partial content length mismatch</li>
<li><a href="https://github.com/nodejs/undici/commit/466e99d123b452c9ac56dea8b03ec4dcd0d98ad5"><code>466e99d</code></a> test: cover crash on mixed unqualified and qualified private cache directives</li>
<li><a href="https://github.com/nodejs/undici/commit/9f10f1e9bfcc68b5c8b53d0459cb6d9562008fcd"><code>9f10f1e</code></a> fix: handle empty qualified private cache directive</li>
<li><a href="https://github.com/nodejs/undici/commit/3bf91ddb493e853957f3a58e155326a668ab8aef"><code>3bf91dd</code></a> fix: harden cookie domain, path, and unparsed attribute validation</li>
<li>See full diff in <a href="https://github.com/nodejs/undici/compare/v7.28.0...v7.29.0">compare view</a></li>
</ul>
</details>
<br />

Updates `release-it` from 20.2.0 to 21.0.1
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/release-it/release-it/releases">release-it's releases</a>.</em></p>
<blockquote>
<h2>Release 21.0.1</h2>
<ul>
<li>Fix regression and support --no-hooks to skip all hooks (a8888b45b1d9db40a8f8ea5ad625b15b53d78925)</li>
</ul>
<h2>Release 21.0.0</h2>
<ul>
<li>fix(ci): do not run integration on forks (<a href="https://redirect.github.com/release-it/release-it/issues/1315">#1315</a>) (1e90d9f28f08a847029ed58f8ac211028d4203ca) - thanks <a href="https://github.com/trueberryless"><code>@​trueberryless</code></a>!</li>
<li>Pin GitHub Actions to immutable commits (<a href="https://redirect.github.com/release-it/release-it/issues/1316">#1316</a>) (38355d8068ac5c0818bc183ddb39db643aeab0c3)</li>
<li>Fix npm publish workspace config resolution (<a href="https://redirect.github.com/release-it/release-it/issues/1312">#1312</a>) (3bf251f5ab4c3665397aef8a7a4db6a21e02a98f) - thanks <a href="https://github.com/cyphercodes"><code>@​cyphercodes</code></a>!</li>
<li>Add gitlab.repoId option (<a href="https://redirect.github.com/release-it/release-it/issues/1224">#1224</a>) (e4e9d0e35cbd99492c8b1a7b48e5a695951af7a2) - thanks <a href="https://github.com/microHoffman"><code>@​microHoffman</code></a>!</li>
<li>Exit successfully when no release version is available (56c70c3f1436101a9284c535bed233081af85960)</li>
<li>Support numeric GitLab repository IDs (0332c4ac4ecb8b714c8971b3953c972f59fe1f30)</li>
<li>Parse CLI arguments strictly (resolve <a href="https://redirect.github.com/release-it/release-it/issues/1196">#1196</a>) (caf77c928bfefa48339e8246261ffb8e41d70a4c)</li>
<li>fix: shell caching and working tree detection (<a href="https://redirect.github.com/release-it/release-it/issues/1317">#1317</a>) (8d1f7522ffc6afb445a00ab03357fdc7554b48ac) - thanks <a href="https://github.com/Mopsgamer"><code>@​Mopsgamer</code></a>!</li>
<li>Remove dependabot workflow (e7e04ef3fb6151324ffde438a278539fbbc24eec)</li>
<li>Fix configured GitHub proxy routing (1ed9cddf5d18d2c4107500081254cc7af22eff42)</li>
<li>Upgrade dependencies and require Node 22 (c055e7fa5b2dcaf5078d4a5c337140a5bea0ac7e)</li>
<li>Fix npm custom registry argument handling (resolve <a href="https://redirect.github.com/release-it/release-it/issues/1318">#1318</a>) (98c45c4503e1d8bad0b7c38d99f6fda380c3681e)</li>
<li>Pin GitLab releases to the current commit (resolve <a href="https://redirect.github.com/release-it/release-it/issues/1216">#1216</a>) (70ab5769852bc5a3fafe4ac193f28bd247fa067e)</li>
<li>Refresh GitHub Actions and package preview runtime (5c5513966ba2d4f1133c9b33c33850470c12a934)</li>
<li>Document v21 runtime requirements (daab8460c0f0ed7f8a97c0ef806ef506d59f7268)</li>
<li>Simplify git-cliff recipe (resolve <a href="https://redirect.github.com/release-it/release-it/issues/1195">#1195</a>) (52c89a7965d3aff0a5d2474903fc902dbde59cf5)</li>
<li>Make GitLab CA tests platform-independent (ba4326fb1a79b700a909ac6adab8bd242401971c)</li>
<li>Raise Node 22 requirement to 22.21 (df94838844154a6b885af1888af81a75d43c80d9)</li>
<li>Verify GitLab server certificates by default (c381a2d4ce1deb26a9e54ead63339c4860231bfd)</li>
<li>Update changelog for v21 (2637e8a91fb560f23686773d3f476bff20daa5ae)</li>
</ul>
<h2>Release 20.2.1</h2>
<ul>
<li>Document the draft flow for GitHub immutable releases (284e63c6d2022eaf87f9fa66373ca6ad6a942ea0)</li>
<li>Resolve dependency security alerts (3156203b614039b4e4cf63b1d4addb409606527f)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/release-it/release-it/blob/main/CHANGELOG.md">release-it's changelog</a>.</em></p>
<blockquote>
<h1>Changelog</h1>
<p>This document lists breaking changes for each major release.</p>
<p>See the GitHub Releases page for detailed changelogs: [https://github.com/release-it/release-it/releases][1]</p>
<h2>v21 (2026-07-25)</h2>
<ul>
<li>Removed support for Node.js v20 and raised the Node.js v22 minimum to v22.21.0.</li>
<li>CLI argument parsing is now strict. Unknown options, invalid booleans, and extra positional arguments are rejected.</li>
<li>GitLab server certificates are verified by default. Configure private CA or explicitly set <code>gitlab.secure</code> to <code>false</code>.</li>
</ul>
<h2>v20 (2026-03-24)</h2>
<ul>
<li>Upgraded <code>undici</code> from v6 to v7 to resolve security vulnerabilities.</li>
<li>Upgraded <code>proxy-agent</code> from v6 to v7 to fix DEP0169 (<code>url.parse()</code> deprecation).</li>
<li>Migrated from deprecated <code>inquirer</code> to <code>@inquirer/prompts</code>.</li>
<li>Bumped <code>engines.node</code> to minimum Node.js v20.19.0 (was v20.12.0).</li>
</ul>
<h2>v19 (2025-04-18)</h2>
<ul>
<li>No breaking changes (dependency party)</li>
</ul>
<h2>v18 (2025-01-06)</h2>
<ul>
<li>Removed support for Node.js v18.</li>
</ul>
<h2>v17 (2023-11-11)</h2>
<ul>
<li>Removed support for Node.js v16.</li>
</ul>
<h2>v16 (2023-07-05)</h2>
<ul>
<li>Removed support for Node.js v14.</li>
</ul>
<h2>v15 (2022-04-30)</h2>
<ul>
<li>Removed support for Node.js v10 and v12.</li>
<li>Removed support for GitLab v12.4 and lower.</li>
<li>Removed anonymous metrics (and the option to disable it).</li>
<li>Programmatic usage and plugins only through ES Module syntax (<code>import</code>)</li>
</ul>
<p>Use release-it v14 in legacy environments.</p>
<h2>v14 (2020-09-03)</h2>
<ul>
<li>Removed <code>global</code> property from plugins. Use <code>this.config[key]</code> instead.</li>
<li>Removed deprecated <code>npm.access</code> option. Set this in <code>package.json</code> instead.</li>
</ul>
<h2>v13 (2020-03-07)</h2>
<!-- raw HTML omitted -->
</blockquote>
<p>... (truncated)</p>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/release-it/release-it/commit/2a1d141c45a2ff70591fa8ed0169ee6b2a28ecba"><code>2a1d141</code></a> Release 21.0.1</li>
<li><a href="https://github.com/release-it/release-it/commit/a8888b45b1d9db40a8f8ea5ad625b15b53d78925"><code>a8888b4</code></a> Fix regression and support --no-hooks to skip all hooks</li>
<li><a href="https://github.com/release-it/release-it/commit/5e9c1934c83a7e1974f822c312ffd2e42136a1cc"><code>5e9c193</code></a> Release 21.0.0</li>
<li><a href="https://github.com/release-it/release-it/commit/2637e8a91fb560f23686773d3f476bff20daa5ae"><code>2637e8a</code></a> Update changelog for v21</li>
<li><a href="https://github.com/release-it/release-it/commit/c381a2d4ce1deb26a9e54ead63339c4860231bfd"><code>c381a2d</code></a> Verify GitLab server certificates by default</li>
<li><a href="https://github.com/release-it/release-it/commit/df94838844154a6b885af1888af81a75d43c80d9"><code>df94838</code></a> Raise Node 22 requirement to 22.21</li>
<li><a href="https://github.com/release-it/release-it/commit/ba4326fb1a79b700a909ac6adab8bd242401971c"><code>ba4326f</code></a> Make GitLab CA tests platform-independent</li>
<li><a href="https://github.com/release-it/release-it/commit/52c89a7965d3aff0a5d2474903fc902dbde59cf5"><code>52c89a7</code></a> Simplify git-cliff recipe (resolve <a href="https://redirect.github.com/release-it/release-it/issues/1195">#1195</a>)</li>
<li><a href="https://github.com/release-it/release-it/commit/daab8460c0f0ed7f8a97c0ef806ef506d59f7268"><code>daab846</code></a> Document v21 runtime requirements</li>
<li><a href="https://github.com/release-it/release-it/commit/5c5513966ba2d4f1133c9b33c33850470c12a934"><code>5c55139</code></a> Refresh GitHub Actions and package preview runtime</li>
<li>Additional commits viewable in <a href="https://github.com/release-it/release-it/compare/20.2.0...21.0.1">compare view</a></li>
</ul>
</details>
<br />


You can trigger a rebase of this PR by commenting `@dependabot rebase`.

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
You can disable automated security fix PRs for this repo from the [Security Alerts page](https://github.com/jquery/jquery/network/alerts).

</details>

> **Note**
> Automatic rebases have been disabled on this pull request as it has been open for over 30 days.
