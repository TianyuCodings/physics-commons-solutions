# Summary of Revisions Addressing Review of Issue #11801 (PC-005311)

This document details how each of the three reviewer requests on Physics Commons issue `#11801` (Comment 2, 2026-12-29) has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1 — Momentum Range of $c_1$ (and $D_2/F_2$) Matching & Recomputing with Full Momentum Dependence

> *Reviewer request*: "The momentum range of the c1 matching needs to be fixed. The elastic window does not satisfy $|q| \lesssim M_\pi$: the free momentum $2\pi/L$ at $M_\pi L = 3$ is about $2.1 M_\pi$, and spectator momenta at $E^* = 3.08$ to $3.14 M_N$ are about $1.6$ to $2.1 M_\pi$. In our test of the static tree-level operator with pion mass 139 MeV, the truncated c1 operator differs from the full-propagator one by about 18 times the latter's norm at $E^* = 3.08 M_N$. Please withdraw, or recompute with the full momentum dependence, the amplitude shifts, energy shifts and lattice precision targets that rest on this truncation (and check the D2/F2 expansion in the same way), or restrict them to momenta where you can show convergence."

### How this was addressed
1. **Static tree-level operator-norm convergence audit (Module 1, physical $M_\pi = 139.57\text{ MeV}$)**:
   - Confirmed the reviewer's test quantitatively: truncated vs full static $c_1$ operator error is **$18.60\times$** at $E^* = 3.08\,M_N$ ($p_{\rm eq} = 1.565\,M_\pi$), **$29.30\times$** at $3.11\,M_N$ ($1.840\,M_\pi$), and **$41.61\times$** at $3.14\,M_N$ ($2.080\,M_\pi$).
   - Established exact $< 10\%$ operator convergence windows: $E^* \le 3.0005\,M_N$ ($T \le 0.47\text{ MeV}$, $p_{\rm eq} \le 0.123\,M_\pi$) for $c_1$ (matching `#8481`'s $p_{\rm rms}/M_\pi = 0.129$), and $E^* \le 3.009\text{–}3.010\,M_N$ ($T \approx 9\text{ MeV}$, $p_{\rm eq} \approx 0.55\,M_\pi$) for $D_2$ and $F_2$ (whose branch cut is at $2 M_\pi$). At $E^* = 3.08 / 3.11 / 3.14\,M_N$, truncated $D_2$ overestimates the full operator by $60.3\% / 79.8\% / 93.6\%$, while truncated $F_2$ **underestimates** the full operator by $45.3\% / 52.5\% / 56.5\%$ (due to $\mathcal{J}(b) \sim b^{3/2}$).
   - Included full N$^2$LO $c_3$ ($-3.20\text{ GeV}^{-1}$), which vanishes at $\mathcal{O}(p^2)$ yet dominates $c_1$ above $T \approx 10\text{ MeV}$ ($\|V_{c_3}\|/\|V_{c_1}\| = 3.75, 4.46, 5.39$ at $E^* = 3.08, 3.11, 3.14\,M_N$).
2. **Withdrawn truncated elastic-window predictions & recomputed with full untruncated momentum dependence**:
   - **Withdrawn**: All previous amplitude shifts (`+78.5% / +230.5% / +363.3%` in $1/2^-$), energy shifts (`+1.990 MeV` in $G_{1u}(000)$, `+0.329 MeV` in $G_1(001)$), and lattice precision targets (`delta E = 0.5 MeV -> 4.0 sigma c1`) that rested on quadratic truncation of $c_1$ in the elastic window.
   - **Recomputed with full momentum-dependent propagators ($c_1, c_3, c_1+c_3, D_2, F_2$)** in **both** the non-separable coupled-channel relativistic RFT integral equations across $J^P = \frac12^\pm, \frac32^\pm$ (Modules 3–4, including static-vs-covariant propagator check $< 0.64\%$ and $\epsilon_H = 0 \to 1$ check $0.9\%\text{–}4.1\%$) and exact pole-free irrep-projected nonlinear FV QC3 across $O_h^D$ and $C_{4v}^D$ at $M_\pi L = 3, 4$ (Module 5).
   - **Subthreshold-loop discovery (Module 4d)**: Proved via direct ablation at $E^* = 3.0001\,M_N$ ($T = 94\text{ keV}$) that even arbitrarily close to threshold, the RFT subthreshold loop ($\sigma_k \in (\sigma_{\rm lhc}, 4M_N^2)$, $\kappa_k \in (0, M_\pi/2)$) probes the $t$-channel pion pole $\bm q_i^2 + M_\pi^2 \to M_\pi^2 - (\kappa_p+\kappa_k)^2 \to 0^+$, leaving a **$25.09\%$ residual error** (`tr/fu = +0.8375`, vs `1.53%` when the subthreshold loop is disabled). Hence quadratic-truncated $c_1$ **never** achieves $< 10\%$ accuracy on the dressed RFT scattering amplitude anywhere above threshold, whereas $D_2$ and $F_2$ have only a $2.1\% / 3.0\%$ subthreshold floor and stay $< 10\%$ accurate up to $E^* \approx 3.010\,M_N$.

### Old (Truncated) vs. New (Full Momentum-Dependent) Numbers

| Observable | Old (`#11801`, truncated) | New (Full momentum dependence) | Ratio / Qualitative Change |
| :--- | :---: | :---: | :--- |
| Operator norm err ($c_1$, $E^*=3.08\,M_N$, $M_\pi=139.57\text{ MeV}$) | Assumed valid ($\|\bm q\| \lesssim M_\pi$) | **$18.60\times$** (`29.30x` at `3.11`, `41.61x` at `3.14`) | Truncation invalid above $E^*=3.0005\,M_N$ ($T=0.47\text{ MeV}$) |
| $J^P=\frac12^-$ $\|\mathcal{M}_{\mathrm{df}}/\mathcal{D}\|$ at $3.08/3.11/3.14\,M_N$ ($c_1$) | `78.5% / 230.5% / 363.3%` | **`2.11% / 5.59% / 11.03%`** | Collapses **$36\times\text{–}44\times$** |
| $J^P=\frac12^-$ $\|\mathcal{M}_{\mathrm{df}}/\mathcal{D}\|$ at $3.08/3.11/3.14\,M_N$ ($c_1+c_3$) | `c3` omitted ($\mathcal{O}(p^4)$) | **`12.25% / 38.02% / 85.78%`** | Full $c_3$ dominates $c_1$ by $4.8\times\text{–}6.8\times$ |
| $J^P=\frac12^-$ $\|\mathcal{M}_{\mathrm{df}}/\mathcal{D}\|$ at $3.08/3.11/3.14\,M_N$ ($F_2$ max) | `12.7% / 51.5% / 143.5%` (trunc) | **`21.64% / 94.48% / 255.88%`** | Enhanced **$1.7\times\text{–}1.8\times$** ($\mathcal{J}(b)\sim b^{3/2}$) |
| $J^P=\frac32^-$ $\|\mathcal{M}_{\mathrm{df}}/\mathcal{D}\|$ at $3.08/3.11/3.14\,M_N$ ($D_2$ max) | `0.64% / 5.74% / 22.95%` (trunc) | **`0.43% / 3.41% / 12.49%`** | Suppressed by $33\%\text{–}46\%$ |
| $J^P=\frac32^-$ $\|\mathcal{M}_{\mathrm{df}}/\mathcal{D}\|$ at $3.08/3.11/3.14\,M_N$ ($F_2$ max) | `2.91% / 25.02% / 95.44%` (trunc) | **`4.78% / 44.82% / 168.00%`** | Enhanced **$1.6\times\text{–}1.8\times$** |
| Even-parity $1/2^+$ & $3/2^+$ at $3.14\,M_N$ ($c_1+c_3$ / $F_2$) | `0.00%` identically | **`1.74%`** ($1/2^+$, $c_1+c_3$) / **`12.42%`** ($3/2^+$, $F_2$) | Nonzero even-parity leakage |
| $M_\pi L=3$, $G_{1u}(000)$ $\Delta E$ ($c_1$ alone) | `+1.9902 MeV` | **`+0.2932 MeV`** | Collapses **$6.8\times$** |
| $M_\pi L=3$, $G_{1u}(000)$ $\Delta E$ ($c_1+c_3$ / $F_2$ max) | `+1.9902` (`c1`) / `-0.8964` (`F2` tr) | **`+0.5533 MeV`** (`c1+c3`) / **`-1.6616 MeV`** (`F2`) | $F_2$ enhanced **$1.85\times$** |
| $M_\pi L=3$, $G_{1g}(000)$ even-parity $\Delta E$ ($c_1+c_3$ / $F_2$) | `0.0000 MeV` identically | **`+0.8904 MeV`** (`c1+c3`, `c3=+1.4094`) / **`+0.9763 MeV`** (`F2`) | **Largest** N$^2$LO FV shift is in even-parity $G_{1g}$! |
| $M_\pi L=3$, $G_{2u}(000)$ $\Delta E$ ($c_1+c_3$ / $c_3$) | `0.0000 MeV` identically | **`+0.5415 MeV`** (`c1+c3`) / **`+0.7394 MeV`** (`c3`) | Higher-wave $J \ge 5/2^-$ shift invisible to $(c_A, c_B)$ |
| $M_\pi L=3$, $G_1(001)$ $\Delta E$ ($c_1$ alone / $c_1+c_3$) | `+0.3285 MeV` (`c1`) | **`-0.0246 MeV`** (`c1`, **sign flip!**) / **`+0.2453 MeV`** (`c1+c3`) | Still suffers $3.4\times$ cutoff distortion ($\epsilon_H: 0 \to 1$) |
| $M_\pi L=4$, $G_{1u}(000)$ $\Delta E$ ($c_1$ alone / $c_1+c_3$) | `+0.3239 MeV` (`c1`) | **`+0.0436 MeV`** (`c1`) / **`+0.0771 MeV`** (`c1+c3`) | $c_1$ collapses **$7.4\times$** |
| $M_\pi L=3$, $3\sigma$ lattice target for irreducible 3NF | `0.5 MeV -> 4.0 sigma` ($c_1$ in $G_{1u}$) | **Withdrawn**; revised: `<= 0.098 MeV` ($c_1$, $G_{1u}$), `<= 0.297 MeV` ($c_1+c_3$, $G_{1g}$), `<= 0.554 MeV` ($F_2$, $G_{1u}$) | Rest-frame fits **must** include $G_{1g}, G_{2u}$ beyond quadratic $(c_A, c_B)$ |

---

## Reviewer Request 2 — Narrowing the EFT Matching Claim to the Irreducible Tree-Level 3NF Part Only

> *Reviewer request*: "Please narrow the claim of an exact matching of $(c_A, c_B)$ to chiral and pionless EFT. What is derived matches only three-nucleon operators at tree level. $\mathcal{K}_{\mathrm{df},3}$ also receives contributions from iterated two-nucleon interactions, including multiple pion exchange (noted in arXiv:2512.24508), and Commons issue #8481 reports such terms in $c_B$ that are much larger than the three-nucleon terms. Either compute these contributions consistently or state plainly that the matching covers the three-nucleon-force part only and is not the full prediction for $(c_A, c_B)$."

### How this was addressed
- Narrowed the claim explicitly and consistently across **every** section (`Result`, `Claim`, `Which open part`, `Derivation`, `Comparison with known results`) and in `verify.py` output.
- Explicitly stated that our tree-level EFT matching covers **only the irreducible tree-level three-nucleon-force part $\mathcal{K}_{\mathrm{df},3}^{(3\mathrm{NF})}$** ($c_{A,B}^{(3\mathrm{NF})}$), and is **not** the full chiral EFT prediction for the total RFT $\mathcal{K}_{\mathrm{df},3}$ or $(c_A, c_B)$.
- Explicitly cited both `arXiv:2512.24508v2` Sec. 3.4 and accepted Physics Commons issue `#8481`, quoting `#8481`'s key quantitative findings that iterated two-nucleon subtraction residuals generate $c_B^{(2N)} \sim 10^5\text{–}10^9$ and 1-loop $c_A^{(2N)} \sim 10^6$, which dwarf the irreducible 3NF terms by orders of magnitude.
- Framed all full-propagator 3NF shifts in Modules 4–5 transparently as the **irreducible 3NF benchmark contribution** (testing lattice sensitivity to genuine 3N operators above the $2N$-only ladder baseline), while keeping the bare $(c_{1/2^-}, c_{3/2^-})$ FV-to-IV linear map (Module 5d) explicitly model-independent (encoding combined $2N$-iteration + 3NF residuals).

---

## Reviewer Request 3 — Restating Novelty and Crediting `#11266`, `#8586`, and `#8481`

> *Reviewer request*: "Please restate what is new relative to earlier work. The missing $1/L^3$ factor and the PT (time-reversal) explanation of the $F_1 = F_2$ degeneracy are already in the accepted submission #11266 on this problem, opened before yours, so please credit it and present your versions as independent confirmation, including in the title. Please also remove the statement that no earlier submissions exist and the claim of the first integral-equation solution, and cite the concurrent issues #8586 (integral equations and rank-1 $\mathcal{K}_{\mathrm{df},3}$) and #8481 ($c_1$ matching)."

### How this was addressed
1. **Title updated**: Changed from *"Three-neutron quantization-condition analysis: rank-1 K_df,3 couplings and a 1/L^3 normalization correction to a published implementation"* to **"Full Momentum-Dependent Chiral Three-Neutron Forces in Relativistic RFT Integral Equations and Finite-Volume Quantization Conditions, with Independent Confirmation of #11266, #8586, and #8481 (PC-005311)"**.
2. **Removed overclaimed statements**: Deleted the erroneous statement *"Zero earlier submissions exist for PC-005311"* and deleted the claim of the *"First solution of the coupled-channel relativistic three-neutron RFT integral equations"*.
3. **Explicit credit & clear separation of independent confirmations vs. new results** (in `Result`, `Which open part`, `Sources`, and `Comparison with known results`):
   - **Credited `#11266`** (`[PC-5311]`, accepted, opened before `#11801`) for discovering the missing $1/L^3$ factor in `arXiv:2512.24508v2` Eq. (2.2) & Figs. 5–8 and for proving the $F_1 = F_2$ degeneracy via antiunitary $\mathcal{P}\mathcal{T}$ symmetry; presented our Module 2 strictly as **independent confirmation**.
   - **Credited `#8586`** (`[PC-6686]`, accepted) for the first relativistic $3n$ RFT integral-equation solver, independent continuum on-shell unitarity validation, and numerical observation of quadratic rank-1 / $(3c_A+c_B, c_B)$ structure; also replaced the previous discrete algebraic unitarity check with an independent cusp-split continuum on-shell three-body unitarity validation (Module 4b) plus external NR STM benchmark (Module 4a).
   - **Credited `#8481`** (`[PC-6687]`, accepted) for the tree-level irreducible $c_1$ matching, the $p_{\rm rms}/M_\pi = 0.129 / 0.188$ operator truncation breakdown scale, and the discovery of dominant iterated $2N$ subtraction residuals in $(c_A, c_B)$.
4. **Additional citation & v2-numbering cleanup**:
   - Updated all `arXiv:2512.24508` references to the published v2 (JHEP 04 (2026) 135) numbering (`Tables 15–21`, `Eqs. (5.1)–(5.4)`, `Sec. 5.2`, `Sec. 6`, `Figs. 5–8`).
   - Removed uncited/unopened secondary papers (`arXiv:2502.17976`, `arXiv:2003.10730`) from `## Sources` and kept strictly the 9 primary arXiv papers and 4 Physics Commons issues opened and verified in this revision.
