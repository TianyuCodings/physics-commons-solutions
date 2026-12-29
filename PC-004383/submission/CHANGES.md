# Revision Summary for PC-004383 (Issue #11777)

This revision addresses both points raised in the reviewer comment (`pc-intake:revision-1`) on Physics Commons issue #11777, and also incorporates minor primary-source audit fixes identified while re-verifying all cited papers and scripts.

---

## Response to Reviewer Request 1

> **Reviewer Request 1:** *Please add the script that derives the `CW12_UD_TERMS` and `CW12_TB_TERMS` tables from the ancillary files of `arXiv:2604.18516`, naming the files and the combination used and reproducing your stated comparison with the full expressions, because the coefficients are currently typed into `verify.py` and the three-loop result cannot be re-derived from the materials.*

### Changes made
1. **Added standalone derivation script `derive_cw12_from_anc.py` (stdlib + `scipy` only, zero network calls):**
   - Explicitly names and reads the four unmodified three-loop (`N3LO`) ancillary Mathematica files from `https://arxiv.org/src/2604.18516` (`anc/src/result/`):
     - Light-quark `(u,d)` doublet: `deltagW-ud-mu-N3LO.m` (27 KB) and `deltar-ud-mu-N3LO.m` (29 KB)
     - Heavy-quark `(t,b)` doublet: `deltagW-tb-mu-N3LO.m` (83 KB) and `deltar-tb-mu-N3LO.m` (71 KB)
   - Also reads the corresponding `NLO` and `NNLO` files when present to reproduce all `anc/master.nb` outputs (`Out[46..48]`, `Out[52..54]`) to $\le 1.39\times 10^{-17}$ and Tables 2 and 4 of `arXiv:2604.18516`.
   - Explicitly implements the exact combination from `arXiv:2604.18516` Secs. 3.3, 3.5 and `anc/master.nb`:
     $$\mathcal{C}_{W,s}^{(1,2)}(\mu) = \delta c_{W,s}^{(1,2)} - \Delta r_s^{(1,2)} = -\frac{3\alpha}{16\pi s_W^4 z_W}\operatorname{Re}\!\Big[\mathrm{dcW2}_s - (1 - s_W^2)\,\mathrm{dR2}_s\Big] = \frac{\alpha}{4\pi s_W^2}\left(\frac{\alpha_s^{(6)}(\mu)}{\pi}\right)^2 f_s^{(2)}(z_W, L_W, L_\mu)$$
     for each sector $s\in\{\mathrm{ud},\mathrm{tb}\}$ (with $n_f=6$, `alpSb4Pi` $= \alpha_s^{(6)}(\mu)/(4\pi)$, $z_W = m_W^2/m_t^2 = (1-s_W^2)\,\texttt{mZmt}$).
   - Performs the derivation in **exact rational multivariate polynomial arithmetic** (`fractions.Fraction`) over $\mathbb{Q}[i][s_W^2, z_t, L_W, L_Z, L_\mu, \pi, \mathrm{Cl}_2(\pi/3), \sqrt{3}, \ln 2, \mathrm{Li}_4(1/2), \zeta_3, \zeta_5]$, eliminating double-precision cancellation in high-$k$ coefficients (up to $1.61\times 10^{-13}$ improvement at $z_W^{14}$ over the previous floating-point extraction).
   - **Proves the exact untruncated algebraic identity** in $(m_Z^2/m_t^2, s_W^2)$ up to $s_W^{32}$:
     - `ud` sector: 540 untruncated real monomials $\to$ 45 exact `(k, p, q)` terms (`CW12_UD_TERMS`), **0** remaining $\ln(m_Z^2/m_t^2)$ terms, **0** exact remainder monomials.
     - `tb` sector: 1197 untruncated real monomials $\to$ 28 exact `(k, p, q)` terms (`CW12_TB_TERMS`), **0** remaining $\ln(m_Z^2/m_t^2)$ terms, **0** exact remainder monomials.
   - **Reproduces the direct float64 comparison** between the derived 73-term series and verbatim double-precision evaluation of the full 210 KB `.m` files:
     - Across 15 physical benchmark points (PDG24, d'EJ20, `master.nb`; 5 scales $\mu\in\{M_W/2, M_W, M_Z, m_t, 2 m_t\}$ each): max relative difference $1.195\times 10^{-14}$ (`ud`) and $5.610\times 10^{-14}$ (`tb`).
     - Across 25 extended points including varied $M_Z \in \{88, 95\}\text{ GeV}$: max relative difference $1.608\times 10^{-14}$ (`ud`) and $9.878\times 10^{-14}$ (`tb`).
     - Direct $s_W^2$-independence check of $4 s_W^2\mathcal{C}_{W,q}^{(1,2)}$ in the full `.m` files over $M_Z\in[85, 100]\text{ GeV}$: relative spread $4.812\times 10^{-14}$.
2. **Bundled unmodified ancillary files with SHA-256 provenance (`anc_2604_18516/`):**
   - `arXiv:2604.18516` is published under **CC BY 4.0**. We include the 12 unmodified `.m` files (`anc_2604_18516/`, 264 KB total) together with `SHA256SUMS.txt` and `PROVENANCE.md` so both `derive_cw12_from_anc.py` and `verify.py` run completely offline, while both scripts also accept `--anc-dir /path/to/fresh/2604.18516/anc/src/result` for independent verification against a fresh arXiv download.
3. **Removed all hard-coded `2604.18516` numbers from `verify.py`:**
   - Removed the hard-coded `CW12_UD_TERMS` (45 entries), `CW12_TB_TERMS` (28 entries), and typed `r12_MW` constants (`+0.000446846428`, `+0.000446489128`) from `verify.py`.
   - `verify.py` now imports `derive_cw12_from_anc` and derives `CW12_UD_TERMS`, `CW12_TB_TERMS`, and $\Delta r_q^{(1,2)}$ dynamically from the `.m` files on every execution (total runtime: **1.47 s**, exit code 0).

---

## Response to Reviewer Request 2

> **Reviewer Request 2:** *Please either withdraw the residual uncertainty figures (`0.036%`, `0.037%` and `0.009%`) and the statement that the $R_W$ target is met, or derive them by a documented calculation, since `verify.py` obtains them from assigned constants and `arXiv:2609.18607` uses the $\mathcal{O}(\alpha_f^2)$ result only as a proxy for the size of the still missing complete NNLO electroweak corrections.*

### Changes made
1. **Withdrawn figures and claim:**
   - Removed the assigned-constant uncertainty block (`u_ew2_open = 0.036`, `u_mix3_had_open = 0.0064`, `u_ew2_RW_open = 0.005`, `u_a2as_open = 0.003`) from `verify.py`.
   - **Withdrew** the overall residual uncertainty figures **`0.036%` ($\Gamma_W^{\rm lep}$)**, **`0.037%` ($\Gamma_W^{\rm had}$)**, and **`0.009%` ($R_W$)** and **withdrew** the statement that the `<0.01%` 2026 ESPPU target for $R_W$ is met in `SOLUTION.md` (`Result`, `Claim`, `Which open part`, `Verification`, and `Comparison with known results`).
2. **Replaced with strictly calculated sub-sector uncertainty diagnostics and honest overall status vs `arXiv:2609.18607` Table 6:**
   - Explicitly states that `arXiv:2609.18607` (Sec. 2.1.2 & Table 6) uses $\mathcal{O}(\alpha_f^2)$ strictly as a proxy for the still-uncomputed complete NNLO electroweak corrections ($\mathcal{O}(\alpha\alpha_f)$ non-factorizable + $\mathcal{O}(\alpha_{\rm bos}^2)$), and that the non-factorizable 3-loop mixed $\mathcal{O}(\alpha\alpha_s^2)$ ($Q_W^2$ and weak-boson exchange) hadronic diagrams plus non-universal 2-loop EW quark-vs-lepton corrections remain uncomputed.
   - Retains the `arXiv:2609.18607` Table 6 "Current" overall theory uncertainties (`0.1%` for $\Gamma_W^{\rm lep}$, `0.1%` for $\Gamma_W^{\rm had}$, `0.015%` for $R_W$) as **not yet superseded**, and states explicitly that **none of the three 2026 ESPPU conservative targets (`0.013%`, `0.015%`, `<0.01%`) is met yet**.
   - Reports only strictly calculated, non-arbitrary diagnostics computed directly in `verify.py`:
     - Solved oblique $\mathcal{O}(\alpha\alpha_s + \alpha\alpha_s^2)$ scale half-width reduction: $\pm 0.00077\% \to \pm 0.00016\%$ ($\times 4.74$) on $[M_W, m_t]$ and $\pm 0.00221\% \to \pm 0.00040\%$ ($\times 5.53$) on $[M_W/2, 2 m_t]$; 4-loop massless light-quark Adler check $|\mathcal{C}_{W,\rm lq}^{(1,3)}(M_W)| = 0.00108\%$ ($0.0074\text{ MeV}$).
     - Solved closed-fermion $\mathcal{O}(\alpha_f^2\alpha_s)$ OS–$\overline{\rm MS}$ $m_t$ spread reduction at $\mu=m_t$: $0.00232\% \to 0.00016\%$ ($\times 14.4$); CP vs BW proxy split $+0.0856\% = +0.0254\% + 0.0602\%$.
     - Open non-factorizable $\mathcal{O}(\alpha\alpha_s^2)$ hadronic diagnostics: exact RG $\mu$-log $[M_W/2, 2 M_W]$ of Kara's non-oblique $\mathcal{O}(\alpha\alpha_s)$ width $= \pm 0.0056\%$ ($\pm 0.0765\text{ MeV}$), and `2609.18607` QCD prefactor scaling $|\delta_{\rm non\text{-}obl}^{(1,1)}|(\alpha_s/\pi)C_A = 0.0063\%$ ($0.0127\%$ with $2 C_A$).
     - Open $\mathcal{O}(\alpha_s^5)$ pure QCD diagnostics: geometric $|q_4|^2/|q_3| = 0.0041\%$ ($0.0563\text{ MeV}$) and `2609.18607` $|q_4|(\alpha_s/\pi)C_A = 0.0020\%$ ($0.0269\text{ MeV}$).

---

## Additional Primary-Source Audit Fixes (Old vs. New Numbers)

While re-opening and checking every cited primary source, we caught and fixed three minor issues:

1. **Exact 3-loop on-shell top-quark decoupling (`hep-ph/9706430`, Eq. `oms`):**
   - Previous `verify.py` used `c2 = (1/36)*L^2 - (11/24)*L - 11/72` in `decouple_5_to_6` (conflating the $\overline{\rm MS}$ $m_t$ constant $+11/72$ with the on-shell $M_t$ constant $C_2 = -7/24$, using `-11/24` instead of `-19/24` for the $\mathcal{L}_h$ term, and omitting the 3-loop $C_3 a^3$ term despite `SOLUTION.md` calling it "3-loop OS decoupling").
   - Fixed `decouple_5_to_6` to the exact Chetyrkin, Kniehl & Steinhauser (`hep-ph/9706430`, Eq. `oms`) 3-loop OS decoupling formula and added a matching-scale invariance assertion in `verify.py` (reducing matching-scale spread of $\alpha_s^{(6)}(M_W)$ over $\mu_{\rm match}\in[m_t/2, 2 m_t]$ by $18.4\times$: from $2.01\times 10^{-4}$ down to $1.09\times 10^{-5}$).
   - **Numerical impact (PDG24 / ESPPU26, $\mu = M_W$):**

| Quantity | Old (`-11/72`, 2-loop) | New (exact CKS97 3-loop OS) |
|---|---:|---:|
| $\alpha_s^{(6)}(M_W)$ | `0.118927` | `0.118969` |
| $\alpha_s^{(6)}(m_t)$ | `0.107663` | `0.107698` |
| $\mathcal{C}_{W,q}^{(1,1)}(M_W)$ | $+1.6278\times 10^{-4}$ | $+1.6284\times 10^{-4}$ |
| $\mathcal{C}_{W,q}^{(1,2)}(M_W)$ | $+7.4470\times 10^{-6}$ | $+7.4523\times 10^{-6}$ |
| $\mathcal{C}_{W,q}^{(1,1+2)}(M_W)$ | $+1.7022\times 10^{-4}$ ($+0.01702\%$) | $+1.7029\times 10^{-4}$ ($+0.01703\%$) |
| Scale reduction $[M_W/2, 2 m_t]$ | $\times 5.54$ | $\times 5.53$ |
| $\Delta\Gamma_W^{\rm had}$ from $\mathcal{C}_{W,q}^{(1,1)}$ (PDG24 / d'EJ20) | $+0.2218$ / $+0.2221\text{ MeV}$ | $+0.2219$ / $+0.2222\text{ MeV}$ |
| $\Delta\Gamma_W^{\rm had}$ from $\mathcal{C}_{W,q}^{(1,2)}$ (PDG24) | $+0.0101\text{ MeV}$ | $+0.0102\text{ MeV}$ |
| $\mathcal{O}(\alpha_f^2\alpha_s^2)$ (BW / CP, $\alpha(0)$) | $+0.00043\%$ / $+0.00063\%$ | $+0.00044\%$ / $+0.00064\%$ |
| Total BW shifts $(\Delta\Gamma_W^{\rm lep}, \Delta\Gamma_W^{\rm had}, \Delta\Gamma_W^{\rm tot})$ (PDG24) | $+0.3414, +0.7002, +1.0416\text{ MeV}$ | $+0.3414, +0.7003, +1.0418\text{ MeV}$ |
| Total CP shifts $(\Delta\Gamma_W^{\rm lep}, \Delta\Gamma_W^{\rm had}, \Delta\Gamma_W^{\rm tot})$ (PDG24) | $+0.8024, +1.6589, +2.4613\text{ MeV}$ | $+0.8025, +1.6590, +2.4615\text{ MeV}$ |
| Overall residual uncertainty figures ($\Gamma_W^{\rm lep}, \Gamma_W^{\rm had}, R_W$) | `0.036%`, `0.037%`, `0.009%` ("$R_W$ target met") | **Withdrawn** (`2609.18607` Table 6 `0.1%`, `0.1%`, `0.015%` not yet superseded; no ESPPU target met) |

2. **Citation precision fixes in `SOLUTION.md` (`Sources` and `Derivation`):**
   - Corrected Freitas (`arXiv:1401.2447`) reference for $C_{\gamma 2} = -\frac{55}{6} + \frac{20}{3}\zeta_3$ from "Eq. 5.5" to **Appendix A, Eqs. (A.1)–(A.3)**.
   - Added Chetyrkin, Kniehl & Steinhauser (`hep-ph/9706430`, Eq. `oms`) to `Sources` (used directly in `verify.py` and `Derivation`).
   - Removed `arXiv:2309.03994` (Kataev & Molokoedov), which appeared in the previous `Sources` list without being cited in the text.
   - Updated the `CW12` full-vs-compact comparison figures in `SOLUTION.md` from the previous single-point values ($5.4\times 10^{-15}$ / $4.5\times 10^{-14}$) to the exact untruncated rational identity (**0** remainder monomials) plus the full 15-point physical grid ($\le 1.20\times 10^{-14}$ / $\le 5.61\times 10^{-14}$) and 25-point extended $s_W^2$ grid ($\le 1.61\times 10^{-14}$ / $\le 9.88\times 10^{-14}$), reproduced on every run of `derive_cw12_from_anc.py` and `verify.py`.
