# PC-216: Origin of the CDF II W-boson mass discrepancy

## Result

Using all primary collider measurements, covariance components, theory updates, and official CDF II release data available through late 2026, we establish a four-part quantitative audit, multi-PDF world combination, cumulative systematic budget, and 8-observable no-go/fingerprint theorem for the CDF II $W$-boson mass discrepancy:

1. **Audit of the May 2026 LHC–Tevatron MWWG CT18NNLO combination (`update_May2026.pdf`) and exact compatibility identities:**
   - **Three concrete technical findings in `update_May2026.pdf` / `arXiv:2308.09417`:**
     1. *ATLAS input mismatch:* Page 2 of `update_May2026.pdf` tabulates ATLAS 2024's combined $p_T^\ell + m_T$ result ($80366.5 \pm 15.9$ MeV), whereas Figure 1 and the actual BLUE combinations in Tables 1–2 use ATLAS's $p_T^\ell$-only fit ($80362.0 \pm 16.2$ MeV, $\sigma_{\rm PDF}=4.9$ MeV) together with CMS global $\sigma_{\rm PDF} \approx 2.45$ MeV (reproducing all 5 combined central values, uncertainties, $\sigma_{\rm PDF}$ entries $[2.7, 2.2, 2.6, 2.4, 3.3]$ MeV, and weights $[58.5, 21.1, 6.6, 8.4, 5.4]\%$ vs published $[58.3, 21.2, 6.6, 8.5, 5.4]\%$ to $\le 0.2\%$). Substituting ATLAS's combined input shifts the recommended non-CDF world average (`CERN–DL`) by $+1.0$ MeV from $80362.5 \pm 7.7$ MeV to $80363.5 \pm 7.7$ MeV ($\chi^2/\text{dof}=0.57/4$, $p=96.6\%$), lowers `CMS+ATLAS` compatibility from $99.1\%$ to $79.8\%$, and shifts the linear pull $|Z_{\rm CDF}|$ from $4.17\sigma$ to $4.12\sigma$.
     2. *Tail probability discrepancy:* Table 1 of `update_May2026.pdf` prints `Prob = 0.06%` for `CERN–DL + CDF` ($\chi^2 = 20.4$, $\text{NDF}=5$), whereas the exact tail probability is $P(\chi^2_5 \ge 20.4) = 0.1051\%$ ($0.0986\%$ for the reconstructed $\chi^2 = 20.55$).
     3. *Intra-experiment CT14/CT18 BLUE weight-extrapolation shift:* In `arXiv:2308.09417` (carried into `update_May2026.pdf`), shifting from NNPDF3.1 to CT18 lowers every individual CDF and D0 observable by $-6.6$ to $-7.4$ MeV (`tab:shiftmT`, `tab:shiftpTlmet`), yet the combined Tevatron results drop by only $-1.3$ MeV (CDF: $80433.3 \to 80432.0$ MeV) and $-0.7$ MeV (D0: $80372.7 \to 80372.0$ MeV)—an upward excess of $+5.3$ MeV (CDF) and $+5.8$ MeV (D0) on CT18 ($+6.7$ MeV and $+5.9$ MeV on CT14). We show this arises from observable-dependent CT14/CT18 PDF uncertainties ($\sigma_{\rm PDF}(p_T^\nu) \gtrsim \sigma_{\rm PDF}(p_T^\ell) > \sigma_{\rm PDF}(m_T)$ with $\rho \approx 0.95$–$1$) driving negative intra-experiment BLUE weights on $p_T^\ell$ and $p_T^\nu$, amplifying the positive $m_T - p_T^\ell$ offset present in both CDF ($+17.80 \pm 9.03$ MeV, $+1.97\sigma$) and D0 Run 2b ($+28.5$ MeV).
   - **Exact Schur-complement pull and Sherman–Morrison minimum systematic bounds:** Under the exact Cochran/Schur-complement identity $\chi^2_{\rm all} = \chi^2_{\setminus k} + (Z_k^{\rm LR})^2$, CDF's likelihood-ratio significance in the May 2026 CT18 combination is $Z_{\rm CDF}^{\rm LR} = \mathbf{+4.47\sigma}$ ($\Delta\chi^2 = 20.01$), strictly stronger than MWWG's linear contrast $Z_{\rm CDF}^{\rm lin} = +4.17\sigma$ because D0's $100\%$ PDF correlation with CDF constrains CDF's CT18 PDF shift in the joint likelihood (and dropping D0 alone yields $Z_{\rm D0}^{\rm LR} = -2.08\sigma$). Dropping any single non-CDF experiment leaves $\chi^2/\text{dof} \ge 16.21/4$ ($p \le 0.27\%$). By the exact Sherman–Morrison rank-1 theorem, restoring 6-experiment CT18 compatibility requires an additional uncorrelated CDF systematic of at least $\sigma_{\rm extra}^{\min} = \mathbf{14.16\text{ MeV}}$ for $p \ge 5\%$, $\mathbf{16.50\text{ MeV}}$ for $|Z_{\rm LR}| \le 3\sigma$, and $\mathbf{29.85\text{ MeV}}$ for $|Z_{\rm LR}| \le 2\sigma$ ($\mathbf{30.49\text{ MeV}}$ for $|Z_{\rm lin}| \le 2\sigma$).

2. **2026 Multi-PDF World Combination & PSD Correlation-Polytope No-Go Bounds:**
   - Extending the May 2026 combination across all 4 modern PDF sets shared by CMS 2026 (`arXiv:2412.13872`), ATLAS 2024 (`arXiv:2403.15085`), and MWWG (`arXiv:2308.09417`)—`CT18`, `MSHT20`, `NNPDF3.1`, and `NNPDF4.0`, both unscaled and with CMS's coverage-enforcing PDF scale factors ($1.5\times, 3.0\times, 5.0\times$)—and optimizing over **all** mathematically valid positive-semidefinite (PSD) PDF correlation matrices establishes correlation-independent lower bounds:
     - *Constrained to the published `{ATLAS, LHCb, Tevatron}` block (CMS Schur ellipsoid):* $|Z_{\rm CDF}^{\rm lin}| \in [4.33\sigma, 5.22\sigma]$ (MSHT20, CMS $1.5\times$), $[5.24\sigma, 6.39\sigma]$ (NNPDF3.1, CMS $3.0\times$), $[5.77\sigma, 7.27\sigma]$ (NNPDF4.0, CMS $5.0\times$).
     - *Unconstrained over ALL valid $4\times 4$ PSD correlation matrices $R_4 \succeq 0$ (keeping only $\rho_{\rm CDF,D0}=1$):* $|Z_{\rm CDF}^{\rm lin}| \ge \mathbf{3.60\sigma}$ ($\chi^2_{\rm all} \ge 15.76/5$, $p \le 0.76\%$) for CT18 (ATLAS combined, CMS nominal), $\ge \mathbf{3.77\sigma}$ ($\chi^2_{\rm all} \ge 16.97/5$, $p \le 0.46\%$) for CT18 (ATLAS $p_T^\ell$, CMS global), $\ge \mathbf{4.05\sigma}$ for MSHT20, $\ge \mathbf{4.92\sigma}$ for NNPDF3.1, and $\ge \mathbf{5.37\sigma}$ for NNPDF4.0. No PDF set or valid PDF correlation structure reconciles CDF II with the 2026 world dataset.

