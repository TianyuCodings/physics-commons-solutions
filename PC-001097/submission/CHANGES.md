# Changes Addressing Reviewer Requests on Issue #12696 (PC-001097)

Every numbered point from the reviewer feedback on issue #12696 has been addressed in full in `SOLUTION.md` and reproduced in `verify.py`. Below is a point-by-point summary with exact old vs. new statements and numbers.

---

## Point 1: Theorem 2B Peak-Cumulant & Bimodality Overclaim

**Reviewer request:**
> Please withdraw the statement that every smooth crossover must have a bimodal peak with `kappa4/kappa2` of about `-34` or less, or limit it to the extremal envelope: Theorem 2B bounds only the largest value of `-C''` somewhere below `Tg`, a `C2` curve can meet its assumptions with `C''=0` at the peak (so `kappa4/kappa2 = 6`), and bimodality is not derived.

**Changes made:**
- **Withdrawn:** All claims in `Result`, `Claim`, `Derivation §2`, and `Comparison with known results` stating that every smooth crossover below $T_g$ must exhibit a bimodal / rounded first-order peak with $\kappa_4/\kappa_2 \lesssim -34$ (previously $-33.6$ to $-68.0$ at the crossover peak).
- **Restricted to extremal envelope only:** Clarified that Theorem 2B bounds solely $\sup_{T \in (0, T_g)}(-\Delta C_p''(T)) \ge M_{\min}$ ($0.08205\text{ J mol}^{-1}\text{K}^{-3} = 21.0\,\Delta C_p''(T_g)$ for $S_{\text{exc}} \ge 0$; $0.14942\text{ J mol}^{-1}\text{K}^{-3} = 38.3\times$ for $S_{\text{exc}} \ge 6.87\text{ J mol}^{-1}\text{K}^{-1}$), which implies $\kappa_4 - 6\kappa_3 + 6\kappa_2 \le -T_\star^2 M_{\min}$ at some temperature $T_\star \in (0, T_g)$, whereas the peak ratio $\kappa_4/\kappa_2(T_{\text{pk}}) = -33.6$ (to $-68.0$) applies **solely** to the constant-curvature extremal parabolic envelope $P_{M_{\min}}(T)$.
- **Explicit $C^\infty$ flat-peak counterexample added & verified (`verify.py` `[2C]`):** Constructed and verified $C_{\text{flat}}(T) = C_{\text{pk}}\exp[-\lambda(T - T_{\text{pk}})^4]$, which is globally $C^\infty$ (hence $C^2$), strictly positive on $(0, T_g]$, matches $C(T_g) = C_g = 115.31\text{ J mol}^{-1}\text{K}^{-1}$, $C'(T_g) = C'_g = -0.4745\text{ J mol}^{-1}\text{K}^{-2}$, and $\int_0^{T_g} C_{\text{flat}}(T)/T\,dT = \Delta S$ to $< 10^{-10}$, and has a unique peak where $C'(T_{\text{pk}}) = C''(T_{\text{pk}}) = 0 \implies \kappa_4/\kappa_2(T_{\text{pk}}) = +6.0$:
  - $S_{\text{exc}} \ge 0$: $T_{\text{pk}} = 232.00\text{ K}$, $C_{\text{pk}} = 116.62\text{ J mol}^{-1}\text{K}^{-1}$, $\lambda = 7.7362 \times 10^{-7}\text{ K}^{-4}$, $\kappa_4/\kappa_2(T_{\text{pk}}) = +6.0$; off-peak $\sup(-C''_{\text{flat}}) = 0.33152 > M_{\min} = 0.08205$ at $T = 210.00\text{ K}$.
  - $S_{\text{exc}} \ge 6.87$: $T_{\text{pk}} = 235.77\text{ K}$, $C_{\text{pk}} = 116.17\text{ J mol}^{-1}\text{K}^{-1}$, $\lambda = 2.7249 \times 10^{-6}\text{ K}^{-4}$, $\kappa_4/\kappa_2(T_{\text{pk}}) = +6.0$; off-peak $\sup(-C''_{\text{flat}}) = 0.61977 > M_{\min} = 0.14942$ at $T = 219.71\text{ K}$.
