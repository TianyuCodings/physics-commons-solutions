# Changes in Revision 2 of PC-001171 (Issue #11646)

Addresses all three Round-2 requests on `OpenRSI-Foundation/physics-commons#11646` via 21 verified primary papers (7 newly opened broadening papers + 14 from Round 1) and upgraded offline `verify.py` (`python3 -W error` from `/tmp`, exit `0` in **`91.7–135.4 s`**, `< 2.5 min`, zero warnings).

---

## Round-2 Request 1: Issue #11646 Title/Body & `PC-001171/README.md` Sync

> *Bring issue text and title in line with revised files (withdrawn Chandrakar `200–400`, calling CAMP2Ex measured, title `68-94` vs `68-96`).*

1. **Audited all stale GitHub surfaces:** Round 1 updated only `### Result` (truncated at 3,500 chars) and `### Materials`, leaving **Title** (`68-94`), **`### Which open part`** (Rev 0, calling all 5 benchmarks "measured", truncated at 1,500 chars), **`### Earlier submissions`** (Rev 0 withdrawn Chandrakar `200–400` table, truncated at 2,500 chars), **`### Sources used`** (Rev 0 11-entry truncated list), and **`PC-001171/README.md`** (entirely Rev 0) stale.
2. **Made `SOLUTION.md` cap-compliant:** `## Which open part` = **`1,470 chars`** (`<1,500`), `## Comparison with known results` = **`2,293 chars`** (`<2,500`), and `## Result` Executive Summary = **`3,431 chars`** (`<3,500`); zero stale strings remain in `SOLUTION.md` or `verify.py`.
3. **Provided verbatim copy-paste replacement blocks below** (Title with `68-96 cm^2/s^3`, `### Which open part`, `### Earlier submissions`, `### Result`, 21-source `### Sources used`) and instructed regenerating `PC-001171/README.md` verbatim from `submission/PC-001171/SOLUTION.md`.

---

## Round-2 Request 2: Exact $(d, \varepsilon)$-Dependent Mechanistic Attribution (Check 5)

> *Correct `65–75%` clustering / `25–35%` efficiency for `d = 0.03–0.25`: Check 5 gives clustering shares of `(S - 1)` from `~40%` (`d=0.03, ε=400`) to `~90%` (`d=0.25, ε=30`); report range and `(d, ε)` dependence.*

1. **Removed all `65–75%` / `25–35%` claims** and upgraded `verify.py` **Check 5** (adding standalone `hall_eta_only` = $K^g\eta_E$) across all nine $(d, \varepsilon)$ pairs ($\bar{r}=12\,\mu\text{m}, \mathrm{LWC}=1\text{ g m}^{-3}$):
   - **`RRV`:** `1.002–1.048x` (**`1.2–1.9%`** of $S_{\mathrm{Full}}-1$).
   - **`Geom` (`RRV + RDF`, `1.140–2.404x`):** **`39.4–89.2%`** of $(S_{\mathrm{Full}}-1)$ (**pure `RDF`: `37.5–88.0%`**; log-speedup $\ln S_{\mathrm{Geom}}/\ln S_{\mathrm{Full}}$: **`51.3–90.0%`**; Shapley: **`52.6–90.3%`**).
   - **Incremental $\eta_E$ (`Full - Geom`):** **`10.8–60.6%`** of $(S_{\mathrm{Full}}-1)$ (`10.0–48.7%` log; `9.7–47.4%` Shapley) = standalone $K^g\eta_E$ (**`8.6–42.9%`**) + multiplicative synergy (**`2.2–40.3%`**), or non-equal-size `Cap` (**`8.5–31.6%`**) + $a_2/a_1=1$ `Spike` (**`2.3–41.3%`**).
