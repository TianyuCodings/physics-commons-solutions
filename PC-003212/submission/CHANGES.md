# Revision Summary for PC-003212 (Issue #11736)

This document summarizes how each of the three reviewer requests on Issue #11736 has been addressed in the revised `SOLUTION.md` and `verify.py`. All new numbers below are reproduced verbatim by `python3 -B /workspace/submission/PC-003212/verify.py` (exit code 0).

---

## Reviewer Request 1: Correct the MAD-Threshold Result, Hard-Coded $\tilde{\phi}=1$, and Jet-Power Jump

**Issue raised:** The previous `verify.py` truncated its Guilet–Ogilvie BVP grid at $\beta_0 = 10^{0.5} \approx 3.162$ and hard-coded `pt = 1.0` whenever `target <= ratios[0]`, while its own `beta_to_phi_tilde` mapping gave $\tilde{\phi} \approx 0.15\text{--}0.32$ at the stated threshold ($\beta_0 = 5$) and $\tilde{\phi} \approx 0.28$ at the grid floor for $H/r = 0.2, \mathcal{P}_m = 3$. It also asserted the hard-coded value (`phi_table[(0.20, 3.0)] == 1.0`) and claimed "$\tilde{\phi} \to 1$" and a "$>7.7\times 10^4\times$ jump in jet power".

**Changes made:**
1. **Removed hard-coded saturation and tautological assertion:** Deleted `if target <= ratios[0]: pt = 1.0` and `assert phi_table[(0.20, 3.0)] == 1.0` from `verify.py`.
2. **Solved continuously below the old grid floor ($\beta_0 < 3.162$) down to the exact ideal vertical-MRI stability boundary:** Extended the BVP solve continuously to $\beta_{0,\rm MRI} = 1.1210$ ($\beta_{\rm mid,MRI} = \sqrt{2/\pi}\,\beta_{0,\rm MRI} = 0.8944$, where marginal MRI channel-mode viscosity $\alpha_0 \to 0^+$) with direct `brentq` root-finding refinement, and verified the formal sub-unity fixed-$\alpha$ continuation down to the exact analytic rigid-field ($\beta_0 \to 0$) asymptote $\mathcal{R}_{\rm FF}(\mathcal{P}_m) = \frac{3\sqrt{\pi}}{2}\mathcal{P}_m \approx 2.6587\,\mathcal{P}_m$ (to $< 3\times 10^{-3}$). Also updated `beta_to_phi_tilde` to use the exact midplane plasma beta $\beta_{\rm mid} = \sqrt{2/\pi}\,\beta_0$ in Salvesen et al. (2016) Eq. (20).
3. **Separated genuine stationary equilibria from the unconditional runaway-advection threshold:**
   - Below the old grid floor, genuine dynamically stable BVP equilibria exist down to $\beta_{0,\rm MRI} = 1.121$. At $H/r = 0.20, \mathcal{P}_m = 3.0$, the exact equilibrium is $\beta_{\rm eq} = 1.77$, $\tilde{\phi}_{\rm eq} = 0.3740$ (not $1.00$), and at $H/r = 0.30, \mathcal{P}_m = 2.0$, $\beta_{\rm eq} = 1.61$, $\tilde{\phi}_{\rm eq} = 0.3208$ (not $1.00$).
   - The advection-to-diffusion ratio $\mathcal{R}(\beta_0; \mathcal{P}_m)$ reaches a global minimum $\mathcal{R}_{\min}(\mathcal{P}_m)$ at $\beta_{0,\rm MRI} = 1.121$ (and formally rises slightly for $\beta_0 < \beta_{0,\rm MRI}$ toward $\mathcal{R}_{\rm FF}$, forming an unstable separatrix branch). Above the revised **runaway-advection threshold** $(H/r)_{\rm run}(\mathcal{P}_m) \equiv (B_{rs}/B_z)_{\rm SS}/\mathcal{R}_{\min}(\mathcal{P}_m)$, **no stationary BVP equilibrium exists at any $\beta_0 > 0$**, driving unconditional runaway accumulation past $\beta_{0,\rm MRI}$ and past $\beta_0^{\rm MAD} \approx 0.050 f_A^2/(H/r)$ ($0.248$ at $H/r = 0.20, f_A = 1$) into nonlinear 3D GRMHD MAD saturation ($\tilde{\phi}_{\rm MAD} \simeq 1$, external to the 1D BVP).
   - Reported the conservative turning-point flux $\tilde{\phi}_{\rm turn} = 0.266\text{--}0.549$ ($f_A = 1$) alongside its radial-concentration sensitivity ($0.533\text{--}1.000$ at $f_A = 2$), and added stratified-turbulence (`1212.0855`, $\zeta_c = 2.0$) runaway thresholds.

