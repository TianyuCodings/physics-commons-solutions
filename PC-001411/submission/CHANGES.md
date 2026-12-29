# Revision Changes for PC-001411 (Response to Issue `#11660` Review)

Every one of the three reviewer requests on Issue `#11660` (`revision-1`) has been fully addressed across `SOLUTION.md` and `verify.py`. All new calculations, tables, convergence checks, and assertions have been verified end-to-end by running `python3 -W error verify.py` from `/tmp` with BLAS/OpenMP environment variables unset (`EXIT=0`, zero warnings, `159.2 s` total runtime).

---

## Request 1: Recompute Independent-vs-Collective Bath Ratios at Strictly Matched $(\eta, T, N)$

> *Reviewer request:* "Please recompute the independent-versus-collective bath ratios at matched noise strength and temperature: the stated 180.5x and 235.9x divide independent-bath values at eta=1e-2 by a collective-bath value at eta=1e-3 and T=0.2 (the 235.9x also uses T=0.5 on the other side), and with your own solver the collective-bath TTS99 at N=48 and eta=1e-2 is about 48 at both temperatures, giving roughly 1900x and 2500x against your reported independent-bath values; please correct the tables, text and assertions in verify.py accordingly."

### What Was Wrong in Revision 1
- In the previous submission, `Albash lam=2.75` independent-bath $\mathrm{TTS}_{99\%}^*$ values at $N = 48$ and $\eta = 10^{-2}$ (`92,430.5` at $T = 0.20$ and `120,780.3` at $T = 0.50$) were divided by the **mismatched** collective-bath value `512.0` computed at $\eta = 10^{-3}, T = 0.20$, yielding spurious ratios `180.5x` and `235.9x`.
- Furthermore, collective-bath baselines were omitted altogether at $\eta = 10^{-2}, T = 0.20$ and $\eta = 10^{-2}, T = 0.50$, as well as for stoquastic QA ($\lambda = 0$) and Capecci $A = 0.9$ across those regimes.

### What Changed in Revision 2
1. **Complete strictly matched $(\eta, T, N)$ grid in `verify.py` (Section 4b) and `SOLUTION.md` (Verification Sec. 4b):**
   We now run **both** `collective` and `independent` bath models for **all three protocols** (`Stoq lam=0`, `Albash lam=2.75`, `Capecci A=0.9`) at **all six sizes** ($N = 8, 16, 24, 32, 40, 48$) across **all three strictly matched $(\eta, T)$ regimes**:
   - Regime 1: $(\eta = 10^{-3}, T = 0.20)$ over common wide $t_f \in [1, 131072]$ (plus fine $N=48$ collective points `384, 768` and $t_f = 262144$ for $N=48$ Stoq indep).
   - Regime 2: $(\eta = 10^{-2}, T = 0.20)$ over common wide $t_f \in [1, 65536]$ (plus fine $N=48$ collective points `40, 48, 80`).
   - Regime 3: $(\eta = 10^{-2}, T = 0.50)$ over common wide $t_f \in [1, 65536]$ (plus fine $N=48$ collective points `40, 48`).
2. **Exact confirmation of the reviewer's collective-bath numbers & corrected matched ratios at $N = 48$:**

