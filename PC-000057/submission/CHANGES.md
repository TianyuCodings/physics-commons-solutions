# Changes in Revision of PC-000057 (Issue `#11468`)

This revision addresses every reviewer request on [Physics Commons Issue `#11468`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11468) across `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1 — Whole-Disc (`W1`) Angular-Momentum Results

> *Reviewer request:* "Please withdraw or restrict the whole-disc (W1) results (2058 to 2091 Myr, 3.9 to 4.0 times the budget), because King, Pringle and Hofmann (2008) use the whole-disc angular momentum only when the whole disc is warped, while your own disc solutions put the outer radius hundreds to tens of millions of times beyond the bending-wave radius for masses up to $10^5$ solar masses, where most of this time accumulates."

### How addressed
- **Primary-source verification:** Checked King, Pringle & Hofmann (2008, `arXiv:0801.1564`, Sec. 2 & Eqs. 10–12), Lodato & Pringle (2006, `astro-ph/0602306`, Sec. 4.3–4.4), and Fiacconi, Sijacki & Pringle (2018, `arXiv:1712.00023`, Sec. 2.2), confirming that whole-disc angular momentum $J_d(R_{\rm sg})$ applies *only* when the entire disc is warped ($R_{\rm warp} \ge R_{\rm sg}$).
- **Explicit $r_{\rm sg}/r_{\rm bw}$ and whole-disc threshold diagnostic added to `verify.py` (Section 3) and `SOLUTION.md` (Section 3.1):**
  - For $M \in [10^2, 10^5]\,M_\odot$ at $l_E = 1.0$:
    - `Beta(0.03)`: $r_{\rm sg}/r_{\rm bw} = 9.03\times 10^5 \to 5.98\times 10^2$ ($a_s = -0.4$) and $2.19\times 10^6 \to 1.22\times 10^3$ ($a_s = +0.4$), with enclosed mass fraction $M(<r_{\rm bw})/M_{\rm sg} = 1.75\times 10^{-8} \to 1.54\times 10^{-4}$ ($a_s = -0.4$).
    - `Beta(0.10)`: $r_{\rm sg}/r_{\rm bw} = 1.48\times 10^7 \to 5.25\times 10^3$ ($a_s = -0.4$) and $3.05\times 10^7 \to 1.04\times 10^4$ ($a_s = +0.4$), with $M(<r_{\rm bw})/M_{\rm sg} = 3.48\times 10^{-10} \to 7.30\times 10^{-6}$ ($a_s = -0.4$).
  - Root-finding the exact whole-disc wave-coupling condition $\min_{r \in [r_{\rm in}, r_{\rm sg}]} H(r)/R \ge \alpha_1$ at $l_E = 1.0$ shows whole-disc wave coupling holds **only** for $M \ge 2.55\times 10^8\,M_\odot$ ($a_s = -0.4$, $r_{\rm sg} = 498.8\,R_s$) and $M \ge 5.62\times 10^8\,M_\odot$ ($a_s = +0.4$, $r_{\rm sg} = 309.7\,R_s$) in `Beta(0.03)`, and **never** for $M \le 10^{10}\,M_\odot$ in `Beta(0.10)`, `Alpha(0.03)`, or `Alpha(0.10)`.
- **Withdrawal & restriction:** Completely removed the unrestricted `W1` Monte Carlo runs and claims from `verify.py` and `SOLUTION.md`. In `verify.py`, local-warp angular momentum fluxes are defined as $J_{d,\rm bw} = \min(M_{\rm sg}\sqrt{GM\min(r_{\rm bw}, r_{\rm sg})}, J_d(R_{\rm sg}))$ and $J_{d,\rm tq} = \min(M_{\rm sg}\sqrt{GM\min(r_{\rm tq}, r_{\rm sg})}, J_d(R_{\rm sg}))$, so the whole-disc cap activates *only* where $r_{\rm sg} \le r_{\rm bw}$ (e.g., $M = 10^9\,M_\odot$ in `Beta(0.03)`, where $J_{\rm bw}/(2J_h) = J_d(R_{\rm sg})/(2J_h) = 1.613$ at $a_s = -0.4$, vs the previously uncapped $2.148$).

| Item | Previous Submission (`#11468`) | Revised Submission |
| :--- | :--- | :--- |
| `Beta0.03 W1` / `Beta0.10 W1` ($100\,M_\odot \to$ Dún Aonghasa) | $2057.7 \pm 17.0$ / $2090.7 \pm 13.4\,\mathrm{Myr}$ ($3.9\text{--}4.0\times$ budget); claimed failure from $10^5\,M_\odot$ ($767.1\,\mathrm{Myr}$) | **Withdrawn** (invalid for $M \le 10^5\,M_\odot$ where $r_{\rm sg}/r_{\rm bw} = 598\text{--}3.05\times 10^7$ and $M(<r_{\rm bw})/M_{\rm sg} \le 1.54\times 10^{-4}$) |
| Whole-disc wave-coupling threshold $M_{\rm whole}$ | Not computed | Explicitly computed & asserted: $M \ge 2.55\times 10^8\,M_\odot$ ($a=-0.4$) / $5.62\times 10^8\,M_\odot$ ($a=+0.4$) for `Beta(0.03)`; none $\le 10^{10}\,M_\odot$ for `Beta(0.10)` and `Alpha` |

