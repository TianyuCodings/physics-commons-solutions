# Coupled 5-Orbital Orbital-Selective RPA and Causal Multiband $s^\pm$ Hund's-Metal Eliashberg Model Study of Iron-Based Superconductors (PC-000924 / PC-924)

## Result

We present a coupled **microscopic-input 5-orbital orbital-selective RPA (OS-RPA) + causal multiband $s^\pm$ Hund's-metal Eliashberg model study** bearing on both open quantitative regularities of bulk iron-based superconductors (FeSCs) with hole and electron Fermi pockets — **(i)** the materials trend of $T_c$ and gap structure versus anion height $h_{\rm Pn} \in [1.14, 1.77]\,\text{\AA}$, and **(ii)** the large $2\Delta_{\max}/(k_B T_c) \in [6.0, 8.5]$ ratios and enhanced specific-heat jumps $\Delta C/(\gamma_n T_c) \approx 2.1\text{--}2.5$. We establish five analytical and numerical results (every number reproduced from scratch by `verify.py`):

1. **Theorem 1 — Kramers–Kronig Causality Bounds & Shape-Robust Single-Band Gap-vs.-Calorimetry Constraint:**
   - For *any* causal bosonic spectral density $\alpha^2 F(\nu) \ge 0$ ($\not\equiv 0$), the effective Matsubara decay exponent satisfies the exact bound
     $$0 < \gamma_{\rm eff}(\Omega) \equiv -\frac{d\ln\lambda(i\Omega)}{d\ln\Omega} = 2\left\langle \frac{\Omega^2}{\Omega^2+\nu^2}\right\rangle_{\!\Omega} < 2 \qquad (\forall\,\Omega > 0),$$
     strictly forbidding the scale-free $\gamma \to 3$ divergence for any causal boson and forcing $\gamma_{\rm eff}(\Omega) \to 2^-$ above the UV orbital-Kondo scale $\omega_H = T_K^{\rm orb}$. Matching $\lambda(i\Omega) \to (\Omega_0/|\Omega|)^\gamma$ on $[\omega_L, \omega_H]$ fixes the exact IR mass-enhancement normalization $\lambda(0) = c_0(\gamma)(\Omega_0/\omega_L)^\gamma$ (for $\omega_H \to \infty$), with
     $$c_0^{\rm alg}(\gamma) = \frac{\sqrt{\pi}}{\Gamma(1-\gamma/2)\,\Gamma((1+\gamma)/2)} \quad (c_0^{\rm alg}(1)=1,\; c_0^{\rm alg}(1.2)=0.839927), \qquad c_0^{\rm pw}(\gamma) = \frac{\sin(\pi\gamma/2)}{\pi}\left(2+\frac{2}{\gamma}\right) \quad (c_0^{\rm pw}(1.2)=1.110013).$$
   - Solving the Matsubara and Marsiglio–Schossmann–Carbotte (MSC) real-axis Eliashberg equations across six causal IR/UV spectral shapes (`alg/16-alg`, `alg/16-exp`, `alg/64-alg`, `alg/inf`, `pw/16-alg`, `pw/inf`) shows that the single-band gap ratio **depends on the IR/UV spectral shape** — there is no universal single-band ceiling below $6.0$: at fixed $\omega_L/\Omega_0 = 0.25$ and $0.20$, the smooth algebraic kernel `alg/16-alg` gives $2\Delta_{\rm edge}/(k_B T_c) = 5.541$ ($\lambda_0=4.26$) and $5.805$ ($\lambda_0=5.57$), whereas the sharp-kink piecewise kernel `pw/16-alg` gives $6.007$ ($\lambda_0=5.68$) and $6.272$ ($\lambda_0=7.42$), primarily because $c_0^{\rm pw}(1.2)$ is $32.2\%$ larger than $c_0^{\rm alg}(1.2)$ and secondarily due to a $3\text{--}8\%$ shape shift even at matched $\lambda_0$ (at $\lambda_0 = 5.50$, the six shapes span $2\Delta_{\rm edge}/(k_B T_c) \in [5.596, 5.974]$; at $\lambda_0 = 8.00$, $[5.862, 6.346]$).
   - What **is** robust across all six tested causal $\gamma=1.2$ spectral shapes is a **joint gap-vs.-calorimetry constraint**: reaching $2\Delta_{\rm edge}/(k_B T_c) \ge 6.0$ inside a single-band causal model always requires $\lambda_0 \gtrsim 5.7\text{--}9.5$ and simultaneously depresses the specific-heat jump **below the BCS limit** ($\Delta C/(\gamma_{\rm FL} T_c) \le 1.363 < 1.426$, falling to $0.416\text{--}1.155$ at $2\Delta_{\rm edge}/(k_B T_c) \in [6.27, 7.40]$), contradicting the simultaneous large gaps and enhanced $\Delta C/(\gamma_n T_c) \approx 2.11\text{--}2.5$ of optimal Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ and FeTe$_{0.57}$Se$_{0.43}$.

2. **Theorem 2 — Multiband $s^\pm$ IR Collapse, Intrinsic $T_c(\omega_L/\Omega_0)$ Dome, Exact Feedback-Dome Mapping, and Tricritical Boundary:**
   - In multiband $s^\pm$ Eliashberg theory with repulsive spin fluctuations ($c^P = -c^Z$), the $\Omega_m = 0$ ($m=n$) thermal self-action term does not cancel whenever intraband repulsion $r_{\rm intra} > 0$ or band asymmetry $\beta = N_2/N_1 \neq 1$ is present. For symmetric 2-band $s^\pm$ with any $r_{\rm intra} \in (0, 1)$, sending $\omega_L = T_K^{\rm sp} \to 0$ eliminates $\Omega_0$ from the linearized gap equation and forces
     $$T_c(\omega_L) \longrightarrow \kappa(r_{\rm intra}, \gamma)\,\omega_L \longrightarrow 0 \qquad (T_c/\omega_L \to 1.158 \text{ at } r_{\rm intra}=0.10, \gamma=1.2),$$
     whereas $s^{++}$ retains a finite limit $T_c(\omega_L \to 0) = 0.25869\,\Omega_0$. Thus IR regularization by $T_K^{\rm sp}$ is mathematically mandatory for $s^\pm$ Hund's metals and automatically generates a non-monotonic $T_c(\omega_L/\Omega_0)$ dome peaking near $\omega_L^{\rm opt}/\Omega_0 \approx 0.35\text{--}0.45$.
   - Evaluating the exact real-axis gap ratios **with** self-consistent sum-rule-conserving spin-resonance feedback across the full high-$T_c$ dome window $\omega_L/\Omega_0 \in [0.15, 0.45]$ ($r_{\rm intra} = 0.10$, $\gamma = 1.2$, $\omega_H = 16\omega_L$) yields:
     - **Pre-feedback ($f_{\rm gap}=0$):** $2\Delta_{\max,\rm edge}/(k_B T_c) \in [5.50, 7.77]$ ($\beta=2$) and $[5.86, 7.72]$ ($\beta=4$).
     - **Partial gapping ($f_{\rm gap}=0.5$):** $[5.59, 8.66]$ ($\beta=2$) and $[5.95, 8.41]$ ($\beta=4$).
     - **Full low-energy gapping ($f_{\rm gap}=1.0$):** **$[5.688, 9.905]$ ($\beta=2$)** and **$[6.032, 9.306]$ ($\beta=4$)** — exceeding $8.5$ at $\omega_L = 0.15$ ($\lambda_0 = 7.87$) because removing $22\text{--}37\%$ of the total spin spectral weight below $\omega_{\rm res}$ eliminates the strong low-$T$ thermal pair-breaker that suppressed $T_c$, and falling to $5.688$ ($\beta=2$) at $\omega_L = 0.45$. The parameter window that falls strictly inside $[6.0, 8.5]$ at $f_{\rm gap} = 1.0$ is $\omega_L/\Omega_0 \in [0.20, 0.35]$ ($\lambda_0 \in [2.85, 5.57]$, giving $[6.28, 8.30]$) for $\beta = 2$, and $\omega_L/\Omega_0 \in [0.20, 0.45]$ ($\lambda_0 \in [2.11, 5.57]$, giving $[6.03, 8.14]$) for $\beta = 4$.
   - The non-canceling $m=n$ thermal pair-breaker yields a strictly negative Ginzburg–Landau quartic shift $\delta\beta_{\rm GL}^{\rm th} < 0$. At symmetric $\beta = 1$, this keeps the transition second-order while driving a non-monotonic peak in $\Delta C/(\gamma_{\rm FL} T_c)$ near $r \approx 0.20$ ($1.73 \to 2.85 \to 1.76$ at $\omega_L = 0.35$; $1.06 \to 4.14 \to 2.15$ at $\omega_L = 0.15$). For asymmetric bands ($\beta = 2, 4$), however, we identify a **tricritical boundary $r_c(\beta, \omega_L)$** beyond which $\beta_{\rm GL}$ turns negative and the transition becomes **first-order** ($\Delta F(1.01\,T_c^{\rm lin}) < 0$): at $\omega_L = 0.25$, the transition is second-order for $r \le 0.20$ ($\beta=2$) and $r \le 0.15$ ($\beta=4$), turning first-order at $r \ge 0.25$ ($\beta=2$) and $r \ge 0.20$ ($\beta=4$). This proves that the *low-frequency* ($\Omega \to 0$) thermal pair-breaking ratio $r_{\rm th}$ in real second-order FeSCs must be substantially smaller than the static RPA same-sign ratio $r_{\rm ss}$, reflecting frequency separation between critical stripe $(\pi,0)$ fluctuations and stiffer non-critical background fluctuations.

3. **Four-Step Gap-Ratio Decomposition, $(r, \beta, \omega_L, f_{\rm gap})$ Sensitivity Surface & Parametric 3-Band Illustration:**
   - At $\omega_L/\Omega_0 = 0.35$ ($\lambda_0 = 2.848$, $\beta=4$, $r=0.10$), $2\Delta_{\max,\rm edge}/(k_B T_c)$ decomposes additively as $3.53 \xrightarrow{+1.61} 5.142 \text{ (1-band causal)} \xrightarrow{+0.732} 5.874 \text{ (2-band } s^\pm,\, r=0) \xrightarrow{+0.371} 6.245 \text{ (+ thermal PB)} \xrightarrow{+0.297} 6.542 \text{ (+ sum-rule FB, err } 0.0\times 10^0)$, whereas flipping only the pairing sign ($s^\pm \to s^{++}$) lowers gap asymmetry from $1.84$ to $1.29$, $\Delta C/(\gamma_{\rm FL} T_c)$ from $2.10$ to $1.70$, and $2\Delta_{\max}/(k_B T_c)$ from $6.245$ to $5.987$.
   - We map the full 2nd-order $(r, \beta, \omega_L, f_{\rm gap})$ surface across $r \in \{0.05, 0.10, 0.15\}$, $\beta \in \{2, 4\}$, $\omega_L \in \{0.15, 0.25, 0.35, 0.45\}$, $f_{\rm gap} \in \{0, 0.5, 1.0\}$, and separately document **calibrated parametric 3-band model scenarios** (explicitly disclosed as hand-chosen model couplings/scales, not ab-initio predictions) showing how a small inner hole pocket ($w_1 = 0.10$) splits ARPES $\Delta_{\max}$ from bulk $\Delta_{\rm avg}$ in LiFeAs.

