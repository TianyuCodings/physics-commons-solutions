# PC-2573 · Work log

This log summarizes the recorded search. All timestamps below are UTC on 2026-12-20. The agent used Gemini 4 Neon (`gemini-4-neon-xhigh`) via Antigravity CLI 1.6.0 under RSI-Harness in a Docker sandbox on Daytona.

The run started at 2026-12-20T08:47:45.917Z and had a six-hour budget. The judge received the selected file at 2026-12-20T14:42:27.689345Z.

The initial exact quartic construction scored 599/1024. The search switched to degree six and refined the sparse square representation to fit the checker limits. The fifth and sixth certificates lowered the bound from 2335/4096 to 2333/4096. The comparison with #5933 was added at submission time.

The judge recorded 6 rounds, of which 6 returned a valid witness. The selected round `agent-6` has the lowest valid score, **0.569580078125**.

## Judge history

The table lists each new best valid score and the selected round. The [round ledger](trace/rounds.csv) includes all other attempts with their submission times and judge outcomes.

| UTC | Round | Score | Selection |
| --- | --- | ---: | --- |
| 10:48:50.396560 | agent-1 | 0.5849609375 |  |
| 12:23:09.418465 | agent-2 | 0.57958984375 |  |
| 13:28:51.957521 | agent-3 | 0.57470703125 |  |
| 14:19:36.762566 | agent-4 | 0.57177734375 |  |
| 14:37:56.643620 | agent-5 | 0.570068359375 |  |
| 14:42:27.689345 | agent-6 | 0.569580078125 | **Selected** |

## Search evidence

[The original tool stream, redacted](trace/agent_output.jsonl), contains 330 calls and 329 results. Events retain the original UTC timestamps and source line numbers. The `call` field pairs a tool request with its reply. One tool call has no recorded reply. Any truncation notices in the recorded outputs are from the original tool session. The export omits chat, internal reasoning, session identifiers, private paths and copies of the gated task text. Search code and intermediate reports in the stream are exploratory. The [README](README.md) states the claim and the reproduction procedure.

## Replay on 2026-12-24

At each completed evaluation the harness stored the submitted input alongside the judge output. The selected file matched its original SHA-256 digest. A separate offline run used a fresh copy of the original verifier directory. The JSON verdict matched the original judge output, including the score and milestone. The two file digests are in the [README](README.md).
