# Revision Summary (`CHANGES.md`) — PC-004768 (Revision Round 2 of Issue `#11944`)

This document records how Revision Round 2 addresses both reviewer requests from `<!-- pc-intake:revision-2 -->` on Physics Commons Issue `#11944`, preserves all Revision Round-1 corrections (withdrawal of the earlier Kantzas et al. `21%` error claim and dropping of simulation-reproduction claims), repairs source-title metadata discrepancies, updates `README.md`, and supplies clean replacement text for the GitHub issue fields so no stale Round-0/Round-1 text remains.

---

## Response to Reviewer Request 1 (Round 2) — Withdrawal of Hand-Set `f_lat = 0.75` and Hypothesis Framing for `arXiv:2609.02533`

**Verbatim Reviewer Request 1:**
> 1. Please derive or withdraw f_lat = 0.75 (SOLUTION.md, Theorem 2A disagreement with arXiv:2609.02533; set by hand in verify.py Sec. 1): your quoted spine flux drop (1.56 to 1.36 x 10^43 erg/s) divided by your 24.7-37.2% kinetic loss (of the 87.1% initial kinetic share) gives about 0.40-0.60, which leaves f_int near 22-32% and not 18-21%. Unless this is closed by a calculation, please state the cause of the mismatch as a hypothesis.

**Changes made across `SOLUTION.md`, `verify.py`, and `README.md`:**
- **Completely withdrew** the hand-set `f_lat = 0.75` (`f_lat_diag = 0.75`) and the resulting `18.3%–21.0%` open-spine diagnostic from `verify.py` (Section 1.3), `SOLUTION.md` (`## Result`, Theorem 2A, `## Verification`, `## Comparison with known results`), and `README.md`.
- **Directly extracted the exact vector curves of Longo et al. (2026, `arXiv:2609.02533`) Fig. 8 (`fluxes8.4pc.pdf`, half-cylinder $r \le 8.4\,\mathrm{pc}$)** and implemented a **zero-parameter** open-spine budget check in `verify.py` Section 1.3:
  - Exact Fig. 8 spine fluxes: $t = 0.065\,\mathrm{kyr}$ gives $L_U(0) = 1.721\times 10^{42}\,\mathrm{erg\,s^{-1}}$ ($11.0\%$), $L_{E_k}(0) = 1.389\times 10^{43}\,\mathrm{erg\,s^{-1}}$ ($89.0\%$), $L_{\rm spine}(0) = 1.561\times 10^{43}\,\mathrm{erg\,s^{-1}}$; late-time mean ($t = 11.0\text{--}12.45\,\mathrm{kyr}$) gives $L_U = 2.304\times 10^{42}\,\mathrm{erg\,s^{-1}}$ ($+33.9\%$, peaking at $2.642\times 10^{42}$ at $t = 9.39\,\mathrm{kyr}$), $L_{E_k} = 1.130\times 10^{43}\,\mathrm{erg\,s^{-1}}$ ($-18.6\%$ of $L_{E_k}(0)$, $-16.57\%$ of $L_{\rm spine}(0)$), and $L_{\rm spine} = 1.361\times 10^{43}\,\mathrm{erg\,s^{-1}}$ (exact drop $\delta_{\rm lat} = 12.83\%$; simulated $L_U/L_{\rm spine}(0) = 14.8\%$, $L_U/L_{\rm spine} = 16.9\%$).
  - **Confirming the reviewer's exact arithmetic:** Dividing Fig. 8's $12.83\%$ spine-flux drop by our 1D closed-tube kinetic loss ($24.7\%\text{--}37.2\%$ of the $87.1\%$ initial kinetic share, i.e., $|\Delta f_{\rm kin}| = 21.5\%\text{--}32.4\%$ of $L_{j,0}$ at $\chi = 0.25\text{--}0.50$) yields an implied lateral fraction **$f_{\rm lat,1D} = 0.396\text{--}0.597$** ($\approx 0.40\text{--}0.60$, NOT `0.75`), leaving a residual internal-energy fraction of **$f_{\rm int} = 21.6\%\text{--}32.5\%$** of $L_{j,0}$ (and $24.7\%\text{--}37.3\%$ of the reduced spine flux $1.361\times 10^{43}\,\mathrm{erg\,s^{-1}}$)—still above Longo et al.'s simulated $15\text{--}20\%$.
  - Noted transparently that inside Fig. 8 itself the simulated kinetic loss ($-16.57\%$ of $L_{\rm spine}(0)$, with $\Delta L_{\rm spine}/\Delta L_{E_k} = 0.774$) is smaller than our 1D homogeneous-mixing kinetic loss ($-21.5\%\text{ to }-32.4\%$).
