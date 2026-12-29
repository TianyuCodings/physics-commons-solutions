# Changes in Revision of PC-002283 (Issue #11697)

This revision addresses both numbered reviewer requests on `OpenRSI-Foundation/physics-commons` issue `#11697` and includes a primary-source citation audit and numerical reproducibility upgrade. Every reported number is reproduced directly by `verify.py`.

---

## Request 1: Correct/withdraw the claim that M4 vs. M3 prefers a high-mass ($\ge 1.5\,M_\odot$) two-WD component (collision track mass split & high-mass model test)

**Reviewer request:**
> Please correct or withdraw the claim that the data prefer a high-mass (at least 1.5 solar masses) two-white-dwarf component: the third track in M4 (also used by MLE-mix) is a linear fit to all 23 head-on collision models, 11 of which have total mass below 1.5 solar masses, and refitting with only those 11 gives nearly the same preference (BIC(M4) minus BIC(M3) of about -9.3 for t0 and -61 for L30/Lp), so the comparison does not show high ejecta mass or support quadruple detonations or mergers; either test a model set that actually represents that population or state only that the data need something beyond the DDC and sub-Chandrasekhar tracks.

**How this revision addresses Request 1:**

1. **Withdrew the overclaimed M4-vs.-M3 inference everywhere in `SOLUTION.md`** (`## Result` items 1, 3, 4; `## Which open part`; `## Derivation` Secs. 1, 2, 4, 5; `## Verification`; `## Comparison with known results`).
   - *Old claim:* "Direct Gaussian-mixture model comparison on Sharon et al. (2024) strongly prefers a three-regime model including high-$M_{\mathrm{ej}}$ ($\ge 1.5\,M_\odot$) two-WD explosions (M4) over ... M3: $\Delta\mathrm{BIC}(\mathrm{M4}-\mathrm{M3}) = -9.76$ on $t_0$ and $-62.60$ on $L_{30}/L_p$" and "favors $M_{\mathrm{ej}} > 1.4\,M_\odot$ independently of $^{54}\mathrm{Cr}$."
   - *New claim:* The M4 vs. M3 BIC preference establishes **only** that the bolometric data require a third component beyond the published DDC and single-WD sub-$M_{\mathrm{Ch}}$ tracks ($\Delta\mathrm{BIC} = -6.57$ to $-9.77$ on $t_0$; $-56.97$ to $-62.60$ on $L_{30}/L_p$). It does **not** by itself demonstrate high ejecta mass ($\ge 1.5\,M_\odot$) or uniquely favor quadruple detonations or mergers.
   - Similarly, in `## Result` item 1 and `## Derivation` Sec. 1, the velocity–mass inversion ($M_{\mathrm{ej}} = 1.591$–$1.746\,M_\odot$ at $t_0 = 40.07\text{ d}$, $v_{\mathrm{rms}} = 10{,}500$–$11{,}000\text{ km s}^{-1}$, $C_{\mathrm{geom}} = 1.05$) now explicitly highlights the $(M_{\mathrm{ej}}, C_{\mathrm{geom}}, q_{\mathrm{nuc}})$ degeneracy: raising $C_{\mathrm{geom}}$ from $1.05$ to $1.32$ (the mean of $<1.5\,M_\odot$ collisions) lowers the implied mass at the same $(t_0, v_{\mathrm{rms}})$ to $1.265$–$1.389\,M_\odot$.