---

## Reviewer Request 2 — Two-Pressure Conclusions & MC Trajectory Distributions

> *Reviewer request:* "Please restate the two-pressure conclusions according to what the runs support: the growth time for thermally stable discs changes from about 454 Myr to 802 to 1326 Myr or more with the choice of disc angular momentum, so either justify one choice or call the verdict on 100 solar mass seeds undetermined, and remove the statements that $z = 20$ seeding and $p_{\rm al} = 0.4$ are ruled out, since $454 \pm 23$ against $445.6$ Myr and $530 \pm 52$ against $524.7$ Myr leave many trajectories inside the budget."

### How addressed
- **Verdict on $100\,M_\odot$ seeds in thermally stable $\beta$-discs explicitly called undetermined:**
  - Explained directly from Lubow, Ogilvie & Pringle (2002, `astro-ph/0208206`, Sec. 5 — *"the torque cannot be simply expressed in terms of the properties of the disc in the neighbourhood of a certain radius"*), King et al. (2005, `astro-ph/0507098`, Sec. 4.1), and Nixon & King (2016, `arXiv:1505.07827`, Sec. 2.2 — no fully nonlinear theory of wave-like warps exists) that 1D linear warp theory cannot uniquely justify $r_{\rm tq}$ over $r_{\rm bw}$.
  - Because `W2_tq` ($456.9\text{--}459.7\,\mathrm{Myr}$, $93\text{--}97\%$ survival at $z=30$) and `W2_bw` ($808.4\text{--}1306.9\,\mathrm{Myr}$, $0\%$ survival at $z=30$) straddle the $524.7\,\mathrm{Myr}$ budget, `SOLUTION.md` (`## Result`, `## Claim`, Section 4, `## Comparison with known results`) now explicitly states that the viability of $100\,M_\odot$ light seeds in thermally stable two-pressure $\beta$-discs is **undetermined** within 1D warp modeling (while noting that intermediate/pre-grown seeds $M_0 \gtrsim 10^4\,M_\odot$, including Mehta+26's $13{,}923\,M_\odot$ at $z=21.5$, succeed across *both* prescriptions in $269.0\text{--}425.8\,\mathrm{Myr} < 463.2\,\mathrm{Myr}$).
- **Removed all claims that $z = 20$ seeding or $p_{\rm al} = 0.4$ is ruled out, and replaced with full $N = 100$ trajectory distributions and exact survival fractions:**
  - Increased Monte Carlo sample size from $N = 60/45/45$ to **$N = 100$ trials per $(model, p_{\rm al})$** in `verify.py`, printing `[p5, p16, p50, p84]`, mean $\pm 1\sigma$, $\bar{a}_f$, and exact survival fractions $f(\le \Delta t_{\rm budget})$ for Dún Aonghasa ($z=30$ and $z=20$), `CAPERS-LRD-z9`, `UHZ1` ($z_{\rm phot}=10.30$ and $z_{\rm spec}=10.073$), `GHZ9`, and `J0313-1806`.

| Exploratory Model ($M_0 = 100\,M_\odot \to$ Dún Aonghasa VP06) | Previous (`#11468`, $N=60/45/45$) | Revised ($N = 100$ trials, with exact survival fractions) |
| :--- | :--- | :--- |
| `Beta0.03 W2_tq`, $p_{\rm al} = 0$ | $454.4 \pm 23.0\,\mathrm{Myr}$; claimed "rules out $z = 20$ seeding" | $459.7 \pm 32.5\,\mathrm{Myr}$ ($p_5=420.8, p_{50}=451.1$): **$93.0\%$ inside $z=30$ ($524.7\,\mathrm{Myr}$), $41.0\%$ inside $z=20$ ($445.6\,\mathrm{Myr}$)** — $z = 20$ **not** ruled out |
| `Beta0.10 W2_tq`, $p_{\rm al} = 0$ | $453.8 \pm 28.6\,\mathrm{Myr}$; claimed "rules out $z = 20$ seeding" | $456.9 \pm 29.7\,\mathrm{Myr}$ ($p_5=422.1, p_{50}=447.7$): **$97.0\%$ inside $z=30$, $45.0\%$ inside $z=20$** — $z = 20$ **not** ruled out |
| `Beta0.03 W2_tq`, $p_{\rm al} = 0.4$ | $530.3 \pm 52.3\,\mathrm{Myr}$; claimed "ruling out ... $p_{\rm al} = 0.4$" | $521.6 \pm 44.2\,\mathrm{Myr}$ ($p_5=464.1, p_{50}=513.6$): **$58.0\%$ inside $z=30$** ($0.0\%$ at $z=20$) — $p_{\rm al} = 0.4$ **not** ruled out |
| `Beta0.10 W2_tq`, $p_{\rm al} = 0.4$ | $516.8 \pm 56.5\,\mathrm{Myr}$ | $526.5 \pm 58.5\,\mathrm{Myr}$ ($p_5=446.7, p_{50}=520.7$): **$55.0\%$ inside $z=30$** ($4.0\%$ at $z=20$) |
| `Beta0.03 W2_bw`, $p_{\rm al} = 0 / 0.2 / 0.4$ | $1326.0 / 1344.8 / 1380.1\,\mathrm{Myr}$ (no survival fractions) | $1306.9 / 1326.5 / 1366.4\,\mathrm{Myr}$ (**$0.0\%$ survival** at $z=30$; $p_5 \ge 1245.8\,\mathrm{Myr}$) |
| `Beta0.10 W2_bw`, $p_{\rm al} = 0 / 0.2 / 0.4$ | $802.2 / 815.6 / 878.4\,\mathrm{Myr}$ (no survival fractions) | $808.4 / 829.5 / 879.1\,\mathrm{Myr}$ (**$0.0\%$ survival** at $z=30$; $p_5 \ge 727.5\,\mathrm{Myr}$) |
| `Beta0.03/0.10 W2_tq` vs `UHZ1` ($z=30$) | Claimed "incompatible with UHZ1" | $0\%$ at $z_{\rm phot} = 10.30$ ($353.6\,\mathrm{Myr}$), **$8\text{--}13\%$ survival** at $z_{\rm spec} = 10.073$ ($367.7\,\mathrm{Myr}$); `CAPERS` **$76\%$**; `GHZ9` $0\%$ |

---

## Reviewer Request 3 — Range of Validity of Disc/Warp Results & GN-z11 Catalog Consistency

> *Reviewer request:* "Please state the range of validity of the disc results and narrow the claims to it: at $l_E = 1$ your radiative bound gives $H/R$ up to about $0.65$, where neglecting advection and winds (so the bound is not model independent) and using linear small-tilt warp theory for randomly oriented episodes are not justified, and the claim that coherent growth fails from $10^5$ to $10^6$ solar mass seeds for every luminous object above $z = 7.5$ conflicts with your own GN-z11 entry of about $1.6 \times 10^5$ solar masses."

### How addressed
1. **Removed "model-independent" and established the exact controlled thin-disc range ($l_E \le 0.30, H_{\max}/R \le 0.20$):**
   - Explicitly stated the conditional hypotheses of the radiative thickness bound: **steady, optically thick, radiatively cooled ($f_{\rm adv} \ll 1$), constant-$\dot{M}$ (wind-free), geometrically thin ($H/R \ll 1$) Keplerian disc**.
   - Added a full $l_E \in [0.03, 1.00]$ thin-disc validity diagnostic to `verify.py` (Section 2) and `SOLUTION.md` (Section 2):
     - Controlled thin-disc regime ($H_{\max}/R \le 0.20$, $(H/R)^2 \le 0.04$, matching Madau et al. 2014's $\dot{m} \lesssim 0.3\,\dot{m}_E$): **$l_E \le 0.30$** ($H_{\rm rad}^{\max}/R = 0.20$ at $l_E = 0.306\text{--}0.357$).
     - Proved and numerically verified that **every threshold of Theorem 1 occurs strictly inside this controlled domain ($l_E \le 0.30$)**: $l_{E,\rm bw} = 0.0459\text{--}0.1787$ ($H_{\max}/R \le 0.10$) and $l_{E,\rm BP}^{\max} = 0.0950\text{--}0.1990$ ($H_{\max}/R \le 0.130$, with $\mathcal{R}_{\rm diff}^{\max}(l_E = 0.30) \le 0.4957$ [$\alpha$] / $\le 0.4178$ [$\beta$] across all retrograde spins and $M \in [10^2, 10^9]\,M_\odot$, capping diffusive-BP growth at $\tau_{\rm BP} \ge 213.3\text{--}273.5\,\mathrm{Myr}$).
     - Explicitly showed that at $l_E = 1.0$, $H_{\rm rad}^{\max}/R = 0.5597$ ($a = +0.998$), $0.6476$ ($a = 0$), and $0.6541$ ($a = -0.998$), giving $(H/R)^2 = 0.31\text{--}0.43$ where neglecting advection, pressure gradients, and winds is **not justified**. Framed this honestly as an **internal inconsistency** of the radiatively cooled thin-disc closure extrapolated to $l_E = 1$, rather than a model-independent thickness bound on real advective/wind-launching Eddington discs.
2. **Quantified the breakdown of linear small-tilt warp theory and narrowed $l_E = 1$ BVP/MC claims:**
   - Added a dedicated unit-tilt ($|W_\infty| = 1$) linearity diagnostic in `verify.py` (Section 3) and `SOLUTION.md` (Section 3.2), showing $\psi_{\max}/\alpha_1 = 2.4\text{--}436.8$ and $\max(\psi/\sqrt{|(\Omega^2 - \kappa^2)/\Omega^2|}) = 0.73\text{--}15.31$ across $l_E \in \{0.10, 0.30, 1.00\}$.
   - Narrowed all $l_E = 1$ LOP02 BVP and 2D chaotic MC calculations explicitly as **exploratory linearized sensitivity closures** (dropping the previous "Theorem 2 & Theorem 3" labeling for the $l_E = 1$ extrapolated runs and restricting Theorem labels to Theorem 1 [controlled thin-disc breakdown] and Theorem 2 [slim-disc & thin-MAD bounds]).
3. **Resolved the `GN-z11` / catalog factual contradiction:**
   - Replaced the blanket claim that coherent Eddington thin-disc growth fails from $10^5\text{--}10^6\,M_\odot$ seeds for *every* luminous $z > 7.5$ SMBH with an exact split programmatically asserted across every row of the catalog in `verify.py` (Section 1):
     - **All 15 massive $z > 7.5$ quasars, massive LRDs, and X-ray AGN ($M_{\rm BH} \ge 3.8\times 10^7\,M_\odot$):** fail from $\le 10^6\,M_\odot$ seeds ($M_{\rm seed}^{\min,\rm coh} = 2.45\times 10^6\text{--}8.83\times 10^7\,M_\odot$ at $z = 30$; $\ge 1.72\times 10^6\,M_\odot > 10^6\,M_\odot$ even at $-1\sigma$).
     - **Lower-mass virial $z > 7.5$ AGN (`GN-z11` Mg II, $\log M = 6.20 \pm 0.30$, and newly added `CEERS_1019` H$\beta$, $\log M = 6.95 \pm 0.37$):** require $1.62\times 10^5$ and $4.39\times 10^5\,M_\odot$ ($z = 30$) or $2.47\times 10^5$ and $6.71\times 10^5\,M_\odot$ ($z = 20$), and therefore **remain compatible with $10^5\text{--}10^6\,M_\odot$ heavy direct-collapse seeds** under coherent Eddington thin-disc growth (while ruling out $10^2\text{--}10^4\,M_\odot$ seeds).

| Item | Previous Submission (`#11468`) | Revised Submission |
| :--- | :--- | :--- |
| Radiative thickness bound | Called "Model-Independent"; applied directly at $l_E = 1$ without stating $H/R \approx 0.65$ breakdown | Called **Conditional** (radiatively cooled, wind-free thin disc); controlled domain **$l_E \le 0.30, H_{\max}/R \le 0.20$**; $H_{\rm rad}^{\max}/R = 0.560\text{--}0.654$ at $l_E = 1$ flagged as internal inconsistency |
| LOP02 BVP & 2D MC at $l_E = 1$ | Labeled "Theorem 2 & Theorem 3" with no small-tilt linearity check | Diagnosed $\psi_{\max}/\alpha_1 = 2.4\text{--}437$, $\max(\psi/\sqrt{|\Delta\kappa^2/\Omega^2|}) = 0.73\text{--}15.3$ at $|W_\infty| = 1$; reframed explicitly as **exploratory linearized sensitivity closures** |
| Coherent thin-disc $10^5\text{--}10^6\,M_\odot$ claim | "fails even from $10^5\text{--}10^6\,M_\odot$ ... for every luminous $z > 7.5$ SMBH" (contradicted `GN-z11` at $1.62\times 10^5\,M_\odot$) | Scoped strictly to **all 15 massive $M_{\rm BH} \ge 3.8\times 10^7\,M_\odot$ quasars/LRDs/X-ray AGN** ($\ge 2.45\times 10^6\,M_\odot$); explicitly notes **`GN-z11`** ($1.62\times 10^5\,M_\odot$) and **`CEERS_1019`** ($4.39\times 10^5\,M_\odot$) are **compatible** with $10^5\text{--}10^6\,M_\odot$ seeds |

---

## Additional Audit Fixes Caught During Revision

1. **Dynamic cosmology budgets in seed-mass scan:** Fixed hardcoded `462.5 Myr` ($z = 21.5$, Mehta+26) and `324.4 Myr` ($z = 14$, Chon+26) in previous `verify.py` / `SOLUTION.md` to exact Planck 2018+BAO values **$463.18\,\mathrm{Myr}$** and **$328.08\,\mathrm{Myr}$**.
2. **Dún Aonghasa sub-Eddington shutdown wording:** Fixed previous conflation of $\Delta t_{\rm sub} = 50\text{--}100\,\mathrm{Myr}$ with the $\Delta t_{\rm sub} = 100\,\mathrm{Myr}$ seed masses ($265\text{--}364\,M_\odot$); now tabulates $50\,\mathrm{Myr}$ ($83.2\text{--}91.9\,M_\odot$), $75\,\mathrm{Myr}$ ($149\text{--}183\,M_\odot$), and $100\,\mathrm{Myr}$ ($265\text{--}364\,M_\odot$) explicitly.
3. **Fabian et al. (2026) UV disc-fit error bars & `UHZ1` spectroscopic redshift:** Removed the unprinted `± 0.30` error bar previously attached to Fabian et al.'s `GN-z11` and `MoM-z14` sub-Eddington lower bounds $m_{\rm Edd}$ (`arXiv:2509.05459` Table 2), and added `UHZ1` at $z_{\rm spec} = 10.073$ (`arXiv:2611.31385`) alongside $z_{\rm phot} = 10.30$ (`arXiv:2305.15458`).
4. **Source-list hygiene & GitHub issue `#11468` cross-reference:** Removed four secondary references (`2101.03179`, `2307.04621`, `2602.12325`, `2607.03432`) that were not directly needed or opened, verified that all 25 entries in `## Sources` correspond directly to opened primary files plus GitHub issue `#11468`, and ran `verify.py` cleanly under `python3 -W error` from `/tmp` (exit code `0`, runtime $146.9\,\mathrm{s}$).
