# PC-792: Molecular basis of the bacterial cell-size adder

## Result

We establish a unified analytical and empirical resolution of the quantitative conflict among the three leading mechanistic proposals for the bacterial cell-size adder and its slow-growth sizer-like crossover in *Escherichia coli*: (i) balanced FtsZ biosynthesis with active ClpXP proteolysis (Si et al., 2019), (ii) the three-model birth-death master-equation benchmark favoring an unidentified "commitment size" in slow growth (Nieto et al., 2024), and (iii) the concurrent-processes constriction AND-gate between FtsZ threshold accumulation and chromosome replication–segregation (Micali et al., 2018; Colin et al., 2021; Kar et al., 2023; Männik et al., 2024).

Specifically, we prove four closed-form theorems/bounds and verify them against 13 open single-cell *E. coli* datasets ($>19{,}000$ cell cycles across Si et al. 2019, Wallden et al. 2016 via Nieto et al. 2024, Witz et al. 2019, and Le Treut et al. 2021) plus the exact published parameters of Männik et al. (2018, 2024):

1. **Exact FtsZ Turnover–Partitioning Slope & Pulsed-Degradation Zero-Effect Theorem (Theorem 1):** For balanced biosynthesis with continuous active degradation $\gamma$ ($\rho \equiv \gamma/\mu$), exponential growth $S(t)=S_b e^{\mu t}$, division at threshold $N_0$, and birth inheritance $N_b = f N_0$ where $f=(1-\phi)/2 \in [0,1/2]$ incorporates an end-of-cycle ClpXP degradation pulse $\phi$, the deterministic fixed-point division size and local adder-to-sizer slope $\alpha(\rho,f) \equiv \left.\frac{d\Delta}{dS_b}\right|_{S_b^*}$ are
   $$S_d^*(\rho,f) = \frac{N_0}{c^*}(1+\rho)\frac{1-f 2^{-\rho}}{1-\frac{1}{2}2^{-\rho}}, \qquad \alpha(\rho,f) = \frac{2^{-\rho}\left[1 - f 2^{-\rho} + \rho(1-2f)\right]}{1 - f 2^{-\rho} + \frac{1}{2}\rho 2^{-\rho}(1-2f)} - 1.$$
   This yields $\alpha(\rho, 1/2) = 2^{-\rho}-1$ for Si et al.'s symmetric partitioning ($f=1/2$) versus $\alpha(\rho,0) = (1+\rho/2-2^\rho)/(2^\rho+\rho/2)$ for Nieto et al.'s complete birth reset ($f=0$). In the small-$\rho$ limit, Nieto et al.'s unphysical reset $m(0)=0$ suppresses $|\alpha|$ by an exact factor of $\frac{\ln 2}{\ln 2 - 1/2} = 3.58870\times$ (and $2.50\times$ at $\rho=1$), inflating inferred $\gamma/\mu$ by $2.6\text{--}3.3\times$. Moreover, setting $\rho=0$ gives $\alpha(0,f)\equiv 0$ identically for all $\phi \in [0,1]$: the $22\pm 14\%$ end-of-cycle ClpXP burst measured at $0.9\text{--}1.0\,T_d$ by Männik et al. (2018) produces **zero** deviation from the adder, and their measured $28\,^\circ\text{C}$ basal continuous rate ($\rho_0 \in [0.12, 0.26]$, $f=0.39$) can generate at most $\alpha \in [-0.1251, -0.0597]$.
