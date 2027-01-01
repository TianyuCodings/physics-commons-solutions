# Revision Log (`CHANGES.md`) for PC-2619 (Issue #12769)

This revision directly addresses all three reviewer requests on Issue #12769, updating `SOLUTION.md` and `verify.py` (with complete primary-source literature verification against opened arXiv sources).

---

## Request 1: Correct Chen et al. (`arXiv:2203.06817`) provenance & narrow claims to a calibrated semi-microscopic model

- **Before (`previous/SOLUTION.md` Sec. 4.1, Result, Claim, Sources):**
  - Sec. 4.1 cited Chen et al. (`arXiv:2203.06817`) as *ab initio* DFPT in $\mathrm{Ta_2NiSe_5}$ and summed $|g_{v_1 c_1}^{(B_{2g})}| = 52.4\,\mathrm{meV}$ ($7.90\,\mathrm{meV}$) and $|g_{v_1 c_2}^{(B_{1g})}| = 50.8\,\mathrm{meV}$ ($6.37\,\mathrm{meV}$) to claim $\lambda_{2\rm modes} \approx 0.98$, using this to argue that $\lambda_{\rm bare}\langle\omega^2\rangle = 950\text{--}1050\,\mathrm{meV}^2$ was grounded in published $\mathrm{Ta_2NiSe_5}$ DFPT values.
  - Title, Result, and Claim described the full framework as a "quantitative microscopic theory ... grounded in published values".
- **After (`SOLUTION.md` Sec. 4.1, Title, Result, Claim, Which open part, Sources):**
  - Audited `arXiv:2203.06817` (`TNS_paper_main.tex`, Eq. `eq:DFTEPC`) verbatim: Chen et al. (*Phys. Rev. Research* **5**, 043089, 2023) computed those two matrix elements in the stable orthorhombic reference compound **$\mathrm{Ta_2NiS_5}$** (because orthorhombic $\mathrm{Ta_2NiSe_5}$ has unstable imaginary modes), and they are zone-center ($\mathbf{k}=\Gamma, \mathbf{q}=0$) **interband** valence-to-conduction ($v_1\text{--}c_1$, $v_1\text{--}c_2$) hybridization couplings—not finite-$\mathbf{q}$ **intraband** $\mathrm{CB}_1\text{--}\mathrm{CB}_1$ cooling couplings in monoclinic $\mathrm{Ta_2NiSe_5}$. Removed the invalid $\lambda_{2\rm modes} = 0.98$ estimate.
  - Audited Windgätter et al. (`2105.13924`), Subedi (`2002.08352`), Baldini et al. (`2007.02909`), Larkin et al. (`1807.10035`), and Golež et al. (`2112.06298`), confirming no published *ab initio* calculation in monoclinic $\mathrm{Ta_2NiSe_5}$ provides intraband $\mathrm{CB}_1$ $\lambda_{\rm bare}\langle\omega^2\rangle$ or $N_{\rm sc}^{\rm eff}$.
  - Stated plainly throughout `SOLUTION.md` that while the $G_0 W_0$/RPA refutation (Part A), polar Fröhlich bound (Sec. 3.2), and 3D BZ dynamical RPA screening factors (Sec. 3.3) are zero-free-parameter microscopic calculations, the kinetic cooling model (Part C) is a **semi-microscopic calibrated model** in which $\lambda_{\rm bare}\langle\omega^2\rangle$ ($950\text{--}983\,\mathrm{meV}^2$ ODE M4; $1145.7\,\mathrm{meV}^2$ ODE M3; $1050\,\mathrm{meV}^2$ BKE) and $N_{\rm sc}^{\rm eff} = 3.0$ are **fitted effective parameters calibrated against Mor et al.'s tr-ARPES $a(F)$ data** (alongside phenomenological $\tau_{\rm ee} = 15\,\mathrm{fs}$ in the BKE and $f_A = 0.45$).

---

