# Changes Made in Revision Round 2 of PC-003733 (Issue #8846)

This document details how each numbered reviewer request from Issue #8846 (revision round 2) — plus primary-source bibliographic fixes caught while verifying the full arXiv LaTeX sources — has been addressed in the revised `SOLUTION.md`, `verify.py`, and `README.md`.

---

## Response to Reviewer Requests (Issue #8846, Revision Round 2)

### Request 1 — Report only static support at $2.20\,M_\odot$ and attribute linear growth times $0.151$ and $0.139\,\text{ms}$ to the unstable $s = 3$ ($2.151\,M_\odot$) and shock ($2.162\,M_\odot$) models
- **Previous issue**: `SOLUTION.md` (Result bullet 4, Verification, Comparison) described $M = 2.20\,M_\odot$ as a "direct collapse dichotomy" with "prompt dynamical collapse with $\tau_{\text{coll}} = 0.139\text{–}0.151\,\text{ms}$ at $1.15\,n_{c,\max}$", and `verify.py` `[4E]` printed `NO HYDROSTATIC EQUILIBRIUM (PROMPT COLLAPSE)` vs. `FALSELY STABLE`. However, at $2.20\,M_\odot$ there is no static equilibrium for $s = 3.0$ ($M_{\max} = 2.1594\,M_\odot$) or the shock-heated profile ($M_{\max} = 2.1700\,M_\odot$), whereas the linear radial growth times $\tau_{\text{coll}} = 0.151\,\text{ms}$ ($0.1509\,\text{ms}$) and $0.139\,\text{ms}$ ($0.1388\,\text{ms}$) computed at $n_c = 1.15\,n_{c,\max}$ belong to the unstable-branch equilibrium models of mass **$2.151\,M_\odot$** ($2.1507\,M_\odot$, $M_B = 2.3656\,M_\odot$, $R = 11.98\,\text{km}$, $n_c = 6.15\,n_0$) and **$2.162\,M_\odot$** ($2.1620\,M_\odot$, $M_B = 2.3803\,M_\odot$, $R = 11.74\,\text{km}$, $n_c = 6.64\,n_0$), respectively.
- **Changes made**:
  - **`verify.py` (`analyze_sequence`, `[4B]`, `[4C]`, `[4E]`)**:
    - Stored `M`, `M_B`, `R`, and `nc_n0` on `mode_unstable` inside `analyze_sequence`, and printed `M_unst` alongside every `tau_unst` printout in `[4B]` and `[4C]`.
    - Rewrote `[4E]` (`STATIC SUPPORT AT M = 2.20 Msun & UNSTABLE-BRANCH LINEAR RADIAL GROWTH TIMES`) to report **only static hydrostatic support** at $M = 2.20\,M_\odot$ (`NO STATIC HYDROSTATIC SUPPORT AT 2.20 Msun` for microscopic $s = 3.0$ and shock-heated vs. `STATICALLY SUPPORTED AT 2.20 Msun` for Cold + $\Gamma_{\text{th}} \in \{1.50, 1.75, 2.00\}$), removing the "PROMPT COLLAPSE" and "FALSELY STABLE" wording.
    - Separately printed and asserted the unstable-branch ($n_c = 1.15\,n_{c,\max}$) linear radial-mode growth times attributed explicitly to their unstable model masses:
      - `s = 3.0 (beta-eq)`: `M_unst = 2.151 Msun (2.1507 Msun, MB=2.3656 Msun, R=11.98 km, nc=6.15 n0)`, `omega0^2 = -4.89e-04 km^-2`, `tau = 0.151 ms` (`0.1509 ms`).
      - `Shock-heated (T_max = 75.9 MeV at 2.85 n0)`: `M_unst = 2.162 Msun (2.1620 Msun, MB=2.3803 Msun, R=11.74 km, nc=6.64 n0)`, `omega0^2 = -5.78e-04 km^-2`, `tau = 0.139 ms` (`0.1388 ms`).
  - **`SOLUTION.md` (`## Result`, `## Derivation` Sec. 4, `## Verification`, `## Comparison with known results`) and `README.md`**:
    - Updated every mention of $2.20\,M_\odot$ to report **only static hydrostatic support** (absence of static equilibrium in microscopic QHC-T vs. static support in the hybrids) and attributed the linear growth times $0.151\,\text{ms}$ and $0.139\,\text{ms}$ separately and explicitly to the unstable $s = 3.0$ ($2.151\,M_\odot$) and shock-heated ($2.162\,M_\odot$) models.