**Old vs. New Numbers (Section 4):**

| Quantity | Previous Submission (Issue #11736) | Revised Submission |
| :--- | :--- | :--- |
| Threshold definition | Arbitrary $\beta_{\rm eq} \le 5$ ("$\tilde{\phi} \to 1$") | Exact BVP runaway onset $\mathcal{R}_{\rm req} < \mathcal{R}_{\min}$ at $\beta_{0,\rm MRI} = 1.121$ (no stationary eq at any $\beta_0 > 0$) |
| Critical $(H/r)$ ($\mathcal{P}_m = 1, 2, 3, 5$; uniform) | `0.414, 0.230, 0.159, 0.098` (at $\beta_0 = 5$, where actual $\tilde{\phi} = 0.154\text{--}0.319$) | **`0.624, 0.344, 0.237, 0.147`** (turning-point $\tilde{\phi}_{\rm turn} = 0.266, 0.359, 0.432, 0.549$ [$f_A=2$: $0.533\text{--}1.000$]) |
| Critical $(H/r)$ ($\mathcal{P}_m = 1, 2, 3, 5$; stratified $\zeta_c=2$) | Not computed | **`0.471, 0.245, 0.166, 0.101`** |
| Equilibrium at $H/r = 0.02, \mathcal{P}_m = 3.0$ | $\beta_{\rm eq} = 5.86\times 10^6$, $\tilde{\phi}_{\rm eq} = 0.0036$ | $\beta_{\rm eq} = 6.03\times 10^6$, $\tilde{\phi}_{\rm eq} = 0.0035$ (refined `brentq` + exact $\beta_{\rm mid}$) |
| Equilibrium at $H/r = 0.20, \mathcal{P}_m = 3.0$ | Hard-coded `<=3 (MAD)`, $\tilde{\phi} = 1.000$ (actual floor $\tilde{\phi} = 0.280$) | **Solved stationary eq: $\beta_{\rm eq} = 1.77$, $\tilde{\phi}_{\rm eq} = 0.3740$** |
| Equilibrium at $H/r = 0.30, \mathcal{P}_m = 2.0$ | Hard-coded `<=3 (MAD)`, $\tilde{\phi} = 1.000$ | **Solved stationary eq: $\beta_{\rm eq} = 1.61$, $\tilde{\phi}_{\rm eq} = 0.3208$** |
| BZ jet-power jump ($H/r = 0.02 \to 0.20$, $\mathcal{P}_m = 3$) | "$>7.7\times 10^4\times$" (from hard-coded $\tilde{\phi}=1$) | **$1.13\times 10^4\times$** ($106.5\times$ flux jump along solved stationary branch; runaway occurs for $H/r > 0.237$) |
| `verify.py` assertion | `assert phi_table[(0.20, 3.0)] == 1.0` and `> 5e4` | `assert 1.5 < b_20 < 2.1 and 0.30 < pt_20 < 0.45`, `8e3 < jump_stat < 1.5e4`, and `b_25 is None` |

---

## Reviewer Request 2: Withdraw/Redo the "$\ge 109\times$" 3C 120 vs. PG 1229+204 Contrast & State Radio-Loudness Definition Coupling

**Issue raised:** The previous "$\ge 109\times$" contrast divided a VLBI core-shift flux on 3C 120 by a 685 MHz radio-luminosity inversion on PG 1229+204 (methods differing by $\sim 1\,$dex in jet power) while using $\log M = 8.26, \lambda = 0.08$ from Gulati+25 for PG 1229+204 despite describing the pair as matched at $5.7\times 10^7\,M_\odot$ and the same Eddington ratio. In addition, the PG RL/RQ split in $\tilde{\phi}$ largely follows from the radio-loudness definition since $\tilde{\phi}$ is computed from radio power over bolometric luminosity.

**Changes made:**
1. **Withdrew the "$\ge 109\times$" 3C 120 vs. PG 1229+204 contrast** completely from `SOLUTION.md` and `verify.py` (removing `twin_flux_ratio` and `assert twin_flux_ratio > 80.0`).
2. **Replaced with strictly method-matched, parameter-consistent comparisons:**
   - *Method-matched VLBI core-shift comparison:* Compared 3C 120 (RL, $a_* > 0.95$; $\Phi_{\rm jet}/\Phi_{\rm MAD} = 0.363$ from Zdziarski+15 Table 1, or $0.474$ using Zdziarski+22 `arXiv:2202.11174`'s updated $M = 6.92\times 10^7\,M_\odot, L_{\rm bol} = 1.0\times 10^{45}\,\mathrm{erg\,s^{-1}}, \lambda = 0.115$) against III Zw 2 / Mrk 1501 (RI, $a_* \ge 0.98$; $\tilde{\phi}_{\rm eq} \le 0.120\text{--}0.174$, $\tilde{\phi}_{\rm SSA} \le 0.044\text{--}0.064$, Chamani+21) within the same VLBI framework, yielding $\ge 2.09\text{--}3.03\times$ (eq) to $\ge 5.63\text{--}8.17\times$ (SSA) [$\ge 2.72\text{--}10.66\times$ with Zdziarski+22].
   - *Explicit cross-method offset demonstration on III Zw 2:* On III Zw 2 (= PG 0007+106) itself, the Gulati+25 685 MHz lobe inversion ($\tilde{\phi} = 0.0190$) sits $2.3\text{--}9.2\times$ below its own VLBI core-shift/SSA upper limits ($\le 0.044\text{--}0.174$), directly showing why cross-method flux ratios must not be taken.
   - *Parameter consistency on PG 1229+204:* Kept PG 1229+204 solely within the homogeneous Gulati+25 high-spin cross-match table, explicitly noting Peterson+04's low-confidence RM flag and verifying that switching from Gulati+25's $(M = 10^{8.26}\,M_\odot, \lambda = 0.08, L_{\rm bol} = 1.83\times 10^{45}\,\mathrm{erg\,s^{-1}})$ to RM mass $5.7\times 10^7\,M_\odot$ with $9 L_{5100} = 9.0\times 10^{44}\,\mathrm{erg\,s^{-1}}$ ($\lambda = 0.126$) shifts $\tilde{\phi}$ only from $\le 0.0047$ to $\le 0.0067$.
   - *Homogeneous matched-$(M_{\rm BH}, \lambda_{\rm Edd})$ PG pairs:* Added same-catalog matched RL/RQ PG pairs within $|\Delta\log M|\le 0.15, |\Delta\log\lambda|\le 0.15$ ($17.6\text{--}27.8\times$ flux ratios).
3. **Explicitly stated and quantified the radio-loudness definition coupling:** Added explicit regression and explanation in `Result`, `Derivation`, `Verification`, and `Comparison` showing that $\log_{10}\tilde{\phi} = 0.371 \log_{10} R_{5\text{GHz}} - 2.222$ (Pearson $r = 0.9339$, $p = 2.22\times 10^{-38}$; Spearman $r = 0.7795$, tracking the algebraic scaling $\tilde{\phi} \propto (\overline{Q}/L_{\rm bol})^{1/2} \propto R^{3/7}$ with slope $0.429$), explicitly stating that the PG RL/RQ flux split largely follows from the radio-loudness definition ($R > 10$ vs. $R < 10$) and clarifying that the non-tautological content lies in the absolute $\Phi_{\rm MAD}(a_*)$ normalization of the 7 X-ray-reflection high-spin RQ PG quasars and the independent VLBI core-shift benchmarks.

**Old vs. New Numbers (Section 1):**

| Quantity | Previous Submission (Issue #11736) | Revised Submission |
| :--- | :--- | :--- |
| 3C 120 vs. PG 1229+204 contrast | "$\ge 109\times$ flux ($\ge 1.18\times 10^4\times$ BZ power)" (cross-method, mismatched $M, \lambda$) | **Withdrawn** |
| Method-matched high-spin VLBI contrast (3C 120 vs. III Zw 2) | Not reported | **$\ge 2.09\text{--}3.03\times$ (eq) / $\ge 5.63\text{--}8.17\times$ (SSA)** [Z15]; **$\ge 2.72\text{--}3.95\times$ / $\ge 7.35\text{--}10.66\times$** [Z22] |
| III Zw 2 same-object cross-method offset | Not quantified | **$2.3\text{--}9.2\times$** in $\tilde{\phi}$ ($0.0190$ lobe vs. $\le 0.044\text{--}0.174$ VLBI) |
| PG 1229+204 $L_{\rm bol}$ consistency check | Claimed $5.7\times 10^7 M_\odot$ while using $\log M = 8.26, \lambda = 0.08$ | Explicitly distinguishes Gulati+25 ($\le 0.0047$) vs. RM+$9 L_{5100}$ ($\le 0.0067$) |
| PG $\tilde{\phi}$ vs. $R_{5\text{GHz}}$ algebraic coupling | Not stated | **$\log_{10}\tilde{\phi} = 0.371 \log_{10} R - 2.222$**, Pearson $r = 0.9339$ ($p = 2.22\times 10^{-38}$) |

---

## Reviewer Request 3: Present Radiation-Battery and MRI-Dynamo Results as Model-Dependent Estimates

**Issue raised:** Both mechanisms were framed as "exact" / "extrapolation-free" exclusions, whereas (a) the radiation-battery limit assumes a geometric factor and saturation time (and its own $\eta = 0$ table exceeds $\Phi_{\rm MAD}$ at $10^8\,M_\odot$ over $10^8\,\mathrm{yr}$), and (b) the MRI-dynamo bound mixed thick-disk ($h/r = 0.1\text{--}0.3$) transport speeds with a thin-disk ($h/r \approx 0.002\text{--}0.006$) self-gravity radius while assuming the return polarity remains inside it.

**Changes made:**
1. **Removed all "exact no-go", "extrapolation-free", and "ruled out" language** throughout `SOLUTION.md` and `verify.py` for both radiation batteries and MRI dynamos.
2. **Radiation battery (Section 2):** Separated the exact Thomson Stokes instantaneous rate scale ($\dot{\Phi}_{\rm univ} = 2\pi m_p c^3/e$) from the model-dependent coronal geometry/luminosity ($l_c\,\mathcal{C}_{\rm geom}$, benchmark $\mathcal{C}_{\rm geom} = 0.4019$) and saturation timescale ($t_{\rm sat}$). Explicitly stated and asserted in `verify.py` that in the idealized dissipationless ($\eta = 0$) limit over $10^8\,\mathrm{yr}$ ($\dot{m} = 0.1, \epsilon = 0.1, l_c = 1$), $\Phi_{\rm pol,rad}/\Phi_{\rm MAD}$ **exceeds unity for $M_{\rm BH} \le 1.35\times 10^8\,M_\odot$** ($1.564$ at $10^8\,M_\odot$, $t_{\rm MAD} = 6.39\times 10^7\,\mathrm{yr}$), falling short only at higher masses ($0.049$ at $10^9\,M_\odot$, $0.011$ at $2.7\times 10^9\,M_\odot$) or when local turbulent diffusion/reconnection limits coherent accumulation.
3. **In-situ MRI dynamo (Section 3):** Replaced the "extrapolation-free topological bound" with an explicit comparison of three physically distinct, self-consistent regimes:
   - *Self-consistent thick-disk ($h/r = 0.1\text{--}0.3$) Toomre $Q = 1$ radius:* Computed $R_{\rm SG}^{\rm thick} = r_g (3\alpha_\nu h^3 c^3 / G\dot{M})^{2/3} = 1.7\times 10^5\text{--}2.1\times 10^8\,r_g$, yielding an exact $M_{\rm BH}$-independent advection time $t_{\rm adv}(R_{\rm SG}^{\rm thick}) = (3\alpha_\nu h^3/\hat{v})(\epsilon/\lambda)t_{\rm Salp} = 2.70\times 10^7\text{--}1.62\times 10^8\,\mathrm{yr}$ (comparable to FR-II jet lifetimes!). Explicitly noted that if return flux is expelled in buoyant outflows (as in Liska et al. 2020 `1809.04608`), self-gravity does not bound coherence at all.
   - *Local loop-scale & hybrid thin-outer-disk estimates:* Clearly labeled $t_{\rm loop}(r_{\rm MAD}^{\rm min}) = 0.018\text{--}1{,}620\,\mathrm{yr}$ and the thin-outer-disk hybrid advection time $29\text{--}5{,}980\,\mathrm{yr}$ (using $R_{\rm SG}^{\rm SS73}$ where $h@R_{\rm SG} = 0.0015\text{--}0.0061$) as **model-dependent** estimates contingent on the return leg remaining local or inside $R_{\rm SG}^{\rm SS73}$.
   - *Extrapolated thin-disk ($h/r = 0.003\text{--}0.05$) scalings:* Explicitly showed both weak single-loop amplitudes ($\tilde{\phi}_{\rm dyn} = 0.0045\text{--}0.0185$) and the steep slowing of $\hat{v} \propto (h/r)^{3.5}$ (lengthening $t_{\rm adv}(R_{\rm SG}^{\rm SS73}, 10^8\,M_\odot)$ to $6.87\times 10^6\text{--}4.65\times 10^8\,\mathrm{yr}$ at $h/r = 0.01\text{--}0.003$).

**Old vs. New Framing & Numbers (Sections 2 & 3):**

| Quantity | Previous Submission (Issue #11736) | Revised Submission |
| :--- | :--- | :--- |
| Radiation battery framing | "Exact Stokes-theorem no-go ... ruled out" | **Model-dependent estimate** (dependent on $l_c \mathcal{C}_{\rm geom}$ and $t_{\rm sat}$) |
| Battery $\eta = 0, 10^8\,\mathrm{yr}$ at $M_{\rm BH} \le 10^8\,M_\odot$ | Omitted from text (only quoted $10^9\,M_\odot$ shortfall) | **Explicitly highlighted:** exceeds $\Phi_{\rm MAD}$ for $M_{\rm BH} \le 1.35\times 10^8\,M_\odot$ ($1.564$ at $10^8\,M_\odot$) |
| MRI dynamo framing | "Extrapolation-free topological bound ... ruled out" | **Model-dependent estimates** across thick, hybrid, and thin-disk regimes |
| Self-consistent thick-disk ($h/r=0.1\text{--}0.3$) $R_{\rm SG}^{\rm thick}$ & $t_{\rm adv}$ | Not computed (mixed $h/r=0.1\text{--}0.3$ $\hat{v}$ with $h/r\approx 0.003$ $R_{\rm SG}^{\rm SS73}$) | **$R_{\rm SG}^{\rm thick} = 1.7\times 10^5\text{--}2.1\times 10^8\,r_g$, $t_{\rm adv} = 2.70\times 10^7\text{--}1.62\times 10^8\,\mathrm{yr}$** ($M_{\rm BH}$-independent) |
| Thin-disk extrapolated $t_{\rm adv}(R_{\rm SG}^{\rm SS73}, 10^8\,M_\odot)$ at $h/r = 0.01\text{--}0.003$ | Not computed | **$6.87\times 10^6\text{--}4.65\times 10^8\,\mathrm{yr}$** ($\tilde{\phi}_{\rm dyn} = 0.0083\text{--}0.0045$) |
| Return polarity expulsion in outflows (`1809.04608`) | Not discussed | Explicitly noted as an alternative that lifts any $R_{\rm SG}$ coherence ceiling |