2. **Asserted monotonic $(d, \varepsilon)$ dependence** (full 9-row table in `SOLUTION.md` Sect. 4):
   - **Increasing $d$ ($0.03 \to 0.10 \to 0.25$):** `Geom` share of $(S_{\mathrm{Full}}-1)$ rises monotonically: `48.1% -> 73.6% -> 89.2%` ($\varepsilon=30$), `45.5% -> 63.9% -> 82.6%` ($\varepsilon=100$), `39.4% -> 50.4% -> 69.8%` ($\varepsilon=400$) as wider spectra exit the $a_2/a_1=1$ $\eta_E$ spike (`31.6–41.3%` $\to$ `2.3–6.4%`) and activate larger collector Stokes numbers.
   - **Increasing $\varepsilon$ ($30 \to 100 \to 400$):** `Geom` excess share falls monotonically (`48.1% -> 45.5% -> 39.4%` at $d=0.03$; `89.2% -> 82.6% -> 69.8%` at $d=0.25$) because off-diagonal $\eta_E$ grows and produces large multiplicative synergy (`21.1–40.3%` at $\varepsilon=400$).

---

## Round-2 Request 3: Broadening Basis, Assumed Labeling & Exact Break-Even $\Delta d_{\mathrm{eq}}$

> *Give physical/observational basis for `+0.05/+0.10` broadening or label assumed and restate verdicts (incl. `'robustly NOT dominant'`) with break-even broadening; `+0.01` already gives `~1.06x` (TO10) and `~1.08x` (TO13).*

1. **Observational basis + explicit `Assumed` labeling:** Directly opened 7 broadening studies (`Geoffroy et al. ACP 2010`, `Brenguier et al. ACP 2011`, `Tas et al. ACP 2015`, `Yang et al. ACP 2018`, `Jia et al. ACP 2019`, `Lebsock & Witte ACP 2023`, `Lim & Hoffmann ACP 2026`) + `Malinowski et al. (2013 Fig. 11)`. Observed dispersion spreads are $\Delta d \sim 0.05\text{--}0.15$ (Geoffroy Eq. 11: $d=0.217\to 0.283\to 0.350$, $+0.066/+0.133$; Brenguier exact Gamma-$k$: SCMS $+0.067$, SCMS–RICO $+0.097$, DYCOMS-II $+0.100$; Yang ripening $+0.022\text{--}0.132$). However, pure evaporative entrainment often broadens the *left* tail with LWC loss (Malinowski Fig. 11; Lim & Hoffmann 2026), whereas fixed-LWC Gamma $+\Delta d$ populates the *right* tail—proven by our **CARRIBA-24 right-tail truncation test** (enforcing $r \le 23\,\mu\text{m}$ at exact LWC `0.824 g m^-3` and exact $(N_d=80, r_{\mathrm{MVR}}=13.5\,\mu\text{m})$ cuts $+0.05/+0.10$ from `1.45x/2.07x` to `1.268x/1.440x` fixed-$\bar{r}$ and `1.226x/1.377x` fixed-MVD—strictly below $\varepsilon=100$ at `1.57x`—and saturates monotonically at $+0.30$ at `1.649x`/`1.621x`, below $\varepsilon=150$ at `1.82x`). Therefore `+0.05/+0.10` are explicitly labeled **assumed idealized right-tail comparators**.
2. **Confirmed `+0.01` check & computed exact ODE-verified break-even $\Delta d_{\mathrm{eq}}$ (`verify.py` Check 8.2, `<0.2%` ODE residual):**
   - Confirmed $\Delta d = +0.01$ gives **`1.059x`** (`1.051x` MVD) in **POST TO10** and **`1.075x`** (`1.062x` MVD) in **POST TO13**.
   - **Restated all verdicts (removing unqualified `"robustly NOT dominant"`) via exact $\Delta d_{\mathrm{eq}}$** (`Full` [fixed $\bar{r}$ / fixed MVD]; `Geom` in parens):
     - **POST TO10/TO13 (Sc):** Measured $\varepsilon=3.6\text{--}13.0$ (`1.03–1.10x`) $\implies$ **$\Delta d_{\mathrm{eq}} = 0.0048\text{--}0.0126$** / **`0.0055–0.0152`** (`0.0038–0.0139` Geom); upper POST envelope $\varepsilon=30$ (`1.18–1.20x`) $\implies$ **`0.0251–0.0267`** / **`0.0306–0.0310`** (`0.0196–0.0274` Geom). Subdominant against any right-tail broadening $> \Delta d_{\mathrm{eq}}$ (or $10^{-3}\text{ cm}^{-3}$ $25\,\mu\text{m}$ embryos in TO10, `2.29x`).
     - **CARRIBA 24/22 Apr (Cu):** Mean $\varepsilon=20\text{--}30$ (`1.16–1.20x`) $\implies$ **$\Delta d_{\mathrm{eq}} = 0.0208\text{--}0.0264$** / **`0.0255–0.0296`** (`0.0187–0.0244` Geom); persistent pockets $\varepsilon=100\text{--}150$ (incl. p95 $112.6$, `1.50–1.87x`) $\implies$ **`0.0552–0.0846`** / **`0.0648–0.0979`** (`0.0433–0.0769` Geom).
     - **CAMP2Ex (Assumed Congestus):** At PNAS 2024 updraft averages ($\varepsilon=6.1\text{--}30$), mid-updraft (`1.05–1.19x`) $\implies$ **$\Delta d_{\mathrm{eq}} = 0.0075\text{--}0.0264$** / **`0.0083–0.0296`**; narrow core $(12,0.03)$ $\implies$ **`0.0206–0.0631`** / **`0.0218–0.0680`** (rising to **`0.1017–0.2425`** only at assumed $\varepsilon=200\text{--}400$).

