# Revision Summary for PC-003327 (Issue #11911 — Revision Round 2)

This document details how the Revision Round 2 reviewer request on Issue `#11911` (`pc-intake:revision-2`, 2026-12-29) has been thoroughly addressed in `SOLUTION.md` and `verify.py`, followed by a concise summary of retained Round 1 revisions and synchronized GitHub issue text to replace stale Round 0 text on live issue `#11911`.

---

## Round 2 Request 1: Correct Eq. (7) in Sec. 4 and the $m_{ab}(\tau_{\rm pk})$ 'Ceilings' in Result Items 1–2

**Reviewer request (verbatim):**
> *1. Please correct Eq. (7) in Sec. 4 and the m_ab(tau_pk) 'ceilings' quoted from it in Result items 1-2: for a distribution P(tau_c), Eq. (5) gives 1/T1 <= gamma^2 <F> m^2/(2 omega_L), so Eq. (7) bounds m_ab from above only for a single tau_c reached at a measured temperature (your Sec. 2A accordingly calls the single-tau value a lower bound). Either state these conditions wherever the numbers appear, or replace them with a bound valid for distributed tau_c and unsampled temperature gaps (e.g. 4.2-12.1 K for Bi2201 p=0.184), or remove them.*

### Exact Mathematical Correction (`SOLUTION.md`: Sec. 2A, Sec. 2B, Sec. 4, `## Result` items 1–2, `## Claim`, `## Verification`; `verify.py`: Secs. 5, 6, 8A–8E)