### Request 2 — Present frequency shifts consistently as static radial and Cowling mode estimates (and explain both physical caveats)
- **Previous issue**: Several passages in `SOLUTION.md` (Result opening & item 4 heading, Claim, Which open part item 2, Derivation Sec. 4, Table 3 title/commentary, Comparison) referred to "post-merger kilohertz oscillation spectra", "post-merger kilohertz GW frequency shifts", or claimed Cowling modes "reliably track relative frequency shifts", without consistently framing all frequency shifts as static radial and Cowling mode estimates or highlighting that the profile derivative $dP/d\varepsilon$ along matched hybrid and varying-entropy profiles differs from a fluid element's adiabatic response.
- **Changes made**:
  - **`SOLUTION.md` (all sections) and `README.md`**:
    - Reframed every frequency-shift heading, summary, Table 3 title/note, and discussion consistently as **static radial ($F$-mode) and relativistic Cowling ($\ell = 2$ $f$-mode) mode estimates** (removing all phrasing that presented them as established post-merger gravitational-wave spectra or claimed Cowling modes "reliably track" GW shifts).
    - Explicitly stated both physical caveats in `## Result`, `## Claim`, `## Which open part`, `## Derivation` (Sec. 4), Table 3, and `## Comparison with known results`:
      1. The equilibrium-profile derivative $c_{s,\text{prof}}^2 = dP/d\varepsilon$ along matched Protocol A hybrid profiles ($P_{\text{hyb}} = P_{\text{cold}} + (\Gamma_{\text{th}} - 1)\varepsilon_{\text{th}}$ with pointwise-matched $\varepsilon_{\text{th}}$) and varying-entropy (or varying-$Y_e$) profiles (such as the shock-heated profile and tapered isentrope envelopes) can differ from a displaced fluid element's adiabatic response $(\partial P/\partial \varepsilon)_{s,Y_e}$ (or $c_{s,\text{ad,hyb}}^2 = [n_B dP_{\text{cold}}/dn_B + \Gamma_{\text{th}}(\Gamma_{\text{th}} - 1)\varepsilon_{\text{th}}]/(\varepsilon_{\text{hyb}} + P_{\text{hyb}})$).
      2. Static non-rotating radial and Cowling modes alone do not establish a post-merger gravitational-wave spectrum (which requires full 3+1D nonlinear GRHD simulations with differential rotation, neutrino transport, and metric-perturbed waveform extraction).
  - **`verify.py` (docstring, `[4C]`, `[4E]`)**:
    - Updated all headers and labels to state explicitly that $f_F$ and $f_{\ell=2}$ are static non-rotating radial and Cowling mode estimates evaluated with profile $dP/d\varepsilon$.
    - Added a quantitative diagnostic in `[4C]` measuring $\max|c_{s,\text{prof}}^2 - c_{s,\text{ad}}^2|$:
      - Shock-heated microscopic profile (varying $s, Y_e$): `max |cs2_prof - cs2_ad| = 0.0904` at $4.09\,n_0$ ($0.6499$ vs. $0.5595$).
      - Shock-heated Protocol A $\Gamma_{\text{th}} = 1.75$ hybrid: `max |cs2_prof - cs2_ad| = 0.0533`.
      - $s = 3.0$ Protocol A hybrids ($\Gamma_{\text{th}} = 1.50, 1.75, 2.00$): `max |cs2_prof - cs2_ad| = 0.0486, 0.0695, 0.0868`.

