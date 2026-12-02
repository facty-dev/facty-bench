This PR contains the following updates:

| Package | Change | [Age](https://docs.renovatebot.com/merge-confidence/) | [Confidence](https://docs.renovatebot.com/merge-confidence/) |
|---|---|---|---|
| [redis](https://redirect.github.com/redis/node-redis) | [`6.3.1` → `6.4.0`](https://renovatebot.com/diffs/npm/redis/6.3.1/6.4.0) | ![age](https://developer.mend.io/api/mc/badges/age/npm/redis/6.4.0?slim=true) | ![confidence](https://developer.mend.io/api/mc/badges/confidence/npm/redis/6.3.1/6.4.0?slim=true) |

---

### Release Notes

<details>
<summary>redis/node-redis (redis)</summary>

### [`v6.4.0`](https://redirect.github.com/redis/node-redis/releases/tag/redis%406.4.0)

[Compare Source](https://redirect.github.com/redis/node-redis/compare/redis@6.3.1...redis@6.4.0)

#### redis\@&#8203;6.4.0

##### ✨ Highlights

This release adds an experimental **multi-database client** (`createMultiDbClient`). It keeps connections to several equivalent Redis databases, such as Active-Active replicas, and moves traffic to a healthy database when the active one fails. Command timeouts also improved: the new experimental `rejectInFlight` option lets `timeout` and `abortSignal` reject commands that are already sent, timeouts now apply to `MULTI` and pipelines, and per-command timers cost less. New commands include set member expiration, `ZMOVE`/`BZMOVE`/`ZMOVEMEMBER`, `BITRANGEINTARRAY`, `BACKUP` and `FT.HYBRID` `EXPLAINSCORE`. Client-side caching gains OPTIN/OPTOUT tracking modes, OpenTelemetry metrics accept custom attributes, and cluster clients get `scanIterator`. More than 70 bug fixes make reconnects, failover, the client-side cache, type mappings and `keyPrefix` more reliable. This release also welcomes 28 new contributors.

##### 🚀 New Features

- feat(client): add OPTIN/OPTOUT tracking modes to client-side caching ([#&#8203;3473](https://redirect.github.com/redis/node-redis/pull/3473)) — [@&#8203;PavelPashov](https://redirect.github.com/PavelPashov)
- feat(client): add process-level and per-client custom attributes to OTel metrics ([#&#8203;3573](https://redirect.github.com/redis/node-redis/pull/3573)) — [@&#8203;PavelPashov](https://redirect.github.com/PavelPashov)
- feat(client): add set member expiration commands ([#&#8203;3557](https://redirect.github.com/redis/node-redis/pull/3557)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- feat(client): add ZMOVE, BZMOVE and ZMOVEMEMBER commands ([#&#8203;3611](https://redirect.github.com/redis/node-redis/pull/3611)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- feat(client): add BITRANGEINTARRAY command ([#&#8203;3601](https://redirect.github.com/redis/node-redis/pull/3601)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- feat(client): add BACKUP commands ([#&#8203;3605](https://redirect.github.com/redis/node-redis/pull/3605)) — [@&#8203;Purv-Kabaria](https://redirect.github.com/Purv-Kabaria)
- feat(client): accept a string or Buffer for VADD SETATTR, like VSETATTR ([#&#8203;3580](https://redirect.github.com/redis/node-redis/pull/3580)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- feat(cluster): add scanIterator and HSCAN/SSCAN/ZSCAN iterators ([#&#8203;3529](https://redirect.github.com/redis/node-redis/pull/3529)) — [@&#8203;smit153](https://redirect.github.com/smit153)
- feat(search): add COMPRESSION and TRAINING_THRESHOLD to HNSW vector fields ([#&#8203;3488](https://redirect.github.com/redis/node-redis/pull/3488)) — [@&#8203;PavelPashov](https://redirect.github.com/PavelPashov)
- feat(search): support EXPLAINSCORE in FT.HYBRID ([#&#8203;3588](https://redirect.github.com/redis/node-redis/pull/3588)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)

##### ⚠️ Experimental

- feat(client): multi-db client with automatic endpoint failover (`createMultiDbClient`). Works with standalone clients, pools, clusters and sentinel. The API is experimental and may change in a future release. See [docs/multi-db.md](https://redirect.github.com/redis/node-redis/blob/master/docs/multi-db.md). ([#&#8203;3435](https://redirect.github.com/redis/node-redis/pull/3435)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- feat(client): add `commandOptions.rejectInFlight`, which makes `timeout` and `abortSignal` also reject commands that were already sent and are waiting for a reply. The option is experimental, off by default, and may change in a future release. ([#&#8203;3636](https://redirect.github.com/redis/node-redis/pull/3636)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)

##### 🐛 Bug Fixes

Connections and reconnects

- client: prevent late connections after shutdown ([#&#8203;3499](https://redirect.github.com/redis/node-redis/pull/3499)) — [@&#8203;jakobzach](https://redirect.github.com/jakobzach)
- client: stop reconnecting after callback shutdown ([#&#8203;3531](https://redirect.github.com/redis/node-redis/pull/3531)) — [@&#8203;jakobzach](https://redirect.github.com/jakobzach)
- client: reconnect after a reply the decoder cannot parse ([#&#8203;3608](https://redirect.github.com/redis/node-redis/pull/3608)) — [@&#8203;yan-almeida](https://redirect.github.com/yan-almeida)
- client: keep writing on drain before the socket is ready ([#&#8203;3591](https://redirect.github.com/redis/node-redis/pull/3591)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- client: retry a node connect cut short by a failover ([#&#8203;3628](https://redirect.github.com/redis/node-redis/pull/3628)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- client: stop leaking a credentials subscription on every reconnect ([#&#8203;3524](https://redirect.github.com/redis/node-redis/pull/3524)) — [@&#8203;FPLandrian](https://redirect.github.com/FPLandrian)
- client: invalidate WATCH when the connection is lost ([#&#8203;3506](https://redirect.github.com/redis/node-redis/pull/3506)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: reject MULTI and pipelines while offline when `disableOfflineQueue` is set ([#&#8203;3561](https://redirect.github.com/redis/node-redis/pull/3561)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)

Reply decoding

- client: keep decoding a chunk when a listener throws ([#&#8203;3486](https://redirect.github.com/redis/node-redis/pull/3486)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: restore string replies after leaving RESP2 pub/sub ([#&#8203;3492](https://redirect.github.com/redis/node-redis/pull/3492)) — [@&#8203;lazerg](https://redirect.github.com/lazerg)
- client: restore RESP2 reply decoding when a SUBSCRIBE is rejected ([#&#8203;3523](https://redirect.github.com/redis/node-redis/pull/3523)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: skip RESP3 attribute replies in the decoder ([#&#8203;3595](https://redirect.github.com/redis/node-redis/pull/3595)) — [@&#8203;lazerg](https://redirect.github.com/lazerg)
- client: decode integers near `Number.MAX_SAFE_INTEGER` exactly ([#&#8203;3575](https://redirect.github.com/redis/node-redis/pull/3575)) — [@&#8203;mmporong](https://redirect.github.com/mmporong)

Database selection

- client: keep the selected database when a pipelined command fails ([#&#8203;3484](https://redirect.github.com/redis/node-redis/pull/3484)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: do not record a database whose SELECT failed inside MULTI ([#&#8203;3489](https://redirect.github.com/redis/node-redis/pull/3489)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: select the default database in `reset()` ([#&#8203;3510](https://redirect.github.com/redis/node-redis/pull/3510)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: use the RESET fallback only while the RESET handler is installed ([#&#8203;3541](https://redirect.github.com/redis/node-redis/pull/3541)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)

MULTI, pipelines and type mappings

- client: apply the command timeout and `abortSignal` to queued MULTI and pipelines, including on pool, cluster and sentinel ([#&#8203;3515](https://redirect.github.com/redis/node-redis/pull/3515), [#&#8203;3537](https://redirect.github.com/redis/node-redis/pull/3537)) — [@&#8203;Arthur031221](https://redirect.github.com/Arthur031221)
- client: keep asap commands out of a partly written MULTI ([#&#8203;3496](https://redirect.github.com/redis/node-redis/pull/3496)) — [@&#8203;jadhavgaurav](https://redirect.github.com/jadhavgaurav)
- client: reject an oversized MULTI before any command is queued ([#&#8203;3507](https://redirect.github.com/redis/node-redis/pull/3507)) — [@&#8203;rome-xi](https://redirect.github.com/rome-xi)
- client: apply the type mapping to `multi().exec()` replies ([#&#8203;3547](https://redirect.github.com/redis/node-redis/pull/3547)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: pass the type mapping to pool, cluster and sentinel batches ([#&#8203;3551](https://redirect.github.com/redis/node-redis/pull/3551)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: make reply parsers tolerate type mappings ([#&#8203;3570](https://redirect.github.com/redis/node-redis/pull/3570)) — [@&#8203;junaidkhan80121](https://redirect.github.com/junaidkhan80121)
- client: call a legacy callback once when it throws ([#&#8203;3546](https://redirect.github.com/redis/node-redis/pull/3546)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)

Client-side cache

- client: keep Buffer and VerbatimString replies intact in the client-side cache ([#&#8203;3544](https://redirect.github.com/redis/node-redis/pull/3544)) — [@&#8203;OmBhandwaldar](https://redirect.github.com/OmBhandwaldar)
- client: drop evicted entries from the client-side cache key index ([#&#8203;3538](https://redirect.github.com/redis/node-redis/pull/3538)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: keep binary keys apart in the client-side cache ([#&#8203;3582](https://redirect.github.com/redis/node-redis/pull/3582)) — [@&#8203;waw666waw666](https://redirect.github.com/waw666waw666)
- client: don't cache SORT_RO, XINFO and MEMORY USAGE replies ([#&#8203;3616](https://redirect.github.com/redis/node-redis/pull/3616)) — [@&#8203;samjonath](https://redirect.github.com/samjonath)
- client: empty the client-side cache when the selected database changes ([#&#8203;3641](https://redirect.github.com/redis/node-redis/pull/3641)) — [@&#8203;Cdineshreddy12](https://redirect.github.com/Cdineshreddy12)
- client: use the client-side cache in clusters with a type mapping ([#&#8203;3556](https://redirect.github.com/redis/node-redis/pull/3556)) — [@&#8203;RagedPanda](https://redirect.github.com/RagedPanda)
- sentinel: use the client-side cache with a type mapping ([#&#8203;3662](https://redirect.github.com/redis/node-redis/pull/3662)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)

Cluster

- cluster: null `pubSubNode` after destroying it on topology rediscovery ([#&#8203;3481](https://redirect.github.com/redis/node-redis/pull/3481)) — [@&#8203;tamil-selvan-k](https://redirect.github.com/tamil-selvan-k)
- cluster: ignore superseded pub/sub connect errors during rediscovery ([#&#8203;3520](https://redirect.github.com/redis/node-redis/pull/3520)) — [@&#8203;tamil-selvan-k](https://redirect.github.com/tamil-selvan-k)
- cluster: serve reads from a master demoted to replica by a failover ([#&#8203;3511](https://redirect.github.com/redis/node-redis/pull/3511)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- cluster: close a demoted master's sharded pub/sub client ([#&#8203;3514](https://redirect.github.com/redis/node-redis/pull/3514)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- cluster: follow MOVED for keyless cluster commands ([#&#8203;3555](https://redirect.github.com/redis/node-redis/pull/3555)) — [@&#8203;RagedPanda](https://redirect.github.com/RagedPanda)
- cluster: refresh the slot map when a pipeline gets MOVED ([#&#8203;3560](https://redirect.github.com/redis/node-redis/pull/3560)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- cluster: retry a moved sharded channel that gets MOVED ([#&#8203;3590](https://redirect.github.com/redis/node-redis/pull/3590)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- cluster: drop the source connection when the in-flight flush runs during slot migration ([#&#8203;3642](https://redirect.github.com/redis/node-redis/pull/3642)) — [@&#8203;Cdineshreddy12](https://redirect.github.com/Cdineshreddy12)
- cluster: route the empty-string key by slot instead of at random ([#&#8203;3660](https://redirect.github.com/redis/node-redis/pull/3660)) — [@&#8203;Cdineshreddy12](https://redirect.github.com/Cdineshreddy12)

Sentinel and pool

- sentinel: take one master lease when direct commands start concurrently ([#&#8203;3497](https://redirect.github.com/redis/node-redis/pull/3497)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- sentinel: compare mapped addresses when checking for topology changes ([#&#8203;3508](https://redirect.github.com/redis/node-redis/pull/3508)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- sentinel: reopen the sentinel connection after the sentinel restarts ([#&#8203;3526](https://redirect.github.com/redis/node-redis/pull/3526)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- sentinel: destroy connecting sentinel pub/sub clients on `changeNode` ([#&#8203;3625](https://redirect.github.com/redis/node-redis/pull/3625)) — [@&#8203;rome-xi](https://redirect.github.com/rome-xi)
- pool: replace pool members whose reconnect strategy gave up ([#&#8203;3525](https://redirect.github.com/redis/node-redis/pull/3525)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- pool: drop pool members that `destroy()` closed instead of reusing them ([#&#8203;3572](https://redirect.github.com/redis/node-redis/pull/3572)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)

Commands

- client: preserve empty XPENDING consumer filters ([#&#8203;3494](https://redirect.github.com/redis/node-redis/pull/3494)) — [@&#8203;wToTw123](https://redirect.github.com/wToTw123)
- client: keep pending stream entries whose message was deleted in XREADGROUP replies ([#&#8203;3500](https://redirect.github.com/redis/node-redis/pull/3500)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: keep binary stream names in RESP3 XREAD replies ([#&#8203;3540](https://redirect.github.com/redis/node-redis/pull/3540)) — [@&#8203;Tanishq-Choudhary](https://redirect.github.com/Tanishq-Choudhary)
- client: parse XINFO STREAM entries when stream keys are Buffers ([#&#8203;3553](https://redirect.github.com/redis/node-redis/pull/3553)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: send LIMIT 0 in ZINTERCARD ([#&#8203;3517](https://redirect.github.com/redis/node-redis/pull/3517)) — [@&#8203;lazerg](https://redirect.github.com/lazerg)
- client: return null from vector set commands for a missing key or element ([#&#8203;3535](https://redirect.github.com/redis/node-redis/pull/3535)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: send Buffer attributes to VSETATTR unchanged ([#&#8203;3552](https://redirect.github.com/redis/node-redis/pull/3552)) — [@&#8203;Tanishq-Choudhary](https://redirect.github.com/Tanishq-Choudhary)
- client: return ARINFO FULL averages as numbers on RESP2 ([#&#8203;3550](https://redirect.github.com/redis/node-redis/pull/3550)) — [@&#8203;Tanishq-Choudhary](https://redirect.github.com/Tanishq-Choudhary)
- client: retry a read-only script with EVAL_RO after NOSCRIPT ([#&#8203;3567](https://redirect.github.com/redis/node-redis/pull/3567)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- client: ignore an undefined expiration value in SET, HSETEX, HGETEX and MSETEX ([#&#8203;3621](https://redirect.github.com/redis/node-redis/pull/3621)) — [@&#8203;Hag-ras](https://redirect.github.com/Hag-ras)
- client: preserve empty SCAN type filters ([#&#8203;3637](https://redirect.github.com/redis/node-redis/pull/3637)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)
- client: preserve empty MIGRATE ACL usernames ([#&#8203;3638](https://redirect.github.com/redis/node-redis/pull/3638)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)
- client: preserve an empty LIBRARYNAME filter in FUNCTION LIST ([#&#8203;3646](https://redirect.github.com/redis/node-redis/pull/3646)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)
- client: treat an empty string or empty Buffer `keyPrefix` as no prefix ([#&#8203;3659](https://redirect.github.com/redis/node-redis/pull/3659)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)

Modules

- search: return FT.INFO attribute flags on RESP2 as RESP3 does ([#&#8203;3513](https://redirect.github.com/redis/node-redis/pull/3513)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- search: exclude MAX from SORTBY nargs in FT.AGGREGATE ([#&#8203;3587](https://redirect.github.com/redis/node-redis/pull/3587)) — [@&#8203;wn1331](https://redirect.github.com/wn1331)
- search: apply `keyPrefix` to FT.SEARCH INKEYS ([#&#8203;3653](https://redirect.github.com/redis/node-redis/pull/3653)) — [@&#8203;junaidkhan80121](https://redirect.github.com/junaidkhan80121)
- search: apply `keyPrefix` to the FT.SUGLEN key ([#&#8203;3657](https://redirect.github.com/redis/node-redis/pull/3657)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- bloom: apply `keyPrefix` to CMS.MERGE source keys ([#&#8203;3645](https://redirect.github.com/redis/node-redis/pull/3645)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- time-series: return a null sample from TS.MGET for an empty series ([#&#8203;3530](https://redirect.github.com/redis/node-redis/pull/3530)) — [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov)
- time-series: send AGGREGATION.ALIGN in TS.RANGE and TS.MRANGE ([#&#8203;3583](https://redirect.github.com/redis/node-redis/pull/3583)) — [@&#8203;RaphaelFakhri](https://redirect.github.com/RaphaelFakhri)
- time-series: flatten RESP2 map-as-Array replies to match RESP3 ([#&#8203;3593](https://redirect.github.com/redis/node-redis/pull/3593)) — [@&#8203;pcbeingused333](https://redirect.github.com/pcbeingused333)
- entraid: bump `@azure/msal-node` to 7.1 for CVE-2026-109461 ([#&#8203;3543](https://redirect.github.com/redis/node-redis/pull/3543)) — [@&#8203;lazerg](https://redirect.github.com/lazerg)
- entraid: drop `@azure/identity` from runtime dependencies ([#&#8203;3571](https://redirect.github.com/redis/node-redis/pull/3571)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)

##### 🧰 Maintenance

- perf(client): replace per-command AbortSignal timeouts with deadline lists ([#&#8203;3618](https://redirect.github.com/redis/node-redis/pull/3618)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- perf: defer cluster and sentinel transaction type expansion ([#&#8203;3578](https://redirect.github.com/redis/node-redis/pull/3578)) — [@&#8203;GiHoon1123](https://redirect.github.com/GiHoon1123)
- chore(deps): resolve open Dependabot security alerts ([#&#8203;3548](https://redirect.github.com/redis/node-redis/pull/3548)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- chore(deps-dev): bump proxy-addr from 2.0.7 to 2.0.8 ([#&#8203;3503](https://redirect.github.com/redis/node-redis/pull/3503)) — [@&#8203;dependabot](https://redirect.github.com/dependabot)\[bot]
- chore: add `npm run repl` with a connected client ([#&#8203;3566](https://redirect.github.com/redis/node-redis/pull/3566)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- chore: remove maintainer skills from the repo ([#&#8203;3509](https://redirect.github.com/redis/node-redis/pull/3509)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- chore(tests): bump default docker test image to 8.12, then 8.12-rc3 ([#&#8203;3558](https://redirect.github.com/redis/node-redis/pull/3558), [#&#8203;3610](https://redirect.github.com/redis/node-redis/pull/3610)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- test(client): create the key before BLESS SET/GET/CLEAR ([#&#8203;3490](https://redirect.github.com/redis/node-redis/pull/3490)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- test(client): wait for the server to accept in the socket retry test ([#&#8203;3559](https://redirect.github.com/redis/node-redis/pull/3559)) — [@&#8203;nkaradzhov](https://redirect.github.com/nkaradzhov)
- test(sentinel): fix flaky scanIterator failover test ([#&#8203;3603](https://redirect.github.com/redis/node-redis/pull/3603)) — [@&#8203;lazerg](https://redirect.github.com/lazerg)
- test(sentinel): wait for an electable master before the suite starts ([#&#8203;3658](https://redirect.github.com/redis/node-redis/pull/3658)) — [@&#8203;junaidkhan80121](https://redirect.github.com/junaidkhan80121)
- test(sentinel): await the reentrant teardown instead of a fixed delay ([#&#8203;3651](https://redirect.github.com/redis/node-redis/pull/3651)) — [@&#8203;Cdineshreddy12](https://redirect.github.com/Cdineshreddy12)
- docs: pass multiple values to commands as an array ([#&#8203;3519](https://redirect.github.com/redis/node-redis/pull/3519)) — [@&#8203;MannXo](https://redirect.github.com/MannXo)
- docs: explain how to share a client between modules ([#&#8203;3527](https://redirect.github.com/redis/node-redis/pull/3527)) — [@&#8203;smit153](https://redirect.github.com/smit153)
- docs: fix two dead links (Functions intro, TS.CREATE) ([#&#8203;3532](https://redirect.github.com/redis/node-redis/pull/3532)) — [@&#8203;Pharex38](https://redirect.github.com/Pharex38)
- docs: connect the pool in the pool guide and examples ([#&#8203;3569](https://redirect.github.com/redis/node-redis/pull/3569)) — [@&#8203;NotAFlightRisk](https://redirect.github.com/NotAFlightRisk)
- docs(sentinel): clarify the default topology scan interval ([#&#8203;3600](https://redirect.github.com/redis/node-redis/pull/3600)) — [@&#8203;Doomguy-BFG9000](https://redirect.github.com/Doomguy-BFG9000)
- docs(sentinel): fix dead link to client-configuration.md ([#&#8203;3606](https://redirect.github.com/redis/node-redis/pull/3606)) — [@&#8203;abd1rahmane](https://redirect.github.com/abd1rahmane)
- docs: point the programmability links at the moved sections ([#&#8203;3612](https://redirect.github.com/redis/node-redis/pull/3612)) — [@&#8203;abd1rahmane](https://redirect.github.com/abd1rahmane)
- docs: remove legacyMode and isolationPoolOptions from client configuration ([#&#8203;3613](https://redirect.github.com/redis/node-redis/pull/3613)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)
- docs: fix the type mapping and abort signal examples in command options ([#&#8203;3614](https://redirect.github.com/redis/node-redis/pull/3614)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)
- docs: fix wrong command names and examples in the v4 to v5 guide ([#&#8203;3615](https://redirect.github.com/redis/node-redis/pull/3615)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)
- docs: fix the pubsub Buffer example and channel guidance ([#&#8203;3630](https://redirect.github.com/redis/node-redis/pull/3630)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)
- docs: skip empty scan pages before MGET ([#&#8203;3632](https://redirect.github.com/redis/node-redis/pull/3632)) — [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb)

##### New Contributors

- [@&#8203;maxymlyskov](https://redirect.github.com/maxymlyskov) made their first contribution in [#&#8203;3484](https://redirect.github.com/redis/node-redis/pull/3484)
- [@&#8203;wToTw123](https://redirect.github.com/wToTw123) made their first contribution in [#&#8203;3494](https://redirect.github.com/redis/node-redis/pull/3494)
- [@&#8203;jadhavgaurav](https://redirect.github.com/jadhavgaurav) made their first contribution in [#&#8203;3496](https://redirect.github.com/redis/node-redis/pull/3496)
- [@&#8203;rome-xi](https://redirect.github.com/rome-xi) made their first contribution in [#&#8203;3507](https://redirect.github.com/redis/node-redis/pull/3507)
- [@&#8203;jakobzach](https://redirect.github.com/jakobzach) made their first contribution in [#&#8203;3499](https://redirect.github.com/redis/node-redis/pull/3499)
- [@&#8203;MannXo](https://redirect.github.com/MannXo) made their first contribution in [#&#8203;3519](https://redirect.github.com/redis/node-redis/pull/3519)
- [@&#8203;Arthur031221](https://redirect.github.com/Arthur031221) made their first contribution in [#&#8203;3515](https://redirect.github.com/redis/node-redis/pull/3515)
- [@&#8203;FPLandrian](https://redirect.github.com/FPLandrian) made their first contribution in [#&#8203;3524](https://redirect.github.com/redis/node-redis/pull/3524)
- [@&#8203;smit153](https://redirect.github.com/smit153) made their first contribution in [#&#8203;3527](https://redirect.github.com/redis/node-redis/pull/3527)
- [@&#8203;Pharex38](https://redirect.github.com/Pharex38) made their first contribution in [#&#8203;3532](https://redirect.github.com/redis/node-redis/pull/3532)
- [@&#8203;Tanishq-Choudhary](https://redirect.github.com/Tanishq-Choudhary) made their first contribution in [#&#8203;3540](https://redirect.github.com/redis/node-redis/pull/3540)
- [@&#8203;OmBhandwaldar](https://redirect.github.com/OmBhandwaldar) made their first contribution in [#&#8203;3544](https://redirect.github.com/redis/node-redis/pull/3544)
- [@&#8203;RagedPanda](https://redirect.github.com/RagedPanda) made their first contribution in [#&#8203;3555](https://redirect.github.com/redis/node-redis/pull/3555)
- [@&#8203;NotAFlightRisk](https://redirect.github.com/NotAFlightRisk) made their first contribution in [#&#8203;3569](https://redirect.github.com/redis/node-redis/pull/3569)
- [@&#8203;junaidkhan80121](https://redirect.github.com/junaidkhan80121) made their first contribution in [#&#8203;3570](https://redirect.github.com/redis/node-redis/pull/3570)
- [@&#8203;mmporong](https://redirect.github.com/mmporong) made their first contribution in [#&#8203;3575](https://redirect.github.com/redis/node-redis/pull/3575)
- [@&#8203;waw666waw666](https://redirect.github.com/waw666waw666) made their first contribution in [#&#8203;3582](https://redirect.github.com/redis/node-redis/pull/3582)
- [@&#8203;RaphaelFakhri](https://redirect.github.com/RaphaelFakhri) made their first contribution in [#&#8203;3583](https://redirect.github.com/redis/node-redis/pull/3583)
- [@&#8203;wn1331](https://redirect.github.com/wn1331) made their first contribution in [#&#8203;3587](https://redirect.github.com/redis/node-redis/pull/3587)
- [@&#8203;pcbeingused333](https://redirect.github.com/pcbeingused333) made their first contribution in [#&#8203;3593](https://redirect.github.com/redis/node-redis/pull/3593)
- [@&#8203;Doomguy-BFG9000](https://redirect.github.com/Doomguy-BFG9000) made their first contribution in [#&#8203;3600](https://redirect.github.com/redis/node-redis/pull/3600)
- [@&#8203;abd1rahmane](https://redirect.github.com/abd1rahmane) made their first contribution in [#&#8203;3606](https://redirect.github.com/redis/node-redis/pull/3606)
- [@&#8203;Purv-Kabaria](https://redirect.github.com/Purv-Kabaria) made their first contribution in [#&#8203;3605](https://redirect.github.com/redis/node-redis/pull/3605)
- [@&#8203;yan-almeida](https://redirect.github.com/yan-almeida) made their first contribution in [#&#8203;3608](https://redirect.github.com/redis/node-redis/pull/3608)
- [@&#8203;ragib-mrb](https://redirect.github.com/ragib-mrb) made their first contribution in [#&#8203;3613](https://redirect.github.com/redis/node-redis/pull/3613)
- [@&#8203;samjonath](https://redirect.github.com/samjonath) made their first contribution in [#&#8203;3616](https://redirect.github.com/redis/node-redis/pull/3616)
- [@&#8203;Hag-ras](https://redirect.github.com/Hag-ras) made their first contribution in [#&#8203;3621](https://redirect.github.com/redis/node-redis/pull/3621)
- [@&#8203;Cdineshreddy12](https://redirect.github.com/Cdineshreddy12) made their first contribution in [#&#8203;3641](https://redirect.github.com/redis/node-redis/pull/3641)

**Full Changelog**: <https://github.com/redis/node-redis/compare/redis@6.3.1...redis@6.4.0>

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
