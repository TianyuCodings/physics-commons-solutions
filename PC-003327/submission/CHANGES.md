# Revision Summary for PC-003327 (Issue #11911)

This document details how each of the three reviewer revision requests on Issue `#11911` has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Cu Signal Wipeout and Frozen Volume Fraction

**Reviewer request:**
> *Please address Cu signal wipeout and frozen volume fraction: your own threshold (about 26 milli-Bohr magnetons) is below the moments you derive for LSCO p=0.122 and p=0.148 (86 and 53), so relaxation rates of the surviving Cu signal cannot by themselves exclude such regions; either show signal-intensity or frozen-fraction data versus temperature for the compared Bi2201 and YBCO samples and fields (the no-wipeout observation in arXiv:2108.08150, Fig. 4(c), is for p=0.114 at 14.5 T), or withdraw the large exclusion factors that rest on strong-moment references (including Eu-LSCO unless you show the same test for it).*

**Changes made (`SOLUTION.md`: `## Result` items 1–2, `## Derivation` Sec. 2A, Sec. 2B, Table 3A, Table 3B; `verify.py`: Secs. 5–7):**
1. **Calibrated Eu-LSCO $p=0.21$ and field-dependent Cu wipeout thresholds:**
   - Using `2411.01907` Figs. 5 and 9 ($29\text{ T}$, $6\text{ K}$, $1/T_1 = 10.0\text{ s}^{-1}$, $E_0 = 69\text{ K}$, $\Delta E_0/E_0 = 0.30$), we derived Eu-LSCO $p = 0.21$'s moment $m_{ab} = 49.1\,[43.3, 56.7]\text{ m}\mu_B$ (single-$\tau_c$ lower bound $\ge 26.1\text{ m}\mu_B$), confirming that Eu-LSCO $p = 0.21$ is also a **strong-moment reference above the Cu wipeout threshold**, just like LSCO $p = 0.122$ ($85.5\text{ m}\mu_B$) and LSCO $p = 0.148$ ($53.3\text{ m}\mu_B$).
   - Computed field-dependent 99% / 90% / 50% Redfield Cu wipeout thresholds ($t_r = 15\,\mu\text{s}$, $R = 0.5$): at $28.5\text{ T}$, $m_{\rm wipe,99\%} = 20.8\text{ m}\mu_B$ (cons.) / $15.0\text{ m}\mu_B$ (nom.); at $30\text{ T}$, $21.3/15.4\text{ m}\mu_B$; at $43\text{ T}$, $25.5/18.4\text{ m}\mu_B$; at $45\text{ T}$, $26.1/18.8\text{ m}\mu_B$.
   - Added a **model-independent Eq. (6) $\to$ Redfield echo survival test** (`SOLUTION.md` Sec. 2B table; `verify.py` Sec. 6) showing that at $28.5\text{ T}$, LSCO $p = 0.122$ (0.0% survival), LSCO $p = 0.148$ ($0.0\text{–}1.8\%$ survival), and Eu-LSCO $p = 0.21$ ($0.0\text{–}4.7\%$ survival) fall in **Regime I (strong wipeout)**, whereas LSCO $p = 0.171$ ($89\text{–}97\%$ survival, no wipeout), the $4.2\text{–}4.9\text{ K}$ shoulder of LSCO $p = 0.155$ ($84\text{–}95\%$ cons. survival), and Eu-LSCO $p = 0.24$ ($69\text{–}90\%$ cons. survival) fall in **Regime II (sub-wipeout)**.
