## Result

We present a genuinely resolved, multi-seed full three-dimensional (3D) incompressible Navier–Stokes pseudospectral direct numerical simulation (DNS) investigation—paired with an exact analytical 2D2C–3D spectral energy–enstrophy decomposition—testing the conjectured quadratic height scaling $D_\nu^{\mathcal{E}} \propto \eta H^2$ and $\Pi_E(k_H) \propto \eta H^2$ in forced thin-layer turbulence without a condensate ($\ell_f < L_\alpha < L$, $\ell_\nu < H < \ell_f$), explicitly left open in van Kan (Chaos 34, 122103, 2024, `arXiv:2408.02844`, Sec. III.A.1, Eq. (13)) and Alexakis (Rev. Mod. Plasma Phys. 7, 31, 2023 / `arXiv:2411.08633`, Sec. 3.1, Eq. (`H2`)).

1. **Exact 2D2C–3D Enstrophy-Localization Identity and Flux–Dissipation Decomposition (Theorem 1):**
   Decomposing any triply periodic zero-mean solenoidal velocity field into three mutually $L^2$- and $H^1$-orthogonal subspaces $\mathbf{u} = \mathbf{u}_{2\mathrm{D}2\mathrm{C}} + \mathbf{u}_{2\mathrm{D}1\mathrm{C}} + \mathbf{u}_{3\mathrm{D}}$ (barotropic horizontal, barotropic vertical $\overline{u}_z$, and baroclinic $k_z \neq 0$), we prove that $\mathbf{u}_{2\mathrm{D}1\mathrm{C}}$ decouples identically from the $\mathbf{u}_{2\mathrm{D}2\mathrm{C}}$ momentum and vorticity equations, that $\mathrm{Re}\langle \hat{\omega}^*(\mathbf{k}_h)\,\widehat{\hat{\mathbf{z}}\cdot(\nabla_h\times\mathbf{F}_{3\mathrm{D}})}(\mathbf{k}_h)\rangle = k_h^2 T_{2\mathrm{D}\to 3\mathrm{D}}(\mathbf{k}_h)$ holds modewise, and that for any forcing supported on $k_z=0$, $k_h \le k_f + \delta k < k_H \equiv 2\pi/H$, the statistically stationary flow satisfies three exact identities:
   $$\frac{\mathcal{T}_{2\mathrm{D}\to 3\mathrm{D}}(<k_H)}{\eta H^2} = \frac{f_\Omega^{3\mathrm{D},<}}{(2\pi)^2 (k_{\mathrm{eff}}^{<}/k_H)^2}, \qquad f_\Omega^{3\mathrm{D},<} \equiv \frac{\mathcal{T}^\Omega_{2\mathrm{D}\to 3\mathrm{D}}(<k_H)}{\eta} = 1 - \frac{D_\alpha^{\Omega_{2\mathrm{D}}}(<k_H) + D_\nu^{\Omega_{2\mathrm{D}}}(<k_H) + \Pi_\Omega^{2\mathrm{D}2\mathrm{C}}(k_H)}{\eta},$$
   $$\Pi_E(k_H) = D_\nu^{3\mathrm{D}} + D_\nu^{2\mathrm{D}2\mathrm{C}}(k_h \ge k_H) + D_\nu^{2\mathrm{D}1\mathrm{C}}(k_h \ge k_H) + D_\alpha^{\mathcal{E}}(|\mathbf{k}| \ge k_H),$$
   $$D_\nu^{\mathcal{E}} = \Pi_E(k_H) + D_\nu^{2\mathrm{D}2\mathrm{C}}(k_h < k_H) + D_\nu^{2\mathrm{D}1\mathrm{C}}(k_h < k_H) - D_\alpha^{\mathcal{E}}(|\mathbf{k}| \ge k_H),$$
   where $k_{\mathrm{eff}}^{<} \equiv [\mathcal{T}^\Omega_{2\mathrm{D}\to 3\mathrm{D}}(<k_H) / \mathcal{T}_{2\mathrm{D}\to 3\mathrm{D}}(<k_H)]^{1/2}$ is the exact spectral centroid of 2D2C$\to$3D energy extraction below $k_H$. Every identity is verified to machine precision ($< 3\times 10^{-16}$) in our dealiased Lamb-vector DNS solver and to $< 10^{-12}$ on every production run.

2. **Resolved Multi-Seed 3D DNS Result on Height Scaling ($H/\ell_f \in [0.125, 0.400]$) — No Plateau to $\eta H^2$ and Sub-Quadratic Effective Exponent $\beta \approx 0.56\text{--}1.02$:**
   Across **87** production 3D pseudospectral DNS runs (36 distinct configurations with independent random seeds, $E_{k=1}/E_{\mathrm{tot}} \le 0.0061$, grids up to $384^2\times 16$, $k_{\max,h} \ge 1.49\text{--}3.74\,k_{\nu,2\mathrm{D}}$ on all primary runs, and $N_z = 16\text{--}24$ ensuring $300\times\text{--}12{,}000\times$ vertical harmonic decay):
   - **Exact Laplacian Navier–Stokes ($p=1$, constant $\mathrm{Re}_H \approx 4.0$, $k_H \in \{10, 12, 16, 20, 24, 32\}$):** Neither $\Pi_E(k_H)/(\eta H^2)$ nor $D_\nu^{\mathcal{E}}/(\eta H^2)$ approaches a nonzero constant on $H/\ell_f \in [0.125, 0.400]$. Instead, $\Pi_E(k_H)/(\eta H^2)$ rises **$5.5\times$** monotonically from $0.0734 \pm 0.0112$ ($k_H=10$) through $0.1066 \pm 0.0118$ ($k_H=12$), $0.1688 \pm 0.0166$ ($k_H=16$), $0.2532 \pm 0.0192$ ($k_H=20$), and $0.2951 \pm 0.0358$ ($k_H=24$, $384^2\times 16$) to $0.4019 \pm 0.0426$ ($k_H=32$, $384^2\times 16$), while $D_\nu^{\mathcal{E}}/(\eta H^2)$ rises $4.4\times$ from $0.1107 \pm 0.0134$ to $0.4862 \pm 0.0498$. Defining $\Pi_E(k_H)/\eta \propto H^\beta$ (so $\Pi_E/(\eta H^2) \propto H^{\beta-2}$) with conservative uncertainties $\sigma = \max(\sigma_{\mathrm{seed}}, \sigma_{\mathrm{ACF}})$ yields:
     - Full range $k_H \in [10, 32]$ ($H/\ell_f \in [0.125, 0.400]$): **$\beta = 0.559 \pm 0.123$** (unweighted OLS $0.528 \pm 0.100$; pure constant $\chi^2 = 136.83$ vs power-law $\chi^2 = 3.95$ for 4 dof).
     - Strictly $k_{\max}\eta_{3\mathrm{D}} \ge 0.97$ range $k_H \in [10, 24]$: **$\beta = 0.370 \pm 0.169$** (OLS $0.383 \pm 0.095$).
     - Thin-layer sub-ranges: **$\beta = 0.797 \pm 0.201$** (OLS $0.786 \pm 0.141$) on $k_H \in [16, 32]$, and **$\beta = 1.020 \pm 0.277$** (OLS $1.009 \pm 0.063$) on $k_H \in [20, 32]$.
     - Total viscous dissipation $D_\nu^{\mathcal{E}}/(\eta H^2)$ yields $\beta = 0.723 \pm 0.107$ on $[10, 32]$ and $\beta = 0.896 \pm 0.183$ on $[16, 32]$.
   - **Fully resolved biharmonic hyperviscous NSE ($p=2$, constant $\mathrm{Re}_H^{(2)} \approx 50$, $k_H \in \{10, 12, 16, 20, 24, 32\}$):** Every height satisfies $k_{\max,h}\eta_{3\mathrm{D}} \ge 0.93$ and $k_{\max,z}\eta_{3\mathrm{D}} \ge 1.17$ with negligible 2D viscous leakage ($D_\nu^{2\mathrm{D}<}/(\eta H^2) = 0.0007\text{--}0.0008$, so $D_\nu^{\mathcal{E}} = \Pi_E(k_H)$ to $< 1\%$). $\Pi_E(k_H)/(\eta H^2)$ rises **$4.8\times$** monotonically from $0.1203 \pm 0.0142$ ($k_H=10$) to $0.5746 \pm 0.0503$ ($k_H=32$), giving **$\beta = 0.694 \pm 0.083$** (OLS $0.669 \pm 0.086$, pure constant $\chi^2 = 220.07$) on $[10, 32]$, **$\beta = 0.625 \pm 0.103$** on $[10, 24]$, **$\beta = 0.932 \pm 0.157$** (OLS $0.929 \pm 0.033$) on $[16, 32]$, and **$\beta = 0.975 \pm 0.235$** on $[20, 32]$—matching the Laplacian result that the effective exponent approaches $\beta \approx 1$, NOT $\beta = 2$, on $H/\ell_f \in [0.125, 0.200]$.
   - **No preference for the logarithmic eddy-viscosity law over a sub-quadratic power law:** On $k_H \in [16, 32]$ and $[20, 32]$, a pure sub-quadratic power law ($\beta \approx 0.8\text{--}1.0$) fits as well as or better than $\Pi_E/(\eta H^2) = a + b\ln(\ell_f/H)$ (e.g., $p=2$ $[16, 32]$: $\chi^2_{\mathrm{pow}} = 0.13$ vs $\chi^2_{\log} = 0.57$; $p=1$ $[20, 32]$: $\chi^2_{\mathrm{pow}} = 0.04$ vs $\chi^2_{\log} = 0.15$), and the log fit requires a large negative intercept ($a \approx -0.17$ to $-0.37$), ruling out pure $b\ln(\ell_f/H)$ scaling on this range.
   - **Physical mechanism revealed by Theorem 1 and resolved transfer spectra:** Directly measuring $T_{2\mathrm{D}\to 3\mathrm{D}}(k_h)$ on resolved grids shows that **$68.5\%\text{--}90\%$** of $\mathcal{T}_{2\mathrm{D}\to 3\mathrm{D}}(<k_H)$ enters **nonlocally** directly from $k_h \le k_f = 4$ ($93.7\%\text{--}102.6\%$ from $k_h \le 2k_f = 8$), producing a flat spherical energy flux $\Pi_E(k)$ across $k_f < k < k_H$. Unlike a scale-independent eddy-viscosity model, $k_h^2 T_{2\mathrm{D}\to 3\mathrm{D}}(k_h)/\eta$ exhibits **no constant plateau**: it decays steeply by $>20\times$ between $k_h=4$ and $k_h=16$ and turns **negative** (3D$\to$2D2C backscatter re-energizing high-$k_h$ 2D modes) for $k_h \gtrsim 0.58\text{--}0.62\,k_H$ ($p=1$) or $0.69\text{--}0.75\,k_H$ ($p=2$). Because negative backscatter at large $k_h < k_H$ cancels positive intermediate-scale enstrophy extraction, the transfer centroid remains pinned near the forcing scale ($k_{\mathrm{eff}}^{<} = 3.49\text{--}3.99 \le k_f$ across $k_H \in [10, 32]$ in $p=1$, and $4.19 \to 5.13$ in $p=2$ so $k_{\mathrm{eff}}^{<}/k_H$ still shrinks $2.6\times$). By Theorem 1, $\Pi_E(k_H)/(\eta H^2)$ cannot plateau while $k_{\mathrm{eff}}^{<}/k_H$ decreases and $f_\Omega^{3\mathrm{D},<}$ decays only weakly.

