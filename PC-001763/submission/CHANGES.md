# Revision Summary for PC-001763 (Issue #12736)

This revision addresses both numbered reviewer requests on issue `#12736`, adds explicit grid- and domain-convergence proofs and independent-solver cross-checks to `verify.py`, and fixes minor citation/wording issues identified during a full audit of `SOLUTION.md`.

---

## Request 1: Grid- and Domain-Converged Non-Neutral Fluid Sweeps (4a, 4b, 4c)

**Reviewer request:**
> Please rerun the non-neutral fluid sweeps (especially 4a at low $\beta_B$ and 4c) on grids shown to be converged and update the tables and conclusions: in our rerun at $\psi=40^\circ$ and $\beta_B=0.12$, going from $N_x=220, L=16$ to $N_x=880, L=8$ changes $\chi(5\%)$ from $0.80$ to $0.32$ and $v(5\%)$ from $1.20$ to $1.02$, and at $60^\circ$ and $\beta_B=0.1$ refining to $N_x=880$ lowers $\chi(5\%)$ from $0.83$ to $0.72$.

### Root Cause Confirmed
We reproduced the reviewer's exact diagnostic findings (`psi=40 deg, beta_B=0.12`: `0.8024 -> 0.3225` and `1.1979 -> 1.0198`; `psi=60 deg, beta_B=0.10`: `0.8320 -> 0.7146` on discrete uniform-grid indices) and traced the error to three compounding factors in the previous uniform-grid explicit RK2 solver:
1. **Severe under-resolution of $\epsilon_{\rm emps} = \lambda_{Di}/\rho_{eB}$ at low $\beta_B$**: at $\beta_B = 0.10\text{–}0.12$, $\epsilon_{\rm emps} = 0.017\text{–}0.020$, whereas the previous grids ($N_x = 220, L = 12\text{–}16$) had $\Delta x = 0.055\text{–}0.073 = (3.2\text{–}3.6)\,\epsilon_{\rm emps}$, smearing the Debye sheath edge across a few cells.
2. **Uninterpolated discrete index selection (`i5 = np.where(q > 0.05)[0][-1]`)**: taking the last grid node with $q > 0.05$ rather than linearly interpolating the $q = 0.05$ crossing stepped deep into the steep Debye sheath whenever $\Delta x \gtrsim \epsilon_{\rm emps}$.
3. **Finite domain length $L$ and finite explicit time-stepping**: at $M_0 = 1.02$, the upstream exponential decay length is $\lambda_{\rm tail} = 3.2\text{–}4.9\,\rho_{eB}$, so $L = 8\text{–}16\,\rho_{eB}$ introduced noticeable upstream truncation error, while explicit CFL steps became prohibitive at fine $\Delta x$.

### Fix Implemented in `verify.py` and `SOLUTION.md`
- Replaced the coarse uniform-grid explicit solver for Suite 4 with a **2nd-order conservative finite-volume Rusanov-Fromm + banded Pseudo-Transient Continuation (PTC)/Newton steady-state solver** on a **uniform-core / geometrically-stretched-tail grid** (`make_core_stretch_grid`), placing 60% of the $N_x = 800$ nodes uniformly across the entire Debye sheath and sheath-edge transition layer ($\Delta x_{5\%}/\epsilon_{\rm emps} < 0.30$ for all $\beta_B \in [0.03, 6.0]$) while smoothly stretching the presheath tail to $L = 40\text{–}145\,\rho_{eB}$.
- Used **linear interpolation** for the $q = (n_e - n_i)/n_e = 5\%$ sheath-edge crossing (in both Suite 4 and Suite 5).
- Verified every fluid solution to steady-state residual $< 10^{-10}$, exact flux conservation error $< 5\times 10^{-5}$, and exact non-neutral Bernoulli invariant error $\le 6.5\times 10^{-4}$.
- Added **Suite 4e** inside `verify.py`, which explicitly checks:
  - Grid refinement $N_x = 400 \to 800 \to 1600$ and domain extension $L \to 1.5 L$ on `psi=40, beta_B=0.12`, `psi=60, beta_B=0.10`, `psi=75, beta_B=0.12`, and `psi=60, beta_B=6.00`: relative changes between $N_x = 800$ and $1600$ are $< 4\times 10^{-5}$ in both $\chi(5\%)$ and $v(5\%)$, and domain-extension changes ($L \to 1.5 L$) are $< 3.5\times 10^{-4}$.
  - An **independent time-dependent uniform-grid explicit RK2 MUSCL-Rusanov cross-check** (`psi=60, beta_B=0.50, L=20, Nx=320`), matching PTC/Newton to $0.23\%$ on $\chi(5\%)$ ($0.5047$ vs. $0.5059$) and $0.01\%$ on $v(5\%)$ ($0.8036$ vs. $0.8035$).
