# Changes Made in Revision Round 2 of PC-006048 (Issue #11822)

This document lists each numbered reviewer request from issue #11822 (`pc-intake:revision-2`) and details exactly how it was addressed across `SOLUTION.md`, `verify.py`, and `README.md`, with exact old-vs-new numbers, followed by ready-to-paste replacement fields for GitHub issue #11822 and the repository `PC-006048/README.md`.

---

## Request 1: Withdraw the "31% to 52%" effective-mass compression claim and replace the deconvolution table with bound-reproducing physical-profile inputs (including both $w_0 w_a$CDM rows)

> *Reviewer request*: "Please correct or withdraw the statement that boundary compression accounts for 31% to 52% of the tightness of recent bounds: for DESI DR2+CMB CamSpec your table uses the effective-mass posterior (-0.101, 0.0515 eV), which gives B95 = 0.0547 eV and FC95 = 0.0324 eV against the published 0.0642 and 0.053 eV, whereas the Table III profile values you use just above (-0.036, 0.043 eV; arXiv:2503.14744) give B95 = 0.0639 eV and a compression of about 24%, so every row needs inputs that reproduce the bound it is compared with (including the two w0waCDM rows), with the range, comparison table and verify.py updated to match."

### How addressed
1. **Withdrew the "31%–52%" claim and explained why signed effective-mass posteriors fail (`SOLUTION.md` Result §4, Derivation §5, Verification §7, Comparison; `README.md`; `verify.py` Module 7)**:
   - **Old**: Plugged symmetric Gaussian midpoints of signed effective-mass posteriors ($\sum m_{\nu,\mathrm{eff}}$ from `2503.14744` Table V, `2612.25025` Table II, `2504.16932`, `2511.01967`, and our Gaussianized locked `2610.20977` estimate) into truncated-Gaussian formulas, claiming `31%`–`52%` Bayesian boundary compression ($B_{95}/(1.96\sigma) = 0.48\text{--}0.69$). Those inputs **failed to reproduce the published physical $\sum m_\nu > 0$ bounds by $7\%$–$39\%$**:
     - `DESI DR2+CMB CamSpec` (`2503.14744` Table V `-0.101, 0.0515`): gave $B_{95}=0.0547$ vs published `0.0642 eV` ($-14.7\%$) and $\mathrm{FC}_{95}=0.0324$ vs `0.053 eV` ($-38.8\%$), artificially inflating Bayesian compression to `45.8%`.
     - `DESI DR2+CMB plik` (`2503.14744` Table V `-0.099, 0.0555`): gave $B_{95}=0.0620$ vs `0.0691 eV` ($-10.3\%$).
     - `DESI DR2+CMB w0waCDM` (`2503.14744` Table V `0.000, 0.0905`): gave $B_{95}=\mathrm{FC}_{95}=0.1774$ vs published $B_{95}=0.163\ \mathrm{eV}$ ($+8.8\%$), missing the $\mu_0 > 0$ reversal ($B_{95} < \mathrm{FC}_{95}$).
     - `DESI DR2+CMB+DESY5 w0waCDM` (`2503.14744` Table V `-0.044, 0.0840`): gave $B_{95}=0.1383$ vs `0.129 eV` ($+7.2\%$) and $\mathrm{FC}_{95}=0.1237$ vs `0.126 eV` ($-1.8\%$), artificially claiming `16.0%` compression.
     - `Ge+26 locked` (`2610.20977` nominal `-0.0978, 0.0615`): gave $B_{95}=0.0727$ vs `0.0597 eV` ($+21.7\%$).
     - `Giarè+26` (`2612.25025` Table II `-0.044, 0.0365` and `-0.075, 0.0310`): gave $B_{95}=0.0484$ vs `0.0546 eV` ($-11.4\%$) and $B_{95}=0.0292$ vs `0.0372 eV` ($-21.6\%$ — the sole source of the spurious `52%` upper end).
     - `Sailer+25` (`2504.16932`) and `Cozzumbo+25` (`2511.01967`): reported signed effective masses without published physical 95% upper limits to validate against.
   - **Physical explanation**: Because Elbers et al.'s (`2407.10965`, `2503.14744` Appendix A) continuation $\epsilon_{\rm eff}=\mathrm{sgn}(m_{\nu,\mathrm{eff}})\sqrt{p^2+a^2 m_{\nu,\mathrm{eff}}^2}$ produces a negatively skewed, non-Gaussian posterior flattened around $m_\nu = 0$ by the Fermi–Dirac semi-relativistic plateau ($\Delta F \propto m^2$), its global 68% midpoint does not represent the physical-region ($\sum m_\nu \ge 0$) likelihood curvature that determines $B_{95}$ and $\mathrm{FC}_{95}$. All 7 mismatched effective-mass/rounded-locked rows have been removed from the compression table and moved to an explicit negative-control audit in `verify.py` Module 7.