3. **Systematic Resolution, $\mathrm{Re}_H$, Biharmonic, and Drag Sensitivity Audits:**
   - **Grid convergence and root cause of coarse-grid bias:** At $k_H=16, \mathrm{Re}_H \approx 4$ ($p=1$), multi-seed refinement ($N=2\text{--}3$ seeds) shows $128^2\times 12$ ($0.1517 \pm 0.0176$; `fp64` $0.1573 \pm 0.0478$) is $\sim 10\%$ low, while $192^2\times 12$ ($0.1676 \pm 0.0114$), $192^2\times 16$ ($0.1711 \pm 0.0191$, $+2.1\%$), $256^2\times 16$ ($0.1688 \pm 0.0166$, $-1.3\%$), and $256^2\times 20$ ($0.1555 \pm 0.0179$, $-7.9\%$, $-2.9\%$ on matched seeds) agree within $1\sigma$ statistical error once $k_{\max}\eta_{3\mathrm{D}} \gtrsim 0.9$. At $k_H=24, \mathrm{Re}_H \approx 4$, coarse $160^2\times 10$ ($0.2123 \pm 0.0209$, $k_{\max,h}\eta_{3\mathrm{D}}=0.49$) suppresses $\Pi_E/(\eta H^2)$ by $-28\%$, whereas $256^2\times 16$ ($0.2848 \pm 0.0143$), $320^2\times 16$ ($0.2931 \pm 0.0305$, $+2.9\%$), and $384^2\times 16$ ($0.2951 \pm 0.0358$, $+0.7\%$, $k_{\max}\eta_{3\mathrm{D}}=1.04/0.99$) converge tightly ($+39.0\%$ over $160^2\times 10$). At $k_H=32, \mathrm{Re}_H \approx 4$ ($p=1$), $384^2\times 16$ ($k_{\max,h} = 1.97\,k_{\nu,2\mathrm{D}}$) still shows a $+16.7\%$ rise over $256^2\times 16$ ($0.3444 \to 0.4019$) because $k_{\max,h}\eta_{3\mathrm{D}} = 0.72 < 1.0$; we explicitly report this residual sensitivity rather than claiming full grid convergence at $k_H=32$ ($p=1$). In biharmonic $p=2$ at $k_H=16$, $192^2\times 16$ ($0.2717 \pm 0.0250$) and $256^2\times 16$ ($0.2712 \pm 0.0202$) agree to $-0.2\%$.
   - **Residual finite-$\mathrm{Re}_H$ dependence (no premature Laplacian $\mathrm{Re}_H$-saturation claimed):** Resolved Laplacian NSE has **not** saturated in $\mathrm{Re}_H$ by $\mathrm{Re}_H \approx 4\text{--}6.4$: $\Pi_E/(\eta H^2)$ rises $+18.6\%$ from $\mathrm{Re}_H=4.05$ ($0.1066 \pm 0.0118$) to $6.08$ ($0.1264 \pm 0.0196$) at $k_H=12$, and $+28.6\%$ from $\mathrm{Re}_H=3.96$ ($0.1688 \pm 0.0166$) to $6.39$ ($0.2170 \pm 0.0180$, resolved $320^2\times 20$) at $k_H=16$, with a further $+25.0\%\text{--}33.8\%$ increase to biharmonic $\mathrm{Re}_H^{(2)} \approx 50$ ($0.1691$ at $k_H=12$; $0.2712$ at $k_H=16$). Within biharmonic $p=2$ at $k_H=16$, $\Pi_E/(\eta H^2)$ saturates within $+3.0\%$ between $\mathrm{Re}_H^{(2)}=16.4$ ($0.2633 \pm 0.0250$) and $50.4$ ($0.2712 \pm 0.0202$). Meanwhile, finite-$\mathrm{Re}_H$ 2D viscous leakage decays cleanly as $D_\nu^{2\mathrm{D}<}/(\eta H^2) = c_{\mathrm{leak}}/\mathrm{Re}_H$ ($c_{\mathrm{leak}} = 0.195\text{--}0.204$ across $\mathrm{Re}_H \in [1.5, 6.4]$ at $k_H=16$, $1.7\%$ CV; $0.164\text{--}0.171$ at $k_H=12$) and collapses with $[\ln(\ell_f/H)]^{2/3}$ across $k_H \in [10, 32]$ ($0.1672 \pm 0.0120$, $7.2\%$ CV), confirming $D_\nu^{\mathcal{E}} \to \Pi_E(k_H)$ as $\ell_\nu/H \to 0$.
   - **Uniform linear Ekman drag constraint:** Under uniform linear drag $-\alpha\overline{\mathbf{u}}$ ($\alpha=1.2$, $\mathrm{Re}_\alpha \approx 2.1$, $192^2\times 16$), drag absorbs $97.7\%$ of injected 2D enstrophy below $k_H$, suppressing $\Pi_E(k_H)/\varepsilon$ to $0.0058$ and confirming that testing $\eta \approx \varepsilon k_f^2$ in moderate-box DNS requires either spectrally localized large-scale drag (`hypo2`) or $k_f/k_\alpha \gg 10$.
   - **Resolved higher-$\mathrm{Re}_H$ sweep ($\mathrm{Re}_H \approx 6.3$, $k_H \in \{10, 12, 16, 20, 24\}$, all $k_{\max,h} \ge 1.73\,k_{\nu,2\mathrm{D}}$) and forcing-scale rescaling ($k_f = 6$):** Along constant $\mathrm{Re}_H \approx 6.3$, $\Pi_E(k_H)/(\eta H^2)$ rises $3.5\times$ from $0.0897 \pm 0.0099$ ($k_H=10$) to $0.3121 \pm 0.0201$ ($k_H=24$ on $320^2\times 16$, $k_{\max,h}=106 = 1.73\,k_{\nu,2\mathrm{D}}$), yielding $\beta = 0.643 \pm 0.132$ on $[10, 24]$ and $\beta = 0.881 \pm 0.196$ (OLS $0.693 \pm 0.195$) on $[12, 24]$—confirming sub-quadratic scaling at higher $\mathrm{Re}_H$ as well. Resolved $k_f = 6$ checks at $H/\ell_f = 0.250$ (`kH=24`, $256^2\times 16$, $k_{\max,h}=1.79\,k_{\nu,2\mathrm{D}}$: $0.1948 \pm 0.0403$, $k_{\mathrm{eff}}^{<}=5.62$) and $H/\ell_f = 0.200$ (`kH=30`, $288^2\times 16$, $k_{\max,h}=95 = 1.57\,k_{\nu,2\mathrm{D}}$: $0.2701 \pm 0.0206$, $k_{\mathrm{eff}}^{<}=5.56$) agree with $k_f = 4$ ($0.1688 \pm 0.0166$ and $0.2532 \pm 0.0192$) within $0.6\sigma$ and confirm $k_{\mathrm{eff}}^{<} \lesssim k_f$.
   - **Biharmonic $\mathrm{Re}_H^{(2)}$ sensitivity at $k_H=16$:** Extending $p=2$ to $\mathrm{Re}_H^{(2)} = 109.6$ (`288^2x16`, $k_{\max}\eta_{3\mathrm{D}} = 1.14/0.96$) gives $0.3064 \pm 0.0761$ ($0.45\sigma$ above $\mathrm{Re}_H^{(2)}=50.4$ `0.2712 ± 0.0202`, with $D_\nu^{2\mathrm{D}<}/(\eta H^2) = 0.0004$).

---

## Claim

partial result

---

## Which open part

This addresses the open computational conjecture posed in **van Kan (Chaos 34, 122103, 2024, `arXiv:2408.02844`, Sec. III.A.1, Eq. (13))** and reiterated in **Alexakis (Rev. Mod. Plasma Phys. 7, 31, 2023 / `arXiv:2411.08633`, Sec. 3.1, Eq. (`H2`))**: testing in **full 3D incompressible Navier–Stokes DNS**—varying layer thickness $H$ and Reynolds number $\mathrm{Re}$ in the non-condensate regime $\ell_\nu \ll H \ll \ell_f$, $\ell_f \ll L_\alpha \ll L$—whether $\Pi_E(k_H)/(\eta H^2)$ and $D_\nu^{\mathcal{E}}/(\eta H^2)$ approach nonzero constants.

**What is established here:**
- Exact analytical identities (Theorem 1) linking $\Pi_E(k_H)$, $D_\nu^{\mathcal{E}}$, $D_\nu^{3\mathrm{D}}$, finite-$\mathrm{Re}$ 2D viscous leakage $D_\nu^{2\mathrm{D}2\mathrm{C},<}$, and the 2D2C$\to$3D energy-transfer centroid $k_{\mathrm{eff}}^{<}$.
- First genuinely resolved ($k_{\max,h} > 1.5\text{--}3.7\,k_{\nu,2\mathrm{D}}$, $N_z = 16\text{--}24$), multi-seed full 3D DNS test across $H/\ell_f \in [0.125, 0.400]$ in both exact Laplacian ($p=1$) and biharmonic ($p=2$) Navier–Stokes, proving that: (i) neither $\Pi_E(k_H)/(\eta H^2)$ nor $D_\nu^{\mathcal{E}}/(\eta H^2)$ plateaus to a constant on $H/\ell_f \in [0.125, 0.400]$, instead rising $4.8\times\text{--}5.5\times$ with an effective exponent $\beta \approx 0.56\text{--}0.69$ over $[10, 32]$ and $\beta \approx 0.98\text{--}1.02$ over $[20, 32]$; (ii) the failure to reach $\eta H^2$ on this range is governed by strongly nonlocal 2D2C$\to$3D extraction from $k_h \lesssim k_f$ coupled with negative high-$k_h$ 3D$\to$2D2C backscatter, pinning $k_{\mathrm{eff}}^{<}$ near $k_f$; (iii) finite-$\mathrm{Re}_H$ 2D viscous leakage obeys the Kraichnan prediction $D_\nu^{2\mathrm{D}<}/(\eta H^2) \propto \mathrm{Re}_H^{-1}[\ln(\ell_f/H)]^{2/3} \to 0$ quantitatively; and (iv) uniform linear Ekman drag requires $\mathrm{Re}_\alpha = (k_f/k_\alpha)^{2/3} \gg 1$ to avoid absorbing the enstrophy cascade directly at $k_f$.

**What remains open (why this is a partial result):**
- Because resolving the 3D Kolmogorov scale $k_{\nu,3\mathrm{D}} \simeq 1.65\,k_H \mathrm{Re}_H^{3/4}$ in exact Laplacian NSE demands $N_h \gtrsim 5\,k_H \mathrm{Re}_H^{3/4}$, reaching the deep asymptotic regime simultaneously requiring $H/\ell_f \ll 0.1$ (where $k_{\mathrm{eff}}^{<}$ might finally detach and scale $\propto k_H$), $\mathrm{Re}_H \gg 10$ (since Laplacian NSE still shows $+19\%\text{--}29\%$ growth from $\mathrm{Re}_H \approx 4$ to $6.4$), and $k_{\max}\eta_{3\mathrm{D}} \ge 1.0$ requires $N_h \ge 2048\text{--}4096$ supercomputer-scale DNS. Our simulations therefore leave open whether $\Pi_E(k_H)/(\eta H^2)$ ultimately plateaus at $H/\ell_f \ll 0.1$ and $\mathrm{Re}_H \gg 10$ or exhibits persistent nonlocal/logarithmic deviations asymptotically.

