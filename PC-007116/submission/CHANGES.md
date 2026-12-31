# Revision Log for PC-007116 (Issue `#15094`)

This revision addresses every one of the three reviewer requests on Physics Commons issue `#15094`.

---

## Response to Reviewer Request 1

> *1. Please either equilibrate the Lerner configurations in Section 4 with a documented equilibration test (`equilibrate_lerner_one` in `verify.py` currently runs 1200 steps of `dt=0.01`, including cooling) or drop the word equilibrated and the conclusions that depend on equilibrium, including the temperature trends and the algebraic decay of swap acceptance.*

### Actions taken
1. **Replaced the inadequate 1200-step MD procedure with genuine Metropolis Swap Monte Carlo equilibration:** Using a verified exact Numba Swap MC implementation (`scripts/lerner_mc_fast.py`, `scripts/run_equilibration.py`; incremental energy tracking verified to $< 4\times 10^{-15}$ relative error), we equilibrated $N = 200$ particles ($\rho = 0.58$, $L = 7.0119 > 2 x_c \sigma_{\max} = 6.16$, $P(\sigma) \propto \sigma^{-3}$ on $[1.0, 2.2]$) at $p_s = 0.20$ with $n_{\rm cfg} = 24$ independent configurations per temperature ($168$ total configurations, $8\times$ larger than the previous $3$ configurations per $T$).
2. **Dropped the un-equilibrated $T = 0.30$ and $T = 0.20$ temperatures:** An explicit relaxation-time survey revealed $\tau_{1/e}^{\rm sw}(0.35) \approx 2.48\times 10^5$ sweeps and $F_\Theta(0.30\ell_0, 5\times 10^5) = +0.7773$ at $T = 0.30$, confirming that the previous 1200-step ($t = 12$) MD run was orders of magnitude out of equilibrium at low $T$. All equilibrium claims are now restricted strictly to the 7 certified equilibrated temperatures $T \in \{0.80, 0.70, 0.60, 0.55, 0.50, 0.45, 0.40\}$.
3. **Implemented and saved four quantitative equilibration tests at every reported temperature** (stored in `outputs/equil_T*.npz`, `outputs/summary_T*.json`, and live-audited by `verify.py` Section `[2.3]`):
   - **Two-sided hot-vs.-cold convergence:** 12 hot-quench replicas ($T_{\rm init} = 1.50$, $u_{\rm IS} = 5.211$) vs. 12 deep cold-annealed/re-heated replicas ($T_{\rm cold} = 0.34$ with $u_{\rm IS} = 4.748$ for $T \ge 0.45$; $T_{\rm cold} = 0.31$ with $u_{\rm IS} = 4.733$ for $T = 0.40$) strictly bracket $u_{\rm IS}^{\rm eq}(T)$ from above and below and converge to agreement within $z_{\rm hc}(u) \in [0.32, 1.24]$ and $z_{\rm hc}(u_{\rm IS}) \in [0.00, 1.47]$.
   - **Equilibration duration ratio:** $t_{\rm eq}/\tau_\alpha^{\rm sw} \in [17.6\times, 71.1\times]$ (total run $23.2\times\text{--}107\times\,\tau_\alpha^{\rm sw}$).
   - **Production stationarity:** First-half vs. second-half energy drift satisfies $z_{\rm stat} \in [0.01, 1.39]$.
   - **Two-time Time-Translation Invariance (TTI):** Waiting-time-separated $\tau_\alpha^{\rm sw}(t_{w,1})$ vs. $\tau_\alpha^{\rm sw}(t_{w,2})$ agree within $z_{\rm TTI} \in [0.27, 2.18]$.
   - **Literature benchmark:** Independent check at $T = 0.60, \sigma_{\max} = 2.22$ gives $U/N = 6.132 \pm 0.032$ and $U_{\rm IS}/N = 5.195 \pm 0.013$, consistent with Lerner (2019, `arXiv:1902.08991`: $U/N \approx 6.114$, $U_{\rm IS}/N \approx 5.21$).
4. **Recomputed Section 4 observables on the 168 certified equilibrated configurations** (and live-reverified IS quenches, extended Hessians, Woodbury identity, and static Metropolis swap acceptance in `verify.py` Section `[2.4]`):

