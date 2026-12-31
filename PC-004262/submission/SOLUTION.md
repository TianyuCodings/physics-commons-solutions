# PC-4262: Modulated Three-Band Loop-Current Supercells Reach 36–39 meV Bare Antinodal Gaps Only in Fine-Tuned $P=4$ `Fock`/`sym` Resonances and Fall Below 35 meV After $Z_{\rm ARPES}$ Renormalization

## Result

Across a dense parameter, model, coupling, and $\mu$-grid-converged scan of modulated $\Theta_{II}$ orbital loop-current textures (`cond-mat/0201036`, `cond-mat/0507214`) in the published three-band $\mathrm{CuO}_2$ Emery models (`arXiv:0803.3983`, `arXiv:1106.6060`, `arXiv:1305.7275`) and Varma's one-band supercell model (`arXiv:1903.04699`), **we withdraw our earlier $29\text{ meV}$ bare maximum and bare sub-$35\text{ meV}$ ceiling**: on a converged $10\times 10$ mini-BZ chemical-potential grid ($80\times 80$ effective primitive BZ) with unclipped whole-cut spectral unfolding ($\omega \in [-1.0, +1.0]\text{ eV}$), **bare ($Z=1$) $8\times 8$ ($P=4$) true-vortex Fock supercells in `Emery_D2` at $p=0.12$ DO reach the bottom of the observed $35\text{--}75\text{ meV}$ cuprate antinodal pseudogap range**—opening bare antinodal gaps of **$\Delta_{\rm AN} = 36.0\text{--}37.0\text{ meV}$** across $r/t \in [0.23, 0.27]$ (`36.0 meV` at $r/t=0.23, 0.25\text{--}0.27$ and `37.0 meV` at $r/t=0.24$, converging to `38–39 meV` on $16\times 16$ / continuum $k_B T=5\text{ meV}$ grids; `30 meV` on $10\times 10$ and `34 meV` on $12\times 12\text{--}16\times 16$ at $r/t=0.30$) while keeping nodal gaps small (**$\Delta_{\rm N} = 0\text{--}3\text{ meV}$**, coherent nodal weight $A_{\rm N}/A_0 = 0.55\text{--}0.64$). Likewise, `Weber14_Cu4s` Fock $P=4$ reaches `40.0 meV` bare at $r/t=0.43$ ($\Delta_{\rm N}=0\text{ meV}$, though with nodal weight crushed to $A_{\rm N}/A_0 = 0.115$), and underdoped `Emery_D2` $P=4$ with larger $r/t$ reaches `54.0 meV` bare ($p=0.10, r/t=0.32$) and `64.0 meV` bare ($p=0.08, r/t=0.40$, crushed $A_{\rm N}/A_0=0.204$). Consequently, **the sub-$35\text{ meV}$ ceiling now rests directly on ARPES quasiparticle bandwidth/velocity renormalization $Z_{\rm ARPES}$**: using properly matched observables in `Emery_D2`—the coherent occupied ARPES band bottom $Z_{\rm occ} = 0.50/1.86 = 0.268$ (`cond-mat/0607319`), the near-$E_F$ ($0\text{--}7\text{ meV}$) nodal Fermi velocity at $p\approx 0.12$ $Z_{v_F} = 1.40/5.18 = 0.270$ (`1002.2630`), the conservative $30\text{--}40\text{ meV}$ universal nodal velocity $Z_{v_{\rm mid}} = 1.80/5.18 = 0.347$ (`1002.2630`), and three-band LDA+DMFT $Z_{\rm DMFT}\approx 0.20\text{--}0.24$ (`1005.3100`)—the bare $36\text{--}39\text{ meV}$ $p=0.12$ gaps scale down to **$9.7\text{--}10.5\text{ meV}$** ($Z_{\rm occ}/Z_{v_F}$) or **$12.5\text{--}13.5\text{ meV}$** (conservative $Z_{v_{\rm mid}}$; remaining $\le 25.0\text{--}26.4\text{ meV}$ even at above-kink velocity $Z_{\rm hi}=0.58\text{--}0.68$, `cond-mat/0102227`, `1002.2630`; reaching $35\text{ meV}$ at $p=0.12$ requires $Z \ge 0.90\text{--}0.95$). Together with the severe commensuration and disorder fragility of this $P=4$ resonance (collapsing to $0\text{--}5\text{ meV}$ at $P=2,5$, to $3.0\pm 2.5\text{ meV}$ in short-range disordered domains $\xi=2.5a$ at $r/t=0.25$, and to $4\text{ meV}$ at fixed $r/t=0.25, p=0.08$), its reliance on macroscopic inter-cell $\mathrm{Cu_4O_4}$ plaquette fluxes ($\pm 0.98$–$2.33\text{ rad}$ at $p=0.12$, up to $\pm 3.04\text{ rad}$ at $p=0.08$), four flaws in `arXiv:1903.04699`, the renormalized orbital-moment shortfall vs. Squires-calibrated neutron intensities ($4\text{--}10\times$ at conservative $Z_{v_{\rm mid}}$, $5\text{--}23\times$ at $Z_{\rm occ}$), Biot-Savart NMR field amplification in vortices ($242\text{--}519\times$), and $(\mathbf{k},-\mathbf{k})$ pair-breaking sensitivity, our results **continue to motivate a companion-order interpretation**—now explicitly resting on **$Z_{\rm ARPES}$ renormalization, commensuration/disorder fragility, and moment/NMR constraints** rather than a bare $Z=1$ sub-$35\text{ meV}$ obstruction:

1. **Four-flaw refutation of the modulated loop-current supercell derivation in `arXiv:1903.04699`**:
   - *Flaw 1 (Pure-gauge bulk)*: The four-domain radial bulk configuration $H_1(A\text{--}D)$ of Eq. (7) is a discrete gradient $\mathbf{A}=\nabla\chi$ on the square lattice ($\max|E_{\rm bulk}-E_0| = 4.44\times 10^{-15}$).
   - *Flaw 2 (Wrong momentum form factor)*: The exact Fourier transform of the real-space boundary current Hamiltonian $H_b$ [Eq. (14)] produces a $\sin(p_x+g_x/2)\pm\sin(p_y+g_y/2)$ vertex rather than the $\cos p_x - \cos p_y$ vertex written in Eq. (15). For $\mathbf{g}_2=(\pi/P,-\pi/P)$ at $P=9, \phi=0.45$, the exact matrix element is **$5.30\times$ larger at the node** ($0.11026\,t$) than at the antinode ($0.02081\,t$), with a 4-vector RMS ratio $\mathrm{RMS}_{\rm N}/\mathrm{RMS}_{\rm AN} = 1.73\times$—opposite to $d$-wave pseudogap anisotropy.
   - *Flaw 3 (Unphysical "Pauli blocking" of single-particle hybridization)*: Zeroing same-sign matrix elements in Eqs. (16)–(17) destroys exact $\pm\mathbf{g}$ second-order cancellation and manufactures an artificial gap pinned to $E_F$ that unphysically grows with $P$ ($A_{\rm AN}(0)/A_0: 0.657 \to 0.187$, $\omega_{\rm peak}: -0.022\,t \to -0.060\,t$ from $P=4$ to $12$ at $2\phi/P=0.10$). Exact $(2P)^2\times(2P)^2$ Bloch diagonalization of Eq. (14) leaves the antinode ungapped at $P=6\text{--}12$ ($A_{\rm AN}(0)/A_0 = 0.583\text{--}0.791$) while strongly depleting the node ($A_{\rm N}(0)/A_0 = 0.218\text{--}0.246$).
   - *Flaw 4 (Fixed-moment $1/P$ vanishing)*: At fixed physical local current phase $\phi=0.20\text{ rad}$, boundary scattering vanishes as $O(t\phi/P)$ ($0.0829\,t \to 0.0185\,t$ for $P=4\to 12$, $A_{\rm AN}(0)/A_0 \to 0.871$).

