# PC-141 · Yang–Mills roadmap node YM-A1: Finite Wilson measure (Lean 4)

**Result.** Lean 4 proofs of `YMA1.partitionFunction_integrable_pos` (the weight exp(b ∑_p Re tr ρ(U_p)) is integrable for product Haar measure and Z > 0), `YMA1.wilsonMeasure_isProbabilityMeasure` and `YMA1.wilsonMeasure_gauge_invariant` (every gauge transformation U_xy ↦ h_x U_xy h_y⁻¹ preserves the measure when every plaquette path is closed). They hold for any second-countable compact group G with Haar probability measure, any continuous unitary representation ρ of finite dimension, any real b, and any finite lattice given by oriented edges and plaquette paths (boxes and tori in any dimension).

**Claim.** Partial result for the contribution the roadmap requests for YM-A1: "Lean formalisation of compact Haar integration and local gauge invariance". The node itself is already solved on paper; this is its formalisation.

**Proof outline.** The holonomy and the action are continuous, so the weight is a bounded continuous positive function on a compact space: it is integrable and Z > 0, and the normalised density integrates to 1. The holonomy of a closed path transforms by conjugation, so the trace and the action are gauge invariant. The product Haar measure is invariant under the gauge map edge by edge, by left and right invariance.

**What the formal statement covers.** Fixed boundary data, and gauge transformations that must respect them, are not modelled; free boxes and tori are. This is why the claim is marked partial. G need not be a Lie group: the proof uses only compactness, second countability and two-sided Haar invariance.

**The Lean statements are ours, not an official interface.** `statement/Challenge.lean` was written for this submission by Claude Code from the roadmap text (https://openrsi.foundation/openrsi-physics/data/yangmills.json, version of 2026-12-19); its header lists the formal model. The checker guarantees that `Solution.lean` proves exactly these statements. Whether they say what the roadmap node says is for the reviewers to judge; the differences we know of are listed above.

## Files

- `statement/Challenge.lean`: the statements with `sorry`, and the Lean project files: Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib).
- `submission/Solution.lean`: the proof that was judged (agent-1 of the run).
- `checker/check.py`, `checker/README.md`: the judge, as run.
- `check_output.txt`: the judge's output; its last line is the verdict.
- `log.md`: condensed, timestamped work log. `trace/agent_output.jsonl`: full agent trajectory (keys and local paths redacted). `trace/rounds.csv`: every judged submission.

## Verdict

```json
{"valid": true, "level": "A", "milestone": "complete", "score": 3, "message": "accepted 3/3: ['YMA1.partitionFunction_integrable_pos', 'YMA1.wilsonMeasure_isProbabilityMeasure', 'YMA1.wilsonMeasure_gauge_invariant']; time all:72s"}
```

PC-141 has no checking program. `Solution.lean` was judged inside RSI-Harness by the Physics Commons V1 Lean checker, unchanged except for its THEOREMS and MILESTONES lines (`checker/check.py` in the materials), with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib). For every target theorem, `lake comparator` checks that the statement is identical to `statement/Challenge.lean`, that the proof uses no axiom beyond propext, Quot.sound and Classical.choice, and that the Lean kernel replays it. `check_output.txt` is the output of that judge run; we did not re-run it outside the harness.

## Reproduce

With Lean 4.35.0 and a Lake project that requires Mathlib at the revision in `statement/lake-manifest.json`, put `statement/Challenge.lean` and `submission/Solution.lean` in the project and run `lake env lean Solution.lean`; then compare the target theorems with `lake comparator` as in `checker/check.py`, or run `python3 -I checker/check.py <dir containing Solution.lean>` in an environment laid out as the checker expects (`/opt/lean-env`, see `LEAN_ENV` in the script).

## Provenance

The proof was found by Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 under RSI-Harness, in Docker on a Daytona sandbox, with Lean and Mathlib available locally and a 6 h budget (started 2026-12-23 23:50 UTC; first full-score submission after 8 min; 2 judged submissions, all valid with full score, the last after 17 min). The run was stopped early at our request once its submissions had full score. Claude Code (Claude Opus 5.5) wrote the Lean statement from the roadmap text, built the task package, read the selected proof against the statement and prepared these materials.
