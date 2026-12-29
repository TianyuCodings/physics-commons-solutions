# Revision Log (`CHANGES.md`) — Addressing Issue `#11802` Reviewer Requests

This revision addresses every point raised in the reviewer comment on Physics Commons issue `#11802` (`issuecomment-8170109621`). Every updated calculation and assertion is reproduced by `verify.py` (exit code 0, runtime ~117 s).

---

## Reviewer Request 1: Redo Theorem 3 Evidence / Withdraw Uniqueness & Separable 24 GeV Blowup Claim

### Reviewer critique
1. In separable momentum space ($e^{-(p/\Lambda)^6}$), the jump to $62.7^\circ$ at $\Lambda = 24\text{ GeV}$ is the side of a pole near $23.9\text{ GeV}$ ($\det M_3$ changes sign; phase returns to $25^\circ$ at $26\text{ GeV}$), with another mesh-sensitive excursion near $27\text{ GeV}$.
2. In coordinate space, the old test set $C_0 = 0$ (LO unrenormalized: $\delta_{^3S_1}(30\text{ MeV})$ jumped between $5^\circ$ and $176^\circ$). Needs LO renormalized, many cutoffs separating poles from genuine growth, and a complete argument — or withdrawal of exponential non-renormalizability and 2-CT uniqueness.

### What was withdrawn / narrowed
1. **Withdrawn: "minimal 2-CT counting is the *unique* UV-renormalizable counting as $\Lambda \to \infty$ ($R_c \to 0$)."**
   - Adding extra counterterms purely in the attractive eigenchannel (e.g., $C_4 k^4$ fitted to $\delta_1(k_3)$, not to $\epsilon_1$) does not divide by the repulsive-channel Wronskian $\delta$ and remains UV-renormalizable (`arXiv:2510.15789` Sec. III.C), as do finite-cutoff countings ($\Lambda \sim \Lambda_b$).
   - Theorem 3 is now precisely scoped to **exponential UV non-renormalizability of the local 3-CT $(C_0, D_2, D_{SD}/E_{PF})$ scheme when calibrated to $(\delta_1(k_1), \delta_1(k_2), \epsilon(k_2))$** as $R_c \to 0$.
2. **Retracted: identifying $\Lambda = 24\text{ GeV}$ in separable momentum space as an exponential divergence.**
   - We explicitly confirm the reviewer's finding: $\Lambda_E \approx 23.89\text{ GeV}$ is an isolated GEC pole ($\det_{\rm norm}$ flips sign from $-1.31\times 10^{-26}$ at $23.8\text{ GeV}$ to $+3.79\times 10^{-27}$ at $24.0\text{ GeV}$; $\delta_{^3S_1}^{(3\text{-CT})}(150)$ returns to $25.011^\circ$ at $26.0\text{ GeV}$), followed by a limit-cycle / paired-GEC pole near $27.1\text{ GeV}$.
   - We also diagnosed why the old separable code was mesh-sensitive near $27\text{ GeV}$: `make_sep_grid` truncated at $p_{\max} = 1.7\Lambda$ ($\exp(-1.7^6) = 3.3\times 10^{-11} \gg |\delta_{\rm norm}|$) and `V1pi_3S1_p` used unclustered Gauss–Legendre angular quadrature that under-resolved the forward OPE peak ($m_\pi^2/(2p^2) \sim 10^{-5}$). Fixing both ($p_{\max} = 2\Lambda$, $\exp(-64)=1.6\times 10^{-28}$, clustered angular quadrature, $N=350, 500$) and scanning past the $27.1\text{ GeV}$ pole to the **off-pole local maximum of $|\det M_3|$ at $\Lambda = 29\text{--}32\text{ GeV}$** shows mesh-converged off-pole crossover onset:
     - $29\text{ GeV}$: 3-CT $= 17.225^\circ$ ($N=350$) $\to 17.176^\circ$ ($N=500$), `ud1` $= +16.67 \to +16.76$ (2-CT $= 25.950^\circ$).
     - $32\text{ GeV}$: 3-CT $= 13.974^\circ$ ($N=350$) $\to 13.685^\circ$ ($N=500$), `ud1` $= +22.88 \to +23.43$ (2-CT $= 25.950^\circ$).
   - We explicitly note that because $r_{\min}(\Lambda) = (a_{3R}/\Lambda^2)^{1/3}$ reaches only $0.072\text{ fm}$ at $30\text{ GeV}$, separable momentum space only probes the *onset* of the crossover before float64 cancellation limits ($\delta_{\rm norm} \sim 10^{-13}$), so the multi-decade exponential divergence proof is established in GEC-free smooth local coordinate space rather than separable momentum space.