2. **Global three-band orbital-moment ceiling, matched ARPES $Z$ calibration, and Squires neutron audit**:
   - Exact gauge-invariant, all-bond current-wire calibration of uniform $\Theta_{II}$ (`cond-mat/0201036`, `cond-mat/0507214`) in the published three-band Emery models at $p=0.12$ ($\mathcal{I}\mathcal{T}$ error $\le 8.0\times 10^{-16}$, gauge error $\le 8.9\times 10^{-16}$, Kirchhoff error $\le 4.2\times 10^{-17}$) bounds the maximum attainable neutron-equivalent moment across **all** fluxes $\Phi\in[0,\pi]$ to $M_{c,\max}(Z=1) = 0.0579\,\mu_B$ (`Weber09_LDA`), $0.0760\,\mu_B$ (`Emery_D2`), and $0.0291\,\mu_B$ (`Weber14_Cu4s`, where Cu-$4s$ $t'_{pp}=-1.0\text{ eV}$ shunts half the Cu–O current into non-scattering linear bonds).
   - Properly matching ARPES observables to the corresponding bare three-band quantities yields tight, mutually consistent quasiparticle renormalization factors: (i) comparing Graf et al.'s coherent low-energy occupied band bottom at $\Gamma$ ($\approx 0.5\text{ eV}$ below $E_F$, `cond-mat/0607319`; whereas their high-energy $1.3\text{--}1.4\text{ eV}$ scale matches bare LDA $W_{\rm occ}=1.42\text{ eV}$ in `Weber09_LDA`, ratio $0.95$) against the bare occupied electron bandwidth $W_{\rm occ}^{\rm bare} = 1.42, 1.86, 1.81\text{ eV}$ gives **$Z_{\rm occ} = 0.352, 0.268, 0.276$**; (ii) comparing Vishik et al.'s laser-ARPES near-$E_F$ ($0\text{--}7\text{ meV}$, $p\approx 0.12$) nodal Fermi velocity $v_F \approx 1.40\text{ eV}\cdot\text{\AA}$ and doping-independent mid-energy ($30\text{--}40\text{ meV}$) universal nodal velocity $v_{\rm mid} \approx 1.80\text{ eV}\cdot\text{\AA}$ (`1002.2630`) against $v_{F,\rm N}^{\rm bare} = 4.35, 5.18, 2.97\text{ eV}\cdot\text{\AA}$ gives **$Z_{v_F} = 0.322, 0.270, 0.471$** and conservative **$Z_{v_{\rm mid}} = 0.413, 0.347, 0.606$** (consistent with three-band LDA+DMFT $Z_{\rm DMFT}\approx 0.20\text{--}0.24$ at $p\approx 0.12$, `1005.3100`). Applying $Z_{\rm occ}$ lowers the orbital-moment ceiling to **$0.0080\text{--}0.0204\,\mu_B$** (and conservative $Z_{v_{\rm mid}}$ gives **$0.0176\text{--}0.0264\,\mu_B$**).
   - Reproducing `arXiv:2602.17311` Sec. 3.3 ($I_{\rm pt}=5.694\text{ mbarn}$, $I_{\rm wire}=3.660\text{ mbarn}$, ratio $0.6429$ at $M_c=0.10\,\mu_B$) shows those monolayer numbers use $r_0^2 = (\gamma r_e)^2 = 290.6\text{ mbarn}$ rather than the exact single-layer Squires prefactor $(r_0/2)^2 = 72.65\text{ mbarn}/\mu_B^2$ ($I_{\rm pt}=1.423$, $I_{\rm wire}=0.915\text{ mbarn/layer}$). With the exact current-wire cross-section, the observed $2\text{--}6\text{ mbarn/f.u.}$ crisscrossed bilayer YBCO $\mathbf{q}=0$ signal (`1–3 mbarn/layer`, `cond-mat/0509210`, `1501.04919`, `2103.13295`, `2602.17311`) requires **$M_c = 0.105\text{--}0.181\,\mu_B$ per triangle**—$4\text{--}10\times$ above the conservative $Z_{v_{\rm mid}}$ ceiling ($5\text{--}23\times$ above the coherent $Z_{\rm occ}$ ceiling).

3. **Inter-Cell Curl–Flux Theorem, dense $r/t$ scan of $8\times 8$ Fock vortices (bare $36\text{--}39\text{ meV}$ resonance), and $Z_{\rm ARPES}$-dependent sub-$35\text{ meV}$ ceiling**:
   - On the three-band $\mathrm{CuO}_2$ lattice, any tangential anapole vortex ($\nabla\times\mathbf{\Omega}\neq 0$) enforces the exact discrete Stokes identity $\Phi_{\mathrm{Cu_4O_4}} - \Phi_{\mathrm{O_4}} = \sum_{\text{4 corners}}\Phi_\triangle \pmod{2\pi}$ (verified to $<10^{-13}$): the four corner triangles sum to **$\pm 2\Phi_\triangle$ along every domain wall** and **$\pm 4\Phi_\triangle$ at every vortex core**. Thus `pp`, `dp`, and `sym`/Fock phase placements are physically inequivalent: `pp` confines this flux to inter-cell $\mathrm{O}_4$ diamonds ($\Phi_{\mathrm{Cu_4O_4}}=0$), `dp` injects it wholly into 8-site $\mathrm{Cu_4O_4}$ plaquettes ($\Phi_{\mathrm{O_4}}=0$), and Fock coupling ($t_{pd}+i r_{pd}, t_{pp}+i r_{pp}$ with $\theta=\arctan(r/t)$, $\Phi_\triangle = 3\theta$) splits it as $|\Phi_{\mathrm{O_4}}|\in\{0, 2\theta, 4\theta\}$ and $|\Phi_{\mathrm{Cu_4O_4}}|\in\{0, 4\theta, 8\theta\}$ (reaching **$1.96\text{ rad}$ at $r/t=0.25$** and **$2.33\text{ rad}$ at $r/t=0.30$** at vortex cores!).
   - Dense $19$-point scan of `Emery_D2` $8\times 8$ ($P=4$) true-vortex Fock ($p=0.12$, $10\times 10$ $\mu$ grid, unclipped $\omega\in[-1.0, +1.0]\text{ eV}$ whole-cut unfolding with local refinement) across $r/t\in[0.05, 0.60]$ establishes **four distinct regimes**:
     - *Nearly ungapped `pp` & weak-coupling Fock regime*: All `pp`-gauge textures remain nearly ungapped ($\Delta_{\rm AN} = 0\text{--}3\text{ meV}$ in `Emery_D2`, $0\text{--}7\text{ meV}$ in `Weber14_Cu4s`), as does Fock for $r/t \le 0.15$ ($\Delta_{\rm AN} = 0\text{--}2\text{ meV}$).
     - *Bare-$36\text{--}39\text{ meV}$ antinode-selective $P=4$ `Fock`/`sym` resonance ($r/t \in [0.23, 0.27]$)*: Bare ($Z=1$) antinodal gaps **reach $36.0\text{--}37.0\text{ meV}$** on the $10\times 10$ $\mu$ grid (`36.0` at $r/t=0.23, 0.25, 0.26, 0.27$; `37.0` at $r/t=0.24$; electron binding energy $\omega_e = -36\text{ to }-37\text{ meV}$, $M_c^{\rm eff}=0.0386\text{--}0.0452\,\mu_B$ uniform / $0.0438\,\mu_B$ supercell mean at $r/t=0.25$) with gapless coherent nodes (**$\Delta_{\rm N}=1\text{--}3\text{ meV}$**, $A_{\rm N}/A_0 = 0.55\text{--}0.64$, $A_{\rm N}(0)/A_{\max} \ge 0.975$). On denser $16\times 16$ / continuum ($k_B T=5\text{ meV}$) grids, $r/t=0.24\text{--}0.25$ converges to **$38\text{--}39\text{ meV}$** ($\Delta_{\rm N}=4\text{--}5\text{ meV}$), $r/t=0.27$ to **$37\text{--}38\text{ meV}$**, and $r/t=0.30$ rises from $30\text{ meV}$ ($10\times 10$ refined at $s=+0.108$) to **$34\text{ meV}$** ($\Delta_{\rm N}=0\text{ meV}$). Broadening $\gamma=5\text{ meV}$ confirms a genuine bare band gap (`36.0 meV`, $A_{\rm mg}/A_0=0.013$), and pure-Peierls `sym` gauge at identical $\Phi_\triangle = 3\arctan(r/t)$ reproduces it identically (`36.0 meV` at $\Phi_\triangle=0.735$), showing it is driven by the split inter-cell curl flux rather than bond-amplitude modulation. Crucially, a weak folded shadow band crosses $E_F$ at $s\approx +0.22$ ($A(0)/A_0 = 0.210$), while the dominant peak at $s=+0.22$ sits at $\omega_{\rm hole} = -355\text{ meV}$, which had caused round-1's clipped $[-0.25,+0.25]\text{ eV}$ window and 2-stage zoom to jump off the main antinodal crossing.
     - *Non-monotonic collapse and high-$r/t$ / cross-model regimes*: For $r/t = 0.30\to 0.40$, $\Delta_{\rm AN}$ falls non-monotonically back to $17\text{ meV}$; for extreme $r/t=0.50\text{--}0.60$, bare $\Delta_{\rm AN}$ rises to $36\text{--}47\text{ meV}$ (`39 meV` at $r/t=0.50$, $16\times 16$), **but** the node is simultaneously gapped or crushed ($\Delta_{\rm N}=42\text{ meV}$ at $r/t=0.50\text{--}0.55$, $A_{\rm N}/A_0 = 0.034\text{--}0.137$). In `Weber14_Cu4s` Fock $P=4$, dense scanning through $r/t=0.40\text{--}0.45$ uncovers a bare peak of **$40.0\text{ meV}$ at $r/t=0.43$** ($\Delta_{\rm N}=0\text{ meV}$, though nodal weight is crushed to $A_{\rm N}/A_0 = 0.115$ and $Z\Delta_{\rm AN} = 11.0\text{ meV}$ at $Z_{\rm occ}=0.276$ / $24.2\text{ meV}$ even at conservative $Z_{v_{\rm mid}}=0.606$). `Weber14_Cu4s dp` $P=4$ reaches $49\text{--}50\text{ meV}$ bare at $\Phi=1.30\text{--}1.40$ only while opening a larger nodal gap ($\Delta_{\rm N}=58\text{--}115\text{ meV}$), `Emery_D2 dp` $P=4$ stays $\le 23\text{ meV}$ bare across $\Phi\in[0.20,1.20]$, `Weber09_LDA` Fock $P=4$ stays $\le 13\text{ meV}$ bare, and short-period $P=1,2$ `dp` vortices open $75\text{--}263\text{ meV}$ nodal gaps while leaving the antinode gapless ($0\text{--}2\text{ meV}$).
     - *Why the sub-$35\text{ meV}$ ceiling now rests on $Z_{\rm ARPES}$ (plus commensuration/disorder fragility)*: Scaling the bare $36\text{--}39\text{ meV}$ `Emery_D2` $p=0.12$ peak by $Z_{\rm DMFT}=0.22$, $Z_{\rm occ}/Z_{v_F}=0.268\text{--}0.270$, or conservative $Z_{v_{\rm mid}}=0.347$ yields **$7.9\text{--}8.6\text{ meV}$**, **$9.7\text{--}10.5\text{ meV}$**, and **$12.5\text{--}13.5\text{ meV}$**, respectively (remaining $21.4\text{--}26.4\text{ meV} < 35\text{ meV}$ even at above-kink high-energy velocity $Z_{\rm hi}=0.58\text{--}0.68$; reaching $35\text{ meV}$ at $p=0.12$ requires $Z_{\min} = 0.90\text{--}0.95$). Even under non-uniform renormalization that scales kinetic hoppings $t\to Zt$ while leaving $r$ bare (`verify.py` Pillar 3C(v)), $\Delta_{\rm AN}$ stays $\le 24\text{ meV}$ (collapsing to $0\text{ meV}$ if $\Delta$ is kept bare) while the node opens a $60\text{--}74\text{ meV}$ gap ($A_{\rm N}/A_0 = 0.11\text{--}0.16$). Independently of $Z_{\rm ARPES}$, the bare resonance requires exact long-range $P=4$ ($8\times 8$) nesting ($2k_{F,\rm AN}\approx \pi/4$): at fixed $r/t=0.25$ it collapses to **$0\text{ meV}$ ($P=2$), $11\text{ meV}$ ($P=3$), $5\text{ meV}$ ($P=5$)**, collapses to **$3.0\pm 2.5\text{ meV}$ in disordered short-range domains ($\xi=2.5a$)**, and drops to $4\text{ meV}$ at fixed $r/t=0.25, p=0.08$. While allowing $r/t$ to increase with underdoping shifts the bare $P=4$ resonance to larger bare gaps ($54.0\text{ meV}$ at $p=0.10, r/t=0.32$; $64.0\text{ meV}$ at $p=0.08, r/t=0.40$), it does so only by crushing nodal weight ($A_{\rm N}/A_0 \to 0.204$) and injecting $\pm 2.48\text{--}3.04\text{ rad}$ ($\approx\pi$) inter-cell fluxes, while $Z_{\rm ARPES}\Delta_{\rm AN}$ stays at $14.5\text{--}22.2\text{ meV}$ (and even lower using the doping-suppressed underdoped $Z$, `1002.2630`, `1005.3100`)—well below the $50\text{--}75\text{ meV}$ observed pseudogap at $p=0.08\text{--}0.10$ (`1209.6514`).

4. **$Z$-independent odd-in-$\mathbf{k}$ asymmetry and static $(\mathbf{k},-\mathbf{k})$ $d$-wave pair-breaking bound**:
   - Because both $\delta\varepsilon_{\rm odd}(\mathbf{k}) = \frac{1}{2}|\varepsilon(\mathbf{k})-\varepsilon(-\mathbf{k})|$ and $M_c$ scale linearly with uniform $Z$, their ratio is strictly **$Z$-independent**: $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm N})/M_c = 7.05\text{--}8.74\text{ eV}/\mu_B$ and $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm AN})/M_c = 2.07\text{--}7.05\text{ eV}/\mu_B$.
   - Within a static zero-momentum $(\mathbf{k},-\mathbf{k})$ $d$-wave pairing model ($\Delta_0 = 55\text{ meV}$), even $M_c = 0.0226\,\mu_B$ ($\Phi=0.40\text{ rad}$ in `Emery_D2`) yields $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm N}) = 197.1\text{ meV}$ ($2290\times$ above Berg–Chen–Kivelson's `0710.0113` $\lesssim 1\text{ K}$ nodal-pocket bound) and $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm AN}) = 78.5\text{ meV}$, closing the $(\mathbf{k},-\mathbf{k})$ antinodal gap ($54.0 \to 2.0\text{ meV}$, $A_{\rm AN}(0)/A_0: 0.121 \to 0.926$). This test applies specifically to static $(\mathbf{k},-\mathbf{k})$ $d$-wave pairing and does not cover finite-momentum PDW or strong-coupling Mott/AF gaps.

5. **Unified neutron topology, vortex NMR-field amplification, and revised companion-order interpretation**:
   - Along $(H,0,0)$ the single-cell $\Theta_{II}$ neutron amplitude is strictly proportional to $s_y(\mathbf{R})$ (and along $(0,K,0)$ to $s_x(\mathbf{R})$). Only **tangential anapole vortices** ($\nabla\cdot\mathbf{\Omega}=0$) reproduce the Bounoua et al. (`2111.00525`, `2302.01870`) biaxial $(0.5,0)/(0,0.5)$ peaks with zero scattering at $(0.5,0.5)$, whereas radial sinks (`1903.04699` Eq. 7) give zero intensity along $(H,0)$ and $(0,K)$. A $20\times 20$ hybrid texture with $f=0.16$ tangential $2\times 2$ core reproduces the observed $10\text{--}15\times$ ratio ($I_{\rm near(1,0)}/I_{\rm near(0.5,0)} = 11.7$).
   - Exact Biot-Savart integration shows that clustering $\Theta_{II}$ cells into a tangential $2\times 2$ vortex (or the $f=0.16$ hybrid core) **amplifies** static local NMR fields because four same-sign $+M_c$ triangles coalesce at the core: $|B_{\rm ap}(\mathrm{YBCO})|$ jumps from $66.9\text{ G}$ ($223\times$ the Wu et al. `<0.3 G` bound, `1404.1617`) to **$155.5\text{--}155.8\text{ G}$ ($518\text{--}519\times$)**, and $|B_{\rm ap}(\mathrm{Hg1201})|$ jumps from $28.9\text{ G}$ ($72\times$ the Mounce et al. `<0.4 G` bound, `1304.6415`) to **$96.7\text{--}97.1\text{ G}$ ($242\text{--}243\times$)**.
   - Combining $Z_{\rm ARPES}$ rescaling, the commensuration/disorder fragility and macroscopic inter-cell flux of the $P=4$ bare resonance, the $4\text{--}10\times$ (conservative $Z_{v_{\rm mid}}$) to $5\text{--}23\times$ ($Z_{\rm occ}$) renormalized moment shortfall, static NMR exclusion (requiring fluctuations $\tau \sim 10\text{ ns}$), and $(\mathbf{k},-\mathbf{k})$ pair-breaking—alongside the ILL D7 upper bound of **$1.7\text{ mbarn}$** on $\mathbf{q}=0$ scattering in Hg1201-UD55 ($p\approx 0.064, T^*\sim 370\text{ K}$, `2412.03524`, reduced from $\sim 13\text{ mbarn}$ in Hg1201-UD71 though comparable to the $\sim 1.7\text{ mbarn}$ signal in Hg1201-OP95 on 4F1 rather than a demonstrated absence)—**motivates a companion-order interpretation**, while explicitly acknowledging that bare ($Z=1$) static $P=4$ Fock/`sym` band folding no longer exhibits a sub-$35\text{ meV}$ ceiling.

## Claim

partial result

## Which open part

Problem PC-4262 asks (posed in Bourges, Bounoua, and Sidis, `arXiv:2103.13295` Sec. 4.2, and restated as open in Bounoua et al., `arXiv:2602.17311` Sec. 5): given that a uniform $\mathbf{q}=0$ $\Theta_{II}$ loop-current state shifts dispersion without opening the cuprate pseudogap, **(1)** does spatial modulation of the magnetic texture (such as Varma's $2P\times 2P$ supercell or Bounoua et al.'s short-range $\mathbf{q}=1/2$ / hybrid anapole-vortex texture) causally contribute to opening the antinodal pseudogap while preserving nodal Fermi arcs, or **(2)** is the near-$\mathbf{q}=0$ signal a companion to another gap-producing state, and how are the scattering wavevectors, spectral depletion, and onset coincidences reconciled?

- **Established here (partial result)**:
  1. Exact analytical and numerical refutation of the four specific flaws in Varma's one-band $2P\times 2P$ supercell derivation (`1903.04699`).
  2. Exact three-band Emery calibration at $p=0.12$ ($\mathcal{I}\mathcal{T}$ symmetry, all-bond orbital-moment ceilings $M_{c,\max}$, matched occupied-bandwidth/nodal-velocity $Z_{\rm ARPES}$ calibration, $Z$-independent $\delta\varepsilon_{\rm odd}/M_c$ ratios), the discrete Stokes Inter-Cell Curl–Flux Theorem for both Peierls (`pp`, `dp`, `sym`) and Fock-decoupled couplings, the Squires prefactor audit of `2602.17311` Sec. 3.3, the tangential-vortex vs. radial-sink neutron selection rule ($f\approx 0.16 \Rightarrow I_0/I_{1/2}=11.7$), and Biot-Savart NMR field amplification in vortices and the $f=0.16$ hybrid core.
  3. Dense, $\mu$-grid-converged ($10\times 10\text{--}16\times 16$) whole-cut spectral unfolding across three Emery parameter sets showing that **bare ($Z=1$) $8\times 8$ ($P=4$) Fock and `sym`-Peierls vortices DO reach $36\text{--}39\text{ meV}$ antinodal gaps at $p=0.12$ ($r/t=0.23\text{--}0.27$) with gapless coherent nodes ($0\text{--}3\text{ meV}$)** (and $40\text{ meV}$ bare in `Weber14_Cu4s` Fock at $r/t=0.43$ with crushed nodal weight $0.115$, plus $54\text{--}64\text{ meV}$ bare in underdoped `Emery_D2` $p=0.10, 0.08$ at larger $r/t=0.32\text{--}0.40$), while demonstrating that: (a) **the sub-$35\text{ meV}$ ceiling rests on $Z_{\rm ARPES}$ rescaling** ($9.7\text{--}10.5\text{ meV}$ at $Z_{\rm occ}/Z_{v_F}=0.27$, $12.5\text{--}13.5\text{ meV}$ at conservative $Z_{v_{\rm mid}}=0.35$, and $<26.4\text{ meV}$ even at above-kink $Z_{\rm hi}\le 0.68$), and (b) even at bare $Z=1$, the $P=4$ gap is a fragile nesting commensuration resonance that collapses under period change ($P=2,3,5$) or short-range disorder ($\xi=2.5a \Rightarrow 3.0\pm 2.5\text{ meV}$) and relies on large inter-cell $\mathrm{Cu_4O_4}$ plaquette fluxes ($\pm 0.98\text{--}2.33\text{ rad}$ at $p=0.12$, up to $\pm 3.04\text{ rad}$ at $p=0.08$).
  4. Quantitative characterization of $(\mathbf{k},-\mathbf{k})$ $d$-wave pair-breaking by uniform $\Theta_{II}$ and a physically motivated **companion-order interpretation** explicitly conditioned on $Z_{\rm ARPES}$ renormalization, commensuration/disorder fragility, and moment/NMR bounds.

- **Remaining open (explicit scope limitations)**:
  - **Branch (1) is not exhaustively settled in full generality**: our supercell calculations treat imposed classical Peierls/Fock fields within static single-particle band theory plus uniform (and tested non-uniform kinetic-only) $Z_{\rm ARPES}$ rescaling; they do not rule out strongly correlated many-body vertex corrections, non-uniform bond-current states within uniform-flux phases (e.g., Liu & Aji, Phys. Rev. B **113**, 045140, 2026), or self-consistent three-band Hubbard/Mott mechanisms outside static band unfolding. (As checked directly in Pillar 3C(v), scaling only kinetic hoppings $t\to Zt$ while keeping $r$ bare still leaves $\Delta_{\rm AN} = 24.0\text{ meV}$ if $\Delta\to Z\Delta$ or $0.0\text{ meV}$ if $\Delta$ stays bare, while opening a $60\text{--}74\text{ meV}$ nodal gap.)
  - **Scope of the pair-breaking test**: Pillar 5 examines only a static zero-momentum $(\mathbf{k},-\mathbf{k})$ $d$-wave BCS pairing gap; it does not test coexistence with finite-momentum PDW, density-wave, or strong-coupling Mott/AF pseudogap states.
  - **Experimental status at very low doping**: In Hg1201-UD55 ($p\approx 0.064$, `2412.03524`), the ILL D7 measurement places an upper bound of $1.7\text{ mbarn}$ on $\mathbf{q}=0$ scattering—comparable to the $\sim 1.7\text{ mbarn}$ signal reported near optimal doping in Hg1201-OP95 on 4F1—so higher-sensitivity triple-axis experiments at very low doping (and in YBCO$_{6.4}$, `2602.17311` Sec. 5) are still required to determine whether $\mathbf{q}=0$ magnetism strictly vanishes or persists at $\lesssim 1.7\text{ mbarn}$.
  - **3D apical-oxygen / mother-state identification**: A microscopic 3D apical-oxygen/interlayer orbital-current model accounting for the measured $\sim 45^\circ\pm 20^\circ$ moment tilt (`cond-mat/0509210`, `2103.13295`) and steep $Q_L$ form-factor decay, and an unambiguous experimental discrimination among candidate gap-producing mother states (short-range AF / topological spin liquid `1808.04826`, $d$-BDW `1906.08280`, or PDW `1406.4959`), remain open.

## Derivation

### 1. Exact Audit of Varma (2019) `arXiv:1903.04699`

Varma (`1903.04699`) models a $2P\times 2P$ periodic supercell of four $\Theta_{II}$ anapole domains on the square lattice with bare dispersion
$$\varepsilon_0(\mathbf{k}) = -2t(\cos k_x + \cos k_y) + 4t'\cos k_x\cos k_y, \qquad t'=0.6\,t, \quad p=0.12,$$
which places $\mu = -1.3744\,t$, $\mathbf{k}_{F,\mathrm{AN}}=(\pi, 0.2218\pi)$, and $\mathbf{k}_{F,\mathrm{N}}=(0.3391\pi, 0.3391\pi)$.

- **Flaw 1 (Pure-gauge bulk)**: In Eq. (7) of `1903.04699`, the four domains carry Peierls bond phases $\phi_x(x,y) = \phi\,\mathrm{sgn}(x)$ and $\phi_y(x,y) = \phi\,\mathrm{sgn}(y)$ (radial source/sink). Defining the periodic triangle-wave gauge function $\chi(x,y) = \phi(\tilde x + \tilde y)$ with $\tilde u = u$ for $0\le u\le P$ and $\tilde u = 2P-u$ for $P\le u\le 2P$, we have $\phi_x = \chi(x+1,y)-\chi(x,y)$ and $\phi_y = \chi(x,y+1)-\chi(x,y)$ everywhere. Hence $H_{\rm bulk} = U_\chi^\dagger H_0 U_\chi$ with zero flux on every plaquette; numerical diagonalization at $P=4, \phi=0.35$ confirms $\max|E_{\rm bulk}-E_0| = 4.44\times 10^{-15}$.

- **Flaw 2 (Exact Fourier transform $\sin\leftrightarrow\cos$ error between Eqs. 14 and 15)**: For any real-space bond current operator $J_x(\mathbf{r}) = i(c^\dagger_{\mathbf{r}}c_{\mathbf{r}+\hat x} - \mathrm{h.c.})$,
  $$\langle\mathbf{p}|J_x(\mathbf{r})|\mathbf{p}+\mathbf{g}\rangle = \frac{1}{N}e^{i\mathbf{g}\cdot\mathbf{r}}\left(i e^{i(p_x+g_x)} - i e^{-i p_x}\right) = -\frac{2}{N} e^{i(\mathbf{g}\cdot\mathbf{r}+g_x/2)}\sin\!\left(p_x + \tfrac{g_x}{2}\right).$$
  The cosine form factor $\cos p_x - \cos p_y$ arises **only** at the staggered $(\pi,\pi)$ wavevector ($g_x=\pi \Rightarrow \sin(p_x+\pi/2)=\cos p_x$). For Varma's supercell boundary Hamiltonian $H_b$ [Eq. (14)] at small $\mathbf{g} = (\pm \pi/P, \pm \pi/P)$, the exact vertex is proportional to $F_x(g_x)\sin(p_x+g_x/2) - F_y(g_y)\sin(p_y+g_y/2)$. Because $F_y(-\pi/P) = F_x^*(+\pi/P) \approx -F_x(+\pi/P)$ for $P\gg 1$:
  - On $\mathbf{g}_1=(+\pi/P,+\pi/P)$, the vertex vanishes identically on the node $p_x=p_y$.
  - On $\mathbf{g}_2=(+\pi/P,-\pi/P)$, the two terms **add constructively** at the node ($\propto 2\sin k_N$), whereas at the antinode $(\pi, k_y)$ the $x$-term vanishes as $-\sin(\pi/2P)\approx 0$.

  Direct numerical evaluation of $\langle\mathbf{p}|H_b|\mathbf{p}+\mathbf{g}\rangle$ from Eq. (14) at $P=9, \phi=0.45$ confirms $|\langle\mathbf{k}_{F,\mathrm{N}}|H_b|\mathbf{k}_{F,\mathrm{N}}+\mathbf{g}_2\rangle| = 0.11026\,t$ versus $|\langle\mathbf{k}_{F,\mathrm{AN}}|H_b|\mathbf{k}_{F,\mathrm{AN}}+\mathbf{g}_2\rangle| = 0.02081\,t$ (**$5.30\times$ larger at the node**; $|\langle(\pi,0)|H_b|(\pi,0)+\mathbf{g}_2\rangle| = 0.02222\,t$), giving a 4-vector RMS ratio $\mathrm{RMS}_{\rm N}/\mathrm{RMS}_{\rm AN} = 0.07797/0.04495 = 1.73\times$.

- **Flaw 3 (Unphysical "Pauli blocking" in Eqs. 16–17)**: In a quadratic single-particle Hamiltonian $H = H_0 + H_b$, Bloch eigenstates have no occupancy-dependent exclusion of matrix elements. Because $\xi_0(\mathbf{p}_F\pm\mathbf{g}) \approx \pm\mathbf{v}_F\cdot\mathbf{g}$, second-order level repulsion from $+\mathbf{g}$ and $-\mathbf{g}$ cancels at $E_F$:
  $$\delta E^{(2)}(\mathbf{p}_F) \approx \frac{|M_{+\mathbf{g}}|^2}{-\mathbf{v}_F\cdot\mathbf{g}} + \frac{|M_{-\mathbf{g}}|^2}{+\mathbf{v}_F\cdot\mathbf{g}} \approx 0.$$
  Varma's Eqs. (16)–(17) artificially zero $\overline{M}_{0i}$ whenever $\xi_0(\mathbf{p})\,\xi_0(\mathbf{p}+\mathbf{g}_i) \ge 0$, manufacturing a one-sided gap that grows with $P$ even at fixed $2\phi/P=0.10$ (Table 1). Removing Pauli blocking collapses the gap, and exact $(2P)^2\times(2P)^2$ diagonalization of Eq. (14) restores antinodal weight ($0.583\to 0.791$ for $P=6\to 12$) while crushing the node ($0.218\text{--}0.246$).

- **Flaw 4 (Fixed-moment scaling)**: Holding the local phase $\phi=0.20\text{ rad}$ fixed causes boundary scattering to decay as $1/P$: $|\langle\mathbf{k}_{F,\mathrm{AN}}|H_b|\mathbf{k}_{F,\mathrm{AN}}+\mathbf{g}_1\rangle|$ drops from $0.08291\,t$ ($P=4$) to $0.01845\,t$ ($P=12$) and $A_{\rm AN}(0)/A_0$ recovers from $0.214$ to $0.871$.

### 2. Three-Band Emery Model: Uniform $\mathbf{q}=0$ $\mathcal{I}\mathcal{T}$ Theorem, All-Bond Moment Ceiling, Matched ARPES $Z$ Calibration, and $Z$-Independent Odd-in-$\mathbf{k}$ Ratio

We work in the published three-band hole-representation Cu($3d_{x^2-y^2}$)–O$_x$($2p_x$)–O$_y$($2p_y$) Emery Hamiltonian for Varma's $\Theta_{II}$ phase (`cond-mat/0201036`, `cond-mat/0507214`, `0803.3983`, `1106.6060`, `1305.7275`) on a periodic lattice of $L_x\times L_y$ unit cells ($a = 3.85\,\text{\AA}$, `2602.17311` Sec. 3.2), with onsite charge-transfer splitting $\Delta = \varepsilon_p - \varepsilon_d$ and published parameter sets:
- `Weber09_LDA` (`0803.3983`): $t_{pd}=1.30$, $t_{pp}=0.65$, $t'_{pp}=0$, $\Delta=3.50\text{ eV}$;
- `Emery_D2` (`0803.3983`, `1106.6060`): $t_{pd}=1.30$, $t_{pp}=0.65$, $t'_{pp}=0$, $\Delta=2.00\text{ eV}$;
- `Weber14_Cu4s` (`1305.7275`): $t_{pd}=1.40$, $t_{pp}=0.30$, $t'_{pp}=-1.00$, $\Delta=2.00\text{ eV}$ (Cu-$4s$ indirect O–O hopping).

Note on energy sign convention: in the hole representation, occupied hole states satisfy $E_{\rm hole} \le \mu$ (filling $(1+p)/2$ of the lowest band), so electron ARPES binding energy relative to $E_F$ is $\omega_e = -(E_{\rm hole} - \mu) = -\omega_{\rm hole}$ ($\omega_e < 0$ occupied electron states below $E_F$ down to the band bottom at $\Gamma=(0,0)$, where $E_{\rm hole}(\Gamma)=0$; $\omega_e > 0$ unoccupied electron states above $E_F$ up to $M=(\pi,\pi)$). Hence the bare **occupied electron** bandwidth from $E_F$ to $\Gamma$ is $W_{\rm occ}^{\rm bare} = E_{\rm hole}(\Gamma) - \mu = 1.42, 1.86, 1.81\text{ eV}$ (out of total $\Gamma\to M$ bandwidth $W_{\rm tot}^{\rm bare} = 3.25, 3.99, 2.80\text{ eV}$).

1. **Exact $\mathcal{I}\mathcal{T}$ symmetry and gaplessness of uniform $\mathbf{q}=0$ $\Theta_{II}$**: For uniform $A=(+,+)$, $U_{\mathcal{I}}(\mathbf{k})\,H^*(\mathbf{k})\,U_{\mathcal{I}}^\dagger(\mathbf{k}) = H(\mathbf{k})$ with $U_{\mathcal{I}}(\mathbf{k}) = \mathrm{diag}(1, -e^{ik_x}, -e^{ik_y})$ (verified to $\le 8.0\times 10^{-16}$). Uniform $\Theta_{II}$ preserves Kramers degeneracy and lattice translation (leaving the conduction band gapless), while breaking $\mathcal{I}$ and $\mathcal{T}$ individually to produce $\varepsilon_0(\mathbf{k}) \neq \varepsilon_0(-\mathbf{k})$.

2. **Exact all-bond orbital-moment calibration and global ceiling**: Directed bond hole current is $J_{i\to j} = -2\sum_\sigma \mathrm{Im}[H_{ij}\langle c^\dagger_{i\sigma}c_{j\sigma}\rangle]$ (eV). For a triangle of area $A_\triangle = a^2/8$,
   $$\frac{M_c}{\mu_B} = \frac{m_e a^2}{4\hbar^2} J_{\rm loop} = 0.486305\text{ eV}^{-1}\cdot J_{\rm loop},$$
   so $M_c = 0.10\,\mu_B$ requires $I_{\rm loop} = 50.05\,\mu\text{A}$ ($J_{\rm loop} = 0.2056\text{ eV}$). Evaluating the exact Fourier transform of all 10 bond currents per cell at $\mathbf{Q}=(1,0,0)$,
   $$j_y(1,0,0) = \sum_{b=1}^{10} J_b\,\Delta y_b\,e^{-i 2\pi x_{b,\mathrm{mid}}}\,\mathrm{sinc}(\Delta x_b), \qquad M_c^{\rm eff} = 0.486305\text{ eV}^{-1}\cdot|j_y(1,0,0)|,$$
   and maximizing over $\Phi\in[0,\pi]$ at $p=0.12$ yields $M_{c,\max}(Z=1) = 0.0579\,\mu_B$ (`Weber09_LDA`), $0.0760\,\mu_B$ (`Emery_D2`), and $0.0291\,\mu_B$ (`Weber14_Cu4s`) (Table 2).

3. **Matched experimental & DMFT calibration of $Z_{\rm ARPES}$ (critical for the revised sub-$35\text{ meV}$ ceiling)**: Bare tight-binding three-band models omit strong Mott/Hubbard correlation narrowing of the Zhang–Rice singlet band (`cond-mat/0208504`, `1005.3100`, where Mott correlations collapse the parent-compound bandwidth to $W\simeq 0.3\text{ eV}$). Because photoemission probes only **occupied** electron states ($E_F \to \Gamma$), we match each experimental observable strictly to the corresponding bare three-band quantity:
   - *Coherent occupied ARPES bandwidth ratio $Z_{\rm occ} = W_{\rm occ}^{\rm coh}/W_{\rm occ}^{\rm bare}$*: Graf et al. (`cond-mat/0607319`, PRL 98, 067004, Abstract & p. 4) track the occupied dispersion from $E_F$ down to $\Gamma$: while the high-energy branch beyond $E_2\approx 0.8\text{ eV}$ recovers the unrenormalized LDA scale ($\approx 1.3\text{--}1.4\text{ eV}$ below $E_F$, matching `Weber09_LDA`'s bare occupied bandwidth $W_{\rm occ}^{\rm bare}=1.42\text{ eV}$ with ratio $1.35/1.42 = 0.95$), the **coherent low-energy quasiparticle branch** reaches the band bottom at $\Gamma$ at **$\approx 0.5\text{ eV}$ below $E_F$**. Comparing $0.50\text{ eV}$ against $W_{\rm occ}^{\rm bare} = 1.42, 1.86, 1.81\text{ eV}$ gives **$Z_{\rm occ} = 0.352$ (`Weber09_LDA`), $0.268$ (`Emery_D2`), and $0.276$ (`Weber14_Cu4s`)**.
   - *Nodal Fermi-velocity ratios $Z_{v_F}$ and conservative $Z_{v_{\rm mid}}$*: High-resolution laser ARPES on underdoped Bi2212 (`1002.2630`, Vishik et al., PRL 104, 207002, pp. 2–3 & Figs. 2–3) directly measures both the doping-independent mid-energy ($30\text{--}40\text{ meV}$, below the $70\text{ meV}$ kink) "universal" nodal velocity **$v_{\rm mid} \approx 1.80\text{ eV}\cdot\text{\AA}$** (consistent with Zhou et al., Nature **423**, 398, 2003) and the near-$E_F$ ($0\text{--}7\text{ meV}$) nodal Fermi velocity **$v_F(p\approx 0.12) \approx 1.40\text{ eV}\cdot\text{\AA}$** (falling monotonically from $\approx 1.6\text{ eV}\cdot\text{\AA}$ at $p=0.14$ to $\approx 0.8\text{ eV}\cdot\text{\AA}$ at $p=0.076$). Against our exact bare nodal velocities $v_{F,\rm N}^{\rm bare} = 4.35, 5.18, 2.97\text{ eV}\cdot\text{\AA}$, this yields **$Z_{v_F}(0\text{--}7\text{ meV}) = 0.322, 0.270, 0.471$** (matching $Z_{\rm occ}=0.268$ in `Emery_D2` to $<1\%$!) and conservative **$Z_{v_{\rm mid}}(30\text{--}40\text{ meV}) = 0.413, 0.347, 0.606$**. Even an extreme above-kink velocity benchmark ($v_{\rm hi} \sim 3.0\text{--}3.5\text{ eV}\cdot\text{\AA}$ from the $\lambda'+1\approx 2.0$ nodal kink ratio at $p=0.12$, `cond-mat/0102227` Fig. 1f and `1002.2630` Fig. 2a) gives $Z_{\rm hi} = 0.58\text{--}0.68$ in `Emery_D2`.
   - *Three-band LDA+DMFT benchmark*: Direct three-band LDA+DMFT for hole-doped LSCO (`1005.3100`, Weber, Haule, and Kotliar, PRB 82, 125107, Fig. 2) yields **$Z_{\rm DMFT} \approx 0.20\text{--}0.24$** at $p\approx 0.12$ (decreasing further toward $\sim 0.10\text{--}0.15$ at $p\approx 0.05\text{--}0.08$).
   - Throughout Tables 2–3 we adopt the **conservative** $Z_{v_{\rm mid}}$ (`0.413, 0.347, 0.606`) as our primary upper-bound renormalization factor while also reporting the tighter coherent $Z_{\rm occ}$ (`0.352, 0.268, 0.276`) and $Z_{v_F}$ (`0.322, 0.270, 0.471`) values.

4. **$Z$-independent odd-in-$\mathbf{k}$ ratio**: Under uniform $H\to Z H$, both $\delta\varepsilon_{\rm odd}(\mathbf{k})$ and $M_c^{\rm eff}$ scale linearly with $Z$, making $\delta\varepsilon_{\rm odd}(\mathbf{k})/M_c^{\rm eff}$ strictly $Z$-invariant: $7046\text{--}8743\text{ meV}/\mu_B$ at $\mathbf{k}_{F,\mathrm{N}}$ and $2070\text{--}7053\text{ meV}/\mu_B$ at $\mathbf{k}_{F,\mathrm{AN}}$ (Table 2).

### 3. Inter-Cell Curl–Flux Theorem, Dense $r/t$ Scan of $8\times 8$ Fock Vortices, and Methodological/Physical Analysis

On the 2D three-band $\mathrm{CuO}_2$ lattice, discrete Stokes' theorem around every inter-cell $\mathrm{O}_4$ diamond centered at $(x+\tfrac{1}{2}, y+\tfrac{1}{2})$ and its enclosing 8-site $\mathrm{Cu_4O_4}$ plaquette gives
$$\Phi_{\mathrm{Cu_4O_4}}(x+\tfrac{1}{2}, y+\tfrac{1}{2}) - \Phi_{\mathrm{O_4}}(x+\tfrac{1}{2}, y+\tfrac{1}{2}) \equiv \Phi_{\mathrm{UR}}(x,y) + \Phi_{\mathrm{UL}}(x+1,y) + \Phi_{\mathrm{LL}}(x+1,y+1) + \Phi_{\mathrm{LR}}(x,y+1) \pmod{2\pi}.$$
In `verify.py` Pillar 3A (verified to $<10^{-13}$ for both Peierls and Fock couplings):
- For any **tangential anapole vortex** ($\nabla\cdot\mathbf{\Omega}=0$, $\nabla\times\mathbf{\Omega}\neq 0$), the four corner fluxes sum to **$\pm 2\Phi_\triangle$ along every straight domain wall** and **$\pm 4\Phi_\triangle$ at every vortex core** (whereas radial sinks give $0$ everywhere).
- Pure `pp` Peierls phases confine this flux to $\mathrm{O}_4$ diamonds ($\Phi_{\mathrm{Cu_4O_4}}=0$, $|\Phi_{\mathrm{O_4}}|\in\{0,2\Phi,4\Phi\}$); pure `dp` phases inject it wholly into $\mathrm{Cu_4O_4}$ plaquettes ($\Phi_{\mathrm{O_4}}=0$, $|\Phi_{\mathrm{Cu_4O_4}}|\in\{0,2\Phi,4\Phi\}$).
- In **Fischer–Kim Fock-decoupled coupling** (`1106.6060`), active Cu–O and O–O hoppings acquire complex phases $\theta = \arctan(r/t)$ (when $r_{pd}/t_{pd} = r_{pp}/t_{pp} = r/t$), giving intra-cell triangle flux $\Phi_\triangle = 3\theta$ and splitting the inter-cell curl flux as **$|\Phi_{\mathrm{O_4}}|\in\{0, 2\theta, 4\theta\}$** and **$|\Phi_{\mathrm{Cu_4O_4}}|\in\{0, 4\theta, 8\theta\}$**. Specifically, at $r/t = 0.25$ ($\Phi_\triangle = 0.735\text{ rad}$), $|\Phi_{\mathrm{Cu_4O_4}}| = 0.980\text{ rad}$ on domain walls and **$1.960\text{ rad}$ ($0.62\pi$) at vortex cores**; at $r/t = 0.30$ ($\Phi_\triangle = 0.874\text{ rad}$), $|\Phi_{\mathrm{Cu_4O_4}}| = 1.166\text{ rad}$ on walls and **$2.332\text{ rad}$ ($0.74\pi$) at cores** (rising to **$3.04\text{ rad} \approx \pi$** at $r/t=0.40$).

#### Methodological Upgrade (Dense $\mu$ Grid, Unclipped Spectral Window, and Whole-Cut Scanning)

Our round-1 script had three numerical limitations that obscured the peak antinodal gap in $8\times 8$ Fock vortices: (i) it sampled only $r/t = 0.20$ and $0.50$; (ii) its $8\times 8$ chemical potential used a coarse $4\times 4$ mini-BZ grid ($32\times 32$ effective primitive BZ, shifting $\mu$ by $5\text{--}10\text{ meV}$); and (iii) its energy window was clipped to $[-0.25, +0.25]\text{ eV}$ while its 2-stage zoom tracked only the maximum of $A(\mathbf{k},0)$. At $r/t = 0.24\text{--}0.28$, a **weak folded shadow band** crosses $E_F$ at $s\approx +0.22$ ($\mathbf{k}=(\pi, 0.22\pi)$) with weight $A(0)/A_0 = 0.210$, while the true dominant quasiparticle peak at $s=+0.22$ lies at $\omega_{\rm hole} = -355.0\text{ meV}$ (outside $[-0.25, +0.25]\text{ eV}$, verified in Pillar 3B). Clipping the energy window caused `argmax` to misidentify the weak shadow peak as dominant at $s=+0.22$.

In Round 2 (`verify.py` Pillars 3B–3E), we eliminate all three limitations:
1. We determine $\mu_{\rm sc}$ on a **denser $10\times 10$ mini-BZ grid** for all $8\times 8$ supercells ($80\times 80$ effective primitive BZ, exploiting runtime-verified exact $D_4$ 8-fold eigenvalue symmetry to $<10^{-11}$ for speed without approximation), and explicitly verify convergence across $4\times 4$, $10\times 10$, $12\times 12$, $16\times 16$, and Fermi-smeared $10\times 10$ ($k_B T = 5\text{ meV}$) grids.
2. We unfold $A(\mathbf{p},\omega)$ over the **unclipped full window $\omega \in [-1.0, +1.0]\text{ eV}$** ($1\text{ meV}$ step, $\gamma = 20\text{ meV}$, plus $\gamma = 5\text{ meV}$ verification) across the **entire antinodal L-path** $s\in[-0.30, +0.35]$ and **entire nodal path** $s\in[0.25, 0.60]$ with local fine refinement around both the global minimum-gap locus $s_{\rm mg}$ and maximum-$A(0)$ locus $s_{k_G}$.

#### Key Findings from the Dense $r/t$ Scan (Table 3A) and Mechanism/Cross-Model Audits (Table 3B, Pillars 3C–3E)

1. **Bare ($Z=1$) $8\times 8$ Fock vortices reach $36\text{--}39\text{ meV}$ at $p=0.12$ with gapless coherent nodes**:
   Scanning $19$ values $r/t \in [0.05, 0.60]$ in `Emery_D2` $8\times 8$ ($P=4$) true-vortex Fock at $p=0.12$ ($10\times 10$ $\mu$ grid, Table 3A) reveals a sharp antinode-selective resonance across $r/t = 0.23\text{--}0.27$:
   - At **$r/t = 0.23$** ($M_c^{\rm eff} = 0.0386\,\mu_B$): bare $\Delta_{\rm AN} = \mathbf{36.0\text{ meV}}$ ($\omega_e = -36.0\text{ meV}$, $s_{\rm mg}=+0.090$), $\Delta_{\rm N} = \mathbf{3.0\text{ meV}}$ ($A_{\rm N}/A_0 = 0.642$, $A_{\rm N}(0)/A_{\max} = 0.983$).
   - At **$r/t = 0.24$** ($M_c^{\rm eff} = 0.0403\,\mu_B$): bare $\Delta_{\rm AN} = \mathbf{37.0\text{ meV}}$ ($\omega_e = -37.0\text{ meV}$, $s_{\rm mg}=+0.095$, $A_{\rm mg}/A_0 = 0.201$, $A_0/A_{\max} = 0.356$), while $\Delta_{\rm N} = \mathbf{3.0\text{ meV}}$ ($A_{\rm N}/A_0 = 0.612$, $A_{\rm N}(0)/A_{\max} = 0.975$). On denser grids, $r/t=0.24$ converges to `38 meV` ($12\times 12$ and $10\times 10+5\text{ meV}$) and **$39\text{ meV}$** ($16\times 16$, $\Delta_{\rm N}=5\text{ meV}$).
   - At **$r/t = 0.25$** ($M_c^{\rm eff} = 0.0418\,\mu_B$ uniform; $0.0438\,\mu_B$ supercell mean, $0.0409$ bulk / $0.0469$ core): bare $\Delta_{\rm AN} = \mathbf{36.0\text{ meV}}$ ($\omega_e = -36.0\text{ meV}$, $s_{\rm mg}=+0.100$, $A_{\rm mg}/A_0 = 0.177$, $A_0/A_{\max} = 0.361$, with occupied electron peak at $-36.0\text{ meV}$ and unoccupied electron peak at $+45.0\text{ meV}$), while $\Delta_{\rm N} = \mathbf{2.0\text{ meV}}$ ($A_{\rm N}/A_0 = 0.596$, $A_{\rm N}(0)/A_{\max} = 0.990$). On denser grids, $\Delta_{\rm AN}$ is $35\text{ meV}$ ($12\times 12$), **$39\text{ meV}$** ($16\times 16$), and **$38\text{ meV}$** ($10\times 10 + k_B T = 5\text{ meV}$), with $\Delta_{\rm N} = 0\text{--}4\text{ meV}$.
   - At **$r/t = 0.26\text{--}0.27$** ($M_c^{\rm eff} = 0.0436\text{--}0.0452\,\mu_B$): bare $\Delta_{\rm AN} = \mathbf{36.0\text{ meV}}$ ($10\times 10$; $37\text{--}38\text{ meV}$ on $16\times 16$ / continuum) with $\Delta_{\rm N} = \mathbf{1.0\text{ meV}}$ ($A_{\rm N}/A_0 = 0.550\text{--}0.574$).
   - At **$r/t = 0.30$** ($M_c^{\rm eff} = 0.0496\,\mu_B$ uniform / $0.0517\,\mu_B$ SC mean): bare $\Delta_{\rm AN} = 30.0\text{ meV}$ on $10\times 10$ refined at $s_{\rm mg}=+0.108$ (and $37.0\text{ meV}$ right at the bare Fermi crossing $s=+0.100$), rising to **$34.0\text{ meV}$** on $12\times 12, 16\times 16$, and $10\times 10+5\text{ meV}$ (and $36\text{ meV}$ on $4\times 4$) with $\Delta_{\rm N} = \mathbf{0\text{--}3\text{ meV}}$ ($A_{\rm N}/A_0 = 0.462$).
   - Narrowing the broadening to $\gamma = 5\text{ meV}$ leaves the bare gap unchanged (`36.0 meV` at $r/t=0.25$ with $A_{\rm mg}/A_0 = 0.013$; `31.0 meV` at $r/t=0.30$), and exact $\mathrm{AN}_x=\mathrm{AN}_y$, $\mathrm{N}_+=\mathrm{N}_-$ symmetry holds to $<10^{-6}$.
   - **Pure-Peierls `sym`-gauge equivalence**: Replacing additive Fock coupling by pure-Peierls symmetric phases ($\theta_{dp}=\theta_{pp}=\Phi_\triangle/3$ at $\Phi_\triangle = 3\arctan(r/t)$, with zero bond-amplitude modulation $\sqrt{1+(r/t)^2}$) yields **identical gaps** (`36.0 meV` at $\Phi_\triangle=0.735$, `29.0 meV` at $\Phi_\triangle=0.874$). Thus the bare $36\text{--}39\text{ meV}$ gap is a genuine band-folding effect driven by the split `dp`+`pp` inter-cell curl flux ($\Phi_{\mathrm{Cu_4O_4}}$ + $\Phi_{\mathrm{O_4}}$), not an artifact of additive hopping magnitude growth.

2. **Non-monotonic collapse and high-$r/t$ / cross-model behavior (Table 3A & Pillars 3D–3E)**:
   - Beyond $r/t = 0.27$, $\Delta_{\rm AN}$ falls non-monotonically to $17.0\text{ meV}$ at $r/t=0.40$ while nodal weight drops to $0.203$. At extreme $r/t = 0.50\text{--}0.55$, bare $\Delta_{\rm AN}$ rises again to $36\text{--}41\text{ meV}$ (`39 meV` on $16\times 16$ at $r/t=0.50$, revising the coarse-$4\times 4$ `29 meV` value), **but the node opens an equally large or larger gap** ($\Delta_{\rm N} = 42\text{ meV}$, $A_{\rm N}/A_0 = 0.034\text{--}0.076$). At $r/t=0.60$ ($r_{pd}=0.78\text{ eV}$), $\Delta_{\rm AN}=47\text{ meV}$ while nodal spectral weight is crushed to $A_{\rm N}/A_0 = 0.137$ ($86\%$ destroyed).
   - Cross-model checks on the same $10\times 10$ $\mu$ grid and unclipped whole cut confirm:
     - `Emery_D2 dp P=4`: peaks at $23.0\text{ meV}$ bare ($\Phi=0.30$, $\Delta_{\rm N}=1\text{ meV}$), drops to $16.0\text{ meV}$ at $\Phi=0.40$ (revised from coarse-$4\times 4$ `23.0 meV`), and collapses to $0\text{ meV}$ at $\Phi=0.60\text{--}0.80$ as nodal gapping ($32\text{--}71\text{ meV}$) takes over.
     - `Weber14_Cu4s Fock P=4`: dense scanning through $r/t=0.40\text{--}0.45$ reveals a narrow bare resonance reaching **$40.0\text{ meV}$ bare at $r/t=0.43$** (`34.0, 39.0, 40.0, 35.0 meV` at $r/t=0.40, 0.42, 0.43, 0.45$; $\Delta_{\rm N}=0\text{--}1\text{ meV}$), **but** nodal spectral weight is already crushed to **$A_{\rm N}/A_0 = 0.103\text{--}0.159$** ($84\text{--}90\%$ destroyed) and $Z_{\rm ARPES}$ rescaling lowers the `40.0 meV` peak to **$11.0\text{ meV}$** ($Z_{\rm occ}=0.276$) or **$24.2\text{ meV}$** even at conservative $Z_{v_{\rm mid}}=0.606$. `Weber14_Cu4s dp P=4` gives $25.0\text{ meV}$ bare at $\Phi=1.20$ ($\Delta_{\rm N}=0\text{ meV}$; $Z_{\rm occ}\Delta_{\rm AN}=6.9\text{ meV}$, $Z_{v_{\rm mid}}\Delta_{\rm AN}=15.2\text{ meV}$) and reaches $49\text{--}50\text{ meV}$ at $\Phi=1.30\text{--}1.40$ **only alongside much larger nodal gaps** ($\Delta_{\rm N}=58\text{--}115\text{ meV}$).
     - `Weber09_LDA Fock P=4`: stays $\le 13.0\text{ meV}$ bare ($Z_{v_{\rm mid}}\Delta_{\rm AN} \le 5.4\text{ meV}$) across $r/t\in[0.20, 0.50]$.
     - All `pp`-gauge textures (Uniform, True Vortex $P=1,2,4$, Radial Sink $P=4$, Bounoua Hybrid $12\times 12$) remain nearly ungapped at the antinode ($\Delta_{\rm AN} \le 3\text{ meV}$ in `Emery_D2`, $\le 7\text{ meV}$ in `Weber14_Cu4s`).

3. **Explicit answer on $Z_{\rm ARPES}$ rescaling, non-uniform scaling, and commensuration/disorder fragility (Tables 3A & 3B)**:
   - **Yes—the sub-$35\text{ meV}$ ceiling now rests directly on $Z_{\rm ARPES}$ rescaling.** Without renormalization ($Z=1$), the $8\times 8$ Fock/`sym` vortex reaches $36\text{--}39\text{ meV}$ at $p=0.12$ (and $54\text{--}64\text{ meV}$ at underdoped $p=0.10, 0.08$ with larger $r/t=0.32\text{--}0.40$). Applying `Emery_D2`'s matched ARPES renormalizations to the $37.0\text{ meV}$ ($10\times 10$) / $39.0\text{ meV}$ ($16\times 16$) $p=0.12$ bare peak gives **$8.1\text{--}8.6\text{ meV}$** ($Z_{\rm DMFT}=0.22$, `1005.3100`), **$9.9\text{--}10.5\text{ meV}$** ($Z_{\rm occ}=0.268$, `cond-mat/0607319`; $Z_{v_F}=0.270$, `1002.2630`), and **$12.8\text{--}13.5\text{ meV}$** (conservative $Z_{v_{\rm mid}}=0.347$, `1002.2630`); even at above-kink high-energy velocity $Z_{\rm hi}=0.58\text{--}0.68$ (`cond-mat/0102227`, `1002.2630`), it stays at $21.4\text{--}26.4\text{ meV} < 35\text{ meV}$, so reaching $35\text{ meV}$ at $p=0.12$ requires $Z_{\min} = 0.90\text{--}0.95$.
   - **Non-uniform renormalization check (Pillar 3C(v))**: What if strong correlations renormalize only kinetic hoppings $t\to Zt$ while keeping the interaction-driven Fock field $r$ bare? Direct evaluation at $r/t=0.25$ and $Z = Z_{v_{\rm mid}} = 0.347$ shows that: (i) $H(Zt, Z\Delta; r) = Z\,H(t, \Delta; r/Z)$ lowers $\Delta_{\rm AN}$ to **$24.0\text{ meV}$** while pushing $(r/t)_{\rm eff} = 0.72$ into a strongly **node-gapped** state ($\Delta_{\rm N} = 60.0\text{ meV}$, $A_{\rm N}/A_0 = 0.113$); and (ii) keeping $\Delta$ bare as well, $H(Zt, \Delta; r) = Z\,H(t, \Delta/Z; r/Z)$, destroys the antinodal gap completely (**$\Delta_{\rm AN} = 0.0\text{ meV}$**) while opening a **$74.0\text{ meV}$ nodal gap** ($A_{\rm N}/A_0 = 0.156$).
   - **Independent commensuration and disorder fragility (even at $Z=1$)**: Because the bare `Emery_D2` antinodal Fermi crossing sits at $k_{F,\rm AN} \approx (\pi, 0.10\pi)$, its span across $(\pi,0)$ is $2k_{F,\rm AN}^y \approx 0.20\pi \approx \pi/4$, matching the exact reciprocal vector $2\pi/(2P) = \pi/4$ of a long-range periodic $P=4$ ($8\times 8$) lattice. Consequently (Table 3B):
     - Changing the supercell period at $r/t=0.25$ destroys the gap: $P=2$ ($0\text{ meV}$), $P=3$ ($11\text{ meV}$), **$P=4$ ($36\text{ meV}$)**, $P=5$ ($5\text{ meV}$; $1\text{ meV}$ at $r/t=0.30$).
     - Replacing infinite $8\times 8$ periodicity with **short-range disordered domains ($\xi=2.5a$, $10\times 10$, 4 seeds)** at the exact same $r/t=0.25$ collapses the antinodal gap from $36.0\text{ meV}$ to **$3.0 \pm 2.5\text{ meV}$** ($A_{\rm mg}/A_0 = 0.540 \pm 0.080$, while nodal weight is depleted more strongly: $A_{\rm N}/A_0 = 0.363 \pm 0.034$).
     - **Doping behavior (fixed vs. drifting $r/t$)**: At **fixed** $r/t=0.25$, $\Delta_{\rm AN}(p)$ peaks sharply at $p=0.12$ ($4.0\text{ meV}$ at $p=0.08$, $24.0\text{ meV}$ at $p=0.10$, $36.0\text{ meV}$ at $p=0.12$, $4.0\text{ meV}$ at $p=0.15$). If $r/t$ increases with underdoping, the bare $P=4$ resonance tracks to larger $r/t$ and bare gaps—reaching **$54.0\text{ meV}$ at $p=0.10, r/t=0.32$** ($\Delta_{\rm N}=4\text{ meV}, A_{\rm N}/A_0=0.361$, $|\Phi_{\mathrm{Cu_4O_4}}|=2.48\text{ rad}$) and **$64.0\text{ meV}$ at $p=0.08, r/t=0.40$** ($\Delta_{\rm N}=2\text{ meV}$)—**but** only by crushing nodal weight to $A_{\rm N}/A_0 = 0.204$ ($80\%$ destroyed) and injecting $\pm 3.04\text{ rad}$ ($\approx\pi$) inter-cell fluxes, while $Z_{\rm ARPES}$-renormalized gaps remain **$14.5\text{--}18.7\text{ meV}$** ($p=0.10$) and **$17.2\text{--}22.2\text{ meV}$** ($p=0.08$; even smaller once underdoped $Z\to 0.15\text{--}0.20$ from `1002.2630` & `1005.3100` is used), far below the measured $50\text{--}75\text{ meV}$ antinodal pseudogap at $p=0.08\text{--}0.10$ (`1209.6514` Fig. S4a).
     - Finally, the bare $P=4$ resonance relies on macroscopic staggered inter-cell $\mathrm{Cu_4O_4}$ plaquette fluxes ($\pm 0.98\text{--}2.33\text{ rad}$ at $p=0.12$, $\pm 3.04\text{ rad}$ at $p=0.08$) and produces a weak folded shadow crossing at $s\approx +0.22$ ($A(0)/A_0=0.210$), neither of which is observed in cuprate ARPES or diffraction (which finds short-range $\mathbf{q}=1/2$ correlations and no $q=1/8$ magnetic superlattice Bragg peaks).

### 4. Polarized Neutron Structure Factor Topology, Squires Calibration Audit, and Biot-Savart NMR Fields

Using the exact sign-consistent single-cell scattering vectors for $\mathcal{P}_a$ ($A=(+,+)$, UL $= +M_c$, LR $= -M_c$) and $\mathcal{P}_b$ ($D=(+,-)$, UR $= +M_c$, LL $= -M_c$) at $\mathbf{Q}=(H,K,0)$ (`2602.17311` Eqs. 4–6, with tabulated $\mathrm{Cu}^{2+}$ $\langle j_0\rangle$ form factor $f_{\rm Cu}(1,0,0)=0.8815$):
$$B_a^{\rm pt}(H,K) = +2i f(Q)\sin[2\pi x_0(H-K)]M_c, \qquad B_b^{\rm pt}(H,K) = -2i f(Q)\sin[2\pi x_0(H+K)]M_c,$$
and the current-wire Fourier transforms $B_{a,b}^{\rm wire}(H,K) = +i f(Q)\frac{H j_{a,b,y}-K j_{a,b,x}}{2\pi(H^2+K^2)}(8 M_c)$ with $x_0 = 0.146$, we obtain the exact axis identity:
$$B_a(H,0) = -B_b(H,0) \implies B_{\rm cell}(H,0;\mathbf{R}) \propto s_y(\mathbf{R}), \qquad B_{\rm cell}(0,K;\mathbf{R}) \propto s_x(\mathbf{R}).$$
1. **Neutron topology selection rule**: In a **tangential anapole vortex** ($s_y = s_y(x)$, $s_x = s_x(y)$), $y$-averaging is maximally coherent, producing sharp biaxial peaks at $(0.5,0)$ and $(0,0.5)$ ($0.583\text{ mbarn/layer}$ at $P=1, M_c=0.10\,\mu_B$) and **identically zero** at $(0.5,0.5)$. In a **radial sink** (`1903.04699` Eq. 7, $s_y=s_y(y)$), the $y$-sum cancels identically along $(H,0)$ and $(0,K)$. A $20\times 20$ hybrid texture with $f=0.16$ tangential $2\times 2$ core (`2111.00525` Fig. 5c, `2602.17311` Fig. 4d) yields $I_{\rm near(1,0)} = 0.700$, $I_{(0.5,0)} = I_{(0,0.5)} = 0.060$, $I_{(0.5,0.5)} = 0.003\text{ mbarn/layer}$, and ratio $I_0/I_{1/2} = \mathbf{11.7}$, matching the measured $10\text{--}15\times$ ratio (`2111.00525`, `2302.01870`).
2. **Squires prefactor audit**: From $F_M = -\frac{\gamma r_e}{2}\mathbf{M}_\perp/\mu_B$, the exact monolayer prefactor is $(r_0/2)^2 = 72.65\text{ mbarn}/\mu_B^2$, yielding $I_{\rm pt} = 1.423$ and $I_{\rm wire} = 0.915\text{ mbarn/layer}$ (ratio $0.6429$) at $\mathbf{Q}=(1,0,0)$, $M_c=0.10\,\mu_B$. Multiplying by $r_0^2 = 290.6\text{ mbarn}$ ($4\times$ larger) reproduces `2602.17311` Sec. 3.3 verbatim ($I_{\rm pt}=5.694\approx 5.7\text{ mbarn}$, $I_{\rm wire}=3.660\approx 3.6\text{ mbarn}$, ratio $0.6429\approx 0.64$). For bilayer crisscrossed YBCO ($2\text{--}6\text{ mbarn/f.u.} = 1\text{--}3\text{ mbarn/layer}$, `cond-mat/0509210`, `1501.04919`, `2103.13295`, `2602.17311`), the exact wire cross-section implies $M_c = 0.105\text{--}0.181\,\mu_B$ per triangle—$4\text{--}10\times$ above the conservative $Z_{v_{\rm mid}}$ three-band ceiling ($0.0176\text{--}0.0264\,\mu_B$) and $5\text{--}23\times$ above the coherent $Z_{\rm occ}$ ceiling ($0.0080\text{--}0.0204\,\mu_B$).
3. **Vortex amplification of Biot-Savart NMR fields**: Exact straight-segment Biot-Savart summation over a $15\times 15$ lattice ($M_c=0.10\,\mu_B \Rightarrow I=50.05\,\mu\text{A}$) at YBCO apical O(4) $(0,0,2.30\,\text{\AA})$, Hg1201 apical O(2) $(0,0,2.78\,\text{\AA})$, Ba $(a/2,a/2,2.15\,\text{\AA})$, and buckled planar O(2) $(a/2,0,0.25\,\text{\AA})$ ($\delta=0.80\,\text{\AA}$, `1112.1755`) shows that clustering cells into a tangential $2\times 2$ vortex or the $f=0.16$ hybrid core **amplifies** local static fields because four $+M_c$ triangles coalesce at the core: $|B_{\rm ap}(\mathrm{YBCO})|$ rises from $66.9\text{ G}$ ($223\times$ Wu et al. `<0.3 G` at O(4E), `1404.1617`) to **$155.5\text{--}155.8\text{ G}$ ($518\text{--}519\times$)**, and $|B_{\rm ap}(\mathrm{Hg1201})|$ rises from $28.9\text{ G}$ ($72\times$ Mounce et al. `<0.4 G`, `1304.6415`) to **$96.7\text{--}97.1\text{ G}$ ($242\text{--}243\times$)**.

### 5. Static $(\mathbf{k},-\mathbf{k})$ $d$-Wave Pair-Breaking Constraint and Revised Companion-Order Interpretation

Coexisting uniform $\Theta_{II}$ ($\Phi$) with a static zero-momentum $(\mathbf{k},-\mathbf{k})$ $d$-wave pairing gap $\Delta_{\mathbf{k}} = \frac{\Delta_0}{2}(\cos k_x - \cos k_y)$ ($\Delta_0 = 55\text{ meV}$, `1209.6514`, `cond-mat/9710163`) in `Emery_D2` via $H_{\rm BdG}(\mathbf{k}) = \begin{pmatrix}\varepsilon_0(\mathbf{k})-\mu & \Delta_{\mathbf{k}} \\ \Delta_{\mathbf{k}} & -(\varepsilon_0(-\mathbf{k})-\mu)\end{pmatrix}$ yields a sharp constraint specific to static $(\mathbf{k},-\mathbf{k})$ pairing (Table 5):
- At $\Phi=0$, $\Delta_{\rm AN} = 54.0\text{ meV}$ ($A_{\rm AN}(0)/A_0 = 0.121$) and $\Delta_{\rm N} = 3.0\text{ meV}$ ($A_{\rm N}(0)/A_0 = 0.976$).
- Turning on coherent planar $\Theta_{II}$ linearly suppresses $\Delta_{\rm AN}^{\rm eff} \approx \max(0, \Delta_{\rm AN} - \delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm AN}))$: $54.0 \to 33.0\text{ meV}$ ($\Phi=0.10$, $M_c=0.0057\,\mu_B$), $14.0\text{ meV}$ ($\Phi=0.20$), and closes to $2.0\text{ meV}$ ($A_{\rm AN}(0)/A_0 = 0.926$) at $\Phi=0.40$ ($M_c=0.0226\,\mu_B$, where $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm N}) = 197.1\text{ meV}$ violates Berg–Chen–Kivelson's `0710.0113` $\lesssim 1\text{ K}$ bound by $2290\times$). This bound applies specifically to static $(\mathbf{k},-\mathbf{k})$ $d$-wave pairing and does not cover finite-momentum PDW or strong-coupling Mott/AF gaps.