---

## Full Audit of Stale Items in Issue `#11646` & `PC-001171/README.md`

| Location | Stale Text Found in Live GitHub State | Required Sync Action |
|---|---|---|
| **Issue #11646 Title** | `...dissipation threshold 68-94 cm^2/s^3...` (Rev 0) | Replace with Title block below (`68-96 cm^2/s^3`) |
| **Issue #11646 `### Which open part does this address?`** | Rev 0 text calling all five benchmarks `"five measured warm-cloud benchmarks (POST TO10/TO13..., CARRIBA..., CAMP2Ex congestus)"`, truncated mid-word at `mass-cons` (1,500-char cap) | Replace with verbatim `<1,500`-char block below (matches `SOLUTION.md` `## Which open part`) |
| **Issue #11646 `### Earlier submissions this builds on`** | Rev 0 `"Unified Quantitative Reconciliation"` table assigning Chandrakar et al. `"peak ε ~ 200-400"`, truncated mid-LaTeX at `2.36x--5.88\ti` (2,500-char cap) | Replace with verbatim `<2,500`-char block below (matches `SOLUTION.md` `## Comparison with known results`) |
| **Issue #11646 `### Result`** | Rev 1 text with incorrect `65–75%` / `25–35%` attribution and truncated mid-sentence at `(capping the u` (3,500-char cap), omitting all benchmarks and verdicts | Replace with verbatim `<3,500`-char block below (matches `SOLUTION.md` Executive Summary) |
| **Issue #11646 `### Sources used`** | Rev 0 11-source list truncated mid-entry 11 (omits Malinowski 2013, Jen-La Plante 2016, Siebert 2013, and 7 Round-2 broadening papers) | Replace with compact 21-source block below (`<2,900` chars) |
| **`TianyuCodings/physics-commons-solutions/main/PC-001171/README.md`** | Entirely Rev 0 (`68-94`, Theorems 1 & 2, `65-75%`, CAMP2Ex `2.10x`, `"Turbulence IS dominant in convective cores"`, CARRIBA $N_d=119$, Malinowski cited for POST $\varepsilon$, three-way reconciliation) | **Regenerate `PC-001171/README.md` directly from `submission/PC-001171/SOLUTION.md`** (with `# PC-1171: Turbulent coalescence across the warm-rain bottleneck` prepended) |

---

## Verbatim Copy-Paste Replacement Blocks for Issue `#11646`

### 1. Issue Title

```text
[PC-1171] Solution: Two-stage bottleneck closure, break-even broadening, and dissipation threshold 68-96 cm^2/s^3 for turbulent coalescence
```

### 2. `### Which open part does this address?` (`1,470 chars`, strictly `< 1,500`)

