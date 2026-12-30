# Changes Addressing Issue #11633 Revision Round 2 (Comment #8192425641)

Every numbered request from the Revision Round 2 review on Physics Commons Issue #11633 (comment `#8192425641`) has been addressed in full across [`SOLUTION.md`](SOLUTION.md), [`verify.py`](verify.py), [`README.md`](README.md), and the verbatim drop-in replacement blocks for live GitHub Issue #11633 below. All numbers were regenerated and asserted by `python3 -I -W error verify.py` (stdlib + `numpy` + `scipy` only, zero network access, exit code 0).

---

## Point 1: Bring ALL published text into line with revised `SOLUTION.md`

> **Reviewer Request 1:** *"Please bring all published text into line with the revised SOLUTION.md: the issue section 'Earlier submissions this builds on' still says pure Markovian diffusion fails the z in [1,2] bound everywhere, calls this a closure and says even zero-loss SN+CR winds cannot reach f = 0.65 at z = 0, and PC-001010/README.md is still the earlier write-up saying both channels are closed."*

### Summary of Changes
1. **Replaced stale `PC-001010/README.md` completely:** Wrote a clean, fully synchronized [`README.md`](README.md) matching revised [`SOLUTION.md`](SOLUTION.md) with zero occurrences of the round-0 title ("High-Redshift Blazar Closure"), "both channels are closed", "pure Markovian diffusion fails ... everywhere", "even zero-loss SN+CR winds cannot reach $f = 0.65$ at $z = 0$", "violating Schaye et al. (2003) by $>3\times$", or "resolves both open parts rigorously".
2. **Provided verbatim, non-truncating drop-in replacement blocks for ALL stale sections of live GitHub Issue #11633** (Section 4 of this file):
   - `### Which open part does this address?` (replaces round-0 text that was truncated at `8.6\`)
   - `### Earlier submissions this builds on` (replaces stale round-0 text that claimed pure Markovian diffusion fails everywhere, called it a closure, claimed even zero-loss SN+CR cannot reach $f = 0.65$ at $z = 0$, and claimed Samui et al. violated Schaye et al. at $z = 0$)
   - `### Result` (replaces truncated round-1 text, explicitly incorporating BOTH Point 2's void-density open regime and Point 3's epoch-scoped Corollary 3 / Stocke et al. 2007 analysis within a form-safe length)
   - `### Sources used` (replaces truncated 14-item round-0 list with the complete verified 27-entry list including Stocke et al. 2007 `arXiv:0708.4362` and all round-1/2 references)

---

## Point 2: Add void-density dependence to open $z = 0$ cases and qualify SN+CR exclusion

> **Reviewer Request 2:** *"Please add the void-density dependence to the open z = 0 cases and qualify the SN+CR exclusion accordingly: your own sweep gives f_tot(0) = 0.690, above 0.65, for Delta_v(0) = 0.10 at the fiducial eps_w = 0.10, but the Result headline and the Claim's list of open regimes do not say so."*

### Summary of Changes
1. **Added explicit void-density dependence and critical threshold $\Delta_{v,\rm crit}(0)$ to `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification` (Tables 3a & 3b), `## Comparison with known results`, `README.md`, and the Issue #11633 replacement blocks:**
   - Verified and asserted in [`verify.py`](verify.py) that at fiducial $\epsilon_w = 0.10$, lossless Theorem 1 SN+CR winds cross $f_{\rm tot}(0) = 0.65$ at **$\Delta_{v,\rm crit}(0) = \mathbf{0.1351}$** ($0.67$ at $\mathbf{0.1161}$) for $f_s = 0.35$, and at **$\Delta_{v,\rm crit}(0) = \mathbf{0.0849}$** ($0.67$ at $\mathbf{0.0744}$) for NEXUS+ $f_s = 0.23$.
   - Explicitly listed $\Delta_v(0) \le 0.135$ ($f_s = 0.35$; e.g., **$\Delta_v(0) = 0.10 \implies f_{\rm tot}(0) = \mathbf{0.690} > 0.65$**, $\mathbf{0.693}$ with zero-halo buoyancy, $0.626$ for NEXUS+ $f_s = 0.23$) as an **OPEN $z = 0$ regime** even at fiducial $\epsilon_w = 0.10$ in the `## Result` headline and `## Claim` item 1(a).
   - Qualified the $z = 0$ lossless SN+CR shortfall everywhere as conditional on *both* $\epsilon_w < \epsilon_{w,\rm crit}(\Delta_v)$ and $\Delta_v(0) > 0.135$ ($f_s = 0.35$) / $> 0.085$ (NEXUS+), while also showing that continuous MD14 Castor–McCray–Weaver CR winds ($\epsilon_w = 0.10, P_0 = 0$) remain below $0.65$ even at $\Delta_v(0) = 0.10$ ($f_{\rm tot}(0) \le \mathbf{0.564}$ for $f_s = 0.35$ / $\mathbf{0.487}$ for NEXUS+, $\epsilon_{w,\rm crit} = \mathbf{0.219 / 0.364}$).
   - Verified high-$z$ ($z \in [1, 2]$) behavior at $\Delta_v(0) = 0.10$: pure SN+CR winds remain strictly below Vovk's $0.875$ even at $\Delta_v(0) = 0.10$ AND $\epsilon_w = 1.00$ ($\bar{f}_{\rm LOS} \le \mathbf{0.828}$ on `Ton 116`, $\mathbf{0.769}$ on `RBS 1432`; $0.561 / 0.520$ at $\epsilon_w = 0.10$), while massive-host Shankar AGN at $\epsilon_{\rm AGN} = 0.05$ reaches $0.909 > 0.875$ on `Ton 116` and stays $0.864 < 0.875$ on `RBS 1432`.

### Old vs. New Numbers & Assessments (Point 2)

| Quantity (SN+CR, $\epsilon_{\rm AGN} = 0$, SDSS $p_V(R)$) | Round-1 `SOLUTION.md` | Round-2 `SOLUTION.md`, `README.md`, & `verify.py` |
|---|---|---|
| Void-density open threshold at $z = 0$, $\epsilon_w = 0.10$ | Not computed; only 1-line sensitivity note in Verification (`0.690` omitted from `Result` & `Claim`) | **$\Delta_{v,\rm crit}(0) = \mathbf{0.135}$** ($0.67$: $0.116$) at $f_s = 0.35$; **$\mathbf{0.085}$** ($0.67$: $0.074$) at NEXUS+ $f_s = 0.23$ — **explicitly listed in `Result`, `Claim` 1(a), Tables 3a & 3b** |
| $\Delta_v(0) = 0.10$, fiducial $\epsilon_w = 0.10$ at $z = 0$ | Mentioned only in Verification footnote (`0.690`) without qualifying SN+CR exclusion | **Explicitly classified as OPEN ($f_{\rm tot}(0) = \mathbf{0.690} > 0.65$; buoy: $0.693$; NEXUS+: $0.626$)**; $\epsilon_{w,\rm crit}(0.65) = \mathbf{0.072}$ ($0.120$ NEXUS+) |
| $\Delta_v(0) = 0.10$, MD14 Weaver CR ($\epsilon_w = 0.10, P_0 = 0$) | Not computed | Added to Tables 3a & 3b: **$f_{\rm tot}(0) \le \mathbf{0.564}$** ($f_s = 0.35$) / **$\mathbf{0.487}$** (NEXUS+); $\epsilon_{w,\rm crit}(0.65) = \mathbf{0.219 / 0.364}$ |
| $\Delta_v(0) = 0.10$, pure SN+CR at $z \in [1, 2]$ ($\epsilon_w = 0.10 / 1.00$) | Not computed | Added & asserted: `Ton 116` $= \mathbf{0.561 / 0.828}$, `RBS 1432` $= \mathbf{0.520 / 0.769}$ (still strictly $< 0.875$ even at $\Delta_v(0) = 0.10$ and $\epsilon_w = 1.00$) |

---

## Point 3: Restrict Schaye et al. (2003) metallicity exclusion to measured epoch ($z = 1.8\text{--}4.1$), compare against Stocke et al. (2007, `arXiv:0708.4362`), and mark $z = 0$ open

> **Reviewer Request 3:** *"Please justify using the Schaye et al. (2003) metallicities, measured at z = 1.8 to 4.1 (a range outside which that paper warns its fits could be inaccurate), as a bound at z = 0 in Corollary 3 (including the comparison with Samui et al.), or restrict that exclusion to the measured epoch or state it as an assumption and list z = 0 as open: the z < 0.1 void-absorber study by Stocke et al. (2007, arXiv:0708.4362) gives only upper limits of about 10^(-1.8 +/- 0.4) solar, which are above your threshold for reaching f_in = 0.462."*

### Summary of Changes
1. **Verified primary texts of Schaye et al. (2003, `astro-ph/0306469`), Stocke et al. (2007, ApJ 671, 146, `arXiv:0708.4362`), and Samui et al. (2018, `arXiv:1706.01890`):**
   - Quoted Schaye et al. (2003, §6, immediately preceding Table 4) verbatim: *"Note that all these fits are based on data in the range $\log\delta = -0.5 - 1.8$ ($\log\delta = -0.5 - 0.9$ for $z>3.5$), $z=1.8 - 4.1$ ($z=2.1-3.3$ for $\log\delta>1$) and that extrapolations outside this range of parameter space could be inaccurate."*
   - Added **Stocke et al. (2007, `arXiv:0708.4362`)** to `## Result`, `## Claim`, `## Derivation`, `## Verification` (Table 2), `## Sources` (Entry 20), and `## Comparison with known results`, documenting their 61 void Ly$\alpha$ absorbers at $z \le 0.1$ ($\mathrm{NGD} > 1.4\,h_{70}^{-1}\,\mathrm{Mpc}$, dominated by four $N_{\rm HI} \ge 10^{14}\,\mathrm{cm}^{-2}$ systems) and $3\sigma$ photoionization upper limits $Z < 10^{-1.8 \pm 0.4}\,Z_{\odot,\rm A05}$ on Asplund+ 2005 solar abundances ($Z_{\odot,\rm A05} = 0.0122$; shifting by $-0.13\,\text{dex}$ for C to $10^{-1.93\pm 0.4}$ and $-0.17\,\text{dex}$ for O to $10^{-1.97\pm 0.4}$ onto Grevesse–Sauval 1998 / Anders–Grevesse 1989).
2. **Restricted Corollary 3's data-backed exclusion strictly to Schaye et al.'s measured epoch ($z \in [1.8, 4.1]$) with explicit $[\text{C/H}] \to Z_{\rm abs}$ carbon-to-total-metal conversion:**
   - Computed and asserted in [`verify.py`](verify.py) the exact conversion $Z_{\rm C,abs} = 3.209\times 10^{-3}\,10^{[\text{C/H}]}$, $Z_{\rm abs} = Z_{\rm C,abs}/f_{\rm C}$ (exact AG89 solar $0.02014\times 10^{[\text{C/H}]}$ matches canonical $Z_\odot = 0.020$ to $0.7\%$; Asplund+09 gives $0.901\times$; CC-SN $\alpha$-enhancement $f_{\rm C}=0.10\text{--}0.11$ gives $1.46\text{--}1.60\times$) alongside Schaye et al.'s void-edge ($\log\delta = -0.5$) lognormal means across $z \in [1.8, 4.0]$ ($7.22\times 10^{-4}$ to $1.36\times 10^{-3}$ solar) and mass-weighted full-forest mean ($1.585\times 10^{-3}$ solar), giving post-reionization $f_{\rm in} \le \mathbf{0.065\text{--}0.142}$ (CR) / $\mathbf{0.103\text{--}0.227}$ (thermal; void-edge CC-SN $\alpha$-enhanced: $0.100\text{--}0.147$ CR / $0.160\text{--}0.234$ th.) at $(\epsilon_w = 0.10, T_v = 10^4\,\text{K})$ — strictly below Vovk's $z \in [2, 3]$ `fig-vff` threshold $f_{\rm in} = 0.323$ ($Z_{\rm abs,req} = 7.21\times 10^{-5} / 4.51\times 10^{-5}$), $z \in [2, 3]$ text threshold $0.662$, and $z \in [1.8, 2.0]$ threshold $0.808$.
   - Evaluated pre-reionization Pop III minihalos directly inside the measured epoch at $z = 2.0$ and $z = 2.5$ ($f_{\rm in} \le 0.190\text{--}0.277$ at $n_{\rm src} = 10\,\text{Mpc}^{-3}$ for solar C/Z, below $0.323$; $n_{\rm src,crit} = 16.0\text{--}46.9\,\text{Mpc}^{-3}$ for $0.323$ and $586\text{--}1168\,\text{Mpc}^{-3}$ for $0.808$ at $z = 2.0$, noting the low-$f_{\rm C}$ PISN caveat).
3. **Explicitly listed $z = 0$ metallicity-constrained wind filling as OPEN under Stocke et al. (2007) on strictly self-consistent solar scales, and labeled any $z = 0$ application of Schaye et al. strictly as an unverified no-enrichment assumption:**
   - Evaluated Stocke et al.'s limits self-consistently against the scale-independent threshold $Z_{\rm abs,req} = 1.030\times 10^{-4}$ (CR) / $6.438\times 10^{-5}$ (th.) on BOTH Stocke's native Asplund+ 2005 scale ($Z_\odot = 0.0122$, $Z_{\rm req} = 8.44\times 10^{-3} / 5.28\times 10^{-3}\,Z_{\odot,\rm A05}$) AND consistently shifted GS98 ($Z_\odot = 0.0169$) / MD14–AG89 ($Z_\odot = 0.020$, $-0.13\,\text{dex}$ C / $-0.17\,\text{dex}$ O): central and $+1\sigma$ limits sit **$1.88\text{--}4.71\times$ (CR) / $3.00\text{--}7.54\times$ (th.) above threshold** on Asplund+ 05 ($f_{\rm in} \le \mathbf{0.866\text{--}1.000}$ CR / $\mathbf{1.000}$ th.; central GS98/AG89 rescaled: $1.93\text{--}2.28\times$ CR / $3.08\text{--}3.65\times$ th., $f_{\rm in} \le 0.890\text{--}1.000$; only the lower $-1\sigma$ edge sits at $0.345\text{--}0.419$ CR while thermal stays $0.552\text{--}0.671 > 0.462$).
   - Updated the comparison with Samui et al. (2018) with exact values from Figs. 5g & 6a: removed the claim that Samui et al.'s $z = 0$ metallicity (Fig. 5g: $2.4\text{--}2.8\times 10^{-3}\,Z_\odot$; §5.1 text: $\sim 10^{-2}\,Z_\odot$) violates Schaye et al. (2003); explicitly noted it is **compatible** with Stocke et al. (2007) at $z \le 0.1$, whereas Corollary 3 constrains Samui et al.'s $z = 2\text{--}3$ ST models ($F = 0.47\text{--}0.67$ at $z=3$, $0.64\text{--}0.76$ at $z=2$; Fig. 5g $\langle Z\rangle_Q \approx 0.8\text{--}1.7\times 10^{-3}\,Z_\odot$) directly inside Schaye et al.'s measured $z \in [1.8, 4.1]$ epoch.

### Old vs. New Numbers & Assessments (Point 3)

| Corollary 3 Quantity & Epoch | Round-1 `SOLUTION.md` (and Stale Issue/README) | Revised `SOLUTION.md`, `README.md`, & `verify.py` |
|---|---|---|
| Schaye et al. (2003) valid epoch & $[\text{C/H}] \to Z_{\rm abs}$ | Applied directly to $z = 0$ ($f_{\rm in} = 0.462$ target) without citing Schaye+ 03's $z \in [1.8, 4.1]$ warning or carbon-to-total-metal factor | **Restricted strictly to measured epoch $z \in [1.8, 4.1]$** with explicit $Z_{\rm abs} = (3.209\times 10^{-3}/f_{\rm C})\,10^{[\text{C/H}]}$ (void-edge mean $7.2\times 10^{-4}\text{--}1.36\times 10^{-3}$ solar $\implies f_{\rm in} \le 0.065\text{--}0.142$ CR / $0.103\text{--}0.227$ th.; CC-SN $\alpha$-enhanced $f_{\rm C}=0.10\text{--}0.11$: $0.100\text{--}0.147 / 0.160\text{--}0.234$, all $< 0.323$) |
| Direct $z \le 0.1$ void limits (Stocke+ 07, `0708.4362`) | Not cited or evaluated | **Added & asserted self-consistently:** $Z < 10^{-1.8\pm 0.4}\,Z_{\odot,\rm A05}$ ($Z_\odot=0.0122$) central / $+1\sigma$ lies **$1.88\text{--}4.71\times$ (CR) / $3.00\text{--}7.54\times$ (th.) ABOVE** $Z_{\rm abs,req}$ ($f_{\rm in} \le \mathbf{0.866\text{--}1.000}$ CR / $\mathbf{1.000}$ th.; consistently shifted GS98/AG89 central: $1.93\text{--}2.28\times$ CR / $3.08\text{--}3.65\times$ th.; $-1\sigma$ edge: $0.345\text{--}0.419$ CR / $0.552\text{--}0.671$ th.) — **$z = 0$ explicitly listed as OPEN** |
| Pre-reionization Pop III at $z = 0$ under Stocke+ 07 | Evaluated only at Schaye $1.0\text{--}1.6\times 10^{-3}\,Z_\odot$ | Under Stocke+ 07 native Asplund+ 05 central $10^{-1.8}\,Z_{\odot,\rm A05}$, $n_{\rm src} = 1\,\text{Mpc}^{-3}$ already gives **$f_{\rm in} \le \mathbf{0.650} > 0.462$** ($n_{\rm src,crit} = \mathbf{0.27}\,\text{Mpc}^{-3}$; $1.06$ at $-1\sigma$, $0.07$ at $+1\sigma$, OPEN); Schaye-measured $z = 2.0\text{--}2.5$ stays $\le 0.190\text{--}0.277 < 0.323$ ($n_{\rm src} \le 10$, solar C/Z) |
| Comparison with Samui et al. (2018) metallicity | Stale Issue/README claimed Samui's $z=0$ $Z \sim 10^{-2}\,Z_\odot$ violated Schaye+ 03 by $>3\times$ | Explicitly corrected: Samui's $z = 0$ metallicity (Fig. 5g: $2.4\text{--}2.8\times 10^{-3}\,Z_\odot$; §5.1 text: $\sim 10^{-2}\,Z_\odot$) is **compatible** with Stocke+ 07 ($< 10^{-1.8\pm 0.4}\,Z_{\odot,\rm A05}$); data-backed Corollary 3 comparison is restricted to Samui's **$z = 2\text{--}3$** models inside Schaye's $z \in [1.8, 4.1]$ epoch |

---

## Verbatim Drop-In Replacement Blocks for Live GitHub Issue #11633

Paste the four blocks below directly into the corresponding sections of GitHub Issue #11633 (each sized below the GitHub form's truncation thresholds observed in the Round-0/1 issue body) to eliminate all stale text and mid-sentence truncations:

### Replacement for `### Which open part does this address?`

```markdown
Problem **PC-001010** asks whether galactic astrophysical mechanisms can account for the strength, coherence length, and volume-filling fraction of void magnetic fields inferred from blazar gamma-ray cascades, or whether a primordial field is required.

Following Durrer & Neronov (2013), Lark et al. (`2505.14774`, `2611.35097`), Ghosh et al. (`2510.26918`), Yamashita et al. (`2607.09484`), Vovk (`2512.11397`), and Physics Commons Issue #10324, two gaps remained open:

1. **Dynamical, void-density, efficiency, and epoch-scoped metallicity ceilings for coherent outflows:** Unclustered CR wind models claiming $f \sim 0.5\text{--}0.8$ at $z=0$ (Samui et al. 2018 `1706.01890`) disagreed sharply with IllustrisTNG ($11.4\text{--}14.8\%$ at $z=0$, $<1\%$ at $z\ge 2$; `2011.11581`, `2106.02690`). No sharp open-FRW void blast-wave ceiling existed to map excluded vs. open regimes across $(\Delta_v(0), f_s, \epsilon_w, \epsilon_{\rm AGN}, Z_{\rm void}, n_{\rm src}, z)$.
2. **High-redshift ($z \in [0.5, 3]$) phase boundary of pure Markovian turbulent diffusion:** Vovk (`2512.11397`) reported $8.6\sigma$ Fermi-LAT limits up to $z\approx 3$ ($f > 0.875$ on `fig-vff.pdf` in $z\in[1,2]$; $f > 0.560\text{--}0.78$ in $z\in[2,3]$), whereas the 2026 diffusion papers and Issue #10324 tested diffusion only at $z=0$.

This work proves the open-FRW blast-wave ceiling and maps conditional excluded-vs.-open boundaries across $z \in [0, 3]$.
```

### Replacement for `### Earlier submissions this builds on`

```markdown
Earlier issues: #10324.

- **Against Samui, Subramanian & Srianand (2018 `1706.01890`) and IllustrisTNG (`2011.11581`, `2106.02690`, `1607.03486`):** Samui et al. (Figs. 5–6) obtained $F=0.63\text{--}0.92$ at $z\approx 0$ ($F=0.25\text{--}0.67$ at $z=3$, $0.38\text{--}0.76$ at $z=2$; Fig. 5g $\langle Z\rangle_Q\approx 0.8\text{--}1.7\times 10^{-3}\,Z_\odot$ at $z=3\text{--}2$ and $2.4\text{--}2.8\times 10^{-3}\,Z_\odot$ at $z\approx 0$, summarized as $\sim 10^{-2}\,Z_\odot$ in §5.1 text) with $\epsilon_w=0.10$ in unclustered mean-density IGM, while IllustrisTNG found $11.4\text{--}14.8\%$ at $z=0$ and $<1\%$ at $z\ge 2$. With SDSS void/wall clustering ($f_{L,\rm void}=5.57\%$), 3D shell overlap, and open-FRW expansion, Theorem 1 puts lossless SN+CR ($\epsilon_w=0.10$) below $0.65$ at $z=0$ for fiducial $\Delta_v(0)=0.20$ ($f_{\rm tot}\le 0.600$; $0.499$ Weaver CR), **but leaves $z=0$ lossless SN+CR OPEN for $\Delta_v(0)\le 0.135$ ($f_{\rm tot}=0.690$ at $\Delta_v=0.10, f_s=0.35$; $\le 0.085$ NEXUS+) or $\epsilon_w\ge 0.155$ ($0.258$ NEXUS+)**; Weaver CR stays $<0.65$ even at $\Delta_v=0.10$ ($0.564$). At $z\in[1,2]$, pure SN+CR stays $<0.875$ even at $\epsilon_w=1.00, \Delta_v=0.10$ ($\le 0.828$). Lossless AGN is open at $z=0$ ($0.774\text{--}0.921$) and at $z\in[1,2]$ for $\epsilon_{\rm AGN}\ge 0.0325$ (all-dwarf; $0.913\text{--}0.952$ at $0.05$) or $\ge 0.117$ (massive hosts). For Corollary 3, Samui's $z=0$ metallicity is **compatible** with Stocke et al. (2007 `0708.4362`) $z\le 0.1$ limits ($Z<10^{-1.8\pm 0.4}\,Z_{\odot,\rm A05}$), leaving $z=0$ **open**; data-backed Schaye et al. (2003) bounds apply strictly to $z\in[1.8,4.1]$, constraining Samui's $z=2\text{--}3$ models ($f_{\rm in}\le 0.068\text{--}0.142$ CR; $0.100\text{--}0.147$ with CC-SN $\alpha$-enhancement).
- **Against Ghosh+ (`2510.26918`), Lark+ (`2611.35097`), and Yamashita+ (`2607.09484`):** Pure Markovian diffusion at $z\in[1,3]$ gives a conditional boundary, not an unconditional no-go: sub-threshold for `Lark+` ($\eta=4.3$) at $z_i\in[1.5,2.6]$ ($0.558\text{--}0.628$ on `RBS 1432`; $\bar{\eta}_{\rm req}=14.19\text{--}23.86$) and `Yamashita+` at $z_i=2.0$ ($0.766$), **but OPEN ($>0.875$ on all five $z\in[1,2]$ blazars)** for `Yamashita+` at $z_i\ge 3.80$ ($0.898\text{--}0.957$ at $z_i=5.6\text{--}10$), `Lark+` at $z_i=5.6$ ($n_G\ge 7.8\times 10^{-3}$; $\eta_{\rm req}=4.07, 3.44<4.3$) and $z_i=10$ ($0.928\text{--}0.936$), and `Ghosh+` ($\eta=10$) at $z_i\ge 2.44\text{--}3.30$.
- **Against Issue #10324 (#8119857478):** Our open-FRW void keeps wall galaxies comoving with $H_v(t)$ (zero wall-frame error) and maps conditional outflow and Markovian diffusion boundaries independently of Cattaneo suppression.
```

### Replacement for `### Result`

```markdown
We map two explicitly conditional constraints on astrophysical void magnetization across $z\in[0,3]$ for **PC-001010**, delineating excluded vs. open regimes (full proof, tables, and sources in `submission/SOLUTION.md`, verified by `submission/verify.py`):

1. **Cosmological HJB Blast-Wave Ceiling (Theorem 1), Corollaries 1–3, & Conditional Outflow Map ($z=0\text{--}2.5$):**
   In a Birkhoff open-FRW void of underdensity $\Delta_v(0)$ (fiducial $0.20$; swept over $[0.08,0.30]$) with comoving wall galaxies, any monotonically expanding multi-fluid thin-shell outflow ($\gamma_i\in[1,5/3]$, $L(t)\ge 0$, $g_{\rm net}\ge 0$) obeys $I(y(t_{\rm obs}))\le E_{\rm inj}M_v(z_{\rm obs})^2$ (verified to $1.2\text{--}3.2\times 10^{-11}$ vs RK45; zero-halo buoyancy $\le +0.77\%$ radius). Corollaries 1–2 give $V_{\rm jet}\le f_\Omega^{2/5}V_{\rm sph}$, cocoon $V_{\rm cocoon}\le [3/(\lambda^{4/3}+2\lambda^{-2/3})]^{3/5}V_{\rm sph}$, and a two-zone dense-wall quintic.
   - **SN+CR alone ($\epsilon_{\rm AGN}=0$, qualified by $\Delta_v(0)$ and $\epsilon_w$):** At fiducial $\Delta_v(0)=0.20, \epsilon_w=0.10$, lossless Theorem 1 yields $f_{\rm tot}(0)\le\mathbf{0.600}$ ($f_s=0.35$; $0.527$ NEXUS+), below $0.65\text{--}0.67$. **OPEN at $z=0$** for deeper voids $\Delta_v(0)\le\mathbf{0.135}$ ($f_s=0.35$; **$\Delta_v(0)=0.10\implies f_{\rm tot}(0)=\mathbf{0.690}>0.65$**, $0.693$ buoyancy; $\le 0.085$ NEXUS+) at fiducial $\epsilon_w=0.10$, or $\epsilon_w\ge\mathbf{0.155}$ ($0.258$ NEXUS+) at $\Delta_v=0.20$ (Weaver CR stays $<0.65$ even at $\Delta_v=0.10$: $0.564/0.487$). At $z\in[1,2]$, pure SN+CR stays $<0.875$ even at $\epsilon_w=1.00$ ($\le 0.745/0.690$ at $\Delta_v=0.20$; $\le 0.828/0.769$ at $\Delta_v=0.10$).
   - **SN+CR+AGN ($\epsilon_w=0.10$):** **OPEN at $z=0$** ($0.774\text{--}0.921>0.65$ at $\epsilon_{\rm AGN}=0.01$). At $z\in[1,2]$ ($\Delta_v=0.20$, Shankar BH), massive hosts ($M_r-5\log h<-20$) stay $<0.875$ at $\epsilon_{\rm AGN}=0.01\text{--}0.05$ ($0.643\text{--}0.848$), opening at $\epsilon_{\rm AGN}\ge 0.0686\text{--}0.1170$ ($0.206\text{--}0.360$ with $\lambda=3\text{--}5$ AGN cocoons); all-dwarf Hölder AGN is **OPEN** at $\epsilon_{\rm AGN}=0.05$ ($0.913\text{--}0.952>0.875$; $\epsilon_{\rm AGN,crit}=0.0196\text{--}0.0325$).
   - **Epoch-scoped nuclear-metallicity ceiling (Corollary 3):** Data-backed Schaye et al. (2003) bounds apply **strictly to $z\in[1.8,4.1]$** ($f_{\rm in}\le 0.065\text{--}0.142$ CR / $0.103\text{--}0.227$ th. at $\epsilon_w=0.10, T_v=10^4\,$K; void-edge CC-SN $\alpha$-enhanced $f_{\rm C}=0.10\text{--}0.11$: $0.100\text{--}0.147 / 0.160\text{--}0.234$, below Vovk's $0.323/0.662/0.808$; Pop III $\le 0.190\text{--}0.277$ at $z=2.0\text{--}2.5, n_{\rm src}=10$, solar C/Z). At **$z=0$**, Stocke et al. (2007 `0708.4362`) $z\le 0.1$ limits ($Z<10^{-1.8\pm 0.4}\,Z_{\odot,\rm A05}$ on Asplund+ 05 $Z_\odot=0.0122$) exceed our scale-independent $f_{\rm in}=0.462$ threshold ($Z_{\rm abs,req}=1.030\times 10^{-4}$ CR / $6.438\times 10^{-5}$ th.): central/$+1\sigma$ limits give $f_{\rm in}\le 0.866\text{--}1.000$ CR / $1.000$ th. (consistently shifted GS98/AG89 central: $0.890\text{--}1.000$; Pop III $n_{\rm src,crit}=0.27\,\text{Mpc}^{-3}$), leaving **$z=0$ OPEN** (any $z=0$ Schaye bound is an unverified no-enrichment assumption).

2. **Conditional Pure Markovian Diffusion at $z\in[0.5,3]$ Against Vovk (2025):**
   In the constant-$n_G$ step-function dipole model ($f_s=0.35, \tau_0=3.0, \beta_{\rm EBL}=1.5$), diffusion stays $<0.875$ for `Lark+` ($\eta=4.3$) at $z_i\in[1.5,2.6]$ ($0.558\text{--}0.628$ on `RBS 1432`; $\bar{\eta}_{\rm req}=14.19\text{--}23.86$) and `Yamashita+` at $z_i=2.0$ ($0.766\text{--}0.873$), **but clears $0.875$ on all five $z\in[1,2]$ blazars (OPEN)** for `Yamashita+` at $z_i\ge 3.80$ ($0.898\text{--}0.957$), `Lark+` at $z_i=5.6$ ($n_G\ge 7.8\times 10^{-3}$; $\eta_{\rm req}=4.07, 3.44<4.3$) and $z_i=10$ ($0.928\text{--}0.936$), `Ghosh+` ($\eta=10$) at $z_i\ge 2.44\text{--}3.30$, and $n=2$ toroidal quadrupoles (`Yamashita` $z_i=2.6$: $0.896$).
```

### Replacement for `### Sources used`

```markdown
All 27 sources were opened directly from primary arXiv/DOI files or GitHub threads (full citations in `submission/SOLUTION.md`):
1. Durrer & Neronov (2013) [arXiv:1303.7121](https://arxiv.org/abs/1303.7121)
2. Lark, Durrer & Schober (2026) [arXiv:2505.14774](https://arxiv.org/abs/2505.14774)
3. Ghosh et al. (2026) [arXiv:2510.26918](https://arxiv.org/abs/2510.26918)
4. Seller & Sigl (2026) [arXiv:2510.08025](https://arxiv.org/abs/2510.08025)
5. Yamashita, Tashiro & Ichiki (2026) [arXiv:2607.09484](https://arxiv.org/abs/2607.09484)
6. Lark, Durrer & Schober (2026) [arXiv:2611.35097](https://arxiv.org/abs/2611.35097)
7. Vovk (2025/2026) [arXiv:2512.11397](https://arxiv.org/abs/2512.11397)
8. Tjemsland, Meyer & Vazza (2024) [arXiv:2311.04273](https://arxiv.org/abs/2311.04273)
9. Samui, Subramanian & Srianand (2018) [arXiv:1706.01890](https://arxiv.org/abs/1706.01890)
10. Arámburo-García et al. (2021) [arXiv:2011.11581](https://arxiv.org/abs/2011.11581)
11. Bondarenko et al. (2022) [arXiv:2106.02690](https://arxiv.org/abs/2106.02690)
12. Hopkins et al. (2021) [arXiv:2002.02462](https://arxiv.org/abs/2002.02462)
13. Madau & Dickinson (2014) [arXiv:1403.0007](https://arxiv.org/abs/1403.0007)
14. Heckman & Best (2014) [arXiv:1403.4620](https://arxiv.org/abs/1403.4620)
15. Shankar, Weinberg & Miralda-Escudé (2009) [arXiv:0710.4488](https://arxiv.org/abs/0710.4488)
16. Weinberger et al. (2017, 2018) [arXiv:1607.03486](https://arxiv.org/abs/1607.03486), [arXiv:1710.04659](https://arxiv.org/abs/1710.04659)
17. Furlanetto & Loeb (2001) [arXiv:astro-ph/0102076](https://arxiv.org/abs/astro-ph/0102076)
18. Bertone, Vogt & Enßlin (2006) [arXiv:astro-ph/0604462](https://arxiv.org/abs/astro-ph/0604462)
19. Schaye et al. (2003) [arXiv:astro-ph/0306469](https://arxiv.org/abs/astro-ph/0306469)
20. Stocke, Danforth, Shull, Penton & Giroux (2007) [arXiv:0708.4362](https://arxiv.org/abs/0708.4362)
21. Hoyle et al. (2005) [arXiv:astro-ph/0309728](https://arxiv.org/abs/astro-ph/0309728)
22. Pan et al. (2012) [arXiv:1103.4156](https://arxiv.org/abs/1103.4156); Moorman et al. (2015) [arXiv:1508.04199](https://arxiv.org/abs/1508.04199)
23. Cautun et al. (2014) [arXiv:1401.7866](https://arxiv.org/abs/1401.7866); Hamaus et al. (2014) [arXiv:1403.5499](https://arxiv.org/abs/1403.5499)
24. Arshakian et al. (2009) [arXiv:0810.3114](https://arxiv.org/abs/0810.3114)
25. Geach et al. (2023) [arXiv:2309.02034](https://arxiv.org/abs/2309.02034); de Roo et al. (2025) [arXiv:2412.08705](https://arxiv.org/abs/2412.08705); Chen et al. (2024) [arXiv:2407.14596](https://arxiv.org/abs/2407.14596)
26. Dey & Sigl (2025) [arXiv:2509.17104](https://arxiv.org/abs/2509.17104); Dey, Rossoni & Sigl (2026) [arXiv:2604.08375](https://arxiv.org/abs/2604.08375)
27. Physics Commons Issues #10324 & #11633 (comments #8119857478, #8167150456, #8192425641).
```