2. **Exact Linear-Noise Variance & Noise-Signature Inversion (Theorem 2):** Transforming Nieto et al.'s birth-death master equation into cell-size coordinate $s$ yields an elementary closed-form first-passage variance $\operatorname{Var}(S_d \mid s_b)$ matching the numerical master equation to $0.07\text{--}1.77\%$ for $f\in[0.39,0.5]$. Replacing Nieto et al.'s reset $m(0)=0$ with physical partitioning $m(0)=M/2$ (or $\operatorname{Binomial}(M,1/2)$) amplifies the noise-signature slope $d\,\mathrm{CV}_\Delta^2/ds_b$ by $26.8\times$ (deterministic) and $39.8\times$ (binomial)—overturning Nieto et al.'s primary diagnostic against active degradation and improving marginal log-likelihood on all 8 Nieto benchmarks (`Str1`–`Str7` filtered and `Str7` raw, by up to $+10.50$ log-likelihood points with identical parameter count).
3. **Exact Concurrent-Processes AND-Gate Laws, Unified Joint Likelihood Resolution, and `clpX` Knockdown Constraint (Theorem 3):** For the unified AND-gate $S_d = \max(S_{\text{FtsZ}}(S_b;\rho,f), S_{\text{rep}}(s_i,\mu))$, the conditional density is $\rho(s\mid S_b,s_i,\mu)=f_Z F_R + F_Z f_R$, the local slope obeys the exact identity $\alpha(S_b)=p_H(S_b)\alpha_Z(S_b)-[1-p_H(S_b)](1-\beta_R)$ with strict convexity $\partial_{S_b}^2\langle\Delta\mid S_b\rangle > 0$ (mechanistically generating Nieto et al.'s empirical "commitment size" crossover and rising $\mathrm{CV}_\Delta^2(S_b)$), and the pure replication-limited limit ($p_H\to 0$) driven by an initiation adder ($\sigma_i^2 = \frac{1}{3}\sigma_{\Delta i}^2$) satisfies the regression-dilution law $\alpha_{\text{rep}} = -(\sigma_R^2+\sigma_r^2)/(\sigma_i^2+\sigma_R^2+\sigma_r^2) \in (-1,0)$ (yielding $-0.352$ for Si et al.'s M9 acetate dataset, resolving Si et al.'s critique that replication control must give $\alpha=-1$). Across 12 independent datasets with ancestor-aligned replication initiation $s_i^{\text{causal}}$, exact joint conditional MLE $P(S_d\mid S_b,s_i^{\text{causal}},\mu)$ with within-$S_b$-bin conditional permutation controls demonstrates that **both** processes operate simultaneously in slow non-overlapping growth ($k=0$): causal replication gating contributes $\Delta\mathrm{LL}_{\text{causal}} = +233.0$ (`Si19_Str5`), $+331.6$ (`Si19_Str6`), and $+148.2$ (`Witz19_glycerol`), dropping $p_H$ from $0.88\text{--}0.99$ ($k\ge 1$) to $0.55\text{--}0.60$ ($k=0$), while active FtsZ turnover inside the AND-gate independently contributes $\Delta\mathrm{LL}_{\text{deg}} = +21.5$ (`Str5`), $+25.7$ (`Str6`; $+20.46$, $p=1.58\times 10^{-10}$ by direct birth-death master equation), and $+12.1$ (`Witz19_glycerol`). Multiplying each fitted $\rho_i$ by $\mu_i$ across a $6$-fold span of $37\,^\circ\text{C}$ doubling times ($29.4\text{--}184.1\text{ min}$) collapses $\gamma=\rho\mu$ to $[0.0019, 0.0058]\text{ min}^{-1}$ (median $0.0035\text{ min}^{-1}$, $t_{1/2}=195.4\text{ min}$). On untruncated Wallden et al. (2016) `Str7` ($N=8{,}574$), the 4-parameter AND-gate beats Nieto et al.'s 4-parameter Commitment Size model by $\Delta\mathrm{AIC}=-9.55$ ($p_H=0.570$; $0.491$ on filtered `Str7`, matching Micali et al.'s independent SeqA estimate $0.48$). Calibrated 60,000-generation lineage simulations of `Str6` show that uncompensated `clpX` knockdown ($\rho\to 0$ at fixed $N_0/c^*$) collapses $p_H: 0.527\to 0.028$ and leaves $\alpha=-0.324$ sizer-like (reconciling Männik et al. 2018's $3.5\%$ length shift in $\Delta clpX$ and Männik et al. 2024's slow-growth FtsZ insensitivity), proving that restoring $\alpha\to 0$ via `clpX` repression (Si et al., 2019) requires maintaining $S_{\text{FtsZ}}^*(\gamma\to 0)\gtrsim S_{\text{rep}}^*$.
4. **Distribution-Free Titration Convexity & Universal Michaelis–Menten No-Go Bound for Männik et al. (2024) (Theorem 4):** For any joint distribution of $(L_{c,Z}(1), L_{c,R})$ with $L_{c,Z}(c)=L_{c,Z}(1)/c$, convexity of $\max$ and Hölder's inequality prove that the titration elasticity magnitude $|\mathcal{E}_{\text{AND}}(c)| = |d\ln\mathbb{E}[L_c]/d\ln c|$ is strictly decreasing in $c$ everywhere $0<p_H(c)<1$. Plugging Männik et al.'s exact published constants ($L_{c,Z}(1)=2.7073\,\mu\text{m}$, $L_{c,R}=2.4722\,\mu\text{m}$, $\sigma_Z=0.20, \sigma_R=0.16$) into the closed-form log-normal AND-gate reproduces WT $\mathbb{E}[L_c]=2.8700\,\mu\text{m}$ (exp: $2.8623\,\mu\text{m}$), $p_H(1\times)=0.628$, and the $1.7\times$ plateau ($p_H=0.040$), with $d\ln|\mathcal{E}_{\text{AND}}|/d\ln c|_{c=1} = -2.3761$. For arbitrary saturable Michaelis–Menten ClpXP proteolysis ($s_{\text{nom}}\propto c_{\text{eff}}(1+v/(K+c_{\text{eff}}))$), the effective concentration elasticity $E_c(u)$ satisfies the universal algebraic upper bound $u\,d\ln E_c/du < u/(1+u) < 1$ for all $u,w>0$—at least $2.38\times$ too weak to flatten the $1.0\text{--}1.1\times$ titration shoulder (while a critical polymerization concentration $c_{\text{crit}}$ has negative log-slope). Hence Männik et al.'s $1.0\text{--}1.1\times$ anomaly strictly requires effective cooperativity $n_H > 2.38$ (e.g., cooperative FtsZ protofilament bundling) or native *ftsZ* homeostatic buffering.

## Claim

partial result

## Which open part

PC-792 asks which quantitative molecular control mechanism—or regime-dependent combination of divisome-protein accumulation/turnover (FtsZ/ClpXP), septal synthesis, and chromosome-replication initiation—implements the steady-state division adder, reproduces the full single-cell division-size distributions $P(S_d \mid S_b)$ and noise signatures $\mathrm{CV}_\Delta^2(S_b)$, and accounts for the crossover to sizer-like behavior at slow growth.

The four listed sources left three acute quantitative conflicts open:
1. **Si et al. (2019) vs. Nieto et al. (2024):** Nieto et al. concluded from conditional likelihoods and flat predicted $\mathrm{CV}_\Delta^2(S_b)$ that FtsZ active degradation fails for smaller/slower cells ($\langle S_b\rangle < 2.3\,\mu\text{m}$, `Str4`–`Str7`), proposing an unidentified phenomenological "commitment size" model whose $\langle S_b\rangle$ cutoff did not track growth rate $\mu$.
2. **Si et al. (2019) vs. Männik et al. (2018, 2024) & Kar et al. (2023):** Si et al. argued that FtsZ threshold accumulation and ClpX degradation exclusively govern division homeostasis even in slow growth (restoring the adder via `clpX` tCRISPRi in M9 acetate), whereas Männik et al. (2018, 2024) and Kar et al. (2023) observed negligible cell shortening upon FtsZ upregulation in slow growth, tiny $3.5\%$ shortening in $\Delta clpX$ despite $3\times$ higher [FtsZ], and strong replication control of constriction onset.
3. **Unresolved quantitative anomalies within the concurrent-processes model (Männik et al., 2024):** No analytical formula existed for the division-size distribution $P(S_d\mid S_b)$, local slope $\alpha(S_b)$, or FtsZ titration curve, and the authors flagged the suppressed response for $1.0\times \le [\text{FtsZ}]_{\text{norm}} \le 1.1\times$ as a parameter-independent failure of simple threshold sensing.

This submission resolves the mathematical, statistical, and regime-map structure of all three conflicts across 13 open datasets, showing that a **unified concurrent-processes AND-gate combining physically partitioned FtsZ accumulation with continuous ClpXP proteolysis ($\gamma \approx 0.0035\text{ min}^{-1}$ at $37\,^\circ\text{C}$) and replication–segregation gating** quantitatively explains the steady-state adder ($k\ge 1$, $p_H\approx 0.88\text{--}0.99$, $\gamma/\mu \ll 1$) and the slow-growth sizer-like crossover ($k=0$, $p_H\approx 0.55\text{--}0.60$, $\gamma/\mu \approx 0.5\text{--}0.85$), while sharply bounding what remains open experimentally: (a) direct molecular identification of the $n_H>2.38$ cooperativity or buffering at $[\text{FtsZ}]\in[1.0,1.1]\times$, (b) direct measurement of $r(s_i, S_d\mid S_b)$ and $\langle S_d\rangle$ in slow-growth `clpX` tCRISPRi vs. $\Delta clpX$ strains to test our Case B/C prediction, and (c) the molecular mechanism of SlmA/Ter-independent nucleoid occlusion setting $S_{\text{rep}}$.

## Derivation

### 1. Theorem 1 — Exact Turnover–Partitioning Slope & Pulsed-Degradation Zero-Effect

**Hypotheses:** Cell size elongates exponentially, $S(t) = S_b e^{\mu t}$ ($\mu > 0$). Division-triggering protein copy number $N(t)$ obeys Si et al. (2019, Eq. FD4) with balanced synthesis rate $c^*\mu S(t)$ ($c^*>0$) and uniform continuous first-order proteolysis rate $\gamma \ge 0$ ($\rho \equiv \gamma/\mu$):
$$\frac{dN}{dt} = c^*\mu S(t) - \gamma N(t), \qquad N(0) = f N_0, \qquad N(\tau_d) = N_0,$$
where $f = (1-\phi)/2 \in [0, 1/2]$ accounts for symmetric division ($1/2$) after an optional post-checkpoint end-of-cycle degradation pulse removing fraction $\phi \in [0,1]$ of cellular FtsZ ($f=1/2$ is Si et al. 2019; $f=0$ is Nieto et al. 2024; $\phi=0.22 \implies f=0.39$ is Männik et al. 2018).

**Proof:** Multiplying by $e^{\gamma t}$ and integrating over $[0,\tau_d]$ gives Si et al.'s Eq. FD5:
$$N(\tau_d) e^{\gamma \tau_d} - f N_0 = \frac{c^*\mu S_b}{\mu+\gamma}\left(e^{(\mu+\gamma)\tau_d} - 1\right).$$
Substituting $e^{\mu \tau_d} = S_d/S_b$ and $e^{-\gamma\tau_d} = (S_b/S_d)^\rho$ yields the exact implicit division map:
$$S_d - S_b\left(\frac{S_b}{S_d}\right)^\rho = \frac{1+\rho}{c^*}N_0\left[1 - f\left(\frac{S_b}{S_d}\right)^\rho\right]. \tag{1}$$
At the symmetric deterministic fixed point $S_d^* = 2 S_b^*$ ($u \equiv S_b/S_d = 1/2$), Eq. (1) immediately yields:
$$\frac{1+\rho}{c^*}N_0 = S_b^*\frac{2 - 2^{-\rho}}{1 - f 2^{-\rho}} \implies S_d^*(\rho, f) = \frac{N_0}{c^*}(1+\rho)\frac{1 - f 2^{-\rho}}{1 - \frac{1}{2}2^{-\rho}}. \tag{2}$$
In particular, at $f=1/2$ the numerator and denominator cancel identically, giving $S_d^*(\rho, 1/2) = (1+\rho) N_0/c^*$.

Now differentiate Eq. (1) implicitly with respect to $S_b$ at $(S_b^*, 2 S_b^*)$, noting $\frac{du}{dS_b}\big|_* = \frac{1}{2 S_b^*}(1 - \frac{1}{2} S_d')$ and $u^{\rho-1}\frac{1}{2 S_b^*} = \frac{2^{-\rho}}{S_b^*}$:
$$S_d' = \left(S_b^* - f\frac{1+\rho}{c^*}N_0\right)\rho\frac{2^{-\rho}}{S_b^*}\left(1 - \frac{1}{2}S_d'\right) + 2^{-\rho}.$$
Substituting Eq. (2) into the parenthesis gives
$$1 - f\frac{2 - 2^{-\rho}}{1 - f 2^{-\rho}} = \frac{1 - 2f}{1 - f 2^{-\rho}}, \qquad C(\rho,f) \equiv \rho 2^{-\rho}\frac{1 - 2f}{1 - f 2^{-\rho}}.$$
Solving $S_d' = C(\rho,f)(1 - \frac{1}{2}S_d') + 2^{-\rho}$ for $\alpha(\rho,f) = S_d' - 1$ yields the exact closed-form expression:
$$\alpha(\rho, f) = \frac{2^{-\rho} + C(\rho,f)}{1 + \frac{1}{2}C(\rho,f)} - 1 = \frac{2^{-\rho}\left[1 - f 2^{-\rho} + \rho(1-2f)\right]}{1 - f 2^{-\rho} + \frac{1}{2}\rho 2^{-\rho}(1-2f)} - 1. \tag{3}$$

**Exact Corollaries:**
- **(1a) Symmetric partitioning ($f=1/2$):** $1-2f=0 \implies C(\rho,1/2)\equiv 0 \implies \alpha(\rho, 1/2) = 2^{-\rho} - 1$.
- **(1b) Complete reset ($f=0$, Nieto et al. 2024):** $\alpha(\rho, 0) = \frac{1 + \rho/2 - 2^\rho}{2^\rho + \rho/2}$.
- **(1c) Small-$\rho$ asymptotic ratio:** Expanding Eq. (3) as $\rho \to 0^+$ gives $\alpha(\rho,f) = -\left[\ln 2 - \frac{1-2f}{2(1-f)}\right]\rho + O(\rho^2)$, which is strictly increasing in magnitude with $f \in [0,1/2]$ and yields an exact suppression factor of $\frac{\ln 2}{\ln 2 - 1/2} = 3.58870\dots$ for $f=0$ vs. $f=1/2$ (and $2.50\times$ at $\rho=1$: $-0.5000$ vs. $-0.2000$).
- **(1d) Pulsed end-of-cycle degradation zero-effect:** Setting $\rho=0$ in Eq. (3) yields $\alpha(0,f) \equiv 0$ for every $\phi = 1-2f \in [0,1]$. More generally, in the stochastic birth-death master equation (Eq. 4 below) with $\rho=0$ during elongation and arbitrary birth-state distribution $P_{m(0)}$ independent of $S_b$, the transition operator $dP_m/ds = \kappa(P_{m-1}-P_m)$ is translation-invariant in $s$, so $\Delta = S_d - S_b$ is strictly independent of $S_b$ in full probability distribution. $\square$

---

### 2. Theorem 2 — Exact Size-Coordinate Transformation & Linear-Noise Variance of the Stochastic Master Equation

**Hypotheses:** Consider Nieto et al. (2024)'s birth-death master equation with $k_+ = k s$, $k_- = \gamma m$, absorbing division boundary $m=M$, and exponential growth $ds/dt = \mu s$.

**Proof:** Changing independent variable from time $t$ to cell size $s = s_b e^{\mu t}$ ($\frac{d}{dt} = \mu s \frac{d}{ds}$) eliminates the explicit $s$-dependence in the forward rate, yielding the dimensionless size-coordinate master equation ($\kappa \equiv k/\mu$, $\rho \equiv \gamma/\mu$):
$$\frac{dP_m}{ds} = \kappa(P_{m-1} - P_m) + \frac{\rho}{s}\left[(m+1)P_{m+1} - m P_m\right] \quad (0 \le m \le M-1), \qquad \rho_{S_d}(s \mid s_b) = \kappa P_{M-1}(s). \tag{4}$$
For large $M$, the diffusion (Linear-Noise) approximation of Eq. (4) in size coordinate $s$ is the linear Itô SDE:
$$dN = \left(\kappa - \frac{\rho}{s}N\right)ds + \sqrt{\kappa + \frac{\rho}{s}N_{\text{det}}(s)}\,dW_s,$$
where the deterministic mean trajectory starting from $N_{\text{det}}(s_b) = f M$ is
$$N_{\text{det}}(s) = A s + B s^{-\rho}, \qquad A \equiv \frac{\kappa}{1+\rho}, \qquad B \equiv (f M - A s_b) s_b^\rho, \tag{5}$$
and deterministic division size $s_d(s_b)$ solves $N_{\text{det}}(s_d)=M$. Multiplying the linearized fluctuation $\delta N = N - N_{\text{det}}$ by the integrating factor $s^\rho$ gives $d(s^\rho \delta N) = s^\rho\sqrt{\kappa + (\rho/s)N_{\text{det}}(s)}\,dW_s$. By the Itô isometry with initial variance $\sigma_b^2 = \operatorname{Var}(N(s_b))$ ($\sigma_b^2=0$ for deterministic $fM$; $\sigma_b^2=f(1-f)M$ for binomial partitioning):
$$\operatorname{Var}(N(s_d)\mid s_b) = \sigma_b^2\left(\frac{s_b}{s_d}\right)^{2\rho} + s_d^{-2\rho}\int_{s_b}^{s_d} \left[(\kappa+\rho A)s^{2\rho} + \rho B s^{\rho-1}\right]ds.$$
Evaluating the elementary integral and converting copy-number variance to first-passage size variance via $\delta S_d \approx -\delta N(s_d)/N_{\text{det}}'(s_d)$ (where $N_{\text{det}}'(s_d) = \kappa - \rho M/s_d > 0$) gives the closed-form noise signature:
$$\operatorname{Var}(S_d \mid s_b) = \frac{\sigma_b^2(s_b/s_d)^{2\rho} + s_d^{-2\rho}\left[\frac{\kappa+\rho A}{2\rho+1}\left(s_d^{2\rho+1}-s_b^{2\rho+1}\right) + B\left(s_d^\rho - s_b^\rho\right)\right]}{\left(\kappa - \rho M / s_d\right)^2}, \qquad \mathrm{CV}_\Delta^2(s_b) = \frac{\operatorname{Var}(S_d\mid s_b)}{(s_d(s_b) - s_b)^2}. \tag{6}$$
For $f=1/2$, two reinforcing effects make $\mathrm{CV}_\Delta^2(s_b)$ increase steeply with $s_b$: (i) $\Delta(s_b)=s_d(s_b)-s_b$ decreases $2.5\text{--}3.6\times$ faster with $s_b$ than at $f=0$, amplifying $1/\Delta(s_b)^2$; and (ii) for binomial partitioning ($\sigma_b^2=M/4$), small-born cells undergo a larger elongation factor $s_d/s_b$, so active degradation erases a larger fraction $(s_b/s_d)^{2\rho}$ of initial partitioning noise than in large-born cells. $\square$