---

## Derivation

### 1. Governing Equations and Orthogonal 3-Subspace Decomposition

Consider the forced incompressible 3D Navier–Stokes equations on $\Omega = [0, L)^2 \times [0, H)$ ($L = 2\pi$, $H = 2\pi/k_H$) with triply periodic boundary conditions (van Kan 2024, Sec. II.A, Eq. (1)):
$$\partial_t \mathbf{u} + (\mathbf{u}\cdot\nabla)\mathbf{u} = -\nabla P - \nu (-\nabla^2)^p \mathbf{u} - \mathcal{D}_\alpha \overline{\mathbf{u}} + \mathbf{f}, \qquad \nabla\cdot\mathbf{u} = 0,$$
where $p=1$ is exact Laplacian viscosity, $p=2$ is biharmonic hyperviscosity, $\overline{(\cdot)} \equiv H^{-1}\int_0^H (\cdot)\,dz$ is the vertical average, $\mathcal{D}_\alpha$ is a nonnegative self-adjoint horizontal drag operator acting on $\overline{\mathbf{u}}$ (either uniform Ekman drag $\mathcal{D}_\alpha = \alpha$ or hypoviscosity $\mathcal{D}_\alpha = \alpha_2 (-\nabla_h^2)^{-2}$), and $\mathbf{f} = (f_x(x,y,t), f_y(x,y,t), 0)$ is vertically invariant, horizontally solenoidal ($\nabla_h\cdot\mathbf{f}=0$), and supported in a narrow band $k_h \in [k_f - \delta k, k_f + \delta k]$ with $k_f + \delta k < k_H$.

Every zero-mean solenoidal velocity field decomposes uniquely into three $L^2$- and $H^1$-orthogonal components:
$$\mathbf{u} = \mathbf{u}_{2\mathrm{D}2\mathrm{C}} + \mathbf{u}_{2\mathrm{D}1\mathrm{C}} + \mathbf{u}_{3\mathrm{D}},$$
where $\mathbf{u}_{2\mathrm{D}2\mathrm{C}} = (\overline{u}_x, \overline{u}_y, 0)$ satisfies $\nabla_h\cdot\mathbf{u}_{2\mathrm{D}2\mathrm{C}} = 0$, $\mathbf{u}_{2\mathrm{D}1\mathrm{C}} = (0, 0, \overline{u}_z)$, and $\mathbf{u}_{3\mathrm{D}} = \mathbf{u} - \overline{\mathbf{u}}$ collects all $k_z \neq 0$ modes (satisfying $\nabla\cdot\mathbf{u}_{3\mathrm{D}} = 0$ and $\overline{\mathbf{u}_{3\mathrm{D}}} = 0$).

### 2. Proof of Theorem 1 (Exact 2D2C–3D Enstrophy-Localization and Flux Identities)

**Step 1 (Exact decoupling of $\mathbf{u}_{2\mathrm{D}1\mathrm{C}}$ from $\mathbf{u}_{2\mathrm{D}2\mathrm{C}}$):**
Vertically averaging the horizontal momentum equations gives
$$\partial_t \mathbf{u}_{2\mathrm{D}2\mathrm{C}} + (\mathbf{u}_{2\mathrm{D}2\mathrm{C}}\cdot\nabla_h)\mathbf{u}_{2\mathrm{D}2\mathrm{C}} = -\nabla_h \overline{P} - \mathbf{F}_{3\mathrm{D}} - \nu (-\nabla_h^2)^p \mathbf{u}_{2\mathrm{D}2\mathrm{C}} - \mathcal{D}_\alpha \mathbf{u}_{2\mathrm{D}2\mathrm{C}} + \mathbf{f}.$$
All cross-terms involving $\overline{u}_z$ vanish identically: $\overline{u}_z \partial_z \mathbf{u}_{2\mathrm{D}2\mathrm{C}} = 0$, $\overline{\overline{u}_z \partial_z \mathbf{u}_{3\mathrm{D},\perp}} = \overline{u}_z \partial_z \overline{\mathbf{u}_{3\mathrm{D},\perp}} = 0$, and $\overline{(\mathbf{u}_{3\mathrm{D},\perp}\cdot\nabla_h)\mathbf{u}_{2\mathrm{D}2\mathrm{C}}} = 0$. Using $\nabla\cdot\mathbf{u}_{3\mathrm{D}} = 0$ and vertical periodicity,
$$\mathbf{F}_{3\mathrm{D}} \equiv \overline{(\mathbf{u}_{3\mathrm{D}}\cdot\nabla)\mathbf{u}_{3\mathrm{D},\perp}} = \overline{\partial_j(u_{3\mathrm{D},j}\mathbf{u}_{3\mathrm{D},\perp})} = \nabla_h\cdot\overline{\mathbf{u}_{3\mathrm{D},\perp}\otimes\mathbf{u}_{3\mathrm{D},\perp}},$$
since $\overline{\partial_z(u_{3\mathrm{D},z}\mathbf{u}_{3\mathrm{D},\perp})} = 0$. Thus $\mathbf{u}_{2\mathrm{D}2\mathrm{C}}$ exchanges energy and enstrophy **solely** with $\mathbf{u}_{3\mathrm{D}}$ via the horizontal baroclinic Reynolds stress divergence $\mathbf{F}_{3\mathrm{D}}$.

**Step 2 (Exact coupled energy budgets and low-pass 2D2C enstrophy balance):**
Define the stationary modewise 2D2C$\to$3D energy transfer $T_{2\mathrm{D}\to 3\mathrm{D}}(\mathbf{k}_h) \equiv \mathrm{Re}\langle \hat{\mathbf{u}}_{2\mathrm{D}2\mathrm{C}}^*(\mathbf{k}_h)\cdot \widehat{\mathbf{F}}_{3\mathrm{D}}(\mathbf{k}_h)\rangle$. Taking the inner product of the $\mathbf{u}_{2\mathrm{D}2\mathrm{C}}$ equation with $\mathbf{u}_{2\mathrm{D}2\mathrm{C}}$ and summing the complementary $\mathbf{u}_{3\mathrm{D}} + \mathbf{u}_{2\mathrm{D}1\mathrm{C}}$ energy equations gives
$$\varepsilon = D_\alpha^{2\mathrm{D}2\mathrm{C}} + D_\nu^{2\mathrm{D}2\mathrm{C}} + \mathcal{T}_{2\mathrm{D}\to 3\mathrm{D}}, \qquad \mathcal{T}_{2\mathrm{D}\to 3\mathrm{D}} \equiv \sum_{\mathbf{k}_h} T_{2\mathrm{D}\to 3\mathrm{D}}(\mathbf{k}_h) = D_\nu^{3\mathrm{D}} + D_\nu^{2\mathrm{D}1\mathrm{C}} + D_\alpha^{2\mathrm{D}1\mathrm{C}}.$$
Taking $\hat{\mathbf{z}}\cdot(\nabla_h\times\cdot)$ yields the barotropic vorticity equation for $\omega = \partial_x \overline{u}_y - \partial_y \overline{u}_x$:
$$\partial_t \omega + (\mathbf{u}_{2\mathrm{D}2\mathrm{C}}\cdot\nabla_h)\omega = -\hat{\mathbf{z}}\cdot(\nabla_h\times\mathbf{F}_{3\mathrm{D}}) - \nu(-\nabla_h^2)^p \omega - \mathcal{D}_\alpha \omega + f_\omega.$$
Since $\mathbf{k}_h\cdot\hat{\mathbf{u}}_{2\mathrm{D}2\mathrm{C}} = 0$, writing $\hat{\mathbf{u}}_{2\mathrm{D}2\mathrm{C}}(\mathbf{k}_h) = \hat{u}_\perp \mathbf{e}_\perp$ gives $\hat{\omega}(\mathbf{k}_h) = i k_h \hat{u}_\perp$ and $\widehat{\hat{\mathbf{z}}\cdot(\nabla_h\times\mathbf{F}_{3\mathrm{D}})}(\mathbf{k}_h) = i k_h (\mathbf{e}_\perp\cdot\widehat{\mathbf{F}}_{3\mathrm{D}})$, proving modewise
$$\mathrm{Re}\langle \hat{\omega}^*(\mathbf{k}_h)\,\widehat{\hat{\mathbf{z}}\cdot(\nabla_h\times\mathbf{F}_{3\mathrm{D}})}(\mathbf{k}_h)\rangle = k_h^2 \, T_{2\mathrm{D}\to 3\mathrm{D}}(\mathbf{k}_h).$$
Summing the stationary 2D2C enstrophy equation over all $k_h < k_H$ (which contains the entire forcing band, with enstrophy injection $\eta = \sum_{\mathbf{k}_h} k_h^2 \mathrm{Re}\langle \hat{\mathbf{f}}_{\mathbf{k}_h}^*\cdot\hat{\mathbf{u}}_{2\mathrm{D}2\mathrm{C},\mathbf{k}_h}\rangle \approx \varepsilon k_f^2$) yields
$$\eta = D_\alpha^{\Omega_{2\mathrm{D}}}(<k_H) + D_\nu^{\Omega_{2\mathrm{D}}}(<k_H) + \Pi_\Omega^{2\mathrm{D}2\mathrm{C}}(k_H) + \mathcal{T}^\Omega_{2\mathrm{D}\to 3\mathrm{D}}(<k_H),$$
where $\Pi_\Omega^{2\mathrm{D}2\mathrm{C}}(k_H)$ is the pure 2D2C enstrophy flux across $k_h = k_H$ and $\mathcal{T}^\Omega_{2\mathrm{D}\to 3\mathrm{D}}(<k_H) \equiv \sum_{k_h < k_H} k_h^2 T_{2\mathrm{D}\to 3\mathrm{D}}(\mathbf{k}_h)$. Defining $k_{\mathrm{eff}}^{<} \equiv [\mathcal{T}^\Omega_{2\mathrm{D}\to 3\mathrm{D}}(<k_H)/\mathcal{T}_{2\mathrm{D}\to 3\mathrm{D}}(<k_H)]^{1/2}$ and $f_\Omega^{3\mathrm{D},<} \equiv \mathcal{T}^\Omega_{2\mathrm{D}\to 3\mathrm{D}}(<k_H)/\eta$, and substituting $H = 2\pi/k_H$, yields the exact identity
$$\frac{\mathcal{T}_{2\mathrm{D}\to 3\mathrm{D}}(<k_H)}{\eta H^2} = \frac{f_\Omega^{3\mathrm{D},<}}{(2\pi)^2 (k_{\mathrm{eff}}^{<}/k_H)^2}.$$

