# PC-2924: Noise-robust device-independent self-testing of arbitrary quantum unitary gates (Lean 4)

**Result.** A Lean 4 proof of `robust_unitary_network` of the task package (`Challenge.lean` unchanged), accepted by the package's checker (1/1).

**Claim.** Partial result: a proof of the registered machine-checkable sub-question (A reference-calibrated, phase-resolving test and a computable uniform Choi-fidelity bound for every target unitary and unbounded finite physical dimensions, in the two-layer independent-source network specified in statement.md.).

**Verdict of the package's checker on this problem** (from the batch judge, `check_output.txt`):

```json
{"valid": true, "level": "A", "milestone": "L4", "score": 1, "message": "accepted 1/1: ['robust_unitary_network']; time all:163s"}
```

**Earlier submissions.** Accepted earlier submissions for this problem: #2102 ([PC-2924] Solution: A fixed-pairing network test for arbitrary unitary gates with linear Choi infidelity). None of them has passed the package's checker. Ours is a machine-checked proof of the registered Lean target; we have not compared it step by step with their arguments.

**Proof structure.** 10,300 lines. Its sections: ============================================================================; Section 1: Functional calculus (`IsHermitian.cfc`), PosSemidef, Trace, Contractions -/; Section 2: Weighted Inner Product, Seminorm, Cauchy-Schwarz, Exact POVM Parity Lemma -/; Section 3: Tensor Matrices, Product Channels, Heisenberg Dual, Trace Distance -/; Partial Trace & TraceDistanceAtMost Utilities -/; ============================================================================; Section 1: Single-Qubit and Multi-Qubit Pauli Matrices -/; Section 2: Ideal Bell State, `unitaryOutput`, `choiFidelity`, and Pauli Fidelity Bound -/; Section 3: Ideal Test Protocol `(idealSize n, idealMeasurements n)` -/; Section 4: Ideal Teleportation Contraction & `ResolvesPhases` -/; Section 5: Ideal Reference-Route Correlation Values -/; ============================================================================.

**What we checked.** The package's own checker accepted the proof. Its statements are identical to the package's `Challenge.lean`, it uses only the axioms propext, Quot.sound and Classical.choice, and it replays in the Lean kernel. We checked the file for `sorry`, `axiom` declarations and `native_decide`; any `sorry` that remains is listed in the Notes below. We did not review the proof line by line, and we did not re-run the checker outside the harness.

## Files

- `statement/`: the package's `Challenge.lean` and Lean project files, unchanged. `checker/`: the package's `check.py`, `problem.yaml` and `statement.md`, unchanged, plus `batch_run_check.py`, the batch judge that ran it.
- `submission/Solution.lean`: the judged proof (agent-4 of the batch run).
- `check_output.txt`: the checker's output for this problem. `trace/rounds.csv`: this problem's verdict in every judged round.
- `log.md` and `trace/coordinator_output.jsonl`: the swarm coordinator's trajectory (condensed and full, redacted). The harness keeps no trajectory of the workers.

## Reproduce

Task package `tasks/PC-002924` (https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/e7f3b9fd353e87886ff6a7e509e2b6c3a0ae6b91/tasks/PC-002924): put `submission/Solution.lean` in a directory and run `python3 -I tests/verifier/check.py <that dir>` in the package's Lean environment.

## Provenance

Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 in one run of RSI-Harness on a batch task of 6 related problems, with agy's native swarm enabled (our change to the harness's Antigravity adapter: the `swarm` tool is allowed through a hook that keeps every worker on gemini-4-neon-xhigh, keeps the board local and caps the swarm at 4 live workers). A coordinator gave each worker one problem. The batch judge runs each problem's own checker, unchanged, on `submission/<pid>/`. Our sandbox supervisor also submitted automatically whenever `submission/` changed, in Docker on a Daytona sandbox, with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside). Claude Code (Claude Opus 5.5) built the batch tasks and the pipeline, checked the proof file and its verdict, compared earlier submissions and prepared this submission. The first full-score verdict for PC-002924 came 231 min after the batch run started.