**Revised companion-order interpretation**: Because bare ($Z=1$) $8\times 8$ Fock/`sym` vortex supercells **do** reach $36\text{--}39\text{ meV}$ antinodal gaps at $p=0.12, r/t=0.23\text{--}0.27$ with gapless coherent nodes (and even $40\text{--}64\text{ meV}$ bare in `Weber14_Cu4s` or underdoped `Emery_D2` at crushed nodal weight), **a bare $Z=1$ band-folding obstruction no longer supports the companion-order conclusion on its own**. Instead, the companion-order interpretation—that the near-$\mathbf{q}=0$/$\mathbf{q}=1/2$ PND signal is a fluctuating or weakly quasiparticle-coupled companion to a distinct pseudogap mother state (`1406.4959`, `1808.04826`, `1906.08280`)—now rests on the **combined weight** of: (1) **matched $Z_{\rm ARPES}$ quasiparticle renormalization** ($Z_{\rm occ}/Z_{v_F}\approx 0.27$ and conservative $Z_{v_{\rm mid}}\approx 0.35$ reduce the $p=0.12$ $P=4$ peak to $9.7\text{--}13.5\text{ meV}$ and the orbital-moment ceiling to $4\text{--}10\times$ / $5\text{--}23\times$ below Squires-calibrated YBCO intensities, while non-uniform kinetic-only scaling $t\to Zt$ opens a $60\text{--}74\text{ meV}$ nodal gap); (2) **extreme commensuration and disorder fragility** (the bare $36\text{--}39\text{ meV}$ gap requires exact long-range $P=4$ periodicity matching $2k_{F,\rm AN}\approx\pi/4$, collapses to $3.0\pm 2.5\text{ meV}$ in short-range $\xi=2.5a$ domains, and depends on unphysical $\pm 0.98\text{--}2.33\text{ rad}$ inter-cell $\mathrm{Cu_4O_4}$ plaquette fluxes, rising to $\pm 3.04\text{ rad}$ at $p=0.08$); (3) **four mathematical flaws in `1903.04699`**; (4) **vortex Biot-Savart NMR amplification** excluding static order ($242\text{--}519\times$ bounds, requiring $\tau\sim 10\text{ ns}$ fluctuations); and (5) **$(\mathbf{k},-\mathbf{k})$ pair-breaking sensitivity**, alongside the ILL D7 upper bound of $1.7\text{ mbarn}$ in Hg1201-UD55 ($p\approx 0.064$, `2412.03524`, reduced from $\sim 13\text{ mbarn}$ in Hg1201-UD71 though comparable to the $\sim 1.7\text{ mbarn}$ 4F1 signal in Hg1201-OP95 rather than a demonstrated absence).