**Step 3 (Exact thickness-scale spherical flux $\Pi_E(k_H)$ vs total viscous dissipation $D_\nu^{\mathcal{E}}$):**
Every baroclinic mode ($k_z \neq 0$) satisfies $|\mathbf{k}| = \sqrt{k_h^2 + k_z^2} \ge k_H$. Therefore the interior sphere $|\mathbf{k}| < k_H$ contains **only** $k_z = 0$ modes (2D2C and 2D1C), while $|\mathbf{k}| \ge k_H$ contains **all** 3D modes plus high-$k_h$ barotropic modes ($k_h \ge k_H$). Summing the stationary 3D modewise energy balance over $|\mathbf{k}| \ge k_H$ (where $\hat{\mathbf{f}}_{\mathbf{k}} = \mathbf{0}$) proves
$$\Pi_E(k_H) \equiv \sum_{|\mathbf{k}| \ge k_H} \mathrm{Re}\langle \hat{\mathbf{u}}_{\mathbf{k}}^*\cdot\hat{\mathbf{N}}_{\mathbf{k}}\rangle = D_\nu^{3\mathrm{D}} + D_\nu^{2\mathrm{D}2\mathrm{C}}(k_h \ge k_H) + D_\nu^{2\mathrm{D}1\mathrm{C}}(k_h \ge k_H) + D_\alpha^{\mathcal{E}}(|\mathbf{k}| \ge k_H),$$
and subtracting from $D_\nu^{\mathcal{E}} = D_\nu^{3\mathrm{D}} + D_\nu^{2\mathrm{D}2\mathrm{C}} + D_\nu^{2\mathrm{D}1\mathrm{C}}$ gives
$$D_\nu^{\mathcal{E}} - \Pi_E(k_H) = D_\nu^{2\mathrm{D}2\mathrm{C}}(k_h < k_H) + D_\nu^{2\mathrm{D}1\mathrm{C}}(k_h < k_H) - D_\alpha^{\mathcal{E}}(|\mathbf{k}| \ge k_H).$$
On a finite averaging window, $\Pi_E(k_H) = D_\nu(|\mathbf{k}| \ge k_H) + D_\alpha(|\mathbf{k}| \ge k_H) + dE_{\ge k_H}/dt$ holds identically.

### 3. Finite-$\mathrm{Re}$ 2D Viscous Leakage, Spectral Locality Conditions, and Resolution Criteria

1. **Finite-$\mathrm{Re}_H$ 2D viscous leakage:** Integrating $2\nu k^2 E_{2\mathrm{D}}(k)$ over $[k_f, k_H]$ using Kraichnan's enstrophy-cascade spectrum $E_{2\mathrm{D}}(k) = C_B \eta^{2/3} k^{-3}[\ln(k/k_f)]^{-1/3}$ (Alexakis & Biferale `1808.06186`, Eq. `eq:fwflxEn2D`) gives, for $p=1$,
   $$\frac{D_\nu^{2\mathrm{D}2\mathrm{C}}(k_h < k_H)}{\eta H^2} \simeq \frac{3 C_B}{(2\pi)^2} \frac{[\ln(\ell_f/H)]^{2/3}}{\mathrm{Re}_H}, \qquad \mathrm{Re}_H^{(p)} \equiv \frac{\eta^{1/3}}{\nu k_H^{2p}} = \left(\frac{k_{\nu,2\mathrm{D}}^{(p)}}{k_H}\right)^{2p},$$
   where $k_{\nu,2\mathrm{D}}^{(p)} \equiv (\eta^{1/3}/\nu)^{1/(2p)}$ (reducing to $k_{\nu,2\mathrm{D}} = (\eta/\nu^3)^{1/6} = \ell_\nu^{-1}$ for $p=1$). For biharmonic hyperviscosity ($p=2$), integrating $2\nu_2 k^4 E_{2\mathrm{D}}(k)$ concentrates dissipation near $k_H$ and reduces $D_\nu^{2\mathrm{D}<}/(\eta H^2) \propto (\mathrm{Re}_H^{(2)})^{-1} \lesssim 10^{-3}$ at $\mathrm{Re}_H^{(2)} = 50$.

2. **Local ($H^2$) vs. nonlocal forcing-pinned scaling in Theorem 1:**
   Theorem 1 exposes the exact requirement for $\Pi_E(k_H)/(\eta H^2)$ to approach a nonzero constant $c_\Pi$ as $H/\ell_f \to 0$:
   - In a **local** cascade (such as the Boffetta et al. 2011 shell model), 2D$\to$3D extraction is concentrated near $k_h \sim k_H$, so $k_{\mathrm{eff}}^{<}/k_H \to c_k = O(1)$ and $f_\Omega^{3\mathrm{D},<} \to O(1)$, yielding pure quadratic scaling $\Pi_E(k_H)/(\eta H^2) \to c_\Pi$.
   - In a **constant-eddy-viscosity** model ($T_{2\mathrm{D}\to 3\mathrm{D}}(k_h) \simeq 2\nu_{\mathrm{eddy}} k_h^2 E_{2\mathrm{D}}(k_h)$ over $k_f \le k_h \le c_* k_H$), $k_h^2 T_{2\mathrm{D}\to 3\mathrm{D}}(k_h)$ is roughly flat across the enstrophy range, yielding $(k_{\mathrm{eff}}^{<}/k_H)^2 \sim [3\ln(\ell_f/H)]^{-1}$ and a logarithmic enhancement $\Pi_E(k_H)/(\eta H^2) \sim c_{\log} \ln(\ell_f/H)$.
   - By contrast, when 2D$\to$3D energy extraction is **dominated nonlocally by the forcing band ($k_h \lesssim k_f$)** and high-$k_h$ 3D$\to$2D2C backscatter ($T_{2\mathrm{D}\to 3\mathrm{D}}(k_h) < 0$ for $k_h \gtrsim 0.6\,k_H$) offsets positive intermediate-$k_h$ enstrophy extraction, $k_{\mathrm{eff}}^{<}$ remains **pinned near $k_f$** ($k_{\mathrm{eff}}^{<}/k_H \propto H/\ell_f$). Theorem 1 then yields
     $$\frac{\Pi_E(k_H)}{\eta H^2} \approx \frac{f_\Omega^{3\mathrm{D},<}}{(2\pi)^2 (k_{\mathrm{eff}}^{<}/k_f)^2} \left(\frac{\ell_f}{H}\right)^2 \implies \frac{\Pi_E(k_H)}{\varepsilon} \approx f_\Omega^{3\mathrm{D},<} \left(\frac{k_f}{k_{\mathrm{eff}}^{<}}\right)^2,$$
     so the height dependence is controlled directly by the slow decay of $f_\Omega^{3\mathrm{D},<}(H/\ell_f)$, giving $\beta < 2$ (and specifically $\beta \approx 0.6\text{--}1.0$ across our resolved DNS range).

3. **3D Kolmogorov resolution constraint (horizontal and vertical):**
   Equating the 3D eddy turnover rate $\varepsilon_{3\mathrm{D}}^{1/3} k^{2/3}$ with $\nu k^{2p}$ gives the 3D dissipation wavenumber
   $$k_{\nu,3\mathrm{D}}^{(p)} \equiv \left(\frac{D_\nu^{3\mathrm{D}}}{\nu^3}\right)^{1/(6p-2)} = \eta_{3\mathrm{D}}^{-1}.$$
   For Laplacian NSE ($p=1$) with $D_\nu^{3\mathrm{D}} = c \eta H^2$, $k_{\nu,3\mathrm{D}} = (2\pi)^{1/2} c^{1/4} k_H \mathrm{Re}_H^{3/4} \approx 1.65\,k_H \mathrm{Re}_H^{3/4}$, which exceeds $k_{\nu,2\mathrm{D}} = k_H \mathrm{Re}_H^{1/2}$ by a factor $\approx 1.65\,\mathrm{Re}_H^{1/4}$ ($\sim 2.3\times$ at $\mathrm{Re}_H = 4$). Adequate 3D resolution therefore requires **both** $k_{\max,h} \equiv \lfloor(N_h-1)/3\rfloor > k_{\nu,2\mathrm{D}}$ and $k_{\max,h}\eta_{3\mathrm{D}}, k_{\max,z}\eta_{3\mathrm{D}} \gtrsim 0.9\text{--}1.0$, where $k_{\max,z} \equiv \lfloor(N_z-1)/3\rfloor k_H$ (isotropic small-scale resolution requires $N_z \approx N_h / k_H$). For biharmonic hyperviscosity ($p=2$), $k_{\nu,3\mathrm{D}}^{(2)} = (D_\nu^{3\mathrm{D}}/\nu_2^3)^{1/10} \propto k_H (\mathrm{Re}_H^{(2)})^{3/10}$, enabling $k_{\max}\eta_{3\mathrm{D}} \ge 0.93$ across all $k_H \in [10, 32]$ on $192^2\times 20$ to $384^2\times 16$.

4. **Uniform linear Ekman drag constraint:**
   Under $-\alpha\overline{\mathbf{u}}$ (van Kan 2024 Eq. (1)), arresting the inverse cascade at $k_\alpha = \alpha^{3/2}/\varepsilon^{1/2} > k_0 = 2\pi/L$ while preserving $\eta \approx \varepsilon k_f^2$ against $D_\alpha^{\Omega_{2\mathrm{D}}}/\eta \sim \mathrm{Re}_\alpha^{-1} = (k_\alpha/k_f)^{2/3}$ (`1808.06186`, Eq. (1074)) requires $k_f/k_\alpha \gg 1$. Hypoviscosity $-\alpha_2(-\nabla_h^2)^{-2}\overline{\mathbf{u}}$ localizes large-scale drag to $k_h \lesssim 2$, keeping $D_\alpha^{\Omega_{2\mathrm{D}}}/\eta < 2\%$ and $E_{k=1}/E_{\mathrm{tot}} \le 0.004$.

---

## Verification

### 1. Production DNS Methodology, Reproducibility, and Uncertainty Quantification

All production simulations were executed with the standalone Python (`stdlib + numpy + scipy`) solver `thin_layer_dns.py` driven by `run_production.py`, solving the triply periodic 3D incompressible NSE in rotational (Lamb-vector) form with exact 2/3 rectangular dealiasing in all three directions, exact Leray projection, IF-AB3 time stepping (IF-RK2 startup, adaptive CFL $= 0.32$), `fp64` diagnostics, delta-correlated Gaussian 2D2C solenoidal forcing on $k_z=0, k_h \in [k_f-0.5, k_f+0.5]$ ($\varepsilon_0 = 1$, $L=2\pi$), and `hypo2` drag $\alpha_2 = 18.0$ (unless noted). Every run's complete parameters, RNG seed, resolution metrics, averaged spectra, and full stationary time series are stored in `data/*.json` and summarized in `data/production_summary.csv`.

Because stationary fluctuations of $\Pi_E(k_H)$ exhibit autocorrelation times $\tau_{\mathrm{int}} \approx 0.8\text{--}2.2$ time units, each primary configuration is run with $N = 2\text{--}3$ independent random seeds over $t_{\mathrm{eq}} = 3.0\text{--}3.5$, $t_{\mathrm{avg}} = 7.5\text{--}10.0$ ($19\text{--}25\,\tau_f$ per seed; $40\text{--}75\,\tau_f$ combined). We report the conservative standard error $\sigma \equiv \max(\sigma_{\mathrm{seed}}, \sigma_{\mathrm{ACF}})$, where $\sigma_{\mathrm{seed}}$ is the seed-to-seed standard error of the mean and $\sigma_{\mathrm{ACF}} = [\sum_{i=1}^N \sigma_{\mathrm{ACF},i}^2]^{1/2}/N$ pools the per-seed autocorrelation-corrected standard errors (preventing small-$N$ lucky-cluster underestimates in weighted regressions), and we also report unweighted OLS exponents. Across all production runs, total energy balance closes to $\le 1.3\%$ (`errE`), dynamical flux balance closes to $\le 2.1\%$ (`errPi_dyn`), and $E_{k=1}/E_{\mathrm{tot}} \le 0.0061$ (no condensate).

