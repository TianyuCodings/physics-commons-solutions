# Revision Summary for PC-006492 (Issue #15004)

This document summarizes every change made in response to the three reviewer requests on issue `#15004`, with before/after comparisons verified by `verify.py`.

---

## Request 1 — Stability and sign statements (Result point 3 & Derivation section 3)

**Reviewer request:**
> 1. Please correct the stability and sign statements in Result point 3 and Derivation section 3. Your Check 6 No-SN fits have $w_X < -1$ (CDM: $w_X=-1.072$, $\xi+3w_X=-0.095$, $P(>0)=0.454$; Total: $w_X=-1.029$, $\xi+3w_X=+0.147$, which is $d>0$ by your own definition), so not every fit lies in the $w_X>-1, \xi+3w_X>0$ quadrant, and negative values are not disfavored for every dataset. Gavela et al. (`arXiv:0901.1611`), which you cite, tie runaway growth to $d>1$, so please also justify or drop calling the published fits with $d=+0.17$ and $+0.39$ unstable.

**Changes made:**
1. **Dropped calling `2512.07281` ($\mathbf{d}_0 = +0.394$) and `2607.12283` ($\mathbf{d}_0 = +0.172$) unstable, and derived the super-Hubble linear stability thresholds (Derivation Section 3, Theorem 3; Check 2):**
   - *Before:* Claimed $\mathbf{d} > 0$ implies early-time runaway instability, called `2512.07281` ($\mathbf{d} = +0.394$) and `2607.12283` ($\mathbf{d} = +0.172$) "perturbatively unstable", and claimed $95.9\%$–$97.6\%$ of the reproduced SN-combined posterior mass lay in an "unstable $\mathbf{d} > 0$ regime".
   - *After:* Analyzed the homogeneous $2\times 2$ super-Hubble ($k \ll \mathcal{H}$) dark-energy perturbation matrix $M$ from Gavela et al. (`0901.1611` Eqs. 333–341) in the $a \to 0$ limit ($\delta[\mathbf{d}] = \mathcal{O}(\kappa a^\xi) \to 0$). Proved $\det(M_{\mathrm{geo}}) = 3(\hat c_{sX}^2 - w_X)(1 + q - 3\mathbf{d}_0)$ (verified to $3.6\times 10^{-14}$ across 200 random parameter draws in `verify.py`), giving linear growing-mode thresholds $\mathbf{d}_0 > 2/3$ in radiation domination ($q = 1$) and $\mathbf{d}_0 > 1/2$ in matter domination ($q = 1/2$) for geodesic CDM (with Gavela et al.'s strong-coupling runaway at $\mathbf{d}_0 > 1$ giving $\lambda_+ = +3.013$ RD / $+3.855$ MD), and $\det(M_{\mathrm{comDE}}) = 3(\hat c_{sX}^2 - w_X)(1 + q) > 0$ unconditionally for comoving-DE momentum transfer (`1109.6234`). Evaluated eigenvalues directly at both published central fits:
     - `2607.12283` Union3 ($\mathbf{d}_0 = +0.172$): $\max\mathrm{Re}\,\lambda = -1.883$ (RD), $-1.633$ (MD) $\to$ **linearly stable**. In the reconciled Suite A0 posteriors, $81.7\%$–$88.4\%$ of DR2 SN-combined posterior mass lies in the weakly positive linearly stable band $0 < \mathbf{d}_0 < 1/2$, while only $3.1\%$–$8.1\%$ exceeds $\mathbf{d}_0 > 1/2$ and only $0.9\%$–$3.0\%$ exceeds $\mathbf{d}_0 > 1$.
     - `2512.07281` full dataset ($\mathbf{d}_0 = +0.394$): $\max\mathrm{Re}\,\lambda = -1.302$ (RD), $-1.052$ (MD) $\to$ **linearly stable** at the central point (noting only that its $1\sigma$ interval $w_X = -0.989 \pm 0.022$ straddles the $w_X = -1$ pole).
2. **Corrected all quadrant and sign statements for Check 6 No-SN fits (Result point 3, Derivation Section 3, Table 3, Check 3b & Check 6):**
   - *Before:* Stated in Derivation Section 3 that "Every consistent background and joint fit in our analysis lies in this [$w_X > -1, \xi + 3w_X > 0$] quadrant" and in Result point 3 that "$\xi + 3w_X < 0$ is strictly disfavored relative to $\xi + 3w_X = 0$ everywhere along the consistent profile likelihood."
   - *After:* Restricted the uniform $w_X > -1, \xi + 3w_X > 0$ ($\mathbf{d}_0 < 0$) statement strictly to all 8 consistent background-only fits (Suite B) and all 9 SN-combined multi-probe posterior means/MAPs (Suite C: $w_X \in [-0.940, -0.876]$, $\xi + 3w_X \in [+0.26, +0.63]$, $P(>0) = 0.779$–$0.912$, $P(\mathbf{d}_0 < 0) = 0.923$–$0.975$). Explicitly reported all three Check 6 No-SN fits in Result point 3, Derivation Section 3, and Table 3:
     - `No-SN CDM +L+RSD7`: $w_X = -1.072 \pm 0.131 < -1$, $\xi + 3w_X = -0.095 \pm 0.554$ ($P(>0) = 0.454$, mean $\mathbf{d}_0 = -0.44$ phantom branch, $P(\mathbf{d}_0 < 0) = 0.868$, $P(\mathbf{d}_0 > 1) = 0.077$);
     - `No-SN Tot +L+RSD7`: $w_X = -1.029 \pm 0.132 < -1$, $\xi + 3w_X = +0.147 \pm 0.593$ ($P(>0) = 0.589$, mean $\mathbf{d}_0 = +1.69 > 1$, $P(\mathbf{d}_0 < 0) = 0.824$, $P(\mathbf{d}_0 > 1) = 0.102$);
     - `No-SN CDM +L+R7+fb`: $w_X = -1.036 \pm 0.101 < -1$, $\xi + 3w_X = +0.045 \pm 0.395$ ($P(>0) = 0.564$, mean $\mathbf{d}_0 = +0.41$, $P(\mathbf{d}_0 < 0) = 0.820$, $P(\mathbf{d}_0 > 1) = 0.090$).
   - Added Check 3b (1D profile likelihood on No-SN) in `verify.py`, showing directly that the No-SN multi-probe profile is flat across $[-0.3, +0.4]$ ($\Delta\chi^2 \le 0.26$ around $0$ with $w_X = -1.044 < -1$ at $0$), so negative values of $\xi + 3w_X$ are **not** disfavored without SNe (and restricted the negative-coupling profile penalty statement strictly to the Union3/SN-combined profile).

---

## Request 2 — Reconciling Suite A with `arXiv:2607.12283` Table 2 & Controlled `SimpleMC` Ablation

**Reviewer request:**
> 2. Please either reconcile Suite A with `arXiv:2607.12283` Table 2 or weaken the claim that it reproduces that paper and explains its sign. For Union3 you get $\Delta\chi^2=-9.41$ and $\sigma=0.016$ against the published $-4.26$ and $0.023$, and without SNe $-0.041$ against $-0.022$; running the published `SimpleMC` setup with only the $\omega_{bc}$ and sound-horizon inputs changed would settle it.

**Changes made:**
1. **Audited the public `SimpleMC` repository (`https://github.com/ja-vazquez/SimpleMC`) cited in `2607.12283` and reconciled Suite A (new Suite A0, Check 4a) across BOTH DESI DR1 and DR2:**
   - Identified four specific default `SimpleMC` behaviors responsible for the entire earlier discrepancy between Suite A and `2607.12283` Table 2:
     1. `SimpleMC`'s built-in `PLK18` compressed CMB likelihood (`SimpleCMBLikelihood.py`, lines 85–92) and `rd_Brieden_approx` (`cosmoApprox.py`, line 110) evaluate $\omega_{cb}$ and $r_d$ at present-day `Ocb*h^2` (whereas `DecayLCDMCosmology.py` overrides both with `Ocbh2_early`).
     2. `DESIBAOLikelihood.py` line 36 adds `cov += 3**2` (`+9.0` to every entry of the DESI BAO covariance matrix), broadening $\Lambda$CDM ($h = 0.677 \pm 0.006, \Omega_m = 0.310 \pm 0.008$ for DR1 No-SN vs published $0.676 \pm 0.005, 0.310 \pm 0.007$) and broadening $\sigma(\xi + 3w_X)$ from $0.016$ to $0.022$–$0.024$ (DR2) and $0.031$–$0.034$ (DR1).
     3. Eq. (151) of `2607.12283` omits radiation from $E(z)^2$ in $\xi$IDE (while `LCDMCosmology` includes `Omrad/a^4 + NuContrib`), increasing $D_M(1090)$ by $0.47\%$ and shifting $\xi + 3w_X$ upward by $+0.032$ (from $-0.067$ to $-0.035$ on Union3 and $-0.057$ to $-0.023$ on No-SN; Check 4c).
     4. `SimpleMC`'s `DriverMC.py` (line 395) and `PostProcessing.py` (line 104) report `maxlike = -\max\ln\mathcal{L} = \frac{1}{2}\chi^2_{\mathrm{MAP}}$; the difference $\Delta(-\max\ln\mathcal{L}) = \frac{1}{2}\Delta\chi^2_{\mathrm{MAP}}$ matches `2607.12283` Table 2's $\Delta\chi^2_{\mathrm{MAP}}$ column across DR1 and DR2.
   - **Before vs After comparison against `2607.12283` Table 2:**

     | Dataset | Published `2607.12283` Table 2 | Previous Suite A (Before) | Reconciled Suite A0 (After) |
     |---|---|---|---|
     | **DR1 No-SN** | $-0.006 \pm 0.032$ ($\Delta = -1.21$) | *(not run)* | $-0.007 \pm 0.034$ (MAP $-0.009$, $\frac{1}{2}\Delta\chi^2 = -1.20$) |
     | **DR1 Union3** | $-0.031 \pm 0.031$ ($\Delta = -2.19$) | *(not run)* | $-0.033 \pm 0.031$ (MAP $-0.034$, $\frac{1}{2}\Delta\chi^2 = -2.19$) |
     | **DR2 No-SN** | $-0.022 \pm 0.024$ ($\Delta = -2.83$) | $-0.041 \pm 0.018$ ($\Delta\chi^2 = -5.55$) | $-0.020 \pm 0.024$ (MAP $-0.023$, $\frac{1}{2}\Delta\chi^2 = -2.81$) |
     | **DR2 Pantheon+** | $-0.029 \pm 0.022$ ($\Delta = -3.77$) | $-0.044 \pm 0.016$ ($\Delta\chi^2 = -8.50$) | $-0.031 \pm 0.022$ (MAP $-0.030$, $\frac{1}{2}\Delta\chi^2 = -3.85$) |
     | **DR2 DES-Dovekie** | $-0.031 \pm 0.023$ ($\Delta = -4.14$) | $-0.043 \pm 0.015$ ($\Delta\chi^2 = -9.63$) | $-0.032 \pm 0.023$ (MAP $-0.031$, $\frac{1}{2}\Delta\chi^2 = -4.27$) |
     | **DR2 Union3** | $-0.035 \pm 0.023$ ($\Delta = -4.26$) | $-0.046 \pm 0.016$ ($\Delta\chi^2 = -9.41$) | $-0.033 \pm 0.023$ (MAP $-0.035$, $\frac{1}{2}\Delta\chi^2 = -4.25$) |

   - Transparently noted that Kandel et al.'s private `xiIDE` class is not published and that a small $\ln\mathcal{B}_{\Lambda/\xi}$ residual ($\sim 0.3$–$1.9$ nats) remains relative to Table 2.
2. **Ran the requested controlled ablation inside the reproduced `SimpleMC` setup (new Suite A1, Check 4b, plus step-by-step MAP decomposition Check 4c):**
   - Keeping `PLK18`, `DESIBAOLikelihood` (`cov += 3**2`), `HD23`, no-radiation in $\xi$IDE, `rd_Brieden_approx`, and `2607.12283`'s Table 1 prior box fixed, and changing **only** the $\omega_{cb}$ and $r_d$ inputs from $\omega_{cb,0}$ to $\omega_{cb}^{\mathrm{early}}$ flips $\xi + 3w_X$ positive and lowers $\chi^2_{\min}$ across every DESI DR2 combination:
     - DR2 No-SN: $-0.020 \pm 0.024 \to \mathbf{+1.03 \pm 0.54}$ (MAP $+1.79$, $P(>0) = 0.9696$, $\Delta\chi^2_{\mathrm{A1}-\mathrm{A0}} = -0.58$);
     - DR2 Pantheon+: $-0.031 \pm 0.022 \to \mathbf{+1.04 \pm 0.56}$ (MAP $+1.31$, $P(>0) = 0.9627$, $\Delta\chi^2_{\mathrm{A1}-\mathrm{A0}} = -0.77$);
     - DR2 DES-Dovekie: $-0.032 \pm 0.023 \to \mathbf{+1.07 \pm 0.49}$ (MAP $+1.60$, $P(>0) = 0.9754$, $\Delta\chi^2_{\mathrm{A1}-\mathrm{A0}} = -2.04$);
     - DR2 Union3: $-0.033 \pm 0.023 \to \mathbf{+1.36 \pm 0.42}$ (MAP $+1.95$, $P(>0) = 0.9986$, $\Delta\chi^2_{\mathrm{A1}-\mathrm{A0}} = -3.55$).

---

## Request 3 — Removing unsupported claim about `arXiv:2512.07281` CMB+lensing bound & `CAMB`

**Reviewer request:**
> 3. Please remove, or demonstrate with a full Planck likelihood and a coupled Boltzmann code, the statement that the CMB+lensing bound of `arXiv:2512.07281` is ruled out unless `CAMB` kept matter uncoupled (Result point 1 and Corollary 2). Your flat valley uses a three-number CMB compression plus a lensing amplitude, while that paper used the full Planck spectra, and its implementation is inferred rather than shown.

**Changes made:**
- *Before:* Result point 1, Which open part, Derivation Corollary 2, Comparison with known results, and `verify.py` claimed that our 1D valley in compressed `CamSpec` CMB + scalar ACT DR6 $A_{\mathrm{lens}}$ "ruled out" `2512.07281`'s $\xi + 3w_X = -0.004 \pm 0.014$ CMB+lensing bound unless `CAMB` kept matter uncoupled, and inferred `2512.07281`'s internal `CAMB` implementation.
- *After:* **Completely removed** all claims that `2512.07281`'s CMB+lensing bound is ruled out or that `CAMB` kept matter uncoupled (removed from Result point 1, Which open part, Derivation Section 1, Comparison with known results, and `verify.py`). Reframed Theorem 1b strictly as a 1D background/amplitude degeneracy valley of our 4-number compressed `CamSpec` CMB + scalar ACT DR6 lensing amplitude likelihood ($\chi^2 \le 0.13$ across $\xi + 3w_X \in [-1.0, +1.5]$), explicitly noting that `2512.07281` used the full Planck 2018 TT/TE/EE (`Commander`+`SimAll`+`Plik`) plus Planck PR4 and ACT DR6 lensing power spectra in `CAMB`/`Cobaya` (whose internal coupling implementation is not published and which contain low-$\ell$ ISW, scale-dependent $C_L^{\phi\phi}$ shape, and full Boltzmann perturbation information beyond our compression), and that testing their full CMB+lensing bound requires a coupled Boltzmann code with the full Planck likelihood outside the scope of this work.

---

## Minor Editorial & Citation Fixes
- Corrected the first author attribution of `arXiv:2601.03122` from "van der Westhuizen et al. (2026)" to **Figueruelo, van der Westhuizen, Abebe & Di Valentino (2026)** (`Figueruelo et al. 2026`) after opening the primary TeX source.
- Updated `## Comparison with known results` to reference prior issue `#15004`.
- Parallelized Checks 3a and 3b in `verify.py` so the expanded 90-job verification suite finishes in `220.0s` (< 5 min, exit 0) with zero external dependencies.