### Complete redone evidence for Theorem 3 (with LO renormalized & normalization bug fixed)
1. **Bug fix discovered during audit**: Old `verify.py` line 740 used `fac = -k / np.cos(2*eps)` instead of `-1.0 / (k * np.cos(2*eps))` for $F_l = kr j_l(kr)$ normalization, which inflated `unit_3CT_shift` by $k_{150}^2 / k_{50}^2 = 3.0$ and broke physical TPE cancellation. Fixing this yields exact algebraic agreement with our new closed-form identity $\partial\delta_1(k_3)/\partial\epsilon(k_2) = \mathcal{O}(1) + 2\frac{f_C(k_2)f_C(k_3)}{P_2(k_2)}\frac{\gamma(k_3)-L_{k_1,k_2}[\gamma](k_3)}{\delta(k_2)}$ ($5.2\times 10^{-8}$ at $R_c \ge 0.10\text{ fm}$) and enables direct physical $Q^2$ TPE comparison of 3-CT vs. 2-CT.
2. **Renormalized smooth local $^3S_1\text{--}^3D_1$ (Check 3A)**: Across 14 radii spanning 5 limit-cycle branches ($R_c \in [0.038, 0.25]\text{ fm}$) with $C_0(R_c)$ fitted via `brentq` so $\delta_{^3S_1}^{\rm LO}(30\text{ MeV}) = 76.550^\circ$ exact at every radius (zero poles inside every branch: $|a_0|^2 \gg 0$, $\delta_{\rm norm}$ constant sign):
   - Minimal 2-CT $Q^2$ $\delta_{^3S_1}(150\text{ MeV})$ stays locked at $25.94^\circ$ (spread $0.08^\circ$ for $R_c \le 0.11\text{ fm}$).
   - 3-CT stays on a false plateau for $R_c \ge 0.11\text{ fm}$ ($25.26^\circ \to 26.10^\circ$, $|\text{ud1}| \le 0.45$), then explodes across successive branch peaks:
     - Old (unrenormalized $C_0=0$, 5 radii, $3\times$ bug): $+1.11$ ($0.15$) $\to -3.81$ ($0.10$) $\to +23.15$ ($0.075$) $\to -212.9$ ($0.055$) $\to -1709.9$ ($0.045$).
     - New (LO renormalized, fixed `fac`, 14 radii across 5 branches + full physical $Q^2$ TPE): branch peaks $|\text{ud1}| = 0.45$ ($0.110\text{ fm}$, 3-CT $= +26.10^\circ$) $\to 7.61$ ($0.0712\text{ fm}$, $+21.94^\circ$) $\to 125.6$ ($0.0508\text{ fm}$, $+91.66^\circ$) $\to 2609.8$ ($0.0380\text{ fm}$, **$-1340.1^\circ$** vs. 2-CT $= 25.944^\circ$), verified by dual ODE tolerance (`rtol=1e-13` vs `1e-11`, rel. diff $5.7\times 10^{-3}$) and $r_0$-independence ($5.3\times 10^{-3}$).
   - **Single continuous fixed-$n_D$ branch** ($R_c = 0.0680 \to 0.0579 \to 0.0493 \to 0.0420\text{ fm}$, ZERO branch jumps, $\delta_{\rm norm} < 0$ everywhere): `ud1` grows smoothly $+7.6 \to -4.6 \to -36.1 \to -117.5$ while 2-CT converges monotonically $25.925^\circ \to 25.934^\circ$.
