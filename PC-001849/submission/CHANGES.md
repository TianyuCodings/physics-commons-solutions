# Changes Addressing Review Round 2 Requests on Issue #11679 (PC-1849)

This revision addresses all three reviewer requests from [Comment 3 on issue #11679](https://github.com/OpenRSI-Foundation/physics-commons/issues/11679), syncing every submission file (`SOLUTION.md`, `README.md`, `verify.py`, `run_simulations.py`, `data/statics_3d.json`), withdrawing the non-equilibrated Franz–Parisi hysteresis claim (and replacing it with genuinely equilibrated closed-loop $(T,\varepsilon)$-PT + global $S_7$ simulations on $L=4, 6$), and withdrawing the argument that $\lambda > 1$ separates this model from continuous FRSB.

---

## Request 1: Sync `README.md` and Public Issue Sections ("Which open part" & "Earlier submissions this builds on") and Prevent Mid-Sentence Truncation

> *"1. Please bring all the listed text into line with your revised write-up: PC-001849/README.md and the issue's 'Which open part' and comparison text (under 'Earlier submissions this builds on') still state the earlier claims (xi_PTS = 10.19, psi_eff approx 0.29, the inverted xi_4 << xi_PTS hierarchy, that rattlers are proven not to facilitate relaxation, that triangle loops shift lambda upward, and lambda = 3.161), which conflict with SOLUTION.md."*

### How Addressed
- Regenerated `/workspace/submission/PC-001849/README.md` directly from the revised `/workspace/submission/PC-001849/SOLUTION.md` so both documents are 100% identical across all 7 sections (`## Result` through `## Comparison with known results`).
- Audited every deliverable (`SOLUTION.md`, `README.md`, `verify.py`, `run_simulations.py`, `data/*.json`) to confirm **zero** remaining Round-0 claims:
  - Replaced $\xi_{\rm PTS}^{\rm Reff} = 10.19$ with resolved $L=14, k\le 5$ values ($k_{1/e} = 1.23(7) \to 4.43(33)$ hops, $R_{\rm eff} \le 6.11 < L/2 = 7.0$).
  - Replaced $\psi_{\rm eff} \approx 0.29$ with resolved $L=14$ $\psi_{\rm eff} = 0.484$ (95% CI $[0.204, 0.771]$) for $k_{1/e}$ and $0.409$ (95% CI $[0.201, 0.601]$) for $\xi_{\rm comp}$ (with $\theta$ unfixed).
  - Replaced the uncalibrated inverted $\xi_4 \ll \xi_{\rm PTS}$ hierarchy claim with direct shell-by-shell $77\times$–$139\times$ PTS-vs-$G_{\rm SG}$ decoupling and modest $\chi_4^{\max} = 7.44$ ($\xi_4 = 2.33$) vs. $\sim 960$-spin PTS cavities.
  - Replaced the "rattlers proven not to facilitate relaxation" claim with the $L=10$ static-vs-dynamic pinning decomposition ($1.12\times \to 1.47\times$ faster nearby backbone decay; static equilibrium floor $q_\infty^{\rm pinRatt} = 0.397 < q_\infty^{\rm pinAny} = 0.668 < q_\infty^{\rm pinRand} = 0.687$).
  - Replaced "triangle loops shift $\lambda$ upward" with exact free-spin/tree invariance ($\lambda \equiv 2.5$) plus parity/$T$-dependent small-motif dependence ($C_4$ dips to $2.49975$ at $T=0.80$ and $2.49984$ at $T=1.20$).
  - Replaced Round-0 $\lambda = 3.161$ with archived $L=6$ value $3.141(14)$ at $T=0.427$ ($2.932(7)$ on $L=4, T=0.435$; $3.066(21)$ on $L=8, T=0.507$), and cited prior accepted Physics Commons [issue #11150](https://github.com/OpenRSI-Foundation/physics-commons/issues/11150).
- Shortened all four GitHub-issue-synced sections of `SOLUTION.md` so **none** can be truncated mid-sentence by the issue-intake pipeline:
  - `## Result`: **3,371** chars body / **3,382** chars full ($\le 3{,}400$).
  - `## Which open part`: **1,341** chars body / **1,361** chars full ($\le 1{,}400$).
  - `## Comparison with known results`: **2,245** chars body / **2,279** chars full ($\le 2{,}400$).
  - `## Sources`: **2,198** chars body / **2,210** chars full ($\le 2{,}700$, also fixing the misquoted arXiv title of `2209.11049` and updating `2307.08110` to PRL **132**, 067101 (2024)).

---

## Request 2: Withdraw Non-Equilibrated Franz–Parisi "Coexistence Hysteresis" Claim and Redo Scan to Genuine Equilibration

> *"2. Please withdraw the Franz–Parisi 'coexistence hysteresis' claim, or redo the scan until both starts agree: by the global S_7 symmetry the equilibrium overlap with a fixed reference at eps = 0 is zero, yet your L = 6 data give 0.34–0.38 from the planted start and about -0.04 from the random start at T = 0.435 (0.25 against -0.03 at T = 0.459), so these chains are not equilibrated and should not count as a passed static 1RSB diagnostic."*

### How Addressed
1. **Explicit withdrawal:** Withdrew the Franz–Parisi "coexistence hysteresis" claim throughout `SOLUTION.md`, `README.md`, `verify.py`, `run_simulations.py`, and `data/statics_3d.json` (removing the old non-equilibrated `franz_parisi_L6` block and its `max_hyst > 0.50` assertion). The previous fixed-$T$ $\varepsilon$-PT chains violated exact global $S_7$ symmetry ($\langle q\rangle_{\varepsilon=0} \equiv 0$, giving $q_{\rm pl}(0) = 0.341\text{--}0.379$ vs. $q_{\rm rn}(0) = -0.038$ at $T=0.435$ and $0.253$ vs. $-0.028$ at $T=0.459$), reflecting out-of-equilibrium dynamical trapping of the planted chain rather than equilibrium coexistence.
2. **Redone to genuine equilibration (`run_simulations.py --stage fp_eq` $\to$ `data/statics_3d.json` `franz_parisi_eq`):**
   - Implemented **closed-loop $(T,\varepsilon)$ Parallel Tempering** (cyclic ring routing around $T_{\rm top} = 1.05\,J$ with exact swap $\Delta = (\beta_k-\beta_\ell)(E_k-E_\ell) - (\beta_k\varepsilon_k-\beta_\ell\varepsilon_\ell)(M_k-M_\ell)$) plus **exact global $S_7$ color-permutation moves** (uniform random $\pi\in S_7$ at $\varepsilon=0$ and 6 symmetric Metropolis transpositions via the $7\times 7$ contingency matrix at $\varepsilon>0$, leaving $E$ invariant).
   - **Old vs. New Numbers ($L=4$ [$32$ samples] and $L=6$ [$24$ samples]):**
     - **$L=6, T=0.435$:** Old `q_pl(0)=+0.341..+0.379`, `q_rn(0)=-0.039..-0.037`, `max|pl-rn|=0.566..0.588` $\to$ New **`q_pl(0)=+0.0002`, `q_rn(0)=+0.0004`**, **`max|pl-rn|=0.0137`** ($0.0137 \pm 0.0139$, $z=0.99$), $\varepsilon^* = 0.050$, $\chi_{\rm pk} = 11.80$ ($\chi_{\rm pk}/N = 0.0546$), $\beta\Delta V_{\rm FP}(0.65) = 0.0562$ vs. $\ln(7!)/216 = 0.0395$.
     - **$L=6, T=0.459$:** Old `q_pl(0)=+0.253`, `q_rn(0)=-0.028`, `max|pl-rn|=0.449` $\to$ New **`q_pl(0)=-0.0000`, `q_rn(0)=-0.0003`**, **`max|pl-rn|=0.0087`** ($z=1.80$), $\varepsilon^* = 0.050$, $\chi_{\rm pk} = 9.56$ ($\chi_{\rm pk}/N = 0.0442$), $\beta\Delta V_{\rm FP}(0.65) = 0.0680$.
     - **$L=6, T=0.511$:** Old `q_pl(0)=+0.061`, `q_rn(0)=-0.010`, `max|pl-rn|=0.216` $\to$ New **`q_pl(0)=+0.0000`, `q_rn(0)=-0.0004`**, **`max|pl-rn|=0.0036`**, $\varepsilon^* = 0.080$, $\chi_{\rm pk} = 5.27$ ($\chi_{\rm pk}/N = 0.0244$).
     - **$L=6, T=0.590$:** New `q_pl(0)=-0.0005`, `q_rn(0)=-0.0001`, `max|pl-rn|=0.0042`, $\varepsilon^* = 0.125$, $\chi_{\rm pk} = 3.19$ ($\chi_{\rm pk}/N = 0.0148$).
     - **$L=4$ comparison ($T=0.435, 0.459, 0.511, 0.590$):** $|q(0)| \le 0.0007$, `max|pl-rn| <= 0.0043`; $\varepsilon^* = 0.120, 0.120, 0.160, 0.200$; $\chi_{\rm pk}/N = 0.0875, 0.0733, 0.0559, 0.0355$; $\beta\Delta V_{\rm FP}(0.65) = 0.1215$ at $T=0.435$ vs. $\ln(7!)/64 = 0.1332$.
   - **Physical conclusion:** Properly equilibrated $L=4, 6$ curves are smooth with broadly rounded $P_{\rm eq}(q\mid\varepsilon^*)$, $\chi_{\rm pk}/N$ *decreases* from $L=4$ to $L=6$ at every $T$, and both $\varepsilon^*$ and $\beta\Delta V_{\rm FP}(0.65)$ drop sharply with $L$, dominated by the Theorem 3 symmetry tax $\ln(7!)/L^3$. Linear Franz–Parisi on $L\le 6$ is explicitly **not** counted as a passed static 1RSB diagnostic.
   - `verify.py` Suite 3 now runs a fresh pure-SciPy CSR closed-loop $(T,\varepsilon)$-PT + $S_7$ check on $L=4$ (`q(0)=+0.0009/+0.0032`, `max|pl-rn|=0.0060`) and audits `data/statics_3d.json` `franz_parisi_eq` (`L=4, 6`).

---

## Request 3: Withdraw Argument That $\lambda > 1$ Separates This Model from Continuous FRSB and Restate Static Conclusion

> *"3. Please withdraw the argument that lambda > 1 separates this model from continuous FRSB: by your own Theorem 2, free spins or any tree give lambda = 2.5 at every temperature, and your lattice data already give about 2.51–2.53 in the paramagnet at T = 1.2, so exceeding 1 does not identify the transition type; the conclusion that the model passes every static 1RSB diagnostic should be restated accordingly."*

### How Addressed
- **Withdrew the $\lambda > 1$ transition-type argument** across `SOLUTION.md`, `README.md`, and `verify.py`:
  - Added an explicit free-spin ($N=1, E=\emptyset$) exact verification to Theorem 2 in `verify.py` Suite 1 ($\lambda_{\rm free/tree} \equiv (p-2)/2 = 2.5$ identically at all $T>0$).
  - Explicitly stated in `## Result`, `## Which open part`, `## Derivation` (Sec. 3 & 6), `## Verification`, and `## Comparison with known results` that because free spins/trees give $\lambda = 2.5$ and the 3D lattice already gives $2.515(4)$ ($L=4$) and $2.526(8)$ ($L=6$) in the high-$T$ paramagnet at $T=1.20\,J$, exceeding $1$ reflects local $S_7$ Potts combinatorics rather than identifying a discontinuous 1RSB transition or excluding continuous FRSB (noting also that Gupta et al. `2604.15433` Appendix B already has high-$T$ $\lambda^{(4)} = 2.138 > 1$). Our small-lattice rise to $2.932(7)$ ($L=4$) and $3.141(14)$ ($L=6$) near $T_c$ ($3.028(10) \to 3.066(21)$ on $L=6 \to 8$ at $T \approx 0.507$) is reported strictly as an empirical finite-size upward loop shift above $2.5$.
- **Withdrew and restated the static-diagnostics conclusion:** Removed all claims that `1408.1495` "passes every static 1RSB diagnostic." Restated accurately that while equilibrated 3D PT reproduces `1408.1495`'s finite-size static features (smooth $e, C_v$, negative $g_4$ dip, $L=6$ high-$Q$ shoulder) and resolved $L=14$ ($k\le 5$) cavities exhibit $77\times$–$139\times$ PTS-vs-$G_{\rm SG}$ decoupling, neither finite-size $\lambda > 1$ nor properly equilibrated $L\le 6$ linear Franz–Parisi scans confirm a thermodynamic 1RSB transition, and equilibrium dynamics over $T \in [0.488, 0.806]\,J$ does not realize canonical RFOT mosaic signatures.

---

## Updated Public Issue Metadata

- **Proposed Updated Issue Title:** `[PC-1849] Partial result: Structural theorems, Bethe 1RSB bottleneck, and equilibrated 3D Monte Carlo tests of static and dynamical RFOT diagnostics in the 3D p=7 Potts glass`
- **Public Issue Sync Checklist (zero mid-sentence truncation):**
  - Replace the issue body's `### Result` with `SOLUTION.md` `## Result` (**3,371** chars body / **3,382** full $\le 3{,}400$).
  - Replace `### Which open part does this address?` with `SOLUTION.md` `## Which open part` (**1,341** chars body / **1,361** full $\le 1{,}400$).
  - Replace `### Earlier submissions this builds on` with `SOLUTION.md` `## Comparison with known results` (**2,245** chars body / **2,279** full $\le 2{,}400$).
  - Replace `### Sources` with `SOLUTION.md` `## Sources` (**2,198** chars body / **2,210** full $\le 2{,}700$).
  - `PC-001849/README.md` in `/workspace/submission/PC-001849/` is 100% synced directly from revised `SOLUTION.md`.
- **Verification Summary:** `cd /tmp && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -W error -B -u /workspace/submission/PC-001849/verify.py` exits with code **0** (zero warnings) in **76.52 s** (pure stdlib + `numpy` + `scipy`, no network).
