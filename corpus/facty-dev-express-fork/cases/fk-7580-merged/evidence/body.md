Bumps [hbs](https://github.com/pillarjs/hbs) from 4.3.1 to 4.4.0.
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/pillarjs/hbs/releases">hbs's releases</a>.</em></p>
<blockquote>
<h2>4.4.0</h2>
<h2>Highlights</h2>
<h3>🔒 Security</h3>
<ul>
<li>Bumped <code>handlebars</code> to 4.7.10, which addresses <a href="https://www.cve.org/CVERecord?id=CVE-2026-106445">CVE-2026-106445</a> (<a href="https://github.com/advisories/GHSA-p8wg-vrv2-v86f">GHSA-p8wg-vrv2-v86f</a>), <a href="https://github.com/advisories/GHSA-8r5x-fm3f-whwj">GHSA-8r5x-fm3f-whwj</a> and <a href="https://github.com/advisories/GHSA-xw65-4hp5-5hc7">GHSA-xw65-4hp5-5hc7</a>. Please upgrade. (<a href="https://redirect.github.com/pillarjs/hbs/issues/283">#283</a>)</li>
</ul>
<h3>⚙️ Handlebars options per instance</h3>
<ul>
<li><strong><code>compileOptions</code></strong> forwards options such as <code>strict</code>, <code>noEscape</code> or <code>preventIndent</code> to <code>handlebars.compile()</code> for every view and layout. (<a href="https://redirect.github.com/pillarjs/hbs/issues/268">#268</a>)</li>
<li><strong><code>runtimeOptions</code></strong> forwards runtime options to the compiled template. Use it to restore handlebars' safer prototype-access defaults by setting <code>allowProtoMethodsByDefault</code> and <code>allowProtoPropertiesByDefault</code> to <code>false</code>. (<a href="https://redirect.github.com/pillarjs/hbs/issues/284">#284</a>)</li>
</ul>
<pre lang="js"><code>var hbs = require('hbs').create(null, {
  compileOptions: { strict: true },
  runtimeOptions: {
    allowProtoMethodsByDefault: false,
    allowProtoPropertiesByDefault: false
  }
});
<p>app.engine('hbs', hbs.__express);
</code></pre></p>
<h3>🧩 Clearer errors</h3>
<ul>
<li>A <code>settings</code> property in the data passed to <code>res.render</code> shadows the reserved <code>settings</code> Express provides to view engines. hbs now fails with a descriptive error pointing at the conflicting key instead of a cryptic <code>Path must be a string</code>. (<a href="https://redirect.github.com/pillarjs/hbs/issues/291">#291</a>)</li>
</ul>
<h3>📚 Documentation</h3>
<ul>
<li>New <strong>Layouts</strong> section covering the automatic layout, <code>{{{body}}}</code>, the <code>layout</code> option per render and app-wide via <code>view options</code>. (<a href="https://redirect.github.com/pillarjs/hbs/issues/294">#294</a>)</li>
<li>New <strong>Template inheritance</strong> section showing nested, reusable layouts with handlebars partial blocks and inline partials, no extra hbs feature needed. (<a href="https://redirect.github.com/pillarjs/hbs/issues/294">#294</a>)</li>
<li>New <strong>Reserved render data keys</strong> section and a <strong>Security</strong> section summarising the prototype-access and escaping defaults. (<a href="https://redirect.github.com/pillarjs/hbs/issues/291">#291</a>, <a href="https://redirect.github.com/pillarjs/hbs/issues/268">#268</a>, <a href="https://redirect.github.com/pillarjs/hbs/issues/284">#284</a>)</li>
</ul>
<h2>What's Changed</h2>
<ul>
<li>build(deps): bump handlebars from 4.7.9 to 4.7.10 by <a href="https://github.com/mhassan1"><code>@​mhassan1</code></a> in <a href="https://redirect.github.com/pillarjs/hbs/pull/283">pillarjs/hbs#283</a></li>
<li>build(deps): bump github/codeql-action/init from 4.37.4 to 4.38.2 by <a href="https://github.com/dependabot"><code>@​dependabot</code></a>[bot] in <a href="https://redirect.github.com/pillarjs/hbs/pull/280">pillarjs/hbs#280</a></li>
<li>build(deps): bump github/codeql-action/upload-sarif from 4.37.8 to 4.38.2 by <a href="https://github.com/dependabot"><code>@​dependabot</code></a>[bot] in <a href="https://redirect.github.com/pillarjs/hbs/pull/281">pillarjs/hbs#281</a></li>
<li>build(deps): bump github/codeql-action/autobuild from 4.37.4 to 4.38.2 by <a href="https://github.com/dependabot"><code>@​dependabot</code></a>[bot] in <a href="https://redirect.github.com/pillarjs/hbs/pull/279">pillarjs/hbs#279</a></li>
<li>build(deps): bump github/codeql-action/analyze from 4.37.4 to 4.38.2 by <a href="https://github.com/dependabot"><code>@​dependabot</code></a>[bot] in <a href="https://redirect.github.com/pillarjs/hbs/pull/278">pillarjs/hbs#278</a></li>
<li>feat: add compileOptions to pass options to handlebars.compile() by <a href="https://github.com/UlisesGascon"><code>@​UlisesGascon</code></a> in <a href="https://redirect.github.com/pillarjs/hbs/pull/268">pillarjs/hbs#268</a></li>
<li>feat: add runtimeOptions to set handlebars runtime options by <a href="https://github.com/UlisesGascon"><code>@​UlisesGascon</code></a> in <a href="https://redirect.github.com/pillarjs/hbs/pull/284">pillarjs/hbs#284</a></li>
<li>ci: add Node.js 26 to the test matrix by <a href="https://github.com/UlisesGascon"><code>@​UlisesGascon</code></a> in <a href="https://redirect.github.com/pillarjs/hbs/pull/293">pillarjs/hbs#293</a></li>
<li>docs: document template inheritance via handlebars partial blocks by <a href="https://github.com/UlisesGascon"><code>@​UlisesGascon</code></a> in <a href="https://redirect.github.com/pillarjs/hbs/pull/294">pillarjs/hbs#294</a></li>
<li>fix: clear error when a &quot;settings&quot; render local shadows Express settings by <a href="https://github.com/UlisesGascon"><code>@​UlisesGascon</code></a> in <a href="https://redirect.github.com/pillarjs/hbs/pull/291">pillarjs/hbs#291</a></li>
<li>Release: 4.4.0 by <a href="https://github.com/UlisesGascon"><code>@​UlisesGascon</code></a> in <a href="https://redirect.github.com/pillarjs/hbs/pull/285">pillarjs/hbs#285</a></li>
</ul>
<h2>New Contributors</h2>
<!-- raw HTML omitted -->
</blockquote>
<p>... (truncated)</p>
</details>
<details>
<summary>Changelog</summary>
<p><em>Sourced from <a href="https://github.com/pillarjs/hbs/blob/master/HISTORY.md">hbs's changelog</a>.</em></p>
<blockquote>
<h1>4.4.0</h1>
<ul>
<li>deps: handlebars@4.7.10 (<a href="https://redirect.github.com/pillarjs/hbs/pull/283">#283</a>)
<ul>
<li>addresses <a href="https://www.cve.org/CVERecord?id=CVE-2026-106445">CVE-2026-106445</a> (<a href="https://github.com/advisories/GHSA-p8wg-vrv2-v86f">GHSA-p8wg-vrv2-v86f</a>), <a href="https://github.com/advisories/GHSA-8r5x-fm3f-whwj">GHSA-8r5x-fm3f-whwj</a>, and <a href="https://github.com/advisories/GHSA-xw65-4hp5-5hc7">GHSA-xw65-4hp5-5hc7</a></li>
</ul>
</li>
<li>Add <code>compileOptions</code> instance option forwarded to <code>handlebars.compile()</code> (<a href="https://redirect.github.com/pillarjs/hbs/pull/268">#268</a>)</li>
<li>Add <code>runtimeOptions</code> instance option forwarded to the compiled template at render time. This can restore handlebars' safer prototype-access defaults by setting <code>allowProtoMethodsByDefault</code> and <code>allowProtoPropertiesByDefault</code> to <code>false</code> (<a href="https://redirect.github.com/pillarjs/hbs/pull/284">#284</a>)</li>
<li>Fix: throw a descriptive error when a <code>settings</code> render local shadows Express settings instead of a cryptic path error (<a href="https://redirect.github.com/pillarjs/hbs/pull/291">#291</a>)</li>
<li>Document the <code>layout</code> option, template inheritance via handlebars partial blocks, and the reserved render data keys (<a href="https://redirect.github.com/pillarjs/hbs/pull/291">#291</a>, <a href="https://redirect.github.com/pillarjs/hbs/pull/294">#294</a>)</li>
</ul>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/pillarjs/hbs/commit/c07c01ed7333d10a139c96a63bead7733c3df30f"><code>c07c01e</code></a> 4.4.0 (<a href="https://redirect.github.com/pillarjs/hbs/issues/285">#285</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/4cf607deb82e0a095b0d721b446fa467d1c90be3"><code>4cf607d</code></a> fix: clear error for reserved settings render local (<a href="https://redirect.github.com/pillarjs/hbs/issues/291">#291</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/5f14484ef59210992d9ca8eed62dbe8e17fa4243"><code>5f14484</code></a> docs: document template inheritance via handlebars partial blocks (<a href="https://redirect.github.com/pillarjs/hbs/issues/294">#294</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/cf6dbc41612c2ae3f4c01c71bf16a36f2bd0aec4"><code>cf6dbc4</code></a> ci: add Node.js 26 to the test matrix (<a href="https://redirect.github.com/pillarjs/hbs/issues/293">#293</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/bc839e774d4624e898e864d096aaa9921cc26211"><code>bc839e7</code></a> feat: add runtimeOptions to set handlebars runtime options (<a href="https://redirect.github.com/pillarjs/hbs/issues/284">#284</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/575c427369c226a3d3b9e8433184a10eb20dd82b"><code>575c427</code></a> feat: add compileOptions to pass options to handlebars.compile() (<a href="https://redirect.github.com/pillarjs/hbs/issues/268">#268</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/f8066285cd311c93b20157e06af6bde68dbae2f2"><code>f806628</code></a> build(deps): bump github/codeql-action/analyze from 4.37.4 to 4.38.2 (<a href="https://redirect.github.com/pillarjs/hbs/issues/278">#278</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/001e12e326df256be91ed98114910afbd19ab052"><code>001e12e</code></a> build(deps): bump github/codeql-action/autobuild from 4.37.4 to 4.38.2 (<a href="https://redirect.github.com/pillarjs/hbs/issues/279">#279</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/b567e97bc02003203142164edaed4732272c7ad9"><code>b567e97</code></a> build(deps): bump github/codeql-action/upload-sarif (<a href="https://redirect.github.com/pillarjs/hbs/issues/281">#281</a>)</li>
<li><a href="https://github.com/pillarjs/hbs/commit/6d609b763a2c91c413db142240f6915275f10d79"><code>6d609b7</code></a> build(deps): bump github/codeql-action/init from 4.37.4 to 4.38.2 (<a href="https://redirect.github.com/pillarjs/hbs/issues/280">#280</a>)</li>
<li>Additional commits viewable in <a href="https://github.com/pillarjs/hbs/compare/v4.3.1...v4.4.0">compare view</a></li>
</ul>
</details>
<br />


[![Dependabot compatibility score](https://dependabot-badges.githubapp.com/badges/compatibility_score?dependency-name=hbs&package-manager=npm_and_yarn&previous-version=4.3.1&new-version=4.4.0)](https://docs.github.com/en/github/managing-security-vulnerabilities/about-dependabot-security-updates#about-compatibility-scores)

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


</details>