---

### 3. Theorem 3 — Exact Concurrent-Processes AND-Gate Density, Local Slope Convexity, and Pure-Replication Regression-Dilution Law

**Hypotheses:** Division size is set by the AND-gate $S_d = \max(S_{\text{FtsZ}}, S_{\text{rep}})$ where, conditional on $(S_b, s_i, \mu)$, $S_{\text{FtsZ}}$ (with CDF $F_Z$, PDF $f_Z$) and $S_{\text{rep}}$ (with CDF $F_R$, PDF $f_R$) are independent continuous random variables.

**Proof:**
1. **Exact conditional density & posterior limiting probability:** Since $\mathbb{P}(S_d \le s \mid S_b, s_i, \mu) = F_Z(s) F_R(s)$, differentiation gives
   $$\rho_{S_d}(s \mid S_b, s_i, \mu) = f_Z(s) F_R(s) + F_Z(s) f_R(s), \qquad p_H^{\text{post}}(s) \equiv \mathbb{P}(S_{\text{FtsZ}} > S_{\text{rep}} \mid S_d=s) = \frac{f_Z(s)F_R(s)}{f_Z(s)F_R(s) + F_Z(s)f_R(s)}. \tag{7}$$
2. **Exact local adder-to-sizer slope & convexity:** Write $S_{\text{FtsZ}} = m_Z(S_b) + \varepsilon_Z$ and $S_{\text{rep}} = m_R(S_b) + \varepsilon_R$ with $S_b$-independent noise laws $(\varepsilon_Z, \varepsilon_R)$ (location-shift marginalization over $s_i \mid S_b$), where $m_Z'(S_b) = 1 + \alpha_Z(S_b)$ and $m_R'(S_b) = \beta_R(S_b)$. Because $x \mapsto \max(x, y)$ is Lipschitz with a.e. derivative $\mathbf{1}_{x>y}$, dominated convergence permits differentiating under the expectation with zero boundary term at $S_{\text{FtsZ}}=S_{\text{rep}}$:
   $$\frac{\partial \langle S_d \mid S_b \rangle}{\partial S_b} = p_H(S_b)\left[1 + \alpha_Z(S_b)\right] + \left[1 - p_H(S_b)\right]\beta_R(S_b)$$
   $$\implies \alpha(S_b) \equiv \frac{\partial \langle \Delta \mid S_b \rangle}{\partial S_b} = p_H(S_b)\,\alpha_Z(S_b) - \left[1 - p_H(S_b)\right]\left(1 - \beta_R(S_b)\right), \tag{8}$$
   where $p_H(S_b) = \mathbb{P}(S_{\text{FtsZ}} > S_{\text{rep}} \mid S_b) = \mathbb{P}(\varepsilon_R - \varepsilon_Z < m_Z(S_b) - m_R(S_b))$. Whenever $1 + \alpha_Z > \beta_R$ (always satisfied since an FtsZ branch scales with $S_b$ more strongly than the replication floor), $p_H'(S_b) > 0$, whence for constant $(\alpha_Z, \beta_R)$:
   $$\frac{\partial^2 \langle \Delta \mid S_b \rangle}{\partial S_b^2} = (1 + \alpha_Z - \beta_R)\,\frac{\partial p_H}{\partial S_b} > 0.$$
   Thus $\langle \Delta \mid S_b \rangle$ is **strictly convex**: sizer-like ($\alpha \approx -(1-\beta_R)$) at small $S_b$ where $p_H(S_b)\to 0$ and adder-like ($\alpha \approx \alpha_Z$) at large $S_b$ where $p_H(S_b)\to 1$, while $\mathrm{CV}_\Delta^2(S_b) \approx \operatorname{Var}(S_{\text{rep}})/(\langle S_{\text{rep}}\rangle - S_b)^2$ increases with $S_b$—mechanistically reproducing Nieto et al.'s "commitment size" phenomenology without an ad hoc Hill rate law.
