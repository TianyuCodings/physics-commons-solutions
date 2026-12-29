# Changes in Revision of PC-004598 (Issue #11939)

Each numbered reviewer request on issue `#11939` has been addressed directly, along with two additional bugs uncovered during our line-by-line mathematical and numerical audit.

---

## Response to Reviewer Request 1 (Closed-Form vs PDE Threshold, $G_w$ vs $G_*$, and GKS22 Run Classification)

1. **Withdrew claimed agreement between the thinning-fold closed-form threshold and the steady-fold PDE threshold, and withdrew the zero-parameter GKS22 onset claim:**
   - Explicitly distinguished **flux** $e$-folding amplification $G_\psi \equiv \max_\tau\ln|\psi(0,\tau)/\psi(0,0)|$ from **island-width** $e$-folding amplification $G_w \equiv \frac{1}{2}G_\psi$ everywhere in `SOLUTION.md` and `verify.py`.
   - In issue `#11939`, `verify.py` computed $G_w = \frac{1}{2}G_\psi$ ($G_w = 2, 3, 4 \iff G_\psi = 4, 6, 8$) while the text compared those PDE values (`305–1072`) against the thinning-fold closed form evaluated at $G_\psi = 3\text{--}4$ (`376–1024`). At matched $G_\psi = 3, 4, 6, 8$, the thinning-fold closed form gives $\mathrm{Re}_{\rm eff,c}^{\rm (thin)}(\mathrm{Pm}=100) = 382.3, 1046.5, 4325.8, 11840.0$ (using exact finite-$\mathrm{Pm}$ $c_\gamma^{\rm (visc)}(100)=0.783750$; $\mathrm{Pm}\to\infty$ gives $371.8, 1017.7, 4206.6, 11513.8$).
   - Explained mathematically why the two 1D models **do not agree**: the steady resistive-fold PDE keeps the fold at minimum thickness $\ell_\eta$ across the full $k$-transit (unstrained asymptotic WKB factor $\mathcal{I}_2(\infty)=3.11132$), whereas the single-pass thinning-fold integral stops immediately upon reaching $\ell_\eta$ (factor $7/10=0.70$), a $4.445\times$ prefactor ratio raised to the $7/2$ power ($\sim 185\times$ asymptotically).
   - Withdrew the claim of a zero-parameter explanation of GKS22's empirical $\mathrm{Re}_{\rm sat}\sim 10^3$ onset, explicitly noting that $\mathrm{Re}_{\rm eff,c}\propto (c_\Gamma G_\psi/c_\gamma)^{7/2}$ has steep $7/2$-power sensitivity to $O(1)$ turbulence factors (fold lifetime, $c_\Gamma$, $B_p/B_{\rm rms}$, seed noise, and 3D transverse fields).

2. **Additional critical bug found and fixed in the Section 3 PDE solver (`D1` sign error in `cheb_halfline` and `cheb_interval`):**
   - In issue `#11939`, `verify.py` constructed `Z = np.tile(z, (N+1, 1)); dZ = Z - Z.T`, giving `dZ[i,j] = z[j] - z[i]` instead of `z[i] - z[j]`, so `D1` was $-\partial_x$ rather than $+\partial_x$ (while `D2 = D1 @ D1` remained $+\partial_x^2$). Consequently, Section 3 inadvertently solved **outflow** ($-\tilde{x}\partial_{\tilde{x}}$, which also introduced spurious positive eigenvalues $+0.270$ in `D2_e + x D1_e`) rather than the self-consistent stagnation **inflow** ($+\tilde{x}\partial_{\tilde{x}}$ on the RHS) sustaining the Dawson fold.
   - Fixed `dZ = z[:, None] - z[None, :]` in both `cheb_halfline` and `cheb_interval`, verified `max|D1 @ x - 1| < 1e-11`, verified pure inflow advection-diffusion has strictly negative eigenvalues (`-1.000000, -1.999192, ...`) and matches the exact analytical Green's function to `< 1e-4`, and cross-checked $\Delta\gamma_{\rm strain}/\Gamma$ to `< 5e-4` against a completely independent stretched 2nd-order finite-difference solver (`N=220`, `Xmax=50`).
   - **Old (buggy outflow `D1`) vs New (fixed inflow `D1`) Section 3 numbers:**
     - $\Delta\gamma_{\rm strain}/\Gamma$ at $\mathrm{Re}_{\rm eff}=1000$:
       - Old: `+0.2660` ($\mathrm{Pm}=1$), `-0.0082` ($\mathrm{Pm}=3$), `-0.2409` ($\mathrm{Pm}=10$), `-0.3528` ($\mathrm{Pm}=30$), `-0.4017` ($\mathrm{Pm}=100$), `-0.4168` ($\mathrm{Pm}=300$).
       - New (verified by independent FD): `-0.1480` ($\mathrm{Pm}=1$), `+0.0725` ($\mathrm{Pm}=3$), `+0.2914` ($\mathrm{Pm}=10$), `+0.4133` ($\mathrm{Pm}=30$), `+0.4711` ($\mathrm{Pm}=100$), `+0.4897` ($\mathrm{Pm}=300$). Decomposition into induction (`dg_psi = +0.176 -> +0.495`) vs vorticity (`dg_om = -0.336 -> -0.005`) explains the physical sign flip.
     - Steady-fold PDE $\mathrm{Re}_{\rm eff,c}$ at matched $G_\psi = 3, 4, 6, 8$ ($G_w = 1.5, 2, 3, 4$):
       - Old ($\mathrm{Pm}=100$, buggy outflow): `193.6` ($G_\psi=3$), `303.8` ($G_\psi=4$), `616.5` ($G_\psi=6$), `1073.0` ($G_\psi=8$).
       - New ($\mathrm{Pm}=100$, fixed inflow): `76.7` ($G_\psi=3$), `117.5` ($G_\psi=4$), `244.1` ($G_\psi=6$), `447.4` ($G_\psi=8$).
       - New ($\mathrm{Pm}=1$, fixed inflow): `490.3` ($G_\psi=3$), `758.9` ($G_\psi=4$), `1543.2` ($G_\psi=6$), `2726.4` ($G_\psi=8$).
       - New (exact Stokes limit $\mathrm{Pm}\to\infty$): `58.9` ($G_\psi=3$), `87.7` ($G_\psi=4$), `177.8` ($G_\psi=6$), `326.2` ($G_\psi=8$).
     - Against the thinning-fold closed form at $\mathrm{Pm}=100$ (`382.3, 1046.5, 4325.8, 11840.0`), the fixed steady-fold PDE is $5.0\times$ to $26.5\times$ lower, cleanly bounding the idealized dwell vs single-pass limits.