2. **Completed direct wipeout / frozen-fraction literature audit for every compared sample:**
   - **La-Bi2201 ($p = 0.184, 0.198$ at $28.5\text{ T}$; $p = 0.162$ at $28.5\text{–}43\text{ T}$):** Confirmed explicitly that **no $I(T)\cdot T$ wipeout plot and no high-field $\mu$SR frozen-fraction measurement are published** for these dopings and fields (`2108.08150` Fig. 4c is solely for CDW-ordered $p = 0.114$ at $14.5\text{ T}$, and `1008.4277` Fig. 4a is solely for $x = 0.75, 0.80, 0.90$).
   - **Withdrew all unconditional strong-moment exclusion factors in La-Bi2201:** Removed the previous $1{,}746\times\text{–}4{,}017\times$ (fast-limit up to $48{,}599\times$) exclusions of Bi2201 ($p = 0.162, 0.184, 0.198$) against LSCO $p = 0.122$, LSCO $p = 0.148$, and Eu-LSCO $p = 0.21$ from `## Result` and Table 3A. Explicitly stated that surviving-Cu $1/T_1$ in Bi2201 bounds only the non-wiped volume fraction and sub-wipeout Regime II references (with the caveat that stretched $\beta < 1$ La-214 distributions constrain median/bulk dynamics rather than hypothetical two-phase strong-moment puddles).
   - **YBCO ($p = 0.108$ at $28.5\text{ T}$; $p = 0.12$ at $33.5\text{ T}$):** Cited and inspected the **direct $^{27}\mathrm{Al}$-calibrated, $T_2$- and $1/T$-corrected $^{63}\mathrm{Cu}(2)$ signal-intensity plot** in Wu et al. (`1109.2011` Fig. 3g and SI Sec. I), which directly rules out Cu signal wipeout from $1.5\text{ K}$ to $60\text{–}100\text{ K}$ within $\pm 15\%$ error bars. Thus full-volume exclusions against both Regime I and Regime II are retained **only** for these YBCO samples (and strictly labelled as CDW-bearing comparisons per Request 3).

---

## Request 2: Matching Temperatures and Full $T$-Dependence of Cu $1/T_1(T)$

**Reviewer request:**
> *Please compare rates at matching temperatures or restate the exclusion as conditional: Eq. (6) requires the same correlation-time distribution, yet several of the large factors divide La rates at 6 to 17 K by Cu rates at 1.5 to 2 K, and your conservative static linewidth bound (108.5 milli-Bohr magnetons) does not exclude any of the LSCO moments you quote, so the argument needs the temperature dependence of the Cu data over the range where freezing would occur.*

