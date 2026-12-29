# Point-by-Point Revision Summary for PC-000187 (Issue #11520)

This document summarizes every change made to `/workspace/submission/PC-000187/SOLUTION.md` and `/workspace/submission/PC-000187/verify.py` in response to the three revision points raised on GitHub issue `#11520` (`2026-12-28`).

---

## Reviewer Point 1 — Restate Novelty Claims Relative to Published Work

> *"Please restate the novelty claims relative to published work: your |Vud| = 0.97418(48) differs by only 0.00002 from the 2D fit 0.97420 with the same total uncertainty in arXiv:2611.18843 Eq. (56), the strange right-handed coupling of about -4.6e-3 already follows from arXiv:2208.11707 Eq. (11) (epsilon_R plus Delta epsilon_R), and the |Vud| of your joint fit, 0.97393(40), is essentially your neutron-only value 0.97396(41), so its contact couplings amount to fixing |Vud| from neutron decay."*

### Changes Made
1. **Downgraded `## Claim`**: Changed from `improvement of the published record` to **`partial result`**, and reframed `## Result`, `## Which open part`, and `## Comparison with known results` around what is genuinely new (reproducible 2026 covariance sensitivity audit, exact SVD/CVC collinearity diagnostics, Xayavong 2025 `2C` sign-flip, complete Wu *et al.* Zenodo refit and $^{14}\text{O}$ attribution, Schur-complement $\rho_{\rm lat}$ decomposition) versus what reproduces or updates published work.
2. **Explicit credit to Novario *et al.* (`arXiv:2611.18843` Eq. (56))**:
   - Explicitly stated in `## Result` (item 1 & summary table), `## Derivation` (§1), `## Comparison with known results`, and `verify.py` Section 2(b) that our dispersive `EFT 2D` value $|V_{ud}| = 0.97418(48)$ reproduces and differs by only **$-0.00002$** (`-2.2 × 10^-5`) with the exact same total uncertainty (`48 × 10^-5`) from Novario *et al.*'s published Eq. (56) `0.97420(48)`, confirming that the December 2026 $Z^0\mathcal{O}(\alpha^2)$ QED shift (`2612.02397`) is negligible compared to nuclear uncertainties (while switching to lattice NLL$_s$ $g_V$ adds `+7.2 × 10^-5`, or `+5.0 × 10^-5` relative to Eq. (56), giving `0.97425(47)`).
3. **Explicit credit to Cirigliano *et al.* (`arXiv:2208.11707` Eq. (11))**:
   - Explicitly acknowledged in `## Result` (item 5), `## Derivation` (§5), `## Comparison with known results`, and `verify.py` Section 5(b) that the strange right-handed coupling $\epsilon_R^{(s)} \simeq -4.6\times 10^{-3}$ **already follows directly from `2208.11707` Eq. (11)** ($\epsilon_R + \Delta\epsilon_R = -0.69(27)\times 10^{-3} - 3.9(1.6)\times 10^{-3} = -4.59\times 10^{-3}$).
   - Narrowed the 2026 observation accurately: under 2026 $|V_{ud}|$ benchmarks, the *non-strange* coupling $\epsilon_R^d$ moves closer to zero ($-6.0(6.1)\times 10^{-4}$ for Novario conservative $0.9739(6)$, $-3.2(4.9)\times 10^{-4}$ for `EFT 2D`, $-5.7(4.0)\times 10^{-4}$ for Joint `2C`+best $n$ [disp]), which shifts 1-parameter AIC preference away from flavor-universal $\epsilon_L^{\rm eff}/\epsilon_R$ toward strange-only $\epsilon_R^{(s)}$ under `FLAG Nf=2+1+1` (while remaining statistically mild under `FLAG Nf=2+1`).
