# PC-004851 (PC-4851): Self-Consistent Multiscale Reconnection Across Collisional Fluid Global Scales and Collisionless Kinetic Local Scales in Solar Flares

> **Notice (Supersedes Previous README):** This updated `README.md` **supersedes the previous `PC-004851/README.md`** (including the earlier write-up at commit `11956da37a9a6b0f9cfa0b70982e48b7430ee38e`, which contained superseded statements regarding a continuous four-regime ideal-tearing law, `<1%` quadruple-point accuracy, `M_kin = 2–4` cascade steps, an apples-to-oranges comparison with `5–13` pure-MHD steps, and an unrevised Yin et al. 2024 Table 2 test). The authoritative complete write-up is [`SOLUTION.md`](SOLUTION.md), with full revision history in [`CHANGES.md`](CHANGES.md) and offline numerical verification in [`verify.py`](verify.py).

## Files in This Submission

- [`SOLUTION.md`](SOLUTION.md) — Complete analytical derivations, numerical verification summary, verbatim stdout of `verify.py`, verified sources, and literature comparison.
- [`verify.py`](verify.py) — Strictly offline Python 3 verification suite (stdlib + `numpy` + `scipy` only; no network calls; runs in ~57 s under `python3 -W error` with exit code 0).
- [`CHANGES.md`](CHANGES.md) — Detailed Round-2 changelog addressing all reviewer points on Physics Commons Issue `#11946`, including verbatim replacement text for the GitHub issue fields.
- [`README.md`](README.md) — This updated summary, aligned with `SOLUTION.md`.

## Summary of Results (Aligned with `SOLUTION.md`)

**Claim:** `partial result`

We develop a two-pillar analytical and numerical model coupling macroscopic collisional MHD dynamics ($\lambda_{\rm mfp} \ll L$, $S \sim 10^{13}\text{–}10^{15}$) to microscopic collisionless kinetic reconnection ($d_e, \rho_s, d_i \ll \lambda_{\rm mfp}$) and macroscale flare energetics across the coronal hierarchy $d_e, \rho_s, d_i \ll \lambda_{\rm mfp} \ll L$.

### Pillar I: Impulsive "Switch-On" Onset and Four-Regime Collisional-to-Collisionless Cascade

1. **Coronal Hierarchy Identities and Critical-Beta Dreicer Ordering:**
   Exact algebraic identities $S = (0.51\sqrt{\beta_e})^{-1}\sqrt{m_p/m_e}(L/d_i)^2\mathrm{Kn}$ and $P_{de}^2 = (0.51\nu_{ei}\tau_A)^{-1}$ (verified to $\le 4.6\times 10^{-16}$ across six coronal benchmarks) yield parameter-free critical electron-beta boundaries $\beta_{e,*}^{\rm D\text{-}\rho_s}(b_g) = 0.02380\sqrt{1+b_g^2}$, $\beta_{e,*}^{s\text{-}e}(b_g) = 1.089\times 10^{-3}(1+b_g^2)$, and $\beta_{e,*}^{\rm D\text{-}i} = 2.833\times 10^{-4}$. Cool pre-flare coronal loops ($1\text{–}2.3\text{ MK}$) satisfy $a_D/\rho_s \approx 7\text{–}97 \gg 1$ and trigger super-Dreicer runaway before $\rho_s$ or $d_e$; flare-heated sheets ($12\text{–}29\text{ MK}$) invert to $\rho_s > a_D > d_e$.

