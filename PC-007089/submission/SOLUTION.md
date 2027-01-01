# PC-7089: Quantitative Bounds on the Faint Globular Cluster Luminosity Function Tail in Local Group, Local Volume, Virgo, and Fornax Low-Mass Dwarfs

## Result

We establish quantitative, membership- and completeness-controlled bounds on the faint ($M_g > -6.0$) globular cluster luminosity function (GCLF) tail in nearby low-mass dwarfs and in mass-matched Virgo and Fornax cluster early-type dwarfs using archival individual-cluster catalogs, radial-aperture background cleaning, 3D completeness evaluation using directly measured ACS backgrounds, and empirical diagnostics of $p_{\rm GC} \ge 0.5$ selection censoring. All quantities are reproduced from verbatim archival records by `verify.py`.

1. **Nearby low-mass dwarfs (resolved-star/spectroscopic membership, with host-dependent measured vs. assumed completeness):**
   - Across the five classical Local Group early-type dwarfs (`LG-ETG-5`: NGC 147, NGC 185, NGC 205, Fornax, Sagittarius; non-nuclear GCs, Massari 2025 *Gaia* eDR3 Sgr membership, direct $g_0$ where measured and $M_g = M_V + 0.25$ otherwise):
     - Over the Virgo-matched magnitude window $-9.5 < M_g \le -5.0$: $f_{\rm faint}(-6.0 < M_g \le -5.0) = 8/33 = \mathbf{24.2\%}$ (68% CI $[17.6\%, 32.4\%]$, 95% CI $[12.2\%, 40.6\%]$; identical $24.2\%$ under Carlsten et al. 2022's $M_g = M_V + 0.20$; $9/35 = 25.7\%$ under Law & Majewski 2010 Sgr membership; **$7/28 = 25.0\%$**, 95% CI $[11.9\%, 42.9\%]$, in the stellar-mass-matched $\log(M_\star/M_\odot) \in [8.3, 8.9]$ subset `LG-ETG-MM`: NGC 147/185/205/Sgr). Excluding the single unconfirmed irregular candidate `N147-HodgeIV` flagged by Veljanoski et al. (2013) gives $7/32 = 21.9\%$ (95% CI $[10.4\%, 38.2\%]$) for `LG-ETG-5` and $6/27 = 22.2\%$ (95% CI $[9.8\%, 40.2\%]$) for `LG-ETG-MM`.
     - **Host-level completeness evidence:** Contrary to assuming uniform 100% completeness down to $M_g = -4$, only **NGC 147 and NGC 185** have published artificial-cluster recovery curves (Veljanoski et al. 2013, `1308.3636`; Huxor et al. 2014, `1404.5807`): in uncrowded outer PAndAS fields (96.3% and 93.5% spatial coverage to 15 kpc), completeness is measured at **100% down to $M_V \approx -5.3 / -5.0$ ($M_g \approx -5.05 / -4.75$)** and drops to **50% at $M_V \approx -4.1 / -3.8$ ($M_g \approx -3.85 / -3.55$)**, with inner-body crowding unmeasured. Restricting strictly to these two hosts with measured outer-field completeness gives $f_{\rm faint}(-6.0 < M_g \le -5.0) = 4/17 = \mathbf{23.5\%}$ (95% CI $[8.5\%, 46.7\%]$; $3/16 = 18.8\%$ without `Hodge IV`). For **NGC 205** ($R_{\rm proj} \approx 8.3$ kpc inside M31's bright disk; Huxor et al. 2014; Peacock et al. 2010), **Fornax dSph** (inner stellar crowding where DES Y3/DR1 automated catalogs missed Fornax 6; Wang et al. 2019; Pace et al. 2021; Drlica-Wagner et al. 2020), and **Sagittarius dSph** (Galactic plane/bulge Zone of Avoidance masked in DES+PS1; Law & Majewski 2010; Harris 2010; Drlica-Wagner et al. 2020), completeness down to $M_g = -5$ and $-4$ is **unmeasured / assumed** (and likely incomplete in crowded or low-latitude regions).
     - Over $-9.5 < M_g \le -4.0$, the observed faint fraction is therefore a **lower limit** under partially measured / partially assumed completeness: $f_{\rm faint}(-6.0 < M_g \le -4.0) = 11/36 = \mathbf{30.6\%}$ (95% CI $[17.4\%, 46.7\%]$; $10/35 = 28.6\%$ without `Hodge IV`; $5/18 = 27.8\%$ in NGC 147+185; **$13/38 = 34.2\%$**, 95% CI $[20.7\%, 50.0\%]$, adding And I and And XXV; $12/49 = 24.5\%$ adding Local Group dIrr old GCs).
   - Relative to Carlsten et al. (2022)'s narrow ELVES II Gaussian fit ($\mu_g = -7.016, \sigma_g = 0.565$, predicting $f_{\rm C22} = 3.6\%$ at $M_g > -6.0$), Local Group early-type dwarfs exhibit a **$6.8\times$ to $9.5\times$ faint excess** ($\Delta f = +20.7\%$ over $(-9.5, -5.0]$, binomial test $p = 1.71 \times 10^{-5}$; $\Delta f = +26.9\%$ to $+30.6\%$ down to $M_g = -4.0$, $p = 3.49 \times 10^{-8}$ to $4.05 \times 10^{-10}$). Lifting ELVES II's $-9.5 < M_g < -5.5$ fit truncation shows that Local Group early-type dwarfs follow a broader, slightly fainter-peaked distribution ($\mu_g = -6.51$ to $-6.65$, $\sigma_g = 1.08$ to $1.16$ mag) with only modest skewness preference ($\Delta\ln\mathcal{L}_{\rm ES-G} = -0.01$ to $+1.28$; bright-anchored excess $\Delta f_{\rm br} = +8.5\%$ to $+15.1\%$).
   - **Size–luminosity link:** Among Local Group dwarf GCs with measured half-light radii $r_h$ in $-9.5 < M_g \le -3.9$, **$8/9 = 88.9\%$** of faint clusters ($M_g > -6.0$, median $r_h = 8.53$ pc) have $r_h \ge 5$ pc, versus $9/18 = 50.0\%$ (median $6.05$ pc) for bright clusters ($M_g \le -6.0$). However, all 10 GCs in NGC 147, all 8 in NGC 185, and 5/7 in NGC 205 lack published $r_h$ measurements in this compilation.
   - **Deduplicated HST Local Volume ETGs & spectroscopic audit:** Strictly deduplicating Sharina et al. (2005) and Georgiev et al. (2009a) yields 17 unique early-type hosts and 62 non-nuclear GC candidates ($8/17$ hosts, $18/62 = 29.0\%$ of candidates overlap ELVES II), with $f_{\rm faint}(-6.0 < M_g \le -5.0) = 17/58 = \mathbf{29.3\%}$ ($17/57 = 29.8\%$ for red $(V-I)_0 \ge 0.75$; $14/55 = 25.5\%$ inside $\mu_B = 26.5$; median $r_h = 4.50$ pc faint vs $4.51$ pc bright). In Puzia & Sharina (2008) Table 4, $0/27$ spectroscopically confirmed clusters lie strictly at $M_g > -6.0$ under $M_g = M_V + 0.25$ with $B-I$-inferred $B-V$ for the four `\nodata` entries (faintest is `KK221-27n` at $M_g \approx -6.04$, right on the $-6.0$ boundary).

2. **Mass-matched Virgo dwarfs ($\log M_\star \in [8.15, 9.26]$, ACSVCS) with complete 35-galaxy control fields and measured `table4.bg` completeness:**
   - Using the complete 35-dwarf VizieR `J/ApJS/180/54/table5` control table (5,714 rows with $p_{\rm GC} \ge 0.5$, including `VCC 21, 33, 200, 230, 538, 571, 751`), the full 2,400-row `table2` completeness grid, and the directly measured `bg` column of `J/ApJS/180/54/table4` (median $0.099\,\mathrm{ct\,s^{-1}\,pix^{-1}}$ inside $R < 30''$, quantiles $[0.071, 0.082, 0.099, 0.152, 0.292]$), restricting ACSVCS Virgo dwarfs ($N = 35$ clean dwarfs with $\log M_\star < 9.3$; $N = 22$ with $\log M_\star < 9.0$) to $R < 30''$ ($\approx 2.4$ kpc, $6.9\%$ of the ACS FOV) preserves bin-averaged completeness $\langle f_g \rangle = \mathbf{91.4\%}$ in $(-6.0, -5.5]$ and $\mathbf{79.9\%}$ in $(-5.5, -5.0]$.
   - **Even under the $p_{\rm GC} \ge 0.5$ cut alone**, Virgo dwarfs exhibit a $>5\sigma$ radially concentrated faint GC population inside $R < 30''$: $30$ observed vs $3.12$ (17-ctrl) / $4.67$ (local $60''\text{--}120''$ annulus) in $(-6.0, -5.5]$ ($4.6\sigma$ local excess; net $+26.88$ / $+25.33$), $11$ vs $3.71 / 3.53$ in $(-5.5, -5.0]$ (net $+7.29$ / $+7.47$) — combined $(-6.0, -5.0]$: $41$ observed vs $6.82$ (17-ctrl, $16.6\%$ bkg, net $+34.18$, $5.3\sigma$) / $8.20$ (local, $20.0\%$ bkg, net $+32.80$, $5.1\sigma$) — and $5$ vs $0.12 / 0.93$ in $(-5.0, -4.5]$ (net $+4.88$ / $+4.07$), yielding:
     - $f_{\rm faint}^{\rm Virgo, raw}(-6.0 < M_g \le -5.0) = \mathbf{10.9\%}$ (local-out; 68% CI $[9.1\%, 12.8\%]$, 95% CI $[7.5\%, 14.8\%]$; **$11.1\%$**, 95% CI $[7.6\%, 15.1\%]$, with 17 control fields; $10.2\%$ excluding $R < 3''$; **$9.6\%$**, 95% CI $[5.0\%, 15.9\%]$, local and $10.0\%$ 17-ctrl for $\log M_\star < 9.0$).
     - This is **$6.2\times$ larger** than Carlsten et al. (2022)'s narrow NGVS Virgo Gaussian ($1.8\%$; $>4\times$ even at the 95% lower bound), with forward-Poisson fit $\mu_g = -7.108, \sigma_g = 0.868$ (local) / $\mu_g = -7.060, \sigma_g = 0.914$ (17-ctrl), and mild positive skewness ($\alpha = +1.28$ to $+1.58$, $2\Delta\ln\mathcal{L} = 1.27\text{--}3.73$; bright-anchored $M_g \le -6$ Gaussian predicts $20.5$ net faint GCs vs $32.8$ observed).

3. **Censoring vs. real environmental difference — archival data cannot yet separate the two:**
   - **Evidence that $p_{\rm GC} \ge 0.5$ censoring operates against faint extended clusters:** Within Virgo d93 ($R < 30''$, $p_{\rm GC} \ge 0.5$), $36/322 = 11.2\%$ (up to $7.61$ pc) of bright candidates ($-9.5 < M_g \le -6.0$) have $r_h \ge 5$ pc, compared with **$0/41 = 0.0\%$** (max $4.71$ pc) of faint candidates ($-6.0 < M_g \le -5.0$; one-sided Fisher test $p = 0.0105$, two-sided $p = 0.0222$). Independently, in 16 clean ACSFCS Fornax dwarfs ($\log M_\star < 9.5$, `J/ApJS/221/13`, which preserves $p_{\rm GC} < 0.5$), $p_{\rm GC} < 0.5$ sources at $g \in [24.5, 26.5)$ with $r_h \in [4, 12)$ pc show a **$3.55\times$ inner ($5''\text{--}20''$) over outer ($60''\text{--}120''$) radial excess** concentrated in classic GC colors ($(g-z)_0 \in [0.8, 1.6)$: net $+54.5$ vs $0.0$ at $<0.5$ and $-0.8$ at $\ge 1.6$), whereas complete 35-dwarf ACSVCS control fields are flat/declining ($0.94\times$). At Virgo's faint apparent magnitude $g \in [25.09, 26.09)$, matched-subset $p_{\rm GC} \ge 0.5$ retention in ACSFCS drops to **$0.0\%$** for extended ($5 \le r_h < 12$ pc) GCs versus $71.2\%$ (all GC colors) / $83.3\%$ (blue) for compact ($r_h < 5$ pc) GCs.
   - **Why existing archival data cannot separate $p_{\rm GC}$ censoring from a genuine intrinsic/environmental deficit in Virgo:**
     1. *Wide, color-sensitive transfer uncertainty:* Raw Virgo d93 ($10.9\%$) sits below mass-matched LG dwarfs (`LG-ETG-MM`: $25.0\%$, $\Delta f = +14.1\%$, 95% CI $[+0.1\%, +31.8\%]$, $p = 0.046$; or $\Delta f = +11.3\%$, $p = 0.091$ excluding `N147-HodgeIV`). Transferring ACSFCS censoring at Virgo's apparent $g$ range gives $R_{\rm odds} = 1.43\times$ with a **95% CI of $[0.90, 2.18]\times$** (straddling $1.0$, compatible with zero net censoring bias!) for strictly blue metal-poor GCs ($0.6 \le (g-z)_0 \le 1.25, r_h < 12$ pc), vs $R_{\rm odds} = 2.04\times$ (95% CI $[1.36, 3.01]\times$) when redder clusters ($0.5 \le (g-z)_0 \le 1.6$) are included. De-biased Virgo d93 becomes $14.9\%$ (95% CI $[8.5\%, 23.7\%]$, $p = 0.214$ vs `LG-ETG-MM`) for blue GCs and $20.0\%$ (95% CI $[12.2\%, 29.7\%]$, $p = 0.566$) for all GC colors (Virgo d90: $13.1\%, p = 0.172$ blue; $17.8\%, p = 0.438$ all).
     2. *Color-dependent direct $p_{\rm GC}$-free Fornax comparison:* Directly lifting $p_{\rm GC} \ge 0.5$ in Fornax dwarfs raises $f_{\rm faint}$ from $5.9\%$ (95% CI $[3.0\%, 8.8\%]$) to **$16.5\%$** (95% CI $[10.5\%, 21.6\%]$, $p = 0.250$ vs `LG-ETG-MM`) for all GC colors ($0.5 \le (g-z)_0 \le 1.6$), **but only to $9.8\%$** (95% CI $[5.0\%, 14.1\%]$) for strictly blue metal-poor GCs ($0.6 \le (g-z)_0 \le 1.25$) — still significantly below `LG-ETG-MM` ($\Delta f = +15.2\%$, 95% CI $[+1.6\%, +33.4\%]$, $p = 0.025$) even with zero $p_{\rm GC}$ censoring!
     3. *Forward projections bracket observed Virgo without matching it:* Projecting nearby dwarf GCs through ACSVCS 3D completeness and empirical $(g, r_h)$ $p_{\rm GC} \ge 0.5$ retention at Virgo's measured median `bg = 0.099` ct/s/pix (and at `bg = 0.070` for comparison) gives apparent Virgo fractions of **$1.6\%$** (`1.9%` at `bg = 0.070`) for confirmed Local Group GCs with measured $r_h$ ($N = 22$, true $f = 18.2\%$, where 3/4 faint clusters have $r_h > 7$ pc and NGC 147/185 and 5/7 NGC 205 GCs lack $r_h$ in this compilation) and **$23.7\%$** (`23.8%` at `bg = 0.070`) for deduplicated HST-LV ETGs ($N = 58$, true $f = 29.3\%$, median $r_h = 4.50$ pc). Neither matches observed Virgo ($10.9\%$); they bracket it by wide margins from opposite sides.
     4. *Compact high-retention ($r_h < 5$ pc) diagnostic:* Restricting to $r_h < 5$ pc where $p_{\rm GC} \ge 0.5$ retention is high ($71\text{--}96\%$), Virgo d93 gives $12.1\%$ (95% CI $[8.4\%, 16.5\%]$), matching $p_{\rm GC}$-free Fornax ($12.8\%$ all / $7.5\%$ blue), whereas HST-LV ETGs ($r_h < 5$ pc) remain much higher at $10/33 = 30.3\%$ (95% CI $[16.8\%, 47.1\%]$, $p = 0.008$ vs Virgo — potentially inflated by unconfirmed photometric contaminants) and confirmed LG GCs with measured $r_h < 5$ pc have $0/9$ faint clusters (missing $r_h$ in this compilation for NGC 147/185 and 5/7 NGC 205 GCs). Because `J/ApJS/180/54/table4` omits all $p_{\rm GC} < 0.5$ Virgo sources, current archival data **cannot yet separate $p_{\rm GC}$ censoring from an intrinsic/environmental difference** in Virgo dwarfs.

4. **Lower-mass Virgo regime ($\log M_\star < 8.0$):** Re-analyzing Miller & Lotz (2007) WFPC2 faint Virgo dEs ($M_V > -15.75$, $89\%$ background contamination at $V = 24.97, M_g \approx -5.87$) gives only $f_{\rm faint}(-6.0 < M_g \le -5.7) = 3.8\% \pm 8.2\%$ (95% upper limit $19.9\%$), leaving $\log M_\star < 8.0$ Virgo dwarfs unconstrained below $M_g \approx -5.8$.

---

## Claim

improvement of the published record

We claim that:
1. In **Local Group early-type dwarfs** ($\log M_\star \in [7.6, 8.9]$, resolved-star/spectroscopic membership with host-dependent completeness: measured in outer uncrowded PAndAS fields for NGC 147/185 to 100% at $M_g \approx -5.05 / -4.75$ and 50% at $-3.85 / -3.55$, and unmeasured/assumed for NGC 205, Fornax inner body, and low-latitude Sagittarius), the observed faint ($M_g > -6.0$) cluster fraction is **$24.2\%$** (95% CI $[12.2\%, 40.6\%]$; $23.5\%$ in measured-outer-completeness hosts NGC 147+185 alone; $21.9\%$ excluding unconfirmed `N147-HodgeIV`) over $(-9.5, -5.0]$, and acts as a **lower limit of $30.6\%$** (95% CI $[17.4\%, 46.7\%]$; $34.2\%$ adding And I/XXV) over $(-9.5, -4.0]$ — exceeding Carlsten et al. (2022)'s narrow ELVES II Gaussian ($3.6\%$) by $6.8\text{--}9.5\times$ ($p \le 1.7 \times 10^{-5}$), driven primarily by a broader, slightly fainter-peaked GCLF ($\sigma_g \approx 1.1\text{--}1.2$ mag) whose faintest members with measured sizes are predominantly extended ($8/9 = 88.9\%$ have $r_h \ge 5$ pc).
2. In **Virgo Cluster early-type dwarfs at matched stellar mass** ($\log M_\star \in [8.15, 9.26]$, ACSVCS), radial-aperture cleaning ($R < 30''$) evaluated with the complete 35-galaxy control table (`table5`) and directly measured `table4.bg` completeness ($\langle f_g \rangle = 91.4\%$ in $(-6.0, -5.5]$, $79.9\%$ in $(-5.5, -5.0]$) reveals a radially concentrated faint GC population down to $M_g = -4.5$ with $f_{\rm faint}(-6.0 < M_g \le -5.0) = \mathbf{10.9\%}$ (local-out; 95% CI $[7.5\%, 14.8\%]$; $11.1\%$ with 17 control fields; $6.2\times$ above NGVS's narrow Gaussian) even under the $p_{\rm GC} \ge 0.5$ cut.
3. **Censoring vs. real environmental difference remains unresolved by current archival data:** Although $p_{\rm GC} \ge 0.5$ demonstrably censors faint extended ($r_h \ge 5$ pc) GCs in both Virgo ($0/41$ faint vs $36/322$ bright at $r_h \ge 5$ pc, Fisher $p = 0.0105$) and Fornax ($3.55\times$ inner radial excess at $p_{\rm GC} < 0.5$ vs $0.94\times$ in complete 35-dwarf control fields; $0\%$ faint retention at $5 \le r_h < 12$ pc), existing data **cannot yet separate $p_{\rm GC}$ censoring from a genuine intrinsic/environmental deficit** between Virgo ($10.9\%$ raw) and mass-matched Local Group dwarfs ($25.0\%$). Specifically, (a) the strictly blue-GC ACSFCS transfer multiplier $R_{\rm odds} = 1.43\times$ has a 95% CI of $[0.90, 2.18]\times$ that straddles unity (whereas all-color $R_{\rm odds} = 2.04\times$, 95% CI $[1.36, 3.01]\times$, includes redder diffuse clusters), (b) direct $p_{\rm GC}$-free Fornax dwarfs remain below `LG-ETG-MM` in strictly blue GCs ($9.8\%, p = 0.025$) while agreeing in all GC colors ($16.5\%, p = 0.250$), (c) forward projections into Virgo's $p_{\rm GC} \ge 0.5$ selection yield $1.6\%$ (`1.9%` at `bg = 0.070`) for Local Group GCs with measured $r_h$ and $23.7\%$ (`23.8%` at `bg = 0.070`) for deduplicated HST-LV ETGs — bracketing observed Virgo ($10.9\%$) from opposite sides without matching it — and (d) the compact ($r_h < 5$ pc) high-retention test is blocked by unconfirmed faint HST-LV candidates ($30.3\%$) and missing $r_h$ measurements for NGC 147, NGC 185, and most of NGC 205.

---

## Which open part

PC-7089 asks: *"With confirmed cluster membership and equal, measured completeness below the peak, how large is any faint excess in the nearby low-mass dwarfs, and is a similar excess present in Virgo dwarfs of the same stellar mass?"*

- **Addressed quantitatively here:**
  1. Membership-cleaned bounds on the faint tail in Local Group dwarfs with an explicit **host-by-host audit of measured vs. assumed completeness** (including the strict subset NGC 147+185 that has measured outer-field artificial-cluster completeness down to $M_g \approx -5.0$, plus sensitivity excluding unconfirmed `N147-HodgeIV`), alongside strictly deduplicated HST Local Volume ETGs (quantifying ELVES II overlap and Puzia & Sharina 2008's $0/27$ strict $M_g > -6$ spectroscopic coverage).
  2. Radial-cleaned, measured-background 3D-completeness-corrected measurement of the faint GCLF in mass-matched Virgo ($\log M_\star \in [8.15, 9.26]$) and Fornax ($\log M_\star \in [8.40, 9.48]$) cluster dwarfs down to $M_g = -5.0$ (and detections to $-4.5$), establishing a $>5\sigma$ ($5.1\sigma$ local / $5.3\sigma$ 17-ctrl combined over $(-6.0, -5.0]$) faint GC population in Virgo dwarfs well above NGVS's narrow Gaussian, together with empirical evidence of $p_{\rm GC} \ge 0.5$ censoring against faint extended ($r_h \ge 5$ pc) clusters and quantitative tests of whether censoring alone accounts for the Virgo–Local Group offset.
- **Explicitly still open (requiring unpublished archival data or new observations):**
  1. **Separating $p_{\rm GC}$ censoring from a genuine environmental difference in $\log M_\star \in [8.2, 9.3]$ Virgo dwarfs:** Because VizieR `J/ApJS/180/54/table4` discards all $p_{\rm GC} < 0.5$ Virgo sources, resolving whether Virgo dwarfs truly lack faint extended (or blue) GCs relative to Local Group/Local Volume dwarfs requires releasing the unpublished $p_{\rm GC} < 0.5$ ACSVCS detections (or new deep HST/JWST imaging retaining $r_h = 5\text{--}15$ pc clusters), homogeneous $r_h$ measurements for NGC 147/185/205 GCs, and spectroscopic confirmation of faint HST-LV candidates.
  2. **Measured uniform completeness down to $M_g = -4$ across all Local Group dwarf hosts:** Artificial-cluster injection completeness curves do not yet exist inside the optical bodies of NGC 147, NGC 185, NGC 205, or Fornax, nor across the low-Galactic-latitude Zone of Avoidance for Sagittarius; in outer PAndAS fields of NGC 147/185 completeness already falls to ~50% near $M_g \approx -3.85 / -3.55$.
  3. **Ultra-low-mass Virgo dwarfs ($\log M_\star < 8.0$, Fornax-dSph / ELVES-median analogues):** ACSVCS ends at $\log M_\star = 8.15$ ($M_V \approx -15.5$); Miller & Lotz (2007) WFPC2 suffers $89\%$ background contamination at $M_g \approx -5.87$; NGVS reaches 50% completeness only near $M_g \approx -6.1$. Deep HST/ACS or JWST imaging of $\log M_\star < 8.0$ Virgo dwarfs is still required.
  4. **Direct spectroscopic confirmation at $M_g > -6.0$ beyond the Local Group:** Virgo and Fornax faint-tail measurements rely on statistical $R < 30''$ radial excess rather than object-by-object radial velocities, and almost no non-LG Local Volume dwarf GC candidates at $M_g > -6.0$ have spectroscopic confirmation.

---

## Derivation

### 1. Local Group & Deduplicated HST Local Volume Samples + Host-by-Host Completeness Audit

We assemble non-nuclear GCs in the five classical Local Group early-type dwarfs (`LG-ETG-5`), auditing both membership and **measured vs. assumed completeness** from the primary survey papers for every host:

| Host | $\log M_\star$ | $N_{\rm GC}$ | Measured Completeness Evidence (Primary Literature) | Unmeasured / Assumed Regimes & Caveats |
|---|---:|---:|---|---|
| **NGC 147** | 8.86 | 10 | **Measured in outer uncrowded PAndAS fields** via artificial-cluster visual recovery (`SIMCLUST`/`SKYMAKER`; Veljanoski et al. 2013, `1308.3636` Sec. 3; Huxor et al. 2014, `1404.5807` Sec. 6.2): **100% complete to $M_V \approx -5.3$ ($M_g \approx -5.05$)**; **50% at $M_V \approx -4.1$ ($M_g \approx -3.85$)**; **96.3%** spatial coverage to 15 kpc. | Not 100% complete to $M_g = -4$; compact $c \ge 2$ clusters drop earlier (~80% at $M_V=-5$, 50% at $-4.6$; Huxor+14); **central optical-body crowding unmeasured**. `Hodge IV` ($M_V=-5.78, M_g=-5.43$) lacks HST/RV confirmation and is flagged as a possible asterism. |
| **NGC 185** | 8.47 | 8 | **Measured in outer uncrowded PAndAS fields** (Veljanoski et al. 2013, Sec. 3; Huxor et al. 2014, Sec. 6.2): **100% complete to $M_V \approx -5.0$ ($M_g \approx -4.75$)**; **50% at $M_V \approx -3.8$ ($M_g \approx -3.55$)**; **93.5%** spatial coverage to 15 kpc. | Same compact-$c$, thumbnail-test, and unmeasured central-body crowding caveats as NGC 147; not 100% complete to $M_g = -4$. |
| **NGC 205** | 8.84 | 7 | **Unmeasured / assumed (likely incomplete below $M_g \sim -6$).** | At $R_{\rm proj} \approx 8.3$ kpc from M31, sits well inside PAndAS's 25 kpc uniform-search boundary (Huxor et al. 2014, Sec. 2.3 & 4.1); Peacock et al. (2010, `0910.5475`, Sec. 3.3.3 & 4.1) explicitly state faint/extended clusters projected against M31's bright structured disk are missed. Historical plate searches leave ~50 RBC candidates within $20'$ without complete RV separation from M31 halo (Sharina et al. 2006, `astro-ph/0608227`). |
| **Fornax dSph** | 7.59 | 6 | **No measured artificial-cluster completeness curve inside Fornax's body** (completeness to $M_g = -4$ is **assumed**). | Mackey & Gilmore (2003, `astro-ph/0211396`) assumed 5-GC completeness, yet Wang et al. (2019, `1902.04589`) visually rediscovered diffuse Fornax 6 ($M_V = -4.8 \pm 0.4, r_h = 11.3$ pc, $0.27$ kpc projected; confirmed by Pace et al. 2021, `2105.00064`; LVDB $M_V = -5.00, r_h = 8.53$ pc) after automated DES Y3/DR1 `SExtractor` catalogs missed it due to crowding. DES+PS1 selection functions (Drlica-Wagner et al. 2020, `1912.03302`) mask classical dwarfs and neglect stellar blending. |
| **Sagittarius dSph** | 8.30 | 6 (M25) / 8 (LM10) | **Measured only in high-latitude footprints** (SDSS DR5: $M_{V,\rm lim} = -3.4$ at 90 kpc, Koposov et al. 2008 `0706.2687`; DES+PS1: ~75% of high-$\lvert b\rvert$ sky with $E(B-V)<0.2$, 50% detectability at $D = 90.5$ kpc reaches $M_V \approx -1.2$ to $-1.6$ in DES and $-3.2$ to $-3.6$ in PS1 for $r_{1/2} = 3\text{--}10$ pc, Drlica-Wagner et al. 2020). | **All-sky completeness is NOT 100% measured:** DES+PS1 mask ~7,400 $\mathrm{deg}^2$ along the Galactic plane/bulge ($E(B-V)>0.2$) and $\delta < -25^\circ$ outside DES — where Sgr's core and stream wraps cross the Zone of Avoidance (Law & Majewski 2010 `1005.5390`, Sec. 7; Harris 2010 `1012.3224`, Sec. 5). Membership varies between Massari (2025, `2503.14657`) and Law & Majewski (2010). |
| **And I, And XXV, Eri II** | 5.08–6.77 | 3 | **Unmeasured / inhomogeneous** (targeted HST/LBT/Magellan discoveries; Caldwell et al. 2017 `1708.03596`; Cusano et al. 2016 `1606.06862`; Crnojević et al. 2016 `1604.08590`; LVDB `2411.07424`). | Caldwell et al. (2017) explicitly note M31 searches are incomplete at $M_V \sim -3.4$ and `And I-GC1` lacks an RV (and has $M_V \sim -3.4$ in Caldwell+17 vs $-4.35$ in LVDB); `And XXV-GC1` is a possible nucleus; `Eri II-GC` ($M_V = -2.89$ to $-3.5$) lies fainter than $M_g = -4$. |
| **NGC 6822 & LG dIrrs** (`WLM`, `Pegasus`, `Sex A/B`) | 7.09–8.51 | 13 | **Unmeasured / incomplete below $M_g \sim -5$** (Hwang et al. 2011 `1106.2878`; Huxor et al. 2013 `1211.3896`; Veljanoski et al. 2015 `1506.00951`; Hodge et al. 1999 `astro-ph/9904316`; Beasley et al. 2019 `1904.01084`; Sharina et al. 2007 `0704.3908`). | NGC 6822 CFHT/MegaCam visual searches exclude the crowded central body and lack artificial-cluster recovery curves; faint extended `SC5` ($M_V \gtrsim -4.6$, excluded for lacking RV) is barely detected in an 11,000 s $r$-band stack and undetected in $g,i$ (Huxor+13; Veljanoski+15). |

Because missing faint clusters in NGC 205, Fornax, Sagittarius, or the inner bodies of NGC 147/185 can only increase the faint fraction, the Local Group values—especially over $(-9.5, -4.0]$ where even NGC 147/185 drop to ~50% outer-field completeness—represent **lower limits** on the true faint tail (subject to the single unconfirmed `N147-HodgeIV`, tested explicitly alongside the strict measured-outer-completeness subset `NGC 147 + NGC 185`).

Photometry follows Veljanoski et al. (2013) direct $g_0$ for NGC 147/185 (`PA-N147-3` CCD-split uses $M_V + 0.25$) and LVDB/Peacock et al. (2010)/Harris (2010) $M_V$ transformed via $M_g = M_V + 0.25$ (verified identical for `LG-ETG-5` under Carlsten et al. 2022's $M_V + 0.20$). Unbinned maximum-likelihood fits evaluate truncated symmetric Gaussian, bright-anchored Gaussian ($M_g \le -6.0$), Jordán et al. (2007) Evolved Schechter, and Skew-Normal models, plus Jeffreys Beta($n_f + 1/2, n - n_f + 1/2$) credible intervals and binomial tests against ELVES II ($\mu_g = -7.016, \sigma_g = 0.565 \implies f_{\rm C22} = 3.59\%$ over $(-9.5,-5.0]$ and $3.61\%$ over $(-9.5,-4.0]$). For HST Local Volume ETGs, we parse and deduplicate Sharina et al. (2005) and Georgiev et al. (2009a) (preferring ACS over WFPC2 on `KK 27`), yielding 17 hosts and 62 non-nuclear GCCs ($8/17$ hosts, $18/62 = 29.0\%$ overlapping ELVES II), and verify Puzia & Sharina (2008) Table 4 ($0/27$ confirmed GCs strictly at $M_g > -6.0$ under $M_V + 0.25$ with $B-I$-inferred $B-V$ for four `\nodata` entries, with `KK221-27n` at $M_g \approx -6.04$).

### 2. Radial-Aperture Cleaning & Directly Measured `table4.bg` 3D Completeness in ACSVCS Virgo Dwarfs

From Peng et al. (2008, `J/ApJ/681/197`), Mei et al. (2007, `J/ApJ/655/144`), and Ferrarese et al. (2006, `J/ApJS/164/334`), we select all clean ACSVCS Virgo dwarfs excluding M87/M49 tidal-halo-contaminated companions (`VCC 1192, 1199, 1297, 1327`) and diffuse-cluster hosts (`VCC 798, 2095`): **$N = 35$ dwarfs** with $\log M_\star < 9.3$ ($8.15 \le \log M_\star \le 9.26$, median $R_{e,g} = 10.4''$, 27/35 with individual SBF distances and 8 at Virgo mean $(m-M)_0 = 31.09$) and **$N = 22$ dwarfs** with $\log M_\star < 9.0$. Direct comparison against Jordán et al. (2007) Table 1 confirms `gmag` in Jordán et al. (2009, `J/ApJS/180/54/table4`) is already foreground-dereddened.

Restricting to $R < 30''$ ($\approx 2.4$ kpc $\approx 3 R_e$, $6.93\%$ of the $202'' \times 202''$ ACS/WFC FOV) removes $93\%$ of outer-field contamination. Analytic disk-intersecting-square annulus areas give $A(R < 30'') / A(60'' \le R < 120'') = 0.1038$, enabling independent subtraction via (i) each galaxy's own outer annulus $60'' \le R < 120''$ (canceling any uniform intracluster GC/background sheet) and (ii) the **complete 35-dwarf** 17 customized high-latitude control fields from VizieR `J/ApJS/180/54/table5` (5,714 rows with $p_{\rm GC} \ge 0.5$, explicitly including all 7 `VCC < 1000` dwarfs: `VCC 21, 33, 200, 230, 538, 571, 751`).

Per-object 3D completeness $f(g, r_h, I_b)$ is interpolated directly on the **full 2,400-row** VizieR `J/ApJS/180/54/table2` $g$-band grid using the **directly measured `bg` column** of `J/ApJS/180/54/table4` (in $\mathrm{ct\,s^{-1}\,pix^{-1}}$, matching `table2`'s $[0.0518, 6.0713]\,\mathrm{ct\,s^{-1}\,pix^{-1}}$ axis and `J/ApJS/221/13/table2`'s `bg` definition). Inside $R < 30''$, measured `table4.bg` quantiles are $[0.071, 0.082, 0.099, 0.152, 0.292]\,\mathrm{ct\,s^{-1}\,pix^{-1}}$—substantially higher than the previously modelled Sérsic background ($[0.035, 0.041, 0.057, 0.106, 0.237]$)—updating Virgo d93 completeness to $\langle f_g \rangle = 91.4\%$ in $(-6.0, -5.5]$ and $79.9\%$ in $(-5.5, -5.0]$. End-to-end validation on the 16 Virgo giants ($\log M_\star \ge 10.5$, excluding diffuse-cluster hosts `VCC 798, 2095`; $R < 60''$, complete 16-giant `table5` including `VCC 369, 731, 759, 763, 881`, and measured `table4.bg`) recovers $\mu_g = -7.346, \sigma_g = 1.267, 2\Delta\ln\mathcal{L}_{\rm SN-G} = 0.25$ (symmetric), reproducing Jordán et al. (2007) and Villegas et al. (2010).

Binned forward-Poisson fits ($0.2$-mag bins over $[-9.6, -4.6]$) analytically profile out the closed-form nonnegative background rate $\hat{B}_k(s_k)$ in every bin via
$$\alpha(1+\alpha)B_k^2 + \big[(1+\alpha)s_k - \alpha(N_{\rm in,k}+N_{\rm out,k})\big]B_k - s_k N_{\rm out,k} = 0.$$
Non-parametric $f_{\rm faint}(-6.0 < M_g \le -5.0)$ uses bin-averaged completeness in $0.5$-mag sub-bins (verified against core-excluded $3'' \le R < 30''$) with 5,000-draw galaxy-level bootstrap CIs. We also confirm that Jordán et al. (2007) Table 1's full-FOV `Rh < 5 pc` minus `pGC >= 0.5` excess is a mass-independent $+5.0$ to $+8.0$ objects/FOV Virgo-field offset (`d90`: $+6.00$, `d93`: $+5.54$, intermediates: $+4.98$, giants: $+8.03$), explaining why full-FOV dwarf $f_{\rm faint}$ inflates to $34\text{--}41\%$.

### 3. Empirical Diagnostics of $p_{\rm GC} \ge 0.5$ Censoring vs. Real Environmental Difference

In ACSFCS (Jordán et al. 2015; 2017 erratum; `J/ApJS/221/13/table2`), which preserves $p_{\rm GC} < 0.5$, 16 clean Fornax dwarfs ($\log M_\star \in [8.40, 9.48]$, Liu et al. 2019; Blakeslee et al. 2009; excluding FCC 202 inside NGC 1399's halo) demonstrate that Jordán et al.'s radius-blind 2D $(z, r_h)$ classifier rejects genuine faint extended GCs:
1. **Smooth radial concentration:** At $g \in [24.5, 26.5)$, $p_{\rm GC} < 0.5$ sources with $r_h \in [4, 12)$ pc decline smoothly from $8.75$ ($0\text{--}5''$) $\to 5.31$ ($5\text{--}10''$) $\to 2.98$ ($10\text{--}20''$) $\to 1.55$ ($20\text{--}30''$) $\to 0.91\text{--}1.03$ ($60\text{--}120''$) per $10^3\,\mathrm{arcsec}^2$ per galaxy ($3.55\times$ inner/outer excess), while complete 35-dwarf ACSVCS control fields (`table5`, individual SBF distances) remain flat/declining ($0.94\times$, dropping to $0.45$ inside $R < 5''$).
2. **Classic GC color locus:** Inside $5'' \le R < 30''$ at $g \ge 24.5$, the $p_{\rm GC} < 0.5$ excess peaks at $(g-z)_0 \in [0.8, 1.2)$ ($+32.94$) and $[1.2, 1.6)$ ($+21.51$) with $+7.90$ in $[0.5, 0.8)$, and vanishes outside ($0.00$ at $<0.5$, $-0.83$ at $\ge 1.6$).
3. **Direct Virgo size truncation:** Inside Virgo d93 ($R < 30''$, $p_{\rm GC} \ge 0.5$), $36/322$ ($11.2\%$, max $7.61$ pc) of bright GCs have $r_h \ge 5$ pc versus $0/41$ ($0.0\%$, max $4.71$ pc) of faint GCs (Fisher one-sided $p = 0.0105$), mirroring ACSFCS matched-subset $p_{\rm GC} \ge 0.5$ retention at Virgo's faint $g \in [25.09, 26.09)$: $0.0\%$ at $5 \le r_h < 12$ pc versus $71.2\%$ (all GC colors) / $83.3\%$ (blue) at $r_h < 5$ pc.

However, four quantitative tests show that **censoring cannot yet be separated from an intrinsic/environmental difference** with current archival catalogs:
- **Apparent-$g$-matched transfer ($g \in [21.59, 25.09)$ vs $[25.09, 26.09)$):** Transforming odds via $O_{\rm deb} = R_{\rm odds} O_{\rm raw}$ where $R_{\rm odds} = \epsilon_{\rm br}/\epsilon_{\rm fn}$ gives $R_{\rm odds} = 1.43\times$ with **95% CI $[0.90, 2.18]\times$** (straddling $1.0$!) for strictly blue metal-poor GCs ($0.6 \le (g-z)_0 \le 1.25, r_h < 12$ pc), and $R_{\rm odds} = 2.04\times$ (95% CI $[1.36, 3.01]\times$) for all GC colors ($0.5 \le (g-z)_0 \le 1.6, r_h < 12$ pc, including redder diffuse star clusters). Joint 5,000-draw paired galaxy bootstraps + Jeffreys Beta posterior draws for `LG-ETG-MM` ($7/28 = 25.0\%$) give de-biased Virgo d93 $14.9\%$ ($p = 0.214$) for blue and $20.0\%$ ($p = 0.566$) for all colors, but the blue correction is statistically indistinguishable from no correction ($R_{\rm odds} = 1$).
- **Direct $p_{\rm GC}$-free Fornax comparison:** Without any transfer, $p_{\rm GC}$-free Fornax d95 ($r_h < 12$ pc) agrees with `LG-ETG-MM` for all GC colors ($16.5\%, p = 0.250$) **but disagrees for strictly blue metal-poor GCs** ($9.8\%$, 95% CI $[5.0\%, 14.1\%]$, $\Delta f = +15.2\%, p = 0.025$), showing that the cluster-vs-LG comparison depends critically on whether redder $(g-z)_0 \in (1.25, 1.6]$ clusters are included.
- **Forward projection into Virgo's $p_{\rm GC} \ge 0.5$ selection:** Passing confirmed LG GCs with measured $r_h$ ($N = 22$, true $f = 18.2\%$) and deduplicated HST-LV ETGs ($N = 58$, true $f = 29.3\%$) through ACSVCS 3D completeness and empirical $(g, r_h)$ retention at Virgo's measured median `bg = 0.099` ct/s/pix predicts apparent Virgo fractions of **$1.6\%$** (LG; `1.9%` at `bg = 0.070`) and **$23.7\%$** (HST-LV; `23.8%` at `bg = 0.070`) — bracketing observed Virgo ($10.9\%$) from opposite sides without matching it.
- **Compact high-retention ($r_h < 5$ pc) test:** Where censoring is mild, Virgo d93 ($12.1\%$, 95% CI $[8.4\%, 16.5\%]$) matches Fornax ($12.8\%$ all / $7.5\%$ blue), whereas HST-LV ETGs ($r_h < 5$ pc) sit at $10/33 = 30.3\%$ ($p = 0.008$ vs Virgo, unconfirmed photometrically) and confirmed LG GCs with measured $r_h < 5$ pc sit at $0/9$ (missing $r_h$ in this compilation for NGC 147/185 and 5/7 NGC 205 GCs).

Finally, we re-analyze Miller & Lotz (2007) Tables 2 and 4 ($N_{\rm net} = N_{\rm GC}(1 - f_{\rm bkg})$) at modern Virgo $(m-M)_0 = 31.09$ ($M_g = V - 30.84$).

---

## Verification

Running `verify.py` standalone from `/tmp` (Python 3 stdlib + `numpy` + `scipy`, zero network access, zero external files, runtime $\approx 6.6$ s) verifies the SHA-256 payload checksum, confirms all 35 Virgo d93 VCCs in `table5`, directly measured `table4.bg`, and the full 2,400-row `table2` grid, executes every statistical fit, radial-profile test, bootstrap CI, forward projection, and control validation, and exits `0`. Verbatim output:

```text
========================================================================
PC-7089 STANDALONE ARCHIVAL VERIFICATION SUITE (REVISED)
========================================================================

--- SECTION 1: LOCAL GROUP DWARF GCs (HOST-DEPENDENT COMPLETENESS) ---
  [LG-ETG-5 (Massari25, direct g0)] (-9.5,-5.0]: N=33, N_fn= 8, f_faint=0.242 (68% [0.176,0.324], 95% [0.122,0.406])
     Full-G: mu=-6.56, sig=1.11 | vs C22(0.036): 6.75x (df=+0.207, p=1.71e-05) | Bright-G: mu=-6.85, sig=0.91 (f_br=0.158, df=+0.085)
     dLL(ES-G)=+0.11, dLL(SN-G)=+0.25, skew=-0.17 (boot p=0.322)
  [LG-ETG-5 (Massari25, M_V+0.20)] (-9.5,-5.0]: N=33, N_fn= 8, f_faint=0.242 (68% [0.176,0.324], 95% [0.122,0.406])
     Full-G: mu=-6.65, sig=1.08 | vs C22(0.036): 6.75x (df=+0.207, p=1.71e-05) | Bright-G: mu=-6.96, sig=0.87 (f_br=0.125, df=+0.118)
     dLL(ES-G)=-0.01, dLL(SN-G)=+0.14, skew=-0.17 (boot p=0.382)
  [LG-ETG-5 (LawMaj10 Sgr)] (-9.5,-5.0]: N=35, N_fn= 9, f_faint=0.257 (68% [0.191,0.337], 95% [0.136,0.417])
     Full-G: mu=-6.53, sig=0.94 | vs C22(0.036): 7.16x (df=+0.221, p=2.99e-06) | Bright-G: mu=-6.87, sig=0.71 (f_br=0.106, df=+0.151)
     dLL(ES-G)=+1.28, dLL(SN-G)=+4.08, skew=+0.15 (boot p=0.081)
  [LG-ETG-MM (logM* 8.3-8.9)] (-9.5,-5.0]: N=28, N_fn= 7, f_faint=0.250 (68% [0.178,0.339], 95% [0.119,0.429])
     Full-G: mu=-6.54, sig=1.16 | vs C22(0.036): 6.96x (df=+0.214, p=4.67e-05) | Bright-G: mu=-6.70, sig=1.05 (f_br=0.211, df=+0.039)
     dLL(ES-G)=+0.01, dLL(SN-G)=+0.08, skew=-0.26 (boot p=0.429)
  [LG-Measured-Outer (NGC147+185)] (-9.5,-5.0]: N=17, N_fn= 4, f_faint=0.235 (68% [0.150,0.351], 95% [0.085,0.467])
  [LG-Measured-Outer excl HodgeIV] (-9.5,-5.0]: N=16, N_fn= 3, f_faint=0.188 (68% [0.110,0.302], 95% [0.056,0.421])
  [LG-ETG-5 excl N147-HodgeIV] (-9.5,-5.0]: N=32, N_fn= 7, f_faint=0.219 (68% [0.155,0.300], 95% [0.104,0.382])
  [LG-ETG-MM excl N147-HodgeIV] (-9.5,-5.0]: N=27, N_fn= 6, f_faint=0.222 (68% [0.153,0.311], 95% [0.098,0.402])
  [LG-All (+dIrr old GCs)] (-9.5,-5.0]: N=46, N_fn= 9, f_faint=0.196 (68% [0.144,0.260], 95% [0.101,0.327])
  [LG-ETG-5 (to M_g=-4, lower lim)] (-9.5,-4.0]: N=36, N_fn=11, f_faint=0.306 (68% [0.235,0.387], 95% [0.174,0.467])
     Full-G: mu=-6.51, sig=1.16 | vs C22(0.036): 8.47x (df=+0.269, p=3.49e-08) | Bright-G: mu=-6.85, sig=0.91 (f_br=0.175, df=+0.131)
     dLL(ES-G)=+0.11, dLL(SN-G)=+0.31, skew=+0.11 (boot p=0.248)
  [LG-ETG-5 excl HodgeIV (to -4)] (-9.5,-4.0]: N=35, N_fn=10, f_faint=0.286 (68% [0.216,0.367], 95% [0.157,0.448])
  [LG-Measured-Outer (NGC147+185)] (-9.5,-4.0]: N=18, N_fn= 5, f_faint=0.278 (68% [0.187,0.393], 95% [0.115,0.506])
  [LG-ETG-All (+AndI/AndXXV)] (-9.5,-4.0]: N=38, N_fn=13, f_faint=0.342 (68% [0.270,0.422], 95% [0.207,0.500])
     Full-G: mu=-6.32, sig=1.35 | vs C22(0.036): 9.48x (df=+0.306, p=4.05e-10) | Bright-G: mu=-6.85, sig=0.91 (f_br=0.175, df=+0.167)
     dLL(ES-G)=+0.70, dLL(SN-G)=+0.99, skew=+0.19 (boot p=0.091)
  [LG-All (+dIrr old GCs)] (-9.5,-4.0]: N=49, N_fn=12, f_faint=0.245 (68% [0.189,0.311], 95% [0.141,0.378])
  LG Size-Luminosity (N=27 with measured r_h, M_g in (-9.5,-3.9]):
     Bright (M_g<=-6, N=18): med r_h=6.05 pc, frac(r_h>=5pc)=0.500 (9/18)
     Faint  (M_g> -6, N=9): med r_h=8.53 pc, frac(r_h>=5pc)=0.889 (8/9), MWU p=0.1458
  LG Measured-r_h in (-9.5,-5.0] (N=22; NGC147/185 & 5/7 NGC205 lack r_h): compact r_h<5pc -> 0/9 faint

--- SECTION 2: DEDUPLICATED HST-LV ETGs & SPECTROSCOPIC AUDIT ---
  Deduplicated HST-LV ETGs (S05+G09, non-nuc): 17 hosts, 62 GCs
  Overlap with ELVES II: 8/17 hosts (18/62 = 29.0% of GCs)
  [HST-LV ETG dedup non-nuc] (-9.5,-5.0]: N=58, N_fn=17, f_faint=0.293 (68% [0.237,0.356], 95% [0.188,0.418])
     Full-G: mu=-6.41, sig=1.00 | vs C22(0.036): 8.17x (df=+0.257, p=1.32e-11) | Bright-G: mu=-6.76, sig=0.78 (f_br=0.155, df=+0.138)
     dLL(ES-G)=+0.41, dLL(SN-G)=+0.39, skew=-0.20 (boot p=0.251)
  [HST-LV ETG dedup red V-I>=0.75] (-9.5,-5.0]: N=57, N_fn=17, f_faint=0.298 (68% [0.242,0.362], 95% [0.192,0.425])
  [HST-LV ETG dedup in-isophote] (-9.5,-5.0]: N=55, N_fn=14, f_faint=0.255 (68% [0.201,0.317], 95% [0.154,0.380])
  [HST-LV ETG compact r_h<5pc] (-9.5,-5.0]: N=33, N_fn=10, f_faint=0.303 (68% [0.230,0.388], 95% [0.168,0.471])
  HST-LV ETG sizes in (-9.5,-5.0]: bright med r_h=4.51 pc (N=41), faint med r_h=4.50 pc (N=17)
  Puzia & Sharina (2008) Table 4 confirmed GCs: N=27, faintest M_g=-6.04 (KK221-27n, B-V inferred from B-I), count strictly M_g>-6.0: 0

--- SECTION 3: ACSVCS VIRGO DWARFS (R<30", MEASURED table4.bg, 35-VCC table5) ---
  Control Validation — Virgo Giants (N=16, logM>=10.5, R<60", complete table5 & table4.bg): mu_g=-7.346, sig_g=1.267, 2dLL(SN-G)=0.25 (symmetric!)
  Input Audit: table5 covers 35/35 VCCs (5714 rows, incl. VCC 21,33,200,230,538,571,751); table2=2400 rows
  Background Audit (R<30"): measured table4.bg [10,25,50,75,90]% = [0.071, 0.082, 0.099, 0.152, 0.292] ct/s/pix (old Sersic model: [0.035, 0.041, 0.057, 0.106, 0.237])
  Virgo d93 (N=35) Radial-Cleaned Raw Counts (R<30", 6.9% of ACS area):
     M_g in ( -9.5, -6.0]: N_in=322, C_17f=13.24 (net +308.76), C_loc=20.13 (net +301.87, S/N=16.8s)
     M_g in ( -6.0, -5.5]: N_in= 30, C_17f= 3.12 (net +26.88), C_loc= 4.67 (net +25.33, S/N=4.6s)
     M_g in ( -5.5, -5.0]: N_in= 11, C_17f= 3.71 (net  +7.29), C_loc= 3.53 (net  +7.47, S/N=2.2s)
     M_g in ( -5.0, -4.5]: N_in=  5, C_17f= 0.12 (net  +4.88), C_loc= 0.93 (net  +4.07, S/N=1.8s)
     Combined (-6.0, -5.0]: N_in= 41, C_17f= 6.82 (net +34.18, bkg 16.6%, S/N=5.3s), C_loc= 8.20 (net +32.80, bkg 20.0%, S/N=5.1s)
  Virgo d93 Internal Size Truncation (R<30", pGC>=0.5): bright r_h>=5pc = 36/322 (11.2%, max 7.61 pc) vs faint = 0/41 (0.0%, max 4.71 pc), Fisher p=0.0105 (1-sided) / 0.0222 (2-sided)
  [Virgo d93 (N=35, logM<9.3, R<30")   ] (local, <f_g>=0.914/0.799): N_br=302.3, N_fn=37.1 | f_faint=0.109 (68% [0.091,0.128], 95% [0.075,0.148])
  [Virgo d93 (N=35, logM<9.3, R<30")   ] (17f  , <f_g>=0.914/0.799): N_br=309.2, N_fn=38.5 | f_faint=0.111 (68% [0.092,0.130], 95% [0.076,0.151])
  [Virgo d93 excl core (3"<=R<30")     ] (local, <f_g>=0.958/0.863): N_br=273.1, N_fn=30.9 | f_faint=0.102 (68% [0.082,0.123], 95% [0.065,0.146])
  [Virgo d93 aperture check (R<20")    ] (local, <f_g>=0.893/0.705): N_br=241.5, N_fn=32.3 | f_faint=0.118 (68% [0.097,0.140], 95% [0.078,0.163])
  [Virgo d93 aperture check (R<45")    ] (local, <f_g>=0.927/0.839): N_br=332.1, N_fn=34.7 | f_faint=0.095 (68% [0.078,0.113], 95% [0.063,0.130])
  [Virgo d93 compact (r_h<5pc, R<30")  ] (local, <f_g>=0.914/0.799): N_br=269.6, N_fn=37.3 | f_faint=0.121 (68% [0.101,0.143], 95% [0.084,0.165])
  [Virgo d90 (N=22, logM<9.0, R<30")   ] (local, <f_g>=0.934/0.785): N_br=159.5, N_fn=16.9 | f_faint=0.096 (68% [0.070,0.125], 95% [0.050,0.159])
  [Virgo d90 (N=22, logM<9.0, R<30")   ] (17f  , <f_g>=0.934/0.785): N_br=161.8, N_fn=17.9 | f_faint=0.100 (68% [0.071,0.131], 95% [0.049,0.167])
  Virgo d93 Forward-Poisson Fit (local): mu=-7.108, sig=0.868, 2dLL(SN-G)=1.27 (alpha=+1.28); bright-G (-7.18,0.81) obs net=32.8 vs pred=20.5
  Virgo d93 Forward-Poisson Fit (17-ctrl): mu=-7.060, sig=0.914, 2dLL(SN-G)=3.73 (alpha=+1.58); vs NGVS narrow Virgo G (f=0.018): ratio=6.18x (local) / 6.27x (17-ctrl)
  J07 Table 1 Full-FOV Diagnostic (extra Rh<5pc minus pGC>=0.5 faint objects per ACS FOV):
     d90 (N=12): pGC>=0.5 f=0.124 | Rh<5pc f=0.413 | extra_faint/FOV = +6.00
     d93 (N=20): pGC>=0.5 f=0.110 | Rh<5pc f=0.343 | extra_faint/FOV = +5.54
     int (N=30): pGC>=0.5 f=0.094 | Rh<5pc f=0.186 | extra_faint/FOV = +4.98
     gnt (N=16): pGC>=0.5 f=0.175 | Rh<5pc f=0.194 | extra_faint/FOV = +8.03

--- SECTION 4: ACSFCS FORNAX DWARFS (pGC<0.5 RADIAL EXCESS & TRANSFER) ---
  Radial Surface Density (per 10^3 arcsec^2) at g in [24.5,26.5), pGC<0.5, rh 4-12 pc:
     R in [  0,  5)": ACSFCS dwarfs =  8.754 (N= 11) | ACSVCS 17-ctrl (35 VCCs) =  0.449
     R in [  5, 10)": ACSFCS dwarfs =  5.305 (N= 20) | ACSVCS 17-ctrl (35 VCCs) =  1.148
     R in [ 10, 20)": ACSFCS dwarfs =  2.984 (N= 45) | ACSVCS 17-ctrl (35 VCCs) =  1.025
     R in [ 20, 30)": ACSFCS dwarfs =  1.552 (N= 39) | ACSVCS 17-ctrl (35 VCCs) =  0.994
     R in [ 30, 45)": ACSFCS dwarfs =  1.485 (N= 84) | ACSVCS 17-ctrl (35 VCCs) =  1.115
     R in [ 45, 60)": ACSFCS dwarfs =  1.137 (N= 90) | ACSVCS 17-ctrl (35 VCCs) =  1.034
     R in [ 60, 90)": ACSFCS dwarfs =  1.026 (N=232) | ACSVCS 17-ctrl (35 VCCs) =  1.169
     R in [ 90,120)": ACSFCS dwarfs =  0.910 (N=191) | ACSVCS 17-ctrl (35 VCCs) =  1.069
  Inner(5-20")/Outer(60-120") surface density ratio: ACSFCS dwarfs = 3.55x | ACSVCS 17-ctrl (35 VCCs) = 0.94x (flat/declining!)
  ACSFCS pGC<0.5 inner (5-30") color excess at g>=24.5:
     (g-z) in [-1.0, 0.5): in= 0, out*r= 0.00, net= +0.00
     (g-z) in [ 0.5, 0.8): in=20, out*r=12.10, net= +7.90
     (g-z) in [ 0.8, 1.2): in=51, out*r=18.06, net=+32.94
     (g-z) in [ 1.2, 1.6): in=32, out*r=10.49, net=+21.51
     (g-z) in [ 1.6, 5.0): in= 3, out*r= 3.83, net= -0.83
  [Fornax d95: pGC >= 0.5 ONLY                 ]: N_br=179.0, N_fn=11.2 | f_faint=0.059 (68% [0.044,0.073], 95% [0.030,0.088])
  [Fornax d95: pGC-FREE rh<5pc, ALL 0.5..1.6   ]: N_br=143.2, N_fn=21.0 | f_faint=0.128 (68% [0.103,0.152], 95% [0.078,0.174])
  [Fornax d95: pGC-FREE rh<5pc, BLUE 0.6..1.25 ]: N_br=139.8, N_fn=11.4 | f_faint=0.075 (68% [0.056,0.097], 95% [0.039,0.120])
  [Fornax d95: pGC-FREE rh<12pc, BLUE 0.6..1.25]: N_br=221.0, N_fn=24.0 | f_faint=0.098 (68% [0.074,0.120], 95% [0.050,0.141])
  [Fornax d95: pGC-FREE rh<12pc, ALL 0.5..1.6  ]: N_br=236.8, N_fn=46.7 | f_faint=0.165 (68% [0.135,0.191], 95% [0.105,0.216])
  Apparent-g-Matched Transfer Multiplier (measured at Virgo's apparent g in [21.59,25.09) vs [25.09,26.09)):
     BLUE metal-poor rh<12pc (0.6<=g-z<=1.25)  : eps_br=0.84, eps_fn=0.59 -> R_odds=1.43x (68% [1.12,1.78]x, 95% [0.90,2.18]x)
     ALL GC colors rh<12pc (0.5<=g-z<=1.6)     : eps_br=0.79, eps_fn=0.39 -> R_odds=2.04x (68% [1.66,2.50]x, 95% [1.36,3.01]x)
  ACSFCS Matched-Subset pGC>=0.5 Retention at Virgo Bright [21.59,25.09) vs Faint [25.09,26.09):
     Compact rh<5pc (all 0.5..1.6)   : bright=0.962, faint=0.712
     Compact rh<5pc (blue 0.6..1.25) : bright=0.959, faint=0.833
     Extended 5<=rh<12pc (0.5..1.6)  : bright=0.488, faint=0.000

--- SECTION 5: CENSORING vs REAL DIFFERENCE DIAGNOSTICS & MILLER & LOTZ (2007) ---
  Virgo d93 RAW pGC>=0.5 vs LG-MM      [none   ]: f_Virgo_raw=0.109 (95% [0.075,0.148]) | df(LG_MM-Virgo)=+0.141 (95% [+0.001,+0.318], p=0.046)
  Virgo d90 RAW pGC>=0.5 vs LG-MM      [none   ]: f_Virgo_raw=0.096 (95% [0.050,0.159]) | df(LG_MM-Virgo)=+0.154 (95% [+0.008,+0.339], p=0.038)
  Virgo d93 RAW vs LG-MM excl HodgeIV  [none   ]: f_Virgo_raw=0.109 | df=+0.113 (95% [-0.015,+0.291], p=0.091)
  Virgo d93 de-biased vs LG-MM         [blue   ]: f_Virgo_deb=0.149 (95% [0.085,0.237]) | df(LG-Virgo)=+0.101 (95% [-0.054,+0.287], 2-sided p=0.214)
  Virgo d93 de-biased vs LG-MM         [all    ]: f_Virgo_deb=0.200 (95% [0.122,0.297]) | df(LG-Virgo)=+0.050 (95% [-0.115,+0.241], 2-sided p=0.566)
  Virgo d90 de-biased vs LG-MM         [blue   ]: f_Virgo_deb=0.131 (95% [0.062,0.236]) | df(LG-Virgo)=+0.119 (95% [-0.050,+0.310], 2-sided p=0.172)
  Virgo d90 de-biased vs LG-MM         [all    ]: f_Virgo_deb=0.178 (95% [0.088,0.304]) | df(LG-Virgo)=+0.072 (95% [-0.112,+0.271], 2-sided p=0.438)
  Fornax d95 DIRECT pGC-free BLUE      [direct ]: f_Fornax=0.098 (95% [0.050,0.141]) | df(LG_MM-Fornax)=+0.152 (95% [+0.016,+0.334], p=0.025)
  Fornax d95 DIRECT pGC-free ALL       [direct ]: f_Fornax=0.165 (95% [0.105,0.216]) | df(LG_MM-Fornax)=+0.085 (95% [-0.056,+0.271], p=0.250)
  Compact (r_h<5pc) Diagnostic: Virgo=0.121 (95% [0.084,0.165]) | Fornax(all/blue)=0.128/0.075 | HST-LV=0.303 (vs Virgo p=0.008, unconfirmed) | LG(meas r_h)=0/9
  Forward-Projection [Confirmed LG (meas r_h)     , bg=0.099]: N=22, True f=0.182 -> Apparent Virgo(pGC>=0.5)=0.016 (obs=0.109)
  Forward-Projection [Deduplicated HST-LV ETGs    , bg=0.099]: N=58, True f=0.293 -> Apparent Virgo(pGC>=0.5)=0.237 (obs=0.109)
  Forward-Projection [Confirmed LG (meas r_h)     , bg=0.070]: N=22, True f=0.182 -> Apparent Virgo(pGC>=0.5)=0.019 (obs=0.109)
  Forward-Projection [Deduplicated HST-LV ETGs    , bg=0.070]: N=58, True f=0.293 -> Apparent Virgo(pGC>=0.5)=0.238 (obs=0.109)
  Miller & Lotz 2007 All Virgo dEs            : N_br=376.9, N_fn(M_g~-5.87)=11.5±6.8 | f(-6..-5.7)=0.030±0.017 (95% UL=0.063)
  Miller & Lotz 2007 Faint Virgo (M_V>-15.75) : N_br= 46.9, N_fn(M_g~-5.87)= 1.9±4.1 | f(-6..-5.7)=0.038±0.082 (95% UL=0.199)

ALL ASSERTIONS PASSED SUCCESSFULLY (EXIT 0).
```

---

## Sources

Every source listed below was directly downloaded, opened, and verified during this analysis:

1. **Carlsten et al. (2022):** *ELVES II: GCs and Nuclear Star Clusters of Dwarf Galaxies; The Importance of Environment*, ApJ 927, 44 — <https://arxiv.org/abs/2105.03440>
2. **Puzia & Sharina (2008):** *VLT Spectroscopy of Globular Clusters in Low Surface Brightness Dwarf Galaxies*, ApJ 674, 909 — <https://arxiv.org/abs/0710.1550>
3. **Saifollahi et al. (2025):** *Euclid: Early Release Observations -- Globular clusters in the Fornax galaxy cluster, from dwarf galaxies to the intracluster field*, A&A 697, A10 — <https://arxiv.org/abs/2405.13500>
4. **Dornan & Harris (2025):** *Globular Cluster Systems in Dwarf Galaxies: Catalogs and Comparisons* — <https://arxiv.org/abs/2512.08453>
5. **Sharina, Puzia & Makarov (2005):** *Hubble Space Telescope Imaging of Globular Cluster Candidates in Low Surface Brightness Dwarf Galaxies*, A&A 442, 85 — <https://arxiv.org/abs/astro-ph/0505624> (VizieR `J/A+A/442/85`: <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A+A/442/85>)
6. **Jordán et al. (2007):** *The ACS Virgo Cluster Survey. XII. The Luminosity Function of Globular Clusters in Early Type Galaxies*, ApJS 171, 101 — <https://arxiv.org/abs/astro-ph/0702496> (VizieR `J/ApJS/171/101`: <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/171/101>)
7. **Li et al. (2025):** *Discovery of Two Ultra-Diffuse Galaxies with Unusually Bright Globular Cluster Luminosity Functions via a Mark-Dependently Thinned Point Process (MATHPOP)*, ApJ 984, 147 — <https://arxiv.org/abs/2409.06040>
8. **Jordán et al. (2009):** *The ACS Virgo Cluster Survey. XVI. Selection Procedure and Catalogs of Globular Cluster Candidates*, ApJS 180, 54 — VizieR `J/ApJS/180/54` (`table2`, `table4`, `table5`), DOI `10.26093/cds/vizier.21800054`, <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/180/54>
9. **Jordán et al. (2015; 2017 Erratum):** *ACS Fornax Cluster Survey. XI. GC candidates*, ApJS 221, 13 (Erratum ApJS 233, 27) — VizieR `J/ApJS/221/13`, DOI `10.26093/cds/vizier.22210013`, <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/221/13>
10. **Peng et al. (2008):** *The ACS Virgo Cluster Survey XV. The Formation Efficiencies of Globular Clusters in Early-Type Galaxies: The Effects of Mass and Environment*, ApJ 681, 197 — <https://arxiv.org/abs/0803.0330> (VizieR `J/ApJ/681/197`: <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJ/681/197>)
11. **Mei et al. (2007):** *ACS Virgo Cluster Survey. XIII. SBF Distance Catalog*, ApJ 655, 144 — VizieR `J/ApJ/655/144`, DOI `10.26093/cds/vizier.16550144`, <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJ/655/144>
12. **Ferrarese et al. (2006):** *ACS Virgo Cluster Survey. VI. Isophotal Analysis and the Structure of Early-Type Galaxies*, ApJS 164, 334 — <https://arxiv.org/abs/astro-ph/0602297> (VizieR `J/ApJS/164/334`, DOI `10.26093/cds/vizier.21640334`: <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/164/334>)
13. **Villegas et al. (2010):** *The ACS Fornax Cluster Survey. VIII. The Luminosity Function of Globular Clusters in Virgo and Fornax Early-Type Galaxies and its Use as a Distance Indicator*, ApJ 717, 603 — <https://arxiv.org/abs/1004.2883>
14. **Blakeslee et al. (2009):** *The ACS Fornax Cluster Survey. V. Measurement and Recalibration of Surface Brightness Fluctuations and a Precise Value of the Fornax--Virgo Relative Distance*, ApJ 694, 556 — <https://arxiv.org/abs/0901.1138>
15. **Liu et al. (2019):** *The ACS Fornax Cluster Survey. III. Globular Cluster Specific Frequencies of Early-Type Galaxies*, ApJ 875, 156 — <https://arxiv.org/abs/1904.06909>
16. **Miller & Lotz (2007):** *The Globular Cluster Luminosity Function and Specific Frequency in Dwarf Elliptical Galaxies*, ApJ 670, 1074 — <https://arxiv.org/abs/0708.2511>
17. **Georgiev et al. (2009a):** *Globular Cluster Systems in Nearby Dwarf Galaxies: I. HST/ACS Observations and Dynamical Properties of Globular Clusters at Low Environmental Density*, MNRAS 392, 879 — <https://arxiv.org/abs/0810.3660> (VizieR `J/MNRAS/392/879`: <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/MNRAS/392/879>)
18. **Veljanoski et al. (2013):** *Newly-Discovered Globular Clusters in NGC 147 and NGC 185 from PAndAS*, MNRAS 435, 3654 — <https://arxiv.org/abs/1308.3636>
19. **Huxor et al. (2014):** *The Outer Halo Globular Cluster System of M31 – I. The Final PAndAS Catalogue*, MNRAS 442, 2165 — <https://arxiv.org/abs/1404.5807>
20. **Sharina, Afanasiev & Puzia (2006):** *Ages, metallicities, and $[\alpha/\mathrm{Fe}]$ ratios of globular clusters in NGC 147, NGC 185, and NGC 205*, MNRAS 372, 1259 — <https://arxiv.org/abs/astro-ph/0608227>
21. **Peacock et al. (2010):** *The M31 globular cluster system: ugriz and K-band photometry and structural parameters*, MNRAS 402, 803 — <https://arxiv.org/abs/0910.5475> (VizieR `J/MNRAS/402/803`: <https://cdsarc.cds.unistra.fr/viz-bin/cat/J/MNRAS/402/803>)
22. **Mackey & Gilmore (2003):** *Surface brightness profiles and structural parameters for globular clusters in the Fornax and Sagittarius dwarf spheroidal galaxies*, MNRAS 340, 175 — <https://arxiv.org/abs/astro-ph/0211396>
23. **Wang et al. (2019):** *Rediscovery of the Sixth Star Cluster in the Fornax Dwarf Spheroidal Galaxy*, ApJ 875, L13 — <https://arxiv.org/abs/1902.04589>
24. **Pace et al. (2021):** *Spectroscopic Confirmation of the Sixth Globular Cluster in the Fornax Dwarf Spheroidal Galaxy*, ApJ 923, 77 — <https://arxiv.org/abs/2105.00064>
25. **Law & Majewski (2010):** *Assessing the Milky Way Satellites Associated with the Sagittarius Dwarf Spheroidal Galaxy*, ApJ 718, 1128 — <https://arxiv.org/abs/1005.5390>
26. **Massari (2025):** *Origin of the system of globular clusters in the Milky Way - Gaia eDR3 edition* — <https://arxiv.org/abs/2503.14657>
27. **Harris (2010):** *A New Catalog of Globular Clusters in the Milky Way* — <https://arxiv.org/abs/1012.3224>
28. **Koposov et al. (2008):** *The Luminosity Function of the Milky Way Satellites*, ApJ 686, 279 — <https://arxiv.org/abs/0706.2687>
29. **Drlica-Wagner et al. (2020):** *Milky Way Satellite Census. I. The Observational Selection Function for Milky Way Satellites in DES Y3 and Pan-STARRS DR1*, ApJ 893, 47 — <https://arxiv.org/abs/1912.03302>
30. **Veljanoski et al. (2015):** *The Globular Cluster System of NGC 6822*, MNRAS 452, 320 — <https://arxiv.org/abs/1506.00951>
31. **Huxor et al. (2013):** *Three newly discovered globular clusters in NGC 6822*, MNRAS 429, 1039 — <https://arxiv.org/abs/1211.3896>
32. **Hwang et al. (2011):** *Extended Star Clusters in the Remote Halo of the Intriguing Dwarf Galaxy NGC 6822*, ApJ 738, 58 — <https://arxiv.org/abs/1106.2878>
33. **Caldwell et al. (2017):** *The faint globular cluster in the dwarf galaxy Andromeda I*, PASA 34, e039 — <https://arxiv.org/abs/1708.03596>
34. **Cusano et al. (2016):** *Variable Stars and Stellar Populations in Andromeda XXV: III. A Central Cluster or the Galaxy Nucleus?*, ApJ 829, 26 — <https://arxiv.org/abs/1606.06862>
35. **Crnojević et al. (2016):** *Deep Imaging of Eridanus II and its Lone Star Cluster*, ApJ 824, L14 — <https://arxiv.org/abs/1604.08590>
36. **Hodge et al. (1999):** *HST Studies of the WLM Galaxy. I. The Age and Metallicity of the Globular Cluster*, ApJ 521, 577 — <https://arxiv.org/abs/astro-ph/9904316>
37. **Beasley et al. (2019):** *An old, metal-poor globular cluster in Sextans A and the metallicity floor of globular cluster systems*, MNRAS 487, 1986 — <https://arxiv.org/abs/1904.01084>
38. **Sharina, Puzia & Krylatyh (2007):** *A globular cluster in the dwarf galaxy Sextans B*, AstBu 62, 209 — <https://arxiv.org/abs/0704.3908>
39. **Forbes et al. (2024):** *Keck/KCWI Spectroscopy of Globular Clusters in Local Volume Dwarf Galaxies*, PASA 41, e044 — <https://arxiv.org/abs/2405.11749>
40. **Pace (2025):** *The Local Volume Database: a library of the observed properties of nearby dwarf galaxies and star clusters*, OJAp 8, 142 — <https://arxiv.org/abs/2411.07424> (`gc_dwarf_hosted.csv`: <https://github.com/apace7/local_volume_database>)
41. **OpenRSI Physics Commons GitHub Issues #10870 & #13008:** <https://github.com/OpenRSI-Foundation/physics-commons/issues/10870>, <https://github.com/OpenRSI-Foundation/physics-commons/issues/13008>

---

## Comparison with known results

- **Prior Physics Commons issues (`OpenRSI-Foundation/physics-commons`):** Challenge issue **#10870** (`closed`, `challenge-upheld`) corrected the settled entry for Li et al. (2025, `arXiv:2409.06040`) from Virgo UDGs to Perseus Cluster LSBGs at 75 Mpc; our analysis excludes `2409.06040` from Virgo comparisons. Solution issue **#13008** (`open`, `needs-changes`) is the previous version of this submission; the present revision resolves all three reviewer requests (correcting the missing `VCC < 1000` control-field rows and modelled vs. measured `table4.bg` completeness in `verify.py`, revising Claim 3 and Result to withdraw the overclaim that $p_{\rm GC}$ censoring alone explains the Virgo–LG deficit, and replacing the unsupported blanket "100%-complete to $M_g = -4$" Local Group claim with a primary-literature host-by-host completeness audit; see `CHANGES.md`).
- **Beyond Carlsten et al. (2022, ELVES II, `2105.03440`):** ELVES II restricted its Gaussian fit to $-9.5 < M_g < -5.5$ ($\sigma_g = 0.565$ LV, $0.520$ NGVS Virgo), plotted Local Group and Sharina+2005/Georgiev+2009a GCLFs visually without deduplication or host-level completeness auditing, and stopped at NGVS's $50\%$ completeness limit near $M_g \approx -6.1$. Here we (i) strictly deduplicate the HST-LV sample ($8/17$ hosts, $29.0\%$ ELVES overlap), (ii) quantify the Local Group faint excess ($24.2\%$ over $(-9.5, -5.0]$ and lower limit $30.6\text{--}34.2\%$ down to $M_g = -4.0$, $6.8\text{--}9.5\times$ above ELVES's narrow Gaussian, verified at $23.5\%$ in measured-outer-completeness hosts NGC 147+185 alone) and its extended-size preference ($88.9\%$ at $r_h \ge 5$ pc among clusters with measured $r_h$), and (iii) extend Virgo dwarf GCLF measurements a full magnitude deeper than NGVS (down to $M_g = -5.0$ at directly measured $91.4\% / 79.9\%$ completeness, and detections to $-4.5$).
- **Beyond Jordán et al. (2007, `astro-ph/0702496`) and Villegas et al. (2010, `1004.2883`):** Jordán et al. (2007, Sec. 5.2) analyzed the full $202'' \times 202''$ ACS FOV for dwarfs, where $>50\%$ faint-end contamination prevented constraining the dwarf faint tail, and left the `Rh < 5 pc` vs `pGC >= 0.5` faint-bin offset unresolved. We demonstrate (a) that full-FOV `Rh < 5 pc` suffers a mass-independent $+5$ to $+8$ objects/FOV Virgo-field offset, (b) that $R < 30''$ radial cleaning cuts combined $(-6.0, -5.0]$ contamination to $17\text{--}20\%$ ($10\text{--}16\%$ in $(-6.0, -5.5]$, $32\text{--}34\%$ in $(-5.5, -5.0]$) and reveals a $>5\sigma$ ($5.1\sigma$ local / $5.3\sigma$ 17-ctrl) faint Virgo dwarf GC population ($f_{\rm faint} = 10.9\%$ local / $11.1\%$ 17-ctrl, $6.2\times$ above NGVS's narrow Gaussian), and (c) via both Virgo's internal size truncation ($0/41$ faint vs $36/322$ bright at $r_h \ge 5$ pc, $p = 0.0105$) and ACSFCS (`J/ApJS/221/13/table2`) that $p_{\rm GC} \ge 0.5$ strongly censors faint extended GCs ($5 \le r_h < 12$ pc: $0\%$ retention)—while showing quantitatively that current archival data cannot yet separate this censoring from a real environmental difference in Virgo dwarfs.
- **Beyond Saifollahi et al. (2025, `2405.13500`), Dornan & Harris (2025, `2512.08453`), Puzia & Sharina (2008, `0710.1550`), Forbes et al. (2024, `2405.11749`), and Miller & Lotz (2007, `0708.2511`):** Saifollahi et al. (2025) cuts its Fornax catalog at $I_E = 25.0$ ($M_g \approx -5.8$) and probes a bright-end over-representation; Dornan & Harris (2025) compile $N_{\rm GC}$ without measuring GCLFs; Puzia & Sharina (2008) confirm $0/27$ clusters strictly at $M_g > -6.0$ (under $M_V + 0.25$ with $B-I$-inferred $B-V$ for four `\nodata` entries, with `KK221-27n` at the $-6.0$ boundary); Forbes et al. (2024) confirm 6 clusters in NGC 247 while identifying young clusters and background galaxies among bright candidates; and Miller & Lotz (2007) faint Virgo dEs ($M_V > -15.75$) are $89\%$ background-dominated at $M_g \approx -5.87$ ($f_{\rm faint}(-6.0..-5.7) = 3.8\% \pm 8.2\%$, 95% UL $19.9\%$). Our work quantifies the faint tail across $\log M_\star \in [8.15, 9.48]$ while explicitly delineating the four remaining open observational requirements.