4. **Explicit Fisher-weight diagnosis of the Joint `2C` + Neutron Fit**:
   - Removed claims that the joint fit independently determines a tighter $|V_{ud}|$ than neutron decay.
   - Added exact Fisher-information weights in `verify.py` Section 4(b) and reported them prominently in `## Result` (item 3), `## Derivation` (§4), and `## Comparison with known results`: neutron decay carries **$91.1\%$ (`EM`) / $95.0\%$ (`SAT`) ($93.1\%$ average)** of the $|V_{ud}|$ precision in the best-$n$ joint fit ($0.97393(40)$ vs. neutron-only $0.97396(41)$; $73.9\%$ in the PDG 2026 $n$ fit). Stated plainly that the joint fit fixes $|V_{ud}|$ from neutron decay along the collinear valley $v_3$ in order to read off $g_V$-independent, $\Delta_R^V$-canceling empirical constraints on $(\tilde g_{Vp}^{NN}, \tilde g_{Vn}^{NN})$ directly from superallowed data without a theoretical prior.

---

## Reviewer Point 2 — Revise Bottom-Line Conclusion to Match `verify.py` Output

> *"Please revise the bottom-line conclusion to match your own verify_output.txt: the robust 2.6 to 3.6 sigma meson discrepancy leaves out your FLAG Nf=2+1 case (1.8 sigma at rho=0, 1.6 to 2.3 sigma for rho from -0.5 to 0.5), and your joint fit still gives a 2.0 sigma deficit for |Vud| with Kl3 (dispersive case), so state how the conclusion depends on these choices and show the more conservative published |Vud| = 0.9739(6) next to it."*

### Changes Made
1. **Prominent inclusion of `FLAG 2024 Nf=2+1` everywhere**:
   - Added `FLAG 2024 (Nf=2+1)` prominently alongside `FLAG 2024 (Nf=2+1+1)` (lat-IB and ChPT-IB) and `PDG 2026 §67` in `## Result` (item 4 tables, item 5, and Bottom-Line Answer), `## Derivation` (§5), `## Comparison with known results`, and expanded `verify.py` Sections 5(b), 5(c), and 5(d) to compute full $\Delta_{\rm CKM}^{(1,2,3)}$, $(\epsilon_R^d, \epsilon_R^s, \Delta\epsilon_R)$, and 1-parameter LEFT/SMEFT model selection for **`FLAG 2024 (Nf=2+1)`** as well as `FLAG 2024 (Nf=2+1+1)`.
   - Explicitly stated that while `FLAG/PDG Nf=2+1+1` gives a $2.6\text{--}3.6\sigma$ pure-meson floor for $\rho_{\rm lat}\in[0,+0.5]$ ($2.27\text{--}3.58\sigma$ for $\rho_{\rm lat}\in[-0.5,+0.5]$), **`FLAG 2024 Nf=2+1` gives only $1.83\sigma$ at $\rho_{\rm lat}=0$ ($p=0.0672$) and $1.57\text{--}2.30\sigma$ for $\rho_{\rm lat}\in[-0.5,+0.5]$**, with global SM $p = 0.099\text{--}0.187$ at $\rho_{\rm lat}=0$ and no strong AIC preference for any 1-parameter BSM operator ($|\Delta\text{AIC}| \le 1.35$).
2. **Explicit disclosure of the $2.0\sigma$ dispersive joint-fit deficit with $K_{\ell 3}$**:
   - Added `Joint 2C+best n [disp]` ($0.97393(40)$) directly into `verify.py` Sections 5(a), 5(c), and 5(d) (previously only `[lat]` was shown in 5(a)/(c)/(d)!).
   - Prominently reported in `## Result` (table + Bottom-Line Answer) and `## Comparison with known results` that `Joint 2C+best n [disp]` still yields a **$2.0\sigma$ deficit** with $K_{\ell 3}$ ($N_f=2+1+1$: $\Delta_{\rm CKM}^{(1)} = -1.58(81)\times 10^{-3}$; $1.8\sigma$ for lattice $g_V$, $1.6\sigma$ for $N_f=2+1$).