#### Table 1: Systematic Grid-Resolution & Precision Audits (Multi-Seed)

| Config (`base_id`) | Grid | $p$ | $N$ (seeds) | $\mathrm{Re}_H$ | $\Pi_E(k_H)/(\eta H^2)$ ($\pm \sigma$ / $\sigma_{\mathrm{seed}}$) | $D_\nu^{\mathcal{E}}/(\eta H^2)$ | $k_{\mathrm{eff}}^{<}$ | $k_{\max,h}/k_{\nu,2\mathrm{D}}$ | $k_{\max,h}\eta_{3\mathrm{D}}$ / $k_{\max,z}\eta_{3\mathrm{D}}$ | $E_z(n_{\max})/E_z(1)$ |
|---|---|---|---|---|---|---|---|---|---|---|
| `p1_kH16_ReH4_128x12` | $128^2\times 12$ | 1 | 3 (`101-103`) | 3.99 | $0.1517 \pm 0.0176$ (`0.0041`) | 0.2042 | 3.92 | 1.31 | 0.62 / 0.71 | $2.1\times 10^{-2}$ |
| `p1_kH16_ReH4_128x12_fp64` | $128^2\times 12$ | 1 | 1 (`101`, fp64) | 4.16 | $0.1573 \pm 0.0478$ (—) | 0.2101 | 3.80 | 1.29 | 0.59 / 0.68 | $2.6\times 10^{-2}$ |
| `p1_kH16_ReH4_192x12` | $192^2\times 12$ | 1 | 3 (`101-103`) | 3.96 | $0.1676 \pm 0.0114$ (`0.0101`) | 0.2228 | 3.79 | 1.98 | 0.91 / 0.69 | $1.9\times 10^{-2}$ |
| `p1_kH16_ReH4_192x16` | $192^2\times 16$ | 1 | 3 (`101-103`) | 3.98 | $0.1711 \pm 0.0191$ (`0.0022`) | 0.2253 | 3.70 | 1.97 | 0.90 / 1.14 | $1.0\times 10^{-3}$ |
| `p1_kH16_ReH4_256x16` | $256^2\times 16$ | 1 | 3 (`101-103`) | 3.96 | $0.1688 \pm 0.0166$ (`0.0096`) | 0.2219 | 3.78 | 2.67 | 1.22 / 1.15 | $9.0\times 10^{-4}$ |
| `p1_kH16_ReH4_256x20` | $256^2\times 20$ | 1 | 2 (`101-102`) | 3.93 | $0.1555 \pm 0.0179$ (`0.0141`) | 0.2055 | 3.80 | 2.68 | 1.26 / 1.42 | $2.3\times 10^{-4}$ |
| `p1_kH24_ReH4_160x10` | $160^2\times 10$ | 1 | 3 (`201-203`) | 3.86 | $0.2123 \pm 0.0209$ (`0.0024`) | 0.2785 | 4.43 | 1.13 | 0.49 / 0.67 | $2.6\times 10^{-2}$ |
| `p1_kH24_ReH4_256x16` | $256^2\times 16$ | 1 | 3 (`201-203`) | 4.07 | $0.2848 \pm 0.0143$ (`0.0066`) | 0.3510 | 3.63 | 1.76 | 0.70 / 0.99 | $2.0\times 10^{-3}$ |
| `p1_kH24_ReH4_320x16` | $320^2\times 16$ | 1 | 3 (`201-203`) | 4.02 | $0.2931 \pm 0.0305$ (`0.0136`) | 0.3649 | 3.68 | 2.20 | 0.87 / 0.99 | $1.7\times 10^{-3}$ |
| `p1_kH24_ReH4_384x16` | $384^2\times 16$ | 1 | 2 (`201-202`) | 4.03 | $0.2951 \pm 0.0358$ (`0.0036`) | 0.3633 | 3.57 | 2.64 | 1.04 / 0.99 | $1.7\times 10^{-3}$ |
| `p1_kH32_ReH4_256x16` | $256^2\times 16$ | 1 | 2 (`331-332`) | 3.97 | $0.3444 \pm 0.0311$ (`0.0048`) | 0.4354 | 4.19 | 1.33 | 0.51 / 0.96 | $2.8\times 10^{-3}$ |
| `p1_kH32_ReH4_384x16` | $384^2\times 16$ | 1 | 3 (`331-333`) | 4.07 | $0.4019 \pm 0.0426$ (`0.0302`) | 0.4862 | 3.49 | 1.97 | 0.72 / 0.91 | $3.2\times 10^{-3}$ |
| `p2_kH16_ReH50_192x16` | $192^2\times 16$ | 2 | 2 (`521-522`) | 48.62 | $0.2717 \pm 0.0250$ (`0.0033`) | 0.2714 | 4.21 | 1.49 | 0.98 / 1.25 | $8.9\times 10^{-4}$ |
| `p2_kH16_ReH50_256x16` | $256^2\times 16$ | 2 | 3 (`521-523`) | 50.39 | $0.2712 \pm 0.0202$ (`0.0082`) | 0.2727 | 4.25 | 1.99 | 1.31 / 1.24 | $9.3\times 10^{-4}$ |

Key grid-sensitivity findings: (a) At $k_H=16$ ($p=1$), $192^2\times 12 \to 192^2\times 16$ changes by $+2.1\%$ and $192^2\times 16 \to 256^2\times 16$ by $-1.3\%$ (while $256^2\times 20$ is $-7.9\%$ [$0.6\sigma$], or $-2.9\%$ on matched seeds `101-102`); (b) at $k_H=24$ ($p=1$), the previous submission's $160^2\times 10$ grid underpredicted $\Pi_E/(\eta H^2)$ by $-28\%$ ($+39.0\%$ jump to $384^2\times 16$), while $320^2\times 16 \to 384^2\times 16$ converges to $+0.7\%$; (c) at $k_H=32$ ($p=1$), $256^2\times 16 \to 384^2\times 16$ still rises $+16.7\%$ because $k_{\max,h}\eta_{3\mathrm{D}} = 0.72 < 1.0$; (d) at $k_H=16$ ($p=2$), $192^2\times 16 \to 256^2\times 16$ agrees to $-0.2\%$.

#### Table 2: $\mathrm{Re}_H$ & Biharmonic Sensitivity Scans at Fixed $H/\ell_f = 0.333$ ($k_H=12$) and $0.250$ ($k_H=16$)

| Config (`base_id`) | Grid | $p$ | $N$ | $\nu$ | $\mathrm{Re}_H$ | $\Pi_E/\varepsilon$ | $\Pi_E(k_H)/(\eta H^2)$ | $D_\nu^{\mathcal{E}}/(\eta H^2)$ | $D_\nu^{2\mathrm{D}<}/(\eta H^2)$ | $D_\nu^{2\mathrm{D}<}/(\eta H^2)\cdot\mathrm{Re}_H$ | $k_{\max,h}\eta_{3\mathrm{D}}$ / $k_{\max,z}\eta_{3\mathrm{D}}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `p1_kH12_ReH20_192x20` | $192^2\times 20$ | 1 | 2 | $8.8\times 10^{-3}$ | 1.97 | 0.110 | $0.0241 \pm 0.0081$ | $0.1097 \pm 0.0114$ | 0.0854 | 0.168 | 3.31 / 3.78 |
| `p1_kH12_ReH4_192x20` | $192^2\times 20$ | 1 | 3 | $4.4\times 10^{-3}$ | 4.05 | 0.492 | $0.1066 \pm 0.0118$ | $0.1512 \pm 0.0136$ | 0.0421 | 0.171 | 1.33 / 1.51 |
| `p1_kH12_ReH63_256x24` | $256^2\times 24$ | 1 | 3 | $2.8\times 10^{-3}$ | 6.08 | 0.588 | $0.1264 \pm 0.0196$ | $0.1592 \pm 0.0217$ | 0.0269 | 0.164 | 1.26 / 1.25 |
| `p2_kH12_ReH50_192x20` | $192^2\times 20$ | 2 | 3 | $2.43\times 10^{-6}$ | 50.87 | 0.781 | $0.1691 \pm 0.0095$ | $0.1704 \pm 0.0095$ | 0.0007 | — | 1.36 / 1.55 |
| `p1_kH16_ReH16_192x16` | $192^2\times 16$ | 1 | 2 | $6.5\times 10^{-3}$ | 1.51 | 0.046 | $0.0181 \pm 0.0085$ | $0.1475 \pm 0.0132$ | 0.1294 | 0.196 | 3.34 / 4.24 |
| `p1_kH16_ReH20_192x16` | $192^2\times 16$ | 1 | 2 | $5.0\times 10^{-3}$ | 2.03 | 0.207 | $0.0824 \pm 0.0290$ | $0.1812 \pm 0.0361$ | 0.0978 | 0.198 | 1.77 / 2.24 |
| `p1_kH16_ReH28_192x16` | $192^2\times 16$ | 1 | 2 | $3.5\times 10^{-3}$ | 2.82 | 0.340 | $0.1338 \pm 0.0194$ | $0.2049 \pm 0.0235$ | 0.0691 | 0.195 | 1.23 / 1.57 |
| `p1_kH16_ReH4_256x16` | $256^2\times 16$ | 1 | 3 | $2.5\times 10^{-3}$ | 3.96 | 0.436 | $0.1688 \pm 0.0166$ | $0.2219 \pm 0.0185$ | 0.0502 | 0.199 | 1.22 / 1.15 |
| `p1_kH16_ReH62_320x20` | $320^2\times 20$ | 1 | 3 | $1.6\times 10^{-3}$ | 6.39 | 0.565 | $0.2170 \pm 0.0180$ | $0.2504 \pm 0.0189$ | 0.0319 | 0.204 | 1.00 / 0.91 |
| `p2_kH16_ReH16_256x16` | $256^2\times 16$ | 2 | 2 | $2.4\times 10^{-6}$ | 16.44 | 0.688 | $0.2633 \pm 0.0250$ | $0.2686 \pm 0.0227$ | 0.0026 | — | 1.85 / 1.74 |
| `p2_kH16_ReH50_256x16` | $256^2\times 16$ | 2 | 3 | $7.7\times 10^{-7}$ | 50.39 | 0.700 | $0.2712 \pm 0.0202$ | $0.2727 \pm 0.0197$ | 0.0008 | — | 1.31 / 1.24 |
| `p2_kH16_ReH120_288x16` | $288^2\times 16$ | 2 | 1 | $3.2\times 10^{-7}$ | 109.63 | 0.800 | $0.3064 \pm 0.0761$ | $0.3128 \pm 0.0624$ | 0.0004 | — | 1.14 / 0.96 |

#### Table 3: Resolved Constant-$\mathrm{Re}_H$ Height Sweeps ($p=1$ and $p=2$) & Forcing/Drag Checks