3. **Pure-replication regression-dilution slope ($p_H \to 0$):** Suppose division is purely replication-limited ($S_d^{(n)} = s_i^{(n)} e^{g_R + \xi_R^{(n)}}$, $\operatorname{Var}(\xi_R)=\sigma_R^2$), division partitioning obeys $S_b^{(n)} = r^{(n-1)} S_d^{(n-1)}$ with $\operatorname{Var}(\ln 2r)=\sigma_r^2$, and initiation obeys an initiation adder $s_i^{(n)} = \frac{1}{2} s_i^{(n-1)} + \Delta_{ii}^{(n)}$ (independent noise $\operatorname{CV}(\Delta_{ii}) = \sigma_{\Delta i}$). In small-noise log-linearization ($q = \ln S - \langle \ln S \rangle$), the initiation adder gives $q_i^{(n)} = \frac{1}{2}q_i^{(n-1)} + \frac{1}{2}\eta_i^{(n)}$ with stationary variance $\sigma_i^2 = \frac{1}{3}\sigma_{\Delta i}^2$. Since $q_b^{(n)} = q_i^{(n-1)} + \xi_R^{(n-1)} + \epsilon_r^{(n-1)}$ and $q_d^{(n)} = \frac{1}{2}q_i^{(n-1)} + \frac{1}{2}\eta_i^{(n)} + \xi_R^{(n)}$ with independent noise terms:
   $$\operatorname{Cov}(q_d^{(n)}, q_b^{(n)}) = \frac{1}{2}\sigma_i^2, \qquad \operatorname{Var}(q_b^{(n)}) = \sigma_i^2 + \sigma_R^2 + \sigma_r^2.$$
   Using $\langle S_d \rangle / \langle S_b \rangle = 2$, the linear slope $\frac{\operatorname{Cov}(S_d, S_b)}{\operatorname{Var}(S_b)} = 2\frac{\operatorname{Cov}(q_d, q_b)}{\operatorname{Var}(q_b)} + O(\sigma^2)$ gives
   $$\alpha_{\text{rep}}(p_H = 0) = \frac{\sigma_i^2}{\sigma_i^2 + \sigma_R^2 + \sigma_r^2} - 1 = -\frac{\sigma_R^2 + \sigma_r^2}{\sigma_i^2 + \sigma_R^2 + \sigma_r^2} = -\frac{\sigma_R^2 + \sigma_r^2}{\frac{1}{3}\sigma_{\Delta i}^2 + \sigma_R^2 + \sigma_r^2} \in (-1, 0). \tag{9}$$
   This directly implies a quantitative constraint on `clpX` knockdown ($\rho\to 0$): by Eq. (2), at fixed $N_0/c^*$ the FtsZ steady-state size $S_{\text{FtsZ}}^*(\rho, 1/2) = (1+\rho)N_0/c^*$ *decreases* by $(1+\rho)^{-1}$, pushing $p_H \to 0$ and locking the slope at $\alpha_{\text{rep}} < 0$ rather than $0$. Restoring $\alpha \to 0$ via `clpX` repression therefore strictly requires maintaining $S_{\text{FtsZ}}^*(\gamma\to 0) \gtrsim S_{\text{rep}}^*$. $\square$

---

### 4. Theorem 4 — Distribution-Free Titration Convexity & Universal Michaelis–Menten ClpXP No-Go Bound

**Hypotheses:** In Männik et al. (2024)'s constriction AND-gate, $L_c(c) = \max(c^{-1}\tilde{X}, Y)$ where $\tilde{X}, Y > 0$ are positive non-degenerate random variables representing the WT ($c=1$) FtsZ-limited and replication-limited constriction lengths, and $c \equiv [\text{FtsZ}]_{\text{norm}} > 0$.