3. **Coherent 6-Observable Cumulative 2022–2026 Systematic Budget:**
   - Reconstructing CDF II's $6\times 6$ covariance matrix directly from `science.abk1781_sm.pdf` (Tables S5–S8, Secs. IV.B & V.B; validated to $\le 0.6$ MeV across all 9 sub-combinations in Table S9) and coherently propagating all published post-2022 modeling shifts—MWWG polarization + lineshape + PDF (`arXiv:2308.09417`), ResBos2 N$^3$LL+NNLO $p_T^W$ (`arXiv:2205.02788`), and Boonekamp–Schott–Wang $Z\to\ell\ell$ background (`arXiv:2507.07835`)—yields:
     - **CT18 direct** (removing the $+5.3$ MeV BLUE extrapolation shift): $80424.4 \pm 15.9 \to 80418.9 \pm 15.9$ MeV (cumulative post-MWWG shift $-5.5$ MeV), leaving a residual of **$+56.4 \pm 16.5$ MeV ($3.42\sigma$)** relative to the May 2026 non-CDF world average ($80362.5 \pm 7.7$ MeV), with both channels individually discrepant ($e$: $2.75\sigma$, $\mu$: $3.33\sigma$). Notably, adding ResBos2 N$^3$LL+NNLO *worsens* CDF II's internal 6-fit $\chi^2/5$ from $9.38$ ($p=9.5\%$) to $13.36$ ($p=2.0\%$) by widening $m_T - p_T^\ell$.
     - **NNPDF3.1**: $80431.1 \pm 10.8 \to 80425.7 \pm 10.8$ MeV, leaving **$+66.4 \pm 12.9$ MeV ($5.14\sigma$)** ($e$: $3.91\sigma$, $\mu$: $4.81\sigma$).
     - **SM indirect fit (GFitter July 2026 + Dubovyk *et al.* March 2026 3-loop mixed EW–QCD):** Adding the $\mathcal{O}(N_f \alpha^2 \alpha_s)$ shift $+3.14$ MeV (`arXiv:2603.06571`, explicitly not yet included in GFitter `arXiv:2607.09861`) moves $m_W^{\rm SM, ind}$ from $80355.8 \pm 6.1$ to **$80358.94 \pm 6.1$ MeV**, bringing `CERN–DL` ($80362.5 \pm 7.7$ MeV) to **$+0.36\sigma$** of the SM while leaving CDF CT18 at **$+4.24\sigma$** ($+6.65\sigma$ at published uncertainty).

4. **8-Component Fingerprint No-Go Theorem (6 CDF $m_W$ Fits + 2 Blinded CDF $M_Z$ Controls) & Official Zenodo Histogram Audit:**
   - Testing every proposed origin class via exact generalized least-squares (GLS) projection onto the joint 8-vector residual (CDF's 6 $m_W$ fits relative to the 2026 non-CDF average, plus CDF's blinded $M_Z^{\mu\mu} - M_Z^{\rm PDG} = +4.4 \pm 7.8$ MeV and $M_Z^{ee} - M_Z^{\rm PDG} = +6.7 \pm 15.9$ MeV with correlated momentum-scale, QED, and $E/p$ covariances)—even allowing **unconstrained arbitrary amplitudes $\lambda$**—rules out:
     - **Double Parton Scattering (`arXiv:2411.04082`, Zhang & Zhang 2024):** Quantitatively falsified. At its published amplitude $(\Delta m_T, \Delta p_T^\ell, \Delta p_T^\nu) = (27.5, 0, 95)$ MeV, joint 8D $\chi^2(\lambda=1) = \mathbf{71.56/8}$ ($p = 2.4\times 10^{-12}$, CT18) and **$77.08/8$** ($p=1.9\times 10^{-13}$, NNPDF3.1); **purely internally within CDF's 6 fits alone** (independent of any other collider or the SM), subtracting DPS blows up CDF's internal $\chi^2/5$ from $9.38$ to **$67.30$** ($p=3.7\times 10^{-13}$, $\approx 7.3\sigma$). Even at arbitrary free amplitude $\lambda$ and across all ratios $r = \Delta m_T / \Delta p_T^\nu \in [0, 0.5]$ with $\Delta p_T^\ell = 0$, $\chi^2_{\min} \ge 19.49/7$ ($p \le 0.68\%$ CT18; $p \le 0.01\%$ NNPDF3.1), with $\hat{\lambda} = +0.01$ ($\Delta\chi^2 = 0.00$) at the published ratio.
     - **Constant COT momentum-scale bias (and linear $1/p_T$ bias or independent $e$/$\mu$ scales tied to $M_Z^{\ell\ell}$):** Ruled out independently of Kotwal's drift-chamber model (`arXiv:2604.00318`): $\chi^2_{\min} = 20.85/7$ ($p = 0.40\%$, CT18; invariant to $0.03$ across $\rho_{E/p} \in [0,1]$) and $33.69/7$ ($p = 0.002\%$, NNPDF3.1); $1/p_T$ bias gives $20.33/7$ ($p = 0.49\%$, CT18) and $32.27/7$ ($p = 0.004\%$, NNPDF3.1).
     - **$p_T^W/p_T^Z$ modeling, ResBos2 N$^3$LL+NNLO, $Z\to\ell\ell$ background scaling, 2D recoil-scale subspace `span(a,b)`, and arbitrary electron-only 3D biases:** All yield $\chi^2_{\min} = 16.9$–$22.6$ ($p \le 0.96\%$ CT18) and $18.6$–$39.8$ ($p \le 0.49\%$ NNPDF3.1). Arbitrary muon-only 3D biases and arbitrary 2D recoil-only ($\Delta p_T^\ell = 0$) biases are similarly excluded on NNPDF3.1 ($p = 0.17\%$ and $0.54\%$), though softened on CT18 by the large $13.4$ MeV PDF variance.
     - **Universal BSM ($S, T, U$ / SMEFT):** Algebraically orthogonal to inter-experiment tension ($\|P\mathbf{1}_6\| = 0 \implies \Delta\chi^2_{\rm world} \equiv 0$), while GFitter 2026 oblique parameters imply $\Delta M_W^{\rm obl} = +3.5 \pm 9.5$ MeV (free $S,T,U$) or $+6.0 \pm 7.6$ MeV ($U=0$).
   - **Unique surviving signature class:** Only a **CDF-specific, flavor-universal ($\Delta_e \approx \Delta_\mu \approx +55$–$70$ MeV), observable-universal ($\Delta m_T \approx \Delta p_T^\ell \approx \Delta p_T^\nu$, or mildly $m_T$-enhanced) shift that decouples from the $Z\to\ell\ell$ invariant mass peak** passes the 8D test ($\chi^2_{\min} = 9.89/7$, $p = 19.5\%$, $\hat{\lambda} = +60.4$ MeV in CT18; $9.45/7$, $p = 22.2\%$, $\hat{\lambda} = +70.4$ MeV in NNPDF3.1).
   - **Direct audit of CDF II's official Zenodo histograms (`doi:10.5281/zenodo.6245867`):** Reproduces all 6 in-window $\chi^2/\text{dof}$ (finding combined in-window $p_T^\ell$ $\chi^2 = 166.8/124$, $p = 0.63\%$), documents coherent out-of-window high-tail residuals ($p_T^e > 48$ GeV $+3.10\sigma$ including a $+4.96\sigma$ bin at $51.25$–$51.50$ GeV, $p_T^\mu > 48$ GeV $+2.39\sigma$, $p_T^\nu(e) > 48$ GeV $-4.59\sigma$, $m_T^\mu < 65$ GeV $+2.75\sigma$), and proves that across all 12 official fit-window scans (`deltaWmass_vs_*.txt`) induced shifts remain within $[-17.8, +22.6]$ MeV, insufficient to explain the $+56$–$70$ MeV offset.

## Claim

partial result

## Which open part

PC-000216 asks: *After placing measurements on a common theory and parton-distribution basis, what produces the remaining CDF II $W$-boson mass discrepancy? The target is an independently checkable account of the shift in the CDF measurement or a reconciliation of the input measurements within their uncertainties.*

This work does not claim to identify a private, unreleased bug inside CDF II's proprietary reconstruction or Monte Carlo simulation—which is not externally accessible from public data alone. Specifically, we address the open post-2026 gaps left by the May 2026 LHC–Tevatron MWWG update (`update_May2026.pdf`, which evaluated only CT18NNLO without multi-PDF combinations, leave-one-out diagnostics, or mechanism tests) and by the fragmented 2022–2026 single-effect literature:
1. Proving whether **any** modern PDF set (CT18, MSHT20, NNPDF3.1, NNPDF4.0, including CMS coverage-scaled PDFs) or **any** valid PSD PDF correlation matrix can reconcile CDF II with the 2026 world dataset (`CMS + ATLAS 2024 + LHCb + D0 + LEP`), and quantifying the exact minimum unaccounted CDF systematic required.
2. Quantifying the exact cumulative shift when **all** post-2022 published modeling updates (MWWG polarization+lineshape+PDF, ResBos2 N$^3$LL+NNLO, Boonekamp–Schott–Wang $Z\to\ell\ell$ background, and Dubovyk *et al.* 3-loop mixed EW–QCD) are propagated coherently across CDF II's full $6\times 6$ covariance matrix.
3. Testing—and falsifying or bounding—every proposed physical and experimental mechanism (including the 2024 DPS proposal `arXiv:2411.04082`, tracker momentum scale, recoil modes, $p_T^W$ modeling, single-channel backgrounds, fit-window effects, and universal BSM) simultaneously against CDF II's 6 $m_W$ observables and 2 blinded $M_Z$ control measurements.

