# Changes in Revision of PC-000089 (Issue #11486)

This revision addresses all three points raised by the reviewers on Physics Commons issue `#11486` (`revision-1`), updates `verify.py` to independently compute and assert every reviewer diagnostic, and audits all primary sources and claims across `SOLUTION.md`.

---

## Request 1: Cold-gas cap behind the 21/21 "guaranteed energy-conserving" claim

**Reviewer request:**
> 1. Please either justify the cold-gas cap behind the 21/21 'guaranteed energy-conserving' result or withdraw the guarantee. Recycled gas keeps arriving after the first collapse: using your own routines with 35 Myr of accumulation (the quiet part of your 5-of-40 Myr cycle), only 14 of 21 galaxies pass, and the 3.4e9 Msun molecular mass you cite for RUBIES-UDS-QG-z7 gives t_worst/t_flow of about 6e-4. A justification would need to show what removes the accumulating gas and why the wind never meets the observed reservoir.

**Resolution & exact changes:**
- **Withdrawn claim:** The unconditional `"21/21 guaranteed energy-conserving"` claim and `"Exclusion of Momentum-Driven Maintenance"` framing have been **withdrawn** throughout `SOLUTION.md` and `verify.py`. Because recycled gas continues arriving after $t_{\rm cat}$ and observed systems retain $10^9\text{--}10^{10}\,M_\odot$ cold reservoirs, an unconditional cold-gas cap at $M_{\rm cat}$ cannot be justified generically.
- **New exact conditional regime map & critical cold-gas mass $M_{\rm cold,crit}$:**
  - Derived and verified in `verify.py` the exact FGQ12 critical entrained cold-gas mass $M_{\rm cold,crit}(R_s, L_{\rm AGN}) = (f_{\rm mix}^{\rm cool} - 1) M_{\rm sw} \propto R_s^{5/3} L_{\rm AGN}^{1/3} C^{-2/3} \bar{g}_B^{-2/3}$ ($2.35\times 10^7\text{--}1.05\times 10^9\,M_\odot$, median $1.59\times 10^8\,M_\odot$ at $R_s = R_e$, $L = L_{\rm pk}$) and maximum energy-conserving core accumulation time $t_{\rm max,EC}^{\rm core} \equiv M_{\rm cold,crit}/\dot{M}_{\rm core} = 11.5\text{--}4672.8\,\mathrm{Myr}$ (median $60.3\,\mathrm{Myr}$), added explicitly as columns in the main 21-galaxy table.
  - **Regime A (first-collapse mass $M_{\rm cold} = M_{\rm cat}$, zero residual ISM):** **21/21** pass ($t_{\rm worst}/t_{\rm flow} = 2.38\text{--}50587$, median $5.55$), now stated explicitly as *conditional* on immediate AGN triggering at $t \le t_{\rm cat}$ before further gas accumulates and on the shock never encountering an extended/residual cold reservoir.
  - **Regime B (35 Myr quiet-phase accumulation, Taylor et al.'s quiet interval):** Reproduced and asserted in `verify.py`: only **14/21** galaxies pass for $\dot{M}_{\rm core}\times 35\,\mathrm{Myr}$ at fiducial $\bar{g}_B = 1.2$ (**15/21** at $\bar{g}_B = 1.0$; **13/21** for $M_{\rm cat} + \dot{M}_{\rm core}\times 35\,\mathrm{Myr}$; **6/21** if all galactic recycled gas $\dot{M}_{\rm rec}\times 35\,\mathrm{Myr}$ enters the shock at $R_e$). Explicitly listed all **7 failing compact cores** and their exact values:
    - RUBIES-UDS-QG-z7: $t_{\rm worst}/t_{\rm flow} = 0.19$, $t_{\rm max,EC}^{\rm core} = 11.5\,\mathrm{Myr}$ ($M_{35,\rm c} = 7.68\times 10^7$ vs $M_{\rm crit} = 2.51\times 10^7\,M_\odot$)
    - GS-9209: $0.29$, $15.4\,\mathrm{Myr}$ ($7.26$ vs $3.20\times 10^7\,M_\odot$)
    - EXCELS-109760: $0.49$, $21.8\,\mathrm{Myr}$ ($14.20$ vs $8.84\times 10^7\,M_\odot$)
    - JADES-1397: $0.50$, $22.0\,\mathrm{Myr}$ ($3.74$ vs $2.35\times 10^7\,M_\odot$)
    - RUBIES-EGS-QG-1: $0.78$, $29.6\,\mathrm{Myr}$ ($28.93$ vs $24.47\times 10^7\,M_\odot$)
    - EXCELS-39063: $0.79$, $29.9\,\mathrm{Myr}$ ($7.31$ vs $6.25\times 10^7\,M_\odot$)
    - JADES-8290: $0.85$, $31.5\,\mathrm{Myr}$ ($5.55$ vs $4.99\times 10^7\,M_\odot$)
  - **Regime C (meeting observed massive cold reservoirs):** Reproduced and asserted in `verify.py` that RUBIES-UDS-QG-z7's central $M_{\rm mol} = 3.40\times 10^9\,M_\odot$ shocked at $R_s = R_e = 0.209\,\mathrm{kpc}$ yields **$t_{\rm worst}/t_{\rm flow} = 6.36\times 10^{-4}$** ($1.17\times 10^{-4}$ for total $1.05\times 10^{10}\,M_\odot$; $1.94\times 10^{-3}$ even at $L_{\rm ext}/f_{\rm duty}$), deeply radiative/momentum-conserving. Also evaluated larger shock radii $R_s = 0.86, 2.07, 3.00, 8.00\,\mathrm{kpc}$, showing $t_{\rm worst}/t_{\rm flow} = 0.022, 0.20, 0.50, 5.77$ (remaining radiative across the entire $R_{\rm cav}$ to $3.0\,\mathrm{kpc}$ ALMA half-beam range, and passing $>1$ at $R_e$ only if the entrained fraction is $f_{\rm ent} < 0.74\%$). Similarly computed GS-9209 at its $3\sigma$ ALMA upper limit ($2.10\times 10^9\,M_\odot$): $t_{\rm worst}/t_{\rm flow} = 1.88\times 10^{-3}$ ($f_{\rm ent,crit} = 1.52\%$).
  - Softened the momentum-driven maintenance conclusion from absolute `"exclusion"` to `"strong tension with X-ray non-detections and BH-mass constraints"` with explicit caveats (obscuration, displacement vs full-halo unbinding) and stated clearly the physical conditions required if fast winds maintain quiescence (cycles $< t_{\rm max,EC}^{\rm core}$, low entrainment $f_{\rm ent} \lesssim 1\%$ via polar venting, or non-spherical jet/radio-mode heating).

---

## Request 2: Restatement of what the closed one-zone cooling calculation shows

**Reviewer request:**
> 2. Please restate what the cooling calculation shows: it adds gas to a closed one-zone core with no outflow or sink, so collapse follows for any heating rate (all 21 cores still collapse with 100 times the heating), which means it gives a cooling time conditional on trapping and is not an independent demonstration that stellar feedback fails.

**Resolution & exact changes:**
- **Explicit restatement throughout `SOLUTION.md`:** Removed every phrasing implying the cooling ODE independently demonstrates that stellar feedback fails. Explicitly stated that the **energetic/virial trapping condition** ($\dot{E}_{\rm AGB}/\dot{E}_{\rm bind}^* = 1/4$, $\sigma_{\rm crit,0}$, $\chi_N < 1$ in 16/21, $\chi_{<R_e} < 1$ in 19/21, $r_{\rm trap} > 0$ in 21/21 under field DTD / 15/21 under cluster DTD) is the sole basis for gravitational trapping, whereas the closed one-zone ODE computes a **cooling timescale conditional on trapping (zero outflow/sink)**.
- **Added and asserted the $100\times$ heating closed-box test in `verify.py` and `SOLUTION.md`:**
  - Verified that **all 21/21** cores still collapse at $100\times$ fiducial heating—in **$27.71\text{--}524.59\,\mathrm{Myr}$** (median $119.08\,\mathrm{Myr}$; all $\le 600\,\mathrm{Myr}$) for DB06 cooling and **$117.18\text{--}2248.57\,\mathrm{Myr}$** (median $520.14\,\mathrm{Myr}$) for pure free-free cooling.
  - Derived and verified the exact analytical pure-Bremsstrahlung scaling $t_{\rm cat,ff}(H) \propto H^{1/2}$ (since $\Lambda_{\rm ff} \propto T^{1/2}$ is thermally stable and follows the quasi-steady balance $T \propto H^2/t^4$), confirmed numerically by $t_{\rm cat,ff}(100\times)/t_{\rm cat,ff}(1\times) = 9.90\text{--}9.96$ vs $\sqrt{100} = 10$.
- **Added open-box venting bifurcation analysis (`solve_cooling_ode(..., t_vent_myr=...)` and `open_box_venting_threshold`):**
  - Adding a venting sink $-M_{\rm hot}/t_{\rm vent}$ yields an exact saddle-node bifurcation at $t_{\rm vent,crit} = 1.39\text{--}27.64\,\mathrm{Myr}$ (median $6.74\,\mathrm{Myr}$), which is $8.7\text{--}16.5\times$ (median $11.2\times$) longer than the free sound-crossing time $t_{\rm sound} = r_{\rm core}/c_s(T_{\rm inj}) = 0.11\text{--}2.62\,\mathrm{Myr}$ (median $0.69\,\mathrm{Myr}$).
  - Verified numerically on GS-9209 ($t_{\rm vent,crit} = 3.98\,\mathrm{Myr}$, $t_{\rm sound} = 0.29\,\mathrm{Myr}$): setting $t_{\rm vent} = t_{\rm sound}$ or $0.8\,t_{\rm vent,crit}$ produces hot steady states ($T = 2.31\times 10^7\,\mathrm{K}$ and $1.26\times 10^7\,\mathrm{K}$, zero collapse over $500\,\mathrm{Myr}$), while $1.2\,t_{\rm vent,crit}$ collapses in $16.40\,\mathrm{Myr}$—cleanly separating energetic trapping from conditional radiative collapse.

---

## Request 3: Scaling headline claims and exact quantitative comparison to Oh et al. (2026)

**Reviewer request:**
> 3. Please scale the headline claims to the estimates: remove 'zero-free-parameter' (several parameters are chosen) and the statement that the results directly resolve four open questions, and replace 'simultaneously matches' the Oh et al. outflows with the actual comparison, including the z=2-3 bin where 29.5 Msun/yr is observed against 7.9 to 12.7 predicted and the much wider spread of M_cat than of the observed outflow masses.

**Resolution & exact changes:**
- **Removed `"zero-free-parameter"` and `"zero-parameter"` everywhere** across `SOLUTION.md` and `verify.py`. Added an explicit **Adopted Model Parameters table** in `## Derivation` listing every fixed/chosen model parameter ($\epsilon_* = 0.20$, $c = 3.5$, IMF `C03`, field SN Ia DTD, $100\%$ thermalization, imputed EXCELS $n=3.5$ and JADES $\log Z=0$, $t_{\rm sq}=0.5\times\mathrm{age}$, $\sigma_g$, $\epsilon_{\rm ff}=0.015$, $r_0$, FGQ12 wind parameters including $\bar{g}_B=1.2$, $\epsilon_{\rm AGN}=0.05$, $\epsilon_r=0.10$, $f_{\rm duty}=5/40$, $s_{10}=9.5\,\mathrm{Gyr}^{-1}$, $\mathrm{BC}=18$, Planck 2018 cosmology) alongside their sensitivity sweeps.
- **Removed `"directly resolve four open questions"`** and all overclaiming verbs (`"solve"`, `"guaranteed"`, `"zero-free-parameter quantitative solution"`), replacing them with calibrated descriptions of model-based estimates, analytical bounds, and conditional regime boundaries.
- **Replaced `"simultaneously matches"` Oh et al. (2026) with the full bin-by-bin & spread comparison** (both fiducial sSFR-classified and $t_{90}$-reclassified tables, verified and asserted in `verify.py`):
  - Explicitly reported the **$z = 2\text{--}3$ bin shortfall**: **$29.5^{+12.2}_{-7.6}\,M_\odot\,\mathrm{yr}^{-1}$ observed** ($18.2^{+6.3}_{-5.0}$ in the $t_{90}$ sample) versus **$12.7, 7.9, 4.2\,M_\odot\,\mathrm{yr}^{-1}$ predicted** for ages $0.3, 0.5, 1.0\,\mathrm{Gyr}$ (shortfall factors **$2.32, 3.74, 7.11\times$** in fiducial sSFR; $1.43\text{--}4.38\times$ in $t_{90}$).
  - Explicitly reported $z = 3\text{--}4$ ($22.9^{+5.9}_{-4.3}$ observed vs $25.3, 15.8, 10.2\,M_\odot\,\mathrm{yr}^{-1}$ predicted) and $z = 4\text{--}5$ ($8.7^{+3.9}_{-2.5}$ observed vs $13.7, 7.2, 4.9\,M_\odot\,\mathrm{yr}^{-1}$ predicted).
  - Explicitly reported the **much wider spread of $M_{\rm cat}$**: across the 21 individual catalog galaxies, $M_{\rm cat} = 0.03\text{--}30.88\times 10^7\,M_\odot$ (**$990\times$** full range; IQR $1.54\text{--}9.34\times 10^7\,M_\odot$, **$6.1\times$**; 10–90% $0.76\text{--}13.98\times 10^7\,M_\odot$, **$18.5\times$**), compared to **$1.86\times$** across Oh et al.'s three fiducial stacked bins ($2.69\text{--}5.01\times 10^7\,M_\odot$; $2.40\times$ in $t_{90}$). Also evaluated $M_{\rm cat}$ directly at the three Oh et al. bin median parameters ($R_e$ from Ito et al. 2026), showing $M_{\rm cat} = 15.5\text{--}26.1\times 10^7\,M_\odot$ in the $z=3\text{--}4$ bin ($3.5\text{--}6.0\times$ above observed $4.37\times 10^7\,M_\odot$).

---

## Additional Primary-Source Accuracy Improvements Audited in This Revision

- **Conroy et al. (2015) Eq. (5) audit:** Expanded from 3 to all **5** catalog galaxies with $M_* \ge 10^{11}\,M_\odot$ ($2.91\text{--}6.63\times$ underestimate), and explicitly noted that at $M_* < 10^{11}\,M_\odot$ (e.g., GS-9209, $0.85\times$) the missing power of $M_{*,11}$ partially offsets the omitted NFW depth.
- **Pillar 2 SFR and geometry transparency:** Reported both $\mathrm{SFR}_{\rm orb}$ and $\mathrm{SFR}_{\rm ff}$ at $R = 3.0\,\mathrm{kpc}$ ($0.71$ and $2.23\,M_\odot\,\mathrm{yr}^{-1}$) and $R = 8.0\,\mathrm{kpc}$ ($0.90$ and $2.91\,M_\odot\,\mathrm{yr}^{-1}$) for RUBIES-UDS-QG-z7; accurately described C. D'Eugenio et al. (2026)'s ADF22-QG1 observation as a central [C II] non-detection ($L_{\rm [CII]} < 0.33\times 10^8\,L_\odot$) with tentative $4.1\sigma$ emission offset by $0''.35$ ($\approx 2.7\,\mathrm{kpc}$); and explicitly noted that an exponential disk with $R_{1/2} = R_e$ already gives $Q_{\rm eff} \ge 1.01$ (GS-9209) and $1.06$ (ADF22-QG1).
- **Pillar 3 inflow transparency:** Reported free-fall speeds for both EXCELS-45981 ($440\text{--}581$ vs observed $-550\,\mathrm{km\,s}^{-1}$) and EXCELS-117560 ($667\text{--}896$ vs observed $-320^{+170}_{-140}\,\mathrm{km\,s}^{-1}$).
- **Code cleanup:** Removed dead conditional in `sfr_metrics` (`mN.Omega`) and ensured clean numeric formatting across all diagnostic outputs in `verify.py`.