## Verification

All analytical identities, dense scans, convergence checks, non-uniform scaling tests, and assertions are reproduced from scratch by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls), executed cleanly from `/tmp` under `python3 -W error /workspace/submission/PC-004262/verify.py` with exit code `0` in **144.01 s**.

### Table 1: Audit of Varma (2019) `1903.04699` at $2\phi/P = 0.10$, $\gamma = 0.03\,t$

| $P$ | $\phi$ (rad) | Pauli-blocked $5\times 5$ $A_{\rm AN}(0)/A_0$ | PB $\omega_{\rm peak}$ ($t$) | Unblocked $5\times 5$ $A_{\rm AN}(0)/A_0$ | Unblk $\omega_{\rm peak}$ ($t$) | Exact $(2P)^2$ $A_{\rm AN}(0)/A_0$ | Exact $(2P)^2$ $A_{\rm N}(0)/A_0$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.20 | 0.6571 | $-0.0220$ | 0.3221 | $+0.0410$ | 0.2144 | 0.2312 |
| 6 | 0.30 | 0.4736 | $-0.0310$ | 0.4716 | $+0.0290$ | 0.5832 | 0.2331 |
| 9 | 0.45 | 0.2882 | $-0.0460$ | 0.5403 | $+0.0240$ | 0.7014 | 0.2178 |
| 12 | 0.60 | 0.1866 | $-0.0600$ | 0.5605 | $+0.0210$ | 0.7905 | 0.2457 |