3. **Side-by-side display of Novario *et al.*'s conservative published $|V_{ud}| = 0.9739(6)$**:
   - Displayed **Novario *et al.* `2611.18843` Eq. (57) / `2611.18830` Eq. (8) ($0.9739(6)$)** side-by-side with `0.97420(48)`, `0.97418(48)`, `0.97425(47)`, and `0.97393(40)` in every headline table, Schur-complement table (`verify.py` Section 5(a)), unitarity-invariant table (Section 5(b)), 1-parameter LEFT/SMEFT comparison (Section 5(c)), and $|V_{us}|$-channel summary (Section 5(d)).
   - Rewrote the **Bottom-Line Answer** so it no longer asserts an unconditional "robust $2.6\text{--}3.6\sigma$ discrepancy", instead stating explicitly how every conclusion depends on $N_f=2+1+1$ vs. $N_f=2+1$, $\rho_{\rm lat}$, and $|V_{ud}|$ choice.

---

## Reviewer Point 3 — Wu *et al.* Refit with All 6 Corrections & Exact Equation References

> *"Please either refit the Wu et al. data with all your corrections and report the resulting |Vud|, or drop the claim that the discrepancy with Novario et al. is resolved: the script never does this refit, its sum omits your sixth correction, and for 26mAl the five summed terms raise |Vud| by only about 0.0004 against a difference of about 0.0011; please also correct the references (Wu's matching formula is Eq. (S23), not (S18); the 1/gV factor is in Eq. (S21), not (S16); Novario's 2D average is Eq. (56), not Eq. 68)."*