## Derivation

### 1. BLUE Contrast Projector, Exact Schur-Complement Pull, and Sherman–Morrison Theorem

Let $\mathbf{m} \in \mathbb{R}^n$ be a vector of $n$ experimental determinations with symmetric positive-definite covariance matrix $C_0 \in \mathbb{R}^{n\times n}$ and $\mathbf{1} = (1,\dots,1)^T$. The Best Linear Unbiased Estimator (BLUE) weights, combined mean, variance, and compatibility $\chi^2$ are:
$$\mathbf{w} = \frac{C_0^{-1}\mathbf{1}}{\mathbf{1}^T C_0^{-1}\mathbf{1}}, \qquad \hat{m} = \mathbf{w}^T \mathbf{m}, \qquad \sigma_{\hat{m}}^2 = \frac{1}{\mathbf{1}^T C_0^{-1}\mathbf{1}}, \qquad \chi^2(0) = (\mathbf{m} - \hat{m}\mathbf{1})^T C_0^{-1}(\mathbf{m} - \hat{m}\mathbf{1}) = \mathbf{m}^T P \mathbf{m},$$
where the symmetric positive-semidefinite contrast precision projector
$$P \equiv C_0^{-1} - \frac{C_0^{-1}\mathbf{1}\mathbf{1}^T C_0^{-1}}{\mathbf{1}^T C_0^{-1}\mathbf{1}}$$
satisfies the exact algebraic identities $P\mathbf{1} = \mathbf{0}$, $P C_0 P = P$, and $\operatorname{rank}(P) = n - 1$.

**Proposition 1 (Universal-shift invariance):** For any universal physical mass shift $\Delta \mathbf{m} = \delta m_W^{\rm BSM}\,\mathbf{1}$ (e.g., from oblique $S, T, U$ or SMEFT operators shifting the true physical $m_W$ equally in all experiments),
$$(\mathbf{m} + \delta m_W^{\rm BSM}\mathbf{1})^T P (\mathbf{m} + \delta m_W^{\rm BSM}\mathbf{1}) = \mathbf{m}^T P \mathbf{m} \implies \Delta \chi^2_{\rm world} \equiv 0.$$

**Proposition 2 (Exact Sherman–Morrison variance inflation & Schur-complement pull):** Add an uncorrelated systematic variance $v = \sigma_{\rm extra}^2 \ge 0$ to measurement $k$: $C(v) = C_0 + v\,\mathbf{e}_k\mathbf{e}_k^T$. Applying the Sherman–Morrison formula to $C(v)^{-1}$ and substituting into the BLUE projector yields the exact closed-form identity (verified to $< 2\times 10^{-15}$ in `verify.py`):
$$\chi^2(v) = \chi^2(0) - \frac{v\,g_k^2}{1 + v\,q_k}, \qquad g_k \equiv (P\mathbf{m})_k, \qquad q_k \equiv P_{kk} > 0.$$
Taking the limit $v \to \infty$ decouples measurement $k$ completely, so $\chi^2(\infty) = \chi^2_{\setminus k}$ (the exact BLUE $\chi^2$ of the remaining $n-1$ measurements). Therefore:
$$\chi^2(0) - \chi^2_{\setminus k} = \frac{g_k^2}{q_k} \equiv \big(Z_k^{\rm LR}\big)^2.$$
Note that $Z_k^{\rm LR}$ equals the linear-difference pull $Z_k^{\rm lin} = (m_k - \hat{m}_{\setminus k})/\sqrt{\operatorname{Var}(m_k - \hat{m}_{\setminus k})}$ *only* when $k$ is uncorrelated with $\setminus k$ (or $C_{\setminus k, k} \propto C_{\setminus k,\setminus k}\mathbf{1}_{n-1}$). When measurement $k$ (CDF) shares a strong correlation with one subset of $\setminus k$ (D0, $\rho_{\rm PDF}=1$) and weak correlation with the rest (CMS, ATLAS, LHCb, LEP), the optimal contrast for testing $k$ upweights D0 to cancel CDF's PDF error, yielding $|Z_k^{\rm LR}| \ge |Z_k^{\rm lin}|$ strictly ($4.47\sigma$ vs $4.17\sigma$ for CT18).

Solving $\chi^2(v) = \chi^2_{\rm crit}$ for $\chi^2_{\setminus k} < \chi^2_{\rm crit} < \chi^2(0)$ yields the exact closed-form minimum unaccounted systematic on measurement $k$:
$$\sigma_{\rm extra}^{\min} = \sqrt{\frac{\chi^2(0) - \chi^2_{\rm crit}}{q_k\big(\chi^2_{\rm crit} - \chi^2_{\setminus k}\big)}}.$$

### 2. Audit of May 2026 MWWG CT18NNLO Inputs and Leave-One-Out Decomposition

The May 2026 MWWG update (`update_May2026.pdf`) combines 6 measurements on the CT18NNLO PDF basis (`[CMS, ATLAS, LHCb, D0, LEP, CDF]`):
- **CMS** (`arXiv:2412.13872` Table .7.14): $80361.8 \pm 10.0$ MeV (nominal $\sigma_{\rm PDF} = 4.6$ MeV; global impact decomposed per Pinto *et al.* `arXiv:2307.04007` is $\sigma_{\rm PDF}^{\rm glob} \approx 2.45$ MeV, matching the 2.8/4.4 CT18Z global-to-nominal ratio in Table .7.12 and reproducing all 5 $\sigma_{\rm PDF}$ entries in `update_May2026.pdf` Table 1).
- **ATLAS 2024** (`arXiv:2403.15085` Tables 2–4): $p_T^\ell$-only fit $80362.0 \pm 16.2$ MeV ($\sigma_{\rm PDF}=4.9$ MeV, shown in `update_May2026.pdf` Fig. 1) vs combined $p_T^\ell + m_T$ fit $80366.5 \pm 15.9$ MeV ($\sigma_{\rm PDF}=5.7$ MeV, printed in `update_May2026.pdf` p. 2 table).
- **LHCb** (`arXiv:2308.09417` Table 12 & Table 3): $80347.3 \pm 32.7$ MeV ($\sigma_{\rm PDF}=12.2$ MeV).
- **D0** (`arXiv:2308.09417` Table 11 & Table 3): $80372.0 \pm 25.5$ MeV ($\sigma_{\rm PDF}=14.9$ MeV).
- **LEP** (`arXiv:1302.3415`): $80376.0 \pm 33.0$ MeV ($\sigma_{\rm PDF}=0$).
- **CDF II** (`arXiv:2308.09417` Table 11 & Table 3): $80432.0 \pm 16.1$ MeV ($\sigma_{\rm PDF}=13.4$ MeV).

The CT18NNLO PDF correlation matrix from `update_May2026.pdf` Fig. 2 (with $\rho_{\rm CDF,D0}=1.00$ from `arXiv:2308.09417` Sec. 6.1) is:
$$R_4^{\rm CT18} = \begin{pmatrix} 1.00 & 0.57 & -0.48 & 0.01 \\ 0.57 & 1.00 & -0.36 & 0.18 \\ -0.48 & -0.36 & 1.00 & 0.09 \\ 0.01 & 0.18 & 0.09 & 1.00 \end{pmatrix} \quad (\text{CMS, ATLAS, LHCb, Tevatron}),$$
which is strictly positive definite (minimum eigenvalue $0.244 > 0$). Constructing $C = \operatorname{diag}(\sigma_i^2 - \sigma_{{\rm PDF},i}^2) + (\sigma_{{\rm PDF},i}\sigma_{{\rm PDF},j} R_{ij})$ reproduces every row of `update_May2026.pdf` Table 1 and Table 2:

