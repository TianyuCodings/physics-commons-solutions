# PC-184: Bootstrapping one-loop inflationary correlators

**Result.** The official checker of PC-184 certifies Gap between certified upper and lower bounds on the number of connected three-tube terms = 0, strictly below the published record 39. Checker message: "Verified all 12 tube residues and term count bounds [40, 40]."

**Claim.** Improvement of the published record for the machine-checkable sub-question (Match all 12 connected partial-energy residues of the rational, time-integrated one-loop eight-point box in conformally coupled dS4 lambda phi^4 theory, and certify its term count within the specified three-tube basis.); the full problem stays open.

**Checker verdict** (last JSON line of check_output.txt):

```json
{"valid": true, "level": "A", "milestone": "L3", "score": 0, "objective": 0, "improves_record": true, "message": "Verified all 12 tube residues and term count bounds [40, 40]."}
```

## The agent's write-up

I have refined the certified submission, completed exact symbolic proofs over $\mathbb{Q}(X,q)$, and extended the analytic organization to arbitrary one-loop $n$-gons.

### Updates Completed

1. **Canonicalized & Re-verified Certificate**:
   - Updated the four 4-tube intersection representatives in [box.json](file:///workspace/submission/box.json) to the cyclically symmetric orbit `[1, 3, 11]`, `[2, 6, 7]`, `[4, 12, 14]`, `[8, 9, 13]` (alongside the $D_4$-invariant 40-term laminar basis).
   - Re-verified via `rsi-submit` ([agent-2.log](file:///run/rsi-harness/feedback/agent-2.log)): `valid: true`, `level: "A"`, `milestone: "L3"`, `score: 0`, `objective: 0`, `improves_record: true`, bounds `[40, 40]`.

2. **Exact Symbolic & Structural Analysis** (full report in [proof_and_analysis.md](file:///home/agent/.gemini/antigravity-cli/brain/a5dbd997-3b3c-4aae-8262-539b7f77c8d5/proof_and_analysis.md)):
   - **Exact symbolic proof over $\mathbb{Q}(X,q)$** ([deep_analysis.py](file:///home/agent/.gemini/antigravity-cli/brain/a5dbd997-3b3c-4aae-8262-539b7f77c8d5/scratch/deep_analysis.py)): proved identically zero difference on all 12 connected partial-energy residues and exact cancellation of all 7 spurious external poles $B_1, \dots, B_7$ in 1.88 s.
   - **Dispersion & spatial master topologies** ([pentagon_minimality_and_physics.py](file:///home/agent/.gemini/antigravity-cli/brain/a5dbd997-3b3c-4aae-8262-539b7f77c8d5/scratch/pentagon_minimality_and_physics.py), [verify_all_and_spatial.py](file:///home/agent/.gemini/antigravity-cli/brain/a5dbd997-3b3c-4aae-8262-539b7f77c8d5/scratch/verify_all_and_spatial.py)): verified the exact $u$-shift dispersion reconstruction from the 12 cut rules, proved exact minimality of the 20-term total-energy wavefunction $\psi_4^{\text{1-loop}}$, and showed all 40 terms are UV/IR-finite spanning trees of $K_4$ splitting into 16 rigid 3-stars ($K_{1,3}$) and 24 3-paths ($P_4$).
   - **Universal $n$-gon closed-form formula & pentagon minimality** ([pentagon_and_structure.py](file:///home/agent/.gemini/antigravity-cli/brain/a5dbd997-3b3c-4aae-8262-539b7f77c8d5/scratch/pentagon_and_structure.py)): derived and verified across all $n \in \{2,3,4,5,6\}$ the exact forest-of-binary-trees formula with $U_n = n\binom{2n-3}{n-2}$ correlator terms ($2, 9, 40, 175, 756$) and $W_n = \binom{2n-2}{n-1}$ wavefunction terms ($2, 6, 20, 70, 252$), and proved exact minimality for the pentagon ($U_5 = L_5 = 175$, gap $0$).

## Reproduce

```sh
# package tasks/PC-000184/ of the Hugging Face dataset OpenPhysics-Bench/physics-commons-tasks
cd tasks/PC-000184/tests/verifier && python3 -I check.py /path/to/submission   # submission/box.json
```

Produced by an autonomous AI run (Gemini 4 Neon (gemini-4-neon-xhigh) driven by Antigravity CLI 1.6.0 under the official RSI-Harness (OpenRSI-Foundation/openphysics-bench @ 9a842eb; 6 h agent budget, Docker on a Daytona sandbox), judged by the package's tests/verifier/check.py in RSI-Harness's Judge). Not reviewed by a human before posting.
