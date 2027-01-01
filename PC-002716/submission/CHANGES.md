# Revision Summary for PC-002716 (Issue #12772)

This revision addresses all three numbered reviewer requests on Issue #12772 by executing an **87-run** (36-configuration) genuinely resolved, multi-seed 3D pseudospectral DNS campaign (grids up to $384^2\times 16$, $k_{\max,h} \ge 1.49\text{--}3.74\,k_{\nu,2\mathrm{D}}$, $N_z = 16\text{--}24$), packaging all production code and raw outputs, and revising every height-scaling, convergence, and mechanistic claim strictly to match what the resolved data support.

---

## Request 1: Revise the height-scaling result (`beta = 1.58` and preference for the log-corrected law) or support it with genuinely resolved multi-seed runs

### Root Cause Diagnosed
- In the previous submission, $k_{\nu,2\mathrm{D}} \equiv (\eta/\nu^3)^{1/6} \approx 63$ at `ReH4_kH32`, $\approx 60$ at `ReH6_kH24`, and $\approx 59$ at `kf6_kH30` exceeded the dealiased horizontal cutoff $k_{\max,h} = 53$ on the $160^2$ grid, and even at `ReH4_kH24` ($160^2\times 10$) the 3D Kolmogorov cutoff was severely under-resolved ($k_{\max,h}\eta_{3\mathrm{D}} = 0.49$, $n_{z,\max} = 3$).
- Refining $k_H = 24, \mathrm{Re}_H \approx 4$ from $160^2\times 10$ to $256^2\times 16 \to 320^2\times 16 \to 384^2\times 16$ ($k_{\max,h}=127 = 2.64\,k_{\nu,2\mathrm{D}}$, $k_{\max}\eta_{3\mathrm{D}} = 1.04/0.99$) raises $\Pi_E(k_H)/(\eta H^2)$ from $0.2123 \pm 0.0209$ ($160^2\times 10$, 3 seeds) to $0.2848 \pm 0.0143 \to 0.2931 \pm 0.0305 \to 0.2951 \pm 0.0358$ (**$+39.0\%$**), while $k_{\mathrm{eff}}^{<}$ drops from $4.43$ to $3.57$.
- Refining $k_H = 32, \mathrm{Re}_H \approx 4$ from the previous $160^2\times 8$ ($0.2528$, $k_{\mathrm{eff}}^{<} = 6.02$) to $256^2\times 16$ ($0.3444 \pm 0.0311$, $k_{\mathrm{eff}}^{<}=4.19$) and $384^2\times 16$ ($0.4019 \pm 0.0426$, $k_{\max,h}=127 = 1.97\,k_{\nu,2\mathrm{D}}$, $k_{\mathrm{eff}}^{<}=3.49$) increases $\Pi_E/(\eta H^2)$ by **$+59\%$** over the old $160^2\times 8$ run.
- Thus, both the previous stiffening to $\beta = 1.58 \pm 0.22$ and the apparent detachment $k_{\mathrm{eff}}^{<} = 6.02$ (and flat $k_h^2 T_{2\mathrm{D}\to 3\mathrm{D}}$ plateau) were **under-resolution artifacts**.

### Revised Conclusions & Exact Old vs. New Numbers
- **Withdrew** the previous claims of $\beta = 1.58 \pm 0.22$ on $k_H \in [20, 32]$, $k_{\mathrm{eff}}^{<}$ detachment from $k_f$, and statistical preference for the log-corrected law $\eta H^2\ln(\ell_f/H)$ over a sub-quadratic power law.
- Replaced single-seed 6-block error bars with multi-seed ensembles ($N=2\text{--}3$ independent RNG seeds per configuration) using conservative uncertainties $\sigma = \max(\sigma_{\mathrm{seed}}, \sigma_{\mathrm{ACF}})$ plus unweighted OLS fits.
- Reported BOTH full-range ($k_H \in [10, 32]$) and restricted-range ($[10, 24]$, $[16, 32]$, $[20, 32]$) fits for both Laplacian ($p=1$) and fully resolved biharmonic ($p=2$, where $k_{\max,h}\eta_{3\mathrm{D}} \ge 0.93$, $k_{\max,z}\eta_{3\mathrm{D}} \ge 1.17$ at every height):