2. **Depressed Cubic, Exact 2D-to-1D Ideal-Tearing Reduction Theorem, and Smooth Parameter-Free Composite Law:**
   - The inner-layer depressed cubic $\bar{\gamma}^3 - C_k^2\hat{d}_e^2\bar{\gamma} - C_k^2/S_a = 0$ ($C_k = \frac{2}{\pi}\hat{\rho}_s(1-k^2)$) unites semi-collisional $\rho_s$ (Regime II, Harris prefactor $(2/\pi)^{2/3} = 0.74004$, error $0.73\%$) and collisionless $\rho_s+d_e$ (Regime III, prefactor $2/\pi = 0.63662$, error $0.91\%$, confirming the $p=1$ scaling $a/L \sim (d_e\rho_s/L^2)^{1/3}$ of Del Sarto, Pucci, Tenerani & Velli 2016, `arXiv:1511.00035`, Eq. (19) while supplying its exact prefactor $(2/\pi)^{1/3} = 0.86025$ and Harris peak wavenumber $k_m a \approx 0.8\,\hat{d}_e^{1/3}\hat{\rho}_s^{1/6}$).
   - At $\max_k[\gamma(k)\tau_A] = 1$, resistivity and electron inertia combine exactly into $S_{\rm eff} = S/(1 + P_{de}^2)$, proving the **Exact 2D-to-1D Ideal-Tearing Reduction Theorem** $a_{\rm IT}/L = (1+P_{de}^2)^{1/3}S^{-1/3}\Phi(P_{\rm sc}/\sqrt{1+P_{de}^2}; S_{\rm eff})$ (verified to spread $6.10\times 10^{-6}$ across $P_{de} \in [0, 5]$) and proving $c_{\rm IV} = c_{\rm I}^2 = (0.62349)^2 = 0.38874$ (analytically explaining Del Sarto et al. 2016's $\simeq 0.39$ inertial peak) and $c_{k,{\rm IV}} = c_{k,{\rm I}} c_{\rm I}^{1/2} = 1.0735$.
   - The four asymptotic power-law limits ($0.730\,S^{-1/3}$, $0.860\,P_{\rm sc}^{1/3}S^{-1/3}$, $0.860\,(P_{\rm sc}P_{de})^{1/3}S^{-1/3}$, $0.730\,P_{de}^{2/3}S^{-1/3}$) are **not** continuous across boundaries: their prefactors jump by $+17.9\%$ across I/II and III/IV and naive piecewise use errs by $9.8\%\text{–}30.4\%$ on boundaries and at the quadruple point $(P_{\rm sc}, P_{de}) = (1, 1)$ (where the 4th-order spectral eigenvalue solver gives $1.0408, 1.0473, 1.0488 \times S^{-1/3}$ at $S = 10^8, 10^{10}, 10^{12}$).
   - The **smooth, parameter-free composite ideal-tearing law**
     $$\frac{a_{\rm IT}}{L}(S, P_{\rm sc}, P_{de}) \approx S^{-1/3}\left[c_{\rm I}^4(1 + P_{de}^2)^2 + \frac{4}{\pi^2} P_{\rm sc}^2 (1 + P_{de}^2)\right]^{1/6}, \qquad c_{\rm I} = 0.62349,$$
     gives $1.0596\,S^{-1/3}$ at $(1, 1)$ ($+1.03\%\text{–}1.81\%$) and matches the 4th-order spectral ODE to **$\le 1.87\%$** across all 11 test points (all 4 corners, all 4 boundaries, and $(1, 1)$ at $S = 10^8, 10^{10}, 10^{12}$).

3. **Ohmic-Thinning Separation Law and Same-Stopping-Rule Cascade Comparison vs. Pure MHD:**
   - At ideal tearing, $(Q_{\rm ohm}/Q_{\rm adv})_{\rm IT} = 1.2516/(\beta_e S^{1/3})$ ($1.2529$ with $c_{\rm I} = 0.623$), separating laboratory/PIC Ohmic runaway (Stanier et al. 2019: $t_d = 2.636$ vs. $2.886\,\tau_A$) from pre-flare coronal thinning ($\theta_d = 1.083$) while predicting a $2.86\times$ thicker, $0.73\,\tau_A$ earlier Regime II disruption in an X8.2 flare core ($P_{\rm sc} = 3.92$).
   - Across all six Check-1 coronal benchmarks under the **same kinetic/super-Dreicer switch-on stopping criterion** $a_n \le \max(a_D, \rho_s, d_e)$ (comparing 4-regime collisional-kinetic vs. pure resistive MHD with $\rho_s = d_e = 0$ in `regime_IT_params`):
     - **Tenerani geometry:** Identical step counts `[2, 3, 3, 2, 2, 2]` (`2–3` steps) for both growth laws, **with a $4.46\times\text{–}3.78\times 10^3\times$ kinetic speed-up in summed secondary Alfvén collapse time** $\tau_{\rm casc}$ (`4.31e-7–5.21e-4 s` vs. `9.39e-4–3.09e-3 s` in pure MHD; $\tau_{\rm casc}/\tau_{A1} \le 1.14\times 10^{-4}$).
     - **Shibata geometry:** Equal or fewer steps in pure MHD `[3, 4, 3, 3, 3, 3]` (`3–4` steps) versus 4-regime kinetic `[3, 4, 5, 6, 5, 5]` (`3–6` steps); summed Alfvén times (`1.67e-2–6.14e-2 s`, $\tau_{\rm casc}/\tau_{A1} \le 9.36\times 10^{-3}$) show no speed-up when $n=1$ starts in Regime I ($\tau_{\rm MHD}/\tau_{\rm 4reg} = 0.77\times\text{–}1.00\times$, i.e. $\tau_{\rm 4reg} = 1.00\times\text{–}1.30\times\,\tau_{\rm MHD}$, with Da+26's $0.77\times$ arising from combining composite $\epsilon_{\rm IT}$ with the piecewise Regime-I $k_m a$ formula at $P_{{\rm sc},1} = 0.989$) and are $1.89\times\text{–}2.24\times$ faster only for the two flare-heated primary sheets already in Regime II.
     - Literature `5–13` pure-MHD step counts (Singh et al. 2019 at $S_1 = 10^{12}$; `[6]*6` Tenerani and `[10]*6` Shibata on our benchmarks) correspond to a **different stopping rule** ($S_n \le S_c = 10^4$, reaching sub-kinetic $a_{\rm fin} \sim 1.5\times 10^{-4}\text{–}6.7\times 10^{-3}\text{ cm} \ll d_e$) and are not contrasted against switch-on generation counts.

### Pillar II: Macro-to-Micro Energetics, Collisional–Fermi Partition, and $b_g^{\rm crit} = 1$

4. **Energy-Conserving Collisional–Fermi Transport, Kramers Barrier, and Yin et al. (2024) Table 3 Comparison:**
   - Coupling the Chandrasekhar–Spitzer energy-space Fokker–Planck operator with collisional energy conservation $\mathcal{Q}_{\rm coll}(T_{\rm th}) = 0$ yields the collision-independent invariant $\langle W \rangle = \frac{p}{p-1}\langle W \rangle_{\rm in} = \frac{\delta'-1}{\delta'-2}\langle W \rangle_{\rm in}$ and the two-term Kramers–Fermi barrier $\Delta U(\mathcal{C}_{\rm th}) = \frac{3}{5}\mathcal{C}_{\rm th}^{2/3} - K_0/\mathcal{C}_{\rm th}$ ($K_0 = 4.506073$).
   - **Yin, Drake & Swisdak (2024, `arXiv:2407.10933`, Table 3 [arXiv version]):** Evaluated directly with the paper's stated initial temperature $T_{0,e} = 0.0625\,m_i C_{A0}^2$ (Sec. 2), the Fermi-only invariant predicts `0.1659, 0.1213, 0.1075` ($\approx 0.166, 0.121, 0.108$) against Table 3's `0.202, 0.158, 0.135` $m_i C_{A0}^2$ (`17.9%–23.2%` low), because Yin et al. attribute electron thermal heating to a macroscale parallel electric field $E_\parallel$ omitted from our transport equation. Solving inversely for $T_{{\rm in},e}^{\rm fit}$ per run matches each energy by construction and is a **1-parameter effective-temperature fit** whose only test is the spread among the three fitted temperatures (`[0.0761, 0.0814, 0.0785]`, spread `6.71%`; single-parameter residuals `+3.34%, -3.36%, +0.25%`).
   - Single-scale macroscale Fermi acceleration at $n = 10^{10}\text{ cm}^{-3}$ encounters a high electron barrier $W_{{\rm crit},e} = 70\text{–}152\text{ keV}$ ($[61.4, 209.1]\text{ keV}$ sensitivity), quenching $E_{{\rm NT},e} < 1\%$, while protons ($W_{{\rm crit},p} = 0.0816\,W_{{\rm crit},e}$) remain weakly obstructed.

5. **Mesoscale Injection Ladder and Co-Moving Inverse-Cascade Bifurcation at $b_g^{\rm crit} = 1$:**
   Hierarchical sub-layers with $L_{\rm sub} \le L_{\rm CF} = L/\mathcal{C}_e(L)$ restore $E_{{\rm NT},e} = 17.2\%\text{–}21.2\%$ in an X8.2 flare core. Along self-similar inverse coalescence $r(\tau) = r_0 e^\tau$, transforming the 1+1D Fokker–Planck PDE to co-moving energy coordinates proves closed-parcel Maxwellian invariance and reduces collisional relaxation to $s_{\max}(b_g) = \mathcal{K}_0 \int_0^{\ln(r_{\max}/r_0)} e^{[1 - 3g(b_g)]\tau}\,d\tau$, which changes sign identically at $b_g^{\rm crit} = 1$ (saturating for $b_g < 1$ and preserving $>98\%$ of high-energy tail energy at $b_g \le 0.5$ across $r_{\max}/r_0 = 10^3$, while diverging as a power law for $b_g > 1$ to force bulk thermalization).

## Reproduce

```bash
python3 -W error verify.py
```

Uses Python 3 standard library, `numpy`, and `scipy` only (strictly offline; exits `0` in ~57 s with zero warnings). Also verified cleanly in isolated mode (`python3 -I -W error verify.py`). See [`SOLUTION.md`](SOLUTION.md) for the verbatim stdout and full reference list (22 verified arXiv sources).
