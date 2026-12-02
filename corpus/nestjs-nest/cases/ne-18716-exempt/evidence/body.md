This PR contains the following updates:

| Package | Change | [Age](https://docs.renovatebot.com/merge-confidence/) | [Confidence](https://docs.renovatebot.com/merge-confidence/) |
|---|---|---|---|
| [ioredis](https://redirect.github.com/redis/ioredis) | [`6.0.0` → `6.1.0`](https://renovatebot.com/diffs/npm/ioredis/6.0.0/6.1.0) | ![age](https://developer.mend.io/api/mc/badges/age/npm/ioredis/6.1.0?slim=true) | ![confidence](https://developer.mend.io/api/mc/badges/confidence/npm/ioredis/6.0.0/6.1.0?slim=true) |

---

### Release Notes

<details>
<summary>redis/ioredis (ioredis)</summary>

### [`v6.1.0`](https://redirect.github.com/redis/ioredis/blob/HEAD/CHANGELOG.md#610-2026-11-23)

[Compare Source](https://redirect.github.com/redis/ioredis/compare/v6.0.0...v6.1.0)

##### Bug Fixes

- accept field arrays in hmget/hmgetBuffer types ([#&#8203;2167](https://redirect.github.com/redis/ioredis/issues/2167)) ([c0cd66c](https://redirect.github.com/redis/ioredis/commit/c0cd66cad8bc3d6fb02e2021f32ae2a88506ee97))
- align auto-pipeline callbacks for dynamic commands ([#&#8203;2180](https://redirect.github.com/redis/ioredis/issues/2180)) ([7479cab](https://redirect.github.com/redis/ioredis/commit/7479cabf7538d3d1db25ddb8a81041e74d69627e))
- apply the legacy reply shape to uppercase command names ([#&#8203;2252](https://redirect.github.com/redis/ioredis/issues/2252)) ([8ecb423](https://redirect.github.com/redis/ioredis/commit/8ecb42367b4e495f040cd4c4ccaa4ee2ce3394fc))
- clean up Sentinel failover subscriptions after quit ([#&#8203;2198](https://redirect.github.com/redis/ioredis/issues/2198)) ([727edfa](https://redirect.github.com/redis/ioredis/commit/727edfa6c05b18d25ad74cfc89335911475e48ae))
- close the monitor connection when monitor() rejects ([#&#8203;2247](https://redirect.github.com/redis/ioredis/issues/2247)) ([3cfe93f](https://redirect.github.com/redis/ioredis/commit/3cfe93f40c0820fbaa01198514edde3a0b76cd94))
- cluster stuck in close ([#&#8203;2217](https://redirect.github.com/redis/ioredis/issues/2217)) ([a5fad1d](https://redirect.github.com/redis/ioredis/commit/a5fad1db7bc8231c09631a99763f5c99b88d7ad9))
- **cluster:** bucket autopipelined MSET objects by their first key ([#&#8203;2207](https://redirect.github.com/redis/ioredis/issues/2207)) ([b4e3237](https://redirect.github.com/redis/ioredis/commit/b4e3237d68f8da497dd08d0a227b4b8d8ecd633b))
- **cluster:** do not reject pipeline commands for connecting nodes when offline queue is disabled ([#&#8203;2277](https://redirect.github.com/redis/ioredis/issues/2277)) ([71516ca](https://redirect.github.com/redis/ioredis/commit/71516ca3e9c8b93e01092b8915f45cfa8292f548)), closes [#&#8203;2096](https://redirect.github.com/redis/ioredis/issues/2096) [Cluster#sendCommand](https://redirect.github.com/Cluster/issues/sendCommand) [#&#8203;2276](https://redirect.github.com/redis/ioredis/issues/2276)
- **cluster:** do not throw when auto-pipelining meets an uncached slot ([#&#8203;2233](https://redirect.github.com/redis/ioredis/issues/2233)) ([e04bb49](https://redirect.github.com/redis/ioredis/commit/e04bb498383a8aef4e1bd086b0c6060771a7f12b))
- **cluster:** don't fall back to a replica when no primary is left ([#&#8203;2275](https://redirect.github.com/redis/ioredis/issues/2275)) ([c353e34](https://redirect.github.com/redis/ioredis/commit/c353e34578c2151a167fd0864fd3a1a8dd47051a))
- **cluster:** emit sharded subscriber connect errors silently ([#&#8203;2241](https://redirect.github.com/redis/ioredis/issues/2241)) ([00c9a22](https://redirect.github.com/redis/ioredis/commit/00c9a22fb96d4aa5fa3b15e6dfe36505c13fc11d))
- **cluster:** end when quit() or disconnect() is called while reconnecting ([#&#8203;2240](https://redirect.github.com/redis/ioredis/issues/2240)) ([8526785](https://redirect.github.com/redis/ioredis/commit/852678553c805a1733ceb92d193682b8cb4212f9))
- **cluster:** hash autopipelined Buffer keys by their bytes ([#&#8203;2208](https://redirect.github.com/redis/ioredis/issues/2208)) ([a8378bd](https://redirect.github.com/redis/ioredis/commit/a8378bd9a6d44823b2c1813f258a179313d4a23f)), closes [Command#getSlot](https://redirect.github.com/Command/issues/getSlot)
- **cluster:** hash lone surrogates as the UTF-8 Node sends ([#&#8203;2242](https://redirect.github.com/redis/ioredis/issues/2242)) ([cfa464d](https://redirect.github.com/redis/ioredis/commit/cfa464d830ed73665c0f4a6afcd3e215cb3f0cc3))
- **cluster:** keep forwarding sharded messages after reconnecting from end ([#&#8203;2251](https://redirect.github.com/redis/ioredis/issues/2251)) ([326e987](https://redirect.github.com/redis/ioredis/commit/326e98786577b1374bb076f6a6fb00c1c66bd5f6))
- **cluster:** map every slot when stringNumbers is enabled ([#&#8203;2255](https://redirect.github.com/redis/ioredis/issues/2255)) ([8ce4115](https://redirect.github.com/redis/ioredis/commit/8ce4115c3564d7863ee975f15ef773e640a2bd5b))
- **cluster:** match Buffer shard channels when unsubscribing ([#&#8203;2203](https://redirect.github.com/redis/ioredis/issues/2203)) ([d997d01](https://redirect.github.com/redis/ioredis/commit/d997d0141b8c77c6275cb5d1be86b8cfd0e87dad))
- **cluster:** pass the retry delay to the reconnecting event ([#&#8203;2291](https://redirect.github.com/redis/ioredis/issues/2291)) ([ed50383](https://redirect.github.com/redis/ioredis/commit/ed5038342271a7d6397299ccd3886afce3afef19))
- **cluster:** resend only the redirected command in a pipeline ([#&#8203;2214](https://redirect.github.com/redis/ioredis/issues/2214)) ([46b3191](https://redirect.github.com/redis/ioredis/commit/46b31917242dc20998eccc39183e3f54b76552e8)), closes [#&#8203;2075](https://redirect.github.com/redis/ioredis/issues/2075) [Pipeline#exec](https://redirect.github.com/Pipeline/issues/exec) [Cluster#sendCommand](https://redirect.github.com/Cluster/issues/sendCommand) [Pipeline#exec](https://redirect.github.com/Pipeline/issues/exec) [Cluster#sendCommand](https://redirect.github.com/Cluster/issues/sendCommand) [Pipeline#exec](https://redirect.github.com/Pipeline/issues/exec)
- **cluster:** stay ended when nodes removed by disconnect() end late ([#&#8203;2237](https://redirect.github.com/redis/ioredis/issues/2237)) ([61896e5](https://redirect.github.com/redis/ioredis/commit/61896e52224cb3dd53b8e8a6c439bfe960b19684)), closes [#&#8203;2217](https://redirect.github.com/redis/ioredis/issues/2217)
- **cluster:** stop refreshing slots when disconnect() is called during a refresh ([#&#8203;2249](https://redirect.github.com/redis/ioredis/issues/2249)) ([80501ed](https://redirect.github.com/redis/ioredis/commit/80501edc2f6d34869b6c366cb20bc72604885c6c))
- **cluster:** support zero-argument sunsubscribe with sharded subscribers ([#&#8203;2137](https://redirect.github.com/redis/ioredis/issues/2137)) ([13ff050](https://redirect.github.com/redis/ioredis/commit/13ff050989c139843d3544a4ca556f2740a5619d)), closes [#&#8203;2133](https://redirect.github.com/redis/ioredis/issues/2133)
- **cluster:** vendor cluster-key-slot to fix empty hash tag slot bug ([#&#8203;2172](https://redirect.github.com/redis/ioredis/issues/2172)) ([b479b76](https://redirect.github.com/redis/ioredis/commit/b479b7627e51baec5f9a58a8d3d7640d97bcf3e5))
- correct Sentinel retry ordering after node connection failures ([#&#8203;2246](https://redirect.github.com/redis/ioredis/issues/2246)) ([a10e0fa](https://redirect.github.com/redis/ioredis/commit/a10e0faeab10ccad1a7b74188ab1476208e6c437))
- decode integer replies up to MAX_SAFE_INTEGER exactly ([#&#8203;2164](https://redirect.github.com/redis/ioredis/issues/2164)) ([28940b5](https://redirect.github.com/redis/ioredis/commit/28940b5e29f38ce4252f1f30dc3cdc38e32f540c))
- decode RESP3 attribute replies instead of failing the connection ([#&#8203;2213](https://redirect.github.com/redis/ioredis/issues/2213)) ([6a8cb3e](https://redirect.github.com/redis/ioredis/commit/6a8cb3e87424b07814322cf79de6873563fb0592)), closes [#decodeNestedType](https://redirect.github.com/redis/ioredis/issues/decodeNestedType) [#decodeMapAsObject](https://redirect.github.com/redis/ioredis/issues/decodeMapAsObject) [#decodeMapKey](https://redirect.github.com/redis/ioredis/issues/decodeMapKey)
- decode RESP3 doubles with Number ([#&#8203;2150](https://redirect.github.com/redis/ioredis/issues/2150)) ([6fb5a10](https://redirect.github.com/redis/ioredis/commit/6fb5a10bb8a3c2d61a7c8484e6ffec331cca2724))
- end when quit() or disconnect() is called while reconnecting ([#&#8203;2245](https://redirect.github.com/redis/ioredis/issues/2245)) ([81bc16a](https://redirect.github.com/redis/ioredis/commit/81bc16a2801313b9990a0784094a552dfe1615c5))
- handle rejection from the db-restoring select on reconnectOnError ([#&#8203;2229](https://redirect.github.com/redis/ioredis/issues/2229)) ([1b744ca](https://redirect.github.com/redis/ioredis/commit/1b744ca441c10122d6565e4a6e96b6007de4be0b))
- handle rejections from auto-resubscribe and select on reconnect ([#&#8203;2187](https://redirect.github.com/redis/ioredis/issues/2187)) ([de2fbdf](https://redirect.github.com/redis/ioredis/commit/de2fbdf219346e948a54319d68022861615fb540))
- inherit connectTimeout for cluster subscribers ([#&#8203;2220](https://redirect.github.com/redis/ioredis/issues/2220)) ([db57c2d](https://redirect.github.com/redis/ioredis/commit/db57c2d9d0b6f089bd95938e8483459573272e64))
- keep String.prototype in fast mode after defining VerbatimString ([#&#8203;2206](https://redirect.github.com/redis/ioredis/issues/2206)) ([90e1261](https://redirect.github.com/redis/ioredis/commit/90e1261ce71f4e77ad00f54690eda54123c34bc6))
- keep subscriber mode while other channel kinds remain subscribed ([#&#8203;2196](https://redirect.github.com/redis/ioredis/issues/2196)) ([eb97beb](https://redirect.github.com/redis/ioredis/commit/eb97bebf60946303d5f82b01d293888e7339aff0))
- keep the exec error out of its own previousErrors ([#&#8203;2218](https://redirect.github.com/redis/ioredis/issues/2218)) ([2c602cf](https://redirect.github.com/redis/ioredis/commit/2c602cf32a0a261d0f7c041d27674ec0ff2de56d))
- keep the selected db for commands queued while reconnecting ([#&#8203;2235](https://redirect.github.com/redis/ioredis/issues/2235)) ([9f90154](https://redirect.github.com/redis/ioredis/commit/9f901544db31e1fb5947be9ab55b63882eefd1b8))
- preserve empty keys and match patterns in scan streams ([#&#8203;2199](https://redirect.github.com/redis/ioredis/issues/2199)) ([b169c3a](https://redirect.github.com/redis/ioredis/commit/b169c3af29887aec8cf1a879dc9c808192e3d3d9))
- redact credentials from the command attached to errors ([#&#8203;2231](https://redirect.github.com/redis/ioredis/issues/2231)) ([a26f8de](https://redirect.github.com/redis/ioredis/commit/a26f8debd7fb83c35a19d0f3d92726b6706d2186)), closes [#&#8203;1713](https://redirect.github.com/redis/ioredis/issues/1713)
- reject unfulfilled commands dropped on reconnect ([#&#8203;2194](https://redirect.github.com/redis/ioredis/issues/2194)) ([d95d05a](https://redirect.github.com/redis/ioredis/commit/d95d05a964be3687b01381224753f82c23427177)), closes [#&#8203;2193](https://redirect.github.com/redis/ioredis/issues/2193)
- reset retry attempts when connect() is called after giving up ([#&#8203;2204](https://redirect.github.com/redis/ioredis/issues/2204)) ([b597303](https://redirect.github.com/redis/ioredis/commit/b59730310716d7e4b3330ee42c140f7acd409444)), closes [#&#8203;1463](https://redirect.github.com/redis/ioredis/issues/1463)
- reset the manual close state when connect() is called after end ([#&#8203;2250](https://redirect.github.com/redis/ioredis/issues/2250)) ([7713c4b](https://redirect.github.com/redis/ioredis/commit/7713c4bbc9440f62dde0c7e846dfbc56f4009cfe))
- resolve argument-less (p)unsubscribe once its own kind is empty ([#&#8203;2238](https://redirect.github.com/redis/ioredis/issues/2238)) ([280812b](https://redirect.github.com/redis/ioredis/commit/280812bcfd042f2a6eac3bc983906db5b79daff1))
- restore the db selected by a non-lowercase SELECT after reconnecting ([#&#8203;2248](https://redirect.github.com/redis/ioredis/issues/2248)) ([400b774](https://redirect.github.com/redis/ioredis/commit/400b7746eb90757273abda42477c5a9ed712a0d6))
- **sentinel:** handle errors on failover detector connections ([#&#8203;2257](https://redirect.github.com/redis/ioredis/issues/2257)) ([09bcda5](https://redirect.github.com/redis/ioredis/commit/09bcda54026145b3f347494d4530670b6c37ab67))
- **sentinel:** retry unreachable sentinels in a loop instead of recursing ([#&#8203;2270](https://redirect.github.com/redis/ioredis/issues/2270)) ([6bee8d2](https://redirect.github.com/redis/ioredis/commit/6bee8d2178b2bf66db840a9a1ccf039a0907715d))
- **types:** accept documented TLS profile options ([#&#8203;2195](https://redirect.github.com/redis/ioredis/issues/2195)) ([56a7fb8](https://redirect.github.com/redis/ioredis/commit/56a7fb8ad31b651917f9bb0c8e5fa3bae65bb281)), closes [#&#8203;1626](https://redirect.github.com/redis/ioredis/issues/1626)
- **types:** add event overloads to Cluster interface ([#&#8203;2201](https://redirect.github.com/redis/ioredis/issues/2201)) ([3996eaf](https://redirect.github.com/redis/ioredis/commit/3996eaf2e849b9c472eb01729c7cef9f7f1e657f)), closes [#&#8203;2191](https://redirect.github.com/redis/ioredis/issues/2191)
- **types:** add smessage and smessageBuffer event overloads ([#&#8203;2191](https://redirect.github.com/redis/ioredis/issues/2191)) ([ee48f4c](https://redirect.github.com/redis/ioredis/commit/ee48f4c25138f6716de07c4da33e96590f7f01b1)), closes [#&#8203;2190](https://redirect.github.com/redis/ioredis/issues/2190)
- **types:** allow number for zrange stop argument ([#&#8203;2163](https://redirect.github.com/redis/ioredis/issues/2163)) ([932f4c2](https://redirect.github.com/redis/ioredis/commit/932f4c2903639d5b7782fe35004918d9c1e5e084))

##### Features

- add BITRANGEINTARRAY command ([#&#8203;2279](https://redirect.github.com/redis/ioredis/issues/2279)) ([b141399](https://redirect.github.com/redis/ioredis/commit/b1413993d6b51531b27fea72f336fdcb806b64d7))
- add set member expiration commands ([#&#8203;2261](https://redirect.github.com/redis/ioredis/issues/2261)) ([5efba6b](https://redirect.github.com/redis/ioredis/commit/5efba6b7b5609470937f598e327fa5ece87f8f43)), closes [redis/redis#15938](https://redirect.github.com/redis/redis/issues/15938)
- bless commands ([#&#8203;2209](https://redirect.github.com/redis/ioredis/issues/2209)) ([9181ee0](https://redirect.github.com/redis/ioredis/commit/9181ee065f5214df5e5163353ab4bf44ee3bd327))
- **cluster:** allow configuring node role for Pub/Sub subscriber ([#&#8203;2176](https://redirect.github.com/redis/ioredis/issues/2176)) ([6b9130c](https://redirect.github.com/redis/ioredis/commit/6b9130c4f9a9134a5109c3f064d9dda803047b6a))
- sharded subscriber health check ([#&#8203;2268](https://redirect.github.com/redis/ioredis/issues/2268)) ([1b25ffb](https://redirect.github.com/redis/ioredis/commit/1b25ffb6d13f75cb706c1b6815adcac58aa5132b))
- smart client handoffs ([#&#8203;2165](https://redirect.github.com/redis/ioredis/issues/2165)) ([d8ae3cb](https://redirect.github.com/redis/ioredis/commit/d8ae3cb24c534e77b2c2df2f542cbf4789d758fe))
- sorted set move commands ([#&#8203;2288](https://redirect.github.com/redis/ioredis/issues/2288)) ([2f4f09d](https://redirect.github.com/redis/ioredis/commit/2f4f09d8a1e9a86b58b55790b344e893e3a81792))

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

🔕 **Ignore**: Close this PR and you won't be reminded about this update again.

---

 - [ ] <!-- rebase-check -->If you want to rebase/retry this PR, check this box

---

This PR was generated by [Mend Renovate](https://mend.io/renovate/). View the [repository job log](https://developer.mend.io/github/nestjs/nest).
<!--renovate-debug:eyJjcmVhdGVkSW5WZXIiOiI0NC4yNjIuMSIsInVwZGF0ZWRJblZlciI6IjQ0LjI2Mi4xIiwidGFyZ2V0QnJhbmNoIjoibWFzdGVyIiwibGFiZWxzIjpbImRlcGVuZGVuY2llcyJdfQ==-->
