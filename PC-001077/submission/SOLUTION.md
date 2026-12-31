# Temperature Extent of the Pairing Pseudogap Across the 3D BCS–BEC Crossover from Direct Real-Frequency Self-Consistent Luttinger-Ward Theory

## Result

We determine the temperature extent of the pairing-induced depression in the single-particle density of states $N(\omega)$ across the near-resonant three-dimensional (3D) spin-balanced contact-interaction Fermi gas, $-0.90 \le v \equiv 1/(k_F a) \le +1.00$, using a **direct real-frequency (Keldysh, analytic-continuation-free) fully self-consistent Luttinger-Ward $(GG)G$ solver** with exact-at-$T_c$ Thouless pinning (Pini, Pieri, and Strinati 2019, Appendix B.3) and singularity-free, branch-cut-safe 2D pair spectral cell integration, benchmarked alongside direct real-frequency $(G_0G_0)G$ and $(G_0G_0)G_0$ calculations on the exact same 3D continuum Hamiltonian.

Accounting simultaneously for **ordinary thermal/collisional broadening** and the **onset of the tightly bound two-body dimer regime** resolves the near-resonant pseudogap phase diagram into **three distinct physical regimes**:

1. **Regime I — Narrow Many-Body Fermi-Surface Pseudogap ($-0.90 \le v \lesssim +0.52$, $k_L(T_c) \ge 0.66\,k_F$, no discrete bound-state pole below $v \approx +0.53$):**
   - The raw DOS local-minimum crossover temperature $T^*_{\min}(v)/T_F$ rises smoothly from $0.0818$ at $v = -0.901$ to $0.1825$ at unitarity ($v = 0.000$), reaches a broad maximum of $0.1972$ across $v = +0.301\text{--}+0.400$, and bends down to $0.1899$ at $v = +0.500$.
   - The raw local-minimum temperature interval above $T_c$, $\Delta T_{\min} \equiv (T^*_{\min} - T_c)/T_F$, is **narrow and non-monotonic**: it rises from $+0.0081\,T_F$ ($T^*_{\min}/T_c = 1.11$, exact-$T_c$ dip depth $15.8\%$) at $v = -0.901$ to a **maximum at unitarity** ($T_c = 0.1492\,T_F$ [fine grid $0.1491\,T_F$], $T^*_{\min} = 0.1825(14)\,T_F$, $\Delta T_{\min} = +0.0333\,T_F$, $T^*_{\min}/T_c = 1.22$, exact-$T_c$ dip depth $23.1\%$; peak dip depth $24.5\%$ at $v = -0.149$), then narrows monotonically across the positive-scattering-length side ($+0.0307\,T_F$ at $v = +0.150$, $+0.0244\,T_F$ at $+0.301$, $+0.0032\,T_F$ and $1.1\%$ depth at $+0.500$) and vanishes at $v \simeq +0.53$.
   - Removing ordinary collisional/thermal broadening and the rising 3D band-edge slope via the structureless Hartree-broadened reference DOS $N_{\text{ref}}(\omega) = \frac{1}{4\pi^2}\Re\sqrt{\omega + \mu_{\text{eff}} + i\Gamma_{\text{bg}}}$ and evaluating the depression directly at the chemical potential, $\Delta N(0)/N_0 \equiv [N_{\text{ref}}(0) - N(0)]/N_0$ (free of window-edge baseline drift; see Derivation Section 3), yields smooth, monotonically rising crossover scales across Regime I: $T^*_{\Delta N(0)=0.10}/T_F$ increases from $0.080$ ($v = -0.901$) to $0.130$ ($-0.499$), $0.181$ ($0.000$, $1.21\,T_c$), and $0.219$ ($+0.500$, $1.17\,T_c$), while $T^*_{\Delta N(0)=0.05}/T_F$ increases from $0.101$ ($-0.901$) to $0.183$ ($-0.499$), $0.213$ ($0.000$, $1.43\,T_c$), and $0.263$ ($+0.500$, $1.41\,T_c$). At unitarity, $\Delta N(0)$ vanishes at $0.271\,T_F$ ($1.82\,T_c$). We also report the window-maximum scales $T^*_{\Delta N=0.10}$ and $T^*_{\Delta N=0.05}$ ($\max_{\omega/E_F \in [-0.6, +0.5]}[N_{\text{ref}}(\omega) - N(\omega)]/N_0$) in the Master Table and document their high-$T$ window-edge drift quantitatively in Section 3.

