# PC-2064: Nonsymmorphic $P6_3/mmc$ Constraints on Bulk Odd-Parity $E_{2u}$ vs. Even-Parity $E_{1g}$ Superconductivity, Combined $(0001)$ Multi-Sheet Andreev Spectroscopy, Chiral Domain Walls, and Multi-Sheet Pauli Limiting in $\mathrm{UPt}_3$

> **Revision Round 2 (synchronized 100% with `SOLUTION.md`, `verify.py`, and `CHANGES.md`, addressing Issue #11692 Review Rounds 1 & 2).** Reproduce all numbers locally via `cd /tmp && python3 -I -W error <abs-path-to>/verify.py` (stdlib + `numpy` + `scipy` only, no network).

## Result

Within the nonsymmorphic $P6_3/mmc$ ($D_{6h}$, Wyckoff $2c$) two-sublattice Bogoliubov–de Gennes (BdG), weak-coupling Gor'kov, and 2D Ginzburg–Landau (GL) framework parameterized by published $\mathrm{UPt}_3$ tight-binding models (Yanase 2016, Yanase & Shiozaki 2017, Nomoto & Ikeda 2016) and experimental data through July 2026 (McMullan et al. 2008, Pfleiderer 2009, Sauls 1994, Stewart 2017, Kittaka et al. 2013, Avers et al. 2020, García-Campos et al. 2025/2026, Bisset et al. 2025), we establish five quantitative results—including three explicit negative/limiting results that withdraw earlier overclaims—that sharpen the unresolved multi-probe tension between bulk odd-parity $E_{2u}$ evidence and $(0001)$ STM spectroscopy favoring even-parity $E_{1g}$:

1. **$(0001)$ STM Andreev spectroscopy audit (Suites 2, 3A, 3B): narrowed single-sheet $K$-pocket caveat vs. negative combined $(\Gamma + A + K)$ multi-sheet result (and withdrawal of compatibility with the observed zero-bias peak):**
   - **Narrowed single-sheet counterexample (Suite 3A):** *The symmorphic single-band $(0001)$ exclusion of odd-parity $E_{2u}$ (`2512.15845`) does not automatically apply to the $K$-point Fermi pockets*—the subsidiary $K$-centered electron pockets of band 3 (`1607.02708`, `0803.1155`), **whose experimental existence is itself debated in quantum-oscillation measurements**, as explicitly noted in Yanase & Shiozaki (`1706.09614`) and McMullan et al. (`0803.1155`). In $P6_3/mmc$ $\mathrm{UPt}_3$, the $(0001)$ surface point group is $C_{3v}$ (where $E_{2u}\!\downarrow\!C_{3v} = E = E_{1g}\!\downarrow\!C_{3v}$), so at the $C_{3v}$-invariant $K, K'$ valleys both surface Rashba SOC and inter-sublattice hopping vanish identically ($|\mathbf{g}_R(\mathbf{K})| = 3.33\times 10^{-16}$, $|S(\mathbf{K})| = 4.44\times 10^{-16}$) while bulk Kane–Mele Ising SOC attains its zone maximum $|g_z(\mathbf{K})| = 3\sqrt{3}/2 = 2.598076$. For an **isolated** $K$-pocket, pure spin-triplet $\mathbf{d}\parallel\hat{c}$ $E_{2u}$ ($\hat{\Delta}_f$, $\Delta = 0.05$) retains an unsplit zero-bias peak at $\omega = 0.000$ on both Yanase & Shiozaki's exact published $K$-FS $(1,-1,0.4,0.2,-5.2)$ ($\rho(0)/\rho_N = 2.180$ at $\lambda_R = 0.5t$, weakened to $1.267$ below the coherence edge $1.453$ at $\lambda_R = 1.0t$) and stronger-SOC $K$-FSs ($\alpha = 0.6\text{–}1.2$: $\rho(0)/\rho_N = 3.326\text{–}4.808$ at $\lambda_R = 0.5t$; $1.807\text{–}2.727$ at $\lambda_R = 1.0t$; single-$k$ $N_z = 90$ $E_{\mathrm{ZBS}}/\Delta_{\mathrm{bulk}} = 0.0131\text{–}0.0349 \ll 0.10$), whereas pocket-depth-matched $\alpha = 0$ controls ($\mu = -4.6804, -2.0823$) collapse from $5.990/14.613$ to $1.078/0.311$ ($\lambda_R = 0.5t$) and $0.497/0.215$ ($\lambda_R = 1.0t$).
   - **Combined $(\Gamma + A + K)$ $(0001)$ multi-sheet spectrum (Suite 3B — explicit withdrawal of the claim that $E_{2u}$ is compatible with the observed zero-bias peak):** Explicitly adding the $\Gamma$, $A$, and $K$ sheets with Tersoff–Hamann vacuum tunneling weights ($T_K/T_\Gamma = 0.110$ at $z = 5\,\text{\AA}, \Phi = 4.5\,\text{eV}$; $0.062\text{–}0.185$ for $z = 4\text{–}6\,\text{\AA}, \Phi = 4.0\text{–}5.0\,\text{eV}$), tested across **five** weighting conventions—bulk-DOS $\times$ tunneling `DOS*T` ($f_K = 0.012$), normalized sheets `Norm*(1,1,0.11)` ($f_K = 0.052$), unattenuated Suite-5 weights `Suite5-w` ($f_K = 0.100$), raw tight-binding LDOS `RawTB*(1,1,0.11)` ($f_K = 0.037\text{–}0.385$), and exact $\mathbf{k}_\parallel$-resolved Tersoff–Hamann BZ integration ($f_K = 0.077\text{–}0.595$)—shows that **pure-triplet $E_{2u}$ ($\hat{\Delta}_f$) does *not* generically produce an unsplit zero-bias peak at strong Rashba coupling ($\lambda_R = 0.5\text{–}1.0t$)**:
     - With $\Gamma$ set `(1,4,1,2,10)`, $A$ set `(1,-4,1,2,12)`, code gap $D = 0.06$, and $\lambda_R = 1.0$, the combined spectrum has a **central dip at $\omega = 0$** (`loc0 = False`) and splits cleanly to **$\omega = 0.0275\text{–}0.0300$** ($\approx 0.50\,\Delta_{\max}$) for **both** $\alpha = 0.2$ ($\rho(0)/\rho_N = 0.8155\text{–}0.8923$, peak $1.6380\text{–}1.9040$ at $\omega = 0.0300$; $N_k = 36$: $0.8582\text{–}0.9214$, peak $1.6185\text{–}1.7932$ at $0.0300$) and $\alpha = 1.2$ ($\rho(0)/\rho_N = 0.8537\text{–}1.4068$, peak $1.6463\text{–}1.8128$ at $\omega = 0.0275\text{–}0.0300$; $N_k = 36$: $0.8778\text{–}1.0059$, peak $1.6288\text{–}1.7946$ at $0.0275\text{–}0.0300$) across all five weighting schemes, remaining split at $\omega = 0.0225\text{–}0.0275$ even after Gaussian experimental broadening ($\text{HWHM} = 0.006\text{–}0.010 \approx 0.10\text{–}0.17\,\Delta_{\max}$). At $\lambda_R = 0.5$, it splits to $\omega = 0.0150$ across all weighting schemes, and equal-amplitude hybrids $\hat{\Delta}_f + \hat{\Delta}_{ss}$ split even further ($\omega = 0.0200$ at $\lambda_R = 0.5$; $\omega = 0.0400$ at $\lambda_R = 1.0$).
     - With Yanase's published $\alpha = 0$ $\Gamma$ set `(1,4,1,0,16)`, $A$ set `(1,-4,1,2,12)`, $D = 0.06$, and $\lambda_R = 1.0$, the combined spectrum still dips at $\omega = 0$ (`loc0 = False`) and leaves only a **weak near-zero split peak at $\omega = 0.0050\text{–}0.0075$** ($\rho(0)/\rho_N = 1.0391\text{–}1.0707$, peak $1.4310\text{–}1.5718$ for $\alpha = 0.2$; $\rho(0)/\rho_N = 1.0580\text{–}1.2152$, peak $1.5901\text{–}1.6796$ for $\alpha = 1.2$ under `DOS*T`/`Norm`/`Suite5-w`, and $1.7352\text{–}1.7507 \to 1.9601\text{–}1.9703$ only under raw-TB/TH with $f_K = 0.385\text{–}0.595$). Crucially, this small absolute splitting occurs solely because the small $\Gamma_{\mathrm{pub}}$ pocket ($\langle |k_\parallel|a\rangle = 1.172$ vs. $2.891$ on $\Gamma_{\mathrm{mod}}$) has a $3.6\times$ smaller physical bulk gap $\Delta_{\max}(f_0) = 0.0160$ ($\omega = 0.0075 = 0.47\,\Delta_{\max}$); **matching the physical bulk gap $\Delta_{\max} = 0.06$ on every sheet splits $\Gamma_{\mathrm{pub}} + A + K$ to $\omega = 0.0200\text{–}0.0300$ as well** ($\rho(0) = 0.7574\text{–}0.8591$, peak $1.9304\text{–}2.2118$ for `DOS*T`/`Norm` and `K_02` raw; $\omega = 0.0125$ for `K_12` raw). Under fixed $D = 0.06$, Gaussian broadening $\text{HWHM} = 0.010$ (exceeding $60\%$ of $\Gamma_{\mathrm{pub}}$'s entire bulk gap) merges the $\pm 0.0075$ humps into only a weak central bump $\rho(0) = 1.2669\text{–}1.3640$ (vs. $1.7989$ in raw-TB `K_12`).
     - Preserving $\omega = 0$ as a local/global maximum for pure triplet $\hat{\Delta}_f$ ($D = 0.06$) requires a critical $K$-sheet tunneling fraction $f_K \ge 0.332\text{–}0.483$ at $\lambda_R = 0.5t$ and **$f_K \ge 0.543\text{–}0.947$ at $\lambda_R = 1.0t$** (or $f_K \ge 0.394\text{–}0.891$ merely for $\rho(0) > \rho(\omega_{\mathrm{split}})$)—far exceeding standard vacuum-tunneling shares ($f_K = 0.012\text{–}0.052$)—and only at weak surface Rashba coupling ($\lambda_R \le 0.25t$ on small-gap $\Gamma_{\mathrm{pub}} + A$) does the unsplit peak survive at low $f_K$. By contrast, even-parity $E_{1g}$ maintains a towering unsplit combined ZBCP at $\omega = 0.0000$ ($\rho(0)/\rho_N = 6.3474\text{–}12.9522$) across every parameter set, weighting scheme, and $\lambda_R \in [0.5, 1.0]$.
   - **Negative heavy-sheet staggered-singlet result (Suite 2, retained from Round 1):** Although $\hat{\Delta}_{ss} = \Delta_{ss}\sin(k_z)[\eta_1 r_x - \eta_2 r_y]\sigma_z(is_y)$ transforms identically to $\hat{\Delta}_f$ and $\hat{\Delta}_{fd}$ in bulk $E_{2u}$ (alignment error $1.35\times 10^{-15}$, pure pseudospin $\tilde{\mathbf{d}}\parallel\hat{c}$) and has exact chiral winding $W_- = -4$ ($W_+ = 0$) at $t'=0$, it fails on heavy sheets under realistic parameters: (i) the $W_-=-4$ multiplet splits into *two* positive surface levels at $(2.8,0.4), \lambda_R=1.0$ whose upper branch ($E/\Delta_{\mathrm{bulk}} = 0.1304$ at $\alpha=1.0, t'=0.1$; $0.3757$ at $\alpha=1.5, t'=0.4$) exceeds the $0.10\Delta$ HWHM resolution; (ii) full 2D-BZ LDOS collapses on $\Gamma$-FS `(1,4,1,2,10)` from $3.666/3.663$ ($\lambda_R=0$) to $1.475$ ($\lambda_R=0.5$) and $0.889$ ($\lambda_R=1.0$, split peak at $0.015\text{–}0.0175$, vs. $E_{1g}$'s $16.01\text{–}16.15$), and shows almost no peak on $A$-FS ($1.184 \to 1.167$ vs. $E_{1g}$'s $6.13\text{–}6.23$); and (iii) generic $f+\text{ss}$ mixing ($|\chi_{f,ss}|/\sqrt{\chi_{ff}\chi_{ss}} = 0.575\text{–}0.866$) explicitly breaks $\Gamma_-$ ($\|\{\Gamma_-,\tilde{H}_{\Delta_f}\}\| = 0.670$) and pushes all test-momentum levels to $E/\Delta_{\mathrm{bulk}} = 0.234\text{–}0.755$ even at $t'=0$.

2. **Microscopic multi-sheet GL gradient-coupling ($C_1$) dichotomy and sign-cancellation window (Suite 4):**
   - Computing $C_1 = (K_2+K_3)/(2K_1)$ across all seven tested Fermi surfaces—including Yanase's exact published $\alpha=0$ $\Gamma$-FS `(1,4,1,0,16)` ($E_{1g}: +1.008$, $E_{2u,f}: -0.031$, $E_{2u,fd}: -0.031$, $E_{1u}: +0.983$), $\Gamma$-FS $(\mu=10, \alpha=2)$ and $(\mu=16, \alpha=2)$, $A$-FS $(\mu=12, \alpha=2)$, and $K$-FS $(\alpha=0.2, 1.2)$—and cross-checking via full $4\times 4$ Matsubara Gor'kov theory (retaining inter-band terms) shows that $E_{1g}$ ($+0.761$ to $+1.008$; Gor'kov $+0.9173$) and chiral $E_{1u}$ ($+0.667$ to $+0.997$) are uniformly positive on every sheet. Within $E_{2u}$, heavy-sheet $\hat{\Delta}_f$ and $\hat{\Delta}_{fd}$ carry negative $C_1$ ($-0.177, -0.200$ on $\Gamma$-FS [$\mu=10$]; $-0.031, -0.031$ on published $\alpha=0$ $\Gamma$-FS; $-0.058, -0.116$ on $A$-FS; Gor'kov $-0.1960$), whereas $\hat{\Delta}_{ss}$ ($+0.768$ to $+0.998$; Gor'kov $+0.6939$) and $K$-FS $\hat{\Delta}_f$ ($+0.619$ at $\alpha=0.2$, $+0.751$ at $\alpha=1.2$) are positive. Thus pure bulk $\hat{\Delta}_{ss}$ is ruled out by the same $C_1\approx 1$ bulk constraints as $E_{1g}$, while a multi-sheet $E_{2u}$ condensate with positive-channel gradient weight $w_{\mathrm{pos}} \in [0.040, 0.265]$ (exact zero at $w_{\mathrm{pos}} = 0.140$) drives $|C_1^{\mathrm{tot}}| \to 0$.

3. **Self-consistent nonlinear 6-ODE GL+Maxwell chiral domain-wall bounds (`2512.03908`) and surface-screening-independent bulk $\mathbf{H}\parallel c$ tetracritical-point level repulsion (Suite 4):**
   - Solving the coupled 6-ODE nonlinear GL+Maxwell domain-wall BVP with exact $\kappa = \lambda/\xi_0 = (\lambda_p/\xi_{\mathrm{expt}})(1 + C_1)$ ($\beta_2/\beta_1 = 0.54$, $\xi_{\mathrm{expt}} = 11\,\text{nm}$, converged to $3.14\times 10^{-4}\,\mu\text{T}$ between $L = 1000\,\xi_0$ and $1400\,\xi_0$) yields a uniform $13.2\%\text{–}13.4\%$ nonlinear core-suppression reduction relative to the constant-$\rho(\theta)$ London formula of `2512.03908` and matches $\gamma_{\mathrm{expt}} = 5.0\times 10^{-6}\,\text{J m}^{-2}$ at $|C_1| \le 0.15$ ($\gamma_{\mathrm{wall}} = 5.02\text{–}5.53\times 10^{-6}\,\text{J m}^{-2}$, vs. $3.92\text{–}3.97\times 10^{-6}\,\text{J m}^{-2}$ at $C_1 = 0.95\text{–}1.00$). Under Approximation (i) of `2512.03908` ($z = 1.8\,\mu\text{m}$), $E_{1g}$ ($C_1 = 0.95\text{–}1.00$) predicts $\Delta B_{\mathrm{bulk}}(900\,\text{nm}) = 217.0\text{–}222.7\,\mu\text{T}$ and $\Delta B_{\mathrm{SQUID}} = 6.95\text{–}7.13\,\mu\text{T}$ ($900\,\text{nm}$) / $7.75\text{–}7.95\,\mu\text{T}$ ($750\,\text{nm}$)—$4.6\text{–}5.3\times$ above the $\pm 1.5\,\mu\text{T}$ null resolution (constraining $-0.093 \le C_1^{\mathrm{tot}} \le +0.115$, subject to the surface-screening caveat of `2512.03908`).
   - Independently of surface screening, exact diagonalization of the bulk $\mathbf{H}\parallel c$ Landau-level GL secular equation—independently verified in real $(\eta_1,\eta_2)$ and chiral $(\psi_+,\psi_-)$ bases to $\le 3.6\times 10^{-15}$ and converged between $N_{\mathrm{LL}} = 30$ and $50$ to $< 10^{-12}$—yields an unavoidable avoided crossing of $\Delta T_{\mathrm{rep}}/\Delta T_c = 0.5626\text{–}0.5778$ ($28.13\text{–}28.89\,\text{mK}$ for $\Delta T_c = 50\,\text{mK}$; $25.72\text{–}39.65\,\text{mK}$ across $\epsilon_g \in [0.15, 0.40]$) for $E_{1g}$ ($C_1 = 0.95\text{–}1.00$), exceeding the $\approx 13\,\text{mK}$ experimental resolution near the tetracritical point (Sauls `1812.09984`) by more than $2\times$, versus $\le 1.39\text{–}2.07\,\text{mK}$ for $|C_1^{\mathrm{tot}}| \le 0.10$.

4. **Node-protection anti-correlation in multi-sheet Pauli limiting (`2301.11458`, `1212.3038`, Suite 5):**
   - Although anomalous pseudospin suppresses $\tilde{g}_\perp(\mathbf{k}) = \mu_\perp |\sin\theta(\mathbf{k})| \propto |\cos(k_z/2)|$ on the $k_z = \pi/c$ zone face, the $E_{1g}$ horizontal line node $\Delta_{E_{1g}} \propto \sin(k_z)$ vanishes on the exact same plane, driving the gap-weighted average on the $A$-FS *up* from $\langle\sin^2\theta\rangle_{\mathrm{FS}} = 0.8060$ to $\langle\sin^2\theta\rangle_{E_{1g}} = 0.9512$. With $\chi_\perp/\chi_\parallel = (\mu_\perp/\mu_\parallel)^2 = 2.0$, multi-sheet spin-singlet $E_{1g}$ gives $H_P^\parallel/H_P^\perp = 1.286\text{–}1.379$ (strong-SOC $K$ + $\mu=10$ $\Gamma$) and $1.362\text{–}1.379$ (Yanase published $\alpha=0.2$ $K$ + published $\alpha=0$ $\Gamma$, where $\Gamma_{\mathrm{pub}}$ gives $1.414$ and $K_{0.2}$ gives $1.016$)—opposite to $H_{c2}^\parallel(0)/H_{c2}^\perp(0) \approx 2.1/2.8 = 0.75$. By contrast, all three $k_z$-odd $E_{2u}$ channels project strictly to band pseudospin triplet $\tilde{\mathbf{d}}\parallel\hat{c}$ ($|\tilde{d}_0, \tilde{d}_x, \tilde{d}_y| < 10^{-14}$), giving zero in-plane paramagnetic pair breaking within the pure $\tilde{\mathbf{d}}\parallel\hat{c}$ manifold and selective $\mathbf{H}\parallel c$ Pauli limiting on every sheet.

5. **Apples-to-apples $(0001)$ STM Zeeman audit (Suite 6):**
   - Comparing `f0`, `ss`, and `e1g` on identical Fermi-sheet parameters ($\lambda_R = 0.5t$, $h_z = 0.015$, $h_x = \sqrt{2}\,h_z$, $\Delta = 0.06$, $\Delta\omega = 0.003$) demonstrates that qualitative Zeeman-splitting anisotropy ($\mathbf{H}\parallel c$ vs. $\mathbf{H}\perp c$) tracks the Fermi-sheet Ising ratio $\tilde{g}_\perp/\mu_\perp = |\sin\theta(\mathbf{k})|$ rather than bulk parity alone on a fixed sheet: on the same strong-SOC $K$-FS ($\alpha = 1.2$, $N_k = 16, 24$), $E_{1g}$ *also* splits to $\omega = 0.015$ for $\mathbf{H}\parallel c$ and stays within $\omega \le 0.003$ of zero for $\mathbf{H}\perp c$ (while its $\mathbf{H}\perp c$ peak height drops by $\sim 47\%$ vs. $<0.1\%$ for $E_{2u}$), whereas $E_{1g}$ splits strongly under $\mathbf{H}\perp c$ on weakly Ising-locked sheets ($\omega = 0.012$ on published $\alpha=0.2$ $K$-FS; $\omega = 0.021$ on heavy $\Gamma$/$A$ sheets). Thus $(0001)$ in-plane Zeeman spectroscopy probes Fermi-sheet origin / Ising locking, while $(0001)$ $\mathbf{K}-\mathbf{K}'$ QPI and $(100)/(010)$ Möbius/Weyl-arc spectroscopy (`1706.09614`) serve as genuine discriminants.

**Scope of what is established vs. what remains open:** Within the nonsymmorphic $P6_3/mmc$ two-sublattice BdG, weak-coupling Gor'kov, and single-irrep 2D GL models, we establish two sharply contrasting quantitative constraints: (i) bulk constraints (tetracritical-point level repulsion, nonlinear chiral domain-wall fields under Approximation (i), and multi-sheet Pauli-limit node anti-correlation) strongly disfavor single-irrep spin-singlet $E_{1g}$ and pure staggered-singlet $\hat{\Delta}_{ss}$, favoring multi-sheet odd-parity $E_{2u}$ with $|C_1^{\mathrm{tot}}| \lesssim 0.1$; yet (ii) on the $(0001)$ STM surface, **neither** heavy-sheet $\hat{\Delta}_{ss}$ **nor** a standard Tersoff–Hamann-weighted $\Gamma + A + K$ sum of pure-triplet $E_{2u}$ at strong Rashba coupling ($\lambda_R = 0.5\text{–}1.0t$) reproduces an unsplit zero-bias peak—limiting the $K$-pocket result strictly to the statement that the single-band exclusion does not automatically apply to the debated $K$-point pockets. Reconciling bulk $E_{2u}$ with the $(0001)$ zero-bias peak of `2512.15845` therefore remains genuinely open, requiring either anomalous orbital-selective tunneling ($f_K \gtrsim 0.4\text{–}0.9$, contingent on the debated $K$-pockets existing with strong Ising SOC), weaker surface Rashba splitting ($\lambda_R \lesssim 0.25t$ on small-gap $\Gamma$/$A$ sheets), surface suppression of heavy-sheet pairing / surface $C_{3v}$ singlet admixture, or correlated non-Andreev surface physics.

## Claim

partial result

## Which open part

This contribution addresses three core open components of the post-2025 PC-2064 dispute:
1. **Quantitatively auditing all nonsymmorphic $P6_3/mmc$ $(0001)$ Andreev bound-state mechanisms for odd-parity $E_{2u}$ against December 2025 STM spectroscopy (`2512.15845`):** Showing that (a) heavy-sheet staggered-singlet $\hat{\Delta}_{ss}$ fails under realistic $t'$, $\lambda_R$, and $f+\text{ss}$ mixing; (b) for an isolated $K$-point pocket (band 3 subsidiary pockets, whose experimental existence is debated per `1706.09614` and `0803.1155`), the single-band symmorphic exclusion does not automatically apply; and (c) in the **combined $(\Gamma + A + K)$ multi-sheet $(0001)$ spectrum** with Tersoff–Hamann tunneling weights, pure-triplet $E_{2u}$ still splits to $\omega \approx 0.0275\text{–}0.0300$ on $\Gamma_{\mathrm{mod}}$ (and on gap-matched $\Gamma_{\mathrm{pub}}$) at $\lambda_R = 1.0t$—or leaves only a weak near-zero split feature at $\omega = 0.0050\text{–}0.0075$ on unscaled $\Gamma_{\mathrm{pub}}$—quantifying the exact parameter, gap-scale, broadening, and critical $K$-weight ($f_K^{\mathrm{crit}}$) thresholds required for an unsplit central peak.
2. **Testing a single multicomponent bulk order parameter ($E_{2u}$ vs. $E_{1g}$ vs. $E_{1u}$) across the A, B, and C phases** on nonsymmorphic $P6_3/mmc$ Fermi surfaces ($\Gamma$-, $A$-, and $K$-FSs), incorporating anomalous pseudospin (`2301.11458`), triplet paramagnetic limits (`2407.12698`), self-consistent nonlinear chiral domain-wall constraints (`2512.03908`), and exact bulk $\mathbf{H}\parallel c$ tetracritical-point level repulsion (`1812.09984`).
3. **Clarifying what $(0001)$ STM Zeeman spectroscopy can and cannot discriminate** via apples-to-apples comparisons on identical Fermi sheets.

**Explicitly still open:** (i) Reconciling the observed unsplit $(0001)$ zero-bias peak of `2512.15845` with bulk $E_{2u}$ constraints (whether via orbital-selective tunneling, reduced surface Rashba coupling, surface-induced $C_{3v}$ singlet admixture / differential surface gap suppression, or correlated normal-state band-edge physics near $E_F$); (ii) direct experimental confirmation of whether the $K$-point pockets (`K-3`) exist (`0803.1155`, `1706.09614`) and which sheet generates the $(0001)$ ZBCP via $\mathbf{K}-\mathbf{K}'$ QPI and $\mathbf{H}\perp c$ vs. $\mathbf{H}\parallel c$ Zeeman spectroscopy; (iii) $(100)/(010)$ side-face tunneling spectroscopy of glide-protected Möbius Dirac cones and double ($\mathcal{C}=\pm 2$) vs. single ($\mathcal{C}=\pm 1$) Weyl arcs; (iv) experimental determination of the surface-screening factor $S_{\mathrm{surf}}$ for chiral domain-wall currents in `2512.03908`; and (v) strongly correlated $5f$ calculations of multi-band pairing weights, surface Rashba magnitude, and the absence of A/C transitions in $(0001)$ STM.

## Derivation

### 1. Nonsymmorphic $P6_3/mmc$ Two-Sublattice Model and Exact Space-Group Symmetry

Hexagonal close-packed $\mathrm{UPt}_3$ crystallizes in nonsymmorphic space group $P6_3/mmc$ (No. 194, point group $D_{6h}$) with lattice constants $a = 5.764\,\text{\AA}$ and $c = 4.899\,\text{\AA}$ (`1607.02708`; $c = 4.992\,\text{\AA}$ in `2512.15845`) and two inversion-related U atoms per primitive unit cell occupying Wyckoff $2c$ sites at
$$\mathbf{r}_1 = \left(0, -\frac{a}{\sqrt{3}}, -\frac{c}{4}\right), \qquad \mathbf{r}_2 = -\mathbf{r}_1 = \left(0, +\frac{a}{\sqrt{3}}, +\frac{c}{4}\right)$$
relative to the Wyckoff $2a$ inversion center. In dimensionless lattice units $a = c = 1$, the intra-sublattice nearest-neighbor vectors are $\mathbf{e}_1 = (1,0)$, $\mathbf{e}_{2,3} = (-\frac{1}{2}, \pm\frac{\sqrt{3}}{2})$, and the in-plane projections of the three inter-sublattice nearest-neighbor vectors $\mathbf{r}_2 + \mathbf{R} - \mathbf{r}_1$ ($\Delta z = +\frac{1}{2}$) are $\mathbf{r}_{\perp,1} = (\frac{1}{2}, \frac{1}{2\sqrt{3}})$, $\mathbf{r}_{\perp,2} = (-\frac{1}{2}, \frac{1}{2\sqrt{3}})$, $\mathbf{r}_{\perp,3} = (0, -\frac{1}{\sqrt{3}})$.

Following Yanase (`1606.08563`) and Yanase & Shiozaki (`1706.09614`), the minimal $4\times 4$ normal-state Hamiltonian in sublattice ($\sigma$) $\otimes$ spin ($s$) space (periodic Bloch basis for slab calculations, gauge-equivalent to the canonical sublattice-position basis via $V(\mathbf{k}) = \operatorname{diag}(e^{i\mathbf{k}\cdot\mathbf{r}_1}, e^{i\mathbf{k}\cdot\mathbf{r}_2})$) is
$$H_0(\mathbf{k}) = \xi(\mathbf{k})\,\sigma_0 s_0 + \alpha g_z(\mathbf{k}_\parallel)\,\sigma_z s_z + \left[a(\mathbf{k})\,\sigma_+ + a^*(\mathbf{k})\,\sigma_-\right] s_0,$$
where
$$\xi(\mathbf{k}) = 2t\sum_{j=1}^3 \cos(\mathbf{k}_\parallel\cdot\mathbf{e}_j) + 2t_z\cos(k_z) - \mu, \qquad g_z(\mathbf{k}_\parallel) = \sum_{j=1}^3 \sin(\mathbf{k}_\parallel\cdot\mathbf{e}_j),$$
and $a(\mathbf{k}) = t'(1+e^{-ik_z})S(\mathbf{k}_\parallel)$ in the periodic basis ($a_{\mathrm{can}}(\mathbf{k}) = 2t'\cos(k_z/2)S(\mathbf{k}_\parallel)$ in the canonical basis), with $S(\mathbf{k}_\parallel) = \sum_{j=1}^3 e^{i\mathbf{k}_\parallel\cdot\mathbf{r}_{\perp,j}}$. The sublattice-staggered Kane–Mele (Ising) SOC $\alpha g_z(\mathbf{k}_\parallel)\sigma_z s_z$ is symmetry-allowed in the centrosymmetric bulk because each Wyckoff $2c$ U site has non-centrosymmetric local site symmetry $D_{3h}$, while global inversion $I = \sigma_x s_0$ swaps sublattices 1 and 2 and flips both $\sigma_z \to -\sigma_z$ and $g_z(-\mathbf{k}_\parallel) = -g_z(\mathbf{k}_\parallel)$.

In Yanase (`1606.08563`) and Yanase & Shiozaki (`1706.09614`), the published representative parameter sets are $(t, t_z, t', \alpha, \mu) = (1, -4, 1, 2, 12)$ for the paired $A$-FSs (bands 1 and 2, "starfish" and "octopus"), $(1, 4, 1, 0, 16)$ for a $\Gamma$-FS (`G_pub`), and $(1, -1, 0.4, 0.2, -5.2)$ for the $K$-FSs (`K_02`). Throughout our verification we explicitly test **both** these exact published parameter sets **and** modified larger-pocket / stronger-SOC sets—specifically $\Gamma$-FS `G_mod` $(1, 4, 1, 2, 10)$ (also $\mu=16, \alpha=2$) and $K$-FS `K_12` $(1, -1, 0.4, 1.2, -5.2)$ (and $\alpha = 0.6$)—reporting the exact dependence on every choice.

Every space-group operation $g = \{R|\boldsymbol{\tau}\} \in P6_3/mmc$ either preserves Wyckoff $2c$ sublattices ($P_{\mathrm{sub}} = \sigma_0$: the $D_{3h}$ subgroup $E, 2C_3, 3C_2', 2S_3, \sigma_h, 3\sigma_d$) or swaps them ($P_{\mathrm{sub}} = \sigma_x$: $\{2C_6|\frac{\hat{c}}{2}\}, \{C_2|\frac{\hat{c}}{2}\}, 3C_2'', I, 2S_6, \{3\sigma_v|\frac{\hat{c}}{2}\}$). Hence $\sigma_z \in B_{2u}$ of $D_{6h}$, and since $B_{2u} \otimes E_{1g} = E_{2u}$, multiplying an intra-sublattice spin-singlet $E_{1g}$ form factor by $\sigma_z$ yields a bulk odd-parity $E_{2u}$ pairing matrix:
$$\hat{\Delta}_{ss}(\mathbf{k}) = \Delta_{ss}\sin(k_z)\left[\eta_1 r_x(\mathbf{k}_\parallel) - \eta_2 r_y(\mathbf{k}_\parallel)\right]\sigma_z (i s_y), \qquad r_\mu(\mathbf{k}_\parallel) = \sum_{j=1}^3 e_{j,\mu}\sin(\mathbf{k}_\parallel\cdot\mathbf{e}_j).$$
Suite 1 confirms closure to $\le 5.13\times 10^{-16}$ across all 12 $D_{6h}$ conjugacy classes and exact $2\times 2$ partner-matrix identity between $\hat{\Delta}_f$, $\hat{\Delta}_{ss}$, and Yanase's inter-sublattice $\hat{\Delta}_{fd}$ ($\|D^{E_{2u}_f} - D^{E_{2u}_{ss}}\|_{\max} = 1.35\times 10^{-15}$, $\|D^{E_{2u}_f} - D^{E_{2u}_{fd}}\|_{\max} = 1.38\times 10^{-15}$).

**Surface symmetry reduction:** At a cleaved $(0001)$ surface terminating on sublattice 1 at $z = 0$, every operation in $D_{6h}\setminus D_{3h}$ swaps sublattices and shifts $z \to z + c/2$, while the vacuum breaks $\sigma_h, C_2', S_3$. The remaining surface point group is $C_{3v} = \{E, 2C_3, 3\sigma_d\}$ (not $C_{6v}$ as in Bisset et al.'s symmorphic model), where $\chi^{E_{2u}}|_{C_{3v}} = (2,-1,0) = \chi^{E_{1g}}|_{C_{3v}}$.

**Bulk Kramers band-basis projection:** The normal-state eigenvalues are $E_\pm(\mathbf{k}) = \xi(\mathbf{k}) \pm h(\mathbf{k})$ with $h(\mathbf{k}) = \sqrt{\alpha^2 g_z^2 + |a|^2}$, each doubly degenerate under $PT = (\sigma_x \otimes i s_y)\mathcal{K}$. Defining $\cos\theta(\mathbf{k}) = \alpha g_z(\mathbf{k}_\parallel)/h(\mathbf{k})$ and $\sin\theta(\mathbf{k}) = |a(\mathbf{k})|/h(\mathbf{k})$, projecting onto the Kramers pseudospin doublet yields pure pseudospin triplet $\tilde{\mathbf{d}}\parallel\hat{c}$ ($|\tilde{d}_0, \tilde{d}_x, \tilde{d}_y| < 10^{-14}$) for all three $k_z$-odd $E_{2u}$ channels ($\tilde{d}_z^{(+)}/\tilde{d}_z^{(-)} = +1$ for $\hat{\Delta}_f$, $-1$ with intra-band weight $|\cos\theta|$ for $\hat{\Delta}_{ss}$, and $-1$ for $\hat{\Delta}_{fd}$), versus pure pseudospin singlet $\tilde{d}_0$ ($\tilde{d}_0^{(+)}/\tilde{d}_0^{(-)} = +1$) for $E_{1g}$.

---

### 2. Audit of Staggered Spin-Singlet $E_{2u}$ ($\hat{\Delta}_{ss}$): Idealized $t'=0$ Chiral Protection vs. Quantitative Breakdown on Heavy Sheets

Consider the $(0001)$ semi-infinite slab Hamiltonian at fixed $\mathbf{k}_\parallel$ with multi-layer surface Rashba SOC $H_R(z) = \lambda_R(z)(g_{Ry} s_x - g_{Rx} s_y)$ ($\lambda_R(z_m) = \lambda_R e^{-z_m/\ell_R}$ on sublattice 1 at $z=n$ and sublattice 2 at $z=n+\frac{1}{2}$). Gauge-rotating out the phase of chiral $\hat{\Delta}_{ss}$ via $U_\varphi = e^{i\frac{\varphi}{2}\tau_z}$ and introducing the Hermitian unitary chiral operators
$$\Gamma_+ = \tau_x \otimes \sigma_0 \otimes s_y, \qquad \Gamma_- = \tau_x \otimes \sigma_z \otimes s_y,$$
Suite 2 verifies to $0.00\times 10^0$ that:
1. $\Gamma_+$ anticommutes with every term in the $\hat{\Delta}_{ss}$ BdG Hamiltonian, but opposite pairing signs on the two sublattices force $W_+(\mathbf{k}_\parallel) = W^{(1)} + W^{(2)} = (+2) + (-2) = 0$ (consistent with Kobayashi, Tanaka & Sato `1510.01411`, Appendix A).
2. $\Gamma_-$ anticommutes with $H_\xi$, $H_{\mathrm{KM}} = \alpha g_z \tau_0\sigma_z s_z$, arbitrary multi-layer $H_R(z)$, and $\tilde{H}_{\Delta_{ss}}$, while **commuting** with inter-sublattice hopping $H_{\mathrm{inter}}$ ($[\Gamma_-, H_{\mathrm{inter}}] = 0$). At $t' = 0$, $\Gamma_-$ is exact and protects $W_-(\mathbf{k}_\parallel) = -4.00000000$ ($N_{kz} = 400, 800$), implying **two** pairs of surface zero modes ($\pm E_1, \pm E_2$) at the top surface. At $\lambda_R = 0$ and very small $t' = 0.02$, first-order degenerate perturbation theory matches $N_z = 100$ slab diagonalization to $0.22\%\text{–}0.37\%$.

**Why staggered-singlet protection fails on heavy sheets (explicit negative result):**
1. **Unresolved upper subgap level at generic $\mathbf{k}_\parallel$:** At $\mathbf{k}_\parallel = (2.8, 0.4)$ with $\lambda_R = 1.0t, \ell_R = 1.0c$, the $W_- = -4$ multiplet yields *two* positive surface levels: $E/\Delta_{\mathrm{bulk}} = [0.02794, 0.13041]$ for $(\alpha = 1.0, t' = 0.1)$ and $[0.07561, 0.37571]$ for $(\alpha = 1.5, t' = 0.4)$. In both cases the upper level exceeds Bisset et al.'s experimental HWHM resolution $\frac{1}{2}\sqrt{(3.5 k_B T)^2 + (2.5 e V_{\mathrm{mod}})^2} \approx 13.9\,\mu\text{eV} \approx 0.10\Delta$ ($T = 40\,\text{mK}, V_{\mathrm{mod}} = 10\,\mu\text{V}, \Delta = 140\,\mu\text{eV}$).
2. **Collapse of the 2D-BZ-integrated ZBCP on heavy $\Gamma$ and $A$ sheets:** On `G_mod` $(1, 4, 1, 2, 10)$ ($D = 0.06, \eta = 0.004$), pure $\hat{\Delta}_{ss}$ falls from $\rho(0)/\rho_N = 3.666$ ($N_k = 24$) / $3.663$ ($N_k = 36$) at $\lambda_R = 0$ to $1.475$ (split peak at $\omega = 0.0075$) at $\lambda_R = 0.5t$, and to $\rho(0)/\rho_N = 0.889$ ($N_k = 24, 36$) at $\lambda_R = 1.0t$ with the peak split to $\omega = 0.0175$ ($\omega = 0.015$ on $\Delta\omega = 0.005$ grid), whereas $E_{1g}$ stays pinned at $\omega = 0.000$ with $\rho(0)/\rho_N = 16.145 \to 16.019$ ($N_k = 24$) / $16.136 \to 16.010$ ($N_k = 36$). On Yanase's $A$-FS `(1, -4, 1, 2, 12)`, pure $\hat{\Delta}_{ss}$ exhibits almost no peak even at $\lambda_R = 0$ ($\rho(0)/\rho_N = 1.184 \to 1.164 \to 1.167$ for $\lambda_R = 0, 0.5, 1.0$, vs. $E_{1g}$'s $6.129 \to 6.229$).
3. **Destruction of $\Gamma_-$ by generic $f + \text{ss}$ hybridization:** Bulk Gor'kov overlap $|\chi_{f,ss}|/\sqrt{\chi_{ff}\chi_{ss}} = 0.575\text{–}0.866$ generically mixes $\hat{\Delta}_f$ and $\hat{\Delta}_{ss}$, but $\hat{\Delta}_f$ explicitly breaks $\Gamma_-$ ($\|\{\Gamma_-, \tilde{H}_{\Delta_f}\}\| = 0.670$), pushing equal-amplitude hybrids at $(2.8, 0.4), \lambda_R = 1.0t$ to $E/\Delta_{\mathrm{bulk}} = 0.234\text{–}0.755$ even at $t' = 0$. Moreover, Suite 4 shows pure bulk $\hat{\Delta}_{ss}$ has $C_1 = +0.768\text{–}0.998$, ruled out alongside $E_{1g}$.

---

### 3. Isolated $K$-Valley Protection vs. Combined $(\Gamma + A + K)$ $(0001)$ Multi-Sheet Spectrum Audit

#### 3A. Isolated $K$-Point Pockets: Symmetry Protection and Experimental Existence Debate

In fully itinerant first-principles band calculations of $\mathrm{UPt}_3$ (`1607.02708` Fig. 1(c); McMullan et al. `0803.1155` Table 1 & Sec. 2), **band 3** ("oyster & urchins") comprises a large $\Gamma$-centered electron sheet together with two subsidiary electron pockets per primitive BZ centered at $K$ and $K'$ (orbit `K-3`, $j_z = \pm 1/2$, $m_{\mathrm{band}}/m_e = 3.5$; bands 4 and 5 are instead smaller $\Gamma$-centered electron pockets, "mussel" and "pearl"). **Critically, the experimental existence of these $K$-point pockets is unresolved and debated:**
- Yanase & Shiozaki (`1706.09614`, Sec. IIA and Sec. VI) explicitly caution twice that *"the existence of $K$-FSs is experimentally under debates"* (citing McMullan et al. `0803.1155`), and Yanase (`1606.08563`) notes that their small DOS implies a minor bulk role.
- Directly inspecting McMullan et al. (`0803.1155`, Sec. 4) clarifies the exact dHvA ambiguity: (i) their newly detected very weak $\kappa$ branch ($m^*/m_e = 70 \pm 10$ near $c$) *could* match `K-3`, but enlarging the band-3 $\Gamma$ sheet to match the dominant $\omega$ branch risks merging the electron-like $K$ pockets into the $\Gamma$ sheet unless the dispersion is distorted; (ii) $\kappa$ can alternatively be assigned as the angular continuation of the $\epsilon$ ($\Gamma$-4) orbit, in which case *"the $K$-centred orbits of band 3 either do not exist, or their oscillations are even weaker than these signals"*; and (iii) in Zwicknagl et al.'s partially localized dual model, the subsidiary ellipsoids reside at $H$ rather than $K$.

If $K$-point pockets do exist, expanding around the $C_{3v}$-invariant valley $\mathbf{K} = (\frac{4\pi}{3}, 0)$ gives
$$g_z(\mathbf{K}+\mathbf{q}) = -\frac{3\sqrt{3}}{2} + \frac{3\sqrt{3}}{8}q^2 + \mathcal{O}(q^3), \qquad |\mathbf{g}_R(\mathbf{K}+\mathbf{q})| = \frac{3}{4}q + \mathcal{O}(q^2), \qquad |S(\mathbf{K}+\mathbf{q})| = \frac{\sqrt{3}}{2}q + \mathcal{O}(q^2).$$
At $\mathbf{K}$, surface Rashba SOC and inter-sublattice hopping vanish identically ($|\mathbf{g}_R(\mathbf{K})| = 3.33\times 10^{-16}$, $|S(\mathbf{K})| = 4.44\times 10^{-16}$) while bulk Kane–Mele Ising SOC reaches its zone maximum $|g_z(\mathbf{K})| = 3\sqrt{3}/2 = 2.598076$. Because the in-plane Rashba field anticommutes with $\alpha g_z(\mathbf{K})\sigma_z s_z$, Rashba spin canting is doubly suppressed by $q_F$ and $2\alpha|g_z(\mathbf{K})| \approx 5.20\alpha$, and only the lower Kramers band crosses $E_F$ (`DOS(+/-) = (0.000, 1.000)`). Suite 3A confirms for an **isolated** $K$-FS ($\Delta = 0.05$, $\ell_R = 1.0c$, 4 surface unit cells):
- **Symmorphic control** (Bisset et al. `2512.15845`, $t=t_z=1, \mu=0.3$): $\lambda_R = 0.5t$ collapses pure triplet $\hat{\Delta}_f$ from $\rho(0)/\rho_N = 12.505$ to $0.123$, while keeping $E_{1g}$ at $13.322$.
- **Yanase & Shiozaki (`1706.09614`) published $K$-FS** $(1, -1, 0.4, 0.2, -5.2)$: pure triplet $\hat{\Delta}_f$ keeps $\rho(0)/\rho_N = 3.026$ ($\lambda_R = 0$) and $2.180$ ($\lambda_R = 0.5t$, exceeding $E_{1g}$'s $1.919$), weakened to $1.267$ (below coherence edge $1.453$) at $\lambda_R = 1.0t$.
- **Stronger Ising SOC ($\alpha = 0.6\text{–}1.2$, $\mu = -5.2$):** Pure triplet $\hat{\Delta}_f$ retains an unsplit isolated ZBCP at both $\lambda_R = 0.5t$ ($\rho(0)/\rho_N = 3.326$ at $\alpha=0.6$; $4.788$ [$N_k=20$] / $4.808$ [$N_k=24$] at $\alpha=1.2$) and $\lambda_R = 1.0t$ ($1.807$ at $\alpha=0.6$; $2.727$ at $\alpha=1.2$), as do equal-amplitude hybrids $\hat{\Delta}_f \pm \hat{\Delta}_{ss}$ ($3.592\text{–}5.484$ at $\lambda_R = 0.5t$; $2.215\text{–}2.979$ at $\lambda_R = 1.0t$) and the real C-phase ($\eta_2 = 0$: $3.870$), with single-$k$ $N_z = 90$ slab levels $E_{\mathrm{ZBS}}/\Delta_{\mathrm{bulk}} = 0.0131\text{–}0.0349 \ll 0.10$.
- **Pocket-depth-matched $\alpha = 0$ controls** ($\mu_{\mathrm{ctrl}}(\alpha) = -5.2 + \alpha|g_z(\mathbf{K})| = -4.6804, -2.0823$): host strong ZBCPs at $\lambda_R = 0$ ($5.990$ and $14.613$) and robust $E_{1g}$ at $\lambda_R = 0.5t$ ($3.059$ and $8.677$), yet **collapse completely** for pure triplet $\hat{\Delta}_f$ at $\lambda_R = 0.5t\text{–}1.0t$ ($5.990 \to 1.078 \to 0.497$; $14.613 \to 0.311 \to 0.215$).

Thus, the symmorphic single-band exclusion of $E_{2u}$ does not automatically apply to an isolated $K$-point pocket with $\alpha > 0$.

#### 3B. Combined $(\Gamma + A + K)$ $(0001)$ Multi-Sheet Tunneling Spectrum Audit

In a real $(0001)$ STM experiment, the tunneling conductance sums contributions from **all** Fermi sheets ($\Gamma$, $A$, and—if they exist—$K$). Both the $\Gamma$-FS and the $A$-FS project onto $\bar{\Gamma} = (0,0)$ of the $(0001)$ surface BZ ($T_\Gamma \approx T_A \approx 1$), whereas $K = (\frac{4\pi}{3a}, 0)$ ($|\mathbf{K}| = 0.727\,\text{\AA}^{-1}$ for $a = 5.764\,\text{\AA}$) suffers Tersoff–Hamann vacuum attenuation $T_K/T_\Gamma = e^{-2(\kappa_K - \kappa_0)z} = 0.110$ at $z = 5\,\text{\AA}, \Phi = 4.5\,\text{eV}$ ($0.062\text{–}0.185$ for $z = 4\text{–}6\,\text{\AA}, \Phi = 4.0\text{–}5.0\,\text{eV}$).

To determine whether an unsplit zero-bias peak actually survives in the **combined** $(0001)$ spectrum, Suite 3B evaluates the weighted sum
$$\frac{I_{\mathrm{comb}}(\omega)}{I_N} = \frac{\sum_{s \in \{\Gamma, A, K\}} W_s\,\rho_s(\omega)}{\sum_{s \in \{\Gamma, A, K\}} W_s\,\rho_{N,s}(0)}$$
using **five** distinct weighting schemes at $z = 5\,\text{\AA}, \Phi = 4.5\,\text{eV}$ ($T_K/T_\Gamma = 0.110$):
1. `DOS*T`: normalized sheet spectra $\tilde{\rho}_s = \rho_s/\rho_{N,s}(0)$ weighted by Suite-5 bulk DOS fractions $\times$ vacuum attenuation $(0.55, 0.35, 0.10\,T_K)$ ($f_K = 0.012$);
2. `Norm*(1,1,0.11)`: normalized sheet spectra weighted by $(1, 1, T_K)$ ($f_K = 0.052$);
3. `Suite5-w`: normalized sheet spectra weighted by $(0.55, 0.35, 0.10)$ without vacuum attenuation ($f_K = 0.100$);
4. `RawTB*(1,1,0.11)`: unnormalized tight-binding surface LDOS weighted by $(1, 1, T_K)$ ($f_K = 0.037\text{–}0.385$, reflecting tight-binding sheet DOS ratios);
5. `Exact k-TH`: exact $\mathbf{k}_\parallel$-resolved Tersoff–Hamann weight $T(\mathbf{k}_\parallel) = \exp(-2[\kappa(k_\parallel)-\kappa_0]z)$ (with $\mathbf{k}_\parallel$ folded into the 1st hexagonal BZ) evaluated inside the 2D BZ integral of each sheet ($f_K = 0.077\text{–}0.595$).

**Key quantitative findings of Suite 3B ($D = 0.06, \eta = 0.004, \Delta\omega = 0.0025, N_k = 24$ and $36$):**

| Model ($\Gamma + A_{\mathrm{pub}} + K$) | Mode | $\lambda_R$ | Weighting ($f_K$) | $\rho_{\mathrm{comb}}(0)/\rho_N$ | Global Peak @ $\omega$ | Local max at $0$? |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: |
| `G_mod` $(1,4,1,2,10)$ + `K_02` | `f0` | $1.0$ | `DOS*T` ($0.012$) | $0.8349$ ($0.8582$*) | $1.8109$ @ **$0.0300$** | **No** |
| `G_mod` $(1,4,1,2,10)$ + `K_02` | `f0` | $1.0$ | `Norm*(1,1,0.11)` ($0.052$) | $0.8923$ ($0.9214$*) | $1.6380$ @ **$0.0300$** | **No** |
| `G_mod` $(1,4,1,2,10)$ + `K_02` | `f0` | $1.0$ | `RawTB` / `k-TH` ($0.037/0.077$) | $0.8155$ / $0.8265$ | $1.9040 / 1.7158$ @ **$0.0300$** | **No** |
| `G_mod` $(1,4,1,2,10)$ + `K_12` | `f0` | $1.0$ | `DOS*T` ($0.012$) | $0.8537$ ($0.8778$*) | $1.8128$ @ **$0.0300$** | **No** |
| `G_mod` $(1,4,1,2,10)$ + `K_12` | `f0` | $1.0$ | `Norm*(1,1,0.11)` ($0.052$) | $0.9737$ ($1.0059$*) | $1.6463$ @ **$0.0300$** ($0.0275$*) | **No** |
| `G_mod` $(1,4,1,2,10)$ + `K_12` | `f0` | $1.0$ | `RawTB` / `k-TH` ($0.202/0.426$) | $1.2066$ / $1.4068$ | $1.8084 / 1.6634$ @ **$0.0275$** | **No** |
| `G_pub` $(1,4,1,0,16)$ + `K_02` | `f0` | $1.0$ | `DOS*T` / `Norm` ($0.012/0.052$) | $1.0391$ / $1.0527$ | $1.5718 / 1.5361$ @ **$0.0075$** | **No** |
| `G_pub` $(1,4,1,0,16)$ + `K_02` | `f0` | $1.0$ | `RawTB` / `k-TH` ($0.088/0.142$) | $1.0707$ / $1.0664$ | $1.4835 / 1.4310$ @ **$0.0075$** | **No** |
| `G_pub` $(1,4,1,0,16)$ + `K_12` | `f0` | $1.0$ | `DOS*T` / `Norm` ($0.012/0.052$) | $1.0580$ / $1.1341$ | $1.5901 / 1.6151$ @ **$0.0075$** | **No** |
| `G_pub` $(1,4,1,0,16)$ + `K_12` | `f0` | $1.0$ | `RawTB` / `k-TH` ($0.385/0.595$) | $1.7352$ / $1.7507$ | $1.9703 / 1.9601$ @ **$0.0050/0.0075$** | **No** |
| **Gap-matched** `G_pub` + `K_02`/`K_12` | `f0` | $1.0$ | `DOS*T` / `Norm` | $0.7574\text{–}0.8591$ | $1.9479\text{–}2.2118$ @ **$0.0200\text{–}0.0300$** | **No** |
| `G_mod` + `K_02`/`K_12` | `f0` | $0.5$ | All 4 schemes | $1.4464\text{–}2.1525$ | $1.9420\text{–}2.4517$ @ **$0.0150$** | **No** |
| `G_mod` + `K_02`/`K_12` | `f0+ss` | $1.0$ | All 4 schemes | $0.8266\text{–}1.1140$ | $1.6517\text{–}1.9699$ @ **$0.0400$** | **No** |
| `G_mod` / `G_pub` + `K_02`/`K_12` | `e1g` | $1.0$ | All 5 schemes | **$6.3474\text{–}12.6182$** | **$6.3474\text{–}12.6182$ @ $0.0000$** | **Yes** |

*\*Values in parentheses denote $N_k = 36$ mesh convergence checks; full tables across $\lambda_R \in \{0.25, 0.50, 1.00\}$ appear in Verification.*

Four decisive physical conclusions follow from Suite 3B:
1. **Why $\Gamma_{\mathrm{mod}}$ splits to $\approx 0.030$ and overwhelms the $K$ pockets:** The $\Gamma$ and $A$ sheets carry $89\%\text{–}99\%$ of the realistic vacuum-tunneling current (`DOS*T`: $98.8\%$; `Norm*(1,1,0.11)`: $94.8\%$) and are *not* a featureless normal background—under $\lambda_R = 1.0$, `G_mod` develops a strong Rashba-split triplet Andreev peak ($\rho = 2.357$ at $\omega = 0.0300$, vs. $\rho(0) = 0.682$) that completely dominates the $1\%\text{–}11\%$ $K$-pocket contribution for *both* $\alpha = 0.2$ and $\alpha = 1.2$. Scaling the code gap across $D \in \{0.03, 0.06, 0.10\}$ with $\eta/D = 0.0667$ confirms strict scale invariance ($\omega_{\mathrm{peak}}/D = 0.458\text{–}0.500$ on `G_mod+A+K_12`, $0.125$ on `G_pub+A+K_12`).
2. **Why Yanase's published $\alpha = 0$ $\Gamma$ set `(1,4,1,0,16)` leaves only a weak near-zero split feature—and splits to $0.020\text{–}0.030$ once physical bulk gaps are matched:** At fixed code parameter $D = 0.06$, `G_pub` is a small pocket near $\Gamma$ ($\langle |k_\parallel|a\rangle = 1.172$ vs. $2.891$ for `G_mod`) where $|f_{d1}+if_{d2}| \propto k_\parallel^2$ suppresses its physical bulk gap maximum by $3.6\times$ to $\Delta_{\max}(f_0) = 0.0160$ (similarly $\Delta_{\max}(A_{\mathrm{pub}}) = 0.0206$, vs. $0.0569$ on `G_mod` and $0.0891$ on `K_12`). Consequently, its $\omega = 0.0075$ split peak is already $0.47\,\Delta_{\max}(\Gamma_{\mathrm{pub}})$—appearing "near zero" in raw model units only because its physical gap is tiny. When each sheet's pairing amplitude $D_s$ is scaled to give a common physical bulk gap maximum $\Delta_{\max} = 0.06$ (`G_pub`: $D = 0.2253$; `A_pub`: $D = 0.1748$; `K_02`: $D = 0.1048$; `K_12`: $D = 0.0404$), **`G_pub + A_pub + K` splits to $\omega = 0.0200\text{–}0.0300$** ($\rho(0) = 0.7574\text{–}0.8591$, peak $1.9304\text{–}2.2118$ across `DOS*T`, `Norm*(1,1,0.11)`, and `K_02` raw; $\omega = 0.0125$ even for `K_12` raw).
3. **Experimental STM resolution broadening does *not* rescue `G_mod` and leaves only a weak bump on unscaled `G_pub`:** Mapping $\Delta_{\max} = 0.06$ to Bisset et al.'s $\Delta \approx 140\,\mu\text{eV}$ (`2512.15845`), their $40\,\text{mK} / 10\,\mu\text{V}$ lock-in HWHM resolution ($\approx 13.9\,\mu\text{eV} \approx 0.10\Delta$) corresponds to $\text{HWHM} = 0.006$ (and even $23\,\mu\text{eV}$ to $\text{HWHM} = 0.010$). Convolving the symmetric spectrum with a Gaussian of $\text{HWHM} = 0.006$ or $0.010$ leaves `G_mod + A + K` **clearly split** at $\omega = 0.0225\text{–}0.0275$ ($\sim 55\text{–}65\,\mu\text{eV}$, $4\text{–}5\times$ HWHM) across every weighting scheme for both $\alpha = 0.2$ and $\alpha = 1.2$. On unscaled `G_pub + A + K` ($D = 0.06$), $\text{HWHM} = 0.006$ still resolves a shallow split at $\omega = 0.0025\text{–}0.0050$ (except raw-TB `K_12`), and $\text{HWHM} = 0.010$ (exceeding $60\%$ of `G_pub`'s entire $0.0160$ gap) yields only a weak central bump $\rho(0)/\rho_N = 1.2669\text{–}1.3640$ (`DOS*T`/`Norm` and `K_02` raw).
4. **Exact critical $K$-tunneling fraction $f_K^{\mathrm{crit}}$:** Sweeping $(1-f_K)\tilde{\rho}_{\mathrm{heavy}} + f_K \tilde{\rho}_K$ (with heavy-sheet mix $55:35$ $\Gamma:A$, $D = 0.06$) shows that maintaining $\omega = 0$ as a local maximum requires $f_K \ge 0.332\text{–}0.483$ at $\lambda_R = 0.5t$ and **$f_K \ge 0.543\text{–}0.682$ ($\alpha = 0.2$, never global max) or $f_K \ge 0.909\text{–}0.947$ ($\alpha = 1.2$, global max; $f_K \ge 0.394\text{–}0.704$ merely for $\rho(0) > \rho(\omega_{\mathrm{split}})$) at $\lambda_R = 1.0t$**. Only at weak surface Rashba coupling ($\lambda_R \le 0.25t$) on unscaled `G_pub + A` (where the heavy sheets themselves have not yet split past $\eta = 0.004$) does a central peak survive at $f_K = 0$; on `G_mod + A`, even $\lambda_R = 0.25t$ splits to $\omega = 0.0050\text{–}0.0075$ unless $f_K \ge 0.163\text{–}0.169$.

We therefore **withdraw** the earlier claim that the $K$-pocket mechanism renders bulk odd-parity $E_{2u}$ compatible with the observed $(0001)$ zero-bias peak of `2512.15845`, and limit our positive $(0001)$ statement strictly to: *the single-band symmorphic exclusion does not automatically apply to the debated $K$-point pockets, while a multi-sheet $\Gamma + A + K$ sum with standard Tersoff–Hamann weights fails to preserve an unsplit pure-triplet zero-bias peak at strong Rashba coupling ($\lambda_R = 0.5\text{–}1.0t$).*

---

### 4. Multi-Sheet GL Gradient Coupling $C_1$, Self-Consistent Nonlinear 6-ODE Chiral Domain-Wall BVP, and Exact Bulk Tetracritical Point

In the 2D GL free energy for a hexagonal $E_1$ or $E_2$ order parameter $\boldsymbol{\eta} = (\eta_1, \eta_2)$ (Sauls 1994 `1812.09984`; García-Campos et al. `2512.03908`),
$$\mathcal{F}_{\mathrm{grad}} = K_1\left(|\mathbf{D}_\perp\eta_1|^2 + |\mathbf{D}_\perp\eta_2|^2\right) + K_2|D_x\eta_1 + D_y\eta_2|^2 + K_3\,\overline{D_i\eta_j}\,D_j\eta_i + K_4(|D_z\eta_1|^2 + |D_z\eta_2|^2),$$
transforming to chiral amplitudes $\psi_\pm = \sqrt{\beta_1/|\alpha|}(\eta_1 \pm i\eta_2)$ (with $C_1 = (K_2+K_3)/(2K_1)$ and weak-coupling $C_2 = (K_2-K_3)/(2K_1) = 0$) yields in units of $|\alpha|^2/\beta_1$ and $\xi_0 = \sqrt{K_1/|\alpha|} = \xi_{\mathrm{expt}}/\sqrt{1+C_1}$:
$$\mathcal{F}_{\mathrm{hom}} = -\frac{1}{2}(|\psi_+|^2 + |\psi_-|^2) + \frac{1}{4}(|\psi_+|^4 + |\psi_-|^4) + \left(\frac{1}{2}+\frac{\beta_2}{\beta_1}\right)|\psi_+|^2|\psi_-|^2,$$
$$\mathcal{F}_{\mathrm{grad}} = \sum_\pm \overline{\psi_\pm}\left[-\frac{1+C_1}{2}(D_x^2 + D_y^2)\right]\psi_\pm - \frac{C_1}{2}\left[\overline{\psi_+}(D_x \pm i D_y)^2\psi_- + \text{c.c.}\right].$$

**Microscopic multi-sheet $C_1$ dichotomy:** Computing the clean-limit gradient tensor $K_{ij}^{ab} = \sum_{n=\pm}\langle v_{n,i}v_{n,j}\,\tilde{\Delta}_a^{(n)*}\tilde{\Delta}_b^{(n)}\rangle_{\mathrm{FS}}$ across all seven test Fermi surfaces (Suite 4, converged to $0.0083$ between $48\times 48\times 96$ and $64\times 64\times 128$ grids) and cross-checking via exact finite-$q$ differentiation of the full $4\times 4$ Matsubara Gor'kov susceptibility $\Pi^{ab}(\mathbf{q})$ (retaining all inter-band transitions) reveals:
- **$E_{1g}$** ($+0.963$ on $\Gamma$-FS [$\mu=10$], $+1.007$ on $\Gamma$-FS [$\mu=16, \alpha=2$], $+1.008$ on published $\alpha=0$ $\Gamma$-FS, $+0.992$ on $A$-FS, $+0.988$ on $K$-FS [$\alpha=0.2$], $+0.761$ on $K$-FS [$\alpha=1.2$]; full $4\times 4$ Gor'kov $+0.9173$ on $\Gamma$-FS) and **chiral $E_{1u}$** ($+0.667$ to $+0.997$) are **uniformly positive and $\sim O(1)$ on every Fermi sheet**, precluding multi-band cancellation.
- Within **$E_{2u}$**, heavy-sheet $\hat{\Delta}_f$ and $\hat{\Delta}_{fd}$ carry **negative** $C_1$ ($-0.177, -0.200$ on $\Gamma$-FS [$\mu=10$]; $-0.038, -0.039$ on $\Gamma$-FS [$\mu=16, \alpha=2$]; $-0.031, -0.031$ on published $\alpha=0$ $\Gamma$-FS; $-0.058, -0.116$ on $A$-FS; full $4\times 4$ Gor'kov $-0.1960$ for $\hat{\Delta}_f$), whereas **staggered singlet $\hat{\Delta}_{ss}$** ($+0.768$ to $+0.998$; full $4\times 4$ Gor'kov $+0.6939$) and **$K$-FS $\hat{\Delta}_f$/$\hat{\Delta}_{fd}$** ($+0.619/+0.657$ at $\alpha=0.2$; $+0.751/+0.738$ at $\alpha=1.2$) are **positive**. In a multi-sheet $E_{2u}$ condensate ($C_1^{\mathrm{tot}} = (1-w_{\mathrm{pos}})C_{1,\mathrm{heavy}} + w_{\mathrm{pos}} C_{1,\mathrm{pos}}$, with $C_{1,\mathrm{heavy}} = -0.130$, $C_{1,\mathrm{pos}} = +0.793$), pure bulk $\hat{\Delta}_{ss}$ ($w_{\mathrm{pos}} = 1$) is ruled out alongside $E_{1g}$, while a modest positive weight $w_{\mathrm{pos}} \in [0.040, 0.265]$ (exact zero at $w_{\mathrm{pos}} = 0.140$) cancels $|C_1^{\mathrm{tot}}|$ into the null window (note that even if $K$-pockets are absent, $\hat{\Delta}_{ss}$ mixing on heavy sheets or small $C_{1,\mathrm{heavy}} \approx -0.04$ on $\Gamma_{\mathrm{pub}} + A_{\mathrm{pub}}$ already lies inside the null window).

**Self-consistent nonlinear 6-ODE GL+Maxwell chiral domain-wall BVP:** Parameterizing a 1D wall perpendicular to $x$ in gauge $\mathbf{A} = (0, a(x), 0)$ by $\psi_+(x) = u(x)$, $\psi_-(x) = v(x)e^{i\phi_0}$ ($\cos\phi_0 = \operatorname{sgn}(C_1)$, $c_{\mathrm{eff}} = |C_1|$, $k_d = 1 + C_1$, $b_\perp = \frac{1}{2}+\frac{\beta_2}{\beta_1} = 1.04$ from `2512.03908` Fig. S4), the dimensionless free energy density including magnetic energy $\frac{1}{2}\kappa^2 a'^2$ is
$$f = -\frac{1}{2}(u^2+v^2) + \frac{1}{4}(u^4+v^4) + b_\perp u^2 v^2 + \frac{k_d}{2}(u'^2+v'^2+a^2(u^2+v^2)) + c_{\mathrm{eff}}(u'v' - a^2 uv + a(uv'-vu')) + \frac{\kappa^2}{2}a'^2.$$
With exact self-consistent dimensionless GL parameter
$$\kappa = \frac{\lambda}{\xi_0} = \frac{\lambda_p}{\xi_{\mathrm{expt}}}(1 + C_1)$$
(verified to satisfy $\lambda/\kappa = \xi_0$ to $< 10^{-14}$), solving the coupled 6-ODE BVP separately for $\lambda_p = 900\,\text{nm}$ ($350\,\text{mK}$) and $\lambda_p = 750\,\text{nm}$ ($250\,\text{mK}$) on a stretched sinh mesh with $L = 1200\,\xi_0$ (converged to $3.14\times 10^{-4}\,\mu\text{T}$ between $L = 1000\,\xi_0$ and $1400\,\xi_0$) yields:
1. A uniform **$13.2\%\text{–}13.4\%$ nonlinear core-suppression reduction** relative to García-Campos et al.'s constant-$\rho(\theta)$ London formula $\Delta B_{\mathrm{London}} = \frac{\pi}{2}\frac{|C_1|}{\sqrt{1+\beta_2/\beta_1}}\frac{\Phi_0}{2\pi\lambda^2}$: for $C_1 = 1.00$ ($\lambda_p = 900\,\text{nm}$), $\Delta B_{\mathrm{bulk}} = 222.7\,\mu\text{T}$ vs. $257.1\,\mu\text{T}$ London.
2. Under Approximation (i) of `2512.03908` ($B_z(x,0) = \frac{1}{2}B_{z,\mathrm{bulk}}(x)$ convolved with the 2D magnetostatic Poisson kernel at $z = 1.8\,\mu\text{m}$), $C_1 = 0.95\text{–}1.00$ ($E_{1g}$) gives $\Delta B_{\mathrm{SQUID}} = 6.95\text{–}7.13\,\mu\text{T}$ ($\lambda_p = 900\,\text{nm}$) and $7.75\text{–}7.95\,\mu\text{T}$ ($\lambda_p = 750\,\text{nm}$)—$4.6\text{–}5.3\times$ above the $\pm 1.5\,\mu\text{T}$ null resolution, constraining $-0.093 \le C_1^{\mathrm{tot}} \le +0.115$ (subject to the surface-screening caveat explicitly highlighted in `2512.03908`, requiring $S_{\mathrm{surf}} \lesssim 0.21$ to reconcile $E_{1g}$ with $\pm 1.5\,\mu\text{T}$).
3. At $T = 0.25\,\text{K}$ ($\xi_{\mathrm{expt}} = 11\,\text{nm}, \lambda_p = 750\,\text{nm}, B_c = 28.21\,\text{mT}$), the nonlinear GL wall energy equals $5.02\text{–}5.53\times 10^{-6}\,\text{J m}^{-2}$ for $|C_1| \le 0.15$ (matching $\gamma_{\mathrm{expt}} = 5.0\times 10^{-6}\,\text{J m}^{-2}$), versus $3.92\text{–}3.97\times 10^{-6}\,\text{J m}^{-2}$ at $C_1 = 0.95\text{–}1.00$.

**Surface-screening-independent exact bulk $\mathbf{H}\parallel c$ tetracritical-point level repulsion:** In $\mathbf{H}\parallel c$ ($[D_x, D_y] = i h$, $a = (D_x - i D_y)/\sqrt{2h}$, $-D_+^2 = -2h (a^\dagger)^2$), the exact linearized GL operator in the chiral basis $\psi_\pm = \frac{1}{\sqrt{2}}(\eta_1 \pm i\eta_2)$ with SBF splitting $\pm\frac{1}{2}\Delta T_c$ and gradient anisotropy $\epsilon_g$ (nominal $\epsilon_g \simeq 1/3$ from Pfleiderer `0905.2625`) has diagonal $(1+C_1)h(2n+1)$, SBF off-diagonal $-\frac{1}{2} + \epsilon_g(1+C_1)h(2n+1)$ between $|n,+\rangle$ and $|n,-\rangle$, and exact $C_1$ Landau-level mixing **$-2 C_1 h \sqrt{(n+1)(n+2)}$** between $|n,+\rangle$ and $|n+2,-\rangle$. Cross-checked against the real-basis $(\eta_1, \eta_2)$ operator to $\le 3.6\times 10^{-15}$ (converged $N_{\mathrm{LL}} = 30$ vs. $50$ to $< 10^{-12}$), exact diagonalization yields $\Delta T_{\mathrm{rep}}/\Delta T_c = 0.5626\text{–}0.5778$ (**$28.13\text{–}28.89\,\text{mK}$** for $\Delta T_c = 50\,\text{mK}$; **$25.72\text{–}39.65\,\text{mK}$** across $\epsilon_g \in [0.15, 0.40]$) for $E_{1g}$ ($C_1 = 0.95\text{–}1.00$)—more than twice the $\approx 13\,\text{mK}$ experimental resolution near the tetracritical point (`1812.09984`)—versus $\le 1.39\text{–}2.07\,\text{mK}$ for $|C_1^{\mathrm{tot}}| \le 0.10$.

---

### 5. Multi-Sheet Pauli-Limiting Field-Fitness Audit: Node-Protection Anti-Correlation for $E_{1g}$

Projecting the Zeeman Hamiltonian $H_Z = \mu_\parallel H_z s_z + \mu_\perp(H_x s_x + H_y s_y)$ onto the Kramers band eigenstates yields (`2301.11458`)
$$\tilde{g}_\parallel(\mathbf{k}) = \mu_\parallel, \qquad \tilde{g}_\perp(\mathbf{k}) = \mu_\perp |\sin\theta(\mathbf{k})| = \mu_\perp \frac{|a(\mathbf{k})|}{\sqrt{\alpha^2 g_z(\mathbf{k}_\parallel)^2 + |a(\mathbf{k})|^2}}.$$
For spin-singlet $E_{1g}$, the linearized paramagnetic critical-field anisotropy ratio is
$$\left(\frac{H_P^\parallel}{H_P^\perp}\right)_{E_{1g}} = \frac{\mu_\perp}{\mu_\parallel}\sqrt{\left\langle \sin^2\theta(\mathbf{k}) \right\rangle_{E_{1g}}}, \qquad \langle \sin^2\theta \rangle_{E_{1g}} \equiv \frac{\langle |\Delta_{E_{1g}}(\mathbf{k})|^2 \sin^2\theta(\mathbf{k})\rangle_{\mathrm{FS}}}{\langle |\Delta_{E_{1g}}(\mathbf{k})|^2\rangle_{\mathrm{FS}}}.$$
On the $A$-FS centered at $k_z = \pi/c$, anomalous pseudospin enforces $\sin\theta = 0$ on $k_z = \pi/c$, **but the $E_{1g}$ horizontal line node $\Delta_{E_{1g}}(\mathbf{k}) \propto \sin(k_z)$ vanishes on the exact same plane**, driving $\langle\sin^2\theta\rangle_{E_{1g}}$ *up* from $0.8060$ to $0.9512$ (Suite 5). With $\chi_\perp/\chi_\parallel = (\mu_\perp/\mu_\parallel)^2 \simeq 2.0$ (`1812.09984`, `0803.1155`), $(H_P^\parallel/H_P^\perp)_{E_{1g}} = 1.324$ ($\Gamma$-FS $\mu=10$), $1.412$ ($\Gamma$-FS $\mu=16, \alpha=2$), $1.414$ (published $\alpha=0$ $\Gamma$-FS), $1.379$ ($A$-FS), $1.016$ ($K$-FS, Yanase $\alpha=0.2$), and $0.475$ ($K$-FS, strong $\alpha=1.2$). Across all realistic multi-sheet weights, spin-singlet $E_{1g}$ gives $(H_P^\parallel/H_P^\perp)_{E_{1g}} = 1.286\text{–}1.379 > 1$, opposite to $H_{c2}^\parallel(0)/H_{c2}^\perp(0) \approx 2.1/2.8 = 0.75$ (`0905.2625`) and Kittaka et al.'s (`1212.3038`) paramagnetic anomaly restricted to $|\theta_H| < 30^\circ$ around $\mathbf{H}\parallel c$. By contrast, all three $k_z$-odd $E_{2u}$ channels project strictly to $\tilde{\mathbf{d}}\parallel\hat{c}$, yielding zero in-plane paramagnetic pair breaking within the pure $\tilde{\mathbf{d}}\parallel\hat{c}$ manifold (`2407.12698`) and selective $\mathbf{H}\parallel c$ Pauli limiting on every sheet.

---

### 6. Apples-to-Apples Same-Sheet $(0001)$ STM Zeeman Audit and Genuine Experimental Discriminants

Evaluating all three pairing channels (`f0`, `ss`, `e1g`) on **identical** Fermi-sheet parameters ($\lambda_R = 0.5t$, $h_z = 0.015$, $h_x = \sqrt{2}\,h_z$, $\Delta = 0.06$, $\Delta\omega = 0.003$, Suite 6) shows:
1. **Same strong-SOC $K$-FS** $(1, -1, 0.4, 1.2, -5.2)$ ($N_k = 16, 24$): `f0` ($5.023/5.092 \to 0.745/0.751$ at $\omega = 0.015$ for $\mathbf{H}\parallel c$; $5.024/5.094$ at $0.000$ for $\mathbf{H}\perp c$), `ss` ($3.775/3.803 \to 0.571/0.576$ at $0.015$; $3.775/3.804$ at $0.000$), and **`e1g`** ($7.676/7.650 \to 0.678/0.678$ at $0.015$ for $\mathbf{H}\parallel c$; $4.037/4.059$ with peak $4.109/4.125$ at $\omega = 0.003$ for $\mathbf{H}\perp c$) all display the same qualitative splitting anisotropy because strong bulk Ising locking ($\langle\sin^2\theta\rangle_{E_{1g}} = 0.1129$) suppresses $\tilde{g}_\perp$ for both parities, differing mainly in $\mathbf{H}\perp c$ peak-height suppression ($\sim 47\%$ drop for $E_{1g}$ vs. $<0.1\%$ for $E_{2u}$).
2. **Same Yanase published $K$-FS** $(1, -1, 0.4, 0.2, -5.2)$ ($N_k = 24$): `f0` stays at $\omega = 0.000$ ($2.330 \to 2.353$) under $\mathbf{H}\perp c$, while `e1g` splits to $\omega = 0.012$ ($2.193 \to 0.870$, peak $1.411$).
3. **Same heavy $\Gamma$-FS** ($\alpha = 2.0, 1.0$) and **$A$-FS** ($\alpha = 2.0$): `e1g` splits strongly under both $\mathbf{H}\parallel c$ ($\omega = 0.015$) and $\mathbf{H}\perp c$ ($\omega = 0.021$), whereas $E_{2u}$ (`f0`, `ss`) is already suppressed/split at $B = 0$.

Consequently, $(0001)$ $\mathbf{H}\perp c$ vs. $\mathbf{H}\parallel c$ Zeeman splitting probes **Fermi-sheet Ising-locking strength / sheet origin** rather than pairing parity alone on a fixed sheet, while $(0001)$ $\mathbf{K}-\mathbf{K}'$ QPI ($|\mathbf{q}| = 0.727\,\text{\AA}^{-1}$) tests sheet origin and $(100)/(010)$ side-face tunneling for glide-protected Möbius Dirac cones (`1706.09614`) and double ($\mathcal{C}=\pm 2$) vs. single ($\mathcal{C}=\pm 1$) Weyl arcs (`1403.0924`, `1606.08563`) provides a direct bulk-parity discriminant.

## Verification

All analytical identities, topological winding numbers, slab spectra, vectorized 2D-BZ-integrated multi-layer Sancho–Rubio LDOS spectra (cross-checked against the scalar implementation to $< 10^{-12}$), combined $(\Gamma + A + K)$ multi-sheet tunneling spectra across five weighting conventions, gap-matched sheets, critical $f_K$ sweeps, Gaussian resolution broadenings, $N_k = 24/36$ convergence, gap-scale invariance, microscopic GL $C_1$ tensors (band-projected and full $4\times 4$ Matsubara Gor'kov), self-consistent nonlinear 6-ODE GL+Maxwell domain-wall profiles, exact real- and chiral-basis Landau-level tetracritical-point splittings, multi-sheet Pauli-limiting ratios, and same-sheet Zeeman audits are recomputed from scratch with explicit assertions in `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; zero network or external file access).

Running `cd /tmp && python3 -I -W error /workspace/submission/PC-002064/verify.py` (with `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1` pinned before `numpy` import, single-pass `k`-resolved Tersoff–Hamann weighting, and normal-state LDOS caching) exits with code `0` and zero warnings in `71.05 s` (and `98.79 s` under `OPENBLAS_CORETYPE=Nehalem`, bit-identical across all physical observables), producing the following verbatim output:

```text
==============================================================================
SUITE 1: P6_3/mmc (Wyckoff 2c) SYMMETRY, C_3v REDUCTION & BAND PROJECTION
==============================================================================
  E2u_f    (E2u): max_closure_err=5.05e-16, max_char_err=8.88e-16, chars=[2, -1, -1, 2, 0, 0, -2, 1, 1, -2, 0, 0]
  E2u_ss   (E2u): max_closure_err=4.59e-16, max_char_err=4.44e-16, chars=[2, -1, -1, 2, 0, 0, -2, 1, 1, -2, 0, 0]
  E2u_fd   (E2u): max_closure_err=3.98e-16, max_char_err=4.44e-16, chars=[2, -1, -1, 2, 0, 0, -2, 1, 1, -2, 0, 0]
  E1g      (E1g): max_closure_err=4.59e-16, max_char_err=4.44e-16, chars=[2, 1, -1, -2, 0, 0, 2, 1, -1, -2, 0, 0]
  E1u      (E1u): max_closure_err=5.13e-16, max_char_err=1.22e-15, chars=[2, 1, -1, -2, 0, 0, -2, -1, 1, 2, 0, 0]
  Partner-matrix alignment ||D(E2u_f) - D(E2u_ss)||_max = 1.35e-15
  Partner-matrix alignment ||D(E2u_f) - D(E2u_fd)||_max = 1.38e-15
  6_3 screw sublattice perm=[1, 0] (swaps 1<->2), Inversion I perm=[1, 0] (swaps 1<->2)
  (0001) C_3v chars (E, 2C3, 3sig_d): E2u|C3v = [2, -1, 0], E1g|C3v = [2, -1, 0] (identical irrep E)
  Band projection E2u_f  : PURE pseudospin d_z (|d0,dx,dy|<1e-14), d_z(+)/d_z(-) = +1.0000
  Band projection E2u_ss : PURE pseudospin d_z (|d0,dx,dy|<1e-14), d_z(+)/d_z(-) = -1.0000
    Verified |intra|/sqrt(|intra|^2+|inter|^2) = 0.859428 == |cos(theta)| = 0.859428
  Band projection E2u_fd : PURE pseudospin d_z (|d0,dx,dy|<1e-14), d_z(+)/d_z(-) = -1.0000
  Band projection E1g    : PURE pseudospin singlet d_0 (|dx,dy,dz|<1e-14), d_0(+)/d_0(-) = +1.0000

==============================================================================
SUITE 2: STAGGERED SINGLET E2u — IDEALIZED t'=0 LIMIT & REALISTIC BREAKDOWN
==============================================================================
  H_xi                     | ||{G+,M}||=0.00e+00 | ||{G-,M}||=0.00e+00 | ||[G-,M]||=2.30e+00
  H_KM (tau_0 sz sz)       | ||{G+,M}||=0.00e+00 | ||{G-,M}||=0.00e+00 | ||[G-,M]||=1.12e+01
  H_Rashba (multilayer)    | ||{G+,M}||=0.00e+00 | ||{G-,M}||=0.00e+00 | ||[G-,M]||=5.33e+00
  H_Delta_ss (rotated)     | ||{G+,M}||=0.00e+00 | ||{G-,M}||=0.00e+00 | ||[G-,M]||=1.28e+00
  H_inter (tp a_k)         | ||{G+,M}||=0.00e+00 | ||{G-,M}||=5.11e+00 | ||[G-,M]||=0.00e+00
  H_Delta_f (in ss gauge)  | ||{G+,M}||=6.70e-01 | ||{G-,M}||=6.70e-01 | ||[G-,M]||=1.06e+00
  1D windings (tp=0, alpha=1.3, lam_R=0.9, Nkz=400): W_+ = +0.00000000, W_- = -4.00000000
  1D windings (tp=0, alpha=1.3, lam_R=0.9, Nkz=800): W_+ = +0.00000000, W_- = -4.00000000
  Small-t' perturbation theory vs Nz=100 slab (lam_R=0, k=(2.8,0.4)):
    alpha=0.5, tp=0.02 | E_analytic=0.005108, E_slab=0.005097, rel_err=2.1571e-03
    alpha=1.0, tp=0.02 | E_analytic=0.003065, E_slab=0.003056, rel_err=2.8974e-03
    alpha=1.5, tp=0.02 | E_analytic=0.001747, E_slab=0.001740, rel_err=3.6891e-03
  Single-k test at k=(2.8,0.4), lam_R=1.0, ell_R=1.0c (ALL positive surface levels!):
    f-wave triplet E2u     (alpha=1.0, tp=0.0) | bg=0.2316 | ALL E/bg = [0.43815, 0.57723]
    f-wave triplet E2u     (alpha=1.0, tp=0.1) | bg=0.2300 | ALL E/bg = [0.4401, 0.58567]
    f-wave triplet E2u     (alpha=1.5, tp=0.4) | bg=0.1982 | ALL E/bg = [0.2723, 0.48267]
    staggered singlet E2u  (alpha=1.0, tp=0.0) | bg=0.2353 | ALL E/bg = [5e-05, 7e-05]
    staggered singlet E2u  (alpha=1.0, tp=0.1) | bg=0.2314 | ALL E/bg = [0.02794, 0.13041]
    staggered singlet E2u  (alpha=1.5, tp=0.4) | bg=0.1859 | ALL E/bg = [0.07561, 0.37571]
    hybrid E2u (ss + f0)   (alpha=1.0, tp=0.0) | bg=0.1307 | ALL E/bg = [0.53447, 0.69618]
    hybrid E2u (ss + f0)   (alpha=1.0, tp=0.1) | bg=0.1315 | ALL E/bg = [0.49522, 0.75531]
    hybrid E2u (ss + f0)   (alpha=1.5, tp=0.4) | bg=0.1126 | ALL E/bg = [0.2342]
    hybrid E2u (ss - f0)   (alpha=1.0, tp=0.0) | bg=0.1321 | ALL E/bg = [0.52876, 0.67163]
    hybrid E2u (ss - f0)   (alpha=1.0, tp=0.1) | bg=0.1288 | ALL E/bg = [0.53544, 0.72586]
    hybrid E2u (ss - f0)   (alpha=1.5, tp=0.4) | bg=0.1087 | ALL E/bg = [0.39493, 0.68856]
    uniform singlet E1g    (alpha=1.0, tp=0.0) | bg=0.2353 | ALL E/bg = [5e-05, 7e-05]
    uniform singlet E1g    (alpha=1.0, tp=0.1) | bg=0.2338 | ALL E/bg = [6e-05, 0.00016]
    uniform singlet E1g    (alpha=1.5, tp=0.4) | bg=0.2015 | ALL E/bg = [0.0, 3e-05]
  Full 2D-BZ surface LDOS on heavy Gamma-FS (1,4,1,2,10) and A-FS (1,-4,1,2,12), D=0.06:
    Gamma-FS ss  lr=0.0 Nk=24 | rho(0)/rho_N= 3.666 | max= 3.666 @ w=0.0000
    Gamma-FS ss  lr=0.0 Nk=36 | rho(0)/rho_N= 3.663 | max= 3.663 @ w=0.0000
    Gamma-FS ss  lr=0.5 Nk=24 | rho(0)/rho_N= 1.475 | max= 1.851 @ w=0.0075
    Gamma-FS ss  lr=1.0 Nk=24 | rho(0)/rho_N= 0.889 | max= 1.509 @ w=0.0175 (coarse dw=0.005 peak @ 0.015)
    Gamma-FS ss  lr=1.0 Nk=36 | rho(0)/rho_N= 0.889 | max= 1.511 @ w=0.0175
    Gamma-FS e1g lr=0.0 Nk=24 | rho(0)/rho_N=16.145 | max=16.145 @ w=0.0000
    Gamma-FS e1g lr=0.0 Nk=36 | rho(0)/rho_N=16.136 | max=16.136 @ w=0.0000
    Gamma-FS e1g lr=0.5 Nk=24 | rho(0)/rho_N=16.113 | max=16.113 @ w=0.0000
    Gamma-FS e1g lr=1.0 Nk=24 | rho(0)/rho_N=16.019 | max=16.019 @ w=0.0000
    Gamma-FS e1g lr=1.0 Nk=36 | rho(0)/rho_N=16.010 | max=16.010 @ w=0.0000
    Gamma-FS f0  lr=0.0 Nk=24 | rho(0)/rho_N= 8.249 | max= 8.249 @ w=0.0000
    Gamma-FS f0  lr=0.5 Nk=24 | rho(0)/rho_N= 1.417 | max= 3.136 @ w=0.0150
    Gamma-FS f0  lr=1.0 Nk=24 | rho(0)/rho_N= 0.682 | max= 2.357 @ w=0.0300
    A-FS     ss  lr=0.0 Nk=24 | rho(0)/rho_N= 1.184 | max= 1.184 @ w=0.0000
    A-FS     ss  lr=0.5 Nk=24 | rho(0)/rho_N= 1.164 | max= 1.164 @ w=0.0000
    A-FS     ss  lr=1.0 Nk=24 | rho(0)/rho_N= 1.167 | max= 1.231 @ w=0.0025
    A-FS     e1g lr=0.0 Nk=24 | rho(0)/rho_N= 6.129 | max= 6.129 @ w=0.0000
    A-FS     e1g lr=0.5 Nk=24 | rho(0)/rho_N= 6.158 | max= 6.158 @ w=0.0000
    A-FS     e1g lr=1.0 Nk=24 | rho(0)/rho_N= 6.229 | max= 6.229 @ w=0.0000
    A-FS     f0  lr=0.0 Nk=24 | rho(0)/rho_N= 1.896 | max= 1.896 @ w=0.0000
    A-FS     f0  lr=0.5 Nk=24 | rho(0)/rho_N= 1.465 | max= 1.588 @ w=0.0025
    A-FS     f0  lr=1.0 Nk=24 | rho(0)/rho_N= 1.062 | max= 1.494 @ w=0.0050
  Bulk logarithmic Gor'kov susceptibility overlap chi_{f,ss}/sqrt(chi_ff chi_ss):
    Gamma-FS (mu=10, a=2)    | DOS(+/-)=(1.000,0.000) | corr(f,ss) = +0.6640
    A-FS (Yanase pub a=2)    | DOS(+/-)=(0.760,0.240) | corr(f,ss) = +0.5752
    K-FS (Yanase pub a=0.2)  | DOS(+/-)=(0.000,1.000) | corr(f,ss) = -0.8659
    K-FS (strong SOC a=1.2)  | DOS(+/-)=(0.000,1.000) | corr(f,ss) = -0.7544

==============================================================================
SUITE 3A: ISOLATED K-VALLEY RASHBA-NULL + ISING PROTECTION FOR E2u
==============================================================================
  Exact K-point values: |gz(K)|=2.598076 (3sqrt(3)/2=2.598076), |gR(K)|=3.33e-16, |S(K)|=4.44e-16
  Symmorphic control (Bisset model): f0(lr=0) rho(0)=12.505 -> f0(lr=0.5) rho(0)=0.123 (DESTROYED); E1g(lr=0.5) rho(0)=13.322
  Yanase & Shiozaki (2017) published K-FS (alpha=0.2, mu=-5.2) vs matched alpha=0 control (mu=-4.6804):
    K-FS pub f0  (a=0.2, lr=0.0)     (norm=  5.96) | rho(0)/rho_N= 3.026 | max= 3.026 @ w=0.000
    K-FS pub f0  (a=0.2, lr=0.5)     (norm=  6.48) | rho(0)/rho_N= 2.180 | max= 2.180 @ w=0.000
    K-FS pub f0  (a=0.2, lr=1.0)     (norm=  8.44) | rho(0)/rho_N= 1.267 | max= 1.453 @ w=0.100
    K-FS pub e1g (a=0.2, lr=0.5)     (norm=  6.48) | rho(0)/rho_N= 1.919 | max= 1.919 @ w=0.000
    Matched a=0 f0  (lr=0.0)         (norm= 19.34) | rho(0)/rho_N= 5.990 | max= 5.990 @ w=0.000
    Matched a=0 f0  (lr=0.5)         (norm= 21.91) | rho(0)/rho_N= 1.078 | max= 1.321 @ w=0.100
    Matched a=0 f0  (lr=1.0)         (norm= 32.47) | rho(0)/rho_N= 0.497 | max= 2.802 @ w=0.025
    Matched a=0 e1g (lr=0.5)         (norm= 21.91) | rho(0)/rho_N= 3.059 | max= 3.059 @ w=0.000
  Stronger-SOC K-FS (alpha=0.6, 1.2, mu=-5.2) vs matched alpha=0 control (mu=-2.0823):
    K-FS f0   (a=0.6, lr=0.5, Nk=24)   (norm= 26.37) | rho(0)/rho_N= 3.326 | max= 3.326 @ w=0.000
    K-FS f0   (a=0.6, lr=1.0, Nk=24)   (norm= 29.68) | rho(0)/rho_N= 1.807 | max= 1.807 @ w=0.000
    K-FS f0   (a=1.2, lr=0.0, Nk=24)   (norm= 48.18) | rho(0)/rho_N=11.081 | max=11.081 @ w=0.000
    K-FS f0   (a=1.2, lr=0.5, Nk=20)   (norm= 34.48) | rho(0)/rho_N= 4.788 | max= 4.788 @ w=0.000
    K-FS f0   (a=1.2, lr=0.5, Nk=24)   (norm= 49.59) | rho(0)/rho_N= 4.808 | max= 4.808 @ w=0.000
    K-FS f0   (a=1.2, lr=1.0, Nk=24)   (norm= 55.07) | rho(0)/rho_N= 2.727 | max= 2.727 @ w=0.000
    K-FS f0+ss(a=1.2, lr=0.5, Nk=24)   (norm= 49.59) | rho(0)/rho_N= 3.592 | max= 3.592 @ w=0.000
    K-FS f0+ss(a=1.2, lr=1.0, Nk=24)   (norm= 55.07) | rho(0)/rho_N= 2.215 | max= 2.215 @ w=0.000
    K-FS f0-ss(a=1.2, lr=0.5, Nk=24)   (norm= 49.59) | rho(0)/rho_N= 5.484 | max= 5.484 @ w=0.000
    K-FS f0-ss(a=1.2, lr=1.0, Nk=24)   (norm= 55.07) | rho(0)/rho_N= 2.979 | max= 2.979 @ w=0.000
    K-FS f0 C-phase (a=1.2, lr=0.5)    (norm= 49.59) | rho(0)/rho_N= 3.870 | max= 3.870 @ w=0.000
    Matched a=0 f0  (lr=0.0, Nk=24)    (norm=189.93) | rho(0)/rho_N=14.613 | max=14.613 @ w=0.000
    Matched a=0 f0  (lr=0.5, Nk=24)    (norm=190.85) | rho(0)/rho_N= 0.311 | max= 1.324 @ w=0.060
    Matched a=0 f0  (lr=1.0, Nk=24)    (norm=177.27) | rho(0)/rho_N= 0.215 | max= 1.643 @ w=0.040
    Matched a=0 e1g (lr=0.5, Nk=24)    (norm=190.85) | rho(0)/rho_N= 8.677 | max= 8.677 @ w=0.000
  Single-k K-FS slab spectra (alpha=1.2, D=0.15, Nz=90, ALL positive surface levels):
    K+(0.35, 0.15) lr=0.5 f0          | bg=0.0697 | ALL E_ZBS/bg = [0.0131]
    K+(0.35, 0.15) lr=1.0 f0          | bg=0.0697 | ALL E_ZBS/bg = [0.0159]
    K+(0.5, 0.25)  lr=0.5 f0          | bg=0.1044 | ALL E_ZBS/bg = [0.0177]
    K+(0.5, 0.25)  lr=0.5 hybrid_plus | bg=0.0535 | ALL E_ZBS/bg = [0.0294]
    K+(0.5, 0.25)  lr=1.0 f0          | bg=0.1044 | ALL E_ZBS/bg = [0.0349]
    K+(0.5, 0.25)  lr=1.0 hybrid_plus | bg=0.0535 | ALL E_ZBS/bg = [0.0349]
    K+(0.6, 0.0)   lr=0.5 f0          | bg=0.1203 | ALL E_ZBS/bg = [0.0144]
    K+(0.6, 0.0)   lr=0.5 hybrid_plus | bg=0.0747 | ALL E_ZBS/bg = [0.0134]
    K+(0.6, 0.0)   lr=1.0 f0          | bg=0.1203 | ALL E_ZBS/bg = [0.0285]
    K+(0.6, 0.0)   lr=1.0 hybrid_plus | bg=0.0747 | ALL E_ZBS/bg = [0.027]
  Vacuum tunneling K/Gamma (a=5.764 A, |K|=0.727 A^-1):
    Phi=4.0 eV (dkap=0.232 A^-1) | T_K/T_G(z=4,5,6 A) = [0.157, 0.099, 0.062]
    Phi=4.5 eV (dkap=0.221 A^-1) | T_K/T_G(z=4,5,6 A) = [0.171, 0.11, 0.071]
    Phi=5.0 eV (dkap=0.211 A^-1) | T_K/T_G(z=4,5,6 A) = [0.185, 0.121, 0.079]

==============================================================================
SUITE 3B: COMBINED (0001) GAMMA + A + K MULTI-SHEET SPECTRUM AUDIT
==============================================================================
  1) Per-sheet Fermi-surface geometry & physical bulk gap max at code D=0.06:
    G_mod  | bulkDOS=0.06957 | <|k_par|a>=2.891 | <T_TH(k)>=0.3573 | Delta_max(f0)=0.0569 | Delta_max(e1g)=0.0950
    G_pub  | bulkDOS=0.01248 | <|k_par|a>=1.172 | <T_TH(k)>=0.8193 | Delta_max(f0)=0.0160 | Delta_max(e1g)=0.0521
    A_pub  | bulkDOS=0.02862 | <|k_par|a>=1.086 | <T_TH(k)>=0.8418 | Delta_max(f0)=0.0206 | Delta_max(e1g)=0.0644
    K_02   | bulkDOS=0.05788 | <|k_par|a>=3.667 | <T_TH(k)>=0.1801 | Delta_max(f0)=0.0343 | Delta_max(e1g)=0.0190
    K_12   | bulkDOS=0.08171 | <|k_par|a>=3.323 | <T_TH(k)>=0.2444 | Delta_max(f0)=0.0891 | Delta_max(e1g)=0.0598
  2) Individual sheet spectra at D=0.06, Nk=24, eta=0.004 (f0 & e1g, lr=0.5, 1.0):
    G_mod  f0  lr=0.5 | norm=0.02765 | rho(0)= 1.417 | rho(.0025)= 1.549 | max= 3.136 @ w=0.0150 | loc0=False
    G_pub  f0  lr=0.5 | norm=0.00366 | rho(0)= 1.699 | rho(.0025)= 1.871 | max= 1.871 @ w=0.0025 | loc0=False
    A_pub  f0  lr=0.5 | norm=0.01090 | rho(0)= 1.465 | rho(.0025)= 1.588 | max= 1.588 @ w=0.0025 | loc0=False
    K_02   f0  lr=0.5 | norm=0.01126 | rho(0)= 2.330 | rho(.0025)= 2.072 | max= 2.330 @ w=0.0000 | loc0=True
    K_12   f0  lr=0.5 | norm=0.08609 | rho(0)= 5.092 | rho(.0025)= 4.928 | max= 5.092 @ w=0.0000 | loc0=True
    G_mod  e1g lr=0.5 | norm=0.02765 | rho(0)=16.113 | rho(.0025)=11.604 | max=16.113 @ w=0.0000 | loc0=True
    G_pub  e1g lr=0.5 | norm=0.00366 | rho(0)= 9.892 | rho(.0025)= 7.130 | max= 9.892 @ w=0.0000 | loc0=True
    A_pub  e1g lr=0.5 | norm=0.01090 | rho(0)= 6.158 | rho(.0025)= 4.470 | max= 6.158 @ w=0.0000 | loc0=True
    K_02   e1g lr=0.5 | norm=0.01126 | rho(0)= 2.193 | rho(.0025)= 1.676 | max= 2.193 @ w=0.0000 | loc0=True
    K_12   e1g lr=0.5 | norm=0.08609 | rho(0)= 7.650 | rho(.0025)= 5.527 | max= 7.650 @ w=0.0000 | loc0=True
    G_mod  f0  lr=1.0 | norm=0.02890 | rho(0)= 0.682 | rho(.0025)= 0.741 | max= 2.357 @ w=0.0300 | loc0=False
    G_pub  f0  lr=1.0 | norm=0.00402 | rho(0)= 1.020 | rho(.0025)= 1.242 | max= 1.636 @ w=0.0075 | loc0=False
    A_pub  f0  lr=1.0 | norm=0.01276 | rho(0)= 1.062 | rho(.0025)= 1.285 | max= 1.494 @ w=0.0050 | loc0=False
    K_02   f0  lr=1.0 | norm=0.01465 | rho(0)= 1.263 | rho(.0025)= 1.159 | max= 1.285 @ w=0.0600 | loc0=True
    K_12   f0  lr=1.0 | norm=0.09561 | rho(0)= 2.825 | rho(.0025)= 2.812 | max= 2.825 @ w=0.0000 | loc0=True
    G_mod  e1g lr=1.0 | norm=0.02890 | rho(0)=16.019 | rho(.0025)=11.536 | max=16.019 @ w=0.0000 | loc0=True
    G_pub  e1g lr=1.0 | norm=0.00402 | rho(0)= 9.732 | rho(.0025)= 7.015 | max= 9.732 @ w=0.0000 | loc0=True
    A_pub  e1g lr=1.0 | norm=0.01276 | rho(0)= 6.229 | rho(.0025)= 4.524 | max= 6.229 @ w=0.0000 | loc0=True
    K_02   e1g lr=1.0 | norm=0.01465 | rho(0)= 2.201 | rho(.0025)= 1.688 | max= 2.201 @ w=0.0000 | loc0=True
    K_12   e1g lr=1.0 | norm=0.09561 | rho(0)= 7.499 | rho(.0025)= 5.427 | max= 7.499 @ w=0.0000 | loc0=True
  3) Combined (0001) Gamma + A + K spectra (D=0.06, T_K/T_G=0.110, Nk=24, dw=0.0025):
    --- mode=f0, lambda_R=0.25 ---
      [G_mod + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 2.4735 | max= 2.7681 @ w=0.0075 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 2.3752 | max= 2.4286 @ w=0.0050 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 2.5292 | max= 2.6422 @ w=0.0050 | loc0=False
        RawTB*(1,1,0.11) (fK=0.030)    | rho(0)= 2.6134 | max= 3.0606 @ w=0.0075 | loc0=False
      [G_mod + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 2.5312 | max= 2.8084 @ w=0.0075 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 2.6243 | max= 2.6553 @ w=0.0050 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 3.0072 | max= 3.0772 @ w=0.0050 | loc0=False
        RawTB*(1,1,0.11) (fK=0.197)    | rho(0)= 3.6387 | max= 3.6623 @ w=0.0025 | loc0=False
      [G_pub + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 2.0835 | max= 2.0835 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 2.0690 | max= 2.0690 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)= 2.1739 | max= 2.1739 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.077)    | rho(0)= 1.9763 | max= 1.9763 @ w=0.0000 | loc0=True
      [G_pub + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 2.1412 | max= 2.1412 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 2.3182 | max= 2.3182 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)= 2.6519 | max= 2.6519 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.398)    | rho(0)= 4.2703 | max= 4.2703 @ w=0.0000 | loc0=True
    --- mode=f0, lambda_R=0.50 ---
      [G_mod + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 1.4464 | max= 2.2416 @ w=0.0150 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.4873 | max= 1.9420 @ w=0.0150 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.5251 | max= 2.1043 @ w=0.0150 | loc0=False
        RawTB*(1,1,0.11) (fK=0.031)    | rho(0)= 1.4586 | max= 2.4432 @ w=0.0150 | loc0=False
      [G_mod + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 1.4797 | max= 2.2604 @ w=0.0150 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.6312 | max= 2.0233 @ w=0.0150 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.8012 | max= 2.2602 @ w=0.0150 | loc0=False
        RawTB*(1,1,0.11) (fK=0.197)    | rho(0)= 2.1525 | max= 2.4517 @ w=0.0150 | loc0=False
      [G_pub + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 1.6167 | max= 1.7644 @ w=0.0025 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.6209 | max= 1.7470 @ w=0.0025 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.6802 | max= 1.7918 @ w=0.0025 | loc0=False
        RawTB*(1,1,0.11) (fK=0.078)    | rho(0)= 1.5868 | max= 1.6911 @ w=0.0025 | loc0=False
      [G_pub + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 1.6500 | max= 1.7989 @ w=0.0025 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.7649 | max= 1.8960 @ w=0.0025 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.9563 | max= 2.0774 @ w=0.0025 | loc0=False
        RawTB*(1,1,0.11) (fK=0.394)    | rho(0)= 2.9294 | max= 2.9468 @ w=0.0025 | loc0=False
    --- mode=hybrid_plus, lambda_R=0.50 ---
      [G_mod + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 1.3926 | max= 2.4404 @ w=0.0200 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.4119 | max= 2.1097 @ w=0.0200 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.4297 | max= 2.3126 @ w=0.0200 | loc0=False
        RawTB*(1,1,0.11) (fK=0.031)    | rho(0)= 1.3983 | max= 2.6788 @ w=0.0200 | loc0=False
      [G_mod + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 1.4172 | max= 2.4373 @ w=0.0200 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.5182 | max= 2.0961 @ w=0.0200 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.6336 | max= 2.2865 @ w=0.0200 | loc0=False
        RawTB*(1,1,0.11) (fK=0.197)    | rho(0)= 1.8709 | max= 2.3403 @ w=0.0200 | loc0=False
      [G_pub + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 1.5861 | max= 1.7357 @ w=0.0025 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.5638 | max= 1.6910 @ w=0.0025 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.6060 | max= 1.7164 @ w=0.0025 | loc0=False
        RawTB*(1,1,0.11) (fK=0.078)    | rho(0)= 1.5024 | max= 1.6082 @ w=0.0025 | loc0=False
      [G_pub + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 1.6107 | max= 1.7613 @ w=0.0025 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.6701 | max= 1.8017 @ w=0.0025 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.8099 | max= 1.9287 @ w=0.0025 | loc0=False
        RawTB*(1,1,0.11) (fK=0.394)    | rho(0)= 2.4109 | max= 2.4141 @ w=0.0025 | loc0=False
    --- mode=e1g, lambda_R=0.50 ---
      [G_mod + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)=12.1202 | max=12.1202 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)=10.6692 | max=10.6692 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)=11.2367 | max=11.2367 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.031)    | rho(0)=12.9522 | max=12.9522 @ w=0.0000 | loc0=True
      [G_mod + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)=12.1861 | max=12.1861 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)=10.9537 | max=10.9537 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)=11.7824 | max=11.7824 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.197)    | rho(0)=12.1841 | max=12.1841 @ w=0.0000 | loc0=True
      [G_pub + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 8.3647 | max= 8.3647 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 7.7212 | max= 7.7212 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)= 7.8155 | max= 7.8155 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.078)    | rho(0)= 6.7131 | max= 6.7131 @ w=0.0000 | loc0=True
      [G_pub + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 8.4306 | max= 8.4306 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 8.0057 | max= 8.0057 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)= 8.3611 | max= 8.3611 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.394)    | rho(0)= 7.3150 | max= 7.3150 @ w=0.0000 | loc0=True
    --- mode=f0, lambda_R=1.00 ---
      [G_mod + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 0.8349 | max= 1.8109 @ w=0.0300 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 0.8923 | max= 1.6380 @ w=0.0300 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 0.8730 | max= 1.7513 @ w=0.0300 | loc0=False
        RawTB*(1,1,0.11) (fK=0.037)    | rho(0)= 0.8155 | max= 1.9040 @ w=0.0300 | loc0=False
        Exact k-TH (fK=0.077)          | rho(0)= 0.8265 | max= 1.7158 @ w=0.0300 | loc0=False
      [G_mod + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 0.8537 | max= 1.8128 @ w=0.0300 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 0.9737 | max= 1.6463 @ w=0.0300 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.0291 | max= 1.7672 @ w=0.0300 | loc0=False
        RawTB*(1,1,0.11) (fK=0.202)    | rho(0)= 1.2066 | max= 1.8084 @ w=0.0275 | loc0=False
        Exact k-TH (fK=0.426)          | rho(0)= 1.4068 | max= 1.6634 @ w=0.0275 | loc0=False
      [G_pub + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 1.0391 | max= 1.5718 @ w=0.0075 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.0527 | max= 1.5361 @ w=0.0075 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.0591 | max= 1.5281 @ w=0.0075 | loc0=False
        RawTB*(1,1,0.11) (fK=0.088)    | rho(0)= 1.0707 | max= 1.4835 @ w=0.0075 | loc0=False
        Exact k-TH (fK=0.142)          | rho(0)= 1.0664 | max= 1.4310 @ w=0.0075 | loc0=False
      [G_pub + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 1.0580 | max= 1.5901 @ w=0.0075 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.1341 | max= 1.6151 @ w=0.0075 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.2152 | max= 1.6796 @ w=0.0075 | loc0=False
        RawTB*(1,1,0.11) (fK=0.385)    | rho(0)= 1.7352 | max= 1.9703 @ w=0.0050 | loc0=False
        Exact k-TH (fK=0.595)          | rho(0)= 1.7507 | max= 1.9601 @ w=0.0075 | loc0=False
    --- mode=hybrid_plus, lambda_R=1.00 ---
      [G_mod + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 0.8545 | max= 1.8657 @ w=0.0400 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 0.9174 | max= 1.6814 @ w=0.0400 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 0.8858 | max= 1.8101 @ w=0.0400 | loc0=False
        RawTB*(1,1,0.11) (fK=0.037)    | rho(0)= 0.8266 | max= 1.9699 @ w=0.0400 | loc0=False
      [G_mod + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 0.8678 | max= 1.8588 @ w=0.0400 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 0.9750 | max= 1.6517 @ w=0.0400 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 0.9962 | max= 1.7532 @ w=0.0400 | loc0=False
        RawTB*(1,1,0.11) (fK=0.202)    | rho(0)= 1.1140 | max= 1.7309 @ w=0.0400 | loc0=False
      [G_pub + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 1.0655 | max= 1.5885 @ w=0.0075 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.0831 | max= 1.5509 @ w=0.0075 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.0781 | max= 1.5293 @ w=0.0075 | loc0=False
        RawTB*(1,1,0.11) (fK=0.088)    | rho(0)= 1.1145 | max= 1.5033 @ w=0.0075 | loc0=False
      [G_pub + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 1.0789 | max= 1.6017 @ w=0.0075 | loc0=False
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 1.1407 | max= 1.6079 @ w=0.0075 | loc0=False
        Suite5-w (fK=0.100)            | rho(0)= 1.1885 | max= 1.6387 @ w=0.0075 | loc0=False
        RawTB*(1,1,0.11) (fK=0.385)    | rho(0)= 1.5701 | max= 1.7355 @ w=0.0075 | loc0=False
    --- mode=e1g, lambda_R=1.00 ---
      [G_mod + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)=12.0909 | max=12.0909 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)=10.6589 | max=10.6589 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)=11.2108 | max=11.2108 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.037)    | rho(0)=12.6182 | max=12.6182 @ w=0.0000 | loc0=True
        Exact k-TH (fK=0.077)          | rho(0)=12.1834 | max=12.1834 @ w=0.0000 | loc0=True
      [G_mod + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)=12.1549 | max=12.1549 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)=10.9351 | max=10.9351 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)=11.7406 | max=11.7406 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.202)    | rho(0)=11.9082 | max=11.9082 @ w=0.0000 | loc0=True
        Exact k-TH (fK=0.426)          | rho(0)=10.8209 | max=10.8209 @ w=0.0000 | loc0=True
      [G_pub + A_pub + K_02]:
        DOS*T (fK=0.012)               | rho(0)= 8.2955 | max= 8.2955 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 7.6794 | max= 7.6794 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)= 7.7531 | max= 7.7531 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.088)    | rho(0)= 6.6416 | max= 6.6416 @ w=0.0000 | loc0=True
        Exact k-TH (fK=0.142)          | rho(0)= 6.3474 | max= 6.3474 @ w=0.0000 | loc0=True
      [G_pub + A_pub + K_12]:
        DOS*T (fK=0.012)               | rho(0)= 8.3594 | max= 8.3594 @ w=0.0000 | loc0=True
        Norm*(1,1,0.11) (fK=0.052)     | rho(0)= 7.9556 | max= 7.9556 @ w=0.0000 | loc0=True
        Suite5-w (fK=0.100)            | rho(0)= 8.2829 | max= 8.2829 @ w=0.0000 | loc0=True
        RawTB*(1,1,0.11) (fK=0.385)    | rho(0)= 7.2344 | max= 7.2344 @ w=0.0000 | loc0=True
        Exact k-TH (fK=0.595)          | rho(0)= 7.5261 | max= 7.5261 @ w=0.0000 | loc0=True
  4) Critical K-tunneling fraction f_K (mixing heavy 55:35 G:A with f_K*K, pure triplet f0, D=0.06):
    lr=0.25 | G_mod+A + K_02 | fK(locmax0)= 0.163 | fK(globmax0)= 0.163 | fK(rho0>rho_split)= 0.134
    lr=0.25 | G_mod+A + K_12 | fK(locmax0)= 0.169 | fK(globmax0)= 0.169 | fK(rho0>rho_split)= 0.084
    lr=0.25 | G_pub+A + K_02 | fK(locmax0)= 0.000 | fK(globmax0)= 0.000 | fK(rho0>rho_split)= 0.000
    lr=0.25 | G_pub+A + K_12 | fK(locmax0)= 0.000 | fK(globmax0)= 0.000 | fK(rho0>rho_split)= 0.000
    lr=0.50 | G_mod+A + K_02 | fK(locmax0)= 0.332 | fK(globmax0)= 0.336 | fK(rho0>rho_split)= 0.336
    lr=0.50 | G_mod+A + K_12 | fK(locmax0)= 0.440 | fK(globmax0)= 0.440 | fK(rho0>rho_split)= 0.226
    lr=0.50 | G_pub+A + K_02 | fK(locmax0)= 0.372 | fK(globmax0)= 0.372 | fK(rho0>rho_split)= 0.372
    lr=0.50 | G_pub+A + K_12 | fK(locmax0)= 0.483 | fK(globmax0)= 0.483 | fK(rho0>rho_split)= 0.483
    lr=1.00 | G_mod+A + K_02 | fK(locmax0)= 0.543 | fK(globmax0)=  NONE | fK(rho0>rho_split)= 0.891
    lr=1.00 | G_mod+A + K_12 | fK(locmax0)= 0.909 | fK(globmax0)= 0.909 | fK(rho0>rho_split)= 0.394
    lr=1.00 | G_pub+A + K_02 | fK(locmax0)= 0.682 | fK(globmax0)=  NONE | fK(rho0>rho_split)= 0.748
    lr=1.00 | G_pub+A + K_12 | fK(locmax0)= 0.947 | fK(globmax0)= 0.947 | fK(rho0>rho_split)= 0.704
  5) Gap-matched combined spectrum (Delta_max_bulk = 0.06 on every sheet, f0, lr=1.0, Nk=24):
    Sheet G_mod  (D=0.0633) | rho(0)= 0.674 | max= 2.430 @ w=0.0300 | loc0=False
    Sheet G_pub  (D=0.2253) | rho(0)= 0.712 | max= 3.003 @ w=0.0300 | loc0=False
    Sheet A_pub  (D=0.1748) | rho(0)= 0.814 | max= 2.080 @ w=0.0200 | loc0=False
    Sheet K_02   (D=0.1048) | rho(0)= 1.241 | max= 1.247 @ w=0.0100 | loc0=True
    Sheet K_12   (D=0.0404) | rho(0)= 2.609 | max= 2.609 @ w=0.0000 | loc0=True
    Gap-matched G_mod+A+K_02 DOS*T            | rho(0)=0.7346 | max=1.8661 @ w=0.0300 | loc0=False
    Gap-matched G_mod+A+K_02 Norm*(1,1,0.11)  | rho(0)=0.7698 | max=1.7469 @ w=0.0200 | loc0=False
    Gap-matched G_mod+A+K_02 RawTB*(1,1,0.11) | rho(0)=0.7363 | max=1.9539 @ w=0.0300 | loc0=False
    Gap-matched G_mod+A+K_12 DOS*T            | rho(0)=0.7511 | max=1.8628 @ w=0.0300 | loc0=False
    Gap-matched G_mod+A+K_12 Norm*(1,1,0.11)  | rho(0)=0.8412 | max=1.7785 @ w=0.0200 | loc0=False
    Gap-matched G_mod+A+K_12 RawTB*(1,1,0.11) | rho(0)=1.0982 | max=1.7141 @ w=0.0300 | loc0=False
    Gap-matched G_pub+A+K_02 DOS*T            | rho(0)=0.7574 | max=2.2118 @ w=0.0300 | loc0=False
    Gap-matched G_pub+A+K_02 Norm*(1,1,0.11)  | rho(0)=0.7878 | max=1.9479 @ w=0.0300 | loc0=False
    Gap-matched G_pub+A+K_02 RawTB*(1,1,0.11) | rho(0)=0.8291 | max=1.9304 @ w=0.0200 | loc0=False
    Gap-matched G_pub+A+K_12 DOS*T            | rho(0)=0.7739 | max=2.2085 @ w=0.0300 | loc0=False
    Gap-matched G_pub+A+K_12 Norm*(1,1,0.11)  | rho(0)=0.8591 | max=1.9760 @ w=0.0200 | loc0=False
    Gap-matched G_pub+A+K_12 RawTB*(1,1,0.11) | rho(0)=1.4907 | max=1.8479 @ w=0.0125 | loc0=False
  6) Experimental resolution Gaussian broadening (D=0.06, lr=1.0, f0, HWHM=0.006 and 0.010):
    G_mod+K_02 DOS*T            | HWHM=0.006: 0.9998 (pk 1.6159@0.0275) | HWHM=0.010: 1.0575 (pk 1.4643@0.0275)
    G_mod+K_02 Norm*(1,1,0.11)  | HWHM=0.006: 1.0594 (pk 1.4814@0.0275) | HWHM=0.010: 1.0959 (pk 1.3642@0.0275)
    G_mod+K_02 RawTB*(1,1,0.11) | HWHM=0.006: 0.9627 (pk 1.6877@0.0275) | HWHM=0.010: 1.0290 (pk 1.5178@0.0275)
    G_mod+K_12 DOS*T            | HWHM=0.006: 1.0191 (pk 1.6195@0.0275) | HWHM=0.010: 1.0762 (pk 1.4683@0.0275)
    G_mod+K_12 Norm*(1,1,0.11)  | HWHM=0.006: 1.1426 (pk 1.4968@0.0275) | HWHM=0.010: 1.1767 (pk 1.3850@0.0250)
    G_mod+K_12 RawTB*(1,1,0.11) | HWHM=0.006: 1.3146 (pk 1.6444@0.0275) | HWHM=0.010: 1.3479 (pk 1.5310@0.0225)
    G_pub+K_02 DOS*T            | HWHM=0.006: 1.3145 (pk 1.3307@0.0050) | HWHM=0.010: 1.2962 (pk 1.2962@0.0000)
    G_pub+K_02 Norm*(1,1,0.11)  | HWHM=0.006: 1.3065 (pk 1.3168@0.0050) | HWHM=0.010: 1.2833 (pk 1.2833@0.0000)
    G_pub+K_02 RawTB*(1,1,0.11) | HWHM=0.006: 1.2980 (pk 1.3009@0.0025) | HWHM=0.010: 1.2669 (pk 1.2669@0.0000)
    G_pub+K_12 DOS*T            | HWHM=0.006: 1.3338 (pk 1.3497@0.0050) | HWHM=0.010: 1.3149 (pk 1.3149@0.0000)
    G_pub+K_12 Norm*(1,1,0.11)  | HWHM=0.006: 1.3896 (pk 1.3991@0.0050) | HWHM=0.010: 1.3640 (pk 1.3640@0.0000)
    G_pub+K_12 RawTB*(1,1,0.11) | HWHM=0.006: 1.8615 (pk 1.8615@0.0000) | HWHM=0.010: 1.7989 (pk 1.7989@0.0000)
  7) Combined spectrum convergence check (Nk=24 vs Nk=36, D=0.06, lr=1.0, f0):
    Nk=24 G_mod+A+K_02 | DOS*T: 0.8349 (pk 1.8109@0.0300) | Norm: 0.8923 (pk 1.6380@0.0300)
    Nk=36 G_mod+A+K_02 | DOS*T: 0.8582 (pk 1.7932@0.0300) | Norm: 0.9214 (pk 1.6185@0.0300)
    Nk=24 G_mod+A+K_12 | DOS*T: 0.8537 (pk 1.8128@0.0300) | Norm: 0.9737 (pk 1.6463@0.0300)
    Nk=36 G_mod+A+K_12 | DOS*T: 0.8778 (pk 1.7946@0.0300) | Norm: 1.0059 (pk 1.6288@0.0275)
    Nk=24 G_pub+A+K_02 | DOS*T: 1.0391 (pk 1.5718@0.0075) | Norm: 1.0527 (pk 1.5361@0.0075)
    Nk=36 G_pub+A+K_02 | DOS*T: 1.0567 (pk 1.5745@0.0075) | Norm: 1.0772 (pk 1.5328@0.0075)
    Nk=24 G_pub+A+K_12 | DOS*T: 1.0580 (pk 1.5901@0.0075) | Norm: 1.1341 (pk 1.6151@0.0075)
    Nk=36 G_pub+A+K_12 | DOS*T: 1.0763 (pk 1.5934@0.0075) | Norm: 1.1617 (pk 1.6142@0.0075)
  8) Gap-scale invariance check (D=0.03, 0.06, 0.10 with eta/D=0.0667, lr=1.0, f0, Norm*(1,1,0.11)):
    D=0.03 (eta=0.0020) G_mod+A+K_12 | rho(0)=0.9691 | max=1.6538 @ w=0.0150 (w/D=0.500)
    D=0.03 (eta=0.0020) G_pub+A+K_12 | rho(0)=1.1302 | max=1.6297 @ w=0.0037 (w/D=0.125)
    D=0.06 (eta=0.0040) G_mod+A+K_12 | rho(0)=0.9737 | max=1.6463 @ w=0.0300 (w/D=0.500)
    D=0.06 (eta=0.0040) G_pub+A+K_12 | rho(0)=1.1341 | max=1.6151 @ w=0.0075 (w/D=0.125)
    D=0.10 (eta=0.0067) G_mod+A+K_12 | rho(0)=0.9777 | max=1.6477 @ w=0.0458 (w/D=0.458)
    D=0.10 (eta=0.0067) G_pub+A+K_12 | rho(0)=1.1370 | max=1.5962 @ w=0.0125 (w/D=0.125)

==============================================================================
SUITE 4: MICROSCOPIC GL C1, SELF-CONSISTENT CHIRAL WALL & TETRACRITICAL POINT
==============================================================================
  Band-projected C1 = (K2+K3)/(2K1) across UPt3 Fermi surfaces:
    Gamma-FS (mu=10,a=2) | E1g=+0.963 | E2u_f=-0.177 | E2u_ss=+0.836 | E2u_fd=-0.200 | E1u=+0.667
    Gamma-FS (mu=16,a=2) | E1g=+1.007 | E2u_f=-0.038 | E2u_ss=+0.997 | E2u_fd=-0.039 | E1u=+0.997
    Gamma-FS (pub a=0)   | E1g=+1.008 | E2u_f=-0.031 | E2u_ss=  N/A  | E2u_fd=-0.031 | E1u=+0.983
    A-FS (Yanase pub)    | E1g=+0.992 | E2u_f=-0.058 | E2u_ss=+0.968 | E2u_fd=-0.116 | E1u=+0.950
    K-FS (Yanase a=0.2)  | E1g=+0.988 | E2u_f=+0.619 | E2u_ss=+0.989 | E2u_fd=+0.657 | E1u=+0.988
    K-FS (strong a=1.2)  | E1g=+0.761 | E2u_f=+0.751 | E2u_ss=+0.768 | E2u_fd=+0.738 | E1u=+0.708
    Cylindrical          | E1g=+0.998 | E2u_f=-0.060 | E2u_ss=+0.998 | E2u_fd=-0.068 | E1u=+0.996
  C1 grid convergence (Gamma-FS E1g): (48,96)=+0.9560, (64,128)=+0.9477, diff=0.0083
  Multi-sheet E2u cancellation: C1_heavy=-0.130, C1_pos=+0.793 -> exact zero at w_pos=0.140; |Delta B_SQUID|<=1.5 uT window: w_pos in [0.040, 0.265]
  Full 4x4 Matsubara Gor'kov Gamma-FS check: E1g=+0.9173, E2u_f=-0.1960, E2u_ss=+0.6939
  Self-consistent nonlinear 6-ODE GL+Maxwell chiral wall (kappa=(lam_p/xi)(1+C1), beta2/beta1=0.54, z=1.8 um, L=1200 xi0):
    C1=+1.000 | NL_corr=13.4% | B_bulk(900)=222.7 uT | SQUID(900/750)=7.13/7.95 uT | gamma(250mK)=3.92e-06 J/m^2
    C1=+0.950 | NL_corr=13.4% | B_bulk(900)=217.0 uT | SQUID(900/750)=6.95/7.75 uT | gamma(250mK)=3.97e-06 J/m^2
    C1=+0.500 | NL_corr=13.2% | B_bulk(900)=148.8 uT | SQUID(900/750)=4.78/5.34 uT | gamma(250mK)=4.52e-06 J/m^2
    C1=+0.115 | NL_corr=13.2% | B_bulk(900)= 46.1 uT | SQUID(900/750)=1.49/1.66 uT | gamma(250mK)=5.24e-06 J/m^2
    C1=+0.100 | NL_corr=13.2% | B_bulk(900)= 40.6 uT | SQUID(900/750)=1.31/1.46 uT | gamma(250mK)=5.28e-06 J/m^2
    C1=-0.093 | NL_corr=13.2% | B_bulk(900)= 45.8 uT | SQUID(900/750)=1.48/1.65 uT | gamma(250mK)=5.24e-06 J/m^2
    C1=-0.150 | NL_corr=13.2% | B_bulk(900)= 78.8 uT | SQUID(900/750)=2.54/2.84 uT | gamma(250mK)=5.02e-06 J/m^2
    C1=+0.000 | NL_corr= 0.0% | B_bulk(900)=  0.0 uT | SQUID(900/750)=0.00/0.00 uT | gamma(250mK)=5.53e-06 J/m^2
  Domain-wall BVP convergence: SQUID(L=1000)=7.1289 uT, SQUID(L=1400)=7.1292 uT, diff=3.14e-04
  Exact H||c bulk tetracritical-point avoided crossing (N_LL=30, Delta_Tc=50 mK; cross-checked real vs chiral):
    C1=+0.00 | Delta_T_rep / Delta_Tc = 0.0000 ( 0.00 mK) [|chiral-real|=2.2e-16]
    C1=+0.10 | Delta_T_rep / Delta_Tc = 0.0278 ( 1.39 mK) [|chiral-real|=1.3e-15]
    C1=-0.10 | Delta_T_rep / Delta_Tc = 0.0414 ( 2.07 mK) [|chiral-real|=3.1e-15]
    C1=-0.15 | Delta_T_rep / Delta_Tc = 0.1029 ( 5.15 mK) [|chiral-real|=0.0e+00]
    C1=+0.20 | Delta_T_rep / Delta_Tc = 0.0921 ( 4.60 mK) [|chiral-real|=3.6e-15]
    C1=+0.50 | Delta_T_rep / Delta_Tc = 0.3326 (16.63 mK) [|chiral-real|=1.9e-15]
    C1=+0.95 | Delta_T_rep / Delta_Tc = 0.5626 (28.13 mK) [|chiral-real|=4.4e-16]
    C1=+1.00 | Delta_T_rep / Delta_Tc = 0.5778 (28.89 mK) [|chiral-real|=4.4e-16]
  Sensitivity at C1=0.95 (E1g): Delta_T_rep(eps_g=0.15/0.25/0.33/0.40) = 39.65 / 32.45 / 28.13 / 25.72 mK (all >> 13 mK expt resolution)

==============================================================================
SUITE 5: MULTI-SHEET PAULI-LIMITING FIELD-FITNESS AUDIT (NODE ANTI-CORRELATION)
==============================================================================
  Gamma-FS (mu=10, a=2)    | <sin^2 th>_FS = 0.4601 | <sin^2 th>_E1g = 0.8771 | E1g H_P^par/H_P^perp = 1.324
  Gamma-FS (mu=16, a=2)    | <sin^2 th>_FS = 0.9946 | <sin^2 th>_E1g = 0.9971 | E1g H_P^par/H_P^perp = 1.412
  Gamma-FS (pub a=0)       | <sin^2 th>_FS = 1.0000 | <sin^2 th>_E1g = 1.0000 | E1g H_P^par/H_P^perp = 1.414
  A-FS (Yanase pub a=2)    | <sin^2 th>_FS = 0.8060 | <sin^2 th>_E1g = 0.9512 | E1g H_P^par/H_P^perp = 1.379
  K-FS (Yanase pub a=0.2)  | <sin^2 th>_FS = 0.5072 | <sin^2 th>_E1g = 0.5166 | E1g H_P^par/H_P^perp = 1.016
  K-FS (strong a=1.2)      | <sin^2 th>_FS = 0.1694 | <sin^2 th>_E1g = 0.1129 | E1g H_P^par/H_P^perp = 0.475
  Multi-sheet E1g [strong-SOC K (a=1.2), G(mu=10)] (w=0.55,0.35,0.10) -> H_P^par/H_P^perp = 1.286 (wrong sign vs 0.75)
  Multi-sheet E1g [strong-SOC K (a=1.2), G(mu=10)] (w=0.40,0.50,0.10) -> H_P^par/H_P^perp = 1.294 (wrong sign vs 0.75)
  Multi-sheet E1g [strong-SOC K (a=1.2), G(mu=10)] (w=0.00,1.00,0.00) -> H_P^par/H_P^perp = 1.379 (wrong sign vs 0.75)
  Multi-sheet E1g [Yanase pub K (a=0.2), G(pub a=0)] (w=0.55,0.35,0.10) -> H_P^par/H_P^perp = 1.367 (wrong sign vs 0.75)
  Multi-sheet E1g [Yanase pub K (a=0.2), G(pub a=0)] (w=0.40,0.50,0.10) -> H_P^par/H_P^perp = 1.362 (wrong sign vs 0.75)
  Multi-sheet E1g [Yanase pub K (a=0.2), G(pub a=0)] (w=0.00,1.00,0.00) -> H_P^par/H_P^perp = 1.379 (wrong sign vs 0.75)

==============================================================================
SUITE 6: APPLES-TO-APPLES SAME-SHEET (0001) STM ZEEMAN AUDIT
==============================================================================
  --- Same-sheet comparison on K-FS strong SOC (1,-1,0.4,1.2,-5.2) (D=0.06, lam_R=0.5, hz=0.015, hx=sqrt(2)*hz) ---
    f0  Nk=16 | B=0: rho(0)= 5.023 (pk= 5.023@0.000) | H||c: rho(0)=0.745 (pk=5.096@0.015) | H_perp: rho(0)= 5.024 (pk= 5.024@0.000)
    f0  Nk=24 | B=0: rho(0)= 5.092 (pk= 5.092@0.000) | H||c: rho(0)=0.751 (pk=5.096@0.015) | H_perp: rho(0)= 5.094 (pk= 5.094@0.000)
    ss  Nk=16 | B=0: rho(0)= 3.775 (pk= 3.775@0.000) | H||c: rho(0)=0.571 (pk=3.285@0.015) | H_perp: rho(0)= 3.775 (pk= 3.775@0.000)
    ss  Nk=24 | B=0: rho(0)= 3.803 (pk= 3.803@0.000) | H||c: rho(0)=0.576 (pk=3.321@0.015) | H_perp: rho(0)= 3.804 (pk= 3.804@0.000)
    e1g Nk=16 | B=0: rho(0)= 7.676 (pk= 7.676@0.000) | H||c: rho(0)=0.678 (pk=3.988@0.015) | H_perp: rho(0)= 4.037 (pk= 4.109@0.003)
    e1g Nk=24 | B=0: rho(0)= 7.650 (pk= 7.650@0.000) | H||c: rho(0)=0.678 (pk=3.989@0.015) | H_perp: rho(0)= 4.059 (pk= 4.125@0.003)
  --- Same-sheet comparison on K-FS Yanase pub (1,-1,0.4,0.2,-5.2) (D=0.06, lam_R=0.5, hz=0.015, hx=sqrt(2)*hz) ---
    f0  Nk=24 | B=0: rho(0)= 2.330 (pk= 2.330@0.000) | H||c: rho(0)=0.642 (pk=2.124@0.015) | H_perp: rho(0)= 2.353 (pk= 2.353@0.000)
    ss  Nk=24 | B=0: rho(0)= 1.654 (pk= 1.654@0.000) | H||c: rho(0)=0.924 (pk=1.455@0.015) | H_perp: rho(0)= 1.665 (pk= 1.665@0.000)
    e1g Nk=24 | B=0: rho(0)= 2.193 (pk= 2.193@0.000) | H||c: rho(0)=0.888 (pk=1.613@0.015) | H_perp: rho(0)= 0.870 (pk= 1.411@0.012)
  --- Same-sheet comparison on Gamma-FS (1,4,1,2.0,10.0) (D=0.06, lam_R=0.5, hz=0.015, hx=sqrt(2)*hz) ---
    f0  Nk=16 | B=0: rho(0)= 1.409 (pk= 3.140@0.015) | H||c: rho(0)=0.535 (pk=3.430@0.021) | H_perp: rho(0)= 1.411 (pk= 3.140@0.015)
    ss  Nk=16 | B=0: rho(0)= 1.475 (pk= 1.818@0.009) | H||c: rho(0)=0.736 (pk=1.967@0.015) | H_perp: rho(0)= 1.476 (pk= 1.818@0.009)
    e1g Nk=16 | B=0: rho(0)=16.182 (pk=16.182@0.000) | H||c: rho(0)=1.252 (pk=7.951@0.015) | H_perp: rho(0)= 0.763 (pk= 7.103@0.021)
  --- Same-sheet comparison on Gamma-FS (1,4,1,1.0,10.0) (D=0.06, lam_R=0.5, hz=0.015, hx=sqrt(2)*hz) ---
    f0  Nk=16 | B=0: rho(0)= 1.177 (pk= 3.368@0.015) | H||c: rho(0)=0.511 (pk=3.633@0.021) | H_perp: rho(0)= 1.177 (pk= 3.367@0.015)
    ss  Nk=16 | B=0: rho(0)= 1.290 (pk= 1.417@0.003) | H||c: rho(0)=0.870 (pk=1.403@0.015) | H_perp: rho(0)= 1.290 (pk= 1.417@0.003)
    e1g Nk=16 | B=0: rho(0)=17.831 (pk=17.831@0.000) | H||c: rho(0)=1.335 (pk=8.670@0.015) | H_perp: rho(0)= 0.701 (pk= 8.641@0.021)
  --- Same-sheet comparison on A-FS Yanase pub (1,-4,1,2.0,12.0) (D=0.06, lam_R=0.5, hz=0.015, hx=sqrt(2)*hz) ---
    f0  Nk=16 | B=0: rho(0)= 1.580 (pk= 1.580@0.000) | H||c: rho(0)=0.865 (pk=1.394@0.015) | H_perp: rho(0)= 1.577 (pk= 1.577@0.000)
    ss  Nk=16 | B=0: rho(0)= 1.218 (pk= 1.218@0.000) | H||c: rho(0)=0.960 (pk=1.106@0.015) | H_perp: rho(0)= 1.214 (pk= 1.214@0.000)
    e1g Nk=16 | B=0: rho(0)= 6.095 (pk= 6.095@0.000) | H||c: rho(0)=0.741 (pk=3.004@0.015) | H_perp: rho(0)= 1.479 (pk= 2.313@0.021)

==============================================================================
ALL VERIFICATION SUITES (1-6, INCLUDING 3B) PASSED CLEANLY in 71.05 s!
==============================================================================
```

## Sources

Every source listed below was directly downloaded, opened, and verified from its primary arXiv LaTeX/PDF source:

1. G. J. McMullan, P. M. C. Rourke, M. R. Norman, A. D. Huxley, N. Doiron-Leyraud, J. Flouquet, G. G. Lonzarich, A. McCollam, and S. R. Julian, *The Fermi surface and f-valence electron count of UPt$_3$*, New J. Phys. **10**, 053029 (2008). [arXiv:0803.1155](https://arxiv.org/abs/0803.1155)
2. C. Pfleiderer, *Superconducting phases of $f$-electron compounds*, Rev. Mod. Phys. **81**, 1551–1624 (2009), Sec. V.1.1. [arXiv:0905.2625](https://arxiv.org/abs/0905.2625)
3. J. A. Sauls, *The Order Parameter for the Superconducting Phases of UPt$_3$*, Adv. Phys. **43**, 113–141 (1994). [arXiv:1812.09984](https://arxiv.org/abs/1812.09984)
4. G. R. Stewart, *Unconventional Superconductivity*, Adv. Phys. **66**, 75–196 (2017), Sec. 4.2.3 (Sec. 4.2.4 in arXiv preprint). [arXiv:1705.05593](https://arxiv.org/abs/1705.05593)
5. Y. Machida, A. Itoh, Y. So, K. Izawa, Y. Haga, E. Yamamoto, N. Kimura, Y. Onuki, Y. Tsutsumi, and K. Machida, *Twofold spontaneous symmetry breaking in a heavy fermion superconductor UPt$_3$*, Phys. Rev. Lett. **108**, 157002 (2012). [arXiv:1107.3082](https://arxiv.org/abs/1107.3082)
6. Y. Tsutsumi, K. Machida, T. Ohmi, and M. Ozaki, *A Spin Triplet Superconductor UPt$_3$*, J. Phys. Soc. Jpn. **81**, 074717 (2012). [arXiv:1202.1894](https://arxiv.org/abs/1202.1894)
7. S. Kittaka, K. An, T. Sakakibara, Y. Haga, E. Yamamoto, N. Kimura, Y. Onuki, and K. Machida, *Anomalous Field-Angle Dependence of the Specific Heat of Heavy-Fermion Superconductor UPt$_3$*, J. Phys. Soc. Jpn. **82**, 024707 (2013). [arXiv:1212.3038](https://arxiv.org/abs/1212.3038)
8. P. Goswami and A. H. Nevidomskyy, *Topological Weyl Superconductor to Diffusive Thermal Hall Metal Crossover in the $B$-Phase of UPt$_3$*, Phys. Rev. B **92**, 214504 (2015). [arXiv:1403.0924](https://arxiv.org/abs/1403.0924)
9. S. Kobayashi, Y. Tanaka, and M. Sato, *Fragile surface zero-energy flat bands in three-dimensional chiral superconductors*, Phys. Rev. B **92**, 214514 (2015). [arXiv:1510.01411](https://arxiv.org/abs/1510.01411)
10. Y. Yanase, *Nonsymmorphic Weyl superconductivity in UPt$_3$ based on $E_{2u}$ representation*, Phys. Rev. B **94**, 174502 (2016). [arXiv:1606.08563](https://arxiv.org/abs/1606.08563)
11. S. Kobayashi, Y. Yanase, and M. Sato, *Topologically stable gapless phases in nonsymmorphic superconductors*, Phys. Rev. B **94**, 134512 (2016). [arXiv:1607.01862](https://arxiv.org/abs/1607.01862)
12. T. Nomoto and H. Ikeda, *Exotic multi-gap structure in UPt$_3$ unveiled by the first-principles analysis*, Phys. Rev. Lett. **117**, 217002 (2016). [arXiv:1607.02708](https://arxiv.org/abs/1607.02708)
13. F. Lambert, A. Akbari, P. Thalmeier, and I. Eremin, *Surface state tunneling signatures in two-component superconductor UPt$_3$*, Phys. Rev. Lett. **118**, 087004 (2017). [arXiv:1608.07946](https://arxiv.org/abs/1608.07946)
14. S. Tamura, S. Kobayashi, L. Bo, and Y. Tanaka, *Theory of surface Andreev bound states and tunneling spectroscopy in three-dimensional chiral superconductors*, Phys. Rev. B **95**, 104511 (2017). [arXiv:1610.09634](https://arxiv.org/abs/1610.09634)
15. W. J. Gannon, W. P. Halperin, M. R. Eskildsen, P. Dai, U. B. Hansen, K. Lefmann, and A. Stunault, *Spin Susceptibility of the Topological Superconductor UPt$_3$ from Polarized Neutron Diffraction*, Phys. Rev. B **96**, 041111(R) (2017). [arXiv:1705.08098](https://arxiv.org/abs/1705.08098)
16. Y. Yanase and K. Shiozaki, *Möbius topological superconductivity in UPt$_3$*, Phys. Rev. B **95**, 224514 (2017). [arXiv:1706.09614](https://arxiv.org/abs/1706.09614)
17. Z. Wang, J. Berlinsky, G. Zwicknagl, and C. Kallin, *Intrinsic ac anomalous Hall effect of nonsymmorphic chiral superconductors with an application to UPt$_3$*, Phys. Rev. B **96**, 174511 (2017). [arXiv:1708.09781](https://arxiv.org/abs/1708.09781)
18. C. Triola and A. M. Black-Schaffer, *Odd-frequency pairing and Kerr effect in the heavy-fermion superconductor UPt$_3$*, Phys. Rev. B **97**, 064505 (2018). [arXiv:1712.03021](https://arxiv.org/abs/1712.03021)
19. S. Sumita and Y. Yanase, *Unconventional superconducting gap structure protected by space group symmetry*, Phys. Rev. B **97**, 134512 (2018). [arXiv:1801.03293](https://arxiv.org/abs/1801.03293)
20. K. E. Avers, W. J. Gannon, S. J. Kuhn, W. P. Halperin, J. A. Sauls, L. DeBeer-Schmitt, C. D. Dewhurst, J. Gavilano, G. Nagy, U. Gasser, and M. R. Eskildsen, *Vortex lattices and broken time reversal symmetry in the topological superconductor UPt$_3$*, Nat. Phys. **16**, 531–535 (2020). [arXiv:1812.05690](https://arxiv.org/abs/1812.05690)
21. K. E. Avers, W. J. Gannon, A. W. D. Leishman, L. DeBeer-Schmitt, W. P. Halperin, and M. R. Eskildsen, *Effects of the order parameter anisotropy on the vortex lattice in UPt$_3$*, Front. Electron. Mater. **2**, 878308 (2022). [arXiv:2202.08878](https://arxiv.org/abs/2202.08878)
22. H. G. Suh, Y. Yu, T. Shishidou, M. Weinert, P. M. R. Brydon, and D. F. Agterberg, *Superconductivity of anomalous pseudospin*, Phys. Rev. Research **5**, 033204 (2023). [arXiv:2301.11458](https://arxiv.org/abs/2301.11458)
23. T. Bernat, J. S. Meyer, and M. Houzet, *Paramagnetic limit of spin-triplet superconductors*, Phys. Rev. B **110**, 214518 (2024). [arXiv:2407.12698](https://arxiv.org/abs/2407.12698)
24. P. García-Campos, V. O. Dolocan, M.-K. Arfaoui, D. Aoki, A. D. Huxley, and K. Hasselbach, *Visualization of vortex sheets and half quantum vortices in the chiral odd-parity superconductor UPt$_3$*, arXiv (Dec 2025; updated Jul 2026). [arXiv:2512.03908](https://arxiv.org/abs/2512.03908)
25. R. Bisset, L. C. Rhodes, H. Decitre, M. J. Neat, A. Maldonado, A. Huxley, C. A. Marques, and P. Wahl, *Determining the superconducting order parameter of UPt$_3$ using scanning tunneling microscopy*, arXiv (Dec 2025). [arXiv:2512.15845](https://arxiv.org/abs/2512.15845)

## Comparison with known results

- **Earlier Physics Commons submissions on PC-2064:** A direct query of the `OpenRSI-Foundation/physics-commons` issue tracker confirms that issue `#11692` is the sole submission for PC-2064 (PC-002064). Across two review rounds on `#11692`, three overclaims from the initial draft have been rigorously audited and withdrawn: (i) Round 1 withdrew heavy-sheet staggered-singlet $\hat{\Delta}_{ss}$ protection (Suite 2) and the cross-sheet Zeeman parity discriminant (Suite 6); (ii) Round 2 (this revision) computes the full combined $(\Gamma + A + K)$ $(0001)$ multi-sheet spectrum (Suite 3B), withdraws the claim that $K$-pocket protection makes $E_{2u}$ compatible with the observed zero-bias peak of `2512.15845`, limits the $(0001)$ positive finding strictly to the single-sheet $K$-pocket exception (explicitly noting the dHvA debate over the existence of the band-3 $K$-pockets in `1706.09614` and `0803.1155`), and fixes the earlier band mislabeling (`bands 4 and 5` $\to$ subsidiary $K$ pockets of `band 3`).
- **Vs. Bisset et al. (Dec 2025, `2512.15845`) & Kobayashi, Tanaka & Sato (2015, `1510.01411`):** Bisset et al. observed a shallow ($\sim 15\%$) gap $2\Delta \approx 280\,\mu\text{eV}$ with a $(0001)$ ZBCP at $40\,\text{mK}$ suppressed above $1.0\text{–}1.25\,\text{T}$ ($B\parallel c$) and excluded $E_{2u}$ via a single-band symmorphic $P6/mmm$ model citing `1510.01411`. **What is new and precisely delimited:** We prove that while the single-band symmorphic exclusion does not automatically apply to an isolated $K$-point pocket under $P6_3/mmc$ $C_{3v}$ Rashba cancellation + bulk Kane–Mele Ising locking (Suite 3A), explicitly summing $\Gamma + A + K$ with Tersoff–Hamann weights ($T_K/T_\Gamma = 0.110$, tested across five weighting schemes, Suite 3B) shows that pure-triplet $E_{2u}$ *still* splits to $\omega \approx 0.0275\text{–}0.0300$ on `G_mod` (and $\omega = 0.0200\text{–}0.0300$ on gap-matched `G_pub`) at $\lambda_R = 1.0t$—or leaves only a weak near-zero split feature at $\omega = 0.0050\text{–}0.0075$ on unscaled `G_pub`—requiring an anomalously large $K$-pocket tunneling share $f_K \gtrsim 0.33\text{–}0.95$ (at $\lambda_R = 0.5\text{–}1.0t$) to preserve an unsplit peak at $\omega = 0$, whereas $E_{1g}$ retains a sharp combined peak ($6.35\text{–}12.95$) everywhere. Thus the $(0001)$ STM ZBCP remains a genuine open challenge for bulk $E_{2u}$.
- **Vs. McMullan et al. (2008, `0803.1155`), Yanase (2016, `1606.08563`), Yanase & Shiozaki (2017, `1706.09614`), & Nomoto & Ikeda (2016, `1607.02708`):** Those works mapped UPt$_3$'s 5-band itinerant Fermi surface (with band-3 subsidiary $K$-pockets whose dHvA signature $\kappa$ remains ambiguous relative to $\epsilon$ of band 4), bulk Weyl/nodal-ring topology, $(100)$ Möbius cones, and multi-band $j=5/2$ vertical line nodes (reconciling Machida `1107.3082` twofold $\kappa(\phi)$ with Kittaka `1212.3038` isotropic $C(\phi)$), but did not compute multi-sheet $(0001)$ surface Andreev spectra under Rashba SOC or the multi-sheet GL $C_1$ sign dichotomy and cancellation window.
- **Vs. Sauls (1994, `1812.09984`), Stewart (2017, `1705.05593`), & García-Campos et al. (Dec 2025/Jul 2026, `2512.03908`):** Sauls derived $C_1(E_{1g}) \simeq 1$ and $C_1(E_{2u}) \simeq 0$ on a cylindrical FS and noted the $\approx 13\,\text{mK}$ tetracritical-point resolution; García-Campos et al. observed B-phase HQVs/vortex sheets ($\beta_2/\beta_1 = 0.54$, $\gamma_{\mathrm{expt}} = 5\times 10^{-6}\,\text{J m}^{-2}$) and estimated $\Delta B_{\mathrm{bulk}} \approx 250\,\mu\text{T}$ ($\sim 8\,\mu\text{T}$ at $z = 1.8\,\mu\text{m}$) at $C_1 \sim 1$ via a constant-$\rho(\theta)$ London formula vs. their $\pm 1.5\,\mu\text{T}$ null bound (noting the surface-screening caveat). **What is new:** We compute $C_1$ across the multi-sheet nonsymmorphic $P6_3/mmc$ model (including published $\alpha=0$ $\Gamma$-FS and $4\times 4$ Matsubara Gor'kov cross-check), solve the self-consistent nonlinear 6-ODE GL+Maxwell domain-wall BVP ($13.2\%\text{–}13.4\%$ nonlinear core reduction, $\Delta B_{\mathrm{SQUID}} = 6.95\text{–}7.95\,\mu\text{T}$ for $E_{1g}$ under Approximation (i), $\gamma_{\mathrm{wall}} = 5.02\text{–}5.53\times 10^{-6}\,\text{J m}^{-2}$ for $|C_1|\le 0.15$), and compute the exact surface-screening-independent bulk $\mathbf{H}\parallel c$ Landau-level avoided crossing ($\Delta T_{\mathrm{rep}} = 28.13\text{–}28.89\,\text{mK}$ for $E_{1g}$ vs. $\le 1.39\text{–}2.07\,\text{mK}$ for $|C_1^{\mathrm{tot}}| \le 0.10$, verified in real and chiral bases to $10^{-15}$).
- **Vs. Suh et al. (2023, `2301.11458`) & Bernat, Meyer & Houzet (2024, `2407.12698`):** Suh et al. showed that anomalous pseudospin suppresses $\tilde{g}_\perp$ on $k_z = \pi/c$ of the $A$-FS. **What is new:** We prove the **node-protection anti-correlation** for $E_{1g}$: because $\Delta_{E_{1g}} \propto \sin(k_z)$ vanishes on $k_z = \pi/c$, gap weighting drives $\langle\sin^2\theta\rangle_{E_{1g}}$ on the $A$-FS *up* from $0.8060$ to $0.9512$, forcing $(H_P^\parallel/H_P^\perp)_{E_{1g}} = 1.286\text{–}1.379 > 1$ across all realistic sheet weights and both published and strong-SOC parameter sets (opposite to observed $0.75$), whereas all three $k_z$-odd $E_{2u}$ channels project strictly to $\tilde{\mathbf{d}}\parallel\hat{c}$ with zero in-plane paramagnetic pair breaking across all sheets within the pure $\tilde{\mathbf{d}}\parallel\hat{c}$ manifold.
