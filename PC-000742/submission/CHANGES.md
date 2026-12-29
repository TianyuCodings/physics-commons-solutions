# Revision Summary (`CHANGES.md`) — PC-000742 (Issue #11580)

This revision addresses every numbered reviewer request on GitHub issue `#11580`, fixes three additional mathematical/citation errors uncovered during our audit, executes and archives a complete matched-resolution suite of 11 strictly dealiased 3D Boussinesq PDE simulations (`exp1_*` and `exp2b_64x64x48`), and narrows/withdraws all unsupported claims.

---

## Reviewer Request 1: Correct Theorem 1, Relation to Deusebio, Augier & Lindborg (2014) Eq. (1.7), and Scope of Proposition 1

**Reviewer request:**
> 1. Please correct Theorem 1 and its relation to earlier work: the first displayed form of $T_{\mathrm{div}}$ has the opposite sign to the second form and to `verify.py` (the second is the correct one); in vertically homogeneous statistics the corrected $T_{\mathrm{div}} + T_{\mathrm{vert}}$ equals minus one quarter of the vertical-lag derivative of $\langle\delta w |\delta\mathbf{u}_h|^2\rangle$ at zero vertical lag, which is the horizontal-velocity form of the vertical-derivative term in Eq. (1.7) of Deusebio, Augier and Lindborg (2014); they already attributed their factor-of-two overestimate to that term, so say that yours is a decomposition of their explanation (and, in the summary claims, that Proposition 1 proves a negative linear law only for the mixed function with $\delta\mathbf{U}_G$ and an assumed downscale flux, not for the aircraft $S_3$, whose sign rests on your simulations).