### Changes Made
1. **Dropped the false "discrepancy resolved" claim & performed the complete Zenodo-data refit**:
   - Downloaded Wu *et al.*'s official Zenodo dataset (`doi:10.5281/zenodo.24856624`, `superallowed_decay_data.xlsx`), embedded all 11 global-fit transitions directly in `verify.py` (zero network calls), and reproduced Wu *et al.*'s published fits to 6–7 digits (`1.8/2.0 (EM)`: $0.973054(80)$, $\chi^2=5.764/8$; $\Delta\text{NNLO}_{\rm GO}(394)$: $0.973498(92)$, $\chi^2=7.653/8$).
   - **Included the previously omitted 6th correction ($L_0^{\rm sub}$)** by integrating Wilkinson's positron $b_{1,-1}, b_{1,0}, b_{1,1}, b_{2,0}$ fit terms (Hayen *et al.* RMP 2018 Table II; Novario App. B.3) over the Fermi-weighted $\beta^+$ spectrum, plus the single-nucleon $g_V$ running shift, reproducing the exact $\overline{P}_{\rm Novario}/\overline{P}_{\rm Wu} - 1$ ratio across all 8 overlapping nuclei to $0.01\text{--}0.08\times 10^{-3}$ ($\langle\Delta L_0^{\rm sub}\rangle = +0.595\times 10^{-3}$ at $^{26m}\text{Al}$, $+3.402\times 10^{-3}$ at $^{54}\text{Co}$, $+6.842\times 10^{-3}$ at $^{74}\text{Rb}$).
   - Reported explicitly that on $^{26m}\text{Al}$, including all 6 corrections gives a net rate shift of only **$-0.247\times 10^{-3}$** (`EM` 3b, $\Delta|V_{ud}| = +0.00012$) or **$-0.488\times 10^{-3}$** (adopted 3b, $\Delta|V_{ud}| = +0.00024$) — *smaller* than the previous 5-term sum's $+0.00040$ because positive $L_0^{\rm sub}$ partially cancels negative 3-body Fermi corrections.
   - Executed the full refits of Wu *et al.* with all 6 corrections in `verify.py` Section 3(c) (`11`-nuc, `10`-nuc without $^{10}$C, `8`-overlap, `7`-overlap; `2A`/`2C`/`2D`/`0C`; both `1.8/2.0 (EM)` and $\Delta\text{NNLO}_{\rm GO}(394)$) and compared apples-to-apples against **Novario *et al.* (`1.8/2.0 (EM)` and `NNLO_sat`) refitted on the identical 8- and 7-transition subsets** in Section 3(d):
     - Adding all 6 corrections slashes $\chi^2/\text{dof}$ ($5.76/8 \to 1.49/8$ for `EM`; $7.65/8 \to 1.16/8$ for $\Delta\text{NNLO}_{\rm GO}$), **but lowers unconstrained $|V_{ud}|$** (`0.97305(80) -> 0.97250(123)` [`EM` 3b] / `0.97171(122)` [Ad 3b]) and gives only `0.97338(59)` under a $\sigma=1$ prior (`2D`). Thus the 6 EFT corrections alone do **not** close the `0.00115` gap!
     - On the **identical 8- and 7-transition overlap with a common `2D` prior**, Wu + 6 corr (`0.97343(59)` [8-ov], `0.97366(65)`–`0.97374(65)` [7-ov]) agrees with Novario `1.8/2.0 (EM)` (`0.97345(60)` [8-ov], `0.97376(64)` [7-ov]) to **$\le 0.00010$**.
     - The remaining **`+0.00055`–`+0.00058`** gap to Novario's full `2D` (`0.97431(47)` `EM` / `0.97420(48)` Eq. (56)) is driven predominantly by **Novario's inclusion of $^{14}\text{O}$**, which Wu *et al.* did not include (adding $^{14}\text{O}$ alone to Novario's 7-overlap raises `2D EM` by $+5.80\times 10^{-4}$ to $0.97434(48)$ and `2D SAT` by $+2.28\times 10^{-4}$ to $0.97411(41)$, average $+4.04\times 10^{-4}$), compounded by unconstrained (`2A`) vs. prior (`2D`) fitting and $^{10}\text{C}$ exclusion.
2. **Corrected ALL equation, table, and appendix references across `SOLUTION.md` and `verify.py`** (verified directly against downloaded PDFs and arXiv LaTeX sources):
   | Paper | Previous (incorrect) citation | Corrected (verified) citation |
   |---|---|---|
   | Wu *et al.* (`2612.03502v2`) matching formula | Eq. (S18) | **Eq. (S23)** |
   | Wu *et al.* (`2612.03502v2`) $1/g_V$ factor in $C_E$ | Eq. (S16) | **Eq. (S21)** |
   | Wu *et al.* (`2612.03502v2`) $\delta_{\rm NS}^{(0)}, \overline{\delta_{\rm NS}^E}$ | Eqs. (4)–(5) | **Eqs. (3)–(4)** |
   | Novario *et al.* (`2611.18843v1`) `2D` EM/SAT average | Eq. (68) | **Eq. (56)** |
   | Novario *et al.* (`2611.18843v1`) conservative $0.9739(6)$ | *(omitted from headline)* | **Eq. (57)** (and `2611.18830` **Eq. (8)**) |
   | Novario *et al.* (`2611.18843v1`) EFT master rate | Eq. (1) | **Eq. (2)** |
   | Novario *et al.* (`2611.18843v1`) $C_{\rm eff}, c_W, C_\delta, C_\delta^{\rm 3b}$ | Eqs. (11)–(16) | **Eqs. (6)–(9)** |
   | Novario *et al.* (`2611.18843v1`) $\delta_{\rm NS}^{(0)}$ & RG running | Eq. (20), Eqs. (17)–(19) | **Eqs. (14)–(15)**, **Eqs. (11)–(13)** |
   | Novario *et al.* (`2611.18843v1`) 3b Fermi $\langle r_{ijk}\rangle$ | Eq. (35) | **Eq. (49)** |
   | Novario *et al.* (`2611.18843v1`) fit tables & $\overline{\mathcal{P}} t$ table | Tables 8–10, Table 12 | **Tables 9–10**, **Table 15** (`tab:phase4`) |
   | Novario *et al.* (`2611.18843v1`) $L_0^{\rm sub}$ subtraction | App. C.3 | **Appendix B.3** |
   | Vander Griend *et al.* (`2501.17916v2`) neutron master & $\Delta_R$ | Eqs. (17), (20) | **Eqs. (28), (35)** |
   | Cao *et al.* (`2611.34804v1`) $\delta_{R,\rm static} = 29.199(1)\times 10^{-3}$ | Eq. (11) | **Eq. (41)** |
   | Cirigliano *et al.* (`2208.11707v2`) $\epsilon_R + \Delta\epsilon_R$ | *(uncredited for $\epsilon_R^s$)* | **Eq. (11)** explicitly cited & credited |