3. **Renormalized $^3P_2\text{--}^3F_2$ via cancellation-free variational ODE (Check 3B)**:
   - Audit of 3-energy finite-difference in $^3P_2\text{--}^3F_2$ revealed that the old $+101.1$ at $R_c = 0.015\text{ fm}$ (with $C_0=0$) suffered from 14-digit float64 subtraction cancellation in $\gamma(k_3)-L[\gamma]$ because $R_c^4$ is $6^4\times$ smaller at $6\times$ smaller $R_c$.
   - Implementing the exact cancellation-free variational ODE for $a_2 = (\partial_{k^2}^2\theta_A)/(s_1/s_0)$ (verified against direct `ud1` in $^3S_1\text{--}^3D_1$ with exact constant ratio $|\text{ud1}/a_2| \approx 2.30$ and `rtol` error $\le 10^{-10}$) cleanly penetrates $s_1/s_0 = 3.0\times 10^{-21}$ in renormalized $^3P_2\text{--}^3F_2$ ($a_1^{\rm LO} = -0.04\text{ fm}^3$):
     - $a_2 = +1.06\times 10^{-2}$ ($0.0547\text{ fm}$) $\to +3.25\times 10^{-2}$ ($0.0226$) $\to -0.358$ ($0.0136$) $\to +2.41$ ($0.0100$) $\to -21.3$ ($0.0080$) $\to -82.4$ ($0.0068$) $\to -177$ ($0.0058\text{ fm}$), with dual-tolerance agreement $\le 2\times 10^{-8}$ and $r_0$-independence $\le 1\times 10^{-3}$, confirming the $16{,}700\times$ blowup at the expected $\sim 6\text{--}7\times$ smaller radius $R_{c,\rm crit} \propto a_{3R}$.

---

## Reviewer Request 2: Report Cutoff-Independence Failures & Narrow Cutoff Domain

### Reviewer critique
With the stated EFT estimate $(k/600\text{ MeV})^4 |\delta|$ at $E_{\rm lab} = 100\text{ MeV}$, the old domain $R_c \in (0, 0.30\text{ fm}]$ fails in $\epsilon_1$ ($0.42^\circ$ vs. $0.03^\circ$), $\epsilon_2$ ($0.53^\circ$ vs. $0.05^\circ$), and $^3F_2$ ($0.030^\circ$ vs. $0.017^\circ$), and the table left those three estimates blank.