| Quantity / Fit | Previous Submission (Under-Resolved, Single Seed) | Revised Submission (Resolved Multi-Seed, up to $384^2\times 16$) |
|---|---|---|
| `p1` $\mathrm{Re}_H \approx 4$, $k_H=10$ | $0.0689 \pm 0.0139$ ($128^2\times 12$) | $0.0734 \pm 0.0112$ ($192^2\times 20$, $N=3$) |
| `p1` $\mathrm{Re}_H \approx 4$, $k_H=12$ | $0.0912 \pm 0.0108$ ($128^2\times 12$) | $0.1066 \pm 0.0118$ ($192^2\times 20$, $N=3$) |
| `p1` $\mathrm{Re}_H \approx 4$, $k_H=16$ | $0.1457 \pm 0.0277$ ($160^2\times 12$) | $0.1688 \pm 0.0166$ ($256^2\times 16$, $N=3$) |
| `p1` $\mathrm{Re}_H \approx 4$, $k_H=20$ | $0.2053 \pm 0.0169$ ($160^2\times 10$) | $0.2532 \pm 0.0192$ ($288^2\times 16$, $N=3$) |
| `p1` $\mathrm{Re}_H \approx 4$, $k_H=24$ | $0.2386 \pm 0.0277$ ($160^2\times 10$) | $0.2951 \pm 0.0358$ ($384^2\times 16$, $N=2$; $320^2\times 16$: $0.2931 \pm 0.0305$) |
| `p1` $\mathrm{Re}_H \approx 4$, $k_H=32$ | $0.2528 \pm 0.0160$ ($160^2\times 8$, $k_{\max} < k_\nu$) | $0.4019 \pm 0.0426$ ($384^2\times 16$, $N=3$, $k_{\max}=127 = 1.97\,k_\nu$) |
| `p1` $\beta$ full range $[10, 32]$ | $1.005 \pm 0.111$ (only in `verify.py`) | **$0.559 \pm 0.123$** (OLS $0.528 \pm 0.100$) |
| `p1` $\beta$ strictly $k_{\max}\eta_{3\mathrm{D}} \ge 0.97$ $[10, 24]$ | $0.53 \pm 0.19$ (reviewer recomputed) | **$0.370 \pm 0.169$** (OLS $0.383 \pm 0.095$) |
| `p1` $\beta$ thin $[16, 32]$ | $1.455 \pm 0.190$ | **$0.797 \pm 0.201$** (OLS $0.786 \pm 0.141$) |
| `p1` $\beta$ thinnest $[20, 32]$ | $1.580 \pm 0.217$ | **$1.020 \pm 0.277$** (OLS $1.009 \pm 0.063$) |
| `p1` $k_{\mathrm{eff}}^{<}$ at $k_H=32$ | $6.02$ (claimed detachment from $k_f=4$) | **$3.49$** (remains pinned $\le k_f = 4$) |
| `p2` $\mathrm{Re}_H^{(2)} \approx 50$ $[10, 32]$ | $k_H=32$ excluded ($k_\nu > k_{\max}$) | **$0.1203 \to 0.5746$**, $\beta = 0.694 \pm 0.083$ ($[16, 32]$: $0.932 \pm 0.157$, $\chi^2_{\mathrm{pow}}=0.13 < \chi^2_{\log}=0.57$) |
| Log-corrected law preference | Claimed strongly preferred | **Withdrawn:** sub-quadratic power law ($\beta \approx 0.8\text{--}1.0$ on $[16,32]$) fits as well or better, log fit requires negative intercept ($a \approx -0.17$ to $-0.37$), and $k_h^2 T_{2\mathrm{D}\to 3\mathrm{D}}(k_h)$ has no plateau |
| `p1` $\mathrm{Re}_H \approx 6.3$, $k_H=24$ (`ReH6_kH24`) | $0.2411 \pm 0.0280$ ($160^2\times 10$, $k_{\max}=53 < k_\nu=60$) | **$0.3121 \pm 0.0201$** ($320^2\times 16$, $N=2$, $k_{\max}=106 = 1.73\,k_\nu$; $\beta[10,24]=0.643 \pm 0.132$, $\beta[12,24]=0.881 \pm 0.196$) |
| `p1` `kf6_kH30` ($H/\ell_f=0.200$) | $0.1948 \pm 0.0114$ ($160^2\times 8$, $k_{\max}=53 < k_\nu=59$, $k_{\mathrm{eff}}^{<}=7.04$) | **$0.2701 \pm 0.0206$** ($288^2\times 16$, $N=2$, $k_{\max}=95 = 1.57\,k_\nu$, $k_{\mathrm{eff}}^{<}=5.56$; matches $k_f=4$ $0.2532 \pm 0.0192$ within $0.6\sigma$) |

