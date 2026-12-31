# PC-000029: Localized Scalar Collapse and a Boundary-Reaching Singularity in AdS₄

This directory contains the revised submission (Revision Round 1 for GitHub issue #11844) resolving the spherical boundary-reaching spacelike crunch mechanism posed in **Hertog–Horowitz–Maeda (`gr-qc/0405050`, p. 4)** in the negative whenever the positive-energy theorem (PET) holds under standard Dirichlet boundary conditions.

## Contents

- [`SOLUTION.md`](SOLUTION.md): Complete write-up with all seven required sections (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`), full proofs of Theorems 1–3 and Corollary 1.1, and convergence-tested $1+1$D PDE verification.
- [`verify.py`](verify.py): Self-contained Python 3 verification script (standard library, `numpy`, and `scipy` only; no network) reproducing every numerical threshold, analytic identity, constructive negative-mass data set, flat-core obstruction bound, and PDE convergence study.
- [`CHANGES.md`](CHANGES.md): Point-by-point response to Revision Round 1 reviewer comments on GitHub issue #11844, old-vs-new numerical comparison, and ready-to-paste updated GitHub issue fields.

## Summary of Results

For four-dimensional Einstein gravity minimally coupled to a single real scalar $\phi$ with any $C^2$ bounded-below double-well potential $V(\phi)$ having global minimum $\phi_0$ ($V(\phi_0) = -3V_0 < 0$) and local minimum $\phi_1 > \phi_0$ ($V(\phi_1) = -3V_1 = -3/L^2 \in (-3V_0, 0)$, $V''(\phi_1) = m^2 > 0$) under standard Dirichlet boundary conditions ($\phi - \phi_1 = O(r^{-\Delta_+})$, $\Delta_+ > 3$):

1. **Theorem 1 (Constructive Necessity Proof, $C^1$ Weak Fake Superpotential Form, and Explicit Negative-Mass Data)**: The single-scalar equivalence between the PET and superpotential representability was stated earlier by **Townsend** (Phys. Lett. B **148** (1984) 55; see also **Boucher**, Nucl. Phys. B **242** (1984) 282), as reported in **Skenderis–Townsend** (`hep-th/9909070`) and **Hertog** (`gr-qc/0608075`, Sec. 2–3), while **Folkestad** (`arXiv:2502.01723`, Sec. 3) noted that a proof of necessity remained absent. We do not present the single-scalar equivalence itself as new; under our $C^2$ double-well hypotheses with standard Dirichlet BCs, Theorem 1 adds:
   - a self-contained **constructive necessity proof** showing that even the *compactly supported* regular ($F > 0$) spherical time-symmetric PET forces the maximal $\Delta_+$-branch $P_+(\phi)$ to reach $\phi_0$ without folding (implying the full non-spherical PET via Boucher–Townsend / weak fake superpotentials `arXiv:2611.21722` Sec. 3.2);
   - the **global $C^1$ weak fake superpotential** form ($C^2$ at $\phi_1$, flat extension $P \equiv \sqrt{V_0}$ for $\phi \le \phi_0$ at criticality);
   - **explicit smooth, compactly supported, regular ($F > 0$) negative-mass initial data** $M[\phi_R] = -c R^3 + O(R) \to -\infty$ whenever $P_+$ folds (demonstrated at HHM's published $\alpha = 45.928$ and at Engelhardt–Nally's nontachyonic 2-instanton KKLT point $Z = 2\times 10^{-7}$);
   - exact **analytic equivalence with HHM's scale-invariant functional** (`gr-qc/0307102`), proving Hertog's numerical observation (`gr-qc/0608075` fn. 7).
   - **Corollary 1.1**: At criticality, the BPS flow is an exact first integral of HHM/Garfinkle's variational ODE, identifying Garfinkle's $\beta = (\sqrt{409}-3)/2$ as $-\Delta_-(\phi_0)$, sharpening HHM's critical barrier parameter from $45.928$ to $\alpha_c = 45.927189504456\ldots$, and proving the universal non-asymptotic bound $M \ge c(\delta) R_c^3$ for smooth (non-time-symmetric) spherical data with $\phi \in [\phi_0 + \delta, \phi_1 - \delta]$ on $[0, R_c]$, refuting `gr-qc/0405050` p. 4.

2. **Theorem 2 (Double-Null Calibration, Dynamical Penrose Inequality, Exterior DEC Confinement)**: For arbitrary smooth finite-energy non-time-symmetric spherical data ($\nu|_{\Sigma_0} < 0$), $P$ yields a monotone double-null calibration in $\mathcal{R} \cup \mathcal{A}$, proving $\mu \le M$ on $\overline{J^-(\mathcal{I})} \cap \mathcal{Q}^+$, the dynamical outermost apparent-horizon Penrose inequality $r \le r_{\rm SAdS}(M)$, the exact cancellation bound $e^{H_\infty} \le K_0(R_0) \to V_0/V_1$, and uniform exterior DEC-basin confinement $|\phi - \phi_1| \le C_2 r^{-3/2}$ on $\{r \ge R_{\rm DEC}\}$.

3. **Theorem 3 (Exclusion of Spherical Boundary-Reaching Spacelike Crunches & Event-Horizon PI)**: Combining Theorem 2 with Dafermos's theorem (`gr-qc/0403033`, Theorems 3.1 & 5.1) proves unconditionally in spherical symmetry that no smooth finite-energy spherical initial data can evolve to a spacelike crunch reaching $\mathcal{I}$ in finite boundary time $V_* < \infty$, and that $\sup_{\mathcal{H}^+} r \le r_{\rm SAdS}(M)$ whenever $V_* = \infty$. Conditional on the nonlinear-potential extension of Holzegel–Smulevici (`arXiv:1103.0712`, Prop. 8.2) on $\{r \ge R_{\rm DEC}\}$, trapped-surface formation implies $V_* = \infty$.

4. **Claim status (`partial result`)**: Completely resolves the spherical boundary-reaching spacelike crunch mechanism of PC-000029 (`gr-qc/0405050`, p. 4) in the negative; general $3+1$D non-spherical collapse without symmetry, fine-tuned central naked singularities at $r = 0$, and an unconditional proof of the nonlinear-potential exterior extension principle remain open.

## Reproduce

```bash
python3 -I verify.py
```

- **Dependencies**: Python 3 standard library, `numpy`, `scipy` only (no network).
- **Verified environment**: Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3 (clean isolated run `env -i PATH="$PATH" python3 -W error verify.py`, exit code 0, zero warnings, runtime ~52s).