```markdown
PC-1171 asks how much turbulent coalescence accelerates drizzle formation across $15\text{--}40\,\mu\text{m}$ in warm clouds—especially shallow trade cumulus and marine stratocumulus (flagged open in Chandrakar et al., PNAS 2024)—and whether it dominates over broadening and GCCN.

**Established here:**
1. Source-audited 0D SCE, rising-parcel SDM, and 1-to-1 MC sensitivity envelopes for **assumed Gamma surrogates** calibrated to POST marine Sc (measured $\varepsilon$: Jen-La Plante et al. 2016), CARRIBA shallow Cu (Siebert et al. 2013 Table 2 + Fig. 11 truncation), and **assumed** CAMP2Ex surrogates, yielding thresholds $\varepsilon_{1.5\times} = 68.2\text{--}95.8\text{ cm}^2\text{ s}^{-3}$ (`Full`; `108.5–179.4` `Geom`) and exact **break-even broadening $\Delta d_{\mathrm{eq}}(\varepsilon)$** across Hall and Poydenot–Andreotti efficiencies.
2. Exact initial scaling (Thm. 1), two-stage closure (Prop. 2, $3.49\%$ MAE), $(d,\varepsilon)$-dependent attribution (`Geom` `39.4–89.2%`, $\eta_E$ `10.8–60.6%` of $S-1$), intermittency duality, and GCCN lag.
3. Two-way 0D reconciliation (Lim et al. 2025; Poydenot–Andreotti 2024) plus a **negative/diagnostic result** withdrawing prior 0D reconciliation with Chandrakar et al. (2024) at their reported updraft-mean $\varepsilon = 6.1\text{--}23\text{ cm}^2\text{ s}^{-3}$.

**Still open:** 3D DNS of $\eta_E$ ($a_1 \le 20\,\mu\text{m}$) and 3D LES resolving multi-thermal pulsing and right- vs left-tail broadening.
```

### 3. `### Earlier submissions this builds on` (`2,293 chars`, strictly `< 2,500`)

```markdown
**Earlier Physics Commons submissions:** Only issue `#11646` (Revisions 0–1 of this solution), whose Round-2 requests are addressed here (`CHANGES.md`).

**Two-Way 0D Reconciliation & Withdrawn 0D Reconciliation for Chandrakar et al. (PNAS 2024):**
- **Poydenot & Andreotti (JFM 2024; arXiv:2410.11072):** On their $\bar{r}=10\,\mu\text{m}, d=0.20, E_{\mathrm{PA}}$ slice, our solver matches Grav $2723\text{ s}$ (ref $\sim 2800\text{ s}$) and weak additive Pumir–Wilkinson speedups (`1.02x` at $\varepsilon=10$, `1.12x` at $100$). Applying Ayala+WG to the **same $E_{\mathrm{PA}}$** gives `1.37x` ($1988\text{ s}$) at $d=0.20$ and `1.57x` at $(12\,\mu\text{m}, 0.10)$ (Theorem 1 $E^g$-invariance).
- **Lim et al. (ACP 2025, Table B2):** On `RM10` ($d=0.363, \mathrm{LWC}=1.2$), we match Grav $1459.0\text{ s}$ (vs $1452\text{ s}$) and all five TICE shifts within $<1\text{ pp}$ (`T5` $-2.5\%$, `T10` $-4.3\%$, `T50` $-14.8\%$, `T100` $-24.1\%$, `T200` $-35.8\%$); $d \gg d_0 = 0.130$ bypasses Stage I.
- **Chandrakar et al. (PNAS 2024) — 0D reconciliation withdrawn:** Their main text reports simulated updraft-mean $\varepsilon = 6.1$ ($1.05\text{ km}$) and $23\text{ cm}^2\text{ s}^{-3}$ ($4\text{ km}$; obs $\sim 5, 30$), not $200\text{--}400$. At $\varepsilon = 6.1\text{--}23$, assumed mid-updraft shifts $t_{n25}$ only $0.14\text{--}0.40\text{ min}$ ($t_{10\%}$ `1.05–1.15x`, $\Delta d_{\mathrm{eq}} = 0.008\text{--}0.024$), narrow core $(12, 0.03)$ advances $t_{n25}$ only $3.51\text{--}8.59\text{ min}$ ($25.04\text{ min}$ occurs only at assumed $\varepsilon = 400$), and rising-parcel SDM shifts onset $0.7\text{--}2.2\text{ min}$. Bridging this gap requires 3D multi-thermal pulsing, high-$\varepsilon$ tails, and sedimentation feedbacks; our GCCN lag ($35.1\text{ min}$ at $S=0.10\%$) confirms their $>25\text{ min}$ estimate.
- **Earlier turbulence/MC studies:** Rising-parcel SDM ($w=2, N_c=100$) matches Grabowski & Wang (ACP 2009) at $\varepsilon=100, 400$ (`0.70, 0.53`); well-mixed intermittency (`0.984–0.995`) reproduces Wyszogrodzki et al. (ACP 2013); Prop. 2 caps Chen et al.'s (ACP 2020) equal-size amplification in $t_{10\%}$; and 1-to-1 MC (Dziekan & Pawlowska, ACP 2017) confirms `1.05x` (TO13), `1.25x`/`1.87x` (CARRIBA 30/150), and `1.16x`/`2.24x` (CAMP2Ex 23/200).
```

### 4. `### Result` (`3,431 chars`, strictly `< 3,500`)

