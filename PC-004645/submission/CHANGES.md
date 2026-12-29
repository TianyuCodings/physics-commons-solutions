# Changes in Response to Review of Issue #11794 (PC-004645)

This revision addresses every reviewer request on issue `#11794` and corrects additional literature and equation-of-state (EOS) discrepancies found during full-text source auditing.

---

## Response to Numbered Reviewer Requests

### Request 1: Withdraw ill-posed / conditionally-well-defined claims about the thermodynamic-limit-first prescription
> *"1. Please withdraw the claim (in the title, Result item 1 and 'Which open part') that the thermodynamic-limit-first prescription is ill-posed or only conditionally well-defined, because the PC-4645 statement already restricts preparation to the homogeneous amorphous branch, so AlB2 and FCC crystal states do not answer that question and can appear only as a side remark about the unrestricted model."*

- **Old claim (withdrawn):**
  - Title claimed the $N \to \infty$-first prescription is *"ill-posed"* due to $\text{AlB}_2$ crystal packing ($0.782 > \phi_{\text{FCC}}$).
  - `## Result` item 1 claimed *"Conditional well-posedness of the $N\to\infty$-first prescription in $d=3$ ($\text{AlB}_2$ Stoichiometric Resonance Theorem)"* and asserted that the prescription does not define $\phi_{\text{GCP}}$ in an unconstrained limit and is only conditionally well-defined.
  - `## Which open part` claimed progress on **(Q1)** via the $\text{AlB}_2$ construction.
- **Revised text:**
  - **Title** changed to focus solely on the continuous-polydispersity 1RSB replica and Franz–Parisi state-following model estimates for $\phi_{\text{GCP}}$.
  - **`## Result` item 1** explicitly recognizes that PC-004645 already restricts preparation to the homogeneous amorphous branch, states directly that **this submission does not prove or disprove (Q1)** on that restricted branch, and identifies the genuine open questions *within the homogeneous amorphous branch itself* (existence vs. avoidance of a sharp Kauzmann endpoint $\phi_K$ in $d=3$, and Gardner/full-RSB or protocol spread during isotropic compression).
  - **`## Which open part`** states plainly that **(Q1) remains open** and limits our contribution to model-dependent estimates for **(Q2)**.
  - **$\text{AlB}_2$ and FCC crystal states** have been moved entirely to a clearly labeled **side remark on the unrestricted equilibrium model** (`## Result` item 3 and `## Derivation` Sec. 5), noting explicitly that they illustrate why the problem statement's restriction to the homogeneous amorphous branch is physically needed and do not answer (Q1).

---

### Request 2: Reframe $\phi_{\text{GCP}} \ge 0.700$ and $[0.707, 0.724]$, $[0.7015, 0.7358]$ as model-dependent estimates with explicit assumptions
> *"2. Please present phi_GCP >= 0.700 and the ranges [0.707, 0.724] and [0.7015, 0.7358] as model-dependent estimates with their assumptions, not as a lower bound and controlled bounds, since 0.700 rests on the largest simulated jamming density (about 0.7) plus assumed monotonicity and endpoint, and the ranges depend on the chosen equations of state, the 1RSB and cage-variance choices, the value of phi_K and a tangent inequality checked only numerically within your approximate glass equation of state."*

- **Old claims (narrowed / reframed):**
  - `phi_GCP >= 0.700` was presented as an *"Empirical / monotonicity lower bound"*.
  - `[0.707, 0.724]` (at $\phi_K = 0.680$) and `[0.7015, 0.7358]` (self-consistent) were presented as *"Controlled RFOT / Kauzmann-endpoint brackets"* and *"controlled quantitative bounds"*.
  - $\phi_j^{\text{FV}}(\phi_{\text{eq}}; f_r)$ was presented as a proved *"conditional Salsburg–Wood tangent upper bound"*.