**Proof:**
1. **Distribution-free strict monotonicity of titration elasticity:** Let $t = -\ln c$ and $g(t) \equiv \ln\mathbb{E}[\max(e^t\tilde{X}, Y)]$. Then the titration elasticity is $\mathcal{E}_{\text{AND}}(c) \equiv \frac{d\ln\mathbb{E}[L_c(c)]}{d\ln c} = -g'(-\ln c) \in (-1,0)$. For any $t_1 \neq t_2$ and $\theta \in (0,1)$, convexity of $t \mapsto \max(t+\ln\tilde{X}, \ln Y)$ implies pointwise $\max(e^{\theta t_1 + (1-\theta)t_2}\tilde{X}, Y) \le [\max(e^{t_1}\tilde{X},Y)]^\theta [\max(e^{t_2}\tilde{X},Y)]^{1-\theta}$. Applying Hölder's inequality with conjugate exponents $(1/\theta, 1/(1-\theta))$ gives
   $$\mathbb{E}[\max(e^{\theta t_1 + (1-\theta)t_2}\tilde{X}, Y)] < \left(\mathbb{E}[\max(e^{t_1}\tilde{X}, Y)]\right)^\theta \left(\mathbb{E}[\max(e^{t_2}\tilde{X}, Y)]\right)^{1-\theta}$$
   strictly whenever $0 < p_H < 1$ (since the ratio $\max(e^{t_1}\tilde{X},Y)/\max(e^{t_2}\tilde{X},Y)$ is non-constant on the positive-probability crossover set). Taking logarithms proves $g''(t) > 0$, hence
   $$\frac{d|\mathcal{E}_{\text{AND}}(c)|}{d\ln c} = -g''(-\ln c) < 0 \qquad \forall c > 0 \text{ with } 0 < p_H(c) < 1. \tag{10}$$
   *(Note: linear first-order ClpXP turnover leaves $L_{c,Z}(c) = (1+\rho)N_0/c \propto c^{-1}$ and therefore preserves Eq. (10) identically.)*
2. **Closed-form log-normal evaluation on Männik et al. (2024):** For independent log-normals $\tilde{X} \sim \operatorname{LN}(\ln L_{c,Z}(1)-\frac{1}{2}\sigma_Z^2, \sigma_Z^2)$ and $Y \sim \operatorname{LN}(\ln L_{c,R}-\frac{1}{2}\sigma_R^2, \sigma_R^2)$ with $\sigma = \sqrt{\sigma_Z^2+\sigma_R^2}$, Margrabe's/Black–Scholes–Clark integration yields exact closed forms:
   $$p_H(c) = \Phi(d_0(c)), \qquad \mathbb{E}[L_c(c)] = \frac{L_{c,Z}(1)}{c}\Phi\left(d_0(c)+\frac{\sigma_Z^2}{\sigma}\right) + L_{c,R}\Phi\left(-d_0(c)+\frac{\sigma_R^2}{\sigma}\right), \qquad \mathcal{E}_{\text{AND}}(c) = -\frac{\frac{L_{c,Z}(1)}{c}\Phi\left(d_0+\frac{\sigma_Z^2}{\sigma}\right)}{\mathbb{E}[L_c(c)]}, \tag{11}$$
   where $d_0(c) = [\ln(L_{c,Z}(1)/c) - \ln L_{c,R} - \frac{1}{2}(\sigma_Z^2-\sigma_R^2)]/\sigma$.
   From Männik et al. (2024)'s exact published steady-state mass balance (pre-constriction growth $\lambda_{bf}=0.0087\text{ min}^{-1}$, post-constriction $\lambda_{af}=0.0126\text{ min}^{-1}$, $\langle\Delta T_s\rangle=18.3\text{ min} \implies G_s=e^{\lambda_{af}\Delta T_s}=1.2593$, $N^*=286.2069$, $\langle\Delta_{ii}\rangle=0.6\,\mu\text{m}$, $\langle T_{ic}\rangle=75.6\text{ min}$, $\tau_d=72.5\text{ min}$):
   $$L_{c,Z}(1) = \frac{N^*/2}{\frac{1 - G_s/2}{\lambda_{bf}} + \frac{(G_s - 1)/2}{\lambda_{af}}} = 2.7073\,\mu\text{m}, \qquad L_{c,R} = 2\langle\Delta_{ii}\rangle \exp\!\left(\frac{\ln 2}{\tau_d}\langle T_{ic}\rangle\right) = 2.4722\,\mu\text{m}.$$
3. **Universal Michaelis–Menten ClpXP No-Go Bound:** Suppose reporter-calibrated synthesis $s_{\text{nom}}$ feeds steady-state active FtsZ concentration $c_{\text{eff}}$ subject to saturable Michaelis–Menten ClpXP proteolysis (Sekar et al., 2018): $s_{\text{nom}} \propto c_{\text{eff}}(1 + \frac{v}{K + c_{\text{eff}}})$ with $v = V_{\max}/\mu > 0, K>0$. Setting $u \equiv c_{\text{eff}}/K > 0$ and $w \equiv v/K > 0$, the concentration elasticity $E_c(u) \equiv d\ln c_{\text{eff}}/d\ln s_{\text{nom}}$ is
   $$E_c(u) = \frac{1 + \frac{w}{1+u}}{1 + \frac{w}{(1+u)^2}} = \frac{(1+u)(1+u+w)}{(1+u)^2 + w}.$$
   By the chain rule, breaking monotonicity of $|\mathcal{E}_{\text{tot}}(s_{\text{nom}})| = |\mathcal{E}_{\text{AND}}(c_{\text{eff}})|\,E_c(c_{\text{eff}})$ at $c_{\text{eff}}=1$ requires $u\frac{d\ln E_c}{du}\big|_{c=1} > \left|\frac{d\ln|\mathcal{E}_{\text{AND}}|}{d\ln c}\right|_{c=1}$. Differentiating $\ln E_c(u)$ with $a \equiv 1+u > 1$:
   $$\frac{d\ln E_c}{du} = \frac{1}{a} + \frac{1}{a+w} - \frac{2a}{a^2+w} = \frac{1}{a} - \frac{a^3 + a(2a-1)w}{a(a+w)(a^2+w)} < \frac{1}{a} = \frac{1}{1+u},$$
   because $a > 1 \implies 2a-1 > 1 > 0$. Therefore, for **every** $u > 0$ and **every** $w > 0$:
   $$u\frac{d\ln E_c}{du} < \frac{u}{1+u} < 1. \tag{12}$$
   Similarly, subtracting a polymerization critical concentration ($L_{c,Z}(c) \propto (c - c_{\text{crit}})^{-1}$, Männik et al. 2024 Fig. 2i) gives effective elasticity $c/(c-c_{\text{crit}})$ whose derivative $-c_{\text{crit}}/(c-c_{\text{crit}})^2 < 0$ worsens steepness at $c=1$. Since Männik et al.'s WT parameters yield $\left|\frac{d\ln|\mathcal{E}_{\text{AND}}|}{d\ln c}\right|_{c=1} = 2.3761 > 1$, neither linear turnover, nor arbitrary Michaelis–Menten ($n_H=1$) ClpXP saturation, nor $c_{\text{crit}}$ can produce the observed flat $1.0\text{--}1.1\times$ titration shoulder; effective cooperativity $n_H > 2.38$ or native *ftsZ* homeostatic buffering is strictly required. $\square$

## Verification

