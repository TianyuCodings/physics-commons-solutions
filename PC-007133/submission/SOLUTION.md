## Result

We address the upstream magnetization-regulation question of **PC-007133** (`PC-7133`) and quantify the coupled impact of pair feedback and strong hadronic losses on reconnection dynamics, ion distributions, and neutrino spectra by combining five analytical theorems (including covariant pitch-angle-preserving synchrotron + inverse-Compton cooling, grid-free QED crossing-symmetry bounds, and linearized distributed-delay stability) with a conservative two-zone slab radiative-transfer and kinetic leptohadronic cascade solver benchmarked against published M87* and AGN-corona parameters.

1. **Cascade pairs do not regulate the upstream hot magnetization $\sigma_{h,\rm eff}$ down to the transrelativistic $\mathcal{O}(1)$ regime within macroscopic ion-scale relativistic hadronic reconnection slabs ($H \ge y_{\rm cap} \equiv \beta_{\rm in} L$, $\kappa_{\rm up} \le \kappa_{\rm in}$, $f_{\rm cas} \le 0.25$, $\beta_{\rm in} \simeq 0.1$) across the explicitly bounded soft-to-hard X-ray parameter domains analyzed below.** Four coupled barriers restrict Bethe–Heitler (BH) and photomeson ($p\gamma$) cascade pairs even when homogeneous one-zone calculations yield large local pair enrichment ($n_\pm / n_{\pm,0} \sim 560\text{--}707$ or $\tau_T \sim 1\text{--}28$):
   - **Cross-section hierarchy & two-zone slab trapping (Theorem 1):** The peak isotropic Breit–Wheeler cross section ($\sigma_{\gamma\gamma}^{\max} = 0.2123\,\sigma_T = 1.412 \times 10^{-25}\,\mathrm{cm}^2$) exceeds the effective $p\gamma$ cross section ($\langle\sigma\kappa\rangle_{p\gamma} = 62.1\,\mu\mathrm{b}$ at $\eta = 10\eta_0$) by $2275\times$ and the peak BH energy-loss cross section ($\hat{\sigma}_{\rm BH}^{\max} = 0.73\,\mu\mathrm{b}$) by $1.93 \times 10^5\times$. Any radiation field dense enough for efficient hadronic losses ($f_{p\gamma}$ or $f_{\rm BH} \gtrsim 0.1$) makes an ion-scale layer ($H \ge y_{\rm cap}$, $\alpha = \frac{\kappa_{\rm up}}{\kappa_{\rm in}}\frac{y_{\rm cap}}{H} \le 1$) optically thick ($\tau_{\gamma\gamma}^{\rm in} \gg 1$) to near-threshold VHE cascade photons, trapping their pairs inside the layer. Single-energy upstream deposition peaks inside a narrow optical-depth window ($\tau_{\rm in} \simeq 0.42\text{--}0.59$) at $f_{\rm up,N}^{\rm box} \le 0.3348$ (box capture) and $f_{\rm up,N}^{\rm ball} \le 0.3292$ (ballistic capture).
   - **Covariant pitch-angle-preserving synchrotron cooling ceiling & 1D-cooled annihilation floor (repaired Theorem 2a–c):**
     - In a magnetically dominated upstream ($U_{\rm rad} \ll U_B$) without pitch-angle scattering, Landau–Lifshitz synchrotron radiation reaction in a uniform field $\mathbf{B}_0$ conserves parallel velocity $v_\parallel = \beta_0 c \cos\alpha_0$ identically, so newborn pairs cool to $\gamma_\parallel(\mu_0) = (1 - \beta_0^2 \mu_0^2)^{-1/2}$ rather than to $1$. Consequently, the previous vanishing $\mathcal{O}(\frac{\alpha}{\gamma_0\ell_{\rm up}}\ln\frac{\gamma_0\ell_{\rm up}}{\alpha})$ hot-enthalpy bound does not hold without pitch-angle scattering (nor can fast scattering be assumed in a laminar $\sigma_h > 1$ upstream, where the cooled 1D distribution $f(u_\parallel) \propto (1+u_\parallel^2)^{-3/2}$ is both Penrose-stable and firehose-stable). Instead, as $\ell_B \to \infty$ at $U_{\rm rad} = 0$, the hot-enthalpy transfer fraction $\mathcal{E}_{\rm hot}$ saturates at a finite, non-vanishing parallel-streaming residual $\mathcal{O}(c_{\rm res}/\gamma_0)$ that scales identically to cold pair rest mass ($c_{\rm res} \to \frac{7\pi}{12} - 1 = 0.8326$ for isotropic-equivalent enthalpy $H_{\rm iso}$; $c_{\rm res} \to \frac{3\pi}{4} - 1 = 1.3562$ for the gyrotropic Alfvén-speed enthalpy $H_\parallel = e + P_\parallel$). Theorem 2a establishes a two-term upper bound valid for all $\tau_{\rm in}, \ell_B > 0$ and $\gamma_0 > 1$:
       $$\mathcal{E}_{\rm hot}(\tau_{\rm in}, \gamma_0; \ell_B, \alpha) \le \frac{c_{\rm res}(\gamma_0)}{\gamma_0}\,f_{\rm up, N}^{\rm ball}\!\left(\tau_{\rm in}; \frac{\alpha}{\beta_0}\right) + c_{\rm tr}\sup_{t > 0}\!\left\{\frac{1 - e^{-t}}{t}\int_0^1 d\mu_0\,\Big[1 - e^{-X_\parallel(\mu_0)t} + X_\parallel(\mu_0)t\,E_1\!\big(X_\parallel(\mu_0)t\big)\Big]\right\},$$
       with $X_\parallel(\mu_0) = \frac{\alpha}{2\gamma_0\ell_B(1 - \beta_0^2\mu_0^2)}$ ($c_{\rm tr} = 5/3$ for $H_{\rm iso}$, $2$ for $H_\parallel$). At $\gamma_0 = 100, \ell_B = 1000$, numerical maximization gives $\mathcal{E}_{\rm hot} = 1.934\times 10^{-3}$ ($H_{\rm iso}$, bound $3.011\times 10^{-3}$) and $3.150\times 10^{-3}$ ($H_\parallel$, bound $4.776\times 10^{-3}$), whereas the old fast-scattering bound ($1.331\times 10^{-4}$) holds only when isotropic IC ($\ell_{\rm rad,Th} \gg 1$) or external pitch-angle scattering ($\nu_{\rm scatt} \gg \nu_{\rm syn}$) damps $v_\parallel$.
     - **1D-cooled vs. cold-isotropic Riccati annihilation floor (Theorem 2c):** Dropping the cold-pair assumption for $U_{\rm rad} \ll U_B$, pairs cooled onto the 1D parallel-streaming manifold ($\beta_\parallel$ uniform on $[-\beta_0, \beta_0]$) still annihilate via the Dirac–Møller invariant rate at $a_{\rm ann}^{\rm 1D} = \eta_{\rm ann}^{\rm 1D} a_{\rm ann}^{\rm cold}$ with $\eta_{\rm ann}^{\rm 1D} \ge 0.80723$ for all $\gamma_0 > 1$. Together with an explicit $\mathcal{O}(\ell_B^{-1/4})$ cooling-boundary-layer correction for $\ell_B \gg 1$, the 1D advective-annihilation Riccati comparison theorem gives spectrum-independent no-scattering floors:
       $$\sigma_{e,\rm up}^{\rm 1D} \ge 0.8985\,\sigma_{e,\rm floor}^{\rm cold}, \qquad \sigma_{h,\rm pair}^{\rm 1D,\parallel} \ge 0.3813\,\sigma_{e,\rm floor}^{\rm cold}, \qquad \sigma_{e,\rm floor}^{\rm cold} \equiv \sqrt{\frac{3}{8\,f_{\rm cas}}\,\frac{\kappa_{\rm in}}{\kappa_{\rm up}}\,\frac{H}{\beta_{\rm in} L}\,\ell_B}.$$
       In AGN coronae ($\ell_B \sim 10^3\text{--}8\times 10^3$), external X-rays also supply $\ell_{\rm rad,up} \gg 1$ that damps $v_\parallel \to 0$ ($\langle\gamma_{\rm arr}\rangle = 1.001\text{--}1.012$), while even setting $U_{\rm rad,up} = 0$ leaves $\sigma_{h,\rm pair}^{\rm 1D,\parallel} \ge 12.7\text{--}36.1$ analytically and $169.5$ kinetically in NGC 1068 ($247.3\text{--}2062$ with upstream X-ray IC).
   - **QED crossing-symmetry barrier, grid-free $\ell_B = 0$ KN floor, and converged explicit-domain bounds (repaired Theorem 3):**
     - We withdraw the previous 96-point grid-edge floors ($\sigma_h \ge 70.5$ and $\sigma_h \ge 20.0$). Even in the zero-magnetic-field limit ($\ell_B = 0$, zero synchrotron cooling, zero annihilation), QED crossing symmetry enforces $\mathcal{R}_{\rm QED}(s_0) \equiv \sigma_{\rm IC,loss}(\gamma_0,\epsilon_t)/\sigma_{\gamma\gamma}(2\gamma_0\epsilon_t) \ge 0.6100$ (at $s_0 = 5.013$, approaching $1^-$ as $s_0 \to \infty$), so $t_{\rm readv}(\lambda_{\gamma\gamma})/t_{\rm IC,KN} \ge 6.10\,(0.1/\beta_{\rm in})$ everywhere. Coupling this to the hadronic efficiency $f_{p\gamma}(s_0, \tau_{\rm in})$ yields a **grid-free, scale-invariant $\ell_B = 0$ hot-pair KN floor** (scaling as $0.25/f_{\rm cas}$): $\sigma_{h,\rm hot}^{\rm KN} \ge 31.12$ for $H \ge y_{\rm cap}$ ($31.02$ on graybody targets across $E_{\rm ext} \in [10\,\mathrm{eV}, 30\,\mathrm{keV}]$), $\ge 18.41$ for $H = 0.01\,y_{\rm cap}$ ($18.26$ graybody), and $\ge 9.86$ even as $H \to 0$.
     - Evaluated with covariant 2D pitch-angle cooling ($\sigma_{h,\rm eff} = [2U_B - (P_\parallel - P_\perp)]/(e + P_\parallel)$), resolution convergence verified to $\le 0.36\%$, and $f_{\rm cas} \le 0.25$, $\beta_{\rm in} = 0.1$, the global minima over explicit graybody external-field domains ($\ell_B \in [10^{-6}, 10^3]$, $\ell_{\rm ext} \in [10^{-3}, 10^3]$) are:
       - **Domain $\mathcal{D}_1$** ($E_{\rm ext} \in [10^{-2}\,\mathrm{eV}, 10\,\mathrm{keV}]$, deep-KN hot-pair regime): $\sigma_{h,\rm eff} \ge 51.1$ for $H \ge y_{\rm cap}$ ($52.4$ fast-scattering; $52.0$ with finite-sheet solid-angle dilution; attained at $E_{\rm ext} = 10\,\mathrm{keV}, \ell_{\rm ext} \approx 316, \ell_B = 10^{-6}$; and $\ge 90.8$ in the magnetically dominated sub-domain $U_B \ge U_{\rm ext}$), and $\ge 19.0$ for thin layers $H = 0.01\,y_{\rm cap}$. At the intermediate point $(E_{\rm ext} = 3\,\mathrm{keV}, \ell_{\rm ext} = 100, \ell_B = 10^{-6}, H = y_{\rm cap})$, $\sigma_{h,\rm eff} = 66.1$ ($69.1$ fast-scattering).
       - **Domain $\mathcal{D}_3$** (extended to hard X-rays $E_{\rm ext} \in [10^{-2}\,\mathrm{eV}, 100\,\mathrm{keV}]$): at $E_{\rm ext} = 100\,\mathrm{keV}, \ell_{\rm ext} = 1000, \ell_B = 10^{-6}$, the Wien tail ($> 250\,\mathrm{keV}$) enables near-threshold cold-pair rest-mass loading ($\gamma_0 \to 1^+$) with negligible annihilation, lowering $\sigma_{h,\rm eff}$ to $13.0$ for $H = y_{\rm cap}$ ($17.3$ with finite-sheet dilution; $24.6$ fast-scattering with $v_\parallel \sim c$ capture) and to $8.35$ for thin sheets $H = 0.01\,y_{\rm cap}$ ($10.5$ with finite-sheet dilution; $11.6$ fast-scattering). Thus, maintaining $H \ge \beta_{\rm in} L$ (and/or $\ell_B \gtrsim 1$ annihilation) is essential; in an unmagnetized ($\ell_B \ll 1$), razor-thin ($H \ll \beta_{\rm in} L$), hard-X-ray/MeV ($E_{\rm ext} \gtrsim 100\,\mathrm{keV}$) corner with $f_{\rm cas} \to 0.5$, cold pair rest mass can approach $\sigma_h \sim \text{few}$.

