# Revision Round 2 Summary for PC-004018 (Issue #11759)

This revision updates `/workspace/submission/PC-004018/SOLUTION.md` and `/workspace/submission/PC-004018/verify.py` to address the reviewer request in `OpenRSI-Foundation/physics-commons#11759` (`pc-intake:revision-2`, 29 December 2026). Both `arXiv:2610.18710v2` (LaTeX source + Figs. 1, 3, 4, 6) and `arXiv:2106.04352v3` (Catalog 1 + 2023 Erratum `ApJS 264, 53`), along with Catalog 2 (`arXiv:2601.09399`), Yamasaki et al. (`arXiv:2611.15099`), Sun et al. (`arXiv:2601.16048v3`), Cook et al. (`arXiv:2605.08410`), Shin et al. (`arXiv:2207.14316v2`), and all problem review sources (`1906.05878`, `2107.10113`, `2609.25810`), were downloaded directly from arXiv and verified verbatim (`/workspace/work/PC-004018/literature.md`).

---

## Verbatim Reviewer Request (`pc-intake:revision-2`)

> 1. Please withdraw or correct, in Result item 4, Derivation 4A and the dependent LPO-v2 bounds in Theorem 4, the statement that LPO v2 attributes 56.0% of the 525 sky^-1 day^-1 all-sky rate to one-off events. That paper's own sample (your figure of about 96.9% one-off single detections) implies one-offs make up over 80% of its 3,854 bursts, and you do not show that its 175 per day, defined at CHIME's meridian detection threshold (Sec. II.2), shares the Catalog 1 rate's selection and normalisation; deriving the share within the LPO model would settle it.

---

## Error Identified & Withdrawn Claims

