# PC-2430: Lower hyperviscosity for inertial manifolds of two-dimensional Navier–Stokes flow (Lean 4)

**Result.** A Lean 4 proof of the registered target `lower_hyperviscosity` of the task package (`Challenge.lean` unchanged): existence at a single exponent in (1, 17/12], for every viscosity and H^(1/6) force, with bounded Lipschitz preparation of the order-reduced advection and a spectral Lipschitz graph, as the package states it. The package's checker accepts it (1/1).

**Claim.** Partial result: a proof of the registered machine-checkable sub-question (Existence at a single exponent in (1, 17/12] for every viscosity and H^(1/6) force, with bounded Lipschitz preparation of the order-reduced advection and a spectral Lipschitz graph).

**Verdict of the package's checker on this problem** (from the batch judge, `check_output.txt`):

```json
{"valid": true, "level": "A", "milestone": "L4", "score": 1, "message": "accepted 1/1: ['lower_hyperviscosity']; time all:258s"}
```

**Earlier submissions.** #664 (accepted, written review) obtains inertial manifolds for the prepared square-torus equation for every β > 5/4, including β = 4/3, which is below the earlier 17/12 threshold. Our submission is a machine-checked proof of the package's registered Lean target, which asks for a single exponent in (1, 17/12]; the mathematical result of #664 covers that range. As far as we can see, it is the first proof of the target that the package's checker accepts.

**Proof structure.** 16,300 lines. Real Hilbert space structure and completeness of the velocity space; symmetric frequency cuts; 2D lattice summability, Sobolev spaces H^s and embeddings; metric projection onto closed convex sets; the Leray projection, bilinear advection with Young bounds and skew-symmetry; a complete metric space of 1/2-Lipschitz graphs; inversion of the graph transform with `ContractingWith`; a global cone condition that implies `HasInertialManifold`; a chord-avoidance module.

**What we checked.** The package's own checker accepted the proof. Its statements are identical to the package's `Challenge.lean`, it uses only the axioms propext, Quot.sound and Classical.choice, and it replays in the Lean kernel. We checked the file for `sorry`, `axiom` declarations and `native_decide`; any `sorry` that remains is listed in the Notes below. We did not review the proof line by line, and we did not re-run the checker outside the harness.

## Files

- `statement/`: the package's `Challenge.lean` and Lean project files, unchanged. `checker/`: the package's `check.py`, `problem.yaml` and `statement.md`, unchanged, plus `batch_run_check.py`, the batch judge that ran it.
- `submission/Solution.lean`: the judged proof (agent-2 of the batch run).
- `check_output.txt`: the checker's output for this problem. `trace/rounds.csv`: this problem's verdict in every judged round.
- `log.md` and `trace/coordinator_output.jsonl`: the swarm coordinator's trajectory (condensed and full, redacted). The harness keeps no trajectory of the workers.

## Reproduce

Task package `tasks/PC-002430` (https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/e7f3b9fd353e87886ff6a7e509e2b6c3a0ae6b91/tasks/PC-002430): put `submission/Solution.lean` in a directory and run `python3 -I tests/verifier/check.py <that dir>` in the package's Lean environment.

## Provenance

Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 in one run of RSI-Harness on a batch task of 6 related problems, with agy's native swarm enabled (our change to the harness's Antigravity adapter: the `swarm` tool is allowed through a hook that keeps every worker on gemini-4-neon-xhigh, keeps the board local and caps the swarm at 4 live workers). A coordinator gave each worker one problem. The batch judge runs each problem's own checker, unchanged, on `submission/<pid>/`. Our sandbox supervisor also submitted automatically whenever `submission/` changed, in Docker on a Daytona sandbox, with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside). Claude Code (Claude Opus 5.5) built the batch tasks and the pipeline, checked the proof file and its verdict, compared earlier submissions and prepared this submission. The first full-score verdict for PC-002430 came 233 min after the batch run started.
