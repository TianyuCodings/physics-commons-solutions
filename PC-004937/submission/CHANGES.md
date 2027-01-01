# Revision Summary for PC-004937 (Issue #12904)

This revision directly addresses both numbered reviewer requests from the review comment on issue `#12904`.

---

## Reviewer Request 1

> "Please withdraw or correct the statement that inversion symmetry gives g ∝ q² and |g|² ∝ q⁴ exactly (result iv, Derivation §4, the "Bloch q⁴" labels and the matching check in verify.py): for the same-orbital t2g matrix element inversion makes g odd in q, so a linear term is allowed (generically |g|² ∝ q²), and arXiv:2501.17230 says only that the octopole and higher terms vanish as q → 0 (in our rerun λ hardly depends on the form chosen below q = 0.05 Bohr⁻¹)."

### Changes Made
1. **Withdrew all erroneous $g \propto q^2$ / $|g|^2 \propto q^4$ claims and removed all `"Bloch q⁴"` labels:**
   - Removed every claim that inversion symmetry forces $g^{\mathcal{S}}(\mathbf{q}) \propto q^2$ and $|g^{\mathcal{S}}(\mathbf{q})|^2 \propto q^4$ from `## Result`, `## Which open part` (item iv), `## Derivation` §4, all summary tables, `## Verification`, `## Comparison with known results`, and `verify.py`.