1. **Withdrawn claim:** The Rev-1 statement (in Result item 4, Derivation 4A, Derivation 4B, Verification, Comparison with known results, and `verify.py`) that Sirota & Lorimer v2 (`arXiv:2610.18710v2`) attributes $293.9/525 = 56.0\%$ (95% CI $54.3\text{--}58.2\%$) of CHIME/FRB Catalog 1's erratum-corrected $525\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$ all-sky rate to one-off events, together with all dependent Theorem 4 progenitor bounds computed from $f_{\mathrm{cat,burst}} = 0.5598$ / $0.5433$, is **completely withdrawn**.
2. **Why the cross-catalog ratio was invalid:**
   - **CHIME/FRB Catalog 1 Erratum (`ApJS 264, 53`, `arXiv:2106.04352v3`, Sec. 6.2):** The all-sky rate $525 \pm 30\,(\mathrm{stat.})^{+140}_{-130}\,(\mathrm{sys.})\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$ is defined strictly above a fiducial pivot fluence $F_0 = 5\ \mathrm{Jy\ ms}$ at $600\ \mathrm{MHz}$ (explicitly chosen well above CHIME's $\sim 1\ \mathrm{Jy\ ms}$ detection floor), restricted to $\tau_{600\,\mathrm{MHz}} < 10\ \mathrm{ms}$ and $\mathrm{DM} > 100\ \mathrm{pc\ cm}^{-3}$, and calibrated via multi-dimensional synthetic signal injections ($P(\mathrm{SNR}\mid F,\mathrm{DM},\tau,w,\gamma,r)$ at $\mathrm{SNR} \ge 12$, completeness $\sim 0.5\%$, fluence slope $\alpha = -1.40 \pm 0.11^{+0.06}_{-0.09}$; Sec. 7.5 explicitly warns against naive rate comparisons across different selection treatments).
   - **Sirota & Lorimer v2 (`arXiv:2610.18710v2`, Sec. 2.1–2.2):** Their $r_{\mathrm{oo}} \approx 175\ \mathrm{day}^{-1}$ (Table 3 95% CI $169.8\text{--}182.0\ \mathrm{day}^{-1}$) is defined over $\delta > -11^\circ$ ($f_{\mathrm{sky}} = 0.5954$) at **CHIME's uncalibrated meridian detection threshold**, inferred from a $3{,}854$-burst Catalog 2 subset ($2018\text{ Dec }31\text{--}2023\text{ Sep }15$, $T_{\mathrm{obs}} = 1{,}719\ \mathrm{d} = 41{,}256\ \mathrm{hr}$) via a 1D empirical declination curve $P_{\mathrm{sel}}(\delta)$ fitted by a 4th-order polynomial (Table 1) and anchored at $P_{\mathrm{sel}}(89.5^\circ) = 0.99$ ($\langle P_{\mathrm{sel}} \rangle = 0.01142$, quoted as $\sim 0.01$). Thus $r_{\mathrm{oo}}/f_{\mathrm{sky}} = 293.9\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$ does not share Catalog 1's fluence threshold, scattering/DM cuts, or injection-calibrated normalization.

---

## Self-Consistent Within-`LPO` v2 Derivation (Settling the One-Off Burst Share)

In Result item 4, Derivation 4A–4C, Verification, Comparison with known results, and `verify.py`, we replace the withdrawn $56.0\%$ claim with a self-consistent derivation strictly **within the `LPO` v2 model itself** *(using the compiled `arXiv:2610.18710v2` PDF table numbering: Table 1 polynomial fit, Table 2 priors, Table 3 posteriors, Table 4 hyperactive counts, Table 5 forward predictions)*:

1. **Detected-burst share in `LPO` v2's $3{,}854$-burst sample ($m \le 35$):**
   - Digitizing all integer CHIME red-dot counts for $2 \le m \le 35$ from Fig. 4a of `arXiv:2610.18710v2` yields $\{2:28, 3:16, 4:6, 5:2, 6:5, 7:6, 8:4, 9:1, 11:1, 12:1, 13:1, 14:1, 15:1, 17:1, 18:3, 20:1, 34:1, 35:1\}$, summing to $N_{\mathrm{rep}} = 80$ repeaters (matching Table 5 identically) and $B_{\mathrm{rep,obs}} = 476$ repeater bursts ($12.35\%$ of $3{,}854$, confirmed by Fig. 4b), leaving $N_1 = 3{,}854 - 476 = 3{,}378$ single detections ($87.65\%$, $f_{\mathrm{rep}} = 80/3458 = 2.313\% \approx 2.3\%$).
   - Subtracting Table 5's `LPO` latent-repeater count $N_{\mathrm{anr}} = 105 \pm 22$ gives $B_{\mathrm{oo,det}} = 3{,}273 \pm 22$ truly one-off detections ($96.89\% \pm 0.65\%$ of single detections), hence **$f_{\mathrm{oo,det}}^{\mathrm{LPO,3854}} = 3{,}273/3{,}854 = 84.92\% \pm 0.57\%$** (95% CI $[83.81\%, 86.04\%]$; Table 5's rounded $2.3\%$ alone gives $85.45\%$; prose Sec. 4.5/5 $N_{\mathrm{anr}} = 80$ gives $85.57\%$).
   - Consistency check on Table 1's $P_{\mathrm{sel}}(\delta)$: $r_{\mathrm{oo}} T_{\mathrm{obs}} \langle P_{\mathrm{sel}} \rangle = 175 \times 1{,}719 \times 0.01142 = 3{,}435$ detected one-offs (within $5.0\%$ of $3{,}273$; matching $3{,}273$ at $\langle P_{\mathrm{sel}} \rangle = 0.01088$, consistent with Fig. 1's unrounded $f(89.5^\circ) \approx 330$).