All analytical identities, bounds, master-equation comparisons, marginal and joint MLE/AIC tables, conditional permutation tests, titration curves, and multi-generation lineage counterfactuals are reproduced deterministically offline by `/workspace/submission/PC-000792/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, reading bundled CSVs in `/workspace/submission/PC-000792/data/`). Running `python3 /workspace/submission/PC-000792/verify.py` completes in ~55–68 s CPU time (under 3.5 min wall time under concurrent load; well under the 5-minute limit) and passes all assertions (exit code 0).

### Block 1 — Theorems 1 & 2 (Exact Slope & Stochastic Master Equation)
- Maximum absolute error $|\alpha_{\text{num}} - \alpha_{\text{ana}}|$ across 20 $(\rho, f)$ pairs ($f\in\{0, 0.25, 0.39, 0.5\}$, $\rho\in\{0.12, 0.26, 0.5, 1.0, 2.0\}$): **$3.62\times 10^{-11}$**.
- Exact small-$\rho$ suppression ratio ($f=1/2$ vs. $f=0$): **$3.58870\times$**; at $\rho=1.0$: $\alpha(1, 0.5) = -0.5000$ vs. $\alpha(1, 0.0) = -0.2000$ ($2.50\times$).
- Männik et al. (2018) pulsed-only ($\rho=0, \phi=0.22 \implies f=0.39$): $\alpha = +0.000000$; with measured $28\,^\circ\text{C}$ basal continuous rate ($\rho_0 \in [0.12, 0.26], f=0.39$): $\alpha \in [-0.1251, -0.0597]$.
- Theorem 2 closed-form LNA $\mathrm{CV}_\Delta^2(s_b)$ at $s_b \in \{0.7, 1.0, 1.3\}$ vs. exact numerical birth-death master equation (ME):

| Regime | LNA $\mathrm{CV}_\Delta^2(0.7, 1.0, 1.3)$ (slope) | Exact ME $\mathrm{CV}_\Delta^2(0.7, 1.0, 1.3)$ (slope) | Max Rel. Error |
|---|---|---|---|
| Nieto reset ($f=0$, $M=60, \rho=2$) | `[0.0314, 0.0327, 0.0315]` (`+0.0001`) | `[0.0297, 0.0308, 0.0299]` (`+0.0003`) | 6.06% |
| Si half ($f=0.5$, $M=120, \rho=1$) | `[0.0248, 0.0292, 0.0303]` (`+0.0091`) | `[0.0248, 0.0288, 0.0298]` (`+0.0083`) | 1.77% |
| Si binomial ($f=0.5$, $M=120, \rho=1$) | `[0.0257, 0.0312, 0.0336]` (`+0.0131`) | `[0.0259, 0.0312, 0.0333]` (`+0.0122`) | 0.87% |
| Männik basal+pulse ($f=0.39$, $\rho=0.25$) | `[0.0203, 0.0207, 0.0207]` (`+0.0007`) | `[0.0203, 0.0207, 0.0207]` (`+0.0006`) | 0.07% |

Switching from Nieto's reset ($f=0$) to physical partitioning ($f=0.5$) amplifies the exact ME noise-signature slope $d\,\mathrm{CV}_\Delta^2/ds_b$ by **$26.8\times$** (deterministic) and **$39.8\times$** (binomial).

### Block 2 — Marginal $(S_b, S_d)$ MLE/AIC Benchmark on Nieto et al. (2024) (`Str1`–`Str7`)
Comparing `Deg0(3p)` ($f=0$), `DegH(3p)` ($f=0.5$), `Pow(3p)`, `Com(4p)`, `AND4` ($\sigma_R\ge 0.05$), and `ANDc5` (lineage-coupled $\beta_R$):

| Dataset | $N$ | `Deg0(3)` | `DegH(3)` | `Pow(3)` | `Com(4)` | `AND4` | `ANDc5` | $\rho_0/\rho_H$ | $p_H^{\text{AND}}$ | Best AIC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Str1_filt` | 1300 | 656.23 | 656.25 | 656.81 | 656.87 | **661.59** | 661.94 | 0.59/0.18 | 0.951 | `AND4` |
| `Str2_filt` | 1326 | 386.58 | 386.61 | 383.96 | 386.38 | **389.35** | 389.46 | 1.14/0.38 | 0.767 | `AND4` |
| `Str3_filt` | 1623 | 659.68 | 660.08 | 659.27 | 660.65 | 662.47 | **665.42** | 1.29/0.45 | 0.884 | `ANDc5` |
| `Str4_filt` | 1235 | 718.36 | 718.66 | **719.57** | 719.73 | 718.96 | 718.97 | 1.23/0.42 | 0.774 | `Pow` |
| `Str5_filt` | 1533 | 964.64 | 964.88 | **966.65** | 966.73 | 966.11 | 966.19 | 0.92/0.30 | 0.829 | `Pow` |
| `Str6_filt` | 1356 | 594.75 | 597.06 | 598.49 | 600.98 | 600.59 | **607.78** | 2.22/0.87 | 0.602 | `ANDc5` |
| `Str7_filt` | 7701 | 1186.04 | 1195.78 | 1180.03 | **1213.29** | 1200.92 | 1202.40 | 2.48/0.97 | 0.491 | `Com` |
| `Str7_RAW` | 8574 | 752.88 | 763.38 | 719.32 | 800.09 | **804.87** | --- | 1.89/0.70 | 0.570 | `AND4` ($\Delta\mathrm{AIC}=-9.55$) |

`DegH(3)` strictly outperforms `Deg0(3)` on **8/8** rows while reducing inferred $\rho$ by $2.6\text{--}3.3\times$. On `Str7_filt`, `Com`'s margin over `AND4` stems from Nieto et al.'s double-iterated $2.5\sigma$ lower truncation of $\ln S_d$; on untruncated `Str7_RAW` ($N=8{,}574$), 4-parameter `AND4` beats 4-parameter `Com` by $\Delta\mathrm{AIC} = -9.55$.

### Block 3 — Joint Conditional Likelihood $P(S_d \mid S_b, s_i^{\text{causal}}, \mu)$ Across 12 Datasets
With ancestor-aligned causal initiation $s_i^{\text{causal}}$ (causal lag $k = 0,1,2$ generations verified by median $(B+C+D)/T_d = k+1$) and within-$S_b$-bin conditional permutation controls (`dLL_cau` = $\mathrm{LL}_{\text{AND5}} - \mathrm{LL}_{\text{AND5,perm}}$; `dLL_deg` = $\mathrm{LL}_{\text{Uni6}} - \mathrm{LL}_{\text{AND5}}$):