**Changes made:**
1. **Corrected sign error in $\mathcal{T}_{\mathrm{div}}$ (`SOLUTION.md` Derivation §2 and `verify.py` Suite 1):**
   - **Old (wrong first form):** $\mathcal{T}_{\mathrm{div}} = \frac{1}{4}\langle d'\mathbf{u}_h\cdot\delta\mathbf{u}_h - d\mathbf{u}_h'\cdot\delta\mathbf{u}_h\rangle$ (opposite sign to the second form and `verify.py`).
   - **New (all three algebraically consistent forms):**
     $$\mathcal{T}_{\mathrm{div}}(\mathbf{r},z) = \frac{1}{4}\left\langle d\,|\mathbf{u}_h'|^2 + d'\,|\mathbf{u}_h|^2 - (d+d')(\mathbf{u}_h\cdot\mathbf{u}_h')\right\rangle = \frac{1}{4}\left\langle d\,\mathbf{u}_h'\cdot\delta\mathbf{u}_h - d'\,\mathbf{u}_h\cdot\delta\mathbf{u}_h\right\rangle = \frac{1}{8}\left\langle (d+d')|\delta\mathbf{u}_h|^2 - \delta d\,\delta(|\mathbf{u}_h|^2)\right\rangle.$$
   - Explicitly verified all three forms agree to $2.71\times 10^{-20}$ in `verify.py` Suite 1, and cleaned up the intermediate expansion of $\nabla_{\mathbf{r}}\cdot\mathbf{V}$.
2. **Downloaded and read Deusebio, Augier & Lindborg (2014, JFM 755, 294–313, HAL `hal-01392587`), proved algebraic equivalence to their Eqs. (1.7)–(1.8) under vertical homogeneity, and re-framed novelty accurately:**
   - Derived explicitly in `SOLUTION.md` Derivation §2 and verified numerically in `verify.py` Suite 1 that under vertical statistical homogeneity:
     $$\mathcal{T}_{\mathrm{div}}(\mathbf{r}) + \mathcal{T}_{\mathrm{vert}}(\mathbf{r}) = -\frac{1}{4}\left.\frac{\partial}{\partial r_z}\langle\delta w\,|\delta\mathbf{u}_h|^2\rangle\right|_{r_z=0}\quad (\text{err} = 1.76\times 10^{-19}),$$
     $$\mathcal{T}_{A,\mathrm{div}}(\mathbf{r}) + \mathcal{T}_{A,\mathrm{vert}}(\mathbf{r}) = -\frac{1}{4N^2}\left.\frac{\partial}{\partial r_z}\langle\delta w\,(\delta b)^2\rangle\right|_{r_z=0}\quad (\text{err} = 5.61\times 10^{-21}).$$
   - Credited Deusebio et al. (2014, pp. 10–11, 17, Figs. 4–7) explicitly for already attributing the $\sim 2\times$ overestimate of $\Pi_K$ to the vertical-derivative term in Eq. (1.7) (and finding the APE vertical-derivative term in Eq. 1.8 small).
   - Framed Theorem 1 accurately as a **two-term decomposition of their explanation** (valid also at fixed altitude $z$ without vertical homogeneity), and added full **APE Theorem 1 budgets** to Suites 4 & 6 (`exp1_*`), revealing *why* Deusebio et al. found a small vertical derivative for APE vs. a large one for KE: for APE, $\Delta\Pi_{A,\mathrm{div}}/\Pi_A = -0.40\text{ to }-0.89$ and $\Delta\Pi_{A,\mathrm{vert}}/\Pi_A = +0.52\text{ to }+1.33$ are individually large with opposite signs and nearly cancel in Regimes A–B ($\Pi_{S_3,A}/\Pi_A = 0.81\text{--}1.04$), whereas for KE $\Delta\Pi_{\mathrm{div}} < 0$ is reinforced by $\Delta\Pi_{\mathrm{vert}} \le 0$ in Regimes A–B ($\Pi_{S_3}/\Pi_K = 1.83\text{--}2.00$ in B) and only partially offset when $\Delta\Pi_{\mathrm{vert}}$ flips positive ($+0.23\text{ to }+0.36\,\Pi_K$) in high-$\mathrm{Ro}$ Regime C.
3. **Narrowed summary and derivation claims of Proposition 1:**
   - Stated explicitly in `Result`, `Which open part`, `Derivation §3`, and `Comparison with known results` that Proposition 1 proves a negative linear law **only for the mixed rotational–wave function** $\langle\delta U_{G,L}(|\delta\mathbf{u}_W|^2 + (\delta b_W)^2/N^2)\rangle = -2\varepsilon_W r$ under an **assumed constant downscale catalytic advection flux** $\varepsilon_W > 0$ (and horizontal isotropy), **not** for the observable aircraft $S_3(r) = \langle\delta u_L |\delta\mathbf{u}_h|^2\rangle$, whose negative sign (and $61\text{--}112\%$ share from $S_3^{GWW}$) rests on our 3D Boussinesq simulations.
   - Clarified also that replacing $\delta u_L$ by $\delta u_{R,L}$ isolates the rotational horizontal advection flux $\Pi_{S_3,R}$ with $\mathcal{T}_{\mathrm{div}} \equiv 0$ (leaving out divergent horizontal advection and vertical shear).

---

## Reviewer Request 2: Withdraw Quantitative Stratospheric Predictions of Theorem 3 at 200–500 km

**Reviewer request:**
> 2. Please withdraw or re-derive the quantitative stratospheric predictions of Theorem 3 at 200–500 km: the underlying Kafiabad et al. diffusion equation requires $\omega \gg \mathbf{U}\cdot\mathbf{k}$, but with your values ($\omega = 2f, U = 10\text{--}15\text{ m/s}$) $Uk/\omega$ is about 1.6–2.4 at 200 km and 0.6–0.9 at 500 km, and your predicted scattering cutoff (277–415 km) lies where $Uk/\omega$ is above 1, so the deposition fractions, slopes and UT-to-LS explanation drawn from them are not supported there.

**Changes made:**
1. **Withdrawn claims:** Completely removed the old Table 2 (quantitative stratospheric deposition fractions $f_{\mathrm{dep}}(200\text{ km})$, $f_{\mathrm{dep}}(500\text{ km})$, predicted LS slopes at $200\text{ km}$, the $\lambda_{\mathrm{scatt}} = 277\text{--}415\text{ km}$ scattering cutoff, and all UT-to-LS explanation claims derived from Theorem 3's diffusive optical depth).
2. **Kept only the mathematically valid core of Theorem 3 with explicit asymptotic domain:** Retained the closed-form Bessel-$I_2$ Green's function, $f_{\mathrm{dep}}$, and Kummer ${}_1F_1$ response $\mathcal{R}_p(\xi)$ strictly as the solution of the steady vertical-propagation Kafiabad, Savva & Vanneste (2019) diffusion PDE within its asymptotic validity domain ($U_{\mathrm{rms}} k_h/\omega \ll 1$, $k_h \gg K_{h*}$, $\mathrm{Ro} \ll 1$, $Q_h k_h/\omega \ll 1$), demonstrated in `verify.py` Suite 3 on a valid deep weak-eddy benchmark ($\mathrm{Ro}=0.016, \omega=1.2f \implies U k_{\mathrm{scatt}}/\omega = 0.193, k_{\mathrm{scatt}}/K_* = 14.7, Q_h k_{\mathrm{scatt}}/\omega = 0.0018$).
3. **Added quantitative KSV-breakdown audit for Earth's midlatitude UTLS (`SOLUTION.md` Derivation §5 & `verify.py` Suite 3):**
   - Proved that $U_{\mathrm{rms}} k_{\mathrm{scatt}}/\omega$ is **strictly independent of $U_{\mathrm{rms}}$** (depending only on $\omega/f$, QG spectral shape, and $N H_{\mathrm{eff}}/(f L_{\mathrm{syn}})$).
   - Computed and asserted Earth UTLS breakdown numbers ($\omega=2f, U_{\mathrm{rms}}=10\text{--}15\text{ m s}^{-1}, f=10^{-4}\text{ s}^{-1}, N_{\mathrm{LS}}=0.02\text{ s}^{-1}, L_{\mathrm{syn}}=3000\text{ km}$): $U_{\mathrm{rms}} k_h/\omega = 1.57\text{--}2.36$ at $200\text{ km}$, $0.63\text{--}0.94$ at $500\text{ km}$, and $U_{\mathrm{rms}} k_{\mathrm{scatt}}/\omega = 1.135 > 1$ for $H_{\mathrm{eff}} = 2\text{ km}$ (still $0.803 = O(1)$ for $H_{\mathrm{eff}} = 4\text{ km}$, rising to $2.01\text{--}3.62$ at $\omega = 3f\text{--}5f$).
   - Decoupled our UT-to-LS altitude-flip explanation completely from Theorem 3: it now rests strictly on our direct nonlinear 3D variable-$N(z)$ tropopause PDEs (Suite 5 and `exp2b_64x64x48`) plus elementary linear stratification scales ($H_G = f_0/(N_{\mathrm{LS}}k_h) = 0.24\text{ km}$ at $300\text{ km}$; step transmission $T_{\mathrm{trop}} = 8/9$) that do not use KSV diffusion.

---

## Reviewer Request 3: Ship Code, Parameters & Spectra for `exp1_*` ($64^2\times 48, 96^2\times 48$), Show Common-Window Resolution Dependence, and Re-evaluate $k^{-5/3}$ Convergence Claim

**Reviewer request:**
> 3. Please include the code, run parameters and output spectra for the $64\times 64\times 48$ and $96\times 96\times 48$ homogeneous runs (`exp1_*`), or withdraw the claim that $E_W, E_D$ and $E_P$ converge to $k^{-5/3}$: these files are not in the materials, the shipped `verify.py` runs give $E_W$ and $E_D$ slopes of about $-1.9$ to $-2.4$, and the quoted near $-5/3$ values use a fit window ($k = 10\text{--}22$) different from the other runs, so please also show how the slopes depend on resolution for one common window.

**Changes made:**
1. **Shipped full code, complete run parameters, and archived output spectra/fluxes/structure-functions in `/workspace/submission/PC-000742/`:**
   - `run_highres.py` (uses `Boussinesq3D` and `REGIME_BASE_CFGS` directly from `verify.py`).
   - 10 matched homogeneous runs with **identical physical forcing/damping parameters and physical integration times** across resolutions and **strict cubic dealiasing** ($3k_{\max}<N_x, 3k_{z,\max}<N_z$, eliminating the previous $2.4\times 10^{-8}$ edge-mode aliasing at $96^2\times 48$ and yielding Theorem 1 residuals $\le 9.5\times 10^{-18}$ everywhere):
     - `exp1_A_48x48x32.json`, `exp1_A_64x64x48.json`, `exp1_A_96x96x48.json`
     - `exp1_B_48x48x32.json`, `exp1_B_64x64x48.json`, `exp1_B_96x96x48.json`
     - `exp1_C_48x48x32.json`, `exp1_C_64x64x48.json`, `exp1_C_96x96x48.json`, `exp1_C_96x96x64.json` (vertical-resolution check)
   - Plus archived $64^2\times 48$ tropopause benchmark: `exp2b_64x64x48.json`.
   - Added **Suite 6** to `verify.py` to independently load, audit parameters/dealiasing/conservation, check bit-for-bit match of live Suite 4 against `exp1_*_48x48x32.json`, and recompute all slopes from raw saved spectra arrays.
2. **Reported resolution dependence on ONE common fit window $k \in [5, 10]$ (plus lattice-normalized and extended windows $[6, 14], [8, 18], [10, 22]$) and withdrew the $E_W, E_D, E_P \to k^{-5/3}$ convergence claim:**
   - **Old claim (withdrawn):** Regime C `96x96x48` on $[10, 22]$ gave $E_W\propto k^{-1.64}, E_D\propto k^{-1.60}, E_P\propto k^{-1.69}$ and claimed $E_W, E_D, E_P$ converge to $k^{-5/3}$.
   - **New matched-resolution data (Table 1 of `SOLUTION.md`):**
     - **Regime A** ($\mathrm{Ro}\approx 0.27$) on common $[5,10]$: $s_W = -2.38\ (48^2\times 32) \to -1.97\ (64^2\times 48) \to -1.98\ (96^2\times 48)$; $s_D = -2.31 \to -1.90 \to -1.92$ (approaching $-2.0$ once $k_{\max}$ hyperviscosity moves beyond $k=10$; steeper $-2.34\text{ to }-2.70$ on $[6,14]\text{--}[10,22]$).
     - **Regime B** ($\mathrm{Ro}\approx 0.57$) on common $[5,10]$: $s_W = -1.97 \to -1.69 \to -1.57$; $s_D = -1.90 \to -1.63 \to -1.47$; on $[6,14]/[8,18]/[10,22]$ at $96^2\times 48$: $s_W = -1.81\text{ to }-1.83$, $s_D = -1.77\text{ to }-1.80$, $s_P = -1.86\text{ to }-2.08$.
     - **Regime C** ($\mathrm{Ro}\approx 0.85\text{--}0.93$, zero wave forcing) on common $[5,10]$: $s_W = -1.53\ (48^2\times 32) \to -1.30\ (64^2\times 48) \to -1.45\ (96^2\times 48) \to -1.36\ (96^2\times 64)$; $s_D = -1.45 \to -1.26 \to -1.39 \to -1.28$; $s_P = -1.98 \to -1.65 \to -1.84 \to -1.75$; $s_K = -2.12 \to -1.92 \to -2.01 \to -2.00$. On $[10,22]$ at both $96^2\times 48$ and $96^2\times 64$ (agreeing to $\pm 0.02$): $s_W = -1.39\text{ to }-1.40$, $s_D = -1.34\text{ to }-1.36$, $s_P = -1.43\text{ to }-1.47$ (all **shallower than $-5/3$**), while total $E_K = E_R + E_D$ gives $-1.65\text{ to }-1.66$.
   - **Honest conclusion:** We explicitly **withdraw** the claim that $E_W, E_D, E_P$ converge to $k^{-5/3}$ at $k_{\max}\le 31$, reporting instead the robust $\mathrm{Ro}$-driven spectral shallowing on $[5,10]$, spontaneous wave generation, resolution-converged triad hierarchy ($G$-$W$-$W$ dominance), and Theorem 1 KE/APE flux budgets, while noting the finite-Re scale separation and mild $p=4$ hyperviscous bottleneck.

---

## Additional Technical Fixes Uncovered During Audit

1. **Theorem 2 thermal wind sign (`SOLUTION.md` Derivation §4 & `verify.py` Suite 2):** Fixed $\hat{b}_G = -i\frac{f_0 k_z}{k_h}\hat{u}_{G,\perp}$ (incorrect) to $\hat{b}_G = +\frac{f_0 k_z}{k_h}\hat{\phi}_{1,G}$ (verified to $2.13\times 10^{-16}$ in Suite 2).
2. **Theorem 2 modal energy denominators (`SOLUTION.md` Derivation §4 & `verify.py` Suite 2):** Fixed factor-of-2 typo in $E_{R,W}, E_{D,W}, E_{w,W}, E_{P,W}$ (denominators $4\omega^2 k^2$ and $4k^2$ so their sum equals $\frac{1}{2}|\hat{W}|^2 = E_W$, verified to $7.46\times 10^{-16}$ in Suite 2).
3. **Theorem 3 $H_{\mathrm{eff}}$ convention (`SOLUTION.md` Derivation §5):** Reconciled $U_{\mathrm{rms}}(z) = U_0 e^{-(z-z_T)/H_{\mathrm{jet}}} \implies H_{\mathrm{eff}} = H_{\mathrm{jet}}/2$ consistently between text and code.
4. **Withdrawn citation removed (`SOLUTION.md` Sources):** Checked `arXiv:2408.05734` (Lindborg 2024) directly, confirmed it was withdrawn by its author, and removed it from Sources; added opened full PDF of Deusebio, Augier & Lindborg (2014, HAL `hal-01392587`).
5. **Single-core determinism and performance of `verify.py`:** Removed `ProcessPoolExecutor` contention in Suite 4 so `verify.py` runs cleanly and deterministically under `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -W error /workspace/submission/PC-000742/verify.py`, passing all 6 suites with exit status `0` and zero warnings in `141.63 s` (`real 2m22s`, well under the `300 s` single-core limit).
