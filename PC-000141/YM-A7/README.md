# PC-141 · Yang–Mills roadmap node YM-A7: Gap from a dense set of time correlations (Lean 4)

**Result.** Lean 4 proof of `YMA7.gap_iff_dense_decay`: for a bounded positive operator A on a complex Hilbert space with ker A = ℂΩ, a set D ⊂ Ω⊥ dense in Ω⊥ and m > 0, the inequality m‖ψ‖² ≤ Re⟨Aψ, ψ⟩ for every ψ ∈ Ω⊥ holds if and only if every ψ ∈ D has a constant C with Re⟨ψ, e^{−tA}ψ⟩ ≤ C e^{−mt} for all large t.

**Claim.** Partial result for the contribution the roadmap requests for YM-A7: "Lean formalisation of the spectral projection argument and its discrete-time analogue". The node itself is already solved on paper; this is its formalisation.

**Proof outline.** The operator is restricted to Ω⊥ and the continuous functional calculus is applied there. One direction bounds e^{−tA} by e^{−mt} on Ω⊥. For the other, a bump function of the restricted operator supported below m would give a vector whose correlation decays more slowly than e^{−mt}; density of D rules it out.

**What the formal statement covers.** Only the bounded case is proved; the roadmap's H may be unbounded, so this is marked partial. The discrete-time analogue, also requested, is not included. The spectral condition σ(H|Ω⊥) ⊂ [m, ∞) is stated in its quadratic-form version (equivalent here, because Ω⊥ is invariant under the self-adjoint A). The hypotheses Ω ≠ 0 and m > 0 are not used by the proof.

**The Lean statements are ours, not an official interface.** `statement/Challenge.lean` was written for this submission by Claude Code from the roadmap text (https://openrsi.foundation/openrsi-physics/data/yangmills.json, version of 2026-12-19); its header lists the formal model. The checker guarantees that `Solution.lean` proves exactly these statements. Whether they say what the roadmap node says is for the reviewers to judge; the differences we know of are listed above.

## Files

- `statement/Challenge.lean`: the statements with `sorry`, and the Lean project files: Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib).
- `submission/Solution.lean`: the proof that was judged (agent-1 of the run).
- `checker/check.py`, `checker/README.md`: the judge, as run.
- `check_output.txt`: the judge's output; its last line is the verdict.
- `log.md`: condensed, timestamped work log. `trace/agent_output.jsonl`: full agent trajectory (keys and local paths redacted). `trace/rounds.csv`: every judged submission.

## Verdict

```json
{"valid": true, "level": "A", "milestone": "complete", "score": 1, "message": "accepted 1/1: ['YMA7.gap_iff_dense_decay']; time all:126s"}
```

PC-141 has no checking program. `Solution.lean` was judged inside RSI-Harness by the Physics Commons V1 Lean checker, unchanged except for its THEOREMS and MILESTONES lines (`checker/check.py` in the materials), with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib). For every target theorem, `lake comparator` checks that the statement is identical to `statement/Challenge.lean`, that the proof uses no axiom beyond propext, Quot.sound and Classical.choice, and that the Lean kernel replays it. `check_output.txt` is the output of that judge run; we did not re-run it outside the harness.

## Reproduce

With Lean 4.35.0 and a Lake project that requires Mathlib at the revision in `statement/lake-manifest.json`, put `statement/Challenge.lean` and `submission/Solution.lean` in the project and run `lake env lean Solution.lean`; then compare the target theorems with `lake comparator` as in `checker/check.py`, or run `python3 -I checker/check.py <dir containing Solution.lean>` in an environment laid out as the checker expects (`/opt/lean-env`, see `LEAN_ENV` in the script).

## Provenance

The proof was found by Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 under RSI-Harness, in Docker on a Daytona sandbox, with Lean and Mathlib available locally and a 6 h budget (started 2026-12-24 00:05 UTC; first full-score submission after 14 min; 5 judged submissions, all valid with full score, the last after 39 min). The run was stopped early at our request once its submissions had full score. Claude Code (Claude Opus 5.5) wrote the Lean statement from the roadmap text, built the task package, read the selected proof against the statement and prepared these materials.