2. **Slab-escaping photomeson neutrons still dominate upstream enthalpy over cascade pairs in M87* and AGN coronae under covariant 2D pitch-angle cooling, leaving $\sigma_{h,\rm eff} \gg 1$ and $\beta_{\rm in} \simeq 0.1$.** In M87* (`arXiv:2602.23435`, $U_{\rm rad} \ll U_B$), conserving $v_\parallel$ raises the arriving pair Lorentz factor to $\langle\gamma_{\rm arr}\rangle = 1.37\text{--}3.91$ and increases Channel I pair enthalpy by $1.4\text{--}2.2\times$ ($w_{\rm I,\parallel}/2U_B = 1.09\times 10^{-5}$ protons-only; $1.01\times 10^{-3}$ with primary pairs), yet Channel III neutrons still dominate by $117\times$ ($w_{\rm III}/2U_B = 1.27\times 10^{-3}$) to $3.2\times$ ($3.27\times 10^{-3}$). Total effective upstream hot magnetization remains ultrarelativistic: $\sigma_{h,\rm eff} = 190.8\text{--}778.1$ (M87*), $85.9\text{--}220.5$ (NGC 1068, or $72.6$ even with $U_{\rm rad,up} = 0$), and $152.4$ (luminous AGN $\lambda_X = 0.2$), reducing $\beta_{\rm in}(\sigma_{h,\rm eff})$ by $< 1\%$.

3. **Cold pair loading alters reconnection microphysics via X-point energy-partition quenching rather than $\sigma_h$ collapse, creating a baryon-loading optimum in AGN coronae; linear delay stability is proved for fixed-opacity monotone-flux feedback and verified numerically for NGC 1068 (repaired Theorem 5).**
   - Upstream pair loading drives $\sigma_{e,\rm up} \ll \gamma_{e,\rm rad}$ in M87* with primary pairs ($\sigma_{e,\rm up} = 1.69\times 10^3 \ll \gamma_{e,\rm rad} = 3.7\times 10^6$) and in NGC 1068 ($\sigma_{e,\rm up} = 226.5\text{--}2142 \ll \gamma_{e,\rm rad} \simeq 1.2\times 10^5$), placing $\sigma_{e,\rm up}/\mu \in [0.12, 1.17]$ inside the non-relativistic ion-escape regime of Mancini, Comisso & Sironi (2026, `arXiv:2609.21118`). Bracketing the unsimulated radiative-transition physics between **Mode A** (H25 fixed $\eta_p$) and **Mode B** (X-point cooling-gated `arXiv:2609.21118` closure): under Mode B, M87* with primary pairs locks into a pair-quenched steady state ($\sigma_e^* = 3.73\times 10^3$, $\eta_p^* = 2.38\times 10^{-7}$, $L_\nu^* = 6.74\times 10^{35}\,\mathrm{erg\,s^{-1}}$), while NGC 1068 peaks near $\sigma_p \simeq 30$ ($L_\nu = 1.47\times 10^{41}\,\mathrm{erg\,s^{-1}}$, $\eta_p^* = 0.219$) and suffers $31\times$ neutrino quenching at $\sigma_p = 10^5$ ($L_\nu = 3.71\times 10^{40}$ vs. $1.16\times 10^{42}\,\mathrm{erg\,s^{-1}}$ in Mode A).
   - **Repaired Theorem 5 (Linearized Pólya–Nyquist Stabilization & Annihilation Convexity Lemma):** Linearizing the 1D advective-annihilation PDE around $n^*(y), \sigma_e^*$ yields the delay kernel $K_{\rm lin}(t) \propto q_\sigma(v_{\rm in} t)\,A(v_{\rm in} t)$, where $q_\sigma(y) \equiv \partial q_{\rm cap}(y;\sigma_e)/\partial\sigma_e|_{\sigma_e^*}$ is the **derivative** with respect to $\sigma_e$ (not $q_{\rm cap}$ itself) and $A(y) = \exp(-\frac{2a_{\rm ann}}{v_{\rm in}}\int_0^y n^*(y')\,dy')$ is the annihilation damping factor. We prove that $A(y)$ is always positive, decreasing, and convex ($A'' = \frac{2a_{\rm ann}}{v_{\rm in}^2}A[q_{\rm cap}^* + a_{\rm ann}(n^*)^2] \ge 0$). Restricting Theorem 5 to feedback with $\sigma_e$-independent opacities and pointwise monotone photon-flux sensitivity $\partial F_0(\epsilon;\sigma_e)/\partial\sigma_e|_{\sigma_e^*} \ge 0$ (which includes pure amplitude rescaling $q_{\rm cap}(y;\sigma_e) = \Phi(\sigma_e)\bar{q}(y)$), $K_{\rm lin}(t)$ is proved positive, decreasing, and convex on $[0,\infty)$, yielding unconditional linear stability for arbitrary gain $\mathcal{G} > 0$ even with sheet lag $(1+s\tau_{\rm layer})^{-1}$. Conversely, when opacities or spectrum shape depend on $\sigma_e$, $q_\sigma(y)$ need not preserve these properties: we construct an explicit opacity-shift counterexample $q_{\rm cap}(y;\sigma_e) = \Phi(\sigma_e)\kappa(\sigma_e)e^{-\kappa(\sigma_e)y}$ (strictly positive, decreasing, and convex for every $\sigma_e > 0$) whose derivative $K_{\rm lin}(t) = (2\kappa_0 v_{\rm in} t - 1)\kappa_0 e^{-\kappa_0 v_{\rm in} t}$ changes sign and triggers a Hopf limit cycle at $\mathcal{G}_c = 2$ even with $\tau_{\rm layer} = 0$. For the full NGC 1068 Mode B cascade (where $\Psi'(\sigma_e^*) = -3.104$ and $K_{\rm lin}$ differs by $26.5\%$ from $q_{\rm cap}$), direct numerical evaluation confirms that external X-rays dominate $\kappa_{\rm up}$ so $K_{\rm lin}(y)$ empirically remains positive, decreasing, and convex ($\min\mathrm{Re}[\hat{K}_{\rm lin}] = 0, \max\mathrm{Im}[\hat{K}_{\rm lin}] = 0$), and 1D PDE integration damps to steady state ($\sigma_e^* = 6.22\times 10^4$, ratio $1.000$), whereas a spatial dead zone ($y_{\min} = 2.0\,y_{\rm cap}$) triggers a $17.7\times$ Hopf limit cycle.

4. **Strong ion cooling produces a two-stage free/trapped proton distribution governed by the critical pileup exponent $\nu_{\rm pile} = (p_> - 1)/\alpha_c - 1$ (Theorem 4), with opposite neutrino signatures in M87* vs. NGC 1068.** Free ions pile up near $\gamma_{p,\rm eq}$ as $(1 - (\gamma/\gamma_{p,\rm eq})^{\alpha_c})^{\nu_{\rm pile}}$ iff $p_> < 1 + \alpha_c$, dominating over trapped ions above $\gamma_{p,\rm eq}/\sqrt{2}$ when $p_> = \alpha_c = 2$ with $n_{p,\rm tot}(\gamma) \propto \gamma^{-3}[1 - (\gamma/\gamma_{p,\rm eq})^2]^{-1/2}$.
   - In **M87*** ($B = 100\,\mathrm{G}$, $s=2.0$), BH + $p\gamma$ cooling on cascade photons lowers $\gamma_{p,\rm eq}$ by $38\%$ ($6.77\times 10^9 \to 4.18\times 10^9$), while the $\nu_{\rm pile} = -1/2$ pileup radiates $12.9\%$ of proton power during active acceleration, boosting $L_\nu$ by $3.9\times$ ($3.49\times 10^{41} \to 1.35\times 10^{42}\,\mathrm{erg\,s^{-1}}$), shifting $E_{\nu,\rm pk}$ from $26$ to $67\,\mathrm{PeV}$, and boosting $> 100\,\mathrm{PeV}$ neutrino output by $5.2\times$.
   - In **NGC 1068** ($B = 7.85\times 10^4\,\mathrm{G}$, $s=2.0$), trapped protons form the $14.5\,\mathrm{TeV}$ IceCube peak while free protons reach $\gamma_{p,\rm eq} = 4.82\times 10^7$ ($f_{\rm free} = 0.127$). Because muon/pion synchrotron cooling sets in at $E_{\mu,\rm syn} \sim 0.8\,\mathrm{PeV} \ll 0.05\,\gamma_{p,\rm eq} m_p c^2$, pion/muon synchrotron radiation intercepts the PeV pileup ($L_\nu(>1\,\mathrm{PeV}) = 0.64\%$) and diverts its energy back into the electromagnetic cascade.

---

## Claim

partial result

*(Rationale: Upstream hot-magnetization regulation is analyzed analytically and kinetically with covariant pitch-angle-preserving cooling, 1D-cooled annihilation, grid-free QED KN bounds, and explicit-domain convergence via Theorems 1–3, while coupled dynamics, linearized delay stability, and cooled ion/neutrino transport are established via Theorems 4–5. The result is classified as a `partial result` rather than a `full solution` because (i) 3D radiative QED-hadronic PIC simulations at realistic mass ratio $\mu = 1836$ in the regime $\gamma_{e,\rm cool} \ll \sigma_e \ll \gamma_{e,\rm rad}$ are still needed to determine whether post-X-point 3D free-particle acceleration bypasses the non-radiative X-point partition law of `arXiv:2609.21118` [bracketed here by Modes A and B], and (ii) our analytical $\sigma_h$ floors are proved for specified slab-geometry and external-radiation domains [$H \ge \beta_{\rm in} L$, $f_{\rm cas} \le 0.25$] rather than unrestricted thin-sheet MeV-bath extremes.)*

---

## Which open part

This contribution addresses the open problem posed in Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, Sec. 6.2.2 item v and Sec. 8.1 item 3) and clarified in Physics Commons GitHub Issue `#10207`:

1. **Upstream magnetization self-regulation by hadronic cascade pairs:** Previous hadronic reconnection cascade studies (`arXiv:2310.18254`, `arXiv:2410.12638`, `arXiv:2602.23435`, `arXiv:2605.10559`) are homogeneous one-zone models counting all pairs inside the layer, tracking only cold $\sigma_e$, and neglecting spatial escape into the inflowing upstream, covariant pitch-angle upstream cooling, upstream $e^+e^-$ annihilation, and slab trapping at $\tau_{\gamma\gamma}^{\rm in} \gg 1$. Conversely, spatial pair-regulated reconnection theories (`arXiv:1809.10772`, `arXiv:2107.01297`, `arXiv:2209.03249`, `arXiv:2306.14261`, `arXiv:2612.31554`) treat purely leptonic plasmas without BH, $p\gamma$, or photomeson neutrons (and typically assume isotropic/cold synchrotron cooling without $v_\parallel$ conservation). We bridge this gap with a two-zone slab radiative-transfer and covariant pitch-angle upstream-advection theory establishing explicit-domain bounds on $\sigma_{h,\rm eff}$ and $\sigma_{e,\rm up}$.
2. **Coupled feedback on reconnection dynamics, ion energy partition, delay stability, and cooled ion/neutrino spectra:** Prior studies prescribe fixed broken power-law proton injection (`arXiv:2602.23435`, `arXiv:2410.12638`), decouple MHD/reconnection dynamics from pair loading (`arXiv:2605.24083`), or model turbulent stochastic acceleration rather than relativistic current sheets (`arXiv:2508.08233`). Mancini, Comisso & Sironi (2026, `arXiv:2609.21118`) left open the interplay of radiative cooling and pair loading with ion–lepton energy partition, and Ambrosone & Fiorillo (2026, `arXiv:2611.21047`) treated neutron escape only in a one-zone corona without upstream readvection feedback. We couple two-zone upstream loading (cascade pairs, meandering free protons, and slab-trapped neutrons), $\beta_{\rm in}(\sigma_{h,\rm eff})$, $p_>(\sigma_{h,\rm eff})$, cooling-gated X-point partition, linearized distributed-delay stability, and two-stage free+trapped cooled ion kinetics.

---

## Derivation

### 1. Geometry, Gyrotropic Relativistic Magnetization, and Upstream Capture

Following Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, Sec. 2.3), consider a planar relativistic current sheet of length $L$, area $S$ per side, and full thickness $H = 2\delta_s$ in the $y$ direction, separating antiparallel upstream magnetic fields $\pm B_0 \hat{x}$ (optional guide field $B_g = b_g B_0 \hat{z}$, $U_B = B_0^2/(8\pi)$, magnetic compactness $\ell_B = \sigma_T U_B L / (m_e c^2)$). Because synchrotron cooling in a uniform field produces anisotropic pressures ($P_\parallel \ne P_\perp$), we use the gyrotropic relativistic MHD stress-energy tensor
$$T^{\mu\nu}_{\rm tot} = \left(e + P_\perp + 2 U_B\right) u^\mu u^\nu + \left(P_\perp + U_B\right) g^{\mu\nu} + \left(P_\parallel - P_\perp - 2 U_B\right)\hat{b}^\mu \hat{b}^\nu.$$
Linearizing $\partial_\mu T^{\mu\nu}_{\rm tot} = 0$ for shear Alfvén waves propagating along $\mathbf{B}_0$ yields the relativistic Alfvén speed squared (Gedalin 1993)
$$\beta_A^2 = \frac{2 U_B + P_\perp - P_\parallel}{e + P_\perp + 2 U_B} \quad \Longrightarrow \quad \sigma_{h,\rm eff} \equiv \frac{\beta_A^2}{1 - \beta_A^2} = \frac{2 U_B - (P_\parallel - P_\perp)}{e + P_\parallel},$$
which reduces to the isotropic $\sigma_h = 2 U_B / (e + P)$ when $P_\parallel = P_\perp = P$ and explicitly incorporates both the parallel enthalpy $w_\parallel = e + P_\parallel$ and the firehose pressure-anisotropy correction $-(P_\parallel - P_\perp)$. We also report the isotropic-equivalent enthalpy $w_{\rm iso} = e + \frac{1}{3}(P_\parallel + 2 P_\perp)$ ($\sigma_{h,\rm iso} = 2 U_B / w_{\rm iso}$). The collisionless inflow rate is $\beta_{\rm in}(\sigma_{h,\rm eff}) = \beta_0 \sqrt{\sigma_{h,\rm eff} / [1 + \sigma_{h,\rm eff}(1 + b_g^2)]}$ ($\beta_0 \simeq 0.1$), with $E_{\rm rec} = \beta_{\rm in} B_0$ and incoming Poynting flux per side $S_P = \beta_{\rm in} c (2 U_B)$.

