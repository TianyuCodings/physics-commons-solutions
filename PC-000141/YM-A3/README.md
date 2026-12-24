# PC-141 · Yang–Mills roadmap node YM-A3: Gibbs subsequences at fixed spacing (Lean 4)

**Result.** Lean 4 proofs of `YMA3.free_gibbs_limits` (free boxes [−L, L]^d) and `YMA3.periodic_gibbs_limits` (periods N_k with every period tending to infinity), for every d, any second-countable compact Hausdorff group G with Haar probability measure, any continuous unitary representation ρ and any real b: the finite-volume Wilson measures have a weakly convergent subsequence, and every weak subsequential limit that is a probability measure satisfies the DLR equations ∫ γ_Λ(ω, A) dν(ω) = ν(A) of the Wilson plaquette specification for every finite set of links Λ and measurable A.

**Claim.** Full solution for the contribution the roadmap requests for YM-A3: "Lean formalisation of weak compactness and the DLR limit argument". The node itself is already solved on paper; this is its formalisation.

**Proof outline.** Compactness of the space of probability measures on the compact metrizable configuration space (Prokhorov) gives the subsequence. Once the box contains a neighbourhood of Λ, the finite-volume measure satisfies the DLR equation exactly. The specification maps continuous functions to continuous functions (Feller property), so the equation passes to the limit on continuous tests, and a Stone–Weierstrass argument on local functions extends it to all measurable sets.

**What the formal statement covers.** Links outside a free box are set to 1 (they play no role in local limits). Weak convergence is convergence of ∫ f for every bounded continuous f, which on this compact space is equivalent to local weak convergence. The specification is the nearest-neighbour Wilson plaquette specification, not a general finite-range one.

**The Lean statements are ours, not an official interface.** `statement/Challenge.lean` was written for this submission by Claude Code from the roadmap text (https://openrsi.foundation/openrsi-physics/data/yangmills.json, version of 2026-12-19); its header lists the formal model. The checker guarantees that `Solution.lean` proves exactly these statements. Whether they say what the roadmap node says is for the reviewers to judge; the differences we know of are listed above.

## Files

- `statement/Challenge.lean`: the statements with `sorry`, and the Lean project files: Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib).
- `submission/Solution.lean`: the proof that was judged (agent-1 of the run).
- `checker/check.py`, `checker/README.md`: the judge, as run.
- `check_output.txt`: the judge's output; its last line is the verdict.
- `log.md`: condensed, timestamped work log. `trace/agent_output.jsonl`: full agent trajectory (keys and local paths redacted). `trace/rounds.csv`: every judged submission.

## Verdict

```json
{"valid": true, "level": "A", "milestone": "complete", "score": 2, "message": "accepted 2/2: ['YMA3.free_gibbs_limits', 'YMA3.periodic_gibbs_limits']; time all:118s"}
```

PC-141 has no checking program. `Solution.lean` was judged inside RSI-Harness by the Physics Commons V1 Lean checker, unchanged except for its THEOREMS and MILESTONES lines (`checker/check.py` in the materials), with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib). For every target theorem, `lake comparator` checks that the statement is identical to `statement/Challenge.lean`, that the proof uses no axiom beyond propext, Quot.sound and Classical.choice, and that the Lean kernel replays it. `check_output.txt` is the output of that judge run; we did not re-run it outside the harness.

## Reproduce

With Lean 4.35.0 and a Lake project that requires Mathlib at the revision in `statement/lake-manifest.json`, put `statement/Challenge.lean` and `submission/Solution.lean` in the project and run `lake env lean Solution.lean`; then compare the target theorems with `lake comparator` as in `checker/check.py`, or run `python3 -I checker/check.py <dir containing Solution.lean>` in an environment laid out as the checker expects (`/opt/lean-env`, see `LEAN_ENV` in the script).

## Provenance

The proof was found by Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 under RSI-Harness, in Docker on a Daytona sandbox, with Lean and Mathlib available locally and a 6 h budget (started 2026-12-23 23:52 UTC; first full-score submission after 27 min; 3 judged submissions, all valid with full score, the last after 40 min). The run was stopped early at our request once its submissions had full score. Claude Code (Claude Opus 5.5) wrote the Lean statement from the roadmap text, built the task package, read the selected proof against the statement and prepared these materials.

## Related Lean code

The yang-mills-group/YM repository contains Lean theorems `ymMeasure_dlr` and `ymMeasure_isGibbs` (submissions/openai-20261028/provenance/lgt/LGT/Gibbs/YMIsGibbs.lean, https://github.com/yang-mills-group/YM). From their names they seem to concern a finite-volume measure; we read only the theorem names, did not use them and have not compared them with this submission.
