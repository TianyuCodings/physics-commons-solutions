# PC-271: The PPT-squared conjecture for channels and entanglement swapping (Lean 4)

**Result.** A Lean 4 proof of `ppt_squared_channels_disproved`, `ppt_swapping_disproved` of the task package (`Challenge.lean` unchanged), accepted by the package's checker (2/2).

**Claim.** Partial result: a proof of the registered machine-checkable sub-question (Full problem: disproof of both the finite-dimensional PPT channel composition conjecture and the PPT entanglement-swapping conjecture).

**Verdict of the package's checker on this problem** (from the batch judge, `check_output.txt`):

```json
{"valid": true, "level": "A", "milestone": "L4", "score": 2, "message": "accepted 2/2: ['ppt_squared_channels_disproved', 'ppt_swapping_disproved']; time all:113s"}
```

**Earlier submissions.** None accepted. A search of the physics-commons issues found no earlier submission.

**Proof structure.** 2,738 lines. Its sections: PC-000271: The PPT-squared conjecture for channels and entanglement swapping; Section 1: Combinatorial parameters and exact inequalities -/; Section 2: Restricted intersections and fiber amplification -/; Section 3: Mermin–Peres parity obstruction -/; Section 4: Tensor assembly and global projections -/; Section 5: Operator family H, matrix C, and nonseparability -/; Section 6: Disproof of PPTSwappingConjecture -/; Section 7: Disproof of PPTSquaredChannelConjecture -/.

**What we checked.** The package's own checker accepted the proof. Its statements are identical to the package's `Challenge.lean`, it uses only the axioms propext, Quot.sound and Classical.choice, and it replays in the Lean kernel. We checked the file for `sorry`, `axiom` declarations and `native_decide`; any `sorry` that remains is listed in the Notes below. We did not review the proof line by line, and we did not re-run the checker outside the harness.

## Files

- `statement/`: the package's `Challenge.lean` and Lean project files, unchanged. `checker/`: the package's `check.py`, `problem.yaml` and `statement.md`, unchanged, plus `batch_run_check.py`, the batch judge that ran it.
- `submission/Solution.lean`: the judged proof (agent-2 of the batch run).
- `check_output.txt`: the checker's output for this problem. `trace/rounds.csv`: this problem's verdict in every judged round.
- `log.md` and `trace/coordinator_output.jsonl`: the swarm coordinator's trajectory (condensed and full, redacted). The harness keeps no trajectory of the workers.

## Reproduce

Task package `tasks/PC-000271` (https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/e7f3b9fd353e87886ff6a7e509e2b6c3a0ae6b91/tasks/PC-000271): put `submission/Solution.lean` in a directory and run `python3 -I tests/verifier/check.py <that dir>` in the package's Lean environment.

## Provenance

Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 in one run of RSI-Harness on a batch task of 6 related problems, with agy's native swarm enabled (our change to the harness's Antigravity adapter: the `swarm` tool is allowed through a hook that keeps every worker on gemini-4-neon-xhigh, keeps the board local and caps the swarm at 4 live workers; agy's web search is also allowed). A coordinator gave each worker one problem. The batch judge runs each problem's own checker, unchanged, on `submission/<pid>/`. Our sandbox supervisor also submitted automatically whenever `submission/` changed, in Docker on a Daytona sandbox, with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside). Claude Code (Claude Opus 5.5) built the batch tasks and the pipeline, checked the proof file and its verdict, compared earlier submissions and prepared this submission. The first full-score verdict for PC-000271 came 61 min after the batch run started.
