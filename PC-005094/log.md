# PC-5094 · Work log

This log summarizes the recorded search. All timestamps below are UTC on 2026-12-20. The agent used Gemini 4 Neon (`gemini-4-neon-xhigh`) via Antigravity CLI 1.6.0 under RSI-Harness in a Docker sandbox on Daytona.

The run started at 2026-12-20T08:45:57.745Z and had a six-hour budget. The judge received the selected file at 2026-12-20T11:07:20.998884Z.

The search compared interval estimates with judge feedback at several grid sizes and refined the endpoint in ticks. Round 30 first attained this score. Twenty-eight rounds tied at the maximum, including the selected round 213. Rounds 30 and 213 encode the same three integer values.

The judge recorded 217 rounds, of which 58 returned a valid witness. The selected round `agent-213` has the highest valid score, **0.1677803434431553**.

## Judge history

The table lists each new best valid score and the selected round. The [round ledger](trace/rounds.csv) includes all other attempts with their submission times and judge outcomes.

| UTC | Round | Score | Selection |
| --- | --- | ---: | --- |
| 08:47:19.395180 | agent-1 | 0.16673281323164701 |  |
| 08:48:30.778553 | agent-4 | 0.1672532670199871 |  |
| 08:48:37.680273 | agent-5 | 0.16751349344849586 |  |
| 08:48:44.354468 | agent-6 | 0.16764360666275024 |  |
| 08:48:51.474051 | agent-7 | 0.16770866326987743 |  |
| 08:48:58.542013 | agent-8 | 0.16774119157344103 |  |
| 08:49:05.782294 | agent-9 | 0.1677574561908841 |  |
| 08:50:08.890148 | agent-11 | 0.16776558756828308 |  |
| 08:50:16.116231 | agent-12 | 0.16776965372264385 |  |
| 08:50:23.542151 | agent-13 | 0.16777168679982424 |  |
| 08:50:31.198451 | agent-14 | 0.16777270287275314 |  |
| 08:50:39.334472 | agent-15 | 0.16777321137487888 |  |
| 08:50:47.215658 | agent-16 | 0.16777346562594175 |  |
| 08:50:55.159973 | agent-17 | 0.1677735922858119 |  |
| 08:51:09.676358 | agent-19 | 0.16777362395077944 |  |
| 08:51:32.371126 | agent-22 | 0.16777362767606974 |  |
| 08:51:39.914583 | agent-23 | 0.16777362953871489 |  |
| 08:53:49.797856 | agent-30 | 0.1677803434431553 |  |
| 11:07:20.998884 | agent-213 | 0.1677803434431553 | **Selected** |

## Search evidence

[The original tool stream, redacted](trace/agent_output.jsonl), contains 284 calls and 284 results. Events retain the original UTC timestamps and source line numbers. The `call` field pairs a tool request with its reply. Any truncation notices in the recorded outputs are from the original tool session. The export omits chat, internal reasoning, session identifiers, private paths and copies of the gated task text. Search code and intermediate reports in the stream are exploratory. The [README](README.md) states the claim and the reproduction procedure.

## Replay on 2026-12-24

At each completed evaluation the harness stored the submitted input alongside the judge output. The selected file matched its original SHA-256 digest. A separate offline run used a fresh copy of the original verifier directory. The JSON verdict matched the original judge output, including the score and milestone. The two file digests are in the [README](README.md).