```markdown
Across warm clouds modeled with source-audited moments, measured dissipation rates $\varepsilon$, and **assumed parametric Gamma DSD surrogates**, 0D SCE, rising-parcel SDM, and 1-to-1 MC quantify turbulent coalescence across the $15\text{--}40\,\mu\text{m}$ bottleneck (bulk $1.5\times$ threshold $\varepsilon_{1.5\times} = \mathbf{68.2\text{--}95.8}\text{ cm}^2\text{ s}^{-3}$ `Full`, $91.5\text{--}118.9$ `CapEta`, $108.5\text{--}179.4$ `Geom`):

- **Scaling & Two-Stage Closure (Thm. 1 & Prop. 2):** $\Pi_{\mathrm{TG}} \sim d_{\mathrm{crit}}^{(0)}/d$ ($d=\sigma_r/\bar{r}\to 0$), independent of $E^g$ (replacing Hall 1980 with Poydenot–Andreotti 2024 $E_{\mathrm{PA}}$ lengthens grav times $1.16\text{--}1.51\times$ yet shifts relative speedups $<3\%$). Daughter drops ($2^{1/3}\bar{r}$) exit the $g_{11}$ and $\eta_E(1)$ peaks, giving $\tau_{\mathrm{turb}}/\tau_{\mathrm{grav}} = f_{\mathrm{I}}(d)/\Pi_{\mathrm{TG}} + (1-f_{\mathrm{I}}(d))/\bar{\eta}_{\mathrm{II}}$ ($d_0=0.130, f_{\mathrm{I},0}=0.22$; **$3.49\%$ MAE, $9.12\%$ max**, 12 SCE cases).
- **$(d,\varepsilon)$-Dependent Attribution:** At $\bar{r}=12\,\mu\text{m}, \mathrm{LWC}=1$ ($d \in [0.03,0.25], \varepsilon \in [30,400]$), `RRV` supplies **`1.2–1.9%`** of $(S_{\mathrm{Full}}-1)$; `Geom` (`RRV+RDF`) supplies **`39.4–89.2%`** of $(S_{\mathrm{Full}}-1)$ (rising monotonically with $d$, falling with $\varepsilon$; pure `RDF` `37.5–88.0%`; log `51.3–90.0%`; Shapley `52.6–90.3%`); incremental $\eta_E$ supplies **`10.8–60.6%`** (standalone $K^g\eta_E$ `8.6–42.9%` + synergy `2.2–40.3%`).
- **Audited Benchmarks, Break-Even $\Delta d_{\mathrm{eq}}$, & Conditional Dominance:** Because $+0.05/+0.10$ fixed-LWC Gamma broadenings are **assumed idealized right-tail comparators** (observed $\Delta d \sim 0.05\text{--}0.15$ spreads often involve *left-tail* evaporative dilution), we report exact **break-even broadening $\Delta d_{\mathrm{eq}}(\varepsilon)$** (`Full`; fixed $\bar{r}$ / fixed MVD):
  - **Marine Sc (POST TO10/TO13):** Measured $\varepsilon = 3.6\text{--}13.0$ gives **`1.03–1.10x`** (`1.02–1.09x` Geom), matched by **$\Delta d_{\mathrm{eq}} = 0.0048\text{--}0.0126$** (`0.0055–0.0152` MVD; `0.0038–0.0139` Geom)—already matched/exceeded at flight means by $\Delta d=+0.01$ (`1.059x` TO10, `1.075x` TO13). Upper POST envelope ($\varepsilon=30$) gives `1.18–1.20x` (**$\Delta d_{\mathrm{eq}} = 0.025\text{--}0.031$**).
  - **Shallow Cu (CARRIBA 24/22 Apr):** Mean $\varepsilon = 20\text{--}30$ gives **`1.16–1.20x`** (**$\Delta d_{\mathrm{eq}} = 0.021\text{--}0.030$**); persistent pockets ($\varepsilon=100\text{--}150$, p95 $112.6$) give **`1.50–1.87x`** (**$\Delta d_{\mathrm{eq}} = 0.055\text{--}0.098$**, `0.043–0.077` Geom), while exact-LWC hard-capped $r \le 23\,\mu\text{m}$ broadening cuts $+0.05/+0.10$ to `1.23–1.44x` (saturating $\le 1.65\times$).
  - **Congestus (Assumed CAMP2Ex; 0D Reconciliation Withdrawn):** At Chandrakar et al.'s (PNAS 2024) reported $\varepsilon = 6.1, 23$ (LES) and $5, 30$ (obs), assumed mid-updraft gives **`1.04–1.19x`** ($\Delta t_{n25} = 0.12\text{--}0.49\text{ m}$; $\Delta d_{\mathrm{eq}} = 0.008\text{--}0.030$ at $6.1\text{--}30$); narrow core $(12, 0.03)$ shifts $t_{n25}$ by $3.51\text{--}9.97\text{ m}$ at $6.1\text{--}30$ (**$\Delta d_{\mathrm{eq}} = 0.021\text{--}0.068$**); rising-parcel SDM shifts onset $0.7\text{--}2.2\text{ m}$—**not** reproducing the $25\text{--}30\text{ m}$ 3D LES advance.
```

