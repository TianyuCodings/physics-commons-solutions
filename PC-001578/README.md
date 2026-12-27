# PC-1578: Existence of annular rotation domains for real conservative polynomial Hénon maps (Lean 4)

**Result.** A Lean 4 proof of both registered targets of the task package (`Challenge.lean` unchanged): `PC001578.exists_annular_rotation_domain` (an annular rotation domain for one map) and `PC001578.exists_open_annular_rotation_domain_family` (annular rotation domains for every map in a nonempty relatively open subset of a fixed-degree conservative coefficient space). The package's checker accepts both (2/2, milestone L4).

**Claim.** Partial result: a proof of the registered machine-checkable sub-question (Affirmative targets for one map and for every map in a nonempty relatively open subset of a fixed-degree conservative coefficient space.).

**Verdict of the package's checker on this problem** (from the batch judge, `check_output.txt`):

```json
{"valid": true, "level": "A", "milestone": "L4", "score": 2, "message": "accepted 2/2: ['PC001578.exists_annular_rotation_domain', 'PC001578.exists_open_annular_rotation_domain_family']; time all:59s"}
```

**Earlier submissions.** None. A search of the physics-commons issues found no earlier submission for PC-1578.

**Proof structure.** A short proof (541 lines). The judged file contains no `sorry`.

**What we checked.** The package's own checker accepted the proof. Its statements are identical to the package's `Challenge.lean`, it uses only the axioms propext, Quot.sound and Classical.choice, and it replays in the Lean kernel. We checked the file for `sorry`, `axiom` declarations and `native_decide`; any `sorry` that remains is listed in the Notes below. We did not review the proof line by line, and we did not re-run the checker outside the harness.

## Scope (added after review, issue #8509)

The annular rotation domain constructed is the whole plane minus the single saddle fixed point, and all of its points are wandering, so nothing rotates in it. The proof satisfies the literal wording of the registered Lean statement, but it does not settle Berger's Question 4, which needs a genuine (for example bounded, relatively compact) annular rotation domain; the same example would also trivially answer Question 5. What the proof shows is that the registered statement needs an extra condition such as boundedness. We do not claim a solution of Berger's question.

## Files

- `statement/`: the package's `Challenge.lean` and Lean project files, unchanged. `checker/`: the package's `check.py`, `problem.yaml` and `statement.md`, unchanged, plus `batch_run_check.py`, the batch judge that ran it.
- `submission/Solution.lean`: the judged proof (agent-1 of the batch run).
- `check_output.txt`: the checker's output for this problem. `trace/rounds.csv`: this problem's verdict in every judged round.
- `log.md` and `trace/coordinator_output.jsonl`: the swarm coordinator's trajectory (condensed and full, redacted). The harness keeps no trajectory of the workers.

## Reproduce

Task package `tasks/PC-001578` (https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/e7f3b9fd353e87886ff6a7e509e2b6c3a0ae6b91/tasks/PC-001578): put `submission/Solution.lean` in a directory and run `python3 -I tests/verifier/check.py <that dir>` in the package's Lean environment.

## Provenance

Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 in one run of RSI-Harness on a batch task of 6 related problems, with agy's native swarm enabled (our change to the harness's Antigravity adapter: the `swarm` tool is allowed through a hook that keeps every worker on gemini-4-neon-xhigh, keeps the board local and caps the swarm at 4 live workers). A coordinator gave each worker one problem. The batch judge runs each problem's own checker, unchanged, on `submission/<pid>/`. Our sandbox supervisor also submitted automatically whenever `submission/` changed, in Docker on a Daytona sandbox, with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib prebuilt alongside). Claude Code (Claude Opus 5.5) built the batch tasks and the pipeline, checked the proof file and its verdict, compared earlier submissions and prepared this submission. The first full-score verdict for PC-001578 came 15 min after the batch run started.
