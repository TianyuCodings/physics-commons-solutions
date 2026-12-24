# PC-141 · Yang–Mills roadmap node YM-A10: Finite spatial box has a transfer gap (Lean 4)

**Result.** Lean 4 proof of `YMA10.transfer_gap`: for any second-countable compact Hausdorff group G with Haar probability measure, any continuous unitary representation ρ, a finite spatial lattice with closed plaquette paths, real βs and βt > 0, and any bounded operator T on L²(G^E) that acts as the integral operator with the temporal-gauge transfer kernel K, there are Λ₀ > 0 and a gauge-invariant Ω ≠ 0 with TΩ = Λ₀Ω, every gauge-invariant Λ₀-eigenvector is a multiple of Ω, Re⟨Tψ, ψ⟩ ≤ Λ₀‖ψ‖² for gauge-invariant ψ, and some δ < 1 has Re⟨Tψ, ψ⟩ ≤ δΛ₀‖ψ‖² for gauge-invariant ψ ⊥ Ω.

**Claim.** Full solution for the contribution the roadmap requests for YM-A10: "Lean formalisation via compact integral operators and the positivity-improving ground-state argument". The node itself is already solved on paper; this is its formalisation.

**Proof outline.** A Perron–Jentzsch theorem for a continuous, symmetric, strictly positive kernel is proved and applied on the gauge-invariant subspace: the Rayleigh quotient is maximised using compactness of the integral operator, the maximiser is taken positive by passing to |ψ|, strict positivity of the kernel gives simplicity, and compactness gives the gap. The ground state is gauge invariant by simplicity, since its integral is nonzero.

**What the formal statement covers.** T is a hypothesis (any bounded operator acting by the kernel) rather than constructed; the spatial lattice is abstract (vertices, oriented links, closed plaquette paths), which covers free and periodic boxes. The statement is for every compact G and ρ; SU(N) with the defining representation is a special case. The gap is stated in quadratic-form version and bounds the top of the spectrum on Ω⊥, as in the roadmap's sup σ(T|Ω⊥)/Λ₀ < 1. The hypothesis βt > 0 is not used: the kernel is strictly positive for every real βt, so the conclusion holds for every βt. The gauge projection is not modelled separately; on gauge-invariant functions it acts as the identity.

**The Lean statements are ours, not an official interface.** `statement/Challenge.lean` was written for this submission by Claude Code from the roadmap text (https://openrsi.foundation/openrsi-physics/data/yangmills.json, version of 2026-12-19); its header lists the formal model. The checker guarantees that `Solution.lean` proves exactly these statements. Whether they say what the roadmap node says is for the reviewers to judge; the differences we know of are listed above.

## Files

- `statement/Challenge.lean`: the statements with `sorry`, and the Lean project files: Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib).
- `submission/Solution.lean`: the proof that was judged (agent-2 of the run).
- `checker/check.py`, `checker/README.md`: the judge, as run.
- `check_output.txt`: the judge's output; its last line is the verdict.
- `log.md`: condensed, timestamped work log. `trace/agent_output.jsonl`: full agent trajectory (keys and local paths redacted). `trace/rounds.csv`: every judged submission.

## Verdict

```json
{"valid": true, "level": "A", "milestone": "complete", "score": 1, "message": "accepted 1/1: ['YMA10.transfer_gap']; time all:100s"}
```

PC-141 has no checking program. `Solution.lean` was judged inside RSI-Harness by the Physics Commons V1 Lean checker, unchanged except for its THEOREMS and MILESTONES lines (`checker/check.py` in the materials), with Lean 4.35.0 and Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679 (Physlib is prebuilt alongside; the files import only Mathlib). For every target theorem, `lake comparator` checks that the statement is identical to `statement/Challenge.lean`, that the proof uses no axiom beyond propext, Quot.sound and Classical.choice, and that the Lean kernel replays it. `check_output.txt` is the output of that judge run; we did not re-run it outside the harness.

## Reproduce

With Lean 4.35.0 and a Lake project that requires Mathlib at the revision in `statement/lake-manifest.json`, put `statement/Challenge.lean` and `submission/Solution.lean` in the project and run `lake env lean Solution.lean`; then compare the target theorems with `lake comparator` as in `checker/check.py`, or run `python3 -I checker/check.py <dir containing Solution.lean>` in an environment laid out as the checker expects (`/opt/lean-env`, see `LEAN_ENV` in the script).

## Provenance

The proof was found by Gemini 4 Neon (`gemini-4-neon-xhigh`) through Antigravity CLI 1.6.0 under RSI-Harness, in Docker on a Daytona sandbox, with Lean and Mathlib available locally and a 6 h budget (started 2026-12-23 23:52 UTC; first full-score submission after 32 min; 2 judged submissions, all valid with full score, the last after 36 min). The run was stopped early at our request once its submissions had full score. Claude Code (Claude Opus 5.5) wrote the Lean statement from the roadmap text, built the task package, read the selected proof against the statement and prepared these materials.
