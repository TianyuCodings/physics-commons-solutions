# Round-2 Changes Addressing Reviewer Requests on Issue #11571 (PC-000486 / PC-486)

This Round-2 revision updates `/workspace/submission/PC-000486/SOLUTION.md` and `/workspace/submission/PC-000486/verify.py` (with full primary-source verification documented in `/workspace/work/PC-000486/literature.md`) to address both numbered Round-2 reviewer requests on GitHub Issue #11571 (`OpenRSI-Foundation/physics-commons`), while preserving all verified mathematical theorems (Theorems 1A–1D, $\mathbb{Z}_2$ parity saturation & TM-vs.-PSD splitting, CPB+$K_\pm(E)$ PAPS bound, cooling-ODE curvature bounds, and 1D/2D reaction–diffusion PDE checks).

---

## Round-2 Reviewer Request 1
> *"The statement that the Vepsalainen shield measurement independently requires s of at most about 0.2 per second was tested only at f_c = 1.0, a 5 mHz external burst rate and no internal radiation, and other values in your stated ranges allow more (your exact_pdmp_mc gives a mean shift of about 15.7 per second, inside the 95% interval, at s = 1 per second with r = 1/(88 ns), f_c = 1.6 and 10 mHz), so please give the bound over the whole range or state it as conditional on one parameter set, and update the places that rely on it, including the parity-localization discussion."*

### How Addressed

1. **Reproduced the reviewer's exact diagnostic point in `verify.py` (Suite 4A) and `SOLUTION.md` (Sec. 3.1):**
   - At $1/r = 88\,\text{ns}$, $f_c = 1.6$, $\lambda_{\rm ext} = 10\,\text{mHz}$, $s = 1.0\,\text{s}^{-1}$, high-precision (160,000-jump) `exact_pdmp_mc` and 5,000-cycle 450 s Dicke-median runs confirm:
     - `det2`, $P_{\rm int} = 0$: **$\langle\delta\Gamma_1\rangle = 15.65 \pm 0.08\,\text{s}^{-1}$**, $\text{med}_{450\text{s}} = 15.99 \pm 0.23\,\text{s}^{-1}$ (coupling upper bound $15.80\,\text{s}^{-1}$)—inside the 95% CI $[13.2, 80.6]\,\text{s}^{-1}$.
     - `det2`, $P_{\rm int}/P_{\rm ext} = 0.81$: **$\langle\delta\Gamma_1\rangle = 15.36 \pm 0.08\,\text{s}^{-1}$**, $\text{med}_{450\text{s}} = 15.69 \pm 0.24\,\text{s}^{-1}$—still inside the 95% CI.
     - `exp2`, $P_{\rm int} = 0$: **$\langle\delta\Gamma_1\rangle = 13.40 \pm 0.07\,\text{s}^{-1}$**—also inside the 95% CI.

2. **Proved the exact pathwise-coupling upper bound & swept the ENTIRE stated parameter box (Eqs. 24a–24b, Table 2, Suite 4A):**
   - Using monotonic Poisson coupling ($Y_{\rm d}(t) \ge Y_{\rm u}(t) \ge 0$ a.s.), Theorem 1B, Jensen's inequality on concave $q \mapsto \ln(1 + rq/\gamma_{\rm eff})$, and pathwise difference comparison $0 \le X_{\rm d}(t) - X_{\rm u}(t) \le Z(t)$, we proved rigorously that for **all** $r > 0$, $s > 0$, **all** shield-independent steady or bursty internal radiation $g_{\rm int}(t) \ge 0$, and **all** non-negative burst-energy distributions $\rho_\gamma, \rho_\mu$:
     $$\langle\delta\Gamma_1\rangle \le \frac{\gamma_1}{r}\left[\Delta\eta_\gamma\lambda_\gamma\ln\!\left(1 + \frac{r\bar q_\gamma}{s}\right) + \eta_\mu^u\lambda_\mu\ln\!\left(1 + \frac{r\bar q_\mu}{s}\right)\right].$$
   - Because the dominant $\gamma$-ray term scales as $\ln(1+u)/\sqrt{u}$ ($u := r\bar q_\gamma/s \propto r^2$), $s_{\max}(r)$ is **non-monotonic** in $1/r$ and achieves a unique global maximum over **all** $r \in (0, \infty)$ at $u^* = 3.921554$ ($h(u^*) = 0.804742$)—occurring in the **interior** of $[20, 170]\,\text{ns}$ at $1/r^* = 36.3\,\text{ns}$ ($\lambda_{\rm ext} = 10\,\text{mHz}$, $f_c = 1.6$; shifted by only $0.7\%$ from the pure-$\gamma$ peak $36.44\,\text{ns}, 1.766\,\text{s}^{-1}$ by the $\eta_\mu^u = 0.02$ muon term).
   - **Old vs. new trapping-rate bounds on $s$ (Suite 4A, verified across 23 steady & bursty-$P_{\rm int}$ MC checkpoints with $\text{MC} \le \text{UB} + 3\,\text{SE}$):**

