# PC-444 · Work log

This log summarizes the recorded search. All timestamps below are UTC on 2026-12-20. The agent used Gemini 4 Neon (`gemini-4-neon-xhigh`) via Antigravity CLI 1.6.0 under RSI-Harness in a Docker sandbox on Daytona.

The run started at 2026-12-20T02:44:35.456Z and had a six-hour budget. The judge received the selected file at 2026-12-20T03:05:23.630494Z.

The search started with the admissible region for the slow rate and its weight. It switched to rational parameters, scanned small denominators and then searched integer triples. Later searches retained the second witness.

The judge recorded 2 rounds, of which 2 returned a valid witness. The selected round `agent-2` has the lowest valid score, **0.0440504103165299**.

## Judge history

The table lists each new best valid score and the selected round. The [round ledger](trace/rounds.csv) includes all other attempts with their submission times and judge outcomes.

| UTC | Round | Score | Selection |
| --- | --- | ---: | --- |
| 02:52:43.313235 | agent-1 | 0.044052502050861364 |  |
| 03:05:23.630494 | agent-2 | 0.0440504103165299 | **Selected** |

## Search evidence

[The original tool stream, redacted](trace/agent_output.jsonl), contains 545 calls and 544 results. Events retain the original UTC timestamps and source line numbers. The `call` field pairs a tool request with its reply. One tool call has no recorded reply. Any truncation notices in the recorded outputs are from the original tool session. The export omits chat, internal reasoning, session identifiers, private paths and copies of the gated task text. Search code and intermediate reports in the stream are exploratory. The [README](README.md) states the claim and the reproduction procedure.

## Replay on 2026-12-24

At each completed evaluation the harness stored the submitted input alongside the judge output. The selected file matched its original SHA-256 digest. A separate offline run used a fresh copy of the original verifier directory. The JSON verdict matched the original judge output, including the score and milestone. The two file digests are in the [README](README.md).