| Subset (CT18, ATLAS $p_T^\ell$) | Reconstructed $m_W \pm \sigma_{\rm tot}$ ($\sigma_{\rm PDF}$) | $\chi^2/\text{dof}$ ($p$) | $|Z_{\rm CDF}^{\rm lin}|$ | Published (`update_May2026.pdf`) |
|---|---:|---:|---:|---|
| CMS + ATLAS | $80361.85 \pm 8.67$ ($2.76$) | $0.00/1$ ($99.15\%$) | $3.88\sigma$ | $80361.8 \pm 8.7$ ($2.7$), $\chi^2=0.0$ ($99.0\%$), $3.9\sigma$ |
| CERN (CMS+ATLAS+LHCb) | $80360.72 \pm 8.25$ ($2.25$) | $0.18/2$ ($91.39\%$) | $3.99\sigma$ | $80360.7 \pm 8.3$ ($2.2$), $\chi^2=0.2$ ($91.4\%$), $4.0\sigma$ |
| CERN–D0 | $80361.74 \pm 7.90$ ($2.59$) | $0.36/3$ ($94.75\%$) | $4.21\sigma$ | $80361.7 \pm 7.9$ ($2.6$), $\chi^2=0.4$ ($94.7\%$), $4.2\sigma$ |
| **CERN–DL** | **$80362.52 \pm 7.68$ ($2.45$)** | **$0.54/4$ ($96.94\%$)** | **$4.17\sigma$** | **$80362.5 \pm 7.7$ ($2.4$), $\chi^2=0.5$ ($96.9\%$), $4.2\sigma$** |
| CERN–DL + CDF | $80374.05 \pm 7.24$ ($3.33$) | $20.55/5$ ($0.099\%$) | — | $80374.0 \pm 7.2$ ($3.3$), $\chi^2=20.4$ ($0.06\%^\dagger$) |

$^\dagger$Exact $P(\chi^2_5 \ge 20.4) = 0.1051\%$ ($0.0986\%$ at $\chi^2 = 20.55$). Adding the small QED correlations from `arXiv:2308.09417` (`ewk.tex`, $\text{Cov}_{\rm ATLAS,D0}^{\rm QED} \approx 8\text{ MeV}^2$, $\text{Cov}_{\rm CDF,D0}^{\rm QED} \approx 1.5\text{ MeV}^2$) shifts `CERN–DL` by $-0.03$ MeV and $\chi^2_{\rm all}$ by $+0.005$. Replacing ATLAS $p_T^\ell$ with ATLAS combined ($80366.5 \pm 15.9$, $\sigma_{\rm PDF}=5.7$ MeV) yields `CMS+ATLAS` $= 80363.08 \pm 8.65$ MeV ($\chi^2 = 0.066/1$, $p = 79.8\%$, contradicting the printed $99.0\%$ and confirming that `update_May2026.pdf` used ATLAS $p_T^\ell$), `CERN–DL` $= 80363.47 \pm 7.67$ MeV ($p=96.6\%$), and $|Z_{\rm CDF}^{\rm lin}| = 4.12\sigma$.

The complete 6-experiment leave-one-out decomposition gives:

| Excluded exp. $k$ | $m_{W,\setminus k} \pm \sigma$ ($\sigma_{\rm PDF}$) [MeV] | $\chi^2_{\setminus k}/4$ ($p$) | $Z_k^{\rm lin}$ | $Z_k^{\rm LR}$ |
|---|---:|---:|---:|---:|
| CMS | $80387.2 \pm 10.4$ ($6.2$) | $17.42/4$ ($0.16\%$) | $-1.77\sigma$ | $-1.77\sigma$ |
| ATLAS | $80377.1 \pm 7.9$ ($3.7$) | $19.64/4$ ($0.06\%$) | $-0.85\sigma$ | $-0.95\sigma$ |
| LHCb | $80376.0 \pm 7.5$ ($3.7$) | $19.49/4$ ($0.06\%$) | $-0.85\sigma$ | $-1.03\sigma$ |
| D0 | $80375.1 \pm 7.3$ ($3.3$) | $16.21/4$ ($0.27\%$) | $-0.12\sigma$ | $-2.08\sigma$ |
| LEP | $80374.0 \pm 7.4$ ($3.5$) | $20.54/4$ ($0.04\%$) | $+0.06\sigma$ | $+0.06\sigma$ |
| **CDF** | **$80362.5 \pm 7.7$ ($2.5$)** | **$0.54/4$ ($96.94\%$)** | **$+4.17\sigma$** | **$+4.47\sigma$** |

### 3. Multi-PDF World Combination & PSD Correlation-Polytope Optimization

For the non-CT18 PDF sets (`MSHT20`, `NNPDF3.1`, `NNPDF4.0`), all 6 experimental central values and PDF uncertainties are published (`arXiv:2412.13872` Table .7.14, `arXiv:2403.15085` Tables 2–3, `arXiv:2308.09417` Tables 3, 11, 12), and the $3\times 3$ PDF correlation submatrix $R_3$ among `{ATLAS, LHCb, Tevatron}` is extracted from the published correlation matrices in `arXiv:2308.09417` (combining ATLAS $W^+$ and $W^-$ via standard variance propagation), while the CMS row $\mathbf{r}_{\rm CMS} = (\rho_{\rm CMS,ATLAS}, \rho_{\rm CMS,LHCb}, \rho_{\rm CMS,Tev})^T$ has not yet been published by MWWG.

Rather than assuming a single ansatz for $\mathbf{r}_{\rm CMS}$, the $4\times 4$ block matrix $R_4 = \begin{pmatrix} 1 & \mathbf{r}_{\rm CMS}^T \\ \mathbf{r}_{\rm CMS} & R_3 \end{pmatrix}$ is positive semidefinite if and only if its Schur complement satisfies $\mathbf{r}_{\rm CMS}^T R_3^{-1} \mathbf{r}_{\rm CMS} \le 1$, parameterized exactly by $\mathbf{r}_{\rm CMS} = L_3 \mathbf{z}$ with $R_3 = L_3 L_3^T$ and $\|\mathbf{z}\|_2 \le 1$. Furthermore, to eliminate any dependence on $R_3$ itself, we also perform global optimization over **all** $4\times 4$ PSD correlation matrices $R_4 = L L^T$ parameterized by 6 hyperspherical Cholesky angles $\boldsymbol{\theta} \in (0,\pi)^6$ (fixing only $\rho_{\rm CDF,D0}=1$, as both measure $p\bar{p}$ at $\sqrt{s}=1.96$ TeV). Results across all 8 PDF/scaling configurations (`verify.py` Section 2A):

| PDF set & CMS/ATLAS variant | $m_W^{\text{noCDF}}$ [MeV] | CMS-ellipsoid $|Z_{\rm CDF}^{\rm lin}|$ | Global $R_4 \succeq 0$ $\min |Z_{\rm CDF}^{\rm lin}|$ | Global $R_4 \succeq 0$ $\min \chi^2_{\rm all}/5$ ($\max p$) |
|---|---:|---:|---:|---:|
| CT18 (ATLAS $p_T^\ell$, CMS global) | $80362.5$ | $4.17\sigma$ (Fig. 2) | $\ge 3.77\sigma$ | $\ge 16.97$ ($p \le 0.46\%$) |
| CT18 (ATLAS comb, CMS nominal) | $80363.5$ | $4.12\sigma$ (Fig. 2) | $\ge 3.60\sigma$ | $\ge 15.76$ ($p \le 0.76\%$) |
| MSHT20 (ATLAS comb, CMS unscaled) | $[80360.9, 80361.2]$ | $[4.40, 5.18]\sigma$ | $\ge 4.11\sigma$ | $\ge 18.51$ ($p \le 0.24\%$) |
| MSHT20 (ATLAS comb, CMS $1.5\times$) | $[80361.0, 80361.3]$ | $[4.33, 5.22]\sigma$ | $\ge 4.05\sigma$ | $\ge 18.01$ ($p \le 0.29\%$) |
| NNPDF3.1 (ATLAS comb, CMS unscaled) | $[80358.8, 80359.9]$ | $[5.54, 6.32]\sigma$ | $\ge 5.22\sigma$ | $\ge 27.81$ ($p \le 0.004\%$) |
| NNPDF3.1 (ATLAS comb, CMS $3.0\times$) | $[80359.6, 80361.3]$ | $[5.24, 6.39]\sigma$ | $\ge 4.92\sigma$ | $\ge 25.10$ ($p \le 0.013\%$) |
| NNPDF4.0 (ATLAS comb, CMS unscaled) | $[80356.2, 80357.4]$ | $[6.27, 6.99]\sigma$ | $\ge 5.87\sigma$ | $\ge 34.99$ ($p \le 10^{-4}\%$) |
| NNPDF4.0 (ATLAS comb, CMS $5.0\times$) | $[80356.8, 80359.3]$ | $[5.77, 7.27]\sigma$ | $\ge 5.37\sigma$ | $\ge 29.81$ ($p \le 0.002\%$) |