## Request 2: Disclose parameter changes between rows, run common-parameter & deterministic-refit ablations, and re-justify required ingredients

- **Before (`previous/verify.py` lines 585–616; `previous/SOLUTION.md` Sec. 4.3):**
  - Undisclosed parameter changes across the ablation table: $\lambda_{\rm bare}\langle\omega^2\rangle = [540, 630, 990, 950]\,\mathrm{meV}^2$ for M1–M4, yielding MAPE $= [37.0\%, 14.5\%, 13.1\%, 6.7\%]$.
  - Undisclosed simultaneous changes in the $f_A = 0.60$ sensitivity row: $\lambda_{\rm bare}\langle\omega^2\rangle = 900\,\mathrm{meV}^2$ and $N_{\rm sc} = 2.8$ (reporting MAPE $= 7.0\%$, $R^2 = 0.9856$).
  - Undisclosed $N_{\rm sc}$ sensitivity (not shown in sensitivity table) and BKE evaluated only at $1050\,\mathrm{meV}^2$.
  - Claimed that *"all four ingredients are quantitatively required"*, specifically asserting that adding Mor Fig. 7(a) recombination $\beta_{\rm CB}(F)$ halved MAPE from $13.1\%$ (M3) to $6.7\%$ (M4).
- **After (`verify.py` Check 4 `[1a]`–`[4]`; `SOLUTION.md` Sec. 4.3 Tables 1–3):**
  - **Explicit disclosure** of all parameter changes in the previous version.
  - **Strict common-parameter ablations (Table 1):**
    - Common $\lambda_{\rm bare}\langle\omega^2\rangle = 950\,\mathrm{meV}^2$: M1–M4 MAPE $= \mathbf{52.3\%, 21.6\%, 17.4\%, 6.7\%}$ (matching the reviewer's rerun `52, 22, 17, 6.7%`).
    - Common $\lambda_{\rm bare}\langle\omega^2\rangle = 540\,\mathrm{meV}^2$: M1–M4 MAPE $= \mathbf{37.0\%, 20.1\%, 107.1\%, 65.4\%}$ (matching the reviewer's rerun `37, 20, 107, 65%`).
  - **Deterministic 1-parameter optimal-refit ablation (Table 2, bounded Brent minimization of 8-fluence MAPE over $\lambda_{\rm bare}\langle\omega^2\rangle \in [150, 2500]\,\mathrm{meV}^2$ for all $2^3 = 8$ mechanism subsets):**
    - `S000 [M1]` (pure $T_e$, $N_{\rm sc}=24$): $\lambda^* = 523.3\,\mathrm{meV}^2$, ratio $1.73\times$, $p_E = 1.08$, MAPE $= 36.5\%$, $R^2 = +0.105$.
    - `S100 [M2]` (HP only, $N_{\rm sc}=3$): $\lambda^* = 654.2\,\mathrm{meV}^2$, ratio $3.94\times$, $p_E = 1.38$, RMSE $= 50.2\,\mathrm{fs}$, MAPE $= 13.8\%$, $R^2 = +0.944$.
    - `S010` (RPA only, $N_{\rm sc}=24$): $\lambda^* = 791.1\,\mathrm{meV}^2$, ratio $2.94\times$, $p_E = 0.85$, MAPE $= 21.1\%$, $R^2 = +0.840$.
    - `S011` (RPA + Rec, $N_{\rm sc}=24$): $\lambda^* = 702.9\,\mathrm{meV}^2$, ratio $3.34\times$, $p_E = 0.85$, MAPE $= 17.0\%$, $R^2 = +0.902$.
    - `S101` (HP + Rec, $N_{\rm sc}=3$, no RPA): $\lambda^* = 548.1\,\mathrm{meV}^2$, ratio $3.96\times$, $p_E = 1.26$, RMSE $= 44.4\,\mathrm{fs}$, MAPE $= 13.7\%$, $R^2 = +0.940$.
    - **`S110 [M3]` (HP + RPA, $N_{\rm sc}=3$, NO rec):** $\lambda^* = 1145.7\,\mathrm{meV}^2$, ratio $5.53\times$, $p_E = 1.10$, RMSE $= 36.2\,\mathrm{fs}$, **MAPE $= 6.6\%$**, $R^2 = +0.9726$.
    - **`S111 [M4]` (HP + RPA + Rec, $N_{\rm sc}=3$):** $\lambda^* = 983.0\,\mathrm{meV}^2$, ratio $5.47\times$, $p_E = 1.03$, RMSE $= 36.7\,\mathrm{fs}$, **MAPE $= 6.6\%$**, $R^2 = +0.9736$.
  - **2-parameter $(N_{\rm sc}, \lambda^*)$ trade-off scan (Table 3) & revised conclusion:**
    - **Withdrawn claim on $\beta_{\rm CB}(F)$:** Recombination $\beta_{\rm CB}(F)$ is **not** required to fit Fig. 3(c–d); under consistent refitting M3 and M4 give identical $6.6\%$ MAPE (the earlier $13.1\% \to 6.7\%$ jump was an artifact of non-optimal $990\,\mathrm{meV}^2$ for M3). $\beta_{\rm CB}(F)$ is retained in M4 only for physical consistency with Fig. 7(a), shifting $\lambda^*$ down by $14\%$.
    - **Re-justified necessity of the three core ingredients:** (1) rising $T_e(F)$, (2) hot-phonon bottleneck ($N_{\rm sc} \approx 2.5\text{--}3.5$; without it even RPA+Rec caps ratio at $3.34\times$, MAPE $= 17.0\%$), and (3) 3D BZ dynamical RPA screening (without RPA, across all $N_{\rm sc} \in [2, 6]$, best MAPE is $11.2\%$ for HP-only and $10.9\%$ for HP+Rec at $N_{\rm sc}=2.5$, both severely distorting the energy exponent to $p_E = 1.56$ / $1.38$ and Fig. 3c RMSE to $62.5$ / $55.1\,\mathrm{fs}$, whereas adding RPA restores $p_E = 1.03\text{--}1.10$, RMSE $= 36\,\mathrm{fs}$, and MAPE $= 6.6\%$).
  - **Strict 1-at-a-time sensitivity audit around Fiducial M4 ($\lambda\langle\omega^2\rangle = 950\,\mathrm{meV}^2, N_{\rm sc} = 3.0$):**
    - $N_{\rm sc} = 2.0$ (fixed others): MAPE $= \mathbf{25.2\%}$, $R^2 = +0.100$ (matching reviewer's `25%`); $N_{\rm sc} = 4.0$: $11.5\%$; $N_{\rm sc} = 6.0$: MAPE $= \mathbf{18.1\%}$, $R^2 = +0.713$ (matching reviewer's `18%`).
    - $f_A = 0.60$ strictly at fixed $\lambda = 950, N_{\rm sc} = 3.0$: MAPE $= \mathbf{9.8\%}$, $R^2 = 0.9430$, ratio $4.57\times$ (vs. previously undisclosed $7.0\%$); explicitly labeled 1-param refit at $N_{\rm sc} = 3.0$ gives $\lambda^* = 854.5\,\mathrm{meV}^2$, MAPE $= 8.0\%$, $R^2 = 0.9851$.
    - BKE now reported at both common ODE $\lambda = 950\,\mathrm{meV}^2$ (MAPE $= 15.4\%$, $R^2 = 0.9129$, RMSE $= 24.4\,\mathrm{fs}$) and BKE-calibrated $1050\,\mathrm{meV}^2$ (MAPE $= 8.6\%$, $R^2 = 0.9763$, RMSE $= 24.0\,\mathrm{fs}$).

---

## Request 3: Correct same-band 1D cosine e–e collision kinematics & evaluate the $k_2 = \pi/a - k_1$ channel

- **Before (`previous/SOLUTION.md` Result & Sec. 2.3; `previous/verify.py`):**
  - Incorrectly stated that in a single 1D cosine band, energy and momentum conservation admits only the trivial swap solution $k_2 = k_1 - q$ (zero net population decay), and omitted the second Lindhard root from Check 2's channel evaluation.
- **After (`SOLUTION.md` Result & Sec. 2.3; `verify.py` Check 2):**
  - Derived and verified numerically (residual $3.11\times 10^{-15}\,\mathrm{eV}$) the exact trigonometric factorization
    $$\varepsilon(k_1) + \varepsilon(k_2) - \varepsilon(k_1 - q) - \varepsilon(k_2 + q) = 8t\sin\!\left(\frac{qa}{2}\right)\cos\!\left(\frac{k_1+k_2}{2}a\right)\sin\!\left(\frac{k_1-k_2-q}{2}a\right) = 0,$$
    identifying both the trivial swap ($k_2 = k_1 - q$, Lindhard root 1) and the **nontrivial particle-hole-symmetric / umklapp branch $k_2 = \pi/a - k_1 \pmod{2\pi/a}$** (Lindhard root 2, conserving $\varepsilon(k_1)+\varepsilon(k_2) = 2E_{\rm CBM} + 4t$ for every $q$, FGR Jacobian verified to $1.37\times 10^{-8}$).
  - Computed $\tau_{\rm ee2}(E; F, T_e)$ explicitly with our RPA screening across $E = [0.32, 0.44, 0.70, 1.00, 1.25]\,\mathrm{eV}$:
    - **$T_e = 1000\,\mathrm{K}$:** negligible ($\tau_{\rm ee2} > 10^5\,\mathrm{fs}$ at $1.25\,\mathrm{eV}$, $F=1.122$; $\infty$ at $F=0.041$).
    - **$T_e = 3500\,\mathrm{K}$, $F_{\rm inc} = 1.122\,\mathrm{mJ\,cm^{-2}}$:**
      - Uniform `gw_ta2nise5` benchmark grid ($\omega > 10\,\mathrm{meV}$): $[46289, 10239, 2444, 369.6, \mathbf{75.0}]\,\mathrm{fs}$ (matching the reviewer's $\sim 75\,\mathrm{fs}$ estimate at $1.25\,\mathrm{eV}$).
      - Converged singularity-free Gauss–Legendre ($\omega > 10\,\mathrm{meV}$): $[47735, 9414, 2159, 328.9, \mathbf{68.1}]\,\mathrm{fs}$; full $|\omega| > 10\,\mathrm{meV}$ (including energy-gain $\omega < 0$): $[16220, 4186, 905.5, 136.0, \mathbf{28.5}]\,\mathrm{fs}$; Mor resolution cutoff $\omega > 50\,\mathrm{meV}$ at $1.25\,\mathrm{eV}$: $125.6\,\mathrm{fs}$ ($47.2\,\mathrm{fs}$ all $\omega$); IR-finite energy-redistribution time $\tau_{E,\mathrm{ee2}}(1.25\,\mathrm{eV}) = \mathbf{775.9}\,\mathrm{fs}$; mid-fluence $T_e = 2350\,\mathrm{K}$: $337.2\,\mathrm{fs}$.
    - Proved quantitatively why this channel still cannot explain Mor et al.'s $\tau(E;F)$ (exponential $701\times$ energy drop across $0.32\text{--}1.25\,\mathrm{eV}$ vs. $3.9\times$ $1/E$; $>10^4\times$ acceleration with fluence/$T_e$, opposite sign; collinear $v(k_2)=v(k_1)$ soft-transfer dominance; exact pair energy conservation and thermal detailed-balance cancellation to $2.50\times 10^{-20}$), while acting as an auxiliary high-$T_e$, high-$E$ internal thermalization channel alongside impact ionization and e–h scattering.