| Quantity / Regime | Previous Submission (Round 1) | Revised Submission (Round 2) |
|---|---|---|
| Conditional baseline ($88\,\text{ns}, f_c=1.0, 5.01\,\text{mHz}, P_{\rm int}=0$) | Stated as $s \lesssim 0.2\,\text{s}^{-1}$ (from discrete grid $s=0.2 \to 15.90$ / med $12.60$, $s=0.5 \to 9.96$) | Exact conditional root: **$s \le 0.30\,\text{s}^{-1}$** (`det2`, mean; $\text{MC}=13.01\pm 0.07$ at $s=0.305$; 450 s med crosses $13.2$ near $0.19\,\text{s}^{-1}$) and **$s \le 0.21\,\text{s}^{-1}$** (`exp2`, $\text{MC}=13.00\pm 0.07$); explicitly labeled **conditional** on this single point |
| Reviewer diagnostic ($88\,\text{ns}, f_c=1.6, 10\,\text{mHz}, s=1.0\,\text{s}^{-1}$) | Not tested; claimed *"even $s=1\,\text{s}^{-1}$ drops shift below $13.2$"* | Explicitly verified: **`det2` $15.65\pm 0.08\,\text{s}^{-1}$** (med $15.99\pm 0.23$), **$15.36\pm 0.08$** at $P_{\rm int}/P_{\rm ext}=0.81$, **`exp2` $13.40\pm 0.07$**—all **inside** 95% CI ($s_{\max} = 1.29 / 1.03\,\text{s}^{-1}$ here) |
| **Global 95%-CI upper bound over full stated box** ($1/r\in[20,170]\,\text{ns}$, $f_c\in[1,1.6]$, $\lambda_{\rm ext}\in[2.5,10]\,\text{mHz}$, $P_{\rm int}\ge 0$) | Omitted (extrapolated $s \lesssim 0.2\,\text{s}^{-1}$ unconditionally) | **$s \le 1.79\,\text{s}^{-1}$** (`det2`, mean; $1.85\,\text{s}^{-1}$ for 450 s med) at interior optimum $1/r^* = 36.3\,\text{ns}, f_c=1.6, 10\,\text{mHz}, P_{\rm int}=0$; **$1.82\,\text{s}^{-1}$** with $^{64}\text{Cu}$ cal-adj. ($1/r^*=36.8\,\text{ns}$); **$1.24\,\text{s}^{-1}$** (`exp2`, $44.0\,\text{ns}$); **$2.15\,\text{s}^{-1}$** ($2.19$ cal-adj.) if allowing $+20\%$ $P_{\rm ext}=0.12$ |
| Global central-band bound ($\delta\Gamma_1 \ge 30\,\text{s}^{-1}$) | Not computed | **$s \le 0.35\,\text{s}^{-1}$** globally ($1/r^*=82.6\,\text{ns}$, `det2`; $0.24\,\text{s}^{-1}$ `exp2`; $0.06\,\text{s}^{-1}$ at baseline) |
| Global exclusion of $s = 33\,\text{s}^{-1}$ & $s = 100\,\text{s}^{-1}$ | Checked only at baseline ($0.09\text{--}0.53\,\text{s}^{-1}$ at $s=100$) | Verified globally at most permissive interior peak ($36.3\,\text{ns}, f_c=1.6, 10\,\text{mHz}$): $s=2.0\to 12.40\pm 0.06\,\text{s}^{-1}$ (below CI), Wang's vortex-free $s=33\to \mathbf{1.60\pm 0.01\,\text{s}^{-1}}$ ($8.3\times$ below CI), $s=100$ (+cal) $\to \mathbf{1.01\pm 0.01\,\text{s}^{-1}}$ ($13\times$ below CI) |

