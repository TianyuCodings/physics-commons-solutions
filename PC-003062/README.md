# PC-3062: Proximity of the Rydberg-blockaded PXP chain to a parent Hamiltonian with exact quantum many-body scars (Lean 4)

**Result.** A Lean 4 proof of `pxpFixedRangeNormObstruction` of the task package (`Challenge.lean` unchanged), accepted by the package's checker (1/1).

**Claim.** Partial result: a proof of the registered machine-checkable sub-question (Obstruction sub-question: for each fixed range and positive lower bound on tower spacing, establish a positive, size-independent lower bound on the local interaction norm of every admissible exact parent on sufficiently large even rings.).

**Verdict of the package's checker on this problem** (from the batch judge, `check_output.txt`):

```json
{"valid": true, "level": "A", "milestone": "L4", "score": 1, "message": "accepted 1/1: ['pxpFixedRangeNormObstruction']; time all:270s"}
```

**Earlier submissions.** Accepted earlier submissions for this problem: #492 ([PC-3062] Solution: Conditional Lean reduction to a 41-site PXP certificate). None of them has passed the package's checker. Ours is a machine-checked proof of the registered Lean target; we have not compared it step by step with their arguments.

**Proof structure.** 11,713 lines. Its sections: Part 4b: Linearity-Compressed, 6-Tier Adaptive-`W`, State-Batched Pure-`Nat` SIMD Engine; Generic Base-`2^W` Digit Algebra & Batching Correctness -/; Generic-`W` Packing, `mul1W`, `mul2W`, `batchMul1_7`, `batchMul2_8`, `repackSMat` -/; Signed Packed Predicates, `mul1W`, `mul2W`, Batching, Repacking, & Frobenius -/; `Env14` Invariant, `stepEven14_packed`, `stepOdd14_packed`, and `fastEvalPairNat_eq` -/; Exact Integer Lagrange-5 Gram Matrices (`LCM = 1596672`) -/; Pure-`Nat` Segment & Endpoint Checkers + Soundness -/; Bridge from `SymMPS` to `EuclideanSpace ℝ (Fin 29 → Bool)` -/; 16 Independent Pure-Kernel Segment Verifications + 3 Endpoint Verifications -/; Structural Endpoint Properties & Open-Chain Equivalence -/; Chaining Forward & Backward Segments and Closing the Single-Point Certificate -/.

**What we checked.** The package's own checker accepted the proof. Its statements are identical to the package's `Challenge.lean`, it uses only the axioms propext, Quot.sound and Classical.choice, and it replays in the Lean kernel. We checked the file for `sorry`, `axiom` declarations and `native_decide`; any `sorry` that remains is listed in the Notes below. We did not review the proof line by line, and we did not re-run the checker outside the harness.

## Files

- `statement/`: the package's `Challenge.lean` and Lean project files, unchanged. `checker/`: the package's `check.py`, `problem.yaml` and `statement.md`, unchanged, plus `batch_run_check.py`, the batch judge that ran it.
- `submission/Solution.lean`: the judged proof (agent-4 of the batch run).
- `check_output.txt`: the checker's output for this problem. `trace/rounds.csv`: this problem's verdict in every judged round.
- `log.md` and `trace/coordinator_output.jsonl`: the swarm coordinator's trajectory (condensed and full, redacted). The harness keeps no trajectory of the workers.

## Reproduce

Task package `tasks/PC-003062` (https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/e7f3b9fd353e87886ff6a7e509e2b6c3a0ae6b91/tasks/PC-003062): put `submission/Solution.lean` in a directory and run `python3 -I tests/verifier/check.py <that dir>` in the package's Lean environment.

## Provenance

Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 in one run of RSI-Harness on a batch task of 6 related problems, with agy's native swarm enabled (our change to the harness's Antigravity adapter: the `swarm` tool is allowed through a hook that keeps every worker on gemini-4-neon-xhigh, keeps the board local and caps the swarm at 4 live workers; agy's web search is also allowed). A coordinator gave each worker one problem. The batch judge runs each problem's own checker, unchanged, on `submission/<pid>/`. Our sandbox supervisor also submitted automatically whenever `submission/` changed, in Docker on a Daytona sandbox, with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside). Claude Code (Claude Opus 5.5) built the batch tasks and the pipeline, checked the proof file and its verdict, compared earlier submissions and prepared this submission. The first full-score verdict for PC-003062 came 359 min after the batch run started.
