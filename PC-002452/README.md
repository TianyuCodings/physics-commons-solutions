# PC-2452: Existence of fixed points for the mass-renormalized iteration map in Vlasov-Poisson and Einstein-Vlasov systems (Lean 4)

**Result.** A Lean 4 proof of the registered target `VlasovDisk.figure_one_fixed_point` of the task package (`Challenge.lean` unchanged): an exact mass-normalized fixed point for the flat, axisymmetric Newtonian disk of arXiv:1406.7163, Figure 1, in continuous, compactly supported, nonnegative radial densities of the prescribed mass. The package's checker accepts it (1/1).

**Claim.** Partial result: a proof of the registered machine-checkable sub-question (Exact mass-normalized fixed-point existence for the flat, axisymmetric Newtonian disk of arXiv:1406.7163, Figure 1, in continuous compactly supported radial densities.).

**Verdict of the package's checker on this problem** (from the batch judge, `check_output.txt`):

```json
{"valid": true, "level": "A", "milestone": "L4", "score": 1, "message": "accepted 1/1: ['VlasovDisk.figure_one_fixed_point']; time all:146s"}
```

**Earlier submissions.** #952 (accepted; its checker run failed) gives, in writing, continuous compactly supported fixed points for flat Newtonian disks at every prescribed mass and negative cutoff, including the Figure 1 case of Andréasson and Rein. #601 (not accepted) treats polytropes and an exact flat-disk ansatz. Our submission is a machine-checked proof of the registered Figure 1 target, which the written result of #952 covers. As far as we can see, it is the first proof of that target that the package's checker accepts.

**Proof structure.** 4,504 lines. It proves a parity lemma for fixed-point-free involutions, a Kuhn triangulation of the ordered simplex with Sperner's lemma, Brouwer's fixed-point theorem, and Schauder's fixed-point theorem. It then builds polar coordinates, rotations and reflections in the plane, a Landen substitution with a weighted Chebyshev inequality, a radial function space with a compact convex set and potential bounds, and velocity-integral bounds for the mass update. It shows compactness, convexity, nonemptiness and continuity of the radial map, and concludes with Schauder.

**What we checked.** The package's own checker accepted the proof. Its statements are identical to the package's `Challenge.lean`, it uses only the axioms propext, Quot.sound and Classical.choice, and it replays in the Lean kernel. We checked the file for `sorry`, `axiom` declarations and `native_decide`; any `sorry` that remains is listed in the Notes below. We did not review the proof line by line, and we did not re-run the checker outside the harness.

## Files

- `statement/`: the package's `Challenge.lean` and Lean project files, unchanged. `checker/`: the package's `check.py`, `problem.yaml` and `statement.md`, unchanged, plus `batch_run_check.py`, the batch judge that ran it.
- `submission/Solution.lean`: the judged proof (agent-1 of the batch run).
- `check_output.txt`: the checker's output for this problem. `trace/rounds.csv`: this problem's verdict in every judged round.
- `log.md` and `trace/coordinator_output.jsonl`: the swarm coordinator's trajectory (condensed and full, redacted). The harness keeps no trajectory of the workers.

## Reproduce

Task package `tasks/PC-002452` (https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/e7f3b9fd353e87886ff6a7e509e2b6c3a0ae6b91/tasks/PC-002452): put `submission/Solution.lean` in a directory and run `python3 -I tests/verifier/check.py <that dir>` in the package's Lean environment.

## Provenance

Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 in one run of RSI-Harness on a batch task of 6 related problems, with agy's native swarm enabled (our change to the harness's Antigravity adapter: the `swarm` tool is allowed through a hook that keeps every worker on gemini-4-neon-xhigh, keeps the board local and caps the swarm at 4 live workers). A coordinator gave each worker one problem. The batch judge runs each problem's own checker, unchanged, on `submission/<pid>/`. Our sandbox supervisor also submitted automatically whenever `submission/` changed, in Docker on a Daytona sandbox, with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside). Claude Code (Claude Opus 5.5) built the batch tasks and the pipeline, checked the proof file and its verdict, compared earlier submissions and prepared this submission. The first full-score verdict for PC-002452 came 73 min after the batch run started.