### Table 2: Three-Band Emery Calibration, Global Ceiling $M_{c,\max}$, Matched ARPES $Z$, and $Z$-Independent $\delta\varepsilon_{\rm odd}/M_c$ ($p=0.12$)

| Model | $M_{c,\max}(Z=1)$ ($\mu_B$) | $W_{\rm occ}^{\rm bare}$ ($W_{\rm tot}$) (eV) | $Z_{\rm occ} = 0.50/W_{\rm occ}$ | $v_{F,\rm N}^{\rm bare}$ ($\text{eV}\cdot\text{\AA}$) | $Z_{v_F}$ ($1.40/v_F$) / $Z_{v_{\rm mid}}$ ($1.80/v_F$) | $M_{c,\max}(Z_{\rm occ}/Z_{v_{\rm mid}})$ ($\mu_B$) | $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm N})/M_c$ (meV/$\mu_B$) | $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm AN})/M_c$ (meV/$\mu_B$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Weber09_LDA` | 0.0579 ($\Phi=1.77$) | 1.42 (3.25) | 0.352 | 4.35 | 0.322 / 0.413 | 0.0204 / 0.0239 | 7046 | 2070 |
| `Emery_D2` | 0.0760 ($\Phi=1.86$) | 1.86 (3.99) | 0.268 | 5.18 | 0.270 / 0.347 | 0.0204 / 0.0264 | 8743 | 3516 |
| `Weber14_Cu4s` | 0.0291 ($\Phi=1.86$) | 1.81 (2.80) | 0.276 | 2.97 | 0.471 / 0.606 | 0.0080 / 0.0176 | 8584 | 7053 |

### Table 3A: Dense $r/t$ Scan of `Emery_D2` $8\times 8$ ($P=4$) True-Vortex Fock ($p=0.12$, $10\times 10$ $\mu$ Grid, Whole Cut, $\omega\in[-1,+1]\text{ eV}$, $\gamma=20\text{ meV}$)

| $r/t$ | $M_c^{\rm eff}$ ($\mu_B$) | $\Delta_{\rm AN}$ bare (meV) | $\omega_e(s_{\rm mg})$ (meV) | $s_{\rm mg}$ | $A_{\rm mg}/A_0$ | $A_0/A_{\max}$ | $\max_s A_{\rm AN}/A_0$ | $Z_{v_{\rm mid}}\Delta_{\rm AN}$ (meV) | $\Delta_{\rm N}$ bare (meV) | $A_{\rm N}/A_0$ | $A_{\rm N}(0)/A_{\max}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.0089 | 1.0 | $+1.0$ | $+0.095$ | 0.987 | 0.999 | 0.987 | 0.3 | 0.0 | 0.981 | 1.000 |
| 0.10 | 0.0175 | 2.0 | $-2.0$ | $+0.092$ | 0.912 | 0.991 | 0.919 | 0.7 | 1.0 | 0.922 | 0.996 |
| 0.15 | 0.0258 | 0.0 | $0.0$ | $+0.090$ | 0.691 | 1.000 | 0.719 | 0.0 | 0.0 | 0.837 | 1.000 |
| 0.20 | 0.0342 | 17.0 | $+17.0$ | $+0.093$ | 0.348 | 0.675 | 0.348 | 5.9 | 1.0 | 0.733 | 0.997 |
| 0.22 | 0.0371 | 32.0 | $+32.0$ | $+0.097$ | 0.228 | 0.449 | 0.247 | 11.1 | 5.0 | 0.632 | 0.932 |
| **0.23** | **0.0386** | **36.0** | **$-36.0$** | **$+0.090$** | **0.226** | **0.348** | **0.226** | **12.5** | **3.0** | **0.642** | **0.983** |
| **0.24** | **0.0403** | **37.0** | **$-37.0$** | **$+0.095$** | **0.201** | **0.356** | **0.204** | **12.8** | **3.0** | **0.612** | **0.975** |
| **0.25** | **0.0418** | **36.0** | **$-36.0$** | **$+0.100$** | **0.177** | **0.361** | **0.210** | **12.5** | **2.0** | **0.596** | **0.990** |
| **0.26** | **0.0436** | **36.0** | **$-36.0$** | **$+0.102$** | **0.163** | **0.352** | **0.201** | **12.5** | **1.0** | **0.574** | **0.996** |
| **0.27** | **0.0452** | **36.0** | **$-36.0$** | **$+0.103$** | **0.156** | **0.336** | **0.184** | **12.5** | **1.0** | **0.550** | **0.997** |
| 0.28 | 0.0464 | 34.0 | $-34.0$ | $+0.105$ | 0.151 | 0.345 | 0.159 | 11.8 | 0.0 | 0.526 | 1.000 |
| 0.30 | 0.0496 | 30.0 | $-30.0$ | $+0.108$ | 0.155 | 0.366 | 0.165 | 10.4 | 3.0 | 0.462 | 0.974 |
| 0.32 | 0.0529 | 29.0 | $-29.0$ | $+0.110$ | 0.156 | 0.379 | 0.173 | 10.1 | 4.0 | 0.402 | 0.969 |
| 0.35 | 0.0574 | 25.0 | $-25.0$ | $+0.116$ | 0.166 | 0.452 | 0.179 | 8.7 | 2.0 | 0.338 | 0.991 |
| 0.40 | 0.0642 | 17.0 | $-17.0$ | $+0.126$ | 0.200 | 0.617 | 0.200 | 5.9 | 1.0 | 0.203 | 0.996 |
| 0.45 | 0.0708 | 26.0 | $-26.0$ | $+0.129$ | 0.143 | 0.389 | 0.208 | 9.0 | 21.0 | 0.106 | 0.601 |
| 0.50 | 0.0774 | 36.0 | $-36.0$ | $+0.129$ | 0.097 | 0.244 | 0.106 | 12.5 | 42.0 | 0.076 | 0.513 |
| 0.55 | 0.0831 | 41.0 | $-41.0$ | $+0.118$ | 0.094 | 0.200 | 0.095 | 14.2 | 42.0 | 0.034 | 0.333 |
| 0.60 | 0.0882 | 47.0 | $-47.0$ | $+0.116$ | 0.076 | 0.163 | 0.087 | 16.3 | 2.0 | 0.137 | 0.993 |

*(Electron ARPES binding energy $\omega_e = -\omega_{\rm hole}$; conservative $Z_{v_{\rm mid}}=0.3472$; coherent $Z_{\rm occ}=0.2683$ / near-$E_F$ $Z_{v_F}=0.270$ are $22\%$ smaller still. At $r/t=0.25\text{--}0.27$, $\max_s A_{\rm AN}/A_0 > A_{\rm mg}/A_0$ reflects the weak folded shadow crossing at $s\approx +0.22$. Convergence: $r/t=0.24$ gives $\Delta_{\rm AN}/\Delta_{\rm N} = 37/2$ ($4\times 4$), $37/3$ ($10\times 10$), $38/4$ ($12\times 12$), $39/5$ ($16\times 16$), $38/4\text{ meV}$ ($10\times 10+5\text{ meV}$); $r/t=0.25$ gives $42/4$ ($4\times 4$), $36/2$ ($10\times 10$), $35/0$ ($12\times 12$), $39/4$ ($16\times 16$), $38/4\text{ meV}$ ($10\times 10+5\text{ meV}$); $r/t=0.30$ gives $36/2$ ($4\times 4$), $30/3$ ($10\times 10$), $34/0$ ($12\times 12, 16\times 16, 10\times 10+5\text{ meV}$); $r/t=0.50$ gives $29/34$ ($4\times 4$), $36/42$ ($10\times 10$), $39/44\text{ meV}$ ($16\times 16$).)*

### Table 3B: Period Commensuration ($P=2\text{--}5$), Disorder Collapse ($\xi=2.5a$), and Doping Sensitivity ($p=0.08\text{--}0.15$) in `Emery_D2` Fock

| Test | $r/t = 0.25$ $\Delta_{\rm AN}$ ($Z_{v_{\rm mid}}\Delta_{\rm AN}$) / $\Delta_{\rm N}$ | $r/t = 0.30$ (or noted) $\Delta_{\rm AN}$ ($Z_{v_{\rm mid}}\Delta_{\rm AN}$) / $\Delta_{\rm N}$ |
|---|---|---|
| Period $P=2$ ($4\times 4$, $p=0.12$) | 0.0 (0.0) / 1.0 meV | 1.0 (0.3) / 4.0 meV |
| Period $P=3$ ($6\times 6$, $p=0.12$) | 11.0 (3.8) / 1.0 meV | 12.0 (4.2) / 2.0 meV |
| **Period $P=4$ ($8\times 8$, $p=0.12$)** | **36.0 (12.5) / 2.0 meV** | **30.0 (10.4) / 3.0 meV** |
| Period $P=5$ ($10\times 10$, $p=0.12$) | 5.0 (1.7) / 1.0 meV | 1.0 (0.3) / 6.0 meV |
| Disordered $10\times 10$ ($\xi=2.5a$, 4 seeds, $p=0.12$) | **3.0 $\pm$ 2.5 (1.0) / 4.8 $\pm$ 2.4 meV** | — |
| Doping $p=0.08$ ($P=4$, fixed $r/t$) | 4.0 (1.4) / 2.0 meV | 21.0 (7.3) / 5.0 meV |
| Doping $p=0.10$ ($P=4$, fixed $r/t$) | 24.0 (8.3) / 5.0 meV | 50.0 (17.4) / 2.0 meV |
| Doping $p=0.12$ ($P=4$, fixed $r/t$) | 36.0 (12.5) / 2.0 meV | 30.0 (10.4) / 3.0 meV |
| Doping $p=0.15$ ($P=4$, fixed $r/t$) | 4.0 (1.4) / 0.0 meV | 0.0 (0.0) / 4.0 meV |
| Drifting $r/t$: $p=0.10, r/t=0.32$ ($P=4$) | — | **54.0** ($Z_{\rm occ}=14.5$, $Z_{v_{\rm mid}}=18.7$) / 4.0 meV ($A_{\rm N}/A_0=0.361$, $|\Phi_{\mathrm{Cu_4O_4}}|=2.48$) |
| Drifting $r/t$: $p=0.08, r/t=0.40$ ($P=4$) | — | **64.0** ($Z_{\rm occ}=17.2$, $Z_{v_{\rm mid}}=22.2$) / 2.0 meV ($A_{\rm N}/A_0=0.204$, $|\Phi_{\mathrm{Cu_4O_4}}|=3.04$) |

### Table 4: Monolayer Polarized Neutron Intensities (Wire Model, Squires $72.65\text{ mbarn}/\mu_B^2$, $M_c=0.10\,\mu_B$) & Static Biot-Savart NMR Fields

| Texture | $I_{\rm near(1,0)}$ (mbarn) | $I_{(0.5,0)}$ (mbarn) | $I_{(0.5,0.5)}$ (mbarn) | Ratio $I_0/I_{1/2}$ | $|B_{\rm ap}|$ YBCO (G) | $|B_{\rm ap}|$ Hg1201 (G) | $|B_{\rm O2}(0.8\text{\AA})|$ (G) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Uniform $\mathbf{q}=0$ ($1\times 1$) | 0.915 | 0.000 | 0.000 | $\infty$ | 66.9 ($223\times$) | 28.9 ($72\times$) | 199.8 |
| True Vortex $P=1$ ($2\times 2$) | 0.000 | 0.583 | 0.000 | 0.0 | **155.5 ($518\times$)** | **96.7 ($242\times$)** | 366.4 |
| Radial Sink $P=1$ ($2\times 2$) | 0.000 | 0.000 | 0.000 | $\infty$ | — | — | — |
| Bounoua Hybrid $20\times 20$ ($f=0.16$) | 0.700 | 0.060 | 0.003 | **11.7** | **155.8** (core) / 69.0 (bulk) | **97.1** / 31.4 | 363.1 / 199.8 |

### Table 5: Static $(\mathbf{k},-\mathbf{k})$ $d$-Wave Pairing Gap ($\Delta_0 = 55\text{ meV}$) + Uniform $\Theta_{II}$ (`Emery_D2`)

| $\Phi$ (rad) | $M_c^{\rm eff}$ ($\mu_B$) | $\Delta_{\rm AN}^{\rm BdG}$ (meV) | $A_{\rm AN}(0)/A_0$ | $\Delta_{\rm N}^{\rm BdG}$ (meV) | $A_{\rm N}(0)/A_0$ | $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm N})$ (meV) | $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm AN})$ (meV) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.0000 | **54.0** | **0.121** | 3.0 | 0.976 | 0.0 | 0.0 |
| 0.05 | 0.0029 | 44.0 | 0.136 | 1.0 | 0.999 | 25.1 | 10.2 |
| 0.10 | 0.0057 | 33.0 | 0.186 | 6.0 | 0.917 | 50.2 | 20.5 |
| 0.20 | 0.0114 | 14.0 | 0.470 | 1.0 | 0.999 | 100.1 | 40.6 |
| 0.40 | 0.0226 | **2.0** | **0.926** | 3.0 | 0.972 | 197.1 | 78.5 |
| 0.60 | 0.0335 | **0.0** | **0.977** | 3.0 | 0.971 | 288.2 | 111.4 |

### Verbatim Output of `python3 -W error /workspace/submission/PC-004262/verify.py` (run from `/tmp`)

```text
==========================================================================================
PILLAR 1: EXACT 4-FLAW AUDIT OF VARMA (2019) PRB 99, 224516 [arXiv:1903.04699]
==========================================================================================
Bare 1-band (t'=0.6t, p=0.12): mu=-1.3744t, kF_AN=(pi, 0.2218pi), kF_N=(0.3391pi)^2
Flaw 1 (Radial ABCD bulk pure-gauge identity, P=4, phi=0.35): max|E_bulk - E_0| = 4.44e-15
Flaw 2 (Exact FT of Eq. 14 Hb at P=9, phi=0.45):
  g1=(+pi/P,+pi/P): |M_AN|=0.06007t, |M_N|=0.00000t (nodal zero on g1)
  g2=(+pi/P,-pi/P): |M_AN|=0.02081t, |M_N|=0.11026t (Node/AN = 5.30x!), |M(pi,0)|=0.02222t
  4-vector RMS    : RMS_AN=0.04495t, RMS_N=0.07797t (Node/AN = 1.73x -> OPPOSITE to d-wave!)

Flaw 3 (Varma19 Antinodal vs Nodal A(kF, 0)/A0 at 2*phi/P = 0.10, gamma = 0.03 t):
    P   phi | PB-5x5 A(0)/A0 PB w_pk(t) | Unblk-5x5 A(0)/A0 Unblk w_pk | Exact-(2P)^2 AN Exact-(2P)^2 N
    4  0.20 |         0.6571    -0.0220 |            0.3221    +0.0410 |          0.2144         0.2312
    6  0.30 |         0.4736    -0.0310 |            0.4716    +0.0290 |          0.5832         0.2331
    9  0.45 |         0.2882    -0.0460 |            0.5403    +0.0240 |          0.7014         0.2178
   12  0.60 |         0.1866    -0.0600 |            0.5605    +0.0210 |          0.7905         0.2457

Flaw 4 (Fixed local phase phi = 0.20 rad vs P in Exact (2P)^2 Eq. 14 Hb):
  P= 4: |<k_AN|Hb|k_AN+g1>| = 0.08291t, A_AN(0)/A0 = 0.21444
  P= 6: |<k_AN|Hb|k_AN+g1>| = 0.04624t, A_AN(0)/A0 = 0.74166
  P= 9: |<k_AN|Hb|k_AN+g1>| = 0.02670t, A_AN(0)/A0 = 0.84865
  P=12: |<k_AN|Hb|k_AN+g1>| = 0.01845t, A_AN(0)/A0 = 0.87129

==========================================================================================
PILLAR 2: 3-BAND EMERY GAUGE INVARIANCE, IT-SYMMETRY, CEILING, Z_ARPES & BCK RATIO
==========================================================================================
2A. Exact Gauge Invariance (pp vs dp), I*T Symmetry & Kirchhoff/Bloch Checks (Phi=0.60):
  Weber09_LDA : gauge_err=8.9e-16, IT_err=8.0e-16, K_Cu=-1.4e-17, J_net=-3.6e-04, M_c^eff=0.0275 mu_B
  Emery_D2    : gauge_err=4.4e-16, IT_err=8.0e-16, K_Cu=4.2e-17, J_net=-2.5e-05, M_c^eff=0.0335 mu_B
  Weber14_Cu4s: gauge_err=5.6e-16, IT_err=6.3e-16, K_Cu=-6.9e-18, J_net=-3.2e-04, M_c^eff=0.0141 mu_B

2B. Global All-Bond Orbital-Moment Ceiling M_{c,max} (Phi in [0,pi], p=0.12), Matched ARPES Z Calibration & BCK Ratio:
  Weber09_LDA : M_c,max(Z=1)=0.0579 mu_B (Phi=1.77) | W_occ=1.42 eV (W_tot=3.25), Z_occ=0.352, vF_N=4.35 eV*A (Z_vF=0.322, Z_vmid=0.413) -> M_c,max(Z_occ/Z_vmid)=0.0204/0.0239 mu_B | dE_odd/M_c: Node=7046, AN=2070 meV/mu_B
  Emery_D2    : M_c,max(Z=1)=0.0760 mu_B (Phi=1.86) | W_occ=1.86 eV (W_tot=3.99), Z_occ=0.268, vF_N=5.18 eV*A (Z_vF=0.270, Z_vmid=0.347) -> M_c,max(Z_occ/Z_vmid)=0.0204/0.0264 mu_B | dE_odd/M_c: Node=8743, AN=3516 meV/mu_B
  Weber14_Cu4s: M_c,max(Z=1)=0.0291 mu_B (Phi=1.86) | W_occ=1.81 eV (W_tot=2.80), Z_occ=0.276, vF_N=2.97 eV*A (Z_vF=0.471, Z_vmid=0.606) -> M_c,max(Z_occ/Z_vmid)=0.0080/0.0176 mu_B | dE_odd/M_c: Node=8584, AN=7053 meV/mu_B
  [Graf et al. cond-mat/0607319 high-energy occupied scale 1.35 eV / W_occ(Weber09_LDA=1.42 eV) = 0.95 (matches bare LDA)]

2C. Fock-Decoupled Additive Coupling [Fischer-Kim 1106.6060] in Emery_D2 (uniform 1x1 calibration):
  r/t=0.10 (r_pd=0.130, r_pp=0.065 eV, Phi_tri=3*atan=0.299 rad): M_c^eff=0.0175 mu_B
  r/t=0.20 (r_pd=0.260, r_pp=0.130 eV, Phi_tri=3*atan=0.592 rad): M_c^eff=0.0342 mu_B
  r/t=0.25 (r_pd=0.325, r_pp=0.163 eV, Phi_tri=3*atan=0.735 rad): M_c^eff=0.0418 mu_B
  r/t=0.30 (r_pd=0.390, r_pp=0.195 eV, Phi_tri=3*atan=0.874 rad): M_c^eff=0.0496 mu_B
  r/t=0.35 (r_pd=0.455, r_pp=0.227 eV, Phi_tri=3*atan=1.010 rad): M_c^eff=0.0574 mu_B
  r/t=0.50 (r_pd=0.650, r_pp=0.325 eV, Phi_tri=3*atan=1.391 rad): M_c^eff=0.0774 mu_B

==========================================================================================
PILLAR 3: INTER-CELL CURL-FLUX THEOREM, DENSE r/t SCAN & CONVERGED 3-BAND UNFOLDING
==========================================================================================
3A. Inter-Cell Curl-Flux & Stokes Identity Audit (Peierls Phi=0.40 rad & Fock r/t=0.25, 0.30):
  Uniform q=0 (1x1)     : [pp] |O4| in [0.0], |Cu4O4|=0.000 | [dp] |O4|=0.000, |Cu4O4| in [0.0] rad (Stokes err < 1e-13)
  True Vortex P=1 (2x2) : [pp] |O4| in [0.0, 1.6], |Cu4O4|=0.000 | [dp] |O4|=0.000, |Cu4O4| in [0.0, 1.6] rad (Stokes err < 1e-13)
  True Vortex P=2 (4x4) : [pp] |O4| in [0.0, 0.8, 1.6], |Cu4O4|=0.000 | [dp] |O4|=0.000, |Cu4O4| in [0.0, 0.8, 1.6] rad (Stokes err < 1e-13)
  True Vortex P=4 (8x8) : [pp] |O4| in [0.0, 0.8, 1.6], |Cu4O4|=0.000 | [dp] |O4|=0.000, |Cu4O4| in [0.0, 0.8, 1.6] rad (Stokes err < 1e-13)
  Radial Sink P=2 (4x4) : [pp] |O4| in [0.0], |Cu4O4|=0.000 | [dp] |O4|=0.000, |Cu4O4| in [0.0] rad (Stokes err < 1e-13)
  Fock P=4 r/t=0.20 (Phi_tri=3*atan=0.592): |O4| in [0.0, 0.395, 0.79], |Cu4O4| in [0.0, 0.79, 1.579] rad (Stokes err=9.3e-17)
  Fock P=4 r/t=0.25 (Phi_tri=3*atan=0.735): |O4| in [0.0, 0.49, 0.98], |Cu4O4| in [0.0, 0.98, 1.96] rad (Stokes err=8.5e-17)
  Fock P=4 r/t=0.30 (Phi_tri=3*atan=0.874): |O4| in [0.0, 0.583, 1.166], |Cu4O4| in [0.0, 1.166, 2.332] rad (Stokes err=2.2e-16)
  Fock P=4 r/t=0.50 (Phi_tri=3*atan=1.391): |O4| in [0.0, 0.927, 1.855], |Cu4O4| in [0.0, 1.855, 2.574] rad (Stokes err=4.4e-16)

3B. DENSE r/t SCAN: Emery_D2 8x8 (P=4) True-Vortex Fock (p=0.12, 10x10 mu grid, whole cut, w in [-1,1] eV, gamma=20 meV):
  [Note: w_e = -w_hole is electron ARPES binding energy (<0 occupied); conservative Z_vmid(Emery_D2) = 0.3472, Z_occ = 0.2683]
    r/t M_c(uB)     mu_10 | AN_gap w_e(mg)   s_mg A_mg/A0  A0/Am maxA/A0  Z*AN | N_gap N_A/A0  N_0/m
   0.05  0.0089  -1.86277 |   1.0     +1.0 +0.095   0.987  0.999   0.987   0.3 |   0.0  0.981  1.000
   0.10  0.0175  -1.87179 |   2.0     -2.0 +0.092   0.912  0.991   0.919   0.7 |   1.0  0.922  0.996
   0.15  0.0258  -1.88725 |   0.0     -0.0 +0.090   0.691  1.000   0.719   0.0 |   0.0  0.837  1.000
   0.20  0.0342  -1.90552 |  17.0    +17.0 +0.093   0.348  0.675   0.348   5.9 |   1.0  0.733  0.997
   0.22  0.0371  -1.90980 |  32.0    +32.0 +0.097   0.228  0.449   0.247  11.1 |   5.0  0.632  0.932
   0.23  0.0386  -1.91237 |  36.0    -36.0 +0.090   0.226  0.348   0.226  12.5 |   3.0  0.642  0.983
   0.24  0.0403  -1.91850 |  37.0    -37.0 +0.095   0.201  0.356   0.204  12.8 |   3.0  0.612  0.975
   0.25  0.0418  -1.92306 |  36.0    -36.0 +0.100   0.177  0.361   0.210  12.5 |   2.0  0.596  0.990
   0.26  0.0436  -1.92837 |  36.0    -36.0 +0.102   0.163  0.352   0.201  12.5 |   1.0  0.574  0.996
   0.27  0.0452  -1.93430 |  36.0    -36.0 +0.103   0.156  0.336   0.184  12.5 |   1.0  0.550  0.997
   0.28  0.0464  -1.93965 |  34.0    -34.0 +0.105   0.151  0.345   0.159  11.8 |   0.0  0.526  1.000
   0.30  0.0496  -1.95003 |  30.0    -30.0 +0.108   0.155  0.366   0.165  10.4 |   3.0  0.462  0.974
   0.32  0.0529  -1.96322 |  29.0    -29.0 +0.110   0.156  0.379   0.173  10.1 |   4.0  0.402  0.969
   0.35  0.0574  -1.98402 |  25.0    -25.0 +0.116   0.166  0.452   0.179   8.7 |   2.0  0.338  0.991
   0.40  0.0642  -2.01695 |  17.0    -17.0 +0.126   0.200  0.617   0.200   5.9 |   1.0  0.203  0.996
   0.45  0.0708  -2.05963 |  26.0    -26.0 +0.129   0.143  0.389   0.208   9.0 |  21.0  0.106  0.601
   0.50  0.0774  -2.10156 |  36.0    -36.0 +0.129   0.097  0.244   0.106  12.5 |  42.0  0.076  0.513
   0.55  0.0831  -2.13999 |  41.0    -41.0 +0.118   0.094  0.200   0.095  14.2 |  42.0  0.034  0.333
   0.60  0.0882  -2.18356 |  47.0    -47.0 +0.116   0.076  0.163   0.087  16.3 |   2.0  0.137  0.993

  [Coherent-node peak (N_gap<=5 meV, N_A/A0>=0.40, Nk=10)]: r/t=0.24 -> bare AN=37.0 meV (N=3.0 meV); r/t=0.25 -> bare AN=36.0 meV (N=2.0 meV).
  [Spectral anatomy]: r/t=0.25 s=+0.100 w_e(occ/unocc)=-36.0/+45.0 meV | s=+0.220 shadow A(0)/A0=0.210, dom w_hole=-355.0 meV | r/t=0.30 s=+0.100 w_e=-37.0 meV.
  [Z_ARPES sensitivity on bare 37.0 meV peak (p=0.12)]: Z_DMFT=0.22 -> 8.1 meV | Z_occ=0.268/Z_vF=0.270 -> 9.9/10.0 meV | Z_vmid=0.347 -> 12.8 meV | above-kink Z_hi=0.58-0.68 -> 21.4-25.0 meV | p=0.12 threshold for 35 meV: Z_min = 0.95 (0.90 at 39 meV continuum).

3C. Convergence & Mechanism Audits (mu-grid Nk=4/10/12/16 & kT=5meV, gamma, AN_x=AN_y, sym-Peierls, P=2..5, p=0.08..0.15, non-uniform Z):
  (i) mu-grid convergence & continuum limit (kT=5 meV) at r/t = 0.24, 0.25, 0.27, 0.30, 0.50:
      r/t=0.24 -> 4x4: AN=37/N=2 | 10x10: AN=37/N=3 | 12x12: AN=38/N=4 | 16x16: AN=39/N=5 | 10x10+5meV: AN=38/N=4
      r/t=0.25 -> 4x4: AN=42/N=4 | 10x10: AN=36/N=2 | 12x12: AN=35/N=0 | 16x16: AN=39/N=4 | 10x10+5meV: AN=38/N=4
      r/t=0.27 -> 4x4: AN=40/N=5 | 10x10: AN=36/N=1 | 12x12: AN=36/N=1 | 16x16: AN=37/N=2 | 10x10+5meV: AN=38/N=3
      r/t=0.30 -> 4x4: AN=36/N=2 | 10x10: AN=30/N=3 | 12x12: AN=34/N=0 | 16x16: AN=34/N=0 | 10x10+5meV: AN=34/N=0
      r/t=0.50 -> 4x4: AN=29/N=34 | 10x10: AN=36/N=42 | 12x12: AN=39/N=45 | 16x16: AN=39/N=44 | 10x10+5meV: AN=35/N=41
  (ii) Broadening (gamma=5 vs 20 meV), exact C4/nodal symmetry (AN_x=AN_y, N+=N-), & sym-Peierls equivalence at r/t=0.25, 0.30:
      r/t=0.25: gamma=20 AN=36.0, gamma=5 AN=36.0 (A_mg/A0=0.013) | Peierls-sym (Phi=0.735): AN=36.0, N=2.0 meV [AN_x=AN_y, N+=N-]
      r/t=0.30: gamma=20 AN=30.0, gamma=5 AN=31.0 (A_mg/A0=0.013) | Peierls-sym (Phi=0.874): AN=29.0, N=5.0 meV [AN_x=AN_y, N+=N-]
  (iii) Supercell-internal orbital moments (Emery_D2 Fock P=4 8x8, Nk=6 density matrix):
      r/t=0.25: SC mean M_c=0.0438 mu_B (bulk=0.0409, core=0.0469; uniform=0.0418 mu_B)
      r/t=0.30: SC mean M_c=0.0517 mu_B (bulk=0.0484, core=0.0553; uniform=0.0496 mu_B)
  (iv) Period commensuration (P=2, 3, 4, 5 at p=0.12) & Doping sensitivity (p=0.08, 0.10, 0.12, 0.15 at P=4) for r/t=0.25, 0.30:
      P=2 ( 4x 4, Nk=16): r/t=0.25: AN= 0.0/N=1.0 meV | r/t=0.30: AN= 1.0/N=4.0 meV
      P=3 ( 6x 6, Nk=11): r/t=0.25: AN=11.0/N=1.0 meV | r/t=0.30: AN=12.0/N=2.0 meV
      P=4 ( 8x 8, Nk=10): r/t=0.25: AN=36.0/N=2.0 meV | r/t=0.30: AN=30.0/N=3.0 meV
      P=5 (10x10, Nk= 8): r/t=0.25: AN= 5.0/N=1.0 meV | r/t=0.30: AN= 1.0/N=6.0 meV
      Doping (P=4, r/t=0.25): p=0.08: AN= 4.0(Z= 1.4)/N=2.0 | p=0.10: AN=24.0(Z= 8.3)/N=5.0 | p=0.12: AN=36.0(Z=12.5)/N=2.0 | p=0.15: AN= 4.0(Z= 1.4)/N=0.0
      Doping (P=4, r/t=0.30): p=0.08: AN=21.0(Z= 7.3)/N=5.0 | p=0.10: AN=50.0(Z=17.4)/N=2.0 | p=0.12: AN=30.0(Z=10.4)/N=3.0 | p=0.15: AN= 0.0(Z= 0.0)/N=4.0
      Doping (P=4, drifting r/t): p=0.10,r/t=0.32: AN=54.0(Z_occ=14.5,Z_vmid=18.7)/N=4.0(N_A0=0.361,|Cu4O4|=2.48) | p=0.08,r/t=0.40: AN=64.0(Z_occ=17.2,Z_vmid=22.2)/N=2.0(N_A0=0.204,|Cu4O4|=3.04)
  (v) Non-uniform Z renormalization check at Emery_D2 P=4 r/t=0.25 (Z = Z_vmid = 0.347, keeping r bare):
      H(Zt, ZDelta; r) : AN=24.0 meV (A_mg/A0=0.228) | N=60.0 meV (N_A0=0.113)
      H(Zt, Delta; r)  : AN= 0.0 meV (A_mg/A0=0.412) | N=74.0 meV (N_A0=0.156)

3D. Converged 3-Band Supercell Spectral Unfolding Matrix (p=0.12, dense mu grid, whole cut, w in [-1,1] eV):

  --- Model: Emery_D2 (Z_vmid = 0.347, Z_occ = 0.268) ---
  [Phi = 0.40 rad, uniform M_c^eff = 0.0228 mu_B]
    Texture                  g  |  AN gap AN A_mg/0 AN A0/Am   s_mg |  N+ gap N+ A0/A0b N+ A0/Am
    Uniform q=0 (1x1)        pp |   1.0meV     0.993    0.998  +0.15 |   5.0meV     0.937    0.939
    True Vortex P=1 (2x2)    pp |   1.0meV     0.993    0.999  +0.09 |   0.0meV     0.849    1.000
    True Vortex P=1 (2x2)    dp |   1.0meV     0.978    0.996  +0.10 | 193.0meV     0.006    0.013
    True Vortex P=2 (4x4)    pp |   0.0meV     0.986    1.000  +0.09 |   7.0meV     0.865    0.897
    True Vortex P=2 (4x4)    dp |   1.0meV     0.943    0.996  +0.10 |   0.0meV     0.703    1.000
    True Vortex P=4 (8x8)    pp |   2.0meV     0.898    0.994  +0.07 |   2.0meV     0.902    0.988
    True Vortex P=4 (8x8)    dp |  16.0meV     0.438    0.619  +0.08 |   5.0meV     0.601    0.950
    Radial Sink P=4 (8x8)    pp |   2.0meV     0.958    0.990  +0.09 |   6.0meV     0.876    0.905
    Bounoua Hybrid (12x12)   pp |   1.0meV     0.780    0.997  +0.07 |   5.0meV     0.671    0.954
  [Phi = 0.80 rad, uniform M_c^eff = 0.0441 mu_B]
    Texture                  g  |  AN gap AN A_mg/0 AN A0/Am   s_mg |  N+ gap N+ A0/A0b N+ A0/Am
    Uniform q=0 (1x1)        pp |   0.0meV     0.982    1.000  -0.06 |   6.0meV     0.923    0.930
    True Vortex P=1 (2x2)    pp |   0.0meV     0.980    1.000  +0.06 |   2.0meV     0.509    0.988
    True Vortex P=1 (2x2)    dp |   1.0meV     0.921    0.999  +0.10 | 263.0meV     0.003    0.005
    True Vortex P=2 (4x4)    pp |   0.0meV     0.973    1.000  +0.04 |   6.0meV     0.731    0.967
    True Vortex P=2 (4x4)    dp |   2.0meV     0.834    0.990  +0.10 | 107.0meV     0.017    0.072
    True Vortex P=4 (8x8)    pp |   0.0meV     0.974    1.000  +0.01 |   3.0meV     0.685    0.980
    True Vortex P=4 (8x8)    dp |   0.0meV     0.604    1.000  +0.07 |  32.0meV     0.044    0.473
    Radial Sink P=4 (8x8)    pp |   0.0meV     0.884    1.000  +0.09 |   1.0meV     0.845    0.996
    Bounoua Hybrid (12x12)   pp |   2.0meV     0.730    0.989  +0.03 |   5.0meV     0.235    0.979
  [Phi = 1.20 rad, uniform M_c^eff = 0.0614 mu_B]
    Texture                  g  |  AN gap AN A_mg/0 AN A0/Am   s_mg |  N+ gap N+ A0/A0b N+ A0/Am
    Uniform q=0 (1x1)        pp |   1.0meV     0.966    0.996  +0.22 |   4.0meV     0.945    0.956
    True Vortex P=1 (2x2)    pp |   1.0meV     0.962    0.997  -0.10 |  68.0meV     0.062    0.134
    True Vortex P=1 (2x2)    dp |   0.0meV     0.813    1.000  +0.07 | 196.0meV     0.005    0.010
    True Vortex P=2 (4x4)    pp |   0.0meV     0.960    1.000  -0.10 |   3.0meV     0.618    0.973
    True Vortex P=2 (4x4)    dp |   1.0meV     0.744    0.996  +0.08 | 188.0meV     0.022    0.094
    True Vortex P=4 (8x8)    pp |   1.0meV     0.948    0.996  -0.14 |   2.0meV     0.417    0.986
    True Vortex P=4 (8x8)    dp |  10.0meV     0.398    0.931  +0.06 |  71.0meV     0.057    0.454
    Radial Sink P=4 (8x8)    pp |   0.0meV     0.777    1.000  +0.08 |   0.0meV     0.630    1.000
    Bounoua Hybrid (12x12)   pp |   3.0meV     0.593    0.995  -0.13 |   3.0meV     0.247    0.988

  --- Model: Weber14_Cu4s (Z_vmid = 0.606, Z_occ = 0.276) ---
  [Phi = 0.40 rad, uniform M_c^eff = 0.0096 mu_B]
    Texture                  g  |  AN gap AN A_mg/0 AN A0/Am   s_mg |  N+ gap N+ A0/A0b N+ A0/Am
    Uniform q=0 (1x1)        pp |   3.0meV     0.981    0.982  +0.22 |   1.0meV     0.994    0.995
    True Vortex P=1 (2x2)    pp |   2.0meV     0.990    0.994  +0.19 |   1.0meV     0.945    0.996
    True Vortex P=1 (2x2)    dp |   2.0meV     0.914    0.992  +0.17 |   2.0meV     0.593    0.991
    True Vortex P=2 (4x4)    pp |   3.0meV     0.912    0.983  +0.18 |   1.0meV     0.975    0.997
    True Vortex P=2 (4x4)    dp |   1.0meV     0.688    0.998  +0.14 |   1.0meV     0.689    0.998
    True Vortex P=4 (8x8)    pp |   2.0meV     0.681    0.994  +0.17 |   6.0meV     0.678    0.967
    True Vortex P=4 (8x8)    dp |   0.0meV     0.462    1.000  +0.11 |   2.0meV     0.503    0.997
    Radial Sink P=4 (8x8)    pp |   3.0meV     0.959    0.974  +0.19 |   2.0meV     0.970    0.990
    Bounoua Hybrid (12x12)   pp |   7.0meV     0.524    0.896  +0.17 |   3.0meV     0.695    0.990
  [Phi = 0.80 rad, uniform M_c^eff = 0.0182 mu_B]
    Texture                  g  |  AN gap AN A_mg/0 AN A0/Am   s_mg |  N+ gap N+ A0/A0b N+ A0/Am
    Uniform q=0 (1x1)        pp |   1.0meV     0.995    0.998  +0.24 |   2.0meV     0.986    0.988
    True Vortex P=1 (2x2)    pp |   3.0meV     0.964    0.978  +0.18 |   1.0meV     0.870    0.996
    True Vortex P=1 (2x2)    dp |   1.0meV     0.819    0.999  +0.07 | 142.0meV     0.011    0.021
    True Vortex P=2 (4x4)    pp |   0.0meV     0.790    1.000  +0.17 |   0.0meV     0.907    1.000
    True Vortex P=2 (4x4)    dp |   1.0meV     0.757    1.000  +0.06 |  75.0meV     0.032    0.078
    True Vortex P=4 (8x8)    pp |   1.0meV     0.582    0.997  +0.15 |  15.0meV     0.474    0.860
    True Vortex P=4 (8x8)    dp |   2.0meV     0.609    0.992  +0.03 |   2.0meV     0.343    0.953
    Radial Sink P=4 (8x8)    pp |   3.0meV     0.914    0.974  +0.19 |   0.0meV     0.911    1.000
    Bounoua Hybrid (12x12)   pp |   1.0meV     0.468    0.996  +0.15 |   2.0meV     0.371    0.996
  [Phi = 1.20 rad, uniform M_c^eff = 0.0254 mu_B]
    Texture                  g  |  AN gap AN A_mg/0 AN A0/Am   s_mg |  N+ gap N+ A0/A0b N+ A0/Am
    Uniform q=0 (1x1)        pp |   1.0meV     0.992    0.997  +0.26 |   2.0meV     0.991    0.993
    True Vortex P=1 (2x2)    pp |   2.0meV     0.960    0.989  +0.17 |   2.0meV     0.827    0.988
    True Vortex P=1 (2x2)    dp |   1.0meV     0.768    1.000  -0.26 |   1.0meV     0.624    0.999
    True Vortex P=2 (4x4)    pp |   1.0meV     0.618    0.998  +0.17 |   2.0meV     0.803    0.990
    True Vortex P=2 (4x4)    dp |   0.0meV     0.567    1.000  -0.19 | 147.0meV     0.057    0.223
    True Vortex P=4 (8x8)    pp |   1.0meV     0.545    0.997  +0.14 |   1.0meV     0.557    0.959
    True Vortex P=4 (8x8)    dp |  25.0meV     0.259    0.635  -0.25 |   0.0meV     0.280    0.978
    Radial Sink P=4 (8x8)    pp |   2.0meV     0.869    0.987  +0.19 |   0.0meV     0.783    1.000
    Bounoua Hybrid (12x12)   pp |   5.0meV     0.377    0.966  +0.14 |   4.0meV     0.233    0.995

3E. Cross-Model P=4 (8x8, Nk=10, p=0.12) Scans & Disordered 10x10 Ensembles:
  Emery_D2 dp P=4 Phi-scan (Nk=10, whole cut):
    Phi=0.20: AN= 0.0 meV (Z*AN= 0.0, A_mg/A0=0.820) | N= 5.0 meV (N_A0=0.831)
    Phi=0.30: AN=23.0 meV (Z*AN= 8.0, A_mg/A0=0.375) | N= 1.0 meV (N_A0=0.751)
    Phi=0.35: AN=15.0 meV (Z*AN= 5.2, A_mg/A0=0.463) | N= 0.0 meV (N_A0=0.692)
    Phi=0.40: AN=16.0 meV (Z*AN= 5.6, A_mg/A0=0.438) | N= 5.0 meV (N_A0=0.601)
    Phi=0.50: AN= 8.0 meV (Z*AN= 2.8, A_mg/A0=0.457) | N= 2.0 meV (N_A0=0.379)
    Phi=0.60: AN= 0.0 meV (Z*AN= 0.0, A_mg/A0=0.638) | N= 9.0 meV (N_A0=0.224)
    Phi=0.80: AN= 0.0 meV (Z*AN= 0.0, A_mg/A0=0.604) | N=32.0 meV (N_A0=0.044)
    Phi=1.00: AN=18.0 meV (Z*AN= 6.2, A_mg/A0=0.344) | N=11.0 meV (N_A0=0.102)
    Phi=1.20: AN=10.0 meV (Z*AN= 3.5, A_mg/A0=0.398) | N=71.0 meV (N_A0=0.057)
  Weber14_Cu4s P=4 Fock r/t-scan & high-Phi dp check (Z_vmid=0.606, Z_occ=0.276, Nk=10, whole cut):
    Weber14 Fock r/t=0.20: AN= 1.0 meV (Z_occ= 0.3, Z_vmid= 0.6, A_mg/A0=0.267) | N=53.0 meV (N_A0=0.194)
    Weber14 Fock r/t=0.25: AN=21.0 meV (Z_occ= 5.8, Z_vmid=12.7, A_mg/A0=0.157) | N= 4.0 meV (N_A0=0.252)
    Weber14 Fock r/t=0.30: AN=12.0 meV (Z_occ= 3.3, Z_vmid= 7.3, A_mg/A0=0.198) | N= 0.0 meV (N_A0=0.196)
    Weber14 Fock r/t=0.35: AN= 6.0 meV (Z_occ= 1.7, Z_vmid= 3.6, A_mg/A0=0.233) | N= 1.0 meV (N_A0=0.203)
    Weber14 Fock r/t=0.40: AN=34.0 meV (Z_occ= 9.4, Z_vmid=20.6, A_mg/A0=0.115) | N= 1.0 meV (N_A0=0.159)
    Weber14 Fock r/t=0.42: AN=39.0 meV (Z_occ=10.8, Z_vmid=23.6, A_mg/A0=0.096) | N= 0.0 meV (N_A0=0.127)
    Weber14 Fock r/t=0.43: AN=40.0 meV (Z_occ=11.0, Z_vmid=24.2, A_mg/A0=0.097) | N= 0.0 meV (N_A0=0.115)
    Weber14 Fock r/t=0.45: AN=35.0 meV (Z_occ= 9.7, Z_vmid=21.2, A_mg/A0=0.116) | N= 1.0 meV (N_A0=0.103)
    Weber14 Fock r/t=0.50: AN= 3.0 meV (Z_occ= 0.8, Z_vmid= 1.8, A_mg/A0=0.248) | N=34.0 meV (N_A0=0.075)
    Weber14 dp   Phi=1.20: AN=25.0 meV (Z_occ= 6.9, Z_vmid=15.2, A_mg/A0=0.259) | N=  0.0 meV (N_A0=0.280)
    Weber14 dp   Phi=1.30: AN=49.0 meV (Z_occ=13.5, Z_vmid=29.7, A_mg/A0=0.194) | N= 58.0 meV (N_A0=0.114)
    Weber14 dp   Phi=1.40: AN=50.0 meV (Z_occ=13.8, Z_vmid=30.3, A_mg/A0=0.180) | N=115.0 meV (N_A0=0.053)
  Weber09_LDA P=4 Fock r/t-scan (Z_vmid=0.413, Z_occ=0.352, Nk=10, whole cut):
    Weber09 Fock r/t=0.20: AN= 8.0 meV (Z*AN= 3.3, A_mg/A0=0.610) | N= 1.0 meV (N_A0=0.644)
    Weber09 Fock r/t=0.25: AN=13.0 meV (Z*AN= 5.4, A_mg/A0=0.528) | N= 3.0 meV (N_A0=0.478)
    Weber09 Fock r/t=0.30: AN=13.0 meV (Z*AN= 5.4, A_mg/A0=0.461) | N= 2.0 meV (N_A0=0.300)
    Weber09 Fock r/t=0.40: AN=11.0 meV (Z*AN= 4.5, A_mg/A0=0.334) | N= 5.0 meV (N_A0=0.123)
    Weber09 Fock r/t=0.50: AN= 7.0 meV (Z*AN= 2.9, A_mg/A0=0.456) | N=50.0 meV (N_A0=0.031)
  Disordered 10x10 short-range domains (xi=2.5a, 4 seeds, Nk=6, whole cut, Emery_D2):
    pp Phi=0.40   : AN gap= 4.0+-1.4 meV (A_mg/A0=0.785+-0.134) | N+ gap= 3.0+-2.7 meV (N_A0=0.753+-0.051)
    pp Phi=0.80   : AN gap= 2.0+-2.9 meV (A_mg/A0=0.622+-0.212) | N+ gap= 4.5+-3.4 meV (N_A0=0.421+-0.040)
    Fock r/t=0.25 : AN gap= 3.0+-2.5 meV (A_mg/A0=0.540+-0.080) | N+ gap= 4.8+-2.4 meV (N_A0=0.363+-0.034)

==========================================================================================
PILLAR 4: POLARIZED NEUTRON DIFFRACTION [2602.17311] & BIOT-SAVART NMR BOUNDS
==========================================================================================
4A. 2602.17311 Sec. 3.3 Benchmark at Q=(1,0,0), M_c=0.10 mu_B, f_Cu=0.8815:
    r0^2 = 290.6 mbarn (2602.17311 Sec. 3.3): I_pt=5.694, I_wire=3.660 mbarn, ratio=0.6429
    Squires (r0/2)^2 = 72.65 mbarn/layer    : I_pt=1.423, I_wire=0.915 mbarn/layer
    Implied wire-model M_c for bilayer crisscrossed YBCO (2-6 mbarn/f.u. = 1-3 mbarn/layer): 0.105 - 0.181 mu_B

4B. Monolayer Polarized Neutron Intensities (Squires 72.65 mbarn/muB^2, M_c=0.10 mu_B, wire model):
  Uniform q=0 (1x1)             : near(1,0)=0.915, (.5,0)=0.000, (0,.5)=0.000, (.5,.5)=0.000 mbarn | ratio 0/(1/2)=  inf
  True Vortex P=1 (2x2)         : near(1,0)=0.000, (.5,0)=0.583, (0,.5)=0.583, (.5,.5)=0.000 mbarn | ratio 0/(1/2)=  0.0
  Radial Sink P=1 (2x2)         : near(1,0)=0.000, (.5,0)=0.000, (0,.5)=0.000, (.5,.5)=0.000 mbarn | ratio 0/(1/2)=  inf
  True Vortex P=10 (20x20)      : near(1,0)=0.832, (.5,0)=0.012, (0,.5)=0.012, (.5,.5)=0.000 mbarn | ratio 0/(1/2)= 69.9
  Radial Sink P=10 (20x20)      : near(1,0)=0.831, (.5,0)=0.000, (0,.5)=0.000, (.5,.5)=0.000 mbarn | ratio 0/(1/2)=  inf
  Bounoua Hybrid 20x20 (f=0.16) : near(1,0)=0.700, (.5,0)=0.060, (0,.5)=0.060, (.5,.5)=0.003 mbarn | ratio 0/(1/2)= 11.7
  Bounoua Hybrid 20x20 (f=0.25) : near(1,0)=0.591, (.5,0)=0.115, (0,.5)=0.115, (.5,.5)=0.003 mbarn | ratio 0/(1/2)=  5.1

4C. Exact Biot-Savart Local Static Fields (planar 2D Theta_II, M_c=0.10 mu_B, I=50.05 uA):
  Uniform q=0 (1x1)                 : |B_ap(YBCO)|= 66.9 G ( 223x Wu15), |B_ap(Hg)|= 28.9 G ( 72x Mounce13), |B_Ba|= 51.0 G, |B_O2(0.8A)|=199.8 G
  True Vortex P=1 (2x2)             : |B_ap(YBCO)|=155.5 G ( 518x Wu15), |B_ap(Hg)|= 96.7 G (242x Mounce13), |B_Ba|=130.7 G, |B_O2(0.8A)|=366.4 G
  Bounoua Hybrid 20x20 f=0.16 (core): |B_ap(YBCO)|=155.8 G ( 519x Wu15), |B_ap(Hg)|= 97.1 G (243x Mounce13), |B_Ba|=127.4 G, |B_O2(0.8A)|=363.1 G
  Bounoua Hybrid 20x20 f=0.16 (bulk): |B_ap(YBCO)|= 69.0 G ( 230x Wu15), |B_ap(Hg)|= 31.4 G ( 79x Mounce13), |B_Ba|= 50.0 G, |B_O2(0.8A)|=199.8 G

==========================================================================================
PILLAR 5: STATIC (k,-k) d-WAVE PAIRING GAP + UNIFORM THETA_II PAIR-BREAKING
==========================================================================================
5A. Static (k,-k) d-Wave Pairing (Delta_0 = 55 meV) Coexisting with Uniform Theta_II in Emery_D2:
  Phi=0.00 (M_c=0.0000 mu_B): BdG_AN gap=54.0 meV (A0/A0b=0.121), BdG_N gap= 3.0 meV (A0/A0b=0.976) | dE_odd(N+)=  0.0, dE_odd(AN)=  0.0 meV
  Phi=0.05 (M_c=0.0029 mu_B): BdG_AN gap=44.0 meV (A0/A0b=0.136), BdG_N gap= 1.0 meV (A0/A0b=0.999) | dE_odd(N+)= 25.1, dE_odd(AN)= 10.2 meV
  Phi=0.10 (M_c=0.0057 mu_B): BdG_AN gap=33.0 meV (A0/A0b=0.186), BdG_N gap= 6.0 meV (A0/A0b=0.917) | dE_odd(N+)= 50.2, dE_odd(AN)= 20.5 meV
  Phi=0.20 (M_c=0.0114 mu_B): BdG_AN gap=14.0 meV (A0/A0b=0.470), BdG_N gap= 1.0 meV (A0/A0b=0.999) | dE_odd(N+)=100.1, dE_odd(AN)= 40.6 meV
  Phi=0.40 (M_c=0.0226 mu_B): BdG_AN gap= 2.0 meV (A0/A0b=0.926), BdG_N gap= 3.0 meV (A0/A0b=0.972) | dE_odd(N+)=197.1, dE_odd(AN)= 78.5 meV
  Phi=0.60 (M_c=0.0335 mu_B): BdG_AN gap= 0.0 meV (A0/A0b=0.977), BdG_N gap= 3.0 meV (A0/A0b=0.971) | dE_odd(N+)=288.2, dE_odd(AN)=111.4 meV

==========================================================================================
ALL ASSERTIONS PASSED. Total verification wall time: 144.01 s
==========================================================================================
```

## Sources

All references listed below were verified against arXiv API metadata and directly downloaded/opened during this investigation:

1. P. Bourges, D. Bounoua, and Y. Sidis, *Loop currents in quantum matter*, Comptes Rendus. Physique **22**, 7–31 (2021), <https://arxiv.org/abs/2103.13295>.
2. D. Bounoua, W. Liège, Y. Sidis, and P. Bourges, *Orbital current signature using neutron diffraction*, Int. J. Mod. Phys. B (2026), <https://arxiv.org/abs/2602.17311>.
3. C. M. Varma, *Pseudogap and Fermi-arcs in underdoped cuprates*, Phys. Rev. B **99**, 224516 (2019), <https://arxiv.org/abs/1903.04699>.
4. D. Bounoua, Y. Sidis, T. Loew, F. Bourdarot, M. Boehm, P. Steffens, L. Mangin-Thro, V. Balédent, and P. Bourges, *Hidden Magnetic Texture in the Pseudogap Phase of High-$T_c$ $\mathrm{YBa_2Cu_3O_{6.6}}$*, Commun. Phys. **5**, 268 (2022), <https://arxiv.org/abs/2111.00525>.
5. D. Bounoua, Y. Sidis, M. Boehm, P. Steffens, T. Loew, L. S. Guo, J. Qian, X. Yao, and P. Bourges, *Universality of the $\mathbf{q}=1/2$ Orbital Magnetism in the Pseudogap Phase of the High-$T_c$ superconductor $\mathrm{YBa_2Cu_3O_{6+x}}$*, Phys. Rev. B **108**, 214408 (2023), <https://arxiv.org/abs/2302.01870>.
6. C. M. Varma, *A Theory of the Pseudogap State of the Cuprates*, Phys. Rev. B **73**, 155113 (2006), <https://arxiv.org/abs/cond-mat/0507214>.
7. M. E. Simon and C. M. Varma, *Detection and Implications of a Time-reversal breaking state in underdoped Cuprates*, Phys. Rev. Lett. **89**, 247003 (2002), <https://arxiv.org/abs/cond-mat/0201036>.
8. C. Weber, A. Läuchli, F. Mila, and T. Giamarchi, *Orbital currents in extended Hubbard models of high-$T_c$ cuprates*, Phys. Rev. Lett. **102**, 017005 (2009), <https://arxiv.org/abs/0803.3983>.
9. C. Weber, T. Giamarchi, and C. M. Varma, *Phase Diagram of a Three Orbital Model for the high-$T_c$ cuprates*, Phys. Rev. Lett. **112**, 117001 (2014), <https://arxiv.org/abs/1305.7275>.
10. M. H. Fischer and E.-A. Kim, *Mean-Field Analysis of Intra-Unit-Cell Order in the Emery Model of the $\mathrm{CuO}_2$ Plane*, Phys. Rev. B **84**, 144502 (2011), <https://arxiv.org/abs/1106.6060>.
11. E. Berg, C.-C. Chen, and S. A. Kivelson, *Stability of nodal quasi-particles in superconductors with coexisting orders*, Phys. Rev. Lett. **100**, 027003 (2008), <https://arxiv.org/abs/0710.0113>.
12. S. Lederer and S. A. Kivelson, *Observable NMR signal from circulating current order in YBCO*, Phys. Rev. B **85**, 155130 (2012), <https://arxiv.org/abs/1112.1755>.
13. A. M. Mounce, S. Oh, J. A. Lee, W. P. Halperin, A. P. Reyes, P. L. Kuhns, M. K. Chan, C. Dorow, L. Ji, D. Xia, X. Zhao, and M. Greven, *Absence of static orbital current magnetism at the apical oxygen site in $\mathrm{HgBa_2CuO_{4+\delta}}$ from NMR*, Phys. Rev. Lett. **111**, 187003 (2013), <https://arxiv.org/abs/1304.6415>.
14. T. Wu, H. Mayaffre, S. Krämer, M. Horvatić, C. Berthier, W. N. Hardy, R. Liang, D. A. Bonn, and M.-H. Julien, *Incipient charge order observed by NMR in the normal state of $\mathrm{YBa_2Cu_3O_y}$*, Nat. Commun. **6**, 6438 (2015), <https://arxiv.org/abs/1404.1617>.
15. B. Fauqué, Y. Sidis, V. Hinkov, S. Pailhès, C. T. Lin, X. Chaud, and P. Bourges, *Magnetic order in the pseudogap phase of high-$T_c$ superconductors*, Phys. Rev. Lett. **96**, 197001 (2006), <https://arxiv.org/abs/cond-mat/0509210>.
16. L. Mangin-Thro, Y. Sidis, A. Wildes, and P. Bourges, *Intra-Unit-Cell magnetic correlations near optimal doping in $\mathrm{YBa_2Cu_3O_{6.85}}$*, Nat. Commun. **6**, 7705 (2015), <https://arxiv.org/abs/1501.04919>.
17. Z. W. Anderson, Y. Tang, V. Nagarajan, M. K. Chan, C. J. Dorow, G. Yu, D. L. Abernathy, A. D. Christianson, L. Mangin-Thro, P. Steffens, T. Sterling, D. Reznik, D. Bounoua, Y. Sidis, P. Bourges, and M. Greven, *Gapped commensurate antiferromagnetic response in a strongly underdoped model cuprate superconductor*, npj Quantum Materials **10**, 93 (2025), <https://arxiv.org/abs/2412.03524>.
18. M. R. Norman, H. Ding, M. Randeria, J. C. Campuzano, T. Yokoya, T. Takeuchi, T. Takahashi, T. Mochiku, K. Kadowaki, P. Guptasarma, and D. G. Hinks, *Destruction of the Fermi Surface in Underdoped High $T_c$ Superconductors*, Nature **392**, 157–160 (1998), <https://arxiv.org/abs/cond-mat/9710163>.
19. I. M. Vishik, M. Hashimoto, R.-H. He, W.-S. Lee, F. Schmitt, D. Lu, R. G. Moore, C. Zhang, W. Meevasana, T. Sasagawa, S. Uchida, K. Fujita, S. Ishida, M. Ishikado, Y. Yoshida, H. Eisaki, Z. Hussain, T. P. Devereaux, and Z.-X. Shen, *Phase competition in trisected superconducting dome*, Proc. Natl. Acad. Sci. USA **109**, 18332–18337 (2012), <https://arxiv.org/abs/1209.6514>.
20. D. F. Agterberg, D. S. Melchert, and M. K. Kashyap, *Emergent loop current order from pair density wave superconductivity*, Phys. Rev. B **91**, 054502 (2015), <https://arxiv.org/abs/1406.4959>.
21. M. S. Scheurer and S. Sachdev, *Orbital currents in insulating and doped antiferromagnets*, Phys. Rev. B **98**, 235126 (2018), <https://arxiv.org/abs/1808.04826>.
22. S. Sarkar, D. Chakraborty, and C. Pépin, *Incipient loop current order in the under-doped cuprate superconductors*, Phys. Rev. B **100**, 214519 (2019), <https://arxiv.org/abs/1906.08280>.
23. A. Damascelli, Z.-X. Shen, and Z. Hussain, *Angle-resolved photoemission spectroscopy of the cuprate superconductors*, Rev. Mod. Phys. **75**, 473 (2003), <https://arxiv.org/abs/cond-mat/0208504>.
24. J. Graf, G.-H. Gweon, K. McElroy, S. Y. Zhou, C. Jozwiak, E. Rotenberg, A. Bill, T. Sasagawa, H. Eisaki, S. Uchida, H. Takagi, D.-H. Lee, and A. Lanzara, *A universal high energy anomaly in angle resolved photoemission spectra of high temperature superconductors - possible evidence of spinon and holon branches*, Phys. Rev. Lett. **98**, 067004 (2007), <https://arxiv.org/abs/cond-mat/0607319>.
25. C. Weber, K. Haule, and G. Kotliar, *Apical oxygens and correlation strength in electron and hole doped copper oxides*, Phys. Rev. B **82**, 125107 (2010), <https://arxiv.org/abs/1005.3100>.
26. I. M. Vishik, W. S. Lee, F. Schmitt, B. Moritz, T. Sasagawa, S. Uchida, K. Fujita, S. Ishida, C. Zhang, T. P. Devereaux, and Z.-X. Shen, *Doping-dependent nodal Fermi velocity in Bi-2212 revealed by high-resolution ARPES*, Phys. Rev. Lett. **104**, 207002 (2010), <https://arxiv.org/abs/1002.2630>.
27. A. Lanzara, P. V. Bogdanov, X. J. Zhou, S. A. Kellar, D. L. Feng, E. D. Lu, T. Yoshida, H. Eisaki, A. Fujimori, K. Kishio, J.-I. Shimoyama, T. Noda, S. Uchida, Z. Hussain, and Z.-X. Shen, *Evidence for ubiquitous strong electron-phonon coupling in high-temperature superconductors*, Nature **412**, 510–514 (2001), <https://arxiv.org/abs/cond-mat/0102227>.

## Comparison with known results

- **Prior OpenRSI / Physics Commons submissions**: GitHub query for `"[PC-4262]"` in `OpenRSI-Foundation/physics-commons` returns only Issue #11931 (earlier rounds of this submission; this Round-2 revision withdraws the `29 meV` bare maximum and bare sub-$35\text{ meV}$ ceiling after densely scanning $r/t$ on converged $10\times 10\text{--}16\times 16$ $\mu$ grids with unclipped whole-cut unfolding across all three models and dopings $p=0.08\text{--}0.15$, explicitly establishes that the sub-$35\text{ meV}$ ceiling now rests on matched $Z_{\rm ARPES}$ rescaling alongside $P=4$ commensuration/disorder fragility, corrects bibliographic author/title errors, and aligns all issue fields and `README.md`).
- **Relative to Varma (2019) `1903.04699`**: We prove four explicit errors in that $2P\times 2P$ one-band supercell derivation (pure-gauge bulk Eq. 7, $\sin\leftrightarrow\cos$ Fourier transform error between Eqs. 14 and 15, unphysical Pauli blocking in Eqs. 16–17, and $1/P$ decay at fixed local moment) and show by exact $(2P)^2\times(2P)^2$ diagonalization that Eq. (14) leaves the antinode ungapped at $P=6\text{--}12$ while suppressing the node $1.73\times$–$5.30\times$ more strongly in matrix elements.
- **Relative to Bourges–Bounoua–Sidis (2021) `2103.13295` and Bounoua et al. (2022, 2023, 2026) `2111.00525`, `2302.01870`, `2602.17311`**: Those works established near-$\mathbf{q}=0$ (`cond-mat/0509210`, `1501.04919`) and short-range $\mathbf{q}=1/2$ orbital magnetism in YBCO, modeled neutron intensities via anapole-vortex hybrid textures, and left open whether modulated textures open the fermionic pseudogap. Here we (i) perform exact, $\mu$-grid-converged three-band Emery supercell unfolding across `pp`, `dp`, `sym`, and Fock-decoupled textures, showing that bare ($Z=1$) $8\times 8$ ($P=4$) Fock/`sym` vortices **do** open $36\text{--}39\text{ meV}$ antinodal gaps at $p=0.12, r/t=0.23\text{--}0.27$ with gapless coherent nodes ($0\text{--}3\text{ meV}$) (and up to $40\text{ meV}$ in `Weber14_Cu4s` Fock at $r/t=0.43$ or $54\text{--}64\text{ meV}$ in underdoped `Emery_D2` at crushed nodal weight), while demonstrating that matched $Z_{\rm ARPES}$ renormalization (`cond-mat/0607319`, `1002.2630`, `1005.3100`) reduces the $p=0.12$ peak to $9.7\text{--}13.5\text{ meV}$, non-uniform kinetic-only scaling gaps the node ($60\text{--}74\text{ meV}$), and the bare resonance collapses under period change ($P=2,3,5$) or short-range disorder ($\xi=2.5a \Rightarrow 3.0\pm 2.5\text{ meV}$) and relies on large inter-cell $\mathrm{Cu_4O_4}$ plaquette fluxes ($\pm 0.98\text{--}2.33\text{ rad}$, rising to $\pm 3.04\text{ rad}$ at $p=0.08$); (ii) establish the exact neutron selection rule distinguishing tangential vortices from radial sinks and pinpoint $f\approx 0.16$ for $I_0/I_{1/2}=11.7$; and (iii) identify the factor-of-4 difference between $r_0^2 = 290.6\text{ mbarn}$ used in `2602.17311` Sec. 3.3 and the exact monolayer Squires prefactor $(r_0/2)^2 = 72.65\text{ mbarn}/\mu_B^2$. (Non-uniform bond-current states within uniform-flux phases, e.g., Y. Liu & V. Aji, PRB **113**, 045140 (2026) cited in `2602.17311` Sec. 5, lie outside our classical $\Theta_{II}$ ansatz and remain open.)
- **Relative to Berg–Chen–Kivelson (2008) `0710.0113` and Fischer–Kim (2011) `1106.6060`**: We compute the exact **$Z$-independent** microscopic ratios $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm N})/M_c = 7.05\text{--}8.74\text{ eV}/\mu_B$ and $\delta\varepsilon_{\rm odd}(\mathbf{k}_{\rm AN})/M_c = 2.07\text{--}7.05\text{ eV}/\mu_B$ across three published parameter sets (`0803.3983`, `1106.6060`, `1305.7275`), showing that within a static $(\mathbf{k},-\mathbf{k})$ $d$-wave pairing model, coherent planar $\Theta_{II}$ at $M_c = 0.023\,\mu_B$ violates the nodal bound by $>2200\times$ and closes a $55\text{ meV}$ antinodal pairing gap.
- **Relative to Lederer–Kivelson (2012) `1112.1755`, Mounce et al. (2013) `1304.6415`, and Wu et al. (2015) `1404.1617`**: Extending exact Biot-Savart evaluation from uniform $\Theta_{II}$ to tangential $2\times 2$ anapole vortices and the $f=0.16$ $20\times 20$ hybrid texture shows that spatial modulation into vortices **amplifies** apical-O static fields by $2.3\times$ (YBCO: $66.9\to 155.5\text{--}155.8\text{ G}$) and $3.3\text{--}3.4\times$ (Hg1201: $28.9\to 96.7\text{--}97.1\text{ G}$) rather than screening them.
- **Relative to companion-order theories (`1406.4959`, `1808.04826`, `1906.08280`) and Hg1201-UD55 (`2412.03524`)**: Taken together, our matched $Z_{\rm ARPES}$-renormalized sub-$35\text{ meV}$ gap bound, $P=4$ commensuration/disorder fragility, renormalized moment-ceiling/Squires shortfall, NMR fluctuation requirement, and the Hg1201-UD55 D7 upper bound of $<1.7\text{ mbarn}$ (substantially smaller than $\sim 13\text{ mbarn}$ in Hg1201-UD71, though comparable to $\sim 1.7\text{ mbarn}$ in Hg1201-OP95 on 4F1) motivate interpreting the PND signal within the companion-order paradigm, while recognizing that bare ($Z=1$) static $P=4$ Fock/`sym` band folding reaches $36\text{--}39\text{ meV}$ at $p=0.12$ (and $40\text{--}64\text{ meV}$ at crushed nodal weight in `Weber14_Cu4s` / underdoped `Emery_D2`) and that non-perturbative many-body calculations and higher-sensitivity very-low-doping PND measurements remain open.