### How this was addressed
1. **Explicit reporting of all failures on the old domain $R_c \in (0, 0.30\text{ fm}]$**: Using a dense 16-radius scan $R_c \in [0.01, 0.30]\text{ fm}$ (measuring true peak-to-peak cutoff variation, not just two endpoints!) and filling in **every** blank EFT estimate (reporting both $|\delta_{\rm emp}|$ and $|\delta_{Q^3}|$ bounds), we explicitly report in `SOLUTION.md` and assert in `verify.py` that $R_c \in (0, 0.30\text{ fm}]$ fails in **five** channels at $100\text{ MeV}$ plus deuteron $\eta_d, Q_d$:
   | Channel (100 MeV) | EFT Est. (Emp / $Q^3$) | Old Endpoint $[R_{\min}, 0.30]$ | Dense P2P $[0.01, 0.30\text{ fm}]$ | New P2P $[0.01, 0.06\text{ fm}]$ |
   |---|---|---|---|---|
   | $^3S_1$ | $0.730^\circ / 0.734^\circ$ | $0.067^\circ$ | $0.0838^\circ$ (Pass) | **$0.0014^\circ$** (Pass $520\times$) |
   | $^3D_1$ | $0.209^\circ / 0.214^\circ$ | $0.214^\circ$ | $0.2535^\circ$ (**Fail**) | **$0.0001^\circ$** (Pass $>1000\times$) |
   | $\epsilon_1$ | $0.0389^\circ / 0.0310^\circ$ | $0.423^\circ$ *(was blank)* | $0.4988^\circ$ (**Fail $13\times$**) | **$0.0004^\circ$** (Pass $78\times$) |
   | $^3P_2$ | $0.186^\circ / 0.188^\circ$ | $0.070^\circ$ | $0.0722^\circ$ (Pass) | **$0.0015^\circ$** (Pass $124\times$) |
   | $^3F_2$ | $0.0127^\circ / 0.0169^\circ$ | $0.030^\circ$ *(was blank)* | $0.0345^\circ$ (**Fail $2.7\times$**) | **$0.0012^\circ$** (Pass $10.6\times$) |
   | $\epsilon_2$ | $0.0433^\circ / 0.0501^\circ$ | $0.532^\circ$ *(was blank)* | $0.6072^\circ$ (**Fail $14\times$**) | **$0.0210^\circ$** (Pass $2.1\times$) |
   | $^3P_0$ | $0.149^\circ / 0.167^\circ$ | $0.064^\circ$ | $0.0737^\circ$ (Pass) | **$0.0014^\circ$** (Pass $106\times$) |
   | $^1S_0$ (4-CT) | $0.436^\circ / 0.453^\circ$ | $0.48^\circ$ | $0.5825^\circ$ (**Fail**) | **$0.1258^\circ$ ($0.151^\circ$ ext.$\to 0$)** (Pass $2.9\times$) |
   | Deuteron max rel. | $0.28\%$ ($(m_\pi/600)^4$) | *(unreported)* | $1.28\%$ (**Fail**) | **$0.009\%$** (Pass $30\times$) |
2. **Physical explanation**: Derived the peak radius $r_{\rm peak} = \frac{4}{81} a_{3R}$ of the UV-finite $A\text{--}R$ $V_{2\pi}^{(3)}$ integrand $r^{-9/2}e^{-2\sqrt{a_{3R}/r}}$: $0.429\text{ fm}$ in $^3S_1\text{--}^3D_1$ and **$0.0714\text{ fm}$ in $^3P_2\text{--}^3F_2$**.
3. **Narrowed universal cutoff domain**: Narrowed the claimed universal domain from $R_c \in (0, 0.30\text{ fm}]$ to **$R_c \in (0, 0.06\text{ fm}]$** ($\Lambda \gtrsim 3.3\text{ GeV}$; noting the wider channel-specific domain $R_c \in (0, 0.13\text{ fm}]$ for $^3S_1\text{--}^3D_1, ^3P_0, ^1S_0$), and verified in `verify.py` Check 4D that **every** channel passes the strict $(\max(k, m_\pi)/600\text{ MeV})^4|\delta|$ criterion (all 9 channels at $100\text{ MeV}$ / $^3D_2$ at $50\text{ MeV}$, all triplet channels at $50, 100, 150\text{ MeV}$, and all four deuteron observables).

---

## Reviewer Request 3: Match Exceptional-Cutoff-Free Claim to Regulator & Fit Conditions Actually Used

### Reviewer critique
Theorem 1 used a smooth local momentum-space regulator and its Step 3 proved $\det M_2 \neq 0$ only for a 2-CT fit to the eigenphase sum $\delta_1+\delta_2$, whereas Check 4 used a coordinate-space boundary condition with an energy-dependent counterterm fitting the single bar phase $\delta_{^3S_1}$ or $\delta_{^3P_2}$ (whose $C_0$ response $\propto a_1^2\cos^2\epsilon - a_2^2\sin^2\epsilon$ was not shown nonzero).