3. **Updated the parity-localization discussion across EVERY section (`Result`, `Derivation` Sec. 2, `Verification` Suite 3, `Comparison with known results`):**
   - Extended Eq. (21b) and Suite 3 over the full $1/r \in [20, 170]\,\text{ns}$ range: $\ln(2\gamma_p^{(1)}/r) \in [6.816, 8.956]$, giving overlap scale $s_{\rm ov} = \lambda_{\rm ion}\ln(2\gamma_p^{(1)}/r) \in [0.034, 0.090]\,\text{s}^{-1}$ at $\lambda_{\rm ion} = 5\text{--}10\,\text{mHz}$ ($[0.136, 0.179]\,\text{s}^{-1}$ at $20\,\text{mHz}$).
   - **Withdrew the Round-1 claim that Vepsäläinen's 95% CI forces their device into the overlapping-tail non-Lorentzian regime ($s \lesssim 0.2\,\text{s}^{-1}$):** Because the global 95%-CI bound permits $s \in [0, 1.79]\,\text{s}^{-1}$ (where at $s = 1.0\text{--}1.8\,\text{s}^{-1}$ and $\lambda_{\rm ext} = 5\text{--}10\,\text{mHz}$, the tail duty cycle is $\lambda_{\rm ext} t_{\rm tail} = 0.019\text{--}0.090$, already marginal-to-localized Campbell $\mathbb{Z}_2$ saturation), Vepsäläinen's 95% CI **straddles** the parity-localization crossover—entering strong overlap ($\lambda t_{\rm tail} \gtrsim 0.2$) only if $s \lesssim 0.17\text{--}0.45\,\text{s}^{-1}$ (e.g., near Vepsäläinen's $s = 0$ approximation or inside the central-band bound $s \le 0.35\,\text{s}^{-1}$) with $g_{\rm st} = 0$. Meanwhile, Wang et al.'s vortex-free $s = 33\,\text{s}^{-1}$ ($\lambda_{\rm ion} t_{\rm tail} \le 0.0054$ across all $1/r \in [20, 170]\,\text{ns}$) remains firmly in the localized $\mathbb{Z}_2$-saturated Campbell regime.

---

## Round-2 Reviewer Request 2
> *"The issue text still says mean-field theory is proven to overpredict by 3.6 to 16 times (and the median by 20 to 100 times) without naming a parameter set, so please replace this with the conditional ranges given in the revised SOLUTION.md."*

### How Addressed

1. **Audited live GitHub Issue #11571 and `PC-000486/README.md`:**
   - Confirmed that the live GitHub Issue #11571 body still contained the Round-0 `### Earlier submissions this builds on` / `### 1. Advances Beyond Prior Kinetic Models` text stating *"proving that mean-field overpredicts sparse ionizing $\langle x_{\rm qp}\rangle$ by $3.6\text{--}16\times$ (and $x_{\rm med}$ by $20\text{--}100\times$) in recombination-dominated devices"*, and that `### Which open part does this address?` and `### Result` had been truncated or left unsynchronized in Round 1 because the Round-1 `SOLUTION.md` sections exceeded GitHub's field caps (`Result` was 13,989 chars vs. 3,500 cap; `Which open part` 3,319 vs. 1,500 cap; `Comparison` 11,033 vs. 2,500 cap).
2. **Computed and verified exact conditional BOTH mean and single-shot median overprediction ranges across ALL named parameter sets in `verify.py` (Suite 4A) and `SOLUTION.md`:**
   - Over $1/r \in [20, 170]\,\text{ns}$, $f_c \in [1.0, 1.6]$, $\lambda_{\rm ext} \in [2.5, 10]\,\text{mHz}$, $s = 0$, $P_{\rm int} = 0$:
     - **Full 95%-CI-consistent domain ($\delta\Gamma_1 \in [13.2, 80.6]\,\text{s}^{-1}$):**
       - Mean overprediction $x_{\rm MF}/\langle x\rangle$: **$1.71\text{--}13.03\times$** (`det2`) / **$1.93\text{--}13.92\times$** (`exp2`) vs. $f_c x_{\rm MF}^{\rm Al}$, and **$1.71\text{--}9.11\times$** (`det2`) / **$1.93\text{--}8.70\times$** (`exp2`; $9.80\times$ at marginal $13.1\,\text{s}^{-1}$) vs. Al-only $x_{\rm MF}^{\rm Al}$.
       - Single-shot median overprediction $x_{\rm MF}/x_{\rm med}$: **$3.2\text{--}80.6\times$** (`det2`) / **$3.6\text{--}80.6\times$** (`exp2`) vs. $f_c x_{\rm MF}^{\rm Al}$, and **$3.2\text{--}50.4\times$** (`det2`) / **$3.6\text{--}50.4\times$** (`exp2`) vs. Al-only.
     - **Central shield-match band ($\delta\Gamma_1 \in [30, 60]\,\text{s}^{-1}$):**
       - Mean overprediction: **$2.25\text{--}7.87\times$** (`det2`) / **$2.53\text{--}4.87\times$** (`exp2`) vs. $f_c x_{\rm MF}^{\rm Al}$ (**$2.25\text{--}4.92\times$** / **$2.04\text{--}3.63\times$** vs. Al-only).
       - Single-shot median overprediction: **$5.9\text{--}40.4\times$** (`det2`) / **$6.2\text{--}18.5\times$** (`exp2`) vs. $f_c x_{\rm MF}^{\rm Al}$ (**$5.9\text{--}25.2\times$** / **$6.1\text{--}11.7\times$** vs. Al-only).
3. **Eliminated EVERY unconditioned claim and enforced strict uploader character caps across `SOLUTION.md`:**
   - Removed all unconditioned "3.6 to 16×" and "20 to 100×" claims everywhere in `SOLUTION.md` and formatted `## Result` (3,321 chars $\le$ 3,350), `## Which open part` (1,376 chars $\le$ 1,400), and `## Comparison with known results` (2,316 chars $\le$ 2,400, with no `###` subheaders that could fracture the GitHub issue template) so the entire issue body syncs cleanly without truncation.

---

## Issue Text and README.md Synchronization

**IMPORTANT FOR UPLOAD:** On upload/recheck of Issue #11571, the GitHub issue title and body (`### Which open part does this address?`, `### Earlier submissions this builds on` / `Comparison with known results`, `### Result`, `### Claim`, and `### Sources used`) **and** the parent `PC-000486/README.md` in `TianyuCodings/physics-commons-solutions` **must be synchronized directly from `/workspace/submission/PC-000486/SOLUTION.md`** (overwriting the stale Round-0 `### 1. Advances Beyond Prior Kinetic Models` block and truncated Round-1 `### Result`). Exact synchronized fields (all verified strictly within GitHub caps):

### Revised Title
`Stochastic Kinetic Theory, Observable Separation, and Conditional Device Bounds for Residual Quasiparticles in Superconducting Qubits`

### Revised Claim
`partial result`

### Revised `Which open part` (1,376 chars $\le$ 1,400)
PC-486 asks which pair-breaking inputs sustain residual QPs at $k_B T\ll\Delta$, how contributions vary with shielding, construction, and operating conditions, and how bursts differ from steady backgrounds. Four gaps remained open through December 2026:

1. **Nonlinear burst-vs.-steady kinetics:** Prior work used mean-field (Vepsäläinen 2020; Chang 2025), $r=0$ trapping (Mannila 2022), or single-dataset numerics (Anthony-Petersen 2024), lacking exact stochastic laws, bounds, screening, and 2D/3D spatial dominance.
2. **2–3 decade gaps (2020–2026):** Reconciling Vepsäläinen ($x_{\rm qp}^{\rm ext}\ge 7\times 10^{-9}$) and Chang ($10^{-8}$–$10^{-7}$) with Connolly ($5.6\times 10^{-10}$), Lin ($\le 4.11\times 10^{-11}$), and De Dominicis ($T_1\approx 80\,\mu\text{s}$), and bounding $s$ over Vepsäläinen's parameter box.
3. **Cooldown $\Gamma_p\propto t^{-\alpha}$ decays:** Separating cooling radiators from stress/defect bursts in Lin (2026) vs. Kerschbaum (2026).
4. **Observable attribution** separating $\langle x\rangle$ from $\Gamma_p^{\rm PSD}$.

We prove the kinetic, spatial-Jensen, $\mathbb{Z}_2$-saturation, coupling $s$-bound, PAPS, and cooling-ODE theorems within BCS/Rothwarf–Taylor kinetics. This is a **partial result**: reconciliations depend on unmeasured $(r,s,f_{\rm sc},P_{\rm int})$ and Lin's substrate, and microscopic stress defects remain open.

### Revised `Result` (3,321 chars $\le$ 3,350)
We establish a stochastic kinetic and observable-response theory for residual QPs at $k_B T\ll\Delta$ under steady backgrounds (IR, heat leaks) and bursts (muons, $\gamma$, stress, bulk-Si phonons, pulse-tube), separating proved theorems from **conditional** reconciliations over unmeasured $(r,s,f_{\rm sc},P_{\rm int},\text{substrate})$:

1. **Kinetics & Diffusion (Theorems 1A–1D):** For $\dot x=-rx^2-sx+g_{\rm st}+\sum_{i,k}q_{i,k}\delta(t-t_{i,k})$ ($\gamma_{\rm eff}=\sqrt{s^2+4rg_{\rm st}}$): (1A) $r\langle x^2\rangle+s\langle x\rangle=g_{\rm tot}\implies\langle x\rangle\le x_{\rm MF}$ strictly ($r,\mathrm{Var}(x)>0$); (1B) $\langle x\rangle-x_0=r^{-1}\sum_i\lambda_i\mathbb{E}[\ln(1+rq_i/(\gamma_{\rm eff}+r(X-x_0)))]$ yields $x_{\rm LB}\le\langle x\rangle\le x_{\rm UB}$ and screening (Anthony-Petersen 2024: $0.591$–$0.623$ MC vs. $0.600$ obs.); (1C) exact PDF and Tricomi/Bessel moments ($\mathcal{S}=K_0/K_1(2\sqrt{\kappa})$, $x_{\rm med}\simeq\lambda/(r\ln 2)$); (1D) Spatial-Jensen proves $\bar x(t)\le x_{\rm 0D}(t)$ a.s. in 1D–3D PDEs (2D RT to $5.9\times 10^{-6}$).

2. **$\mathbb{Z}_2$ Parity Saturation:** Disjoint tails need $\gamma_{\rm eff}\gg s_{\rm ov}:=\lambda\ln(2\gamma_p/r)=(6.82$–$8.96)\lambda$ ($0.034$–$0.179\text{ s}^{-1}$, $\lambda_{\rm ion}=5$–$20\text{ mHz}$, $1/r\in[20,170]\text{ ns}$), clamping localized $100\text{ keV}$ bursts to $\Gamma_p^{\rm PSD}\le\Gamma_{\rm st}+\lambda/2$ ($x_{\rm PSD}\approx 1.1$–$4.4\times 10^{-13}$) and splitting $\Gamma_p^{\rm TM}>\Gamma_p^{\rm PSD}$. Overlap ($\lambda t_{\rm tail}\gtrsim 0.2$) needs $\gamma_{\rm eff}\lesssim 0.17$–$0.90\text{ s}^{-1}$; Wang's vortex-free $s=33\text{ s}^{-1}$ ($\lambda t_{\rm tail}\le 0.0054$) is localized.

3. **Vepsäläinen (2020) Audit, Full-Box $s$-Bound & Chang–Lin:** Over $1/r\in[20,170]\text{ ns}$, $f_c\in[1,1.6]$, $\lambda_{\rm ext}\in[2.5,10]\text{ mHz}$, $s=0$, $P_{\rm int}=0$, sets matching the Pb-shield 95% CI ($\delta\Gamma_1\in[13.2,80.6]\text{ s}^{-1}$, med. $44.1$) give $x_{\rm MF}/\langle x\rangle=1.71$–$13.03\times$ (`det2`; $1.93$–$13.92\times$ `exp2`) vs. $f_c x_{\rm MF}^{\rm Al}$ ($1.71$–$9.11\times$ Al) and $x_{\rm MF}/x_{\rm med}=3.2$–$80.6\times$ ($3.2$–$50.4\times$ Al); in $[30,60]\text{ s}^{-1}$, $2.25$–$7.87\times$ mean ($2.53$–$4.87\times$ `exp2`) and $5.9$–$40.4\times$ med. ($6.2$–$18.5\times$ `exp2`). Coupling bounds $s\le 0.30/0.21\text{ s}^{-1}$ (`det2`/`exp2`) conditionally at $(88\text{ ns},f_c=1,5.01\text{ mHz},P_{\rm int}=0)$, permits $s=1\text{ s}^{-1}$ at $(88\text{ ns},f_c=1.6,10\text{ mHz})$ ($15.65\pm 0.08\text{ s}^{-1}$), and sets a **global** bound **$s\le 1.79\text{ s}^{-1}$** ($1.82$ cal-adj.; $1.24$ `exp2`; $2.15$ at $+20\%$ $P_{\rm ext}$; $0.35$ for $\delta\Gamma_1\ge 30$; peak $1/r^*=36.3\text{ ns}$)—ruling out $s=33$ ($\le 1.60$) and $100\text{ s}^{-1}$ ($\le 1.01$) while straddling parity localization. Chang–Lin (vs. $4.87\times 10^{-8}$ at $s=0,f_{\rm sc}=1$) needs $s/f_{\rm sc}\ge 2.89\times 10^3\text{ s}^{-1}$ on $0.5\text{ mm}$ Si or sapphire/lower LEE.

4. **Cooldown Decay:** CPB+$K_\pm$ bounds PAPS $\le 7.1$–$19.7\%$ of $\bar\Gamma_p^1$ (Lin 2026); passive cooling fails Lin/Mannila/Yelton (RMS $0.407$–$0.629$) but fits Kerschbaum (RMS $0.040$); stress bursts $\lambda\propto t^{-\beta}$ obey $\alpha_{\rm eff}/\beta\in(1/2,1]$.

### Revised `Comparison with known results` (2,316 chars $\le$ 2,400)
**Earlier submissions (Issue #11571):** This Round-2 revision of Issue #11571 (sole prior PC-486 submission) preserves all proved theorems (1A–1D, $\mathbb{Z}_2$ saturation, CPB PAPS, cooling-ODE bounds, 1D/2D PDEs) and resolves both Round-2 points: (1) replacing the single-point $s\lesssim 0.2\text{ s}^{-1}$ claim with the pathwise-coupling sweep over Vepsäläinen's full box (global $s\le 1.79\text{ s}^{-1}$ at interior $1/r^*=36.3\text{ ns},f_c=1.6,\lambda_{\rm ext}=10\text{ mHz},P_{\rm int}=0$; $1.82$ cal-adj.; $2.15$ at $+20\%$ $P_{\rm ext}$; vs. conditional baseline $0.30/0.21\text{ s}^{-1}$ at $88\text{ ns},f_c=1.0,5.01\text{ mHz}$) and updating parity localization so Vepsäläinen's 95% CI straddles the crossover rather than forcing overlapping tails; and (2) replacing unconditioned mean-field overprediction text with conditional ranges naming the parameter sets.

**Advances beyond published models & conditional 2020–2026 framework:**
- *Mean-field kinetics* (Lenander 2011; Vepsäläinen 2020; Glazman & Catelani 2021; Chang 2025) omit burst variance. For Vepsäläinen's external calibration at $s=0,P_{\rm int}=0$ over $1/r\in[20,170]\text{ ns},f_c\in[1.0,1.6],\lambda_{\rm ext}\in[2.5,10]\text{ mHz}$, Theorems 1A–1D give mean overprediction $1.71$–$13.03\times$ (`det2`; $1.93$–$13.92\times$ `exp2`) vs. $f_c x_{\rm MF}^{\rm Al}$ ($1.71$–$9.11\times$ Al-only) and median $3.2$–$80.6\times$ ($3.2$–$50.4\times$ Al-only) over the 95% CI $[13.2,80.6]\text{ s}^{-1}$, narrowing to $2.25$–$7.87\times$ mean ($2.53$–$4.87\times$ `exp2`) and $5.9$–$40.4\times$ median ($6.2$–$18.5\times$ `exp2`) in $[30,60]\text{ s}^{-1}$, while deriving Anthony-Petersen's (2024) $s=0\leftrightarrow 8\text{ kHz}$ inversion and $0.60$ screening ratio.
- *Linear parity-PSD models* (Houzet 2019; Connolly 2024; Lin 2026) fail when $\Phi(q)\gtrsim 1/2$ and $\gamma_{\rm eff}\gg\lambda\ln(2\gamma_p/r)$, clamping localized ionizing bursts to $\lambda_{\rm ion}/2$ ($x_{\rm PSD}\approx 1.1$–$4.4\times 10^{-13}$); Chang–Lin compatibility conditionally requires $s/f_{\rm sc}\ge 2.89\times 10^3\text{ s}^{-1}$ on $0.5\text{ mm}$ Si or sapphire/lower LEE.
- *Cooldown decays:* CPB PAPS and cooling-ODE bounds separate Kerschbaum's warm-floor radiator (RMS $0.040$) from Lin/Mannila/Yelton's stress/defect power laws (Eq. 29).
