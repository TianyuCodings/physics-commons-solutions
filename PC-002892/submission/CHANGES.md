# Revision Summary for PC-002892 (Issue #14919)

This revision addresses every point requested by the reviewers on issue #14919, verified end-to-end against all eight publicly released LHAPDF6 Monte Carlo grids and primary arXiv LaTeX sources.

---

## Request 1: Explicit `JAMpol25` ansatz & $x \ge 0.005$ data domain, full-409 sensitivity / conditional-refit stability study, and grid-building script

**Reviewer request:**
> 1. Please state in SOLUTION.md (Pillar A, Tables 1-2) that JAMpol25 sets $\Delta s = \Delta\bar s = \Delta S$, with $\Delta S$ shared with $\bar u$ and $\bar d$ (arXiv:2506.13616, Eq. 44e), and that its PDFs are data-constrained only down to $x = 0.005$. Please then show by a refit or a sensitivity study that the moments and error reductions are stable: the reweighting keeps $N_{\rm eff} \approx 14$ from 222 of 409 replicas, and using all 409 changes the $\Delta s^+$ error from 0.0054 to about 0.008; please also supply the script that builds the arrays embedded in verify.py from the public grids.

**Changes made:**
1. **Explicit documentation of `JAMpol25` Eq. (44c–44e) & $x_{\min} = 0.005$ data domain:**
   - Verified directly from `arXiv:2506.13616` (`main.tex` Eqs. 42–44e, Sec. IV.B, Table III) and from the raw `JAMpol25-PPDF_proton_nlo` LHAPDF6 grids ($\max|x(\Delta s - \Delta\bar s)| = 7.17\times 10^{-12}$ at $Q=2\,\mathrm{GeV}$, $2.55\times 10^{-15}$ at $Q=10\,\mathrm{GeV}$).
   - Stated prominently in Pillar A text, Table 1a caption/rows, Table 2 caption/rows, Claim, Which open part, Derivation (Sec. A.3), and Table 4 that `JAMpol25` enforces $\Delta s = \Delta\bar s = \Delta S$ with $\Delta S$ shared with $\Delta\bar u = \Delta S + \delta\bar u$ and $\Delta\bar d = \Delta S + \delta\bar d$, and that its PDFs are data-constrained only down to $x = 0.005$.
   - Separated **data-constrained** $[0.005, 1]$ moments as the primary top block of **Table 1a** alongside the extended $[10^{-3}, 1]$ and full $[0, 1]$ intervals (flagged as extrapolated below $x = 0.005$). Added $x = 0.005$ (`DATA` edge) explicitly to **Table 2** and tagged $x = 0.001, 0.003$ as `EXTRAP`.
   - Added a quantitative correlation audit (`verify.py` Section 1) contrasting `JAMpol25` (`corr(s+, du) = -0.989`, `corr(s+, dd) = -0.988`, `corr(s+, ub+db) = -0.924` on $[0.005,1]$) with `BDSSV24-NNLO` (no shared $\Delta S$, `corr(s+, ub+db) = +0.028`), explicitly showing that the $\Delta s^+, a_8, \Delta\Sigma_3$ reductions are ensemble-independent whereas the light-antiquark ($\Delta\bar u, \Delta\bar d$) tightening arises from the combination of inclusive deuteron DIS coupling and `JAMpol25`'s Eq. (44c–e) shared-$\Delta S$ ansatz.