2. **Reproduced the reviewer's mass-split ablation and expanded M4 into seven explicit third-track variants** (`SOLUTION.md` `## Derivation` Sec. 2 table; `verify.py` Module 2):
   - Relative to M3 ($t_0$: $\ln\mathcal{L}=-72.56, \mathrm{BIC}=151.70$; $L_{30}/L_p$: $\ln\mathcal{L}=+39.87, \mathrm{BIC}=-72.05$):
     * **M4a** (all 23 collisions, linear, $k=3$): $\Delta\mathrm{BIC} = -9.77$ ($t_0$), $-62.60$ ($L_{30}/L_p$);
     * **M4b** (11 low-mass $M_{\mathrm{tot}} < 1.5\,M_\odot$ collisions, linear, $k=3$): $\Delta\mathrm{BIC} = -9.34$ ($t_0$), $-61.06$ ($L_{30}/L_p$) — reproducing the reviewer's check;
     * **M4b$'$** (11 low-mass collisions, clamped to model domain, $k=3$): $\Delta\mathrm{BIC} = -9.24$ ($t_0$), $-60.13$ ($L_{30}/L_p$);
     * **M4c** (12 high-mass $M_{\mathrm{tot}} \ge 1.5\,M_\odot$ collisions, linear, $k=3$): $\Delta\mathrm{BIC} = -8.55$ ($t_0$), $-60.40$ ($L_{30}/L_p$);
     * **M4d** (published Boos, Townsley & Shen 2024 Fig. 20 quadruple-detonation $t_0$ models, $M_{\mathrm{tot}} = 1.65$–$2.10\,M_\odot$, $N=4$, interpolated, $k=3$): $\Delta\mathrm{BIC} = -7.85$ ($t_0$);
     * **M4e** (Boos et al. 2024 + Pakmor et al. 2022 `TwoExpl` $1.75\,M_\odot$, $N=5$, linear, $k=3$): $\Delta\mathrm{BIC} = -8.86$ ($t_0$);
     * **M4f** (model-agnostic empirical constant third track, $k=4$, fitted $c_0 = 40.19\text{ d}$ / $0.594$): $\Delta\mathrm{BIC} = -6.57$ ($t_0$), $-56.97$ ($L_{30}/L_p$).
   - Explicitly noted that no published $t=30\text{ d}$-referenced $L_{30}/L_p$ radiative-transfer grid yet exists for quadruple detonations or violent mergers, so M4d/M4e test $t_0$ only.
   - Explicitly reported the independent domain-coverage caveat of the 11 $<1.5\,M_\odot$ collision models (`verify.py` Module 2): only $2/11$ reach $M_{\mathrm{Ni}} \ge 0.52\,M_\odot$ (max $0.69\,M_\odot$) and $0/11$ individually reach $L_p > 1.35\times 10^{43}\text{ erg s}^{-1}$ or $L_{30}/L_p > 0.58$ (compared to $19/47$ and $13/47$ observed SNe at $L_p \ge 1.40$ and $L_{30}/L_p \ge 0.60$).

3. **Diagnosed the physical cause of the $<1.5\,M_\odot$ vs. $\ge 1.5\,M_\odot$ collision $t_0$ degeneracy** (`SOLUTION.md` `## Derivation` Sec. 1; `verify.py` Module 1):
   - Combining $E_{\mathrm{tot}}$ from Kushnir et al. (2013, Table 1) with $t_0$ from Sharon, Kushnir & Wygoda (2024, Table 2) for all 23 head-on collisions shows that $M_{\mathrm{tot}} < 1.5\,M_\odot$ ($N=11$: $\langle M_{\mathrm{tot}}\rangle = 1.24\,M_\odot$, $\langle q_{\mathrm{nuc}}\rangle = 1.061\text{ foe}/M_\odot$, $\langle C_{\mathrm{geom}}\rangle = 1.320$, $\langle t_0 \rangle = 40.32\text{ d}$) and $M_{\mathrm{tot}} \ge 1.5\,M_\odot$ ($N=12$: $\langle M_{\mathrm{tot}}\rangle = 1.68\,M_\odot$, $\langle q_{\mathrm{nuc}}\rangle = 1.137\text{ foe}/M_\odot$, $\langle C_{\mathrm{geom}}\rangle = 1.055$, $\langle t_0 \rangle = 40.46\text{ d}$) have nearly identical mean $t_0$ because lower mass ($\times 0.739$) is cancelled to $-1.0\%$ in $t_0^2$ by higher $1/q_{\mathrm{nuc}}$ ($\times 1.071$) and $+25.1\%$ higher $C_{\mathrm{geom}}$ ($\times 1.251$).

4. **Audited `MLE-mix` sensitivity to the choice of upper track $\mu_{\mathrm{hi}}$** (`SOLUTION.md` `## Derivation` Sec. 4; `verify.py` Module 4):
   - Evaluated `MLE-mix` across all six upper tracks (`coll_all23`, `coll_lo11`, `coll_hi12`, `quad_bp`, `const`, and `DDC`): volume-limited $f_2+f_3$ (Map-A, all hosts) shifts by only $0.478$–$0.494$ on $t_0$ (95% lo $0.339$–$0.354$) and $0.350$–$0.390$ on $L_{30}/L_p$ (95% lo $0.240$–$0.269$), confirming that `MLE-mix` does not depend on interpreting $\mu_{\mathrm{hi}}$ as high-mass collisions.
   - Redefined the third component $f_3$ in `SOLUTION.md` (`## Result` item 4, `## Derivation` Secs. 4–5) as a low-$\rho_c$, slower-evolving channel beyond standard single-WD sub-$M_{\mathrm{Ch}}$ and near-$M_{\mathrm{Ch}}$ DDC, listing high-$M_{\mathrm{ej}}$ double-WD quadruple detonations/mergers, high-$C_{\mathrm{geom}}$ collisions, and lower-$q_{\mathrm{nuc}}$ heavier-composition WDs as candidate physical realizations rather than presupposing high ejecta mass from BIC alone.

