# Revision Log for PC-1245 (GitHub Issue #12701)

This revision addresses all three reviewer requests from `OpenRSI-Foundation/physics-commons` issue `#12701` (`#issuecomment-8184855645`) and incorporates additional primary-source corrections discovered during verification of `DARUS-3339`, `DARUS-4564`, `arXiv:2311.00633`, `arXiv:2112.10866`, and `arXiv:2603.24228`.

---

## Response to Reviewer Request 1: Correct PBE Melting Temperatures & Recompute Everything Dependent on Them

**Reviewer request:** V, Ta, and Mo values (`2339, 3525, 3102 K`) coincided with the last rows of the `DARUS-3339` vacancy Gibbs energy tables ($\approx 1.07\,T_m^{\rm exp}$), not PBE melting points; line 136 of `verify.py` used `3950 K` (W table last row) instead of `3349 K` used elsewhere, invalidating `4.204 ± 0.112 kB`; recompute everything depending on them.

**What we changed:**
1. **Verified `DARUS-3339` table limits directly**: Confirmed all four `Gform_vac_{V,Ta,Mo,W}_bcc_PBE.txt` tables are exact quadratics $G_f(T) = E_f^0 - c_f T^2$ tabulated to $T_{\max} = \mathrm{round}(\frac{15}{14}T_m^{\rm exp}) = [2339, 3525, 3102, 3950]\text{ K}$, which multiplied the experimental-$T_m$ average (`3.924 ± 0.105 kB`) by $15/14$ to produce the artifact `4.204 ± 0.112 kB`.
2. **Replaced with consistent published PBE melting temperatures** (and added consistent experimental-$T_m$ and solidus-depression sensitivity checks):
   - **V**: `2339 K` $\to$ **`2140 K`** (exact PBE TOR-TILD, `arXiv:2408.08654` Fig. 6 / Zhu et al. PRB 109, 094110 (2024); also tested Forslund PRB 2023 Table II `2154 K`).
   - **Nb**: `2750 K` (exp) $\to$ **`2550 K`** (Byggmästar PBE-GAP `2006.14365` & PBE-NEP `2603.04147`).
   - **Ta**: `3525 K` $\to$ **`3000 K`** (Forslund 2023 Table II; matches PBE-GAP `3010 K`, PBE-NEP `2950 K`).
   - **Cr**: `2180 K` (exp) $\to$ **`2350 K`** (Byggmästar PBE-NEP `2603.04147` Table S1; explicit sensitivity run at `2180 K` due to non-magnetic PBE overbinding noted in `2408.08654`).
   - **Mo**: `3102 K` $\to$ **`2750 K`** (Forslund 2023 Table II, PBE-GAP `2006.14365`, PBE-NEP `2603.04147`).
   - **W**: consistent **`3349 K`** everywhere (exact PBE TOR-TILD, `2311.00633` / `2408.08654`; removed the `3950 K` substitution on line 136).
   - **Senary VCrNbMoTaW PBE-ROM**: `2874.2 K` $\to$ **`2689.8 K`** (`2661.5 K` with Cr=$2180\text{ K}$; Exp-ROM `2830.8 K`; $-10\%$ solidus depression `2420.9 K`).
3. **Updated W TSTI input to official published `DARUS-4564` `Source_Data.xlsx`** (Nat. Commun. 16, 394 (2025)), where $G_m^{\rm full}(3400\text{ K}) = 1.69336\text{ eV}$ (vs preprint `1.6261 eV`) and $G_f(0) = 3.33345\text{ eV}$ (reproducing `Figure 6(a)` `DFT_full` to 4 significant digits), replaced the `(tau^2, tau^3)` fit with a strictly negative monotonic `(tau^2, tau^4)` fit (RMSE $7.4\text{ meV}$), updated `DARUS-3339/3239` thermal expansion $\epsilon(T_m^{\rm PBE})$ consistently, removed the erroneous Cr TDEP cross-check (`arXiv:2112.10866` Cr $\Delta S_f = 2.25\,k_B$ is $0\text{ K}$ harmonic, not $1200\text{ K}$ TDEP), and propagated the $-0.1176\text{ eV}$ Zhang-vs-Forslund W $G_f$ spread in $\sigma_{G_f}$.
4. **Recomputed every dependent quantity** (homologous $\bar{s}_{\rm eff}$, pure W, Mo–W 2173 K, VCrNbMoTaW table & $Q_{\rm app}$, Jensen non-cancellation, all divacancy shifts & 2-vac Ta kMC at `2850 K`, and ring-exchange thresholds). Notably, correcting Ta's $0.95\,T_m^{\rm PBE}$ from `3349 K` to `2850 K` reduces its divacancy boost from `+15.1%` to `+1.90%` (`+6.45%` Exp scale), placing **pure thermal expansion (`+11.6%` to `+14.6%`) ahead of divacancies** on the PBE scale.