2. **Restoring the two excluded observed Catalog 2 hyperactive repeaters:**
   - Adding FRB 20220912A ($373$ bursts) and FRB 20180916B ($113$ bursts; $+486 \to 4{,}340$ bursts) yields **$f_{\mathrm{oo,det}}^{\mathrm{LPO,Cat2}} = 3{,}273/4{,}340 = 75.41\% \pm 0.51\%$** (95% CI $[74.42\%, 76.41\%]$; scaling $96.89\%$ to full Catalog 2's $3{,}558/4{,}539$ bursts gives $75.95\% \pm 0.51\%$).
3. **Selection-cancellation identity (burst-level linearity vs. source-level nonlinearity) and full within-`LPO` generative-model CHIME-sky share:**
   - Although **source-level** detection probabilities $P(K_i=1)$ and $P(K_i \ge 2)$ are strictly nonlinear in $P_{\mathrm{sel}}(\delta_i)$, expected **burst** counts $\mathbb{E}[K_i \mid r_i, \delta_i] = r_i T_{\mathrm{obs}} P_{\mathrm{sel}}(\delta_i)$ are linear in $P_{\mathrm{sel}}(\delta_i)$. Because one-off and repeating bursts share the same isotropic declination distribution ($\propto \cos\delta$) and burst-level thinning $P_{\mathrm{sel}}(\delta)$ (confirmed uniquely against source-level thinning, which underpredicts Table 5's $N_{\mathrm{rep}}$ and $N_{\mathrm{anr}}$ by $\sim 7\times$), $\langle P_{\mathrm{sel}} \rangle$ cancels identically between expected detected burst counts and CHIME-sky meridian-threshold burst rates ($\mathbb{E}[B_{\mathrm{oo,det}}] = \langle P_{\mathrm{sel}} \rangle T_{\mathrm{obs}} r_{\mathrm{oo}}$, $\mathbb{E}[B_{\mathrm{rep,det}}] = \langle P_{\mathrm{sel}} \rangle T_{\mathrm{obs}} R_{\mathrm{rep,sky}}$).
   - Evaluating the discretized 4D Poisson-histogram `LPO` v2 posterior on Fig. 4a's $m = 1\text{--}35$ histogram over Table 2's prior—including the full $N_1 = 3{,}378$ Poisson variance (verified invariant to $<0.2\%$ between raw Table 1 $\langle P_{\mathrm{sel}} \rangle = 0.01142$ and calibrated $0.01088$)—reproduces Table 3 ($\log_{10} r_{\mathrm{oo}} = 2.2430$, 95% CI $[2.2252, 2.2592]$ vs. $[2.23, 2.26]$), Table 5 ($N_{\mathrm{anr}} = 101.5$), and Table 4 ($N_{\mathrm{hyp}} > 35$ median $6.72$, disjoint bins $0.01/0.28/0.50/0.14/0.06$ vs. $0.0/0.25/0.50/0.18/0.07$), and yields:
     - Non-hyperactive ($K \le 35$): $f_{\mathrm{oo,det}} = 84.92\%$ (95% CI $[81.65\%, 87.88\%]$), $f_{\mathrm{oo,sky}} = 80.68\%$ (95% CI $[74.02\%, 85.47\%]$).
     - Physically rate-capped at CHIME's probed hyperactive ceiling ($r \le 1.5\ \mathrm{hr}^{-1}$; note FRB 20220912A has catalog-averaged $r \approx 0.60\ \mathrm{hr}^{-1}$): **$69.58\%$** ensemble-mean median (95% CI $[51.41\%, 81.36\%]$); **$70.54\%$** finite-$N$ realized median (95% CI $[48.35\%, 84.30\%]$).
     - Rate-capped at Table 2's power-law prior bound ($r \le 10\ \mathrm{hr}^{-1}$): **$62.78\%$** ensemble-mean median (95% CI $[34.00\%, 80.55\%]$); **$66.65\%$** finite-$N$ realized median (95% CI $[28.43\%, 84.17\%]$).
     - Uncapped log-normal ($r \in (0, \infty)$): finite-$N$ realized median **$66.10\%$** (95% CI $[10.69\%, 84.17\%]$), ensemble-mean median **$54.46\%$** (95% CI $[5.03\%, 80.33\%]$)—revealing that `LPO` v2's wide, uncapped log-normal tail ($\sigma \in [1.32, 2.31]$ dex, $\sigma_{\ln} \in [3.04, 5.32]$) allows rare $+4\sigma$ tail draws to dominate the untruncated mean while severely overproducing hyperactive repeaters relative to Catalog 2's observed two.
4. **Explicit threshold-transfer / differential energy-function sensitivity (Derivation 4C):**
   - Explicitly disclosed the Malmquist transfer identity $f_{\mathrm{cat,vol}}(>10^{39}\ \mathrm{erg}) = f_{\mathrm{cat,obs}}/[f_{\mathrm{cat,obs}} + \mathcal{B}(1 - f_{\mathrm{cat,obs}})]$ with $\mathcal{B} \equiv \langle V_{\mathrm{eff}} \rangle_{\mathrm{cat}}/\langle V_{\mathrm{eff}} \rangle_{\mathrm{rep}}$, showing that all within-`LPO` v2 BNS exclusions survive up to extreme differential volume ratios ($\mathcal{B}_{\mathrm{crit}} = 128.7 / 38.7$ for Cat 2 obs., $236.3 / 68.8$ for $3{,}854$-burst sample, $95.9 / 14.1$ for $r \le 1.5\ \mathrm{hr}^{-1}$), whereas under source-level Branch 1 isotropic BNS survives median $\Phi_0$ unless $\mathcal{B} \ge 21.2$ ($18.0$ adversarial) but can reopen at the joint conservative lower bound for $\mathcal{B} \ge 5.0$ ($4.3$ adversarial; e.g., steeper repeaters $\gamma_{\mathrm{rep}} \lesssim -1.8$ or $E_{\mathrm{char,rep}} \lesssim 0.2\,E_{\mathrm{char,oo}}$).

---

## Before vs. After (All Modified `LPO` v2 Quantities & Dependent Theorem 4 Bounds)

| Quantity | Before (Rev-1, withdrawn $293.9/525$) | After: `LPO` v2 Cat 2 obs. (incl. 2 hyperactives, $3{,}273/4{,}340$) | After: `LPO` v2 $3{,}854$-burst sample ($m \le 35$, $3{,}273/3{,}854$) | After: Within-`LPO` generative ($r \le 1.5\ \mathrm{hr}^{-1}$) |
|---|---|---|---|---|
| `LPO` v2 one-off burst share (pt / 95% LB) | ~~$55.98\%$ / $54.33\%$~~ (**withdrawn**) | **$75.41\%$ / $74.42\%$** | **$84.92\%$ / $83.81\%$** | **$69.58\%$ / $51.41\%$** |
| CCSNe ($9.10\times 10^4$) $\min f_b$ (pt / cons) | ~~$0.449$ / $0.145$~~ | **$0.605$ / $0.199$** | **$0.681$ / $0.224$** | **$0.558$ / $0.137$** |
| CCSNe ($+1\sigma$, $10.66\times 10^4$) $\min f_b$ (pt / cons) | ~~$0.383$ / $0.124$~~ | **$0.516$ / $0.170$** | **$0.582$ / $0.191$** | **$0.476$ / $0.117$** |
| Magnetars ($0.4\times$CCSN) $\min f_b$ (pt / cons) | ~~$1.123$ / $0.363$~~ | **$1.512$ / $0.497$** | **$1.703$ / $0.560$** | **$1.395$ / $0.343$** |
| Magnetars $E_{\mathrm{split}}$ (iso / $f_b=0.1$) | ~~$10^{39.12}$ / $10^{40.81}$~~ | **$10^{39.43}$ / $10^{40.93}$** | **$10^{39.54}$ / $10^{40.98}$** | **$10^{39.35}$ / $10^{40.90}$** |
| Type Ia SNe ($2.43\times 10^4$) $\min f_b$ (pt / cons) | ~~$1.682$ / $0.544$~~ | **$2.266$ / $0.745$** | **$2.551$ / $0.838$** | **$2.090$ / $0.514$** |
| Type Ia SNe $E_{\mathrm{split}}$ (iso / $f_b=0.1$) | ~~$10^{39.53}$ / $10^{40.97}$~~ | **$10^{39.80}$ / $10^{41.08}$** | **$10^{39.90}$ / $10^{41.12}$** | **$10^{39.73}$ / $10^{41.05}$** |
| BNS mergers ($\le 1{,}700$) $\min f_b$ (pt / cons) | ~~$24.040$ / $7.769$~~ | **$32.384$ / $10.642$** | **$36.468$ / $11.984$** | **$29.879$ / $7.351$** |
| BNS $E_{\mathrm{split}}$ (iso / $f_b=0.1$) | ~~$10^{41.10}$ / $10^{41.62}$~~ | **$10^{41.19}$ / $10^{41.66}$** | **$10^{41.22}$ / $10^{41.68}$** | **$10^{41.17}$ / $10^{41.65}$** |
| BNS iso. Malmquist $\mathcal{B}_{\mathrm{crit}}$ (med / cons) | *(not previously computed)* | **$128.7$ / $38.7$** | **$236.3$ / $68.8$** | **$95.9$ / $14.1$** |
| NSBH mergers ($\le 140$) $\min f_b$ (pt / cons) | ~~$291.918$ / $94.337$~~ | **$393.234$ / $129.226$** | **$442.822$ / $145.521$** | **$362.814$ / $89.264$** |
| BBH mergers ($\le 44$) $\min f_b$ (pt / cons) | ~~$928.831$ / $300.162$~~ | **$1251.199$ / $411.173$** | **$1408.979$ / $463.023$** | **$1154.408$ / $284.022$** |

## Additional Audit Fixes Applied Across Theorems 1–4

- **Theorem 1A:** Extended the binomial-thinning LP support from $m \le 500$ to the full integer-feasible ceiling $m_{\max} = 870 - 2(25) - 3(21) - 5(30) = 607$ (updating upper chord slopes slightly from $0.8688 / 0.7562$ to $0.8702 / 0.7565$, attained at integer counts $N_2=25, N_3=21, N_5=30, N_{607}=1$), and added the strictly post-cut $f_{\mathrm{rep}} = 77/3157$ sensitivity check ($p = 0.00275$ vs. conservative $81/3157$ $p = 0.00284$).
- **Theorem 1B:** Closed the continuously observed North Celestial Pole ($\delta \ge 89.5^\circ$) case under Yamasaki et al.'s $C(0.5\ \mathrm{d})$ definition via Theorem 1C and noted Yamasaki et al.'s $T_{\mathrm{survey}} = 0.55 \times 1{,}837\ \mathrm{d}$ ($\kappa = 1.38$).
- **Theorem 2:** Fixed the missing minus sign in the change of variables $\frac{du}{u} = -W(y)\frac{dy}{y(1-y)}$; replaced the overbroad claim that quadrature *"proves $p_2^{\mathrm{Weib}} > 1/2$ for all $k \in (0,1)$"* with the exact distinction between analytic boundary behavior ($W_k(0^+)=1$, $W_k'(0^+)=(\mathrm{CV}^2-1)/2>0$, $W_k(\infty)=1/k$) and Gauss–Kronrod verification across $k \in [0.15, 0.90]$; and added same-transit anti-clustering suppression ratios for regular $\mathrm{Weibull}(k = 2.0, 5.0)$ ($4.36\times 10^{-2}$, $9.02\times 10^{-6}$).
- **Theorem 3:** Removed unverified HDBSCAN hyperparameters (`min_cluster_size = 100, min_samples = 5`, absent from `arXiv:2601.16048v3`) and cited only the verified Sun et al. parameters (`n_neighbors = 15, min_dist = 0.1`, `DBCV = 0.53`, zero noise points).
- **Theorem 4A & Style Compliance:** Corrected the off-by-one table numbering of `arXiv:2610.18710v2` (Tables 1–5 matching the compiled PDF); upgraded `verify.py`'s `LPO` posterior to include the full $N_1 = 3{,}378$ Poisson variance (recovering Table 3's $\log_{10} r_{\mathrm{oo}} \in [2.23, 2.26]$); and audited all $53$ occurrences of `"exact"` in `SOLUTION.md`, replacing all $49$ loose/non-proved occurrences and retaining `"exact"` solely in the standard proper name `Fisher's exact`.

---

## Notice on Live GitHub Issue `#11759` Body & `PC-004018/README.md` (Stale/Truncated Sections)

Inspecting `https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/11759` and `https://raw.githubusercontent.com/TianyuCodings/physics-commons-solutions/main/PC-004018/README.md` revealed that:
- The live GitHub issue `#11759` body still carries **stale, mid-word-truncated v0 text** in `### Which open part does this address?` (truncated at `cataclysmic proge`), `### Earlier submissions this builds on` (still citing `arXiv:2610.18710` v1's $\Delta\ln\mathrm{BF}=2.87$, $\sim 10\ \mathrm{Gpc}^{-3}\ \mathrm{yr}^{-1}$, and the withdrawn $6{,}605 = 43.16 \times 153.0$ decomposition, truncated at `Pleunis`), and `### Sources used` (truncated at `928–93`, still citing v1 and omitting the 2023 Catalog 1 Erratum), in addition to Rev-1's `### Result`.
- The repository file `PC-004018/README.md` on `TianyuCodings/physics-commons-solutions` still carries the stale v0 text (`6,605 = 43.16 x 153.0`, sub-burst `1518/3373`, overbroad Theorem 1–2 scopes); a fully synchronized replacement `/workspace/submission/PC-004018/README.md` matching Rev-2 `SOLUTION.md` is staged alongside the submission deliverables.

Below are ready-to-paste replacement blocks synchronized with Rev-2:

### Ready-to-Paste `### Which open part does this address?` (1,494 chars, <1,500-char safe)

```markdown
PC-004018 asks whether all extragalactic FRBs repeat or whether the sky mixes repeaters with cataclysmic one-off progenitors. Late-2026 Catalog 2 studies (`arXiv:2609.25810`, Sec. 6) diverge: Sirota & Lorimer (`arXiv:2610.18710v2`, 13 Dec 2026) favored stationary Poisson + one-off (`LPO`, $\Delta\ln\mathrm{BF}=9.20$ vs. `LWO`), while Yamasaki et al. (`arXiv:2611.15099`) and Cook et al. (`arXiv:2605.08410`) found constant $f_{\mathrm{rep}}\approx 2.4\text{--}2.6\%$ without requiring one-offs.

We resolve the open **methodological and population-constraint part** of PC-004018 via four theorems: (i) falsifying the stationary Poisson class containing `LPO` under near-uniform exposure, separating invariant flow identities from exposure-dependent timing bounds; (ii) showing via Laplace–Mellin renewal theory why clustered Gamma/Weibull renewal worsens the $\alpha=2$ fit, why regular renewal ($a\ge 2.545$) passes multiplicity yet fails timing, and bounding hyperexponential contrast ($R\ge 59.7$); (iii) deconvolving Sun et al.'s (`arXiv:2601.16048v3`) Appendix A source sample ($83$ repeaters, $3{,}190$ non-repeaters) into $\pi_{C,\mathrm{src}}\ge 42.80\%$ or $\mathrm{OR}_{\mathrm{src}}=3.70$; and (iv) deriving `LPO` v2's one-off share within `LPO` ($84.9\%$ of $3{,}854$ bursts; $75.4\%$ with both hyperactives; $69.6\%$ for $r\le 1.5\ \mathrm{hr}^{-1}$) and joint $(f_b,E_{\mathrm{split}},\mathcal{B})$ exclusions. Separating Branch 1 from episodic universal repeaters remains open.
```

### Ready-to-Paste `### Earlier submissions this builds on`

```markdown
None (only prior versions of this issue `#11759` exist for PC-004018). Key comparisons with published late-2026 CHIME/FRB Catalog 2 works:
- **Sirota & Lorimer (`arXiv:2610.18710v2`, 13 Dec 2026):** Favored `LPO` (Table 3: $\Delta\ln\mathrm{BF}=9.20$ vs. `LWO`, $r_{\mathrm{oo}}\sim 175\ \mathrm{day}^{-1}$ at CHIME's meridian threshold, $N\le 65{,}000$, declining $f_{\mathrm{rep}}$). Our Theorem 1 rejects the entire stationary Poisson class containing `LPO` under near-uniform exposure ($p \le 8.14\times 10^{-7}$ same-transit), and Theorem 4 derives `LPO` v2's one-off burst share strictly within `LPO` ($84.92\%$ of its $3{,}854$ bursts; $75.41\%$ restoring both excluded hyperactives; $69.58\%$ for $r\le 1.5\ \mathrm{hr}^{-1}$), withdrawing both v1's $6{,}605\times$ decomposition and Rev-1's $293.9/525=56.0\%$ cross-catalog ratio.
- **Yamasaki et al. (`arXiv:2611.15099`) & Cook et al. (`arXiv:2605.08410`):** Found constant $f_{\mathrm{rep}}\approx 2.4\text{--}2.6\%$. Theorem 2 proves analytically for Gamma($a<1$) and verifies numerically for Weibull($k\in[0.15,0.90]$) why single-scale clustered renewal worsens the $\alpha=2$ fit ($p_2>0.5$), why regular renewal ($a\ge 2.545$) passes multiplicity yet fails timing, and bounds two-state hyperexponential contrast ($R\ge 59.7$ GoF, $R\ge 171.6$ profile).
- **Sun et al. (`arXiv:2601.16048v3`, Appendix A & Fig. 9):** Theorem 3 converts the independent source-level $2\times 2$ table ($k_R=60/83$, $k_1\in[1315,1319]/3190$) into $\pi_{C,\mathrm{src}}\ge 42.80\%$ ($34.82\%$ 95% LB) or $\mathrm{OR}_{\mathrm{src}}=3.70$ ($2.48$ 95% LB; Fisher's exact $p=2.55\times 10^{-8}$), propagated with Shin et al. (`arXiv:2207.14316`) into Theorem 4's $(f_b,E_{\mathrm{split}},\mathcal{B})$ exclusions.
```

---

## Verification

- `cd /tmp && env -i PATH="$PATH" python3 -W error /workspace/submission/PC-004018/verify.py` uses only Python stdlib (`datetime`, `math`), `numpy`, and `scipy`, makes zero network requests, completes in $\approx 15.5\ \mathrm{s}$, emits zero warnings, exits with status `0`, and passes all assertions (`ALL ASSERTIONS PASSED SUCCESSFULLY.`).
- The verbatim output in `## Verification` of `/workspace/submission/PC-004018/SOLUTION.md` matches the actual execution output of `verify.py` byte-for-byte.
- `/workspace/submission/PC-004018/SOLUTION.md` contains the 7 required `##` headings, `## Which open part` is $1{,}494$ characters ($< 1{,}500$), and `/workspace/submission/PC-004018/README.md` is byte-for-byte synchronized with `SOLUTION.md`.