---

## Request 2: Revise headline $f_3$ bounds and two-channel ($f_3 = 0$) exclusion probabilities across both $t_0$ ($N=27$) and $L_{30}/L_p$ ($N=47$), and state where $f_3 = 0$ is not excluded

**Reviewer request:**
> Please revise the headline bounds f3 >= 0.23 to 0.39 and the 99.8 to 100% exclusion of a two-channel mix, which rest on the 27-object t0 mapping: your own 47-object L30/Lp check gives f2+f3 of about 0.35 to 0.36 instead of 0.50, which after the same f2 caps leaves only about f3 >= 0.09 to 0.25, with the conservative 95% lower limit (0.240) below the 0.25 and 0.26 caps, so report the range across both estimates and say where f3 = 0 is not excluded.

**How this revision addresses Request 2:**

1. **Replaced the $t_0$-only headline bounds and exclusion probabilities with the full range across BOTH 27-object $t_0$ and 47-object $L_{30}/L_p$** (`SOLUTION.md` `## Result` item 4; `## Which open part`; `## Derivation` Sec. 4 full table; `## Verification`; `## Comparison with known results`; `verify.py` Module 4):

   | Quantity (Map-A, ALL hosts) | Previous `SOLUTION.md` (27-object $t_0$ only) | Revised `SOLUTION.md` (full range: 47-object $L_{30}/L_p$ avg $\to$ 27-object $t_0$) |
   | :--- | :---: | :---: |
   | $f_2 + f_3$ (`hard>2sig` / `MLE-mix`) | $0.503\pm 0.099$ / $0.492\pm 0.089$ | **$0.350\pm 0.071$ / $0.362\pm 0.073$** ($L_{30}/L_p$) to **$0.502\pm 0.098$ / $0.490\pm 0.093$** ($t_0$) |
   | $95\%$ lower limit on $f_2 + f_3$ | $0.352$ / $0.352$ | **$0.236$ / $0.245$** ($L_{30}/L_p$) to **$0.349$ / $0.352$** ($t_0$) |
   | $f_3$ lower bound vs. Flörs+20 ($f_2 \le 0.11$) | $0.382$–$0.393$ ($P = 100.0\%$) | **$0.240$–$0.252$** ($100.0\%$) to **$0.380$–$0.392$** ($100.0\%$) |
   | $f_3$ lower bound vs. Bravo+22 all ($f_2 \le 0.20$) | $0.292$–$0.303$ ($P = 100.0\%$) | **$0.150$–$0.162$** ($98.8$–$99.2\%$) to **$0.290$–$0.302$** ($99.5$–$100.0\%$) |
   | $f_3$ lower bound vs. Eitner+20 ($f_2 \le 0.25$) | $0.242$–$0.253$ ($P = 99.8$–$100.0\%$) | **$0.100$–$0.112$** (**$92.8$–$94.5\%$, NOT excl. at $95\%$ CL**) to **$0.240$–$0.252$** ($99.2$–$99.3\%$) |
   | $f_3$ lower bound vs. Bravo+22 norm ($f_2 \le 0.26$) | $0.232$–$0.243$ ($P = 99.8$–$100.0\%$) | **$0.090$–$0.102$** (**$91.0$–$93.0\%$, NOT excl. at $95\%$ CL**) to **$0.230$–$0.242$** ($99.2$–$99.3\%$) |

   *(Note: Minor $\sim 0.001$–$0.004$ shifts in individual $t_0$ and $L_{30}/L_p$ bootstrap numbers relative to the previous script arise from upgrading `verify.py` from 300–400 bootstrap replicates and noisy point-estimate MC draws to 600 bootstrap replicates and deterministic 200,000-draw point estimates.)*

