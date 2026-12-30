# Summary of Revisions for PC-000012 — Revision Round 2 (Issue #11456)

This document addresses both numbered reviewer requests from GitHub issue #11456 (`2026-12-29T15:25:39Z`, `<!-- pc-intake:revision-2 -->`), documents every change in `SOLUTION.md`, `verify.py`, and the replacement `README.md`, and provides concise, non-truncated drop-in replacement text to synchronize the live GitHub issue #11456 body and pinned commit.

---

## Reviewer Request 1: Synchronize Public-Facing Text (Issue #11456 Body & `PC-000012/README.md`) and Pin New Commit

> *"1. Please bring the public-facing text into line with your revised SOLUTION.md: the issue's 'Which open part' still lists DRG resummability of the NLO secular logarithm among the five open parts it sets out to resolve, its comparison table still claims 'frame inequivalence', and PC-000012/README.md at the pinned commit is still the earlier write-up (the general curved-minisuperspace claim in V(t) coordinates, the 'irreducible' Stokes floor, the 'clock-frame ambiguity' and 'disproves' DRG exponentiation), so update or replace these and pin the new commit."*

### Audit of Stale Public-Facing Items Identified

Inspecting live GitHub issue #11456 (`https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/11456`) and `PC-000012/README.md` at pinned commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` revealed five concrete desynchronizations:

1. **`PC-000012/README.md` at commit `0b95bb44...`:** Still contained the entire initial (v0) write-up, including:
   - general curved-minisuperspace claim in WKB-adapted $V(t)$ coordinates ($\tilde G_{00} = -2V(t), \tilde G_{0i} = 0$) without formal asymptotic status or the $|k\eta|<\sqrt{2}$ failure of $\hat\Omega^2 > 0$;
   - `"operator-valued frame inequivalence"` (Theorem 2 & comparison table);
   - `"Irreducible Stokes Super-Unitary Floor"` (Theorem 3, stopping at $z=7$, without the exact Milne frame or DLMF/Winitzki/Dabrowski–Dunne citations);
   - `"Exact O(\kappa^2) clock-frame ambiguity"` and `"Disproving Naive DRG Exponentiation"` (Theorem 4);
   - `"five specific open parts"` listing both DRG resummability and Mostafazadeh reconciliation as resolved;
   - stale bibliography (`1910.02998` wrong page `126001`, `2302.10832` wrong page `066022`, missing `DLMF §10.17(v)`, `gr-qc/0510001`, `1405.0302`, `hep-th/9506161`, `gr-qc/9604011`, `0912.1608`, `1511.05545`).
2. **Issue #11456 `### Which open part does this address?`:** Still listed `"five specific open parts"` including `"DRG resummability of the NLO secular logarithm"` and `"Quantitative reconciliation ... with Mostafazadeh's exact nonstationary non-unitarity theorem"`, and was truncated mid-word at `superhorizon quantum Gribov prob`.
3. **Issue #11456 `### Earlier submissions this builds on` / Comparison Table:** Still claimed `"All-orders"` without formal asymptotic status, `"operator-valued frame inequivalence"`, Mostafazadeh reconciliation and $\frac{1}{2\pi z}e^{-4z}$ ($z\le 7$) as new, and was truncated mid-formula at `\log(-2k\e`.
4. **Issue #11456 `### Result`:** Was truncated mid-word at `yield a **formal asympto` (omitting Theorems 2–5) and retained the Mostafazadeh reconciliation claim in Theorem 1.
5. **Issue #11456 `### Materials` & `### Sources used`:** Still pinned commit `0b95bb44...` and carried the truncated v0 source list missing the newly added references.

### Changes Made

