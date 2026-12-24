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

## PC-000141: Yang–Mills roadmap, Lean formalisations

`PC-000141/<node>/` holds one Lean 4 formalisation of a layer-A node of the Yang–Mills roadmap per folder:
`statement/` (the Lean statement with `sorry`, written for the submission from the roadmap text, and the Lean project files),
`submission/Solution.lean` (the judged proof), `checker/` (the V1 Lean checker as run), `check_output.txt`, `log.md` and `trace/`.
Each proof was found by Gemini 4 Neon under RSI-Harness and accepted by `lake comparator`; Claude Code wrote the statements
and read the proofs against them. See each folder's README for what the formal statement covers.