2. **Explicitly mapped every regime where $f_3 = 0$ is and is NOT excluded at $95\%$ CL** (`SOLUTION.md` `## Result` item 4; `## Derivation` Sec. 4 complete 14-row polytope table; `verify.py` Module 4 assertions):
   - **Excluded at $\ge 95\%$ CL**: against $f_2 \le 0.11$ across all 14 tested observable/mapping/viewing-angle variants ($P = 97.0$–$100.0\%$); against $f_2 \le 0.20$ under $t_0$ (Map-A & Map-B: $97.3$–$100.0\%$) and angle-averaged or `iso20 MLE-mix` $L_{30}/L_p$ Map-A ($98.8$–$99.3\%$); and against $f_2 \le 0.25$–$0.26$ under 27-object $t_0$ Map-A ($99.2$–$99.3\%$) only (plus marginally $95.2\%$ vs $0.25$ under `iso20 MLE-mix`).
   - **NOT excluded at $95\%$ CL**:
     * 47-object angle-averaged $L_{30}/L_p$ Map-A against both $f_2 \le 0.25$ ($92.8\%$ `hard>2sig`, $94.5\%$ `MLE-mix`; 95% lower limits $0.236$ and $0.245$ lie below $0.25$) and $f_2 \le 0.26$ ($91.0\%$, $93.0\%$);
     * 27-object $t_0$ Map-B against $f_2 \le 0.25$–$0.26$ ($94.0$–$94.5\%$ and $92.3$–$93.3\%$, 95% lo $0.244$–$0.249$);
     * 47-object $L_{30}/L_p$ `iso20`/`adv10`/`adv20` `hard>2sig` Map-A against $f_2 \le 0.20$–$0.26$ ($52.5$–$94.7\%$, 95% lo $0.168$–$0.196$) and `iso20 MLE-mix` against $f_2 \le 0.26$ ($94.0\%$);
     * 47-object angle-averaged $L_{30}/L_p$ Map-B against $f_2 \le 0.20$–$0.26$ ($47.2$–$78.5\%$, 95% lo $0.127$–$0.134$).
   - Also clearly labeled the $\Delta t_{0,\mathrm{sys}}^*$ and $\kappa_{\mathrm{eff}}$ sensitivity sweeps (`SOLUTION.md` `## Derivation` Sec. 4; `verify.py` Module 4) as conditional on the 27-object $t_0$ Map-A baseline.

3. **Diagnosed the physical and statistical origin of the $t_0$ ($0.49$–$0.50$) vs. $L_{30}/L_p$ ($0.35$–$0.36$) discrepancy** (`SOLUTION.md` `## Result` item 4; `## Derivation` Sec. 4; `verify.py` Module 4):
   - Folding $L_{30}/L_p$ on the **identical 27-object subset** with $t_0$ measurements yields $f_2+f_3 = 0.394 \pm 0.082$ (`hard>2sig`, 95% lo $0.256$) and $0.412 \pm 0.082$ (`MLE-mix`, 95% lo $0.268$).
   - This decomposes the gap into **$61$–$71\%$ observable sensitivity** on the same 27 objects (driven by three transition-zone SNe—`2004eo`, `2007af`, `2015F`—that exceed the sub-$M_{\mathrm{Ch}}$ $t_0$ ceiling by $+2.54$ to $+2.99\sigma$ while remaining within $+0.67$ to $+1.02\sigma$ in $L_{30}/L_p$, only partly offset by `2003du` reversed at $+1.81\sigma$ in $t_0$ vs. $+5.50\sigma$ in $L_{30}/L_p$) and **$29$–$39\%$ sample expansion** from $N=27 \to 47$ (where $8/9$ added SNe in $L_p \in [1.10, 1.37]\times 10^{43}\text{ erg s}^{-1}$ sit at $\le 2\sigma$ in $L_{30}/L_p$, while $9/9$ added SNe at $L_p \ge 1.44\times 10^{43}\text{ erg s}^{-1}$ exceed sub-$M_{\mathrm{Ch}}$ by $>2\sigma$).

---

## Additional Primary-Source & Reproducibility Improvements

1. **Primary-source bibliography audit (`SOLUTION.md` `## Sources`):** Every cited paper (31 arXiv papers + IAEA AME2020 `mass_1.mas20.txt` + Boos et al. 2024 Zenodo record) was downloaded and inspected locally. Corrected mismatched titles/journal citations from the previous submission (including Seitenzahl et al. 2011, Miles et al. 2016, Goldstein & Kasen 2018, Eitner et al. 2020, Bravo et al. 2022, Boos et al. 2024, Ginolin et al. 2025, Sharon, Kushnir & Wygoda 2024, and Sarin et al. 2026), added missing cited sources (Guy et al. 2007, Pakmor et al. 2012, Kushnir et al. 2013, Sharon & Kushnir 2020, Wang et al. 2021 AME2020), and removed uncited entries so that `## Sources` is in exact 1-to-1 correspondence with the in-text citations.
2. **Updated `## Comparison with known results`:** Updated the prior-submissions line to reference `[issue #11697](https://github.com/OpenRSI-Foundation/physics-commons/issues/11697)` (`needs-changes`) rather than "zero earlier submissions."
3. **Improved `verify.py` speed and determinism:** Added analytic gradients to the BFGS mixture-model optimizer and deterministic 200,000-draw MC integration for point estimates while expanding bootstrap uncertainty quantification to 600 replicates across all 14 polytope estimators, cutting wall-clock runtime from `124.57 s` (baseline) to `62.60 s` with exit code `0` and zero network calls.