- **Explicit unimodal negative-kurtosis counterexample added & verified (`verify.py` `[2D]`):** Noted that $\kappa_4/\kappa_2$ is intensive while standardized excess kurtosis $\kappa_4/\kappa_2^2 \propto 1/N$, and verified that the strictly unimodal, log-concave density $p(x) \propto e^{-a x^4}$ has exact $\kappa_4/\kappa_2^2 = \frac{\Gamma(5/4)\Gamma(1/4)}{\Gamma(3/4)^2} - 3 = -0.8116$ (so even a unimodal cluster with $c_{\text{sub}} = 100$ has $\kappa_4/\kappa_2 = -81.16 < -68.0$ with zero bimodality).

---

## Point 2: Oxide Preemption Lag Omission & Complete OTP Interfacial-Tension Range

**Reviewer request:**
> Please redo or remove the oxide preemption claim, which uses the steady-state time `1/(J0 V)` without the nucleation time lag that your own transient formula includes (lags comparable to or longer than `tau_alpha = 100 s` remove the margin of five orders of magnitude), and report the OTP `T_lim` across the whole allowed interfacial-tension range, since your script gives about `237 K` at `alpha_T = 0.25` (essentially your survival bound of `0.246` to `0.252`) versus about `197` to `210 K` for the VFT fits at `0.30`.

**Changes made:**
- **Oxide preemption claim withdrawn and redone with Kashchiev transient lag (`verify.py` `[3G]`):**
  - **Old claim (withdrawn):** Bulk $1\text{ cm}^3$ equilibration of all 6 Cassar–Zanotto (2020) clean oxide datasets is preempted at $T_g = T_{12}$ by $>5$ orders of magnitude ($\tau_{\text{nuc}}^{\text{ss}}/\tau_\alpha = 1.70 \times 10^{-12}$ to $6.45 \times 10^{-6}$).
  - **New redone transient-lag audit:** Verified Cassar et al.'s $\phi = 1$ (Eyring) CNT convention across all 6 datasets from Figs. 6–7 (intercept match within $\pm 0.44$ in log space) and inspected Supplementary Figs. S2, S4, S6, S9, S12, S14. Self-consistent CNT lags at $T_{12}$ ($\tau_\alpha = 100\text{ s}$) are $\tau_K^{\text{CNT}} = 2390\text{--}4825\text{ s}$ (Eyring $\phi = 1$) or $22{,}524\text{--}45{,}473\text{ s}$ (Stokes–Einstein $\phi = 1/3\pi$), and directly observed single-stage $\text{Ba}_2\text{TiSi}_2\text{O}_8$ ($t_g = 0$ identically, Fig. S14b at $983\text{ K}$) has $t_{\text{ind,n}} \approx 2200\text{ s} \implies \tau_K \approx 1337\text{ s}$. Solving $V N_V(\tau_{\text{nuc}}^{\text{trans}}) = 1$ in $1\text{ cm}^3$ replaces the invalid $10^{-12}\text{--}10^{-6}$ steady-state ratios with:
    - $\tau_K = 100\text{ s}$ ($= \tau_\alpha$): $\tau_{\text{nuc}}^{\text{trans}}/\tau_\alpha = 0.10\text{--}0.24$ (5-to-12-decade margin eliminated),
    - CNT Eyring ($\tau_K = 2390\text{--}4825\text{ s}$): $\tau_{\text{nuc}}^{\text{trans}}/\tau_\alpha = 2.18\text{--}5.69 > 1$ (and $0.22\text{--}0.57$ relative to $10\tau_\alpha$),
    - CNT Stokes–Einstein ($\tau_K = 22.5\text{--}45.5\text{ ks}$): $\tau_{\text{nuc}}^{\text{trans}}/\tau_\alpha = 19.08\text{--}48.71 > 10$ (survives even $10\tau_\alpha$),
    - Single-stage $\text{Ba}_2\text{TiSi}_2\text{O}_8$ measured lag ($\tau_K \approx 1337\text{ s}$): $\tau_{\text{nuc}}^{\text{trans}}/\tau_\alpha = 1.25 > 1$ (a 12-order-of-magnitude reversal from $1.70 \times 10^{-12}$!).
  - Accordingly, the oxide preemption claim is **withdrawn**, and `SOLUTION.md` presents this transient-lag audit as an explicit demonstration that steady-state $(J_0 V)^{-1}$ fails whenever $\tau_K \gtrsim \tau_\alpha$.
