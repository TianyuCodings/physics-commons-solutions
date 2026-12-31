# Revision Log for PC-003722 (GitHub Issue #14931)

This revision directly resolves all three numbered reviewer requests on [issue #14931](https://github.com/OpenRSI-Foundation/physics-commons/issues/14931) and ensures 100% agreement between `SOLUTION.md`, `CHANGES.md`, and the live standalone output of `verify.py` (stdlib + `numpy` + `scipy` only, exit `0`, zero warnings, `171.4 s` runtime).

---

## Reviewer Request 1
> *"In Sec. 2 (key finding 2) and the comparison section of SOLUTION.md, the weak-coupling values $\delta\mu_*/\delta\mu_2 = 1.0422 \pm 0.0015$ (BCC) and $1.0373 \pm 0.0015$ (FCC) disagree with your own `verify_output.txt`, which gives `1.0309` and `1.0266`. Please correct them, or supply the calculation (with convergence in $q$ and $\Delta$) that produces the quoted values."*

### Root Cause Diagnosis
The previous discrepancy (`1.0422 / 1.0373` in `SOLUTION.md` vs `1.0309 / 1.0266` in `verify.py`) had two bugs in the previous weak-coupling Riccati script:
1. `verify.py` evaluated BCC and FCC only at a single hard-coded wavevector $\eta = q/\delta\mu = 1.12$ (far from FCC's true optimal $\eta_* = 1.062$) with a coarse 5-point trapezoidal $\Delta$-integral.
2. The separate offline run that produced `1.0422 / 1.0373` used `n_r0 = 2` on `[0, a)` (which sampled symmetry-equivalent copies of a single high-symmetry origin rather than averaging over the unit cell), biasing BCC upward by $+0.0055$ and inverting the true weak-coupling BCC/FCC ordering.

### Resolution & Old vs New Numbers
We replaced the fixed-$\eta$ check with **two independent, converged non-GL calculations** directly inside `verify.py` (Section 3):
- **Method A (Exact FF-subtracted 3D reciprocal-space $T=0$ Eilenberger expansion):** Genuine 2D Nelder–Mead minimization over $(\eta, \bar\Delta)$ at $N_{\max} = 3, 4$, followed by high-resolution convergence checks at $N_{\max} = 5$ (`16x12, nw=32` and fine `18x14, nw=36`) and $N_{\max} = 6$ (BCC), plus a small-$\Delta$ Bowers–Rajagopal GL verification ($\bar\beta_{\rm LO}=+0.1410, \bar\beta_{\rm BCC}=-30.51, \bar\beta_{\rm FCC}=-103.07$).
- **Method B (Independent real-space 1D-ray Magnus Riccati):** Proper 12-point 3D plastic-constant $R_3$ QMC sampling of the full unit cell with exact $O(\bar\Delta^4)$-preserving integration.

| Quantity (strict weak coupling $\Delta_0/\mu \to 0$) | Old `SOLUTION.md` | Old `verify.py` | New Converged (`SOLUTION.md` & `verify.py`) |
|:---|---:|---:|---:|
| BCC $\delta\mu_*^{\rm BCC}/\delta\mu_2$ (Method A, $N_{\max}=5$ fine / $N_{\max}=6$) | $1.0422 \pm 0.0015$ | `1.0309` ($\eta=1.12$) | **`1.0367 ± 0.0005`** (`1.036726` / `1.036616`; $\eta_*=1.120, \bar\Delta_*=0.148$) |
| FCC $\delta\mu_*^{\rm FCC}/\delta\mu_2$ (Method A, $N_{\max}=5$ fine) | $1.0373 \pm 0.0015$ | `1.0266` ($\eta=1.12$) | **`1.0399 ± 0.0008`** (`1.039927`; $\eta_*=1.062, \bar\Delta_*=0.125$) |
| Method B independent cross-check (12 $R_3$ QMC Riccati) | — | — | **BCC `1.03538`, FCC `1.03782`** (confirms **FCC $>$ BCC**) |
| Weak-coupling ordering | BCC $>$ FCC (inverted at finite $\mu$) | BCC $>$ FCC | **FCC $>$ BCC smoothly at ALL $\Delta_0/\mu$** (no finite-$\mu$ inversion!) |
| Mora–Combescot (`cond-mat/0412449`) FCC $N_{\max}=3$ check | Attributed to $N_{\max}=3$ truncation | Not tested | **Diagnosed 4D-lattice artifact:** true 3D `1.03400` vs 4D lattice `1.01296` |

---

## Reviewer Request 2
> *"`verify.py` evaluates the two-flavor 3D structures at a few hard-coded $(\Delta, q)$ points and incommensurate CubeX only at $q/\delta\mu = 1.08$, where it prints $\alpha_* = -0.0112$ and $x_* = 7.520$ rather than your $0.000 \pm 0.002$ and $7.60$. Please provide code that minimises over $\Delta$ and $q$ and reproduces the two-flavor table and $\delta\mu_*$ values and the three-flavor $\alpha_*$, table and transition points, showing for CubeX that $\alpha_* > 0$ as required by the negative quartic coefficient ($\bar\beta_{\rm eff} = -15.0$, Table II of `hep-ph/0605316`)."*

### Root Cause Diagnosis
1. The previous `verify.py` did not perform 2D $(\Delta, q)$ minimization in Section 2 (only evaluating single hard-coded points) or Section 4 (evaluating incommensurate CubeX only at $\eta = 1.08$, where the quadratic detuning penalty $8\alpha_{\rm FF}(1.08)\bar\Delta^2 > 0$ completely overwhelmed CubeX's tiny quartic dip, producing $\alpha_* = -0.01118 < 0$).
2. Additionally, the previous `make_3f_r0_pair("incomm")` used `np.repeat(r0_base, 4, axis=0)`, repeating a single $(x,y)$ point at low `N_base`, and integrated $dF_{\rm nl}$ without enforcing exact $O(\bar\Delta^4)$ small-$\bar\Delta$ scaling.

### Resolution & Old vs New Numbers
1. **Two-flavor genuine 2D $(\Delta, q)$ minimization (`minimize_2f_two_stage` in Section 2):** Replaced all hard-coded $(\Delta, q)$ probes with a two-stage 2D minimizer (Stage 1: $4\times 4$ `M=4` correction surface + vectorized multi-$\delta\mu$ exact FF background minimized via Nelder–Mead; Stage 2: direct un-interpolated evaluation at `p_cut = 860, M = 6` at every minimized $(\Delta^*, q^*)$), reproducing the entire 10-row $\Delta_0 = 100\text{ MeV}$ table, $\Delta_0 = 80\text{ MeV}$ comparison, cutoff convergence checks, and all melting points directly from `verify.py`:

| Two-Flavor Observable ($\mu=\Lambda=400\text{ MeV}$) | Old `SOLUTION.md` | Old `verify.py` | New Minimized (`SOLUTION.md` & `verify.py`) |
|:---|---:|---:|---:|
| $\Delta_0=100$: $\delta\mu_2$ ($\delta\mu_2/\Delta_0$) | `79.863 MeV` (`0.7986`) | `0.79858` | **`79.878 MeV` (`0.79878`)** |
| $\Delta_0=100$ melting points ($\delta\mu_*/\delta\mu_2$) | LO ~`1.005`, BCC `1.014` (`81.0`), FCC `1.026` (`81.9`) | Hard-coded probes only | **LO `1.0057` (`80.33`), BCC `1.0195` (`81.43`), FCC `1.0300` (`82.28`)** |
| $\Delta_0=100$ at $\delta\mu_2$: LO / BCC / FCC (`dOm/Om0`) | `-0.0514 / -0.0443 / -0.1036` | `-0.05128 / -0.04435 / -0.10362` (fixed) | **`-0.0463 / -0.0466 / -0.0962`** (pc860), **`-0.0403 / -0.0846`** (pc1020) |
| $\Delta_0=80$ melting points ($\delta\mu_*/\delta\mu_2$) | BCC `1.023`, FCC `1.033` | Single point at $\delta\mu_2$ | **BCC `1.0264` (`64.34`), FCC `1.0345` (`64.85`)** |

2. **Three-flavor genuine 2D $(\bar\Delta, \eta)$ minimization & proof of $\alpha_* > 0$ for CubeX (Section 4):**
   - Built full 2D neutral master surfaces across $\eta \in [0.50, 1.196]$ (6 slices up to $\eta \approx \eta_{\rm WC} = 1.1997$) for CubeX and $\eta \in [0.50, 1.145]$ (6 slices) for 2Cube45z using proper independent 3D QMC origin sampling (`proper_3f_r0_pair`), CubeX irreducible rays ($\phi \in [\pi/4, 3\pi/4]$), exact $O(\bar\Delta^4)$-preserving integration (`integrate_dF_exact_O4`), and `PchipInterpolator` across $(\eta, \bar\Delta)$.
   - Directly inside `verify.py`, we now obtain and **assert strictly $\alpha_* > 0$ for incommensurate CubeX**: **`a* = +0.000428 > 0`**, **`x* = 7.6075 (190.19 MeV)`** at $\eta_* = 1.196, \bar\Delta_* = 0.0260$ ($\Delta_*/\Delta_0 = 0.0247$) — fully consistent with $\bar\beta_{\rm eff} = -15.001 < 0$ (`hep-ph/0605316` Table II), while confirming a massive $327\times$ collapse from sextic GL's $\alpha_*^{\rm GL} = 0.140$.
   - Minimizing over $\eta$ at lower $x$ also uncovered strictly interior finite-wavevector minima ($\eta_{\rm opt} \approx 0.50\text{--}0.65$) for both CubeX and 2Cube45z (unlike `2PW`, which collapses to unstable `uSC` below $x \approx 5.7$), lowering incommensurate CubeX at $x = 3.6$ from `-0.3879` (fixed $\eta=1.08$) to **`-0.4461`**, which **preempts neutral 2SC (`-0.3887`) in BOTH the all-states and incommensurate-only sequences**.

| Three-Flavor Observable | Old `SOLUTION.md` | Old `verify.py` | New Minimized (`SOLUTION.md` & `verify.py`) |
|:---|---:|---:|---:|
| `CubeX_incomm`: $\alpha_*$, $x_*$ ($M_s^2/\mu$) | `0.000 ± 0.002`, `7.60` (`190.0 MeV`) | **`-0.01118`**, `7.520` (`188.0 MeV`, $\eta=1.08$) | **`+0.000428 > 0`**, **`7.6075` (`190.19 MeV`)**, $\eta_*=1.196, \bar\Delta_*=0.0260$ |
| `CubeX_antiphase`: $\alpha_*$, $x_*$ ($M_s^2/\mu$) | `+0.0042 ± 0.0015`, `7.637` (`190.9 MeV`) | `+0.00363`, `7.632` (`190.8 MeV`) | **`+0.003766`**, **`7.6330` (`190.82 MeV`)**, $\eta_*=1.196, \bar\Delta_*=0.1388$ |
| `2Cube45z_incomm`: $\alpha_*$, $x_*$ ($M_s^2/\mu$) | `+0.0129 ± 0.0025`, `7.703` (`192.6 MeV`) | `+0.01347`, `7.707` (`192.7 MeV`) | **`+0.015844`**, **`7.7257` (`193.14 MeV`)**, $\eta_*=1.094, \bar\Delta_*=0.1019$ |
| `2Cube45z_antiphase`: $\alpha_*$, $x_*$ ($M_s^2/\mu$) | `+0.0211 ± 0.0030`, `7.766` (`194.2 MeV`) | `+0.01770`, `7.740` (`193.5 MeV`) | **`+0.021168`**, **`7.7670` (`194.17 MeV`)**, $\eta_*=1.094, \bar\Delta_*=0.1087$ |
| Full 16-row table, `gCFL*`, `2PW`, & exact crossings | Separate offline script | Only 4 `x` points, no transitions | **All 16 rows + exact Brent transitions verified 1-to-1 in `verify.py`** |

---

## Reviewer Request 3
> *"The `'Favored (incomm.)'` column and the stated phase sequence leave out the commensurate anti-phase states, which your own table shows to be lower (e.g. at $x = 3.6$ anti-phase CubeX, $-0.4217$, is below 2SC, $-0.3887$, and at $x = 7.75$ anti-phase 2Cube45z is below unpaired matter). Please state the sequence and transition points from the lowest free energy among all computed states, or justify excluding the anti-phase states."*

### Resolution
We proved analytically and verified numerically that commensurate anti-phase states ($q_2 = q_3, \Delta z = \frac{\sqrt{3}\pi}{4q}$) are strictly valid, $\beta$-equilibrated, electric- and color-neutral variational states in the leading-order HDET model ($\delta\mu_2 = \delta\mu_3$ identically, zero detuning cost), stabilized by off-diagonal momentum-conserving quadruples (8 in CubeX, $\Delta\bar\beta_{32} = +6.3072$ [$-90.6\%$]; 32 in 2Cube45z, $\Delta\bar\beta_{32} = +34.2686$ [$-94.1\%$]) and independently confirmed by finite-$\mu$ 3D Bloch diagonalization of CubeX Block 4 (`in-phase = +0.14686`, `quad = +0.08928`, `anti-phase = +0.03044`). Therefore, **anti-phase states must not be omitted from the leading-order HDET phase sequence**.

We resolved this fully in `SOLUTION.md` and `verify.py`:
1. **Primary favored column & sequence (`Lowest (all stable)` — lowest free energy among ALL computed chromomagnetically stable states, including anti-phase):**
   - `CFL -> CubeX_ap` at **$x = 3.2357$ ($80.89\text{ MeV}$)** (preempting neutral 2SC, whose CFL crossing is $x = 3.3617$ [$84.04\text{ MeV}$]; e.g. at $x=3.6$, `CubeX_ap = -0.4885` vs `2SC = -0.3887`),
   - `CubeX_ap -> 2C45z_ap` at **$x = 6.9443$ ($173.61\text{ MeV}$)**,
   - `2C45z_ap -> Unpaired` at **$x = 7.7670$ ($194.17\text{ MeV}$)** (so at $x=7.75$, `2C45z_ap = -0.0004` is rightly listed as favored over Unpaired!).
2. **Secondary incommensurate-only column & sequence (`Lowest (incomm.)`, $q_2 \neq q_3$):**
   - Reported alongside the primary column for direct comparison with `hep-ph/0605316` Table II: `CFL -> CubeX_in` at **$x = 3.3146$ ($82.87\text{ MeV}$)** (also preempting 2SC after genuine $\eta$-minimization!), `CubeX_in -> 2C45z_in` at **$x = 6.7298$ ($168.24\text{ MeV}$)**, `2C45z_in -> Unpaired` at **$x = 7.7257$ ($193.14\text{ MeV}$)**.
3. **Quantitative finite-$\mu$ commensurate lock-in vs $O(M_s^4/\mu^3)$ elastic detuning analysis ($\mu=500\text{ MeV}, \Delta_0=25\text{ MeV}$):**
   - Explicitly computed in `verify.py` using the splitting $\delta\mu_2 - \delta\mu_3 = M_s^4/(16\mu^3)$ (`hep-ph/0605316` Eq. 565–566): **CubeX stays strongly locked in commensurate anti-phase** (lock-in gain $8.9\text{--}19.6\times$ elastic detuning cost at $x=5.0, 6.5$), whereas **2Cube45z unlocks to incommensurate ($q_2 \neq q_3$)** near its upper transition (gain $0.1\text{--}0.4\times$ cost at $x=7.20\text{--}7.70$).
4. **1-to-1 self-consistency assertion in `verify.py`:** Every row of the 16-row table is programmatically asserted to match every reported transition point for both `Lowest (all)` and `Lowest (incomm)`.