- Added **Suite 5c** inside `verify.py`, confirming kinetic Boris-Poisson resolution sensitivity at `psi=60, beta_B=0.20` (`Nx=240, dt=0.035` vs. `Nx=360, dt=0.025`): $1.8\%$ in $\chi(5\%)$ and $0.2\%$ in $|u_x(5\%)|$.

### Old vs. New Numbers

#### Suite 4a — Fluid Magnetization Sweep ($\psi = 60^\circ, \tau = 0.03, e\phi_w/T_e = 4.0, M_0 = 1.02$)
| $\beta_B$ | Old $x_{5\%}/\lambda_{De}$ | **New $x_{5\%}/\lambda_{De}$** | Old $\chi(5\%)$ | **New $\chi(5\%)$ ($f_{\rm ps}$)** | Old $v(5\%)$ | **New $v(5\%)$** | Old $w_y(5\%)$ | **New $w_y(5\%)$** | Old $v(0), w_z(0)$ | **New $v(0), w_z(0)$** |
|---:|---:|---:|---:|:---:|---:|---:|---:|---:|:---:|:---:|
| 0.05 | *(new)* | **5.716** | *(new)* | **0.7057 (1.05)** | *(new)* | **0.9813** | *(new)* | **$-0.2310$** | *(new)* | **$3.302,\; 1.178$** |
| 0.10 | 5.56 | **5.670** | 0.8320 | **0.6714 (1.00)** | 1.0375 | **0.9482** | $-0.2599$ | **$-0.2277$** | $3.103,\; 1.211$ | **$3.269,\; 1.206$** |
| 0.20 | 5.44 | **5.585** | 0.7178 | **0.6183 (0.91)** | 0.9432 | **0.8991** | $-0.2450$ | **$-0.2176$** | $3.081,\; 1.280$ | **$3.180,\; 1.278$** |
| 0.30 | *(new)* | **5.501** | *(new)* | **0.5753 (0.84)** | *(new)* | **0.8613** | *(new)* | **$-0.2061$** | *(new)* | **$3.064,\; 1.369$** |
| 0.50 | 5.22 | **5.331** | 0.5503 | **0.5059 (0.72)** | 0.8179 | **0.8035** | $-0.1988$ | **$-0.1825$** | $2.729,\; 1.593$ | **$2.767,\; 1.602$** |
| 1.00 | 4.87 | **4.891** | 0.3882 | **0.3837 (0.52)** | 0.7113 | **0.7111** | $-0.1353$ | **$-0.1317$** | $1.944,\; 2.280$ | **$1.952,\; 2.300$** |
| 2.00 | 4.38 | **4.386** | 0.2441 | **0.2478 (0.29)** | 0.6181 | **0.6207** | $-0.0716$ | **$-0.0702$** | $1.690,\; 2.736$ | **$1.700,\; 2.751$** |
| 3.00 | *(new)* | **4.246** | *(new)* | **0.1853 (0.19)** | *(new)* | **0.5831** | *(new)* | **$-0.0433$** | *(new)* | **$1.681,\; 2.825$** |
| 6.00 | *(new)* | **4.142** | *(new)* | **0.1197 (0.08)** | *(new)* | **0.5461** | *(new)* | **$-0.0180$** | *(new)* | **$1.670,\; 2.871$** |

#### Suite 4b — Bias Independence ($\beta_B = 1.0, \psi = 60^\circ, \tau = 0.03$)
| $e\phi_w/T_e$ | Old $\chi(5\%)$ | **New $\chi(5\%)$** | Old $v(5\%)$ | **New $v(5\%)$** | Old $x_{5\%}/\rho_{eB}$ | **New $x_{5\%}/\rho_{eB}$** |
|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | 0.3946 | **0.3837** | 0.7142 | **0.7111** | 1.81 | **1.84** |
| 4.0 | 0.4262 | **0.3837** | 0.7234 | **0.7111** | 4.82 | **4.82** |
| 10.0 | 0.4161 | **0.3838** | 0.7206 | **0.7112** | 7.74 | **7.83** |

