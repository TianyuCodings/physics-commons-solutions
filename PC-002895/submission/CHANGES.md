# Revision Changelog for PC-002895 (Issue #14920)

This changelog documents how every numbered reviewer request on issue `#14920` of `OpenRSI-Foundation/physics-commons` was addressed in `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct `PUB_UQ` and `PUB_TQ` from `unpolMART25.pdf` and `siversMarT25.pdf` (`arXiv:2603.00375`) and recompute all dependent numbers

### What changed
- Re-extracted the vector paths from the source figure PDFs inside the `arXiv:2603.00375` tarball (`unpolMART25.pdf`, `siversMarT25.pdf`, `asymmetryCSSFvsMarT25.pdf`, `asymmetryCSSFvsMarT25-guonsiversNgcomparison_2.pdf`, plus the CCS-scheme figures `unpolCSSFART25.pdf` and `siversCSSFART25.pdf`) using major-tick linear calibration (max calibration residual $< 3.7\times 10^{-5}$).
- Replaced `PUB_UQ` and `PUB_TQ` (and refined `PUB_UG`, `PUB_TG` to 5 decimal places) in `verify.py`, adding automated $< 5\times 10^{-5}$ cross-checks against the plotted `g+q` totals (`PUB_UT`, `PUB_TT`), Fig. 5 $\mathcal{M}$-scheme asymmetry (`PUB_A_M`), and Fig. 8 $N_g = 0$ quark-only asymmetry (`PUB_A_NG0`), plus the corresponding CCS-scheme unitarity audit.
- Recomputed all dependent quantities ($f_g$, $A_q$, quark-only asymmetry $(1-f_g)A_q$, total asymmetry $A_{\text{tot}}$, and the cross-section unitarity ceiling $[(1-f_g)A_q - f_g,\; (1-f_g)A_q + f_g]$) across all five $r_T \in \{1.0, 1.2, 1.5, 1.8, 2.0\}\text{ GeV}$ points.

### Old vs. New Numbers ($\mathcal{M}$-scheme, $10^{-2}\text{ fb GeV}^{-2}$ for $U, T$)

| Quantity | Old (`previous/`) | New (`submission/`) | Cross-check |
|---|---:|---:|---|
| `PUB_UQ` at $r_T = [1.0, 1.2, 1.5, 1.8, 2.0]\text{ GeV}$ | `[1.2248, 1.2131, 1.1160, 0.9612, 0.8384]` | `[1.14607, 1.27167, 1.39152, 1.44306, 1.44181]` | `UG + UQ` matches `g+q` curve to $< 3\times 10^{-5}$ |
| `PUB_TQ` at $r_T = [1.0, 1.2, 1.5, 1.8, 2.0]\text{ GeV}$ | `[0.0566, 0.0542, 0.0442, 0.0320, 0.0252]` | `[0.06473, 0.08165, 0.10128, 0.11062, 0.11313]` | `TG + TQ` matches `g+q` curve to $< 2\times 10^{-5}$ |
| `PUB_UG` at $r_T = [1.0, 1.2, 1.5, 1.8, 2.0]\text{ GeV}$ | `[0.4439, 0.4636, 0.4546, 0.4095, 0.3681]` | `[0.44389, 0.46360, 0.45458, 0.40954, 0.36814]` | 5-digit refinement |
| `PUB_TG` at $r_T = [1.0, 1.2, 1.5, 1.8, 2.0]\text{ GeV}$ | `[0.3163, 0.3603, 0.3679, 0.3107, 0.2607]` | `[0.31625, 0.36026, 0.36788, 0.31074, 0.26069]` | 5-digit refinement |
| $f_g(r_T = 1.5\text{ GeV})$ | `0.2894` (`28.94%`) | **`0.2462` (`24.62%`)** | Full 5-pt: `[0.2792, 0.2672, 0.2462, 0.2211, 0.2034]` |
| $A_g(r_T = 1.5\text{ GeV})$ | `+1.6186` (`+161.86%`) | **`+1.6185` (`+161.85%`)** | Full 5-pt: `[+1.4249, +1.5542, +1.6185, +1.5175, +1.4163]` |
| $A_q(r_T = 1.5\text{ GeV})$ | `+0.0792` (`+7.92%`) | **`+0.1456` (`+14.56%`)** | Full 5-pt: `[+0.1130, +0.1284, +0.1456, +0.1533, +0.1569]` |
| Quark-only $A_{q,\text{only}} = (1-f_g)A_q$ at $1.5\text{ GeV}$ | `+0.0563` (`+5.63%`) | **`+0.1097` (`+10.97%`)** | Matches Fig. 8 $N_g=0$ dashed curve (`+0.10973`) to $<10^{-5}$ |
| Total $A_{\text{tot}}(r_T = 1.5\text{ GeV})$ | `+0.5248` (`+52.48%`) | **`+0.5083` (`+50.83%`)** | Matches Fig. 5 $\mathcal{M}$-scheme curve (`+0.50826`) to $<10^{-5}$ |
| Unitarity ceiling at $r_T = 1.5\text{ GeV}$ | `[-0.2332, +0.3457]` (`[-23.32%, +34.57%]`) | **`[-0.1365, +0.3560]` (`[-13.65%, +35.60%]`)** | Published `+50.83%` still exceeds `+35.60%` (and violates ceiling at all 5 $r_T$) |
| CCS-scheme check at $r_T = 1.5\text{ GeV}$ (new) | not checked | $f_g = 0.2213$, $A_q = +29.27\%$, $A_g = +1.2772$, $A_{\text{tot}} = +51.05\%$ vs. ceiling `[+0.66%, +44.92%]` | Matches Fig. 5 CCS curve (`+0.51052`) to $<10^{-5}$ |

---

## Request 2: Validate the dijet code in `verify.py` against `arXiv:2603.00375` before quoting corrected predictions, or withdraw the predictions and sole attribution of the excess to `BPV-sea`

### What changed
- Validated the LO $\mathcal{M}$-scheme dijet code (`run_dijet_bench`) against `2603.00375`'s published `BPV-sea` benchmark at $p_T = 20\text{ GeV}$ across $r_T \in \{1.0, 1.2, 1.5, 1.8, 2.0\}\text{ GeV}$ (both with the previous `ART25-sea` $1/\cosh$ gluon NP proxy and with `artemide-public`'s `uTMDPDF_model.f90` gluon $e^{-0.5 b_T^2}$ + Table 1 $b_{\max} = 2.5\text{ GeV}^{-1}$). Confirmed the reviewer's diagnostic: at $r_T = 1.5\text{ GeV}$, the written-equation code gives $A_g = 0.7615$, $A_{\text{tot}} = 0.2955$, $f_g = 0.1701$ (`LO-sea`) or $A_g = 0.9188$, $A_{\text{tot}} = 0.3291$, $f_g = 0.1513$ (`LO-exp+bmax`), versus `2603.00375`'s published $A_g = 1.6185$, $A_{\text{tot}} = 0.5083$, $f_g = 0.2462$.
- Checked `https://github.com/VladimirovAlexey/artemide-public` and confirmed the dijet module used in `2603.00375` is not public.
- Added a standalone inverse-Hankel $b_T$-space diagnostic (CHECK 6 in `verify.py`, embedding the 50-point clipped vector curves on $r_T \in [0.1, 9.9]\text{ GeV}$ and comparing against both like-for-like truncated $[0.1, 9.9]\text{ GeV}$ model transforms and untruncated analytic integrands) demonstrating two unreconciled structural mismatches between `2603.00375`'s plotted curves and its written Casimir-scaled $\mathcal{M}$-scheme formulas:
  1. While published $\tilde{U}_q(b)/\tilde{U}_q(0.4)$ closely tracks the written $\mathcal{M}$-scheme formula ($1.8057 \to 0.0135$ vs. $1.9636 \to 0.0152$ like-for-like / $1.9063 \to 0.0155$ analytic over $b_T \in [0.2, 2.0]\text{ GeV}^{-1}$), published $\tilde{U}_g(b)/\tilde{U}_g(0.4)$ decays $59\times$ slower like-for-like ($47.7\times$ analytic) at $b_T = 2.0\text{ GeV}^{-1}$ ($0.0477$ vs. $0.0008$ truncated / $0.0010$ analytic) and even slower than published $\tilde{U}_q$.
  2. Published $\tilde{T}_q(b)/\tilde{U}_q(b)$ is $4.54\times$ smaller like-for-like ($5.76\times$ analytic) at $b_T = 0.2\text{ GeV}^{-1}$ ($0.0131$ vs. $0.0595$ truncated / $0.0754$ analytic) while matching at $b_T = 2.0\text{ GeV}^{-1}$ ($0.3308$ vs. $0.2374$ truncated / $0.3251$ analytic).