- **Replaced `PC-000012/README.md`:** Wrote a clean, concise replacement `README.md` fully aligned with Revision 2 `SOLUTION.md` and `verify.py` (zero stale wording; points directly to `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md`).
- **Full stale-word audit of `SOLUTION.md`, `verify.py`, and `README.md`:** Verified zero occurrences of `"irreducible"`, `"frame inequivalence"`, `"clock-frame ambiguity"`, `"disproves"`, or `"DRG resummability"` as a resolved part, and zero claims of resolving Mostafazadeh's theorem.
- **Bibliographic corrections verified directly from arXiv records:** Fixed `2302.10832` (`Phys. Rev. D 107, L061901 (2023)`, was `066022`), `2407.01727` (`J. Phys.: Conf. Ser. 2883, 012008 (2024)`), `2408.08953` (`Phys. Rev. D 110, 126023 (2024)`, was `2025`), and confirmed `1910.02998` (`Phys. Rev. D 101, 086001 (2020)`).
- **Drop-in Issue #11456 sync instructions:** Complete, concise, non-truncated replacement sections for `### Which open part does this address?`, `### Earlier submissions this builds on` (with updated comparison table), `### Result`, `### Materials`, and `### Sources used` are provided at the end of this file so the repository maintainer can replace `PC-000012/README.md` + `submission/*`, commit & push, update all five sections of issue #11456, and pin the new commit hash before posting `/recheck`.

---

## Reviewer Request 2: Credit Known Optimal-Truncation Literature in Theorem 3, Restrict Novelty Claim to Basis-Dependent Prefactors, and Do Not List Mostafazadeh Reconciliation as Resolved

> *"2. Please present the leading optimal-truncation behaviour in Theorem 3 as known and cite it (the squared Hankel remainder of order exp(-4z)/(2 pi z) follows from DLMF section 10.17(v), optimal truncation of the WKB series is treated in arXiv:gr-qc/0510001, and superadiabatic bases, including in de Sitter, in arXiv:1405.0302), claim as new at most your basis-dependent prefactor computations, and do not list the reconciliation with Mostafazadeh's theorem as resolved on the strength of this floor."*

### Changes Made