*(Sheath-edge invariance over a $20\times$ bias sweep improved from $\sim 8\%$ coarse-grid noise to $< 0.03\%$.)*

#### Suite 4c — Angle Sweep ($\beta_B = 0.12$, plus new deep-Regime-I check $\beta_B = 0.03$)
| $\psi$ (deg) | $\chi_{\rm qn}$ | Old $\chi(5\%)$ | **New $\chi(5\%)$ ($\beta_B=0.12$)** | **$\chi(5\%)$ ($\beta_B=0.03$)** | Old $v(5\%)$ | **New $v(5\%)$ ($\beta_B=0.12$)** | **$v(5\%)$ ($\beta_B=0.03$)** | $w_{z,\rm qn}$ | Old $w_z(5\%)$ | **New $w_z(5\%)$ ($\beta_B=0.12$)** | Old $x_{5\%}/\lambda_{De}$ | **New $x_{5\%}/\lambda_{De}$** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 40 | 0.2467 | 0.8024 | **0.3082** | **0.3260** | 1.1979 | **1.0102** | **1.0284** | 0.7286 | 0.7460 | **0.7302** | 4.33 | **4.651** |
| 60 | 0.6733 | 0.8104 | **0.6596** | **0.7227** | 1.0252 | **0.9371** | **0.9981** | 1.1552 | 1.1640 | **1.1537** | 5.56 | **5.653** |
| 75 | 1.3318 | 1.2584 | **1.1658** | **1.3189** | 0.8548 | **0.8047** | **0.9378** | 1.5351 | 1.5140 | **1.5229** | 7.41 | **7.521** |

- **Physical clarification added to `SOLUTION.md`**:
  1. In the unmagnetized ($\beta_B \to 0$) Bohm-entry limit ($v = 1$, where $dn_e/d\chi = dn_i/d\chi$ so $q$ grows quadratically in $\Delta\chi$), the operational $q = 5\%$ contour sits at $\Delta\chi_{\rm unmag}(5\%) = +0.0895$ and $v_{\rm unmag}(5\%) = 1.0389$ (at $\tau = 0.03$), explaining why converged low-$\beta_B$ runs at $\psi = 40^\circ$ give $\chi(5\%) = 0.3082\text{–}0.3260 > \chi_{\rm qn} = 0.2467$ and $v(5\%) = 1.010\text{–}1.028$.
  2. At grazing angles ($\psi = 75^\circ$), presheath density depletion $\sim \cos\psi$ increases the local sheath-edge magnetization to $\beta_{B,s} = \beta_B/\sqrt{\cos\psi}$ ($0.236$ at $\beta_B = 0.12$), pulling $v(5\%)$ down to $0.8047$; lowering $\beta_B$ to $0.03$ ($\beta_{B,s} = 0.059$) recovers $v(5\%) = 0.9378$ and $\chi(5\%) = 1.3189$ (within $1.0\%$ of $\chi_{\rm qn} = 1.3318$).

#### Suite 5a & 5b — Kinetic Boris-Orbit Poisson (Updated with Linearly Interpolated $q = 5\%$, $N_x = 240$, $dt\omega_{ce} = 0.035$, Extended to $\beta_B = 6.0$ in Regime III)
| $\beta_B$ ($\psi=60^\circ$) | Old $x_{5\%}/\lambda_{De}$ | **New $x_{5\%}/\lambda_{De}$** | Old $\chi(5\%)$ | **New $\chi(5\%)$** | Old $|u_x(5\%)|$ | **New $|u_x(5\%)|$** | Old $u_y(5\%)$ | **New $u_y(5\%)$** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.20 | 4.69 | **4.67** | 0.5841 | **0.6015** | 0.8212 | **0.8282** | $-0.4336$ | **$-0.4378$** |
| 0.50 | 4.31 | **4.34** | 0.4331 | **0.4245** | 0.6958 | **0.6954** | $-0.3458$ | **$-0.3431$** |
| 1.00 | 3.94 | **3.93** | 0.2577 | **0.2617** | 0.5731 | **0.5833** | $-0.2153$ | **$-0.2439$** |
| 2.00 | 3.58 | **3.62** | 0.1458 | **0.1294** | 0.5045 | **0.5113** | $-0.0789$ | **$-0.0999$** |
| 4.00 | 3.49 | **3.49** | 0.0753 | **0.0732** | 0.4778 | **0.4819** | $-0.0296$ | **$-0.0286$** |
| 6.00 | *(new)* | **3.46** | *(new)* | **0.0648** | *(new)* | **0.4778** | *(new)* | **$-0.0073$** |