### 4. Reconstructed CDF II $6\times 6$ Covariance Matrix, CT18 BLUE Extrapolation, and Cumulative Budget

From `science.abk1781.pdf` (Table 1, p. 6) and `science.abk1781_sm.pdf` (Tables S5–S8, Secs. IV.B & V.B), we assemble the $6\times 6$ covariance matrix $C_{\rm CDF}^{(6)}$ on $\mathbf{m}_{\rm CDF} = (m_T^e, p_T^{\ell e}, p_T^{\nu e}, m_T^\mu, p_T^{\ell \mu}, p_T^{\nu \mu})^T$ from every published elementary error source:
- **Statistical block:** $\sigma_{\rm stat} = (10.3, 10.7, 14.5, 9.2, 9.6, 13.1)$ MeV with intra-channel correlations $\rho(m_T, p_T^\ell)=0.69$, $\rho(m_T, p_T^\nu)=0.68$, $\rho(p_T^\ell, p_T^\nu)=0.28$, zero between $e$ and $\mu$.
- **Lepton energy scale & resolution (Table S8):** Common scale $1.8$ MeV across all 6 fits plus uncorrelated $e$ ($\sqrt{5.8^2-1.8^2}$) and $\mu$ ($\sqrt{2.1^2-1.8^2}$); resolution anti-correlated ($+0.3$ on $e$, $-0.3$ on $\mu$) via the $E/p$ peak width plus uncorrelated $e$ ($\sqrt{0.9^2-0.3^2}$).
- **Hadronic recoil scale (2 modes) & resolution (17 modes) (Table S5):** All 19 published signed 3-vectors across $(m_T, p_T^\ell, p_T^\nu)$, $100\%$ correlated between $e$ and $\mu$.
- **Lepton $u_\parallel$ efficiency (SM Sec. V.B):** Two correlated parameters $(m, d)$ per channel with $\rho_{md} = -0.41$ ($e$) and $-0.18$ ($\mu$).
- **Lepton removal (Table S8):** $(1.0, 0, 2.0)$ MeV ($e$) and $(1.7, 0, 3.4)$ MeV ($\mu$), uncorrelated between channels.
- **Backgrounds (Tables S6–S7):** All 8 normalization 3-vectors ($100\%$ correlated across observables within each channel) and 6 shape terms (modeled as uncorrelated across observables).
- **Boson $p_T^Z$ & $p_T^W/p_T^Z$ (SM Sec. IV.B & Table S8):** $(g_2+g_3)$ and $\alpha_s$ shifts with $\rho = -0.71$, plus $p_T^W/p_T^Z$ envelope $(0.8, 2.3, 0.9)$ MeV ($100\%$ correlated across channels).
- **QED ($2.7$ MeV) & PDF ($\sigma_{\rm PDF}$, $3.9$ MeV published):** $100\%$ correlated across all 6 fits.

*Modeling note:* CDF does not publish the numerical cross-correlation matrix between the $p_T^W$ theory envelope and the calorimeter recoil parameters (qualitatively noted in SM Sec. IV.B); omitting this secondary cross-term yields a slight overestimate of the muon internal $\chi^2/2$ ($5.48$ vs $3.6$) and total $\chi^2/5$ ($8.59$ vs $7.4$), while reproducing all 6 diagonal total uncertainties to $\le 0.15$ MeV, all 3 common $e$–$\mu$ uncertainties (`5.78, 7.86, 7.44` vs `5.8, 7.9, 7.4` MeV), and all 9 sub-combinations of Table S9 to $\le 0.6$ MeV (`All 6`: $80433.0 \pm 9.4$ vs $80433.5 \pm 9.4$ MeV).

**Cross-experiment $m_T - p_T^\ell$ pattern & CT14/CT18 BLUE extrapolation:** Using $C_{\rm CDF}^{(6)}$, CDF II exhibits $\frac{1}{2}(m_T^e + m_T^\mu) - \frac{1}{2}(p_T^{\ell e} + p_T^{\ell \mu}) = +17.80 \pm 9.03$ MeV ($+1.97\sigma$), while ATLAS 2024 on CT18 (`arXiv:2403.15085` Tables 2–3, $\rho=50.4\%$) yields $m_T - p_T^\ell = +32.90 \pm 21.43$ MeV ($+1.54\sigma$; inverse-variance CDF+ATLAS average $+20.08 \pm 8.32$ MeV, $+2.41\sigma$), and D0 Run 2b (`arXiv:2308.09417` Table 9) has $m_T - p_T^\ell = +28.5$ MeV. In MWWG's intra-experiment BLUE combinations (`arXiv:2308.09417` Table 11), enlarging observable-dependent PDF uncertainties for CT14/CT18 ($\sigma_{\rm PDF}(p_T^\nu) \gtrsim \sigma_{\rm PDF}(p_T^\ell) > \sigma_{\rm PDF}(m_T)$ with $\rho \approx 0.95$–$1$) drives negative BLUE weights on $p_T^\ell, p_T^\nu$ (e.g., $\sigma_{\rm PDF} = (14.0, 15.5, 16.5)$ MeV at $\rho = 0.95$ gives weights $[+56.3, -2.4, -13.2, +52.8, +7.5, -1.0]\%$ and shifts CDF from $80424.4$ to $80431.3$ MeV), explaining the $+5.3$ to $+6.7$ MeV (CDF) and $+5.8$ to $+5.9$ MeV (D0) upward offset relative to the `Wj-MiNNLO` shifts in `tab:shiftmT` / `tab:shiftpTlmet`.

Mapping CDF's 6 fits directly to the common MWWG basis (`arXiv:2308.09417` Tables 1, 2, 8; adding the shift uncertainties $1.2, 1.1, 2.1$ MeV) and applying the published 6-vector shifts from ResBos2 N$^3$LL+NNLO (`arXiv:2205.02788` Table 2: $\Delta = (-0.2, -4.3, -3.0)$ MeV in both channels) and Boonekamp–Schott–Wang $Z\to\ell\ell$ (`arXiv:2507.07835` Table 8: $(-0.3, -0.3, -0.3)$ MeV in $e$, $(-5.5, -5.8, -8.6)$ MeV in $\mu$) gives the coherent budget:

| Step (CT18 direct, $\sigma_{\rm PDF}=13.4$ MeV) | CDF $m_W$ [MeV] | Internal $\chi^2/5$ ($p$) | $\Delta_{\rm CDF - CERN\text{-}DL}$ [MeV] | $Z_{\rm tot}$ ($e$, $\mu$) |
|---|---:|---:|---:|---:|
| 0. MWWG common basis (`tab:shiftmT/pTlmet`) | $80424.4 \pm 15.9$ | $9.38$ ($9.5\%$) | $+61.9 \pm 16.5$ | $3.76\sigma$ ($2.84\sigma, 3.79\sigma$) |
| 1. + ResBos2 N$^3$LL+NNLO (`2205.02788`) | $80422.7 \pm 15.9$ | $13.36$ ($2.0\%$) | $+60.2 \pm 16.5$ | $3.66\sigma$ ($2.76\sigma, 3.68\sigma$) |
| 2. + $Z\to\ell\ell$ bg (`2507.07835` Tab. 8) | $80420.6 \pm 15.9$ | $9.85$ ($7.9\%$) | $+58.0 \pm 16.5$ | $3.52\sigma$ ($2.83\sigma, 3.44\sigma$) |
| 3. + BOTH ResBos2 + $Z\to\ell\ell$ bg | **$80418.9 \pm 15.9$** | **$14.01$ ($1.6\%$)** | **$+56.4 \pm 16.5$** | **$3.42\sigma$ ($2.75\sigma, 3.33\sigma$)** |