2. **Replaced the entire deconvolution table with 18 bound-reproducing physical-region profile-likelihood rows (`SOLUTION.md` Derivation §5, `verify.py` Module 7)**:
   - Uses **all 10 rows of DESI DR2/DR1 Table III** (`arXiv:2503.14744`, including **both $w_0 w_a$CDM rows**), **3 DESI DR2 extension rows** from Chebat et al. (`arXiv:2507.12401` Table 2: `ACT-lite` $\Lambda$CDM, `ACT-lite` $w_0 w_a$CDM, $\Omega_K+\Lambda$CDM), and **5 cross-likelihood paired Bayesian+FC rows** from Naredo-Tuero et al. (`arXiv:2407.13831` Tables II–III: `DESI-Y1+PR3`, `DESI-Y1+P++CamSpec22`, `DESI-Y1+P++HiLLiPoP23`, pre-DESI `SDSS-full+CamSpec22`, and $\Lambda$CDM+$A_{\rm lens}$).
   - **Strict quantitative reproduction across EVERY row** (asserted programmatically in `verify.py` Module 7):
     - **All 18 rows** reproduce published $\mathrm{FC}_{95}$ to **$\le 0.0011\ \mathrm{eV}$** ($\le 2.1\%$).
     - **All 9 CMB+BAO rows with published $B_{95}$** reproduce published $B_{95}$ to **$\le 4.0\%$** (and to **$\le 0.6\%$** on baseline `DESI DR2 CamSpec`, `DESI DR1 FS+BAO plik`, `w0wa+DESY5`, `SDSS-full+CamSpec22`, and $\Lambda$CDM+$A_{\rm lens}$).
   - **Exact old-vs-new numbers on key rows and headline ranges**:
     - `DESI DR2 BAO+CMB (CamSpec)` ($\Lambda$CDM, `2503.14744` Table III):
       - **Old**: `(-0.101, 0.0515)` $\to B_{95}=0.0547$ (pub `0.0642`), $\mathrm{FC}_{95}=0.0324$ (pub `0.053`), Bayes comp `45.8%`.
       - **New**: **`(-0.036, 0.043)`** $\to B_{95}=\mathbf{0.0639}$ (pub `0.0642`, $-0.4\%$), $\mathrm{FC}_{95}=\mathbf{0.0524}$ (pub `0.053`, $-1.1\%$), **Bayesian compression = `24.1%`** ($B/(1.96\sigma)=0.759$), **FC compression = `37.8%`** ($\mathrm{FC}/(1.96\sigma)=0.622$).
     - `w0wa DESI DR2 BAO+CMB` (`2503.14744` Table III):
       - **Old**: `(0.000, 0.0905)` $\to B_{95}=\mathrm{FC}_{95}=0.1774$ (pub $B_{95}=0.163$, $\mathrm{FC}_{95}=0.177$), comp `0.0%`.
       - **New**: **`(+0.024, 0.078)`** $\to \mathrm{FC}_{95}=\mathbf{0.1769}$ (pub `0.177`, $-0.06\%$), $B_{95}=\mathbf{0.1695}$ (pub `0.163`, $+4.0\%$), **zero negative-boundary compression** ($B/(1.96\sigma)=1.109$, $\mathrm{FC}/(1.96\sigma)=1.157$; directly realizes Theorem 3's sign flip $B_{95} < \mathrm{FC}_{95}$).
     - `w0wa DESI DR2 BAO+CMB+DESY5` (`2503.14744` Table III):
       - **Old**: `(-0.044, 0.0840)` $\to B_{95}=0.1383$ (pub `0.129`), $\mathrm{FC}_{95}=0.1237$ (pub `0.126`), Bayes comp `16.0%`.
       - **New**: **`(-0.007, 0.068)`** $\to \mathrm{FC}_{95}=\mathbf{0.1264}$ (pub `0.126`, $+0.3\%$), $B_{95}=\mathbf{0.1287}$ (pub `0.129`, $-0.2\%$), **Bayesian compression = `3.4%`** ($0.966$), **FC compression = `5.2%`** ($0.948$).
     - **Updated headline $\Lambda$CDM DESI+CMB compression ranges**:
       - **Old**: `31%`–`52%` Bayesian compression.
       - **New**: **`24.1%`–`32.1%` Bayesian (`37.8%`–`50.0%` FC)** across the 5 $\Lambda$CDM DESI+CMB rows of `2503.14744` Table III; **`23.0%`–`32.1%` Bayesian (`36.0%`–`50.0%` FC)** across all 7 no-SN DESI+CMB $\Lambda$CDM rows (`2503.14744`, `2507.12401`, `2407.13831`); **`15.8%`–`32.1%` Bayesian (`24.5%`–`50.0%` FC)** including the two `DESI-Y1+Pantheon+` rows (vs `12.2%` / `18.8%` for pre-DESI `SDSS-full+CamSpec22`).
3. **Updated `verify.py` Module 7 & `## Sources`**:
   - Module 7 now asserts `abs(fc - fc_pub) <= 0.0012` on all 18 rows, `abs(mb - b_pub) / b_pub <= 0.041` on all 9 CMB+BAO rows with published $B_{95}$, asserts every exact compression summary bound (`24.1%`, `37.8%`, `23.0%`–`32.1%`, `15.8%`–`32.1%`, `3.4%`, `< 0%` for $\mu_0 > 0$), and runs a negative-control audit confirming that all 7 excluded effective-mass/rounded-locked rows miss published bounds by `7%`–`39%`.
   - Added newly downloaded & verified primary sources `2507.12401`, `2407.13831`, `2407.10965`, and `2411.12022` to `SOLUTION.md` `## Sources` and removed uncited `2511.01967` (100% 1-to-1 citation parity verified).

---

## Request 2: Synchronize GitHub issue #11822 fields and `PC-006048/README.md` with the revised write-up

> *Reviewer request*: "Please bring the issue text into line with the revised write-up, as requested earlier: the Claim field still says 'improvement of the published record', the open-part section still says the six gaps are resolved directly, and the comparison table there still describes the inverted rho_gg value as an exact proof."

### How addressed
1. **Identified the root cause of the stale & truncated GitHub issue fields**: In revision round 1, only `### Result` and `### Materials` were updated on issue #11822 (and `### Result` exceeded GitHub's 3,500-char field sync cap, truncating mid-sentence), while `### Claim`, `### Which open part does this address?` (truncated at 1,500 chars), `### Earlier submissions this builds on` (truncated at 2,500 chars), `### Sources used`, and the repository `PC-006048/README.md` retained stale round-0 text (`improvement of the published record`, `each of which we resolve directly`, `Exact 3-channel Schur-complement proof of rho_gg = -0.3091 < 0`, `31%–52%`, etc.).
2. **Shortened every issue-synced section in `SOLUTION.md` safely below GitHub's exact truncation caps**:
   - `## Result`: **3,179 chars** (strictly `< 3,200` and safely under GitHub's 3,500-char cap).
   - `## Claim`: **`partial result`** cleanly on line 1 (zero mention of `improvement of the published record` as our claim).
   - `## Which open part`: **1,412 chars** (safely under BOTH `< 2,200` AND GitHub's observed 1,500-char truncation cap; says *"Without claiming a full resolution, we contribute partial analytical and diagnostic progress on six sub-questions"* — never *"resolve directly"*).
   - `## Comparison with known results`: **2,310 chars** (strictly `< 2,400` and safely under GitHub's 2,500-char cap; describes inverted $\hat\rho_{\rm gg} = -0.309$ explicitly as an **estimate with wide uncertainty, not an exact proof**; lists all four Lynch & Knox Eqs. 11–14; reports the updated bound-reproducing boundary-compression ranges).
3. **Created a completely clean, synchronized `submission/PC-006048/README.md`**: Replaces the stale round-0 `PC-006048/README.md` verbatim with the revised `partial result`, updated compression numbers, updated Lynch & Knox / $\rho_{\rm gg}$ / neutrino-decay qualifications, and exact reproduction command (`python3 -I -W error verify.py`, ~52 s, exit code 0).

---

## Updated GitHub Issue & Repository Fields (Ready to Paste into Issue #11822)

### Issue Title
```text
[PC-6048] Partial result: Compressed-prior DESI DR2 geometric neutrino-mass fit (-0.113 +0.090/-0.084 eV), multi-channel growth/tau analysis, and bounded-Gaussian limit ordering
```

### `### Which open part does this address?` (1,412 chars — under 1,500-char cap)
```markdown
PC-006048 asks *(a)* whether the preference for sub-minimal neutrino masses persists across datasets/likelihoods, and *(b)* what mechanisms explain it. Without claiming a full resolution, we contribute partial analytical and diagnostic progress on six sub-questions:

1. **Multi-channel degeneracy (`2610.20977`, `2504.16932`, `2608.31136`)**: Theorems 1–2 ($\rho_{\rm gg}<0$, locking $\mathcal{A}$, $\omega_{cb}$-shielding, $A_{\rm 2pt}$ flip $\tau_4^*$), rounding-aware Ge+26 inversion, and 8-param $\tau$-prior Fisher test.
2. **DESI DR2 decomposition (`2503.14738`, `2503.14470`)**: PR4 `CamSpec` Early-$\Lambda$CDM FTC pulls, jackknife, $D_V/r_d$ share, redshift shells, SDSS DR16 contrast, and DE pivot $z_p=0.826$.
3. **DESI DR2 Eq. (A.1) trap (`2503.14738`, `2302.12911`)**: `-0.0339` eV (`-0.0352` verbatim) bias from `omegamh2=0.14208` labeled $\omega_{bc}$.
4. **Quadrant map**: Noiseless $(\delta m_\nu^{\rm geo}, \delta m_\nu^{\rm growth})$ comparison of $w_0 w_a,\tau,A_{\rm recon},A_{\rm 2pt},\Omega_k$, and DDM.
5. **Decaying $\nu$ (`2504.01669`, `2112.13862`)**: Proved energy sandwich ($\forall\Gamma>0$), small-$\Gamma$ proof of $m_\nu^{\rm geo,eff}<m_\nu^{\rm growth,eff}$, 2D $\bar\chi^2$ test, and 12-rate scan.
6. **Bounded-Gaussian limits (`2405.03368`, `2503.14744`, `2507.12401`, `2407.13831`)**: Theorem 3 (CL $>50\%$, $\le 50\%$ breakdown) and bound-reproducing profile deconvolution.
```

### `### Earlier submissions this builds on` (2,310 chars — under 2,500-char cap)
```markdown
| Aspect | Published Record (2024–2026) | What Is New Here (and Limitations) |
|---|---|---|
| **DESI DR2 geometry (`2503.14470`, `2503.14738`)** | Lynch & Knox Eqs. 11–14: `-0.123±0.081`, `-0.017±0.089`, `-0.054±0.074`, `-0.088±0.079` eV. Eq. (A.1) labels `0.14208` as $\omega_{bc}$. | **No precision gain**: PR4 `CamSpec` ($-0.1129^{+0.0904}_{-0.0841}$ eV, $1.69\sigma$) is no tighter than Eqs. 11–14. **New**: FD $r_s$ fit; Eq. (A.1) `-0.0339` eV (`-0.0352` verbatim) trap; FTC pulls (6/7 neg, `LRG2`+`LRG3+ELG1` 70.9%), jackknife, 99.2% $D_V/r_d$ share, $z<0.8$/$z>0.8$ shells, SDSS `+0.0254` eV, DE pivot $z_p=0.826$. |
| **Split channels & $\tau$ (`2610.20977`, `2504.16932`, `2608.31136`)** | Ge+26: $m_\nu^{\rm geo}=-0.07\pm 0.10$, $m_\nu^{\rm growth}=-0.13^{+0.10}_{-0.12}$, $\Delta=+0.07\pm 0.17$ eV; Sailer+25 $\partial\Omega_m/\partial\tau\approx -0.505$; SPT-3G GMV $<0.067\to 0.075$ eV. | **Theorems 1–2** prove $\rho_{\rm gg}<0$, $\mathcal{A}>1$, $\mathbf{B}_4$ shielding (`4.46x`–`9.57x`), $A_{\rm 2pt}$ flip $\tau_4^*$. Rounded-error inversion gives an **estimate** $\hat\rho_{\rm gg}=-0.309$ with wide uncertainty (`[-0.530,-0.123]` pure 2-dec; `[-0.697,-0.022]` w/ asym.; not an exact proof), $\bar\chi^2(0)=1.51\sigma$, 8-param Fisher (low-$\ell$ $\tau$ drives $>85\%$ of $\mathcal{A}-1$). |
| **Mechanisms & decay (`2504.01669`, `2112.13862`)** | Individual tests of $w_0 w_a,\tau,A_L,\Omega_k$, DDM (`2503.14470` Eqs. 15–17), CosmoVerse review. | Noiseless Q-III/Q-II map; **proved** energy sandwich ($\forall\Gamma>0$); **small-$\Gamma$ proof** ($c_{\rm geo}/c_{\rm growth}=3.058$); **12-rate check** ($\Gamma/H_0\in[0.01,3000]$) of $m_\nu^{\rm geo,eff}<m_\nu^{\rm growth,eff}$. |
| **Bayes vs FC (`2503.14744`, `2507.12401`, `2407.13831`)** | 95% bounds (`<0.053` FC vs `<0.0642` eV Bayes in $\Lambda$CDM; `0.177` vs `0.163` eV in $w_0 w_a$). | **Theorem 3** proves ordering & $2\ln(1/\alpha)/z_{1-\alpha}^2$ for CL $>50\%$ ($\le 50\%$ breakdown); matches 18 profile rows ($\le 0.0011$ eV FC, $\le 4.0\%$ Bayes): **24.1% Bayes (37.8% FC)** DESI DR2 `CamSpec`, **23%–32% (36%–50% FC)** no-SN $\Lambda$CDM (`16%`–`32%` w/ P+), **3.4%** $w_0 w_a$+DESY5, zero for $w_0 w_a$ ($\mu_0>0$). |

*Earlier submissions*: Builds on **#11822** (prior PC-006048 version, updated for revision round 2).
```

### `### Claim`
```text
partial result
```

### `### Result` (3,179 chars — under 3,500-char cap)
```markdown
We establish a **partial result** on **PC-006048** combining three proved theorems (linear multi-channel degeneracy, decaying-neutrino energy-density bounds, and bounded-Gaussian Feldman–Cousins vs Bayesian upper limits for CL $>50\%$) with compressed-prior fits, an 8-parameter Fisher model, and noiseless projections. Because compressed CMB priors and noiseless projections omit full-likelihood perturbation correlations, these results diagnose the tension without resolving it observationally.

1. **DESI DR2 geometry & Eq. (A.1) trap:** Fitting 13 DESI DR2 BAO points (`2503.14738` T4) with the PR4 `CamSpec` Early-$\Lambda$CDM prior (`2302.12911`; Eq. A.2) via a Fermi–Dirac $r_s$ engine ($\le 0.0085\%$ vs 7 CAMB benchmarks) gives $\hat m_\nu^{\rm geo}=-0.1129^{+0.0904}_{-0.0841}$ eV ($1.69\sigma$ vs NO)—no tighter than Lynch & Knox (`2503.14470` Eqs. 11–14: `-0.123±0.081`, `-0.017±0.089`, `-0.054±0.074`, `-0.088±0.079` eV). New: Eq. (A.1) prints `omegamh2=0.14208` as $\omega_{bc}$ (true `0.141434`), biasing fits by `-0.0339` eV (`-0.0352` verbatim); 100% FTC pulls (6/7 neg; `LRG2`+`LRG3+ELG1` 70.9%), jackknife `[-0.137,-0.080]` eV, 99.2% $D_V/r_d$ share, $z<0.8$/$z>0.8$ shells (`-0.1064`/`-0.1229` eV), SDSS `+0.0254` eV, DE pivot $z_p=0.826$ ($w_0 w_a$ bias `-0.142` to `-0.208` eV).
2. **Multi-channel theory & $\rho_{\rm gg}$:** Theorem 1 proves $\rho_{\rm gg}<0$, locking $\mathcal{A}>1$, and $\chi^2_{\rm 2D}=\chi^2_{\rm lock}+\chi^2_\Delta$ ($\alpha_{\rm geo}=0.5613$). Inverting Ge+26 (`2610.20977` Eqs. 9–10) yields an estimate $\hat\rho_{\rm gg}=-0.309$ with wide rounding uncertainty (`[-0.530,-0.123]` pure 2-dec; `[-0.697,-0.022]` w/ asym.; $\bar\chi^2(0)=1.51\sigma$). Theorem 2 derives $\mathbf{B}_4$ (`4.46x`–`9.57x` $\omega_{cb}$-shielding, `2504.16932` vs `2610.20977`; $A_{\rm 2pt}$ flip $\tau_4^*$, `2608.31136` GMV); an 8-param Fisher test shows dropping low-$\ell$ $\tau$ cuts $|\rho_{\rm gg}|$ by `3.4x` and $(\mathcal{A}-1)$ by 86%.
3. **Quadrant map & decaying $\nu$:** Growth-ODE projections place $w_0 w_a,\tau,A_{\rm recon}$ in Q-III vs DDM (`2503.14470` Eqs. 15–16), $\Omega_k,A_{\rm 2pt}>\tau_4^*$ in Q-II. In `2112.13862`, we prove $\rho_{\nu_3,\rm rel}<\bar\rho_{\nu_3}+\bar\rho_D<\bar\rho_{\nu_3,\rm stable}$ ($\forall\Gamma>0$), prove perturbatively ($c_{\rm geo}/c_{\rm growth}=3.058$) $m_\nu^{\rm geo,eff}<m_\nu^{\rm growth,eff}$ for small $\Gamma>0$, and check 12 rates $\Gamma/H_0\in[0.01,3000]$ (ratio `1.0002`–`3.0181`).
4. **Theorem 3 (CL $>50\%$) & profile deconvolution:** For $1-\alpha\in(1/2,1)$, $u_{\rm FC}$ crosses $u_B$ uniquely at $x_*=0$ ($u_{\rm FC}<u_B$ for $x<0$, limit $2\ln(1/\alpha)/z_{1-\alpha}^2=2.21451$ at 95%), failing for CL $\le 50\%$. Across 18 profile rows (`2503.14744` T3, `2507.12401` T2, `2407.13831` T2–3) matching $\mathrm{FC}_{95}$ to $\le 0.0011$ eV and $B_{95}$ to $\le 4.0\%$ (withdrawing the effective-mass `31%`–`52%` claim), compression is **24.1% Bayes (37.8% FC)** for DESI DR2 `CamSpec` (`0.0639`/`0.0642`, `0.0524`/`0.053` eV), **23%–32% (36%–50% FC)** no-SN $\Lambda$CDM (`16%`–`32%` w/ P+), **3.4% (5.2% FC)** for $w_0 w_a$+DESY5, and zero ($\mu_0>0$) for $w_0 w_a$ DESI DR2+CMB.
```

### `PC-006048/README.md`
Replace `PC-006048/README.md` in `TianyuCodings/physics-commons-solutions` verbatim with `submission/PC-006048/README.md` (which mirrors the revised `partial result`, updated compression numbers, updated $\rho_{\rm gg}$ and neutrino-decay qualifications, and exact `python3 -I -W error verify.py` reproduction command, with zero stale round-0/round-1 claims).