*(In Suite 5b at $\beta_B = 0.20$, upgrading grazing-angle $\psi = 82^\circ$ gyro-phase/velocity quadrature to $24\times 18\times 24$ reduces its Poisson residual $28\times$ from $4.6\times 10^{-3}$ to $1.7\times 10^{-4}$ [matching all other angles $< 3\times 10^{-4}$], updating $\chi(5\%)$ across $\psi = 20^\circ\text{–}82^\circ$ from $0.1606\text{–}1.1477$ to $0.1517\text{–}1.0590$ and $d_{80}/(\rho_e\sin\psi)$ at $60^\circ, 75^\circ, 82^\circ$ from $1.469, 1.666, 1.654$ to $1.470, 1.668, 1.698$.)*

---

## Request 2: Consistent Three-Regime Magnetization Classification

**Reviewer request:**
> Please make the three magnetization regimes consistent: the text gives $\beta_B \ll 1$, $\beta_B$ from about $1$ up to well below $\sqrt{1+1/\tau}$, and $\epsilon \gtrsim 0.35\text{–}1$ (equated with $\beta_B \gtrsim \sqrt{1+1/\tau}$), while `verify.py` and the table use $\beta_B < 0.3$ and then $\epsilon < 0.35$, so $\beta_B = 0.624$ appears as both II and III, $\beta_B = 0.697$ as II, and helium at $\beta_B = 2.79$ as III although $\sqrt{1+1/\tau}$ is about $5.9$.

### Fix Implemented Consistently Across Text, `verify.py`, and All Tables
We unified the three regimes under a single, algebraically equivalent classification enforced by `classify_regime(beta_B, tau)` in `verify.py` (which explicitly asserts equivalence of the $(\beta_B, \tau)$ and $(\beta_B, \epsilon_{\rm emps})$ forms for every test case) and used verbatim throughout `SOLUTION.md`:

- **Regime I**: $\beta_B < 0.3$ (automatically implies $\epsilon_{\rm emps} < 0.3/\sqrt{1+1/\tau} < 0.3 \ll 1$ for all $\tau > 0$). Because moderate-bias electron Debye sheaths have thickness $l_s \approx (4\text{–}6)\,\lambda_{De}$, $l_s/\rho_{eB}$ reaches $O(1)$ near $\beta_B \approx 0.3$ rather than $\beta_B = 1$.
- **Regime II**: $0.3 \le \beta_B < \sqrt{1 + 1/\tau} \;\Longleftrightarrow\; \beta_B \ge 0.3 \text{ and } \epsilon_{\rm emps} < 1$.
- **Regime III**: $\beta_B \ge \sqrt{1 + 1/\tau} \;\Longleftrightarrow\; \epsilon_{\rm emps} \ge 1$.

Because $\sqrt{1 + 1/\tau} > 1 > 0.3$ for every $\tau > 0$, these three regimes are strictly ordered, mutually exclusive, and identical in both $\beta_B$ and $\epsilon_{\rm emps}$ form. We also explicitly note that both boundaries are smooth crossovers rather than sharp phase transitions, and we added **Suite 4d** ($\tau = 1.0$) to verify the Regime II $\to$ III boundary directly across temperature ratios:
- At **Tokamak Divertor D** ($\tau = 1.0, \beta_B = 0.624, \epsilon_{\rm emps} = 0.441 < 1$): converged fluid-Poisson gives $\chi(5\%) = 0.3734$, retaining $f_{\rm ps} = 39\%$ of the presheath potential drop above $\chi_{\rm 1D}(5\%) = 0.1846$ with $v(0)/w_z(0) = 1.054 \ne \cot 60^\circ = 0.577$ — directly confirming **Regime II** (not III).
- At **Tokamak SOL D** ($\tau = 1.0, \beta_B = 2.00, \epsilon_{\rm emps} = 1.414 > 1$) and **low-$\tau$ Regime III** ($\tau = 0.03, \beta_B = 6.00, \epsilon_{\rm emps} = 1.024 > 1$): $f_{\rm ps}$ drops to $0.07$ and $0.08$ ($< 10\%$), confirming **Regime III** at $\epsilon_{\rm emps} \ge 1$ in both $\tau = 0.03$ and $\tau = 1.0$.