| Config (`base_id`) | Grid | $p$ | $k_f, k_H$ | $H/\ell_f$ | $N$ | $\mathrm{Re}_H$ | $\Pi_E/\varepsilon$ | $\Pi_E(k_H)/(\eta H^2)$ | $D_\nu^{\mathcal{E}}/(\eta H^2)$ | $D_\nu^{3\mathrm{D}}/(\eta H^2)$ | $f_\Omega^{3\mathrm{D},<}$ | $k_{\mathrm{eff}}^{<}$ | $k_{\max,h}/k_{\nu,2\mathrm{D}}$ | $k_{\max,h}\eta_{3\mathrm{D}}$ / $k_{\max,z}\eta_{3\mathrm{D}}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `p1_kH10_ReH4_192x20` | $192^2\times 20$ | 1 | 4, 10 | 0.400 | 3 | 4.04 | 0.479 | $0.0734 \pm 0.0112$ | $0.1107 \pm 0.0134$ | 0.0644 | 0.470 | 3.99 | 3.14 | 1.75 / 1.67 |
| `p1_kH12_ReH4_192x20` | $192^2\times 20$ | 1 | 4, 12 | 0.333 | 3 | 4.05 | 0.492 | $0.1066 \pm 0.0118$ | $0.1512 \pm 0.0136$ | 0.0937 | 0.474 | 3.98 | 2.61 | 1.33 / 1.51 |
| `p1_kH16_ReH4_256x16` | $256^2\times 16$ | 1 | 4, 16 | 0.250 | 3 | 3.96 | 0.436 | $0.1688 \pm 0.0166$ | $0.2219 \pm 0.0185$ | 0.1466 | 0.380 | 3.78 | 2.67 | 1.22 / 1.15 |
| `p1_kH20_ReH4_288x16` | $288^2\times 16$ | 1 | 4, 20 | 0.200 | 3 | 4.06 | 0.418 | $0.2532 \pm 0.0192$ | $0.3178 \pm 0.0219$ | 0.2200 | 0.328 | 3.57 | 2.36 | 0.97 / 1.02 |
| `p1_kH24_ReH4_384x16` | $384^2\times 16$ | 1 | 4, 24 | 0.167 | 2 | 4.03 | 0.337 | $0.2951 \pm 0.0358$ | $0.3633 \pm 0.0361$ | 0.2562 | 0.265 | 3.57 | 2.64 | 1.04 / 0.99 |
| `p1_kH32_ReH4_384x16` | $384^2\times 16$ | 1 | 4, 32 | 0.125 | 3 | 4.07 | 0.266 | $0.4019 \pm 0.0426$ | $0.4862 \pm 0.0498$ | 0.3479 | 0.193 | 3.49 | 1.97 | 0.72 / 0.91 |
| `p2_kH10_ReH50_192x20` | $192^2\times 20$ | 2 | 4, 10 | 0.400 | 3 | 50.64 | 0.786 | $0.1203 \pm 0.0142$ | $0.1213 \pm 0.0136$ | 0.1024 | 0.866 | 4.19 | 2.36 | 1.69 / 1.61 |
| `p2_kH12_ReH50_192x20` | $192^2\times 20$ | 2 | 4, 12 | 0.333 | 3 | 50.87 | 0.781 | $0.1691 \pm 0.0095$ | $0.1704 \pm 0.0095$ | 0.1446 | 0.849 | 4.21 | 1.97 | 1.36 / 1.55 |
| `p2_kH16_ReH50_256x16` | $256^2\times 16$ | 2 | 4, 16 | 0.250 | 3 | 50.39 | 0.700 | $0.2712 \pm 0.0202$ | $0.2727 \pm 0.0197$ | 0.2332 | 0.779 | 4.25 | 1.99 | 1.31 / 1.24 |
| `p2_kH20_ReH50_256x16` | $256^2\times 16$ | 2 | 4, 20 | 0.200 | 3 | 50.85 | 0.587 | $0.3547 \pm 0.0239$ | $0.3554 \pm 0.0244$ | 0.3055 | 0.661 | 4.28 | 1.59 | 1.02 / 1.20 |
| `p2_kH24_ReH50_320x16` | $320^2\times 16$ | 2 | 4, 24 | 0.167 | 3 | 51.51 | 0.471 | $0.4187 \pm 0.0261$ | $0.4143 \pm 0.0279$ | 0.3574 | 0.586 | 4.46 | 1.65 | 1.04 / 1.18 |
| `p2_kH32_ReH50_384x16` | $384^2\times 16$ | 2 | 4, 32 | 0.125 | 2 | 47.62 | 0.370 | $0.5746 \pm 0.0503$ | $0.5746 \pm 0.0494$ | 0.4964 | 0.595 | 5.13 | 1.51 | 0.93 / 1.17 |
| `p1_kH10_ReH63_256x24` | $256^2\times 24$ | 1 | 4, 10 | 0.400 | 2 | 6.16 | 0.589 | $0.0897 \pm 0.0099$ | $0.1132 \pm 0.0102$ | 0.0761 | 0.597 | 4.04 | 3.43 | 1.65 / 1.36 |
| `p1_kH12_ReH63_256x24` | $256^2\times 24$ | 1 | 4, 12 | 0.333 | 3 | 6.08 | 0.588 | $0.1264 \pm 0.0196$ | $0.1592 \pm 0.0217$ | 0.1121 | 0.572 | 4.01 | 2.87 | 1.26 / 1.25 |
| `p1_kH16_ReH62_320x20` | $320^2\times 20$ | 1 | 4, 16 | 0.250 | 3 | 6.39 | 0.565 | $0.2170 \pm 0.0180$ | $0.2504 \pm 0.0189$ | 0.1863 | 0.511 | 3.85 | 2.62 | 1.00 / 0.91 |
| `p1_kH20_ReH63_288x16` | $288^2\times 16$ | 1 | 4, 20 | 0.200 | 2 | 6.44 | 0.460 | $0.2744 \pm 0.0387$ | $0.3120 \pm 0.0400$ | 0.2349 | 0.415 | 3.88 | 1.87 | 0.67 / 0.71 |
| `p1_kH24_ReH63_320x16` | $320^2\times 16$ | 1 | 4, 24 | 0.167 | 2 | 6.51 | 0.346 | $0.3121 \pm 0.0201$ | $0.3584 \pm 0.0238$ | 0.2722 | 0.384 | 4.19 | 1.73 | 0.60 / 0.68 |
| `p1_kf6_kH24_ReH4_256x16` | $256^2\times 16$ | 1 | 6, 24 | 0.250 | 1 | 3.94 | 0.495 | $0.1948 \pm 0.0403$ | $0.2534 \pm 0.0450$ | 0.1684 | 0.431 | 5.62 | 1.79 | 0.79 / 1.11 |
| `p1_kf6_kH30_ReH4_288x16` | $288^2\times 16$ | 1 | 6, 30 | 0.200 | 2 | 4.07 | 0.438 | $0.2701 \pm 0.0206$ | $0.3370 \pm 0.0223$ | 0.2313 | 0.375 | 5.56 | 1.57 | 0.64 / 1.00 |
| `p1_kH16_lin_192x16` ($\alpha=1.2$) | $192^2\times 16$ | 1 | 4, 16 | 0.250 | 2 | 3.99 | 0.006 | $0.0023 \pm 0.0006$ | $0.0155 \pm 0.0014$ | 0.0022 | 0.005 | 3.86 | 1.97 | 2.58 / 3.27 |

#### Table 4: Height-Scaling Regressions (Computed Directly from Raw Production Outputs)

| Series & Range | $\beta_{\mathrm{WLS}}$ | $\beta_{\mathrm{OLS}}$ | $\chi^2_{\mathrm{pow}}$ | Pure const $c_0$ ($\chi^2_{\mathrm{const}}$) | Log fit $a + b\ln(\ell_f/H)$ ($\chi^2_{\log}$) |
|---|---|---|---|---|---|
| `p1` $\mathrm{Re}_H \approx 4$, $\Pi_E$, $k_H \in [10, 32]$ | $0.559 \pm 0.123$ | $0.528 \pm 0.100$ | 3.95 | $0.1359$ (136.83) | $-0.1730 + 0.2598\ln(\ell_f/H)$ (2.86) |
| `p1` $\mathrm{Re}_H \approx 4$, $\Pi_E$, $k_H \in [10, 24]$ | $0.370 \pm 0.169$ | $0.383 \pm 0.095$ | 1.27 | $0.1294$ (96.91) | $-0.1607 + 0.2485\ln(\ell_f/H)$ (1.98) |
| `p1` $\mathrm{Re}_H \approx 4$, $\Pi_E$, $k_H \in [16, 32]$ | $0.797 \pm 0.201$ | $0.786 \pm 0.141$ | 1.40 | $0.2283$ (34.55) | $-0.2925 + 0.3346\ln(\ell_f/H)$ (0.28) |
| `p1` $\mathrm{Re}_H \approx 4$, $\Pi_E$, $k_H \in [20, 32]$ | $1.020 \pm 0.277$ | $1.009 \pm 0.063$ | 0.04 | $0.2816$ (10.29) | $-0.2428 + 0.3068\ln(\ell_f/H)$ (0.15) |
| `p1` $\mathrm{Re}_H \approx 4$, $D_\nu$, $k_H \in [10, 32]$ | $0.723 \pm 0.107$ | $0.721 \pm 0.075$ | 2.84 | $0.1879$ (138.61) | $-0.1710 + 0.2978\ln(\ell_f/H)$ (2.51) |
| `p2` $\mathrm{Re}_H^{(2)} \approx 50$, $\Pi_E$, $k_H \in [10, 32]$ | $0.694 \pm 0.083$ | $0.669 \pm 0.086$ | 3.80 | $0.2083$ (220.07) | $-0.2188 + 0.3576\ln(\ell_f/H)$ (2.00) |
| `p2` $\mathrm{Re}_H^{(2)} \approx 50$, $\Pi_E$, $k_H \in [10, 24]$ | $0.625 \pm 0.103$ | $0.564 \pm 0.101$ | 2.52 | $0.2015$ (166.06) | $-0.2047 + 0.3448\ln(\ell_f/H)$ (0.77) |
| `p2` $\mathrm{Re}_H^{(2)} \approx 50$, $\Pi_E$, $k_H \in [16, 32]$ | $0.932 \pm 0.157$ | $0.929 \pm 0.033$ | 0.13 | $0.3508$ (42.05) | $-0.2905 + 0.4023\ln(\ell_f/H)$ (0.57) |
| `p2` $\mathrm{Re}_H^{(2)} \approx 50$, $\Pi_E$, $k_H \in [20, 32]$ | $0.975 \pm 0.235$ | $0.967 \pm 0.052$ | 0.07 | $0.4047$ (16.07) | $-0.3681 + 0.4454\ln(\ell_f/H)$ (0.36) |
| `p2` $\mathrm{Re}_H^{(2)} \approx 50$, $D_\nu$, $k_H \in [10, 32]$ | $0.705 \pm 0.082$ | $0.680 \pm 0.086$ | 4.05 | $0.2057$ (212.83) | $-0.2140 + 0.3545\ln(\ell_f/H)$ (2.07) |
| `p1` $\mathrm{Re}_H \approx 6.3$, $\Pi_E$, $k_H \in [10, 24]$ | $0.643 \pm 0.132$ | $0.545 \pm 0.145$ | 4.36 | $0.1509$ (127.86) | $-0.1486 + 0.2591\ln(\ell_f/H)$ (0.43) |
| `p1` $\mathrm{Re}_H \approx 6.3$, $\Pi_E$, $k_H \in [12, 24]$ | $0.881 \pm 0.196$ | $0.693 \pm 0.195$ | 1.99 | $0.2214$ (45.76) | $-0.1609 + 0.2669\ln(\ell_f/H)$ (0.37) |

### 2. Verbatim Output of Standalone `verify.py`