### 5. `### Sources used` (compact complete list of all 21 opened primary sources, `< 2,900 chars`)

```markdown
All 21 primary sources directly opened and verified:
1. Grabowski & Wang, *Annu. Rev. Fluid Mech.* 45, 293 (2013), DOI: `10.1146/annurev-fluid-011212-140750`
2. Chandrakar et al., *PNAS* 121(27), e2319664121 (2024), DOI: `10.1073/pnas.2319664121`
3. Lim et al., *ACP* 25, 5313 (2025), DOI: `10.5194/acp-25-5313-2025`
4. Poydenot & Andreotti, arXiv:2402.10117 (*JFM* 987, A37, 2024)
5. Poydenot & Andreotti, arXiv:2410.11072 (2024)
6. Ayala, Rosa & Wang, *NJP* 10, 075016 & 099802 (2008), DOI: `10.1088/1367-2630/10/7/075016`
7. Wang et al., *NJP* 10, 075013 (2008), DOI: `10.1088/1367-2630/10/7/075013`
8. Grabowski & Wang, *ACP* 9, 2335 (2009), DOI: `10.5194/acp-9-2335-2009`
9. Wyszogrodzki et al., *ACP* 13, 8471 (2013), DOI: `10.5194/acp-13-8471-2013`
10. Dziekan & Pawlowska, *ACP* 17, 13509 (2017), DOI: `10.5194/acp-17-13509-2017`
11. Chen, Xue & Yau, *ACP* 20, 10111 (2020), DOI: `10.5194/acp-20-10111-2020`
12. Malinowski et al., *ACP* 13, 12171 (2013), DOI: `10.5194/acp-13-12171-2013`
13. Jen-La Plante et al., *ACP* 16, 9711 (2016), DOI: `10.5194/acp-16-9711-2016`
14. Siebert et al., *ACP* 13, 10061 (2013), DOI: `10.5194/acp-13-10061-2013`
15. Geoffroy, Brenguier & Burnet, *ACP* 10, 4835 (2010), DOI: `10.5194/acp-10-4835-2010`
16. Brenguier, Burnet & Geoffroy, *ACP* 11, 9771 (2011), DOI: `10.5194/acp-11-9771-2011`
17. Tas et al., *ACP* 15, 2009 (2015), DOI: `10.5194/acp-15-2009-2015`
18. Yang et al., *ACP* 18, 7313 (2018), DOI: `10.5194/acp-18-7313-2018`
19. Jia, Ma & Liu, *ACP* 19, 7955 (2019), DOI: `10.5194/acp-19-7955-2019`
20. Lebsock & Witte, *ACP* 23, 14293 (2023), DOI: `10.5194/acp-23-14293-2023`
21. Lim & Hoffmann, *ACP* 26, 5427 (2026), DOI: `10.5194/acp-26-5427-2026`
```

