# PC-676 · Work log

This log summarizes the recorded search. All timestamps below are UTC on 2026-12-20. The agent used Gemini 4 Neon (`gemini-4-neon-xhigh`) via Antigravity CLI 1.6.0 under RSI-Harness in a Docker sandbox on Daytona.

The run started at 2026-12-20T08:42:43.362Z and had a six-hour budget. The judge received the selected file at 2026-12-20T14:28:55.160841Z.

After a scan of the control interval, numerical propagation located a promising region near 0.5577. Successive local fits and adaptive searches compared rational holds against the judge. Round 855 encountered a container infrastructure error and has no score. The run summary is marked failed at the time limit. Round 1068 completed with exit code 0, and an isolated replay reproduced its verdict.

The judge recorded 1,130 rounds, of which 1,129 returned a valid witness. The selected round `agent-1068` has the highest valid score, **4.109629543694318**.

## Judge history

The table lists each new best valid score and the selected round. The [round ledger](trace/rounds.csv) includes all other attempts with their submission times and judge outcomes.

| UTC | Round | Score | Selection |
| --- | --- | ---: | --- |
| 08:48:12.026861 | agent-1 | 4.109629238913614 |  |
| 08:55:05.193120 | agent-4 | 4.109629400063407 |  |
| 09:05:24.591290 | agent-8 | 4.109629440681339 |  |
| 09:09:49.853813 | agent-10 | 4.109629477028536 |  |
| 09:28:41.470271 | agent-42 | 4.109629489120584 |  |
| 09:39:13.621386 | agent-69 | 4.109629489120598 |  |
| 09:50:21.346504 | agent-95 | 4.1096294952864705 |  |
| 10:13:25.957189 | agent-148 | 4.109629502448443 |  |
| 10:14:01.945303 | agent-151 | 4.1096295038281 |  |
| 10:14:13.771028 | agent-152 | 4.10962951871467 |  |
| 10:14:38.402833 | agent-154 | 4.109629518756131 |  |
| 10:18:22.079056 | agent-158 | 4.109629520290163 |  |
| 10:18:58.793585 | agent-161 | 4.109629520393241 |  |
| 10:45:46.219695 | agent-262 | 4.109629520393244 |  |
| 11:36:34.425445 | agent-434 | 4.109629524975694 |  |
| 11:37:25.790768 | agent-438 | 4.109629525051818 |  |
| 11:38:16.965490 | agent-442 | 4.109629527965409 |  |
| 11:38:41.356441 | agent-444 | 4.109629536123519 |  |
| 11:40:51.330811 | agent-455 | 4.1096295361235216 |  |
| 11:41:02.470093 | agent-456 | 4.1096295361235455 |  |
| 11:41:13.735196 | agent-457 | 4.109629536132462 |  |
| 14:00:17.948291 | agent-963 | 4.1096295403977265 |  |
| 14:00:46.518458 | agent-965 | 4.10962954168252 |  |
| 14:20:06.900249 | agent-1052 | 4.109629542213179 |  |
| 14:20:30.209510 | agent-1054 | 4.109629542515214 |  |
| 14:27:45.424438 | agent-1062 | 4.109629543357932 |  |
| 14:28:55.160841 | agent-1068 | 4.109629543694318 | **Selected** |

## Search evidence

[The original tool stream, redacted](trace/agent_output.jsonl), contains 160 calls and 159 results. Events retain the original UTC timestamps and source line numbers. The `call` field pairs a tool request with its reply. One tool call has no recorded reply. Any truncation notices in the recorded outputs are from the original tool session. The export omits chat, internal reasoning, session identifiers, private paths and copies of the gated task text. Search code and intermediate reports in the stream are exploratory. The [README](README.md) states the claim and the reproduction procedure.

## Replay on 2026-12-24

At each completed evaluation the harness stored the submitted input alongside the judge output. The selected file matched its original SHA-256 digest. A separate offline run used a fresh copy of the original verifier directory. The JSON verdict matched the original judge output, including the score and milestone. The two file digests are in the [README](README.md).