---

## Response to Reviewer Request 2: Withdraw Unsupported `0/754` 2NN Hop Bound

**Reviewer request:** Figure S6 of `arXiv:2311.00633` describes 754 migration pathways of the eight nearest neighbors of the vacancy with no count of second-neighbor jumps; support or withdraw the resulting limits ($\gamma < 0.0053$, $\Delta E_m > 1.53\text{ eV}$, shifts $<1\%$).

**What we changed:**
1. **Verified `arXiv:2311.00633` (`supp.tex` lines 240–249)** directly: confirmed Fig. S6 shows projections of 754 migration pathways of the eight nearest-neighbor corner atoms along $\langle 111\rangle$ at $3400\text{ K}$ and contains no 2NN jump count.
2. **Completely withdrew** the `0/754` count, $\gamma_{\rm W} < 0.0053$, $E_m^{\rm 2NN} - E_m^{\rm 1NN} > 1.53\text{ eV}$, and `< 1%` shift upper bound from both `SOLUTION.md` and `verify.py`.
3. **Retained exact analytical/kMC sensitivity only**: Presented the exact 3D bcc 1NN+2NN Green's function ($D^*(\gamma)/D^*(0) = 1 + 1.3998\,\gamma + O(\gamma^2)$) and kMC-validated 2-shell SCMF as a **conditional sensitivity map** across uncomputed $\gamma \in [0.005, 0.250]$, noting only what `DARUS-4564` `Suppl. Fig. 8` actually shows for pure W (unbiased MTP-MD is $0.707\times$ and $0.669\times$ 1NN MTP-TSTI at $3000$ and $3400\text{ K}$, consistent with recrossing $\kappa < 1$ and no large net 2NN surge, without setting a $<1\%$ bound). Marked 2NN hops as **unranked / conditional** pending DFT 2NN barriers.

---

## Response to Reviewer Request 3: Conditional Framing, Missing Inputs, Exact $x_{Va}^{(0)}$, and Baseline Non-Ideal $\mathbf{\tilde{\Theta}}^{(0)}$

**Reviewer request:** State the mechanism ranking and alloy results as conditional estimates (or compute missing inputs): alloy migration anharmonicity is rescaled from pure W, no 2NN or ring-exchange barrier is calculated, and $\mathbf{D}$-matrix changes used an ideal thermodynamic factor and an assumed vacancy fraction rather than the baseline's thermodynamic factor.