### Old (un-equilibrated, $N=150$, 3 configs/$T$, 1200 MD steps) vs. New (certified equilibrated, $N=200$, 24 configs/$T$, $6\times 10^4\text{--}10^6$ Swap MC sweeps)

| $T$ | Old $\Delta_{\rm ref}$ | New $\Delta_{\rm ref}$ | Old $\Delta_{\rm sw}/\Delta_{\rm ref}$ | New $\Delta_{\rm sw}/\Delta_{\rm ref}$ | Old $f_{\rm neg}$ | New $f_{\rm neg}$ | Old $p_{\rm acc}$ | New $p_{\rm acc}$ ($\pm 0.0001$) | Old $\delta q_{\rm IS}(0.15)$ | New $\delta q_{\rm IS}(0.15)$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.80 | — | 0.03666 | — | 2.074 | — | 0.0570 | — | 0.1711 | — | +0.75579 |
| 0.70 | 0.03009 | 0.03095 | 1.855 | 2.049 | 0.0537 | 0.0517 | 0.162 | 0.1625 | +0.60478 | +0.69333 |
| 0.60 | — | 0.02551 | — | 2.035 | — | 0.0467 | — | 0.1534 | — | +0.61523 |
| 0.55 | 0.02205 | 0.02246 | 1.772 | 2.030 | 0.0470 | 0.0396 | 0.144 | 0.1482 | +0.42131 | +0.56040 |
| 0.50 | 0.02186 | 0.01931 | 1.807 | 1.883 | 0.0470 | 0.0341 | 0.139 | 0.1429 | +0.43789 | +0.42195 |
| 0.45 | — | 0.01616 | — | 1.924 | — | 0.0205 | — | 0.1370 | — | +0.35964 |
| 0.40 | 0.01669 | 0.01368 | 1.594 | 1.851 | 0.0403 | 0.0149 | 0.128 | 0.1305 | +0.18209 | +0.24747 |
| 0.30 | 0.01088 | *dropped (un-eq.)* | 1.693 | *dropped* | 0.0246 | *dropped* | 0.111 | *dropped* | +0.09355 | *dropped* |
| 0.20 | 0.00693 | *dropped (un-eq.)* | 1.669 | *dropped* | 0.0268 | *dropped* | 0.091 | *dropped* | +0.01513 | *dropped* |

Note the physical impact of genuine equilibration: at $T = 0.40$, true equilibration reduces $\Delta_{\rm ref}$ from $0.01669$ to $0.01368$ and cuts the unstable extended-diameter mode fraction $f_{\rm neg}$ nearly $3\times$ (from $0.0403$ to $0.0149$). Across the certified equilibrated range $T \in [0.40, 0.80]$, $p_{\rm acc}(T)$ fits the algebraic law $0.1869\,T^{0.3893}$ ($\mathrm{RMSE} = 1.95\times 10^{-4}$), $6.2\times$ more accurately than Arrhenius ($\mathrm{RMSE} = 1.21\times 10^{-3}$), while $\tau_\alpha^{\rm sw}$ grows $67.4\times$.

---

## Response to Reviewer Request 2

> *2. Please restate the conclusions of Sections 4 and 5 about the posed liquid as conjectures, or prove them: the harmonic calculation and hard-sphere Swap-MCT do not show that its mismatch vanishes for a nonzero reference rate or reproduce the behaviour of `arXiv:2610.16168` near `T=0.50` and `0.45`.*