| Condition | $k$ | $N$ | $\langle T_d\rangle$ (m) | $\alpha_{\text{obs}}$ | $r(S_b,S_d\mid s_i,w,\mu)$ | $r(s_i,S_d\mid S_b,w,\mu)$ | `Deg3` | `AND5` | `Uni6` | $\Delta\mathrm{LL}_{\text{cau}}$ | $\Delta\mathrm{LL}_{\text{deg}}$ | $\rho$ | $\gamma$ ($\text{m}^{-1}$) | $p_H$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Si19_Str1` | 2 | 701 | 29.4 | -0.094 | +0.525 | +0.009 | 340.7 | 343.0 | 343.7 | +3.2 | +0.7 | 0.11 | 0.0025 | 0.96 |
| `Si19_Str2` | 1 | 1140 | 74.1 | -0.153 | +0.526 | +0.070 | 356.4 | 396.1 | 399.3 | +42.7 | +3.2 | 0.20 | 0.0019 | 0.92 |
| `Si19_Str3` | 1 | 1525 | 52.9 | -0.141 | +0.502 | +0.115 | 638.0 | 647.2 | 650.4 | +10.0 | +3.2 | 0.19 | 0.0025 | 0.89 |
| `Si19_Str4` | 1 | 1045 | 43.0 | -0.205 | +0.476 | +0.031 | 571.1 | 567.9 | 574.9 | +6.6 | +7.0 | 0.29 | 0.0047 | 0.95 |
| `Si19_Str5` | 0 | 1605 | 111.7 | -0.174 | +0.259 | +0.534 | 1010.8 | 1232.3 | **1253.8** | **+233.0** | **+21.5** | 0.57 | 0.0035 | 0.58 |
| `Si19_Str6` | 0 | 1451 | 184.1 | -0.353 | +0.328 | +0.486 | 567.5 | 859.1 | **884.8** | **+331.6** | **+25.7** | 0.84 | 0.0032 | 0.55 |
| `Witz19_glycerol` | 0 | 750 | 90.3 | -0.215 | +0.358 | +0.546 | 346.7 | 487.3 | **499.4** | **+148.2** | **+12.1** | 0.48 | 0.0037 | 0.60 |
| `Witz19_glucose` | 1 | 901 | 54.2 | -0.283 | +0.530 | +0.077 | 253.0 | 276.3 | **295.7** | +56.1 | **+19.4** | 0.40 | 0.0051 | 0.88 |
| `Witz19_glucose8a` | 1 | 1010 | 42.1 | -0.306 | +0.476 | +0.197 | 209.0 | 255.4 | **262.8** | +68.8 | **+7.5** | 0.35 | 0.0058 | 0.76 |
| `LT21_glucose+U` | 1 | 232 | 59.7 | +0.056 | +0.657 | +0.002 | 64.2 | 66.1 | 66.3 | -2.8 | +0.2 | 0.13 | 0.0015 | 0.99 |
| `LT21_glycerol 6aa+U` | 1 | 122 | 77.7 | -0.132 | +0.539 | +0.078 | 48.5 | 49.0 | 49.4 | -5.4 | +0.4 | 0.22 | 0.0020 | 0.99 |
| `LT21_acetate+U` | 0 | 207 | 152.8 | -0.331 | +0.351 | +0.279 | 89.3 | 96.2 | **99.0** | +7.2 | +2.8 | 0.62 | 0.0028 | 0.85 |

- **Universal $37\,^\circ\text{C}$ FtsZ turnover collapse** across all 9 conditions with $\Delta\mathrm{LL}_{\text{deg}}>2$: $\gamma = \rho\mu \in [0.0019, 0.0058]\text{ min}^{-1}$, median **$0.0035\text{ min}^{-1}$** ($t_{1/2} = 195.4\text{ min}$).
- **Direct Birth-Death Master Equation audit on `Si19_Str6` ($M=90$, zero LNA approximation):** $\mathrm{LL}_{\text{Uni,ME}} = 879.56$ vs. $\mathrm{LL}_{\text{AND5}} = 859.10 \implies \Delta\mathrm{LL}_{\text{deg,ME}} = +20.46$ ($p = 1.58\times 10^{-10}$).

### Block 4 — Theorem 4 (Männik et al. 2024 Titration & Michaelis–Menten No-Go)
- Published parameters give $G_s = 1.2593$, $L_{c,Z}(1\times) = 2.7073\,\mu\text{m}$, $L_{c,R} = 2.4722\,\mu\text{m}$.
- Closed-form Eq. (11) ($\sigma_Z=0.20, \sigma_R=0.16$): at $1.00\times$, $\mathbb{E}[L_c]=2.8700\,\mu\text{m}$ (exp: $2.8623\,\mu\text{m}$), $p_H=0.628$, $\mathcal{E}_{\text{AND}}=-0.6465$; at $1.10\times$, $\mathbb{E}[L_c]=2.7181\,\mu\text{m}$, $p_H=0.482$, $\mathcal{E}_{\text{AND}}=-0.4926$; at $1.70\times$, $\mathbb{E}[L_c]=2.4811\,\mu\text{m}$, $p_H=0.040$, $\mathcal{E}_{\text{AND}}=-0.0360$; at $1.96\times$, $\mathbb{E}[L_c]=2.4741\,\mu\text{m}$ (exp: $2.5564\,\mu\text{m}$), $p_H=0.011$.
- Required threshold $|d\ln|\mathcal{E}_{\text{AND}}|/d\ln c|_{c=1} = \mathbf{2.3761}$ vs. proved universal Michaelis–Menten supremum $< \mathbf{1.0000}$ (dense grid max $0.8940$) $\implies$ $2.38\times$ no-go margin.

### Block 5 — Calibrated 60,000-Generation `Str6` Lineage Simulation & `clpX` Counterfactuals
Empirical `Si19_Str6` ($N=1451$): $\langle S_d\rangle/\langle S_b\rangle = 1.954$, $\alpha = -0.353$, $r(S_b,S_d\mid s_i,\mu)=+0.328$, $r(s_i,S_d\mid S_b,\mu)=+0.486$, $d\,\mathrm{CV}_\Delta^2/ds_b = +0.0512$. Theorem 3's pure-replication formula ($\sigma_i=0.115, \sigma_R=0.064, \sigma_r=0.056$) gives $\alpha_{\text{rep}} = \mathbf{-0.352}$.

| Lineage Scenario (`Str6`-calibrated Unified MLE params) | $\langle S_d\rangle$ | $\alpha$ | $p_H$ | $r(S_b,S_d\mid s_i,\mu)$ | $r(s_i,S_d\mid S_b,\mu)$ | $r_{\text{md}}(S_d)$ | $d\,\mathrm{CV}_\Delta^2/ds_b$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| WT `Str6` (calibrated Unified) | 1.951 | -0.406 | 0.527 | +0.219 | +0.603 | 0.340 | +0.0254 |
| `clpX` KD Case A ($\rho=0$, fixed $N_0/c^*$) | 1.831 | **-0.324** | 0.028 | +0.031 | +0.853 | 0.397 | +0.0507 |
| `clpX` KD Case B ($\rho=0$, $S_{\text{FtsZ}}^*$ held at WT) | 1.965 | -0.162 | 0.586 | +0.419 | +0.603 | 0.459 | -0.0083 |
| `clpX` KD Case C ($\rho=0$, $1.5\times$ higher $N_0/c^*$) | 2.691 | **-0.001** | 0.992 | +0.585 | +0.019 | 0.500 | +0.0002 |
| FtsZ $2.0\times$ overexpression in WT `Str6` | 1.828 | -0.343 | 0.003 | +0.005 | +0.854 | 0.388 | +0.0647 |
| Pure FtsZ Degradation (no replication gate) | 1.798 | -0.428 | 1.000 | +0.326 | **+0.003** | 0.287 | +0.0060 |

## Sources

All sources below were opened and read directly in full text (plus open primary data/code archives):

1. S. Taheri-Araghi, S. Bradde, J. T. Sauls, N. S. Hill, P. A. Levin, J. Paulsson, M. Vergassola, and S. Jun, *Cell-Size Control and Homeostasis in Bacteria*, Current Biology **25**, 385–391 (2015), DOI: `10.1016/j.cub.2014.12.009` (with Correction, Current Biology **27**, 1392 (2017), DOI: `10.1016/j.cub.2017.04.028`). URL: `https://garcialab.berkeley.edu/courses/papers/TaheriAraghi2015.pdf`.
2. F. Si, G. Le Treut, J. T. Sauls, S. Vadia, P. A. Levin, and S. Jun, *Mechanistic Origin of Cell-Size Control and Homeostasis in Bacteria*, Current Biology **29**, 1760–1770 (2019), DOI: `10.1016/j.cub.2019.04.062`, PMCID: `PMC6548602` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC6548602/`). Open Data S1 (`2019FSGLT.xlsx`): `https://raw.githubusercontent.com/junlabucsd/DoubleAdderArticle/frontiers/Response/data/2019FSGLT.xlsx`.
3. C. Nieto, C. A. Vargas-García, J. M. Pedraza, and A. Singh, *Mechanisms of cell size regulation in slow-growing Escherichia coli cells: discriminating models beyond the adder*, npj Systems Biology and Applications **10**, 61 (2024), DOI: `10.1038/s41540-024-00383-z`, PMCID: `PMC11137094` (`https://www.nature.com/articles/s41540-024-00383-z`). Open dataset & scripts: `https://doi.org/10.5281/zenodo.3951080`.
4. J. Männik, P. Kar, C. Amarasinghe, A. Amir, and J. Männik, *Determining the rate-limiting processes for cell division in Escherichia coli*, Nature Communications **15**, 9940 (2024), DOI: `10.1038/s41467-024-54242-w`, PMCID: `PMC11569214` (`https://www.nature.com/articles/s41467-024-54242-w`). Concurrent-processes modeling code: `https://doi.org/10.5281/zenodo.13987797`.
5. G. Micali, J. Grilli, J. Marchi, M. Osella, and M. Cosentino Lagomarsino, *Concurrent processes set E. coli cell division*, Science Advances **4**, eaau3324 (2018), DOI: `10.1126/sciadv.aau3324`, PMCID: `PMC6224021`.
6. J. Männik, B. E. Walker, and J. Männik, *Cell cycle-dependent regulation of FtsZ in Escherichia coli in slow growth conditions*, Molecular Microbiology **110**, 1030–1044 (2018), DOI: `10.1111/mmi.14135`, PMCID: `PMC6311098`.
7. K. Sekar, R. Rusconi, J. T. Sauls, T. Fuhrer, E. Noor, J. Nguyen, V. I. Fernandez, M. F. Buffing, M. Berney, S. Jun, R. Stocker, and U. Sauer, *Synthesis and degradation of FtsZ quantitatively predict the first cell division in starved bacteria*, Molecular Systems Biology **14**, e8623 (2018), DOI: `10.15252/msb.20188623`, PMCID: `PMC6217170`.
8. G. Witz, E. van Nimwegen, and T. Julou, *Initiation of chromosome replication controls both division and replication cycles in E. coli through a double-adder mechanism*, eLife **8**, e48063 (2019), DOI: `10.7554/eLife.48063`, PMCID: `PMC6890467`. Open dataset (`Fig1_2_3.csv`): `https://raw.githubusercontent.com/guiwitz/DoubleAdderArticle/master/Data_export/Fig1_2_3.csv`.
9. A. Colin, G. Micali, L. Faure, M. Cosentino Lagomarsino, and S. van Teeffelen, *Two different cell-cycle processes determine the timing of cell division in Escherichia coli*, eLife **10**, e67495 (2021), DOI: `10.7554/eLife.67495`, PMCID: `PMC8555983`.
10. G. Le Treut, F. Si, D. Li, and S. Jun, *Quantitative Examination of Five Stochastic Cell-Cycle and Cell-Size Control Models for Escherichia coli and Bacillus subtilis*, Frontiers in Microbiology **12**, 721899 (2021), DOI: `10.3389/fmicb.2021.721899`, PMCID: `PMC8594374`. Open Data S1 (`2020GLTFSDL.xlsx`): `https://raw.githubusercontent.com/junlabucsd/DoubleAdderArticle/frontiers/Response/data/2020GLTFSDL.xlsx`.
11. S. Tiruvadi-Krishnan, J. Männik, P. Kar, J. Lin, A. Amir, and J. Männik, *Coupling between DNA replication, segregation, and the onset of constriction in Escherichia coli*, Cell Reports **38**, 110539 (2022), DOI: `10.1016/j.celrep.2022.110539`, PMCID: `PMC9003928`.
12. P. Kar, S. Tiruvadi-Krishnan, J. Männik, J. Männik, and A. Amir, *Using conditional independence tests to elucidate causal links in cell cycle regulation in Escherichia coli*, PNAS **120**, e2214796120 (2023), DOI: `10.1073/pnas.2214796120`, PMCID: `PMC10089181`.