### Request 3 — Limit the general stability and causality claim (previously `SOLUTION.md` line 55) to the sampled diagnostics and report the fine-step $8.26\,\text{MeV}$ derivative at $(0.08\,\text{fm}^{-3}, 1\,\text{MeV}, Y_e = 0.05)$
- **Previous issue**: `SOLUTION.md` line 55 (`## Which open part`, item 1) claimed general thermal/mechanical/chemical stability and causality at arbitrary $(n_B, T, Y_e)$, and `verify.py` `[2]` computed $(\partial P/\partial n_B)_{T,Y_e}$ only via coarse-grid `np.gradient` (whose lower boundary $n_B = 0.08\,\text{fm}^{-3}$ used a one-sided step $\Delta n_B = 0.08\,\text{fm}^{-3}$ to $0.16\,\text{fm}^{-3}$), reporting a grid minimum of $25.05\,\text{MeV}$ while finer central steps at $(0.08\,\text{fm}^{-3}, 1\,\text{MeV}, Y_e = 0.05)$ give $8.26\,\text{MeV}$.
- **Changes made**:
  - **`verify.py` (`[2]`)**:
    - Added fine central-difference ($\Delta n_B = 2 \times 10^{-4}\,n_B$, $\Delta T = 2 \times 10^{-3}\,T$, $\Delta Y_e = 2 \times 10^{-4}$) stability and causality probes across 20 sampled points (the 12 Maxwell points plus 8 targeted low-density boundary and stiff-core points, explicitly including $(0.08\,\text{fm}^{-3}, 1.0\,\text{MeV}, Y_e = 0.05)$).
    - Verified and printed both the coarse-grid and fine-step values:

| Diagnostic | Before (coarse 336-pt `np.gradient` only) | After (coarse grid + 20 fine central-diff probes) |
|---|---|---|
| Coarse 336-pt grid $\min (\partial P/\partial n_B)_{T,Y_e}$ | $25.05\,\text{MeV}$ | $25.05\,\text{MeV}$ (explicitly noted as one-sided $\Delta n_B = 0.08\,\text{fm}^{-3}$ boundary step) |
| Fine central-diff at $(0.08\,\text{fm}^{-3}, 1\,\text{MeV}, Y_e = 0.05)$ | *(not checked)* | $(\partial P/\partial n_B)_{T,Y_e} = 8.2625\,\text{MeV}$ (**$8.26\,\text{MeV}$**), $c_v = 0.15555$, $\partial(\mu_Q+\mu_e)/\partial Y_e = 870.59\,\text{MeV}$, $c_{s,\text{ad}}^2 = 0.008770$ |
| 20-point fine-step probe span | *(not checked)* | $\min(\partial P/\partial n_B)_{T,Y_e} = 7.7434\,\text{MeV}$ at $(0.08\,\text{fm}^{-3}, 0\,\text{MeV}, 0.10)$ [$7.7672\,\text{MeV}$ at $T = 1\,\text{MeV}$]; $\min c_v(T>0) = 0.03495$ at $(4.0\,n_0, 1\,\text{MeV}, 0.30)$; $\min(\partial(\mu_Q+\mu_e)/\partial Y_e) = 326.81\,\text{MeV}$ at $(0.08\,\text{fm}^{-3}, 1\,\text{MeV}, 0.45)$; $c_{s,\text{ad}}^2 \in [0.008116, 0.70197]$ ($T > 0$ max $0.70107$ at $4.0\,n_0, 1\,\text{MeV}, 0.30$) |

    - Added explicit assertions verifying `abs(dPdn(0.08, 1.0, 0.05) - 8.2625) < 0.01`, `min(dP/dnB)_fine > 0`, and `0 < cs2_ad_fine < 1`, and printed that stability and causality checks apply strictly to the sampled diagnostics and barotropic tables.
  - **`SOLUTION.md` (`## Result`, `## Claim`, `## Which open part` item 1 [formerly line 55], `## Verification`, `## Comparison with known results`) and `README.md`**:
    - Strictly limited all stability and causality claims to the **sampled diagnostics** (coarse 336-point finite-$T$ grid, 20 fine central-difference probes, and built barotropic stellar tables), explicitly reporting both the coarse grid minimum ($25.05\,\text{MeV}$) and the fine-step value ($8.26\,\text{MeV}$ at $(0.08\,\text{fm}^{-3}, 1\,\text{MeV}, Y_e = 0.05)$, as well as the 20-point fine-step range), and stating clearly that global stability/causality outside the sampled diagnostics is not proved.