**Changes made (`SOLUTION.md`: `## Result` items 1–2, `## Derivation` Sec. 2, Table 3A, Table 3B, Sec. 4; `verify.py`: Secs. 7–9):**
1. **Eliminated all temperature-mismatched rate ratios and restated every Eq. (6) bound as explicitly conditional:**
   - Vector-extracted the complete low-$T$ ($1.3\text{–}24\text{ K}$) $^{63}\mathrm{Cu}$ $1/(T_1 T)$ datasets directly from Zheng et al. (`cond-mat/0502117` Figs. 1–2 for Bi2201 $p = 0.184, 0.198, 0.162$) and Wu et al. (`1109.2011` Fig. S15 for YBCO $p = 0.108, 0.12$). This also corrected the previous submission's eyeballed values (e.g., Bi2201 $p = 0.198$ has its lowest plotted point at $T = 4.9\text{ K}$ with $1/T_1 = 44.8\text{ s}^{-1}$, not $2\text{ K}$; Bi2201 $p = 0.162$ at $43\text{ T}$ has plotted points at $3.1\text{ K}$ [$14.0\text{ s}^{-1}$] and $15.1\text{ K}$ [$81.8\text{ s}^{-1}$], not $2\text{ K}$; YBCO $p = 0.108$ was measured at $28.5\text{ T}$ with $1/T_1(1.4\text{ K}) = 8.0\text{ s}^{-1}$, $1/T_1(6.8\text{ K}) = 38.4\text{ s}^{-1}$, $1/T_1(16.7\text{ K}) = 70.3\text{ s}^{-1}$, not $30\text{ T}$ / $9.0\text{ s}^{-1}$ at all $T$).
   - **Old vs. New headline exclusion factors (all new factors strictly at matching $T$ and explicitly conditional on matched $P(\tau_c)$ at $T$):**
     - *CDW-free Bi2201 $p = 0.184$ ($28.5\text{ T}$):*
       - vs. LSCO $p = 0.148$ ($7\text{ K}$) & Eu-LSCO $p = 0.21$ ($6\text{ K}$): **Old** $\ge 3{,}180\times$ / $\ge 2{,}435\times$ (divided $6\text{–}7\text{ K}$ La by $2\text{ K}$ Cu, above wipeout) $\to$ **New: WITHDRAWN unconditionally** (Regime I wipeout + no $I\cdot T$ data).
       - vs. LSCO $p = 0.171$ ($44.7\text{ T}$, sub-wipeout): **Old** $\ge 27.2\times$ ($1.5\text{ K}$ vs. $2\text{ K}$) $\to$ **New** $\ge 26.5\times$ at matched $T = 2.0\text{ K}$ ($\ge 21.8\times$ direct at $2.0\text{–}2.4\text{ K}$; stress $A_{\rm La}=0.25$: $\ge 10.1\text{–}12.3\times$).
       - vs. LSCO $p = 0.155$ ($28\text{ T}$): **Old** $\ge 141\times$ ($2.6\text{ K}$ vs. $2\text{ K}$) $\to$ **New** $\ge 122.4\times$ at matched $2.6\text{ K}$ peak (noting partial attenuation) and $\ge 19.9\times$ direct at matched $4.2\text{ K}$ sub-wipeout shoulder.
     - *CDW-free Bi2201 $p = 0.198$ ($28.5\text{ T}$):*
       - vs. LSCO $p = 0.148$: **Old** $\ge 4{,}017\times$ $\to$ **New: WITHDRAWN unconditionally**.
       - vs. LSCO $p = 0.171$: **Old** $\ge 34.3\times$ (assumed unplotted $2\text{ K}$ point & 50% mag) $\to$ **New** $\ge 5.6\times$ total ($\ge 11.2\times$ 50% mag est.) at matched $T = 4.5\text{–}4.9\text{ K}$.
     - *CDW-bearing YBCO $p = 0.108$ ($28.5\text{ T}$, verified no wipeout Fig. 3g):*
       - vs. LSCO $p = 0.122$ ($17\text{ K}$): **New** $\ge 1{,}783\times$ at matched $16.7\text{–}17\text{ K}$ ($1/T_1^{\rm Cu} = 70.3\text{ s}^{-1}$, $1/T_1^{\rm La} = 46.0\text{ s}^{-1}$).
       - vs. LSCO $p = 0.148$ ($7\text{ K}$): **Old** $\ge 3{,}826\times$ ($7\text{ K}$ La vs. $1.5\text{ K}$ Cu) $\to$ **New** $\ge 993.5\times$ at matched $6.8\text{–}7.0\text{ K}$ ($1/T_1^{\rm Cu} = 38.4\text{ s}^{-1}$).
       - vs. Eu-LSCO $p = 0.21$ ($6\text{ K}$): **Old** $\ge 2{,}930\times$ ($6\text{ K}$ La vs. $1.5\text{ K}$ Cu) $\to$ **New** $\ge 871.8\times$ at matched $6.0\text{ K}$ ($1/T_1^{\rm Cu} = 33.5\text{ s}^{-1}$).
       - vs. LSCO $p = 0.171$ ($1.5\text{ K}$): **Old** $\ge 32.7\times$ (at wrong $30\text{ T}, 9.0\text{ s}^{-1}$) $\to$ **New** $\ge 41.0\times$ at matched $1.4\text{–}1.5\text{ K}$ ($28.5\text{ T}, 8.0\text{ s}^{-1}$).
2. **Acknowledged static linewidth limitation and added full $T$-dependent dynamic $m_{ab}(\tau_{\rm pk}; T)$ envelope (`SOLUTION.md` Sec. 4; `verify.py` Sec. 8):**
   - Explicitly stated that conservative static second-order Zeeman linewidth bounds ($108.5\text{ m}\mu_B$ in Bi2201 $p = 0.162$ at $30\text{ T}$; $207.1\text{–}212.5\text{ m}\mu_B$ in YBCO $p = 0.108$ at $28.5\text{–}30\text{ T}$) **do not exclude any derived LSCO/Eu-LSCO moment ($7.8\text{–}85.5\text{ m}\mu_B$)**.
   - Tabulated the full $T$-dependent dynamic ceiling $m_{ab}(\tau_{\rm pk}; T)$ across every measured temperature point in $T = 1.4\text{–}20.1\text{ K}$: $0.30\text{–}1.23\text{ m}\mu_B$ for CDW-free Bi2201 $p = 0.184$, $0.66\text{–}1.52\text{ m}\mu_B$ for CDW-free Bi2201 $p = 0.198$ (explicitly noting the unmeasured $T$ gaps $4.2\text{–}12.1\text{ K}$ and $<4.9\text{ K}$), and $0.28\text{–}0.92\text{ m}\mu_B$ across densely sampled $1.4\text{–}20.0\text{ K}$ in CDW-bearing YBCO $p = 0.108$.