- **Explicitly stated the cause of the mismatch as a hypothesis:** Because closing the remaining gap ($21.6\%\text{--}32.5\%$ vs $15\text{--}20\%$) requires integrating the 3D `RATPENAT` velocity, pressure, and tracer fields, `SOLUTION.md` and `README.md` now state the cause of the mismatch explicitly as a **hypothesis** (lateral energy escape across the open $r = 8.4\,\mathrm{pc}$ spine boundary, incomplete 3D transverse mixing across the $16\,\mathrm{pc}$ box leaving dense slow cometary tails alongside an unmixed spine, and non-zero initial axial momentum of diverted shear-layer gas from Sec. 3.1 of `arXiv:2609.02533`).

---

## Response to Reviewer Request 2 (Round 2) — Stating the Factor-of-2 Difference from `arXiv:2606.12356` as Unresolved

**Verbatim Reviewer Request 2:**
> 2. Please correct the statement in Theorem 2C (and in the Result and comparison sections) that the shear layer and non-equilibrium effects account for, or explain, the factor-of-2 difference from arXiv:2606.12356: your own sheared-power run still gives z(0.9c) = 1029 pc at r_cs = 0.5 kpc against about 570 pc, and the non-equilibrium effect is not computed. Stating the cause as unresolved, or showing a calculation that closes the gap at both radii, would settle it.

**Changes made across `SOLUTION.md`, `verify.py`, and `README.md`:**
- **Removed every statement** in `## Result`, Theorem 2C (`## Derivation`), `## Verification`, `## Comparison with known results`, `verify.py`, and `README.md` asserting that the $\mathrm{sech}((r/R_j)^8)$ shear layer and/or non-equilibrium 1D($r$) dynamics "account for", "explain", "drive", or "diagnose" the factor-of-$\sim 1.8\text{--}2\times$ disagreement with Fichet de Clairfontaine et al. (2026, `arXiv:2606.12356`).
- **Explicitly stated the cause of the factor-of-2 difference as unresolved within our 1D equilibrium-pressure ODE** across all sections, backed by exact Fig. 3 marker extraction (`dyn_rcs.pdf` Fig. 3 right: $443\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$, $576\,\mathrm{pc}$ at $r_{c,s}=0.5\,\mathrm{kpc}$, cliff $344\text{--}450\,\mathrm{pc}$; `dyn_L.pdf` Fig. 3 left: $\approx 538\,\mathrm{pc}$ at $1.0\,\mathrm{kpc}$, $851\,\mathrm{pc}$ at $0.5\,\mathrm{kpc}$, survival above $\approx 1.24\times 10^{43}$ / $2.3\text{--}3.3\times 10^{43}\,\mathrm{erg\,s^{-1}}$) and three zero-tuning 1D sensitivity checks in `verify.py` Section 1.5:
  1. *$\mathrm{sech}((r/R_j)^8)$ radial shear-layer partial check (`arXiv:2010.10234` Sec. 2.2.1):* Retained strictly as a partial sensitivity check, explicitly noting that evaluating the 1D ODE at $0.650\times 10^{43}\,\mathrm{erg\,s^{-1}}$ and $\Gamma_0 = 4.34$ (fixed $P_{a,0}, w_0$, giving $R_0 = 1.087\,\mathrm{pc}$) shifts $z(0.9c)$ to $545.4\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$ **but still leaves $z(0.9c) = 1029.4\,\mathrm{pc}$ at $r_{c,s}=0.5\,\mathrm{kpc}$ against $576\,\mathrm{pc}$ in Fig. 3 right** ($851\,\mathrm{pc}$ in Fig. 3 left).
  2. *Komissarov et al. (2015, `arXiv:1504.07534`) 1D($r,t$) cylindrical integral check:* Newly added to `verify.py` Section 1.5; replacing steady axial momentum conservation with the cross-section-integrated time-dependent cylindrical RMHD equations ($t = z/c$) under Bennett equilibrium gives $z(0.9c) = 957.0\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$ and $> 2000\,\mathrm{pc}$ ($\beta = 0.9374$) at $r_{c,s}=0.5\,\mathrm{kpc}$, confirming the $t = z/c$ mapping alone does not close the gap.
  3. *Choi & Wiita (2010) multi-species EOS check:* Newly added to `verify.py` Section 1.5; mixing protons into a pure-pair jet lowers $\zeta(w)$ at $w = 3.49$ to $0.881\,\zeta_{\rm pair}$ ($X_b = 0.70$) and $0.928\,\zeta_{\rm pair}$ (pure $e^- p$), which slightly reduces $A(\beta)$ and lengthens $z(0.9c)$ rather than closing the gap.
  4. Explicitly noted that radially resolved, non-equilibrium 1D($r,t$) RMHD PDE dynamics are **not computed here**, leaving the cause of the factor-of-2 difference **unresolved**.