4. **5-Orbital Miyake + YHK OS-RPA Across $h_{\rm Pn} = 1.14\text{--}1.77\,\text{\AA}$ — Explicit Unscaled cRPA, Uniform Screening, Fixed-$S$ Sensitivity & LaFePO $n=6.00$:**
   - Combining Miyake et al. (2010) 5-orbital MLWF+cRPA Hamiltonians with Yin–Haule–Kotliar (2011) DFT+DMFT orbital weights $Z_m = (m^*_m/m_{\rm band})^{-1}$ via the Luttinger-preserving quasiparticle Hamiltonian $\tilde H(\mathbf{k}) = \mathbf{Z}^{1/2}(H_0(\mathbf{k})-\mu)\mathbf{Z}^{1/2}$ reduces the bare-RPA Stoner instability ($S_0^{\rm bare} = 1.47\text{--}3.98$) to $S_0 \in [0.626, 1.107]$ and collapses FeTe's $d_{xy}$ stripe bubble $\chi^0_{xy}(\pi,0)$ by $7.8\times$ ($0.959 \to 0.123$).
   - **We report all three interaction prescriptions transparently** (unscaled raw cRPA, uniform global screening, and per-compound Stoner normalization):
     - **Unscaled raw cRPA ($\alpha = 1.00$):** **FeSe ($S_0 = 1.107 > 1$) lies past the static RPA Stoner instability** and cannot be evaluated without screening/rescaling. The remaining five canonical compounds (+ optimally hole-doped BKFA $n=5.80$ and VCA FeTe$_{0.55}$Se$_{0.45}$) are all stable ($S_0 \in [0.626, 0.947]$) and $s^\pm$, with eigenvalues peaking strongly at BKFA ($\lambda_s = 0.4784$, $S_0=0.904$) and **collapsing in FeTe to $\lambda_s = 0.0344$** ($6.0\times$ below the $S=0.90$-rescaled value $0.2081$, where FeTe's $U, J$ had been scaled up by $\alpha = 1.437$).
     - **Single uniform global screening ($\alpha_{\rm glob} = 0.85$, preserving all relative cRPA ratios):** brings all eight systems below $S = 1$ ($S_{\rm eff} \in [0.532, 0.941]$), stabilizes nodeless $s^\pm$ in FeSe ($\lambda_s = 0.3106 > \lambda_{d} = 0.1885$), and keeps FeTe collapsed ($\lambda_s = 0.0182$).
     - **Per-compound Stoner-normalized sensitivity ($S \in \{0.85, 0.90, 0.95, 0.98\}$):** explicitly reports $\alpha = S/S_0 \in [0.813, 1.437]$ at $S=0.90$, confirms $s^\pm$ symmetry across all $S$, and shows $r_{\rm ss}(S)$ decreases with $S$ yet remains strictly positive ($0.250\text{--}0.447$ at $S=0.98$, rising from $0.250\text{--}0.266$ at low $h_{\rm Pn}$ to $0.447$ in FeTe).
   - **Stoichiometric LaFePO ($n = 6.00$):** In Miyake's unmodified 2D tight-binding model at $n = 6.00$, a $d_{3z^2-r^2}$ hole pocket around $M=(\pi,\pi)$ accounts for **$64.0\%$ of the 2D Fermi-surface DOS**, driving a $\mathbf{q}\approx(0,0)$ Stoner instability ($S_0 = 1.759 > 1$, vs. stripe $S_{\pi 0} = 0.875$) and yielding a **leading $d_{xy}$ state** ($\lambda_{d_{xy}} = 0.2055 > \lambda_{d_{x^2-y^2}} = 0.1283$, $\lambda_s = 0.0000$) even after rescaling to $S=0.90$. Shifting only $\epsilon_{3z^2-r^2}$ by $-0.20$ eV at stoichiometric $n=6.00$ (mimicking the strong 3D $k_z$ dispersion of $d_{3z^2-r^2}$ discussed in Kuroki et al. 2009 Sec. VII.A and Kemper et al. 2010) removes the 2D $d_{3z^2-r^2}$ Van Hove pocket (`z2_FS = 0.3%`) and restores **nodal $s^\pm$** ($\lambda_s = 0.1646 > \lambda_{d_{x^2-y^2}} = 0.0959$, `e_node = True`), matching the $n=6.20$ result.

5. **Direct Coupled 4-Pocket Miyake+YHK OS-RPA $\to$ Causal Eliashberg $T_c(h_{\rm Pn})$ Model Calculation:**
   - Feeding the 4-pocket (`G1`, `G2`, `M`, `E`) Miyake+YHK OS-RPA coupling matrices, pocket DOS weights $w_p$, bare $W_{\rm rms}$, and YHK $Z_{\rm FS}$ directly into our multiband causal Eliashberg + sum-rule feedback solver — where **$U$ and $J$ (with fixed $J/U$ matrix ratios) are rescaled per compound by $\alpha(0.98) = 0.98/S_0 \in [0.885, 1.565]$ to a Stoner factor of $S = 0.98$, electron fillings $n$ are chosen per compound** ($n = 6.20$ for F-doped LaFePO, $6.10$ for F-doped LaFeAsO, $5.80$ for hole-doped Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$, and $6.00$ for undoped BaFe$_2$As$_2$, FeSe, LiFeAs, FeTe$_{0.55}$Se$_{0.45}$, and FeTe), universal $c_{\rm th}=0.20$ is applied to same-sign blocks, and one global energy scale ($\Omega_0 = 36.4\,\text{meV}$, or $\omega_L = \eta_K Z_{\rm FS} W_{\rm rms}$ with $\eta_K = 0.0555$) is anchored once to Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ ($T_c = 38.0\,\text{K}$) — **does NOT produce an intrinsic anion-height dome peaking at $h = 1.360\,\text{\AA}$:**
     - At identical anion height $h = 1.360\,\text{\AA}$ and identical Hamiltonian, interaction, and YHK mass parameters, **undoped BaFe$_2$As$_2$ ($n = 6.00$)** yields **$T_c = 33.4\,\text{K}$ ($\Omega_0$) / $33.5\,\text{K}$ ($ZW$)** ($2\Delta_{\max}/k_B T_c = 5.04$, $\Delta C/\gamma_{\rm FL} T_c = 2.19$, pocket gaps `[3.49, 3.88, 4.82, 5.04]` on `['G1','G2','M','E']`), representing a paramagnetic pairing propensity since ambient-pressure parent BaFe$_2$As$_2$ orders magnetically below $T_{\rm SDW} \approx 140\,\text{K}$ and is non-superconducting ($T_c^{\rm exp} = 0\,\text{K}$, Rotter et al., `0805.4021`, `0805.4630`). Changing only the filling to **hole-doped Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ (`BKFA(5.8)`, $n = 5.80$, $T_c^{\rm exp} = 38.0\,\text{K}$, `0805.4630`)** raises $T_c$ to $38.0\,\text{K}$ (inner-$\Gamma$ $2\Delta_{\max}/k_B T_c = 5.69$ vs. outer-$M$ $d_{xy}$ $2.53$, matching the ARPES gap hierarchy). Thus the $38.0\,\text{K}$ maximum at $h = 1.360\,\text{\AA}$ originates from the **filling change** ($n = 6.00 \to 5.80$), not from an anion-height dome.
     - **Without the doped BKFA point**, the model captures a $2.1\text{--}2.7\times$ low-$h$ step-up from nodal LaFePO ($n=6.20$, $17.3\,\text{K}$ / $14.1\,\text{K}$, $2\Delta_{\max}/k_B T_c = 4.09$, $\Delta C/\gamma_{\rm FL} T_c = 1.64$) into a **broad $\sim 30\text{--}38\,\text{K}$ plateau across LaFeAsO through FeTe**: LaFeAsO ($n=6.10$, $35.8\,\text{K}$ / $34.0\,\text{K}$, $5.03$, $2.11$), undoped BaFe$_2$As$_2$ ($n=6.00$, $33.4\,\text{K}$ / $33.5\,\text{K}$), tetragonal FeSe ($34.8\,\text{K}$ / $37.7\,\text{K}$), LiFeAs ($32.6\,\text{K}$ / $37.6\,\text{K}$), FeTe$_{0.55}$Se$_{0.45}$ ($33.9\,\text{K}$ / $36.8\,\text{K}$, $5.97$, $2.49$), and FeTe ($30.2\,\text{K}$ / $32.8\,\text{K}$ at fixed $S=0.98$). The maximum without BKFA is LaFeAsO ($35.8\,\text{K}$) under constant $\Omega_0$ and FeSe ($37.7\,\text{K}$) under $Z_{\rm FS} W_{\rm rms}$; in a strictly uniform $n = 6.00$ control (using LaFePO with $\Delta\epsilon_{3z^2-r^2}=-0.20\,\text{eV}$ [$18.3 / 15.1\,\text{K}$] and undoped LaFeAsO [$32.1 / 30.5\,\text{K}$]), FeSe ($34.8 / 37.7\,\text{K}$) is the maximum under both energy scales.
   - We also run the **unscaled ($\alpha=1.0$) and uniform ($\alpha=0.85$) OS-RPA pairing-weighted sensitivity test**: FeTe then collapses cleanly to $T_c = 0.0\,\text{K}$, while static RPA's $(1-S)^{-1}$ oversensitivity simultaneously distorts LaFePO ($33.2\text{--}35.0\,\text{K}$) and suppresses LaFeAsO/LiFeAs/FeTeSe too strongly — transparently demonstrating both the scope and concrete limitations of static 2D OS-RPA coupled to single-site DMFT weights.

---

## Claim

partial result

## Which open part

This coupled microscopic-input model study directly investigates mechanisms underlying **both open quantitative regularities (i) and (ii) of PC-924** for bulk iron-based superconductors with both hole and electron Fermi pockets (Fernandes et al., *Nature* **601**, 35–44, 2022, Sec. V; restated as open in `2609.21731` and `2611.08037`), specifically advancing three concrete theoretical sub-problems from the literature:
1. **Finite-cutoff and multiband $s^\pm$ Hund's-metal Eliashberg problem** left explicitly open by Lee, Chubukov, Miao, and Kotliar (*PRL* **121**, 187003, 2018, pp. 4–5): incorporating causal IR ($T_K^{\rm sp}$) and UV ($T_K^{\rm orb}$) cutoffs, multiband $s^\pm$ asymmetry and $m=n$ thermal pair-breaking, tricritical stability bounds, and sum-rule-conserving spin-resonance feedback.
2. **High-$h_{\rm Pn}$ breakdown of bare 5-orbital RPA** ($h_{\rm Pn} > 1.38\,\text{\AA}$) left open by Kuroki et al. (*PRB* **79**, 224511, 2009): testing how orbital-selective quasiparticle weights $Z_m(h_{\rm Pn})$ (Yin, Haule, and Kotliar, *Nat. Mater.* **10**, 932, 2011) modify Miyake et al.'s (2010) ab-initio 5-orbital MLWF+cRPA models across $h_{\rm Pn} = 1.14\text{--}1.77\,\text{\AA}$ (both unscaled and rescaled) and diagnosing the 2D $d_{3z^2-r^2}$ artifact in stoichiometric LaFePO ($n=6.00$).
3. **Quantitative coupling of 5-orbital OS-RPA to multiband causal Eliashberg theory:** extending Kreisel et al.'s (*PRB* **95**, 174504, 2017) single-material OS-RPA ansatz across all six Miyake families (+ BKFA & FeTe$_{0.55}$Se$_{0.45}$) to directly compute $T_c(h_{\rm Pn})$, pocket-resolved gaps, and $\Delta C/(\gamma_{\rm FL} T_c)$ within one unified model framework and identify where static 2D OS-RPA succeeds and breaks down.

**What is strictly proved and quantitatively established here:**
- Exact Kramers–Kronig bounds $0 < \gamma_{\rm eff}(\Omega) < 2$ and IR normalization constants $c_0^{\rm alg}(\gamma), c_0^{\rm pw}(\gamma)$ for causal bosonic kernels; exact demonstration across six IR/UV spectral shapes that while single-band $2\Delta_{\rm edge}/(k_B T_c)$ is shape-dependent (crossing $6.0$ for piecewise spectra at $\lambda_0 \ge 5.68$), reaching $\ge 6.0$ in a single-band causal $\gamma=1.2$ model always depresses $\Delta C/(\gamma_{\rm FL} T_c)$ below BCS ($1.426$).
- Exact proof of the multiband $s^\pm$ IR collapse $T_c(\omega_L) \to \kappa(r,\gamma)\omega_L \to 0$ vs. finite $s^{++}$; exact mapping of the resulting $T_c(\omega_L/\Omega_0)$ dome and its real-axis gap ratios with sum-rule feedback across $(r, \beta, \omega_L, f_{\rm gap})$ (identifying both the exact $[6.0, 8.5]$ core window and the overshoot to $9.3\text{--}9.9$ at $\omega_L=0.15, f_{\rm gap}=1.0$); and exact identification of the tricritical boundary $r_c(\beta, \omega_L)$ separating second-order from first-order $s^\pm$ transitions.
- Complete 5-orbital Miyake+YHK OS-RPA audit across all six canonical compounds (+ BKFA $n=5.80$ & FeTe$_{0.55}$Se$_{0.45}$ VCA) under unscaled ($\alpha=1.0$), uniform ($\alpha=0.85$), and fixed-$S$ ($0.85\text{--}0.98$) prescriptions, including the stoichiometric LaFePO $n=6.00$ $d_{xy}$ instability and its 2D $d_{3z^2-r^2}$ origin.
- A concrete coupled 4-pocket Miyake+YHK OS-RPA $\to$ causal Eliashberg model computation of $T_c(h_{\rm Pn})$, $2\Delta_p/(k_B T_c)$, and $\Delta C/(\gamma_{\rm FL} T_c)$ across $h_{\rm Pn} = 1.14\text{--}1.77\,\text{\AA}$ (with $U$ and $J$ rescaled per compound to $S = 0.98$, electron fillings $n$ chosen per compound, universal $c_{\rm th}=0.20$, and one global energy scale), showing that the model captures the low-$h$ step-up from nodal LaFePO and the filling-driven enhancement from undoped BaFe$_2$As$_2$ ($33.4\text{--}33.5\,\text{K}$) to hole-doped BKFA ($38.0\,\text{K}$) while producing a broad $30\text{--}38\,\text{K}$ plateau across LaFeAsO through FeTe rather than an intrinsic fixed-filling anion-height dome peaking at $1.360\,\text{\AA}$.

**What is NOT solved (why this is a model study and partial result rather than a full resolution of PC-924):**
- This work does **not** constitute a first-principles resolution of either regularity (i) or (ii). Our coupled $T_c(h_{\rm Pn})$ model relies on explicit per-compound and phenomenological inputs: $U$ and $J$ rescaled per compound by $\alpha(0.98) = 0.98/S_0 \in [0.885, 1.565]$ to a fixed Stoner factor $S = 0.98$, electron fillings $n$ chosen per compound ($6.20, 6.10, 6.00, 5.80$), fixed Hund exponent $\gamma=1.2$ and ratio $\omega_H/\omega_L = 16$, a single global same-sign frequency-separation factor $c_{\rm th}=0.20$ (needed because feeding static RPA $r_{\rm ss} \approx 0.25\text{--}0.45$ directly onto a single slow kernel triggers the Theorem 2 first-order tricritical instability), a single global energy scale ($\Omega_0 = 36.4\,\text{meV}$ or $\eta_K = 0.0555$), and a phenomenological spin-resonance feedback kernel ($f_{\rm gap}, \eta_{\rm res}, \text{width}$).
- Even with YHK $Z_m$, static 2D OS-RPA fails on unscaled FeSe ($S_0 = 1.107 > 1$) and does **not** reproduce an intrinsic fixed-filling anion-height $T_c$ dome peaking near $1.36\text{--}1.38\,\text{\AA}$: at fixed $S=0.98$, excluding doped BKFA ($n=5.80$) leaves LaFeAsO through FeTe in a flat $30\text{--}38\,\text{K}$ plateau peaking at LaFeAsO or FeSe depending on the energy scale (omitting ambient-pressure SDW order that suppresses superconductivity in parent BaFe$_2$As$_2$ and undoped LaFeAsO, ambient orthorhombic nematicity in FeSe, competing bicollinear $(\pi/2,\pi/2)$ AFM order in FeTe, and the exponential $T\to 0$ collapse of $T_K^{\rm sp}$ near FeTe's orbital-selective Mott crossover), whereas unscaled/uniform-$\alpha$ static RPA pairing suffers from extreme $(1-S)^{-1}$ sensitivity across compounds.
- Using YHK's paramagnetic $T=116$ K masses ($m^*_{\rm FS} \approx 2.6\text{--}3.1$ in arsenides) and bare Miyake LDA bands (which lack the SOC-induced tiny inner $\alpha'$ pocket in LiFeAs), the directly coupled 4-pocket model yields $2\Delta_{\max}/(k_B T_c) \approx 4.95\text{--}5.97$ across superconducting arsenides/chalcogenides ($5.69$ in BKFA and $5.97$ in FeTeSe; $6.95$ in paramagnetic FeTe), requiring stronger low-$T$ $\lambda_0$ or larger pocket asymmetry (as illustrated separately in our calibrated parametric 3-band scenarios) to span the full $[6.0, 8.5]$ experimental window.
- A full first-principles resolution will require 3D momentum- and frequency-dependent self-consistent DFT+DMFT+dynamical vertex (D$\Gamma$A / dual-fermion / 5-orbital FLEX with SOC and nematic/magnetic order competition).

---

## Derivation

### 1. Theorem 1: Kramers–Kronig Bounds and Single-Band Spectral-Shape Sensitivity

In a spin-orbital-separated Hund's metal (Stadler et al., *PRL* **115**, 136401, 2015), local spin fluctuations exhibit Fermi-liquid Ohmic dissipation $\chi''_{\rm sp}(\nu) \propto \nu$ below $\omega_L = T_K^{\rm sp}$, a quasi-atomic power-law flank $\chi''_{\rm sp}(\nu) \propto \nu^{-\gamma}$ ($\gamma \approx 1.2$) for $\omega_L \lesssim \nu \lesssim \omega_H$, and a high-energy roll-off above $\omega_H = T_K^{\rm orb}$ (with $\omega_H/\omega_L \approx 15\text{--}20$ in Stadler et al.'s self-consistent Anderson-Hund DMFT+NRG solution, Fig. 3c; we adopt $\omega_H/\omega_L = 16$ as our baseline and test $\omega_H/\omega_L = 64, \infty$). Any causal bosonic spectrum $\alpha^2 F(\nu) \ge 0$ ($\not\equiv 0$) generates the Matsubara kernel
$$\lambda(i\Omega) = \int_0^\infty \frac{2\nu\,\alpha^2 F(\nu)}{\Omega^2 + \nu^2}\,d\nu.$$