3. **Fixed GKS22 Table I run classification:**
   - Replaced the inconsistent formula in old `verify.py` line 584 (`cg_dawson**0.7 * (Re_eff*Pm/(1+Pm))**0.2`, which implicitly set $G_\psi = 0.7$ and approximated $c_\gamma(\mathrm{Pm})$) with the consistent exact-$\mathrm{Pm}$ thinning-fold formula $\lambda_*/\ell_\eta = (0.7\,c_\gamma^{\rm (visc)}(\mathrm{Pm})/G_\psi)^{7/10}\mathrm{Re}_{\rm eff}^{1/5}$, tabulated across $G_\psi \in \{1, 2, 3, 4, 6\}$ alongside steady-fold PDE $G_\psi^{\rm (PDE)}$ (full transit and finite lifetime $\tau\le 2$).
   - **Old vs New GKS22 25-run classification counts `(Regime I, II, III)`:**
     - Old (implicit $G_\psi=0.7$ + `Re_eff < 305` cutoff): `(18, 0, 7)` (placing `d3` and `d4` in Regime III).
     - New (consistent $\lambda_*/\ell_\eta \ge 1$ and $\lambda_*/\ell_\nu \ge 1$):
       - $G_\psi = 1$: `(4, 11, 10)`
       - $G_\psi = 2$: `(16, 3, 6)`
       - $G_\psi = 3$: `(19, 2, 4)` — `d3` ($\lambda_*/\ell_\eta=1.201, \lambda_*/\ell_\nu=0.928 < 1$) and `d4` ($\lambda_*/\ell_\eta=1.024, \lambda_*/\ell_\nu=0.466 < 1$) are in **Regime II (sub-viscous tearing)**, not Regime III.
       - $G_\psi = 4$: `(22, 0, 3)` — only `c1, d1, d2` retain $\lambda_* > \ell_\eta$.
       - $G_\psi = 6$ ($G_w=3$): `(24, 0, 1)` — only `d1` ($\lambda_*/\ell_\eta=1.212$) retains $\lambda_* > \ell_\eta$.

---

## Response to Reviewer Request 2 (Dissipation-Partition Model vs GKS22 Fig. 11)

1. **Withdrew the claim that the dissipation-partition model reproduces all four features of GKS22 Fig. 11.**
2. **Demoted the sub-viscous Stokes flux-balance formula explicitly to a heuristic ansatz** with undetermined $O(1)$ parameters ($f_B, r_M, c_{\rm CB}, \sigma$), cleanly separating it from Theorem 2's rigorously proved linear inner-layer bound ($P_\nu/P_\eta < 1/2$, $=2/5$ for $n=2$, $=1/5$ at $\mathrm{Pm}=1$).
3. **Explicitly documented and numerically verified in `verify.py` both quantitative discrepancies against GKS22 Fig. 11** for $(f_B, r_M) = (0.85, 0.5)$:
   - At $\mathrm{Pm}=1$: the ansatz jumps from `0.1765` pre-tearing ($\phi_{\rm tear}=0$) to `1.3529` ($c_{\rm CB}=0$, no sub-viscous drainage) or `2.0167` ($c_{\rm CB}=0.8$) at large $\mathrm{Rm}$, contradicting GKS22 Fig. 11's $\mathrm{Rm}$-flat $\epsilon_K/\epsilon_M \approx 0.43\text{--}0.50$ across $\mathrm{Rm}=920\text{--}50{,}000$.
   - Pre-tearing ($\phi_{\rm tear}=0$): constant $f_B=0.85, \chi_{\eta,\rm fold}=1$ gives a $\mathrm{Pm}$-independent ratio `0.1765`, failing to reproduce GKS22 Fig. 11's $\sim\mathrm{Pm}^{1/3}$ growth for $\mathrm{Pm}\le 10$ at $280^3$ and $560^3$ (and Brandenburg & Rempel 2019's $\epsilon_K/\epsilon_M = 1.87\text{--}5.85$ at $\mathrm{Re}=9\text{--}43$ without tearing).
   - Retained the closed-form integral $\chi_{\eta,\rm sub}(\mathrm{Pm})\to e^{-c_{\rm CB}^2/(1+\sigma)}$ solely as a heuristic illustration of how localized sub-viscous Stokes drainage can saturate onto a finite high-$\mathrm{Pm}$ plateau, while stating clearly that a first-principles theory of $\epsilon_K/\epsilon_M(\mathrm{Rm},\mathrm{Pm})$ remains open.