---

## Old vs. New Summary Table (Round 1 $\to$ Round 2)

| Item | Round-1 Submission (`files/PC-004768/previous/`) | Round-2 Revised Submission (`submission/PC-004768/`) |
|---|---|---|
| `arXiv:2609.02533` lateral escape fraction `f_lat` | Hand-set `f_lat_diag = 0.75` in `verify.py`, yielding `18.3%–21.0%` | **Withdrawn completely.** Exact zero-parameter Fig. 8 spine-flux drop ($1.561 \to 1.361\times 10^{43}\,\mathrm{erg\,s^{-1}}$, $-12.83\%$) divided by 1D kinetic loss ($21.5\%\text{--}32.4\%$ of $L_{j,0}$) gives $f_{\rm lat,1D} = 0.396\text{--}0.597$ and residual $f_{\rm int} = 21.6\%\text{--}32.5\%$ of $L_{j,0}$ ($24.7\%\text{--}37.3\%$ of reduced $L_{\rm spine}$) |
| `arXiv:2609.02533` cause of mismatch | Stated lateral escape "resolves the physical cause" | Explicitly stated as a **hypothesis** (open-boundary lateral escape + incomplete 3D transverse mixing across $16\,\mathrm{pc}$ + non-zero shear inflow momentum) |
| `arXiv:2606.12356` cause of $\sim 2\times$ disagreement | Stated shear layer and non-equilibrium effects "account for" / "diagnose" / "drive" the factor-of-2 difference | Explicitly stated as **unresolved** within our 1D equilibrium-pressure ODE; $\mathrm{sech}(r^8)$ run kept only as a partial sensitivity check ($545.4\,\mathrm{pc}$ at $1.0\,\mathrm{kpc}$, still $1029.4\,\mathrm{pc}$ vs $576\,\mathrm{pc}$ at $0.5\,\mathrm{kpc}$); added Komissarov+15 1D($r,t$) integral test ($957.0\,\mathrm{pc}$ / $>2000\,\mathrm{pc}$) and Choi–Wiita EOS check ($\zeta/\zeta_{\rm pair} = 0.881\text{--}0.928$) |
| `arXiv:2606.12356` Fig. 3 reference values | Approximate visual readings (`~440 pc`, `~570 pc`, cliff `370–450 pc`) | Exact vector-extracted Fig. 3 values: Fig. 3 right (`443 pc`, `576 pc`, cliff `344–450 pc`), Fig. 3 left (`~538 pc`, `851 pc`, survival `~1.24e43` / `~2.3–3.3e43 erg/s`) |
| Source title verification (`## Sources`) | Wrong title on `arXiv:2611.21401` (flagged by intake check), minor title mismatches on `2603.10122` & `2405.16624`, missing 5th author on `2202.11174` | All 25 sources verified verbatim against arXiv API/Crossref (`2611.21401`, `2603.10122`, `2405.16624`, `2202.11174`, `2606.12356` fixed; added `2412.07945` and `1504.07534`) |
| Pillar 2 synchrotron absorption $\zeta_V(2.5)$ | Copied Dexter (2016) `Ga_I(0)` typo missing factor $(p+2)/(p+1)$: $\zeta_V(2.5) = 1.7045 < \epsilon_V(2.5)$, giving $\Phi_{\rm SSA}=0.885$, $|V_{\rm int}/I|=0.513\%$ ($6.42\times$), $M_{\rm rot}/(\ell_{\rm rel}f_{\rm net}) > 8.34\times 10^{21}\,\mathrm{g}\,\delta^{-2}$ | **Fixed during independent audit:** Enforced exact identity $\zeta_V(p) = \epsilon_V(p+1)$ ($\zeta_V(2.5)=2.1914 > \epsilon_V(2.5)$, restoring optically thick sign reversal), giving $\Phi_{\rm SSA}=0.853$, $|V_{\rm int}/I|=0.494\%$ ($6.18\times$), $M_{\rm rot}/(\ell_{\rm rel}f_{\rm net}) > 8.03\times 10^{21}\,\mathrm{g}\,\delta^{-2}$, and for $f_{\rm net}\ge 0.5$: $\langle B_\parallel\rangle < 9.7\,\mathrm{mG}$ ($M_{\rm rot} > 4.02\times 10^{21}\,\mathrm{g}$) or $\ell_{\rm rel} < 0.32$ ($\eta_{e,\rm rel} > 3.09$) |
| `README.md` & `SOLUTION.md` verbatim verification | No updated `README.md` in Round 1 (pinned README was still Round 0 with withdrawn Kantzas 21% claim); no verbatim `verify.py` stdout or top `# Title` in `SOLUTION.md` | Added top `# PC-4768: ...` title and updated `README.md` explicitly superseding all earlier READMEs; pasted verbatim stdout of `(cd /tmp && python3 -W error /workspace/submission/PC-004768/verify.py)` (`7.51 s`, exit `0`) into `SOLUTION.md`; sized GitHub issue fields below truncation caps |