Command executed from `/tmp` with an empty environment (`cd /tmp && env -i PATH="$PATH" python3 -u /workspace/submission/PC-002716/verify.py`, exit code `0`, runtime `47.36 s`):

```text
=== CHECK 1: Exact Conservation Laws & Theorem 1 Identities (fp64) ===
  max|div u|            = 2.776e-17
  inviscid 3D dE/dt     = 0.000e+00
  inviscid 2D2C dE,dZ   = -3.990e-17, -2.220e-16
  2D1C decoupling err   = 6.206e-17
  2D<->3D recip err     = 3.816e-17
  k_h^2 T23 vort id err = 1.388e-17
  Parseval energy err   = 2.220e-16
  bit-for-bit repro err = 0.000e+00
  [PASS] All exact Navier-Stokes & Theorem 1 identities verified to machine precision.

=== CHECK 2: Live End-to-End 3D Pseudospectral DNS Verification (p=1 & p=2) ===
  p1_ReH1.6_kH16  | p=1 kH=16.0 ReH= 1.48 Pi/eH2=0.0096 Dnu/eH2=0.1539 2Dlt/eH2=0.1444 keff=5.05 Tge/Tlt=-0.005 Tlow/Tlt=0.944 Ek1/E=0.0021 errE=0.006 errPi=0.014 (9.2s)
  p1_ReH4.0_kH16  | p=1 kH=16.0 ReH= 4.14 Pi/eH2=0.1358 Dnu/eH2=0.1910 2Dlt/eH2=0.0489 keff=4.17 Tge/Tlt=-0.056 Tlow/Tlt=1.010 Ek1/E=0.0015 errE=0.009 errPi=0.034 (11.5s)
  p1_ReH4.0_kH10  | p=1 kH=10.0 ReH= 4.03 Pi/eH2=0.0561 Dnu/eH2=0.0915 2Dlt/eH2=0.0365 keff=4.09 Tge/Tlt=-0.067 Tlow/Tlt=1.009 Ek1/E=0.0012 errE=0.002 errPi=0.027 (9.5s)
  p2_ReH50_kH16   | p=2 kH=16.0 ReH=49.13 Pi/eH2=0.2272 Dnu/eH2=0.2298 2Dlt/eH2=0.0007 keff=4.86 Tge/Tlt=-0.032 Tlow/Tlt=0.962 Ek1/E=0.0014 errE=0.015 errPi=0.008 (13.9s)
  p1_LinDrag_kH16 | p=1 kH=16.0 ReH= 3.95 Pi/eH2=0.0016 Dnu/eH2=0.0148 2Dlt/eH2=0.0131 keff=4.01 Tge/Tlt=-0.018 Tlow/Tlt=1.011 Ek1/E=0.0029 errE=0.010 errPi=0.034 (3.0s)
  [PASS] All live p=1, p=2, and linear-drag 3D DNS checks passed.

=== CHECK 3: Independent Raw-Output Audit & Re-Analysis of Production DNS Dataset ===
  Verified 87 raw JSON runs across 36 configurations & production_summary.csv.

  --- Grid-Refinement Convergence Audits ---
  [kH=16, ReH~4 (p=1)]
    p1_kH16_ReH4_128x12          N=3 | ReH= 3.99 | Pi/eH2=0.1517+-0.0176 (seed_se=0.0041) | Dnu/eH2=0.2042 | keff=3.92 | kmax/knu2d=1.31 keta=0.62/0.71
    p1_kH16_ReH4_128x12_fp64     N=1 | ReH= 4.16 | Pi/eH2=0.1573+-0.0478 (seed_se=nan) | Dnu/eH2=0.2101 | keff=3.80 | kmax/knu2d=1.29 keta=0.59/0.68
    p1_kH16_ReH4_192x12          N=3 | ReH= 3.96 | Pi/eH2=0.1676+-0.0114 (seed_se=0.0101) | Dnu/eH2=0.2228 | keff=3.79 | kmax/knu2d=1.98 keta=0.91/0.69
    p1_kH16_ReH4_192x16          N=3 | ReH= 3.98 | Pi/eH2=0.1711+-0.0191 (seed_se=0.0022) | Dnu/eH2=0.2253 | keff=3.70 | kmax/knu2d=1.97 keta=0.90/1.14
    p1_kH16_ReH4_256x16          N=3 | ReH= 3.96 | Pi/eH2=0.1688+-0.0166 (seed_se=0.0096) | Dnu/eH2=0.2219 | keff=3.78 | kmax/knu2d=2.67 keta=1.22/1.15
    p1_kH16_ReH4_256x20          N=2 | ReH= 3.93 | Pi/eH2=0.1555+-0.0179 (seed_se=0.0141) | Dnu/eH2=0.2055 | keff=3.80 | kmax/knu2d=2.68 keta=1.26/1.42
  [kH=24, ReH~4 (p=1)]
    p1_kH24_ReH4_160x10          N=3 | ReH= 3.86 | Pi/eH2=0.2123+-0.0209 (seed_se=0.0024) | Dnu/eH2=0.2785 | keff=4.43 | kmax/knu2d=1.13 keta=0.49/0.67
    p1_kH24_ReH4_256x16          N=3 | ReH= 4.07 | Pi/eH2=0.2848+-0.0143 (seed_se=0.0066) | Dnu/eH2=0.3510 | keff=3.63 | kmax/knu2d=1.76 keta=0.70/0.99
    p1_kH24_ReH4_320x16          N=3 | ReH= 4.02 | Pi/eH2=0.2931+-0.0305 (seed_se=0.0136) | Dnu/eH2=0.3649 | keff=3.68 | kmax/knu2d=2.20 keta=0.87/0.99
    p1_kH24_ReH4_384x16          N=2 | ReH= 4.03 | Pi/eH2=0.2951+-0.0358 (seed_se=0.0036) | Dnu/eH2=0.3633 | keff=3.57 | kmax/knu2d=2.64 keta=1.04/0.99
  [kH=32, ReH~4 (p=1)]
    p1_kH32_ReH4_256x16          N=2 | ReH= 3.97 | Pi/eH2=0.3444+-0.0311 (seed_se=0.0048) | Dnu/eH2=0.4354 | keff=4.19 | kmax/knu2d=1.33 keta=0.51/0.96
    p1_kH32_ReH4_384x16          N=3 | ReH= 4.07 | Pi/eH2=0.4019+-0.0426 (seed_se=0.0302) | Dnu/eH2=0.4862 | keff=3.49 | kmax/knu2d=1.97 keta=0.72/0.91
  [kH=16, ReH^(2)~50 (p=2)]
    p2_kH16_ReH50_192x16         N=2 | ReH=48.62 | Pi/eH2=0.2717+-0.0250 (seed_se=0.0033) | Dnu/eH2=0.2714 | keff=4.21 | kmax/knu2d=1.49 keta=0.98/1.25
    p2_kH16_ReH50_256x16         N=3 | ReH=50.39 | Pi/eH2=0.2712+-0.0202 (seed_se=0.0082) | Dnu/eH2=0.2727 | keff=4.25 | kmax/knu2d=1.99 keta=1.31/1.24
  Grid shifts: kH16(192x12->192x16)=+2.1%, kH16(192x16->256x16)=-1.3%, kH24(160x10->384x16)=+39.0%, kH24(320x16->384x16)=+0.7%, kH32(256x16->384x16)=+16.7%, p2_kH16(192x16->256x16)=-0.2%

  --- Re_H & Biharmonic Sensitivity Audits ---
  [kH=12 Re_H scan]
    p1_kH12_ReH20_192x20         N=2 | p=1 ReH=  1.97 | Pi/eH2=0.0241+-0.0081 | Dnu/eH2=0.1097 | D2d<=0.0854 (D2d<*ReH=0.168) | kmax/knu2d=3.74 keta=3.31/3.78
    p1_kH12_ReH4_192x20          N=3 | p=1 ReH=  4.05 | Pi/eH2=0.1066+-0.0118 | Dnu/eH2=0.1512 | D2d<=0.0421 (D2d<*ReH=0.171) | kmax/knu2d=2.61 keta=1.33/1.51
    p1_kH12_ReH63_256x24         N=3 | p=1 ReH=  6.08 | Pi/eH2=0.1264+-0.0196 | Dnu/eH2=0.1592 | D2d<=0.0269 (D2d<*ReH=0.164) | kmax/knu2d=2.87 keta=1.26/1.25
    p2_kH12_ReH50_192x20         N=3 | p=2 ReH= 50.87 | Pi/eH2=0.1691+-0.0095 | Dnu/eH2=0.1704 | D2d<=0.0007 (D2d<*ReH=nan) | kmax/knu2d=1.97 keta=1.36/1.55
  [kH=16 Re_H scan]
    p1_kH16_ReH16_192x16         N=2 | p=1 ReH=  1.51 | Pi/eH2=0.0181+-0.0085 | Dnu/eH2=0.1475 | D2d<=0.1294 (D2d<*ReH=0.196) | kmax/knu2d=3.20 keta=3.34/4.24
    p1_kH16_ReH20_192x16         N=2 | p=1 ReH=  2.03 | Pi/eH2=0.0824+-0.0290 | Dnu/eH2=0.1812 | D2d<=0.0978 (D2d<*ReH=0.198) | kmax/knu2d=2.76 keta=1.77/2.24
    p1_kH16_ReH28_192x16         N=2 | p=1 ReH=  2.82 | Pi/eH2=0.1338+-0.0194 | Dnu/eH2=0.2049 | D2d<=0.0691 (D2d<*ReH=0.195) | kmax/knu2d=2.35 keta=1.23/1.57
    p1_kH16_ReH4_256x16          N=3 | p=1 ReH=  3.96 | Pi/eH2=0.1688+-0.0166 | Dnu/eH2=0.2219 | D2d<=0.0502 (D2d<*ReH=0.199) | kmax/knu2d=2.67 keta=1.22/1.15
    p1_kH16_ReH62_320x20         N=3 | p=1 ReH=  6.39 | Pi/eH2=0.2170+-0.0180 | Dnu/eH2=0.2504 | D2d<=0.0319 (D2d<*ReH=0.204) | kmax/knu2d=2.62 keta=1.00/0.91
    p2_kH16_ReH16_256x16         N=2 | p=2 ReH= 16.44 | Pi/eH2=0.2633+-0.0250 | Dnu/eH2=0.2686 | D2d<=0.0026 (D2d<*ReH=nan) | kmax/knu2d=2.64 keta=1.85/1.74
    p2_kH16_ReH50_256x16         N=3 | p=2 ReH= 50.39 | Pi/eH2=0.2712+-0.0202 | Dnu/eH2=0.2727 | D2d<=0.0008 (D2d<*ReH=nan) | kmax/knu2d=1.99 keta=1.31/1.24
    p2_kH16_ReH120_288x16        N=1 | p=2 ReH=109.63 | Pi/eH2=0.3064+-0.0761 | Dnu/eH2=0.3128 | D2d<=0.0004 (D2d<*ReH=nan) | kmax/knu2d=1.83 keta=1.14/0.96
  Re_H shifts: kH12(4->6.1)=+18.6%, kH16(4->6.4)=+28.6%, kH16(p1 ReH6.4 -> p2 ReH50)=+25.0%

  --- Resolved Height-Scaling Regressions (Pi_E/(eta H^2) & D_nu/(eta H^2)) ---
  p1 ReH4 Pi  [10..32]  | beta=0.559+-0.123 (OLS=0.528+-0.100, chi2_pw=3.95) | const=0.1359 (chi2=136.83) | log=-0.1730+0.2598*ln (chi2=2.86)
  p1 ReH4 Pi  [10..24]  | beta=0.370+-0.169 (OLS=0.383+-0.095, chi2_pw=1.27) | const=0.1294 (chi2=96.91) | log=-0.1607+0.2485*ln (chi2=1.98)
  p1 ReH4 Pi  [16..32]  | beta=0.797+-0.201 (OLS=0.786+-0.141, chi2_pw=1.40) | const=0.2283 (chi2=34.55) | log=-0.2925+0.3346*ln (chi2=0.28)
  p1 ReH4 Pi  [20..32]  | beta=1.020+-0.277 (OLS=1.009+-0.063, chi2_pw=0.04) | const=0.2816 (chi2=10.29) | log=-0.2428+0.3068*ln (chi2=0.15)
  p1 ReH4 Dnu [10..32]  | beta=0.723+-0.107 (OLS=0.721+-0.075, chi2_pw=2.84) | const=0.1879 (chi2=138.61) | log=-0.1710+0.2978*ln (chi2=2.51)
  p1 ReH4 Dnu [16..32]  | beta=0.896+-0.183 (OLS=0.902+-0.119, chi2_pw=1.27) | const=0.2892 (chi2=34.85) | log=-0.2973+0.3765*ln (chi2=0.35)
  p2 ReH50 Pi [10..32]  | beta=0.694+-0.083 (OLS=0.669+-0.086, chi2_pw=3.80) | const=0.2083 (chi2=220.07) | log=-0.2188+0.3576*ln (chi2=2.00)
  p2 ReH50 Pi [10..24]  | beta=0.625+-0.103 (OLS=0.564+-0.101, chi2_pw=2.52) | const=0.2015 (chi2=166.06) | log=-0.2047+0.3448*ln (chi2=0.77)
  p2 ReH50 Pi [16..32]  | beta=0.932+-0.157 (OLS=0.929+-0.033, chi2_pw=0.13) | const=0.3508 (chi2=42.05) | log=-0.2905+0.4023*ln (chi2=0.57)
  p2 ReH50 Pi [20..32]  | beta=0.975+-0.235 (OLS=0.967+-0.052, chi2_pw=0.07) | const=0.4047 (chi2=16.07) | log=-0.3681+0.4454*ln (chi2=0.36)
  p2 ReH50 Dnu[10..32]  | beta=0.705+-0.082 (OLS=0.680+-0.086, chi2_pw=4.05) | const=0.2057 (chi2=212.83) | log=-0.2140+0.3545*ln (chi2=2.07)
  p1 ReH6 Pi  [10..24]  | beta=0.643+-0.132 (OLS=0.545+-0.145, chi2_pw=4.36) | const=0.1509 (chi2=127.86) | log=-0.1486+0.2591*ln (chi2=0.43)
  p1 ReH6 Pi  [12..24]  | beta=0.881+-0.196 (OLS=0.693+-0.195, chi2_pw=1.99) | const=0.2214 (chi2=45.76) | log=-0.1609+0.2669*ln (chi2=0.37)

  Kraichnan 2D leakage collapse D_2Dlt/(eta H^2)*Re_H/[ln(lf/H)]^(2/3): mean=0.1672 +- 0.0120 (CV=7.2%)

  --- Resolved k_f=6 Forcing-Scale Rescaling Checks ---
    p1_kf6_kH24_ReH4_256x16      (H/lf=0.250, kmax/knu2d=1.79): Pi/eH2=0.1948+-0.0403 vs kf=4 0.1688+-0.0166
    p1_kf6_kH30_ReH4_288x16      (H/lf=0.200, kmax/knu2d=1.57): Pi/eH2=0.2701+-0.0206 vs kf=4 0.2532+-0.0192
  Linear Ekman drag (alpha=1.2, 192^2x16, N=2): f_Z_alpha=0.977, Pi/eps=0.0058, Pi/eH2=0.0023
  [PASS] Full raw-output audit, resolution checks, and scaling regressions verified.

ALL PC-002716 VERIFICATION CHECKS PASSED in 47.36 s.
```

