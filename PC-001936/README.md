# PC-1936: Sharper refractive-index contrast bounds for complete vector photonic bandgaps (Lean 4)

**Result.** A Lean 4 proof of `bcc136_sharper_contrast` of the task package (`Challenge.lean` unchanged), accepted by the package's checker (1/1).

**Claim.** Partial result: a proof of the registered machine-checkable sub-question (A strict improvement over the exact empty-lattice lower bound on refractive-index contrast for a complete three-dimensional body-centred cubic Maxwell gap after band 136 of fractional width at least 0.003, uniform over all admissible dielectric layouts.).

**Verdict of the package's checker on this problem** (from the batch judge, `check_output.txt`):

```json
{"valid": true, "level": "A", "milestone": "L4", "score": 1, "message": "accepted 1/1: ['bcc136_sharper_contrast']; time all:263s"}
```

**Earlier submissions.** Accepted earlier submissions for this problem: #398 ([PC-1936] Solution: A strict contrast improvement for the complete BCC band-136 Maxwell gap and an explicit square-latti); #5349 ([PC-1936] Solution: Macroscopic contrast bounds for 2D square and 3D BCC band-136 Maxwell gaps (machine-verified officia). None of them has passed the package's checker. Ours is a machine-checked proof of the registered Lean target; we have not compared it step by step with their arguments.

**Proof structure.** 6,947 lines. Its sections: Section 1: Measure, plane-wave orthogonality, Fourier coefficients, Bessel & Kantorovich -/; Section 2: Vector algebra, transverse basis, polarization trace, Fourier forms & `minMax` -/; Explicit real orthonormal transverse basis `{transE1 q, transE2 q}` for any nonzero `q : Fin 3 → ℝ`.; Integer shift invariance of `minMax` and representative in `reciprocalCell`. -/; General mode-counting bounds on `minMax` (shared by Part A and Part B!). -/; Section 3: Reciprocal map `B`, FCC lattice `D_3`, point group `O_h` (order 48) & IBZ reduction -/; Irreducible Brillouin Zone (IBZ) of BCC: `0 ≤ v 2 ≤ v 1 ≤ v 0` and `v 0 + v 1 ≤ 1`. -/; Section 4: Part A — Certified empty-lattice bound `emptyLatticeBound < √(9/8)` -/; Section 5: Finite-Dimensional Linear Algebra Core for Part B; Section 6.1: Part B Mode Tables, Orbit Size Bound, and Pure-`Nat` Orbit Certificates; Section 6.2: Orbit-Weighted Bessel Aggregation and Instantiated Bounds; Section 6.3A: Geometry Helpers, Gap Min-Max Bounds, and Trivial Bounds.

**What we checked.** The package's own checker accepted the proof. Its statements are identical to the package's `Challenge.lean`, it uses only the axioms propext, Quot.sound and Classical.choice, and it replays in the Lean kernel. We checked the file for `sorry`, `axiom` declarations and `native_decide`; any `sorry` that remains is listed in the Notes below. We did not review the proof line by line, and we did not re-run the checker outside the harness.

## Files

- `statement/`: the package's `Challenge.lean` and Lean project files, unchanged. `checker/`: the package's `check.py`, `problem.yaml` and `statement.md`, unchanged, plus `batch_run_check.py`, the batch judge that ran it.
- `submission/Solution.lean`: the judged proof (agent-2 of the batch run).
- `check_output.txt`: the checker's output for this problem. `trace/rounds.csv`: this problem's verdict in every judged round.
- `log.md` and `trace/coordinator_output.jsonl`: the swarm coordinator's trajectory (condensed and full, redacted). The harness keeps no trajectory of the workers.

## Reproduce

Task package `tasks/PC-001936` (https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/e7f3b9fd353e87886ff6a7e509e2b6c3a0ae6b91/tasks/PC-001936): put `submission/Solution.lean` in a directory and run `python3 -I tests/verifier/check.py <that dir>` in the package's Lean environment.

## Provenance

Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 in one run of RSI-Harness on a batch task of 5 related problems, with agy's native swarm enabled (our change to the harness's Antigravity adapter: the `swarm` tool is allowed through a hook that keeps every worker on gemini-4-neon-xhigh, keeps the board local and caps the swarm at 4 live workers). A coordinator gave each worker one problem. The batch judge runs each problem's own checker, unchanged, on `submission/<pid>/`. Our sandbox supervisor also submitted automatically whenever `submission/` changed, in Docker on a Daytona sandbox, with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside). Claude Code (Claude Opus 5.5) built the batch tasks and the pipeline, checked the proof file and its verdict, compared earlier submissions and prepared this submission. The first full-score verdict for PC-001936 came 162 min after the batch run started.
