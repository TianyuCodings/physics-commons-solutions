# PC-38: Five-region holographic entropy inequalities for time-dependent bulks (Lean 4)

**Result.** A Lean 4 proof of the registered target `five_region_cyclic_hrt_three_boundary_wormhole` of the task package, whose `Challenge.lean` is unchanged. The package's checker accepts it (1/1, milestone L4). In the package's group-theoretic formulation, the statement is: for every rotating (3,0) three-boundary AdS3/Γ wormhole with six positive chiral horizon moduli, and every partition of a spacelike Cauchy slice of Boundary 1 into five consecutive intervals A–E, the HRT entropies satisfy the cyclic inequality S(ABC)+S(BCD)+S(CDE)+S(DEA)+S(EAB) ≥ S(AB)+S(BC)+S(CD)+S(DE)+S(EA)+S(ABCDE). Formally, there are pair and boundary-circle candidates whose total regulated length is at most that of every choice of triple candidates.

**Claim.** Partial result: a proof of the problem's registered machine-checkable sub-question (Five-region cyclic Hubeny-Rangamani-Takayanagi entropy inequality for five consecutive spacelike intervals partitioning Boundary 1 of a general rotating (3,0) three-boundary AdS3 quotient wormhole (Grado-White, Grimaldi, Headrick, and Hubeny, JHEP 01 (2025) 065, arXiv:2407.07165, Secs. 2.2 and 3.2)). The full problem stays open.

**Verdict of the package's checker** (last line of check_output.txt):

```json
{"valid": true, "level": "A", "milestone": "L4", "score": 1, "message": "accepted 1/1: ['five_region_cyclic_hrt_three_boundary_wormhole']; time all:139s"}
```

**Proof outline.** From our reading of its top-level structure (7,963 lines). It reduces every admissible single-interval candidate (open word plus closed loops) to one of four simple homotopy classes without increasing its regulated length: the identity, g1⁻¹, and the families g1ⁿ g2⁻¹ g1⁻ⁿ and g1ⁿ g2 g1⁻¹⁻ⁿ. The reduction uses lower bounds on closed-geodesic lengths by homology-weighted cuff lengths. It then shows that minimal pair candidates and a minimal boundary-circle candidate exist. It proves the inequality for simple candidates by a finite case analysis over the patterns of the five triple candidates, each case closed by a recombination (cut-and-paste) rule.

**What we checked.** The package's checker accepted the proof: identical statement, axioms propext, Quot.sound and Classical.choice only, kernel replay. The file contains no `sorry`, no `axiom` declaration and no `native_decide`. We read the main theorem and the structure of the reduction and case analysis, but not every lemma. We did not re-run the checker outside the harness. The trajectory shows no network access.

## Files

- `statement/`: the package's `Challenge.lean` and Lean project files, unchanged.
- `submission/Solution.lean`: the judged proof (agent-1 of the run).
- `checker/`: the package's `check.py`, `problem.yaml` and `statement.md`, unchanged.
- `check_output.txt`, `log.md` (condensed, timestamped), `trace/agent_output.jsonl` (full trajectory, keys and local paths redacted), `trace/rounds.csv`.

## Reproduce

Task package `tasks/PC-000038` of the Hugging Face dataset OpenPhysics-Bench/physics-commons-tasks (https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/e7f3b9fd353e87886ff6a7e509e2b6c3a0ae6b91/tasks/PC-000038): run `python3 -I tests/verifier/check.py <dir with Solution.lean>` in the package's Lean environment (Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside)).

## Provenance

Found by Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 under the official RSI-Harness, unmodified agent settings, in Docker on a Daytona sandbox, judged by the package's own checker (`lake comparator`) with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside). Claude Code (Claude Opus 5.5) selected the task, ran the pipeline, read the proof's structure against the statement and prepared this submission. The run started 2026-12-24 08:46 UTC; the first full-score submission came after 163 min; 2 submissions were judged.
