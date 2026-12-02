This PR contains the following updates:

| Package | Change | [Age](https://docs.renovatebot.com/merge-confidence/) | [Confidence](https://docs.renovatebot.com/merge-confidence/) |
|---|---|---|---|
| [@vitest/coverage-istanbul](https://vitest.dev/guide/coverage) ([source](https://redirect.github.com/vitest-dev/vitest/tree/HEAD/packages/coverage-istanbul)) | [`5.1.1` → `5.1.2`](https://renovatebot.com/diffs/npm/@vitest%2fcoverage-istanbul/5.1.1/5.1.2) | ![age](https://developer.mend.io/api/mc/badges/age/npm/@vitest%2fcoverage-istanbul/5.1.2?slim=true) | ![confidence](https://developer.mend.io/api/mc/badges/confidence/npm/@vitest%2fcoverage-istanbul/5.1.1/5.1.2?slim=true) |
| [@vitest/coverage-v8](https://vitest.dev/guide/coverage) ([source](https://redirect.github.com/vitest-dev/vitest/tree/HEAD/packages/coverage-v8)) | [`5.1.1` → `5.1.2`](https://renovatebot.com/diffs/npm/@vitest%2fcoverage-v8/5.1.1/5.1.2) | ![age](https://developer.mend.io/api/mc/badges/age/npm/@vitest%2fcoverage-v8/5.1.2?slim=true) | ![confidence](https://developer.mend.io/api/mc/badges/confidence/npm/@vitest%2fcoverage-v8/5.1.1/5.1.2?slim=true) |
| [vitest](https://vitest.dev) ([source](https://redirect.github.com/vitest-dev/vitest/tree/HEAD/packages/vitest)) | [`5.1.1` → `5.1.2`](https://renovatebot.com/diffs/npm/vitest/5.1.1/5.1.2) | ![age](https://developer.mend.io/api/mc/badges/age/npm/vitest/5.1.2?slim=true) | ![confidence](https://developer.mend.io/api/mc/badges/confidence/npm/vitest/5.1.1/5.1.2?slim=true) |

---

### Release Notes

<details>
<summary>vitest-dev/vitest (@&#8203;vitest/coverage-istanbul)</summary>

### [`v5.1.2`](https://redirect.github.com/vitest-dev/vitest/releases/tag/v5.1.2)

[Compare Source](https://redirect.github.com/vitest-dev/vitest/compare/v5.1.1...v5.1.2)

#####    🐞 Bug Fixes

- Report global setup errors instead of "no test files"  -  by [@&#8203;jszumski](https://redirect.github.com/jszumski) and **Claude Opus 5.5** in [#&#8203;12031](https://redirect.github.com/vitest-dev/vitest/issues/12031) [<samp>(b7572)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/b7572c1e6)
- Warn when projects attach the same file  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12043](https://redirect.github.com/vitest-dev/vitest/issues/12043) [<samp>(5f884)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/5f8847345)
- **browser**:
  - Don't fail trace when locator has no match for non-playwright providers  -  by [@&#8203;hi-ogawa](https://redirect.github.com/hi-ogawa) and **Claude Opus 5.5** in [#&#8203;11975](https://redirect.github.com/vitest-dev/vitest/issues/11975) [<samp>(f0500)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/f05003327)
  - Save failure screenshots per instance  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12042](https://redirect.github.com/vitest-dev/vitest/issues/12042) [<samp>(e0e8e)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/e0e8e0000)
  - Mock assets and computed dynamic imports  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;11954](https://redirect.github.com/vitest-dev/vitest/issues/11954) [<samp>(c6ad9)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/c6ad97dec)
- **cli**:
  - Disallow --changed in vitest related  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12038](https://redirect.github.com/vitest-dev/vitest/issues/12038) [<samp>(b3a80)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/b3a803b1f)
- **coverage**:
  - Prevent duplicate metrics caused by source map end column differences  -  by [@&#8203;AriPerkkio](https://redirect.github.com/AriPerkkio) in [#&#8203;12040](https://redirect.github.com/vitest-dev/vitest/issues/12040) [<samp>(45d19)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/45d199c58)
- **deps**:
  - Update all non-major dependencies  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12050](https://redirect.github.com/vitest-dev/vitest/issues/12050) [<samp>(ff6b4)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/ff6b4275f)
- **mocker**:
  - Transform a factory-mocked module once  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12027](https://redirect.github.com/vitest-dev/vitest/issues/12027) [<samp>(8b0ca)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/8b0ca603a)
- **pool**:
  - Handle failed forks worker start on bun  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12039](https://redirect.github.com/vitest-dev/vitest/issues/12039) [<samp>(4aec8)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/4aec89426)
- **snapshot**:
  - Remove new snapshots of a failed retry  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12052](https://redirect.github.com/vitest-dev/vitest/issues/12052) [<samp>(21238)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/2123874a4)
- **ui**:
  - Ensure `detailsPosition: bottom` for auto-opened trace view  -  by [@&#8203;hi-ogawa](https://redirect.github.com/hi-ogawa) and **Claude Opus 5.5** in [#&#8203;12016](https://redirect.github.com/vitest-dev/vitest/issues/12016) [<samp>(366ac)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/366ac633b)

#####    🏎 Performance

- Read external source maps once per run  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12106](https://redirect.github.com/vitest-dev/vitest/issues/12106) [<samp>(b5a55)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/b5a553395)
- **expect**: Reuse the key array in deep equality  -  by [@&#8203;camc314](https://redirect.github.com/camc314) in [#&#8203;12104](https://redirect.github.com/vitest-dev/vitest/issues/12104) [<samp>(f88ab)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/f88ab6cc3)
- **mocker**: Find dynamic imports with es-module-lexer  -  by [@&#8203;sheremet-va](https://redirect.github.com/sheremet-va) in [#&#8203;12028](https://redirect.github.com/vitest-dev/vitest/issues/12028) [<samp>(5812e)</samp>](https://redirect.github.com/vitest-dev/vitest/commit/5812ec58f)

#####     [View changes on GitHub](https://redirect.github.com/vitest-dev/vitest/compare/v5.1.1...v5.1.2)

</details>

---

### Configuration

📅 **Schedule**: (UTC)

- Branch creation
  - At any time (no schedule defined)
- Automerge
  - At any time (no schedule defined)

🚦 **Automerge**: Enabled.

♻ **Rebasing**: Whenever PR is behind base branch, or you tick the rebase/retry checkbox.

🔕 **Ignore**: Close this PR and you won't be reminded about these updates again.

---

 - [ ] <!-- rebase-check -->If you want to rebase/retry this PR, check this box

---

This PR was generated by [Mend Renovate](https://mend.io/renovate/). View the [repository job log](https://developer.mend.io/github/nestjs/nest).
<!--renovate-debug:eyJjcmVhdGVkSW5WZXIiOiI0NC4yNjIuMSIsInVwZGF0ZWRJblZlciI6IjQ0LjI2Mi4xIiwidGFyZ2V0QnJhbmNoIjoibWFzdGVyIiwibGFiZWxzIjpbImRlcGVuZGVuY2llcyJdfQ==-->