- **Withdrawn**:
  - All quantitative EIC dijet cross-section and asymmetry predictions previously computed by `run_dijet_vec` (`U_g(Lat/CS) = 0.879`, `A_g = -2.58%` / `-2.14% [-2.83%, -1.73%]`, `A_tot = +4.88%` / `+5.27%` / `+3.75%`, RHIC CGI dijet `[-0.15%, +0.73%]`, evolved MR-sat dijet bound `|A_g| <= 8.13%`, and all `p_T = 8 GeV` dijet rates/asymmetries `f_g = 0.449 -> 0.412`, `-0.22%`, `-3.45%`).
  - The claim attributing `2603.00375`'s published $A_g(1.5) = +1.62$ unitarity excess solely to the `BPV-sea` ansatz.
- **Retained** (all strictly independent of the unvalidated dijet code):
  - The published-curve cross-section unitarity audit of `2603.00375` Figs. 3–5 & 8 (both $\mathcal{M}$- and CCS-schemes).
  - The dijet-code-independent microscopic positivity/sign audit of `BPV-sea` ($1.03\times$–$33.40\times$ directly in evolved $k_T$-space at $(20,20)\text{ GeV}$; $3.21\times$–$622.52\times$ in moment ratio vs. $g(\xi,20\text{ GeV})$ at $\xi \in [0.4, 0.8]$).
  - All TMD-level results: 4-loop + 2026 lattice QCD gluon CS kernel fit, path-independent $R_g$ evolution, Abel-limit factor-of-2 moment audit and BSR closure, closed-form Bessel hadron-mass resummation, unified world bounds on $f_{1T}^{\perp g,\text{WW}[+,+](1)}(x; 2\text{ GeV})$, and $(\mu,\zeta)$ scale separation in $k_T$-space.

