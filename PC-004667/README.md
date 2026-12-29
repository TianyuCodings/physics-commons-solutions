# PC-4667: Longitudinal-plasmon Primakoff contribution to the solar chameleon spectrum

# Longitudinal-Plasmon and Longitudinal-Electromagnetic ($LL$) Primakoff Contribution to the Solar Chameleon Spectrum (PC-004667)

## Result

For a chameleon scalar field $\phi$ with inverse-power-law self-potential $V_{\rm self}(\phi) = \Lambda^4(1 + \Lambda^n/\phi^n)$, matter coupling $\beta_m$, and linear photon coupling $\mathcal{L}_{\phi\gamma\gamma} = -\frac{\beta_\gamma}{4 M_{\rm Pl}}\phi F_{\mu\nu}F^{\mu\nu} = \frac{\beta_\gamma}{2 M_{\rm Pl}}\phi(\mathbf{E}^2 - \mathbf{B}^2)$ ($M_{\rm Pl} = 2.435\times 10^{27}\,\mathrm{eV}$), the gauge-invariant thermal production rate in the Standard Solar Model **AGSS09** ($r/R_\odot \in [0.0015, 0.9850]$) splits cleanly at one loop in the Random Phase Approximation (RPA) into transverse-transverse ($TT$), transverse-longitudinal ($TL$, dynamic transverse Primakoff), and longitudinal-longitudinal ($LL$) channels. Because $\mathbf{E}_L \neq 0$ while $\mathbf{B}_L = 0$, the $\phi\mathbf{E}^2$ operator opens a purely longitudinal ($LL$) channel that is absent for pseudoscalars ($a\mathbf{E}\cdot\mathbf{B}$) and comprises both weakly damped collective longitudinal plasmons ($\gamma_L + e/N \to e/N + \phi$ and $\gamma_L + \gamma_L \to \phi$) and the continuous Landau-damped / off-shell longitudinal Coulomb-field spectrum ($e+N \to e+N+\phi$, $e+e \to e+e+\phi$, and $N+N \to N+N+\phi$ via the monopole Coulomb interaction $\delta H = -(\beta_\gamma/M_{\rm Pl})\phi V_{\rm Coul}$).

### 1. Benchmark Solar Chameleon Spectrum and Crossover Energies ($n=1$, $\Lambda = 2.4\,\mathrm{meV}$, $\beta_m = 10^2$)

Using the AGSS09 solar profile and the three-zone quadrupolar solar magnetic-field band of O'Shea et al. (`2406.01691`) and Yuan et al. (`2511.01655`) — $B_{\rm low} = (200, 4, 3)\,\mathrm{T}$, $B_{\rm mid} = (1600, 27, 3.5)\,\mathrm{T}$, $B_{\rm high} = (3000, 50, 4)\,\mathrm{T}$ in the radiative zone, tachocline, and outer zone — the differential number flux at Earth $d\Phi_\oplus/d\omega = (4\pi d_\oplus^2)^{-1} d\dot{N}/d\omega$ ($d_\oplus = 1\,\mathrm{AU} = 1.496\times 10^{13}\,\mathrm{cm}$) yields the following results (all fluxes normalized by $\beta_\gamma^{-2}$):

