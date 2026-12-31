# Revision Summary for PC-000496 (Issue #12594)

This revision addresses all three numbered reviewer requests on GitHub issue #12594 and incorporates additional source-audit corrections discovered by re-inspecting every cited primary document and vector plot directly. All updated numbers are reproduced offline by `verify.py` (exit 0 under `python3 -I -B -W error`).

---

## Request 1: Correct the orientation-hardness claim and report slip-set dependence

**Reviewer request**: Correct the orientation-hardness claim because the CP and DFT sets in `verify_output.txt` give $\langle 201\rangle$, $\langle 311\rangle$, $\langle 100\rangle$, and $\langle 101\rangle$ lower yield stress than $\langle 102\rangle$, place $\langle 110\rangle$ only fourth hardest of the 11 directions listed, and (CP) give $\langle 110\rangle$ nearly the same yield strain as $\langle 102\rangle$; the stated ordering relied on the auxiliary 24-system short-Burgers-vector set selected from Weinberger p. 18.

**What changed**:
- **Withdrew the general orientation-hardness ordering claim** everywhere (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`).
- **Reported the full side-by-side yield stress $\bar\sigma_y/\tau_0$, hardness rank (1–11), and yield strain $\varepsilon_y^*=\varepsilon_y/(10^{-3}\tau_0/\text{GPa})$ across all four equal-CRSS slip sets** constructible from Weinberger (2013) p. 18: CP (30 systems), DFT (30 systems, unweighted equal-CRSS evaluation), All-12 Yang & Li (50 systems), and the auxiliary 24-system short-Burgers-vector subset (now explicitly identified as our own unweighted geometric selection, *not* an independently calibrated literature CRSS model).
- **Old vs. new reporting**:
  - *Old claim*: "$\langle 001\rangle$ and $\langle 110\rangle$ are plastically hardest, whereas $\langle 102\rangle$, $\langle 101\rangle$, $\langle 201\rangle$, and $\langle 311\rangle$ are softest... $\langle 102\rangle$ also has the minimum yield strain ($21.76$)."
  - *Revised numbers & finding*:
    - Under **CP (30)** and **DFT (30)**, $\langle 201\rangle$ ($1.428$), $\langle 311\rangle$ ($1.618$), $\langle 100\rangle$ ($1.650$), and $\langle 101\rangle$ ($1.672$) all have strictly lower yield stress $\bar\sigma_y/\tau_0$ than $\langle 102\rangle$ ($1.719$ in CP, rank 7; $1.958$ in DFT, rank 5).
    - Under **CP** and **DFT**, $\langle 110\rangle$ ($\bar\sigma_y/\tau_0 = 2.042$) ranks only **4th hardest** of the 11 directions (below $\langle 001\rangle$, $\langle 321\rangle$ in CP / $\langle 111\rangle$ in DFT, and $\langle 221\rangle$).
    - In yield strain $\varepsilon_y^*$, **CP** gives $\langle 110\rangle = 22.35$ vs. $\langle 102\rangle = 21.76$ (within $+2.73\%$), and **DFT** (previously omitted from the yield-strain printout) places $\langle 110\rangle = 22.35$ at **rank 11 (lowest of all 11 directions)**, softer in strain than $\langle 102\rangle = 24.79$ (rank 7).
    - Only the auxiliary 24-system short-$b$ subset yields $\langle 110\rangle$ at rank 2 ($3.099$, $\varepsilon_y^*=33.92$) and $\langle 102\rangle$ at rank 11 ($1.719$, $\varepsilon_y^*=21.76$), because omitting families #3 $(100)[010]$ and #5 $(101)[\bar{1}01]$ removes the primary active slip systems for $\langle 110\rangle, \langle 201\rangle, \langle 311\rangle, \langle 100\rangle, \langle 101\rangle$.
    - Isolated what **is** robust across all four equal-CRSS sets: the universal biaxial Schmid bound Eqs. (7a)–(7b) ($|M^*|\le 0.500$, $|M^*_{\rm iso, F}|\le 0.3536$), $\langle 001\rangle$ as #1 hardest in yield stress ($2.377$ CP/DFT/All-12; $3.163$ short-$b$, reversing Weinberger Ch. 5), and $\langle 100\rangle$ as #1 highest in yield strain ($30.85$ CP/DFT/All-12; $40.97$ short-$b$, due to low $M_{\rm exact}=53.47\text{ GPa}$).
- Added explicit `assert` checks in `verify.py` verifying every one of these CP/DFT rank and inequality properties.

---

## Request 2: Withdraw/requalify experimental matches and fix the Lin et al. reference

**Reviewer request**: Withdraw or requalify the claimed experimental matches to Lin et al. (2025) (whose whiskering control has $\langle 221\rangle$-textured Sn, no softer than $\langle 110\rangle$ under CP/DFT, and whose authors point to Cu–Sn intermetallic formation) and `SAND2012-0519` Sec. 4 (Figs. 4.6–4.8, reporting no simple correlation and including Sample 16 with slight $\langle 102\rangle$ film clustering and no whiskers from those grains); fix the Lin reference.

**What changed**:
- **Fixed the Lin et al. (2025) reference** everywhere (`## Derivation`, `## Sources`, `## Comparison with known results`):
  - *Old (incorrect)*: `Y.-S. Lin, C.-L. Lu, Y.-C. Hu, K.-N. Tu, C. Chen, "Suppression of tin whisker growth by controlling the texture of tin films using <100> and <111> nanotwinned copper substrates"`.
  - *New (verified verbatim from publisher PDF)*: **H.-W. Lin, J.-L. Lu, C.-C. Hu, K. N. Tu, and C. Chen**, *"To suppress tin whisker growth by using (100)-oriented copper"*, *J. Mater. Res. Technol.* **35**, 3217–3225 (2025), DOI `10.1016/j.jmrt.2025.02.021`.
- **Withdrew the claimed experimental match to Lin et al. (2025)**: Explicitly reported that Lin et al.'s whiskering control on RO-Cu has a moderate $\langle 221\rangle$ Sn texture (Figs. 5a, 8a), which has virtually the same $M_{\rm exact}$ as $\langle 110\rangle$ ($90.58$ vs. $91.37\text{ GPa}$, $-0.86\%$) and is *no softer* (marginally harder) than $\langle 110\rangle$ under both published slip sets (CP: $\bar\sigma_y/\tau_0 = 2.078$ vs. $2.042$, $\varepsilon_y^* = 22.94$ vs. $22.35$; DFT: $\bar\sigma_y/\tau_0 = 2.103$ vs. $2.042$, $\varepsilon_y^* = 23.22$ vs. $22.35$). Concluded explicitly that single-grain Sn elastic-plastic anisotropy does *not* explain Lin et al.'s suppression, supporting the authors' attribution to interfacial $\text{Cu}_6\text{Sn}_5$ IMC morphology (uniform flat IMC on $\langle 100\rangle$-Cu and dispersed small GB IMCs on $\langle 111\rangle$-Cu vs. coarse wedge-shaped GB IMCs on RO-Cu), Cu grain size, and Sn LAGB fraction (Fig. 7).
- **Withdrew the claimed experimental match to `SAND2012-0519` Fig. 4.6**: Explicitly reported the full Sec. 4 findings across Figs. 4.6–4.8 (pp. 71–75), highlighting that while Sample 56 (weak $\langle 110\rangle$ texture, Fig. 4.6) shows some $\langle 001\rangle$ parent-grain clustering near $\langle 102\rangle$, **Sample 16** (Fig. 4.7) exhibits slight $\langle 102\rangle$ clustering in its film texture with **no whiskers from those $\langle 102\rangle$ grains**, and **Sample 67** (Fig. 4.8) has randomly distributed parent grains including near $\langle 101\rangle$ and $\langle 110\rangle$. Concluded transparently (in agreement with Susan et al. pp. 75, 83–84 and Pei et al. 2016) that there is no simple single-grain texture rule selecting whisker parent grains.

---

## Request 3: Reclassify $p(\theta)=3\sin^2\theta\cos\theta$ as an assumed empirical weighting and address Eq. (8)'s threshold window

**Reviewer request**: Describe $p(\theta)=3\sin^2\theta\cos\theta$ as an assumed empirical weighting rather than a zero-parameter prediction of the chevron mechanics (including in the claim), since the equilibrium equations do not imply site selection proportional to shear traction and Eq. (10) drops the threshold window of Eq. (8), or else derive it from a stated nucleation/growth model.

**What changed**:
- **Removed all claims that $p(\theta)=3\sin^2\theta\cos\theta$ is a "zero-parameter prediction of chevron mechanics"** everywhere (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`). It is now explicitly described throughout as an **assumed empirical shear-traction weighting** of the 3D isotropic solid-angle prior $\sin\theta$.
- **Explicitly addressed the Eq. (8) threshold window and tested threshold-consistent models in `verify.py`**:
  - *Uniform deterministic Eq. (8) cutoff*: Explicitly showed that a single deterministic sliding threshold $\tau_s^{\rm init}>0$ restricts angles to $(\theta_{\min},\frac{\pi}{2}-\theta_{\min})$, which is **immediately falsified** for any $\theta_{\min}\ge 5^\circ$ because `SAND2012-0519` Fig. 2.10 ($N=153$) contains $1$ whisker in $[5^\circ,10^\circ]$ and $3$ in $[85^\circ,90^\circ]$ (zero likelihood / $\chi^2=\infty$), while $\theta_{\min}=0$ gives unweighted $\sin\theta$ ($\chi^2=43.46/14, p=10^{-4}$).
  - *Explicit stochastic-threshold Eq. (8) connection*: Showed that introducing boundary-to-boundary threshold heterogeneity with CDF $G(\tau)=P(\tau_s^{\rm init}<\tau)$ preserves Eq. (8) locally as $P_{\rm init}(\theta)=G(\frac{1}{2}\sigma_0\sin 2\theta)$ on $(0,\pi/2)$:
    - 1-parameter exponential threshold $G(\tau)=1-e^{-\tau/\bar\tau}$ ($\kappa=\sigma_0/(2\bar\tau)$): recovers Eq. (10) as $\kappa\to 0^+$; MLE on Fig. 2.10 gives $\hat\kappa=0.419$, $\chi^2=15.65/12$ ($p=0.2077$), $\Delta\text{AIC}=+1.73$ vs. Eq. (10).
    - 1-parameter Weibull weak-tail $G(\tau)\propto\tau^\gamma$: recovers Eq. (10) specifically for the assumed linear-tail special case $\gamma=1$; MLE gives $\hat\gamma=0.843\pm 0.193$ (95% CI $[0.465,1.222]$, LRT vs. $\gamma=1$: $p=0.4316$, $\Delta\text{AIC}=+1.38$) on Fig. 2.10, and $\hat\gamma=0.837\pm 0.242$ (95% CI $[0.363,1.310]$, LRT $p=0.5131$) on the 3-sample subset Fig. 4.9.
  - Emphasized transparently that because the weak-tail threshold distribution $G(\tau)$ is unmeasured and not implied by continuum mechanics, Eq. (10) remains an **assumed empirical weighting** (equivalently the $\gamma=1$/$\kappa\to 0^+$ weak-tail ansatz).
  - Computed explicit Eq. (9) steady-state upper angle cutoffs ($\theta_{\max}=87.71^\circ, 84.28^\circ, 78.58^\circ$ for $\tau_s^{\rm dyn}/\sigma_0 = f_{\rm cap}/(\sigma_0 d_g) = 0.02, 0.05, 0.10$).
  - Corrected the wording for `SAND2012-0519` Fig. 4.9 ($N=97$): described honestly as a **3-sample EBSD subset** of Fig. 2.10, *not* an "independent validation."

---

## Additional Proactive Source-Audit Fixes

1. **Vianco et al. (2015) Table 1 cell-count correction**: Directly inspecting the extracted PDF table images (`Table 1` and `Table 2`) revealed that the previous `verify.py` misread the `1.0 µm` row of Table 1 as `[1, 3, 1, 3, 1]` (`9/14` overall, `5/8` at $T\ge 100^\circ\text{C}$), whereas the actual image shows `[1, 2, 1, 2, 1]` (`7/14` overall, `4/8` at $T\ge 100^\circ\text{C}$; `C` is red at $60^\circ\text{C}$ and $120^\circ\text{C}$). Updated both `verify.py` and `SOLUTION.md`, and replaced the unused overlapping-category Fisher calls with valid specimen-level Fisher tests for both hillocks ($p=1.032\times 10^{-4}$ for $0.5$ vs. $1.0\ \mu\text{m}$; $p=0.0286$ vs. $4.9\ \mu\text{m}$) and long whiskers ($p=0.0144$ for $0.5$ vs. $1.0\ \mu\text{m}$; $p=0.0022$ vs. $4.9\ \mu\text{m}$).
2. **Removed broken OSTI link / unverified subset (`Michael et al. 2014`) & unused sources**: The previous `SOLUTION.md` cited `https://www.osti.gov/servlets/purl/1239892` for `Michael et al. 2014 (SAND2014-16904PE)`, which resolves to an unrelated PHEV paper; removed it (and its $N=102$ subset of `SAND2012-0519`) along with unused secondary citations, retaining strictly the 12 directly opened and verified sources. Added the complete 12-direction low-index ($u,v,w\le 2$) $\mathcal{E}_{\rm line}$ ranking confirming that the 4 dominant axes of `SAND2012-0519` Fig. 4.5 ($N=134$, $\rho=-0.9550, p=0.0008$) are the four lowest and $\langle 110\rangle$ ranks #7.
3. **Fixed Panashchenko (2012) URL**: Corrected the broken URL `2012-Panashchenko-IPC-presentation.pdf` (HTTP 404) to the working NASA NEPP URL `2012-Panashchenko-IPC-Art-of-Metal-Whisker-Appreciation.pdf` (Slide 53 plots directly verified).
4. **Hektor et al. (2019) radial convention sensitivity**: Reported both $R-r_0=4\ \mu\text{m}$ ($\dot{L}=2.65\ \mu\text{m/day}$, Tu ratio $1.538$) and $R=4\ \mu\text{m}$ from whisker center ($\dot{L}=6.08\ \mu\text{m/day}$, Tu ratio $1.732$).
5. **Tightened mathematical proofs**: Added the explicit convex-combination proof of the universal Schmid bound Eq. (7a) and the explicit IFR + Mills-ratio proof of the truncated-normal variance bound Eq. (14).