**Exact causality bounds on $\gamma_{\rm eff}(\Omega)$:** Differentiating $\ln\lambda(i\Omega)$ with respect to $\ln\Omega$ for any $\Omega > 0$ gives
$$\gamma_{\rm eff}(\Omega) \equiv -\frac{d\ln\lambda(i\Omega)}{d\ln\Omega} = \frac{1}{\lambda(i\Omega)}\int_0^\infty \frac{2\Omega^2}{\Omega^2+\nu^2}\,\frac{2\nu\,\alpha^2 F(\nu)}{\Omega^2+\nu^2}\,d\nu = 2\left\langle\frac{\Omega^2}{\Omega^2+\nu^2}\right\rangle_{\!\Omega}.$$
Because $d\mu_\Omega(\nu) = \frac{2\nu\alpha^2 F(\nu)}{\Omega^2+\nu^2}\,d\nu/\lambda(i\Omega)$ is a strictly positive probability measure on $(0,\infty)$ and $0 < \frac{\Omega^2}{\Omega^2+\nu^2} < 1$ everywhere on $(0,\infty)$, we obtain the strict bound
$$0 < \gamma_{\rm eff}(\Omega) < 2 \qquad \forall\,\Omega > 0,$$
with $\gamma_{\rm eff}(\Omega) \to 0^+$ for $\Omega \ll \omega_L$ (when $\alpha^2 F(\nu) \propto \nu$) and $\gamma_{\rm eff}(\Omega) \to 2^-$ for $\Omega \gg \omega_H$ (when $\int_0^\infty \nu\alpha^2 F(\nu)d\nu < \infty$). In particular, the scale-free $\gamma \to 3$ divergence (Wu, Abanov, and Chubukov, *PRB* **99**, 014502, 2019) cannot occur for any causal bosonic spectrum.

**Exact IR mass-enhancement constants and spectral-shape sensitivity:** We compare two canonical IR regularizations matching $\lambda(i\Omega) \to (\Omega_0/|\Omega|)^\gamma$ ($\Omega_0 = 1$) on $\omega_L \ll \Omega \ll \omega_H$:
1. Smooth algebraic crossover: $\alpha^2 F_{\rm alg}(\nu) = \frac{\sin(\pi\gamma/2)}{\pi}\omega_L^{-\gamma}\frac{\nu/\omega_L}{[1+(\nu/\omega_L)^2]^{(1+\gamma)/2}} f_{\rm UV}(\nu/\omega_H)$.
2. Piecewise sharp-kink crossover: $\alpha^2 F_{\rm pw}(\nu) = \frac{\sin(\pi\gamma/2)}{\pi}\omega_L^{-\gamma}\min(\nu/\omega_L, (\nu/\omega_L)^{-\gamma}) f_{\rm UV}(\nu/\omega_H)$,

with $f_{\rm UV}(u) = (1+u^2)^{-1}$ (`alg`), $e^{-u^2}$ (`exp`), or $1$ (`inf`). At $\Omega = 0$ and $\omega_H = \infty$, both satisfy $\lambda(0) = c_0(\gamma)(\Omega_0/\omega_L)^\gamma$ with exact constants
$$c_0^{\rm alg}(\gamma) = \frac{\sqrt{\pi}}{\Gamma(1-\gamma/2)\,\Gamma((1+\gamma)/2)}, \qquad c_0^{\rm pw}(\gamma) = \frac{\sin(\pi\gamma/2)}{\pi}\left(2 + \frac{2}{\gamma}\right).$$
At $\gamma = 1$, $c_0^{\rm alg}(1) = 1$ reproduces the exact Millis–Monien–Pines kernel $\lambda(i\Omega) = \Omega_0/(|\Omega|+\omega_L)$. At $\gamma = 1.2$, $c_0^{\rm alg}(1.2) = 0.839927$ whereas $c_0^{\rm pw}(1.2) = 1.110013$ — a **$+32.2\%$ larger static mass enhancement $\lambda_0$ at identical $\omega_L$**.

**Matsubara and Marsiglio–Schossmann–Carbotte (MSC) real-axis Eliashberg equations:** For $N_b$ bands with normalized DOS weights $w_i = N_i/\sum_k N_k$, normal-state matrix $c^Z_{ij}$, and pairing matrix $c^P_{ij}$ ($w_i c^{Z,P}_{ij} = w_j c^{Z,P}_{ji}$), the nonlinear Matsubara equations at $\omega_n = (2n+1)\pi T$ ($n \ge 0$) retaining the exact $m=n$ self-action term and exact $m \ge N_M$ normal-state tail $\sum_{m=0}^\infty[\lambda(|n-m|)-\lambda(n+m+1)] = \lambda(0) + 2\sum_{k=1}^n \lambda(k)$ are
$$Z_i(i\omega_n) = 1 + \frac{\pi T}{\omega_n}\sum_{j=1}^{N_b} c^Z_{ij}\sum_{m=0}^{\infty}\left[\lambda(i\omega_n - i\omega_m) - \lambda(i\omega_n + i\omega_m)\right]\frac{\omega_m}{\sqrt{\omega_m^2+\Delta_j(i\omega_m)^2}},$$
$$Z_i(i\omega_n)\Delta_i(i\omega_n) = \pi T\sum_{j=1}^{N_b} c^P_{ij}\sum_{m=0}^{\infty}\left[\lambda(i\omega_n - i\omega_m) + \lambda(i\omega_n + i\omega_m)\right]\frac{\Delta_j(i\omega_m)}{\sqrt{\omega_m^2+\Delta_j(i\omega_m)^2}}.$$
Spectroscopic gap edges $\Delta_{{\rm edge},i}$ ($|\operatorname{Re}\Delta_i(\Delta_{{\rm edge},i})| = \Delta_{{\rm edge},i}$) and DOS peaks $\Delta_{{\rm peak},i}$ are obtained by solving the exact multiband MSC real-axis continuation equations (with analytical $m \ge N_M$ Matsubara tail $\frac{1}{2}\alpha^2 F(\nu)\ln[(\omega_c^2+(\nu+\omega)^2)/(\omega_c^2+(\nu-\omega)^2)]$, $\omega_c = 2N_M\pi T$), and specific-heat jumps $\Delta C/(\gamma_{\rm FL} T_c)$ are extracted via Richardson extrapolation of $-2\Delta F(T)/(T_c-T)^2$ from the multiband Bardeen–Stephen condensation free energy
$$\frac{\Delta F}{N_{\rm tot}} = -2\pi T\sum_{i=1}^{N_b} w_i \sum_{n=0}^{\infty}\left(\sqrt{\omega_n^2+\Delta_{i,n}^2} - \omega_n\right)\left(Z_{i,n} - Z^N_{i,n}\frac{\omega_n}{\sqrt{\omega_n^2+\Delta_{i,n}^2}}\right), \qquad \gamma_{\rm FL} = \frac{2\pi^2}{3}N_{\rm tot}\sum_{i=1}^{N_b} w_i\left(1 + \lambda_0\sum_j c^Z_{ij}\right).$$

**Shape dependence vs. shape-robust calorimetry constraint (Suite 1, Checks 1A–1C):**
- At fixed $\omega_L = 0.25$ and $0.20$, `pw/16-alg` gives $2\Delta_{\rm edge}/(k_B T_c) = 6.007$ ($\lambda_0 = 5.68$) and $6.272$ ($\lambda_0 = 7.42$), exceeding `alg/16-alg` ($5.541$ and $5.805$) because of both the $+32.2\%$ larger $\lambda_0$ and sharper spectral concentration near $\omega_L$.
- Even at **matched $\lambda_0$**, the six tested spectra (`alg/16-alg`, `alg/16-exp`, `alg/64-alg`, `alg/inf`, `pw/16-alg`, `pw/inf`) show a $3\text{--}8\%$ spread: $[4.750, 4.894]$ at $\lambda_0 = 2.0$, $[5.238, 5.504]$ at $\lambda_0 = 3.5$, $[5.596, 5.974]$ at $\lambda_0 = 5.5$, and $[5.862, 6.346]$ at $\lambda_0 = 8.0$.
- Crucially, across **every** tested spectrum, whenever single-band causal $\gamma = 1.2$ pairing reaches $2\Delta_{\rm edge}/(k_B T_c) \ge 6.0$, the strong low-frequency thermal self-energy ($2\pi T_c \gtrsim \omega_L$) drives $\Delta C/(\gamma_{\rm FL} T_c)$ strictly **below** the BCS value $1.426$ ($1.363$ for `pw/16-alg` at $6.007$; $1.155$ at $6.272$; $0.84\text{--}1.10$ across all six shapes at $\lambda_0=8.0$), failing to account simultaneously for large gaps and enhanced $\Delta C/(\gamma_n T_c) \approx 2.1\text{--}2.5$ in optimal FeSCs.

---

### 2. Theorem 2: Multiband $s^\pm$ IR Collapse, Dome with Exact Feedback, GL Softening, and Tricritical Boundary

For repulsive spin-fluctuation $s^\pm$ pairing ($c^P = -c^Z$, $c^Z_{ij} \ge 0$), isolating the $\Omega_m = 0$ ($m=n$) thermal term in $Z_i(i\omega_n)\Delta_{i,n} - \Phi_{i,n} = 0$ gives
$$\mathcal{T}_i(\omega_n) \equiv \pi T\lambda(0)\sum_{j=1}^{N_b} c^Z_{ij}\left(\frac{\Delta_{i,n}}{\sqrt{\omega_n^2+\Delta_{j,n}^2}} + \frac{\Delta_{j,n}}{\sqrt{\omega_n^2+\Delta_{j,n}^2}}\right).$$
Whereas equal-gap $s^{++}$ ($c^P = +c^Z$) cancels $\mathcal{T}_i$ identically by Anderson's theorem, every intraband repulsive spin-fluctuation entry ($i=j$, $r_{\rm intra} > 0$) adds constructively as $+2\pi T\lambda(0)c^Z_{ii}\Delta_i/\sqrt{\omega_n^2+\Delta_i^2}$ in $s^\pm$ pairing, and band asymmetry $\beta = N_2/N_1 \neq 1$ leaves an additional interband thermal residue $\propto |\Delta_1|-|\Delta_2|$.

**Exact proof of IR collapse $T_c(\omega_L) \to \kappa(r,\gamma)\omega_L \to 0$:** For symmetric 2-band $s^\pm$ ($\beta=1$, $c^Z_{12}=c^Z_{21}=1$, $c^Z_{11}=c^Z_{22}=r\in(0,1)$, $\Delta_2 = -\Delta_1$), the linearized gap equation for $\omega_n > 0$ (summing over all Matsubara indices $m \in \mathbb{Z}\setminus\{n\}$) is
$$\left[\omega_n + 2r\pi T_c\lambda(0) + (1+r)\pi T_c\sum_{m\neq n}\lambda(n-m)\operatorname{sgn}(\omega_m)\right]\Delta_n = (1-r)\pi T_c\sum_{m\neq n}\lambda(n-m)\frac{\omega_n}{|\omega_m|}\Delta_m.$$
If $T_c(\omega_L)/\omega_L \to \infty$ as $\omega_L \to 0$, dividing by $\pi T_c \Omega_0^\gamma$ yields a diverging pair-breaking term $2 r c_0(\gamma)\omega_L^{-\gamma} \to \infty$ on the LHS against a finite $(1-r)(2\pi T_c)^{-\gamma}$ kernel on the RHS, forcing the top eigenvalue below $1$. Balancing LHS and RHS as $\omega_L \to 0$ cancels $\Omega_0^\gamma$ (since bare $\omega_n$ is subleading for $\gamma > 1$) and gives
$$T_c(\omega_L) \xrightarrow{\omega_L \to 0} \kappa(r,\gamma)\,\omega_L \propto \left(\frac{1-r}{2r\,c_0(\gamma)}\right)^{1/\gamma}\omega_L \longrightarrow 0.$$
Suite 2 (Check 2A) confirms $T_c/\omega_L \to 1.158$ for $s^\pm$ ($r=0.10, \gamma=1.2$) vs. finite $T_c \to 0.25869\,\Omega_0$ for $s^{++}$. Combined with weak-coupling exponential suppression at $\omega_L \gg \Omega_0$, this guarantees a non-monotonic $T_c(\omega_L/\Omega_0)$ dome peaking near $\omega_L/\Omega_0 \approx 0.35\text{--}0.45$ ($T_c^{\max}/\Omega_0 = 0.06922$ for $\beta=2, r=0.10$; $0.05028$ for $\beta=4, r=0.10$).