- **Revised presentation (every value explicitly framed as a model-dependent estimate):**
  - **Simulation extrapolation reference ($\approx 0.697\text{--}0.700$, previously `>= 0.700`):** Reframed as a model- and assumption-dependent extrapolation reference floor, quoting the exact published simulation values — thermodynamic-limit FSS $\phi_J^\infty(0.635) = 0.68548(2)$ (Ozawa et al., 2017) and $\varphi_{\text{IJ}}^\infty(0.643) = 0.690(1)$ (Jin & Yoshino, 2021), plus $N=1000$ $\phi_j(0.655) = 0.697(1)$ (Berthier et al., 2016 PNAS; Ozawa et al., 2017, rounded to $\simeq 0.7$ in text; $0.695$ in Jin & Yoshino, 2021) — and explicitly listing all four unproved assumptions (finite-size shift from $N=1000$ to $N\to\infty$, monotonicity above $\phi_{\text{eq}}=0.655$, existence of an endpoint $\phi_{\text{end}} > 0.655$, and protocol consistency).
  - **Model-dependent Kauzmann-endpoint estimates (previously "controlled bounds"):**
    - Removed all claims of "lower bound", "upper bound", and "controlled bounds" throughout [SOLUTION.md](file:///workspace/submission/PC-004645/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-004645/verify.py).
    - Added the published empirical swap-MC liquid EOS (`modBMCSL` from Berthier et al., 2016 PNAS & 2017 PNAS) alongside analytic `BMCSL` ($c_3=0.50$) and `PY-comp` ($c_3=0.75$), and also added the Ozawa–Parisi–Berthier (2018) generalized Frenkel–Ladd extrapolation ($Z_K \approx 41.45$, $\phi_K \approx 0.6688$ under `modBMCSL`) and Jin & Yoshino's empirical linear J-line fit ($\varphi_{\text{IJ}} = 0.51\,\varphi_{\text{eq}} + 0.36$) for transparent comparison.
    - **Old vs. new model-dependent estimate ranges:**
      - At Berthier et al. (2017) $\phi_K = 0.680$: analytic BMCSL–PY-c remains $[0.70706, 0.72429]$ (`[0.707, 0.724]`), extending to **$[0.707, 0.728]$** (`[0.71501, 0.72848]` under `modBMCSL`) when the lower-pressure empirical swap-MC EOS fit is included (with linear J-line extrapolation giving $0.7068$).
      - At Ozawa, Parisi, & Berthier (2018) $Z_K = 41.45$ ($\phi_K = 0.66879$, `modBMCSL`): **$[0.70648, 0.72097]$** (linear J-line extrapolation: $0.7011$).
      - Self-consistent 1RSB + KL ($\sigma_D^2 \in [\frac{4}{3}A, 4A]$): analytic BMCSL–PY-c remains $[0.70146, 0.73575]$ (`[0.7015, 0.7358]`), and including `modBMCSL` ($\phi_K^{\text{KL}} \in [0.67916, 0.69139]$, $\phi_{\text{GCP}} \in [0.71436, 0.73667]$) yields **$[0.7015, 0.7367]$**.
    - Explicitly itemized **all six model assumptions** behind every estimate: (i) existence and value of $\phi_K$, (ii) liquid EOS choice and extrapolation above $\phi_{\text{eq}}=0.655$, (iii) small-cage Gaussian 1RSB two-body approximation, (iv) omission of full-RSB / Gardner phase corrections between $\phi_G(\phi_{\text{eq}})$ and $\phi_j(\phi_{\text{eq}})$ (quoting $\phi_G$ from Berthier et al., 2016 PNAS Table 1 and noting our 1RSB J-line slope $0.649$ vs. simulated slope $0.543$), (v) cage-variance and KL diameter-variance choices, and (vi) the fact that the free-volume tangent inequality is checked **only numerically within the approximate scalar 1RSB glass EOS** (at $f_r = 0$, whereas nonzero rattlers $f_r = 0.05\text{--}0.10$ lower $\phi_j^{\text{FV}}$ by $\sim 0.002\text{--}0.005$).

---

### Request 3: Construct and check one single 900-sphere periodic packing OR withdraw that certificate
> *"3. Please either construct and check one periodic packing that actually contains the 900 spheres or withdraw that certificate, because verify.py checks separate small AlB2 supercells, adds their volumes, and assigns the FCC part a volume without any sphere positions."*

- **Action taken:** **Withdrawn the $N = 900$ certificate completely** from both [SOLUTION.md](file:///workspace/submission/PC-004645/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-004645/verify.py).
- **Reason:** The previous script summed unit-cell volumes of 50 separate small $\text{AlB}_2$ supercells plus an unpositioned FCC volume formula without placing all 900 spheres in one periodic box. Moreover, binning $N = 900$ exact quantile spheres into $n_{\text{bins}} \le 15$ uniform crystal sub-blocks already drops even the zero-interface idealized volume-sum density below $\phi_{\text{FCC}}$ ($\le 0.74037$), while finer binning produces tiny grains with non-negligible inter-grain interface volume inside a single periodic box.
- **What is retained in the unrestricted-model side remark:** Only genuine single-box periodic checks—one explicit $3\times 3\times 3$ periodic $\text{AlB}_2^*$ supercell ($N = 81$ spheres, all 3,240 pairs across 27 periodic images checked, $\min r_{ij}/D_{ij} = 1.000000000000000$, $\phi_{\text{AlB}_2}^* = 0.7821117798$) and one explicit $3\times 3\times 3$ periodic FCC supercell ($N = 108$ spheres, all 5,778 pairs across 27 periodic images checked, $\min r_{ij}/D_{ij} = 1.000000000000000$, $\phi_{\text{FCC}} = 0.7404804897$)—together with the continuum thermodynamic-limit ($N \to \infty$) fixed-$P(D)$ phase-separated coexistence integral $\phi_{\text{cryst}}^{\text{AlB}_2 + \text{FCC}} = 0.7618426824$ (attained asymptotically in single periodic boxes by partitioning into $K \sim N^{1/4}$ macroscopic grains so both binning and interfacial losses vanish as $O(N^{-1/4})$).

---

## Additional Audit Corrections Made Beyond the Three Requests

1. **Corrected reversed EOS sign claim:** Previous `SOLUTION.md` (line 148) incorrectly asserted that the 3D fluid pressure slightly *exceeds* BMCSL at high density. Direct inspection of Berthier et al. (2016 PRL, `arXiv:1511.06182`) and Berthier et al. (2017 PNAS, `arXiv:1704.08257`, Table S2) confirms the opposite: $Z_{\text{sim}}(\phi) < Z_{\text{BMCSL}}(\phi)$ for $\phi \ge 0.630$ ($37.6$ vs. $38.72$ at $\phi = 0.655$), well described by `modBMCSL` ($\max |Z_{\text{modBMCSL}} - Z_{\text{sim}}| = 0.38$). We added `modBMCSL` throughout [verify.py](file:///workspace/submission/PC-004645/verify.py) and [SOLUTION.md](file:///workspace/submission/PC-004645/SOLUTION.md).
2. **Expanded J-line benchmarks & added binary 1RSB validation:** Added all six published $(\phi_{\text{eq}}, \phi_j, \phi_G)$ points from Berthier et al. (2016 PNAS, `arXiv:1511.04201`, Table 1), the thermodynamic-limit FSS benchmark $\phi_J^\infty(0.635) = 0.68548(2)$ from Ozawa et al. (2017, `arXiv:1705.10156`), and an explicit $M=2$ binary benchmark check against Biazzo et al. (2009, `arXiv:0903.5099`, Appendix) agreeing to $\le 1.7 \times 10^{-14}$.
3. **Fixed citation errors and prior-submission record:**
   - Corrected Rainone et al. (2015 PRL) arXiv ID from erroneous `arXiv:1411.0938` (which is Mariani, Parisi, & Rainone 2014) to the verified **`arXiv:1411.0826`** (and added Rainone & Urbani 2016, `arXiv:1512.00341`).
   - Corrected Kim & Ikeda (`arXiv:2405.07416`) first author initial from `S. Kim` to **`H. Kim`** (Hyonggi Kim) and removed the unverified journal venue.
   - Updated `## Comparison with known results` to cite the accepted prior Physics Commons submission **Issue #7327** (<https://github.com/OpenRSI-Foundation/physics-commons/issues/7327>) instead of reporting none found.
   - Restricted `## Sources` strictly to the 20 full-text arXiv papers and GitHub issue `#7327` directly downloaded and opened in full.