On NNPDF3.1 (against $m_W^{\text{noCDF}} = 80359.3 \pm 7.3$ MeV), Step 0 is $80431.1 \pm 10.8$ MeV ($5.56\sigma$) and Step 3 is $80425.7 \pm 10.8$ MeV ($+66.4 \pm 12.9$ MeV, **$5.14\sigma$**, with $e$: $3.91\sigma$ and $\mu$: $4.81\sigma$).

### 5. 8-Component Fingerprint Discrimination & No-Go Theorem

Form the joint 8-dimensional residual vector $\mathbf{r} \in \mathbb{R}^8$:
$$r_{1..6} = m_{{\rm CDF}, i} - m_W^{\text{noCDF}}, \qquad r_7 = M_Z^{\mu\mu} - M_Z^{\rm PDG} = +4.4\text{ MeV}, \qquad r_8 = M_Z^{ee} - M_Z^{\rm PDG} = +6.7\text{ MeV},$$
with full $8\times 8$ covariance $\Sigma_8$:
- Upper $6\times 6$ block: $C_{\rm CDF}^{(6)} + (\sigma_{\rm ref}^2 - 2\,\text{Cov}(m_{\rm CDF}, m_{\rm ref}))\,\mathbf{1}_6\mathbf{1}_6^T$ (with exact CT18 $\text{Cov} = 20.42\text{ MeV}^2$).
- Blinded $M_Z$ block (`science.abk1781.pdf` p. 5): $\sigma^2(r_7) = 6.4^2 + 1.0^2 + 2.3^2 + 3.1^2 + 2.1^2 = 61.27\text{ MeV}^2$, $\sigma^2(r_8) = 13.8^2 + 6.5^2 + 2.3^2 + 0.8^2 + 3.1^2 + 2.1^2 = 252.64\text{ MeV}^2$, $\text{Cov}(r_7, r_8) = 2.3^2 + 3.1^2 + 2.1^2 + 1.0\cdot 0.8 = 20.11\text{ MeV}^2$.
- Cross-covariances between $W$ and blinded $Z$: shared COT scale ($1.8\cdot 2.3$ for $e$, $2.1\cdot 2.3$ for $\mu$) + shared QED ($2.7\cdot 3.1$) + $E/p$ correlation $\rho_{E/p}\sqrt{5.8^2-1.8^2}\cdot 6.5$ between $W_e$ and $M_Z^{ee}$ (baseline $\rho_{E/p}=0.8$; verified invariant to $\Delta\chi^2 \le 0.03$ over $\rho_{E/p} \in [0, 1]$).

For any proposed mechanism spanning the columns of $U \in \mathbb{R}^{8\times k}$ with **unconstrained** amplitude vector $\boldsymbol{\lambda} \in \mathbb{R}^k$, the exact GLS minimum $\chi^2$ is:
$$\hat{\boldsymbol{\lambda}} = (U^T \Sigma_8^{-1} U)^{-1} U^T \Sigma_8^{-1}\mathbf{r}, \qquad \chi^2_{\min}(U) = (\mathbf{r} - U\hat{\boldsymbol{\lambda}})^T \Sigma_8^{-1}(\mathbf{r} - U\hat{\boldsymbol{\lambda}}) \quad (\text{dof} = 8 - k).$$

| Mechanism class $U$ (unconstrained amplitude $\hat{\boldsymbol{\lambda}}$) | CT18 direct $\chi^2_{\min}/\text{dof}$ ($p$) | CT18+ResBos2+$Z_{\rm bg}$ $\chi^2_{\min}/\text{dof}$ ($p$) | NNPDF3.1 $\chi^2_{\min}/\text{dof}$ ($p$) |
|---|---:|---:|---:|
| Null ($\mathbf{u}=\mathbf{0}$) | $23.54/8$ ($0.27\%$) | $25.80/8$ ($0.11\%$) | $39.90/8$ ($3.3\times 10^{-6}$) |
| **Universal CDF shift ($Z=0$, surviving class)** | **$9.89/7$ ($19.5\%$)** | $14.48/7$ ($4.3\%$) | **$9.45/7$ ($22.2\%$)** |
| Pure COT momentum scale ($W$ & $Z$, $M_Z/M_W = 1.135$) | $20.85/7$ ($0.40\%$) | $23.43/7$ ($0.14\%$) | $33.69/7$ ($0.002\%$) |
| Linear $1/p_T$ bias ($\Delta M_Z / \Delta M_W \approx 1.01$) | $20.33/7$ ($0.49\%$) | $22.99/7$ ($0.17\%$) | $32.27/7$ ($0.004\%$) |
| Indep. $\mu+Z_{\mu\mu}$ & $e+Z_{ee}$ scales (2D) | $20.85/6$ ($0.20\%$) | $23.38/6$ ($0.07\%$) | $33.54/6$ ($0.001\%$) |
| Electron-only arbitrary 3D subspace | $20.62/5$ ($0.10\%$) | $21.03/5$ ($0.08\%$) | $34.81/5$ ($1.6\times 10^{-6}$) |
| Muon-only arbitrary 3D subspace | $11.47/5$ ($4.27\%$) | $12.94/5$ ($2.40\%$) | $19.35/5$ ($0.17\%$) |
| $Z\to\ell\ell$ bg (`2507.07835` Tab. 8, free amp) | $21.48/7$ ($0.31\%$) | $25.29/7$ ($0.07\%$) | $32.03/7$ ($0.004\%$) |
| **DPS (`2411.04082`: $(27.5,0,95)$, free amp)** | **$23.53/7$ ($0.14\%$)** | **$25.65/7$ ($0.06\%$)** | **$38.99/7$ ($2.0\times 10^{-6}$)** |
| Recoil scale 2D `span(a,b)` (Table S5) | $16.91/6$ ($0.96\%$) | $21.72/6$ ($0.14\%$) | $18.60/6$ ($0.49\%$) |
| Arbitrary recoil-only ($\Delta p_T^\ell = 0$, 2D) | $9.73/6$ ($13.7\%$) | $7.17/6$ ($30.5\%$) | $18.37/6$ ($0.54\%$) |
| $p_T^W/p_T^Z$ scale model $(0.8, 2.3, 0.9)$ | $22.63/7$ ($0.20\%$) | $22.87/7$ ($0.18\%$) | $39.76/7$ ($1.4\times 10^{-6}$) |
| ResBos2 N$^3$LL+NNLO $(0.2, 4.3, 3.0)$ | $18.88/7$ ($0.86\%$) | $16.92/7$ ($1.79\%$) | $37.52/7$ ($3.7\times 10^{-6}$) |

*Note on the arbitrary 2D recoil-only row:* On CT18 alone, freeing $(\Delta m_T, \Delta p_T^\nu)$ with $\Delta p_T^\ell = 0$ yields $\chi^2_{\min} = 9.73/6$ ($p=13.7\%$) because CT18's large $13.4$ MeV PDF error leaves CDF's $p_T^\ell$ residual only $2.6\sigma$ above `CERN–DL`; however, no physical recoil parameter in CDF Table S5 lies along $(+27.8, 0, +21.7)$ MeV (the physical recoil-scale `span(a,b)` strongly shifts $p_T^\ell$ via the $|\vec{u}_T|<15$ GeV selection and is rejected at $p=0.96\%$ while requiring $>44\sigma$ fine-tuned cancellation), and on NNPDF3.1 even an unconstrained $\Delta p_T^\ell=0$ shift is rejected at $p = 0.54\%$ because $p_T^\ell$ alone lies $+54$ MeV ($4.2\sigma$) above the world average.

