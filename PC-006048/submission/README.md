# PC-006048: Tension between cosmological upper bounds on summed neutrino masses and terrestrial oscillation lower limits

**Claim:** `partial result`

This directory contains the revised submission (Revision Round 2 for GitHub issue `#11822`) for **PC-006048**. For the full mathematical proofs, derivations, and all 18-row verification tables, see [`SOLUTION.md`](SOLUTION.md). For a point-by-point log of how revision round 2 reviewer requests were addressed (plus ready-to-paste updated GitHub issue fields), see [`CHANGES.md`](CHANGES.md).

## Result

We establish a **partial result** on **PC-006048** combining three proved theorems (linear multi-channel degeneracy, decaying-neutrino energy-density bounds, and bounded-Gaussian Feldman–Cousins vs Bayesian upper limits for CL $>50\%$) with compressed-prior fits, an 8-parameter Fisher model, and noiseless projections. Because compressed CMB priors and noiseless projections omit full-likelihood perturbation correlations, these results diagnose the tension without resolving it observationally.

1. **DESI DR2 geometry & Eq. (A.1) trap:** Fitting 13 DESI DR2 BAO points (`2503.14738` T4) with the PR4 `CamSpec` Early-$\Lambda$CDM prior (`2302.12911`; Eq. A.2) via a Fermi–Dirac $r_s$ engine ($\le 0.0085\%$ vs 7 CAMB benchmarks) gives $\hat m_\nu^{\rm geo}=-0.1129^{+0.0904}_{-0.0841}$ eV ($1.69\sigma$ vs NO)—no tighter than Lynch & Knox (`2503.14470` Eqs. 11–14: `-0.123±0.081`, `-0.017±0.089`, `-0.054±0.074`, `-0.088±0.079` eV). New: Eq. (A.1) prints `omegamh2=0.14208` as $\omega_{bc}$ (true `0.141434`), biasing fits by `-0.0339` eV (`-0.0352` verbatim); 100% FTC pulls (6/7 neg; `LRG2`+`LRG3+ELG1` 70.9%), jackknife `[-0.137,-0.080]` eV, 99.2% $D_V/r_d$ share, $z<0.8$/$z>0.8$ shells (`-0.1064`/`-0.1229` eV), SDSS `+0.0254` eV, DE pivot $z_p=0.826$ ($w_0 w_a$ bias `-0.142` to `-0.208` eV).
2. **Multi-channel theory & $\rho_{\rm gg}$:** Theorem 1 proves $\rho_{\rm gg}<0$, locking $\mathcal{A}>1$, and $\chi^2_{\rm 2D}=\chi^2_{\rm lock}+\chi^2_\Delta$ ($\alpha_{\rm geo}=0.5613$). Inverting Ge+26 (`2610.20977` Eqs. 9–10) yields an estimate $\hat\rho_{\rm gg}=-0.309$ with wide rounding uncertainty (`[-0.530,-0.123]` pure 2-dec; `[-0.697,-0.022]` w/ asym.; $\bar\chi^2(0)=1.51\sigma$). Theorem 2 derives $\mathbf{B}_4$ (`4.46x`–`9.57x` $\omega_{cb}$-shielding, `2504.16932` vs `2610.20977`; $A_{\rm 2pt}$ flip $\tau_4^*$, `2608.31136` GMV); an 8-param Fisher test shows dropping low-$\ell$ $\tau$ cuts $|\rho_{\rm gg}|$ by `3.4x` and $(\mathcal{A}-1)$ by 86%.
3. **Quadrant map & decaying $\nu$:** Growth-ODE projections place $w_0 w_a,\tau,A_{\rm recon}$ in Q-III vs DDM (`2503.14470` Eqs. 15–16), $\Omega_k,A_{\rm 2pt}>\tau_4^*$ in Q-II. In `2112.13862`, we prove $\rho_{\nu_3,\rm rel}<\bar\rho_{\nu_3}+\bar\rho_D<\bar\rho_{\nu_3,\rm stable}$ ($\forall\Gamma>0$), prove perturbatively ($c_{\rm geo}/c_{\rm growth}=3.058$) $m_\nu^{\rm geo,eff}<m_\nu^{\rm growth,eff}$ for small $\Gamma>0$, and check 12 rates $\Gamma/H_0\in[0.01,3000]$ (ratio `1.0002`–`3.0181`).
4. **Theorem 3 (CL $>50\%$) & profile deconvolution:** For $1-\alpha\in(1/2,1)$, $u_{\rm FC}$ crosses $u_B$ uniquely at $x_*=0$ ($u_{\rm FC}<u_B$ for $x<0$, limit $2\ln(1/\alpha)/z_{1-\alpha}^2=2.21451$ at 95%), failing for CL $\le 50\%$. Across 18 profile rows (`2503.14744` T3, `2507.12401` T2, `2407.13831` T2–3) matching $\mathrm{FC}_{95}$ to $\le 0.0011$ eV and $B_{95}$ to $\le 4.0\%$ (withdrawing the effective-mass `31%`–`52%` claim), compression is **24.1% Bayes (37.8% FC)** for DESI DR2 `CamSpec` (`0.0639`/`0.0642`, `0.0524`/`0.053` eV), **23%–32% (36%–50% FC)** no-SN $\Lambda$CDM (`16%`–`32%` w/ P+), **3.4% (5.2% FC)** for $w_0 w_a$+DESY5, and zero ($\mu_0>0$) for $w_0 w_a$ DESI DR2+CMB.