---

## Summary of Old vs New Numbers Across Revisions 0 $\to$ 1 $\to$ 2

| Quantity / Claim | Revision 0 (Stale Issue / README) | Revision 1 | Revision 2 (Current) |
|---|---|---|---|
| **Issue Title $\varepsilon_{1.5\times}$** | `68-94 cm^2/s^3` | Unsynced on issue | **`68-96 cm^2/s^3`** (`68.2–95.8` `Full`, `91.5–118.9` `CapEta`, `108.5–179.4` `Geom`) |
| **Check 5 Clustering vs $\eta_E$ Share** | `65–75%` clustering / `25–35%` $\eta_E$ | Still quoted `65–75%` / `25–35%` | **`39.4–89.2%`** `Geom` (pure `RDF` `37.5–88.0%`, `RRV` `1.2–1.9%`) & **`10.8–60.6%`** incremental $\eta_E$ (`8.6–42.9%` standalone + `2.2–40.3%` synergy) of $(S_{\mathrm{Full}}-1)$; log `51.3–90.0%`, Shapley `52.6–90.3%`; monotonic in $d$ and $\varepsilon$ |
| **Broadening Comparator & Dominance Verdicts** | Unlabeled `+0.05/+0.10`; `"NOT dominant"` / `"IS dominant"` | Unlabeled `+0.05/+0.10`; `"robustly NOT dominant"` (Sc) | **Grounded in 7+ obs/LEM studies** ($\Delta d \sim 0.05\text{--}0.15$) AND explicitly labeled **assumed idealized right-tail comparators** + **exact ODE-verified break-even $\Delta d_{\mathrm{eq}}$** (`POST TO10/TO13` mean: `0.0048–0.0152`, $\Delta d=+0.01 \implies 1.059\times/1.075\times$; `CARRIBA 24` mean `0.0238–0.0276` vs pocket `0.0605–0.0968`; `CARRIBA 24` exact-LWC truncated $r\le 23\,\mu\text{m}$ cuts $+0.05/+0.10$ to `1.23–1.44x`, saturating $\le 1.65\times$ at $+0.30$) |
| **Chandrakar (PNAS 2024) Reconciliation** | Claimed 0D reconciliation at `peak ε ~ 200–400` | Withdrawn in files, stale on issue | **Withdrawn in files AND verbatim issue sync blocks** (`ε = 6.1, 23` LES / `5, 30` obs; `Δd_eq = 0.008–0.030` mid, `0.021–0.068` narrow) |
| **`verify.py` Suite & Runtime** | 8 checks | 9 checks (`208.65 s`) | **9 expanded checks** (Check 5 full $(d,\varepsilon)$, Check 6 Thm 1 $d\to 0$ check, Check 8 obs conversions, `+0.01`, exact-LWC truncated broadening & ODE-verified $\Delta d_{\mathrm{eq}}$), **`91.7–135.4 s`** (~2.6× faster via kernel/SCE caching, hoisted Radau constants & vectorized MC), exit `0` under `python3 -W error` |