| Channel | Peak $\omega$ [keV] | Peak $\beta_\gamma^{-2} d\Phi_\oplus/d\omega$ [$\mathrm{cm}^{-2}\,\mathrm{s}^{-1}\,\mathrm{keV}^{-1}$] | $\beta_\gamma^{-2}\Phi_\oplus(0.01\text{--}1\,\mathrm{keV})$ [$\mathrm{cm}^{-2}\,\mathrm{s}^{-1}$] | $\beta_\gamma^{-2}\Phi_\oplus(0.01\text{--}15\,\mathrm{keV})$ [$\mathrm{cm}^{-2}\,\mathrm{s}^{-1}$] | $L / (L_\odot \beta_\gamma^2)$ | $\beta_\gamma$ bound ($L < 0.03\,L_\odot$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Full RPA $LL$** | $0.350$ | $2.109\times 10^{-5}$ | $1.564\times 10^{-5}$ | $2.257\times 10^{-5}$ | $2.339\times 10^{-20}$ | $< 1.132\times 10^9$ |
| $LL$ electron continuum ($eN + ee$) | $0.350$ | $2.056\times 10^{-5}$ | $1.484\times 10^{-5}$ | $2.176\times 10^{-5}$ | $2.326\times 10^{-20}$ | $< 1.136\times 10^9$ |
| $LL$ sharp plasmon pole only ($\gamma_L/\omega_L < 0.03$) | $0.300$ | $1.824\times 10^{-7}$ | $8.234\times 10^{-8}$ | $8.234\times 10^{-8}$ | $3.665\times 10^{-23}$ | $< 2.861\times 10^{10}$ |
| Transverse Primakoff (corrected $T_{\rm corr}$) | $3.000$ | $1.244\times 10^{-6}$ | $1.425\times 10^{-7}$ | $6.070\times 10^{-6}$ | $2.969\times 10^{-20}$ | $< 1.005\times 10^9$ |
| Dynamic RPA transverse Primakoff ($TL_{\rm dyn}$) | $3.000$ | $1.260\times 10^{-6}$ | $1.363\times 10^{-7}$ | $6.200\times 10^{-6}$ | $3.063\times 10^{-20}$ | $< 9.896\times 10^8$ |
| Transverse Primakoff (published `2511` code $T_{\rm pub}$) | $3.246$ | $5.507\times 10^{-7}$ | $5.634\times 10^{-8}$ | $2.880\times 10^{-6}$ | $1.501\times 10^{-20}$ | $< 1.414\times 10^9$ |
| Magnetic conversion ($B_{\rm high}$) | $0.422$ | $2.268\times 10^{-7}$ | $1.796\times 10^{-7}$ | $3.492\times 10^{-7}$ | $5.183\times 10^{-22}$ | $< 7.608\times 10^9$ |
| Magnetic conversion ($B_{\rm mid}$) | $0.422$ | $6.451\times 10^{-8}$ | $5.110\times 10^{-8}$ | $9.932\times 10^{-8}$ | $1.474\times 10^{-22}$ | $< 1.426\times 10^{10}$ |
| Magnetic conversion ($B_{\rm low}$) | $0.422$ | $1.008\times 10^{-9}$ | $7.984\times 10^{-10}$ | $1.552\times 10^{-9}$ | $2.304\times 10^{-24}$ | $< 1.141\times 10^{11}$ |
| **Combined ($T_{\rm corr} + LL_{\rm full}$)** | $0.350$ | $2.113\times 10^{-5}$ | $1.579\times 10^{-5}$ | $2.864\times 10^{-5}$ | $5.308\times 10^{-20}$ | **$< 7.518\times 10^8$** |

Selected values of the benchmark differential number flux at Earth $\beta_\gamma^{-2}\,d\Phi_\oplus/d\omega$ [$\mathrm{cm}^{-2}\,\mathrm{s}^{-1}\,\mathrm{keV}^{-1}$] (multiply by $4\pi d_\oplus^2 = 2.812\times 10^{27}\,\mathrm{cm}^2$ for the solar emission rate $\beta_\gamma^{-2}\,d\dot{N}/d\omega$ [$\mathrm{s}^{-1}\,\mathrm{keV}^{-1}$]):

| $\omega$ [keV] | $LL_{\rm full}$ | $LL_{\rm pole}$ | $LL\;(eN)$ | $LL\;(ee)$ | $LL\;(ii)$ | $T_{\rm corr}$ | $T_{\rm pub}$ | $B_{\rm high}$ | $B_{\rm low}$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $0.0100$ | $9.23\times 10^{-6}$ | $2.43\times 10^{-9}$ | $7.94\times 10^{-7}$ | $5.94\times 10^{-7}$ | $7.84\times 10^{-6}$ | $7.78\times 10^{-14}$ | $2.09\times 10^{-14}$ | $5.36\times 10^{-13}$ | $1.11\times 10^{-13}$ |
| $0.0390$ | $1.06\times 10^{-5}$ | $1.39\times 10^{-8}$ | $2.93\times 10^{-6}$ | $2.00\times 10^{-6}$ | $5.70\times 10^{-6}$ | $3.89\times 10^{-11}$ | $1.27\times 10^{-11}$ | $5.76\times 10^{-10}$ | $2.68\times 10^{-12}$ |
| $0.1082$ | $1.38\times 10^{-5}$ | $6.11\times 10^{-8}$ | $7.14\times 10^{-6}$ | $4.44\times 10^{-6}$ | $2.18\times 10^{-6}$ | $1.31\times 10^{-9}$ | $4.55\times 10^{-10}$ | $7.84\times 10^{-8}$ | $3.48\times 10^{-10}$ |
| $0.2532$ | $2.01\times 10^{-5}$ | $1.49\times 10^{-7}$ | $1.22\times 10^{-5}$ | $7.11\times 10^{-6}$ | $6.91\times 10^{-7}$ | $1.85\times 10^{-8}$ | $6.61\times 10^{-9}$ | $2.06\times 10^{-7}$ | $9.17\times 10^{-10}$ |
| $0.3557$ | $2.11\times 10^{-5}$ | $1.69\times 10^{-7}$ | $1.28\times 10^{-5}$ | $7.71\times 10^{-6}$ | $3.52\times 10^{-7}$ | $4.63\times 10^{-8}$ | $1.71\times 10^{-8}$ | $2.23\times 10^{-7}$ | $9.93\times 10^{-10}$ |
| $0.4998$ | $1.92\times 10^{-5}$ | $1.71\times 10^{-7}$ | $1.15\times 10^{-5}$ | $7.42\times 10^{-6}$ | $9.87\times 10^{-8}$ | $1.05\times 10^{-7}$ | $4.06\times 10^{-8}$ | $2.26\times 10^{-7}$ | $1.00\times 10^{-9}$ |
| $0.7024$ | $1.46\times 10^{-5}$ | $9.25\times 10^{-9}$ | $8.80\times 10^{-6}$ | $5.80\times 10^{-6}$ | $0$ | $2.18\times 10^{-7}$ | $8.64\times 10^{-8}$ | $2.07\times 10^{-7}$ | $9.20\times 10^{-10}$ |
| $0.9869$ | $9.44\times 10^{-6}$ | $3.65\times 10^{-13}$ | $5.82\times 10^{-6}$ | $3.62\times 10^{-6}$ | $0$ | $4.14\times 10^{-7}$ | $1.66\times 10^{-7}$ | $1.68\times 10^{-7}$ | $7.45\times 10^{-10}$ |
| $1.9487$ | $2.45\times 10^{-6}$ | $8.91\times 10^{-25}$ | $1.56\times 10^{-6}$ | $8.88\times 10^{-7}$ | $0$ | $1.03\times 10^{-6}$ | $4.30\times 10^{-7}$ | $6.45\times 10^{-8}$ | $2.87\times 10^{-10}$ |
| $3.0000$ | $6.76\times 10^{-7}$ | $2.48\times 10^{-35}$ | $4.37\times 10^{-7}$ | $2.40\times 10^{-7}$ | $0$ | $1.24\times 10^{-6}$ | $5.49\times 10^{-7}$ | $2.18\times 10^{-8}$ | $9.68\times 10^{-11}$ |
| $6.4088$ | $1.87\times 10^{-8}$ | $1.87\times 10^{-56}$ | $1.23\times 10^{-8}$ | $6.42\times 10^{-9}$ | $0$ | $4.69\times 10^{-7}$ | $2.50\times 10^{-7}$ | $1.04\times 10^{-9}$ | $4.60\times 10^{-12}$ |
| $15.0000$ | $7.74\times 10^{-12}$ | $6.52\times 10^{-77}$ | $5.14\times 10^{-12}$ | $2.60\times 10^{-12}$ | $0$ | $3.13\times 10^{-9}$ | $2.54\times 10^{-9}$ | $1.48\times 10^{-12}$ | $6.57\times 10^{-15}$ |

**Crossover energies for the light/unscreened benchmark ($m_{\rm eff}(0) = 1.0\,\mathrm{eV} \ll \omega_p(0) = 291.1\,\mathrm{eV}$):**

- **Full RPA $LL$ vs. transverse Primakoff:**
  - Exceeds corrected static transverse Primakoff ($T_{\rm corr}$) for **all $\omega < 2.513\,\mathrm{keV}$** (and exceeds dynamic RPA $TL_{\rm dyn}$ for all $\omega < 2.506\,\mathrm{keV}$). Including screened-Born non-RPA corrections (attractive $e\text{--}N$ Sommerfeld–Elwert enhancement, identical-electron $e\text{--}e$ exchange and repulsion, and repulsive $N\text{--}N$ suppression) shifts $L_{LL}$ by $+6.60\%$, the peak flux by $+3.24\%$, and the crossover to **$2.574\,\mathrm{keV}$**.
  - Against the published `2406.01691`/`2511.01655` transverse Primakoff code ($T_{\rm pub}$, which omits the polarization factor $g_\gamma = 2$ and double-counts $\kappa^2$), full RPA $LL$ exceeds $T_{\rm pub}$ for **all $\omega < 3.178\,\mathrm{keV}$**.
  - Below $1\,\mathrm{keV}$, the integrated Earth number flux from full RPA $LL$ is **$110\times$ larger** than $T_{\rm corr}$ ($1.564\times 10^{-5}$ vs. $1.425\times 10^{-7}\,\beta_\gamma^2\,\mathrm{cm}^{-2}\,\mathrm{s}^{-1}$).
- **Full RPA $LL$ vs. magnetic conversion:**
  - Exceeds $B_{\rm high}$, $B_{\rm mid}$, and $B_{\rm low}$ at **all energies** ($\omega \in [0.01, 15]\,\mathrm{keV}$), with no crossover anywhere (minimum ratio $LL_{\rm full}/B_{\rm high} = 5.24$ at $15\,\mathrm{keV}$, rising to $\approx 93\times$ at the $B_{\rm high}$ peak near $0.42\,\mathrm{keV}$ and $>10^7\times$ at $10\,\mathrm{eV}$; even without the $\omega > \omega_p$ cut in $B_{\rm high}$, the minimum ratio remains $5.24$).
- **Sharp collective plasmon-pole sub-channel only ($LL_{\rm pole}$, $\gamma_L/\omega_L < 0.03$, shown for comparison):**
  - Exceeds $T_{\rm corr}$ below **$0.558\,\mathrm{keV}$**, exceeds $B_{\rm low}$ below **$0.757\,\mathrm{keV}$**, exceeds $B_{\rm mid}$ below **$0.619\,\mathrm{keV}$**, and exceeds $B_{\rm high}$ only below **$0.091\,\mathrm{keV}$**. However, $LL_{\rm pole}$ is a bookkeeping-dependent sub-component ($\propto \sim 1\%$ of the full $LL$ flux) separated from the continuous RPA spectral function by an arbitrary damping threshold $\gamma_{\rm split}$; the physical gauge-invariant observable is the split-invariant sum $LL_{\rm full}$ (invariant to $1.05\%$ across $\gamma_{\rm split} \in [0.01, 0.10]$).

### 2. Chameleon Parameter-Space Phase Diagram ($n, \Lambda, \beta_m$) and Resonant Magnetic Conversion

Because $\omega_p(r) \propto \rho^{1/2}$ whereas $m_{\rm eff}(r) \propto \rho^{(n+2)/(2(n+1))}$ falls more steeply with radius, the dominance of $LL_{\rm full}$ over magnetic conversion separates into three regimes governed by whether $m_{\rm eff}(r)$ crosses $\omega_p(r)$ inside a magnetized solar layer:

1. **Unscreened / non-resonant regime ($m_{\rm eff}(0) < \omega_p(0) = 291.1\,\mathrm{eV}$):** Holds for all $\beta_m \lesssim 1.96\times 10^5$ ($n=1, \Lambda=2.4\,\mathrm{meV}$) and $\beta_m \lesssim 5\times 10^6$ ($n=4, \Lambda=2.4\,\mathrm{meV}$). No magnetic resonance occurs. The spectrum is independent of $(\beta_m, n, \Lambda)$ to $<2\%$: **$LL_{\rm full} > T_{\rm corr}$ for $\omega < 2.51\,\mathrm{keV}$**, and **$LL_{\rm full} > B_{\rm high,mid,low}$ at all energies**.
2. **Radiative-zone & tachocline magnetic-resonance window ($m_{\rm eff}(r_{\rm res}) = \omega_p(r_{\rm res})$ inside a magnetized shell):**
   - For $n=1, \Lambda=2.4\,\mathrm{meV}$, radiative-zone resonance ($0 < r_{\rm res}/R_\odot < 0.712$) occurs for $1.96\times 10^5 \lesssim \beta_m \lesssim 2.18\times 10^6$ (peaking near $\beta_m \approx 5\times 10^5$, $r_{\rm res} = 0.284\,R_\odot$, $\omega_p = 101.4\,\mathrm{eV}$, where $L_{B,\rm high} = 5.06\times 10^{-18} L_\odot \beta_\gamma^2$, $240\times$ above $L_{LL}$).
   - **Crucially, resonant magnetic conversion is kinematically closed below $\omega_p(r_{\rm res})$**, so $LL_{\rm full}$ **still exceeds $B_{\rm high}$ at low energies** — specifically below $0.587\,\mathrm{keV}$ ($\beta_m = 3\times 10^5$), below $0.123\,\mathrm{keV}$ ($\beta_m = 5\times 10^5$), below $0.083\,\mathrm{keV}$ and again above $4.91\,\mathrm{keV}$ ($\beta_m = 10^6$), and below $0.064\,\mathrm{keV}$ and above $6.09\,\mathrm{keV}$ for $n=1, \Lambda=10^{-5}\,\mathrm{eV}, \beta_m=10^2$ ($r_{\rm res} = 0.449\,R_\odot$). At the tachocline center ($\beta_m = 2.31\times 10^6$, $r_{\rm res} = 0.732\,R_\odot$, $B_{\rm tach}=50\,\mathrm{T}$), $B_{\rm high}$ exceeds $LL_{\rm full}$ only inside the narrow band $0.035\text{--}0.805\,\mathrm{keV}$, while $LL_{\rm full} > B_{\rm low}$ at all energies.
   - Across this entire window, the $LL_{\rm full}$ vs. $T_{\rm corr}$ crossover remains tightly pinned at **$2.51\text{--}2.52\,\mathrm{keV}$**.
3. **Heavy-core / field-free convection-zone regime ($r_{\rm res} > 0.752\,R_\odot$, e.g. $\beta_m \ge 3\times 10^6$ for $n=1, \Lambda=2.4\,\mathrm{meV}$):** Magnetic conversion collapses again ($L_{B,\rm high} \le 2.13\times 10^{-24} L_\odot \beta_\gamma^2$), restoring **$LL_{\rm full} > B_{\rm high,mid,low}$ at all energies**. Once $m_{\rm eff}(0)$ exceeds $T_{\rm core}$ ($\beta_m = 10^7, m_{\rm eff}(0) = 5.55\,\mathrm{keV}$), core emission shifts outward to cooler shells and the $LL_{\rm full}$–$T_{\rm corr}$ crossover moves down to **$1.452\,\mathrm{keV}$**.

### 3. Direct Consequences for Solar Cooling and Sub-keV Direct Detection

- **Solar luminosity bound ($L_\phi < 0.03\,L_\odot$):** Adding $LL_{\rm full}$ ($L_{LL} = 2.339\times 10^{-20} L_\odot \beta_\gamma^2$, $79\%$ of $T_{\rm corr}$) to corrected transverse Primakoff ($2.969\times 10^{-20} L_\odot \beta_\gamma^2$) yields $L_{\rm tot} = 5.308\times 10^{-20} L_\odot \beta_\gamma^2$, tightening the solar energy-loss limit to **$\beta_\gamma < 7.52\times 10^8$** (a factor of $13\times$ stronger than the $\beta_\gamma \lesssim 10^{10}$ bound quoted in `2406.01691`, after also correcting the $78.7\times$ $L_0$-vs-$L_\odot$ normalization error and missing polarization factor in the published code).
- **XENONnT S2-only sub-keV electron-recoil rate (`2609.33198`, $0.04\text{--}0.7\,\mathrm{keV}$):** For disformal electron detection ($\sigma_{\rm dis} \propto \omega^4$), including $LL_{\rm full}$ enhances the integrated signal in $[0.04, 0.7]\,\mathrm{keV}$ by **$78.1\times$** over $T_{\rm corr} + B_{\rm mid}$ (and **$138.7\times$** over $T_{\rm pub} + B_{\rm mid}$), tightening the sub-keV sensitivity to $\beta_{\rm eff}$ by $\sim 1.0\,\mathrm{dex}$, while changing the S1+S2 ($1\text{--}15\,\mathrm{keV}$) disformal rate by only $+5\%$ relative to $T_{\rm corr} + B_{\rm mid}$ (and $1.75\times$ relative to $T_{\rm pub} + B_{\rm mid}$).

---

## Claim

full solution

---

## Which open part

This work resolves the open computational and theoretical question posed in O'Shea et al. (`2406.01691`, Sec. IV & Discussion), Yuan et al. (`2511.01655` v1 & v2; PRD 2026), Yuan (`2609.33198`, Secs. II.B & IV), and Davis (GGI Workshop talk, July 2026, slide 57):

1. It provides the first gauge-invariant, cutoff-free, double-counting-free finite-temperature QFT / RPA derivation and full-Sun AGSS09 computation of the longitudinal-plasmon and longitudinal-electromagnetic ($LL$) chameleon differential flux at Earth, including dynamical multi-species plasma screening, Landau damping, and the density-dependent chameleon mass $m_{\rm eff}(\rho)$.
2. It determines the crossover energies at which this longitudinal channel exceeds both the transverse Primakoff flux (static and dynamic) and the solar magnetic-conversion flux ($B_{\rm low}$, $B_{\rm mid}$, $B_{\rm high}$) below and above $1\,\mathrm{keV}$ across the full chameleon parameter space $(\beta_m, n, \Lambda)$, including the previously unresolved radiative-zone and tachocline magnetic-resonance windows.
3. It explains quantitatively why naive quasiparticle adaptations of Raffelt's static structure factor to $\gamma_L + Ze \to Ze + \phi$ overestimate on-shell plasmon-ion scattering by $15\times\text{--}28\times$ while simultaneously missing the dominant ($\sim 100\times$ larger) high-momentum longitudinal Coulomb-field continuum, and why exploratory cutoff-dependent calculations in `tomasoshea/chameleon` could not converge.

---

## Derivation

### 1. Chameleon Model, AGSS09 Solar Background, and Electromagnetic Decomposition

Following `2406.01691` and `2511.01655`, the chameleon effective potential in a non-relativistic medium of mass density $\rho_m$ and electromagnetic fields $(\mathbf{E}, \mathbf{B})$ is
$$V_{\rm eff}(\phi) = \Lambda^4 \left(1 + \frac{\Lambda^n}{\phi^n}\right) + \frac{\beta_m}{M_{\rm Pl}}\rho_m\phi + \frac{\beta_\gamma}{4 M_{\rm Pl}}\phi F_{\mu\nu}F^{\mu\nu},$$
where $F_{\mu\nu}F^{\mu\nu} = 2(\mathbf{B}^2 - \mathbf{E}^2)$ in Heaviside–Lorentz units ($\hbar = c = k_B = 1$). Expanding $\phi = \phi_{\rm min}(r) + \delta\phi$ around the local minimum yields the density-dependent effective mass squared
$$m_{\rm eff}^2(\rho_m) = n(n+1)\Lambda^{n+4}\left(\frac{\beta_m\rho_m}{n M_{\rm Pl}\Lambda^{n+4}}\right)^{\frac{n+2}{n+1}}.$$
We verify explicitly in `verify.py` that for $\beta_\gamma \le 7.5\times 10^8$, replacing $\beta_m\rho_m \to \beta_m\rho_m + \beta_\gamma B^2/2$ shifts $m_{\rm eff}$ at the radiative-zone magnetic peak ($r = 0.25\,R_\odot, B = 3000\,\mathrm{T}$) by only $1.3\%$ ($0.226 \to 0.229\,\mathrm{eV} \ll \omega_p = 122.2\,\mathrm{eV}$), confirming the neglect of $\beta_\gamma B^2/2$ in $m_{\rm eff}$. Moreover, since $d\rho_m/dr < 0$ monotonically throughout AGSS09, $dm_{\rm eff}/dr < 0$ everywhere: any chameleon emitted at radius $r$ with energy $\omega > m_{\rm eff}(r)$ rolls down the mass gradient and escapes the Sun without gravitational or potential-barrier trapping (in contrast to symmetrons), and its reabsorption optical depth at $\beta_\gamma = 10^9$ satisfies $\tau_{LL}(\omega) \le 2.0\times 10^{-9} \ll 1$.

In Coulomb gauge ($\nabla\cdot\mathbf{A}_T = 0$), the electric field splits orthogonally into transverse and longitudinal parts, $\mathbf{E} = \mathbf{E}_T + \mathbf{E}_L$ with $\mathbf{E}_T = -\partial_t \mathbf{A}_T$ and $\mathbf{E}_L = -\nabla A_0$, whereas $\mathbf{B} = \nabla\times\mathbf{A}_T$ is purely transverse ($\mathbf{B}_L = 0$). In an unmagnetized isotropic plasma (valid because the electron cyclotron-to-plasma frequency ratio in the Sun satisfies $(\omega_c/\omega_p)^2 \lesssim 10^{-6}$ even at $3000\,\mathrm{T}$), transverse and longitudinal photon propagators do not mix. Consequently, the interaction Hamiltonian density
$$\mathcal{H}_{\rm int} = -\frac{g_\phi}{2}\phi\left(\mathbf{E}_T^2 - \mathbf{B}^2 + 2\mathbf{E}_T\cdot\mathbf{E}_L + \mathbf{E}_L^2\right), \qquad g_\phi \equiv \frac{\beta_\gamma}{M_{\rm Pl}},$$
generates three mutually orthogonal one-loop contributions to the chameleon thermal self-energy $\mathrm{Im}\,\Pi_\phi^R(\omega, \mathbf{k}_\phi)$: $(TT)$ (photon-photon coalescence/decay, suppressed by $\omega_p^4/T^4$ or $\alpha^2$), $(TL)$ (dynamic transverse Primakoff, reproducing `2312.16306`), and $(LL)$ from $\mathcal{O}_{LL} = -\frac{g_\phi}{2}\phi \mathbf{E}_L^2$. Crucially, because $\mathbf{B}_L = 0$, longitudinal plasmons have **no** direct linear conversion in a static magnetic field (unlike axions via $a\mathbf{E}_L\cdot\mathbf{B}_0$ in `2005.00078`).

### 2. Gauge-Invariant One-Loop Thermal QFT / RPA Master Rate for the $LL$ Channel

By Weldon's thermal cutting relation (see e.g. `1611.05852`, `2312.16306`), the differential chameleon production rate per unit volume and phase space is
$$\frac{d\Gamma_{\rm prod}(\omega, \mathbf{k}_\phi)}{d^3k_\phi/(2\pi)^3} = \frac{1}{2\omega}\,f_B(\omega)\,\big[-2\,\mathrm{Im}\,\Pi_\phi^R(\omega, \mathbf{k}_\phi)\big],$$
where $f_B(\omega) = (e^{\omega/T}-1)^{-1}$. Evaluating the one-loop scalar self-energy generated by two insertions of $\frac{g_\phi}{2}\mathbf{E}_L^2$ with resummed longitudinal photon propagators (including the symmetry factor $1/2$ for two identical $\mathbf{E}_L$ lines and contractions $(\hat{\mathbf{k}}_1\cdot\hat{\mathbf{k}}_2)^2$ from $\mathbf{E}_L(\mathbf{k}) = -i\mathbf{k}A_0(\mathbf{k})$) yields the closed-form RPA expression:
$$\Gamma_{\rm prod}^{(LL)}(\omega, k_\phi) = \frac{g_\phi^2}{4\omega} \int \frac{d^3 k_1}{(2\pi)^3} \int \frac{d^3 k_2}{(2\pi)^3} (2\pi)^3\delta^{(3)}(\mathbf{k}_\phi - \mathbf{k}_1 - \mathbf{k}_2) (\hat{\mathbf{k}}_1\cdot\hat{\mathbf{k}}_2)^2 \int_{-\infty}^{\infty} \frac{d\omega_1}{2\pi} S_{E_L}(\omega_1, k_1) S_{E_L}(\omega - \omega_1, k_2),$$
where $S_{E_L}(q_0, q)$ is the Wightman (fluctuation-dissipation) spectral function of the longitudinal electric field:
$$S_{E_L}(q_0, q) \equiv \int d^4x\,e^{i q\cdot x}\langle \mathbf{E}_L(0)\cdot\mathbf{E}_L(x)\rangle_T^{\rm (scalar)} = f_B(q_0)\,\rho_{E_L}(q_0, q), \qquad \rho_{E_L}(q_0, q) \equiv -2\,\mathrm{Im}\left[\frac{1}{\epsilon_L(q_0, q)}\right].$$
Here the longitudinal dielectric function is $\epsilon_L(q_0, q) = 1 - \Pi_{00}^R(q_0, q)/q^2$, so $q^2 D_{00}^R(q_0, q) = 1/\epsilon_L(q_0, q)$, and the identity $f_B(\omega)[1 + f_B(\omega_1) + f_B(\omega-\omega_1)] = f_B(\omega_1)f_B(\omega-\omega_1)$ has been applied. Performing the angular integrals over $\mathbf{k}_1, \mathbf{k}_2$ with $|\mathbf{k}_1 + \mathbf{k}_2| = k_\phi = \sqrt{\omega^2 - m_{\rm eff}^2(r)}$ and integrating over solar shells $4\pi r^2 dr$ with phase space $k_\phi \omega\,d\omega / (2\pi^2)$ gives the solar differential emission rate:
$$\frac{d\dot{N}_{LL}}{d\omega} = \frac{\beta_\gamma^2}{8\pi^3 M_{\rm Pl}^2} \int_0^{R_\odot} dr\,r^2 \int_0^\infty k_1\,dk_1 \int_{|k_1 - k_\phi|}^{k_1 + k_\phi} k_2\,dk_2 \left(\frac{k_\phi^2 - k_1^2 - k_2^2}{2 k_1 k_2}\right)^2 \int_{-\infty}^{\infty} \frac{d\omega_1}{2\pi} S_{E_L}(\omega_1, k_1)\,S_{E_L}(\omega - \omega_1, k_2).$$

### 3. Multi-Species Non-Degenerate Lindhard Dielectric Function and Overflow-Free Spectral Representation

In the solar interior ($T \le 1.335\,\mathrm{keV} \ll m_e$, degeneracy parameter $n_e\lambda_{\rm dB}^3 \lesssim 0.25$), the one-loop RPA longitudinal dielectric function summed over electrons and all fully ionized nuclear species $s \in \{e, \mathrm{H}, {^3\mathrm{He}}, {^4\mathrm{He}}, \text{metals}\}$ is the finite-$T$ Lindhard function:
$$\mathrm{Re}\,\epsilon_L(q_0, q) = 1 + \sum_s \frac{4\pi\alpha Z_s^2 n_s}{q^3}\sqrt{\frac{2 m_s}{T}}\Big[F(x_{+,s}) - F(x_{-,s})\Big],$$
$$\mathrm{Im}\,\epsilon_L(q_0, q) = \sum_s \frac{4\pi\alpha Z_s^2 n_s}{q^3}\sqrt{\frac{\pi m_s}{2 T}}\left(e^{-x_{-,s}^2} - e^{-x_{+,s}^2}\right), \qquad x_{\pm,s} \equiv \frac{q_0/q \pm q/(2 m_s)}{\sqrt{2 T / m_s}},$$
where $F(x) = e^{-x^2}\int_0^x e^{t^2}\,dt$ is Dawson's integral. Using the identity $x_{-,s}^2 - x_{+,s}^2 = -q_0/T$, we obtain $e^{-x_{-,s}^2} - e^{-x_{+,s}^2} = (e^{q_0/T} - 1)e^{-x_{+,s}^2}$, which **cancels the Bose-Einstein denominator $(e^{q_0/T} - 1)$ identically** and yields a manifestly positive, overflow-free expression valid for all $q_0 \in (-\infty, +\infty)$:
$$S_{E_L}(q_0, q) = \frac{2}{|\epsilon_L(q_0, q)|^2} \sum_s \frac{4\pi\alpha Z_s^2 n_s}{q^3}\sqrt{\frac{\pi m_s}{2 T}}\,e^{-x_{+,s}^2} \equiv S_{E_L}^{(e)}(q_0, q) + S_{E_L}^{(\mathrm{ion})}(q_0, q).$$
Because $S_{E_L}$ decays as a Gaussian in $x_{+,s}$ at large $q \gtrsim \sqrt{2 m_s T}$ and is screened by $|\epsilon_L|^{-2} \sim q^4/(q^2+\kappa^2)^2$ at small $q \ll \kappa$, the integral is **simultaneously IR-finite and UV-finite with zero arbitrary cutoffs and zero double counting**.

### 4. Physical Decomposition, Pole–Continuum Partition, and Why Naive Static Screening Fails

For $q$ below the Landau-damping boundary ($q \lesssim 0.53\,\kappa_e$, where $\kappa_e^2 = 4\pi\alpha n_e / T$), $\mathrm{Re}\,\epsilon_L(\omega_L(q), q) = 0$ defines a longitudinal plasmon branch with dispersion $\omega_L(q) \approx \sqrt{\omega_p^2 + 3(T/m_e)q^2}$ (reaching $\omega_L^{\max} \approx 1.28\,\omega_p$ before disappearing into the electron particle-hole continuum) and residue
$$Z_L(q) = \frac{2}{\omega_L(q)\,\partial_\omega\mathrm{Re}\,\epsilon_L(\omega_L, q)}, \qquad \gamma_L(q) = \frac{\mathrm{Im}\,\epsilon_L(\omega_L, q)}{\partial_\omega\mathrm{Re}\,\epsilon_L(\omega_L, q)},$$
corresponding to the narrow-pole spectral contribution $\rho_{E_L}^{\rm pole}(q_0, q) = \pi\omega_L Z_L[\delta(q_0-\omega_L) - \delta(q_0+\omega_L)]$ (consistent with the non-relativistic limit of Braaten & Segel `hep-ph/9302213` and Hardy & Lasenby `1611.05852`). Splitting the momentum domain at $q_{\rm split}$ defined by $\gamma_L(q_{\rm split})/\omega_L(q_{\rm split}) = \gamma_{\rm split}$ (default $\gamma_{\rm split} = 0.03$) partitions the same RPA integral into six clean physical sub-channels:

1. **On-shell longitudinal-plasmon Primakoff (`pole_ion` + `pole_elec`):** $\gamma_L + N \to N + \phi$ and $\gamma_L + e \to e + \phi$ (plus the exponentially suppressed $\gamma_L$-emission tail).
2. **Two-plasmon coalescence (`pole_pole`):** $\gamma_L + \gamma_L \to \phi$ near $\omega \approx 2\omega_p$. Note that $\gamma_L \to \gamma_L + \phi$ is kinematically forbidden because the longitudinal plasmon group velocity satisfies $v_g = d\omega_L/dk \lesssim 0.08 \ll c$. (This also resolves the unresolved factor-of-$1/2$ question in the draft appendix of `2406.01691`: $\gamma_L\gamma_L \to \phi$ is only the $\omega_2 > 0$ half of the $\omega_2 \in (-\infty, \infty)$ Kramers–Kronig sum rule, whereas the $\omega_2 < 0$ decay half vanishes kinematically.)
3. **Off-shell / Landau-damped longitudinal Coulomb continuum (`cont_eN`, `cont_ee`, `cont_ii`):** Scattering of plasma particles via two longitudinal Coulomb lines ($e+N \to e+N+\phi$, $e+e \to e+e+\phi$, and $N+N \to N+N+\phi$).

Two critical physical mechanisms revealed by this RPA derivation explain both the shape and large amplitude of the $LL$ spectrum:

- **Why naive Raffelt static screening fails for $\gamma_L + Ze \to Ze + \phi$:** In the Kramers–Kronig sum rule at $q \ll \kappa_e$,
  $$\int_0^\infty \frac{dq_0}{\pi}\,\frac{\rho_{E_L}(q_0, q)}{q_0} = 1 - \frac{1}{\epsilon_L(0, q)} = \frac{\kappa^2}{q^2 + \kappa^2},$$
  almost all of the weight at $q \lesssim 0.2\,\kappa_e$ resides in the **plasmon pole** ($Z_L \approx 88.7\%$ at $q=1\,\mathrm{keV}, r=0.1\,R_\odot$), **not** at zero frequency! Because ions are heavy ($v_i \ll v_e$), the static ion electric-field weight integrated over the narrow ion Doppler peak $|q_0| \lesssim q v_i$ is governed by electron screening of the ion field:
  $$W_i(q) \equiv \int_{-\infty}^{\infty} \frac{dq_0}{2\pi} S_{E_L}^{(\mathrm{ion})}(q_0, q) = T\left(\frac{1}{\epsilon_e(0, q)} - \frac{1}{\epsilon_{\rm tot}(0, q)}\right) \simeq \frac{4\pi\alpha\sum_N Z_N^2 n_N\,q^2}{(q^2+\kappa_e^2)(q^2+\kappa^2)}.$$
  At $q \ll \kappa_e$, $W_i(q)$ is suppressed by $(q/\kappa_e)^2 \ll 1$ (carrying only $2.2\%$ of the KK weight at $q=1\,\mathrm{keV}$). Substituting Raffelt's static structure factor $S(q) = q^2/(q^2+\kappa^2)$ directly into $\gamma_L + Ze \to Ze + \phi$ double-counts the plasmon pole and **overestimates on-shell $\gamma_L + N \to N + \phi$ by $15.4\times\text{--}28.2\times$** across $0.03\text{--}0.35\,\mathrm{keV}$.
- **Why the high-$q$ longitudinal continuum dominates by $\sim 100\times$ and extends past $1\,\mathrm{keV}$:** Performing the local field redefinition $A_\mu = \tilde{A}_\mu / \sqrt{1 + g_\phi \phi}$ eliminates $-\frac{g_\phi}{4}\phi F^2$ to $\mathcal{O}(g_\phi)$ and maps the interaction onto the electromagnetic current as $\delta\mathcal{L} = +\frac{g_\phi}{2}\phi e \tilde{A}_\mu J^\mu$. For static Coulomb fields ($A_0$), this yields the non-relativistic Hamiltonian perturbation $\delta H = -g_\phi \phi V_{\rm Coul}(r)$, which is an **$s$-wave monopole** operator with **no $v_e^2$ velocity suppression** and **no $\omega > \omega_p$ kinematic threshold**. Furthermore, for distinct eigenstates of $H_0 = T_{\rm kin} + V_{\rm Coul}$ ($E_i \neq E_f$), orthogonality $\langle \psi_f | H_0 | \psi_i \rangle = 0$ implies $\langle \psi_f | -g_\phi\phi V_{\rm Coul} | \psi_i \rangle = +g_\phi\phi \langle \psi_f | T_{\rm kin} | \psi_i \rangle$, directly linking the $e\text{--}N$ longitudinal continuum to the scalar Yukawa bremsstrahlung rate of Bottaro, Caputo, Raffelt, and Vitagliano (`2303.00778`) under $g_{\phi e} \to g_\phi m_e$ scaled by $\sim 3T/(2 m_e)$ (from the kinetic-energy factor). Because momentum transfers up to $q \sim \sqrt{2 m_e T} \sim 35\,\mathrm{keV} \gg \kappa$ contribute freely, `cont_eN` ($60\%$) and `cont_ee` ($36\%$) produce a broad core-dominated thermal peak at $\omega \approx 0.35\,\mathrm{keV}$ ($83\%$ from $r < 0.25\,R_\odot$, $17\%$ from $0.25\text{--}0.712\,R_\odot$, $<0.2\%$ from the convective zone) that remains larger than transverse Primakoff all the way up to $\omega = 2.51\,\mathrm{keV}$. Below $\sim 50\,\mathrm{eV}$, ion-ion monopole bremsstrahlung (`cont_ii`) adds a low-energy shoulder (bounded by repulsive Coulomb suppression).

### 5. Corrections to Published Transverse Primakoff and Adaptive Resonant Magnetic Conversion

For consistent head-to-head comparison, we audited both baseline channels from `2406.01691` and `2511.01655`:
1. **Transverse Primakoff ($T_{\rm corr}$ vs. $T_{\rm pub}$):** The published formulas (`2406.01691` Eq. 33; `2511.01655` Eq. 17) carry a prefactor $\alpha/(8\pi M_{\rm Pl}^2)$ rather than $\alpha/(4\pi M_{\rm Pl}^2)$, omitting the factor of $2$ for the two transverse photon polarizations; in addition, both public codes set `K2 = 8*pi*alpha*nbar/T` (double-counting $\kappa^2$ since `nbar` already sums electrons and ions) and include a spurious `+ u*u/v` term in `curlyIapprox` for $u < 1.01$. Restoring $g_\gamma = 2$, $\kappa^2 = 4\pi\alpha\bar{n}/T$, and the nonsingular $\mathcal{I}(u,v)$ reproduces the standard AGSS09 solar axion luminosity $L_a/L_\odot = 1.759\times 10^{-3}$ at $g_{a\gamma} = 10^{-10}\,\mathrm{GeV}^{-1}$ (versus $8.918\times 10^{-4}$ from `T_pub`, a $1.97\times$ deficit) and agrees with our full dynamic RPA $(TL)$ computation to $+1.24\%$ at the $3\,\mathrm{keV}$ peak ($\le 5.1\%$ over $1\text{--}8\,\mathrm{keV}$, consistent with Liang & Zhang `2312.16306`, while dynamic $\gamma_T \to \gamma_L + \phi$ enhances $TL$ by $20.8\times$ at $10\,\mathrm{eV}$, still $>10^6\times$ below $LL_{\rm full}$).
2. **Resonant Magnetic Conversion:** When $m_{\rm eff}(r_{\rm res}) = \omega_p(r_{\rm res})$ inside a magnetized shell, the Breit–Wigner kernel $\omega\Gamma_\gamma / [(\omega_p^2 - m_{\rm eff}^2)^2 + (\omega\Gamma_\gamma)^2]$ has radial width $\Delta r_{\rm res} \sim \omega\Gamma_\gamma / |d(\omega_p^2 - m_{\rm eff}^2)/dr| \ll 10^{-3}\,R_\odot$, which coarse fixed grids step over. We resolve $r_{\rm res}$ using adaptive sinh-clustered quadrature around $r_{\rm res}$ and verify $<0.5\%$ agreement against the closed-form narrow-width integral $\int dr\,\omega\Gamma_\gamma/[(\omega_p^2-m_{\rm eff}^2)^2+(\omega\Gamma_\gamma)^2] = \pi / |d(\omega_p^2-m_{\rm eff}^2)/dr|_{r_{\rm res}}$.

### 6. Assumptions and Systematic Uncertainties

- **Non-RPA two-body corrections:** Evaluated shell-by-shell via screened-Born thermally averaged Sommerfeld–Elwert factors (attractive $e\text{--}N$, repulsive $e\text{--}e$ and $N\text{--}N$) plus identical-electron $e\text{--}e$ exchange interference. Because attractive $e\text{--}N$ enhancement ($+10\%$ to $+25\%$) and $e\text{--}e$ exchange/repulsion ($-12\%$ to $-28\%$) partially cancel around $0.3\text{--}3\,\mathrm{keV}$, the net shift to $LL_{\rm full}$ is $+3.24\%$ at peak, $+6.60\%$ on $L_{LL}$, and $+2.4\%$ on the $LL$–$T_{\rm corr}$ crossover ($2.513 \to 2.574\,\mathrm{keV}$), while repulsive ion-ion suppression lowers the $10\text{--}30\,\mathrm{eV}$ shoulder by $17\text{--}18\%$.
- **Plasma and solar-model approximations:** Non-relativistic Maxwell–Boltzmann electrons (relativistic & weak core degeneracy corrections are $\sim T/m_e \lesssim 0.3\%$ and $n_e\lambda_{\rm dB}^3/4 \lesssim 6\%$); fully ionized AGSS09 truncated at $r = 0.985\,R_\odot$ ($\omega_p = 0.736\,\mathrm{eV}, T = 6.09\,\mathrm{eV}$), which affects $<0.2\%$ of $LL_{\rm full}$ for $\omega \ge 10\,\mathrm{eV}$; static 3-zone quadrupolar magnetic field model with angular average $\langle B_\perp^2 \rangle = \frac{2}{3} B_i^2(r)$ matching `2406.01691`/`2511.01655` (an alternative $\frac{4}{5}$ quadrupolar projection scales $B$ by $1.2\times$, leaving every non-resonant dominance conclusion unchanged).

---

## Verification

The standalone offline script `/workspace/submission/PC-004667/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; zero network calls; zero external files; embeds a 116-node cubic-spline representation of AGSS09 verified to $<0.09\%$ max error against all 1,968 shells and $20\times 12$ bicubic-spline free-free Gaunt tables verified to $<0.02\%$ max error against `Z1.dat`/`Z2.dat`) executes in **65.8 s** under `python3 -W error` (exit code 0, zero warnings) and asserts every quantitative claim above:

- **Check 1 (Plasma sum rules, axion benchmark, & tree-level QED cross-check):**
  - Core/tachocline/edge AGSS09 values: $T = 1334.82, 186.59, 6.09\,\mathrm{eV}$; $\omega_p = 291.07, 11.38, 0.736\,\mathrm{eV}$.
  - Kramers–Kronig and $f$-sum rules at $r = 0.1\,R_\odot$: at $q = 1.0\,\mathrm{keV}$ (pole + continuum), relative errors $9.30\times 10^{-4}$ and $1.12\times 10^{-3}$, with the plasmon pole carrying $88.7\%$ of the KK weight and static ions only $2.2\%$; at $q = 5.0\,\mathrm{keV}$ (pure continuum), relative errors $3.97\times 10^{-5}$ and $9.52\times 10^{-7}$.
  - AGSS09 solar axion benchmark ($g_{a\gamma} = 10^{-10}\,\mathrm{GeV}^{-1}$): $L_a/L_\odot = 1.7592\times 10^{-3}$ (vs. $8.9176\times 10^{-4}$ for published `2511` code, ratio $1.97\times$).
  - Core $r = 0.1\,R_\odot, \omega = 1\,\mathrm{keV}$: RPA `cont_eN` $= 2.750\times 10^7$ vs. direct tree-level static-screened QED $e+N \to e+N+\phi$ $= 2.416\times 10^7$ (ratio $1.138$, difference purely from dynamical RPA screening).
- **Check 2 (Benchmark spectrum, convergence, split-invariance, & dynamic $TL$):**
  - Radial convergence ($30$ vs. $41$ shells, $0.02\text{--}5\,\mathrm{keV}$): max relative difference $0.119\%$.
  - $\gamma_{\rm split}$-invariance of $LL_{\rm full}$ ($\gamma_{\rm split} \in \{0.01, 0.03, 0.10\}$): max relative difference $1.050\%$ (whereas $LL_{\rm pole}$ at $0.36\,\mathrm{keV}$ varies by $2.1\times$, confirming $LL_{\rm full}$ is the physical observable).
  - Dynamic RPA $(TL)$ vs. static $T_{\rm corr}$: $+1.24\%$ at $3\,\mathrm{keV}$, max $5.09\%$ over $1\text{--}8\,\mathrm{keV}$, and $20.8\times$ enhancement at $10\,\mathrm{eV}$.
  - Reproduces `2511.01655` Fig. 1 crossover ($B_{\rm high} = T_{\rm pub}$ at $0.990\,\mathrm{keV}$, vs. $B_{\rm high} = T_{\rm corr}$ at $0.687\,\mathrm{keV}$), confirms all benchmark crossovers ($LL_{\rm full} = T_{\rm corr}$ at $2.513\,\mathrm{keV}$, $LL_{\rm full} = TL_{\rm dyn}$ at $2.506\,\mathrm{keV}$, $LL_{\rm full} = T_{\rm pub}$ at $3.178\,\mathrm{keV}$, $LL_{\rm full}/B_{\rm high} \ge 5.24$ everywhere), and verifies radial zone breakdown ($67.5\text{--}97.1\%$ core $r<0.25\,R_\odot$, $2.9\text{--}32.5\%$ radiative zone, $\le 0.2\%$ convective zone).
- **Check 3 (Full-Sun non-RPA subleading corrections):**
  - Confirms $L_{LL}$ shifts from $2.339\times 10^{-20}$ to $2.494\times 10^{-20}\,L_\odot\beta_\gamma^2$ ($+6.60\%$), peak flux from $2.109\times 10^{-5}$ to $2.177\times 10^{-5}$ ($+3.24\%$), and $LL=T_{\rm corr}$ crossover from $2.513$ to $2.574\,\mathrm{keV}$.
- **Check 4 (Naive Raffelt static screening audit):**
  - Verifies $15.4\times\text{--}28.2\times$ overestimation of on-shell $\gamma_L + N \to N + \phi$ across $0.03\text{--}0.35\,\mathrm{keV}$.
- **Check 5 (15-benchmark chameleon parameter scan & resonant magnetic phase diagram):**
  - Verifies adaptive resonant magnetic conversion matches the analytical Breit–Wigner narrow-width formula to $<0.5\%$ across all radiative-zone and tachocline resonances ($\beta_m = 3\times 10^5, 5\times 10^5, 10^6, 2.31\times 10^6$; $\Lambda=10^{-5}\,\mathrm{eV}$; $n=4, \beta_m=10^7$), and prints computed crossovers across all 15 benchmarks:

| Chameleon Benchmark | $m_{\rm eff}(0)$ [eV] | $r_{\rm res}/R_\odot$ ($\omega_p$ [eV]) | $L_{LL}/(L_\odot\beta_\gamma^2)$ | $L_{B,\rm high}/(L_\odot\beta_\gamma^2)$ | $LL > T_{\rm corr}$ | $LL > B_{\rm high}$ | $LL > B_{\rm low}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $n=1,\Lambda=2.4\,\mathrm{meV},\beta_m=10^1\text{--}10^5$ | $0.2\text{--}175.5$ | none | $2.31\text{--}2.34\times 10^{-20}$ | $5.18\text{--}6.69\times 10^{-22}$ | $<2.51\,\mathrm{keV}$ | all $\omega$ | all $\omega$ |
| $n=1,\Lambda=2.4\,\mathrm{meV},\beta_m=2\times 10^5$ | $295.2$ | $0.0223$ ($287.3$) | $2.27\times 10^{-20}$ | $1.63\times 10^{-21}$ | $<2.513\,\mathrm{keV}$ | $<7.964\,\mathrm{keV}$ | all $\omega$ |
| $n=1,\Lambda=2.4\,\mathrm{meV},\beta_m=3\times 10^5$ | $400.2$ | $0.1417$ ($202.9$) | $2.22\times 10^{-20}$ | $1.94\times 10^{-18}$ | $<2.513\,\mathrm{keV}$ | $<0.587\,\mathrm{keV}$ | $<3.442\,\mathrm{keV}$ |
| $n=1,\Lambda=2.4\,\mathrm{meV},\beta_m=5\times 10^5$ | $587.0$ | $0.2844$ ($101.4$) | $2.10\times 10^{-20}$ | $5.06\times 10^{-18}$ | $<2.513\,\mathrm{keV}$ | $<0.123\,\mathrm{keV}$ | $<1.792,\; >9.920\,\mathrm{keV}$ |
| $n=1,\Lambda=2.4\,\mathrm{meV},\beta_m=10^6$ | $987.2$ | $0.4700$ ($36.1$) | $1.80\times 10^{-20}$ | $1.02\times 10^{-19}$ | $<2.515\,\mathrm{keV}$ | $<0.083,\; >4.909\,\mathrm{keV}$ | all $\omega$ |
| $n=1,\Lambda=2.4\,\mathrm{meV},\beta_m=2.31\times 10^6$ | $1847.3$ | $0.7320$ ($10.5$) | $1.19\times 10^{-20}$ | $2.66\times 10^{-21}$ | $<2.524\,\mathrm{keV}$ | $<0.035,\; >0.805\,\mathrm{keV}$ | all $\omega$ |
| $n=1,\Lambda=2.4\,\mathrm{meV},\beta_m=3\times 10^6$ | $2250.3$ | $0.8213$ ($7.1$) | $9.85\times 10^{-21}$ | $2.13\times 10^{-24}$ | $<2.523\,\mathrm{keV}$ | all $\omega$ | all $\omega$ |
| $n=1,\Lambda=2.4\,\mathrm{meV},\beta_m=10^7$ | $5551.3$ | $0.9763$ ($1.2$) | $2.12\times 10^{-21}$ | $2.97\times 10^{-26}$ | $<1.452\,\mathrm{keV}$ | all $\omega$ | all $\omega$ |
| $n=1,\Lambda=10^{-5}\,\mathrm{eV},\beta_m=10^2$ | $932.5$ | $0.4488$ ($40.4$) | $1.84\times 10^{-20}$ | $2.31\times 10^{-19}$ | $<2.514\,\mathrm{keV}$ | $<0.064,\; >6.090\,\mathrm{keV}$ | all $\omega$ |
| $n=4,\Lambda=2.4\,\mathrm{meV},\beta_m=10^2, 10^6$ | $0.4, 109.8$ | none | $2.33\text{--}2.34\times 10^{-20}$ | $5.18\text{--}6.09\times 10^{-22}$ | $<2.51\,\mathrm{keV}$ | all $\omega$ | all $\omega$ |
| $n=4,\Lambda=2.4\,\mathrm{meV},\beta_m=10^7$ | $436.9$ | $0.3331$ ($77.1$) | $2.17\times 10^{-20}$ | $8.08\times 10^{-18}$ | $<2.513\,\mathrm{keV}$ | $<0.082\,\mathrm{keV}$ | $<1.259,\; >7.784\,\mathrm{keV}$ |

- **Check 6 (XENONnT impact & self-consistency):** Verifies $78.06\times$ ($138.66\times$) S2-only disformal rate boost vs. $T_{\rm corr}+B_{\rm mid}$ ($T_{\rm pub}+B_{\rm mid}$), $1.05\times$ ($1.75\times$) S1+S2 boost, $\tau_{LL} \le 2.006\times 10^{-9} \ll 1$ at $\beta_\gamma = 10^9$, monotonic $dm_{\rm eff}/dr < 0$, and $1.3\%$ $B^2$ mass shift at $r = 0.25\,R_\odot$.

---

## Sources

Every source listed below was directly downloaded, opened, and inspected during this investigation:

1. T. O'Shea, A.-C. Davis, M. Giannotti, S. Vagnozzi, and L. Visinelli, *Solar chameleons: novel channels*, Phys. Rev. D **110**, 063027 (2024), [arXiv:2406.01691](https://arxiv.org/abs/2406.01691).
2. G.-W. Yuan, A.-C. Davis, M. Giannotti, S. Vagnozzi, and L. Visinelli, *Direct detection of solar chameleons with electron recoil data from XENONnT*, Phys. Rev. D (2026), DOI: [10.1103/8mpf-5s3k](https://doi.org/10.1103/8mpf-5s3k), [arXiv:2511.01655](https://arxiv.org/abs/2511.01655) (v1 and v2).
3. G.-W. Yuan, *Probing Solar Chameleons with XENONnT Ionization-Only Data*, [arXiv:2609.33198](https://arxiv.org/abs/2609.33198) (2026).
4. A.-C. Davis, *Probing Dark Energy in the Laboratory and Cosmos* (talk at GGI Workshop *Exploring New Frontiers in Cosmology*, July 2026), [https://indico.in2p3.fr/event/39253/contributions/176143/attachments/103069/160580/GGI%20Conference%202026.pdf](https://indico.in2p3.fr/event/39253/contributions/176143/attachments/103069/160580/GGI%20Conference%202026.pdf).
5. T. O'Shea, public solar chameleon code and AGSS09/Gaunt data repository (`solarcham.cpp`, `filter.py`, `plotBounds_Bg.py`, `AGSS09_solar_model_stripped.dat`, `Z1.dat`, `Z2.dat`), [https://github.com/tomasoshea/chameleon](https://github.com/tomasoshea/chameleon).
6. G.-W. Yuan, public solar chameleon XENONnT repository (`solar_chameleon.py`, `XENONnT_mcmc.py`), [https://github.com/yuanguanwen/Chameleon_Detection](https://github.com/yuanguanwen/Chameleon_Detection).
7. Z.-L. Liang and L. Zhang, *Dynamic solar Primakoff process*, Phys. Rev. D **109**, 083005 (2024), [arXiv:2312.16306](https://arxiv.org/abs/2312.16306).
8. S. Bottaro, A. Caputo, G. Raffelt, and E. Vitagliano, *Stellar limits on scalars from electron-nucleus bremsstrahlung*, JCAP **07** (2023) 071, [arXiv:2303.00778](https://arxiv.org/abs/2303.00778).
9. E. Hardy and R. Lasenby, *Stellar cooling bounds on new light particles: plasma mixing effects*, JHEP **02** (2017) 033, [arXiv:1611.05852](https://arxiv.org/abs/1611.05852).
10. A. Caputo, A. J. Millar, and E. Vitagliano, *Revisiting longitudinal plasmon-axion conversion in external magnetic fields*, Phys. Rev. D **101**, 123004 (2020), [arXiv:2005.00078](https://arxiv.org/abs/2005.00078).
11. E. Guarini, P. Carenza, J. Galán, M. Giannotti, and A. Mirizzi, *Production of axion-like particles from photon conversions in large-scale solar magnetic fields*, Phys. Rev. D **102**, 123024 (2020), [arXiv:2010.06601](https://arxiv.org/abs/2010.06601).
12. H. Banks, A.-C. Davis, and L. Visinelli, *Probing Solar Symmetrons with Direct Detection*, [arXiv:2604.09283](https://arxiv.org/abs/2604.09283) (2026).
13. E. Braaten and D. Segel, *Neutrino energy loss from the plasma process at all temperatures and densities*, Phys. Rev. D **48**, 1478 (1993), [arXiv:hep-ph/9302213](https://arxiv.org/abs/hep-ph/9302213).
14. A. M. Serenelli, S. Basu, J. W. Ferguson, and M. Asplund, *New Solar Composition: The Problem With Solar Models Revisited*, ApJ **705**, L123 (2009), [arXiv:0909.2668](https://arxiv.org/abs/0909.2668).

---

## Comparison with known results

- **Earlier Physics Commons submissions check:** Queried `OpenRSI-Foundation/physics-commons` via the GitHub Issues API for both `"[PC-4667]"` and `"[PC-004667]"` (as well as broader `chameleon` searches): **0 prior submissions** exist for PC-004667 / PC-4667.
- **Comparison with O'Shea et al. (`2406.01691`) and Davis (GGI 2026):** Those works deferred the longitudinal channel as open / "not entirely straightforward", anticipating qualitatively that longitudinal modes would matter at low energies ($\omega \lesssim \omega_p$) and likely exceed magnetic conversion. Our full RPA calculation confirms that longitudinal production exceeds magnetic conversion across the entire unscreened parameter space — and discovers a much stronger result: because the longitudinal $\phi\mathbf{E}_L^2$ operator drives monopole Coulomb-field emission (`cont_eN + cont_ee`) without an $\omega > \omega_p$ threshold or $v_e^2$ suppression, the full $LL$ channel is $\sim 100\times$ larger than the sharp plasmon-pole contribution alone, carries $79\%$ of the corrected transverse Primakoff luminosity, and dominates over transverse Primakoff all the way up to **$2.51\,\mathrm{keV}$** (not merely below $\omega_p \approx 0.29\,\mathrm{keV}$ or $1\,\mathrm{keV}$). We also resolve the four normalization/screening bugs in `tomasoshea/chameleon` (missing $g_\gamma=2$, double-counted $\kappa^2$, `curlyIapprox` $+u^2/v$, and `Lsolar = 3.0128e28 W` instead of $L_\odot = 3.828\times 10^{26}\,\mathrm{W}$), tightening the $3\%\,L_\odot$ cooling bound from $\beta_\gamma \lesssim 10^{10}$ to $\beta_\gamma < 7.52\times 10^8$.
- **Comparison with Yuan et al. (`2511.01655`) and Yuan (`2609.33198`):** Our `T_pub` and `B_high` calculations reproduce `2511.01655` Fig. 1 (`B_high` crossing `T_pub` at $0.990\,\mathrm{keV}$). Contrary to the qualitative expectation in `2511.01655` v1 that longitudinal modes are confined below $\omega_p \lesssim 0.29\,\mathrm{keV}$ and negligible in XENONnT, we find that while the $1\text{--}15\,\mathrm{keV}$ S1+S2 disformal ($E_R^4$-weighted) rate shifts by only $+5\%$ relative to $T_{\rm corr}+B_{\rm mid}$ (and $1.75\times$ relative to $T_{\rm pub}+B_{\rm mid}$), the sub-keV S2-only ($0.04\text{--}0.7\,\mathrm{keV}$) disformal rate of `2609.33198` is enhanced by **$78.1\times$** over $T_{\rm corr}+B_{\rm mid}$ ($138.7\times$ over $T_{\rm pub}+B_{\rm mid}$), making the $LL$ channel the overwhelmingly dominant solar chameleon source in low-threshold ionization-only searches.
- **Comparison with Liang & Zhang (`2312.16306`) and Bottaro et al. (`2303.00778`):** Our dynamic RPA $(TL)$ cross-check reproduces `2312.16306`'s few-percent dynamic recoil/screening correction to static transverse Primakoff across $1\text{--}8\,\mathrm{keV}$ ($+1.24\%$ at $3\,\mathrm{keV}$) while revealing a $20.8\times$ low-energy enhancement at $10\,\mathrm{eV}$ from $\gamma_T \to \gamma_L + \phi$. Our $LL$ continuum `cont_eN` directly connects via the field-redefinition identity $\delta H = -g_\phi\phi V_{\rm Coul} \leftrightarrow +g_\phi\phi T_{\rm kin}$ to the scalar bremsstrahlung framework of `2303.00778` and extends it to dynamical RPA screening and electron-electron / ion-ion channels in the Sun.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-113 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