## Which open part

PC-006048 asks *(a)* whether the preference for sub-minimal neutrino masses persists across datasets/likelihoods, and *(b)* what mechanisms explain it. Without claiming a full resolution, we contribute partial analytical and diagnostic progress on six sub-questions:

1. **Multi-channel degeneracy (`2610.20977`, `2504.16932`, `2608.31136`)**: Theorems 1–2 ($\rho_{\rm gg}<0$, locking $\mathcal{A}$, $\omega_{cb}$-shielding, $A_{\rm 2pt}$ flip $\tau_4^*$), rounding-aware Ge+26 inversion, and 8-param $\tau$-prior Fisher test.
2. **DESI DR2 decomposition (`2503.14738`, `2503.14470`)**: PR4 `CamSpec` Early-$\Lambda$CDM FTC pulls, jackknife, $D_V/r_d$ share, redshift shells, SDSS DR16 contrast, and DE pivot $z_p=0.826$.
3. **DESI DR2 Eq. (A.1) trap (`2503.14738`, `2302.12911`)**: `-0.0339` eV (`-0.0352` verbatim) bias from `omegamh2=0.14208` labeled $\omega_{bc}$.
4. **Quadrant map**: Noiseless $(\delta m_\nu^{\rm geo}, \delta m_\nu^{\rm growth})$ comparison of $w_0 w_a,\tau,A_{\rm recon},A_{\rm 2pt},\Omega_k$, and DDM.
5. **Decaying $\nu$ (`2504.01669`, `2112.13862`)**: Proved energy sandwich ($\forall\Gamma>0$), small-$\Gamma$ proof of $m_\nu^{\rm geo,eff}<m_\nu^{\rm growth,eff}$, 2D $\bar\chi^2$ test, and 12-rate scan.
6. **Bounded-Gaussian limits (`2405.03368`, `2503.14744`, `2507.12401`, `2407.13831`)**: Theorem 3 (CL $>50\%$, $\le 50\%$ breakdown) and bound-reproducing profile deconvolution.

## Comparison with known results