---

## Request 2: Correct or withdraw the convergence claims not supported by the previous tables

Every unsupported convergence claim was audited with multi-seed resolution ladders, multi-height $\mathrm{Re}_H$ scans, and biharmonic comparisons, and narrowed strictly to what the data demonstrate:

| Convergence Check | Previous Claim / Table | Revised Multi-Seed Resolved Measurement & Honest Conclusion |
|---|---|---|
| $k_H=16, \mathrm{Re}_H \approx 4$ grid refinement | Claimed "$< 7\%$ sensitivity" despite $192^2\times 12$ ($0.163$) $\to 192^2\times 16$ ($0.187$) being $+14.7\%$ | Multi-seed ($N=3$): $128^2\times 12$ ($0.1517 \pm 0.0176$; `fp64` $0.1573$), $192^2\times 12$ ($0.1676 \pm 0.0114$), $192^2\times 16$ ($0.1711 \pm 0.0191$, **$+2.1\%$**), $256^2\times 16$ ($0.1688 \pm 0.0166$, **$-1.3\%$**), $256^2\times 20$ ($0.1555 \pm 0.0179$, $-7.9\%$ [$0.6\sigma$], $-2.9\%$ on matched seeds). Previous $+15\%$ jump was single-seed noise; converged within statistical error once $k_{\max}\eta_{3\mathrm{D}} \gtrsim 0.9$. |
| $k_H=24, \mathrm{Re}_H \approx 4$ grid refinement | Not tested | $160^2\times 10$ ($0.2123 \pm 0.0209$) $\to 256^2\times 16$ ($0.2848 \pm 0.0143$, **$+34.2\%$**) $\to 320^2\times 16$ ($0.2931 \pm 0.0305$, **$+2.9\%$**) $\to 384^2\times 16$ ($0.2951 \pm 0.0358$, **$+0.7\%$**). Converged from $320^2 \to 384^2$, exposing $-28\%$ coarse-grid bias at $160^2\times 10$. |
| $k_H=32, \mathrm{Re}_H \approx 4$ ($p=1$) grid refinement | Not tested ($160^2\times 8$ had $k_{\max} < k_\nu$) | $256^2\times 16$ ($0.3444 \pm 0.0311$) $\to 384^2\times 16$ ($0.4019 \pm 0.0426$, **$+16.7\%$**). **Explicitly flagged as NOT yet fully grid-converged** because $k_{\max,h}\eta_{3\mathrm{D}} = 0.72 < 1.0$. |
| $k_H=16, \mathrm{Re}_H^{(2)} \approx 50$ ($p=2$) grid refinement | Not tested | $192^2\times 16$ ($0.2717 \pm 0.0250$) $\to 256^2\times 16$ ($0.2712 \pm 0.0202$, **$-0.2\%$**). Tightly converged. |
| $k_H=12$ $\mathrm{Re}_H$ dependence ($p=1$) | Rose $+58\%$ ($0.091 \to 0.144$) between $\mathrm{Re}_H=3.9$ and $6.4$ | Resolved multi-seed: $\mathrm{Re}_H=1.97$ ($0.0241 \pm 0.0081$) $\to 4.05$ ($0.1066 \pm 0.0118$) $\to 6.08$ ($0.1264 \pm 0.0196$, **$+18.6\%$**), vs biharmonic $\mathrm{Re}_H^{(2)}=50.9$ ($0.1691 \pm 0.0095$, **$+33.8\%$**). **Withdrew $\mathrm{Re}_H$-saturation claim.** |
| $k_H=16$ $\mathrm{Re}_H$ & biharmonic comparison | Claimed $\mathrm{Re}_H$ saturation ($0.163 \to 0.172$) vs biharmonic $0.225$ ($+31\%$) | Resolved $320^2\times 20$ at $\mathrm{Re}_H=6.39$ jumps to **$0.2170 \pm 0.0180$** (**$+28.6\%$** above $\mathrm{Re}_H=3.96$ `0.1688`, proving previous $160^2\times 12$ value `0.172` was under-resolution-choked!). Resolved biharmonic ($256^2\times 16$) reaches $0.2633 \pm 0.0250$ ($\mathrm{Re}_H^{(2)}=16.4$) and $0.2712 \pm 0.0202$ ($\mathrm{Re}_H^{(2)}=50.4$, $+25.0\%$ above Laplacian $\mathrm{Re}_H=6.39$, $+3.0\%$ within $p=2$). **Withdrew Laplacian $\mathrm{Re}_H$-saturation claim**; retained only the quantitative $1/\mathrm{Re}_H$ scaling of 2D viscous leakage ($D_\nu^{2\mathrm{D}<}/(\eta H^2)\cdot\mathrm{Re}_H = 0.195\text{--}0.204$ at $k_H=16$, $1.7\%$ CV). |
| $k_H=16$ biharmonic $\mathrm{Re}_H^{(2)} = 16 \to 50 \to 110$ | Single $\mathrm{Re}_H^{(2)}=50.6$ (`0.225` on $160^2\times 12$) | Resolved $256^2\times 16$ / $288^2\times 16$: $0.2633 \pm 0.0250$ ($\mathrm{Re}_H^{(2)}=16.4$) $\to 0.2712 \pm 0.0202$ ($\mathrm{Re}_H^{(2)}=50.4$, $+3.0\%$) $\to 0.3064 \pm 0.0761$ ($\mathrm{Re}_H^{(2)}=109.6$, $+0.45\sigma$, $D_\nu^{2\mathrm{D}<} = 0.0004$). |