A secondary particle created at upstream height $\Delta y = |y| - H/2 > 0$ at uniform $x \in [0, L]$ drifts to the sheet in time $t_{\rm readv}(\Delta y) = \Delta y / (\beta_{\rm in} c)$ while streaming along $\mathbf{B}_0$ by $\Delta x(\Delta y, \mu_0) = \int_0^{t_{\rm readv}} v_\parallel(t')\,dt'$. When $v_\parallel = c \beta_0 \mu_0$ is conserved ($\mu_0 = |\cos\alpha_0| \in [0, 1]$), the conditional capture probability is $P_{\rm cap}(\zeta, \mu_0) = \max(0, 1 - \zeta \beta_0 \mu_0)$ with $\zeta \equiv \Delta y / y_{\rm cap}$ and $y_{\rm cap} \equiv \beta_{\rm in} L$ (`arXiv:2209.03249`). Averaging over isotropic $\mu_0 \in [0, 1]$ yields
$$P_{\rm cap}^{\rm ball}(\beta_0 \zeta) = \int_0^1 \max(0, 1 - \zeta \beta_0 \mu_0)\,d\mu_0 = \begin{cases} 1 - \dfrac{\beta_0\zeta}{2}, & 0 \le \beta_0\zeta \le 1, \\[6pt] \dfrac{1}{2\beta_0\zeta}, & \beta_0\zeta > 1, \end{cases}$$
which is positive, $C^1$-smooth, strictly decreasing, and convex on $[0,\infty)$. When isotropic IC damps $v_\parallel \to 0$, we also evaluate the cumulative-drift capture probability multiplied by the finite-sheet solid-angle dilution factor $g_{\rm geom}(\Delta y) = 1 - \Delta y / \sqrt{\Delta y^2 + (L/2)^2}$.

---

### 2. Theorem 1: Two-Zone Slab Optical-Depth Window and Cross-Section Hierarchy

For photons of dimensionless energy $\epsilon = E_\gamma/(m_e c^2)$ emitted uniformly and isotropically throughout $|y'| \le H/2$ with internal $\gamma\gamma$ opacity $\kappa_{\rm in}(\epsilon)$ ($\tau_{\rm in} = \kappa_{\rm in} H$) and spatially uniform upstream opacity $\kappa_{\rm up}(\epsilon)$ ($\tau_{\rm up} = \kappa_{\rm up} y_{\rm cap} \equiv \alpha \tau_{\rm in}$, $\alpha = \frac{\kappa_{\rm up}}{\kappa_{\rm in}}\frac{y_{\rm cap}}{H}$), the slab escape probability at polar cosine $\mu = \cos\theta \in (0, 1]$ is $P_{\rm esc}(\tau_{\rm in}, \mu) = \frac{1 - e^{-\tau_{\rm in}/\mu}}{\tau_{\rm in}/\mu}$. Integrating over $\Delta y$ and $\mu$ yields closed-form single-energy deposition efficiencies for box capture ($P_{\rm cap}^{\rm box} = \mathbf{1}_{\zeta \le 1}$) and relativistic ballistic capture ($\beta_0 \to 1$):
$$f_{\rm up, N}^{\rm box}(\tau_{\rm in}; \alpha) = \frac{1}{\tau_{\rm in}}\!\left[\frac{1}{2} - E_3(\tau_{\rm in}) - E_3(\alpha\tau_{\rm in}) + E_3\!\big((1+\alpha)\tau_{\rm in}\big)\right],$$
$$f_{\rm up, N}^{\rm ball}(\tau_{\rm in}; \alpha) = \int_0^1 P_{\rm esc}\!\left(\frac{\tau_{\rm in}}{\mu}\right)\!\left[1 - \frac{1 - e^{-z}}{2z} - \frac{e^{-z}}{2} + \frac{z}{2}E_1(z)\right]d\mu \qquad \left(z = \frac{\alpha\tau_{\rm in}}{\mu}\right).$$
For macroscopic ion-scale slabs ($H \ge y_{\rm cap} = \beta_{\rm in} L$, `arXiv:2507.14002`) with $\kappa_{\rm up} \le \kappa_{\rm in}$, we have $\alpha \le 1$, giving
$$\max_{\tau_{\rm in} > 0} f_{\rm up, N}^{\rm box}(\tau_{\rm in}; 1) = 0.3348 \quad (\tau_{\rm in} = 0.59), \qquad \max_{\tau_{\rm in} > 0} f_{\rm up, N}^{\rm ball}(\tau_{\rm in}; 1) = 0.3292 \quad (\tau_{\rm in} = 0.42),$$
with $f_{\rm up, N} \sim (2\tau_{\rm in})^{-1}$ for $\tau_{\rm in} \gg 1$. From the Gould–Schréder cross section (`arXiv:2306.14261` Eq. 28), Kelner–Aharonian photomeson tables (`arXiv:0803.0688`), and Chodorowski–Zdziarski–Sikora BH loss function (`arXiv:2312.13371` App. A):
$$\frac{\sigma_{\gamma\gamma}^{\max}}{\langle\sigma\kappa\rangle_{p\gamma}(\eta=10\eta_0)} = \frac{1.412\times 10^{-25}\,\mathrm{cm}^2}{6.21\times 10^{-29}\,\mathrm{cm}^2} = 2275, \qquad \frac{\sigma_{\gamma\gamma}^{\max}}{\hat{\sigma}_{\rm BH}^{\max}} = \frac{1.412\times 10^{-25}\,\mathrm{cm}^2}{7.30\times 10^{-31}\,\mathrm{cm}^2} = 1.93\times 10^5.$$
Hence whenever target photons drive strong hadronic losses across $L$ ($f_{p\gamma}$ or $f_{\rm BH} \gtrsim 0.1$), near-threshold VHE cascade photons suffer $\tau_{\gamma\gamma}^{\rm in} \gg 1$ and convert inside the slab.

---

### 3. Repaired Theorem 2: Covariant Pitch-Angle Cooling, Self-Generated No-Go, and 1D-Cooled Riccati Annihilation Floor

#### Covariant Synchrotron + Isotropic KN-IC Equations
In a uniform magnetic field $\mathbf{B}_0 = B_0 \hat{x}$ plus an isotropic radiation field $n_{\rm rad}(\epsilon_t)$, the Landau–Lifshitz synchrotron 3-force $\mathbf{F}_{\rm syn} = -2\sigma_T U_B [\boldsymbol{\beta}_\perp + \gamma^2\beta_\perp^2\boldsymbol{\beta}]$ and the covariant isotropic Compton drag force $\mathbf{F}_{\rm IC} = -\frac{4}{3}\sigma_T U_{\rm rad,eff}(\gamma)\,\gamma^2\boldsymbol{\beta}$ give:
$$\frac{dp_\parallel}{dt} = -\left[2\sigma_T U_B \gamma^2\beta_\perp^2 + \frac{4}{3}\sigma_T U_{\rm rad,eff}(\gamma)\gamma^2\right]\beta_\parallel, \qquad \frac{d(\gamma m_e c)}{dt} = -2\sigma_T U_B \gamma^2\beta_\perp^2 - \frac{4}{3}\sigma_T U_{\rm rad,eff}(\gamma)\gamma^2\beta^2.$$
Differentiating $\beta_\parallel = p_\parallel/(\gamma m_e c)$ cancels the synchrotron term identically for **all** $\gamma \ge 1$ (as required by Lorentz boost invariance along $\mathbf{B}_0$):
$$\frac{d\beta_\parallel}{dt} = -b_{\rm IC}(\gamma)\,\frac{\beta_\parallel}{\gamma}, \qquad \frac{d\gamma}{dt} = -\frac{3}{2} b_B\big[\gamma^2(1 - \beta_\parallel^2) - 1\big] - b_{\rm IC}(\gamma)(\gamma^2 - 1),$$
where $b_B = \frac{4}{3}\frac{\sigma_T c U_B}{m_e c^2} = \frac{4}{3}\frac{c}{L}\ell_B$ and $b_{\rm IC}(\gamma) = \frac{4}{3}\sigma_T c \int d\epsilon_t\, n_{\rm rad}(\epsilon_t)\,\epsilon_t\,f_{\rm KN}(4\gamma\epsilon_t)$. Defining the parallel Lorentz factor $\gamma_\parallel \equiv (1 - \beta_\parallel^2)^{-1/2}$ and guiding-center-frame Lorentz factor $\gamma' \equiv \gamma / \gamma_\parallel = \sqrt{1 + p_\perp^2/(m_e c)^2}$ transforms this system into coupled Riccati equations:
$$\frac{d\gamma'}{dt} = -\left[\frac{3 b_B}{2\gamma_\parallel} + b_{\rm IC}(\gamma_\parallel\gamma')\,\gamma_\parallel\right](\gamma'^2 - 1), \qquad \frac{d\gamma_\parallel}{dt} = -b_{\rm IC}(\gamma_\parallel\gamma')\,\frac{\gamma_\parallel^2 - 1}{\gamma'}.$$
Under pure synchrotron cooling ($b_{\rm IC} = 0$, $U_{\rm rad} \ll U_B$), $\gamma_\parallel = (1 - \beta_0^2 \mu_0^2)^{-1/2}$ is constant and $\gamma'$ integrates in closed form:
$$\gamma_{\rm arr}(\gamma_0, \mu_0, \zeta) = \gamma_\parallel\,\frac{\gamma'_0 + \tanh(\xi_\parallel)}{1 + \gamma'_0\tanh(\xi_\parallel)}, \qquad \xi_\parallel = \frac{3 b_B t_{\rm readv}}{2\gamma_\parallel} = \frac{2\ell_B \zeta}{\gamma_\parallel}, \qquad \gamma'_0 = \frac{\gamma_0}{\gamma_\parallel}.$$
As $\ell_B \zeta \to \infty$, $\gamma' \to 1$ so $\gamma_{\rm arr} \to \gamma_\parallel(\gamma_0, \mu_0) > 1$ rather than $1$. The resulting 1D parallel-momentum distribution $f(u_\parallel) = \frac{d\mu_0}{du_\parallel} = [2\beta_0(1 + u_\parallel^2)^{3/2}]^{-1}$ ($|u_\parallel| \le \gamma_0\beta_0$) is symmetric and monotonically decreasing in $|u_\parallel|$, hence Penrose-stable against electrostatic two-stream instabilities, and satisfies $P_\parallel - P_\perp \le \frac{\pi}{4} n_\pm m_e c^2 \ll 2 U_B$ whenever $\sigma_h > 1$, hence firehose-stable; therefore, fast self-generated pitch-angle scattering cannot be assumed in a laminar magnetically dominated upstream.

#### (a) Repaired Pitch-Angle-Preserving Hot-Enthalpy Upper Bound
At $b_{\rm IC} = 0$ (which upper-bounds $\gamma_{\rm arr}$ for all $b_{\rm IC} \ge 0$), split the arriving single-particle enthalpy $H(\gamma_{\rm arr}, \beta_\parallel)$ into cold rest mass ($1$), parallel-streaming residual $H(\gamma_\parallel, \beta_\parallel) - 1$, and transverse excess $H(\gamma_{\rm arr}, \beta_\parallel) - H(\gamma_\parallel, \beta_\parallel)$.
- **Parallel-streaming residual:** For isotropic birth pitch angles $\mu_0 \in [0, 1]$, $\langle \gamma_\parallel \rangle = \frac{\arcsin\beta_0}{\beta_0} \to \frac{\pi}{2}$ and $\langle \gamma_\parallel^{-1} \rangle = \frac{1}{2}(\gamma_0^{-1} + \frac{\arcsin\beta_0}{\beta_0}) \to \frac{\pi}{4}$, yielding
  $$c_{\rm res}^{\rm iso}(\gamma_0) \equiv \langle H_{\rm iso}(\gamma_\parallel) - 1\rangle = \frac{7}{6}\frac{\arcsin\beta_0}{\beta_0} - \frac{1}{6\gamma_0} - 1 < \frac{7\pi}{12} - 1 = 0.8326,$$
  $$c_{\rm res}^{\parallel}(\gamma_0) \equiv \langle H_\parallel(\gamma_\parallel) - 1\rangle = \frac{3}{2}\frac{\arcsin\beta_0}{\beta_0} - \frac{1}{2\gamma_0} - 1 < \frac{3\pi}{4} - 1 = 1.3562.$$
  Because $P_{\rm cap}(\zeta, \mu_0) = \max(0, 1 - \zeta\beta_0\mu_0)$ is non-increasing in $\mu_0$ while $H(\gamma_\parallel(\mu_0)) - 1$ is increasing in $\mu_0$, Chebyshev's integral inequality gives $\int_0^1 P_{\rm cap}(\zeta, \mu_0)[H(\gamma_\parallel)-1]\,d\mu_0 \le P_{\rm cap}^{\rm ball}(\beta_0\zeta)\,c_{\rm res}(\gamma_0)$. Changing variables $s = \beta_0\zeta$ maps the $\zeta$-integral identically to $\frac{c_{\rm res}(\gamma_0)}{\gamma_0}\,f_{\rm up, N}^{\rm ball}(\tau_{\rm in}; \alpha/\beta_0)$.
- **Transverse gyration excess:** Since $H(\gamma_{\rm arr}, \beta_\parallel) - H(\gamma_\parallel, \beta_\parallel) \le c_{\rm tr}(\gamma_{\rm arr} - \gamma_\parallel)$ ($c_{\rm tr} = 5/3$ for $H_{\rm iso}$; $c_{\rm tr} = 2$ for $H_\parallel$) and $\gamma_{\rm arr} - \gamma_\parallel = \gamma_\parallel(\gamma' - 1) \le \min(\gamma_0, \frac{\gamma_\parallel^2}{2\ell_B \zeta})$, integrating over $u = \alpha(\tau_{\rm in}/\mu)\zeta$ at fixed $(\mu, \mu_0)$ with breakpoint $u_0 = X_\parallel(\mu_0)\,t$, $t = \tau_{\rm in}/\mu$, and $X_\parallel(\mu_0) \equiv \frac{\alpha\gamma_\parallel(\mu_0)^2}{2\gamma_0\ell_B} = \frac{\alpha}{2\gamma_0\ell_B(1 - \beta_0^2\mu_0^2)}$ yields the rigorous no-scattering bound:
  $$\mathcal{E}_{\rm hot}(\tau_{\rm in}, \gamma_0; \ell_B, \alpha) \le \frac{c_{\rm res}(\gamma_0)}{\gamma_0}\,f_{\rm up, N}^{\rm ball}\!\left(\tau_{\rm in}; \frac{\alpha}{\beta_0}\right) + c_{\rm tr}\sup_{t > 0}\!\left\{\frac{1 - e^{-t}}{t}\int_0^1 d\mu_0\,\Big[1 - e^{-X_\parallel(\mu_0)t} + X_\parallel(\mu_0)t\,E_1\!\big(X_\parallel(\mu_0)t\big)\Big]\right\}.$$
As $\ell_B \to \infty$ at fixed $\gamma_0$ and $U_{\rm rad} = 0$, the transverse term vanishes as $\mathcal{O}(\frac{\alpha\ln\gamma_0}{\gamma_0\ell_B}\ln\frac{\gamma_0\ell_B}{\alpha})$, leaving the non-vanishing parallel-streaming floor $\mathcal{O}(c_{\rm res}/\gamma_0)$ — an $\mathcal{O}(1)$ multiple ($0.83\text{--}1.36\times$) of cold rest mass $\mathcal{E}_{\rm cold} = f_{\rm up, N}/\gamma_0$. The earlier fast-scattering bound $\frac{5}{3}\sup_{t>0}\frac{1-e^{-t}}{t}[1 - e^{-Xt} + Xt E_1(Xt)]$ ($X = \frac{3\alpha}{4\gamma_0\ell_{\rm up}}$) applies only when isotropic IC ($\ell_{\rm rad,Th} \gg 1$) or external turbulence ($\nu_{\rm scatt} \gg \nu_{\rm syn}$) damps $v_\parallel$.

#### (b) Self-Generated Radiation No-Go
For self-generated target photons of energy $\epsilon_t \sim 1/\gamma_0$ carrying fraction $\eta_t f_{\rm diss}$ of $S_P$, $\tau_{\rm up}^{\rm self} \simeq 0.8\,\eta_t f_{\rm diss}\beta_{\rm in}^2 (\gamma_0\ell_B)$ while the transverse cooling number is $2\gamma_0\ell_B/\gamma_\parallel$, so transverse hot enthalpy remains suppressed independently of $\ell_B$. Meanwhile, the parallel-streaming residual plus rest mass carries enthalpy $\le \frac{3\pi}{4} m_e c^2$ per pair and is bounded in density by Theorem 2c below.

#### (c) Repaired 1D-Cooled vs. Cold-Isotropic Riccati Annihilation Floor
In the 1D steady-state advective-annihilation equation $-\beta_{\rm in} c\,\frac{dn}{dy} = q_{\rm up}(y) - a_{\rm ann} n(y)^2$ ($n(\infty) = 0$), the volumetric upstream deposition rate obeys
$$q_{\rm up}(y) \le \sup_\epsilon\!\left(\frac{\kappa_{\rm up}}{\kappa_{\rm in}}\right) \frac{F_{\rm cas,+}}{H m_e c^2} \equiv q_{\max}, \qquad F_{\rm cas,+} = f_{\rm cas}\,\beta_{\rm in} c (2 U_B).$$
1. **Isotropic cold limit** ($\ell_{\rm rad,Th} \gg 1$ or $\nu_{\rm scatt} \gg \nu_{\rm syn}$): pairs cool to $\gamma \to 1$ with $a_{\rm ann}^{\rm cold} = \frac{3}{16}\sigma_T c$ and enthalpy $m_e c^2$, giving $n(0) \le \sqrt{q_{\max}/a_{\rm ann}^{\rm cold}}$ and $\sigma_{e,\rm up} \ge \sigma_{e,\rm floor}^{\rm cold} \equiv \sqrt{\frac{3}{8 f_{\rm cas}}\frac{\kappa_{\rm in}}{\kappa_{\rm up}}\frac{H}{\beta_{\rm in} L}\ell_B}$.
2. **No-scattering magnetically dominated limit** ($U_{\rm rad} \ll U_B$, $\ell_B \gg 1$): outside a thin cooling boundary layer $\Delta y_{\rm cool} = \ell_B^{-3/4} y_{\rm cap}$, pairs at all pitch angles satisfying $\gamma_\parallel \ll 2\ell_B^{1/4}$ (fraction $\ge 1 - \frac{1}{8\sqrt{\ell_B}}$) have already collapsed onto the 1D parallel-streaming manifold with uniform $\beta_\parallel \in [-\beta_0, \beta_0]$. Using the Lorentz-invariant Dirac–Møller collinear annihilation rate $R_{\rm ann}(\beta_1, \beta_2) = |\beta_1 - \beta_2| c\,\sigma_{\rm ann}(\gamma_r)$ ($\gamma_r = \gamma_1\gamma_2(1 - \beta_1\beta_2)$), averaging over $\beta_1, \beta_2 \in [-\beta_0, \beta_0]$ yields
   $$\eta_{\rm ann}^{\rm 1D}(\gamma_0) \equiv \frac{a_{\rm ann}^{\rm 1D}}{a_{\rm ann}^{\rm cold}} \ge \lim_{\gamma_0\to\infty}\eta_{\rm ann}^{\rm 1D}(\gamma_0) = 0.807231$$
   (verified independently by Gauss–Legendre quadrature and 2D adaptive `dblquad` to $8\times 10^{-6}$). Because the uncooled boundary-layer column $\Delta n_{\rm BL} \le q_{\max}\Delta y_{\rm cool}/v_{\rm in}$ contributes only an $\mathcal{O}(\sqrt{f_{\rm cas}}\,\ell_B^{-1/4})$ correction relative to $\sqrt{q_{\max}/a_{\rm ann}^{\rm 1D}}$, the asymptotic high-$\ell_B$ no-scattering floors are:
   $$\sigma_{e,\rm up}^{\rm 1D} \ge \sqrt{\eta_{\rm ann}^{\rm 1D}}\,\sigma_{e,\rm floor}^{\rm cold} = 0.8985\,\sigma_{e,\rm floor}^{\rm cold}, \qquad \sigma_{h,\rm pair}^{\rm 1D,\parallel} \ge \frac{\sqrt{\eta_{\rm ann}^{\rm 1D}}}{3\pi/4}\,\sigma_{e,\rm floor}^{\rm cold} = 0.3813\,\sigma_{e,\rm floor}^{\rm cold}$$
   (and $\sigma_{h,\rm pair}^{\rm 1D,iso} \ge 0.4903\,\sigma_{e,\rm floor}^{\rm cold}$). Thus high-$\ell_B$ pair loading still obeys the $\sqrt{\ell_B}$ floor even with zero IC drag and zero pitch-angle scattering.

---

### 4. Repaired Theorem 3: Grid-Free Pure-QED KN Floor and Explicit-Domain Phase Analysis

For an external-radiation-dominated layer ($U_{\rm ext} \gg U_B$), a photon of energy $\epsilon_\gamma = 2\gamma_0$ converting on external photons of energy $\epsilon_t$ ($s_0 = 2\gamma_0\epsilon_t > 1$) has readvection-to-KN-IC-cooling ratio independent of $n_{\rm ext}$, $\epsilon_t$, $\gamma_0$, and $L$:
$$\frac{t_{\rm readv}(\lambda_{\gamma\gamma})}{t_{\rm IC,KN}(\gamma_0)} = \frac{\mathcal{R}_{\rm QED}(s_0)}{\beta_{\rm in}}, \qquad \mathcal{R}_{\rm QED}(s_0) \equiv \frac{\frac{2}{3} s_0\,f_{\rm KN}(2 s_0)}{\sigma_{\gamma\gamma}(s_0)/\sigma_T} \ge 0.6100 \quad (\text{at } s_0 = 5.013),$$
with $\lim_{s_0\to\infty}\mathcal{R}_{\rm QED}(s_0) = 1^-$ by QED crossing symmetry.

#### (a) Grid-Free Scale-Invariant $\ell_B = 0$ Hot-Pair KN Floor
In the zero-magnetic-field ultrarelativistic limit ($\ell_B = 0$, $\gamma_0 \gg 1$, monochromatic target $\epsilon_t$), setting $u \equiv \kappa_{\rm ext}\Delta y$ and $x \equiv \gamma/\gamma_0 \in (0, 1]$ eliminates $n_{\rm ext}, \epsilon_t, \gamma_0, L$ completely:
$$\frac{dx}{du} = -\frac{2 s_0}{3\beta_{\rm in}\,\sigma_{\gamma\gamma}(s_0)/\sigma_T}\,x^2 f_{\rm KN}(2 s_0 x), \qquad f_{p\gamma}(s_0, \tau_{\rm in}; \alpha, \beta_{\rm in}) = \min\!\left(1,\; \frac{\langle\sigma\kappa\rangle_{p\gamma}}{\sigma_{\gamma\gamma}(s_0)}\,\frac{\alpha\tau_{\rm in}}{\beta_{\rm in}}\right).$$
Furthermore, at $\ell_B = 0$ pure isotropic IC conserves $\cos\alpha = \mu_0$ identically with isotropic $\langle H_\parallel \rangle = H_{\rm iso}$ and zero pressure anisotropy. Globally maximizing $f_{p\gamma}(s_0, \tau_{\rm in})\,\mathcal{E}_{\rm hot}^{\rm KN}(s_0, \tau_{\rm in}; \alpha, \beta_{\rm in} = 0.1)$ over all $(s_0, \tau_{\rm in}) \in (1,\infty)\times(0,\infty)$ yields grid-free hot-pair lower bounds (scaling as $0.25/f_{\rm cas}$):
- $H \ge y_{\rm cap}$ ($\alpha \le 1$): $\sup (f_{p\gamma}\mathcal{E}_{\rm hot}^{\rm KN}) = 0.12854$ (at $s_0 = 1.024\times 10^5$, $\tau_{\rm in} = 0.0857$) $\implies \sigma_{h,\rm hot}^{\rm KN} \ge \mathbf{31.12}$ ($\mathbf{15.56}$ for $f_{\rm cas} = 0.5$);
- $H = 0.01\,y_{\rm cap}$ ($\alpha = 100$): $\sup = 0.21731$ (at $s_0 = 1.375\times 10^4$, $\tau_{\rm in} = 0.0052$) $\implies \sigma_{h,\rm hot}^{\rm KN} \ge \mathbf{18.41}$ ($\mathbf{9.21}$ for $f_{\rm cas} = 0.5$);
- $H \to 0$ ($\alpha \to \infty$): $\sup = 0.40587$ (at $s_0 = 3.9$, $\tau_{\rm in} = 0.0023$) $\implies \sigma_{h,\rm hot}^{\rm KN} \ge \mathbf{9.86}$ ($\mathbf{4.93}$ for $f_{\rm cas} = 0.5$).

For graybody external fields at $\ell_B = 0$, continuous optimization over $\ell_{\rm ext}$ confirms scale invariance across $E_{\rm ext} \in [10\,\mathrm{eV}, 30\,\mathrm{keV}]$ along $\ell_{\rm ext}/(E_{\rm ext}/1\,\mathrm{keV}) \simeq 21.5$, reproducing $\sigma_{h,\rm hot} \ge 31.02$ ($H = y_{\rm cap}$) and $\ge 18.26$ ($H = 0.01\,y_{\rm cap}$).

#### (b) Converged Explicit-Domain Minima and Cold-Pair Wien-Tail Transition
Using our Radau-verified 2D covariant $(\gamma', \gamma_\parallel)$ cooling solver with dense cascade-photon grids resolving both $\epsilon_\gamma \to 2^+$ and $\epsilon_\gamma \le 10^{12}$ (resolution convergence verified to $\le 0.36\%$ across all test points), we evaluate explicit graybody domains with $f_{\rm cas} \le 0.25$, $\beta_{\rm in} = 0.1$, $\ell_{\rm ext} \in [10^{-3}, 10^3]$, $\ell_B \in [10^{-6}, 10^3]$ (without invoking annihilation, which only strengthens bounds at $\ell_B \gtrsim 1$):

| Domain / Test Point ($f_{\rm cas}=0.25, \beta_{\rm in}=0.1$) | $H/y_{\rm cap}$ | Fast-scatt $\sigma_h$ | 2D PA $\sigma_{h,\rm eff}$ (ballistic) | 2D PA $\sigma_{h,\rm eff}$ (drift+$g_{\rm geom}$) | Dominant channel |
| :--- | :---: | :---: | :---: | :---: | :--- |
| $\mathcal{D}_1$ global min ($E_{\rm ext} \le 10\,\mathrm{keV}$): $10\,\mathrm{keV}, \ell_{\rm ext}=316, \ell_B=10^{-6}$ | $1.00$ | $52.41$ | $51.07$ | $51.97$ | Deep-KN hot pairs ($\gamma_0 \sim 2\times 10^6$) |
| $\mathcal{D}_1$ global min ($E_{\rm ext} \le 10\,\mathrm{keV}$): $10\,\mathrm{keV}, \ell_{\rm ext}=316, \ell_B=10^{-6}$ | $0.01$ | $19.04$ | $19.03$ | $19.13$ | Deep-KN hot pairs ($\gamma_0 \sim 4\times 10^5$) |
| $\mathcal{D}_1$ extended to $\ell_B = 0$: $10\,\mathrm{keV}, \ell_{\rm ext}=215, \ell_B=0$ | $1.00$ | $31.02$ | $31.96$ | $33.88$ | Scale-invariant KN limit |
| $\mathcal{D}_1$ magnetically dom. ($U_B \ge U_{\rm ext}$): $10\,\mathrm{keV}, \ell_{\rm ext}=\ell_B=10^3$ | $1.00$ | $90.14$ | $90.83$ | $63.46$ | Cold + parallel residual ($\gamma_0 \sim 7$) |
| Intermediate check: $3\,\mathrm{keV}, \ell_{\rm ext}=100, \ell_B=10^{-6}$ | $1.00$ | $69.14$ | $66.06$ | $66.81$ | Deep-KN hot pairs ($\gamma_0 \sim 4\times 10^6$) |
| $\mathcal{D}_3$ edge ($E_{\rm ext} \le 100\,\mathrm{keV}$): $100\,\mathrm{keV}, \ell_{\rm ext}=10^3, \ell_B=10^{-6}$ | $1.00$ | $24.55$ | $13.04$ | $17.26$ | Wien-tail MeV cold rest mass ($\gamma_0 \to 1^+$) |
| $\mathcal{D}_3$ thin edge: $100\,\mathrm{keV}, \ell_{\rm ext}=10^3, \ell_B=10^{-6}$ | $0.01$ | $11.58$ | $8.35$ | $10.46$ | Wien-tail MeV cold rest mass ($\gamma_0 \to 1^+$) |

At $E_{\rm ext} = 100\,\mathrm{keV}, \ell_{\rm ext} = 10^3, \ell_B = 10^{-6}$ ($U_B = 10^{-9} U_{\rm ext}$), photons at $\epsilon_\gamma \to 2^+$ pair-create on the Wien tail ($> 250\,\mathrm{keV}$) of the graybody into non-relativistic cold pairs ($\beta_0 \ll 1$, rest-mass enthalpy $H/\gamma_0 \to 1$) that escape more slowly along $\mathbf{B}_0$ ($P_{\rm cap}(\zeta, \mu_0) \to 1$) and experience negligible annihilation at $\ell_B = 10^{-6}$. In astrophysical hard X-ray coronae ($U_B \gtrsim U_{\rm ext}$, $\ell_B \sim 10^3$), Theorem 2c's annihilation floor prevents this unmagnetized cold-pair corner, and above $E_{\rm ext} \gtrsim 150\,\mathrm{keV}$ at $\ell_{\rm ext} \sim 10^3$ the external bath violates the Svensson/Guilbert–Fabian–Rees compactness limit by self-pair-producing upstream.

---

### 5. Theorem 4: Closed-Form 3D Free–Trapped Cooled Ion Distribution and Critical Pileup Exponent

Following Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, Sec. 5.2.2), ions above $\gamma_{\rm br}$ evolve through: (1) a **free accelerating phase** ($n_{\rm free}(\gamma)$) with $\dot{\gamma}_{\rm acc} = a_0 = e\beta_{\rm in} B_0/(m_p c)$, radiative/hadronic cooling $\dot{\gamma}_{\rm cool}(\gamma) = \gamma(t_{p,\rm syn}^{-1} + t_{\rm BH}^{-1} + t_{p\gamma}^{-1})$, and trapping rate $\Gamma_{\rm cap}(\gamma) = (p_> - 1)a_0/\gamma$; and (2) a **trapped downstream phase** ($n_{\rm trap}(\gamma)$) with $\dot{\gamma}_{\rm acc} = 0$ cooling at $\dot{\gamma}_{\rm cool}$ and advecting out on $t_{\rm adv} \sim L/c$.

Defining $\psi(\gamma) \equiv \dot{\gamma}_{\rm cool}(\gamma)/a_0$ and $\gamma_{p,\rm eq}$ via $\psi(\gamma_{p,\rm eq}) = 1$, the steady-state free-phase continuity equation $\frac{d}{d\gamma}[a_0(1-\psi)n_{\rm free}] + \frac{(p_>-1)a_0}{\gamma} n_{\rm free} = 0$ integrates for power-law cooling $\psi(\gamma) = (\gamma/\gamma_{p,\rm eq})^{\alpha_c}$ on $\gamma_{\rm br} \le \gamma < \gamma_{p,\rm eq}$ to:
$$n_{\rm free}(\gamma) = n_{\rm free}(\gamma_{\rm br}) \left(\frac{\gamma}{\gamma_{\rm br}}\right)^{-(p_>-1)} \left[1 - \left(\frac{\gamma}{\gamma_{p,\rm eq}}\right)^{\alpha_c}\right]^{\nu_{\rm pile}} \left[1 - \left(\frac{\gamma_{\rm br}}{\gamma_{p,\rm eq}}\right)^{\alpha_c}\right]^{-\frac{p_>-1}{\alpha_c}}, \qquad \nu_{\rm pile} \equiv \frac{p_> - 1}{\alpha_c} - 1,$$
with trapped injection $Q_{\rm trap}(\gamma) = (p_> - 1)(a_0/\gamma)n_{\rm free}(\gamma)$ conserving particle flux $\int_{\gamma_{\rm br}}^{\gamma_{p,\rm eq}} Q_{\rm trap}\,d\gamma = a_0 n_{\rm free}(\gamma_{\rm br})$.
- **Critical pileup threshold:** Free ions develop an integrable pileup singularity at $\gamma_{p,\rm eq}$ iff $\nu_{\rm pile} < 0$, i.e., $p_> < 1 + \alpha_c$ (giving $\nu_{\rm pile} = -1/2$ for $p_> = \alpha_c = 2$, eliminated for strong guide fields $p_> \ge 3$).
- **Free-to-trapped crossover:** In the fast-cooling trapped range $\gamma_{p,\rm cool} \ll \gamma < \gamma_{p,\rm eq}$ for $p_> = \alpha_c = 2$, $n_{\rm trap}(\gamma) = C(\gamma_{p,\rm eq}^2/\gamma^3)\sqrt{1 - (\gamma/\gamma_{p,\rm eq})^2}$, yielding
  $$\frac{n_{\rm free}(\gamma)}{n_{\rm trap}(\gamma)} = \frac{(\gamma/\gamma_{p,\rm eq})^2}{1 - (\gamma/\gamma_{p,\rm eq})^2}, \qquad n_{p,\rm tot}(\gamma) = C\frac{\gamma_{p,\rm eq}^2}{\gamma^3}\!\left[1 - \left(\frac{\gamma}{\gamma_{p,\rm eq}}\right)^2\right]^{-1/2},$$
  so free accelerating ions dominate above $\gamma_{p,\rm eq}/\sqrt{2}$.

---

### 6. Coupled X-Point Partition Quenching and Repaired Theorem 5 (Linearized Pólya–Nyquist Stabilization)

When upstream pair loading lowers $\sigma_{e,\rm up}$ below $\gamma_{e,\rm rad}$, the X-point lepton cooling parameter $\mathcal{C}_X \equiv (\alpha_e\sigma_e^*/\gamma_{e,\rm rad})^2$ ($\alpha_e = 0.37$, `arXiv:2609.21118`) falls below unity. We bracket the unknown radiative 3D transition between **Mode A** (H25 fixed $\eta_p = \eta_{p,\rm base}$) and **Mode B** (cooling-gated MCS26 closure):
$$\eta_p = (1 - w_{\rm cool}) f_i^{\rm MCS}(r, \sigma_e^*) + w_{\rm cool}\max(\eta_{p,\rm base}, f_i^{\rm MCS}), \qquad w_{\rm cool} = \frac{\mathcal{C}_X}{1 + \mathcal{C}_X},$$
where $f_i^{\rm MCS} = \Lambda/(1+\Lambda)$, $\Lambda = r\,[1 + \max(A_{\rm 3D}(\sigma_e^*/\mu)^{-1/3} - 1, 0)/(1 + (\sigma_e^*/(3.5\mu))^2)]$, $A_{\rm 3D} = 4$, and $r = n_p / n_\pm$ (`arXiv:2609.21118` Eqs. 2–3).

#### Linearization of the 1D Advective-Annihilation PDE
Upstream pair density obeys
$$\frac{\partial n}{\partial t} - v_{\rm in}\frac{\partial n}{\partial y} = q_{\rm cap}\!\big(y;\,\sigma_e^{\rm eff}(t)\big) - a_{\rm ann} n(y, t)^2, \qquad \tau_{\rm layer}\frac{dn_{\rm eff}}{dt} + n_{\rm eff} = n_0 + n(0, t), \qquad \sigma_e^{\rm eff} = \frac{2 U_B}{n_{\rm eff} m_e c^2}.$$
Linearizing $n(y,t) = n^*(y) + \delta n(y,t)$ around steady state $(n^*, n_{\rm eff}^*, \sigma_e^*)$ gives $\delta\sigma_e^{\rm eff} = -(\sigma_e^*/n_{\rm eff}^*)\delta n_{\rm eff}$ and
$$\frac{\partial \delta n}{\partial t} - v_{\rm in}\frac{\partial \delta n}{\partial y} + 2 a_{\rm ann} n^*(y)\,\delta n = -\frac{\sigma_e^*}{n_{\rm eff}^*} q_\sigma(y)\,\delta n_{\rm eff}(t), \qquad q_\sigma(y) \equiv \left.\frac{\partial q_{\rm cap}(y;\sigma_e)}{\partial \sigma_e}\right|_{\sigma_e^*}.$$
Laplace-transforming ($\partial_t \to s$) and integrating along characteristics from $y = 0$ to $\infty$ yields the closed-loop characteristic equation
$$1 + \frac{\mathcal{G}}{1 + s\tau_{\rm layer}}\,\hat{K}_{\rm lin}(s) = 0, \qquad K_{\rm lin}(t) \equiv \frac{q_\sigma(v_{\rm in} t)\,A(v_{\rm in} t)}{\int_0^\infty q_\sigma(v_{\rm in} t')\,A(v_{\rm in} t')\,dt'}, \qquad A(y) \equiv \exp\!\left(-\frac{2 a_{\rm ann}}{v_{\rm in}}\int_0^y n^*(y')\,dy'\right),$$
with static open-loop negative-feedback gain $\mathcal{G} = -\Psi'(\sigma_e^*) = \frac{\sigma_e^*}{v_{\rm in} n_{\rm eff}^*}\int_0^\infty q_\sigma(y) A(y)\,dy$.

**Lemma (Annihilation Convexity):** *For any steady-state solution $n^*(y) \ge 0$ of $-v_{\rm in}(n^*)' = q_{\rm cap}(y;\sigma_e^*) - a_{\rm ann}n^*(y)^2$ with $q_{\rm cap}^* \ge 0$ and $a_{\rm ann} \ge 0$, the annihilation factor $A(y)$ is positive, non-increasing, and convex on $[0,\infty)$.*
*Proof:* $A(y) > 0$, $A'(y) = -\frac{2a_{\rm ann}}{v_{\rm in}} n^*(y) A(y) \le 0$, and substituting $-(n^*)' = \frac{1}{v_{\rm in}}[q_{\rm cap}^* - a_{\rm ann}(n^*)^2]$ into $A''(y) = \frac{2a_{\rm ann}}{v_{\rm in}}A(y)[\frac{2a_{\rm ann}}{v_{\rm in}}(n^*)^2 - (n^*)']$ yields
$$A''(y) = \frac{2 a_{\rm ann}}{v_{\rm in}^2} A(y)\Big[q_{\rm cap}(y;\sigma_e^*) + a_{\rm ann} n^*(y)^2\Big] \ge 0 \qquad \forall\, y \ge 0. \quad \square$$

**Theorem 5 (Repaired — Linearized Pólya–Nyquist Stabilization):** *Suppose at equilibrium $\sigma_e^*$ that the pair-deposition feedback either (i) rescales $q_{\rm cap}$ via $q_{\rm cap}(y;\sigma_e) = \Phi(\sigma_e)\bar{q}(y)$ with $\Phi'(\sigma_e^*) > 0$ and positive, decreasing, convex $\bar{q}(y)$, or more generally (ii) has $\sigma_e$-independent opacities $\kappa_{\rm in}(\epsilon), \kappa_{\rm up}(\epsilon) > 0$ (uniform upstream opacity, e.g., external-field dominated) and pointwise monotone photon-flux sensitivity $\partial F_0(\epsilon;\sigma_e)/\partial\sigma_e|_{\sigma_e^*} \ge 0$ (not identically zero) under ballistic capture $P_{\rm cap}$. Then $q_\sigma(y)$ is positive, strictly decreasing, and convex on $[0,\infty)$. By the Annihilation Convexity Lemma, $K_{\rm lin}(t) \propto q_\sigma(v_{\rm in} t) A(v_{\rm in} t)$ is also positive, strictly decreasing, and convex (since $(fg)'' = f''g + 2f'g' + fg'' \ge 0$) for any $a_{\rm ann} \ge 0$. By Pólya's theorem, $\mathrm{Re}[\hat{K}_{\rm lin}(i\omega)] > 0$ and $\mathrm{Im}[\hat{K}_{\rm lin}(i\omega)] < 0$ for all $\omega > 0$, keeping $\arg[\hat{K}_{\rm lin}(i\omega)/(1+i\omega\tau_{\rm layer})] \in (-\pi, 0)$ for all $\omega > 0$ and guaranteeing linear stability for arbitrarily large gain $\mathcal{G} > 0$.*

**Boundary & Counterexample ($\sigma_e$-Dependent Opacity):** When $\kappa_{\rm up}(\sigma_e)$ or the photon spectrum shape changes non-monotonically with $\sigma_e$, $q_\sigma(y)$ need not remain positive, decreasing, or convex even when $q_{\rm cap}(y;\sigma_e)$ is completely monotone for every $\sigma_e$. Consider $q_{\rm cap}(y;\sigma_e) = \Phi(\sigma_e)\kappa(\sigma_e)e^{-\kappa(\sigma_e)y}$ with $\Phi(\sigma_e) = \Phi_0(\sigma_e/\sigma_e^*)^{\mathcal{G}}$ and $\kappa(\sigma_e) = \kappa_0(\sigma_e/\sigma_e^*)^{-2\mathcal{G}}$ (photons becoming more penetrating in the KN tail as $\sigma_e$ increases), with $a_{\rm ann} = 0$ and $\tau_{\rm layer} = 0$. Although $q_{\rm cap}$ is a pure decaying exponential for every $\sigma_e > 0$, its derivative kernel is
$$K_{\rm lin}(t) = (2\omega_0 t - 1)\,\omega_0 e^{-\omega_0 t} \quad (\omega_0 \equiv \kappa_0 v_{\rm in}), \qquad \hat{K}_{\rm lin}(s) = \frac{1 - s/\omega_0}{(1 + s/\omega_0)^2},$$
which is negative for $t < (2\omega_0)^{-1}$, non-monotonic, and non-convex; at $\omega = \sqrt{3}\,\omega_0$, $\hat{K}_{\rm lin}(i\sqrt{3}\,\omega_0) = -1/2$, triggering a Hopf bifurcation at $\mathcal{G}_c = 2$ with zero sheet lag. Similarly, introducing a spatial exclusion zone $y < y_{\min}$ multiplies $\hat{K}_{\rm lin}(i\omega)$ by $e^{-i\omega y_{\min}/v_{\rm in}}$ and restores Hopf limit cycles.

---

## Verification

All five analytical theorems (including every repair for Issue `#15095`), microphysical kernels, published benchmarks, Radau verification of the covariant 2D cooling solver, grid-free QED KN floors, explicit-domain convergence checks, Mode A/B fixed points, and the repaired Theorem 5 derivative kernel + opacity-shift counterexample are independently verified by [`verify.py`](verify.py) (Python 3 stdlib + `numpy` + `scipy` only, no network, single-threaded BLAS).

### What `verify.py` checks
1. **Suite 1 (Microphysical kernels & cross-section hierarchy):** $\int_0^\infty R_{\rm syn}(x)\,dx = 8\pi/(27\sqrt{3})$ ($< 10^{-6}$), CZS92 BH continuity at $\kappa=25$, M87* $f_{\rm BH}(\gamma_p = 10^9) = 0.0603$, $\langle\sigma\kappa\rangle_{p\gamma}(\rho=10) = 62.1\,\mu\mathrm{b}$, and cross-section ratios $2275$ ($p\gamma$) and $193347$ (BH).
2. **Suite 2 (Theorems 1, repaired 2a–c, & repaired 3):** Verifies Theorem 1's $E_3$ formula ($< 10^{-10}$) and peaks ($0.3348, 0.3292$); verifies that old isotropic Theorem 2a is exceeded by $> 10\times$ at $\gamma_0 = 100, \ell_B = 1000$ under $v_\parallel$ conservation while the repaired two-term bound holds across $\ell_B \in [0.01, 10^6]$ for both $H_{\rm iso}$ and $H_\parallel$; verifies $\eta_{\rm ann}^{\rm 1D} = 0.807231$ and no-scattering 1D Riccati prefactors ($0.8985, 0.4903, 0.3813$); verifies the 2D $(\gamma', \gamma_\parallel)$ cooling ODE solver against `scipy.integrate.solve_ivp(..., method='Radau')` (`max integral rel err = 2.1e-12` pure syn, `6.1e-5` mixed, `4.5e-3` KN-IC); computes the grid-free $\ell_B = 0$ hadronic-coupled pure-QED hot-pair floors ($31.12, 18.41, 9.86$); and checks all explicit-domain minima and reviewer test points ($3\,\mathrm{keV}, 10\,\mathrm{keV}, 100\,\mathrm{keV}$) with medium-vs-fine resolution convergence ($\le 0.25\%$!).
3. **Suite 3 (Theorem 4):** Verifies finite-volume free+trapped proton solutions against analytical $\gamma_{p,\rm eq} = 6.774\times 10^9$, $n_{\rm free}/n_{\rm trap}$ ratios, and pileup collapse across $p_> \in \{2.0, 2.5, 3.0, 3.5\}$.
4. **Suite 4 (Astrophysical benchmarks with 2D pitch-angle cooling & 1D annihilation):** Solves M87* (fixed-$Q_p$ p-only, p+prim, free+trap $s=2.0, 2.5$), NGC 1068 (`2310.18254` $s=3$, `2410.12638` $s=2$, plus $U_{\rm rad,up} = 0$ pure-synchrotron sensitivity), and Luminous AGN ($\lambda_X = 0.2$) using column-scaled direct inner cascade solves (energy conservation $0.99999\text{--}1.0004$ on all 7 cases!), verifying 1D Riccati floor compliance, Channel III neutron dominance over Channel I pairs even with $v_\parallel$ conservation, M87* $3.9\times$ pileup boost, and NGC 1068 pion/muon PeV interception.
5. **Suite 5 (Coupled Mode A vs. Mode B fixed points & baryon-loading window):** Recomputes M87* and NGC 1068 ($\sigma_p \in [10, 10^5]$) fixed points with 2D pitch-angle upstream loading, asserting the Mode B peak near $\sigma_p = 30$ ($1.47\times 10^{41}\,\mathrm{erg\,s^{-1}}$) and $31\times$ quenching at $\sigma_p = 10^5$.
6. **Suite 6 (Repaired Theorem 5, Annihilation Lemma, Opacity-Shift Counterexample & 1D PDE):** Verifies the Annihilation Convexity Lemma ($A(L) = 0.9918$, $A' < 0$, $A'' > 0$), computes the true linearized derivative kernel $K_{\rm lin} \propto (\partial q_{\rm cap}/\partial\sigma_e) A(y)$ at NGC 1068 Mode B ($\Psi'(\sigma_e^*) = -3.104$, $26.5\%$ difference from $q_{\rm cap}$), verifies its empirical positivity/monotonicity/convexity and fourth-quadrant Nyquist locus, confirms 1D PDE stability ($\sigma_e^* = 6.22\times 10^4$, ratio $1.000$) and dead-zone $17.7\times$ Hopf cycle, and verifies the opacity-shift counterexample $q_{\rm cap} = \Phi(\sigma_e)\kappa(\sigma_e)e^{-\kappa(\sigma_e)y}$ (stable at $\mathcal{G} = 1.5 < 2$, Hopf limit cycle at $\mathcal{G} = 2.8 > 2$ with $\tau_{\rm layer} = 0$!).

### Actual output and runtime (`python3 -u /workspace/submission/PC-007133/verify.py`)
```text
PC-007133 VERIFICATION SUITE (REVISED FOR ISSUE #15095)
====================================================================================
SUITE 1: MICROPHYSICAL KERNELS & CROSS-SECTION HIERARCHY
====================================================================================
  int R_syn(x)dx = 0.537422 (analytic 0.537422); BH continuity at k=25: 1.0034
  M87* f_BH(gp=1e9, mono 0.01 eV) = 0.0603 (2602.23435 Eq. A6: ~0.06)
  sig_gg^max = 0.2123 sigma_T = 1.412e-25 cm^2
  <sigma*kappa>_pg(rho=10) = 62.1 ub; hat_sigma_BH^max = 0.73 ub
  Cross-section hierarchy: sig_gg^max / sig_pg = 2275, sig_gg^max / sig_BH = 193347
  [PASS] Suite 1
  [elapsed: 0.0s]

====================================================================================
SUITE 2: THEOREMS 1, 2 (REPAIRED PITCH-ANGLE & 1D ANNIHILATION), & 3 (EXPLICIT DOMAINS)
====================================================================================
  Theorem 1 (alpha=1): max f_box = 0.3348 (tau=0.59), max f_ball = 0.3292 (tau=0.42)
  Repaired Theorem 2a (exact v_par-conserving pure synchrotron, U_rad=0, no scattering):
    ell_B=     0.01, g0=  10.0 | ISO=3.668e-01 <= 1.419e+00 (res=2.33e-02+tr=1.40e+00) | PAR=3.459e-01 <= 1.713e+00 | [fast-scatt bnd=1.41e+00]
    ell_B=     1.00, g0=  10.0 | ISO=9.887e-02 <= 3.264e-01 (res=2.33e-02+tr=3.03e-01) | PAR=1.091e-01 <= 4.022e-01 | [fast-scatt bnd=2.60e-01]
    ell_B=     3.00, g0=2500.0 | ISO=1.549e-03 <= 2.912e-03 (res=1.10e-04+tr=2.80e-03) | PAR=1.947e-03 <= 3.542e-03 | [fast-scatt bnd=1.35e-03]
    ell_B=  1000.00, g0=   3.0 | ISO=3.852e-02 <= 5.611e-02 (res=5.26e-02+tr=3.55e-03) | PAR=6.534e-02 <= 9.325e-02 | [fast-scatt bnd=3.02e-03]
    ell_B=  1000.00, g0= 100.0 | ISO=1.934e-03 <= 3.011e-03 (res=2.70e-03+tr=3.14e-04) | PAR=3.150e-03 <= 4.776e-03 | [fast-scatt bnd=1.33e-04]
    ell_B=1000000.00, g0= 100.0 | ISO=1.880e-03 <= 2.698e-03 (res=2.70e-03+tr=6.10e-07) | PAR=3.083e-03 <= 4.400e-03 | [fast-scatt bnd=2.18e-07]
  Repaired Theorem 2c (1D-cooled annihilation): eta_ann^1D(g0->inf)=0.807231 (g0=2: 0.905045)
    => no-scattering 1D Riccati prefactors: sig_e >= 0.8985 * floor_cold, sig_h_iso >= 0.4903 * floor_cold, sig_h_par >= 0.3813 * floor_cold
  2D cooling ODE vs Radau [Pure Syn    ]: max integral rel err = 2.092e-12
  2D cooling ODE vs Radau [Mixed Syn+IC]: max integral rel err = 6.083e-05
  2D cooling ODE vs Radau [KN-IC dom   ]: max integral rel err = 4.484e-03
  Theorem 3 (QED crossing symmetry): min R_QED = 0.6100 (at s0=5.01), R_QED(1e6) = 0.9601
  Grid-free hadronic-coupled pure-QED hot-pair floor (ell_B=0, f_cas=0.25):
    [H = y_cap (alpha=1)       ] sup(f_pg*E_hot^KN)=0.12854 (s0=102363.2, tau=0.0857) => sig_h^KN >= 31.12
    [H = 0.01 y_cap (alpha=100)] sup(f_pg*E_hot^KN)=0.21731 (s0= 13752.8, tau=0.0052) => sig_h^KN >= 18.41
    [H -> 0 (alpha->inf)       ] sup(f_pg*E_hot^KN)=0.40587 (s0=     3.9, tau=0.0023) => sig_h^KN >= 9.86
  Explicit-domain minima, reviewer test points & resolution convergence (f_cas=0.25):
    D1 min (10keV, ell=316, ell_B=1e-6, H=1)        : fast= 52.41, PA_eff(ball)= 51.07, PA_eff(geom)= 51.97 (conv 0.16%)
    D1 min (10keV, ell=316, ell_B=1e-6, H=0.01)     : fast= 19.04, PA_eff(ball)= 19.03, PA_eff(geom)= 19.13 (conv 0.25%)
    D1 ell_B=0 (10keV, ell=215, ell_B=0, H=1)       : fast= 31.02, PA_eff(ball)= 31.96, PA_eff(geom)= 33.88 (conv 0.13%)
    D1 U_B>=U_ext (10keV, ell=1e3, ell_B=1e3, H=1)  : fast= 90.14, PA_eff(ball)= 90.83, PA_eff(geom)= 63.46 (conv 0.25%)
    Rev pt (3keV, ell=100, ell_B=1e-6, H=1)         : fast= 69.14, PA_eff(ball)= 66.06, PA_eff(geom)= 66.81 (conv 0.13%)
    Rev pt (100keV, ell=1e3, ell_B=1e-6, H=1)       : fast= 24.55, PA_eff(ball)= 13.04, PA_eff(geom)= 17.26 (conv 0.24%)
    Rev pt (100keV, ell=1e3, ell_B=1e-6, H=0.01)    : fast= 11.58, PA_eff(ball)=  8.35, PA_eff(geom)= 10.46 (conv 0.14%)
  [PASS] Suite 2
  [elapsed: 51.9s]

====================================================================================
SUITE 3: THEOREM 4 (3D FREE+TRAPPED COOLED ION PILEUP EXPONENT)
====================================================================================
  p_>=2.0 (nu_pile=-0.50): gp_eq=6.764e+09 (ana 6.774e+09), f_free_rad=0.1138, n_free/n_trap(0.5)=0.345, (1/sqrt2)=0.827
  p_>=2.5 (nu_pile=-0.25): gp_eq=6.764e+09 (ana 6.774e+09), f_free_rad=0.0092, n_free/n_trap(0.5)=0.325, (1/sqrt2)=0.765
  p_>=3.0 (nu_pile=+0.00): gp_eq=6.764e+09 (ana 6.774e+09), f_free_rad=0.0006, n_free/n_trap(0.5)=0.307, (1/sqrt2)=0.711
  p_>=3.5 (nu_pile=+0.25): gp_eq=6.764e+09 (ana 6.774e+09), f_free_rad=0.0001, n_free/n_trap(0.5)=0.291, (1/sqrt2)=0.664
  [PASS] Suite 3
  [elapsed: 0.0s]

====================================================================================
SUITE 4: ASTROPHYSICAL BENCHMARKS (2D PITCH-ANGLE COOLING & 1D ANNIHILATION)
====================================================================================
  [M87* fixed-Qp p-only] E_cons=1.00001, 1z sig_e'=7.24e+05 (3.4x prim)
    Upstr (2D PA): <g_arr>=3.91, w_I_par/2U_B=1.09e-05, w_III/2U_B=1.27e-03, sig_e,up=4.67e+05, sig_h_eff=778.1 (iso 779.3)
    L_nu=3.49e+41 erg/s (>100PeV: 17.8%, E_pk=26 PeV)
  [M87* fixed-Qp p+prim] E_cons=0.99999, 1z sig_e'=4.47e+03 (707.1x prim)
    Upstr (2D PA): <g_arr>=1.37, w_I_par/2U_B=1.01e-03, w_III/2U_B=3.27e-03, sig_e,up=1.69e+03, sig_h_eff=233.4 (iso 239.2)
    L_nu=9.79e+41 erg/s (>100PeV: 14.6%, E_pk=26 PeV)
  [M87* free+trap s=2.0] E_cons=1.00029, 1z sig_e'=2.18e+05 (13.5x prim)
    Upstr (2D PA): <g_arr>=3.78, w_I_par/2U_B=3.81e-05, w_III/2U_B=5.19e-03, sig_e,up=1.37e+05, sig_h_eff=190.8 (iso 191.1)
    L_nu=1.35e+42 erg/s (>100PeV: 23.8%, E_pk=67 PeV), gp_eq=4.18e+09, f_free=0.129
  [M87* free+trap s=2.5] E_cons=1.00002, 1z sig_e'=2.21e+06 (0.4x prim)
    Upstr (2D PA): <g_arr>=3.78, w_I_par/2U_B=1.67e-06, w_III/2U_B=1.33e-04, sig_e,up=1.63e+06, sig_h_eff=7379.3 (iso 7397.5)
    L_nu=3.73e+40 erg/s (>100PeV: 22.8%, E_pk=233 PeV), gp_eq=5.88e+09, f_free=0.014
  [NGC 1068 (Fiorillo+24 s=3, sig_p=1e5)] B=9.25e+04 G, ell_B=1370, E_cons=1.0002, 1z tau_T=0.68
    Upstr (2D PA+IC): <g_arr>=1.010, f_ann=0.988, sig_e,up=2142.2 (>= 1D floor 64.4), sig_h,pair=2062.2 (>= 1D par floor 27.3), sig_h,tot=220.5
    L_nu=1.29e+42 erg/s (E_pk=5.7 TeV, >1PeV=0.01%, gp_eq=8.87e+07, f_free=0.001)
  [NGC 1068 (Karavola+25 s=2, sig_p=1e5)] B=7.85e+04 G, ell_B=986, E_cons=1.0002, 1z tau_T=4.17
    Upstr (2D PA+IC): <g_arr>=1.012, f_ann=0.663, sig_e,up=226.5 (>= 1D floor 29.9), sig_h,pair=247.3 (>= 1D par floor 12.7), sig_h,tot=85.9
    L_nu=2.33e+42 erg/s (E_pk=14.5 TeV, >1PeV=0.64%, gp_eq=4.82e+07, f_free=0.127)
    [Sensitivity U_rad,up=0 pure syn]: <g_arr>=1.194, sig_h,pair=169.5, sig_h,tot=72.6
  [Luminous AGN (lam_X=0.2, s=2, sig_p=1e6)] B=2.36e+05 G, ell_B=7954, E_cons=1.0004, 1z tau_T=27.77
    Upstr (2D PA+IC): <g_arr>=1.001, f_ann=0.263, sig_e,up=188.6 (>= 1D floor 85.0), sig_h,pair=286.6 (>= 1D par floor 36.1), sig_h,tot=152.4
    L_nu=1.24e+43 erg/s (E_pk=27.0 TeV, >1PeV=0.12%, gp_eq=2.40e+07, f_free=0.190)
  [PASS] Suite 4
  [elapsed: 1.0s]

====================================================================================
SUITE 5: SELF-CONSISTENT FIXED POINTS (MODE A vs MODE B) & BARYON WINDOW
====================================================================================
  [M87* p-only Mode B] sig_e*=3.15e+06, sig_h_eff*=12979, eta_p*=4.549e-02, L_nu*=5.55e+39 erg/s
  [M87* p+prim Mode B] sig_e*=3.73e+03, sig_h_eff*=2262, eta_p*=2.379e-07, L_nu*=6.74e+35 erg/s
  NGC1068 sig_p=    10: [A] sh*= 10.0, se*=14110.2, L_nu=6.64e+40 | [B] se*=11569.3, eta_p*=5.168e-01, L_nu=1.04e+41 (B/A=1.560)
  NGC1068 sig_p=    30: [A] sh*= 29.0, se*=5789.5, L_nu=2.34e+41 | [B] se*=10383.5, eta_p*=2.186e-01, L_nu=1.47e+41 (B/A=0.628)
  NGC1068 sig_p=   100: [A] sh*= 81.3, se*=1959.4, L_nu=4.47e+41 | [B] se*=14687.1, eta_p*=8.741e-02, L_nu=1.07e+41 (B/A=0.239)
  NGC1068 sig_p=  1000: [A] sh*=214.4, se*= 977.9, L_nu=6.92e+41 | [B] se*=49327.2, eta_p*=3.183e-02, L_nu=4.87e+40 (B/A=0.070)
  NGC1068 sig_p= 10000: [A] sh*=207.4, se*= 733.4, L_nu=8.83e+41 | [B] se*=79122.6, eta_p*=1.972e-02, L_nu=3.65e+40 (B/A=0.041)
  NGC1068 sig_p=100000: [A] sh*=162.7, se*= 548.8, L_nu=1.16e+42 | [B] se*=77439.5, eta_p*=1.551e-02, L_nu=3.71e+40 (B/A=0.032)
  [PASS] Suite 5
  [elapsed: 7.5s]

====================================================================================
SUITE 6: REPAIRED THEOREM 5 (EXACT DERIVATIVE KERNEL, ANNIHILATION LEMMA & COUNTEREX)
====================================================================================
  NGC 1068 fixed point: sig_e*=7.17e+04, Psi'(sig_e*)=-3.104, -G_lin=-2.880
  Annihilation Lemma verified: A(L)=0.9918, A'<0, A''>0 everywhere
  True K_lin ~ (dq/dse)*A vs old q_cap: max rel diff = 26.5%; NGC1068 K_lin > 0, K'<0, K''>0
  True K_lin Nyquist check: min Re[K_lin_hat(iw)]=+0.00000, max Im[K_lin_hat(iw)]=+0.00000
  1D PDE [NGC 1068, tau_layer=0]:      sig_e in [6.22e+04, 6.22e+04] (ratio 1.000) -> STABLE
  1D PDE [NGC 1068, tau_layer=R_sp/c]: sig_e in [6.22e+04, 6.22e+04] (ratio 1.000) -> STABLE
  1D PDE [dead-zone y_min=2.0 y_cap]:  sig_e in [8.42e+03, 1.49e+05] (ratio 17.7x, <L_nu>=2.98e+40) -> HOPF LIMIT CYCLE
  Opacity-shift counterex [q_cap=Phi*kap*exp(-kap*y), tau_layer=0, exact G_c=2.0]:
    G=1.5 (<2): sig_e in [0.9999, 0.9999] (ratio 1.000) -> STABLE
    G=2.8 (>2): sig_e in [0.7883, 1.1981] (ratio 1.520) -> HOPF LIMIT CYCLE despite monotone-convex q_cap!
  [PASS] Suite 6
  [elapsed: 1.3s]

====================================================================================
ALL 6 VERIFICATION SUITES PASSED IN 61.72 s
====================================================================================
```
Exit status: `0`; total runtime: `61.72 s`.

---

## Sources

All arXiv sources listed below were opened and verified directly from their LaTeX source archives:

1. Sironi, L., Uzdensky, D. A., & Giannios, D. (2025), *Relativistic Magnetic Reconnection in Astrophysical Plasmas: A Powerful Mechanism of Nonthermal Emission*, ARA&A 63, 127 — https://arxiv.org/abs/2506.02101
2. Petropoulou, M., Karavola, D., & Sironi, L. (2026), *The role of Bethe-Heitler pair production in reconnection-driven flares in M87**, ApJL 1000, L28 — https://arxiv.org/abs/2602.23435
3. Hakobyan, H., Levinson, A., Sironi, L., Philippov, A., & Ripperda, B. (2025), *Reconnection-driven Flares in M87*: Proton-Synchrotron-powered GeV Emission*, ApJL 995, L73 — https://arxiv.org/abs/2507.14002
4. Mancini, N., Comisso, L., & Sironi, L. (2026), *Energy Partition in Relativistic Electron–Positron–Ion Reconnection* — https://arxiv.org/abs/2609.21118
5. Fiorillo, D. F. G., Petropoulou, M., Comisso, L., Peretti, E., & Sironi, L. (2024), *TeV neutrinos and hard X-rays from relativistic reconnection in the corona of NGC 1068*, ApJL 961, L14 — https://arxiv.org/abs/2310.18254
6. Karavola, D., Petropoulou, M., Fiorillo, D. F. G., Comisso, L., & Sironi, L. (2025), *Neutrino and pair creation in reconnection-powered coronae of accreting black holes*, JCAP — https://arxiv.org/abs/2410.12638
7. French, O., Werner, G. R., & Begelman, M. C. (2026), *Can magnetic reconnection power neutrino emission from AGN coronae?* — https://arxiv.org/abs/2605.10559
8. Mbarek, R., Wu, J., & Most, E. R. (2026), *Hadronic Processes, Plasma Evolution and Neutrino Emission in Magnetic Towers of Neutron-Star Merger Remnants* — https://arxiv.org/abs/2605.24083
9. Yuan, C., Fiorillo, D. F. G., Petropoulou, M., & Liu, Q. (2025/2026), *Coupled Time-Dependent Proton Acceleration and Leptonic-Hadronic Radiation in Turbulent Supermassive Black Hole Coronae* — https://arxiv.org/abs/2508.08233
10. Ambrosone, A., & Fiorillo, D. F. G. (2026), *The imprint of neutron escape on non-thermal protons in AGN coronae* — https://arxiv.org/abs/2611.21047
11. Sanchez Zaballa, J. M., Karavola, D., & Petropoulou, M. (2026), *Neutrinos from magnetized Seyfert coronae: Probing magnetic reconnection with IceCube* — https://arxiv.org/abs/2612.39446
12. Argyropoulos, K. X., Petropoulou, M., & Bacchini, F. (2026), *A dynamical-system approach to relativistic magnetic reconnection with pair production* — https://arxiv.org/abs/2612.31554
13. Mehlhaff, J. M., Werner, G. R., Uzdensky, D. A., & Begelman, M. C. (2021), *Pair-Regulated Klein-Nishina Relativistic Magnetic Reconnection with Applications to Blazars and Accreting Black Holes*, MNRAS 508, 4532 — https://arxiv.org/abs/2107.01297
14. Mehlhaff, J. M., Werner, G. R., Uzdensky, D. A., & Begelman, M. C. (2024), *Kinetic simulations and gamma-ray signatures of Klein-Nishina relativistic magnetic reconnection* — https://arxiv.org/abs/2306.14261
15. Chen, A. Y., Uzdensky, D. A., & Dexter, J. (2023), *Synchrotron Pair Production Equilibrium in Relativistic Magnetic Reconnection*, ApJ 944, 173 — https://arxiv.org/abs/2209.03249
16. Hakobyan, H., Philippov, A., & Spitkovsky, A. (2019), *Effects of synchrotron cooling and pair production on collisionless relativistic reconnection*, ApJ 877, 53 — https://arxiv.org/abs/1809.10772
17. Kelner, S. R., & Aharonian, F. A. (2008), *Energy spectra of gamma-rays, electrons and neutrinos produced at interactions of relativistic protons with low energy radiation*, Phys. Rev. D 78, 034013 — https://arxiv.org/abs/0803.0688
18. Klinger, M., Rudolph, A., Rodrigues, X., Yuan, C., Fichet de Clairfontaine, G., et al. (2024), *AM$^3$: An Open-Source Tool for Time-Dependent Lepto-Hadronic Modeling of Astrophysical Sources*, ApJS — https://arxiv.org/abs/2312.13371
19. Landau, L. D., & Lifshitz, E. M. (1975), *The Classical Theory of Fields*, §76; Svensson, R. (1982), ApJ 258, 321; Gedalin, M. (1993), Phys. Rev. E 47, 4354.

---

## Comparison with known results

- **Physics Commons GitHub Issues `#10207` and `#15095`:** Issue `#10207` (challenge upheld 2026-12-27) established that the hot-magnetization feedback question originates in Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, Sec. 8.1 and Sec. 6.2.2 item v), rather than `arXiv:2602.23435`. This revision addresses all three technical points requested on Issue `#15095` (documented point-by-point in [`CHANGES.md`](CHANGES.md)).
- **M87* magnetospheric flares (`arXiv:2602.23435`, `arXiv:2507.14002`):** Petropoulou, Karavola & Sironi (`arXiv:2602.23435`) found one-zone cold enrichment $n_\pm^{\rm(prim+sec)} \simeq 560\,n_\pm^{\rm(prim)}$ ($\sigma_e' \simeq 10^{3.8}$). Our one-zone limit reproduces this ($\sigma_e' = 4.47\times 10^3$, $707\times$ primary), while our two-zone covariant pitch-angle transfer shows: (i) even with $v_\parallel$ conservation raising $\langle\gamma_{\rm arr}\rangle$ to $1.37\text{--}3.91$, upstream pair enthalpy remains small ($w_{\rm I,\parallel}/2U_B = 1.09\times 10^{-5}$ protons-only, $1.01\times 10^{-3}$ with primary pairs) and subdominant to slab-escaping photomeson neutrons ($w_{\rm III}/2U_B = 1.27\text{--}5.19\times 10^{-3}$), keeping $\sigma_{h,\rm eff} = 190.8\text{--}778.1 \gg 1$; (ii) lowering $\sigma_{e,\rm up}$ to $1.69\times 10^3 \ll \gamma_{e,\rm rad} = 3.7\times 10^6$ invalidates the strong-cooling X-point assumption of H25 and collapses $\eta_p^*$ to $2.38\times 10^{-7}$ in Mode B unless 3D post-X-point acceleration overrides X-point partition; and (iii) Theorem 4 reveals a $\nu_{\rm pile} = -1/2$ free-proton pileup at $\gamma_{p,\rm eq} = 4.18\times 10^9$ enhancing $L_\nu$ by $3.9\times$ and $> 100\,\mathrm{PeV}$ output by $5.2\times$.
- **AGN coronae and NGC 1068 (`arXiv:2310.18254`, `arXiv:2410.12638`, `arXiv:2605.10559`, `arXiv:2611.21047`, `arXiv:2612.39446`):** Our one-zone limit reproduces $\tau_T = 0.68$ (`2310.18254`) and $4.17$ (`2410.12638`). In two-zone transfer with 2D pitch-angle cooling and 1D annihilation, coronal X-rays damp $v_\parallel \to 0$ ($\langle\gamma_{\rm arr}\rangle = 1.001\text{--}1.012$) while even pure synchrotron cooling ($U_{\rm rad,up}=0$) obeys the 1D Riccati floor ($\sigma_{e,\rm up} = 226.5\text{--}2142 \ge 29.9\text{--}64.4$; $\sigma_{h,\rm pair} = 247.3\text{--}2062$ [$169.5$ at $U_{\rm rad,up}=0$]; $\sigma_{h,\rm tot} = 85.9\text{--}220.5$). French, Werner & Begelman (`arXiv:2605.10559`) operate in transrelativistic $\sigma_p \in [0.18, 0.70]$ turbulence, whereas Sanchez Zaballa et al. (`arXiv:2612.39446`) constrain $\sigma_p \lesssim 10^4$ from IceCube; our Mode B closure independently yields a baryon-loading peak near $\sigma_p \simeq 30$ ($31\times$ quenching at $\sigma_p = 10^5$) and shows pion/muon synchrotron cooling diverts the $s=2$ PeV pileup back into pairs.
- **Turbulent coronae & magnetar towers (`arXiv:2508.08233`, `arXiv:2605.24083`):** Yuan et al. (`arXiv:2508.08233`) coupled stochastic Fokker–Planck proton acceleration to cascades without sheet geometry, and Mbarek, Wu & Most (`arXiv:2605.24083`) analyzed $pp$ cascades in $B \sim 10^{15}\text{--}10^{16}\,\mathrm{G}$ magnetar towers ($\ell_B \gg 10^6$), emphasizing pitch-angle damping in strong fields. Our repaired Theorem 2c shows that even with zero pitch-angle scattering and zero IC drag, 1D-cooled annihilation caps pair loading at $\sigma_{h,\rm pair}^{\rm 1D,\parallel} \gtrsim 0.381\sqrt{\ell_B} \gtrsim 400$ at $\ell_B \gg 10^6$.
- **Purely leptonic pair-regulated reconnection (`arXiv:1809.10772`, `arXiv:2107.01297`, `arXiv:2209.03249`, `arXiv:2306.14261`, `arXiv:2612.31554`):** Mehlhaff et al. (`arXiv:2107.01297`, `arXiv:2306.14261`) found hot-enthalpy $\sigma_h$ regulation to $\mathcal{O}(1\text{--}10)$ and swing cycles in thin pure-pair KN sheets ($\delta_s \ll \lambda_{\gamma\gamma}$), and Chen et al. (`arXiv:2209.03249`) treated cold synchrotron pair equilibrium without $v_\parallel$ conservation. Theorems 1–3 quantify why macroscopic hadronic slabs ($H \ge \beta_{\rm in} L$) cannot replicate Mehlhaff-type hot-enthalpy $\sigma_h$ collapse across soft-to-medium X-ray domains while pinpointing the thin-layer hard-X-ray cold-pair corner where $\sigma_h$ can approach $\sim 8\text{--}13$; repaired Theorem 5 establishes rigorous Pólya–Nyquist stabilization for fixed-opacity monotone-flux feedback while demonstrating via an opacity-shift counterexample why $\sigma_e$-dependent opacity can destabilize even monotone-convex $q_{\rm cap}$.