| Aspect | Published Record (2024–2026) | What Is New Here (and Limitations) |
|---|---|---|
| **DESI DR2 geometry (`2503.14470`, `2503.14738`)** | Lynch & Knox Eqs. 11–14: `-0.123±0.081`, `-0.017±0.089`, `-0.054±0.074`, `-0.088±0.079` eV. Eq. (A.1) labels `0.14208` as $\omega_{bc}$. | **No precision gain**: PR4 `CamSpec` ($-0.1129^{+0.0904}_{-0.0841}$ eV, $1.69\sigma$) is no tighter than Eqs. 11–14. **New**: FD $r_s$ fit; Eq. (A.1) `-0.0339` eV (`-0.0352` verbatim) trap; FTC pulls (6/7 neg, `LRG2`+`LRG3+ELG1` 70.9%), jackknife, 99.2% $D_V/r_d$ share, $z<0.8$/$z>0.8$ shells, SDSS `+0.0254` eV, DE pivot $z_p=0.826$. |
| **Split channels & $\tau$ (`2610.20977`, `2504.16932`, `2608.31136`)** | Ge+26: $m_\nu^{\rm geo}=-0.07\pm 0.10$, $m_\nu^{\rm growth}=-0.13^{+0.10}_{-0.12}$, $\Delta=+0.07\pm 0.17$ eV; Sailer+25 $\partial\Omega_m/\partial\tau\approx -0.505$; SPT-3G GMV $<0.067\to 0.075$ eV. | **Theorems 1–2** prove $\rho_{\rm gg}<0$, $\mathcal{A}>1$, $\mathbf{B}_4$ shielding (`4.46x`–`9.57x`), $A_{\rm 2pt}$ flip $\tau_4^*$. Rounded-error inversion gives an **estimate** $\hat\rho_{\rm gg}=-0.309$ with wide uncertainty (`[-0.530,-0.123]` pure 2-dec; `[-0.697,-0.022]` w/ asym.; not an exact proof), $\bar\chi^2(0)=1.51\sigma$, 8-param Fisher (low-$\ell$ $\tau$ drives $>85\%$ of $\mathcal{A}-1$). |
| **Mechanisms & decay (`2504.01669`, `2112.13862`)** | Individual tests of $w_0 w_a,\tau,A_L,\Omega_k$, DDM (`2503.14470` Eqs. 15–17), CosmoVerse review. | Noiseless Q-III/Q-II map; **proved** energy sandwich ($\forall\Gamma>0$); **small-$\Gamma$ proof** ($c_{\rm geo}/c_{\rm growth}=3.058$); **12-rate check** ($\Gamma/H_0\in[0.01,3000]$) of $m_\nu^{\rm geo,eff}<m_\nu^{\rm growth,eff}$. |
| **Bayes vs FC (`2503.14744`, `2507.12401`, `2407.13831`)** | 95% bounds (`<0.053` FC vs `<0.0642` eV Bayes in $\Lambda$CDM; `0.177` vs `0.163` eV in $w_0 w_a$). | **Theorem 3** proves ordering & $2\ln(1/\alpha)/z_{1-\alpha}^2$ for CL $>50\%$ ($\le 50\%$ breakdown); matches 18 profile rows ($\le 0.0011$ eV FC, $\le 4.0\%$ Bayes): **24.1% Bayes (37.8% FC)** DESI DR2 `CamSpec`, **23%–32% (36%–50% FC)** no-SN $\Lambda$CDM (`16%`–`32%` w/ P+), **3.4%** $w_0 w_a$+DESY5, zero for $w_0 w_a$ ($\mu_0>0$). |

## Reproduce

```bash
python3 -I -W error verify.py
```

- **Dependencies**: Python 3 standard library, `numpy`, and `scipy` only (zero network calls; single-thread BLAS/OMP enforced internally).
- **Runtime**: ~52 s, exit code `0`, zero warnings.
- **Coverage**: Modules 1–7 verify every analytical identity, statistical theorem (including Theorem 3 for CL $>50\%$ and $\le 50\%$ breakdown checks), all 18 bound-reproducing physical-profile deconvolution rows and 7 excluded effective-mass negative-control rows, rounding-uncertainty boxes on $\rho_{\rm gg}$ (with $15^3$-point interior checks), the compressed-prior 13-observable DESI DR2 re-analysis (with full Lynch & Knox Eqs. 11–14 comparison), the 8-parameter Fisher model, the primordial-normalized growth ODE, and the 45-ODE decaying-neutrino small-$\Gamma$ perturbative slopes & 12-rate numerical scan.

## Files

- [`SOLUTION.md`](SOLUTION.md) — Complete write-up with all 7 required sections, full proofs of Theorems 1–3 and the decaying-neutrino energy-density sandwich / small-$\Gamma$ theorem, full tables, and 21 verified arXiv sources.
- [`verify.py`](verify.py) — Self-contained 7-module numerical verification script.
- [`CHANGES.md`](CHANGES.md) — Revision round 2 point-by-point changelog and ready-to-paste updated GitHub issue #11822 fields.