---

## Updated GitHub Issue Fields (for Syncing Issue `#11944`)

Because the live GitHub Issue `#11944` still contains stale Round-0 fields (including the old title mentioning the withdrawn Kantzas `21%` error, truncated `Which open part` / `Earlier submissions` / `Result` / `Sources used` blocks, old `Claim: improvement of the published record`, and the old `2611.21401` title), the clean replacement fields below are fully aligned with Revision Round 2 and sized strictly under GitHub's caps (`Which open part < 1500`, `Earlier submissions < 2500`, `Result < 3500`, `Sources < 3000`):

### Title
`[PC-4768] Solution: Conservation-law entrainment dynamics, magnetic choking, and 4-Stokes pair-content bounds in relativistic jets`

### Which open part
Addresses both open questions of **PC-4768**—pair/baryon particle and energy-flux fractions along relativistic jets, and entrainment-driven deceleration/disruption regimes—with exact conservation-law theorems, 4-Stokes radiative-transfer bounds, and direct simulation/observational comparisons through late 2026:
- **Entrainment & disruption:** Replaces Hubbard & Blackman's (2006) $1/\Gamma_0$ estimate with exact RMHD criteria for three-stage composition crossovers (Theorem 1), heating/cooling separatrix $w_0=\Gamma_0$ (Theorem 2A), and $M_A=1$ magnetic choking (Theorem 2B); reconciles magnetisation conventions between Chatterjee+19 (`1904.03243`) and Kantzas+23 (`2301.06382`); and provides a 1D Bennett RMHD baseline (Theorem 2C) while explicitly documenting unresolved $\sim 1.8\text{--}2\times$ disagreements with radially resolved (`2606.12356`) and 3D open-boundary (`2609.02533`) simulations.
- **Transient XRB pair bounds:** Extends Hughes+26 (`2607.05182`/`stag1283`) via exact SSA+RM Doppler beaming, helical approaching–receding Faraday asymmetry, and 4-Stokes circular-polarization bounds on hidden cold pairs and $\ell_{\rm rel}$.

*Still open:* Direct horizon-scale pair/baryon measurements ($<100\,r_g$), multi-D non-equilibrium RMHD closures for the $2\times$ gaps with `2606.12356`/`2609.02533`, simultaneous multi-band spectropolarimetry + polarimetric VLBI, and separating base vs entrained baryons in blazars.

### Earlier submissions
None (Issue `#11944` is the sole Physics Commons submission on PC-4768; this is Revision Round 2 of `#11944`).

