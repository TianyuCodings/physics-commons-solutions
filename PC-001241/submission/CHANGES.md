# Revision Summary for PC-001241 (Issue #12700)

This revision addresses all three reviewer requests from `revision-1` on issue `#12700`. Every reported number is verified by `/workspace/submission/PC-001241/verify.py`.

---

## Point 1 — Kietzig et al. (2010) Quantitative Transferability Claim Withdrawn; All Speeds and Both Material Pairs Reported

**Reviewer request:** Withdraw or narrow the claim that the model transfers quantitatively to Kietzig et al. (2010) at $0.036\text{–}0.361\text{ m/s}$; report the $\sim 60\%$ mean friction overprediction at $0.036$ and $0.108\text{ m/s}$, the $3.5\times$ excessive conductivity slope at $0.108\text{ m/s}$, the opposite-sign slope at $0.361\text{ m/s}$, and all speeds for both material pairs (not just P20/Stellite $+19\%$ at $0.036\text{ m/s}$).

**Changes made:**
- **Withdrew** the quantitative-transfer claim in `## Result` (moved Kietzig et al. 2010 completely out of the "transfers quantitatively" list and into the quantitative-failure list), `## Which open part`, `## Verification` (Check 5), and `## Comparison with known results`.
- **Reported all four Fig. 5 speeds** ($0.004, 0.036, 0.108, 0.361\text{ m/s}$) in a full comparison table in `## Verification` (and Check 5 of `verify.py`), including observed vs. predicted mean $\mu$, percentage bias, observed vs. predicted slope $d\mu/dk$, slope ratio, and pooled $R^2_{\log}$ on both all 52 points and the 39-point $0.036\text{–}0.361\text{ m/s}$ subset.
- **Reported both material pairs** (AISI P20 / Stellite 6B and AISI P20 / Ti-6-4) across **all speeds** ($0.004, 0.0108, 0.036, 0.108, 0.361, 1.45\text{ m/s}$) at both $R_{\rm p} = 0.5\text{ mm}$ and load-consistent $R_{\max} = 0.165\text{ mm}$, side by side with Kietzig p. 477's quoted ranges ($+15\text{–}25\%$ and $+65\text{–}85\%$ across the three slowest Fig. 4 speeds) and Fig. 5 observed ratios.
- **Narrowed the positive Kietzig statement** strictly to what holds qualitatively (Geometry II removes Geometry I's $2\times$ excess at $0.361\text{ m/s}$; positive $d\mu/dk$ sign at intermediate speeds and attenuation above $v_{\rm rev}$; finite-thickness insulation direction and TPG lateral confinement) and explained physically why quantitative transfer fails (Miyashita glass low-$v$ anchor vs. polished metal rings; inverted speed ordering of conductivity sensitivity; capillary bridges/wettability producing negative $d\mu/dk$ at $0.361\text{ m/s}$ and rising $\mu$ at $1.45\text{ m/s}$; non-frictional heat leak at $0.004\text{ m/s}$).

| Metric (Kietzig 2010 Fig. 5, $-7^\circ\text{C}$, 2D $R_{\rm p}=0.5\text{ mm}$) | Previous `SOLUTION.md` | Revised `SOLUTION.md` & `verify.py` |
|---|---|---|
| Headline verdict ($0.036\text{–}0.361\text{ m/s}$) | Claimed "Transfers quantitatively" | **Withdrawn**: classified under quantitative failures (qualitative sign / Geometry II improvement only) |
| Mean $\mu$ bias at $0.004, 0.036, 0.108, 0.361\text{ m/s}$ | Quoted only $0.361\text{ m/s}$ ($0.0497$ vs. $0.0448$) | Reported all 4 speeds: **$+50.5\%$** ($0.1734$ vs. $0.1152$), **$+62.4\%$** ($0.1547$ vs. $0.0952$), **$+56.7\%$** ($0.1079$ vs. $0.0688$), $+10.8\%$ ($0.0497$ vs. $0.0448$) |
| Slope $d\mu/dk$ ratio (2D / obs) | Quoted only $0.036\text{ m/s}$ in headline | Reported all 4 speeds: $+0.13\times$ ($0.004$), $+1.04\times$ ($0.036$), **$+3.49\times$** ($0.108$: $+0.00301$ vs. $+0.00086$), **$-7.76\times$ opposite sign** ($0.361$: $+0.00135$ vs. $-0.00017$) |
| Pooled $R^2_{\log}$ | Reported only 52-pt ($-0.318$) in Check 5 | Reported both 52-pt ($-0.318$; $-3.263$ at $0.165\text{ mm}$) and 39-pt $0.036\text{–}0.361\text{ m/s}$ (**$-0.578$**; $-5.716$ at $0.165\text{ mm}$) |
| P20 / Stellite 6B contrast (vs. Kietzig $+15\text{–}25\%$) | Quoted only $+18.7\%$ ($0.036\text{ m/s}$) | Reported all speeds: **$+2.3\%$** ($0.004$), $+6.1\%$ ($0.0108$), **$+18.7\%$** ($0.036$), **$+39.6\%$** ($0.108$), **$+40.5\%$** ($0.361$), $+26.5\%$ ($1.45$) (obs Fig. 5: $+28.3\%, +18.4\%, +10.6\%, -3.5\%$) |
| P20 / Ti-6-4 contrast (vs. Kietzig $+65\text{–}85\%$) | Omitted from `SOLUTION.md` | Reported all speeds: **$+6.0\%$** ($0.004$), $+15.2\%$ ($0.0108$), **$+44.4\%$** ($0.036$), **$+84.5\%$** ($0.108$), **$+77.0\%$** ($0.361$), $+45.8\%$ ($1.45$) (obs Fig. 5: $+78.0\%, +65.1\%, +15.6\%, -27.8\%$) |

---

## Point 2 — Skate Comparison Restated: Lever Model vs. Data Distinction, $-10^\circ\text{C}$ Case, and $R_{\rm asp}$ Sensitivity

**Reviewer request:** Restate the skate comparison so Lever et al. (2022) Table 4 and Fig. 12 are clearly identified as **model predictions** rather than measurements, include the $-10^\circ\text{C}$ case prominently in the headline ($0.0175$ vs. $0.0070$), report the asperity-radius sensitivity against de Koning's measured $0.0046$, and stop presenting this as a "zero-free-parameter test".

**Changes made:**
- **Removed every occurrence of "zero-free-parameter"** from `SOLUTION.md` and `verify.py`.
- **Explicitly labeled Lever et al. (2022) Table 4 and Fig. 12 as numerical model predictions** (Lozowski–Szilder ploughing + meltwater film + 1D transient blade heat conduction) everywhere they appear (`## Result`, `## Verification`, `## Comparison with known results`, and Check 4 of `verify.py`), contrasting them explicitly against Lever et al.'s actual rink measurements (IR corner temperatures $-0.45^\circ\text{C}$ / $-2.2^\circ\text{C}$, spall imaging, and literature compilation of de Koning 1992).
- **Promoted the $-10^\circ\text{C}$ case into the headline (`## Result`)** and tabulated **all four rows** of Lever Table 4 (speed skate and hockey skate at both $-2.5^\circ\text{C}$ and $-10^\circ\text{C}$), showing our **$0.0175$ vs. Lever's $0.0070$** ($2.50\times$) for the speed skate at $-10^\circ\text{C}$ and explaining the physical cause (BPS26's linear $\Delta T_0$ scaling at fixed $\sigma_{\rm P}=35\text{ MPa}$ gives $4.00\times$ from $-2.5$ to $-10^\circ\text{C}$, vs. $1.43\times$ in Lever's ploughing + temperature-dependent hardness model).
- **Added full $t_{20\%}$ evaluation** for Lever Fig. 12's actual hockey-skate geometry ($4.0\text{ m/s}, L=28.5\text{ mm}$: $0.399/0.517\text{ s}$) and speed-skate geometry ($2.0\text{ m/s}, L=33.0\text{ mm}$: $0.923/1.198\text{ s}$) in addition to de Koning's ($8.0\text{ m/s}, L=37.8\text{ mm}$: $0.264/0.343\text{ s}$).
- **Added a full asperity-radius sensitivity table** against de Koning et al. (1992)'s measured $0.0046 \pm 0.0004$ in `## Result`, `## Verification`, and Check 4 of `verify.py`.

| Metric (Skate comparison) | Previous `SOLUTION.md` | Revised `SOLUTION.md` & `verify.py` |
|---|---|---|
| Framing | "Zero-free-parameter transferability verdict"; Lever Table 4 / Fig. 12 listed under experimental transfer | **All "zero-free-parameter" claims removed**; Lever Table 4 & Fig. 12 explicitly labeled **numerical model predictions (NOT measurements)** |
| de Koning (1992) measured $0.0046 \pm 0.0004$ ($8\text{ m/s}, -5^\circ\text{C}$) | Quoted only $0.0043$ at $R_{\rm asp}=0.5\text{ mm}$ (and $0.0007$ full patch in Check 4) | Full sensitivity reported in headline & table: **$0.0132$** ($0.05\text{ mm}$), **$0.0094$** ($0.10\text{ mm}$), **$0.0060$** ($0.25\text{ mm}$), **$0.0043$** ($0.50\text{ mm}$), **$0.0030$** ($1.00\text{ mm}$), **$0.0022$** ($2.00\text{ mm}$), **$0.0007$** (full patch) |
| Lever Table 4 speed skate, $-10^\circ\text{C}$ (2 s) | Omitted from `## Result` headline | Reported prominently in `## Result` & `## Verification`: **$0.0336 \to 0.0175$ vs. Lever model $0.0299 \to 0.0070$ ($2.50\times$)**; $-10/-2.5^\circ\text{C}$ ratio $4.00\times$ vs. $1.43\times$ |
| Lever Table 4 hockey skate ($-2.5, -10^\circ\text{C}$) | Omitted | Added to `## Result` & `## Verification`: $0.0030$ vs. $0.0068$ ($-2.5^\circ\text{C}$, $0.45\times$) and $0.0122$ vs. $0.0080$ ($-10^\circ\text{C}$, $1.52\times$) |

---

## Point 3 — Citation and Quantitative Comparison with Evans, Nye & Cheeseman (1976)

**Reviewer request:** Cite and compare with Evans, Nye, and Cheeseman (1976, `doi:10.1098/rspa.1976.0013`), who already used heat flow into both slider and ice to calculate how ice friction depends on slider conductivity, temperature, and speed, and state explicitly which limits and conductivity results go beyond that work.

**Changes made:**
- **Cited and engaged with Evans, Nye & Cheeseman (1976, `doi:10.1098/rspa.1976.0013`)** in `## Result`, `## Which open part`, `## Derivation` (Section 1), `## Verification` (new Check 7), `## Sources` (with explicit access note documenting Crossref/OpenAlex verbatim abstract retrieval and cross-verification via opened Colbeck 1988, Marmo et al. 2005, Tusima 1977, and Kuroiwa 1977), and `## Comparison with known results`.
- **Explicitly credited ENC76 for what it already established:** the strong-feedback / melting-point conduction limit $\mu_{\rm ENC} = (\alpha_m + \alpha_i(v))\Delta T_0/(\sigma_{\rm P} v)$, constitutive-law independence at $T = T_{\rm m}$, Geometry II steady-slider ($\propto \kappa_m \Delta T_0/v$) vs. transient-ice ($\propto e_i \Delta T_0/\sqrt{v}$) heat partitioning, $\mu \propto \Delta T_0 v^{-1/2}$ for Perspex and mild steel (within a factor of 2 of experiments), and comparable metal-vs.-ice heat loss for copper.
- **Added Check 7 in `verify.py`** and a full comparison table in `## Verification` directly contrasting coupled sub-melting BPS26 against $\mu_{\rm ENC}$ across Perspex, mild steel, and copper at $-11.5^\circ\text{C}$, $v = 0.2\text{–}10\text{ m/s}$, $R_{\rm p} = 0.5, 1.0, 2.0\text{ mm}$.
- **Explicitly enumerated the six results that go beyond ENC76:** (1) coupled sub-melting feedback $1-\theta=\Lambda\theta^\beta$ removing ENC76's low-$v$ $1/v$ divergence (showing copper stays at $-7.96^\circ\text{C}$ and $3.25\times$ below ENC76 at $0.2\text{ m/s}, R_{\rm p}=0.5\text{ mm}$, while Perspex and mild steel converge to within $0.7\%$ of ENC76 by $v \ge 1\text{ m/s}$); (2) low-$v$ monotonicity bifurcation $\kappa_{\rm crit}^{\rm 2D}$ into velocity strengthening; (3) diagnosis of BPS26's Geometry I error ($3.2\text{–}4.2\times$) and closed-form 2D Weber–Copson/Abel constants ($4/\pi$, $1.4169$, explaining BPS26's $0.5\,R_{\rm pebble}$ factor to $0.38\%$) plus closed-form $v_{\rm rev}^{\rm 2D}$; (4) 2D spatially resolved conjugate U-shaped shear flip, fiberglass-backed lateral short-circuiting ($q_m < 0$), and TPG confinement; (5) transient Volterra–Abel blade warming $t_{20\%}$ and high-speed bulk-water viscosity floor $v_\eta$ / Stefan-melt $u_*=3$ minimum (now also cross-checked against Scherge et al. 2018 *Lubricants* in Check 6); and (6) systematic transferability tests of BPS26's silica premelting law on metal-on-ice datasets.
- **Bonus literature expansion:** Successfully opened both previously-inaccessible MDPI *Lubricants* problem sources (Scherge et al. 2018 and Grzemba & Pohrt 2024) and added the Scherge et al. (2018) $1\text{–}65\text{ m/s}$ steel-on-ice comparison to Check 6 and `## Sources`.

| Aspect (ENC76 comparison) | Previous `SOLUTION.md` | Revised `SOLUTION.md` & `verify.py` |
|---|---|---|
| Citation of Evans, Nye & Cheeseman (1976) | Not cited | Cited and analyzed in all sections (`doi:10.1098/rspa.1976.0013`) |
| Strong-feedback $\Lambda \gg 1$ asymptote & Geometry II $\Delta T_0/v$, $\Delta T_0/\sqrt{v}$ limits | Presented without crediting ENC76 | Explicitly identified as recovering ENC76's melting-point conduction limit ($\mu_{\rm BPS}/\mu_{\rm ENC} = 0.993\text{–}1.000$ for Perspex & mild steel at $v \ge 1\text{ m/s}$) |
| Quantified sub-melting departure from ENC76 | Absent | Verified in Check 7: copper at $-11.5^\circ\text{C}, 0.2\text{ m/s}, R_{\rm p}=0.5\text{ mm}$ gives $\mu_{\rm BPS} = 0.5207$ vs. $\mu_{\rm ENC} = 1.6923$ ($0.308\times$, $T_{\rm int}=-7.96^\circ\text{C}$, positive velocity slope $+0.203$) |
| Recommended issue title (updated to reflect honest scope) | Claimed steel blade overprediction without noting Kietzig failure / ENC76 relation | Suggest: `[PC-1241] Revision: Sub-melting thermal feedback, 2D conjugate conduction, and transferability limits of the BPS26 premelting law on metal sliders` |