---

## Request 3: Strict CDW-Free Condition and Removal of Unsupported YBCO Extrapolation

**Reviewer request:**
> *Please limit the CDW-free claim to samples that meet the problem's condition: your own table lists static CDW order for YBCO p=0.108 at 30 T and short-range CDW for Bi2201 p=0.162, both outside the CDW-free windows in your audit, so they should be removed from the CDW-free headline claim or clearly labelled as comparisons in samples with CDW order, and the extension to YBCO p of 0.09 and above from this single doping should be dropped.*

**Changes made (`SOLUTION.md`: `## Result`, `## Claim`, `## Which open part`, Tables 3A–3B, Sec. 5, `## Comparison with known results`; `verify.py`: Secs. 7, 9):**
1. **Strictly removed YBCO $p = 0.108$ and Bi2201 $p = 0.162$ from the CDW-free headline claim:**
   - Partitioned both the exclusion tables (Table 3A vs. Table 3B) and the harmonized $\mathcal{S}_0$ table (Sec. 5) into strictly separated **CDW-Free** vs. **Comparison Samples with CDW Order** categories.
   - YBCO $p = 0.108$ ($28.5\text{ T}$, static 3D CDW), YBCO $p = 0.12$ ($33.5\text{ T}$, static 3D CDW), and Bi2201 $p = 0.162$ ($28.5\text{–}43\text{ T}$, short-range RIXS CDW per `1610.01823`, `2405.08320`) appear **only** as explicitly labelled CDW-bearing comparisons.
2. **Dropped the unsupported extension to "YBCO $p \ge 0.09$":**
   - Removed all claims extending YBCO $p = 0.108$ to "YBCO $p \ge 0.09$".
   - Explicitly stated the actual 2026 YBCO phase diagram: CDW-free at $p = 0.052\text{–}0.08$ (where glassy IC SDW freezing *does* occur), static short-range CDW across $p = 0.088\text{–}0.165$ (`1404.1617`, `2506.00617`), and $H_{c2} > 100\text{ T}$ at $p = 0.184$ (`2506.00617`), meaning **no high-field ($B > H_{c2}$) strictly CDW-free YBCO pseudogap sample above $p = 0.08$ has yet been measured**.
3. **Tightened the La-Bi2201 CDW-free window:**
   - Narrowed the La-Bi2201 window from `0.184–0.213` to **$p = 0.184$ and $p = 0.198$** because re-entrant CDW2 in overdoped Pb-Bi2201 (`1705.06165`) is already observed at $p \approx 0.205$, and explicitly noted the remaining caveats (absence of direct RIXS scans at $p = 0.184, 0.198$ in La-Bi2201, coexisting dynamic charge fluctuations in `2108.08150` Fig. 8c, and surface STM checkerboard modulations up to $p \approx 0.21$).
4. **Updated harmonized $\mathcal{S}_0$ and Korringa numbers to vector-exact values:**
   - Bi2201 $p = 0.184$ ($1.8\text{ K}$, $1/(T_1 T) = 5.17\text{ s}^{-1}\text{K}^{-1}$): $\mathcal{S}_0 = 57.8\text{–}111.1$ (previously $67.0\text{–}129.0$ from $6.0$).
   - Bi2201 $p = 0.198$ ($4.9\text{ K}$, $1/(T_1 T) = 9.22\text{ s}^{-1}\text{K}^{-1}$): $\mathcal{S}_0 = 103.0\text{–}198.2$ tot / $51.5\text{–}99.1$ mag (previously $53.1\text{–}102.1$ from $4.75$).
   - YBCO $p = 0.108$ ($28.5\text{ T}$, $1/(T_1 T) = 5.73$ at $1.4\text{ K}$, $5.69$ at $6.8\text{ K}$): $\mathcal{S}_0 = 64.0\text{–}123.2$ / $63.6\text{–}122.3$ (previously $50.3\text{–}96.7$ from $4.5$).
   - Bi2201 $p = 0.162$ Korringa ratio: $K(\alpha) = 7.06$ ($28.5\text{ T}, 1.6\text{ K}$ tot) and $7.50$ tot / $3.75$ mag ($43\text{ T}, 3.1\text{ K}$) (previously $8.00 / 4.00$ from $4.8$).