### Result
RMHD conservation-law and 4-Stokes transfer framework for jet pair/baryon content and entrainment (`verify.py`, `7.51 s`, exit `0`):
1. **RMHD entrainment, crossovers & choking:**
   - Reconciles Chatterjee+19 (`1904.03243`, cold $\sigma_{\rm CLTM}=F_{\rm EM}/F_K$) with Kantzas+23 (`2301.06382`): $\mu=\gamma(1+h+\sigma_{\rm CLTM})=5.882$ vs Eq. (38) $5.839$ ($+0.73\%$ at $x=1.405$, RMS $4.92\%$), flagging only the Sec. 2 hot-magnetisation notation mismatch ($\sigma_c=(1+h)\sigma_h$).
   - **Theorem 1:** Pure-pair jets entraining cold H cross rest-mass parity ($X_b=1/2,\eta_e=1836.15$) at $\chi_{\rm mass}=1.001090$, hot-lepton energy parity ($\mathcal{R}_E=1,\eta_{e,\rm eq}=12.43$, Sikora+20 FR II) at $\chi_E=160.67$, and number/Faraday parity ($\eta_e=2,\ell=1/2$) at $\chi_{\rm num}=1837.15$ ($3.264$ decades).
   - **Theorem 2A:** Exact $\mathrm{d}\ln w/\mathrm{d}\Lambda=\Gamma(\Gamma-w)/(1+\Lambda_0+\Lambda)$ proves heating/cooling separatrix $w_0=\Gamma_0$, deceleration at $\Lambda_{\rm dec}\simeq(2\Gamma_0^2)^{-1}$, and sonic disruption at $\Lambda_{\rm sonic}=1.122\text{--}1.456$. For Longo+26 (`2609.02533`, $w_0=1.0593,f_{\rm kin,0}=87.1\%$), 1D closed-tube $f_{\rm int}=34.4\%\text{--}45.3\%$ ($\chi=0.25\text{--}0.50$) overshoots simulated $15\text{--}20\%$ by $\sim 2\times$; subtracting Fig. 8's $12.83\%$ drop ($1.561\to 1.361\times 10^{43}\,\mathrm{erg\,s^{-1}}$) gives $f_{\rm lat,1D}=0.396\text{--}0.597$ and leaves $f_{\rm int}=21.6\%\text{--}32.5\%$ of $L_{j,0}$ ($24.7\%\text{--}37.3\%$ of reduced $L_{\rm spine}$). Cause is stated as a **hypothesis** (escape across $r=8.4\,\mathrm{pc}$, incomplete 3D mixing, shear momentum).
   - **Theorem 2B:** Magnetized cubic & saddle-node **Magnetic Choking Wall** at $M_{A,c}=1$: $\Lambda_{\rm choke}/(1+\Lambda_0)=(2u+1)^{3/2}/(3\sqrt{3}\,u)-1$ ($0.07160\to 0.00121$ for $\sigma_{h,0}=1\to 10$), $(\partial\beta/\partial\psi_B)_\Lambda<0$.
   - **Theorem 2C:** 1D Bennett ODE gives $L_{j,\rm crit}^\star=7.90\times 10^{42}\text{--}1.60\times 10^{43}\,\mathrm{erg\,s^{-1}}$, **disagreeing by $\sim 1.8\text{--}2\times$ at $10^{43}\,\mathrm{erg\,s^{-1}}$** with Fichet+26 (`2606.12356`): $z(0.9c)=905.4\,\mathrm{pc}$ ($r_{c,s}=1.0\,\mathrm{kpc}$) and $>2\,\mathrm{kpc}$ ($\beta=0.9366,0.5\,\mathrm{kpc}$) vs $\sim 500\,\mathrm{pc}$ in text ($443/576\,\mathrm{pc}$ Fig. 3 right; $538/851\,\mathrm{pc}$ left). **Cause remains unresolved** in 1D (partial $\mathrm{sech}(r^8)$ run leaves $1029.4\,\mathrm{pc}$ at $0.5\,\mathrm{kpc}$; Komissarov+15 1D($r,t$) gives $957.0\,\mathrm{pc}$/$>2\,\mathrm{kpc}$; Choi–Wiita EOS lowers $\zeta$ $7\text{--}12\%$; 1D($r$) PDEs not computed).
