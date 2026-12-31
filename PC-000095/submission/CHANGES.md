# Revision Round 2 Summary for PC-000095 (Issue #11853)

This revision addresses both reviewer requests from Revision Round 2 on issue `#11853` in full across `SOLUTION.md`, `verify.py`, and `README.md` (while preserving all Revision Round 1 corrections), and trims `## Result`, `## Which open part`, and `## Comparison with known results` cleanly below GitHub issue field truncation limits.

---

## Reviewer Request 1: Correct the Mirza Eq. (15) dimensional audit (`K = 4πB0²R`, units of inverse length) and remove/recompute the `2.94×10^25` factor

- **Root error corrected**: Directly inspected Mirza (2019, *MNRAS* 489, 3232 / `arXiv:1909.08083`) via both the PDF and the arXiv LaTeX e-print source (`mirza.tex`). Confirmed that Mirza's Eq. (15) is literally $K = 4\pi B_0^2 R$ (NOT $4\pi(B_0 R)^2$), which Mirza explicitly claims is dimensionless and *"dimensionally consistent"* with identifying $4\pi B_0^2$ as Anderson's $2\omega/c$.
- **Corrected dimensional argument**:
  - In **geometrized units ($G = c = 1$)** (used in Mirza's Eqs. 1–2), mass/energy have dimension $[L]$ and energy density has dimension $[L]^{-2}$, so magnetic field strength has dimension $[B_{\rm geom}] = [L]^{-1}$ ($B_{\rm geom} = \sqrt{G}\,B_{\rm cgs}/c^2 = 1.4372 \times 10^{-25}\text{ cm}^{-1} = 1.4372 \times 10^{-23}\text{ m}^{-1}$ for $B_0 = 0.5\text{ G}$).
  - Therefore $[4\pi B_{\rm geom}^2] = [L]^{-2} \neq [2\omega/c] = [L]^{-1}$, and **Mirza's Eq. (15), $K = 4\pi B_0^2 R$, has dimension $[L]^{-2}\cdot[L] = [L]^{-1}$ (inverse length), NOT dimensionless**—it cannot multiply $V_\infty(\cos\phi_i - \cos\phi_o)$ in Eq. (16) and changes numerically with the length unit:
    $$4\pi B_{\rm geom}^2 R_\oplus = 1.6556 \times 10^{-40}\text{ cm}^{-1} = 1.6556 \times 10^{-38}\text{ m}^{-1} = 1.6556 \times 10^{-35}\text{ km}^{-1}.$$
  - In **Gaussian cgs units**, $[4\pi B_0^2 R] = \text{erg}\,\text{cm}^{-2} = \text{g}\,\text{s}^{-2}$ (energy per unit area), evaluating to $2.0038 \times 10^9\text{ erg}\,\text{cm}^{-2}$.
  - Separately noted the genuine dimensionless Einstein-Maxwell GR magnetic curvature/backreaction scale $h_{\rm mag} \sim G u_B R_\oplus^2 / c^4 = \frac{1}{8\pi}(B_{\rm geom} R_\oplus)^2 = 3.3436 \times 10^{-34}$ (vs. Newtonian potential $GM_\oplus/(c^2 R_\oplus) = 6.9535 \times 10^{-10}$, and exterior dipole energy fraction $E_{B,\rm dip}/(M_\oplus c^2) = 4.0283 \times 10^{-24}$).
- **Removal of erroneous `4π(B·R)²` and `2.94×10^25` factor**: Completely removed $4\pi(B_{\rm geom} R_\oplus)^2 = 1.056 \times 10^{-31}$ as Eq. (15) and completely removed the $2.94 \times 10^{25}\times$ factor from `SOLUTION.md` (`## Result`, Sec. 1.3, `## Verification`, `## Comparison with known results`), `verify.py` (`[1E]`), and `README.md`.

| Quantity in Mirza Eq. (15) Audit | Previous (Revision 1) | Revised (Revision 2) |
|---|---|---|
| Audited Eq. (15) formula | $4\pi(B_{\rm geom} R_\oplus)^2$ (incorrectly squared $R_\oplus$) | **$K = 4\pi B_0^2 R$ (exact Eq. 15)** |
| Geometrized dimension of Eq. (15) | Claimed dimensionless (`[L]^0`) | **Inverse length (`[L]^-1`)** ($[4\pi B_0^2] = L^{-2} \neq [2\omega/c] = L^{-1}$) |
| Geometrized numerical evaluation ($0.5\text{ G}$) | $1.056 \times 10^{-31}$ (dimensionless) | **$1.6556 \times 10^{-40}\text{ cm}^{-1} = 1.6556 \times 10^{-38}\text{ m}^{-1} = 1.6556 \times 10^{-35}\text{ km}^{-1}$** (unit-dependent) |
| Gaussian cgs evaluation ($0.5\text{ G}$) | Not reported | **$2.0038 \times 10^9\text{ erg cm}^{-2}$ (`g s^-2`, energy/area)** |
| `2.94 × 10^25` ratio vs. $K = 3.1 \times 10^{-6}$ | Reported ($3.1\times 10^{-6} / 1.056\times 10^{-31}$) | **Removed** (cannot ratio inverse length against dimensionless $K$); separately report true dimensionless GR backreaction $G u_B R_\oplus^2/c^4 = 3.3436 \times 10^{-34}$ |

---

## Reviewer Request 2: Evaluate Mirza's model as published (with Table I's altitude reduction) and withdraw unreduced-variant attributions

- **Root error corrected**: Previously, Table 1.4 (`Mir19`) and `verify.py` (`[1F]`) evaluated an unreduced constant-$K = 3.1 \times 10^{-6}$ formula for all 15 flybys and attributed its post-2005 $\text{RMSE}(9) = 3.67\text{ mm/s}$, $\chi^2 = 12{,}129.0$, and Solar Orbiter $= -3.82\text{ mm/s}$ falsification to Mirza (2019), without applying the post-2005 reduction used in Mirza's Table I.
- **Evaluation of Mirza (2019) as published** (`SOLUTION.md` Sec. 1.3–1.4, `verify.py` `[1E]`–`[1F]`):
  1. **Verbatim reproduction of Mirza's 12-row Table I** (`[1E]`): Verified to $\le 0.011\text{ mm/s}$ across all 12 rows that Mirza's Table I uses constant $K = 3.1 \times 10^{-6}$ with actual $V_\infty$ for rows 1–6 (1990–2005), and a **blanket altitude-independent $K/10 = 3.1 \times 10^{-7}$** with fixed **$V_\infty = 10.0\text{ km/s}$** for rows 7–12 (2007–2013)—reproducing `Rosetta II: +0.1`, `EPOXI I: +0.12`, `EPOXI II: +1.6`, `Rosetta III: +0.12`, `EPOXI III: +1.7` (where Mirza also dropped the minus sign on $\cos(-63.88^\circ)-\cos(-8.04^\circ) = -0.5499$), and `Juno: +0.6 mm/s`. Even on Mirza's own 6 published post-2005 rows, verbatim Table I gives $\text{RMSE}(6) = \mathbf{0.99\text{ mm/s}}$, $\max|\text{err}| = \mathbf{1.70\text{ mm/s}}$, $\chi^2(6) = \mathbf{584.9}$ (at nominal $\sigma = 0.10\text{ mm/s}$).
  2. **Table 1.4 replaced with Mirza's published models (`Mir19 (Tab. I)` and `Mir19 (1/h cap)`)**:
     - `Mir19 (Tab. I)` extends Mirza's published Table I prescription ($K/10$, $V_\infty = 10\text{ km/s}$ post-2005, Horizons declinations) to all 15 flybys: `EPOXI II = +1.61`, `EPOXI III = -1.70` (sign-corrected), `Juno = +0.61`, `BepiColombo = -0.10`, `Solar Orbiter = -0.36`, `JUICE I = +0.02 mm/s`, yielding $\text{RMSE}(15) = 0.68\text{ mm/s}$, Post-2005 $\text{RMSE}(9) = \mathbf{0.84\text{ mm/s}}$, $\chi^2(9) = \mathbf{613.9}$ (and with actual $V_\infty$ instead of dummy $10\text{ km/s}$: $\text{RMSE}(15) = 0.37\text{ mm/s}$, Post-2005 $\text{RMSE}(9) = 0.42\text{ mm/s}$, $\max|\text{err}| = 0.64\text{ mm/s}$ [Juno], $\chi^2(9) = 130.0$, Solar Orbiter $= -0.38\text{ mm/s}$).
     - `Mir19 (1/h cap)` evaluates Mirza's stated physical $B_0^2 \propto 1/h$ text mechanism ($K(h) = 3.1 \times 10^{-6}\min(1, 1000\text{ km}/h_p)$ with actual $V_\infty$), exposing the internal contradiction with Table I: low-altitude Juno ($554.4\text{ km}$) and Solar Orbiter ($453.9\text{ km}$) receive no altitude suppression, yielding Juno $+6.37\text{ mm/s}$, Solar Orbiter $-3.82\text{ mm/s}$, $\text{RMSE}(9) = 2.49\text{ mm/s}$, $\chi^2(9) = 5551.6$ (uncapped $1000\text{ km}/h_p$: Juno $+11.48\text{ mm/s}$, Solar Orbiter $-8.42\text{ mm/s}$, $\text{RMSE}(9) = 4.75\text{ mm/s}$, $\chi^2(9) = 20{,}320.6$).
  3. **Withdrawn unreduced attributions**: Completely removed the unreduced constant-$K$ column from Table 1.4 and `verify.py`, and **withdrew** attributing $\text{RMSE}(9) = 3.67\text{ mm/s}$, $\chi^2 = 12{,}129.0$, and a $-3.82\text{ mm/s}$ Solar Orbiter falsification to Mirza's published Table I model (now explicitly stating Solar Orbiter gives $-0.36\text{ mm/s}$ under Mirza's Table I $K/10$ prescription and falsifies Mirza's *stated $1/h$ altitude law* at $-8.42$/$-3.82\text{ mm/s}$).

| Mirza (2019) Metric | Previous (unreduced constant $K$) | Revised: Published Table I (`Mir19-TabI`) | Revised: Stated $1/h$ Law (`Mir19-1/h cap` / `uncap`) |
|---|---|---|---|
| EPOXI II [mm/s] | `+5.57` | **`+1.61`** (Table I verbatim: `+1.6`) | `+0.13` / `+0.13` |
| EPOXI III [mm/s] | `-5.70` | **`-1.70`** (Table I verbatim: `+1.7`, sign error) | `-0.19` / `-0.19` |
| Juno [mm/s] | `+6.37` | **`+0.61`** (Table I verbatim: `+0.6`) | `+6.37` / `+11.48` |
| Solar Orbiter [mm/s] | `-3.82` (withdrawn as Table I attribution) | **`-0.36`** (`-0.38` with actual $V_\infty$) | **`-3.82` / `-8.42`** |
| Post-2005(9) RMSE [mm/s] | `3.67` (withdrawn) | **`0.84`** (`0.42` with actual $V_\infty$; Table I 6-flyby: `0.99`) | `2.49` / `4.75` |
| Post-2005(9) $\chi^2$ | `12,129.0` (withdrawn) | **`613.9`** (`130.0` with actual $V_\infty$; Table I 6-flyby: `584.9`) | `5,551.6` / `20,320.6` |

---

## Updated GitHub Issue & Repository Fields

The following clean, synchronized fields are formatted to fit strictly below all GitHub issue field limits (`Result` < 3,200 chars, `Which open part` < 1,500 chars, `Earlier submissions` < 2,400 chars) and match `SOLUTION.md` and `README.md` with zero stale claims:

### Title
`[PC-95] Partial result: GR conservation, Biswas (2024)/Mirza (2019)/SRP refutations, and untested albedo-outgassing screening hypothesis`

### Claim
`partial result`

### Which open part does this address?
PC-95 asks which physical perturbations or orbit-determination effects account for historical Earth flyby residuals (including NEAR and Rosetta I) while remaining compatible with null encounters.

The problem page lists two recent papers:
1. **Biswas (2024, `arXiv:2411.12053`, `[progress]`)** claimed to derive Anderson's formula in pure GR by diagonalizing the Lense-Thirring metric; neither its derivation nor its post-2005 performance had been formally audited.
2. **Hoffmann & Budnik (2026, `arXiv:2609.23482`, `[progress]`/`[restated as open]`)** identified albedo-triggered cold-face outgassing on Rosetta I (and explained Rosetta II/III nulls via volatile depletion and $>4\times$ weaker attitude-reconstructed `-X/-Z` illumination), but analyzed **only Rosetta**, leaving open whether published alternatives (`2411.12053`, `1909.08083`, Jouannic 2015 direct SRP, Acedo 2017) survive the 15-flyby catalog and whether outgassing is energetically feasible and screenable across NEAR, Galileo I, JUICE I, and close nulls (Juno, Solar Orbiter).

We address these open parts by: (a) mathematically and empirically auditing and refuting `2411.12053`, `1909.08083` (Eq. 15 and published Table I / $1/h$ law), Jouannic's direct-SRP claim, and empirical laws on all 15 flybys; and (b) formulating an explicit, falsifiable (untested out-of-sample) multi-mission outgassing screening hypothesis with NEAR/Galileo I thermodynamic budgets and disclosed proxy limits.

### Earlier submissions this builds on
None.
- **Prior Physics Commons submissions**: **0 independent prior submissions** (queries for `PC-95`/`PC-000095` return only `#11853`, this submission under revision).
- **Vs. Biswas (2024, `arXiv:2411.12053`, `[progress]`)**: Refuted via nonzero Frobenius twist ($|\omega| = 6.042\times 10^{-23}\text{ m}^{-1}$), the $4.17\times 10^6\times$ ($5.03\times 10^6\times$ real MoI) eigenvalue blunder in Eqs. (19)–(25) and Eq. (30) determinant error ($+1.579\times 10^{-24}$), five errors in Eqs. (45)–(60), exact Kerr $\Delta V_\infty = 0$ ($8.88\times 10^{-10}\text{ mm/s}$), and post-2005 failure ($\text{RMSE} = 2.82\text{ mm/s}$, $\chi^2 = 7145.3$, Juno $+7.04$, Solar Orbiter $-4.29\text{ mm/s}$).
- **Vs. Mirza (2019, `arXiv:1909.08083`) & empirical laws (`Anderson 2008`, `Acedo 2017`)**: We show Mirza Eq. (15) ($K = 4\pi B_0^2 R$) has units of inverse length ($1.656\times 10^{-40}\text{ cm}^{-1}$; true GR magnetic scale $G u_B R_\oplus^2/c^4 = 3.344\times 10^{-34}$), expose the contradiction between his $1/h$ text law and his Table I blanket $K/10$ reduction (Table I post-2005 $\text{RMSE}(6) = 0.99\text{ mm/s}$, $\chi^2 = 584.9$; extended $\text{RMSE}(9) = 0.84\text{ mm/s}$, $\chi^2 = 613.9$, Solar Orbiter $-0.36\text{ mm/s}$), and show Solar Orbiter falsifies Acedo ($+6.95$), Biswas ($-4.29$), Anderson ($-3.83$), Jouannic ($-1.15$), and Mirza's stated $1/h$ law ($-8.42$ uncapped / $-3.82\text{ mm/s}$ capped). EPOXI III's date is corrected to `2010-06-27`.
- **Vs. Jouannic et al. (2015)**: We overturn their direct-SRP claim by proving fixed-SOI $\Delta V_p^{\rm speed}$ suffers trajectory-invariant inflation of **$17.9\times$ (Galileo I)**, **$23.1\times$ (Galileo II)**, and **$45.5\times$ (NEAR)** from perigee-radius offsets.
- **Vs. Hoffmann & Budnik (2026, `arXiv:2609.23482`, `[progress]`/`[restated as open]`)**: Extending their Rosetta I outgassing study to all 15 Earth flybys + BepiColombo Venus-2, we derive $\mathcal{A}_{\rm sub} = 4.50\times 10^4$–$1.10\times 10^5$, report in-sample separation on all 10 first-pass flybys ($4/4$ vs $0/6$, Fisher $p = 1/210$), verify NEAR ($14.3$–$33.8\text{ g}$) and Galileo I ($8.3$–$19.5\text{ g}$) feasibility, document proxy limits (Rosetta III attitude; OSIRIS-REx/JUICE Earth-2 fluence), and state an explicit 3-condition rule (`C1&C2&C3`) predicting null for 5 unanalyzed flybys.

### Result
We establish two refutations and one narrowed, untested screening hypothesis for the Earth flyby anomaly (PC-95) across **15 characterized 1990–2024 Earth gravity assists** (plus BepiColombo Venus-2 and 5 unanalyzed flybys) using JPL Horizons ICRF states:

1. **Stationary-GR Conservation, Biswas (2024) & Mirza (2019) Audits, and 15-Flyby Benchmark**:
   - Killing energy conservation ($\mathcal{L}_{\partial_t} g=0$) enforces **$\Delta V_\infty\equiv 0$** in stationary asymptotically flat spacetimes (Kerr geodesic: $|\Delta V_\infty|=8.88\times 10^{-10}$ mm/s, $|\Delta Q/Q|=1.23\times 10^{-13}$; 1PN GE+GM on NEAR: $|\mathbf{v}\cdot\mathbf{a}_{\rm GM}|=1.31\times 10^{-29}$ km$^2$/s$^3$, asymptotic $\Delta V_\infty=0$).
   - **Biswas (2024, `2411.12053`)**: Nonzero Frobenius twist ($|\omega|=6.04\times 10^{-23}$ m$^{-1}$) forbids diagonalization; Eqs. (19)–(25) fabricate an $O(A)$ shift inflated **$4.17\times 10^6\times$** (solid) / **$5.03\times 10^6\times$** (real MoI), violating Eq. (30) by $+1.58\times 10^{-24}$; Eqs. (45)–(60) add five errors; Eq. (60) fails post-2005 ($\text{RMSE}=2.82$ mm/s, $\chi^2=7145.3$, Juno $+7.04$, Solar Orbiter $-4.29$ mm/s).
   - **Mirza (2019, `1909.08083`)**: Eq. (15), $K=4\pi B_0^2 R$, is dimensionally invalid—in geometrized units ($G=c=1$), $[B_0]=L^{-1}$ gives $[4\pi B_0^2]=L^{-2}\neq[2\omega/c]=L^{-1}$ and **$[K]=L^{-1}$ (inverse length)** ($1.656\times 10^{-40}$ cm$^{-1}$ at $0.5$ G; cgs $2.004\times 10^9$ erg cm$^{-2}$; true GR magnetic scale $G u_B R_\oplus^2/c^4=3.344\times 10^{-34}$). Table I uses a blanket $K/10=3.1\times 10^{-7}$ and $V_\infty=10$ km/s on all post-2005 rows (Juno $+0.6$, EPOXI II $+1.6$, EPOXI III $+1.7$ mm/s [sign error]; Table I post-2005 $\text{RMSE}(6)=0.99$, $\chi^2=584.9$; 9-flyby $\text{RMSE}(9)=0.84$ mm/s, $\chi^2=613.9$, Solar Orbiter $-0.36$ mm/s), contradicting his $1/h$ law (capped at $1000$ km: Juno $+6.37$, Solar Orbiter $-3.82$ mm/s, $\chi^2=5551.6$).
   - **Solar Orbiter (2021-11-27, $h_p=453.9$ km, $\Delta V_\infty=0$)** falsifies Acedo ($+6.95$), Biswas ($-4.29$), Anderson ($-3.83$), Jouannic ($-1.15$), and Mirza's $1/h$ law ($-8.42$/$-3.82$ mm/s). EPOXI III's date is corrected to **2010-06-27**.

2. **Jouannic et al. (2015) Direct-SRP Artifact**: Fixed-SOI speed differencing inflates true $\Delta\mathcal{E}/V_p$ via perigee offsets ($\delta r_p=-3.17$ to $-75.73$ m) by trajectory-invariant **$17.9\times$ (Galileo I)**, **$23.1\times$ (Galileo II)**, and **$45.5\times$ (NEAR)**, ruling out direct SRP.

3. **Untested Outgassing Screening Hypothesis**: Extending Hoffmann & Budnik (2026) via $32\times 64$ quadrature yields $\mathcal{A}_{\rm sub}=4.50\times 10^4$–$1.10\times 10^5$, in-sample separation on **10 first-pass flybys** ($4/4$ vs $0/6$, Fisher $p=1/210$; 5 repeats excluded), $\sim 10^6\times$ Juno/Solar Orbiter suppression, and feasible ice budgets for NEAR ($14.3$–$33.8$ g) and Galileo I ($8.3$–$19.5$ g). Proxy limits (Rosetta III attitude; OSIRIS-REx/JUICE Earth-2 fluence) motivate our 3-condition rule (`1st pass` $\land$ $E_{\rm alb}>50$ kJ/m$^2$ $\land$ $I_{\rm alb,peak}>50$ W/m$^2$), predicting null for 5 unanalyzed flybys pending out-of-sample tests.