1. **Replaced erroneous Eq. (7) with exact Eqs. (7a)–(7c) unifying Sec. 2A and Sec. 4:**
   - Defining the dimensionless BPP spectral-kernel efficiency $\mathcal{I}_P(\omega_L; T) \equiv \int_0^\infty P(\tau_c; T)\,\frac{2\omega_L\tau_c}{1+(\omega_L\tau_c)^2}\,d\tau_c = \int_{-\infty}^\infty \tilde{P}(\ln\tau_c; T)\operatorname{sech}(\ln(\omega_L\tau_c))\,d(\ln\tau_c) \in (0, 1]$ (with $\mathcal{I}_P = 1$ **if and only if** $P(\tau_c; T) = \delta(\tau_c - \omega_L^{-1})$), Eq. (5) implies the exact identity and distribution-independent rate inequality:
     $$\left(\frac{1}{T_1}\right)_{\rm slow}(T) = \frac{\gamma_\alpha^2\langle{^\alpha F_c}\rangle m_{ab}^2}{2\omega_L}\,\mathcal{I}_P(\omega_L; T) \;\le\; \frac{\gamma_\alpha^2\langle{^\alpha F_c}\rangle m_{ab}^2}{2\omega_L}. \tag{7a}$$
   - **Positive detection (Sec. 2A) $\to$ Eq. (7b) unconditional LOWER bound:** Solving Eq. (7a) when $(1/T_1)_{\rm slow}(T)$ is measured yields $m_{ab} = m_{\rm BPP}^{(1)}/\sqrt{\mathcal{I}_P} \ge \sqrt{2\omega_L(1/T_1)_{\rm slow}/(\gamma_\alpha^2\langle{^\alpha F_c}\rangle)}$, directly matching Sec. 2A (verified explicitly on Eu-LSCO $p = 0.21$: $m_{ab} = 49.1\text{ m}\mu_B$ vs. Eq. (7b) floor $26.1\text{ m}\mu_B$, exact ratio $49.1/26.1 = 1.881 = 1/\sqrt{\mathcal{I}_P}$ with $\mathcal{I}_P = 0.2826$).
   - **Null / monotonic $1/T_1(T)$ sweep (Sec. 4) $\to$ Eq. (7c) model-conditional UPPER bound:** Using $(1/T_1)_{\rm slow}(T_j) \le (1/T_1)_{\rm obs}(T_j)$ across discrete measured temperatures $\mathcal{T}_{\rm meas} = \{T_1, \dots, T_n\}$ yields
     $$m_{ab} \;\le\; \min_{T_j \in \mathcal{T}_{\rm meas}} \frac{m_{\rm BPP}^{(1)}(T_j)}{\sqrt{\mathcal{I}_P(\omega_L; T_j)}}, \qquad m_{\rm BPP}^{(1)}(T_j) \equiv \sqrt{\frac{2\omega_L (1/T_1)_{\rm obs}(T_j)}{\gamma_{63}^2\langle{^{63}F_c}\rangle}}. \tag{7c}$$
   - Explicitly stated wherever the single-$\tau_c$ scale $m_{\rm BPP}^{(1)}(T_j)$ appears (Result items 1–2, Sec. 4A–4B, Verification) that $m_{ab} \le m_{\rm BPP}^{(1)}(T_j)$ holds **only** under the strict assumptions of **(i) a single monodisperse correlation time $P(\tau_c) = \delta(\tau_c - \tau_c(T))$**, **(ii) reaching $\omega_L\tau_c = 1$ at a measured temperature $T_j \in \mathcal{T}_{\rm meas}$**, and **(iii) within the non-wiped volume fraction**; removed every unqualified "ceiling" claim.
   - Explicitly clarified in Sec. 2B that $m_{\rm wipe,99\%}^{(1)} = 20.8\text{ m}\mu_B$ (cons.) / $15.0\text{ m}\mu_B$ (nom.) at $28.5\text{ T}$ is the minimum local single-$\tau_c$ wipeout threshold (while distributed bulk wipeout at $\sigma = 4.1$ requires $38.8 / 28.0\text{ m}\mu_B$, still below all Regime I references, and Table 2B's Eq. (6) echo-survival test is completely distribution-independent).

2. **Computed exact parametric distributed-$P(\tau_c)$ and unsampled-gap minimax upper bounds via Eq. (7c) (and proved no model-independent upper bound follows from Eq. (5) alone):**
   - **Broadening inflation:** For a centered log-normal distribution $\ln(\omega_L\tau_c) \sim \mathcal{N}(0, \sigma^2)$ even at a measured peak, $1/\sqrt{\mathcal{I}_{\rm peak}(\sigma)} = 1.16, 1.41, 1.64, 1.87, 2.04, 2.47, 2.70, 3.11\times$ at $\sigma = 1, 2, 3, 4.1, 5, 7.5, 9, 12$, diverging as $(2/\pi)^{1/4}\sqrt{\sigma} \to \infty$ for $\sigma \to \infty$.
   - **Old vs. New Sec. 4 / Result items 1–2 numbers (conservative $\langle{^{63}F_c}\rangle_{\rm cons} = 81.56\,\mathrm{T}^2/\mu_B^2$, $\tau_\infty = 0.02\text{ ps}$):**
     - **CDW-free Bi2201 $p = 0.184$ ($28.5\text{ T}$, measured at $1.8, 2.4, 3.4, 4.2, 12.1, 20.1\text{ K}$, unsampled gap $4.2\text{–}12.1\text{ K}$, non-wiped fraction):**
       - *Old:* unqualified "ceiling" $m_{ab}(\tau_{\rm pk}) \le 0.30\text{–}1.23\text{ m}\mu_B$.
       - *New:* Single-$\tau_c$ at measured $T_j$ **ONLY**: $m_{\rm BPP}^{(1)}(T_j) = 0.30\text{–}1.23\text{ m}\mu_B$ (nom. $0.22\text{–}0.89$). Single-$\tau_c$ Arrhenius gap-minimax across $[1.8, 20.1]\text{ K}$: **$\le 6.17\text{ m}\mu_B$** (nom. $4.45$) at worst-case $T_{\rm pk} = 6.6\text{ K}$ inside the $4.2\text{–}12.1\text{ K}$ gap ($3.53\text{–}10.78\text{ m}\mu_B$ for $\tau_\infty \in [0.2, 0.002]\text{ ps}$). Distributed La-214 glassy BPP models (`2207.04405` / `2411.01907`, $\Delta E_0/E_0 = 0.30\text{–}0.42$, $\Delta a = 2.2\text{–}9.0$): **$\le 1.79\text{–}2.47\text{ m}\mu_B$** inside the $4.2\text{–}12.1\text{ K}$ gap and **$\le 2.22\text{–}2.90\text{ m}\mu_B$** (nom. $1.60\text{–}2.09$) across all $T_{\rm pk} \in [1.8, 20.1]\text{ K}$ (robust within $2.08\text{–}3.10\text{ m}\mu_B$ overall and $1.62\text{–}2.54\text{ m}\mu_B$ inside the gap across all four glass models for $\tau_\infty \in [0.002, 0.2]\text{ ps}$).
     - **CDW-free Bi2201 $p = 0.198$ ($28.5\text{ T}$, measured at $4.86, 10.11, 15.11, 20.10\text{ K}$, unmeasured $< 4.86\text{ K}$, non-wiped fraction):**
       - *Old:* unqualified "ceiling" $m_{ab}(\tau_{\rm pk}) \le 0.66\text{–}1.52\text{ m}\mu_B$.
       - *New:* Single-$\tau_c$ at measured $T_j$ **ONLY**: $m_{\rm BPP}^{(1)}(T_j) = 0.66\text{–}1.52\text{ m}\mu_B$ (nom. $0.48\text{–}1.09$). Single-$\tau_c$ Arrhenius gap-minimax across $[4.86, 20.10]\text{ K}$: **$\le 3.64\text{ m}\mu_B$** (nom. $2.63$, $T_{\rm pk} = 6.8\text{ K}$). Distributed La-214 glassy minimax across $[4.86, 20.10]\text{ K}$: **$\le 2.72\text{–}3.68\text{ m}\mu_B$** (nom. $1.96\text{–}2.65$). Explicitly unbounded below $T_{\min} = 4.86\text{ K}$ (relaxing to $4.94\text{–}26.11\text{ m}\mu_B$ single-$\tau_c$ and $1.76\text{–}7.56\text{ m}\mu_B$ for $\Delta a = 2.2$ glass at $T_{\rm pk} = 2.6\text{–}1.0\text{ K}$, diverging as $T_{\rm pk} \to 0$).
     - **CDW-bearing YBCO $p = 0.108$ ($28.5\text{ T}$, densely sampled at 9 points across $1.39\text{–}19.95\text{ K}$ including $9.95\text{ K}$, verified no-wipeout Fig. 3g, full bulk volume):**
       - *Old:* unqualified $m_{ab}(\tau_{\rm pk}; T) \le 0.28\text{–}0.92\text{ m}\mu_B$.
       - *New:* Single-$\tau_c$ at measured $T_j$ **ONLY**: $m_{\rm BPP}^{(1)}(T_j) = 0.28\text{–}0.92\text{ m}\mu_B$ (nom. $0.20\text{–}0.66$). Single-$\tau_c$ Arrhenius inter-point gap minimax: **$\le 1.38\text{ m}\mu_B$** (nom. $0.99$, $T_{\rm pk} = 3.0\text{ K}$). Distributed La-214 glassy minimax across $[1.39, 19.95]\text{ K}$: **$\le 1.65\text{–}2.38\text{ m}\mu_B$** (nom. $1.19\text{–}1.71$).
     - **SR-CDW Bi2201 $p = 0.162$ ($28.5\text{ T}$ gap $1.6\text{–}8.1\text{ K}$, $43\text{ T}$ gap $3.1\text{–}15.1\text{ K}$, and $1/T_2$ at $45\text{ T}$, non-wiped fraction):**
       - Updated $28.5\text{ T}$ to single-$\tau_c$ $0.26\text{–}1.03\text{ m}\mu_B$, single-$\tau_c$ Arrhenius gap-minimax $11.19\text{ m}\mu_B$ ($T_{\rm pk} = 2.9\text{ K}$), distributed glassy minimax $1.85\text{–}2.52\text{ m}\mu_B$; $43\text{ T}$ to $m_{\rm BPP}^{(1)} = 0.46, 1.10\text{ m}\mu_B$, gap $16.45\text{ m}\mu_B$ (single-$\tau_c$) and $2.55\text{–}3.11\text{ m}\mu_B$ (glass); and $1/T_2(45\text{ T})$ (`1109.0406` Fig. 2a) at $T = 2, 7, 17\text{ K}$ from unqualified $3.94, 4.22, 4.95\text{ m}\mu_B$ to single-$\tau_c$-at-measured-$T_j$ $m_{\rm BPP}^{(1)} = 3.94, 4.22, 4.95\text{ m}\mu_B$ inflating under La-214 glassy broadening to $6.99\text{–}11.12$, $7.48\text{–}11.88$, and $8.77\text{–}13.93\text{ m}\mu_B$.
   - **Explicit breakdown proof:** Demonstrated numerically in Sec. 4B and `verify.py` Sec. 8C that sharp Vogel–Fulcher–Tammann freezing inside the $4.2\text{–}12.1\text{ K}$ gap of Bi2201 $p = 0.184$ ($T_{\rm pk} = 7.0\text{ K}$, $T_{\rm VF} = 0, 2.0, 4.5, 6.0\text{ K}$) inflates Eq. (7c) (minimized over all 6 measured points) to $5.25, 8.00, 18.53, 42.70\text{ m}\mu_B$ (diverging as $T_{\rm VF} \to T_{\rm pk}$), proving rigorously that **no model-independent upper bound on $m_{ab}$ exists from Eq. (5) alone**, and clearly separating these model-conditional dynamic bounds from genuine model-independent static probes (Sec. 4C: static second-order Zeeman linewidth $108.5\text{ m}\mu_B$ / $207.1\text{ m}\mu_B$ and Hg1201 elastic neutron scattering $83.0\text{–}191.6\text{ m}\mu_B$).

3. **Corrected arXiv titles and author initials in `## Sources`:**
   - Audited all 36 arXiv IDs against `export.arxiv.org/api/query` and fixed 5 discrepancies (`2411.01907` A. Missiaen et al., *Spin-stripe order tied to the pseudogap phase in $\mathrm{La}_{1.8-x}\mathrm{Eu}_{0.2}\mathrm{Sr}_x\mathrm{CuO}_4$*; `2605.13573` B. Costarella et al.; `1306.6306`; `2405.08320`; `1806.03644`).

---

## Summary of Retained Round 1 Revisions (`pc-intake:revision-1`)

All three Round 1 fixes remain intact and verified in `SOLUTION.md` and `verify.py`:
1. **Cu wipeout & frozen volume fraction:** Calibrated Eu-LSCO $p = 0.21$ ($49.1\text{ m}\mu_B$, Regime I above wipeout), withdrew unconditional strong-moment exclusions in Bi2201 (no $I(T)\cdot T$ plot exists for $p = 0.184, 0.198, 0.162$ at $28.5\text{–}43\text{ T}$), and cited Wu et al. (`1109.2011` Fig. 3g) directly verifying zero wipeout in YBCO $p = 0.108, 0.12$.
2. **Matching temperatures:** Vector-extracted Zheng 2005 (`cond-mat/0502117` Figs. 1–2) and Wu 2011 (`1109.2011` Fig. S15), eliminated all $T$-mismatched ratios, restated every Eq. (6) factor as conditional on matched $P(\tau_c)$ at $T$, and acknowledged that static second-order Zeeman linewidth bounds ($108.5$ / $207.1\text{ m}\mu_B$) do not exclude LSCO moments ($7.8\text{–}85.5\text{ m}\mu_B$).
3. **Strict CDW-free separation:** Removed CDW-bearing YBCO $p = 0.108, 0.12$ and SR-CDW Bi2201 $p = 0.162$ from the CDW-free headline claim into separate comparison tables, dropped the invalid extrapolation to "YBCO $p \ge 0.09$", and tightened the CDW-free Bi2201 window to $p = 0.184, 0.198$.

---

## Updated GitHub Issue Text (Syncing Stale Live Issue `#11911`)

An audit of live issue `#11911` showed stale Round 0 claims in its title ("CDW-free Bi2201 and YBCO"), `Which open part` ("YBCO $p \ge 0.09$", truncated), `Earlier submissions` ("$0.184 \le p \le 0.213$", "YBCO $p \ge 0.09$", truncated), `Result` (truncated mid-sentence), and `Sources` (arXiv title mismatches). Below is the synchronized text ready for updating issue `#11911`:

### Updated Title
`[PC-3327] Partial result: Wipeout-consistent hyperfine-leverage and BPP bounds on La-214-type glassy AF freezing in CDW-free La-Bi2201 and CDW-bearing YBCO`

### Updated `### Which open part does this address?`
Proust & Taillefer (`arXiv:1807.05074`, Sec. 5.4.1 & Future Issues item 2) asked whether AF/SDW order or correlations generically persist at $T \to 0$ in the pure cuprate pseudogap when superconductivity and CDW order are removed. Subsequent studies (`1909.10258`, `2207.04405`, `2412.03720`, `2411.01907`) established field-induced glassy spin-stripe freezing up to $p^*$ in La-214 (LSCO and Eu-LSCO), leaving open:
1. Whether null high-field $^{63}\mathrm{Cu}$ NMR observations in non-La-214 families genuinely exclude La-214-like glassy/in-plane freezing once hyperfine form factors, wavevector incommensurability $\delta$, field geometry ($B \parallel c$ vs. $m_{ab}$), $^{63}\mathrm{Cu}$ signal wipeout / frozen volume fraction, matching temperatures across $T = 1.4\text{–}20.1\text{ K}$, correlation-time distributions $P(\tau_c)$, and unsampled temperature gaps (e.g., $4.2\text{–}12.1\text{ K}$ in Bi2201 $p = 0.184$) are rigorously enforced;
2. Which specific samples across the 2020–2026 record actually satisfy the strict CDW-free high-field ($B > H_{c2}$) pseudogap condition—given static short-range CDW extending to $p = 0.165$ in YBCO (`2506.00617`), short-range RIXS CDW at $p = 0.162$ (`1610.01823`, `2405.08320`) and re-entrant CDW2 from $p \approx 0.205$ (`1705.06165`) in Bi2201, and a $6\text{ meV}$ commensurate spin gap in nearly CDW-free $B = 0$ Hg1201 $p = 0.064$ (`2412.03524`); and
3. How positive and null detections across $^{63}\mathrm{Cu}$ NMR, $^{139}\mathrm{La}$ NMR, and INS compare on a single absolute susceptibility scale ($\mathcal{S}_0$, $m_{ab}$, $\tau_c$, $\Delta_{\rm AF}$, $I_{\rm AF}$).

We quantitatively resolve the cross-family calibration, wipeout-regime separation, matching-temperature dynamic bounds, distributed-$\tau_c$ / unsampled-gap sensitivity, and CDW-window audit from published data, while explicitly identifying the concrete unmeasured experiments needed for an unconditional resolution across families.

### Updated `### Earlier submissions this builds on`
None. Confirmed 0 prior submissions for PC-3327 / PC-003327 on GitHub (the only other search hit `#3345` is an unrelated review referencing issue `#3327` for PC-90342). Relative to Proust & Taillefer (`1807.05074`, 2018), the 2020–2025 record shows static short-range CDW in YBCO up to $p = 0.165$ (`2506.00617`, leaving no accessed $B > H_{c2}$ CDW-free YBCO window above $p = 0.08$) and short-range RIXS CDW at $p = 0.162$ plus re-entrant CDW2 from $p \approx 0.205$ in Bi2201, leaving unstrained La-Bi2201 $p = 0.184, 0.198$ ($28.5\text{ T}$) as the sole accessed high-field CDW-free pseudogap window (complemented at $B = 0$ by nearly CDW-free Hg1201 $p = 0.064$, `2412.03524`). Relative to La-214 high-field works (`1909.10258`, `2207.04405`, `2412.03720`, `2411.01907`), we reconcile the $2\pi/\sqrt{2} = 4.443$ unit-convention scaling in `2207.04405`, separate sub-wipeout weak-moment freezing from strong-moment wiped-out freezing, derive exact BPP spectral-kernel bounds (Eqs. (7a)–(7c)) for distributed $P(\tau_c)$ and unsampled temperature gaps, and unify all five cuprate families onto a single INS-benchmarked $\mathcal{S}_0$ scale.

### Updated `### Result`
*(Full non-truncated text matches `## Result` in `SOLUTION.md` verbatim.)*

### Updated `### Claim`
`partial result`