### How this was addressed
1. **Explicitly split Theorem 1A (momentum space) and Proposition 1B (coordinate-space BC actually used in Check 4)**:
   - **Theorem 1A**: Clearly distinguishes unconditional algebraic positivity for uncoupled waves and coupled **eigenphase-sum** fits ($\det M_2^{\rm sum} \propto \|\vec a_0(k_1)\|^2 \|\vec a_0(k_2)\|^2 > 0$) from the conditional criterion $|\frac{a_{0,2}(k)}{a_{0,1}(k)}\tan\epsilon(k)| \neq 1$ for **single-bar-phase** fits (explicitly stating that single-bar-phase positivity is *not* unconditionally guaranteed for arbitrary potentials/energies, while proving cutoff-independent convergence of $a_{0,2}/a_{0,1}$ and $\epsilon$ for renormalized LO interactions).
   - **Direct Theorem-1A momentum-space NLO ($Q^2$) calculations added (Check 1F)**: Computed $Q^2$ phase shifts directly with the Theorem-1A local Gaussian momentum-space regulator across $\Lambda = 1\text{--}4\text{ GeV}$ in $^3P_0$ ($9.92^\circ \to 9.36^\circ\text{--}9.44^\circ$ vs. coordinate $R_c\to 0$ limit $9.31^\circ$) and coupled $^3S_1\text{--}^3D_1$ (at $4\text{ GeV}$: eigenphase sum $[43.51^\circ, -14.89^\circ, 2.91^\circ]$ vs. coordinate $[43.48^\circ, -14.85^\circ, 2.91^\circ]$; single phase $[41.68^\circ, -15.00^\circ, 3.36^\circ]$ vs. coordinate $[41.69^\circ, -14.96^\circ, 3.35^\circ]$), confirming $|\beta_{\rm norm}| \le 1.3\times 10^{-9}$ and $|\frac{a_{0,2}}{a_{0,1}}\tan\epsilon| \le 7.35\times 10^{-3} \ll 1$.
   - **Proposition 1B (Coordinate-Space BC actually used in Check 4, audited in Check 1G)**: Proved unconditionally GEC-free (with zero factorizable zeros) for all uncoupled channels ($^3P_0, ^1S_0$) and for coupled **eigenphase-sum** fits (including $B_d$ with $m_N\partial E_d/\partial\beta_A > 0$, verified $\ge 0.360 > 0$). For the single-bar-phase fits in Check 4, stated the exact conditional criterion $|\frac{a_2}{a_1}\tan\epsilon| \neq 1$ and audited it numerically over $R_c \in [0.005, 0.30]\text{ fm}$: $\le 6.21\times 10^{-3}$ in $^3S_1\text{--}^3D_1$ ($50\text{ MeV}$) and $\le 8.37\times 10^{-4}$ in $^3P_2\text{--}^3F_2$ ($25, 50\text{ MeV}$).
2. **Added unconditionally GEC-free eigenphase-sum $Q^3$ results alongside single-phase fits (Check 4C & 4D)**:
   - Deuteron ($Q^3$, $R_c=0.02\text{ fm}$): eigenphase sum gives $\eta_d = 0.02531$, $A_S = 0.88425\text{ fm}^{-1/2}$, $r_m = 1.9632\text{ fm}$, $Q_d = 0.2686\text{ fm}^2$ (vs. single-phase $0.02531, 0.88461, 1.9640, 0.2688$).
   - Scattering ($Q^3$, $100\text{ MeV}$): eigenphase sum gives $[43.41^\circ, -12.61^\circ, 1.79^\circ]$ in $^3S_1\text{--}^3D_1$ and $[10.92^\circ, 0.99^\circ, -2.95^\circ]$ in $^3P_2\text{--}^3F_2$ (vs. single-phase $[43.24^\circ, -12.62^\circ, 1.83^\circ]$ and $[11.07^\circ, 0.99^\circ, -2.95^\circ]$).
