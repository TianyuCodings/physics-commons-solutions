# PC-2439: Photon-suppressed atomic or molecular transitions for observable astrophysical graviton emission

# PC-2439: Photon-Suppressed Vibrational Quadrupole Transitions, Universal Electronic and E2-Cancelled Ceilings, and Astrophysical Graviton Observability

## Result

We establish four quantitative results for spontaneous astrophysical graviton emission in weak-field linearized quantum gravity, going strictly beyond both the published literature (Kiefer 2023; Boughn & Rothman 2006; Hu & Yu 2021; García-Cely & Ringwald 2024) and the earlier Physics Commons submission on para-$\mathrm{H}_2$ $0\text{-}0\,S(0)$ (GitHub Issue #11937):

1. **Universal electronic quadrupole ceiling (exact nonrelativistic bound):** For *any* $N_e$-electron atom or ion in the fixed-nucleus nonrelativistic limit, the mass and charge quadrupole tensors are identically proportional, $Q^{(m)}_{ij} = -(m_e/e)\,Q^{(e)}_{ij}$, enforcing a species- and transition-independent ratio
   $$\frac{A_g}{A_{E2}} = \frac{4 G m_e^2}{\alpha \hbar c} = 9.6024 \times 10^{-43}$$
   (with exact center-of-mass recoil corrections of order $m_e/M_{\mathrm{nuc}}$ derived below). Eliminating E1/M1 cascades in metastable atomic lines ($\mathrm{Ca\,\textsc{ii}}$ $729.15\,\mathrm{nm}$, $[\mathrm{O\,\textsc{ii}}]$ $372.88\,\mathrm{nm}$) saturates $B_g = A_g/A_{\mathrm{rad}} \le 9.60\times 10^{-43}$, while $Z^6$-enhanced hydrogenic lines ($\mathrm{Fe}^{25+}\ 3d\to 1s$) are swamped by $3d\to 2p$ E1 cascades ($B_g \approx 5.97\times 10^{-45}$). Positronium achieves $Q^{(e)}_{ij} \equiv 0$ by charge-conjugation symmetry, but $3D\to 2P$ E1 decay still caps $B_g \approx 2.21\times 10^{-48}$.

2. **Breaking both the electronic ceiling and the rigid-rotor trade-off via homonuclear vibrational $1\text{-}0\,O(2)$ transitions:** Neutral molecular nuclear motion decouples $Q^{(m)}$ from $Q^{(e)}$, with the exact Born–Oppenheimer decomposition $Q^{(m)}_{\mathrm{BO},ij}(R) = [\mu_{\mathrm{atom}} R^2 - (m_e/e)\Theta(R)](\hat{n}_i\hat{n}_j - \frac{1}{3}\delta_{ij})$. Whereas pure-rotational $J=2\to 0$ lines (such as Issue #11937's para-$\mathrm{H}_2$ $0\text{-}0\,S(0)$) obey $I\omega = 3\hbar$ and suffer $A_g \propto I^{-3}$, fundamental vibrational transitions $(v=1, J=0 \to v=0, J=2)$ ($1\text{-}0\,O(2)$) of closed-shell $^1\Sigma_g^+$ homonuclear diatomics decouple $I$ from $\omega$ ($A_g \propto I_e \omega^4$) while preserving a **unique** allowed one-photon decay ($1\text{-}0\,O(2)$ E2), zero radiative cascades, and identically vanishing magnetic-dipole M1 decay ($g(R)\mathbf{J}|J=0\rangle = 0$):
   - **Primary photon-suppressed candidate — ortho-$^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$** ($\tilde{\nu} = 2317.974\,\mathrm{cm}^{-1}$, $\lambda = 4.3141\,\mu\mathrm{m}$):
     - Spontaneous graviton rate: $A_g = 7.564 \times 10^{-41}\,\mathrm{s}^{-1}$ ($\tau_g = 4.19 \times 10^{32}\,\mathrm{yr}$; $7.560\times 10^{-41}\,\mathrm{s}^{-1}$ nuclear-only, $+0.051\%$ electronic inertia, $+2.81\%$ anharmonic + Herman–Wallis enhancement) — **$1.823 \times 10^5\times$ faster** than Issue #11937's rigid-rotor para-$\mathrm{H}_2$ $0\text{-}0\,S(0)$ rate.
     - Competing electromagnetic rates: unique one-photon E2 $A_{E2} = 2.5223 \times 10^{-8}\,\mathrm{s}^{-1}$ (ExoMol TRINITY); two-photon $A_{2E1} = 4.403 \times 10^{-14}\,\mathrm{s}^{-1}$ (dominated by the scalar $0^+\to 0^+$ channel $(1,0)\to(0,0)+2\gamma$ at $3.370\times 10^{-14}\,\mathrm{s}^{-1}$ plus tensor $(1,0)\to(0,2)+2\gamma$ at $1.034\times 10^{-14}\,\mathrm{s}^{-1}$); nuclear-spin-gradient ortho–para leakage $(1,0)\to(0,1)$ ortho-averaged $A_{\mathrm{o\text{-}p}}^{\mathrm{grad}} = 9.06 \times 10^{-20}\,\mathrm{s}^{-1}$ ($2.42\times 10^{-19}$ for $I_{\mathrm{tot}}=0$, $6.04\times 10^{-20}\,\mathrm{s}^{-1}$ for $I_{\mathrm{tot}}=2$); E4 hexadecapole $(1,0)\to(0,4)$ $A_{E4} \sim 3.3 \times 10^{-26}\,\mathrm{s}^{-1}$.
     - Graviton-to-photon branching ratio: $B_g = A_g/A_{E2} = 2.999 \times 10^{-33}$ — **$212.7\times$ higher** than Issue #11937 ($1.410\times 10^{-35}$) and **$3.12 \times 10^9\times$ higher** than the universal electronic ceiling.
   - **High-luminosity counterpart — para-$^{1}\mathrm{H}_2\ 1\text{-}0\,O(2)$** ($\tilde{\nu} = 3806.793\,\mathrm{cm}^{-1}$, $\lambda = 2.6269\,\mu\mathrm{m}$): using *ab initio* $\mathrm{H}_2$ rovibrational wavefunctions and polarizabilities (Raj et al. 2018) with ExoMol RACPPK (Roueff et al. 2019), $A_g = 2.096 \times 10^{-41}\,\mathrm{s}^{-1}$ ($5.05 \times 10^4\times$ faster than #11937; $+35.5\%$ anharmonic + Herman–Wallis enhancement over the harmonic matrix element), $A_{E2} = 8.532\times 10^{-7}\,\mathrm{s}^{-1}$, $B_g = 2.456\times 10^{-35}$, $A_{2E1} = 9.968\times 10^{-12}\,\mathrm{s}^{-1}$, and $A_{\mathrm{p\text{-}o}}^{\mathrm{grad}} = 2.33\times 10^{-15}\,\mathrm{s}^{-1}$.
   - **Refinement of Issue #11937's para-$^{1}\mathrm{H}_2\ 0\text{-}0\,S(0)$ rate:** Replacing the rigid-rotor approximation ($I = 3\hbar/\omega$) with *ab initio* vibrational averaging $\langle 0,2|R^2|0,0\rangle = 2.1361\,a_0^2$ and the Born–Oppenheimer electronic-mass correction increases $A_g(\mathrm{H}_2\,0\text{-}0\,S(0))$ by **$+11.48\%$**, from $4.150\times 10^{-46}\,\mathrm{s}^{-1}$ to $4.626 \times 10^{-46}\,\mathrm{s}^{-1}$ ($B_g = 1.572\times 10^{-35}$).

3. **Astrophysical emission and dual observability assessment (indirect photon counting + direct GW/graviton detection):** For an Orion-Bar-inspired warm photodissociation/shocked cloud ($M_{\mathrm{H}_2} = 100\,M_\odot$, $d = 414\,\mathrm{pc}$, $T = 1000\,\mathrm{K}$, $n(\mathrm{H}_2) = 10^4\,\mathrm{cm}^{-3}$, $x(\mathrm{N}_2) = 6.4\times 10^{-5}$, $\Delta v = 3\,\mathrm{km\,s}^{-1}$):
   - Ortho-$^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ is optically thin ($\tau = 9.6\times 10^{-10}$) and emits $L_g^{\mathrm{line}} = 1.36\times 10^{-11}\,\mathrm{W}$ in the single $O(2)$ line and $L_g^{\mathrm{band}} = 3.58\times 10^{-9}\,\mathrm{W}$ across the $v=1\to 0$ band (by the exact rotational completeness sum rule $\sum_{J_f}\mathcal{S}(J\to J_f) = 2/3$). Its fractional E2 line deficit $\delta_{\mathrm{spec}} = 2.97\times 10^{-33}$ lies **27.4 orders of magnitude** below the $1\,\mathrm{yr}$, $10\,\mathrm{m}^2$ photon shot-noise limit ($8.13\times 10^{-6}$).
   - Warm $\mathrm{H}_2\ v=1\to 0$ emits $L_g^{\mathrm{band}} = 1.38\times 10^{-6}\,\mathrm{W}$ at $1000\,\mathrm{K}, n=10^4\,\mathrm{cm}^{-3}$ and $L_g^{\mathrm{band}} = 3.39\times 10^{-3}\,\mathrm{W}$ in a $2000\,\mathrm{K}, n=10^6\,\mathrm{cm}^{-3}$ shock (**$8.48 \times 10^7\times$ larger** than #11937's $1\,M_\odot$ cloud; still optically thin, $\tau = 9.9\times 10^{-3}$). Integrated over $10^7\,M_\odot$ of $1000\,\mathrm{K}$ Milky Way warm $\mathrm{H}_2$ at $8\,\mathrm{kpc}$, $L_g^{\mathrm{MW}} = 23.6\,\mathrm{W}$.
   - **Direct detection fails by $>21$ orders in strain and $>30$ orders in counting rate:** Even the $2000\,\mathrm{K}$ shock ($h_c = 6.3\times 10^{-51}$ at $f = 1.14\times 10^{14}\,\mathrm{Hz}$) and the entire Milky Way warm $\mathrm{H}_2$ band ($h_c = 3.3\times 10^{-51}$) lie **6.7 orders in luminosity below the single Sun's thermal graviton output** ($L_{g,\odot} = 1.3\times 10^8\,\mathrm{W}$, $h_{c,\odot} = 1.2\times 10^{-43}$ at $1\,\mathrm{AU}$; García-Cely & Ringwald 2024), **21.2–21.5 orders below projected IAXO inverse-Gertsenshtein strain sensitivity** ($h_c \sim 10^{-29}$), and yield at most $1.3\times 10^{-32}\text{--}2.4\times 10^{-31}\,\mathrm{yr}^{-1}$ captures in an Earth-mass Dyson detector.

4. **Irreducible E2-cancelled obstruction ($A_{E2} \to 0$):** Even for a hypothetical molecule with identically cancelled electric quadrupole moment ($\Theta = 0$ or $\Theta' = 0$), irreducible two-photon (2E1) decay caps $A_g/A_{2E1} = 1.72\times 10^{-27}$ for $^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ ($\ge 3.4\times 10^{53}$ detected 2E1 photons required) and $6.81\times 10^{-22}$ for $^{14}\mathrm{N}_2\ 0\text{-}0\,S(0)$. Pushing pure-rotational inertia $I$ larger to exploit $A_g/A_{2E1} = \frac{14\pi G c}{\hbar^3} I^4/(\Delta\alpha\,a_0^3)^2$ hits the CMB crossover $\hbar\omega = k_B T_{\mathrm{CMB}}$ at $I_{\mathrm{CMB}} = 190.7\,m_u a_0^2$, where $A_g$ has already collapsed to $6.34\times 10^{-53}\,\mathrm{s}^{-1}$, so even the cosmic Hubble rate $H_0 = 2.2\times 10^{-18}\,\mathrm{s}^{-1}$ (and realistic dilute ISM/IGM environmental turnover $R_{\mathrm{env}} \ge 10^{-17}\,\mathrm{s}^{-1}$) clamps $\delta_{\mathrm{spec}} \le 6.3\times 10^{-36}$.

Thus, while homonuclear vibrational $1\text{-}0\,O(2)$ transitions dramatically outperform both electronic atomic lines and pure-rotational lines in spontaneous graviton rate, branching ratio, and astrophysical luminosity, **no nonrelativistic bound atomic or molecular transition offers an observable indirect or direct astrophysical spontaneous-graviton signature.**

## Claim

improvement of the published record

## Which open part

PC-2439 (posed in Kiefer 2023, `arXiv:2302.13047`) asks to identify an atomic or molecular transition with a nonzero mass-quadrupole graviton matrix element and weak competing electromagnetic decays, compute its graviton and competing one-photon/multiphoton/cascade rates, model level populations and loss processes in a specified dilute astrophysical source, and compare the predicted luminosity or spectral/population change against an explicit sensitivity or background level.

While an earlier submission (GitHub Issue #11937) analyzed a single low-frequency pure-rotational line (para-$\mathrm{H}_2$ $0\text{-}0\,S(0)$, $A_g \approx 4.15\times 10^{-46}\,\mathrm{s}^{-1}$) in the rigid-rotor approximation and evaluated indirect photon shot noise, five open questions remained unaddressed in both the literature and Issue #11937:
1. Whether *any* electronic atomic/ionic transition (metastable optical E2 lines, high-$Z$ X-ray ions, or $C$-parity-forbidden positronium) can evade the $A_g/A_{E2} \sim 10^{-42}$ bottleneck, and how neutral molecular motion breaks it.
2. Whether higher-frequency photon-suppressed *vibrational* transitions of closed-shell homonuclear diatomics — specifically $^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ and $^{1}\mathrm{H}_2\ 1\text{-}0\,O(2)$ — break the rigid-rotor $A_g \propto I^{-3}$ trade-off to achieve orders-of-magnitude higher $A_g$, $B_g$, and astrophysical luminosity while retaining a unique one-photon E2 channel and zero cascades (including the new scalar $0^+\to 0^+$ two-photon channel absent for $J=2\to 0$).
3. How vibrational averaging, Herman–Wallis centrifugal distortion, and electronic inertia modify both vibrational $1\text{-}0\,O(2)$ rates and #11937's pure-rotational $\mathrm{H}_2\ 0\text{-}0\,S(0)$ rate.
4. How the resulting astrophysical graviton luminosities and characteristic GW strains compare against *direct* detector sensitivities (IAXO inverse-Gertsenshtein, Dyson gravito-electric counting) and astrophysical backgrounds (solar thermal gravitons, Milky Way stars, cosmic recombination $\mathrm{He}^+$).
5. Whether an accidental or symmetry-enforced cancellation of the electric quadrupole ($A_{E2} \to 0$) could salvage observability, or whether irreducible 2E1 decay, the CMB thermal bath, and ISM/IGM environmental turnover close that loophole as well.

This submission resolves all five open parts quantitatively with an independent verification script.

## Derivation

### 1. Weak-Field Quadrupole Graviton Rate and Universal Electronic Ceiling

In linearized quantum general relativity, the spontaneous quadrupole graviton emission rate between nonrelativistic bound eigenstates $|i\rangle \to |f\rangle$ of transition frequency $\omega = (E_i - E_f)/\hbar > 0$ is (Boughn & Rothman 2006, `gr-qc/0605052`, Section 2 & Section 4; Hu & Yu 2021, `arXiv:2105.10642`, Section *Graviton emission rate for multilevel atoms*):
$$A_g(i \to f) = \frac{2 G \omega^5}{5 \hbar c^5} \sum_{j,k=1}^3 \left| \langle f | Q^{(m)}_{jk} | i \rangle \right|^2, \qquad Q^{(m)}_{jk} = \sum_\alpha m_\alpha \left(x_{\alpha,j} x_{\alpha,k} - \frac{1}{3} r_\alpha^2 \delta_{jk}\right),$$
averaged over initial and summed over final degenerate magnetic substates when applicable. The competing one-photon electric quadrupole (E2) rate in SI units is
$$A_{E2}(i \to f) = \frac{\omega^5}{10 (4\pi\epsilon_0)\hbar c^5} \sum_{j,k=1}^3 \left| \langle f | Q^{(e)}_{jk} | i \rangle \right|^2, \qquad Q^{(e)}_{jk} = \sum_\alpha q_\alpha \left(x_{\alpha,j} x_{\alpha,k} - \frac{1}{3} r_\alpha^2 \delta_{jk}\right).$$
(Both prefactors are verified directly on hydrogen $3d \to 1s$ in `verify.py`: with $\langle 1s | r^2 | 3d \rangle = \frac{3^4\sqrt{30}}{2^8} a_0^2 = 1.733028\,a_0^2$ and angular sum $\mathcal{S}(2\to 0) = \frac{2}{15}$, we recover $A_g = \frac{\alpha^6 G m_e^3 c}{360\hbar^2} = 5.7047\times 10^{-40}\,\mathrm{s}^{-1}$ in the fixed-nucleus limit, matching Boughn & Rothman's $5.7\times 10^{-40}\,\mathrm{s}^{-1}$, and $A_{E2} = 594.09\,\mathrm{s}^{-1}$ fixed-nucleus / $593.76\,\mathrm{s}^{-1}$ with reduced-mass scaling, matching NIST ASD's $593.7\text{--}593.8\,\mathrm{s}^{-1}$.)

Now consider *any* $N_e$-electron atom or ion with nuclear charge $+Ze$ and nuclear mass $M$ ($M_{\mathrm{tot}} = M + N_e m_e$). Writing electron positions relative to the nucleus as $\mathbf{r}_a = \mathbf{x}_a - \mathbf{R}_N$ ($a = 1,\dots,N_e$), the center-of-mass constraint $M \mathbf{R}_N + m_e \sum_a (\mathbf{R}_N + \mathbf{r}_a) = \mathbf{0}$ fixes $\mathbf{R}_N = -(m_e/M_{\mathrm{tot}})\sum_a \mathbf{r}_a$. Substituting $\mathbf{x}_a = \mathbf{r}_a + \mathbf{R}_N$ into the particle sums yields the **exact algebraic CM identities** (verified to $<10^{-14}$ in `verify.py` Module 1):
$$Q^{(m)}_{jk} = m_e \sum_{a=1}^{N_e} \left(r_{a,j} r_{a,k} - \frac{1}{3}r_a^2\delta_{jk}\right) - \frac{m_e^2}{M_{\mathrm{tot}}} \left[\left(\sum_a r_{a,j}\right)\left(\sum_b r_{b,k}\right) - \frac{1}{3}\left(\sum_a \mathbf{r}_a\right)^2 \delta_{jk}\right],$$
$$Q^{(e)}_{jk} = -e \sum_{a=1}^{N_e} \left(r_{a,j} r_{a,k} - \frac{1}{3}r_a^2\delta_{jk}\right) + e\left[\frac{2 m_e}{M_{\mathrm{tot}}} + (Z - N_e)\frac{m_e^2}{M_{\mathrm{tot}}^2}\right]\left[\left(\sum_a r_{a,j}\right)\left(\sum_b r_{b,k}\right) - \frac{1}{3}\left(\sum_a \mathbf{r}_a\right)^2 \delta_{jk}\right].$$

**Consequence (Universal Electronic Quadrupole Ceiling):** In the fixed-nucleus limit $m_e/M_{\mathrm{tot}} \to 0$, $Q^{(m)}_{jk} = -(m_e/e)\,Q^{(e)}_{jk}$ holds as an operator identity for *every* multi-electron configuration, irrespective of $Z$, configuration mixing, or E1/M1 selection rules. Consequently, whenever an atomic or ionic transition has a nonzero nonrelativistic mass-quadrupole matrix element, its E2 matrix element is simultaneously nonzero in fixed proportion, enforcing
$$\frac{A_g}{A_{E2}} = \frac{4 G (4\pi\epsilon_0) m_e^2}{e^2} = \frac{4 G m_e^2}{\alpha \hbar c} = 9.602438 \times 10^{-43} \qquad \left[\text{up to } O\!\left(\frac{m_e}{M}, Z^2\alpha^2\right)\right].$$
For a neutral two-body Coulomb atom ($N_e = Z = 1$, masses $m_1, m_2$), the exact CM ratio is
$$\frac{A_g}{A_{E2}} = \frac{4 G m_1^2 m_2^2}{\alpha \hbar c (m_1 - m_2)^2},$$
which shifts hydrogen $3d\to 1s$ by $+0.109\%$ ($A_g = 5.6954\times 10^{-40}\,\mathrm{s}^{-1}$, $A_{E2}^{\mathrm{CM}} = 592.47\,\mathrm{s}^{-1}$) and diverges only at $m_1 = m_2$ (positronium), where $Q^{(e)}_{jk} \equiv 0$ identically by $C$-parity. Even for positronium, however, any $3D$ state decays rapidly via E1 cascade ($3D \to 2P$, $A_{E1} \approx 3.23\times 10^7\,\mathrm{s}^{-1}$, $A_g(3D\to 1S) = 7.13\times 10^{-41}\,\mathrm{s}^{-1}$, $B_g = 2.21\times 10^{-48}$). Likewise, spin-forbidden or parity-changing metastable states (e.g., $\mathrm{Fe\,\textsc{xxv}}$ $1s2p\,^3P_2 \to 1s^2\,^1S_0$, NIST ASD $A_{M2} = 6.64\times 10^9\,\mathrm{s}^{-1}$) have vanishing leading mass-quadrupole matrix elements because $Q^{(m)}_{jk}$ is spin-independent ($\Delta S = 0$) and even-parity ($\Delta \pi = +$). Metastable cascade-free atomic E2 transitions ($\mathrm{Ca\,\textsc{ii}}$ $3d\,^2D_{5/2}\to 4s\,^2S_{1/2}$ at $729.15\,\mathrm{nm}$, $A_{E2} = 1.3\,\mathrm{s}^{-1}$; $[\mathrm{O\,\textsc{ii}}]$ $372.88\,\mathrm{nm}$, $A_{E2} = 2.86\times 10^{-5}\,\mathrm{s}^{-1}$, $A_{M1} = 1.98\times 10^{-6}\,\mathrm{s}^{-1}$) saturate $B_g \le 9.60\times 10^{-43}$, while high-$Z$ hydrogenic lines ($\mathrm{He}^+$, $\mathrm{Fe}^{25+}$) boost $A_g \propto Z^6$ at the cost of $A_{E1} \propto Z^4$ cascades ($B_g \le 6\times 10^{-45}$).

---

### 2. Breaking the Ceiling: Homonuclear Vibrational $1\text{-}0\,O(2)$ Transitions and Exact BO Decomposition

To surpass $9.60\times 10^{-43}$ by many orders of magnitude, the quadrupole motion must be carried by **heavy nuclei** whose charges are **screened by electrons** in an electrically neutral molecule with zero permanent electric dipole moment ($d_i \equiv 0$, forbidding all rovibrational E1 transitions). Consider a closed-shell $^1\Sigma_g^+$ homonuclear diatomic molecule with two identical nuclei of atomic number $Z$, nuclear mass $M_{\mathrm{nuc}}$, atomic mass $M_{\mathrm{atom}} = M_{\mathrm{nuc}} + Z m_e$, internuclear separation vector $\mathbf{R} = R\,\hat{\mathbf{n}}$, and $2Z$ electrons.

#### Exact Born–Oppenheimer Mass-Quadrupole Identity
In the molecular frame with the internuclear axis along $\hat{\mathbf{n}}$, the two nuclei at $\pm \mathbf{R}/2$ contribute
$$Q^{(m)}_{\mathrm{nuc},jk} = \mu_{\mathrm{nuc}} R^2 S_{jk}(\hat{\mathbf{n}}), \qquad Q^{(e)}_{\mathrm{nuc},jk} = \frac{Z e R^2}{2} S_{jk}(\hat{\mathbf{n}}), \qquad S_{jk}(\hat{\mathbf{n}}) \equiv \hat{n}_j \hat{n}_k - \frac{1}{3}\delta_{jk},$$
where $\mu_{\mathrm{nuc}} = M_{\mathrm{nuc}}/2$. Defining the total molecular electric quadrupole moment function $\Theta(R) \equiv \langle \sum_\alpha q_\alpha (3 z_\alpha^2 - r_\alpha^2)/2 \rangle_{\mathrm{BO}}$ (matching Roueff et al. 2019, `arXiv:1909.11585`, Eq. (2) for $\mathrm{H}_2$ with $Z=1$), the total charge quadrupole is $Q^{(e)}_{jk} = \Theta(R)\,S_{jk}(\hat{\mathbf{n}})$, so the electronic charge quadrupole is $Q^{(e)}_{\mathrm{elec},jk} = [\Theta(R) - \frac{1}{2}Ze R^2]\,S_{jk}(\hat{\mathbf{n}})$. Because all $2Z$ electrons share the exact charge-to-mass ratio $-e/m_e$, their mass quadrupole is $Q^{(m)}_{\mathrm{elec},jk} = -(m_e/e)\,Q^{(e)}_{\mathrm{elec},jk} = [\frac{1}{2}Z m_e R^2 - (m_e/e)\Theta(R)]\,S_{jk}(\hat{\mathbf{n}})$. Adding nuclear and electronic contributions with $\mu_{\mathrm{atom}} = \mu_{\mathrm{nuc}} + \frac{1}{2}Z m_e$ yields the **exact Born–Oppenheimer identity** (verified numerically to $<10^{-15}$ in `verify.py` Module 2):
$$Q^{(m)}_{\mathrm{BO},jk}(R) = \left[\mu_{\mathrm{atom}} R^2 - \frac{m_e}{e}\Theta(R)\right] S_{jk}(\hat{\mathbf{n}}).$$
The $2Z$ electrons' mass quadrupole thus divides cleanly into a rigid nuclear-following inertia (upgrading $\mu_{\mathrm{nuc}} \to \mu_{\mathrm{atom}}$) minus the tiny electronic-distortion term $-(m_e/e)\Theta(R)$, yielding a net $+0.05\text{--}0.07\%$ correction to $A_g$ for $^{14}\mathrm{N}_2$ and $^{1}\mathrm{H}_2$.

#### Angular Selection Rules and Exact Rotational Completeness Sum Rule
Defining the angular strength $\mathcal{S}(J_i \to J_f) \equiv \sum_{M_f, j, k} |\langle J_f M_f | S_{jk}(\hat{\mathbf{n}}) | J_i M_i \rangle|^2$, expressing $S_{jk}$ in terms of rank-2 Racah spherical tensors $C^{(2)}_q$ gives $\sum_{j,k} S_{jk}^2 = \frac{2}{3}\sum_q |C^{(2)}_q|^2 = \frac{2}{3}$, so the Wigner–Eckart theorem yields
$$\mathcal{S}(J_i \to J_f) = \frac{2}{3}(2 J_f + 1)\begin{pmatrix} J_f & 2 & J_i \\ 0 & 0 & 0 \end{pmatrix}^2,$$
with explicit closed forms:
$$\mathcal{S}(J\to J-2) = \frac{J(J-1)}{(2J-1)(2J+1)}, \qquad \mathcal{S}(J\to J) = \frac{2J(J+1)}{3(2J-1)(2J+3)}, \qquad \mathcal{S}(J\to J+2) = \frac{(J+1)(J+2)}{(2J+1)(2J+3)}.$$
By completeness of the spherical harmonics (verified explicitly for $J = 0,\dots,10$ to $<10^{-14}$ in `verify.py` Module 2),
$$\sum_{J_f \in \{J-2, J, J+2\}} \mathcal{S}(J \to J_f) = \langle J M | \sum_{j,k} S_{jk}^2 | J M \rangle = \frac{2}{3} \qquad \text{for every } J \ge 0.$$
Therefore, for any rovibrational transition $(v_i, J_i) \to (v_f, J_f)$:
$$A_g = \frac{2 G \omega^5}{5 \hbar c^5} \mathcal{S}(J_i \to J_f) \left|\langle v_f J_f | \mu_{\mathrm{atom}} R^2 - \frac{m_e}{e}\Theta(R) | v_i J_i \rangle\right|^2, \qquad A_{E2} = \frac{\omega^5}{10(4\pi\epsilon_0)\hbar c^5} \mathcal{S}(J_i \to J_f) \left|\langle v_f J_f | \Theta(R) | v_i J_i \rangle\right|^2.$$

#### Why Vibrational $1\text{-}0\,O(2)$ Breaks the Rigid-Rotor Trade-Off
For pure-rotational $J=2\to 0$ transitions ($0\text{-}0\,S(0)$, $\mathcal{S}(2\to 0) = 2/15$), the rigid-rotor dispersion $\omega = 3\hbar/I$ locks $I$ and $\omega$, giving
$$A_g^{\mathrm{RR}}(0\text{-}0\,S(0)) = \frac{12 G \hbar \omega^3}{25 c^5} = \frac{324 G \hbar^4}{25 c^5 I^3}, \qquad B_g^{\mathrm{RR}} = \frac{4 G (4\pi\epsilon_0) I^2}{\Theta_e^2}.$$
Increasing the molecular moment of inertia $I$ raises $B_g \propto I^2/\Theta_e^2$ only by collapsing $A_g \propto I^{-3}$ (for $^{14}\mathrm{N}_2\ 0\text{-}0\,S(0)$, $B_g = 2.34\times 10^{-33}$ is $149\times$ above $\mathrm{H}_2\ 0\text{-}0\,S(0)$, but $A_g = 1.60\times 10^{-50}\,\mathrm{s}^{-1}$ collapses by 4.5 orders of magnitude).

In contrast, for the **fundamental vibrational $1\text{-}0\,O(2)$ transition** $(v=1, J=0 \to v=0, J=2)$ ($\mathcal{S}(0\to 2) = 2/3$), $\omega \approx \omega_e$ is set by the chemical bond stiffness and is decoupled from $I_e = \mu r_e^2$. Expanding $R^2 \approx r_e^2 + 2 r_e (R - r_e)$ with harmonic amplitude $\langle 0 | R - r_e | 1 \rangle = \sqrt{\hbar / (2\mu\omega_e)}$ yields
$$A_g^{\mathrm{harm}}(1\text{-}0\,O(2)) = \frac{4 G \mu^2 \omega^5}{15 \hbar c^5} \left(4 r_e^2 \frac{\hbar}{2\mu\omega_e}\right) = \frac{8 G I_e \omega^5}{15 c^5 \omega_e} \propto I_e \omega^4.$$
Simultaneously, the $(v=1, J=0)$ excited state of any closed-shell $^1\Sigma_g^+$ homonuclear diatomic possesses exceptional electromagnetic cleanliness:
- All E1 transitions vanish identically ($d_i \equiv 0$, $g \leftrightarrow g$ parity forbidden).
- The lower vibrational ground state $(v=0, J=0)$ is $0^+ \to 0^+$, strictly forbidden for **all** single-photon multipoles and single gravitons.
- Rotational magnetic-dipole M1 radiation (proportional to $g(R)\mathbf{J}$, Roueff et al. 2019) vanishes **identically** because $\mathbf{J}|J=0\rangle = \mathbf{0}$.
- Nuclear spin statistics forbid $\Delta J = \pm 1$ transitions without nuclear spin flip (ortho $\leftrightarrow$ para), leaving $(v=1, J=0) \to (v=0, J=2)$ as the **unique allowed one-photon decay** in the molecule, with zero radiative cascades.

Furthermore, by the completeness sum rule $\sum_{J_f}\mathcal{S}(J\to J_f) = 2/3$, *every* rotational level $(v=1, J)$ radiates across $O/Q/S$ branches at nearly the same total $v=1\to 0$ graviton and E2 rate (verified directly in ExoMol TRINITY for $^{14}\mathrm{N}_2$, where total $v=1$ lifetimes vary by $<0.34\%$ over $J=0,\dots,4$, and in ExoMol RACPPK for $^{1}\mathrm{H}_2$, $<1.8\%$ over $J=0,\dots,3$).

---

### 3. Anharmonic Rovibrational Wavefunctions and Complete Decay Budgets

We solve the 1D radial Morse Schrödinger equation numerically (`scipy.linalg.eigh_tridiagonal`, $N=4000$ grid points) for $^{14}\mathrm{N}_2$ ($X^1\Sigma_g^+$, NIST WebBook Huber–Herzberg constants $\omega_e = 2358.57\,\mathrm{cm}^{-1}$, $\omega_e x_e = 14.324\,\mathrm{cm}^{-1}$, $r_e = 1.097685\,\text{Å}$) and cross-check $^{1}\mathrm{H}_2$ ($\omega_e = 4401.21\,\mathrm{cm}^{-1}$, $\omega_e x_e = 121.33\,\mathrm{cm}^{-1}$, $r_e = 0.74144\,\text{Å}$) against the published *ab initio* $\mathrm{H}_2$ rovibrational wavefunctions and static polarizability curves of Raj, Hamaguchi & Witek (2018):
- **Validation on $^{14}\mathrm{N}_2$ vs ExoMol TRINITY (Clark-Brown, Yurchenko & Tennyson 2026):** The Morse solver reproduces $E(1,0) - E(0,2) = 2317.9507\,\mathrm{cm}^{-1}$ vs TRINITY $2317.9742\,\mathrm{cm}^{-1}$ ($0.0010\%$ error) and $E(0,2) - E(0,0) = 11.9413\,\mathrm{cm}^{-1}$ vs $11.9373\,\mathrm{cm}^{-1}$ ($0.034\%$). Extracting the radial quadrupole matrix elements directly from TRINITY's $A_{E2}$ values gives $|\langle 0,2|\Theta|0,0\rangle| = 1.12011\,e a_0^2$, $|\langle 1,0|\Theta|0,2\rangle| = 0.05801\,e a_0^2$, and $|\langle 1,2|\Theta|0,0\rangle| = 0.05867\,e a_0^2$, whose Herman–Wallis $O(2)/S(0)$ ratio $0.98873$ matches our Morse prediction $0.98866$ (from $\langle 1,0|0,2\rangle = +2.970\times 10^{-4}$ with $\Theta_e < 0, \Theta'_e > 0$) to **$0.007\%$**.
- **Validation on $^{1}\mathrm{H}_2$ vs Raj et al. (2018):** Our Morse integrals match the numerical *ab initio* integrals to $0.76\%$ on $\langle 0,2|R^2|0,0\rangle$ ($2.1199$ vs $2.1361\,a_0^2$) and $0.15\%$ on $\langle 1,0|R^2|0,2\rangle$ ($0.5368$ vs $0.5376\,a_0^2$). We use the *ab initio* Raj et al. (2018) integrals for all reported $^{1}\mathrm{H}_2$ rates.
- **Constructive Herman–Wallis enhancement for gravitons:** Because $R^2 > 0$ and $\partial_R(R^2) = 2R > 0$ share the same sign, centrifugal distortion in $(1,0)\to(0,2)$ interferes *constructively* for $A_g$ (enhancing $^{14}\mathrm{N}_2$ by $+2.81\%$ and $^{1}\mathrm{H}_2$ by $+35.51\%$ over the harmonic $r_e, \omega_e$ matrix element at the physical transition frequency), while interfering *destructively* for $^{14}\mathrm{N}_2$ E2 ($\Theta_e < 0, \Theta'_e > 0$). For para-$\mathrm{H}_2\ 0\text{-}0\,S(0)$, vibrational averaging $\langle 0,2|R^2|0,0\rangle = 2.1361\,a_0^2$ (vs Issue #11937's rigid-rotor $I/\mu = 2.0238\,a_0^2$) plus the $+0.06\%$ BO electronic-mass correction increases $A_g$ by **$+11.48\%$** to $4.626\times 10^{-46}\,\mathrm{s}^{-1}$.

#### Competing Multiphoton, High-Multipole, and Nuclear-Spin-Flip Rates
1. **Two-photon (2E1) spontaneous decay:** Since $\hbar\omega \ll \Delta E_{\mathrm{elec}}$ ($\sim 0.3\text{--}0.5\,\mathrm{eV}$ vs $\sim 10\,\mathrm{eV}$), the two-photon amplitude is controlled by the static molecular polarizability tensor $\alpha_{jk}(R) = \bar{\alpha}(R)\delta_{jk} + \Delta\alpha(R) S_{jk}(\hat{\mathbf{n}})$ via $H_{\mathrm{eff}} = -\frac{1}{2}\alpha_{jk} E_j E_k$. Applying Fermi's Golden Rule with the $1/2!$ identical-photon symmetry factor, summing over polarizations and solid angles ($\int d\Omega\,(\delta_{jk} - \hat{k}_j\hat{k}_k) = \frac{8\pi}{3}\delta_{jk}$), and integrating $\int_0^\omega \omega_1^3(\omega-\omega_1)^3\,d\omega_1 = \omega^7/140$ yields (in volume polarizability units $\alpha_{\mathrm{vol}} = \alpha_{\mathrm{au}} a_0^3$):
   $$A_{2E1} = \frac{\omega^7}{315\pi c^6} \sum_{M_f, j, k} |\langle f | \alpha_{jk,\mathrm{vol}} | i \rangle|^2.$$
   Decomposing into scalar ($\sum_{jk}\delta_{jk}^2 = 3$) and tensor ($\mathcal{S}(J_i\to J_f)$) channels gives:
   - **Scalar $0^+\to 0^+$ channel** $(v=1, J=0 \to v=0, J=0)$ (new channel absent for pure-rotational $J=2\to 0$):
     $$A_{2E1}^{\mathrm{iso}} = \frac{\omega_{00}^7}{105\pi c^6}\left|\langle 0,0 | \bar{\alpha}(R) | 1,0 \rangle\,a_0^3\right|^2.$$
   - **Tensor $\Delta J = \pm 2$ channel:**
     $$A_{2E1}^{\mathrm{aniso}}(0\to 2) = \frac{2\,\omega_{02}^7}{945\pi c^6}\left|\langle 0,2 | \Delta\alpha(R) | 1,0 \rangle\,a_0^3\right|^2, \qquad A_{2E1}^{\mathrm{aniso}}(2\to 0) = \frac{2\,\omega_{20}^7}{4725\pi c^6}\left|\langle 0,0 | \Delta\alpha(R) | 0,2 \rangle\,a_0^3\right|^2.$$
   Using Göger, Monzel & Stopkowicz (2026, `arXiv:2612.24181`, Table 4) static LRCCSD/aug-cc-pVTZ derivatives for $^{14}\mathrm{N}_2$ ($\partial_R \bar{\alpha} = 5.652\,a_0^2$, $\partial_R \Delta\alpha = 6.738\,a_0^2$) and van Gisbergen et al. (1996, Table VI) $\Delta\alpha_e = 4.45\,a_0^3$, we obtain $\bar{\alpha}_{01} = 0.3423\,a_0^3$ and $\Delta\alpha_{01} = 0.4094\,a_0^3$, giving $A_{2E1}^{\mathrm{iso}} = 3.370\times 10^{-14}\,\mathrm{s}^{-1}$, $A_{2E1}^{\mathrm{aniso}} = 1.034\times 10^{-14}\,\mathrm{s}^{-1}$, and total $A_{2E1}(^{14}\mathrm{N}_2\ 1,0) = 4.403\times 10^{-14}\,\mathrm{s}^{-1}$. For $^{1}\mathrm{H}_2$ (Raj et al. 2018 *ab initio* integrals $\bar{\alpha}_{01} = 0.7394\,a_0^3$, $\Delta\alpha_{01} = 0.6560\,a_0^3$), $A_{2E1}^{\mathrm{iso}} = 9.113\times 10^{-12}\,\mathrm{s}^{-1}$, $A_{2E1}^{\mathrm{aniso}} = 8.549\times 10^{-13}\,\mathrm{s}^{-1}$, total $A_{2E1}(^{1}\mathrm{H}_2\ 1,0) = 9.968\times 10^{-12}\,\mathrm{s}^{-1}$. As a cross-check, $A_{2E1}^{\mathrm{aniso}}(\mathrm{H}_2\ 0\text{-}0\,S(0)) = 1.004\times 10^{-19}\,\mathrm{s}^{-1}$, reproducing Issue #11937's $1.00\times 10^{-19}\,\mathrm{s}^{-1}$.
2. **Electric hexadecapole E4 $(1,0)\to(0,4)$:** The general $2^\ell$-pole rate in Racah normalization is $A_{E\ell} = \frac{2(\ell+1)(2\ell+1)}{\ell[(2\ell+1)!!]^2}\frac{\alpha\omega^{2\ell+1}}{c^{2\ell}}\sum_{M_f,m}|\langle f|Q^{(C)}_{\ell m}|i\rangle|^2$ (verified at $\ell=1, 2$ in `verify.py`). For $\ell=4$ ($0\to 4$), even with a generous derivative $\Phi'_e \sim 10\,e a_0^3$, $A_{E4}(^{14}\mathrm{N}_2) \sim 3.3\times 10^{-26}\,\mathrm{s}^{-1}$ is 18 orders below $A_{E2}$.
3. **Nuclear-spin-gradient ortho–para radiative leakage $(1,0)\to(0,1)$:** Static internal hyperfine interactions conserve total parity and cannot mix even-$J$ and odd-$J$ states within $X^1\Sigma_g^+$. The leading radiative ortho–para mechanism is the antisymmetric magnetic-field-gradient coupling $H_{\mathrm{anti}} = \frac{i}{2}(\mathbf{k}\cdot\mathbf{R})(g_N\mu_N)(\mathbf{s}_1 - \mathbf{s}_2)\cdot\mathbf{B}_0$. Performing the solid-angle and polarization contractions ($\frac{1}{9}[\frac{4}{15}\cdot 9 - \frac{1}{15}\cdot 6] = \frac{2}{9}$) yields
   $$A_{\mathrm{o\text{-}p}}^{\mathrm{grad}} = \frac{\mu_0}{4\pi\hbar c^5}\frac{\omega^5}{9}(g_N\mu_N)^2 L(J_i\to J_f)\left|\langle v_f J_f | R | v_i J_i \rangle\right|^2 T_{\mathrm{spin}}(I_i\to I_f),$$
   where $L(0\to 1) = 1$, $L(2\to 1) = 2/5$, and $T_{\mathrm{spin}}(I_i\to I_f) = \frac{1}{2I_i+1}\sum_{M_{Ii},M_{If},a}|\langle I_f M_{If}|(s_1 - s_2)_a|I_i M_{Ii}\rangle|^2$. Exact matrix diagonalization in `verify.py` gives $T_{\mathrm{spin}}(0\to 1) = 3$ for $s = 1/2$ ($^{1}\mathrm{H}_2$, reproducing Issue #11937's $4.11\times 10^{-20}\,\mathrm{s}^{-1}$ to $1\%$ in rigid-rotor limit and yielding $4.22\times 10^{-20}\,\mathrm{s}^{-1}$ with Morse radial integral) and for $s = 1$ ($^{14}\mathrm{N}_2$, $g_{14\mathrm{N}} = 0.403761$): $T_{\mathrm{spin}}(0\to 1) = 8$, $T_{\mathrm{spin}}(2\to 1) = 2$, ortho-weighted mean $(1\cdot 8 + 5\cdot 2)/6 = 3$. This gives $A_{\mathrm{o\text{-}p}}^{\mathrm{grad}}(^{14}\mathrm{N}_2\ 1,0\to 0,1) = 2.42\times 10^{-19}\,\mathrm{s}^{-1}$ ($I_{\mathrm{tot}}=0$), $6.04\times 10^{-20}\,\mathrm{s}^{-1}$ ($I_{\mathrm{tot}}=2$), ortho-averaged $9.06\times 10^{-20}\,\mathrm{s}^{-1}$, and $A_{\mathrm{p\text{-}o}}^{\mathrm{grad}}(^{1}\mathrm{H}_2\ 1,0\to 0,1) = 2.33\times 10^{-15}\,\mathrm{s}^{-1}$.

---

### 4. Astrophysical Source Model, Level Populations, and Observability Audit

#### Specified Dilute Astrophysical Environment
To excite $v=1$ ($E_{10}/k_B = 3352\,\mathrm{K}$ for $^{14}\mathrm{N}_2$ and $5987\,\mathrm{K}$ for $^{1}\mathrm{H}_2$) in a dilute, optically thin molecular environment, we adopt an Orion-Bar-inspired warm photodissociation region (PDR) / shocked molecular cloud anchored to JWST *PDRs4All VIII* observations (Van De Putte et al. 2024, `arXiv:2404.03111`, Table 2: $d = 414\,\mathrm{pc}$, $n \sim 10^4\text{--}10^6\,\mathrm{cm}^{-3}$, thermal component $T_1^* \approx 660\text{--}730\,\mathrm{K}$ and warm/UV-pumped component $T_2^* \approx 2.4\text{--}2.9\times 10^3\,\mathrm{K}$):
- Cloud parameters: $M_{\mathrm{H}_2} = 100\,M_\odot$ ($N_{\mathrm{H}_2} = 5.95\times 10^{58}$ molecules), $d = 414\,\mathrm{pc}$, Doppler FWHM $\Delta v = 3\,\mathrm{km\,s}^{-1}$, $T = 1000\,\mathrm{K}$ across densities $n(\mathrm{H}_2) \in \{10^2, 10^4, 10^6\}\,\mathrm{cm}^{-3}$ (plus a $T = 2000\,\mathrm{K}, n = 10^6\,\mathrm{cm}^{-3}$ shock peak for $\mathrm{H}_2$), $T_{\mathrm{CMB}} = 2.725\,\mathrm{K}$, and chemical/photodissociation loss rate $R_{\mathrm{chem}} = 10^{-13}\,\mathrm{s}^{-1}$.
- Gas-phase $\mathrm{N}_2$ abundance: upper bound $x(\mathrm{N}_2) \equiv n(\mathrm{N}_2)/n(\mathrm{H}_2) = 6.4\times 10^{-5}$ from the interstellar elemental nitrogen budget $x_{\mathrm{N}} = 6.4\times 10^{-5}$ per H nucleus (Le Gal et al. 2014, `arXiv:1311.5313`, Table 2).
- Vibrational collisional de-excitation $k_{10}(T)$: For $\mathrm{N}_2\text{--}\mathrm{H}_2$, Millikan–White scaling gives $k_{10}(1000\,\mathrm{K}) = 1.96\times 10^{-14}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$ (cross-checked on $\mathrm{N}_2\text{--}\mathrm{N}_2$ against the *ab initio* DMS Landau–Teller fits of Torres et al. 2025, `arXiv:2506.20521`, Table 4, where $\mathrm{DMS}/\mathrm{MW} = 0.79\text{--}0.87$ over $1000\text{--}3000\,\mathrm{K}$). For $\mathrm{H}_2(v=1)$, state-to-state quenching rates from Jóźwiak et al. (2024, `arXiv:2311.09890`, Fig. 6) give $k_{10}(\mathrm{p\text{-}H}_2) \approx 7\times 10^{-16}$ and $k_{10}(\mathrm{H}) \approx 1\times 10^{-11}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$ at $1000\,\mathrm{K}$, so a PDR with $5\%$ atomic H has $k_{10,\mathrm{eff}} \approx 5\times 10^{-13}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$ at $1000\,\mathrm{K}$ (and $\approx 2.5\times 10^{-12}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$ at $2000\,\mathrm{K}$).

Because pure-rotational collision rates ($k_{\mathrm{rot}} \sim 10^{-10}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$) exceed $A_{E2}(1\text{-}0)$ at $n \ge 10^4\,\mathrm{cm}^{-3}$ while all $v=1, J$ states share nearly the same total $v=1\to 0$ radiative rate by the sum rule $\sum_{J_f}\mathcal{S}(J\to J_f) = 2/3$, the $v=1$ population obeys two-manifold statistical equilibrium
$$f_{v=1} = \frac{C_{01} + A_{E2} n_{\gamma}(\nu, T_{\mathrm{CMB}})}{C_{10} + C_{01} + A_{E2}(1 + 2 n_\gamma) + A_g + R_{\mathrm{chem}}}, \qquad f(1,0) = f_{v=1}\,f_{\mathrm{rot}}(J=0\,|\,T),$$
with nuclear-spin-weighted rigid-rotor ground fractions $f_{\mathrm{rot}}(J=0\,|\,1000\,\mathrm{K}) = 0.00380$ for $^{14}\mathrm{N}_2$ ($g_{\mathrm{even}}:g_{\mathrm{odd}} = 6:3$, $Z_{\mathrm{rot}} = 1580.3$) and $0.04147$ for $^{1}\mathrm{H}_2$ ($1:3$, $Z_{\mathrm{rot}} = 24.11$; $0.02104$ at $2000\,\mathrm{K}$). Line-center optical depths $\tau = \frac{A_{E2}\lambda^3}{8\pi\Delta v} N_{\mathrm{col}}(\frac{1}{5}f_{02} - f_{10})$ remain strictly optically thin in every case ($\tau \le 2.0\times 10^{-8}$ for $^{14}\mathrm{N}_2$, $\tau \le 9.9\times 10^{-3}$ for $^{1}\mathrm{H}_2$).

#### Indirect Photon-Deficit Audit
At fixed pumping rate, adding the graviton decay channel depresses the steady-state $v=1$ population and E2 photon luminosity by the fractional deficit
$$\delta_{\mathrm{spec}} = \frac{(1 - f_{v=1}) A_g}{C_{10} + A_{E2}(1 + n_\gamma) + A_g + R_{\mathrm{chem}}} \le B_g.$$
For $^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ at $n = 10^4\,\mathrm{cm}^{-3}$ ($C_{10} = 1.96\times 10^{-10}\,\mathrm{s}^{-1} \ll A_{E2}$), $\delta_{\mathrm{spec}} = 2.97\times 10^{-33}$, whereas an optimistic $A_{\mathrm{tel}} = 10\,\mathrm{m}^2$, $t = 1\,\mathrm{yr}$ diffraction-limited observation collects $N_{\mathrm{det}} = 1.51\times 10^{10}$ E2 photons with shot-noise floor $N_{\mathrm{det}}^{-1/2} = 8.13\times 10^{-6}$ — a **27.4-order shortfall** (requiring $\ge 1.1\times 10^{65}$ photons). Even for the far brighter $2000\,\mathrm{K}$ $\mathrm{H}_2\ 1\text{-}0\,O(2)$ shock ($N_{\mathrm{det}}^{-1/2} = 4.11\times 10^{-10}$), $\delta_{\mathrm{spec}} = 6.02\times 10^{-36}$ still falls short by **25.8 orders**.

#### Direct GW Strain, Graviton Counting, and Astrophysical Backgrounds
A narrow graviton line of luminosity $L_g$ at distance $d$, frequency $f$, and Doppler fractional bandwidth $\Delta f/f = \Delta v/c$ produces energy flux $F_g = L_g/(4\pi d^2)$, rms strain $h_{\mathrm{rms}} = \sqrt{4 G F_g / (\pi c^3 f^2)}$, and characteristic strain $h_c = h_{\mathrm{rms}}\sqrt{f/\Delta f}$. Using Dyson's universal logarithmic absorption sum rule $\sigma_g = 4\pi^2 \ell_{\mathrm{Pl}}^2 = 1.03\times 10^{-68}\,\mathrm{m}^2$ per bound $s$-state electron (Dyson 2012/2013, `dyson2012.pdf`; cross-checked in `verify.py` Module 5 to reproduce Dyson's $\sim 4$ solar gravitons per $5\,\mathrm{Gyr}$ in an Earth-mass detector for $79\,\mathrm{MW}$), the Earth-mass counting rate is $\dot{N}_\oplus \le (F_g / h f)\,(M_\oplus / 2 m_p)\,\sigma_g$:
- $^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ ($100\,M_\odot$, $1000\,\mathrm{K}$, $10^4\,\mathrm{cm}^{-3}$): $L_g^{\mathrm{line}} = 1.36\times 10^{-11}\,\mathrm{W}$, $L_g^{\mathrm{band}} = 3.58\times 10^{-9}\,\mathrm{W}$, $h_c^{\mathrm{band}} = 1.07\times 10^{-53}$, $\dot{N}_\oplus = 2.2\times 10^{-38}\,\mathrm{yr}^{-1}$.
- $^{1}\mathrm{H}_2\ v=1\to 0$ ($100\,M_\odot$, $2000\,\mathrm{K}$ shock): $L_g^{\mathrm{band}} = 3.39\times 10^{-3}\,\mathrm{W}$, $h_c = 6.33\times 10^{-51}$, $\dot{N}_\oplus = 1.3\times 10^{-32}\,\mathrm{yr}^{-1}$.
- Entire Milky Way warm $\mathrm{H}_2$ envelope ($10^7\,M_\odot$ at $1000\,\mathrm{K}$ LTE, $d = 8\,\mathrm{kpc}$, $\Delta v = 200\,\mathrm{km\,s}^{-1}$): $L_g^{\mathrm{MW}} = 23.6\,\mathrm{W}$, $h_c = 3.34\times 10^{-51}$, $\dot{N}_\oplus = 2.4\times 10^{-31}\,\mathrm{yr}^{-1}$.
- **Comparison with explicit backgrounds and detector sensitivities:** Even the entire Milky Way warm $\mathrm{H}_2$ graviton band ($23.6\,\mathrm{W}$) is **6.7 orders of magnitude dimmer** than thermal graviton emission from the single Sun ($L_{g,\odot} = 1.3\times 10^8\,\mathrm{W}$, $h_{c,\odot} \approx 1.2\times 10^{-43}$ at $1\,\mathrm{AU}$; García-Cely & Ringwald 2024, `arXiv:2407.18297`), **$\sim 3.5$ orders of magnitude** below the Galactic main-sequence stellar stochastic strain ($h_{c,\mathrm{stars}} \sim 10^{-4} h_{c,\mathrm{Sun}} \sim 10^{-47}$ at keV frequencies), and **21.2–21.5 orders below projected IAXO inverse-Gertsenshtein strain sensitivity** ($h_c \sim 10^{-29}$). (By comparison, Hu & Yu 2021 found $\Omega_{\mathrm{GW}} \sim 10^{-48}$ for cosmological $\mathrm{He}^+\ 3d\to 1s$ at $\omega \approx 1.22\times 10^{13}$, far stronger than interstellar molecular lines yet still decades below detectability.)

---

### 5. General E2-Cancelled ($A_{E2} \to 0$) Obstruction

Suppose one engineered or discovered a neutral molecule whose electric quadrupole matrix element vanished identically ($\Theta = 0$ or $\Theta' = 0$). Two fundamental barriers still prevent observability:
1. **Irreducible two-photon (2E1) floor:** For vibrational $1\text{-}0\,O(2)$, $A_g / A_{2E1} = 1.72\times 10^{-27}$ for $^{14}\mathrm{N}_2$ (requiring $\ge 3.4\times 10^{53}$ detected 2E1 photons) and $2.10\times 10^{-30}$ for $^{1}\mathrm{H}_2$. For pure-rotational $J=2\to 0$, combining $A_g^{\mathrm{RR}} = \frac{324 G \hbar^4}{25 c^5 I^3}$ with $A_{2E1}^{\mathrm{aniso}} = \frac{2(\Delta\alpha\,a_0^3)^2}{4725\pi c^6}\left(\frac{3\hbar}{I}\right)^7$ gives the exact scaling
   $$\frac{A_g^{\mathrm{RR}}}{A_{2E1}^{\mathrm{aniso}}} = \frac{14\pi G c}{\hbar^3}\frac{I^4}{(\Delta\alpha\,a_0^3)^2}$$
   (verified to $<10^{-12}$ in `verify.py` Module 6, yielding $6.81\times 10^{-22}$ for $^{14}\mathrm{N}_2\ 0\text{-}0\,S(0)$).
2. **CMB thermal crossover and cosmic/ISM environmental wall:** Raising $I$ to push $A_g/A_{2E1} \propto I^4$ upward drives the rotational transition below the CMB temperature ($\hbar\omega = 3\hbar^2/I < k_B T_{\mathrm{CMB}}$) at
   $$I_{\mathrm{CMB}} = \frac{3\hbar^2}{k_B T_{\mathrm{CMB}}} = 190.7\,m_u a_0^2 \qquad (\tilde{\nu} = 1.894\,\mathrm{cm}^{-1}),$$
   where $A_g$ has already fallen to $6.34\times 10^{-53}\,\mathrm{s}^{-1}$ (and $A_{2E1} \sim 3.0\times 10^{-34}\,\mathrm{s}^{-1}$ for $\Delta\alpha = 10\,a_0^3$). Even if *both* $A_{E2}$ and $A_{2E1}$ were zero, the cosmic Hubble rate $H_0 = 2.2\times 10^{-18}\,\mathrm{s}^{-1}$ caps $A_g/H_0 = 2.9\times 10^{-35}$, and any realistic dilute ISM/IGM environmental turnover ($R_{\mathrm{env}} \ge 10^{-17}\,\mathrm{s}^{-1}$) clamps $\delta_{\mathrm{spec}} \le 6.3\times 10^{-36}$.

## Verification

All identities, numerical integrals, spectroscopic benchmarks, radiative budgets, collisional cross-checks, astrophysical equilibria, direct/indirect sensitivity limits, and E2-cancelled bounds are reproduced independently by `/workspace/submission/PC-002439/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no network, no external files).

Command executed:
```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 python3 /workspace/submission/PC-002439/verify.py
```

Verbatim output (exit code `0`, runtime `0.03 s`):
```text
PC-2439 Independent Verification Suite
CODATA constants: G=6.6743e-11, hbar=1.054571817e-34, c=299792458.0, alpha=0.0072973525693, a0=5.291772e-11 m, l_Pl=1.616255e-35 m

==============================================================================
MODULE 1: Universal Electronic Quadrupole Ceiling & Atomic Benchmarks
==============================================================================
  Positronium (m1 = m2 = m_e): |Q^(e)_CM| / (e a0^2) = 0.00e+00 (identically 0)
  Exact N_e-electron CM recoil identities for Q^(m) and Q^(e): VERIFIED (< 1e-14)
  Universal electronic ratio R_e = 4 G m_e^2 / (alpha hbar c) = 9.602438e-43
  H 3d->1s (fixed nuc): A_g = 5.70467e-40 s^-1, A_E2 = 594.09 s^-1, tau_g = 5.555e+31 yr
  H 3d->1s (finite CM): A_g = 5.69536e-40 s^-1, A_E2(red/NIST) = 593.76 s^-1, A_E2(CM) = 592.47 s^-1, B_g = 8.809e-48

  NIST-calibrated atomic/ionic benchmarks:
    H I 3d->1s (finite CM)     : A_g = 5.695e-40 s^-1, A_rad = 6.465e+07 s^-1, B_g = 8.809e-48
    He II 3d->1s (Z=2)         : A_g = 3.651e-38 s^-1, A_rad = 1.034e+09 s^-1, B_g = 3.530e-47
    Fe XXVI 3d->1s (Z=26, NR)  : A_g = 1.762e-31 s^-1, A_rad = 2.954e+13 s^-1, B_g = 5.965e-45
    Ps 3D->1S (E2=0, E1 casc)  : A_g = 7.131e-41 s^-1, A_rad = 3.233e+07 s^-1, B_g = 2.206e-48
    Ca II 729.15 nm (pure E2)  : A_g = 1.248e-42 s^-1, A_rad = 1.300e+00 s^-1, B_g = 9.602e-43
    [O II] 372.88 nm (E2+M1)   : A_g = 2.746e-47 s^-1, A_rad = 3.058e-05 s^-1, B_g = 8.981e-43

==============================================================================
MODULE 2: Quadrupole Angular Factors, Rotational Sum Rule, BO Identity
==============================================================================
  Wigner-3j closed forms & exact sum rule sum_{J_f} S(J->J_f) = 2/3 (J = 0..10): VERIFIED (< 1e-14)
  S(0 -> 2) [O(2)] = 0.666667 (2/3); S(2 -> 0) [S(0)] = 0.133333 (2/15)
  Exact BO mass-quadrupole identity Q^(m)_BO = [mu_atom R^2 - (m_e/e) Theta] S_ij: VERIFIED (< 1e-15)

==============================================================================
MODULE 3: Molecular Rovibrational Solver & Complete Decay Budgets
==============================================================================
  Exact nuclear spin-tensor traces: s=1/2 T(0->1)=3.0; s=1 T(0->1)=8.0, T(2->1)=2.0, ortho avg=3.0
  14N2 Morse vs TRINITY: E(1-0 O(2)) = 2317.9507 vs 2317.9742 cm^-1 (0.0010%)
  14N2 Herman-Wallis O(2)/S(0) amplitude ratio: Morse = 0.98866 vs TRINITY = 0.98873 (0.007%)
  1H2 Morse vs Raj et al. (2018) ab initio: <0,2|R^2|0,0> = 2.1199 vs 2.1361 a0^2 (0.76%); <1,0|R^2|0,2> = 0.5368 vs 0.5376 a0^2 (0.15%)

  Complete spontaneous decay table (BO = nuclear + exact electronic mass quadrupole):
    14N2 1-0 O(2) [PRIMARY]  ( 2317.974 cm^-1): A_g(BO)=7.5637e-41 (nuc=7.5598e-41), A_E2=2.5223e-08, B_g=2.9987e-33, A_2E1=4.403e-14, A_grad=9.064e-20
    1H2  1-0 O(2) [LUM PEAK] ( 3806.793 cm^-1): A_g(BO)=2.0957e-41 (nuc=2.0942e-41), A_E2=8.5320e-07, B_g=2.4563e-35, A_2E1=9.968e-12, A_grad=2.328e-15
    14N2 0-0 S(0) [ROT N2]   (   11.937 cm^-1): A_g(BO)=1.5968e-50 (nuc=1.5959e-50), A_E2=6.8122e-18, B_g=2.3441e-33, A_2E1=2.346e-29, A_grad=1.994e-29
    1H2  0-0 S(0) [#11937+]  (  354.373 cm^-1): A_g(BO)=4.6257e-46 (nuc=4.6230e-46), A_E2=2.9430e-11, B_g=1.5718e-35, A_2E1=1.004e-19, A_grad=4.222e-20

  Key physical milestones:
    14N2 1-0 O(2) A_g gain vs #11937 (4.149e-46) : 1.823e+05x
    14N2 1-0 O(2) B_g gain vs #11937 (1.410e-35) : 212.68x
    14N2 1-0 O(2) B_g gain vs electronic ceiling : 3.123e+09x
    14N2 1-0 O(2) tau_g                          : 4.189e+32 yr
    14N2 1-0 O(2) A_2E1 breakdown                : iso=3.3699e-14, aniso=1.0335e-14, tot=4.4035e-14 s^-1
    14N2 1-0 O(2) A_g / A_2E1 (E2->0 floor)      : 1.718e-27
    14N2 1-0 O(2) A_E4 (Phi'_e~10 a.u.)          : 3.29e-26 s^-1
    14N2 1-0->0,1 A_grad (I=0, I=2, ortho avg)   : 2.417e-19, 6.043e-20, 9.064e-20 s^-1
    1H2  1-0 O(2) A_g gain vs #11937             : 50504.0x
    1H2  1-0 O(2) A_2E1 breakdown                : iso=9.1129e-12, aniso=8.5491e-13, tot=9.9678e-12 s^-1
    1H2  0-0 S(0) vib+BO refinement of #11937    : +11.48% (4.6257e-46 vs 4.1496e-46 s^-1)
    Anharmonic+HW enhancements over harmonic     : 14N2 +2.81%, 1H2 +35.51%

==============================================================================
MODULE 4: Collisional Quenching, Astrophysical Equilibrium & Indirect Audit
==============================================================================
  N2-N2 vibrational relaxation cross-check (Millikan-White vs Torres et al. 2025 DMS):
    T =  1000 K: N2-N2 MW=2.729e-18, DMS=2.165e-18 cm^3/s (DMS/MW=0.79); N2-H2 MW=1.961e-14 cm^3/s
    T =  2000 K: N2-N2 MW=5.790e-16, DMS=4.906e-16 cm^3/s (DMS/MW=0.85); N2-H2 MW=2.416e-13 cm^3/s
    T =  3000 K: N2-N2 MW=9.329e-15, DMS=8.137e-15 cm^3/s (DMS/MW=0.87); N2-H2 MW=9.750e-13 cm^3/s

  Exact rotational ground fractions f(J=0|v=1):
    14N2 (1000 K): f(J=0) = 0.00380 (Z_rot = 1580.33)
    1H2  (1000 K): f(J=0) = 0.04147 (Z_rot = 24.11)
    1H2  (2000 K): f(J=0) = 0.02104 (Z_rot = 47.54)

  Orion-Bar-inspired 100 M_sun cloud (d = 414 pc, dv = 3 km/s, A_tel = 10 m^2, t = 1 yr):
    14N2 1-0 O(2) n=1e2   : f_v1=2.722e-06, tau=4.46e-11, L_g(line)=1.368e-13 W, L_g(band)=3.604e-11 W, delta=3.00e-33, shot=8.10e-05 (gap 28.4 dex)
    14N2 1-0 O(2) n=1e4   : f_v1=2.700e-04, tau=9.61e-10, L_g(line)=1.358e-11 W, L_g(band)=3.576e-09 W, delta=2.97e-33, shot=8.13e-06 (gap 27.4 dex)
    14N2 1-0 O(2) n=1e6   : f_v1=1.508e-02, tau=2.01e-08, L_g(line)=7.582e-10 W, L_g(band)=1.997e-07 W, delta=1.66e-33, shot=1.09e-06 (gap 26.8 dex)
    1H2 1-0 O(2) PDR 1000K: f_v1=1.463e-05, tau=7.65e-04, L_g(line)=5.713e-08 W, L_g(band)=1.377e-06 W, delta=2.44e-35, shot=1.45e-08 (gap 26.8 dex)
    1H2 1-0 O(2) Shk 2000K: f_v1=3.602e-02, tau=9.90e-03, L_g(line)=7.133e-05 W, L_g(band)=3.391e-03 W, delta=6.02e-36, shot=4.11e-10 (gap 25.8 dex)
    Milky Way warm H2 (10^7 M_sun, 1000 K LTE, 8 kpc): L_g(band) = 2.358e+01 W
  Band luminosity gain (100 M_sun 2000K H2 shock vs #11937 4.00e-11 W): 8.477e+07x

==============================================================================
MODULE 5: Direct GW Strain, Dyson Counting & Astrophysical Backgrounds
==============================================================================
    14N2 1-0 O(2) (100Msun,line): f=6.95e+13 Hz, L_g=1.36e-11 W, F_g=6.62e-51 W/m^2, h_rms=2.08e-57, h_c=6.57e-55, N_Earth=8.35e-41/yr
    14N2 v=1->0   (100Msun,band): f=6.95e+13 Hz, L_g=3.58e-09 W, F_g=1.74e-48 W/m^2, h_rms=3.37e-56, h_c=1.07e-53, N_Earth=2.20e-38/yr
    1H2  v=1->0   (100Msun,PDR) : f=1.14e+14 Hz, L_g=1.38e-06 W, F_g=6.72e-46 W/m^2, h_rms=4.03e-55, h_c=1.27e-52, N_Earth=5.16e-36/yr
    1H2  v=1->0   (100Msun,2000K): f=1.14e+14 Hz, L_g=3.39e-03 W, F_g=1.65e-42 W/m^2, h_rms=2.00e-53, h_c=6.33e-51, N_Earth=1.27e-32/yr
    Milky Way warm H2 (10^7Msun): f=1.14e+14 Hz, L_g=2.36e+01 W, F_g=3.08e-41 W/m^2, h_rms=8.64e-53, h_c=3.34e-51, N_Earth=2.37e-31/yr
    Sun thermal (2407.18297)    : f=3.15e+17 Hz, L_g=1.30e+08 W, F_g=4.62e-16 W/m^2, h_rms=1.21e-43, h_c=1.21e-43, N_Earth=1.29e-09/yr

  Cross-check Dyson (2012) solar Earth-mass rate (5 Gyr): 6.4 gravitons (scales to 3.9 for Weinberg/Dyson 79 MW; Dyson quotes ~4)
  Gap vs IAXO sensitivity (h_c ~ 1e-29): shock = 21.2 dex, MW warm H2 = 21.5 dex
  Luminosity deficit of entire Milky Way warm H2 vs the single Sun: 6.7 dex

==============================================================================
MODULE 6: Hypothetical E2-Cancelled (A_E2 -> 0) Irreducible 2E1 & CMB Wall
==============================================================================
  Irreducible 2E1 floor A_g / A_2E1 (if E2 vanished identically):
    14N2 1-0 O(2) : A_g / A_2E1 = 1.718e-27  (min 2E1 photons ~ 3.39e+53)
    1H2  1-0 O(2) : A_g / A_2E1 = 2.102e-30  (min 2E1 photons ~ 2.26e+59)
    14N2 0-0 S(0) : A_g / A_2E1 = 6.808e-22  (min 2E1 photons ~ 2.16e+42)
    1H2  0-0 S(0) : A_g / A_2E1 = 4.607e-27  (min 2E1 photons ~ 4.71e+52)

  Rotational E2-cancelled CMB & environmental wall (T_CMB = 2.725 K):
    CMB crossover I_CMB = 3 hbar^2 / (k_B T_CMB) = 190.7 m_u a0^2 (cf. 14N2: 30.26 m_u a0^2)
    At omega = k_B T_CMB / hbar (nu = 1.894 cm^-1): A_g = 6.335e-53 s^-1, A_2E1(Delta_alpha=10) = 2.998e-34 s^-1
    Even if A_E2 = 0 and A_2E1 -> 0, Hubble rate H_0 = 2.2e-18 s^-1 caps A_g / H_0 = 2.88e-35
    Realistic dilute ISM/IGM floor (R_env = 1e-17 s^-1) caps delta_spec <= 6.33e-36

==============================================================================
ALL CHECKS AND ASSERTIONS PASSED (runtime: 0.03 s)
==============================================================================
```

## Sources

Every source below was directly opened and verified during this work:

1. **C. Kiefer (2023)**, *"Quantum gravity -- an unfinished revolution"*, `arXiv:2302.13047` (Section *Theoretical challenges and opportunities*, lines 801–825 of `eps.tex`): poses PC-2439, quotes $\tau \approx 5.6\times 10^{31}\,\mathrm{yr}$ for atomic graviton decay and asks whether photon-suppressed atomic/molecular transitions in thin interstellar clouds could be observable.
2. **S. Boughn & T. Rothman (2006)**, *"Aspects of Graviton Detection: Graviton Emission and Absorption by Atomic Hydrogen"*, Class. Quant. Grav. 23, 5839 (`gr-qc/0605052`, Sections 2–5): derives the quadrupole spontaneous graviton rate $\Gamma = \frac{3^8 G m_e^2 a_0^4 \omega^5}{5\times 2^{13}\hbar c^5} = \frac{\alpha^6 G m_e^3 c}{360\hbar^2} = 5.7\times 10^{-40}\,\mathrm{s}^{-1}$ for H $3d\to 1s$ and integrated absorption cross section $0.31\,\ell_{\mathrm{Pl}}^2$.
3. **T. Rothman & S. Boughn (2006)**, *"Can Gravitons Be Detected?"*, Found. Phys. 36, 1801 (`gr-qc/0601043`): single-graviton detection cross sections and background constraints.
4. **F. J. Dyson (2012/2013)**, *"Is a Graviton Detectable?"*, Poincaré Prize Lecture (2012) / Int. J. Mod. Phys. A 28, 1330041 (2013) (`doi:10.1142/S0217751X1330041X`): logarithmic absorption sum rule $S_a = 4\pi^2 \ell_{\mathrm{Pl}}^2 Q$ ($Q > 3/4$), solar thermal luminosity $79\,\mathrm{MW}$, and Earth-mass solar graviton capture benchmark ($\sim 4$ gravitons in $5\,\mathrm{Gyr}$).
5. **J. Hu & H. Yu (2021)**, *"High frequency background gravitational waves from spontaneous emission of gravitons by hydrogen and helium"*, Eur. Phys. J. C 81, 470 (`arXiv:2105.10642`, Sections *Graviton emission rate for multilevel atoms* and *The density spectrum of gravitational waves*): Weyl-tensor quadrupole coupling $H_I = -\frac{1}{2}Q_{ij}E_{ij}$ and cosmic recombination $\mathrm{He}^+\ 3d\to 1s$ background ($\Omega_{\mathrm{GW}} \sim 10^{-48}$ at $\omega = 1.22\times 10^{13}$).
6. **C. García-Cely & A. Ringwald (2024/2025)**, *"Complete Gravitational-Wave Spectrum of the Sun"*, `arXiv:2407.18297` (main text & Supplemental Material): total solar GW luminosity $L_{g,\odot} = 1.3\times 10^8\,\mathrm{W}$, Milky Way stellar background $h_{c,\mathrm{stars}} \sim 10^{-4} h_{c,\mathrm{Sun}}$, projected IAXO sensitivity $h_c \sim 10^{-29}$ at $10^{18}\,\mathrm{Hz}$, and SM bound-bound atomic suppression $\sim 10^{-4} U Z^4$.
7. **Q. Qian (2026)**, Physics Commons GitHub Issue #11937 (<https://github.com/OpenRSI-Foundation/physics-commons/issues/11937>, *"[PC-2439] Solution: The para-hydrogen graviton line and a photon-counting obstruction"*): earlier PC-2439 submission analyzing para-$\mathrm{H}_2$ $0\text{-}0\,S(0)$ in the rigid-rotor approximation.
8. **ExoMol `14N2__TRINITY` line list** (J. Clark-Brown, S. N. Yurchenko & J. Tennyson, MNRAS 2026, `doi:10.1093/mnras/stag1791`; opened `14N2__TRINITY.states.bz2` and `14N2__TRINITY.trans.bz2`): $^{14}\mathrm{N}_2\ X^1\Sigma_g^+$ rovibrational energies, lifetimes, and E2 Einstein $A$ coefficients ($1\text{-}0\,O(2)$: $\tilde{\nu} = 2317.974224\,\mathrm{cm}^{-1}$, $A_{E2} = 2.5223\times 10^{-8}\,\mathrm{s}^{-1}$; $0\text{-}0\,S(0)$: $\tilde{\nu} = 11.937345\,\mathrm{cm}^{-1}$, $A_{E2} = 6.8122\times 10^{-18}\,\mathrm{s}^{-1}$).
9. **NIST Chemistry WebBook** (<https://webbook.nist.gov/chemistry/>; Huber–Herzberg constants for $^{14}\mathrm{N}_2$ and $^{1}\mathrm{H}_2$ $X^1\Sigma_g^+$) and **NIST Atomic Spectra Database (ASD)** (<https://physics.nist.gov/PhysRefData/ASD/lines_form.html>; $\mathrm{H\,\textsc{i}}$, $\mathrm{Ca\,\textsc{ii}}$, $[\mathrm{O\,\textsc{ii}}]$, $\mathrm{Fe\,\textsc{xxv}}$ transition probabilities).
10. **E. Roueff et al. (2019)**, *"The full infrared spectrum of molecular hydrogen"*, A&A 630, A58 (`arXiv:1909.11585`, Table 2; plus ExoMol `1H2__RACPPK.states.bz2` & `.trans.bz2`): $\mathrm{H}_2\ X^1\Sigma_g^+$ E2 and M1 ($g(r)\mathbf{J}$) transition probabilities ($0\text{-}0\,S(0)$: $2.943\times 10^{-11}\,\mathrm{s}^{-1}$; $1\text{-}0\,O(2)$: $8.532\times 10^{-7}\,\mathrm{s}^{-1}$).
11. **A. Raj, H.-O. Hamaguchi & H. A. Witek (2018)**, *J. Chem. Phys.* 148, 104308 (`doi:10.1063/1.5011433`; opened official companion repository `H2-PolarizabilityMatrixElements`): *ab initio* $\mathrm{H}_2$ static $\alpha_\parallel(R), \alpha_\perp(R)$ and normalized rovibrational wavefunctions.
12. **S. Göger, L. Monzel & S. Stopkowicz (2026)**, `arXiv:2612.24181` (Table 4): free-molecule LRCCSD/aug-cc-pVTZ static polarizability derivatives of $\mathrm{N}_2$ ($\partial_Q\bar{\alpha} = 5.652\,a_0^2$, $\partial_Q(\Delta\alpha) = 6.738\,a_0^2$).
13. **S. J. A. van Gisbergen et al. (1996)**, *J. Chem. Phys.* 105, 3142 (`doi:10.1063/1.472182`, Tables V–VI): static polarizabilities and anisotropies of $\mathrm{H}_2$ ($\bar{\alpha} = 5.43$, $\gamma = 2.04\,a_0^3$) and $\mathrm{N}_2$ ($\bar{\alpha} = 11.74$, $\gamma = 4.45\,a_0^3$).
14. **D. Van De Putte et al. (2024)**, *"PDRs4All VIII"*, `arXiv:2404.03111` (Table 2): JWST Orion Bar distance ($414\,\mathrm{pc}$) and warm $\mathrm{H}_2$ excitation temperatures/column densities.
15. **R. Le Gal, P. Hily-Blant et al. (2014)**, *"Interstellar chemistry of nitrogen hydrides in dark clouds"*, `arXiv:1311.5313` (Table 2): gas-phase elemental N abundance ($6.4\times 10^{-5}$ per H nucleus).
16. **H. Jóźwiak et al. (2024)**, *"Rovibrational (de-)excitation of $\mathrm{H}_2$"*, `arXiv:2311.09890` (Fig. 6): state-to-state collisional quenching rates for $\mathrm{H}_2(v=1, j=0)$.
17. **E. Torres et al. (2025)**, *"Modified Marrone–Treanor model: parameterization and benchmarking for five-species air"*, `arXiv:2506.20521` (Section *Vibrational relaxation times* & Table 4): *ab initio* DMS Landau–Teller fits for $\mathrm{N}_2\text{--}\mathrm{N}_2$ benchmarked against Millikan & White (1963).

## Comparison with known results

| Work / Transition | $A_g$ ($\mathrm{s}^{-1}$) | Dominant EM decay ($\mathrm{s}^{-1}$) | $B_g = A_g/A_{\mathrm{rad}}$ | Astrophysical $L_g$ (W) | Observability audit |
|---|---|---|---|---|---|
| **Boughn & Rothman (2006)** — $\mathrm{H}\ 3d\to 1s$ | $5.70\times 10^{-40}$ | $6.47\times 10^7$ (E1 cascade) | $8.81\times 10^{-48}$ | — | Drowned by E1; absorption $\langle\sigma\rangle = 0.31\,\ell_{\mathrm{Pl}}^2$ |
| **Hu & Yu (2021)** — cosmic $\mathrm{He}^+\ 3d\to 1s$ | $3.65\times 10^{-38}$ | $1.03\times 10^9$ (E1 cascade) | $3.53\times 10^{-47}$ | $\Omega_{\mathrm{GW}} \sim 10^{-48}$ | Cosmological peak $\omega = 1.22\times 10^{13}$, far below sensitivity |
| **This work (electronic ceiling)** — $\mathrm{Ca\,\textsc{ii}}\ 729.15\,\mathrm{nm}$ (pure E2) | $1.25\times 10^{-42}$ | $1.30$ (pure E2) | $9.60\times 10^{-43}$ | — | Exact universal fixed-nucleus ceiling $4 G m_e^2/(\alpha\hbar c)$ |
| **GitHub Issue #11937 (Qian 2026)** — para-$\mathrm{H}_2\ 0\text{-}0\,S(0)$ (rigid rotor) | $4.15\times 10^{-46}$ | $2.94\times 10^{-11}$ (E2) | $1.41\times 10^{-35}$ | $4.00\times 10^{-11}$ ($1\,M_\odot$, $100\,\mathrm{K}$) | Indirect E2 shot noise only (28 dex gap); no direct GW/background or E2$\to$0 audit |
| **This work (refinement of #11937)** — para-$\mathrm{H}_2\ 0\text{-}0\,S(0)$ (*ab initio* + BO) | $4.63\times 10^{-46}$ (**$+11.5\%$**) | $2.94\times 10^{-11}$ (E2) | $1.57\times 10^{-35}$ | — | Corrects rigid-rotor $I = 3\hbar/\omega$ via *ab initio* $\langle 0,2|R^2|0,0\rangle$ + BO electronic mass |
| **This work (primary)** — ortho-$^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ ($4.314\,\mu\mathrm{m}$) | **$7.56\times 10^{-41}$** (**$1.82\times 10^5\times$** #11937) | $2.52\times 10^{-8}$ (unique E2); $4.40\times 10^{-14}$ (2E1) | **$3.00\times 10^{-33}$** (**$213\times$** #11937; **$3.1\times 10^9\times$** electronic) | $1.36\times 10^{-11}$ (line) / $3.58\times 10^{-9}$ (band, $100\,M_\odot$, $1000\,\mathrm{K}$) | Indirect: 27.4 dex gap; Direct: $h_c = 1.1\times 10^{-53}$, $\dot{N}_\oplus = 2.2\times 10^{-38}\,\mathrm{yr}^{-1}$; E2$\to 0$ floor $A_g/A_{2E1} = 1.72\times 10^{-27}$ |
| **This work (luminosity peak)** — para-$^{1}\mathrm{H}_2\ 1\text{-}0\,O(2)$ ($2.627\,\mu\mathrm{m}$) | **$2.10\times 10^{-41}$** (**$5.05\times 10^4\times$** #11937) | $8.53\times 10^{-7}$ (unique E2); $9.97\times 10^{-12}$ (2E1) | $2.46\times 10^{-35}$ | **$3.39\times 10^{-3}$** ($100\,M_\odot$, $2000\,\mathrm{K}$ shock, **$8.5\times 10^7\times$** #11937); **$23.6$** (MW warm $\mathrm{H}_2$) | Indirect: 25.8 dex gap; Direct: $h_c = 6.3\times 10^{-51}$ (21.2 dex below IAXO, 6.7 dex below Sun $1.3\times 10^8\,\mathrm{W}$) |
| **García-Cely & Ringwald (2024)** — Solar thermal GW background | thermal bremsstrahlung + photoproduction | — | — | $1.3\times 10^8$ (Sun, $1\,\mathrm{AU}$) | $h_{c,\odot} \approx 1.2\times 10^{-43}$ at keV; $\sim 15$ dex below IAXO ($10^{-29}$); dominates all interstellar molecular lines |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-105 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