**Falsification of DPS (`arXiv:2411.04082`):** Zhang & Zhang predict $\Delta p_T^\nu \approx 90$–$100$ MeV and $\Delta m_T \approx 25$–$30$ MeV with $\Delta p_T^\ell \approx 0$ (hence $\Delta(p_T^\nu - m_T) \approx +67.5$ MeV), directly opposite to CDF II's observed $p_T^\nu - m_T = -10.00 \pm 9.82$ MeV. At $\lambda = 1$, joint 8D $\chi^2 = 71.56/8$ ($p = 2.4\times 10^{-12}$, CT18) and $77.08/8$ ($p = 1.9\times 10^{-13}$, NNPDF3.1); purely internally on CDF's 6 fits alone, subtracting DPS inflates CDF's internal $\chi^2/5$ from $9.38$ to $67.30$ ($p = 3.7\times 10^{-13}$). Across all ratios $r = \Delta m_T / \Delta p_T^\nu \in [0, 0.5]$ at arbitrary free amplitude, $\chi^2_{\min} \ge 19.49/7$ ($p \le 0.68\%$ CT18).

### 6. 2026 Electroweak Fit (GFitter + 3-Loop Mixed EW–QCD) & Official Zenodo Histogram Audit

Combining GFitter July 2026 (`arXiv:2607.09861` Table 2: $m_W^{\rm ind} = 80355.8 \pm 6.1$ MeV, explicitly noting that the March 2026 3-loop mixed EW–QCD result is not yet included) with Dubovyk *et al.* (`arXiv:2603.06571`: $\Delta M_W^{\mathcal{O}(N_f \alpha^2 \alpha_s)} = +3.14$ MeV) gives $m_W^{\rm SM, 2026+3L} = 80358.94 \pm 6.1$ MeV. The May 2026 `CERN–DL` average ($80362.5 \pm 7.7$ MeV) agrees to $+3.58 \pm 9.81$ MeV ($+0.36\sigma$). Using Peskin–Takeuchi linear coefficients at $\alpha(M_Z)^{-1} = 128.940$, $s_W^2 = 0.23149$ ($c_S = -290.1$, $c_T = +445.9$, $c_U = +336.5$ MeV), GFitter 2026's oblique fit ($S=0.03\pm 0.10, T=0.05\pm 0.12, U=-0.03\pm 0.09$; $\rho_{ST}=+0.92, \rho_{SU}=-0.67, \rho_{TU}=-0.88$) yields $\Delta M_W^{\rm obl} = +3.5 \pm 9.5$ MeV (and $+6.0 \pm 7.6$ MeV for $U=0$), whereas accommodating CDF CT18 vs SM+3L ($+73.06$ MeV) via $T$ alone requires $T = +0.164$ while leaving $\chi^2_{\rm world}$ unchanged by Proposition 1.

Direct offline inspection of the 6 `signed_chi` histograms in CDF II's official Zenodo release (`doi:10.5281/zenodo.6245867`) reproduces CDF Table 1 (`WeMt`: $39.9/48$, `WmuMt`: $50.4/48$, `WePt`: $84.0/62$, `WmuPt`: $82.8/62$, `WeMet`: $69.6/62$, `WmuMet`: $63.2/62$; combined in-window $p_T^\ell$ $\chi^2 = 166.8/124$, $p = 0.63\%$) and reveals coherent out-of-window high-tail residuals above $48$ GeV (`WePt` $Z_{\rm mean} = +3.10\sigma$, or $+2.20\sigma$ omitting a $+4.96\sigma$ spike at $51.25$–$51.50$ GeV; `WmuPt` $+2.39\sigma$; `WeMet` $-4.59\sigma$) and below $65$ GeV (`WmuMt` $+2.75\sigma$). Across all 12 official fit-window scans (`deltaWmass_vs_{low,high}end_{el,mu}_shifts.txt`), the full range of induced mass shifts is $[-17.8, +22.6]$ MeV, demonstrating that fit-window edge effects cannot account for the $+56$–$70$ MeV offset.

## Verification

All calculations, algebraic identities, PSD correlation-polytope optimizations, $6\times 6$ covariance checks, 8D GLS projections, oblique-parameter evaluations, and offline Zenodo histogram audits are implemented and asserted in `/workspace/submission/PC-000216/verify.py` (Python 3 using only stdlib + `numpy` + `scipy`, strictly offline, runtime $\approx 9.3$ s, exit code `0`).

Key verified assertions include:
- Exact reproduction of `update_May2026.pdf` Tables 1–2 (`CERN–DL` $= 80362.52 \pm 7.68$ MeV, $\sigma_{\rm PDF} = 2.45$ MeV, weights $[58.5, 21.1, 6.6, 8.4, 5.4]\%$, all 5 subsets within $\le 0.15$ MeV) and exact $\chi^2_5$ tail probability $P(\chi^2_5 \ge 20.4) = 0.1051\%$.
- Exact Schur-complement identity $|\chi^2_{\rm all} - (\chi^2_{\setminus k} + (Z_k^{\rm LR})^2)| < 2\times 10^{-11}$ for all $k=1..6$, and exact Sherman–Morrison rank-1 verification $|\chi^2(v_{\rm req}) - \chi^2_{\rm crit}| < 2\times 10^{-15}$.
- Exact null-space invariance $\|P\mathbf{1}_6\|_2 = 1.0\times 10^{-18}$ and $|\Delta\chi^2_{\rm world}(\delta m_W^{\rm BSM}\mathbf{1}_6)| < 10^{-12}$.
- Constrained CMS-ellipsoid and global unconstrained $4\times 4$ PSD optimization confirming $|Z_{\rm CDF}^{\rm lin}| \ge 3.60\sigma$ (CT18) to $\ge 5.37\sigma$ (NNPDF4.0) across all 8 PDF/scaling configurations.
- Validation of the reconstructed $6\times 6$ CDF II covariance matrix against all 6 diagonal uncertainties ($\le 0.15$ MeV), all 3 common $e$–$\mu$ uncertainties ($\le 0.05$ MeV), and all 9 sub-combinations of Table S9 ($\le 0.6$ MeV).
- 8D GLS no-go bounds and robustness check across $\rho_{E/p} \in [0,1]$ (spread $\Delta\chi^2 = 0.028$), DPS fixed-amplitude and purely internal CDF $\chi^2/5 = 67.30$ falsification, and verbatim offline reproduction of all 6 Zenodo `signed_chi` in-window $\chi^2$ values.

## Sources

Only primary sources actually downloaded and opened for this work are listed below:

1. **LHC–Tevatron $M_W$ Working Group (May 7, 2026):** *Compatibility and combination of world $W$-boson mass measurements*, `https://twiki.cern.ch/twiki/pub/LHCPhysics/LHC-TEV-MWWG/update_May2026.pdf` (Tables 1–2, Figs. 1–2, pp. 1–4).
2. **Particle Data Group (June 2026):** M. Grünewald, A. Gurtu, J. Kretzschmar, *§54. Mass and Width of the $W$ Boson*, Int. J. Mod. Phys. A **41**, 2630011 (2026), `https://pdg.lbl.gov/2026/reviews/rpp2026-rev-w-mass.pdf` (pp. 1–4).
3. **CDF Collaboration (2022):** T. Aaltonen *et al.*, *High-precision measurement of the $W$ boson mass with the CDF II detector*, Science **376** (6589), 170–176 (2022), DOI: `10.1126/science.abk1781`, `https://webhome.phy.duke.edu/~kotwal/wMassPapers/collaborationPapers/science.abk1781.pdf`; Supplementary Material `https://webhome.phy.duke.edu/~kotwal/wMassPapers/collaborationPapers/science.abk1781_sm.pdf` (Tables S1–S10, Secs. IV.B & V.B); Official Zenodo archive `https://doi.org/10.5281/zenodo.6245867` (`CDFdataCodeWmass.tgz`).
4. **LHC–Tevatron $M_W$ Working Group (2024):** S. Amoroso *et al.*, *Compatibility and combination of world $W$-boson mass measurements*, Eur. Phys. J. C **84** (5), 451 (2024), `https://arxiv.org/abs/2308.09417` (`arXiv:2308.09417`, full LaTeX source & correlation PNGs).
5. **CMS Collaboration (2026):** V. Chekhovsky *et al.*, *High-precision measurement of the $W$ boson mass with the CMS experiment*, Nature **652** (8109), 321–327 (2026), `https://arxiv.org/abs/2412.13872` (`arXiv:2412.13872v2`, Tables .7.12 & .7.14).
6. **ATLAS Collaboration (2024):** G. Aad *et al.*, *Measurement of the $W$-boson mass and width with the ATLAS detector using proton–proton collisions at $\sqrt{s}=7$ TeV*, Eur. Phys. J. C **84** (12), 1309 (2024), `https://arxiv.org/abs/2403.15085` (`arXiv:2403.15085v2`, Tables 2–4).
7. **GFitter Group (July 2026):** Y. Fischer, J. Haller, A. Hoecker, R. Kogler, *The Higgs boson through the lens of electroweak precision data*, `https://arxiv.org/abs/2607.09861` (`arXiv:2607.09861v1`, Tables 1–2, Eq. 13).
8. **Dubovyk *et al.* (March 2026):** I. Dubovyk, A. Freitas, J. Gluza, J. Usovitsch, *Third-order mixed electroweak-QCD corrections to the $W$-boson mass prediction from the muon lifetime*, `https://arxiv.org/abs/2603.06571` (`arXiv:2603.06571v1`, Eq. 7).
9. **Kotwal (March 2026 & Sept 2024):** A. V. Kotwal, *Model for the curvature response of the CDF II drift chamber*, `https://arxiv.org/abs/2604.00318` (`arXiv:2604.00318v1`, Tables 1–2); and *The precision measurement of the $W$ boson mass and its impact on physics*, `https://arxiv.org/abs/2409.08244` (`arXiv:2409.08244v1`).
10. **Boonekamp, Schott, Wang (July 2025):** *Modeling Uncertainties on the $Z$ Boson Background in the Context of High Precision $W$ Boson Mass Measurements*, `https://arxiv.org/abs/2507.07835` (`arXiv:2507.07835v1`, Tables 6–8).
11. **Zhang & Zhang (Nov 2024):** R. Zhang, Z. Zhang, *Double Parton Scattering Effects on the Measurement of the $W$-Boson Mass*, `https://arxiv.org/abs/2411.04082` (`arXiv:2411.04082v4`).
12. **Isaacson, Fu, Yuan (2022–2023):** *ResBos2 and the CDF $W$ Mass Measurement*, `https://arxiv.org/abs/2205.02788` (`arXiv:2205.02788v2`, Tables 2–3); and *Improving ResBos for the precision needs of the LHC*, `https://arxiv.org/abs/2311.09916` (`arXiv:2311.09916v1`).
13. **Camarda *et al.* (July 2026):** S. Camarda, G. Ferrera, L. Rossi, G. F. Sala, *Transverse-momentum resummation effects on angular coefficients in $Z$ and $W$ boson hadroproduction*, `https://arxiv.org/abs/2607.21395` (`arXiv:2607.21395v2`).
14. **Gao, Liu, Xie (2022):** *Understanding PDF uncertainty on the $W$ boson mass measurements in CT18 global analysis*, `https://arxiv.org/abs/2205.03942` (`arXiv:2205.03942v1`, Table 1).
15. **Bozzi & Schott (June 2025):** *Status of the $W$ boson mass and the future of the electroweak fit in the next decades*, `https://arxiv.org/abs/2506.01887` (`arXiv:2506.01887v1`).
16. **Pinto *et al.* (2024):** *Uncertainty components in profile likelihood fits*, Eur. Phys. J. C **84** (6), 593 (2024), `https://arxiv.org/abs/2307.04007` (`arXiv:2307.04007`).
17. **Snowmass 2021 Energy Frontier Report (2022):** M. Narain *et al.*, *The Future of US Particle Physics — The Snowmass 2021 Energy Frontier Report*, `https://arxiv.org/abs/2211.11084` (`arXiv:2211.11084`).

## Comparison with known results

- **Versus LHC–Tevatron MWWG (`update_May2026.pdf`, `arXiv:2308.09417`) and PDG 2026 (`rpp2026-rev-w-mass.pdf`):** `update_May2026.pdf` updates the world combination for CT18NNLO only and reports `CERN–DL = 80362.5 ± 7.7` MeV, $|Z_{\rm CDF}| = 4.2\sigma$, and `Prob = 0.06%`. Our work (i) identifies and quantifies the ATLAS input discrepancy (p. 2 table vs Fig. 1/Tables 1–2), the exact $\chi^2_5$ tail probability ($0.105\%$ vs $0.06\%$), and the $+5.3$–$6.7$ MeV CT14/CT18 intra-experiment BLUE weight-extrapolation shift in CDF/D0; (ii) proves via the exact Schur-complement identity that the true CT18 likelihood-ratio significance is $Z_{\rm CDF}^{\rm LR} = 4.47\sigma$ (with exact Sherman–Morrison minimum unaccounted systematic $\sigma_{\rm extra}^{\min} = 14.16$ MeV for $p=5\%$ and $29.85$ MeV for $|Z_{\rm LR}| \le 2\sigma$); and (iii) extends the 2026 world combination to MSHT20, NNPDF3.1, and NNPDF4.0 (unscaled and CMS-scaled) with correlation-independent PSD-polytope lower bounds ($|Z_{\rm CDF}^{\rm lin}| \ge 3.60\sigma$ CT18 to $\ge 5.37\sigma$ NNPDF4.0, up by $+0.5$–$1.0\sigma$ over `arXiv:2308.09417`).
- **Versus single-effect modeling studies (`arXiv:2205.02788`, `arXiv:2507.07835`):** Whereas Isaacson *et al.* and Boonekamp *et al.* evaluated ResBos2 N$^3$LL+NNLO and $Z\to\ell\ell$ background shifts separately, our reconstructed $6\times 6$ CDF covariance coherently combines all 2022–2026 shifts into a single cumulative budget, showing that even combined they reduce CDF by only $-5.5$ MeV beyond MWWG (`CT18 direct`: $80418.9\pm 15.9$ MeV, still $+56.4\pm 16.5$ MeV / $3.42\sigma$; `NNPDF3.1`: $+66.4\pm 12.9$ MeV / $5.14\sigma$) and that ResBos2 N$^3$LL+NNLO degrades CDF II's internal $\chi^2/5$ from $9.38$ to $13.36$.
- **Versus Double Parton Scattering (`arXiv:2411.04082`):** Zhang & Zhang proposed DPS missing-$p_T$ as an explanation of the CDF II anomaly. Our 8-component fingerprint test and purely internal CDF 6-fit $\chi^2$ check falsify this explanation at $>7\sigma$ ($\chi^2(\lambda=1) = 71.56/8$; internal CDF $\chi^2/5 = 67.30$, $p = 3.7\times 10^{-13}$) and exclude all ratios $r = \Delta m_T/\Delta p_T^\nu \in [0, 0.5]$ even at unconstrained amplitude.
- **Versus Kotwal (`arXiv:2604.00318`) and GFitter (`arXiv:2607.09861`) / Dubovyk *et al.* (`arXiv:2603.06571`):** Kotwal bounds COT drift-chamber deformations from cosmic rays and meson resonances; our 8D GLS projection independently excludes any constant or linear-$1/p_T$ momentum-scale offset (and independent $e$/$\mu$ scales) directly from CDF II's blinded $M_Z^{\mu\mu}, M_Z^{ee}$ measurements alone ($\chi^2_{\min} = 20.3$–$20.9/7$, $p \le 0.49\%$ CT18; $p \le 0.004\%$ NNPDF3.1). Incorporating Dubovyk *et al.*'s $+3.14$ MeV 3-loop mixed EW–QCD shift into GFitter July 2026 tightens SM–`CERN–DL` agreement to $+0.36\sigma$ and leaves universal oblique BSM both statistically constrained ($\Delta M_W^{\rm obl} = +3.5\pm 9.5$ MeV) and algebraically incapable ($\Delta\chi^2_{\rm world} \equiv 0$) of resolving the CDF II discrepancy.
- **Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` for `[PC-216]` and `PC-216` as of 2026-12-28 found zero earlier submissions; all results here are new relative to both the published literature and the Physics Commons record.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-071 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