2. **Upgraded primary analysis to ALL 409 replicas + full stability & high-$N_{\rm eff}$ conditional-refit study (Table 1b):**
   - Diagnosed why the legacy joint mask (`222/409` in the original submission; `220/409` under `build_grids.py`'s 12-point log-spline fit, differing by two boundary replicas with identical $N_{\rm eff} = 14.1$) dropped ~187–189 replicas (discarding replicas with tiny $|x\Delta s^+(10^{-6})| \le 10^{-4}$ small-$x$ nodes/sign-flips) AND why naively removing the mask on the legacy payload inflated $\sigma(\Delta s^+_{[10^{-3},1]})$ from `0.0054` to `0.0080`: the legacy payload zeroed the analytic tail whenever $\gamma_s \le 0.02$, causing two slow-falloff replicas (rep 12 with $\gamma_s = 0.0096$, extrapolated tail $-0.350$; rep 41 with $\gamma_s = 0.0179$, extrapolated tail $-0.132$) to enter with zeroed tails near $g_A^s$.
   - Upgraded the primary reweighting in `SOLUTION.md` and `verify.py` to retain **ALL 409 replicas** with analytic power-law tails for all $\gamma > 10^{-4}$, raising $N_{\rm eff}$ by $40\%$ from $14.1 \to 19.8$ (Kish $11.8 \to 16.1$).
   - Added **Table 1b** comparing 5 Bayesian protocols (legacy 220/409, primary all-409 analytic tail, non-divergent 405/409, all-409 zeroed-tail $\sigma = 0.0080$, all-409 no-tail $\sigma = 0.0116$) PLUS a **high-$N_{\rm eff}$ local-linear conditional regression refit** at $h = 0.02$ ($N_{\rm eff} = 115.0$) and $h = 0.05$ ($N_{\rm eff} = 242.2$), alongside `[1e-5,1]` and `[1e-3,1]` truncated checks in `verify.py`, leave-one-out jackknife over the top-5 weighted replicas ($\max|\Delta\mu| = 0.0003$ on $[0.005,1]$ / $0.0001$ on $[10^{-3},1]$, $\max|\Delta\sigma| = 0.0003$), and 2000-resample bootstrap ($\le 0.0010$).
   - Reported quadrature small-$x$/tail systematic envelopes alongside the primary all-409 results ($\langle\Delta s^+\rangle_{[0.005,1]} = -0.0300 \pm 0.0059 \pm 0.0082$ [total $\pm 0.0101$]; $\langle\Delta s^+\rangle_{[10^{-3},1]} = -0.0325 \pm 0.0056 \pm 0.0074$ [total $\pm 0.0093$]).
3. **Supplied reproducible grid-building script `submission/PC-002892/build_grids.py`:**
   - Pure Python 3 + `numpy` + `scipy` (no C++ LHAPDF required), parses all 8 official CERN LHAPDF6 grid sets directly in `~26 s` with zero warnings under `python3 -W error`, builds all 99 embedded arrays in `verify.py` (with column-standardized SVD for Pillar C matching full uncompressed LHAPDF6 grids to `< 4e-6`), and verifies exact bit-for-bit reproduction (`--check-verify verify.py`: `max rel diff = 0.00e+00`).

### Old vs. New Key Numbers (`JAMpol25 + L1a`, $Q = 2\,\mathrm{GeV}$)

| Quantity | Old (222/409 joint mask) | New Primary (All 409 analytic tail) | New Sensitivity Check (All 409 zeroed $\gamma \le 0.02$ / LL $h=0.02$ [$N_{\rm eff}=115$]) |
| :--- | :---: | :---: | :---: |
| $N_{\rm eff}$ (Shannon / Kish) | $14.1$ / $11.8$ | **$19.8$ / $16.1$** | $21.6$ / $115.0$ |
| $\langle\Delta s^+\rangle_{[0.005,1]}$ (data-constrained) | (not reported) | **$-0.0300(59)$** ($47\times$ red.) | $-0.0273(90)$ / $-0.0276(101)$ |
| $\langle\Delta s^+\rangle_{[10^{-3},1]}$ (extrap. $<0.005$) | $-0.0330(54)$ ($75\times$) | **$-0.0325(56)$** ($72\times$ red.) | $-0.0301(80)$ / $-0.0304(93)$ |
| $\langle\Delta\bar u\rangle_{[0.005,1]}$ / $[10^{-3},1]$ | — / $+0.0551(202)$ | **$+0.0472(180)$ / $+0.0521(207)$** | $+0.0510(195)$ / $+0.0563(264)$ |
| $\langle\Delta\bar d\rangle_{[0.005,1]}$ / $[10^{-3},1]$ | — / $-0.0659(374)$ | **$-0.0576(288)$ / $-0.0655(349)$** | $-0.0617(291)$ / $-0.0689(359)$ |
| $\langle\Delta\bar u + \Delta\bar d\rangle_{[0.005,1]}$ / $[10^{-3},1]$ | — / $-0.0108(243)$ | **$-0.0103(183)$ / $-0.0134(229)$** | $-0.0107(173)$ / $-0.0126(222)$ |
| $\langle a_8\rangle_{[0,1]}$ ($Q=2 \to 10\,\mathrm{GeV}$) | $+0.4527(270)$ ($+0.0001$) | **$+0.4340(438)$ ($+0.0001$)** | $0.4\sigma$ from Mainz 2025 ($0.457\pm 0.040$) |
| $\langle\Delta\Sigma_3\rangle_{[0,1]}$ ($Q=2\,\mathrm{GeV}$) | $+0.3466(246)$ | **$+0.3305(416)$** | $0.4\sigma$ from Mainz 2026 ($0.355\pm 0.043$) |
| `JAMpol25` median $\gamma_s$ ($\gamma_s > 0.02$) | $0.402$ (node-biased) | **$0.208$** (pure power-law replicas) | — |
| Pillar C deuteron `JAM_L` $[10^{-3},0.3]$ ($Q=2/10$) | $0.01261$ / $0.01272$ | **$0.01301$ / $0.01455$** ($8.7\times$ / $7.7\times$ cut) | — |

---

## Request 2: Narrow novelty claims to what goes beyond HERMES (`0803.2993`), Lin *et al.* (`1711.07916` Sec. 4), and `NNPDFpol2.0` (`2503.11814`)

**Reviewer request:**
> 2. Please narrow the novelty claims to what goes beyond earlier work: the isoscalar-deuteron treatment of kaon SIDIS was used by HERMES (arXiv:0803.2993), lattice moment reweighting of polarized replicas including $\Delta s^+$ was studied in arXiv:1711.07916 (Sec. 4), and NNPDFpol2.0 (arXiv:2503.11814) already evolves at NNLO, generating $\Delta s - \Delta\bar s$ in $x$-space.

**Changes made:**
- **HERMES (`arXiv:0803.2993`):** Downloaded, read in full, added to `Sources`, and explicitly credited across Pillar C (`Result`, `Claim`, `Which open part`, `Derivation`, `Comparison with known results`) for introducing the leading-order isoscalar-deuteron kaon-SIDIS treatment (for charge-summed $K^+ + K^-$ extracting $\Delta s^+$). Replaced "we prove an Isoscalar Polarization-Factorization Theorem" with the strictly scoped claim: we generalize HERMES's leading-twist isoscalar-deuteron factorization to **charge-separated $(K^+, K^-)$ SIDIS** for simultaneous $(\Delta s^+, \Delta s^-)$ extraction and quantify the proton-vs-deuteron zero-experimental-error theory floors ($\sigma_{\rm FF}, \sigma_{\rm unp}, \sigma_{\rm polL}$) across modern NNLO ensembles (`MAPFF10NNLO`, `NNPDF4.0`, `BDSSV24`, `JAMpol25`).
- **Lin *et al.* (`arXiv:1711.07916`, Sec. 4):** Downloaded, read in full, added to `Sources`, and explicitly credited for Bayesian reweighting of polarized PDF replicas (`NNPDFpol1.1`) with lattice moments including $\langle 1\rangle_{\Delta s^+}$ (and for their $N_{\rm eff} \lesssim 25$ finite-sample reliability threshold). Narrowed Pillar A's novelty strictly to propagating **actual 2025–2026 continuum lattice $g_A^s$ determinations** into **SU(3)-free** global ensembles (`JAMpol25`, `BDSSV24`) with a full-409 small-$x$ integrability audit, data-vs-extrapolation split at $x = 0.005$, Eq. (44c–e) correlation diagnostics, and high-$N_{\rm eff}$ conditional-refit validation.
- **`NNPDFpol2.0` (`arXiv:2503.11814`):** Explicitly credited across Pillar B (`Result`, `Claim`, `Which open part`, `Comparison with known results`) as already evolving at NNLO in $x$-space via `EKO` and generating $\Delta s(x,\mu^2) - \Delta\bar s(x,\mu^2)$ in $x$-space. Narrowed Pillar B's novelty strictly to: (i) proving strict negativity $\Delta P_{\mathrm{ns}}^{(2)\mathrm{s}}(x) < 0$ on $(0,1)$, (ii) documenting the $1.53\times$ printed typo in `1902.04636` Eq. (47), (iii) quantifying the $17$–$22\%$ $\mathrm{N^3LO}$ (`EXA` vs `TRN`) scheme uncertainty and $Q_0$ spread cross-checked against EKO to $<0.4\%$, and (iv) discovering and computing the missing 3-loop asymmetry omitted from the public `BDSSV24-NNLO` LHAPDF6 grids.

---

## Request 3: Correct 'Which open part', item 1 regarding `arXiv:2607.24613`

**Reviewer request:**
> 3. Please correct 'Which open part', item 1: arXiv:2607.24613 says a lattice determination of order 15% 'could already provide a useful constraint' (citing Lin et al.), not that it would decisively resolve the strange-sea question.

**Changes made:**
- Verified the exact passage in `arXiv:2607.24613` (`30025_Nocera.tex`, lines 2123–2128): *"estimates indicate that a lattice determination of the strange helicity moment with an uncertainty of order $15\%$ could already provide a useful constraint [Lin:2017snn]. Such information would not by itself determine the full $x$ dependence of $\Delta f_s$, but it could restrict its normalisation and reduce the dependence on flavour-symmetry assumptions."*
- Replaced the overstated paraphrase ("would decisively resolve this without SU(3)") in `## Which open part`, item 1 with the exact quoted wording and explicit attribution to Lin *et al.* (`arXiv:1711.07916`), noting that it restricts normalization and reduces reliance on flavor-symmetry assumptions rather than determining the full $x$ dependence.

---

## Additional Primary-Source Audit Corrections

- **`HAPS-pPDF1.0` (`arXiv:2602.17298`):** Reading `HAPS-pPDF1.0_2026.tex` (lines 963–970) revealed that `2602.17298` actually propagates `MAPFF1.0` NLO replicas in its proton-only EIC SIDIS fits rather than holding FFs fixed to central values; corrected the description in `Which open part` and `Comparison with known results` accordingly.
- **`Sources` hygiene:** Pruned three references not directly opened (`2607.25001`, `2308.07461`, `2503.21006`) and added the directly opened primary sources `arXiv:0803.2993`, `arXiv:1711.07916`, `arXiv:2204.10331`, and `arXiv:2109.02653`; verified every entry in `## Sources` is explicitly cited in the body.
- **Independent pre-`/recheck` audit fixes:** Corrected `2506.13616` section/table/equation references (`Sec. IV.B, Table III`, `Eqs. (42)–(44)`), `1506.04517` equation range (`Eqs. (20)–(23)`), the Pillar C factor-of-2 typo (`R_\pm^N \equiv 18[...]`), Pillar C SVD compression (upgraded to column-standardized rank-30/24 SVD matching raw LHAPDF6 grids to `< 4e-6`), quadrature decomposition of the small-$x$/tail systematic, Pillar C matched `[0.01,0.3]` perturbative ratios, and `ResourceWarning`-free file handling in `build_grids.py` under `python3 -W error`.
