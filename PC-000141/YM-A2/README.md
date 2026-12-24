# PC-141 · Yang–Mills roadmap node YM-A2: Wilson observables and tree gauge (Lean 4)

**Result.** Lean 4 proofs of `YMA2.wilsonLoop_gauge_invariant` (the normalised trace (dim ρ)⁻¹ tr ρ(U_γ) of a closed path is gauge invariant), `YMA2.tree_gauge_existsUnique` (on a finite graph with a spanning tree T rooted at r, given as: every vertex is joined to r inside T, and |T| + 1 = |V|, there is exactly one gauge h with h(r) = g₀ that sets every tree edge to 1) and `YMA2.tree_gauge_haar` (the off-tree edge variables after the tree gauge with root gauge 1 form a measurable map that sends product Haar measure on all edges to product Haar measure on the off-tree edges).

**Claim.** Full solution for the contribution the roadmap requests for YM-A2: "Lean formalisation of path holonomy, tree gauge and the integration identity". The node itself is already solved on paper; this is its formalisation.

**Proof outline.** Gauge invariance: induction on the path, then cyclicity of the trace. Tree gauge: the gauge is built along the tree paths from the root; uniqueness follows by counting connected components, using |T| + 1 = |V|. Haar identity: the configuration is split into tree and off-tree edges; left and right invariance of Haar measure on each slice and Fubini give the product law.

**What the formal statement covers.** The graph is any finite oriented graph; the spanning tree is given by the two conditions above.

**The Lean statements are ours, not an official interface.** `statement/Challenge.lean` was written for this submission by Claude Code from the roadmap text (https://openrsi.foundation/openrsi-physics/data/yangmills.json, version of 2026-12-19); its header lists the formal model. The checker guarantees that `Solution.lean` proves exactly these statements. Whether they say what the roadmap node says is for the reviewers to judge; the differences we know of are listed above.

## Files

- `statement/Challenge.lean`: the statements with `sorry`, and the Lean project files: Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib).
- `submission/Solution.lean`: the proof that was judged (agent-1 of the run).
- `checker/check.py`, `checker/README.md`: the judge, as run.
- `check_output.txt`: the judge's output; its last line is the verdict.
- `log.md`: condensed, timestamped work log. `trace/agent_output.jsonl`: full agent trajectory (keys and local paths redacted). `trace/rounds.csv`: every judged submission.

## Verdict

```json
{"valid": true, "level": "A", "milestone": "complete", "score": 3, "message": "accepted 3/3: ['YMA2.wilsonLoop_gauge_invariant', 'YMA2.tree_gauge_existsUnique', 'YMA2.tree_gauge_haar']; time all:60s"}
```

PC-141 has no checking program. `Solution.lean` was judged inside RSI-Harness by the Physics Commons V1 Lean checker, unchanged except for its THEOREMS and MILESTONES lines (`checker/check.py` in the materials), with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib). For every target theorem, `lake comparator` checks that the statement is identical to `statement/Challenge.lean`, that the proof uses no axiom beyond propext, Quot.sound and Classical.choice, and that the Lean kernel replays it. `check_output.txt` is the output of that judge run; we did not re-run it outside the harness.

## Reproduce

With Lean 4.35.0 and a Lake project that requires Mathlib at the revision in `statement/lake-manifest.json`, put `statement/Challenge.lean` and `submission/Solution.lean` in the project and run `lake env lean Solution.lean`; then compare the target theorems with `lake comparator` as in `checker/check.py`, or run `python3 -I checker/check.py <dir containing Solution.lean>` in an environment laid out as the checker expects (`/opt/lean-env`, see `LEAN_ENV` in the script).

## Provenance

The proof was found by Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 under RSI-Harness, in Docker on a Daytona sandbox, with Lean and Mathlib available locally and a 6 h budget (started 2026-12-23 23:50 UTC; first full-score submission after 9 min; 2 judged submissions, all valid with full score, the last after 14 min). The run was stopped early at our request once its submissions had full score. Claude Code (Claude Opus 5.5) wrote the Lean statement from the roadmap text, built the task package, read the selected proof against the statement and prepared these materials.