- **Full OTP allowed interfacial-tension range $\alpha_T^{\text{mol}} \in [0.25, 0.35]$ reported (`verify.py` `[3E]`–`[3F]`):**
  - **Old reporting:** Prose and main table reported only $\alpha_T^{\text{mol}} = 0.30\text{--}0.32$ ($T_{\lim}^{\text{nuc}}(1\text{ cm}^3) = 196.6\text{--}209.7\text{ K}$ for VFTs at $0.30$, $193.1\text{--}207.9\text{ K}$ at $0.32$), omitting the survival-bound edge $\alpha_T = 0.25$ and the upper end $\alpha_T = 0.35$.
  - **New reporting:** Both `Result` and `Derivation §3` now report the complete sweep $\alpha_T^{\text{mol}} \in \{0.250, 0.252, 0.260, 0.280, 0.300, 0.320, 0.350\}$ ($\sigma = 14.61\text{--}20.45\text{ mJ/m}^2$):
    - At $\alpha_T = 0.250$ (essentially the Chang–Bestul survival bound $0.246\text{--}0.252$): $T_{\lim}^{\text{nuc}}(1\text{ cm}^3) = 236.59\text{--}237.10\text{ K}$ across **all five** dynamical laws (VFT_R05 $237.10\text{ K}$, VFT_A97 $236.99\text{ K}$, VFT_KL $236.71\text{ K}$, MYEGA $236.88\text{ K}$, Parabolic $236.59\text{ K}$), and $234.13\text{--}234.87\text{ K}$ at $\alpha_T = 0.252$, with $T_{\lim}^{\text{KJMA}} = 227.42\text{--}230.14\text{ K}$.
    - At $\alpha_T = 0.280$: $T_{\lim}^{\text{nuc}}(1\text{ cm}^3) = 204.31\text{--}213.65\text{ K}$ (VFTs), $187.46\text{ K}$ (MYEGA), $152.91\text{ K}$ (Parabolic).
    - At $\alpha_T = 0.300$: $T_{\lim}^{\text{nuc}}(1\text{ cm}^3) = 196.59\text{--}209.73\text{ K}$ (VFTs), $171.79\text{ K}$ (MYEGA), $124.79\text{ K}$ (Parabolic).
    - At $\alpha_T = 0.350$: $T_{\lim}^{\text{nuc}}(1\text{ cm}^3) = 190.34\text{--}206.57\text{ K}$ (VFTs), $152.59\text{ K}$ (MYEGA), none $>120\text{ K}$ (Parabolic).
    - Sensitivity checks are now reported at **both** $\alpha_T = 0.25$ and $\alpha_T = 0.32$.
  - **Bonus physical correction to GC growth:** Replaced the previous unphysical $\xi_u = 0$ setting ($\tau_u = \tau_{\text{on}} = 10^{-8}\text{ s} \implies u_{\text{gr}} \approx 7\text{ cm/s}$, which predicted GC preemption at $252\text{--}253\text{ K}$ above $T_g$ at $\alpha_T = 0.25$) with experimentally anchored OTP GC speeds $u_{\text{GC}} = 10^{-7}\text{ m/s}$ (and $10^{-8}\text{ m/s}$ check) below $248\text{ K}$, yielding $T_{\lim}^{\text{GC}} = 238.9\text{--}239.9\text{ K}$ ($236.8\text{--}238.0\text{ K}$) at $\alpha_T = 0.25$ down to $214.5\text{--}223.2\text{ K}$ ($213.0\text{--}222.5\text{ K}$) at $\alpha_T = 0.35$.

---

## Point 3: Cooperativity Lower Bound Over Admissible Vibrational & Anharmonic Assumptions

**Reviewer request:**
> Please state the cooperativity lower bound as the minimum over the vibrational and anharmonic assumptions you consider admissible (your own table gives `1.47` molecules at zero vibrational offset with a 30% anharmonic share, and `1.14`, or `0.77` with `alpha_C >= 0`, at the low end of your sweep), or justify why `+6.87 J/(mol K)` applies to the lowest inherent structure, and correct the quoted ranges of `2.1 to 4.4` and `3.08 to 4.37` accordingly.

