# PC-762 · Work log

This log summarizes the recorded search. All timestamps below are UTC on 2026-12-20. The agent used Gemini 4 Neon (`gemini-4-neon-xhigh`) via Antigravity CLI 1.6.0 under RSI-Harness in a Docker sandbox on Daytona.

The run started at 2026-12-20T08:46:40.664Z and had a six-hour budget. The judge received the selected file at 2026-12-20T10:34:37.263512Z.

The search compared rotations and tilts, optimized families of 16 packings, then refined rational centers and radii. Rounds 2 and 3 differ by three units in the rounded width. Later searches did not lower the recorded score.

The judge recorded 3 rounds, of which 3 returned a valid witness. The selected round `agent-3` has the lowest valid score, **28495127971**.

## Judge history

The table lists each new best valid score and the selected round. The [round ledger](trace/rounds.csv) includes all other attempts with their submission times and judge outcomes.

| UTC | Round | Score | Selection |
| --- | --- | ---: | --- |
| 08:57:21.624334 | agent-1 | 28547493808 |  |
| 10:27:40.125793 | agent-2 | 28495127974 |  |
| 10:34:37.263512 | agent-3 | 28495127971 | **Selected** |

## Search evidence

[The original tool stream, redacted](trace/agent_output.jsonl), contains 183 calls and 183 results. Events retain the original UTC timestamps and source line numbers. The `call` field pairs a tool request with its reply. Any truncation notices in the recorded outputs are from the original tool session. The export omits chat, internal reasoning, session identifiers, private paths and copies of the gated task text. Search code and intermediate reports in the stream are exploratory. The [README](README.md) states the claim and the reproduction procedure.

## Replay on 2026-12-24

At each completed evaluation the harness stored the submitted input alongside the judge output. The selected file matched its original SHA-256 digest. A separate offline run used a fresh copy of the original verifier directory. The JSON verdict matched the original judge output, including the score and milestone. The two file digests are in the [README](README.md).