**Exact spin-resonance feedback along the dome (Suite 2, Check 2B):** Below $T_c$, we model sign-changing $s^\pm$ spin-gap formation and excitonic spin-resonance transfer while strictly conserving $\int_0^\infty \alpha^2 F_{\rm SC}(\nu)\,d\nu \equiv \int_0^\infty \alpha^2 F_N(\nu)\,d\nu$ (error $< 10^{-14}$):
$$\alpha^2 F_{\rm SC}(\nu) = \alpha^2 F_N(\nu)\left[1 - f_{\rm gap}(1-g(\nu))\right] + \frac{W_{\rm miss}}{\mathcal{N}_{\rm res}}\frac{\nu}{\omega_{\rm res}}\exp\!\left(-\frac{(\nu-\omega_{\rm res})^2}{2(0.25\omega_{\rm res})^2}\right), \qquad g(\nu) = \frac{(\nu/\omega_{\rm res})^4}{1+(\nu/\omega_{\rm res})^4},$$
with $\omega_{\rm res} = 0.70(|\Delta_1|+|\Delta_2|)$ solved self-consistently at $T=0.05\,T_c$ and continued via MSC. Evaluating this routine across the full dome ($\beta = 2, 4$; $r = 0.10$; $\omega_L \in [0.15, 0.70]$) reveals strong sensitivity to both $\omega_L$ and $f_{\rm gap}$:
- For $f_{\rm gap} = 1.0$ on $\omega_L \in [0.15, 0.45]$: $\beta=2$ spans **$[5.688, 9.905]$** ($5.688$ at $\omega_L=0.45$, $6.281$ at $0.35$, $7.356$ at $0.25$, $8.302$ at $0.20$, $9.905$ at $0.15$ where $W_{\rm miss}/W_N = 37.3\%$), and $\beta=4$ spans **$[6.032, 9.306]$** ($6.032$ at $0.45$, $6.540$ at $0.35$, $7.418$ at $0.25$, $8.141$ at $0.20$, $9.306$ at $0.15$ where $W_{\rm miss}/W_N = 22.3\%$).
- Thus the model falls inside $[6.0, 8.5]$ specifically in the intermediate correlation window $\omega_L/\Omega_0 \in [0.20, 0.35]$ ($\lambda_0 \in [2.85, 5.57]$) for $\beta=2$ and $[0.20, 0.45]$ ($\lambda_0 \in [2.11, 5.57]$) for $\beta=4$ at $f_{\rm gap}=1.0$, or over a broader window $[0.15, 0.45]$ with partial gapping $f_{\rm gap} = 0.5$ ($[5.59, 8.66]$ for $\beta=2$; $[5.95, 8.41]$ for $\beta=4$).

**GL quartic softening and tricritical boundary $r_c(\beta, \omega_L)$ (Suite 2, Check 2C):** Expanding $+2r\pi T_c\lambda(0)\Delta_n/\sqrt{\omega_n^2+\Delta_n^2} = 2r\pi T_c\lambda(0)(\Delta_n/\omega_n - \Delta_n^3/(2\omega_n^3) + \dots)$ introduces a negative quartic GL shift $\delta\beta_{\rm GL}^{\rm th} < 0$. At $\beta = 1$, $\beta_{\rm GL}$ remains positive across $r \in [0, 0.50]$, producing a sharp second-order peak in $\Delta C/(\gamma_{\rm FL} T_c)$ near $r \approx 0.20$ ($1.73 \to 2.85 \to 1.76$ at $\omega_L=0.35$; $1.06 \to 4.14 \to 2.15$ at $\omega_L=0.15$). For asymmetric bands ($\beta = 2, 4$), however, strong $m=n$ thermal pair-breaking drives $\beta_{\rm GL}$ negative beyond a tricritical threshold $r_c(\beta, \omega_L)$: at $\omega_L = 0.25$ ($\lambda_0 = 4.26$), finite-gap superconducting solutions with $\Delta F(1.01\,T_c^{\rm lin}) < 0$ (first-order transition) appear at $r \ge 0.25$ for $\beta = 2$ ($\Delta F = -1.5\times 10^{-3}$) and at $r \ge 0.20$ for $\beta = 4$ ($\Delta F = -3.7\times 10^{-3}$). Because bulk FeSCs exhibit second-order transitions at $T_c$, this proves quantitatively that the low-frequency ($\Omega = 0$) same-sign thermal pair-breaking ratio $r_{\rm th}$ cannot equal the full static RPA same-sign ratio $r_{\rm ss} \approx 0.25\text{--}0.45$; non-critical same-sign spin fluctuations must reside at higher characteristic frequencies than the critical stripe $(\pi,0)$ mode.

---

### 3. Four-Step Decomposition, $(r, \beta, \omega_L, f_{\rm gap})$ Surface, and Parametric 3-Band Illustration

In Suite 3 (Checks 3A–3C), using detailed-balance 2-band matrices $c^Z = \begin{pmatrix} r/\sqrt{\beta} & \sqrt{\beta} \\ 1/\sqrt{\beta} & r\sqrt{\beta}\end{pmatrix}$ ($c^P = -c^Z$ for $s^\pm$, $+c^Z$ for $s^{++}$):
- At $\omega_L = 0.35$ ($\lambda_0 = 2.848$, $\beta=4, r=0.10$), $2\Delta_{\max,\rm edge}/(k_B T_c)$ builds up as $3.53 \text{ (BCS)} \to 5.142 \text{ (1-band)} \to 5.874 \text{ (2-band } s^\pm, r=0) \to 6.245 \text{ (+ thermal PB)} \to 6.542 \text{ (+ sum-rule FB, } \omega_{\rm res}/T_c = 3.45)$, while flipping only the pairing sign to $s^{++}$ lowers gap asymmetry ($1.84 \to 1.29$), $\Delta C/(\gamma_{\rm FL} T_c)$ ($2.10 \to 1.70$), and pre-FB $2\Delta_{\max}/(k_B T_c)$ ($6.245 \to 5.987$).
- Check 3B maps the full 2nd-order $(r, \beta, \omega_L, f_{\rm gap})$ surface for $r \in \{0.05, 0.15\}$ (complementing $r=0.10$ in Check 2B), spanning $2\Delta_{\max,\rm edge}/(k_B T_c)$ from $5.42$ ($\beta=2, r=0.15, \omega_L=0.45$, pre-FB) up to $10.20$ ($\beta=4, r=0.05, \omega_L=0.15$, $f_{\rm gap}=1.0$).
- Check 3C separately presents **illustrative calibrated parametric 3-band model scenarios** using explicitly disclosed hand-chosen DOS weights $w_i$, couplings $V_{ij}$, and $\omega_L/\Omega_0$ ($\omega_L = 0.70, 0.30, 0.22$ for LiFeAs-, BKFA-, and FeTeSe-like regimes) to demonstrate how a small inner hole pocket ($w_1 = 0.10$ in LiFeAs-param) yields ARPES $2\Delta_{\max}/k_B T_c = 5.83$ alongside a much smaller bulk average $2\Delta_{\rm avg}/k_B T_c = 3.85$ and $\Delta C/(\gamma_{\rm FL} T_c) = 1.74$. These hand-chosen parametric scenarios are explicitly distinguished from our coupled Miyake+YHK 4-pocket calculation in Section 5 below (where $U$ and $J$ are rescaled per compound to $S=0.98$ and fillings $n$ are chosen per compound, rather than hand-fitting pocket couplings $V_{ij}$).

---

### 4. 5-Orbital Miyake + YHK OS-RPA Across $h_{\rm Pn} = 1.14\text{--}1.77\,\text{\AA}$

We construct the 2D 5-orbital tight-binding Hamiltonians $H_0(\mathbf{k})$ and cRPA onsite interaction matrices $(U_{mn}, J_{mn})$ directly from Tables IV–VIII of Miyake et al. (*JPSJ* **79**, 044705, 2010) for LaFePO, LaFeAsO, BaFe$_2$As$_2$, FeSe, LiFeAs, and FeTe, plus optimally hole-doped Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ (`BKFA(5.8)` at $n=5.80$) and virtual-crystal FeTe$_{0.55}$Se$_{0.45}$ (`FeTeSe5545`, $0.55\,\text{FeTe} + 0.45\,\text{FeSe}$). Applying exact $D_4$ symmetrization (inconsistency $\le 0.008$ eV, Hermiticity $0.000$ eV) and the $(\pi,\pi)$ gauge shift places the $\alpha$ ($d_{xz/yz}$) hole pockets at $\Gamma=(0,0)$, the $\gamma$ (1-Fe $d_{xy}$, Miyake orbital 5) hole pocket at $M=(\pi,\pi)$, and the $\beta$ electron pockets at $X=(\pi,0), Y=(0,\pi)$, matching Miyake Table II occupations within $\le 0.03$ and showing the $\gamma$-pocket crossing $E_F$ between LaFePO ($-0.154$ eV) and LaFeAsO ($+0.087$ eV).