1. **Directly opened and cited all three required Theorem 3 references (`SOLUTION.md` `## Result`, `## Which open part`, `## Derivation` Sec. 3, `## Verification`, `## Sources`, `## Comparison with known results`, and `verify.py` Sec. 2):**
   - **DLMF §10.17(v) & §2.11(iii)** (<https://dlmf.nist.gov/10.17#v>, <https://dlmf.nist.gov/2.11#iii>): Explicitly derived and presented as **known** that DLMF Eqs. (10.17.13), (10.17.16)–(10.17.18) with rescaled terminant $G_p(w) = e^w F_p(w)$ and DLMF Eq. (2.11.13) give $|R_\ell^-(\nu, z)|^2 \sim \cos^2(\nu\pi)\,\frac{1}{2\pi z}e^{-4z}$ for $|\ell - 2z|$ bounded ($C_{\rm Hankel} = 1$ for de Sitter $\nu = 0$, vanishing identically at $\nu = 1/2$).
   - **S. Winitzki (2005)**, *Phys. Rev. D* **72**, 104011 (`arXiv:gr-qc/0510001`): Explicitly cited as **known** for the generic divergence and Bremmer-series optimal truncation of the WKB series at $n_{\max} = \min_{t_i}|\int_{t_0}^{t_i}\omega(t)\,dt|$ with exponentially small error $\sim n_{\max}^{-1/2}e^{-2n_{\max}}$ (Sec. IV).
   - **R. Dabrowski and G. V. Dunne (2014)**, *Phys. Rev. D* **90**, 025021 (`arXiv:1405.0302`): Explicitly cited as **known** for superadiabatic bases ($W^{(j)}$ with $V = -\dot W^{(j)}/W^{(j)}$ truncated at optimal order $j_{\rm opt} \approx \mathrm{Int}[\frac{1}{2}(|F^{(0)}|-1)]$), including in 3d and 4d de Sitter space (Secs. III & V), and Berry's smooth Stokes transition.

2. **Added direct 120-digit benchmark of the known WKB / Dabrowski–Dunne superadiabatic basis in `verify.py` (`[2B-ii]`) and restricted Theorem 3's novelty claim strictly to basis-dependent $\sigma_3$-FW prefactors:**
   - **Old statement (Theorem 3):** Presented the optimal-truncation scaling $\frac{1}{2\pi z}e^{-4z}$ and Gevrey-1 divergence on de Sitter $H_0^{(2)}(z)$ without citing DLMF §10.17(v), `gr-qc/0510001`, or `1405.0302`.
   - **New statement & verification (`verify.py` `[2B-i]`, `[2B-ii]`, `[2C]`, `[2D]`):**
     - Verified both known unit-prefactor benchmarks in 120-digit arithmetic up to $z = 25$: DLMF §10.17(v) Hankel remainder ($C_{\rm Hankel} = 0.999963$ at discrete minimum $\ell_{\rm opt}=2z+1$ [$k_{\max}=2z$], $1.000028$ at $\ell=2z$, exact $1$) and the Liouville-covariant $z^{-2}$-ordered WKB / Dabrowski–Dunne superadiabatic basis ($W^{(j)}(z)$, $V = -\dot W^{(j)}/W^{(j)}$, $j_{\rm opt} = z - 1$, $|\beta_{j_{\rm opt}}^{\rm WKB}|^2/(\frac{1}{2\pi z}e^{-4z}) = 0.863712 \to 0.981537$, Richardson $C_{\rm WKB} = 0.999891 \to 1$).
     - Explicitly claimed as **new at most** our 120-digit **basis- and clock-dependent $O(1)$ prefactor computations** for iterative $\sigma_3$-FW bases ($\mathbf{W}_{[k]} = e^{\mathbf{K}_1}\cdots e^{\mathbf{K}_k}$): $C_{\rm FW}^{(a)} \approx 1.04155$ in scale-factor time $a$ ($k_{\rm opt} = 2z$, crossing $1.000$ at $z=15$: `1.00140`, $+4.2\%$ above $C_{\rm Hankel} = C_{\rm WKB} = 1$) vs. $C_{\rm FW}^{(z)} \approx 0.36689$ in Hamilton–Jacobi time $z$ ($k_{\rm opt} = 2z - 1$, $2.73\times$ below $C_{\rm WKB} = 1$ and $2.84\times$ below $C_{\rm FW}^{(a)}$), together with $\nu \in \{0, 1/6, 1/4, 1/2\}$ ratios at $z = 6$ (`0.34667, 0.29164, 0.22293, 0.00000` vs. DLMF $\cos^2(\pi\nu) = 1, 0.75, 0.50, 0$).

3. **Removed reconciliation with Mostafazadeh's theorem (`gr-qc/0306003`) from the resolved list across all sections:**
   - **Old statement:** Listed *"Quantitative reconciliation of perturbative Faddeev–Popov unitarity with Mostafazadeh's exact nonstationary non-unitarity theorem (`gr-qc/0306003`)"* as resolved open part #2 in `## Which open part`, claimed reconciliation in `## Result` Theorem 1 and `## Derivation` Sec. 1, headed Row 2 of the comparison table with *"Reconciliation with Mostafazadeh non-unitarity"*, and labeled `verify.py` `[1E]` as *"Mostafazadeh reconciliation"*.
   - **New statement:**
     - **Removed** Mostafazadeh reconciliation from `## Which open part` (now listing **3** resolved/advanced open parts instead of 4 or 5).
     - Added **non-perturbative reconciliation with Mostafazadeh's exact nonstationary non-unitarity theorem (`gr-qc/0306003`, Sec. 5.2)** explicitly to **"Explicit scope boundary (what remains open and is NOT claimed solved here)"** (item (b)), clarifying that Mostafazadeh proves exact non-unitarity of $t$-translations under any time-independent positive-definite inner product on the full solution space $\mathcal{H}$ and requires the non-local propagator $U(t,t_0)$ for $\eta(t)$ without fixing a unique physical Hamiltonian—a non-perturbative problem NOT resolved by either our finite-order $s$-dependent metric $\widehat{|\Delta|}_N(s)$ or the known optimal-truncation behaviour of local adiabatic bases.
     - Updated `## Result` (Theorems 1 & 3), `## Derivation` (Secs. 1 & 3), `## Comparison with known results` (Row 2), `README.md`, and `verify.py` (`[1E]`) accordingly.

---

## Verification of Revised Suite

Additional adversarial polish fixes included in this revision: corrected the sign of the intermediate operator expansion $\hat U_2^\dagger \hat v_k^2 \hat U_2 = \hat v_k^2 + \frac{3}{2}\kappa^2 H_0^4\eta^7\{\hat v_k,\hat\pi_k\}_+ + O(\kappa^3)$ in `SOLUTION.md` Theorem 4 (matching the subsequent Bunch–Davies expectation shift and locked by a new operator assertion in `verify.py` `[3B]`), sharpened the DLMF (10.17.13) indexing in `[2B-i]` to report both $\ell_{\rm opt}=2z+1$ ($k_{\max}=2z$) and $\ell=2z$, cited all 30 bibliography entries in `SOLUTION.md`, and trimmed all GitHub Issue #11456 drop-in blocks strictly below their 1,500 / 2,500 / 3,500-character limits.

Ran clean isolated execution with warnings promoted to errors:
```bash
python3 -W error -I submission/verify.py
```
Result: `ALL ASSERTIONS PASSED SUCCESSFULLY in 21.20 s.` (exit code `0`, zero warnings, zero network).

---

## Drop-In Replacement Blocks for GitHub Issue #11456 Synchronization

To complete Reviewer Request 1 when pushing the new commit:
1. Replace `PC-000012/README.md` with the revised `README.md`, and update `PC-000012/submission/{SOLUTION.md,verify.py,CHANGES.md}` + `verify_output.txt`.
2. Commit and push to `TianyuCodings/physics-commons-solutions`, obtaining `<NEW_COMMIT_SHA>`.
3. Replace the corresponding sections of GitHub issue #11456 with the concise, non-truncated blocks below (strictly within the 1,500 / 2,500 / 3,500-char limits), pinning `<NEW_COMMIT_SHA>`, and comment `/recheck`.

### Drop-in `### Which open part does this address?`

> PC-000012 asks how the timeless Wheeler–DeWitt equation $\hat{H}\Psi = 0$ yields observable change, conserved positive-definite probabilities, and unitary (plus post-Schrödinger) evolution. Three open parts are resolved or advanced:
>
> 1. **Curved minisuperspace $V(Q)$, linear FP unitarity beyond NLO, & $\sigma_3$-FW prefactors (Theorems 1–3):** Exact block-diagonal reduction for arbitrary $V(Q)>0$ in action time $s=-W_0(Q)$ (identifying the Schwarz obstruction $\partial_i V=0$ of `2205.09147`); formal all-orders $\sigma_3$-FW + fixed-order Duhamel bounds; closed-form non-commuting NNLO Hamiltonians, measure, & $\hat U_2$; 120-digit $\sigma_3$-FW prefactors vs. known DLMF §10.17(v), `gr-qc/0510001`, & `1405.0302` asymptotics.
> 2. **NNLO ($O(\kappa^2)$) de Sitter Mukhanov–Sasaki (`2011.06426`, `2610.28732`) (Theorem 4):** Unitary NNLO Hamiltonians & ODEs; covariant equivalence vs. bare-$\hat v_k^2$ shift; exact $C_2=\frac{20}{3}$ & $C_1$ (ruling out simple exponentiation only); $|\eta|^5$ cutoff; $|k\eta|<\sqrt{2}$ failure of $\hat\Omega^2>0$; frozen $P_{\rm Gribov}(k)$.
> 3. **Audit & WDW thresholds for Barontini's 2026 cold-atom platform (`1h9j-df4k`, `2509.07745v3`) (Theorem 5).**
>
> **NOT claimed solved (open):** $3+1$D superspace; Mostafazadeh's exact nonstationary non-unitarity theorem (`gr-qc/0306003`); general DRG resummability ($O(\kappa^3)+$); analytic $C_{\rm FW}^{(a,z)}$; multi-mode UV/cubic vertices; global Gribov dynamics.

### Drop-in `### Earlier submissions this builds on`

> Builds on earlier rounds of #11456 (only other PC-12 issue is closed metadata fix #6813).
>
> | Open Question | Best Published Result | New Result Proved & Verified Here |
> |---|---|---|
> | **Curved $V(Q)$ & FP unitarity (>NLO)** | `2205.09147`: NLO FP unitarity ($\partial_i V=0$); `2610.40791`: $\tilde G_{0i}\neq 0$, BO nonlinearity; `1802.01422`: nonlinear NLO unitarity. | Block-diagonal reduction for arbitrary $V(s,x)>0$ ($s=-W_0$); formal all-orders $\sigma_3$-FW + fixed-order Duhamel bound; closed-form NNLO $\widehat{|\Delta|}_2$, $\hat H_{\rm eff}^{\rm FW/polar}$, $\hat U_2$ in $s,t$-time (2D curved PDE to $O(M^{-3})$); BO defect $\cdot M\to 0.00170$ vs. FP $1.43\times 10^{-16}$. |
> | **Optimal-truncation remainders vs. `gr-qc/0306003`** | **Known:** DLMF §10.17(v) $|R_\ell^-(\nu,z)|^2\sim\cos^2(\nu\pi)\frac{e^{-4z}}{2\pi z}$ ($C_{\rm Hankel}=1$); `gr-qc/0510001` WKB truncation; `1405.0302` superadiabatic bases (de Sitter); `gr-qc/0306003` nonstationary non-unitarity. | **New at most:** 120-digit $\sigma_3$-FW prefactors ($z\le 25$, $10^{-46}$) on $H_0^{(2)}(z)$: $C_{\rm FW}^{(a)}\approx 1.042$ ($k_{\rm opt}=2z$, crosses $1$ at $z=15$) vs. $C_{\rm FW}^{(z)}\approx 0.367$ ($k_{\rm opt}=2z-1$), vs. $C_{\rm Hankel}=C_{\rm WKB}=1$ & Milne frame ($\psi_-^{\rm exact}\equiv 0$), plus $\nu$-ratios ($z=6$). Mostafazadeh **not** resolved. |
> | **De Sitter Mukhanov–Sasaki (`2011.06426`)** | NLO $\delta_k^{(1)}$; NNLO, DRG resummability, & $\hat\mu$ positivity open. | Unitary NNLO Hamiltonians ($\pm\frac{\kappa^2 H_0^4\eta^5}{4}\{\hat v_k,\hat\pi_k\}_+$); covariant equivalence ($\Delta=0$) vs. bare-$\hat v_k^2$ shift $-\frac{3\kappa^2 H_0^4\eta^6}{1+k^2\eta^2}$; exact $C_2=\frac{20}{3}$, $C_1=-\frac{89}{3}+\frac{40}{3}\gamma_E+\frac{16}{3}\log 2$ (rules out simple exp only; DRG open); $\hat\Omega^2>0$ fails ($|k\eta|<\sqrt{2}$); $|\eta|^5$ cutoff & $P_{\rm Gribov}(k)$. |
> | **Barontini BEC (PRR 8, L022047 (2026))** | Entropic $\tau$ & Eq. (6), claiming unitarity only if $\partial_\tau\Lambda=0$; prints $\alpha\simeq 5\times 10^8\,\text{m}^{-1}\text{kg}$. | Eq. (4) elliptic ($E_{\min}=12497.41\,\hbar\omega_x>0$); Eq. (6) strictly unitary ($\forall\,\partial_\tau\Lambda$); $\alpha_{\rm phys}=7.216\times 10^{-17}\,\text{kg\,m}^{-1}$ ($1/m_{\rm Rb}$); NLO coeffs ($-\frac{1}{2},+1,-\frac{21}{32},+\frac{27}{32}$); 5% $N_{\rm crit}=57.9\text{–}463.1$ (NLO), $1.76\text{–}14.10$ (FV); run $\epsilon_{\rm NLO}\le 1.21\times 10^{-4}$. |

### Drop-in `### Result`

> Five verified results (full derivations in `submission/SOLUTION.md`; reproduced in ~21 s by `submission/verify.py`):
>
> 1. **Theorem 1 (Curved minisuperspace $V(Q)$ & formal all-orders $\sigma_3$-FW):** Exact block-diagonal reduction for arbitrary $V(Q)>0$ in action time $s=-W_0(Q)$ ($\tilde G_{ss}=-1/(2V), \tilde G_{si}=0$, $[\hbar^2\partial_s^2+M^2 I+2M(\hat h_0+M^{-1}\hat h_1)]\Phi=0$); Schwarz obstruction $\partial_i V=0$ for proper-time coordinates; formal all-orders $\sigma_3$-FW recursion + fixed-order Duhamel bound $\Delta N_+\le\tilde C_N M^{-2N-2}$ on bounded gap-separated families; failure of $\hat\Omega^2>0$ on $L^2(\mathbb{R})$ for de Sitter perturbations when $|k\eta|<\sqrt{2}$; BO $O(M^{-1})$ superposition defect quantified. Consistent with—not resolving—Mostafazadeh (`gr-qc/0306003`).
> 2. **Theorem 2 (Closed-form non-commuting NNLO):** Closed-form $O(M^{-2})$ $\widehat{|\Delta|}_2$, $\hat H_{\rm eff}^{\rm FW}$, $\hat H_{\rm eff}^{\rm polar}$, and unitary $\hat U_2$ in action time $s$ (arbitrary $V(s,x)>0$, 2D curved WDW PDE verified to $O(M^{-3})$) and proper time $t$ ($2V\hat H_{{\rm eff},s}^{\rm polar}\equiv\hat H_{\rm eff}^{\rm polar}(t)$ to $1.29\times 10^{-16}$), with opposite-sign $\pm\frac{i\hbar}{8M^2}[\hat h_0,\partial_s\hat h_0]$ (resp. $\pm\frac{i\hbar}{32M^2V^2}[\hat H_m,\dot{\hat H}_m]$). Covariantly transformed observables agree identically; bare operators define distinct NNLO quantizations.
> 3. **Theorem 3 (Basis-dependent $\sigma_3$-FW prefactors vs. known optimal-truncation asymptotics):** Presenting $|R_\ell^-(\nu,z)|^2\sim\cos^2(\nu\pi)\frac{e^{-4z}}{2\pi z}$ (DLMF §10.17(v)), optimal WKB truncation (`gr-qc/0510001`), and superadiabatic bases incl. de Sitter (`1405.0302`) as **known** (verifying $C_{\rm Hankel}=C_{\rm WKB}=1$ and exact Milne frame $\psi_-^{\rm exact}\equiv 0$), we claim as new at most our 120-digit $\sigma_3$-FW prefactors ($z\le 25$): $C_{\rm FW}^{(a)}\approx 1.0416$ ($k_{\rm opt}=2z$, crossing $1$ at $z=15$) vs. $C_{\rm FW}^{(z)}\approx 0.3669$ ($k_{\rm opt}=2z-1$, $2.84\times$ smaller) and $\nu\in\{0,1/6,1/4,1/2\}$ ratios at $z=6$. Does not resolve Mostafazadeh (`gr-qc/0306003`).
> 4. **Theorem 4 (NNLO de Sitter Mukhanov–Sasaki):** Unitary NNLO Hamiltonians (squeezing $\pm\frac{\kappa^2 H_0^4\eta^5}{4}\{\hat v_k,\hat\pi_k\}_+$); covariant unitary equivalence ($\le 5.6\times 10^{-16}$) vs. bare-$\hat v_k^2$ shift $-\frac{3\kappa^2 H_0^4\eta^6}{1+k^2\eta^2}$ ($\propto a^{-6}$); exact symbolic $C_2=\frac{20}{3}$, $C_1=-\frac{89}{3}+\frac{40}{3}\gamma_E+\frac{16}{3}\log 2$ (rules out simple exponentiation only; general DRG open); $|\eta|^5$ cutoff; failure of $\hat\Omega^2>0$ for $|k\eta|<\sqrt{2}$; frozen $P_{\rm Gribov}(k)=\operatorname{erfc}(\sqrt{(k/k_\star)^3/(2\kappa H_0^2)})$.
> 5. **Theorem 5 (Barontini PRR 8, L022047 (2026) audit):** Elliptic Eq. (4) ($E_{\min}=12497.41\,\hbar\omega_x>0$); strict unitarity of Eq. (6) for all $\partial_\tau\Lambda\neq 0$; $\alpha_{\rm phys}=7.216\times 10^{-17}\,\text{kg\,m}^{-1}$ ($6.929\times 10^{24}\times$ below printed $5\times 10^8$); hyperbolic-WDW NLO coeffs ($-\frac{1}{2},+1,-\frac{21}{32},+\frac{27}{32}$); 5% thresholds $N_{\rm crit}=57.9\text{–}463.1$ (NLO) and $1.76\text{–}14.10$ (FV mixing); run has $\epsilon_{\rm NLO}\le 1.21\times 10^{-4}$.

### Drop-in `### Materials`

> `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_COMMIT_SHA>/PC-000012`

### Drop-in `### Sources used`

> Sync verbatim with the 30 opened & verified sources in `submission/SOLUTION.md` `## Sources` (notably adding **NIST DLMF §10.17(v) & §2.11(iii)**, **Winitzki `gr-qc/0510001`**, **Dabrowski & Dunne `1405.0302`**, `hep-th/9506161`, `gr-qc/9604011`, `0912.1608`, `1511.05545`, and fixing `1910.02998` PRD 101 086001, `2302.10832` PRD 107 L061901, `2407.01727` JPCS 2883 012008, `2408.08953` PRD 110 126023, and Barontini PRR 8 L022047).