---

## Request 3: Fix all equation, table, figure, and source references against compiled PDFs

Root cause identified: the previous submission had erroneously cited raw `.tex` line numbers as equation numbers in multiple papers (`377`, `642`, `553`, `2159`, `256-259`, `265-270`) and misnumbered several tables and bibliographic titles. Every single reference in `SOLUTION.md` and `verify.py` was audited directly against the compiled arXiv PDFs and arXiv API metadata:

| Paper | Old Reference (`previous/`) | Verified Compiled Reference (`submission/`) |
|---|---|---|
| `arXiv:2402.01836` | `Eq. (377)` ($\mathcal{G}_n[f]$) | **`Eq. (34)`** (plus `Eq. (61)` for $\mathcal{M}_\mu^{[\gamma^+]}$, `Eq. (65)` for $\widetilde{f}_{1T}^{\perp(1)} = \pm\pi T$) |
| `arXiv:2402.01836` | `Eq. (642)` ($\mathcal{G}_1[f_{1T}^\perp] = \pm\frac{\pi}{2}T$) | **`Eq. (66)`** |
| `arXiv:2605.07516` | `Eq. (553)` (gluon Sivers hadron-mass series) | **`Eq. (50)`** (and `Appendix B, Eqs. (B1)–(B4)` for their $f_1^g, g_{1L}^g$ Bessel strategy) |
| `arXiv:2607.01866` | `Eq. (2159)` ($\beta_1^{\text{BSR}}$ closure) | **`Eq. (7.22)`** (plus `Eq. (4.26)`, `Eqs. (5.1)–(5.6)`, `Eqs. (7.10), (7.13)–(7.17), (7.20)`, and `Sec. 6.1 unnumbered parameter table`) |
| `arXiv:2607.01866` | `Table 5` (average $\langle k_{x,f}\rangle$ moments) | **`Table 7`** (Table 5 is the $\chi^2$ breakdown) |
| `arXiv:2205.02242` | `Eqs. 256–259` ($b^4$ constants) and `Eqs. 265–270` ($\gamma_r^{q,g}$ series) | **`Eq. (10)`** and **`Eq. (11)`** (with `Eq. (9)` for analytic $\gamma_{r,4}^i$; also updated `dmv_ref` in `verify.py` to the printed Eq. (11) values `0.39912`, `0.46924`, etc.) |
| `arXiv:2603.00375` | `Eqs. 23–36`; `Table 3` (BPV20 in `verify.py`); `Table 4` (EKT20 in `SOLUTION.md`) | **`Eqs. (3.11)–(3.26), (5.5)–(5.8), (6.1)–(6.28)`**; **`Table 4`** (BPV20); **`Table 5`** (EKT20); **`Figs. 3–5, 8`** |
| `arXiv:2503.11201` | `Table 2` (ART25 parameters in `verify.py`) | **`Table 4`** (Table 2 is the SIDIS dataset list) |
| `arXiv:2103.03270` | `Table 3` (BPV20 parameters in `verify.py`) | **`Table 4`** (Table 3 is the $\chi^2$ breakdown) |
| `arXiv:2009.10710` | unspecified table for $g_1^T = 0.180\text{ GeV}^2$ | **`Table 2`** |
| `## Sources` metadata | Several inaccurate titles/initials (`A. Portela`, `Y. Kato`, `C. Fu`, wrong titles for `1908.07312`, `2103.03270`, `2111.03703`, `2605.07516`, `2607.01866`, `2607.24587`), transposed `PoS(DIS2019)189`, and uncited/unopened entries | Every author initial, title, journal, arXiv ID, and DOI verified directly against arXiv/INSPIRE-HEP & opened files (including `PoS(DIS2019)198` for `1908.07312`); trimmed to the 17 directly inspected and in-text-cited sources |