---

## Request 3: Add production run scripts and raw outputs (with parameters and seeds) and eliminate hardcoded dataset refits in `verify.py`

Added the complete, self-contained production pipeline and raw data archive in `/workspace/submission/PC-002716/` (all Python 3 stdlib + `numpy` + `scipy` ONLY, zero network access):
1. `thin_layer_dns.py`: Reusable 3D incompressible pseudospectral NSE solver supporting both Laplacian ($p=1$) and biharmonic ($p=2$) viscosity, hypoviscous (`hypo2`) and linear Ekman (`linear`) drag, `fp32`/`fp64` stepping with `fp64` spectral/flux/transfer diagnostics.
2. `run_production.py`: Reproducible multi-seed production driver encoding every run's exact grid $(N_x, N_y, N_z)$, $p$, $k_f$, $k_H$, $\nu$, drag type/$\alpha$, RNG seed, $t_{\mathrm{eq}}$, $t_{\mathrm{avg}}$, and precision across all grid-refinement, $\mathrm{Re}_H$-scan, height-sweep, biharmonic, forcing-scale, and linear-drag ensembles.
3. `data/` (`*.json` + `data/production_summary.csv`): Complete raw outputs for every production run, including exact parameters, seed, resolution metrics, full stationary time series, averaged spectra ($T_{2\mathrm{D}\to 3\mathrm{D}}(k_h)$, $\Pi_E(k)$, $E_{2\mathrm{D}}(k_h)$, $E_{3\mathrm{D}}(k_h)$, $E_z(n_z)$), and summary budgets.
4. `verify.py`: Completely replaced hardcoded dataset arrays with live loading and independent recomputation from `data/*.json` and `data/production_summary.csv` (re-averaging raw time series, re-evaluating Theorem 1 identities, autocorrelation-corrected & multi-seed SEs, resolution ratios, grid/$\mathrm{Re}_H$ shifts, and all height-scaling regressions), alongside exact `fp64` conservation/Theorem 1 checks and live end-to-end $p=1$, $p=2$, and linear-drag 3D DNS spot checks (completing cleanly in $< 5$ min from `/tmp` with an empty environment).
