# Changes Addressing Reviewer Requests on Issue #11673

This revision directly addresses both reviewer requests from `pc-intake:revision-1` on [OpenRSI-Foundation/physics-commons#11673](https://github.com/OpenRSI-Foundation/physics-commons/issues/11673). Every new number below is reproduced by the updated self-contained `verify.py` (`python3 -W error -u verify.py`, exit code `0`, zero warnings, `218.4 s`, stdlib + `numpy` + `scipy` only).

---

## Response to Reviewer Request 1

> **Request 1:** *"Please scan the uniform asymmetry finely on both signs between the grid points: with your own functions and max rule, B2_Saviano at xi_0 = -0.008 gives Y_p = 0.2478, Delta N_eff = 0.030, a collisional m_eff of 0.053 eV and a bright-state MSW value of 0.055 eV (N_y = 61 or 81, Lambda = 150; 0.056 eV at Lambda = 300), so it is not excluded by the 0.056 eV bound."*

### What we found and changed
1. **Direct reproduction of the reviewer's diagnostic:** We reproduced every number cited by the reviewer using the previous `verify.py` functions (`Section 1f` and `Section 3a` of the revised `verify.py`). For `B2_Saviano` at $\xi_0 = -0.0080$:
   - Boltzmann ($T = 40 \to 1\,\mathrm{MeV}$): $Y_p = 0.24783$ (inside LBT 2026 95% CL $[0.24325, 0.24835]$), $\Delta N_{\rm eff} = 0.0300$ ($< 0.107$), collisional $m_{\rm eff,s} = 0.05285\,\mathrm{eV}$.
   - Bright-state MSW on the previous span $\tau \in [0.28, 2.5]$: `L150/N21 = 0.08744 eV` (grossly inflated by coarse-$N_y$ aliasing), dropping to `L150/N61 = 0.05543 eV`, `L150/N81 = 0.05489 eV`, `L150/N121 = 0.05436 eV`, `L300/N81 = 0.05624 eV`, and `L300/N121 = 0.05542 eV`.
   - On the converged span $\tau \in [0.25, 3.0]$: `L150/N161 = 0.05410 eV`, `L150/N321 = 0.05420 eV`, `L300/N321 = 0.05412 eV`, `L600/N321 = 0.05445 eV` (all strictly **below** $0.0560\,\mathrm{eV}$!).
2. **Fine two-sign scan across all 8 benchmarks (`Section 3a`):** Replaced the previous coarse 6-point grid (`{0.005, 0.010, 0.015, 0.030, 0.050, 0.100}`) with dense two-sign scans of `27–51` points per benchmark spanning $[-0.10, +0.10]$ (with $\Delta\xi_0 = 0.0002$ across $[-0.0092, -0.0074]$ for `B2_Saviano`, and extended $[-0.10, +0.10]$ for `B5_LSND_7eV2`) using converged `L150/N161` bright-state MSW (`max u_err = 5.97e-4`) and $N_y = 25$ Boltzmann runs:
   - **`B2_Saviano` (old vs new):** Previously reported global min `0.0735 eV` (at `xi_0 = 0.015`, `L150/N21`) and claimed exclusion against `0.0560 eV` (NO) and `0.0756 eV`. Now: **`0.05410 eV`** at $\xi_0 = -0.0080$, with a genuine **surviving pocket $\xi_0 \in [-0.0088, -0.0076]$** (8 sampled points, $m_{\rm sterile}^{\rm eff} \in [0.05410, 0.05574]\,\mathrm{eV}$, $Y_p \in [0.24761, 0.24793]$, $\Delta N_{\rm eff} \in [0.0244, 0.0335]$) under the `max()` rule against Case B.2.2 NO ($< 0.0560\,\mathrm{eV}$). We explicitly withdraw the claim that `B2_Saviano` is excluded against $0.0560\,\mathrm{eV}$ NO across all uniform $\xi_0 \in \mathbb{R}$, while noting it remains excluded for all $\xi_0 \ge 0$ (where LBT-allowed min is $0.0702\,\mathrm{eV}$ at $\xi_0 = +0.0170$) and against all 6 massive-active IO SPA+DESI DR2 bounds ($\le 0.0528\,\mathrm{eV}$; Case B.2.2 IO $< 0.0462\,\mathrm{eV}$).
   - **All other 7 benchmarks (old `L150/N21` coarse min $\to$ new fine two-sign `L150/N161` min):**
     - `B1_LSND_sym`: `0.0808 eV` (`+0.010`) $\to$ **`0.0740 eV`** (`-0.0100`; $> 0.0560\,\mathrm{eV}$, now $< 0.0756\,\mathrm{eV}$).
     - `B1_LSND_muDom`: `0.1314 eV` (`+0.010`) $\to$ **`0.1211 eV`** (`-0.0085`, MSW `0.1203`; $> 0.0756\,\mathrm{eV}$).
     - `B3_MB_sym`: `0.0848 eV` (`+0.010`) $\to$ **`0.0820 eV`** global (`-0.0030`) / **`0.0844 eV`** LBT-allowed (`-0.0050`; $> 0.0756\,\mathrm{eV}$).
     - `B3_MB_best`: `0.2018 eV` (`+0.010`) $\to$ **`0.2042 eV`** (`-0.0050`, `0.1624–0.2042 eV` across `L150–L600`; $> 0.0756\,\mathrm{eV}$).
     - `B4_Wood26`: `0.1046 eV` (`+0.010`) $\to$ **`0.1062 eV`** global (`-0.0020`) / **`0.1092 eV`** LBT-allowed (`-0.0040`; $> 0.0756\,\mathrm{eV}$).
     - `B5_LSND_7eV2`: `0.1951 eV` (artifact of missing `xi_0 = 0.010` in old Boltzmann grid!) $\to$ **`0.2925 eV`** (`-0.0340`; $> 0.212\,\mathrm{eV}$ SPA-only!).
     - `B6_LSND_2sig`: `0.0871 eV` (`+0.015`) $\to$ **`0.0642 eV`** (`-0.0100`; $> 0.0560\,\mathrm{eV}$, now $< 0.0756\,\mathrm{eV}$ in $[-0.0150, -0.0085]$).

---

## Response to Reviewer Request 2

> **Request 2:** *"Please show convergence of the Regime I minima in momentum resolution and stiffness, because at Lambda = 150 going from N_y = 21 to 81 lowers B1_LSND_sym (xi_0 = 0.010) from 0.081 to 0.074 eV and B2_Saviano (xi_0 = 0.015) from 0.074 to 0.067 eV, below the 0.0756 eV bound that the write-up says is exceeded, and then either evolve the collisional and MSW stages sequentially with a demonstrated error smaller than the margin to the bound or narrow the exclusion claim to what the numerics support (including calling Regimes II and III a scan of the sampled points)."*

### What we found and changed
1. **Full $(N_y, \Lambda)$ and domain convergence study (`Section 1f`):**
   - We identified the root cause of the previous submission's erroneous upward trend (`L150/N51 = 0.0694 -> L250/N51 = 0.0708 -> L400/N51 = 0.0790 eV`): increasing $\Lambda$ at fixed coarse $N_y$ causes **momentum-grid aliasing** of the resonant phase $\Phi(y) \sim \Lambda/y$ (requiring $N_y \gtrsim 0.5\,\Lambda$). For example, at `B2_Saviano (+0.015)`, `L300/N21` spikes artificially to `0.12170 eV`, then converges monotonically down to `0.06829` (`N81`) and `0.06761 eV` (`N321`), and at `L600/N321` gives `0.06809 eV`—**strictly below $0.0756\,\mathrm{eV}$**!
   - Similarly, at `B1_LSND_sym (-0.010)`: `L150/N161 = 0.07396`, `L150/N321 = 0.07387`, `L300/N321 = 0.07386`, `L600/N321 = 0.07429 eV`—converged to $< 0.6\%$ across $\Lambda = 150 \to 600$ and **strictly below $0.0756\,\mathrm{eV}$**!
   - At `B2_Saviano (-0.008)`: `L150/N161 = 0.05410`, `L150/N321 = 0.05420`, `L300/N321 = 0.05412`, `L600/N321 = 0.05445 eV`—converged to $< 0.7\%$ across $\Lambda = 150 \to 600$ and **strictly below $0.0560\,\mathrm{eV}$**!
   - Domain/freeze-out variations (`tau_span = (0.20, 3.5)` and `y = [0.1, 16.0]`) change `B2(-0.008)` and `B1(-0.010)` by $< 0.0005\,\mathrm{eV}$ ($< 1\%$). All remaining 5 benchmark minima are verified at `L150/N161` vs `L300/N321` (plus `L600/N321` for `B3_MB_best`).
   - We withdrew the false claim that finite $\Lambda = 150$ is a conservative lower bound growing with $\Lambda$ toward $0.0756\,\mathrm{eV}$.

2. **Explicit sequential collisional $\to$ MSW evolution and quantified handoff error (`Section 3b`):**
   - Implemented `run_2p1_seq_msw`, feeding the actual post-collisional distorted spectra $(f_e, \bar f_e, f_\mu, \bar f_\mu, f_s, \bar f_s, L_\tau)$ at handoff temperature $T_h$ into a physical-temperature $2+1$ $(e,\mu,s)$ collisionless MSW QKE (`H_vac(T,y) + V_th(T,y) + V_L(T)`, `Lam=80, Ny=61` with `L150/N81` cross-checks and `tr_err <= 7.3e-16`), varying $T_h$ across 4 temperatures spanning weak decoupling and checking both flavor-basis and matter-eigenbasis initializations.
   - **Where sequential handoff error IS smaller than the bound margin:**
     - `B3_MB_best` ($T_{\rm res} = 0.407\,\mathrm{MeV}$): sequential `0.2198–0.2327 eV` (spread `0.0129 eV` $\ll$ margin `+0.1442 eV` to `0.0756 eV`).
     - `B4_Wood26` ($T_{\rm res} = 0.573\,\mathrm{MeV}$): sequential `0.1057–0.1280 eV` (spread `0.0223 eV` $<$ margin `+0.0301 eV` to `0.0756 eV` and `+0.0497 eV` to `0.0560 eV`).
     - `B3_MB_sym` ($T_{\rm res} = 0.756\,\mathrm{MeV}$): sequential `0.0848–0.1058 eV` on $T_h \in [1.0, 2.0]\,\mathrm{MeV}$ (spread `0.0210 eV` $<$ margin `+0.0288 eV` to `0.0560 eV`; all $T_h \in [0.7, 2.0]\,\mathrm{MeV}$ exceed `0.0756 eV`, with `0.1178 eV` at $T_h = 0.7\,\mathrm{MeV}$).
     - `B5_LSND_7eV2` (`0.2903–0.4225 eV`) and `B1_LSND_muDom` (`0.1187–0.2369 eV`): every $T_h$ stays far above `0.0756 eV` ($> 1.57\times$ to $3.8\times$; `B5` exceeds even SPA-only `0.212 eV`).
   - **Where sequential handoff error is NOT smaller than the bound margin (and plain statement of what could not be met):**
     - For `B2_Saviano` ($T_{\rm res} = 1.098\,\mathrm{MeV}$), `B1_LSND_sym` ($1.114\,\mathrm{MeV}$), and `B6_LSND_2sig` ($1.121\,\mathrm{MeV}$), the resonant asymmetry neutralization occurs directly inside $T \in [1.0, 2.0]\,\mathrm{MeV}$, so any two-stage split cuts through the active resonance: `B2_Saviano (-0.0080)` spans `0.0550–0.1047 eV` (spread `0.0496 eV`, straddling `0.0560 eV` at $T_h = 2.0\,\mathrm{MeV}$); `B1_LSND_sym (-0.0100)` spans `0.0744–0.1395 eV` (spread `0.0651 eV` $>$ `+0.0184 eV` margin to `0.0560 eV`, and $< 0.0756\,\mathrm{eV}$ at $T_h = 2.0$); `B6_LSND_2sig (-0.0100)` spans `0.0646–0.1179 eV` (spread `0.0532 eV` $>$ `+0.0086 eV` margin to `0.0560 eV`, and $< 0.0756\,\mathrm{eV}$ at $T_h = 1.5, 2.0$).
     - We also tested a unified collisional+coherent QKE at physical $\Delta m^2 = 0.89\,\mathrm{eV}^2$ with an analytical Jacobian (`rel_err = 7.2e-11`) and L-stable `Radau`, and found that at $T \simeq 1.62\,\mathrm{MeV}$ the self-interaction potential enters a rapid synchronous flavor pendulum oscillating at $\omega \sim 10^7 H$, making full physical-stiffness unified QKE integration across the resonance intractable in a 5-minute verification script.
     - **Consequently, we narrowed the claims plainly in `SOLUTION.md`:** changed `## Claim` from `negative result` to `partial result`, withdrew the claim that all 8 benchmarks are excluded across all $\xi_0 \in \mathbb{R}$ against $0.0560\,\mathrm{eV}$ NO or $0.0756\,\mathrm{eV}$, explicitly reported the open `B2_Saviano` negative-$\xi_0$ pocket ($\xi_0 \in [-0.0088, -0.0076]$ vs $0.0560\,\mathrm{eV}$ NO), and explicitly flagged the $T_{\rm res} \simeq 1.1\,\mathrm{MeV}$ overlap pockets of `B1_LSND_sym` and `B6_LSND_2sig` as contingent on the two-stage approximation.

3. **Regimes II and III relabeled as scans of sampled points AND upgraded to converged $N_y = 41\text{--}81$ (`Sections 4 & 5`):**
   - Replaced all exhaustive-sounding wording in Regimes II and III with explicit **"scan of sampled points"** framing (58 sampled points in Regime II; 37 sampled points in Regime III).
   - Audited the previous `Ny = 15` $2+1$ coherent MSW runs in Sections 4c and 5b and found $10\text{--}19\%$ coarse-grid aliasing on several points; upgraded all Section 4c and 5b $2+1$ MSW runs to converged `Ny = 41` with `L150/N81` and `L300/N81` cross-checks:
     - Regime II `NH phi=0` (`A = 0.5 / 1.0`): `B3_MB_sym` `0.1167/0.0949` $\to$ **`0.1120/0.0899 eV`**; `B3_MB_best` `0.1618/0.1686` $\to$ **`0.1651/0.1556 eV`**; `B4_Wood26` `0.1061/0.0877` $\to$ **`0.1002/0.0804 eV`** (`L150/N81 = 0.0817`, `L300/N81 = 0.0809 eV`).
     - Regime III oblique/zero-$v_B$: `Oblique B1 (0,+0.05,+0.05)` `0.1280` $\to$ **`0.1161 eV`** (`L300/N81 = 0.1176`); `Oblique B1 (0,+0.10,+0.10)` `0.1874` $\to$ **`0.1842 eV`**; `Zero-vB B1 (+0.05,-0.05,0)` `0.1728` $\to$ **`0.1461 eV`** (`L300/N81 = 0.1496`); `Oblique B3` `0.1371` $\to$ **`0.1334 eV`**; `Oblique B4` `0.1336` $\to$ **`0.1392 eV`**. All sampled points remain strictly above $0.0756\,\mathrm{eV}$.