**What we changed:**
1. **Explicit conditional framing throughout**: In `## Result`, `## Claim`, `## Derivation`, and `## Comparison with known results`, every alloy-level magnitude and the mechanism ranking are explicitly stated as **conditional estimates** listing all uncomputed/transferred inputs (W-rescaled $\Delta G_m^{\rm ah+el}$, uncomputed DFT 2NN & ring barriers, unpublished $\mathbf{\tilde{\Theta}}^{\rm chem}$, ROM vs depressed alloy $T_m^{\rm PBE}$, and uncomputed Cr $1\text{--}5\text{NN}$ $E_b$). Dropped "zero free parameters" for Mo/alloys and removed the overclaiming `0.69 * E_FP > E15` ring assertion (instead comparing $E_{\rm ring}^*(10\%)$ transparently against both DFT $E_{\rm FP}$ and Fransson & Erhart `1912.01788` empirical MD $E_A$, revealing that Group V empirical $E_A = 3.78\text{--}3.85\text{ eV}$ lies close to $E_{\rm ring}^*(10\%)$).
2. **Extracted exact baseline $x_{Va}^{(0)}(2000\text{ K})$ from `2603.24228`** (replacing the previous assumed `5.45e-8` and dummy `1e5` in `Theta6`): Dividing Fig. 3b $D_i^*(2000\text{ K})$ by Fig. 2a $\mathrm{MSD}_i/(6t)$ yields $x_{Va}^{(0)}(2000\text{ K}) = \mathbf{5.520\times 10^{-8} \pm 3.2\times 10^{-10}}$ across all 6 elements (cross-check $\langle D_i^*\rangle/(D_{Va}^* x_{Va}^{(0)}) = 0.7279$ vs exact $f_0 = 0.7272$).
3. **Diagnosed `2603.24228`'s actual non-ideal $\mathbf{\tilde{\Theta}}^{(0)}$ & proved invariance vs sensitivity**:
   - Because `2603.24228` does not publish its $6\times 6$ $\mathbf{\tilde{\Theta}}^{(0)}$ (citing unpublished `lee_first-principles_2026`), we extracted all six Fig. 3a eigenvalues at $2000\text{ K}$ and compared them against $\mathbf{\tilde{L}}_{\rm eq}^{(0)}\mathbf{\tilde{\Theta}}_{\rm id}$ (at exact $x_{Va}^{(0)} = 5.520\times 10^{-8}$), obtaining exact mode non-ideality ratios $[1.0001, 1.1451, 1.0904, 0.9517, 0.4888, 0.8315]$ ($\lambda_2/\lambda_6 = 6.980$ actual vs $5.069$ ideal).
   - **Proved and verified $\mathbf{\tilde{\Theta}}^{\rm chem}$-independence** for scalar $(R_f, R_m)$ shifts ($\le 1.05\times 10^{-6}$), mean-field divacancy shifts ($<10^{-4}$), and ring-exchange $\lambda_1$ invariance ($\le 2.73\times 10^{-15}$).
   - **Evaluated non-scalar $\mathbf{D}$-matrix changes** (species $\nu_i^{\rm qh}$, 2NN hops, ring exchanges on $\lambda_{2\dots 6}$) across **three** models: exact-$x_{Va}$ ideal $\mathbf{\tilde{\Theta}}_{\rm id}$, a symmetric positive-definite **spectrum-matched** $\mathbf{\tilde{\Theta}}_{\rm matched}$ reproducing all six `2603.24228` Fig. 3a eigenvalues to $<10^{-8}$, and a **200-sample ensemble** of randomly rotated non-ideal symmetric positive-definite $\mathbf{\tilde{\Theta}}^{\rm chem}$ matrices with the same non-ideal spectrum.

---

## Summary Table: Old vs. New Numbers