Incorporating the DFT+DMFT orbital-resolved quasiparticle weights $Z_m = (m^*_m/m_{\rm band})^{-1}$ digitized from Yin, Haule, and Kotliar (*Nat. Mater.* **10**, 932, 2011, Fig. 1b; noting that FeTe's $m^*_{xy} > 7$ is reported as a lower bound at $T=116$ K and taken as $7.50$), the Luttinger-preserving quasiparticle Hamiltonian $\tilde H(\mathbf{k}) = \mathbf{Z}^{1/2}(H_0(\mathbf{k})-\mu\mathbf{I})\mathbf{Z}^{1/2}$ generates the coherent bubble $\tilde\chi^0_{\ell_1\ell_2\ell_3\ell_4}(\mathbf{q}) = \sqrt{Z_{\ell_1}Z_{\ell_2}Z_{\ell_3}Z_{\ell_4}}\,\chi^0[\tilde H](\mathbf{q}) \sim O(Z^{+1})$ and spin/charge RPA vertices $\tilde\Gamma_{\rm tot} = \frac{3}{2}U^s_\alpha\tilde\chi_1^{\rm RPA}U^s_\alpha - \frac{1}{2}U^c_\alpha\tilde\chi_0^{\rm RPA}U^c_\alpha + \frac{1}{2}(U^s_\alpha+U^c_\alpha)$ with $(U^s_\alpha, U^c_\alpha) = \alpha(U^s, U^c)$.

**Explicit comparison of interaction prescriptions (Suite 4, Checks 4A–4B):**
1. **Bare RPA ($Z_m = 1$):** Every compound exceeds the Stoner instability ($S_0^{\rm bare} = 1.47 \to 3.98$, diverging monotonically with $h_{\rm Pn}$ without collapsing FeTe's $d_{xy}$ bubble $\chi^0_{xy}(\pi,0) = 0.959$); rescaled to $S = 0.90$, all six canonical compounds select $s^\pm$ ($\lambda_s = 0.158\text{--}0.545 > \lambda_d = 0.091\text{--}0.202$).
2. **Unscaled raw cRPA ($\alpha = 1.00$, genuinely zero $U, J$ rescaling) + YHK $Z_m$:**
   - **FeSe ($S_0 = 1.107 > 1$) lies past the static RPA Stoner instability** (due to Miyake's large cRPA $\bar U \approx 4.2$ eV in FeSe without vertex/screening reduction), so unscaled static RPA breaks down for FeSe.
   - All other seven systems are stable ($S_0 \in [0.626, 0.947]$) and select $s^\pm$, with eigenvalues peaking at BKFA ($n=5.80$: $S_0 = 0.904$, $\lambda_s = 0.4784$), moderate in BaFe$_2$As$_2$ ($0.2753$), LaFePO ($n=6.20$: $0.2449$, nodal), LiFeAs ($0.2408$), LaFeAsO ($0.2019$), and FeTe$_{0.55}$Se$_{0.45}$ ($0.1479$), and **collapsing in FeTe to $\lambda_s = 0.0344$** ($6.0\times$ lower than the $S=0.90$-rescaled $0.2081$, where FeTe's $U, J$ had been scaled up by $\alpha = 1.437$).
3. **Single uniform global screening ($\alpha_{\rm glob} = 0.85$):** Keeps all eight systems below $S = 1$ ($S_{\rm eff} \in [0.532, 0.941]$) while preserving all relative cRPA ratios, stabilizing nodeless $s^\pm$ in FeSe ($\lambda_s = 0.3106 > \lambda_d = 0.1885$) and keeping FeTe collapsed ($\lambda_s = 0.0182$).
4. **Per-compound Stoner normalization ($S \in \{0.85, 0.90, 0.95, 0.98\}$):** Explicitly tabulates $\alpha(0.90) \in [0.813, 1.437]$ and confirms $s^\pm$ symmetry across all $S$, while showing that the pure spin-fluctuation same-sign ratio $r_{\rm ss}(S)$ decreases monotonically with $S$ (e.g., $0.555 \to 0.351$ in FeSe from $S=0.90$ to $0.98$) yet remains strictly $\ge 0.25$ across all systems and rises from $0.250\text{--}0.266$ at low $h_{\rm Pn}$ to $0.447$ in FeTe at $S=0.98$.

**Stoichiometric LaFePO ($n = 6.00$) and the 2D $d_{3z^2-r^2}$ artifact (Suite 4, Check 4C):**
Evaluating Miyake's unmodified 2D LaFePO Hamiltonian at stoichiometric $n = 6.00$ reveals a large $d_{3z^2-r^2}$ hole pocket around $M=(\pi,\pi)$ contributing $64.0\%$ of the total 2D Fermi-surface DOS (`pM = 70.8%`), producing a near-ferromagnetic $\mathbf{q} \approx (0,0)$ Stoner instability ($S_0 = 1.759$, vs. stripe $S_{\pi 0} = 0.875$). Even after rescaling to $S = 0.90$ ($\alpha = 0.512$), the **leading pairing state at $n = 6.00$ is $d_{xy}$** ($\lambda_{d_{xy}} = 0.2055 > \lambda_{d_{x^2-y^2}} = 0.1283$, $\lambda_s = 0.0000$), and $d_{xy}$ still leads at $n = 6.05$ ($0.0451$ vs. $\lambda_s = 0.0073$); nodal $s^\pm$ overtakes $d_{xy}$ at $n \ge 6.10$ ($\lambda_s = 0.0111$) and becomes clean only at $n = 6.20$ once the 2D $d_{3z^2-r^2}$ edge drops below $E_F$ (`z2_FS = 0.2%`, $\lambda_s = 0.3207$, `e_node = True`). This behavior directly parallels the known sensitivity of 2D five-orbital models to the strongly $k_z$-dispersing $d_{3z^2-r^2}$ band discussed by Kuroki et al. (2009, Sec. VI.A & VII.A, who also found subtle nodal-$s^\pm$/$d$-wave competition in LaFePO) and Kemper et al. (2010): shifting only $\epsilon_{3z^2-r^2}$ by $-0.20$ eV at stoichiometric $n = 6.00$ clears the 2D $d_{3z^2-r^2}$ pocket (`z2_FS = 0.3%`, `pM = 0.0%`), moves the susceptibility peak back to $(\pi,0)$, and restores **nodal $s^\pm$** ($\lambda_s = 0.1646 > \lambda_{d_{x^2-y^2}} = 0.0959 > \lambda_{d_{xy}} = 0.0653$, `e_node = True`) at $S = 0.90$.

---

### 5. Coupled 4-Pocket Miyake+YHK OS-RPA $\to$ Causal Multiband Eliashberg $T_c(h_{\rm Pn})$ Model Calculation

To replace a purely qualitative link between $Z_m(h_{\rm Pn})$ and $\omega_L/\Omega_0$ with an explicit $T_c(h_{\rm Pn})$ computation (Suite 5, Checks 5A–5B), we extract directly from each compound's 5-orbital Miyake+YHK OS-RPA calculation:
1. The **4-pocket** Fermi-surface decomposition (`G1`: inner $\Gamma$ hole, `G2`: outer $\Gamma$ hole, `M`: $d_{xy}$ hole, `E`: $X/Y$ electron; 3 pockets where `M` or `G2` is absent) with normalized DOS weights $w_p$, bare $t_{2g}$ RMS bandwidth $W_{\rm rms}$, and Fermi-surface-averaged YHK mass enhancement $m^*_{\rm FS} = \langle Z_k^{-1}\rangle_{\rm FS}$ and $Z_{\rm FS}$, evaluated at **per-compound electron fillings $n$** ($n = 6.20$ for F-doped LaFePO, $n = 6.10$ for F-doped LaFeAsO, $n = 6.00$ for undoped BaFe$_2$As$_2$, FeSe, LiFeAs, FeTe$_{0.55}$Se$_{0.45}$, and FeTe, and $n = 5.80$ for hole-doped Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ [`BKFA(5.8)`]).
2. The dimensionless pocket-averaged spin-fluctuation matrix $C^{\rm sf}_{pq} = V^{\rm sf}_{pq} N_q$, where **$U$ and $J$ (preserving each compound's cRPA $J/U$ matrix structure) are rescaled per compound by $\alpha(0.98) = 0.98/S_0 \in [0.885, 1.565]$ to maintain a fixed Stoner factor $S = 0.98$**, applying a single universal frequency-separation factor $c_{\rm th} = 0.20$ to same-sign blocks ($h\leftrightarrow h$, $e\leftrightarrow e$) to reflect stiffer non-critical background fluctuations and stay on the physical second-order side of Theorem 2's tricritical boundary, then normalizing $c^Z = C^{\rm eff} / \sum_{p,q} w_p C^{\rm eff}_{pq}$ and $c^P = -c^Z$.
3. Given each compound's chosen filling $n$ and YHK orbital masses $m^*_m$, the dimensionless IR cutoff $\omega_L/\Omega_0$ is mapped directly from the normal-state mass enhancement $m^*_{\rm FS}(c)$:
   $$\lambda_0 = m^*_{\rm FS}(c) - 1 = c_0(\gamma=1.2, \omega_H/\omega_L=16)\left(\frac{\Omega_0}{\omega_L}\right)^{1.2} \implies \frac{\omega_L}{\Omega_0} = \left(\frac{0.807994}{m^*_{\rm FS}(c) - 1}\right)^{1/1.2}.$$
4. Absolute $T_c(h_{\rm Pn})$ in kelvin is evaluated under **two single-parameter global energy calibrations** anchored once to optimal Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ (`BKFA(5.8)`, $T_c = 38.0\,\text{K}$, Rotter et al., `0805.4630`): (a) constant bare Hund scale $\Omega_0 = 36.4\,\text{meV}$, and (b) quasiparticle-bandwidth Kondo scale $\omega_L(c) = \eta_K Z_{\rm FS}(c) W_{\rm rms}(c)$ with $\eta_K = 0.0555$.

**Results and candid diagnostic (Suite 5, Checks 5A–5B):**
- **Check 5A ($U, J$ rescaled per compound to $S=0.98$, per-compound fillings $n$, universal $c_{\rm th}=0.20$):**
  - **Explicit undoped BaFe$_2$As$_2$ result and filling-driven origin of the $h = 1.360\,\text{\AA}$ maximum:** At $h = 1.360\,\text{\AA}$ ($\alpha(0.98) = 1.034$), **undoped BaFe$_2$As$_2$ ($n = 6.00$)** yields **$T_c(\Omega_0) = 33.4\,\text{K}$ and $T_c(ZW) = 33.5\,\text{K}$** ($2\Delta_{\max}/k_B T_c = 5.04$, $\Delta C/\gamma_{\rm FL} T_c = 2.19$, pocket gaps `[3.49, 3.88, 4.82, 5.04]` on `['G1','G2','M','E']`). Experimentally, undoped parent BaFe$_2$As$_2$ undergoes a structural ($I4/mmm \to Fmmm$) and SDW transition at $T_{\rm SDW} \approx 140\,\text{K}$ and is **not superconducting at ambient pressure** ($T_c^{\rm exp} = 0.0\,\text{K}$; Rotter et al., *PRB* **78**, 020503(R), `0805.4021`; *PRL* **101**, 107006, `0805.4630`); thus the model's $33.4\text{--}33.5\,\text{K}$ reflects a paramagnetic pairing propensity in the absence of competing SDW order (comparable to pressure-induced BaFe$_2$As$_2$ $T_c \sim 30\,\text{K}$ once SDW is suppressed, Mizuguchi et al., `1001.1801`). Using the **identical** $h = 1.360\,\text{\AA}$ Miyake Hamiltonian, $U, J$ matrices, and YHK masses, changing only the filling to **hole-doped Ba$_{0.6}$K$_{0.4}$Fe$_2$As$_2$ (`BKFA(5.8)`, $n = 5.80$, $T_c^{\rm exp} = 38.0\,\text{K}$, `0805.4630`)** transfers DOS weight from the outer $d_{xy}$ (`M`) pocket ($0.309 \to 0.238$) to the electron (`E`) pockets ($0.416 \to 0.497$), boosting $T_c$ from $33.4\text{--}33.5\,\text{K}$ to $38.0\,\text{K}$ and putting the largest gap on the small inner $\Gamma$ pocket (`[5.69, 5.61, 2.53, 4.57]` on `['G1','G2','M','E']`, matching the ARPES gap hierarchy).
  - **No intrinsic anion-height dome peaking at $h = 1.360\,\text{\AA}$:** Without the hole-doped BKFA point, the model rises $2.1\text{--}2.7\times$ from nodal LaFePO ($n = 6.20$, $17.3\,\text{K}$ / $14.1\,\text{K}$; $2\Delta_{\max}/k_B T_c = 4.09$; $\Delta C/\gamma_{\rm FL} T_c = 1.64$; F-doped $T_c^{\rm exp} = 6.6\,\text{K}$) into a **broad $\sim 30\text{--}38\,\text{K}$ plateau spanning LaFeAsO through FeTe**: LaFeAsO ($n = 6.10$, $35.8\,\text{K}$ / $34.0\,\text{K}$; $5.03$; $2.11$; F-doped LaFeAsO$_{0.9}$F$_{0.1}$ $T_c^{\rm exp} = 26.0\,\text{K}$ while undoped parent is SDW $T_N = 134\,\text{K}$), undoped BaFe$_2$As$_2$ ($n = 6.00$, $33.4\,\text{K}$ / $33.5\,\text{K}$; $T_c^{\rm exp} = 0.0\,\text{K}$), tetragonal FeSe ($n = 6.00$, $34.8\,\text{K}$ / $37.7\,\text{K}$ — closer to pressurized tetragonal FeSe $30\text{--}37\,\text{K}$ than ambient nematic FeSe $8.5\,\text{K}$), LiFeAs ($n = 6.00$, $32.6\,\text{K}$ / $37.6\,\text{K}$; $T_c^{\rm exp} = 18.0\,\text{K}$), FeTe$_{0.55}$Se$_{0.45}$ ($n = 6.00$, $33.9\,\text{K}$ / $36.8\,\text{K}$; $5.97$; $2.49$; $T_c^{\rm exp} = 14.5\,\text{K}$), and FeTe ($n = 6.00$, $30.2\,\text{K}$ / $32.8\,\text{K}$; $T_c^{\rm exp} = 0.0\,\text{K}$ [AFM]). Depending on the energy scale, the non-BKFA maximum is LaFeAsO ($35.8\,\text{K}$, constant $\Omega_0$) or FeSe ($37.7\,\text{K}$, $Z_{\rm FS} W_{\rm rms}$). Moreover, in a **strictly uniform $n = 6.00$ control** (replacing doped LaFePO/LaFeAsO by `LaFePO(n=6.00, dz2=-0.20 eV)` [$18.3 / 15.1\,\text{K}$] and undoped `LaFeAsO(n=6.00)` [$32.1 / 30.5\,\text{K}$]), **FeSe ($h = 1.465\,\text{\AA}$, $34.8\,\text{K}$ / $37.7\,\text{K}$) is the maximum under both energy scales**, ahead of BaFe$_2$As$_2$ ($33.4 / 33.5\,\text{K}$).
- **Check 5B (Sensitivity to unscaled $\alpha=1.0$ and uniform $\alpha=0.85$ OS-RPA pairing weighting):** Weighting the pairing strength directly by each compound's unscaled ($\alpha=1.00$) or uniform ($\alpha=0.85$) OS-RPA $\lambda_s(c)$ (while retaining YHK $\lambda_Z = m^*_{\rm FS} - 1$) collapses FeTe cleanly to **$T_c = 0.0\,\text{K}$** and keeps BKFA at $38.0\,\text{K}$, **but** static RPA's $(1-S)^{-1}$ sensitivity simultaneously overestimates LaFePO ($33.2\text{--}35.0\,\text{K}$) and suppresses LaFeAsO ($4.5\text{--}14.2\,\text{K}$), LiFeAs ($5.9\text{--}14.6\,\text{K}$), and FeTe$_{0.55}$Se$_{0.45}$ ($0.0\text{--}0.2\,\text{K}$).
- Together, Checks 5A and 5B quantify precisely both what the coupled OS-RPA + causal Hund's-metal model captures (the $2.1\text{--}2.7\times$ low-$h$ step-up and nodal-to-nodeless switch from LaFePO to the arsenides/chalcogenides, the filling-driven enhancement from undoped BaFe$_2$As$_2$ to hole-doped BKFA together with BKFA's inner-vs-outer ARPES gap hierarchy, and a mild high-$h$ decline in FeTe) and what remains beyond static 2D OS-RPA + paramagnetic $T=116\,\text{K}$ DMFT weights (an intrinsic fixed-filling anion-height dome peaking near $1.38\,\text{\AA}$, the steep experimental right-branch decline, ambient-pressure SDW/AFM order competition in parent BaFe$_2$As$_2$, LaFeAsO, and FeTe, nematicity in ambient FeSe, SOC band shifts in LiFeAs, and full low-$T$ mass enhancements needed to push all arsenide pre-feedback ratios into $[6.0, 8.5]$).

---

## Verification

All analytical bounds, benchmarks, Matsubara/MSC Eliashberg tables, spectral-shape sensitivity sweeps, feedback-dome surfaces, tricritical checks, 5-orbital Miyake+YHK OS-RPA audits (unscaled, uniform-screened, fixed-$S$, and LaFePO $n=6.00$), coupled 4-pocket $T_c(h_{\rm Pn})$ calculations, and convergence tests are recomputed from scratch by `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network, no external files). Executed strictly with `python3 -I -W error verify.py`, all five verification suites pass with **exit code 0** and **zero warnings** in **99.0 s** (< 5 min):

```text
==================================================================================================
SUITE 1: Theorem 1 — Causal Bounds, Benchmarks & Single-Band Spectral-Shape Sensitivity
==================================================================================================
  [PASS] Exact c0_alg(1.0)=1.000000, c0_alg(1.2)=0.839927, c0_pw(1.2)=1.110013 (+32.2%), MMP err=4.44e-16
  [PASS] Kramers-Kronig bound: min(gamma_eff)=0.0379 > 0, max(gamma_eff)=1.99687 < 2
  [PASS] Scale-free gamma=2.0: Tc=0.18273, 2D_M/Tc=8.216; gamma=1.2: Tc=0.22387, 2D_M/Tc=5.861
  [PASS] Einstein benchmark: lam=0.3 -> dC/(g_FL Tc)=1.4422, lam=1.0 -> 2.5557
  [PASS] Causal Lee limit (wL=0.005, wH=inf): Tc=0.22202, 2De/Tc=7.108, 2Dp/Tc=7.173

  Check 1A: 1-Band Causal Crossover (smooth alg/16-alg, gamma=1.2, omega_H=16*omega_L):
  wL/Om0 | lam0   | Tc/Om0  | Tc/wL  | 2D_M/Tc | 2De/Tc | 2Dp/Tc | Dr/Dm  | dC/gFL
   0.050 |  29.42 | 0.11761 |   2.35 |   6.132 |  7.396 |  7.399 | 1.0003 |  0.416
   0.100 |  12.81 | 0.13274 |   1.33 |   5.713 |  6.611 |  6.614 | 1.0003 |  0.769
   0.200 |   5.57 | 0.13852 |   0.69 |   5.240 |  5.805 |  5.805 | 1.0002 |  1.288
   0.350 |   2.85 | 0.13116 |   0.37 |   4.808 |  5.142 |  5.142 | 1.0001 |  1.729
   0.500 |   1.86 | 0.11867 |   0.24 |   4.509 |  4.722 |  4.723 | 0.9999 |  1.913
   0.800 |   1.06 | 0.09143 |   0.11 |   4.110 |  4.205 |  4.206 | 0.9989 |  1.918
   1.400 |   0.54 | 0.04709 |   0.03 |   3.681 |  3.670 |  3.671 | 0.9903 |  1.642

  Check 1B: Spectral-Shape Sensitivity at Fixed omega_L (0.20, 0.25) — Reproducing Reviewer Check:
  shape       | wL   | lam0  | Tc/Om0  | 2De/Tc | dC/gFL
  alg/16-alg  | 0.20 |  5.57 | 0.13852 |  5.805 |  1.288
  alg/16-alg  | 0.25 |  4.26 | 0.13716 |  5.541 |  1.473
  alg/16-exp  | 0.20 |  5.54 | 0.13252 |  5.829 |  1.331
  alg/16-exp  | 0.25 |  4.24 | 0.13190 |  5.556 |  1.511
  alg/inf     | 0.20 |  5.79 | 0.18630 |  5.636 |  1.063
  alg/inf     | 0.25 |  4.43 | 0.17866 |  5.430 |  1.260
  pw/16-alg   | 0.20 |  7.42 | 0.15698 |  6.272 |  1.155
  pw/16-alg   | 0.25 |  5.68 | 0.15880 |  6.007 |  1.363
  pw/inf      | 0.20 |  7.66 | 0.20378 |  6.040 |  0.931
  pw/inf      | 0.25 |  5.86 | 0.19946 |  5.847 |  1.138
  [PASS] Confirmed spectral-shape dependence: pw/16-alg exceeds 6.0 (6.007 at wL=0.25/lam0=5.68, 6.272 at wL=0.20/lam0=7.42),
         but dC/(g_FL Tc) drops below BCS (1.363 and 1.155 < 1.426) in all cases where 2De/Tc >= 6.0!

  Check 1C: Spectral-Shape Sensitivity at MATCHED lambda_0 (2.0, 3.5, 5.5, 8.0):
  lam0  | alg/16-alg        | alg/16-exp        | alg/64-alg        | alg/inf           | pw/16-alg         | pw/inf           
   2.00 | 4.793 (dC=1.89)   | 4.798 (dC=1.91)   | 4.763 (dC=1.82)   | 4.750 (dC=1.79)   | 4.894 (dC=2.09)   | 4.864 (dC=1.99)  
   3.50 | 5.345 (dC=1.60)   | 5.360 (dC=1.63)   | 5.274 (dC=1.49)   | 5.238 (dC=1.44)   | 5.504 (dC=1.76)   | 5.413 (dC=1.58)  
   5.50 | 5.791 (dC=1.30)   | 5.821 (dC=1.34)   | 5.666 (dC=1.17)   | 5.596 (dC=1.10)   | 5.974 (dC=1.39)   | 5.795 (dC=1.19)  
   8.00 | 6.157 (dC=1.05)   | 6.205 (dC=1.09)   | 5.971 (dC=0.92)   | 5.862 (dC=0.84)   | 6.346 (dC=1.10)   | 6.065 (dC=0.90)  
  [PASS] Shape-robust 1-band constraint verified across all 6 spectra: at lam0=5.5, 2De/Tc in [5.60, 5.98]
         with dC/(g_FL Tc) in [1.10, 1.39] < BCS 1.426; reaching >=6.0 always depresses dC below BCS.

==================================================================================================
SUITE 2: Theorem 2 — s+- IR Collapse, Dome with Exact Feedback, GL Softening & Tricriticality
==================================================================================================
  Check 2A: Exact IR-Singularity Collapse Tc(wL) -> kappa(r,gamma)*wL -> 0 for s+- (r > 0) vs Finite s++:
  wL      | lam0    | s+- r=0  | s+- r=.05 | s+- r=.10 | s+- r=.20 | s++ r=.20
    0.500 |    1.93 |  0.14393 |  0.11226 |  0.08804 |  0.05340 |  0.17835
    0.200 |    5.79 |  0.18630 |  0.12101 |  0.08602 |  0.04765 |  0.22206
    0.100 |   13.31 |  0.20272 |  0.10045 |  0.06471 |  0.03293 |  0.23889
    0.050 |   30.58 |  0.21191 |  0.07096 |  0.04188 |  0.01987 |  0.24831
    0.020 |   91.83 |  0.21820 |  0.03747 |  0.02036 |  0.00905 |  0.25477
    0.005 |  484.70 |  0.22202 |  0.01141 |  0.00579 |  0.00243 |  0.25869
  [PASS] s+- (r=0.10) obeys Tc/wL -> 1.158, while s++ -> 0.2587

  Check 2B: 2-Band s+- Dome & Exact Gap-to-Tc Ratios (pre-FB, f_gap=0.5, f_gap=1.0):
  --- beta=2.0, r_intra=0.10, gamma=1.2, omega_H=16*omega_L ---
  wL/Om0 | lam0  | Tc/Om0  | Tc/wL  | noFB_e | FB50_e | FB100_e | wres/Tc | Wmiss% | dC/gFL
   0.050 | 29.42 | 0.02613 |  0.523 | 10.960 |    --- |     --- |     --- |    --- |    ---
   0.100 | 12.81 | 0.04304 |  0.430 |  8.874 |    --- |     --- |     --- |    --- |    ---
   0.150 |  7.87 | 0.05409 |  0.361 |  7.774 |  8.661 |   9.905 |    5.77 |  37.3% |   3.18
   0.200 |  5.57 | 0.06122 |  0.306 |  7.076 |  7.613 |   8.302 |    4.86 |  27.5% |   2.92
   0.250 |  4.26 | 0.06564 |  0.263 |  6.584 |  6.935 |   7.356 |    4.32 |  20.6% |   2.74
   0.300 |  3.43 | 0.06813 |  0.227 |  6.215 |  6.455 |   6.728 |    3.96 |  15.6% |   2.60
   0.350 |  2.85 | 0.06922 |  0.198 |  5.925 |  6.096 |   6.281 |    3.71 |  11.9% |   2.49
   0.450 |  2.11 | 0.06858 |  0.152 |  5.498 |  5.590 |   5.688 |    3.37 |   7.0% |   2.30
   0.700 |  1.24 | 0.05897 |  0.084 |  4.872 |  4.902 |   4.929 |    2.94 |   2.0% |   1.95
   1.000 |  0.81 | 0.04372 |  0.044 |  4.465 |    --- |     --- |     --- |    --- |    ---
  --- beta=4.0, r_intra=0.10, gamma=1.2, omega_H=16*omega_L ---
  wL/Om0 | lam0  | Tc/Om0  | Tc/wL  | noFB_e | FB50_e | FB100_e | wres/Tc | Wmiss% | dC/gFL
   0.050 | 29.42 | 0.01709 |  0.342 |  9.703 |    --- |     --- |     --- |    --- |    ---
   0.100 | 12.81 | 0.02900 |  0.290 |  8.477 |    --- |     --- |     --- |    --- |    ---
   0.150 |  7.87 | 0.03726 |  0.248 |  7.718 |  8.409 |   9.306 |    4.90 |  22.3% |   2.76
   0.200 |  5.57 | 0.04290 |  0.215 |  7.187 |  7.624 |   8.141 |    4.29 |  16.0% |   2.54
   0.250 |  4.26 | 0.04663 |  0.187 |  6.788 |  7.084 |   7.418 |    3.91 |  11.8% |   2.36
   0.300 |  3.43 | 0.04893 |  0.163 |  6.481 |  6.686 |   6.908 |    3.65 |   8.8% |   2.22
   0.350 |  2.85 | 0.05014 |  0.143 |  6.237 |  6.385 |   6.540 |    3.45 |   6.6% |   2.10
   0.450 |  2.11 | 0.05028 |  0.112 |  5.864 |  5.945 |   6.032 |    3.19 |   3.8% |   1.91
   0.700 |  1.24 | 0.04379 |  0.063 |  5.305 |  5.335 |   5.359 |    2.83 |   1.1% |   1.56
   1.000 |  0.81 | 0.03244 |  0.032 |  4.899 |    --- |     --- |     --- |    --- |    ---
  [PASS] Exact feedback along dome verified (matching reviewer check): at f_gap=1.0, [0.15, 0.45] spans
         [5.69, 9.90] (beta=2) and [6.03, 9.31] (beta=4);
         core [6.0, 8.5] window is wL in [0.20, 0.35] (beta=2) and [0.20, 0.45] (beta=4).

  Check 2C: GL Quartic Softening (beta=1) & Exact Tricritical Boundary (beta=2, 4 at wL=0.25):
    beta=1, wL=0.35 (lam0=2.85): dC/gFL = r=0.00:1.729, r=0.10:2.598, r=0.20:2.848, r=0.30:2.617, r=0.50:1.759
    beta=1, wL=0.15 (lam0=7.87): dC/gFL = r=0.00:1.057, r=0.10:3.273, r=0.20:4.142, r=0.30:3.791, r=0.50:2.147
    Tricritical check (beta=2.0, wL=0.25): r=0.10:2nd(dC=2.74), r=0.15:2nd(dC=2.89), r=0.20:2nd(dC=2.83), r=0.25:1st-order(dF=-1.5e-03)
    Tricritical check (beta=4.0, wL=0.25): r=0.10:2nd(dC=2.36), r=0.15:2nd(dC=2.12), r=0.20:1st-order(dF=-3.7e-03), r=0.25:1st-order(dF=-1.0e-02)
  [PASS] Exact tricritical boundary verified: 2nd-order for small r, turning 1st-order at r>=0.25 (beta=2) and r>=0.20 (beta=4).

==================================================================================================
SUITE 3: 4-Step Decomposition, (r, beta, wL, f_gap) Surface, Parametric 3-Band & Convergence
==================================================================================================
  Check 3A: 4-Step Decomposition & s+- vs s++ Contrast (wL=0.35, lam0=2.848):
    1-band causal Hund        | Tc=0.13116 | 2Dmax_e/Tc=5.142, 2Dmax_p/Tc=5.143, 2Dmin_e/Tc=5.142 | dC/gFL= 1.73
    2-band s+- (b=4, r=0)     | Tc=0.11222 | 2Dmax_e/Tc=5.874, 2Dmax_p/Tc=5.918, 2Dmin_e/Tc=4.275 | dC/gFL= 1.77
    2-band s+- (b=4, r=.10)   | Tc=0.05014 | 2Dmax_e/Tc=6.245, 2Dmax_p/Tc=6.315, 2Dmin_e/Tc=3.388 | dC/gFL= 2.10
      + sum-rule FB (w_res/Tc=3.45, err=1.4e-16): 2Dmax_e/Tc=6.542, 2Dmax_p/Tc=6.545
    2-band s++ (b=4, r=.10)   | Tc=0.13265 | 2Dmax_e/Tc=5.987, 2Dmax_p/Tc=6.017, 2Dmin_e/Tc=4.623 | dC/gFL= 1.70
  [PASS] 4-step boost: 3.53 -> 5.14 -> 5.87 -> 6.25 -> 6.54; s+- vs s++ asym 1.84 vs 1.29

  Check 3B: Sensitivity Surface of 2*Delta_max_edge/(kB Tc) Across (beta, r, wL, f_gap):
  beta | r    | wL   | Tc/Om0  | noFB  | FB50  | FB100 | dC/gFL
   2.0 | 0.05 | 0.15 | 0.07878 |  7.59 |  8.45 |  9.62 |   2.39
   2.0 | 0.05 | 0.25 | 0.09025 |  6.45 |  6.81 |  7.24 |   2.29
   2.0 | 0.05 | 0.35 | 0.09211 |  5.85 |  6.03 |  6.23 |   2.23
   2.0 | 0.05 | 0.45 | 0.08953 |  5.46 |  5.56 |  5.67 |   2.17
   2.0 | 0.15 | 0.15 | 0.03909 |  7.54 |  8.24 |  9.17 |   3.47
   2.0 | 0.15 | 0.25 | 0.04890 |  6.47 |  6.76 |  7.08 |   2.89
   2.0 | 0.15 | 0.35 | 0.05250 |  5.85 |  5.99 |  6.13 |   2.54
   2.0 | 0.15 | 0.45 | 0.05253 |  5.42 |  5.51 |  5.61 |   2.30
   4.0 | 0.05 | 0.15 | 0.05949 |  7.91 |  8.87 | 10.20 |   2.56
   4.0 | 0.05 | 0.25 | 0.07034 |  6.84 |  7.25 |  7.72 |   2.31
   4.0 | 0.05 | 0.35 | 0.07309 |  6.26 |  6.47 |  6.70 |   2.15
   4.0 | 0.05 | 0.45 | 0.07181 |  5.89 |  6.01 |  6.13 |   2.01
   4.0 | 0.15 | 0.15 | 0.02488 |  7.13 |  7.49 |  7.90 |   2.46
   4.0 | 0.15 | 0.25 | 0.03197 |  6.46 |  6.62 |  6.79 |   2.12
   4.0 | 0.15 | 0.35 | 0.03490 |  6.01 |  6.08 |  6.14 |   1.88
   4.0 | 0.15 | 0.45 | 0.03529 |  5.69 |  5.75 |  5.80 |   1.69

  Check 3C: Illustrative Calibrated Parametric 3-Band Scenarios (explicit hand-chosen model V_ij & wL):
    LiFeAs-param | wL/Tc= 9.7, m*/m_FL=2.25 | 2De/Tc=[5.83 3.06 4.2 ] | 2Dmax/Tc=5.83, 2Davg/Tc=3.85 | dC/gFL=1.74
    BKFA-param   | wL/Tc= 3.3, m*/m_FL=4.79 | 2De/Tc=[6.11 4.57 5.72] | 2Dmax/Tc=6.11, 2Davg/Tc=5.47 | dC/gFL=2.42
    FeTeSe-param | wL/Tc= 3.0, m*/m_FL=6.75 | 2De/Tc=[7.   5.01 6.31] | 2Dmax/Tc=7.00, 2Davg/Tc=6.03 | dC/gFL=2.84

  Check 3D: Eliashberg N_M and MSC n_w Convergence Test (2-band s+-, wL=0.35, beta=4, r=0.10):
    Tc(N_M=150,250,400) = [0.0501396, 0.0501396, 0.0501397] (rel spread = 1.41e-06)
    N_M=250, n_w=180: 2Dmax_M/Tc=6.01294, 2Dmax_e/Tc=6.19707, 2Dmax_p/Tc=6.26384
    N_M=400, n_w=260: 2Dmax_M/Tc=6.05444, 2Dmax_e/Tc=6.23915, 2Dmax_p/Tc=6.30845
    N_M=500, n_w=340: 2Dmax_M/Tc=6.06160, 2Dmax_e/Tc=6.24612, 2Dmax_p/Tc=6.31550
  [PASS] Convergence verified: dTc/Tc=1.41e-06, d(2De/Tc)=0.11%, d(2Dp/Tc)=0.11%

==================================================================================================
SUITE 4: 5-Orbital Miyake + YHK OS-RPA — Unscaled cRPA, Uniform alpha=0.85, Fixed-S & LaFePO n=6.0
==================================================================================================
  [PASS] All 6 Miyake Hamiltonians: D4 incons <= 0.008 eV, Hermiticity 0.000, Table II occupations matched
  [PASS] 1-Fe d_xy gamma-pocket at M=(pi,pi): LaFePO=-0.154eV, LaFeAsO=+0.087eV, BaFe2As2=+0.147eV, FeSe=+0.140eV, LiFeAs=+0.321eV, FeTe=+0.300eV

  --- Check 4A: BARE RPA (Z=1; all S0 > 1.47, evaluated at rescaled S=0.90) ---
  Comp      | h(A)  | S0   | a(90) | sym    | lam_s | lam_d | e_nod | c0_xy | r_ss(98)
  LaFePO    | 1.140 | 1.47 | 0.614 | s+-    | 0.304 | 0.184 | True  | 0.314 |    0.246
  LaFeAsO   | 1.322 | 1.98 | 0.454 | s+-    | 0.545 | 0.202 | False | 0.638 |    0.255
  BaFe2As2  | 1.360 | 2.63 | 0.342 | s+-    | 0.167 | 0.091 | False | 0.935 |    0.369
  FeSe      | 1.465 | 3.69 | 0.244 | s+-    | 0.165 | 0.117 | False | 0.861 |    0.363
  LiFeAs    | 1.508 | 2.58 | 0.348 | s+-    | 0.274 | 0.111 | False | 0.763 |    0.425
  FeTe      | 1.769 | 3.98 | 0.226 | s+-    | 0.158 | 0.092 | False | 0.959 |    0.501

  --- Check 4B(i): QP OS-RPA (YHK Z_m) — UNSCALED RAW cRPA (alpha = 1.00, ZERO U/J rescaling) ---
  Comp       | h(A)  | S0    | sym      | lam_s  | lam_d1 | lam_d2 | e_nod | Z_FS | c0_xy | r_ss 
  LaFePO     | 1.140 | 0.874 | s+-      | 0.2449 | 0.1576 | 0.0195 | True  | 0.62 | 0.206 | 0.523
  LaFeAsO    | 1.322 | 0.797 | s+-      | 0.2019 | 0.0816 | 0.0249 | False | 0.38 | 0.236 | 0.529
  BaFe2As2   | 1.360 | 0.947 | s+-      | 0.2753 | 0.1503 | 0.1567 | False | 0.36 | 0.313 | 0.478
  BKFA(5.8)  | 1.360 | 0.904 | s+-      | 0.4784 | 0.2897 | 0.1124 | False | 0.36 | 0.223 | 0.580
  FeSe       | 1.465 | 1.107 | UNSTABLE (S0=1.107 > 1, past static RPA instability) | Z_FS=0.32 | c0_xy=0.242
  LiFeAs     | 1.508 | 0.866 | s+-      | 0.2408 | 0.1325 | 0.0654 | False | 0.34 | 0.229 | 0.597
  FeTeSe5545 | 1.632 | 0.873 | s+-      | 0.1479 | 0.0684 | 0.0628 | False | 0.24 | 0.191 | 0.627
  FeTe       | 1.769 | 0.626 | s+-      | 0.0344 | 0.0190 | 0.0083 | False | 0.17 | 0.123 | 0.755

  --- Check 4B(ii): QP OS-RPA — UNIFORM GLOBAL SCREENING (alpha_glob = 0.85, NO per-compound tuning) ---
  Comp       | h(A)  | S_eff | sym    | lam_s  | lam_d  | e_nod | r_ss 
  LaFePO     | 1.140 | 0.743 | s+-    | 0.0801 | 0.0584 | True  | 0.668
  LaFeAsO    | 1.322 | 0.677 | s+-    | 0.0898 | 0.0353 | False | 0.611
  BaFe2As2   | 1.360 | 0.805 | s+-    | 0.0910 | 0.0396 | False | 0.629
  BKFA(5.8)  | 1.360 | 0.768 | s+-    | 0.1511 | 0.0884 | False | 0.740
  FeSe       | 1.465 | 0.941 | s+-    | 0.3106 | 0.1885 | False | 0.494
  LiFeAs     | 1.508 | 0.736 | s+-    | 0.1002 | 0.0529 | False | 0.683
  FeTeSe5545 | 1.632 | 0.742 | s+-    | 0.0633 | 0.0276 | False | 0.705
  FeTe       | 1.769 | 0.532 | s+-    | 0.0182 | 0.0098 | False | 0.782

  --- Check 4B(iii): QP OS-RPA — PER-COMPOUND STONER-NORMALIZED SENSITIVITY (S = 0.85, 0.90, 0.95, 0.98) ---
  Comp       | S0    | a(90) | lam_s(85/90/95)       | r_ss(85/90/95/98)       | sym(all S)
  LaFePO     | 0.874 | 1.030 | 0.196/0.321/0.610     | 0.556/0.482/0.375/0.266 | s+-       
  LaFeAsO    | 0.797 | 1.130 | 0.301/0.464/0.810     | 0.479/0.419/0.334/0.250 | s+-       
  BaFe2As2   | 0.947 | 0.950 | 0.121/0.174/0.285     | 0.598/0.551/0.472/0.355 | s+-       
  BKFA(5.8)  | 0.904 | 0.996 | 0.287/0.458/0.857     | 0.660/0.587/0.471/0.335 | s+-       
  FeSe       | 1.107 | 0.813 | 0.139/0.204/0.350     | 0.600/0.555/0.474/0.351 | s+-       
  LiFeAs     | 0.866 | 1.040 | 0.215/0.316/0.520     | 0.611/0.562/0.485/0.385 | s+-       
  FeTeSe5545 | 0.873 | 1.031 | 0.126/0.182/0.301     | 0.645/0.602/0.523/0.399 | s+-       
  FeTe       | 0.626 | 1.437 | 0.144/0.208/0.332     | 0.652/0.610/0.541/0.447 | s+-       
  [PASS] FeTe chi0_xy collapsed 7.8x; unscaled FeTe lam_s=0.0344 vs S=0.90 rescaled 0.2081

  --- Check 4C: LaFePO Stoichiometric n=6.00 Analysis, Filling Sweep & 2D d_{3z^2-r^2} Diagnostic ---
  LaFePO case            | S0    | Spi0  | qmax    | z2_FS% | pM%   | S=.90 sym | lam_s  | lam_d1 | lam_d2 | e_nod
  n=6.00 (unshifted)     | 1.759 | 0.875 | (0, 1)  |  64.0% | 70.8% | d_xy      | 0.0000 | 0.1283 | 0.2055 | False
  n=6.05 (unshifted)     | 1.741 | 0.860 | (0, 0)  |  70.1% | 77.2% | d_xy      | 0.0073 | 0.0337 | 0.0451 | True 
  n=6.10 (unshifted)     | 1.625 | 0.850 | (0, 0)  |  73.4% | 80.2% | s+-       | 0.0111 | 0.0035 | 0.0000 | True 
  n=6.15 (unshifted)     | 1.337 | 0.840 | (0, 0)  |  77.2% | 83.3% | s+-       | 0.0267 | 0.0122 | 0.0012 | True 
  n=6.20 (unshifted)     | 0.874 | 0.808 | (2, 10) |   0.2% |  0.0% | s+-       | 0.3207 | 0.2007 | 0.0287 | True 
  n=6.00 (dz2=-0.20eV)   | 1.180 | 1.180 | (0, 10) |   0.3% |  0.0% | s+-       | 0.1646 | 0.0959 | 0.0653 | True 
  [PASS] Confirmed LaFePO n=6.00: 2D d_{3z^2-r^2} pocket (64.0% FS DOS) causes q~(0,0) S0=1.759 and leading d_xy (0.2055);
         shifting d_{3z^2-r^2} by -0.20 eV (mimicking 3D kz dispersion) restores nodal s+- (lam_s=0.1646, e_node=True).

  Check 4D: 5-Orbital OS-RPA k-Mesh Convergence (nk = 32, 40, 48):
    LaFeAsO : nk=32: S0=0.8021 (s+-, r_ss=0.247), nk=40: S0=0.7967 (s+-, r_ss=0.250), nk=48: S0=0.7976 (s+-, r_ss=0.251) | dS0/S0=0.12%
    FeSe    : nk=32: S0=1.1105 (s+-, r_ss=0.319), nk=40: S0=1.1073 (s+-, r_ss=0.351), nk=48: S0=1.1135 (s+-, r_ss=0.374) | dS0/S0=0.56%

==================================================================================================
SUITE 5: Coupled Miyake+YHK 4-Pocket OS-RPA -> Causal Multiband Eliashberg Tc(h_Pn) Model Study
==================================================================================================
  Check 5A: 4-Pocket Miyake+YHK OS-RPA -> Causal Multiband Eliashberg + Sum-Rule Feedback
            (U, J rescaled per compound to S = 0.98 [a(98) = 0.98/S0]; fillings n chosen per compound;
             universal c_th = 0.20; ONE global energy scale fixed once to BKFA Tc = 38.0 K)
  Global scale: constant Om0 = 36.4 meV  OR  wL = eta_K * Z_FS * W_rms with eta_K = 0.0555
  Compound   | h(A)  | n    | a(98) | Z_FS | wL/Om | Tc(Om0) | Tc(ZW) | Tcexp | noFB  | FB100 | avgFB | dC   | pockets / 2De_FB/Tc
  LaFePO     | 1.140 | 6.20 | 1.122 | 0.62 | 1.239 |    17.3 |   14.1 |   6.6 |  4.07 |  4.09 |  3.64 | 1.64 | ['G1', 'G2', 'E'] [4.09 3.78 3.43]
  LaFeAsO    | 1.322 | 6.10 | 1.230 | 0.38 | 0.560 |    35.8 |   34.0 |  26.0 |  4.92 |  5.03 |  4.54 | 2.11 | ['G1', 'G2', 'M', 'E'] [4.31 4.38 4.16 5.03]
  BaFe2As2   | 1.360 | 6.00 | 1.034 | 0.36 | 0.508 |    33.4 |   33.5 |   0.0 |  4.92 |  5.04 |  4.63 | 2.19 | ['G1', 'G2', 'M', 'E'] [3.49 3.88 4.82 5.04]
  BKFA(5.8)  | 1.360 | 5.80 | 1.084 | 0.36 | 0.516 |    38.0 |   38.0 |  38.0 |  5.51 |  5.69 |  4.36 | 2.00 | ['G1', 'G2', 'M', 'E'] [5.69 5.61 2.53 4.57]
  FeSe       | 1.465 | 6.00 | 0.885 | 0.32 | 0.447 |    34.8 |   37.7 |   8.5 |  5.16 |  5.35 |  4.79 | 2.24 | ['G1', 'G2', 'M', 'E'] [3.07 3.66 5.07 5.35]
  LiFeAs     | 1.508 | 6.00 | 1.132 | 0.34 | 0.479 |    32.6 |   37.6 |  18.0 |  4.83 |  4.95 |  4.80 | 2.27 | ['G1', 'M', 'E'] [4.78 4.57 4.95]
  FeTeSe5545 | 1.632 | 6.00 | 1.123 | 0.24 | 0.314 |    33.9 |   36.8 |  14.5 |  5.57 |  5.97 |  5.66 | 2.49 | ['G1', 'M', 'E'] [4.77 5.97 5.83]
  FeTe       | 1.769 | 6.00 | 1.565 | 0.17 | 0.215 |    30.2 |   32.8 |   0.0 |  6.21 |  6.95 |  6.86 | 2.77 | ['G1', 'M', 'E'] [6.95 6.86 6.83]
  Exp. Tc notes (ambient P): LaFePO(n=6.20) F-doped 6.6 K; LaFeAsO(n=6.10) F-doped 26.0 K (undoped SDW);
    BaFe2As2(n=6.00) 0.0 K (SDW T_N~140 K, arXiv:0805.4021/0805.4630; model 33.4/33.5 K = paramagnetic propensity);
    BKFA(5.8) Ba0.6K0.4Fe2As2 38.0 K (arXiv:0805.4630); FeSe nematic 8.5 K (HP 37 K); FeTe AFM 0.0 K.
  [PASS] Fixed-height filling effect verified: at h=1.360 A, undoped BaFe2As2 (n=6.00, Tcexp=0.0 K [SDW]) gives
         Tc = 33.4 K (Om0) / 33.5 K (ZW), whereas hole-doped BKFA (n=5.80) reaches 38.0 K (G1 gap 5.69 vs M 2.53).
         Without BKFA(5.8), max Tc is LaFeAsO (35.8 K, Om0) or FeSe (37.7 K, ZW), with LaFeAsO..FeTe all in 30-38 K
         (model does NOT produce an intrinsic anion-height dome peaking at h=1.360 A; low-h rise from nodal LaFePO is captured).

  Check 5A (fixed n=6.00 control, same global Om0 & eta_K scales):
    Tc(Om0) at n=6.00: LaFePO(6.0*)=18.3K, LaFeAsO(6.0)=32.1K, BaFe2As2=33.4K, FeSe=34.8K, LiFeAs=32.6K, FeTeSe5545=33.9K, FeTe=30.2K
    Tc(ZW)  at n=6.00: LaFePO(6.0*)=15.1K, LaFeAsO(6.0)=30.5K, BaFe2As2=33.5K, FeSe=37.7K, LiFeAs=37.6K, FeTeSe5545=36.8K, FeTe=32.8K
  [PASS] At strictly uniform n=6.00 (*LaFePO with dz2=-0.20 eV), max Tc is FeSe (34.8 K / 37.7 K) under both scales, not BaFe2As2 (33.4 / 33.5 K).

  Check 5B: Sensitivity Test — Direct Unscaled (alpha=1.0) & Uniform (alpha=0.85) OS-RPA Pairing Weighting:
    Unscaled alpha=1.00 : LaFePO=33.2K, LaFeAsO=4.5K, BaFe2As2=10.0K, BKFA(5.8)=38.0K, FeSe=UNST, LiFeAs=5.9K, FeTeSe5545=0.0K, FeTe=0.0K
    Uniform alpha=0.85  : LaFePO=35.0K, LaFeAsO=14.2K, BaFe2As2=11.5K, BKFA(5.8)=38.0K, FeSe=62.6K, LiFeAs=14.6K, FeTeSe5545=0.2K, FeTe=0.0K
  [PASS] Direct unscaled/uniform-alpha pairing collapses FeTe cleanly to Tc=0.0 K, while exposing
         static-RPA (1-S)^(-1) oversensitivity on LaFePO/LaFeAsO/LiFeAs/FeTeSe.

==================================================================================================
ALL 5 VERIFICATION SUITES PASSED CLEANLY in 99.0s.
==================================================================================================
```

---

## Sources

Every source listed below was directly downloaded and read during this investigation:

1. **Fernandes, Coldea, Ding, Fisher, Hirschfeld, Kotliar (2022)** — *Ironing out the details of unconventional superconductivity*, *Nature* **601**, 35–44 (2022), Sec. V. arXiv:[2201.02095](https://arxiv.org/abs/2201.02095), DOI: `10.1038/s41586-021-04073-2`. **[listed: posed]**
2. **Song et al. (2019)** — *Evidence of cooperative effect on the enhanced superconducting transition temperature at the FeSe/SrTiO$_3$ interface*, *Nature Communications* **10**, 758 (2019), PMCID: `PMC6377624`, DOI: `10.1038/s41467-019-08560-z`. **[listed: progress]**
3. **Yang, Chu, Sui, Lin, Hu, Huang (2026)** — *Universal Dzyaloshinskii–Moriya interaction dictates pairing in unconventional superconductor families*, arXiv:[2609.21731](https://arxiv.org/abs/2609.21731). **[listed: restated as open]**
4. **Mei, Wang, Sun, Jiang (2026)** — *Microscopic Origin and Josephson Signatures of $d$-Wave Superconductivity in Monolayer FeSe*, arXiv:[2611.08037](https://arxiv.org/abs/2611.08037). **[listed: restated as open]**
5. **Miyake, Nakamura, Arita, Imada (2010)** — *Comparison of Ab initio Low-Energy Models for LaFePO, LaFeAsO, BaFe$_2$As$_2$, LiFeAs, FeSe and FeTe: Electron Correlation and Covalency*, *J. Phys. Soc. Jpn.* **79**, 044705 (2010) (Tables I–VIII). arXiv:[0911.3705](https://arxiv.org/abs/0911.3705).
6. **Yin, Haule, Kotliar (2011)** — *Kinetic frustration and the nature of the magnetic and paramagnetic states in iron pnictides and iron chalcogenides*, *Nature Materials* **10**, 932–935 (2011) (Fig. 1b). arXiv:[1104.3454](https://arxiv.org/abs/1104.3454).
7. **Kuroki, Usui, Onari, Arita, Aoki (2009)** — *Pnictogen height as a possible switch between high-$T_c$ nodeless and low-$T_c$ nodal pairings in the iron-based superconductors*, *Phys. Rev. B* **79**, 224511 (2009). arXiv:[0904.2612](https://arxiv.org/abs/0904.2612).
8. **Kemper, Maier, Graser, Cheng, Hirschfeld, Scalapino (2010)** — *Sensitivity of the superconducting state and magnetic susceptibility to key aspects of electronic structure in ferropnictides*, *New J. Phys.* **12**, 073030 (2010). arXiv:[1003.2777](https://arxiv.org/abs/1003.2777).
9. **Kreisel, Andersen, Sprau, Kostin, Davis, Hirschfeld (2017)** — *Orbital selective pairing and gap structures of iron-based superconductors*, *Phys. Rev. B* **95**, 174504 (2017). arXiv:[1611.02643](https://arxiv.org/abs/1611.02643).
10. **Graser, Maier, Hirschfeld, Scalapino (2009)** — *Near-degeneracy of several pairing channels in multiorbital models for the Fe-pnictides*, *New J. Phys.* **11**, 025016 (2009). arXiv:[0812.0343](https://arxiv.org/abs/0812.0343).
11. **Lee, Chubukov, Miao, Kotliar (2018)** — *Pairing Mechanism in Hund's Metal Superconductors and the Universality of the Superconducting Gap to Critical Temperature Ratio*, *Phys. Rev. Lett.* **121**, 187003 (2018). arXiv:[1805.10280](https://arxiv.org/abs/1805.10280).
12. **Wu, Abanov, Chubukov (2019)** — *Pairing in quantum-critical systems: $T_c$, $\Delta$, and their ratio*, *Phys. Rev. B* **99**, 014502 (2019). arXiv:[1811.02087](https://arxiv.org/abs/1811.02087).
13. **Stadler, Weichselbaum, Yin, von Delft, Kotliar (2015)** — *DMFT+NRG study of spin-orbital separation in a three-band Hund's metal*, *Phys. Rev. Lett.* **115**, 136401 (2015). arXiv:[1503.06467](https://arxiv.org/abs/1503.06467).
14. **Miao et al. (2018)** — *Decoupled Pairing Amplitude and Electronic Coherence in Iron-Based Superconductors*, *Phys. Rev. B* **98**, 020502(R) (2018). arXiv:[1804.07601](https://arxiv.org/abs/1804.07601), DOI: `10.1103/PhysRevB.98.020502`.
15. **Inosov et al. (2011)** — *Crossover from weak to strong pairing in unconventional superconductors*, *Phys. Rev. B* **83**, 214520 (2011) (Tables I, IV, V). arXiv:[1012.4041](https://arxiv.org/abs/1012.4041).
16. **Mizuguchi et al. (2010)** — *Anion height dependence of $T_c$ for the Fe-based superconductor*, *Supercond. Sci. Technol.* **23**, 054013 (2010). arXiv:[1001.1801](https://arxiv.org/abs/1001.1801).
17. **Okabe, Takeshita, Horigane, Muranaka, Akimitsu (2010)** — *Pressure-induced high-$T_c$ superconducting phase in FeSe: correlation between anion height and $T_c$*, *Phys. Rev. B* **81**, 205119 (2010). arXiv:[1002.1832](https://arxiv.org/abs/1002.1832).
18. **Dolgov, Mazin, Parker, Golubov (2009)** — *Interband superconductivity: Contrasts between Bardeen–Cooper–Schrieffer and Eliashberg theories*, *Phys. Rev. B* **79**, 060502(R) (2009). arXiv:[0810.1476](https://arxiv.org/abs/0810.1476).
19. **Ummarino (2011)** — *Multiband $s_{\pm}$ Eliashberg theory and temperature-dependent spin-resonance energy in iron pnictide superconductors* (arXiv title: *Temperature-dependent spin resonance energy in iron pnictides and multiband $s^\pm$ Eliashberg theory*), *Phys. Rev. B* **83**, 092508 (2011), arXiv:[1101.3473](https://arxiv.org/abs/1101.3473), DOI: `10.1103/PhysRevB.83.092508`; and **Ummarino (2023)**, *Mathematical and Physical Properties of Three-Band $s^\pm$ Eliashberg Theory*, *Magnetochemistry* **9**, 28 (2023), arXiv:[2301.04557](https://arxiv.org/abs/2301.04557).
20. **Hirschfeld, Korshunov, Mazin (2011)** — *Gap symmetry and structure of Fe-based superconductors*, *Rep. Prog. Phys.* **74**, 124508 (2011). arXiv:[1106.3712](https://arxiv.org/abs/1106.3712).
21. **de' Medici, Giovannetti, Capone (2014)** — *Selective Mott Physics as a Key to Iron Superconductors*, *Phys. Rev. Lett.* **112**, 177001 (2014). arXiv:[1212.3966](https://arxiv.org/abs/1212.3966), DOI: `10.1103/PhysRevLett.112.177001`.
22. **Rotter, Tegel, Johrendt (2008)** — *Superconductivity at 38 K in the iron arsenide $(\text{Ba}_{1-x}\text{K}_x)\text{Fe}_2\text{As}_2$*, *Phys. Rev. Lett.* **101**, 107006 (2008). arXiv:[0805.4630](https://arxiv.org/abs/0805.4630), DOI: `10.1103/PhysRevLett.101.107006`.
23. **Rotter, Tegel, Schellenberg, Hermes, Pöttgen, Johrendt (2008)** — *Spin-density-wave anomaly at 140 K in the ternary iron arsenide $\text{BaFe}_2\text{As}_2$*, *Phys. Rev. B* **78**, 020503(R) (2008). arXiv:[0805.4021](https://arxiv.org/abs/0805.4021), DOI: `10.1103/PhysRevB.78.020503`.

---

## Comparison with known results

**Earlier Physics Commons submissions:** This revises issue `#11624` (Revision Round 2, following the sole prior submission for PC-924), addressing all Round-2 reviewer requests (see `CHANGES.md` for the complete point-by-point ledger and verbatim issue-body replacements).

**Comparison with the listed 2019–2026 sources:**
- **Fernandes et al. (*Nature* 2022, `2201.02095`):** Poses both (i) the materials dependence of $T_c$ and gap structure on anion height/tetrahedral angle and (ii) the $[6, 8.5]$ window of $2\Delta_{\max}/(k_B T_c)$ as open problems. Our coupled model study quantifies specific microscopic ingredients bearing on both regularities while documenting clearly where static 2D OS-RPA + single-site DMFT weights fall short of a full ab-initio resolution.
- **Song et al. (*Nat. Commun.* 2019, `PMC6377624`):** Demonstrates cooperative interfacial Fuchs–Kliewer phonon enhancement ($\Omega_1 \approx 94.2$ meV) in monolayer FeSe/SrTiO$_3$, where $2\Delta/k_B T_c \approx 4.0 \pm 0.5$ (`1805.10280`). Our $s^\pm$ vs. $s^{++}$ contrast (Check 3A) clarifies why forward-scattering/single-pocket $s^{++}$ lacks interband $s^\pm$ amplification, $m=n$ thermal pair-breaking, and excitonic spin-resonance feedback.
- **Yang et al. (`2609.21731`, 2026):** Computes 2nd-NN DMI ($D_2 = 2.843$ meV vs. $J_1 = 52.811, J_2 = 61.210$ meV in FeSe, $E_g = 21.52$ meV) and runs 1-band Rashba–Hubbard DMRG parameterized for cuprates (YBa$_2$Cu$_3$O$_6$), without computing bulk FeSC $T_c(h_{\rm Pn})$, gap trends, or $2\Delta_{\max}/(k_B T_c)$.
- **Mei et al. (`2611.08037`, 2026):** Studies lifted kinetic frustration ($|t_1^{xy}/t_2^{xy}| = 1.37 \to 2.98$) and nodeless $B_1$ $d$-wave JSTM signatures in electron-pocket-only monolayer FeSe/SrTiO$_3$, outside bulk two-pocket FeSCs.

**Comparison with the primary published theoretical benchmarks:**

| Prior Benchmark | Published Result & Limitation | Exact Model-Study Advance & Remaining Gap Here |
|---|---|---|
| **Lee et al. (*PRL* 2018, `1805.10280`)** | 1-band scale-free $\gamma=1.2$ ($\lambda(0)=\infty$) gives $2\Delta_{\max}/k_B T_c = 7.2$; leaves finite $T_K^{\rm sp}, T_K^{\rm orb}$ and multiband $s^\pm$ open. | **Theorem 1** maps the finite-cutoff causal crossover across six IR/UV spectral shapes, proving that while $2\Delta_{\rm edge}/(k_B T_c)$ is shape-dependent (crossing $6.0$ for `pw/16-alg` at $\lambda_0 \ge 5.68$), reaching $\ge 6.0$ in a 1-band causal $\gamma=1.2$ model always suppresses $\Delta C/(\gamma_{\rm FL} T_c) \le 1.36 < 1.426$. **Theorem 2 & Suite 3** map the exact multiband $s^\pm$ + sum-rule feedback gap-ratio surface and tricritical stability boundary $r_c(\beta,\omega_L)$. |
| **Wu, Abanov, Chubukov (*PRB* 2019, `1811.02087`)** | Exact 1-band scale-free $\gamma$-model ($0<\gamma<3$): diverges as $(3-\gamma)^{-1/3}$. | **Theorem 1** proves $0 < \gamma_{\rm eff}(\Omega) < 2$ strictly for any causal $\alpha^2 F(\nu) \ge 0$; **Theorem 2** proves the scale-free limit breaks down ($T_c \to \kappa\,\omega_L \to 0$) for any multiband $s^\pm$ system with $r_{\rm intra} > 0$. |
| **Dolgov et al. (`0810.1476`) & Ummarino (`1101.3473`, `2301.04557`)** | Multiband $s^\pm$ Eliashberg with Lorentzian boson fixed empirically at $\Omega_0 \approx 4.65\,k_B T_c$ and per-compound fitted $\lambda_{ij}$. | Replaces empirical $\Omega_0 \propto T_c$ with a causal Hund's-metal kernel ($\gamma=1.2, \omega_H=16\omega_L$) + sum-rule-conserving feedback, and tests coupled 4-pocket Miyake+YHK matrices ($U$ and $J$ rescaled per compound to $S=0.98$, per-compound fillings $n$, universal $c_{\rm th}=0.20$, and one global energy scale; Suite 5) alongside explicit parametric sensitivity grids (Suites 2–3). |
| **Kuroki et al. (`0904.2612`) & Kemper et al. (`1003.2777`)** | Bare 5-orbital RPA explains the low-$h_{\rm Pn}$ nodal-to-nodeless switch ($1.14 \to 1.38\,\text{\AA}$) and notes subtle LaFePO $s^\pm/d$ competition & 2D $d_{3z^2-r^2}$ sensitivity, but diverges for $h_{\rm Pn} > 1.38\,\text{\AA}$. | **Suite 4** audits Miyake+YHK OS-RPA across $h=1.14\text{--}1.77\,\text{\AA}$ under unscaled ($\alpha=1.0$, showing FeSe $S_0=1.107>1$ and FeTe $\lambda_s=0.034$), uniform ($\alpha=0.85$), and fixed-$S$ prescriptions, explicitly documents the stoichiometric LaFePO $n=6.00$ $d_{xy}$ state and its 2D $d_{3z^2-r^2}$ origin, and confirms the $7.8\times$ collapse of $\chi^0_{xy}(\pi,0)$ in FeTe. |
| **Kreisel et al. (`1611.02643`) & Yin–Haule–Kotliar (`1104.3454`)** | Kreisel et al. fit phenomenological $Z_\ell$ and tuned $U$ per material; YHK compute $Z_m(h_{\rm Pn})$ without computing pairing or $T_c$. | **Suites 4–5** combine Miyake's MLWF+cRPA Hamiltonians with YHK's $Z_m$ across all six families (+ BKFA $n=5.80$ & FeTe$_{0.55}$Se$_{0.45}$ VCA) to compute coupled 4-pocket $T_c(h_{\rm Pn})$ and gap ratios ($U, J$ rescaled per compound to $S=0.98$, per-compound fillings $n$, one global energy scale) — while candidly quantifying why the model yields a broad $30\text{--}38\,\text{K}$ plateau from LaFeAsO through FeTe rather than an intrinsic fixed-filling anion-height dome peaking at $1.360\,\text{\AA}$, along with remaining discrepancies (FeSe unscaled $S_0>1$, static-RPA $(1-S)^{-1}$ sensitivity at fixed $\alpha$, and missing SDW/nematic/DSDW/SOC physics). |
