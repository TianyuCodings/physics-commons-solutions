# PC-677 · Work log

This log summarizes the recorded search. All timestamps below are UTC on 2026-12-20. The agent used Gemini 4 Neon (`gemini-4-neon-xhigh`) via Antigravity CLI 1.6.0 under RSI-Harness in a Docker sandbox on Daytona.

The run started at 2026-12-20T02:44:50.542Z and had a six-hour budget. The judge received the selected file at 2026-12-20T08:30:59.740362Z.

The agent analyzed the observable process, tested smaller realizations, and optimized two symmetric six-state blocks. Each of the eight valid submissions lowered the upper endpoint. The matrix check in the README was added during submission preparation.

The judge recorded 8 rounds, of which 8 returned a valid witness. The selected round `agent-8` has the lowest valid score, **0.06384370194820346**.

## Judge history

The table lists each new best valid score and the selected round. The [round ledger](trace/rounds.csv) includes all other attempts with their submission times and judge outcomes.

| UTC | Round | Score | Selection |
| --- | --- | ---: | --- |
| 03:25:58.031065 | agent-1 | 0.0638438569661311 |  |
| 04:08:12.307189 | agent-2 | 0.06384370206979693 |  |
| 05:45:42.102635 | agent-3 | 0.06384370194821519 |  |
| 07:14:35.828458 | agent-4 | 0.06384370194820568 |  |
| 07:22:50.241538 | agent-5 | 0.06384370194820557 |  |
| 07:27:02.703843 | agent-6 | 0.06384370194820509 |  |
| 07:39:51.492012 | agent-7 | 0.06384370194820474 |  |
| 08:30:59.740362 | agent-8 | 0.06384370194820346 | **Selected** |

## Search evidence

[The original tool stream, redacted](trace/agent_output.jsonl), contains 390 calls and 390 results. Events retain the original UTC timestamps and source line numbers. The `call` field pairs a tool request with its reply. Any truncation notices in the recorded outputs are from the original tool session. The export omits chat, internal reasoning, session identifiers, private paths and copies of the gated task text. Search code and intermediate reports in the stream are exploratory. The [README](README.md) states the claim and the reproduction procedure.

## Replay on 2026-12-24

At each completed evaluation the harness stored the submitted input alongside the judge output. The selected file matched its original SHA-256 digest. A separate offline run used a fresh copy of the original verifier directory. The JSON verdict matched the original judge output, including the score and milestone. The two file digests are in the [README](README.md).
