# PC-141 · Yang–Mills roadmap node YM-A8: Reflection positivity under moment limits (Lean 4)

**Result.** Lean 4 proofs of `YMA8.reflectionPositive_of_tendsto` (sequences) and `YMA8.reflectionPositive_of_tendsto_filter` (any nontrivial filter, with positivity required only eventually): if every reflected product moment K_n(f, g) = S⁽ⁿ⁾(θ(f)* g) converges to L(f, g), and every finite form ∑_{f,g} conj(c_f) c_g K_n(f, g) is real and nonnegative, then the same holds for L.

**Claim.** Partial result for the contribution the roadmap requests for YM-A8: "Lean formalisation of the finite Gram matrix closure and a lattice-to-continuum testing lemma". The node itself is already solved on paper; this is its formalisation.

**Proof outline.** The form is a finite sum, so it converges; the set of nonnegative reals is closed in ℂ (the real parts stay ≥ 0 and the imaginary parts stay 0 in the limit).

**What the formal statement covers.** This is the finite Gram matrix closure only; the lattice-to-continuum testing lemma, also requested, is not included, so the claim is marked partial. The test algebra is abstract: elementary tests form a type, finite test vectors are finite linear combinations, and a moment system enters only through its reflected product moments. The result is elementary.

**The Lean statements are ours, not an official interface.** `statement/Challenge.lean` was written for this submission by Claude Code from the roadmap text (https://openrsi.foundation/openrsi-physics/data/yangmills.json, version of 2026-12-19); its header lists the formal model. The checker guarantees that `Solution.lean` proves exactly these statements. Whether they say what the roadmap node says is for the reviewers to judge; the differences we know of are listed above.

## Files

- `statement/Challenge.lean`: the statements with `sorry`, and the Lean project files: Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib).
- `submission/Solution.lean`: the proof that was judged (agent-1 of the run).
- `checker/check.py`, `checker/README.md`: the judge, as run.
- `check_output.txt`: the judge's output; its last line is the verdict.
- `log.md`: condensed, timestamped work log. `trace/agent_output.jsonl`: full agent trajectory (keys and local paths redacted). `trace/rounds.csv`: every judged submission.

## Verdict

```json
{"valid": true, "level": "A", "milestone": "complete", "score": 2, "message": "accepted 2/2: ['YMA8.reflectionPositive_of_tendsto', 'YMA8.reflectionPositive_of_tendsto_filter']; time all:55s"}
```

PC-141 has no checking program. `Solution.lean` was judged inside RSI-Harness by the Physics Commons V1 Lean checker, unchanged except for its THEOREMS and MILESTONES lines (`checker/check.py` in the materials), with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib). For every target theorem, `lake comparator` checks that the statement is identical to `statement/Challenge.lean`, that the proof uses no axiom beyond propext, Quot.sound and Classical.choice, and that the Lean kernel replays it. `check_output.txt` is the output of that judge run; we did not re-run it outside the harness.

## Reproduce

With Lean 4.35.0 and a Lake project that requires Mathlib at the revision in `statement/lake-manifest.json`, put `statement/Challenge.lean` and `submission/Solution.lean` in the project and run `lake env lean Solution.lean`; then compare the target theorems with `lake comparator` as in `checker/check.py`, or run `python3 -I checker/check.py <dir containing Solution.lean>` in an environment laid out as the checker expects (`/opt/lean-env`, see `LEAN_ENV` in the script).

## Provenance

The proof was found by Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 under RSI-Harness, in Docker on a Daytona sandbox, with Lean and Mathlib available locally and a 6 h budget (started 2026-12-24 00:58 UTC; first full-score submission after 11 min; 21 judged submissions, all valid with full score, the last after 340 min). The run used its full 6 h budget; it kept submitting variants after the first full score. Claude Code (Claude Opus 5.5) wrote the Lean statement from the roadmap text, built the task package, read the selected proof against the statement and prepared these materials.

## Related Lean code

The yang-mills-group/YM repository contains a Lean file submissions/openai-20261028/provenance/yang-mills/YangMills/OSRecon/ReflectionApproximation.lean (https://github.com/yang-mills-group/YM) with theorems such as `source_reflection_positive_of_compact`, in a Schwartz-space setting; we read only the theorem names, did not use them and have not compared them with this submission.