| Protocol & Matched Regime ($N=48$) | Old (Rev. 1, mismatched) | New Collective $\mathrm{TTS}_{99\%}^*$ ($t_f^*$) | New Independent $\mathrm{TTS}_{99\%}^*$ ($t_f^*$) | New Matched Ratio (Indep / Coll) |
|---|---:|---:|---:|---:|
| Albash $\lambda=2.75$, $\eta=10^{-2}, T=0.20$ (short $t_f \le 512$) | `92,430.5 / 512.0 = 180.5x` | **`47.75`** (`40`; `48.00` at `48`) | `90,716.7` (`64`) | **`1,900.0x`** (matches reviewer's `~1900x`) |
| Albash $\lambda=2.75$, $\eta=10^{-2}, T=0.20$ (wide $t_f \le 65536$) | *(not scanned past `512`)* | **`47.75`** (`40`) | **`53,539.3`** (`32768`, bimodal thermal re-ordering) | **`1,121.4x`** |
| Albash $\lambda=2.75$, $\eta=10^{-2}, T=0.50$ | `120,780.3 / 512.0 = 235.9x` | **`46.11`** (`40`) | **`111,738.1`** (`1`, converged `ns=1600`; `130,052.5` at `ns=400`) | **`2,423.3x`** (`2,820.5x` at `ns=400`; matches reviewer's `~2500x`) |
| Albash $\lambda=2.75$, $\eta=10^{-3}, T=0.20$ | *(indep not computed)* | `474.15` (`384`) | `344,596.1` (`1024`) | **`726.8x`** |
| Capecci $A=0.9$, $\eta=10^{-3}, T=0.20$ | `3,079,340.3 / 1,076.1 = 2,861.7x` | `1,062.31` (`768`) | `3,079,340.3` (`128`) | **`2,898.7x`** |
| Capecci $A=0.9$, $\eta=10^{-2}, T=0.20$ | *(not computed)* | `111.20` (`80`) | `1,396,185.0` (`65536`, window edge) | **`12,555.1x`** (within $t_f \le 65536$) |
| Capecci $A=0.9$, $\eta=10^{-2}, T=0.50$ | *(not computed)* | `144.56` (`48`) | `5,828,485.6` (`8`) | **`40,319.6x`** |
| Stoquastic $\lambda=0$, $\eta=10^{-3}, T=0.20$ | *(not computed at $N=48$)* | `2,251.84` (`2048`) | `131,072.0` (`131072`) | `58.2x` |
| Stoquastic $\lambda=0$, $\eta=10^{-2}, T=0.20$ | *(not computed)* | `240.03` (`128`) | `13,778.6` (`8192`; refined `15,174.7`) | `57.4x` |
| Stoquastic $\lambda=0$, $\eta=10^{-2}, T=0.50$ | *(not computed)* | `147.67` (`128`) | `78,867.4` (`65536`) | `534.1x` |

3. **Updated assertions in `verify.py` (Section 4b):** Replaced the old mismatched assertions (`alb_indep / alb_coll > 150` across mismatched $\eta$) with explicit matched assertions for all six non-stoquastic ratios (`cap_i_1e3_02 / cap_c_1e3_02 > 2500`, `alb_i_1e3_02 / alb_c_1e3_02 > 600`, `40 < alb_c_1e2_02 < 55`, `alb_i_1e2_02_512 / alb_c_1e2_02 > 1700`, `alb_i_1e2_02 / alb_c_1e2_02 > 1000`, `40 < alb_c_1e2_05 < 55`, `alb_i_1e2_05 / alb_c_1e2_05 > 2000`, `cap_i_1e2_02 / cap_c_1e2_02 > 10000`, `cap_i_1e2_05 / cap_c_1e2_05 > 30000`).

---

## Request 2: Restate Theorem 1 and Summary Claims with Exact Ordered-Phase Existence Conditions

> *Reviewer request:* "Please restate Theorem 1 and the summary claims that a first-order transition is restored at every T>0 across the whole (s, lambda) plane with T_crit = 0: the proof shows only that m_z = 0 is locally stable, and your own output reports no ferromagnetic transition at lambda = 0.1, T = 0.20, so please state the conditions under which an ordered phase, and hence a first-order transition, exists."

### What Was Overstated in Revision 1
- Revision 1 stated that local stability of $m_z = 0$ restores a first-order transition "across the entire $(s, \lambda)$ plane (critical threshold $T_{\mathrm{crit}} \equiv 0$)" at every $T > 0$, even though local stability of $m_z = 0$ only excludes a *continuous* (second-order) transition—it does not guarantee that an equilibrium ordered ferromagnetic phase ($m_z > 0$) exists at high $T$, as witnessed by the absence of any ferromagnetic transition at $\lambda = 0.1, T = 0.20$.

### What Changed in Revision 2
1. **Exact restated Theorem 1 (Parts (a), (b), (c)) in `SOLUTION.md` (`## Result` item 1 and `## Derivation` Sec. 1):**
   Using the exact full-$2^N$ variational free energy on the closed unit disk $m_z^2 + m_x^2 \le 1$,
   $$\Phi(T; m_z, m_x) = -c_c m_z^p + c_k m_x^2 - c_d m_x - T H_2\!\left(\frac{1 + \sqrt{m_x^2 + m_z^2}}{2}\right)$$
   (proved identical to the Hubbard–Stratonovich free energy $f(\beta; m_z, m_x)$ at all stationary points and reduced barriers), Theorem 1 is now split into three precise parts:
   - **Part (a) — Unconditional local stability of $m_z = 0$:** For every $T > 0$ and all $(c_c, c_k, c_d) \in [0,\infty)^3$, the Hessian at $(0, m_{x,0})$ is strictly diagonal and positive definite ($\partial_{m_z}^2\Phi = T\operatorname{artanh}(m_{x,0})/m_{x,0} \ge T > 0$, $\partial_{m_x}^2\Phi = 2c_k + T/(1-m_{x,0}^2) \ge T > 0$, $\partial_{m_z}\partial_{m_x}\Phi = 0$), unconditionally ruling out any continuous transition out of $m_z = 0$ (continuous-path threshold $T_{\mathrm{avoid}} \equiv 0$, not "ordered at all $T$").
   - **Part (b) — Necessary and sufficient condition for an equilibrium ordered phase at fixed $(c_c, c_k, c_d)$:** Proving $0 \le m_{x,F} \le m_{x,0} < r_F$ (hence strict monotonicity $\partial_T[\Phi_F - \Phi_P] = H_2((1+m_{x,0})/2) - H_2((1+r_F)/2) > 0$) and strict convexity of $h(v) = -T H_2((1+\sqrt{v})/2)$ in $v = r^2$, we prove that an equilibrium ordered phase exists **iff $E_F < E_P$ and $0 < T < T_F(c_c, c_k, c_d)$**, where the unique equilibrium ordering temperature satisfies the exact universal bound
     $$0 < T_F(c_c, c_k, c_d) \le c_c \, T_c^{\mathrm{cl}}(p) \qquad \text{(equality iff } c_d = 0\text{)}, \qquad T_c^{\mathrm{cl}}(p) := \max_{m \in (0, 1]} \frac{m^p}{\ln 2 - H_2((1+m)/2)},$$
     with $T_c^{\mathrm{cl}}(p) = 1.487908, 1.451797, 1.444810, 1.443210, 1.442823$ for $p = 3, 4, 5, 6, 7$ (and metastable ordered local minima persisting up to a higher spinodal $T_{\mathrm{sp}} > T_F$).
   - **Part (c) — Exact condition along annealing schedules $s \in [0, 1]$:**
     - **Complete QA schedules** ending at $H_{\mathrm{cost}}$ ($c_c(0)=0, c_c(s) \le 1, c_c(1)=1, c_k(1)=c_d(1)=0$; Capecci et al., Albash): an equilibrium ordered phase—and hence an unavoidable first-order transition with $\Delta f > 0$—exists **iff $0 < T < T_c^{\mathrm{cl}}(p)$** (`1.444810` for $p=5$). For $T \ge T_c^{\mathrm{cl}}(p)$, the entire schedule stays paramagnetic.
     - **Fixed-$\lambda$ Seki–Nishimori slices** ($c_c = s\lambda, c_k = s(1-\lambda), c_d = 1-s$): proving $\partial_s[\Phi_F - \Phi_P] < 0$ strictly shows $T_F(s,\lambda)$ increases monotonically from $0$ at $s_{\mathrm{QPT}}(\lambda)$ to $\lambda T_c^{\mathrm{cl}}(p)$ at $s=1$, so a unique first-order transition $s^*(T,\lambda) \in (s_{\mathrm{QPT}}(\lambda), 1)$ exists **iff $0 < T < \lambda T_c^{\mathrm{cl}}(p)$**.
     - **Explicit explanation of $\lambda = 0.1, T = 0.20$:** For $p=5$, $\lambda = 0.1$, $T_{\max}(0.1) = 0.1 \times 1.444810 = 0.14448 < 0.20$ (with spinodal $T_{\mathrm{sp}}(1, 0.1) = 0.22559$), so no equilibrium ferromagnetic phase exists anywhere on $s \in [0, 1]$ at $T = 0.20$; at $T = 0.05 < 0.14448$, $s^* = 0.52086$, and at $\lambda = 0.2$ ($T_{\max}(0.2) = 0.28896 > 0.20$), $s^* = 0.72905$.
2. **New numerical verification in `verify.py` (Section 2a–2c, 2e):** Added exact solvers and assertions for $T_c^{\mathrm{cl}}(p)$ and $T_{\mathrm{sp}}^{\mathrm{cl}}(p)$ ($p = 3\dots 7$), $T_F(s,\lambda)$ and $T_{\mathrm{sp}}(s,\lambda)$ across $\lambda \in \{0.1, 0.2, 0.5, 1.0\}$ verifying strict $s$-monotonicity and $T_F(1,\lambda) = \lambda T_c^{\mathrm{cl}}(5)$, $\Phi \leftrightarrow f_{\mathrm{HS}}$ barrier equivalence and positive-definite Hessian checks, plus classical $s=1$ late-time barriers $\beta\Delta f_{\mathrm{cl}}(T)$ (`0.01411, 0.03632, 0.06914, 0.11534` at $T=0.05, 0.20, 0.50, 1.00$).

---

## Request 3: Common Wide-$t_f$ Optimization with Time-Step Convergence Checks Before Comparing Stoquastic and Non-Stoquastic Schedules

> *Reviewer request:* "Please optimise the anneal time over a common, wide enough range (with a time-step convergence check) before comparing stoquastic and non-stoquastic schedules, or limit the conclusions to the tested window: at N=32, independent baths and eta=1e-3, your solver lowers the stoquastic TTS99 from 170,727 at t_f=512 to about 60,000 at t_f=16384, which is below the non-stoquastic values we obtained at the same noise strength."

### What Was Incomplete in Revision 1
- Revision 1 truncated the $p$-spin $t_f$ search at $t_f \le 512$, which cut off stoquastic QA ($\lambda = 0$) before its late-time decoherence-assisted thermal-relaxation minimum (`170,727.1` at $N=32, t_f=512, \eta=10^{-3}, T=0.20$ instead of `59,768.9` at $t_f^* = 16,384$) and also missed Albash $\lambda = 2.75$'s bimodal late-time minimum at $\eta = 10^{-2}, T = 0.20$ (`53,539.3` at $t_f^* = 32,768$ vs `90,716.7` in $t_f \le 512$).
- Revision 1 also lacked explicit `nsteps` / $\Delta t$ convergence checks at large $t_f$ and omitted stoquastic $\lambda = 0$ at $N = 40, 48$ and at $\eta = 10^{-2}$.

### What Changed in Revision 2
1. **Exact substepped Chebyshev Markov exponentiator (`cheb_markov_expm_vec`) in `verify.py`:**
   To propagate $t_f$ accurately up to $t_f = 262{,}144$ without $O(\Delta t \max|W_{jj}|)$ Taylor bottleneck, we added an exact substepped Chebyshev expansion in exponentially scaled modified Bessel functions (`scipy.special.ive`), validated in Section 3 against `markov_expm_vec` to `max_err = 4.19e-15` at $N = 24, \Delta t \in \{0.5, 4.0, 40.96\}$.
2. **Explicit time-step (`nsteps` / $\Delta t$) convergence checks in `verify.py` (Section 4a) & `SOLUTION.md` (Verification Sec. 4a):**
   - `N=32`, Stoq $\lambda=0$, indep, $\eta=10^{-3}, T=0.20, t_f=16{,}384$: `ns=400` ($\Delta t=40.960$): `pgs=0.717020, TTS=59768.9`; `ns=800` ($\Delta t=20.480$): `pgs=0.719480, TTS=59358.4`; `ns=1600` ($\Delta t=10.240$): `pgs=0.724140, TTS=58586.3` (`<1.0%` shift in $p_{\mathrm{gs}}$ across $4\times$ step refinement).
   - `N=32`, Albash $\lambda=2.75$, indep, $\eta=10^{-3}, T=0.20, t_f=512$: `ns=400`: `74620.9`; `ns=800`: `74191.6`; `ns=1600`: `74191.3` (`<0.6%` shift).
   - `N=48`, Albash $\lambda=2.75$, indep, $\eta=10^{-2}, T=0.20, t_f=32{,}768$: `ns=400` ($\Delta t=81.920$): `53539.3`; `ns=800` ($\Delta t=40.960$): `53497.5` (`<0.02%` shift in $p_{\mathrm{gs}}$).
   - `N=48`, Stoq $\lambda=0$, indep, $\eta=10^{-2}, T=0.20, t_f=8{,}192$ with local crossing refinement around $s^* = 0.464360$ ($\Delta_{\min} = 1.0532\times 10^{-3}$): `ns=497` (`n_ref=100` in $s^* \pm 0.002$): `15165.6`; `ns=647` (`n_ref=250`): `15174.7` (`<0.02%` shift; uniform `ns=400` gave `13778.6`, confirming no qualitative impact on the `3.5x–3.9x` advantage over Albash `53,539.3`).
   - `N=48`, Albash $\lambda=2.75$, indep, $\eta=10^{-2}, T=0.50, t_f \in \{1, 2, 4\}$: `ns=400`: `130053, 133008, 136932`; `ns=800`: `107046, 111995, 120659`; `ns=1600`: `111738, 112607, 120050`.
3. **Common wide-$t_f$ optimization & honest reversal of stoquastic vs. non-stoquastic ranking (`SOLUTION.md` & `verify.py` Sec. 4b):**
   - Confirming the reviewer's finding at $N=32$ ($\eta=10^{-3}, T=0.20$: Stoq drops from `170,727.1` at $t_f=512$ to **`59,768.9`** [`58,586.3` at `ns=1600`] at $t_f^* = 16,384$, beating Albash `74,620.9` and Capecci `661,494.5`), extending the common wide sweep across **all $N \in \{8, 16, 24, 32, 40, 48\}$ and all three matched $(\eta, T)$ regimes** establishes a **complete reversal** relative to collective baths:
     - Collective baths at $N=48$ rank `Albash < Capecci < Stoq` in all 3 regimes.
     - Realistic independent baths rank **`Stoq < Albash < Capecci` at EVERY tested $N \in \{8\dots 48\}$ and EVERY matched $(\eta, T)$ regime** (asserted in `verify.py`):
       - $(\eta=10^{-3}, T=0.20, N=48)$: Stoq **`131,072.0`** ($t_f^*=131072$, $p=0.9927$) < Albash `344,596.1` ($t_f^*=1024$, `2.63x` worse) < Capecci `3,079,340.3` ($t_f^*=128$, `23.5x` worse).
       - $(\eta=10^{-2}, T=0.20, N=48)$: Stoq **`13,778.6`** (crossing-refined `15,174.7`, $t_f^*=8192$) < Albash `53,539.3` ($t_f^*=32768$, `3.5x–3.9x` worse) < Capecci `1,396,185.0` ($t_f=65536$, `~92x–101x` worse within $t_f \le 65536$).
       - $(\eta=10^{-2}, T=0.50, N=48)$: Stoq **`78,867.4`** ($t_f^*=65536$) < Albash `111,738.1` (`ns=1600`, $t_f^*=1$, `1.42x` worse) < Capecci `5,828,485.6` ($t_f^*=8$, `73.9x` worse).
     - Because $\mathrm{TTS}_{99\%}(t_f) \ge t_f$, the achieved stoquastic optima at $T=0.20$ certify unconditionally that no larger $t_f$ above the tested window can allow Albash or Capecci to beat stoquastic QA.
   - We explain the exact physics in `SOLUTION.md` (`## Derivation` Sec. 2): in the long-$t_f$ Markovian regime ($\eta t_f \gg 1$), stoquastic QA benefits from decoherence-assisted thermal relaxation over the small classical $s=1$ barrier ($\beta\Delta f_{\mathrm{cl}}(0.20) = 0.03632$, $N\beta\Delta f_{\mathrm{cl}} = 1.74$ at $N=48$), whereas frustrated $XX$ catalysts trigger early $S \ll N/2$ $\mathrm{QP2}$ collapse and delay the ferromagnetic window.
4. **Weak-Strong Cluster & Two-Ring common-window checks (`verify.py` Sec. 5 & 6):**
   - Weak-strong cluster (`verify.py` Sec. 5) now runs **both** $\lambda=0$ and $\lambda=2.275$ across all four regimes (`closed`, `eta=1e-3 T=0.20`, `eta=1e-2 T=0.20`, `eta=1e-2 T=0.50`) over a common $t_f \in [4, 64]$ grid with an assertion verifying that every optimum ($t_f^* \in \{8, 16\}$) is strictly interior.
   - Two-ring noiseless runs (`verify.py` Sec. 6) optimize over the common wide grid $t_f \in [4, 256]$ for all $\lambda \in \{0.0, -2.0, 1.5\}$.