---

## Additional Primary-Source & Verification Fixes

1. **Primary-source bibliographic corrections (`SOLUTION.md` `## Sources` & `## Comparison with known results`)**:
   - Downloaded and verified the arXiv LaTeX sources of all 9 cited references (`1707.04966`, `2203.04528`, `1903.08963`, `2111.11919`, `1006.3315`, `1504.03982`, `1507.07874`, `2104.07226`, `2304.01971`) and updated the `## Sources` access note accordingly.
   - Corrected the Baym et al. (2018) DOI typo from `10.1088/1361-6333/aaae14` to **`10.1088/1361-6633/aaae14`**.
   - Corrected the description of Huang et al. (2022, `arXiv:2203.04528`, PRL 129, 181101) in `## Comparison with known results`: their BNS merger simulations evolved cold **QHC19** (QHC19B/*soft* and QHC19D/*stiff*, with $\Gamma_{\text{th}} = 2$ in production runs), not QHC21; extending to QHC21 and incorporating finite-temperature effects were stated in their Conclusions as open future work.
   - Refined the QHC21 benchmark notation to `QHC21 $D_\chi$` ($M_{\max} = 2.37\,M_\odot$, $R_{1.4} = 12.3\,\text{km}$) and NICER $R_{1.4} = 12.45 \pm 0.65\,\text{km}$ directly from `arXiv:2111.11919`.
2. **Runtime & cleanliness (`verify.py`, `README.md`)**:
   - Reused the `[4C]` equilibrium sequences in `[4E]` (computing $M = 2.20\,M_\odot$ directly during `[4C]` for the $s = 3.0$ and shock-heated hybrids) and pinned `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1` before `import numpy`, keeping total deterministic runtime of `python3 -I verify.py` at **`167.0 s`** (well under 5 minutes) with exit status `0`.
   - Synced `README.md` cleanly 1-for-1 to the revised `SOLUTION.md` so no outdated pre-revision claims remain.

3. **Independent Round-3 Audit Fixes**:
   - **Turning-point upper bound (`SOLUTION.md`, `README.md`, `verify.py [4C]`)**: Fixed the overstated `|\omega_0^2(n_{c,\max})| \le 7.3 \times 10^{-7}\,\text{km}^{-2}` claim across all 7 microscopic + 15 Protocol A hybrid sequences to the exact measured and printed bounds: $\max|\omega_0^2(n_{c,\max})| = 7.35 \times 10^{-7}\,\text{km}^{-2}$ (7 microscopic sequences) and $8.74 \times 10^{-7}\,\text{km}^{-2}$ (15 Protocol A hybrid sequences, all $< 10^{-5}\,\text{km}^{-2}$).
   - **Verbatim script reconciliation (`verify.py [2], [4C], [4E]`, `SOLUTION.md`, `README.md`)**: Printed 4-decimal unstable growth times `0.151 ms (0.1509 ms)` and `0.139 ms (0.1388 ms)` verbatim in `[4E]`; printed the shock-heated `max |cs2_prof - cs2_ad| = 0.0904` peak location and values (`4.09 n0`, `0.6499 vs. 0.5595`) in `[4C]` and aligned `SOLUTION.md` Sec. 4 to match; printed and asserted `min(c_v, T>0) = 0.03495` and `min(dmu/dYe) = 326.81 MeV` across the 20 fine-step probes in `[2]`; replaced `Global 3D pion bound` with `Sampled 3D pion bound`.
   - **Analytic-guarantee precision & bibliography (`SOLUTION.md`, `README.md`)**: Qualified the analytic positivity statements for $s_{\text{bar}}$ and $c_{v,\text{bar}}$ in `## Result` item 1 and `## Comparison with known results` item 1 with `(given s_H, s_Q > 0 and c_{v,H}, c_{v,Q} > 0)` to match `## Which open part` and `## Derivation`; aligned Ref. 2 (Huang et al. 2022) to the exact published PRL title (*Merger and Postmerger...*) and Ref. 6 (Constantinou et al. 2015b) to the full Ann. Phys. page span `533–555` verified via `doi.org` CSL JSON.