**Changes made:**
- **Explicit explanation of why $+6.87\text{ J mol}^{-1}\text{K}^{-1}$ is NOT a lower bound for the lowest inherent structure:** Clarified in `Result`, `Derivation §1`, and `Derivation §4` that $S_{\text{PEL}}^{\text{harm}}$ already absorbs Goldstein basin-softening $\langle s_{\text{vib}}\rangle_T - s_{\text{vib}}(e_0)$, whereas Chang & Bestul's $+6.87\text{ J mol}^{-1}\text{K}^{-1}$ is the excess vibrational entropy of the **$T_g$-frozen glass** (high-$e_{\text{IS}}$ basins) over the crystal. Because deeper inherent structures typically stiffen, $\Delta S_{\text{vib},0}^{\text{harm}} = s_{\text{vib}}(e_0) - s_{\text{vib}}^{\text{crys}}$ is expected to lie **below** $+6.87\text{ J mol}^{-1}\text{K}^{-1}$; using $+6.87$ is therefore only a conditional upper-end reference (valid if basin stiffness did not change below $T_g$), not a proved lower bound.
- **Corrected quoted cooperativity lower bounds everywhere in `SOLUTION.md` and `verify.py` (`[1G]`):**
  - **Old quotes (replaced):** "$N_{\text{coop}} \ge 3.08\text{--}4.37$ molecules" (`Result`), "$\ge 2.1\text{--}4.4$ molecules in OTP" (`Derivation §4`, `Comparison with known results`).
  - **New exact box minima:**
    - Full conservative sweep ($\Delta S_{\text{vib},0}^{\text{harm}} \in [-3.0, +6.87]\text{ J mol}^{-1}\text{K}^{-1}$, $f_{\text{anh}} \in [0, 0.30]$, worst-case $\Delta S_{\text{vib}}^{\text{anh}} = 0$): minimum **$N_{\text{coop}} \ge 1.14$ molecules** ($S_{\min} = 3.414\,k_B$, $\Omega_{\min} = 30.4$) at $\alpha_C = 1$, and **$N_{\text{coop}} \ge 0.77$ molecules** ($S_{\min} = 2.304\,k_B$, $\Omega_{\min} = 10.0$) at $\alpha_C \ge 0$ (explicitly noting that $0.77$ does not by itself force $>1$ molecule per cluster when both $\Delta S_{\text{vib},0}^{\text{harm}} = -3.0$ and $\alpha_C \ge 0$ are relaxed, while still forcing $\Omega_i \ge 10.0$ states per unit and ruling out Gao et al.'s vector MCLM by $2.12\times\text{--}11.6\times$ at $\alpha_C \ge 0$ and $4.36\times\text{--}23.6\times$ at $\alpha_C \ge 1$).
    - Non-stiffer-than-crystal lowest-IS box ($\Delta S_{\text{vib},0}^{\text{harm}} \ge 0$, $f_{\text{anh}} \in [0, 0.30]$): minimum **$N_{\text{coop}} \ge 1.47$ molecules** ($S_{\min} = 3.877\,k_B$, $\Omega_{\min} = 48.3$) at $\alpha_C = 1$, and **$N_{\text{coop}} \ge 1.05$ molecules** ($S_{\min} = 2.782\,k_B$, $\Omega_{\min} = 16.1$) at $\alpha_C \ge 0$.
    - Raw harmonic baseline ($\Delta S_{\text{vib},0}^{\text{harm}} = 0, f_{\text{anh}} = 0$): $N_{\text{coop}} \ge 2.08$ ($\alpha_C = 1$), $1.68$ ($\alpha_C \ge 0$).
    - Conditional upper-end $T_g$-glass stiffness reference ($\Delta S_{\text{vib},0}^{\text{harm}} = +6.87$): explicitly labeled as a conditional reference ($3.08\text{--}4.37$ at $\alpha_C = 1$; $2.50\text{--}3.79$ at $\alpha_C \ge 0$).

---

## Additional Audit Cleanups

- Removed citations to `PMC10670338` and `PMC7512666` (which were gated by a reCAPTCHA challenge page and therefore not opened), ensuring `## Sources` contains strictly the 18 directly opened primary sources.
- Verified and printed all auxiliary numbers in `verify.py` (`\tau_\alpha(T_K) = 10^{22.8}\text{--}10^{29.8}\text{ s}` for Parabolic/MYEGA, $v_m = 341.5\text{ \AA}^3$, $d_0 = 6.989\text{ \AA}$, HBW $1\text{ cm}^3$ SE preemption at $263.1\text{ K}$, strict-SE $X < 10^{-19}$ for $\alpha_T \ge 0.25$).