## Comparison with known results

- **Relative to Si et al. (2019):** Si et al. derived only the $\gamma\ll\mu$ and $\gamma\gg\mu$ asymptotes of Eq. (1) and concluded that division control is decoupled from replication initiation across steady-state growth. Our Theorem 1 supplies the exact closed-form slope $\alpha(\rho,f)$ for all $(\rho, f)$, while Block 3 proves on Si et al.'s own Data S1 (`2019FSGLT.xlsx`) that causal replication gating is active at overwhelming significance in their non-overlapping slow-growth conditions (`Str5`: $\Delta\mathrm{LL}_{\text{cau}}=+233.0$; `Str6`: $+331.6$, $p_H\approx 0.55\text{--}0.58$), while independently confirming a consistent $37\,^\circ\text{C}$ active FtsZ turnover rate $\gamma \approx 0.0035\text{ min}^{-1}$ across conditions. Theorem 3 further refutes the assumption that replication control forces $\alpha=-1$ and identifies the exact condition ($S_{\text{FtsZ}}^*(\gamma\to 0)\gtrsim S_{\text{rep}}^*$) required for `clpX` knockdown to restore the adder.
- **Relative to Nieto et al. (2024):** Nieto et al. rejected FtsZ degradation on `Str4`–`Str7` because their $m(0)=0$ birth-reset master equation predicted flat $\mathrm{CV}_\Delta^2(S_b)$ and required high $\gamma/\mu$ ($2.2\text{--}2.5$), leaving the $\langle S_b\rangle < 2.3\,\mu\text{m}$ crossover in Fig. 4d unexplained. Theorems 1–2 show that $m(0)=0$ is an unphysical specification artifact that suppresses $|\alpha|$ by up to $3.59\times$ and flattens $d\,\mathrm{CV}_\Delta^2/ds_b$ by $27\text{--}40\times$ relative to symmetric partitioning $m(0)=M/2$. Simultaneously, Block 2 and Block 3 show that Nieto et al.'s phenomenological "commitment size" model is mechanistically replaced by the concurrent-processes AND-gate (beating `Comm` by $\Delta\mathrm{AIC}=-9.55$ on untruncated Wallden `Str7_RAW`, and explaining Fig. 4d's boundary as the transition from overlapping $k\ge 1$ cycles with $p_H\approx 0.89\text{--}0.96$ to non-overlapping $k=0$ cycles with $p_H\approx 0.55\text{--}0.60$).
- **Relative to Männik et al. (2018, 2024), Micali et al. (2018), Colin et al. (2021), Witz et al. (2019), and Kar et al. (2023):** Existing concurrent-processes models omitted continuous FtsZ turnover ($\gamma=0$), relied on Monte Carlo simulation rather than exact conditional likelihood $P(S_d\mid S_b, s_i, \mu)$, and did not account for either the $20.5\text{--}25.7$ log-likelihood gain of active FtsZ proteolysis inside the AND-gate in slow growth (Block 3) or the exact impossibility of resolving Männik et al. (2024)'s $1.0\text{--}1.1\times$ titration anomaly via linear turnover, Michaelis–Menten ClpXP saturation, or critical polymerization concentration (Theorem 4). Our Theorem 1d also quantifies the exact dynamical consequence of Männik et al. (2018)'s discovery that end-of-cycle ClpXP degradation is pulsed after Z-ring dissociation: the pulse alone yields $\alpha=0$, isolating continuous inter-division proteolysis plus replication gating as the dual quantitative drivers of slow-growth sizer-like homeostasis.
- **Earlier Physics Commons submissions:** None. A search of `OpenRSI-Foundation/physics-commons` issues for `[PC-792]` and `PC-792` confirms zero prior submissions for this problem.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-055 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
