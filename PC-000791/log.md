# PC-791 · Work log

This log summarizes the recorded search. All timestamps below are UTC on 2026-12-20. The agent used Gemini 4 Neon (`gemini-4-neon-xhigh`) via Antigravity CLI 1.6.0 under RSI-Harness in a Docker sandbox on Daytona.

The run started at 2026-12-20T02:46:38.223Z and had a six-hour budget. The judge received the selected file at 2026-12-20T08:42:37.753965Z.

The agent screened terms across the allowed cutoffs, compared ridge settings and refined combinations with feedback from the fixed judge. The final captured tool call at 08:32:53 UTC launched another search. Its later judge entries, including the selected round at 08:42:37 UTC, appear in the round ledger. The tool stream ends before those entries. The selected file and verdict come from the saved judge snapshot.

The judge recorded 4,782 rounds, of which 4,782 returned a valid witness. The selected round `agent-4729` has the highest valid score, **0.5675097306089999**.

## Judge history

The table lists each new best valid score and the selected round. The [round ledger](trace/rounds.csv) includes all other attempts with their submission times and judge outcomes.

| UTC | Round | Score | Selection |
| --- | --- | ---: | --- |
| 02:49:01.547976 | agent-1 | 0.3862163702660729 |  |
| 02:51:47.574211 | agent-2 | 0.39922561710741505 |  |
| 02:51:54.534852 | agent-4 | 0.4217723240278498 |  |
| 02:53:23.398041 | agent-11 | 0.4255466977097449 |  |
| 02:53:53.503548 | agent-19 | 0.44233125615749674 |  |
| 02:55:43.076901 | agent-50 | 0.45442976822632347 |  |
| 03:01:15.308727 | agent-111 | 0.47234017227020214 |  |
| 03:13:38.795744 | agent-318 | 0.4804721957356777 |  |
| 03:14:26.392732 | agent-324 | 0.4805050423420866 |  |
| 03:15:33.263531 | agent-343 | 0.5115719598946474 |  |
| 03:22:21.629960 | agent-433 | 0.511592862280544 |  |
| 03:22:42.651758 | agent-439 | 0.5155842226350797 |  |
| 03:23:00.268668 | agent-443 | 0.5197587277041378 |  |
| 03:25:56.996662 | agent-494 | 0.5267869061239325 |  |
| 03:26:00.923699 | agent-495 | 0.5301054087229405 |  |
| 03:26:04.503840 | agent-496 | 0.5342689649231956 |  |
| 03:26:28.708103 | agent-503 | 0.5350025391329943 |  |
| 03:26:31.891784 | agent-504 | 0.5351568186479452 |  |
| 03:27:16.148909 | agent-518 | 0.5386236286516479 |  |
| 03:27:33.621225 | agent-523 | 0.5405794947605413 |  |
| 03:30:01.835172 | agent-566 | 0.5406382205113937 |  |
| 04:00:37.145625 | agent-1023 | 0.5420705316211635 |  |
| 04:00:52.436428 | agent-1027 | 0.5473717748252177 |  |
| 04:01:03.388792 | agent-1030 | 0.5476594314692228 |  |
| 04:01:07.833589 | agent-1031 | 0.5479341485410063 |  |
| 04:01:11.720067 | agent-1032 | 0.5483681218862876 |  |
| 04:01:44.706543 | agent-1041 | 0.552618273685257 |  |
| 04:04:56.188116 | agent-1092 | 0.5546736749650865 |  |
| 04:06:31.185365 | agent-1117 | 0.5558481899821319 |  |
| 04:08:35.176826 | agent-1142 | 0.5561209163504968 |  |
| 04:08:38.578583 | agent-1143 | 0.5564274846769798 |  |
| 04:10:34.434039 | agent-1176 | 0.5568136811402117 |  |
| 04:12:26.687358 | agent-1206 | 0.5568714115393546 |  |
| 04:12:33.943690 | agent-1208 | 0.557985210102129 |  |
| 04:16:08.542407 | agent-1267 | 0.5588989429713219 |  |
| 05:32:23.323508 | agent-2331 | 0.5590721341687507 |  |
| 05:32:32.343066 | agent-2333 | 0.5600983417811014 |  |
| 05:32:36.623683 | agent-2334 | 0.5607801577020134 |  |
| 06:13:13.890250 | agent-2882 | 0.5607901112191069 |  |
| 06:13:17.702402 | agent-2883 | 0.5609015906105553 |  |
| 08:32:56.998516 | agent-4597 | 0.5616192391930043 |  |
| 08:35:03.374701 | agent-4626 | 0.5641414604245238 |  |
| 08:35:11.944816 | agent-4628 | 0.564451014806135 |  |
| 08:38:54.720360 | agent-4678 | 0.5653756965441309 |  |
| 08:40:15.387266 | agent-4696 | 0.566670649118009 |  |
| 08:42:21.082458 | agent-4725 | 0.5669861756098763 |  |
| 08:42:25.199472 | agent-4726 | 0.5672370042406352 |  |
| 08:42:37.753965 | agent-4729 | 0.5675097306089999 | **Selected** |

## Search evidence

[The original tool stream, redacted](trace/agent_output.jsonl), contains 94 calls and 93 results. Events retain the original UTC timestamps and source line numbers. The `call` field pairs a tool request with its reply. One tool call has no recorded reply. Any truncation notices in the recorded outputs are from the original tool session. The export omits chat, internal reasoning, session identifiers, private paths and copies of the gated task text. Search code and intermediate reports in the stream are exploratory. The [README](README.md) states the claim and the reproduction procedure.

## Replay on 2026-12-24

At each completed evaluation the harness stored the submitted input alongside the judge output. The selected file matched its original SHA-256 digest. A separate offline run used a fresh copy of the original verifier directory. The JSON verdict matched the original judge output, including the score and milestone. The two file digests are in the [README](README.md).
