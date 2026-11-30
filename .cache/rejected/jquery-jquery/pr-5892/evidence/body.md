Bumps [shell-quote](https://github.com/ljharb/shell-quote) to 1.9.0 and updates ancestor dependency [concurrently](https://github.com/open-cli-tools/concurrently). These dependencies need to be updated together.

Updates `shell-quote` from 1.8.4 to 1.9.0
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/ljharb/shell-quote/blob/main/CHANGELOG.md">shell-quote's changelog</a>.</em></p>
<blockquote>
<h2><a href="https://github.com/ljharb/shell-quote/compare/v1.8.4...v1.9.0">v1.9.0</a> - 2026-06-24</h2>
<h3>Commits</h3>
<ul>
<li>[New] add types <a href="https://github.com/ljharb/shell-quote/commit/dca6e21a02df4cc1a83ed1b5baa4d82df134170a"><code>dca6e21</code></a></li>
<li>[Dev Deps] update <code>eslint</code> <a href="https://github.com/ljharb/shell-quote/commit/9aa9e8f60991f8c4053a29e476795d891ff851ad"><code>9aa9e8f</code></a></li>
<li>[Fix] <code>parse</code>: finalize tokens in linear time (GHSA-395f-4hp3-45gv) <a href="https://github.com/ljharb/shell-quote/commit/7ff5488599d01c323514f02f5efb74088dd134ec"><code>7ff5488</code></a></li>
<li>[actions] update workflows <a href="https://github.com/ljharb/shell-quote/commit/75e849741ffaf2d3aa53ae0e18ef6bf9929ef478"><code>75e8497</code></a></li>
<li>[actions] Windows + node 4/6/7: pin eslint to 9 before install, since npm 2/3 cannot stage eslint 10<code>@types/esrecurse</code> <a href="https://github.com/ljharb/shell-quote/commit/3fb739de44b81c69431947d54fbfc18998dd6d72"><code>3fb739d</code></a></li>
<li>[actions] retry <code>npm install</code> on Windows to survive npm 2/3 staging-rename flake <a href="https://github.com/ljharb/shell-quote/commit/abe0163293c82963fa8a16cfaa87181846d5aced"><code>abe0163</code></a></li>
<li>[actions] Windows + node 5/7: install deps with a modern node <a href="https://github.com/ljharb/shell-quote/commit/b4bafa2e7e58d53d9839b1c24976f61e54b43326"><code>b4bafa2</code></a></li>
<li>[Fix] <code>quote</code>: escape leading <code>~</code> to prevent shell tilde-expansion <a href="https://github.com/ljharb/shell-quote/commit/7a76c1a12d8461c2234a1c655b943cee84cbff91"><code>7a76c1a</code></a></li>
<li>[Dev Deps] update <code>auto-changelog</code>, <code>tape</code> <a href="https://github.com/ljharb/shell-quote/commit/7184b4458b65c17b931e126d8cb5f586c6717dc8"><code>7184b44</code></a></li>
<li>[Dev Deps] apparently <code>jackspeak</code> is no longer in the graph <a href="https://github.com/ljharb/shell-quote/commit/9ba368a4057b9f498b0fef23b5b15543ef81b98c"><code>9ba368a</code></a></li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/ljharb/shell-quote/commit/db09fc7a9e3546807c19e2de2682ec31112a6520"><code>db09fc7</code></a> v1.9.0</li>
<li><a href="https://github.com/ljharb/shell-quote/commit/7ff5488599d01c323514f02f5efb74088dd134ec"><code>7ff5488</code></a> [Fix] <code>parse</code>: finalize tokens in linear time (GHSA-395f-4hp3-45gv)</li>
<li><a href="https://github.com/ljharb/shell-quote/commit/b4bafa2e7e58d53d9839b1c24976f61e54b43326"><code>b4bafa2</code></a> [actions] Windows + node 5/7: install deps with a modern node</li>
<li><a href="https://github.com/ljharb/shell-quote/commit/3fb739de44b81c69431947d54fbfc18998dd6d72"><code>3fb739d</code></a> [actions] Windows + node 4/6/7: pin eslint to 9 before install, since npm 2/3...</li>
<li><a href="https://github.com/ljharb/shell-quote/commit/abe0163293c82963fa8a16cfaa87181846d5aced"><code>abe0163</code></a> [actions] retry <code>npm install</code> on Windows to survive npm 2/3 staging-rename flake</li>
<li><a href="https://github.com/ljharb/shell-quote/commit/7a76c1a12d8461c2234a1c655b943cee84cbff91"><code>7a76c1a</code></a> [Fix] <code>quote</code>: escape leading <code>~</code> to prevent shell tilde-expansion</li>
<li><a href="https://github.com/ljharb/shell-quote/commit/75e849741ffaf2d3aa53ae0e18ef6bf9929ef478"><code>75e8497</code></a> [actions] update workflows</li>
<li><a href="https://github.com/ljharb/shell-quote/commit/dca6e21a02df4cc1a83ed1b5baa4d82df134170a"><code>dca6e21</code></a> [New] add types</li>
<li><a href="https://github.com/ljharb/shell-quote/commit/9aa9e8f60991f8c4053a29e476795d891ff851ad"><code>9aa9e8f</code></a> [Dev Deps] update <code>eslint</code></li>
<li><a href="https://github.com/ljharb/shell-quote/commit/9ba368a4057b9f498b0fef23b5b15543ef81b98c"><code>9ba368a</code></a> [Dev Deps] apparently <code>jackspeak</code> is no longer in the graph</li>
<li>Additional commits viewable in <a href="https://github.com/ljharb/shell-quote/compare/v1.8.4...v1.9.0">compare view</a></li>
</ul>
</details>
<br />

Updates `concurrently` from 10.0.3 to 10.0.4
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/open-cli-tools/concurrently/releases">concurrently's releases</a>.</em></p>
<blockquote>
<h2>v10.0.4</h2>
<h2>What's Changed</h2>
<ul>
<li>deps: upgrade shell-quote to 1.9.0 by <a href="https://github.com/Mayvis"><code>@​Mayvis</code></a> in <a href="https://redirect.github.com/open-cli-tools/concurrently/pull/599">open-cli-tools/concurrently#599</a></li>
<li>fix: avoid kill timeout exit delays by <a href="https://github.com/rajanpanth"><code>@​rajanpanth</code></a> in <a href="https://redirect.github.com/open-cli-tools/concurrently/pull/601">open-cli-tools/concurrently#601</a></li>
</ul>
<h2>New Contributors</h2>
<ul>
<li><a href="https://github.com/Mayvis"><code>@​Mayvis</code></a> made their first contribution in <a href="https://redirect.github.com/open-cli-tools/concurrently/pull/599">open-cli-tools/concurrently#599</a></li>
<li><a href="https://github.com/rajanpanth"><code>@​rajanpanth</code></a> made their first contribution in <a href="https://redirect.github.com/open-cli-tools/concurrently/pull/601">open-cli-tools/concurrently#601</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a href="https://github.com/open-cli-tools/concurrently/compare/v10.0.3...v10.0.4">https://github.com/open-cli-tools/concurrently/compare/v10.0.3...v10.0.4</a></p>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/open-cli-tools/concurrently/commit/2524b659e9419a271a29872e1cbfb8c983326d69"><code>2524b65</code></a> 10.0.4</li>
<li><a href="https://github.com/open-cli-tools/concurrently/commit/10801991448709049736003336e9ee13be1eb880"><code>1080199</code></a> fix: avoid kill timeout exit delays (<a href="https://redirect.github.com/open-cli-tools/concurrently/issues/601">#601</a>)</li>
<li><a href="https://github.com/open-cli-tools/concurrently/commit/e6682112fbe2563a1dc7881a2eb2c77c4f7a1dd3"><code>e668211</code></a> ci: publish to latest only on npm</li>
<li><a href="https://github.com/open-cli-tools/concurrently/commit/163b60f8e4b35f4088fb557292cdf8f1275dcb51"><code>163b60f</code></a> chore: sync <code>@​types/node</code> with current min version</li>
<li><a href="https://github.com/open-cli-tools/concurrently/commit/bcde2f55180dcaceaa36a241ddd106b75f516fb1"><code>bcde2f5</code></a> chore: remove <code>@​types/shell-quote</code></li>
<li><a href="https://github.com/open-cli-tools/concurrently/commit/49f7eb467a05997b30d3330843a61531d821eaa9"><code>49f7eb4</code></a> deps: upgrade shell-quote to 1.9.0 (<a href="https://redirect.github.com/open-cli-tools/concurrently/issues/599">#599</a>)</li>
<li>See full diff in <a href="https://github.com/open-cli-tools/concurrently/compare/v10.0.3...v10.0.4">compare view</a></li>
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
