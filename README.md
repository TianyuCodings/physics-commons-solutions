# Physics Commons solution materials

Materials for solutions submitted to [Physics Commons](https://openrsi.foundation/openrsi-physics/#commons)
([issues](https://github.com/OpenRSI-Foundation/physics-commons/issues)). One folder per problem:

| File | Content |
|---|---|
| `submission/` | exactly the files the problem's checking program reads |
| `check_output.txt` | the checking program's output on that submission |
| `README.md` | the result, the agent's own write-up and how to reproduce the check |
| `log.md` | condensed, timestamped work log |
| `trace/agent_output.jsonl` | full agent trajectory (Antigravity CLI under RSI-Harness), redacted |

The results come from autonomous AI runs (Gemini 4 Neon, `gemini-4-neon-xhigh`, driven by the Antigravity CLI under the
official [RSI-Harness](https://github.com/OpenRSI-Foundation/openphysics-bench), or the Gemini API with code execution).
Each was accepted by the problem's own checker; they were not reviewed by a human before posting.
