Bumps the npm-security group with 3 updates in the / directory: [brace-expansion](https://github.com/juliangruber/brace-expansion), [ip-address](https://github.com/beaugunderson/ip-address) and [undici](https://github.com/nodejs/undici).

Updates `brace-expansion` from 1.1.18 to 1.1.21
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/juliangruber/brace-expansion/commit/8e81e187b6e9c6c723d16c042657c00acefc2483"><code>8e81e18</code></a> 1.1.21</li>
<li><a href="https://github.com/juliangruber/brace-expansion/commit/ffdfa3e3806bed17c0874b8f1439b084de354a7e"><code>ffdfa3e</code></a> Merge commit from fork</li>
<li><a href="https://github.com/juliangruber/brace-expansion/commit/c6513ad31e08edb56dc414a629e39cba724b7548"><code>c6513ad</code></a> 1.1.20</li>
<li><a href="https://github.com/juliangruber/brace-expansion/commit/1efee7c397c191da6287a78ec19512476a966a7b"><code>1efee7c</code></a> Merge commit from fork</li>
<li><a href="https://github.com/juliangruber/brace-expansion/commit/a34340a053abb475cc226aeb3f71887018e71bd0"><code>a34340a</code></a> 1.1.19</li>
<li><a href="https://github.com/juliangruber/brace-expansion/commit/0bcbfc0a5928c3073d48f42999d1ce4fc1c42fbc"><code>0bcbfc0</code></a> Merge commit from fork</li>
<li>See full diff in <a href="https://github.com/juliangruber/brace-expansion/compare/v1.1.18...v1.1.21">compare view</a></li>
</ul>
</details>
<br />

Updates `ip-address` from 10.7.0 to 10.7.3
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/beaugunderson/ip-address/releases">ip-address's releases</a>.</em></p>
<blockquote>
<h2>v10.7.3</h2>
<h2>What's Changed</h2>
<ul>
<li>Reject an in-addr.arpa name longer than 32 characters before splitting it by <a href="https://github.com/beaugunderson"><code>@​beaugunderson</code></a> in <a href="https://redirect.github.com/beaugunderson/ip-address/pull/228">beaugunderson/ip-address#228</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a href="https://github.com/beaugunderson/ip-address/compare/v10.7.2...v10.7.3">https://github.com/beaugunderson/ip-address/compare/v10.7.2...v10.7.3</a></p>
<h2>v10.7.2</h2>
<h2>What's Changed</h2>
<ul>
<li>Accept an arpa suffix in any case and without the root dot in fromArpa by <a href="https://github.com/beaugunderson"><code>@​beaugunderson</code></a> in <a href="https://redirect.github.com/beaugunderson/ip-address/pull/227">beaugunderson/ip-address#227</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a href="https://github.com/beaugunderson/ip-address/compare/v10.7.1...v10.7.2">https://github.com/beaugunderson/ip-address/compare/v10.7.1...v10.7.2</a></p>
<h2>v10.7.1</h2>
<h2>What's Changed</h2>
<ul>
<li>Bump js-yaml and brace-expansion in the lockfile by <a href="https://github.com/beaugunderson"><code>@​beaugunderson</code></a> in <a href="https://redirect.github.com/beaugunderson/ip-address/pull/226">beaugunderson/ip-address#226</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a href="https://github.com/beaugunderson/ip-address/compare/v10.7.0...v10.7.1">https://github.com/beaugunderson/ip-address/compare/v10.7.0...v10.7.1</a></p>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/beaugunderson/ip-address/commit/c7f838eeca573fa14838f3f18c0cfadcc719dcb9"><code>c7f838e</code></a> 10.7.3</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/09b8072f5e45e13fd2c4772aeb5d4a7d8a1174d4"><code>09b8072</code></a> Reject an in-addr.arpa name longer than 32 characters before splitting it (<a href="https://redirect.github.com/beaugunderson/ip-address/issues/228">#228</a>)</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/974b48d9ade9348accdb377ba0a15feba4a11361"><code>974b48d</code></a> 10.7.2</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/4dfe8e5eb34fdb47698834b213526814234c0cb1"><code>4dfe8e5</code></a> Accept an arpa suffix in any case and without the root dot in fromArpa (<a href="https://redirect.github.com/beaugunderson/ip-address/issues/227">#227</a>)</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/f0c25dfd4fbf7886e45116ba0940207f81401e28"><code>f0c25df</code></a> 10.7.1</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/8b34a21e0839b37c094066816fb2c2c48a2adcf5"><code>8b34a21</code></a> Merge commit from fork</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/13b615554f129bdcdbd10f39b5918fef4bcf96c5"><code>13b6155</code></a> Merge commit from fork</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/469ead1231b4cc059f2150c626e1e0c2895c0134"><code>469ead1</code></a> Reject an address longer than the family allows before parsing it</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/1343629d57fea413644a5c9d41ff1e59619f3f28"><code>1343629</code></a> Report an address of the other family as not contained</li>
<li><a href="https://github.com/beaugunderson/ip-address/commit/4c2184a0cbd8f913e15a64a2063afc9eef410bd2"><code>4c2184a</code></a> Bump js-yaml and brace-expansion in the lockfile (<a href="https://redirect.github.com/beaugunderson/ip-address/issues/226">#226</a>)</li>
<li>See full diff in <a href="https://github.com/beaugunderson/ip-address/compare/v10.7.0...v10.7.3">compare view</a></li>
</ul>
</details>
<br />

Updates `undici` from 7.29.0 to 7.29.1
<details>
<summary>Release notes</summary>
<p><em>Sourced from <a href="https://github.com/nodejs/undici/releases">undici's releases</a>.</em></p>
<blockquote>
<h2>v7.29.1</h2>
<h2>⚠️ Security fixes</h2>
<h3>High severity</h3>
<ul>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-w293-vg96-wgc3">GHSA-w293-vg96-wgc3</a>: <code>BalancedPool</code> could drop function-valued connection options while cloning its configuration, including custom TLS certificate validation callbacks. Undici now preserves <code>connect</code> and legacy <code>tls</code> options when creating upstreams. Fixed by <a href="https://github.com/nodejs/undici/commit/f690157d728508652fef14673630c71515123e96">f690157d</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-rfgv-xxqx-mfg5">GHSA-rfgv-xxqx-mfg5</a>: a WebSocket server could select a subprotocol when none was requested, causing an uncaught <code>TypeError</code> that could terminate the process. Undici now rejects the handshake with protocol error 1002. Fixed by <a href="https://github.com/nodejs/undici/commit/6615e0175e9b635bcd2e3e87a47daa82f6f5b728">6615e017</a>.</li>
</ul>
<h3>Medium severity</h3>
<ul>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-3wwx-pv8p-q78v">GHSA-3wwx-pv8p-q78v</a>: a malformed permessage-deflate payload exceeding the configured decompression limit could emit an unhandled zlib error and terminate the process. Undici now destroys the inflater after reaching the limit. Fixed by <a href="https://github.com/nodejs/undici/commit/63cf698b611fecc6ee0a17b185b930051e4b982f">63cf698b</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-rx4f-c7p8-82vq">GHSA-rx4f-c7p8-82vq</a>: an unclean <code>WebSocketStream</code> close could create an unobserved rejected promise when its writable stream was locked, potentially terminating the process. Undici now propagates the failure through the retained writable stream controller. Fixed by <a href="https://github.com/nodejs/undici/commit/1858656ebb1e919311c1f31613dfd581b7214349">1858656e</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-2jfj-6hjv-fm6j">GHSA-2jfj-6hjv-fm6j</a>: shared caches could store and replay responses containing <code>Set-Cookie</code>, disclosing one user's cookies to another caller. Undici now excludes these responses from shared caches, including existing entries and revalidation paths. Fixed by <a href="https://github.com/nodejs/undici/commit/b6c5a00252c37da9dd2db9bead053bb843e1f988">b6c5a002</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-3xpg-4rpp-hhhm">GHSA-3xpg-4rpp-hhhm</a>: the decompression interceptor did not bound decoded output, allowing compressed responses to consume excessive memory. Undici now limits every decompression stage to 64 MiB by default and supports a configurable <code>maxSize</code>. Fixed by <a href="https://github.com/nodejs/undici/commit/2c7d7e1227043c644c4c32cfd1e276f4fd4fcb11">2c7d7e12</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-pmjh-fq2x-6v4x">GHSA-pmjh-fq2x-6v4x</a>: a terminal retry failure after response headers were exposed could orphan the original response body, causing consumers to hang indefinitely. Undici now propagates the terminal error to the exposed body. Fixed by <a href="https://github.com/nodejs/undici/commit/3c6726599cea8646384dde846c97d630da472a74">3c672659</a>.</li>
</ul>
<h3>Low severity</h3>
<ul>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-8436-99hf-9mmv">GHSA-8436-99hf-9mmv</a>: cache interceptors could store and replay responses to unsafe HTTP methods such as <code>POST</code> or <code>DELETE</code>. Undici now restricts cache reads and writes to safe methods while preserving invalidation by successful unsafe requests. Fixed by <a href="https://github.com/nodejs/undici/commit/b61d9432bac7caac51273ad209862e4c0bf935ae">b61d9432</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-2gqq-gqf2-x968">GHSA-2gqq-gqf2-x968</a>: the dump interceptor could treat an oversized chunked response as successfully truncated when no <code>Content-Length</code> was present. Undici now enforces <code>maxSize</code> against received bytes and aborts oversized responses. Fixed by <a href="https://github.com/nodejs/undici/commit/21693f406f0142f3504192e9f9b022dcf84782ae">21693f40</a>.</li>
<li><a href="https://github.com/nodejs/undici/security/advisories/GHSA-r53p-7pc4-xj5r">GHSA-r53p-7pc4-xj5r</a>: the retry interceptor could concatenate a resumed response with inconsistent framing into downstream output, enabling response splitting or corruption. Undici now validates <code>Content-Range</code> against the original response framing before resuming. Fixed by <a href="https://github.com/nodejs/undici/commit/cd8af90b38ae33c2838d54a2d629774122effe95">cd8af90b</a>.</li>
</ul>
<h2>What's Changed</h2>
<ul>
<li>[v7.x] drop: remove Node.js 26 from shared-builtin CI build by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5592">nodejs/undici#5592</a></li>
<li>fix(h2): honour headersTimeout by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5604">nodejs/undici#5604</a></li>
<li>fix(h2): keep the connection ref'd while requests are outstanding by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5605">nodejs/undici#5605</a></li>
<li>ci: increase Windows workflow timeout on v7.x by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5621">nodejs/undici#5621</a></li>
<li>fix(h2): retire the request that completed, not the head of the queue by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5618">nodejs/undici#5618</a></li>
<li>fix(h2): settle a request whose stream is cancelled by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5607">nodejs/undici#5607</a></li>
<li>perf: reduce EventSourceStream parser allocations (<a href="https://redirect.github.com/nodejs/undici/issues/5032">#5032</a>) by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5646">nodejs/undici#5646</a></li>
<li>fix(h2): handle GOAWAY for CONNECT streams by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5640">nodejs/undici#5640</a></li>
<li>[v7.x] perf(h1): drop idle-socket timer floor with a ref'd setImmediate (<a href="https://redirect.github.com/nodejs/undici/issues/5707">#5707</a>) by <a href="https://github.com/mcollina"><code>@​mcollina</code></a> in <a href="https://redirect.github.com/nodejs/undici/pull/5769">nodejs/undici#5769</a></li>
</ul>
<p><strong>Full Changelog</strong>: <a href="https://github.com/nodejs/undici/compare/v7.29.0...v7.29.1">https://github.com/nodejs/undici/compare/v7.29.0...v7.29.1</a></p>
</blockquote>
</details>
<details>
<summary>Commits</summary>
<ul>
<li><a href="https://github.com/nodejs/undici/commit/d39a83e7b0d631590c3b85b5cc0dbeab66c3a1d8"><code>d39a83e</code></a> Bumped v7.29.1 (<a href="https://redirect.github.com/nodejs/undici/issues/5772">#5772</a>)</li>
<li><a href="https://github.com/nodejs/undici/commit/0d88464876d02bdb9cf27015d9d66500a8aaa782"><code>0d88464</code></a> fix(test): remove unused EventEmitter import</li>
<li><a href="https://github.com/nodejs/undici/commit/f57411b894d45b89964252971497507500c32bc1"><code>f57411b</code></a> perf(h1): drop idle-socket timer floor with a ref'd setImmediate (<a href="https://redirect.github.com/nodejs/undici/issues/5707">#5707</a>) (<a href="https://redirect.github.com/nodejs/undici/issues/5769">#5769</a>)</li>
<li><a href="https://github.com/nodejs/undici/commit/3c6726599cea8646384dde846c97d630da472a74"><code>3c67265</code></a> fix(retry): settle exposed body on terminal failure</li>
<li><a href="https://github.com/nodejs/undici/commit/cd8af90b38ae33c2838d54a2d629774122effe95"><code>cd8af90</code></a> fix(retry): validate resumed response framing</li>
<li><a href="https://github.com/nodejs/undici/commit/6615e0175e9b635bcd2e3e87a47daa82f6f5b728"><code>6615e01</code></a> fix(websocket): reject unrequested subprotocols</li>
<li><a href="https://github.com/nodejs/undici/commit/2c7d7e1227043c644c4c32cfd1e276f4fd4fcb11"><code>2c7d7e1</code></a> fix(decompress): limit decompressed response size</li>
<li><a href="https://github.com/nodejs/undici/commit/b6c5a00252c37da9dd2db9bead053bb843e1f988"><code>b6c5a00</code></a> fix(cache): do not cache Set-Cookie in shared caches</li>
<li><a href="https://github.com/nodejs/undici/commit/21693f406f0142f3504192e9f9b022dcf84782ae"><code>21693f4</code></a> fix(interceptor/dump): abort oversized chunked responses</li>
<li><a href="https://github.com/nodejs/undici/commit/f690157d728508652fef14673630c71515123e96"><code>f690157</code></a> fix: preserve BalancedPool connection options</li>
<li>Additional commits viewable in <a href="https://github.com/nodejs/undici/compare/v7.29.0...v7.29.1">compare view</a></li>
</ul>
</details>
<br />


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
- `@dependabot ignore <dependency name> major version` will close this group update PR and stop Dependabot creating any more for the specific dependency's major version (unless you unignore this specific dependency's major version or upgrade to it yourself)
- `@dependabot ignore <dependency name> minor version` will close this group update PR and stop Dependabot creating any more for the specific dependency's minor version (unless you unignore this specific dependency's minor version or upgrade to it yourself)
- `@dependabot ignore <dependency name>` will close this group update PR and stop Dependabot creating any more for the specific dependency (unless you unignore this specific dependency or upgrade to it yourself)
- `@dependabot unignore <dependency name>` will remove all of the ignore conditions of the specified dependency
- `@dependabot unignore <dependency name> <ignore condition>` will remove the ignore condition of the specified dependency and ignore conditions
You can disable automated security fix PRs for this repo from the [Security Alerts page](https://github.com/jquery/jquery/network/alerts).

</details>