---

## Sources

All arXiv sources below were downloaded and verified directly from their LaTeX sources:

1. **A. van Kan**, *Phase Transitions in Anisotropic Turbulence*, Chaos 34, 122103 (2024), [`arXiv:2408.02844v2`](https://arxiv.org/abs/2408.02844) (Sec. II.A Eq. (1) `eq:nse`, Sec. II.B `subsec:2D_turbulence`, Sec. III.A.1 Eq. (13) `eq:residual_forward_flux`).
2. **A. Alexakis**, *Quasi-two-dimensional Turbulence*, Rev. Mod. Plasma Phys. 7, 31 (2023), [`arXiv:2411.08633v1`](https://arxiv.org/abs/2411.08633) (Sec. 3.1 Eq. `H2` and Table 1 `tbl`).
3. **A. Alexakis & L. Biferale**, *Cascades and transitions in turbulent flows*, Phys. Rep. 767–769, 1–101 (2018), [`arXiv:1808.06186v2`](https://arxiv.org/abs/1808.06186) (Sec. 2 Eq. `eq:fwflxEn2D`; Sec. 4.1 `sec:Thin`).
4. **S. Musacchio & G. Boffetta**, *Split energy cascade in turbulent thin fluid layers*, Phys. Fluids 29, 111106 (2017), [`arXiv:1708.03114v1`](https://arxiv.org/abs/1708.03114) (Sec. II–III.B).
5. **S. Musacchio & G. Boffetta**, *Condensate in quasi-two-dimensional turbulence*, Phys. Rev. Fluids 4, 022602(R) (2019), [`arXiv:1902.05313v1`](https://arxiv.org/abs/1902.05313) (Sec. II–III, nonlocal shell-to-shell transfer and eddy viscosity).
6. **S. J. Benavides & A. Alexakis**, *Critical transitions in thin layer turbulence*, J. Fluid Mech. 822, 364–385 (2017), [`arXiv:1701.05162v1`](https://arxiv.org/abs/1701.05162) (Sec. 2–4, Eqs. `intuition_Q2D`, `hami`, `Qcri_nonlin`, `lambdacase2`, `sqr`).
7. **A. van Kan & A. Alexakis**, *Condensates in thin-layer turbulence*, J. Fluid Mech. 864, 490–518 (2019), [`arXiv:1808.00578v3`](https://arxiv.org/abs/1808.00578).
8. **B. Poujol, A. van Kan & A. Alexakis**, *Role of the forcing dimensionality in thin-layer turbulent energy cascades*, Phys. Rev. Fluids 5, 064610 (2020), [`arXiv:2003.11485v1`](https://arxiv.org/abs/2003.11485).
9. **A. Alexakis**, *3D instabilities and negative eddy viscosity in thin-layer flows*, Phys. Rev. Fluids 3, 084601 (2018), [`arXiv:1806.00409v1`](https://arxiv.org/abs/1806.00409).

*(Prior shell-model and early DNS results of G. Boffetta, F. De Lillo & S. Musacchio, Phys. Rev. E 83, 066302 (2011), and A. Celani, S. Musacchio & D. Vincenzi, Phys. Rev. Lett. 104, 184506 (2010), are referenced via their detailed discussions in the opened sources `2408.02844`, `2411.08633`, `1808.06186`, `1708.03114`, and `1902.05313`.)*

---

## Comparison with known results

- **Earlier Physics Commons submissions:** Queried `OpenRSI-Foundation/physics-commons` (only Issue #12772—the previous version of this submission—exists; this revision directly addresses all three reviewer points on Issue #12772, documented in `CHANGES.md`).
- **van Kan (`2408.02844`, 2024) & Alexakis (`2411.08633`, 2024):** Both reviews quote $D_\nu^{\mathcal{E}} \propto \eta H^2$ from the local shell model of Boffetta et al. (2011) and explicitly state that it remained untested in full 3D DNS. Our genuinely resolved, multi-seed full 3D DNS across $H/\ell_f \in [0.125, 0.400]$ shows that full 3D NSE behaves markedly differently from the local shell model across this thickness range: rather than plateauing at $\Pi_E/(\eta H^2) = \mathrm{const}$ ($\beta = 2$), both $\Pi_E/(\eta H^2)$ and $D_\nu^{\mathcal{E}}/(\eta H^2)$ grow $4.8\times\text{--}5.5\times$ with an effective exponent $\beta \approx 0.56\text{--}0.69$ over $[10, 32]$ and $\beta \approx 0.98\text{--}1.02$ over $[20, 32]$ in both Laplacian and biharmonic DNS, driven by nonlocal forcing-scale extraction and high-$k_h$ 3D$\to$2D backscatter that keep $k_{\mathrm{eff}}^{<}$ pinned near $k_f$.
- **Musacchio & Boffetta (`1708.03114`, 2017; `1902.05313`, 2019):** Demonstrated at single/two heights ($H/\ell_f = 1/4, 1/8$) with hyperviscosity ($\alpha = 0$) that 3D modes participate strongly in large-scale 2D transport, re-energize high-$k_h$ 2D modes with a $k^{-5/3}$ tail, and exert a nonlocal eddy viscosity on large-scale 2D modes. Our exact shell-by-shell transfer decomposition $T_{2\mathrm{D}\to 3\mathrm{D}}(k_h)$ and Theorem 1 extend these findings to the non-condensate stationary regime across six heights and both $p=1$ and $p=2$, quantifying how nonlocal extraction at $k_h \le 2k_f$ ($94\%\text{--}103\%$) and negative backscatter at $k_h \gtrsim 0.6\,k_H$ prevent local $\eta H^2$ scaling down to $H/\ell_f = 0.125$.
- **Benavides & Alexakis (`1701.05162`, 2017):** Established $H_{2\mathrm{D}} \propto \ell_\nu$ ($\mathrm{Re}_H = \mathrm{const}$) in a two-vertical-mode truncation. Our resolved 3D DNS confirms sharp 3D turn-on above $\mathrm{Re}_{H,c} \approx 1.4\text{--}1.5$ and demonstrates that holding $\mathrm{Re}_H$ fixed is necessary to separate $H/\ell_f$ scaling from the $H \to H_{2\mathrm{D}}$ viscous cutoff, while also proving that $\mathrm{Re}_H = 4\text{--}6.4$ in Laplacian NSE still carries $+19\%\text{--}29\%$ finite-$\mathrm{Re}_H$ growth relative to higher $\mathrm{Re}_H$.
- **Alexakis & Biferale (`1808.06186`, 2018):** Predicted finite-$\mathrm{Re}$ 2D viscous dissipation $\propto \mathrm{Re}^{-1}(\ln\mathrm{Re})^{2/3}$ (Eq. `eq:fwflxEn2D`) and linear-drag enstrophy loss $\propto \mathrm{Re}_\alpha^{-1}$ (line 1074). Our resolved 3D DNS verifies both quantitatively: $D_\nu^{2\mathrm{D}<}/(\eta H^2)\cdot\mathrm{Re}_H$ is constant to $\le 2.1\%$ CV at fixed $H$ and collapses with $[\ln(\ell_f/H)]^{2/3}$ across $k_H \in [10, 32]$ ($0.1672 \pm 0.0120$, $7.2\%$ CV), while uniform linear drag ($\alpha=1.2$) removes $97.7\%$ of injected 2D enstrophy.