| Quantity | Previous Submission (`#12701`) | Revised Submission | Reason for Change |
|---|---:|---:|---|
| $T_m^{\rm PBE}$ (V, Nb, Ta, Cr, Mo, W) [K] | `2339, 2750, 3525, 2180, 3102, 3349` (line 136: W `3950`) | **`2140, 2550, 3000, 2350, 2750, 3349`** | Replaced `DARUS-3339` table limits with published PBE $T_m$ |
| `DARUS-3339` $\bar{s}_{\rm eff}(T_m)$ across V, Ta, Mo, W | `4.204 ± 0.112 kB` | **`3.678 ± 0.108 kB`** (PBE) / **`3.924 ± 0.105 kB`** (Exp) | Removed $15/14$ table-limit artifact & line-136 W inconsistency |
| Pure W $R_{\rm full}$ ($1700 \to 3000 \to 3400\text{ K}$) | `249.3x -> 1708.3x -> 5106.0x` | **`249.2x -> 1495.1x -> 4199.6x`** | Updated from arXiv preprint to official published `DARUS-4564` `Source_Data.xlsx` |
| Mo–W $2173\text{ K}$ ($R_{\rm W}$, $R_{\rm Mo}$) | `407.0x`, `740.7x` | **`391.8x`, `769.1x`** (direct PBE) / **`330.8x`, `619.8x`** (homol.) | Published `DARUS-4564` W + corrected Mo $T_m^{\rm PBE}=2750\text{ K}$ |
| VCrNbMoTaW $T_{m,\rm ROM}^{\rm PBE}$ | `2874.2 K` | **`2689.8 K`** (`2661.5 K` Cr=2180; `2830.8 K` Exp) | Corrected constituent $T_m^{\rm PBE}$ |
| VCrNbMoTaW $R_{\mathbf{\tilde{L}}}$ at $2000\text{ K}$ | `756.7x [444..1290]` | **`581.6x [354.5..954.1]`** (`925.9x` at $-10\%$ solidus) | Corrected $\bar{s}_{\rm eff}^{\rm PBE}$, $T_m^{\rm PBE}$, and `DARUS-4564` $\Delta G_m$ |
| VCrNbMoTaW $R_{\mathbf{\tilde{L}}}$ at $\tau = 0.95$ / $1.00$ | `4367x` ($\tau=0.96$) / `5981x` | **`1986.0x`** / **`2770.1x`** (Exp: `2509.9x` / `3544.2x`) | Corrected $\bar{s}_{\rm eff}^{\rm PBE}$ (`3.678` vs `4.204`) & `DARUS-4564` $\Delta G_m$ |
| VCrNbMoTaW $Q_{\rm app}$ ($2000 \to T_m$) | `4.791 -> 5.867 eV` | **`4.741 -> 5.622 eV`** | Corrected $\bar{s}_{\rm eff}^{\rm PBE}$, $T_m^{\rm PBE}$, and $(\tau^2,\tau^4)$ fit |
| Baseline $x_{Va}^{(0)}(2000\text{ K})$ | Assumed `5.45e-8` (and dummy `1e-5` in `Theta6`) | **Extracted `5.520e-8`** (`±3.2e-10` across all 6 species) | Extracted directly from `2603.24228` Fig. 2a + Fig. 3b |
| Species $\nu_i^{\rm qh}$ $\Delta(\lambda_2/\lambda_6)$ (Debye / mass) | `+21.9%` / `+49.8%` (ideal `Theta6`) | **`+19.5%` `[+5.9%..+22.7%]` / `+50.0%` `[+31.4%..+52.5%]`** | DFT $B_0$, exact $x_{Va}^{(0)}$, spectrum-matched + 200-sample non-ideal $\mathbf{\tilde{\Theta}}^{\rm chem}$ |
| 2NN W bound (`0/754`, $\gamma_{\rm W}$, $\Delta E_m$, shifts) | `< 0.0053`, `> 1.53 eV`, `< 1%` | **WITHDRAWN** (unranked conditional sensitivity map) | Fig. S6 of `2311.00633` counts 1NN paths only, not 2NN jumps |
| Divacancy Ta at $0.95\,T_m$ ($\Delta\mathbf{\tilde{L}}$, $\Delta\lambda_1$) | `+15.13%`, `-22.54%` (`3349 K`) | **`+1.904%`, `-2.985%`** (PBE `2850 K`) / **`+6.453%`, `-9.812%`** (Exp `3126 K`) | Corrected Ta $T_m^{\rm PBE} = 3000\text{ K}$ & exact `DARUS-3339` $c_f$ |
| Divacancy VNbTa at $0.95\,T_m$ ($\Delta\mathbf{\tilde{L}}$, $\Delta\lambda_1$) | `+4.145%`, `-6.508%` (`2728 K`) | **`+0.772%`, `-1.263%`** (PBE `2435 K`) / **`+1.994%`, `-3.181%`** (Exp `2604 K`) | Corrected Group-V $T_m^{\rm PBE}$ & $\bar{s}_{\rm eff}^{\rm PBE}$ |
| Divacancy VCrNbMoTaW at $0.95\,T_m$ ($\Delta\mathbf{\tilde{L}}$ mean / het) | `+0.227%` / `+0.588%` (`2730 K`) | **`+0.065%` / `+0.180%`** (PBE `2555 K`) / **`+0.140%` / `+0.378%`** (Exp `2689 K`) | Corrected $T_m^{\rm PBE}$, $\bar{s}_{\rm eff}^{\rm PBE}$, exact $x_{Va}^{(0)}$, plus Cr $E_b$ sensitivity |
| Ring threshold $E_{\rm ring}^*(10\%)$ VCrNbMoTaW at $0.95\,T_m$ | `3.626..4.168 eV` (`2730 K`) | **`3.815..4.322 eV`** (`2555 K`); compared to `1912.01788` MD $E_A$ | Corrected $T_m^{\rm PBE}$, `DARUS-4564` $\Delta G_m$, conditional framing |
| Ring $\Delta\lambda_2/\lambda_2$ & $\tilde{L}_{\rm Nb,Ta}$ flip ($D_{\rm ring}/\lambda_2$) | `+100.0%` (ideal), `0.91` | **`+114.5%` `[+90.7%..+114.4%]`**, **`0.794`** (matched) vs `0.909` (ideal) | Evaluated on spectrum-matched & 200-sample non-ideal $\mathbf{\tilde{\Theta}}^{\rm chem}$ |
| Mechanism ranking (#2 vs #3) | `#2 Divacancies`, `#3 Thermal expansion` | **Conditional `#2 Thermal expansion`, `#3 Divacancies`; 2NN & ring unranked** | Corrected PBE-$T_m$ divacancy shifts & conditional framing |