---

## Response to Reviewer Request 3 (Removal of $96^2$ 2D Runs & Narrowed Scope/Claims)

1. **Completely removed Section 5 (`96^2` 2D unforced fold and magnetically forced steady runs) from both `SOLUTION.md` and `verify.py`.**
   - Acknowledged that 2D MHD cannot sustain a fluctuation dynamo, that $T_u/\epsilon_\nu \approx 1$ in magnetically forced steady runs with $F_\omega \equiv 0$ follows identically from global kinetic-energy conservation, and that a nonlinear-window dissipation ratio does not test Theorem 2's linear asymptotic inner-layer bound.
2. **Narrowed the claim, abstract (`## Result`), and scope strictly to what is mathematically proved and numerically verified:**
   - Changed `## Claim` from `improvement of the published record` to `partial result`.
   - Recommended revised issue title (for coordinator): `[PC-4598] Partial result: L^2 fold tearing class, exact finite-Pm linear inner-layer dissipation identities, strained-fold stability, and asymptotic (Rm,Pm) scaling map`.
3. **Replaced Section 5 with discriminating linear-regime verifications directly testing Theorems 1, 2, and the strained-fold PDE:**
   - Expanded global physical-space linear MHD eigenmode verification of Theorem 2 to include all three profiles (Harris $n=1$, sinusoidal $n=2$, and Zel'dovich–Dawson $n=2$) across $S=10^5\text{--}10^7$, plus an off-peak wavenumber scan at $S=10^6, \mathrm{Pm}=1$ spanning $k/k_*\in[0.25, 3.50]$ ($14\times$ in $k$) directly confirming $P_\nu/P_\eta \to 1/5$ independently of $k$ and profile while $(P_\nu+\gamma E_{\rm kin})/P_\eta$ approaches $0.50$ from below toward the Coppi regime (`0.4716` sinusoidal, `0.4661` Dawson).
   - Added independent stretched finite-difference cross-checks and exact Green's function verification for the corrected Section 3 strained-fold PDE.

---

## Additional Mathematical & Bibliographic Corrections

- **Theorem 1 Parseval derivation:** Fixed factor-of-2 typos in the intermediate Fourier sine transform of Dawson's integral ($\frac{\pi}{4}e^{-\omega^2/4}$, previously written $\frac{\pi}{2}e^{-\omega^2/4}$, and $\frac{\pi}{8}\int_0^\infty e^{-\omega^2/2}d\omega = \frac{\pi^{3/2}}{8\sqrt{2}}$, previously written $\frac{\pi}{2}\int\dots$) and verified the sine transform numerically in `verify.py`.
- **Theorem 2 power convention:** Clarified $\dot{E}_{\rm kin} \equiv 2\gamma E_{\rm kin}$ alongside $\gamma E_{\rm kin}$ so the inviscid Coppi equality $\dot{E}_{\rm kin}/P_\eta = 1$ and viscous bound $P_\nu/P_\eta < 1/2$ are unambiguous.
- **Theorem 3 $k_{B\times J}$ proof:** Added the previously omitted perpendicular-current cross-product bound $|\mathbf{B}_0\times\delta\mathbf{J}_\perp|(\ell_\nu)/(B_0^2/\lambda_*)\sim \mathrm{Re}^{-1/[4(2n+1)]}\mathrm{Pm}^{-1/2}$ ($\mathrm{Re}^{-1/20}\mathrm{Pm}^{-1/2}$ for $n=2$), completing the proof that all sub-$\lambda_*$ RMHD currents remain subdominant in $\langle|\mathbf{B}\times\mathbf{J}|^2\rangle$.
- **Sources cleanup:** Replaced misdated "Comisso et al. (2015)" (which had been missing from `## Sources`) with locally inspected **Comisso & Grasso (2016)** (`arXiv:1603.00090`), added locally inspected **Yousef et al. (2007)**, **Loureiro et al. (2013)**, **Boldyrev & Loureiro (2017, 2018)**, and restricted `## Sources` strictly to papers downloaded and verified locally.