2. **Corrected the symmetry derivation in `## Derivation` §4 and `## Which open part` (item iv):**
   - Proved directly from cubic $Pm\bar{3}m$ inversion symmetry $\mathcal{I}: \mathbf{r} \to -\mathbf{r}$ (where all 5 atoms sit on centrosymmetric Wyckoff sites, so $D(-\mathbf{q}) = D(\mathbf{q}) = D^*(\mathbf{q})$ identically and each Ti $t_{2g}$ density $|\phi_{i\mathbf{0}}(\mathbf{r})|^2$ is even) that the same-orbital matrix element $g^{\mathcal{S}}_{ii,\mathbf{q},\nu}(\mathbf{0})$ (and Bloch $g^{\mathcal{S}}_{mm,\nu}(\mathbf{0}, \mathbf{q})$ at $\mathbf{k}=\mathbf{0}$) is **strictly odd in $\mathbf{q}$** in a continuous real Cartesian polarization gauge ($\mathbf{e}_{\kappa\nu}(-\mathbf{q}) = +\mathbf{e}_{\kappa\nu}(\mathbf{q})$ exactly for odd-parity zone-center modes $\Gamma_{\mathrm{vib}} = 4T_{1u}\oplus T_{2u}$), while $\mathcal{I}\mathcal{T}$ enforces $g^{\mathcal{S}}_{mm,\nu}(\mathbf{k}, \mathbf{0}) = 0$ at all $\mathbf{k}$ and the radial LO gauge gives the same $O(q)$ scaling.
   - Consequently, the $O(q^0)$ term vanishes identically for all 12 optical branches (giving the optical-mode real-space sum rule $\sum_{\mathbf{R}} U^{\mathrm{ph},\mathcal{S},(\nu)}_{i\mathbf{0}, i\mathbf{R}}(i\nu_n) = 0$; noting also the 3 acoustic branches' $1.18\%$ weight and static $\nu_n = 0$ limit), the dynamical quadrupole tensor $Q_{\kappa\alpha}^{\beta\gamma} \equiv 0$ identically (citing Brunin *et al.* `2002.00628` and Poncé *et al.* `2207.10190`), **an analytic $O(q^2)$ term in $g^{\mathcal{S}}$ is forbidden**, and a **linear $O(q)$ term is symmetry-allowed** (matching both the local Ti–O bond-stretching gradient coupling $D^{(xy)}_{\kappa,xx}=D^{(xy)}_{\kappa,yy}\neq 0, D^{(xy)}_{\kappa,zz}\neq 0$ and the electrostatic octopole term $O(q^3/q^2) = O(q)$ of Park *et al.* `2003.13782`), giving generically $|g^{\mathcal{S}}|^2 \propto q^2$ as $q \to 0$.
   - Stated accurately that `arXiv:2501.17230` says only that the deformation potential includes octopole and higher-order terms that vanish as $\mathbf{q} \to \mathbf{0}$.
3. **Updated `verify.py` and added an explicit low-$q$ insensitivity suite (Suite 7a):**
   - Replaced the erroneous $q^4$ continuation and `f(0.005)/f(0.01) == 0.0625` assertion in `verify.py` with the symmetry-allowed quadratic asymptotic $f_{\mathrm{LO1}}(q) \propto q^2$ below $q = 0.01\;\mathrm{Bohr}^{-1}$ (`f(0.005)/f(0.01) == 0.25`) plus an explicit 3D Gauss–Legendre quadrature check on a Ti $3d_{xy}$ orbital in a 6-O $\mathrm{TiO}_6$ octahedron in Suite 1 (verifying $M(\mathbf{0})=0$, $M(-\mathbf{q})=-M(\mathbf{q})$, exact $D_{4h}$ gradient tensor $D_{xx}=D_{yy}\neq 0, D_{zz}\neq 0, D_{\alpha\neq\beta}=0$, and $|g^{\mathcal{S}}(2\mathbf{q})/g^{\mathcal{S}}(\mathbf{q})|^2 = 4.000$).
   - Added **Suite 7a**, comparing five low-$q$ forms below $q = 0.05\;\mathrm{Bohr}^{-1}$ (`q2<0.01`, `q2<0.05`, `q4<0.05`, constant floor `const<0.05`, zero floor `zero<0.05`) across $n \in [10^{17}, 10^{21}]\;\mathrm{cm}^{-3}$ (Set A, 3-band $GW_0$, $T = 1\;\mathrm{K}$). Confirmed quantitatively that $\lambda_{GW_0}$ is essentially independent of the form below $q = 0.05\;\mathrm{Bohr}^{-1}$:
     - `LO-1 Fig. 3c`: $|q^2 - q^4| \le 0.0071\%$ everywhere ($0.0030\%$ at $10^{20}$, $0.0006\%$ at $10^{21}$); max spread across all five forms $\le 0.0388\%$.
     - `All-15 sens.`: $|q^2 - q^4| \le 0.0135\%$ everywhere ($0.0050\%$ at $10^{20}$, $0.0005\%$ at $10^{21}$); max spread across all five forms $\le 0.0736\%$.

---

## Reviewer Request 2

> "Please revise the "Bloch" results and the conclusions drawn from them: Fig. 3c gives the momentum dependence of LO-1 only (about 49% of the static attraction), but verify.py applies it to the sum of all 15 modes; in our rerun (Set A) with the profile on LO-1 alone and the other modes left q-independent, the change in λ at 1 K went from +33% to +20% at 10²¹ cm⁻³ (Tc from 1.31 K to 0.46 K) and from −0.5% to +1.0% at 10²⁰ cm⁻³, so either justify the q dependence of the other modes or present these runs as an assumption-dependent sensitivity test rather than symmetry-exact results."

### Changes Made
1. **Implemented mode-resolved momentum weighting in `verify.py` (`U_ph_def_qnu`) and reported the LO-1-only Fig. 3c model as the primary momentum-resolved result:**
   - Directly verified from the vector source `Uph_modes.pdf` and `main_letter.tex` of `arXiv:2501.17230` that Fig. 3c plots **only LO-1** ($-0.9111\;\mathrm{eV}$, $49.03\%$ of $U^{\mathrm{ph,st},\mathcal{S}}$) and that no $q$-profiles are published for LO-2 ($33.94\%$) or the remaining 13 modes ($17.03\%$), while the companion paper (`arXiv:2502.00103`, MgO) shows that TO modes can peak near the zone boundary rather than mid-BZ.
   - Computed **`LO-1 Fig. 3c`** (applying the digitized Fig. 3c profile strictly to LO-1 and leaving the remaining 14 modes $q$-independent at their Wannier on-site average) across all densities, $T_c(n)$, kernel-vs-$Z$ decompositions, Ward-conserving `scGW`, and sensitivity suites for both Set A and Set B.
2. **Reclassified uniform all-15-mode scaling as an assumption-dependent sensitivity upper envelope and added a complete sensitivity bracket for the unplotted 14 modes (Table 3):**
   - Removed all claims that scaling all 15 modes by Fig. 3c is "symmetry-exact".
   - Added two additional assumption-dependent sensitivity runs bracketing the unplotted 14 modes:
     - **`LO-1+ZB14` (conservative lower sensitivity bound):** Fig. 3c on LO-1 + a monotonic zone-boundary-weighted $q^2$ profile $f_{\mathrm{ZB}}(q) = \frac{5}{3}(q/k_{\mathrm{BZ}})^2$ on the remaining 14 modes (vanishing as $q^2$ at $\Gamma$ with no mid-BZ peak).
     - **`LO-1+LO-2` (intermediate sensitivity test):** Fig. 3c on the two dominant Ti–O bond-stretching LO branches ($82.97\%$), remaining 13 modes local.
     - **`All-15 sens.` (upper sensitivity envelope):** Fig. 3c on all 15 modes (explicitly labeled as an assumption-dependent sensitivity envelope).
3. **Revised headline conclusions in `## Result`:**
   - **Optimal doping ($n = 10^{20}\;\mathrm{cm}^{-3}$):** Withdrew the claim that restoring cubic symmetry eliminates the boost ($\Delta\lambda = -0.50\%$). Now reports clearly that the strictly on-site truncation gives $+3.01\%$ (Set A) / $+3.66\%$ (Set B), applying Fig. 3c solely to LO-1 reduces this to a smaller *positive* boost of **$+1.03\%$** (Set A, $T_c: 1.037 \to 1.143\;\mathrm{K}$, $1.10\times$) / **$+1.35\%$** (Set B, $1.174 \to 1.321\;\mathrm{K}$, $1.13\times$), and the assumption-dependent sensitivity bracket for the unplotted 14 modes spans **$-0.70\%$ to $+1.03\%$** (Set A) / **$-0.65\%$ to $+1.35\%$** (Set B), showing that the exact sign of the small optimal-doping shift depends on the unplotted low-$q$ profiles of LO-2 and the lower branches.
   - **Overdoped flank ($n = 10^{21}\;\mathrm{cm}^{-3}$):** Reports the directly supported **`LO-1 Fig. 3c`** enhancement (**$+19.97\%$**, $T_c = 0.4592\;\mathrm{K}$, $24.0\times$ in Set A; **$+20.88\%$**, $T_c = 0.5563\;\mathrm{K}$, $24.0\times$ in Set B) alongside the full assumption-dependent sensitivity bracket from $+10.62\%$ ($T_c = 0.1448\;\mathrm{K}$, $7.57\times$, `LO-1+ZB14`) through $+13.23\%$ ($0.2144\;\mathrm{K}$, on-site) to $+33.32\%$ ($1.3053\;\mathrm{K}$, `All-15 sens.`), demonstrating that the strong overdoped enhancement is robust across every momentum prescription.

---

## Old vs. New Numbers Comparison (3-Orbital Ti $t_{2g}$, $GW_0$, Set A: $\epsilon_0 = 409$)

| Quantity ($T = 1\;\mathrm{K}$ unless noted) | Previous `"Bloch q⁴"` (all 15 modes, $q^4$) | New **`LO-1 Fig. 3c`** (LO-1 only, $q^2$, other 14 local) | New Sensitivity Bracket (`LO-1+ZB14` / `LO-1+LO-2` / `All-15 sens.`) | Strictly On-site (unchanged baseline) |
|---|---:|---:|---:|---:|
| $\Delta\lambda_{GW_0}/\lambda$ at $10^{18}\;\mathrm{cm}^{-3}$ | $-3.20\%$ | **$-2.57\%$** | $-2.31\%$ / $-3.01\%$ / $-3.20\%$ | $-1.75\%$ |
| $\Delta\lambda_{GW_0}/\lambda$ at $10^{19}\;\mathrm{cm}^{-3}$ | $-2.66\%$ | **$-1.71\%$** | $-1.93\%$ / $-2.37\%$ / $-2.66\%$ | $-0.55\%$ |
| $\Delta\lambda_{GW_0}/\lambda$ at $10^{20}\;\mathrm{cm}^{-3}$ | $-0.50\%$ | **$+1.03\%$** | $-0.70\%$ / $-0.05\%$ / $-0.50\%$ | $+3.01\%$ |
| $T_c$ at $10^{20}\;\mathrm{cm}^{-3}$ (No Def $= 1.037\;\mathrm{K}$) | $0.989\;\mathrm{K}$ ($0.95\times$) | **$1.143\;\mathrm{K}$ ($1.10\times$)** | $0.971$ / $1.033$ / $0.989\;\mathrm{K}$ | $1.359\;\mathrm{K}$ ($1.31\times$) |
| $\Delta\lambda_{GW_0}/\lambda$ at $3\times 10^{20}\;\mathrm{cm}^{-3}$ | $+5.44\%$ | **$+5.80\%$** | $+2.12\%$ / $+5.51\%$ / $+5.44\%$ | $+6.73\%$ |
| $T_c$ at $3\times 10^{20}\;\mathrm{cm}^{-3}$ (No Def $= 0.304\;\mathrm{K}$) | $0.593\;\mathrm{K}$ ($1.95\times$) | **$0.619\;\mathrm{K}$ ($2.03\times$)** | $0.401$ / $0.598$ / $0.593\;\mathrm{K}$ | $0.684\;\mathrm{K}$ ($2.25\times$) |
| $\Delta\lambda_{GW_0}/\lambda$ at $10^{21}\;\mathrm{cm}^{-3}$ | $+33.32\%$ | **$+19.97\%$** | $+10.62\%$ / $+27.82\%$ / $+33.32\%$ | $+13.23\%$ |
| $T_c$ at $10^{21}\;\mathrm{cm}^{-3}$ (No Def $= 0.0191\;\mathrm{K}$) | $1.305\;\mathrm{K}$ ($68.3\times$) | **$0.459\;\mathrm{K}$ ($24.0\times$)** | $0.145$ / $0.900$ / $1.305\;\mathrm{K}$ | $0.214\;\mathrm{K}$ ($11.2\times$) |
| $\Delta\lambda_{\mathrm{scGW}}/\lambda$ at $10^{20}$ / $10^{21}\;\mathrm{cm}^{-3}$ | $+0.37\%$ / $+32.92\%$ | **$+2.37\%$ / $+24.75\%$** | — / — / $+0.37\%$ / $+32.92\%$ | $+4.70\%$ / $+18.70\%$ |
| Low-$q$ Suite 1 check `f(0.005)/f(0.01)` | `0.0625` ($q^4$, withdrawn) | **`0.2500`** ($\lvert g\rvert^2 \propto q^2$) | Max spread $<0.074\%$ below $q=0.05\;\mathrm{Bohr}^{-1}$ | $f \equiv 1$ |

### Additional Quality & Reproducibility Improvements
- Verified all 10 cited sources directly from primary LaTeX/PDF files (adding opened multipole/SrTiO$_3$ references `2002.00628`, `2003.13782`, `2207.10190`, `1912.01509`, and removing the stale reference to a nonexistent local `earlier_submissions.json` file).
- Optimized `verify.py` (exact Gram-SVD frequency compression in the gap solver at $\text{tol} = 10^{-7}$, vectorized imaginary-time `scGW` bubble with independent bare-$G_0$ vs. Lindhard unit test, fused Suite 3+5 solves, warm-started $T_c$ bracketing, cgroup-aware worker sizing), completing all 7 suites (402 tasks) in ~1–2 min (well under 5 min) with exit code `0` from `/tmp` using stdlib + `numpy` + `scipy` only.