2. **Swift J1727.8$-$1613 (`2607.05182`/`stag1283`):** Exact SSA+RM beaming $M_{\rm rot}\propto\delta^{-13/6}$ ($p=2.5$, up to $48\times$ receding); helical Faraday asymmetry ($R_{\rm peak}=0.616,0.875<1$; $R_\sigma=1.62,2.76>1$; $\mathcal{A}_\phi=2.64,3.16>1$) falsifying constant-mass ballistic flux-frozen pairs; exact 4-Stokes conversion capping hidden cold pairs at $\eta_{e,\rm cold}<294.6\text{--}416.7$ ($X_b>81.5\%\text{--}86.2\%$, $\mathcal{D}=0.05\text{--}0.10,\theta_B=45^\circ,\delta=1$); and $6.18\times$ intrinsic Stokes-$V$ excess (exact $\zeta_V(2.5)=\epsilon_V(3.5)=2.1914$) giving equipartition- and $p$-independent bound $M_{\rm rot}/(\ell_{\rm rel}f_{\rm net})>8.03\times 10^{21}\,\mathrm{g}\,\delta^{-2}$.
3. **Synthesis:** 11 AGN/XRB jet benchmarks mapped onto $(\eta_e,X_b,\mathcal{R}_E,\Lambda,\sigma_h)$.

### Claim
partial result

### Sources used
1. Matthews+ (2020), *Particle acceleration in astrophysical jets*, New Astron. Rev. 89, 101543 — https://arxiv.org/abs/2003.06587
2. Blackman & Lebedev (2022), *Persistent mysteries of jet engines, formation, propagation, and particle acceleration: have they been addressed experimentally?*, New Astron. Rev. 95, 101661 — https://arxiv.org/abs/2009.08057
3. Kantzas+ (2023), *Exploring the role of composition and mass-loading on the properties of hadronic jets*, MNRAS 520, 6017 — https://arxiv.org/abs/2301.06382
4. Chatterjee+ (2019), *Accelerating AGN jets to parsec scales using general relativistic MHD simulations*, MNRAS 490, 2200 — https://arxiv.org/abs/1904.03243
5. Hughes+ (2026), *Spectropolarimetric detection of baryonic mass loading in a transient relativistic jet: application to the black hole X-ray binary Swift J1727.8-1613*, MNRAS 551, stag1283 — https://arxiv.org/abs/2607.05182
6. Fichet de Clairfontaine+ (2026), *Stellar mass loading drives dissipation and reacceleration in AGN jets: Explaining VLBI-Gaia offsets and constraining jet power*, A&A 711, A227 — https://arxiv.org/abs/2606.12356
7. Longo+ (2026), *Stars as triggers of interstellar gas entrainment in relativistic jets*, A&A — https://arxiv.org/abs/2609.02533
8. Anglés-Castillo+ (2021), *On the deceleration of Fanaroff-Riley Class I jets: mass loading of magnetized jets by stellar winds*, MNRAS 500, 1512 — https://arxiv.org/abs/2010.10234
9. Fichet de Clairfontaine+ (2025), *Dynamic and Radiative Implications of Jet-Star Interactions in AGN Jets*, A&A 693, A270 — https://arxiv.org/abs/2412.07945
10. Komissarov+ (2015), *Stationary Relativistic Jets*, ComAC 2, 9 — https://arxiv.org/abs/1504.07534
11. Praharaj+ (2026), *Conditions for mass-loading: Investigating jet-disk material exchange in strongly magnetised accretion flows* — https://arxiv.org/abs/2611.21401
12. Cowie & Fender (2026) — https://arxiv.org/abs/2606.11307
13. Chow+ (2026) — https://arxiv.org/abs/2603.10122
14. Medvedev & Zdziarski (2026) — https://arxiv.org/abs/2602.00313
15. Zdziarski+ (2025) — https://arxiv.org/abs/2504.20962
16. Carotenuto+ (2024) — https://arxiv.org/abs/2405.16624
17. Zdziarski & Heinz (2024) — https://arxiv.org/abs/2403.15252
18. Zdziarski & Egron (2022) — https://arxiv.org/abs/2207.07864
19. Zdziarski+ (2022) — https://arxiv.org/abs/2202.11174
20. Sikora+ (2020) — https://arxiv.org/abs/2004.03606
21. Dexter (2016) — https://arxiv.org/abs/1602.03184
22. Laing & Bridle (2014) — https://arxiv.org/abs/1311.1015
23. Ghisellini (2012) — https://arxiv.org/abs/1205.0549
24. Homan+ (2009) — https://arxiv.org/abs/0902.0810
25. Hubbard & Blackman (2006) — https://arxiv.org/abs/astro-ph/0604585