### Actions taken
1. **Removed overclaims in `## Result`, Sections 4–5, and `## Comparison with known results`:** Deleted the claims that binary hard-sphere Swap-MCT "reproduces both the crossover peak near $T_c^{\rm ord} \simeq 0.50$ and the sharp reduction at $T = 0.45$ observed in Pica Ciamarra (2026)" and that the harmonic calculation + Swap-MCT prove asymptotic vanishing of the posed liquid's clock mismatch for $p_s^{\rm ref} > 0$.
2. **Restated all conclusions about the posed 3D liquid's asymptotic $T \to 0$ fate explicitly as Conjecture 1 (Section 4.4 and Section 5):**
   - Clearly distinguished what is mathematically proved (Theorems 1–2 for general Markov operators; Theorem 3 for intra-basin harmonic Schur-complement softening and Woodbury IS swap shift; Theorem 4 for binary hard-sphere Swap-MCT; Theorem 5 for 1D soft-FA) from what is conjectured for the posed 3D non-additive $r^{-10}$ liquid below $T_c^{\rm sw}$.
   - Explicitly noted why neither Theorem 3 nor Theorem 4 proves the asymptotic fate of the posed liquid: (i) Theorem 3 controls only the intra-basin harmonic plateau $\Delta_{\rm pl}$, leaving inter-basin activated dynamics ($\Delta_{\rm len}, \Delta_{\rm str}$ and Theorem 2c's finite-$p_s$ saddle-prefactor ratios) open; (ii) Theorem 4 is a mean-field closure on binary hard spheres whose mismatch amplitude ($\sim 10^{-2}$) is an order of magnitude smaller than the $\sim 10^{-1}$ of `2610.16168` and which omits activated hopping below $\phi_d^{\rm sw}$.
3. **Added direct equilibrated 3D Swap MC clock-mismatch measurements (`outputs/traj_T070.npz`, `outputs/traj_T060.npz`, Section 4.3):** Directly measured $\Delta\log_{10} h(0.15/0.30)$ on 48 independent equilibrated trajectories of the posed 3D liquid at $T = 0.70$ ($+0.116 \pm 0.054$ at $F = 0.65$) and $T = 0.60$ ($+0.146 \pm 0.045$ at $F = 0.65$ for $10^{-1}$ vs. $10^{-4}$; $+0.195 \pm 0.063$ vs. swap-free $p_s = 0$), presented honestly as finite-$T$ measurements above $T_c$ rather than an asymptotic proof.

---

## Response to Reviewer Request 3

> *3. Please state in the Result that for fixed `B/J` the soft-FA mismatch vanishes because swap stops accelerating at fixed `k` (both rules tend to the same relaxation time), and that in Swap-MCT Case B the faster rule never becomes slow, so neither is a probe-independence limit with swap speedup at large time-scale separation.*

### Actions taken
1. **Added explicit statements directly in `## Result` (items 4, 5, and the synthesis paragraph):**
   - Explicitly stated in item 5 that for **fixed $B/J > 0$ at fixed wavevectors $k_1, k_2$** in the 1D soft-FA KCM, $|\Delta\log_{10} h|$ vanishes as $O((\tau_\alpha/\tau_\beta)^{-B/J})$ **specifically because swap stops accelerating relaxation at fixed $k$**—both rules converge to the exact same single-excitation diffusive relaxation time ($\mathrm{sp}(k_1) = \tau_0(k_1)/\tau_{10}(k_1) = 1 + O(e^{-B/T}) \to 1$, dropping to $1.00001$ for $B/J = 2$ and $1.01329$ for $B/J = 1$ at $J/T = 7$).
   - Explicitly stated in item 4 that in **Swap-MCT Case B** ($r_{\rm ref} = 0$ vs. $r_{\rm sw} > 0$ as $\phi \uparrow \phi_d^{\rm ord}$), the **faster rule never becomes slow** ($\tau_{\rm sw}(\phi_d^{\rm ord}) \approx 38.5 = \mathcal{O}(1)$ while $\tau_{\rm ref} \to \infty$).
   - Added a dedicated synthesis paragraph in `## Result` stating explicitly that **neither fixed-$B/J$ soft-FA at fixed $k$ nor Swap-MCT Case B is a probe-independence limit with swap speedup at large time-scale separation for both rules**, and contrasting them with Swap-MCT Case A (both rules slow down with finite saturated speedup $\mathrm{sp}_\infty \approx 873$ and vanishing $O(\tau_\alpha^{-1})$ mismatch) and fixed-$B/T$ soft-FA (both rules slow down with persistent finite speedup $\mathrm{sp}_\infty(k_1) = 2.39566$, $\mathrm{sp}_\infty(k_2) = 1.64005$, and strictly nonzero mismatch $-0.164021$ / $-0.147480$).
2. **Upgraded `verify.py` Sections `[3.3]` and `[4]`** to print and assert both speedup collapse (`sp(k1) - 1 < 1e-4` for $B/J = 2$, `< 0.02` for $B/J = 1$) in soft-FA and non-slow $\tau_{\rm sw} = 38.48 < 45$ in Swap-MCT Case B.