### Suite 1 Table — Old vs. New Classifications
| Plasma case | $\beta_B$ | $\sqrt{1+1/\tau}$ | $\epsilon_{\rm emps}$ | Old Regime | **New Regime** |
|---|---:|---:|---:|:---:|:---:|
| Scheiner 2015 He, $10\text{ G}$ | 0.139 | 5.930 | 0.0235 | I | **I** |
| Scheiner 2015 He, $50\text{ G}$ | 0.697 | 5.930 | 0.1176 | II | **II** |
| Scheiner 2015 He, $200\text{ G}$ | 2.789 | 5.930 | 0.4702 | III | **II** *(since $2.789 < 5.930, \epsilon < 1$)* |
| Scheiner 2015 He, $500\text{ G}$ | 6.971 | 5.930 | 1.1756 | *(added)* | **III** *(since $6.971 \ge 5.930, \epsilon \ge 1$)* |
| Lab Ar ICP, $50\text{ G}$ | 0.156 | 6.403 | 0.0243 | I | **I** |
| Lab Ar ICP, $200\text{ G}$ | 0.624 | 6.403 | 0.0974 | II | **II** |
| Lab Ar ICP, $1000\text{ G}$ | 3.118 | 6.403 | 0.4869 | III | **II** *(since $3.118 < 6.403, \epsilon < 1$)* |
| Lab Ar ICP, $2500\text{ G}$ | 7.794 | 6.403 | 1.2172 | *(added)* | **III** *(since $7.794 \ge 6.403, \epsilon \ge 1$)* |
| Tokamak Div D, $10^{20}, 2\text{ T}$ | 0.624 | 1.414 | 0.4409 | III | **II** *(since $0.624 < 1.414, \epsilon < 1$; verified $f_{\rm ps}=0.39$)* |
| Tokamak SOL D, $10^{19}, 2\text{ T}$ | 1.972 | 1.414 | 1.3943 | III | **III** *(since $1.972 \ge 1.414, \epsilon \ge 1$; verified $f_{\rm ps}=0.07$)* |

---

## Additional Audit Fixes & Caveats
1. **Citation section corrections** (verified by opening the LaTeX e-print sources):
   - Baalrud et al. (2020, `arXiv:1911.06424`) reviews unmagnetized electron sheaths/presheaths in **§4** (corrected from §3, which covers ion sheaths) and global area balance $\alpha_e A_E/A_W < \sqrt{2.3\,m_e/m_i}$ in **§2.1**.
   - Geraldini, Parra & Militello (2019, `arXiv:1907.09421`) presents Chodura's fluid ODE in **Appendix C** (corrected from Appendix B).
   - Updated the Physics Commons GitHub search note to reflect `total_count: 1` (issue `#12736`, the prior submission being revised here; 0 other submissions).
2. **Precision / wording audit**:
   - Qualified "exact" claims appropriately throughout `SOLUTION.md` (e.g., reflecting-wall $\phi_w \to \infty$ limit for the Maxwell–Boltzmann ion Vlasov solution, asymptotic $\tau \to 0$ undistorted-orbit limit for the closed-form kinetic helix-scraping integral, leading-order $O(\chi^3)$ algebraic far tail for fluid $M_0 = 1$, and Monte Carlo Boris-orbit verification in Suite 6).
3. **Caveats retained**:
   - While Suite 4 fluid results are now converged to $< 0.04\%$ in $h$ and $L$, Suite 5 kinetic Boris-orbit Poisson runs carry a $\sim 1\text{–}2\%$ spatial/particle discretization uncertainty (explicitly measured in Suite 5c: $1.8\%$ in $\chi(5\%)$ and $0.2\%$ in $|u_x(5\%)|$).
   - 2D/3D finite-electrode effects ($a \lesssim \rho_{eB}$), kinetic instabilities, and secondary electron emission remain outside our steady 1D-3V model.