2. **Regime II — Slope-Competition Masking Window ($+0.53 \lesssim v \lesssim +0.63$):**
   - Across $v \in [+0.536, +0.621]$ (bracketed live by $v = +0.521$ with a $0.31\%$ dip and $v = +0.636$ with a $0.65\%$ dip), the conserving real-frequency $(GG)G$ DOS exhibits **no local minimum even right at exact $T = T_c$** ($T^*_{\min}$ is strictly disconnected, independently confirming the Padé-continued $(GG)G$ topology of Pini, Pieri, and Strinati 2019 without analytic continuation). Direct real-frequency $(G_0G_0)G$ likewise confirms Pini et al.'s Fig. 9b and Fig. 11, retaining an $8.2\%$ dip at unitarity ($T^*_{\min} = 0.2214\,T_F$) and a disconnected window across $v \in (+0.25, +0.36)$ ($v = +0.301$ has no local minimum at $T_c$).
   - **Numerically verified slope-competition mechanism (correcting prior calculus error):** Exact calculus of $N_{\text{ref}}(\omega)/N_0 = \Re\sqrt{\omega + \mu_{\text{eff}} + i\Gamma}$ proves $N_{\text{ref}}''(0) > 0$ for $\mu_{\text{eff}} < \Gamma/\sqrt{3}$, which implies that at fixed $\Gamma$, the background slope $N_{\text{ref}}'(0)$ attains its **unique global maximum** $\frac{3^{3/4}}{4\sqrt{2}}\Gamma^{-1/2}$ at $\mu_{\text{eff}} = +\Gamma/\sqrt{3}$ and **decreases monotonically** as $\mu_{\text{eff}}$ falls below $\Gamma/\sqrt{3}$. Direct numerical comparison of $N'(\omega) = N_{\text{ref}}'(\omega) + \delta N'(\omega)$ across all 17 exact-$T_c$ $(GG)G$ solutions confirms that $N_{\text{ref}}'(0)$ peaks at $v = +0.150$ ($0.654$) and decreases monotonically across the BEC side, and $N_{\text{ref}}'(\omega_*)$ at the minimum-slope frequency $\omega_*$ likewise decreases monotonically from $0.696$ ($v = 0$) to $0.211$ ($+0.550$) and $0.163$ ($+0.599$). The masking window opens because the **pairing-induced negative slope $-\delta N'(\omega_*)$ decays substantially faster than $N_{\text{ref}}'(\omega_*)$** across $v = 0 \to +0.55$ ($1.284 \to 0.204$, a $6.3\times$ drop vs. $3.3\times$ for $N_{\text{ref}}'(\omega_*)$), dropping marginally below $N_{\text{ref}}'(\omega_*)$ inside $v \in [+0.53, +0.63]$ ($0.204 < 0.211$ at $+0.550$; $0.153 < 0.163$ at $+0.599$) so that $N'(\omega) \ge +0.007 > 0$ everywhere. We explicitly withdraw any claim of a standalone analytical proof of the window boundaries, establishing them instead through this direct numerical slope comparison.
   - **Crucially, the underlying pairing depression does not vanish:** $\Delta N(0)/N_0 = 0.133, 0.127$ and $\Delta N_{\max}(T_c)/N_0 = 0.163, 0.151$ remain completely continuous across $v = +0.550, +0.599$, with $T^*_{\Delta N(0)=0.10} = 0.222, 0.221\,T_F$ ($1.17, 1.15\,T_c$) and $T^*_{\Delta N(0)=0.05} = 0.275, 0.287\,T_F$ ($1.45, 1.49\,T_c$).

3. **Regime III — Tightly Bound Molecular Dimer Gap ($+0.64 \lesssim v \le +1.00$):**
   - Four sequential microscopic markers delimit the dimer onset in $(GG)G$: (i) $\mu(T_c) = 0$ at $v_{\mu=0} = +0.480$; (ii) emergence of a discrete bound-state pole in $A_p(q=0,\omega)$ at $v_{\text{pole}} \in (+0.521, +0.536)$; (iii) re-emergence of the DOS local minimum at $v \in (+0.621, +0.636)$ closely accompanied by a two-peak molecular spectrum in $A(k_L,\omega)$ at $v_{2\text{pk}} \in (+0.636, +0.659)$; and (iv) complete collapse of the Luttinger Fermi surface $k_L(T_c) \to 0$ at $v_{k_L=0} \in (+0.659, +0.720)$ (with the exact-$T_c$ Tan contact at $v = +1.000$, $C_c/k_F^4 = 0.431$ [fine grid $0.434$], matching the pure two-body dimer contact $C_{\text{dimer}}/k_F^4 = \frac{4}{3\pi} v = 0.424$ within $1.5\%$).
   - Above $v \simeq +0.63$, deep in the negative-$\mu_{\text{eff}}$ tail, $N_{\text{ref}}'(\omega_*) \propto \Gamma/|\mu_{\text{eff}}|^{3/2}$ drops sharply ($0.163 \to 0.114 \to 0.082 \to 0.023$) while the nascent two-body molecular gap stabilizes $-\delta N'(\omega_*)$ near $0.09\text{--}0.14$, restoring $-\delta N' > N_{\text{ref}}'$. The re-emergent DOS local minimum deepens rapidly ($4.5\%$ at $+0.659 \to 22.1\%$ at $+0.720 \to 56.8\%$ at $+0.839 \to 89.4\%$ at $+1.000$), and $T^*_{\min}/T_F$ climbs steeply from $0.2200$ to $0.2835$, $0.4082$, and **$0.6061(24)\,T_F$** ($\Delta T_{\min} = +0.4007\,T_F$, $T^*_{\min}/T_c = 2.95$ with $T_c = 0.2054\,T_F$ [fine grid $0.2061\,T_F$], lying strictly below the ideal BEC limit $T_c^{\text{BEC}} = 0.2180\,T_F$ as required by Pini et al.'s $(GG)G$ subleading coefficient $\alpha = -1$).
   - Comparing against exact 3D classical (Lambert-$W$) and quantum Saha equilibrium ($T_{\text{Saha}}(50\%) = 2.018\,T_F$, $T_{\text{Saha,Q}}(80\%) = 0.985\,T_F$ at $v = +1.00$) demonstrates that even in the tightly bound molecular regime, **collisional/thermal broadening closes the DOS local minimum far below molecular dissociation** ($T^*_{\min} = 0.303\,E_b \ll T_{\text{Saha}}(50\%)$, at a quantum Saha dimer fraction $f_{\text{dimer}} = 0.924$, where $\Gamma_0(T^*_{\min}) = 0.596\,E_F \approx 0.30\,E_b$). Note also that in Regime III ($v \gtrsim +0.72$), where $\mu < 0$ lies deep in the molecular gap and $N_{\text{ref}}(0) \lesssim 0.15\,N_0$ is itself small, fixed absolute thresholds $\Delta N = 0.10\,N_0$ or $0.05\,N_0$ are no longer representative relative scales (at $v = +1.000$, $\Delta N(0) = 0.098\,N_0 < 0.10\,N_0$ already at $T_c$ despite an $89.4\%$ deep gap); hence $T^*_{\min}$ is the primary physical metric in Regime III, whereas $\Delta N(0)$ complements $T^*_{\min}$ across Regimes I and II.

### Complete Real-Frequency $(GG)G$ Master Table Across $-0.90 \le 1/(k_F a) \le +1.00$

All 17 rows and all five $T^*$ crossover scales below are generated directly by `/workspace/submission/PC-001077/run_crossover_sweep.py`, saved in `/workspace/submission/PC-001077/crossover_data.json`, and verified by `/workspace/submission/PC-001077/verify.py`.

| $v = \frac{1}{k_F a}$ | $\frac{T_c}{T_F}$ | $\frac{\mu_c}{E_F}$ | $\frac{C_c}{k_F^4}$ | $\frac{T^*_{\min}}{T_F}$ [bracket] | $\frac{\Delta T_{\min}}{T_F}$ | $\frac{T^*_{\min}}{T_c}$ | Dip depth ($T_c$) | $\frac{\Delta N(0)}{N_0}$ ($T_c$) | $\frac{\Delta N_{\max}}{N_0}$ ($T_c$) | $\frac{T^*_{\Delta N(0)=0.10}}{T_F}$ | $\frac{T^*_{\Delta N(0)=0.05}}{T_F}$ | $\frac{T^*_{\Delta N=0.10}}{T_F}$ | $\frac{T^*_{\Delta N=0.05}}{T_F}$ | $\frac{k_L(T_c)}{k_F}$ | $2$-pk / Pole | $\frac{T_{\text{Saha}}(50\%)}{T_F}$ |
|---:|---:|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|---:|
| $-0.901$ | $0.0737$ | $+0.730$ | $0.021$ | $0.0818$ $[0.080,0.084]$ | $+0.0081$ | $1.11$ | $15.8\%$ | $0.194$ | $0.194$ | $0.080$ | $0.101$ | $0.080$ | $>0.184^\dagger$ | $0.99$ | No / No | — |
| $-0.700$ | $0.0894$ | $+0.685$ | $0.028$ | $0.1038$ $[0.102,0.106]$ | $+0.0144$ | $1.16$ | $19.8\%$ | $0.239$ | $0.239$ | $0.103$ | $0.146$ | $0.103$ | $>0.209^\dagger$ | $0.99$ | No / No | — |
| $-0.499$ | $0.1064$ | $+0.630$ | $0.039$ | $0.1271$ $[0.126,0.128]$ | $+0.0207$ | $1.19$ | $22.6\%$ | $0.253$ | $0.253$ | $0.130$ | $0.183$ | $0.130$ | $>0.240^\dagger$ | $0.98$ | No / No | — |
| $-0.299$ | $0.1237$ | $+0.557$ | $0.055$ | $0.1497$ $[0.148,0.151]$ | $+0.0261$ | $1.21$ | $24.3\%$ | $0.263$ | $0.264$ | $0.158$ | $0.204$ | $0.159$ | $0.212$ | $0.96$ | No / No | — |
| $-0.149$ | $0.1366$ | $+0.488$ | $0.071$ | $0.1676$ $[0.166,0.169]$ | $+0.0310$ | $1.23$ | $24.5\%$ | $0.249$ | $0.253$ | $0.170$ | $0.204$ | $0.174$ | $0.221$ | $0.94$ | No / No | — |
| **$0.000$** | **$0.1492$** | **$+0.404$** | **$0.092$** | **$0.1825$ $[0.181,0.184]$** | **$+0.0333$** | **$1.22$** | **$23.1\%$** | **$0.223$** | **$0.232$** | **$0.181$** | **$0.213$** | **$0.192$** | **$0.265$** | **$0.92$** | No / No | — |
| $+0.150$ | $0.1613$ | $+0.303$ | $0.120$ | $0.1920$ $[0.190,0.194]$ | $+0.0307$ | $1.19$ | $19.6\%$ | $0.208$ | $0.225$ | $0.200$ | $0.235$ | $0.224$ | $0.343^\ddagger$ | $0.88$ | No / No | $1.072$ |
| $+0.301$ | $0.1728$ | $+0.180$ | $0.156$ | $0.1972$ $[0.195,0.199]$ | $+0.0244$ | $1.14$ | $13.4\%$ | $0.189$ | $0.213$ | $0.213$ | $0.258$ | $0.276$ | $0.378^\ddagger$ | $0.84$ | No / No | $1.156$ |
| $+0.400$ | $0.1800$ | $+0.085$ | $0.185$ | $0.1971$ $[0.196,0.199]$ | $+0.0171$ | $1.09$ | $7.2\%$ | $0.168$ | $0.198$ | $0.217$ | $0.265$ | $0.300$ | $0.389^\ddagger$ | $0.78$ | No / No | $1.238$ |
| $+0.460$ | $0.1842$ | $+0.022$ | $0.204$ | $0.1916$ $[0.190,0.193]$ | $+0.0074$ | $1.04$ | $3.2\%$ | $0.153$ | $0.185$ | $0.218$ | $0.265$ | $0.295$ | $0.395^\ddagger$ | $0.73$ | No / No | $1.296$ |
| $+0.500$ | $0.1867$ | $-0.022$ | $0.218$ | $0.1899$ $[0.187,0.193]$ | $+0.0032$ | $1.02$ | $1.1\%$ | $0.145$ | $0.177$ | $0.219$ | $0.263$ | $0.291$ | $0.375^\ddagger$ | $0.70$ | No / No | $1.337$ |
| $+0.550$ | $0.1897$ | $-0.082$ | $0.237$ | **none** | — | — | $0.0\%$ | $0.133$ | $0.163$ | $0.222$ | $0.275$ | $0.284$ | $0.391^\ddagger$ | $0.64$ | No / **Yes** | $1.392$ |
| $+0.599$ | $0.1922$ | $-0.143$ | $0.256$ | **none** | — | — | $0.0\%$ | $0.127$ | $0.151$ | $0.221$ | $0.287$ | $0.275$ | $0.353^\ddagger$ | $0.55$ | No / **Yes** | $1.451$ |
| $+0.659$ | $0.1946$ | $-0.224$ | $0.281$ | $0.2200$ $[0.219,0.221]$ | $+0.0255$ | $1.13$ | $4.5\%$ | $0.134$ | $0.137$ | $0.221$ | $0.307$ | $0.249$ | $0.341^\ddagger$ | $0.36$ | **Yes** / **Yes** | $1.525$ |
| $+0.720$ | $0.1962$ | $-0.312$ | $0.307$ | $0.2835$ $[0.282,0.285]$ | $+0.0873$ | $1.44$ | $22.1\%$ | $0.138$ | $0.139$ | $0.231$ | $0.328$ | $0.232$ | $0.329$ | **$0.00$** | **Yes** / **Yes** | $1.604$ |
| $+0.839$ | $0.2046$ | $-0.507$ | $0.360$ | $0.4082$ $[0.406,0.411]$ | $+0.2035$ | $1.99$ | $56.8\%$ | $0.133$ | $0.138$ | $0.265$ | $0.361$ | $0.270$ | $0.362$ | $0.00$ | **Yes** / **Yes** | $1.772$ |
| $+1.000$ | $0.2054^*$ | $-0.815^*$ | $0.431^*$ | $0.6061$ $[0.604,0.609]$ | $+0.4007$ | $2.95$ | $89.4\%$ | $0.098$ | $0.114$ | — | $0.367$ | $0.243$ | $0.388$ | $0.00$ | **Yes** / **Yes** | $2.018$ |

$^*$On the refined grid $(128, 20, 2001, 250)$ at the exact same $\mu_c$, $v = +1.003$ yields $T_c/T_F = 0.2061$, $\mu_c/E_F = -0.818$, $C_c/k_F^4 = 0.4335$ (shift $+0.36\%$, agreeing with Pini et al. Table III $0.2062$ to $-0.04\%$ and Johansen et al. $0.205$ to $+0.5\%$). At unitarity ($v = 0.000$), the refined grid yields $T_c/T_F = 0.1491$, $\mu_c/E_F = +0.4042$, $C_c/k_F^4 = 0.0916$ (shift $0.04\%$).
$^\dagger$On the weak-BCS side ($v \le -0.50$), $\arg\max_{[-0.6,+0.5]}(N_{\text{ref}} - N)$ migrates to the left window edge ($\omega/E_F \approx -0.56\text{--}-0.60$) at high $T$, keeping $\Delta N_{\max} > 0.05$ even after $\Delta N(0)$ drops cleanly below $0.05$.
$^\ddagger$On $v \in [+0.15, +0.66]$, $\arg\max_{[-0.6,+0.5]}(N_{\text{ref}} - N)$ migrates to the right window edge ($\omega/E_F \approx +0.41\text{--}+0.49$) at high $T$, inflating $T^*_{\Delta N=0.05}$ above $T^*_{\Delta N(0)=0.05}$ (see Derivation Section 3).

*Numerical uncertainty note:* Spectral sum rules over physical momenta ($p \le 4 k_F$) satisfy $\int A(p,\omega)\,d\omega \in [0.995, 1.000]$ across $-0.70 \le v \le +1.00$ ($0.979$ at $v = -0.90$, $0.982$ at $v = -1.00$), and all 17 trajectories have zero unconverged points. Discretization shifts between standard and refined grids are $0.04\%$ at $v = 0$ and $0.36\%$ at $v = +1$; agreement with exact Matsubara $(GG)G$ benchmarks (Pini et al. 2019, Table III) spans $0.04\text{--}2.0\%$ across $-1.0 \le v \le +1.0$. The dominant systematic uncertainty is the many-body vertex approximation (conserving $(GG)G$ omits particle-hole screening and higher-order four-point vertex corrections), explicitly bounded below against $(G_0G_0)G$, $(G_0G_0)G_0$, AFQMC, and experiment.

## Claim

improvement of the published record

We obtain an analytic-continuation-free, fully self-consistent conserving Luttinger-Ward $(GG)G$ map of the single-particle DOS pseudogap crossover across both sides of resonance ($-0.90 \le 1/(k_F a) \le +1.00$) that matches exact Matsubara $(GG)G$ thermodynamics to $0.04\text{--}2.0\%$ (including $T_c/T_F = 0.2061$ vs. $0.2062$ at $v = +1.00$), independently confirms the Padé-continued $(GG)G$ and $(G_0G_0)G$ disconnected-window topology of Pini, Pieri, and Strinati (2019) without analytic continuation, explains the masking window quantitatively via direct numerical slope competition ($-\delta N'$ vs. $N_{\text{ref}}'$), and quantitatively separates thermal/collisional broadening from the onset of the tightly bound molecular dimer regime. Because $(GG)G$ is a conserving self-consistent $T$-matrix approximation rather than a vertex-exact quantum Monte Carlo real-frequency solution, exact continuum QMC determination of $N(\omega)$ across $|1/(k_F a)| < 1$ remains open; similarly, the exact endpoints of the Regime II masking window are established numerically rather than by an analytical proof.

## Which open part

PC-1077 asks to determine, for $|1/(k_F a)| < 1$ on both sides of resonance, how far above $T_c$ the single-particle density of states $N(\omega)$ retains a pairing-induced depression near $\mu$ (in units of $T_F$), while accounting for ordinary thermal broadening and the onset of the tightly bound dimer regime. Published results left four specific gaps addressed here:

1. **Absence of a direct real-frequency self-consistent $T^*(1/(k_F a))$ curve across $|1/(k_F a)| < 1$:** Prior analytic-continuation-free Keldysh/spectral $(GG)G$ studies computed $N(\omega)$ only at unitarity $v = 0$ (Johansen, Frank, and Lang 2024, `2311.03953`) or at a single deep-BEC coupling $\beta E_b = 8$ (Enss 2024, `2311.05443`), or did not compute the DOS (Dizer, Horak, and Pawlowski 2024, `2311.16788`).
2. **Non-self-consistency and sparse coupling coverage in `2604.06004`:** Li et al. (2026, `2604.06004`) performed a one-shot non-self-consistent convolution from a BCS pseudogap ansatz at only three couplings ($v = -0.4, 0, +0.4$), overestimating $T_c(0) \approx 0.20\,T_F$ and without quantitative thermal-broadening or dimer-onset separation.
3. **Analytic-continuation validation and missing weak-BCS side in Pini, Pieri, and Strinati (2019, `1903.01960`):** The only prior full-crossover $(GG)G$ $T^*(v)$ curve relied on Padé continuation from Matsubara data, stopped at $v = -0.50$ on the BCS side, and left open whether the disconnected local-minimum gap near $v \simeq 0.55\text{--}0.60$ (and $v \simeq 0.25\text{--}0.30$ in $(G_0G_0)G$) survives exact real-frequency evaluation and how the underlying pairing depression behaves across it.
4. **Confounding of thermal broadening and two-body dimer onset in the raw DOS dip:** Continuum AFQMC (`2408.16676`) and homogeneous $^6$Li microwave spectroscopy (`2310.14024`) are restricted to unitarity ($v = 0$), and no prior self-consistent real-frequency study simultaneously extracted broadening-subtracted chemical-potential depression scales ($\Delta N(0)$), compared pairing-induced vs. background DOS slopes across the masking window, and tracked all microscopic dimer-onset boundaries ($\mu_c = 0$, bound-state pole, two-peak $A(k_L,\omega)$, $k_L \to 0$, Tan contact saturation, and exact 3D Saha dissociation).

## Derivation

### 1. Continuum Hamiltonian and Real-Frequency Luttinger-Ward $(GG)G$ Equations

Consider a uniform 3D two-component Fermi gas ($\sigma \in \{\uparrow, \downarrow\}$, $n_\uparrow = n_\downarrow = n/2$, $k_F = (3\pi^2 n)^{1/3}$) with attractive $s$-wave contact interaction $g_0 < 0$ renormalized via $g_0^{-1} = m/(4\pi\hbar^2 a) - m\Lambda/(2\pi^2\hbar^2)$. We work in thermal units $\hbar = k_B = 2m = T = 1$ ($m = 1/2$, $\beta = 1$, $\varepsilon_p = p^2$, $E_F = T_F = k_F^2$, $T/T_F = k_F^{-2}$, $v = 1/(k_F a) = a^{-1}/k_F$, and vacuum dimer binding energy $E_b = 2 a^{-2}$ for $a > 0$, i.e., $E_b/E_F = 2 v^2$).

In the conserving $\Phi$-derivable Luttinger-Ward $(GG)G$ approximation (Haussmann, Punk, and Zwerger 2009; Pini, Pieri, and Strinati 2019; Johansen, Frank, and Lang 2024; Enss 2024), the retarded fermion propagator $G^R(p,\varepsilon) = [\varepsilon + \mu - p^2 - \Sigma^R(p,\varepsilon) + i 0^+]^{-1}$ with spectral function $A(p,\varepsilon) = -\frac{1}{\pi}\Im G^R(p,\varepsilon)$ and the retarded pair propagator $G_p^R(q,\omega) = [a^{-1}/(8\pi) - \Sigma_p^R(q,\omega)]^{-1}$ with $A_p(q,\omega) = -\frac{1}{\pi}\Im G_p^R(q,\omega)$ satisfy the closed real-frequency Keldysh loop equations:
$$\Im \Sigma_p^R(q,\omega) = -\pi \int \frac{d^3 p}{(2\pi)^3} \int_{-\infty}^{\infty} d\varepsilon \, [1 - 2 f(\varepsilon)]\, A(p,\omega-\varepsilon)\, A(|\mathbf{q}-\mathbf{p}|,\varepsilon),$$
$$\Im \Sigma^R(p,\varepsilon) = -\pi \int \frac{d^3 q}{(2\pi)^3} \int_{-\infty}^{\infty} d\omega \, [b(\omega) + f(\omega-\varepsilon)]\, A_p(q,\omega)\, A(|\mathbf{q}-\mathbf{p}|,\omega-\varepsilon),$$
with $f(x) = (e^x + 1)^{-1}$, $b(x) = (e^x - 1)^{-1}$, and real parts determined causally by Kramers-Kronig (Hilbert) transforms. The normal-state Thouless superfluid boundary occurs at $\Re [G_p^R(0,0)]^{-1} = a^{-1}/(8\pi) - \Re\Sigma_p^R(0,0) \to 0^-$.

For direct scheme comparison on the exact same real-frequency discretization:
- **$(GG)G$**: fully dressed $G$ in both $\Sigma_p[G,G]$ and $\Sigma[G_p, G]$ (conserving Luttinger-Ward).
- **$(G_0G_0)G$**: bare pair bubble $\Sigma_p^{(1)}[G_0, G_0]$ with self-consistent external $G$ in $\Sigma[G_p^{(1)}, G]$ (extended $T$-matrix).
- **$(G_0G_0)G_0$**: bare pair bubble $\Sigma_p^{(1)}[G_0, G_0]$ and one-shot bare $\Sigma[G_p^{(1)}, G_0]$.

### 2. Exact-at-$T_c$ Thouless Pinning and Singularity-Free Real-Frequency Numerics

Four numerical ingredients guarantee uniform accuracy from weak BCS ($v = -1.00$) to deep BEC ($v = +1.00$) right down to exact $T = T_c$:

1. **Exact-at-$T_c$ Thouless-pinned iteration (Pini, Pieri, and Strinati 2019, Appendix B.3):**
   In $(GG)G$ at fixed $(\mu, a^{-1})$, the fixed-point map $\Sigma^{(i)} = \mathcal{F}[\Sigma^{(i-1)}]$ has an infrared-divergent Jacobian $\propto \int d^3 q \, [G_p(q,0)]^2 \sim \delta^{-1/2} \to \infty$ as the pair gap $\delta \equiv \omega_p(0) \to 0^+$ (Pini et al. 2019, Appendix B.1, Eq. B12). Stopping even slightly short of $\delta = 0$ on the BEC side causes a large 3D Bose square-root density deficit:
   $$n_B(\delta) = n_B(0) - \frac{2\sqrt{\pi\delta}}{\lambda_B^3} + O(\delta) \implies \frac{\Delta(T/T_F)}{T/T_F} \approx +\frac{4\sqrt{\pi\delta}}{3\zeta(3/2)}.$$
   This was the dominant cause of the previous submission's $+8.5\%$ overestimate at $v = +1$ ($T_c/T_F = 0.2232 \to 0.2264$ on refinement): at its unpinned parameters $(\mu, a^{-1}) = (-3.6793, 2.12)$, the solver stopped with finite Thouless residual $\Re[G_p^R(0,0)]^{-1} = -4.4\times 10^{-5}$ (shifting to $-5.7\times 10^{-5}$ on the fine grid as more of the positive high-$\omega$ tail of $\Im\Sigma_p - \Im\Sigma_{p0}$ was resolved), which via $\partial_\omega\Re[G_p^R]^{-1} \approx 4.68\times 10^{-3}$ left a pair gap $\delta \approx 0.010\text{--}0.013\,T$, depressing $n$ by $\sim 14\%$ and raising $T/T_F \propto n^{-2/3}$ to $0.2241 \to 0.2271$ (above the ideal BEC limit $0.2180$). Following Pini et al. Appendix B.3, we eliminate this instability completely at $T = T_c$ by pinning the inverse pair propagator at every iteration to
   $$[G_p^R(q,\omega)]^{-1} = -\bigl[\Sigma_p^R(q,\omega) - \Re\Sigma_p^R(0,0)\bigr] - \epsilon_{\text{th}} \quad (\epsilon_{\text{th}} = 10^{-9}),$$
   and reading off the exact critical inverse scattering length $a^{-1} = 8\pi\,\Re\Sigma_p^R(0,0)$ upon Anderson-accelerated (DIIS, $m = 6$) convergence, using a 1D secant loop on $\mu$ to lock any target $v = a^{-1}/k_F$ to $|v - v_{\text{target}}| < 1.5\times 10^{-3}$. For $T > T_c$ at constant coupling $v_t$, setting $a^{-1} = v_t / \sqrt{T_t}$ enforces $v / \sqrt{T/T_F} = v_t/\sqrt{T_t}$ identically, so solving the 1D root $T/T_F(\mu; a^{-1}) = T_t$ locks both $T/T_F$ and $v$ simultaneously.

2. **Branch-cut-safe, singularity-free 2D pair spectral cell integration:**
   Near exact $T_c$ ($\delta \to 0^+$), the 3D pair momentum-frequency integral $\int_0^{\Delta q} dq\,q^2 \int d\omega\, b(\omega) A_p(q,\omega)$ approaches a strictly finite 3D Bose limit $\int_0^{\Delta q} \frac{q^2 dq}{e^{\delta + c q^2}-1} \to \Delta q / c$, whereas factoring $q^2 b(\omega) A_p \approx q_{\text{eff}}\,\bar{b}\,W_{2d}$ (as in the previous submission) introduces a spurious logarithmic divergence $\int_0^{\Delta q} \frac{q\,dq}{\delta + c q^2} \sim \frac{1}{2c}\ln(1 + c\Delta q^2/\delta)$ that blows up as $\delta \to 0^+$. Moreover, independently clamping the four planar corners of $z(x,y) = [G_p^R]^{-1}$ on smooth non-pole cells along $\Re z < 0, \Im z \to 0^\pm$ breaks exact planarity $p_{11} - p_{10} - p_{01} + p_{00} = 0$ and leaves uncancelled $\pm i\pi$ branch-cut spikes (which had previously inflated unitary $C_c/k_F^4$ by $+14.5\%$). Our corrected 2D integrator eliminates both errors:
   - *Smooth / non-pole cells:* $3\times 3$ Gauss-Legendre quadrature of $q A_p$ and $q^2 b(\omega) A_p$ directly on bilinear $z(x,y)$ without any corner clamping or planar logarithm.
   - *Truly sharp-pole cells* ($\Re z$ changes sign and $|\Im z_{\text{mid}}| < 0.25\max(|b_r|, |c_r|)$): un-clamped planar analytic formula $\int_0^1 dx\int_0^1 dy\,z(x,y)^{-1} = (p_{11}\ln p_{11} - p_{10}\ln p_{10} - p_{01}\ln p_{01} + p_{00}\ln p_{00})/(bc)$ (fixing constant $\Im z = \Im z_{\text{mid}}$ if any planar corner would cross $\Im = 0$, preserving exact planarity), combined with 12-point Gauss-Legendre quadrature directly in $q$ for $\int q^2 b(\omega_p(q))\,dq$ along the zero contour $\Re z = 0$.
   - *Near-$(q=0, \omega=0)$ non-sharp/overdamped cells:* $16\times 16$ quadratically clustered ($u = t^2$) 2D Gauss-Legendre quadrature directly on $q^2 b(\omega) A_p(q,\omega)$.
   - Passing $bW_{\text{fermion}}[k,n] \equiv q^2 bW[k,n] / q_{\text{mid}}[k]$ into the radial fermion convolution cancels the odd $[F(p+q) - F(|p-q|)]/q$ factor smoothly at $q \to 0$. On a test $\delta$-pole at $q = 0$, this achieves $3.9\times 10^{-12}$ spectral-weight error and reproduces the exact 3D Bose integral down to $\delta = 10^{-9}$ to $3.9\times 10^{-5}$.

3. **Smooth causal vacuum subtraction with 48-point Gauss-Legendre exterior KK tail:**
   Subtracting the $C^\infty$ causal reference $\Sigma_{p,\text{ref}}^R = \frac{1}{8\pi}\sqrt{-(s_p + i\gamma)/2}$ ($s_p = \omega + 2\mu - q^2/2$, $\gamma = 2$) avoids the square-root kink of $\Sigma_{p0}^R = \frac{1}{8\pi}\sqrt{-s_p/2}$ at $s_p = 0$, while applying the unsubtracted Kramers-Kronig identity to $\Sigma_{p,\text{ref}}^R - \Sigma_{p0}^R = O(|s_p|^{-1/2})$ yields
   $$\Re\Sigma_p^R(\omega) = \Re\Sigma_{p,\text{ref}}^R(\omega) + \mathcal{H}_{[-\omega_{\max},\omega_{\max}]}[\Im\Sigma_p^R - \Im\Sigma_{p,\text{ref}}^R](\omega) - \mathcal{H}_{|\omega'|>\omega_{\max}}[\Im(\Sigma_{p,\text{ref}}^R - \Sigma_{p0}^R)](\omega),$$
   with the exterior tail evaluated by 48-point Gauss-Legendre quadrature under $\omega' = \pm \omega_{\max}/u^2$ (vacuum KK error $3.8 \times 10^{-5}$). For $\Sigma^R(p,\varepsilon)$, the asymptotic $\varepsilon^{-1/2}$ tail is included analytically in the piecewise-linear FFT Hilbert transform.

4. **Exact Tan-contact density tail split and $8\times$ fine-$p$ interpolated DOS:**
   Following Dizer, Horak, and Pawlowski (2024), the density is split at $p_{\text{as}} = \min(0.75\,p_{\max}, \sqrt{0.65\,\omega_{\max} - |\mu|})$ via $n = n_{\text{low}}(p \le p_{\text{as}}) + \mathcal{C}_{\text{pair}}/(\pi^2 p_{\text{as}})$ with $\mathcal{C}_{\text{pair}} = \frac{1}{8\pi^2}\int dq\,q^2 \int d\omega\, b(\omega) A_p(q,\omega)$. After converging $\Sigma^R(p,\omega)$ on standard grid $(N_p=96, p_{\max}=16, N_\omega=1201, \omega_{\max}=150)$ (and $(112, 18, 1601, 220)$ for weak BCS $v \le -0.65$), $\Sigma^R$ is interpolated onto an $8\times$ finer momentum grid before pole-aware $p^2$-integration of $N(\omega) = \frac{1}{2\pi^2}\int_0^\infty dp\,p^2 A(p,\omega)$.

### 3. Non-Pairing Broadened DOS Calculus, Corrected Slope-Competition Mechanism of Regime II, and Window-Edge Drift Audit

#### 3a. Exact Calculus of $N_{\text{ref}}(\omega)$ (Correcting Derivation Section 3, Item 2)

For a structureless non-pairing 3D Fermi gas with Hartree shift $U_H$ ($\mu_{\text{eff}} = \mu - U_H$) and constant incoherent scattering linewidth $\Gamma > 0$, $G_{\text{ref}}^R(p,\omega) = (\omega + \mu_{\text{eff}} - p^2 + i\Gamma)^{-1}$, the exact density of states per spin is
$$N_{\text{ref}}(\omega) = \frac{1}{2\pi^2}\int_0^\infty dp\,p^2\,\frac{\Gamma/\pi}{(\omega + \mu_{\text{eff}} - p^2)^2 + \Gamma^2} = \frac{1}{4\pi^2}\,\Re\sqrt{\omega + \mu_{\text{eff}} + i\Gamma} = \frac{1}{4\pi^2}\sqrt{\frac{\sqrt{x^2+\Gamma^2}+x}{2}},$$
where $x \equiv \omega + \mu_{\text{eff}}$. Writing $z = x + i\Gamma = r e^{i\theta}$ with $\theta \in (0,\pi)$ gives the exact first and second derivatives:
$$N_{\text{ref}}'(\omega) = \frac{1}{8\pi^2}\,r^{-1/2}\cos(\theta/2) > 0 \quad \forall\,\omega \in \mathbb{R},$$
$$N_{\text{ref}}''(\omega) = -\frac{1}{16\pi^2}\,r^{-3/2}\cos(3\theta/2) \quad \begin{cases} > 0 \text{ (convex)} & \text{for } x < +\Gamma/\sqrt{3}, \\ = 0 & \text{at } x = +\Gamma/\sqrt{3}, \\ < 0 \text{ (concave)} & \text{for } x > +\Gamma/\sqrt{3}. \end{cases}$$
Because $N_{\text{ref}}'(\omega)$ depends on $(\omega, \mu_{\text{eff}})$ only through $x = \omega + \mu_{\text{eff}}$, we have $\partial_{\mu_{\text{eff}}} N_{\text{ref}}'(0) = N_{\text{ref}}''(0)$. Consequently:
1. Ordinary collisional/thermal broadening alone can **never** create a local minimum in $N(\omega)$ ($N_{\text{ref}}' > 0$ everywhere).
2. **Correction to prior claim:** Because $N_{\text{ref}}''(0) > 0$ for $\mu_{\text{eff}} < +\Gamma/\sqrt{3}$ and $N_{\text{ref}}''(0) < 0$ for $\mu_{\text{eff}} > +\Gamma/\sqrt{3}$, at fixed $\Gamma$ the chemical-potential slope $N_{\text{ref}}'(0)$ attains its **unique global maximum**
   $$\max_{\mu_{\text{eff}}} \frac{N_{\text{ref}}'(0)}{N_0} = \frac{3^{3/4}}{4\sqrt{2}}\,\Gamma^{-1/2} \approx 0.4029\,\Gamma^{-1/2} \quad \text{at } \mu_{\text{eff}} = +\frac{\Gamma}{\sqrt{3}},$$
   and **strictly decreases** as $\mu_{\text{eff}}$ falls below $+\Gamma/\sqrt{3}$, decaying asymptotically as $N_{\text{ref}}'(0)/N_0 \simeq \frac{\Gamma}{4|\mu_{\text{eff}}|^{3/2}} \to 0$ as $\mu_{\text{eff}} \to -\infty$. The earlier statement that $N_{\text{ref}}'(0)$ "surges" as $\mu_{\text{eff}}$ drops below $\Gamma/\sqrt{3}$ had the sign of $\partial_{\mu_{\text{eff}}} N_{\text{ref}}'(0)$ reversed and is withdrawn.

#### 3b. Direct Numerical Slope-Competition Mechanism of Regime II ($v \in [+0.53, +0.63]$)

Writing the full $(GG)G$ DOS as $N(\omega) = N_{\text{ref}}(\omega) + \delta N(\omega)$ (where $\delta N(\omega) = -\Delta N(\omega) < 0$ is the pairing-induced suppression), a local minimum ($N'(\omega) = 0$ transitioning from negative to positive slope) exists **if and only if** the pairing-induced negative slope $-\delta N'(\omega)$ exceeds the non-pairing background slope $N_{\text{ref}}'(\omega)$ on the lower side of the depression, i.e., $N'(\omega_*) = N_{\text{ref}}'(\omega_*) - [-\delta N'(\omega_*)] < 0$, where $\omega_* \equiv \arg\min_{\omega/E_F \in [-0.8,+0.4]} N'(\omega)$.

Fitting $(\mu_{\text{eff}}, \Gamma_{\text{bg}})$ to the high-energy non-pairing continuum $\omega/E_F \in [1.5, 4.0]$ (with physical floor $\Gamma_{\text{bg}} \ge \frac{1}{2}|\Im\Sigma(k_F, 1.5 E_F)|$) yields the exact slope-competition table at $T = T_c$ across all 17 couplings (all slopes in units of $N_0/E_F$, verified in `verify.py`):

| $v$ | $\mu_{\text{eff}}/E_F$ | $\Gamma_{\text{bg}}/E_F$ | $\mu_{\text{eff}}/\Gamma_{\text{bg}}$ | $N_{\text{ref}}'(0)$ | $N_{\text{ref}}''(0)$ | $\omega_*/E_F$ | $N_{\text{ref}}'(\omega_*)$ | $-\delta N'(\omega_*)$ | $N'(\omega_*)$ | Min? |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| $-0.901$ | $+0.754$ | $0.707$ | $+1.07$ | $0.457$ | $-0.102$ | $-0.06$ | $0.463$ | $2.708$ | $-2.245$ | Yes |
| $-0.499$ | $+0.651$ | $0.584$ | $+1.12$ | $0.499$ | $-0.140$ | $-0.11$ | $0.513$ | $1.939$ | $-1.425$ | Yes |
| $-0.299$ | $+0.569$ | $0.534$ | $+1.06$ | $0.526$ | $-0.154$ | $-0.15$ | $0.546$ | $1.579$ | $-1.033$ | Yes |
| $0.000$ | $+0.409$ | $0.336$ | $+1.22$ | $0.647$ | $-0.334$ | $-0.22$ | $0.696$ | $1.284$ | $-0.589$ | Yes |
| $+0.150$ | $+0.292$ | $0.372$ | $+0.78$ | **$0.654$** | $-0.162$ | $-0.24$ | $0.614$ | $1.021$ | $-0.407$ | Yes |
| $+0.301$ | $+0.150$ | $0.411$ | $+0.36$ | $0.619$ | $+0.224$ | $-0.26$ | $0.467$ | $0.697$ | $-0.231$ | Yes |
| $+0.400$ | $+0.040$ | $0.416$ | $+0.10$ | $0.573$ | $+0.553$ | $-0.27$ | $0.369$ | $0.487$ | $-0.118$ | Yes |
| $+0.460$ | $-0.033$ | $0.409$ | $-0.08$ | $0.529$ | $+0.748$ | $-0.28$ | $0.311$ | $0.369$ | $-0.057$ | Yes |
| $+0.500$ | $-0.084$ | $0.405$ | $-0.21$ | $0.491$ | $+0.835$ | $-0.28$ | $0.276$ | $0.299$ | $-0.023$ | Yes |
| **$+0.550$** | **$-0.155$** | **$0.393$** | **$-0.39$** | **$0.433$** | **$+0.888$** | **$-0.33$** | **$0.211$** | **$0.204$** | **$+0.007$** | **No** |
| **$+0.599$** | **$-0.225$** | **$0.381$** | **$-0.59$** | **$0.372$** | **$+0.848$** | **$-0.38$** | **$0.163$** | **$0.153$** | **$+0.010$** | **No** |
| $+0.659$ | $-0.327$ | $0.380$ | $-0.86$ | $0.294$ | $+0.676$ | $-0.49$ | $0.114$ | $0.135$ | $-0.020$ | Yes |
| $+0.720$ | $-0.431$ | $0.363$ | $-1.19$ | $0.228$ | $+0.512$ | $-0.59$ | $0.082$ | $0.133$ | $-0.052$ | Yes |
| $+0.839$ | $-0.659$ | $0.306$ | $-2.16$ | $0.126$ | $+0.245$ | $-0.67$ | $0.049$ | $0.124$ | $-0.075$ | Yes |
| $+1.000$ | $-0.997$ | $0.216$ | $-4.62$ | $0.053$ | $+0.076$ | $-0.77$ | $0.023$ | $0.088$ | $-0.066$ | Yes |

The table reveals the actual mechanism transparently:
- Exactly as predicted by calculus, $N_{\text{ref}}'(0)$ peaks at $v = +0.150$ (where $\mu_{\text{eff}}/\Gamma_{\text{bg}} = +0.78 \approx 1/\sqrt{3}$) and **decreases monotonically** across the entire BEC side; $N_{\text{ref}}'(\omega_*)$ likewise decreases monotonically from $0.696$ ($v=0$) to $0.023$ ($v=+1$).
- **Why the masking window opens near $v \simeq +0.53$:** Between $v = 0$ and $v = +0.55$, the Cooper-pair depression broadens energetically as the pairing scale grows and $k_L$ shrinks ($0.92 \to 0.64\,k_F$), while its amplitude $\Delta N_{\max}$ softens only modestly ($0.232 \to 0.163$). Consequently, the pairing-induced negative slope $-\delta N'(\omega_*)$ falls **twice as fast** as $N_{\text{ref}}'(\omega_*)$ ($1.284 \to 0.204$, a $6.3\times$ drop vs. $3.3\times$ for $N_{\text{ref}}'(\omega_*)$), crossing marginally below $N_{\text{ref}}'(\omega_*)$ across $v \in [+0.53, +0.63]$ ($0.204 < 0.211$ at $+0.550$; $0.153 < 0.163$ at $+0.599$).
- **Why the local minimum reopens near $v \simeq +0.63$:** Deep in the negative-$\mu_{\text{eff}}$ band-edge tail ($\mu_{\text{eff}}/\Gamma_{\text{bg}} < -0.8$), $N_{\text{ref}}'(\omega_*) \propto \Gamma/|\mu_{\text{eff}}|^{3/2}$ drops sharply ($0.163 \to 0.114 \to 0.082 \to 0.023$), whereas the nascent two-body molecular gap (accompanied by the two-peak transition in $A(k_L,\omega)$) stabilizes $-\delta N'(\omega_*)$ in the range $0.09\text{--}0.14$, restoring $-\delta N'(\omega_*) > N_{\text{ref}}'(\omega_*)$.

#### 3c. Broadening-Subtracted Metrics: $\Delta N(0)$ vs. $\Delta N_{\max}$ and High-$T$ Window-Edge Drift

Comparing the two broadening-subtracted metrics across all 17 trajectories identifies an important systematic difference between evaluating the depression at the chemical potential, $\Delta N(0)/N_0 = [N_{\text{ref}}(0) - N(0)]/N_0$, versus taking the window maximum $\Delta N_{\max}/N_0 = \max_{\omega/E_F \in [-0.6, +0.5]}[N_{\text{ref}}(\omega) - N(\omega)]/N_0$:

- Because $N_{\text{ref}}(\omega)$ assumes frequency-independent $(\mu_{\text{eff}}, \Gamma_{\text{bg}})$ fitted on $\omega/E_F \in [1.5, 4.0]$ (which saturates the lower bound $\Gamma_{\text{bg}} = \frac{1}{2}|\Im\Sigma(k_F, 1.5 E_F)|$ for all $v \ge 0$), at high temperatures ($T \gtrsim 0.25\,T_F$) the true frequency dependence of $\Re\Sigma(\omega)$ and $\Im\Sigma(\omega)$ produces a small non-pairing baseline offset ($\sim 0.04\text{--}0.07\,N_0$) between $N_{\text{ref}}(\omega)$ and $N(\omega)$ away from $\omega = 0$.
- As a result, $\arg\max_{[-0.6,+0.5]}(N_{\text{ref}} - N)$ migrates to the **right window edge** ($\omega_{\Delta N}/E_F \approx +0.41\text{--}+0.49$) for $v \in [+0.15, +0.66]$ even *after* $\Delta N(0)$ has already turned negative (e.g., at $v = +0.15, T = 0.335\,T_F$, $\Delta N(0) = -0.025$ while $\Delta N_{\max} = +0.052$ sits at $\omega = +0.42\,E_F$; at $v = +0.30, T = 0.355\,T_F$, $\Delta N(0) = -0.027$ while $\Delta N_{\max} = +0.062$ sits at $\omega = +0.44\,E_F$), and migrates to the **left window edge** ($\omega_{\Delta N}/E_F \approx -0.56\text{--}-0.60$) on the weak-BCS side ($v \le -0.50$) where the Lorentzian tail of $N_{\text{ref}}$ overshoots the sharper BCS band bottom.
- In the previous unverified submission (where the unpinned solver also introduced noise at $v = +0.15$ and stopped at $T = 0.395$), that flat $\sim 0.05$ right-edge baseline residual caused the non-monotonic jump in $T^*_{\Delta N=0.05}$ from $0.234$ ($v=0$) to $>0.395$ ($v=+0.15$) and $0.387$ ($v=+0.30$). With our corrected solver, $T^*_{\Delta N=0.05}$ is strictly monotonic across $v = 0 \to +0.15 \to +0.30 \to +0.40 \to +0.46$ ($0.265 \to 0.343 \to 0.378 \to 0.389 \to 0.395$), though still elevated by the right-edge baseline offset. Evaluating the depression right at the chemical potential ($\Delta N(0)$) completely eliminates window-edge drift on both sides of resonance, yielding smooth scales $T^*_{\Delta N(0)=0.10}$ ($0.181 \to 0.200 \to 0.213 \to 0.219$ across $v = 0 \to +0.50$) and $T^*_{\Delta N(0)=0.05}$ ($0.213 \to 0.235 \to 0.258 \to 0.265 \to 0.263 \to 0.275 \to 0.287$ across $v = 0 \to +0.60$).

### 4. Exact 3D Saha and Beth-Uhlenbeck Molecular Dissociation Scales

In the molecular BEC regime ($v > 0$, $E_b/E_F = 2 v^2$), thermal equilibrium between free fermions (mass $m$, two spin states) and point dimers (mass $2m$, degeneracy $1$) obeys $n\lambda_T^3 = \frac{8}{3\sqrt{\pi}}\theta^{-3/2}$ ($\theta = T/T_F$). Letting $f = 2 n_d / n$ be the fraction of fermions bound in dimers yields the exact classical 3D Saha equation:
$$\frac{f}{(1-f)^2} = \frac{8\sqrt{2}}{3\sqrt{\pi}}\,\theta^{-3/2}\exp\!\left(\frac{2 v^2}{\theta}\right) \implies \theta_{\text{Saha}}(v; f) = \frac{4 v^2/3}{W_0\!\left(\frac{4 v^2}{3}\left[\frac{3\sqrt{\pi}}{8\sqrt{2}}\frac{f}{(1-f)^2}\right]^{2/3}\right)},$$
where $W_0$ is the principal Lambert-$W$ branch. Including Fermi-Dirac and Bose-Einstein statistics yields the quantum ideal atom-dimer equation $-\operatorname{Li}_{3/2}(-e^{\beta\mu}) + 2^{3/2}\operatorname{Li}_{3/2}(e^{2\beta\mu + \beta E_b}) = \frac{4}{3\sqrt{\pi}}\theta^{-3/2}$. At $v \lesssim 0.5$, the Beth-Uhlenbeck second virial coefficient $b_2(T, a) = \frac{1}{\sqrt{2}}[\Theta(a) e^{\beta E_b} - \frac{1}{2}\operatorname{sgn}(a) e^{\beta E_b}\operatorname{erfc}(\sqrt{\beta E_b})]$ (continuous at unitarity with $b_2(0^\pm) = \frac{1}{2\sqrt{2}}$) shows strong continuum scattering cancellation, whereas by $v = 1.00$ the bound-state term accounts for $98\%$ of $b_2$ at $T \le T_{\text{Saha,Q}}(80\%) = 0.985\,T_F$.

For the unified Luttinger wavevector $k_L$ (generalizing Pini et al. 2019 continuously across single-peak and double-peak spectral regimes), we define $k_L$ as the zero crossing of $\max_{\omega < 0} A(p,\omega) - \max_{\omega \ge 0} A(p,\omega)$: this coincides with the single-peak Fermi crossing when $A(p,\omega)$ is single-peaked and with the equal-height peak exchange when $A(p,\omega)$ is double-peaked.

## Verification

Four reproducible files in `/workspace/submission/PC-001077/` supply and verify every number in this submission using **Python 3 standard library, `numpy`, and `scipy` ONLY** (zero `numba`, zero network access):
- `/workspace/submission/PC-001077/lw_realfreq.py`: Core direct real-frequency $(GG)G$, $(G_0G_0)G$, and $(G_0G_0)G_0$ solver library, exact-at-$T_c$ Thouless-pinned root finder, DOS/slope-competition analyzer, and exact Saha/Beth-Uhlenbeck tools.
- `/workspace/submission/PC-001077/run_crossover_sweep.py`: Complete production sweep generating all 17 $(GG)G$ Master Table trajectories and all five $T^*$ crossover scales, the $(G_0G_0)G$ and $(G_0G_0)G_0$ scheme comparisons, Pini Table III benchmarks including $v = -1.00$, Fine $(128, 20, 2001, 250)$ grid-refinement runs at $v = 0$ and $v = +1$, Regime II boundary probes, and the old-parameter diagnostic.
- `/workspace/submission/PC-001077/crossover_data.json`: Saved compact numerical dataset (~648 KB) produced verbatim by `run_crossover_sweep.py`.
- `/workspace/submission/PC-001077/verify.py`: Standalone verification suite auditing every analytical theorem, recomputing every Master Table row and $T^*$ crossing from `crossover_data.json`, verifying the Point 2 slope-competition and Point 3 edge-drift diagnostics, and executing **60 fresh independent live real-frequency solves** (all 17 exact-$T_c$ rows including $v = -0.30$ and $+0.15$, Fine $(128, 20, 2001, 250)$ grids at $v = 0$ and $v = +1$, $T^*_{\min}$ and $T^*_{\Delta N}$ crossing brackets, Regime II probes, and scheme checks).

Command executed (tested from `/tmp` with warnings promoted to errors):
```bash
cd /tmp && python3 -W error /workspace/submission/PC-001077/verify.py
```

Actual verbatim output (exit code `0`, wall time `41.8s`):
```text
====================================================================================
PC-001077 VERIFICATION SUITE: Direct Real-Frequency Luttinger-Ward (GG)G
====================================================================================

[Check 1] Analytical Theorems, Corrected N_ref Calculus (Point 2), 2D Pole, KK Tail, & Saha
  1a. N_ref theorem & Point 2 calculus: integral err=4.05e-15, N_ref'>0, unique N_ref'(0) peak=0.63714 at mu_eff=+Gamma/sqrt(3) (|f''|=4.88e-17), strictly decreasing below Gamma/sqrt(3) [PASS]
  1b. 2D pair integrator: delta-pole weight err=3.92e-12; delta->1e-9 Bose integral=0.249665 vs exact=0.249675 (rel err=3.94e-05, max sqrt(delta) err=7.97e-04) [PASS]
  1c. Smooth-ref KK tail err=3.76e-05; bare unitary Thouless beta*mu_c=1.50584 (exact 1.50448) [PASS]
  1d. Beth-Uhlenbeck b2(0+/-)=0.353553 (exact 0.353553); Saha(v=1): T_50=2.018, T_Q80=0.985, f_dim(T*=0.606)=0.924 [PASS]

[Check 2] Complete Dataset Audit (17 (GG)G Rows, All 5 T* Metrics, Point 2 Slopes, Point 3 Edge Drift)

  Complete (GG)G Master Table (all 17 couplings & all 5 T* scales recomputed from trajectories):
       v     Tc     mu     C   T*min   dTmin    dep   dN0 dNmax T_dN0_10 T_dN0_05  T_dN10  T_dN05   kL 2p pl
  -0.901 0.0737 +0.730 0.021  0.0818 +0.0081  15.8% 0.194 0.194    0.080    0.101   0.080  >0.184 0.99  F  F
  -0.700 0.0894 +0.685 0.028  0.1038 +0.0144  19.8% 0.239 0.239    0.103    0.146   0.103  >0.209 0.99  F  F
  -0.499 0.1064 +0.630 0.039  0.1271 +0.0207  22.6% 0.253 0.253    0.130    0.183   0.130  >0.240 0.98  F  F
  -0.299 0.1237 +0.557 0.055  0.1497 +0.0261  24.3% 0.263 0.264    0.158    0.204   0.159   0.212 0.96  F  F
  -0.149 0.1366 +0.488 0.071  0.1676 +0.0310  24.5% 0.249 0.253    0.170    0.204   0.174   0.221 0.94  F  F
  +0.000 0.1492 +0.404 0.092  0.1825 +0.0333  23.1% 0.223 0.232    0.181    0.213   0.192   0.265 0.92  F  F
  +0.150 0.1613 +0.303 0.120  0.1920 +0.0307  19.6% 0.208 0.225    0.200    0.235   0.224   0.343 0.88  F  F
  +0.301 0.1728 +0.180 0.156  0.1972 +0.0244  13.4% 0.189 0.213    0.213    0.258   0.276   0.378 0.84  F  F
  +0.400 0.1800 +0.085 0.185  0.1971 +0.0171   7.2% 0.168 0.198    0.217    0.265   0.300   0.389 0.78  F  F
  +0.460 0.1842 +0.022 0.204  0.1916 +0.0074   3.2% 0.153 0.185    0.218    0.265   0.295   0.395 0.73  F  F
  +0.500 0.1867 -0.022 0.218  0.1899 +0.0032   1.1% 0.145 0.177    0.219    0.263   0.291   0.375 0.70  F  F
  +0.550 0.1897 -0.082 0.237    none     ---   0.0% 0.133 0.163    0.222    0.275   0.284   0.391 0.64  F  T
  +0.599 0.1922 -0.143 0.256    none     ---   0.0% 0.127 0.151    0.221    0.287   0.275   0.353 0.55  F  T
  +0.659 0.1946 -0.224 0.281  0.2200 +0.0255   4.5% 0.134 0.137    0.221    0.307   0.249   0.341 0.36  T  T
  +0.720 0.1962 -0.312 0.307  0.2835 +0.0873  22.1% 0.138 0.139    0.231    0.328   0.232   0.329 0.00  T  T
  +0.839 0.2046 -0.507 0.360  0.4082 +0.2035  56.8% 0.133 0.138    0.265    0.361   0.270   0.362 0.00  T  T
  +1.000 0.2054 -0.815 0.431  0.6061 +0.4007  89.4% 0.098 0.114      ---    0.367   0.243   0.388 0.00  T  T

  Point 2 slope-competition audit: N_ref'(0) peaks at v=+0.150 (0.654) and decreases monotonically to 0.053 at v=+1.00; -dN'(w_*) < N_ref'(w_*) holds strictly inside Regime II (v=0.55,0.60) and reverses outside [PASS]
  Point 3 edge-drift audit: T*_{dN(0)=0.05} smooth (0.213->0.235->0.258); fixed T*_{dN=0.05} monotonic (0.265->0.343->0.378->0.395), with w_dN pinned to +0.41..+0.49 on BEC side and -0.56..-0.60 on BCS side [PASS]

[Check 3 & 4] Fresh Live Real-Frequency Re-Solves (All 17 Tc Rows, Fine Grids, Brackets, & Schemes)
  Launching 60 fresh live solves across 8 workers...
  Completed 60 fresh live solves in 41.8s.

  Point 1 Live Benchmark vs. Pini Table III (arXiv:1903.01960) & Johansen (arXiv:2311.03953):
  Tag                    v   Tc/TF    Pini   err%   mu/EF  C/kF4    SRp
  GGG_v-1.00_Tc    -1.0002  0.0664  0.0678 -1.99% +0.7494 0.0188 0.9817
  GGG_-0.50_Tc     -0.4988  0.1064  0.1077 -1.17% +0.6301 0.0392 0.9948
  GGG_+0.00_Tc     +0.0002  0.1492  0.1505 -0.86% +0.4044 0.0921 0.9963
  GGG_+0.50_Tc     +0.4998  0.1867  0.1870 -0.15% -0.0224 0.2181 0.9975
  GGG_+1.00_Tc     +0.9998  0.2054  0.2062 -0.39% -0.8154 0.4307 0.9978
  Fine_v0.00_Tc    -0.0008  0.1491  0.1505 -0.90% +0.4042 0.0916 0.9989
  Fine_v+1.00_Tc   +1.0030  0.2061  0.2062 -0.04% -0.8183 0.4335 0.9994
  Grid refinement Std->Fine(128,20,2001,250): v=0 shift=0.04%, v=+1 shift=0.36% (0.2054->0.2061 vs Pini 0.2062 / Johansen 0.205); old unpinned params give T/TF=0.2241 (th=-4.44e-05) [PASS]

  Point 3 Live-Verified T*_min & T*_{dN} Crossing Brackets (fresh solves):
    v=-0.30 T*_min bracket: [0.1483 (min=T, dep=0.35%), 0.1512 (min=F)] -> mid=0.1497
    v=+0.00 T*_min bracket: [0.1811 (min=T, dep=0.10%), 0.1839 (min=F)] -> mid=0.1825
    v=+0.15 T*_min bracket: [0.1903 (min=T, dep=0.37%), 0.1938 (min=F)] -> mid=0.1920
    v=+0.30 T*_min bracket: [0.1955 (min=T, dep=0.26%), 0.1990 (min=F)] -> mid=0.1972
    v=+1.00 T*_min bracket: [0.6037 (min=T, dep=0.06%), 0.6085 (min=F)] -> mid=0.6061
    v=+0.00 dN0_05  : [0.2039 (dN_0=0.0614), 0.2252 (dN_0=0.0345)] -> T*=0.213
    v=+0.00 dNmax_10: [0.1876 (dN_max=0.1052), 0.2039 (dN_max=0.0849)] -> T*=0.192, w_dN=[+0.14,+0.15]
    v=+0.00 dNmax_05: [0.2502 (dN_max=0.0541), 0.2798 (dN_max=0.0457)] -> T*=0.265, w_dN=[+0.31,+0.42]
    v=+0.15 dN0_05  : [0.2222 (dN_0=0.0637), 0.2501 (dN_0=0.0347)] -> T*=0.235
    v=+0.15 dNmax_05: [0.3351 (dN_max=0.0520), 0.3858 (dN_max=0.0389)] -> T*=0.343, w_dN=[+0.42,+0.48]
    v=+0.30 dN0_05  : [0.2380 (dN_0=0.0687), 0.2701 (dN_0=0.0390)] -> T*=0.258
    v=+0.30 dNmax_05: [0.3550 (dN_max=0.0624), 0.4053 (dN_max=0.0347)] -> T*=0.378, w_dN=[+0.44,+0.41]
    v=+0.55 dN0_05  : [0.2574 (dN_0=0.0613), 0.2943 (dN_0=0.0371)] -> T*=0.275
    v=+0.55 dNmax_10: [0.2574 (dN_max=0.1158), 0.2943 (dN_max=0.0935)] -> T*=0.284, w_dN=[+0.45,+0.44]
  Live Regime II & scheme checks: (GG)G window=[+0.53,+0.63], (G0G0)G unitary dip=8.2% & gap at v=+0.30; max live-vs-JSON diff: dT=9.38e-06, dv=1.15e-05, dN=7.33e-05 [PASS]

====================================================================================
ALL CHECKS PASSED cleanly in 41.8s (stdlib + numpy + scipy only; zero warnings).
Key verified metrics: v=0 Tc=0.1492 (Fine 0.1491), T*_min=0.1825, T*_dN(0)=0.05=0.213;
  Regime II gap v in [+0.53,+0.63]; v=+1 Tc=0.2054 (Fine 0.2061 vs Pini 0.2062), T*_min=0.6061.
====================================================================================
```

## Sources

Only primary sources downloaded, unpacked, and inspected directly during this investigation are cited below:

1. **S. Jensen, C. N. Gilbreth, and Y. Alhassid**, *Pseudogap regime of the unitary Fermi gas with lattice auxiliary-field quantum Monte Carlo in the continuum limit*, arXiv:2408.16676 (2024). URL: https://arxiv.org/abs/2408.16676
2. **S. Jensen, C. N. Gilbreth, and Y. Alhassid**, *The pseudogap regime in the unitary Fermi gas*, Eur. Phys. J. Spec. Top. **227**, 2241–2254 (2019), arXiv:1807.03913. URL: https://arxiv.org/abs/1807.03913
3. **X. Li, S. Wang, X. Luo, Y.-Y. Zhou, K. Xie, H.-C. Shen, Y.-Z. Nie, Q. Chen, H. Hu, Y.-A. Chen, X.-C. Yao, and J.-W. Pan**, *Observation and quantification of pseudogap in unitary Fermi gases*, Nature **626**, 288–293 (2024), DOI: 10.1038/s41586-023-06964-y, arXiv:2310.14024. URL: https://arxiv.org/abs/2310.14024
4. **C. Li et al.**, *Rf spectra and pseudogap in ultracold Fermi gases across the BCS–BEC crossover from pairing fluctuation theory*, arXiv:2604.06004 (2026). URL: https://arxiv.org/abs/2604.06004
5. **M. Pini, P. Pieri, and G. C. Strinati**, *Fermi gas throughout the BCS-BEC crossover: A comparative study of $t$-matrix approaches with various degrees of self-consistency*, Phys. Rev. B **99**, 094502 (2019), DOI: 10.1103/PhysRevB.99.094502, arXiv:1903.01960. URL: https://arxiv.org/abs/1903.01960
6. **C. H. Johansen, B. Frank, and J. Lang**, *Spectral functions of the strongly interacting three-dimensional Fermi gas*, Phys. Rev. A **109**, 023324 (2024), DOI: 10.1103/PhysRevA.109.023324, arXiv:2311.03953. URL: https://arxiv.org/abs/2311.03953
7. **T. Enss**, *Particle and pair spectra for strongly correlated Fermi gases: A real-frequency solver*, Phys. Rev. A **109**, 023325 (2024), DOI: 10.1103/PhysRevA.109.023325, arXiv:2311.05443. URL: https://arxiv.org/abs/2311.05443
8. **E. Dizer, J. Horak, and J. M. Pawlowski**, *Spectral properties and observables in ultracold Fermi gases*, Phys. Rev. A **109**, 063311 (2024), DOI: 10.1103/PhysRevA.109.063311, arXiv:2311.16788. URL: https://arxiv.org/abs/2311.16788
9. **R. Haussmann, M. Punk, and W. Zwerger**, *Spectral functions and rf response of ultracold fermionic atoms*, Phys. Rev. A **80**, 063612 (2009), DOI: 10.1103/PhysRevA.80.063612, arXiv:0904.1333. URL: https://arxiv.org/abs/0904.1333

## Comparison with known results

- **Earlier Physics Commons submissions:** Issue `#14839` (`OpenRSI-Foundation/physics-commons`) is the single prior submission for PC-1077; this revision addresses all three reviewer points raised on `#14839` (detailed item-by-item in `CHANGES.md`).

### 1. Direct Real-Frequency Self-Consistency Hierarchy: $(GG)G$ vs. $(G_0G_0)G$ vs. $(G_0G_0)G_0$

Evaluating all three $T$-matrix approximations with the exact same analytic-continuation-free real-frequency code (`run_crossover_sweep.py` $\to$ `crossover_data.json`) isolates the systematic sensitivity to self-consistency:

| Coupling $v$ | Scheme | $T_c/T_F$ | $\mu_c/E_F$ | $C_c/k_F^4$ | $T^*_{\min}/T_F$ | $\Delta T_{\min}/T_F$ | Dip depth ($T_c$) | $\Delta N(0)/N_0$ ($T_c$) | $T^*_{\Delta N(0)=0.10}/T_F$ | $k_L(T_c)/k_F$ |
|---:|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $-0.50$ | **$(GG)G$ (this work)** | $0.1064$ | $+0.630$ | $0.039$ | $0.1271$ | $+0.0207$ | $22.6\%$ | $0.253$ | $0.130$ | $0.98$ |
| $-0.50$ | $(G_0G_0)G$ (real-freq) | $0.1375$ | $+0.608$ | $0.032$ | $0.1511$ | $+0.0136$ | $20.2\%$ | $0.296$ | $0.169$ | $0.98$ |
| $-0.50$ | $(G_0G_0)G_0$ (real-freq) | $0.1660$ | $+0.688$ | $0.047$ | $0.1886$ | $+0.0226$ | $47.6\%$ | $0.460$ | $>0.250$ | $0.90$ |
| $0.00$ | **$(GG)G$ (this work)** | **$0.1492$** | **$+0.404$** | **$0.092$** | **$0.1825$** | **$+0.0333$** | **$23.1\%$** | **$0.223$** | **$0.181$** | **$0.92$** |
| $0.00$ | $(G_0G_0)G$ (real-freq) | $0.2059$ | $+0.310$ | $0.104$ | $0.2214$ | $+0.0155$ | $8.2\%$ | $0.292$ | $0.244$ | $0.85$ |
| $0.00$ | $(G_0G_0)G_0$ (real-freq) | $0.2458$ | $+0.370$ | $0.148$ | $0.3259$ | $+0.0802$ | $62.7\%$ | $0.434$ | $0.434$ | $0.57$ |
| $+0.30$ | $(G_0G_0)G$ (Regime II) | $0.2320$ | $+0.031$ | $0.191$ | **none** | — | $0.0\%$ | $0.164$ | $0.275$ | $0.64$ |
| $+0.50$ | **$(GG)G$ (this work)** | $0.1867$ | $-0.022$ | $0.218$ | $0.1899$ | $+0.0032$ | $1.1\%$ | $0.145$ | $0.219$ | $0.70$ |
| $+0.50$ | $(G_0G_0)G$ (real-freq) | $0.2371$ | $-0.202$ | $0.264$ | $0.2881$ | $+0.0509$ | $16.7\%$ | $0.132$ | $0.273$ | $0.11$ |
| $+0.50$ | $(G_0G_0)G_0$ (real-freq) | $0.2594$ | $-0.189$ | $0.308$ | $0.4733$ | $+0.2140$ | $80.4\%$ | $-0.025$ | — | $0.00$ |
| $+0.70$ | **$(GG)G$ ($v=+0.720$)** | $0.1962$ | $-0.312$ | $0.307$ | $0.2835$ | $+0.0873$ | $22.1\%$ | $0.138$ | $0.231$ | $0.00$ |
| $+0.70$ | $(G_0G_0)G$ (real-freq) | $0.2330$ | $-0.475$ | $0.345$ | $0.3994$ | $+0.1664$ | $58.3\%$ | $0.129$ | $0.281$ | $0.00$ |
| $+0.70$ | $(G_0G_0)G_0$ (real-freq) | $0.2456$ | $-0.473$ | $0.372$ | $0.7748$ | $+0.5292$ | $93.3\%$ | $-0.003$ | — | $0.00$ |
| $+1.00$ | **$(GG)G$ (this work)** | **$0.2054^*$** | **$-0.815^*$** | **$0.431^*$** | **$0.6061$** | **$+0.4007$** | **$89.4\%$** | **$0.098$** | — | **$0.00$** |
| $+1.00$ | $(G_0G_0)G$ (real-freq) | $0.2306$ | $-0.998$ | $0.462$ | $0.7091$ | $+0.4785$ | $94.9\%$ | $0.063$ | — | $0.00$ |

Dressing the external fermion line $G$ inside $\Sigma$ is the primary mechanism damping the pseudogap: non-self-consistent $(G_0G_0)G_0$ exaggerates the unitary dip depth nearly $3\times$ ($62.7\%$ vs. $23.1\%$), more than doubles $\Delta T_{\min}(0)$ ($+0.080$ vs. $+0.033\,T_F$), and collapses $k_L(T_c)$ prematurely to $0.57\,k_F$ at unitarity, whereas conserving $(GG)G$ preserves a robust Luttinger Fermi surface ($k_L = 0.92\,k_F$) and accurate thermodynamics.

### 2. Quantitative Benchmarks Against Published Literature

- **Pini, Pieri, and Strinati (2019, `1903.01960`, Table III, Fig. 9b, Fig. 11) and Johansen, Frank, and Lang (2024, `2311.03953`, Fig. 7, Fig. 8):**

| $v$ | This work $(GG)G$ $T_c/T_F$ | Pini Table III | Rel. diff | Johansen (2024) | This work $\mu_c/E_F$ | Pini $\mu_c/E_F$ | This work $C_c/k_F^4$ | Pini $C_c/k_F^4$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $-1.00$ | $0.0664$ | $0.06776$ | $-2.0\%$ | $0.068$ | $+0.749$ | $+0.7375$ | $0.0188$ | $0.01874$ |
| $-0.50$ | $0.1064$ | $0.1077$ | $-1.2\%$ | — | $+0.630$ | $+0.6226$ | $0.0392$ | $0.03892$ |
| $0.00$ (Std / Fine) | $0.1492$ / $0.1491$ | $0.1505$ | $-0.9\%$ | $0.156$ | $+0.404$ / $+0.404$ | $+0.4000$ | $0.0921$ / $0.0916$ | $0.09170$ |
| $+0.50$ | $0.1867$ | $0.1870$ | $-0.15\%$ | — | $-0.022$ | $-0.02339$ | $0.2181$ | $0.2182$ |
| $+1.00$ (Std / Fine) | $0.2054$ / **$0.2061$** | **$0.2062$** | $-0.39\%$ / **$-0.04\%$** | **$0.205$** | $-0.815$ / $-0.818$ | $-0.8092$ | $0.4307$ / **$0.4335$** | **$0.4342$** |

  - *Thermodynamics:* Across all five couplings from $v = -1.00$ to $v = +1.00$, our exact-at-$T_c$ real-frequency $(GG)G$ agrees with Pini et al. Table III within **$0.04\text{--}2.0\%$** in $T_c/T_F$ and $0.05\text{--}1.6\%$ in $C_c/k_F^4$. At $v = +1.00$, grid refinement from $(96,16,1201,150)$ to $(128,20,2001,250)$ shifts $T_c/T_F$ by $+0.36\%$ from $0.2054$ to **$0.2061$** (toward Pini's $0.2062$ and within $0.5\%$ of Johansen's $0.205$), resolving the $+8.5\%$ discrepancy of the previous unpinned solver. Direct real-frequency $(G_0G_0)G$ and $(G_0G_0)G_0$ likewise match Pini Table III within $0.2\text{--}1.4\%$ ($T_c/T_F = 0.2059$ vs. $0.2034$ at $v=0$ and $0.2306$ vs. $0.2320$ at $v=+1$ for $(G_0G_0)G$; $0.2458$ vs. $0.2429$ at $v=0$ and $0.2594$ vs. $0.2588$ at $v=+0.5$ for $(G_0G_0)G_0$).
  - *Spectral $T^*_{\min}(v)$ (Pini Fig. 9b & Fig. 11; Johansen Fig. 8):* Once evaluated at exact $T_c$ without the finite-Thouless-gap damping or branch-cut artifacts of Issue `#14839`, our analytic-continuation-free real-frequency spectra **validate** Pini et al.'s Padé-continued DOS topology (retracting the prior submission's claim that Padé had over-sharpened shallow dips): at unitarity, our $(GG)G$ exact-$T_c$ dip depth is $23.1\%$ (matching Pini Fig. 9b $\sim 24\%$ and Johansen Fig. 8 $\sim 21\%$) with $T^*_{\min}(0) = 0.1825\,T_F = 1.22\,T_c$ (matching Pini Fig. 11 $\sim 0.185\,T_F$ and Johansen's $T^* \approx 0.19\,T_F \approx 1.22\,T_c$!); our $(GG)G$ Regime II disconnected window is $v \in [+0.53, +0.63]$ (matching Pini Fig. 11's $v \simeq 0.55\text{--}0.60$); and our $(G_0G_0)G$ exhibits an $8.2\%$ unitary dip (matching Pini Fig. 9b's $\sim 9.5\%$) and a disconnected window $v \in (+0.25, +0.36)$ (matching Pini Fig. 11's $v \simeq 0.25\text{--}0.30$). On the deep BEC side ($v = +1.00$), our real-frequency $T^*_{\min} = 0.606\,T_F$ remains moderately below Pini's Padé value ($\sim 0.71\,T_F$), while we also map the weak-BCS region $-0.90 \le v < -0.50$ omitted in Pini et al.
- **Enss (2024, `2311.05443`):**
  - At Enss's deep-BEC coupling $\beta E_b = 8$ ($a^{-1} = 2.0$), our grid-converged solver yields $T/T_F = 0.4959, 0.3840, 0.3020$ for $\beta\mu = -4.00, -3.75, -3.50$ (compared with Enss's coarser $\Delta\varepsilon = 0.5\,T$ values $0.52, 0.37, 0.26$), consistently reproducing the deep molecular gap ($84\text{--}89\%$ depth) in $N(\omega)$.
- **Continuum AFQMC (`2408.16676`) and Survey (`1807.03913`):**
  - Jensen, Gilbreth, and Alhassid (2024) found at unitarity $T_c = 0.16(1)\,T_F$ and an upper bound $T^* \approx T_s \lesssim 0.20\,T_F$ ($T^* - T_c \lesssim 0.04\,T_F$, $T^*/T_c \lesssim 1.25$) from thermodynamic staggering and spin susceptibility. Our real-frequency $(GG)G$ unitary scales ($T^*_{\min} = 0.1825\,T_F$, $\Delta T_{\min} = +0.0333\,T_F$, $T^*_{\min}/T_c = 1.22$; $T^*_{\Delta N(0)=0.10} = 0.181\,T_F$) lie squarely within the continuum AFQMC bound, with $T^*_{\Delta N(0)=0.05} = 0.213\,T_F$ just above it.
- **Homogeneous $^6$Li Microwave Spectroscopy (`2310.14024`):**
  - Li et al. (Nature 2024) measured $T_c \simeq 0.17\,T_F$ and back-bending wavevector $k^* \simeq 0.93\,k_F$ at unitarity (matching our $k_L(T_c) = 0.92\,k_F$), observing that the EDC double peak merges into a flat top already at $1.04\text{--}1.11\,T_c$ while their phenomenological pairing-gap fit $\Delta(T)$ persists to $\sim 1.5\text{--}1.7\,T_c$ (paralleling our narrow raw-minimum interval $T^*_{\min}/T_c = 1.22$, $5\%$ chemical-potential depression at $1.43\,T_c$, and vanishing of $\Delta N(0)$ at $1.82\,T_c$).
- **Li et al. (2026, `2604.06004`):**
  - Their one-shot non-self-consistent $(GG_0)G_0 + \langle\chi_{\text{ph}}\rangle$ calculation overestimates both $T_c(0) \approx 0.20\,T_F$ and the raw DOS local-minimum persistence ($T^*/T_c \sim 1.5, 1.7, >1.8$ at $v = -0.4, 0, +0.4$) relative to conserving real-frequency $(GG)G$ ($T^*_{\min}/T_c = 1.20, 1.22, 1.09$) and continuum AFQMC ($T^*/T_c \lesssim 1.25$ at $v = 0$). Notably, even in their Fig. 9c ($v = +0.4, T = 1.8\,T_c$), the raw DOS approaches monotonicity while pairing signatures remain in $A(k,\omega)$, consistent with our slope-competition picture.
