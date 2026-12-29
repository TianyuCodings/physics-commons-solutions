# Changes in Revision of PC-000563 (Response to Issue #11877)

Every point raised by the reviewers on Issue #11877 has been reproduced quantitatively, investigated microscopically, and addressed in both [SOLUTION.md](file:///workspace/submission/PC-000563/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-000563/verify.py). All before/after numbers below are deterministically reproduced by `python3 /workspace/submission/PC-000563/verify.py` (stdlib + `numpy` + `scipy` only, no `numba`, no network, runtime `214.6 s`, exit code `0`).

---

## Response to Reviewer Request 1: Correcting Two-Flavor ED Overlaps

> *Reviewer request:* "Please correct the two-flavor exact diagonalization overlaps: verify.py renormalizes the component without inter-orbital excitations before computing them, so the states described as 92.77% anti-Pfaffian and 97.40% Pfaffian have full-state squared overlaps of only about 0.70 and 0.76 (and about 0.63 versus 0.61 for the Kx=0 ground state at dielectric constant 6.6)."

### What was corrected
- We confirmed that the previous `verify.py` normalized the $Q_0$ projection (`p0n = p0 / sqrt(w0)`) before computing $|\langle \Phi | \Psi \rangle|^2$, reporting conditional $Q_0$-sector overlaps rather than full-state squared overlaps.
- Both `SOLUTION.md` and `verify.py` now **never** present conditional $Q_0$ overlaps as full-state overlaps. Every two-flavor eigenstate is reported with **four explicit overlap metrics** alongside the exact excitation-sector weights $(w_0, w_1, w_2[, w_3])$:
  1. `BARE` (true unrenormalized full-state squared overlap with the unperturbed spectator Slater determinant): $|\langle \Phi \otimes \Omega_\beta^{(0)} | \Psi \rangle|^2 = |\langle \Phi | \Psi_{Q_0} \rangle|^2$,
  2. `DRESSED` (full-state squared overlap with the exact correlated isolated spectator vacuum $|\Omega_\beta^{\mathrm{GS}}\rangle$, which carries $4.5\text{--}8.3\%$ virtual $n_\beta=2$ fluctuations even without active–spectator coupling): $|\langle \Phi \otimes \Omega_\beta^{\mathrm{GS}} | \Psi \rangle|^2$,
  3. `RDM` (exact reduced-density-matrix fidelity after tracing out the spectator flavor $\beta$): $\langle \Phi | \rho_\alpha | \Phi \rangle = \mathrm{Tr}_\beta[(|\Phi\rangle\langle\Phi|\otimes\mathbb{I}_\beta)|\Psi\rangle\langle\Psi|]$,
  4. `COND` (explicitly labeled conditional $Q_0$-projected overlap): $|\langle \Phi | \Psi_{Q_0} \rangle|^2 / w_0$.

### Exact Before / After Reproduction (Previous $N_e=6, N_\phi=12, N_{\mathrm{exc}}\le 1$, Section 8A of `verify.py`)

| $\epsilon_{\mathrm{hBN}}$ | State ($K_x, E$) | $w_0$ | Previous claim (was `COND`!) | Corrected true full-state `BARE` (Pf, aPf) |
|---:|---|---:|---|---|
| $6.6$ | $K_x=0$ GS (`-0.619749`) | `0.7602` | `0.8069` Pf vs `0.8340` aPf | **`0.6134` Pf vs `0.6341` aPf** |
| $6.6$ | $K_x=3$ aPf (`-0.607562`) | `0.7520` | "92.77% pure anti-Pfaffian" (`0.0123, 0.9277`) | **`0.0092` Pf, `0.6976` aPf** |
| $6.6$ | $K_x=3$ Pf (`-0.607082`) | `0.7784` | "97.40% pure Pfaffian" (`0.9740, 0.0710`) | **`0.7582` Pf, `0.0552` aPf** |
| $4.5$ | $K_x=0$ GS (`-0.527460`) | `0.7220` | `0.7844` Pf vs `0.8171` aPf | **`0.5663` Pf vs `0.5899` aPf** |
| $4.5$ | $K_x=3$ aPf (`-0.516939`) | `0.7159` | `0.0200` Pf vs `0.7479` aPf | **`0.0143` Pf, `0.5354` aPf** |
| $4.5$ | $K_x=3$ Pf (`-0.514951`) | `0.7482` | *(omitted from top-5 printout)* (`0.9629, 0.2389`) | **`0.7205` Pf, `0.1788` aPf** |

---

## Response to Reviewer Request 2: Lower-Lying Zero-Overlap States, Symmetry Sectors, Truncation Artifact, and $N_{\mathrm{exc}}$ Convergence

> *Reviewer request:* "Please report that with the spectator flavor present, states with zero Pfaffian and anti-Pfaffian overlap lie below the anti-Pfaffian state (two at Kx=3 for dielectric constant 6.6, and one each at Kx=3 and Kx=2 for 4.5); they appear to belong to other rotation-symmetry sectors, but please discuss why the paired states are still the relevant ones, and either show convergence in the number of excitations or stop calling this one-excitation truncation non-perturbative or a confirmed phase inversion."

### 1. Exact Symmetry Classification & Identification of the Lower-Lying Zero-Overlap States
- We explicitly report every lower-lying zero-overlap state in the previous $N_{\mathrm{exc}}\le 1$ spectrum (Section 8A of `verify.py`) and classify them using exact 2D Haldane pseudomomentum $(K_x, K_y)$ and the exact unitary relative $C_4$ rotation operator on $(3,3)$ ($C_4^\dagger C_4 = I$ to $2.9\times 10^{-15}$, $[C_4, H_{\mathrm{MR}}] = 3.5\times 10^{-17}$, $C_4^4 = -I$):
  - **Both $|\mathrm{Pf}\rangle$ and $|\mathrm{aPf}\rangle$ in $(3,3)$ carry $C_4 = +e^{+i\pi/4} = (+0.7071+0.7071i)$.**
  - **First lower state** (`-0.614526` at $\epsilon=6.6$, `-0.523816` at $\epsilon=4.5$): lies in $(K_x, K_y) = (3,3)$ with the **orthogonal rotation eigenvalue $C_4 = -e^{+i\pi/4} = (-0.7071-0.7071i)$**, guaranteeing identically zero overlap with $|\mathrm{Pf}\rangle$ and $|\mathrm{aPf}\rangle$ by symmetry.
  - **Second lower state** (`-0.608705` at $\epsilon=6.6$, `-0.518066` at $\epsilon=4.5$): is actually a **$C_2$-degenerate $(K_x=2, K_x=4)$ momentum doublet**. In the previous 1D-$K_y=3$ script, `eigsh` returned an equal superposition of $K_x=2$ and $K_x=4$ at $\epsilon=6.6$ whose $\langle T_x^2 \rangle = \cos(2\pi/3) = -0.5$ had phase angle $\pi$, fooling the previous `np.angle` classifier into mislabeling it as $K_x=3$ (whereas at $\epsilon=4.5$ it happened to pick the pure $K_x=2$ member).

### 2. Microscopic Cause of the $N_{\mathrm{exc}}\le 1$ Level Inversion & Its Cure at Full $N_{\mathrm{exc}}\le 2$
We identified **two independent truncation errors** in the previous $N_{\mathrm{exc}}\le 1$ calculation that pushed those states below the $(3,3)$ anti-Pfaffian:
1. **Omitted first-order Coulomb block $\langle Q_{1,\beta}|H_{\alpha\beta}|Q_{1,\alpha}\rangle$:** Restoring this exact $H_{\alpha\beta}$ matrix element (mediated by $\bar{\rho}_{\alpha,01}(-\mathbf{q})\bar{\rho}_{\beta,10}(\mathbf{q})$) inside $N_{\mathrm{exc}}\le 1$ immediately lifts the $(K_x=2,4)$ doublet **above** the $(3,3)$ anti-Pfaffian (`-0.603598 > -0.605364` at $\epsilon=6.6$; `-0.513867 > -0.514826` at $\epsilon=4.5$) and increases the $(3,3)$ aPf full-state overlap from `0.6976 -> 0.7504` ($\epsilon=6.6$) and `0.5354 -> 0.6841` ($\epsilon=4.5$).
2. **1-Excitation Tamm–Dancoff ($Q_0 \oplus Q_{1,\alpha} \oplus Q_{1,\beta}$) over-screening artifact:** Omitting $Q_{2,\beta}$ backward RPA bubbles yields the static 1-excitation effective potential $V_{\mathrm{eff}}^{\mathrm{1exc}}(q) = V_0(q)\frac{1-x(q)}{1+x(q)}$, where $x(q) = V_0(q)|\mathcal{F}_{10}(q)|^2/(2\pi E_{\mathrm{exc}}^{\mathrm{irr}}(q))$ exceeds unity near the magnetoroton minimum ($x = 1.010$ at $\epsilon=6.6$, $1.288$ at $\epsilon=4.5$ for $q\ell_B = 0.8$), turning $V_{\mathrm{eff}}^{\mathrm{1exc}}(q) < 0$ (unphysically attractive) and pulling the $C_4=-e^{+i\pi/4}$ competitor below $(3,3)$ aPf.
3. **Full exact $N_{\mathrm{exc}} \le 2$ on $N_e=6, N_\phi=12$ ($\dim = 77{,}369$ per $(K_x, K_y)$ sector, Section 8B of `verify.py`):** Including all two-excitation blocks ($Q_0 \oplus Q_{1,\alpha} \oplus Q_{1,\beta} \oplus Q_{2,\alpha} \oplus Q_{1,\alpha 1,\beta} \oplus Q_{2,\beta}$) **completely removes the artifact** for BOTH $\epsilon=6.6$ and $\epsilon=4.5$, and BOTH with the active Madelung shift AND on the pure unmodified torus ($E_{\mathrm{mad}}=0$):
   - $\epsilon=6.6$ (Madelung): $(3,3)$ `st[0]` ($E=-5.274366$, $C_4=+e^{+i\pi/4}$, `BARE` $0.6572$ aPf vs $0.3395$ Pf, `DRESSED` $0.6650$, `RDM` $0.6735$, `COND` $0.8706$) is now the **lowest state of $(3,3)$**, strictly below `st[1]` ($C_4=-e^{+i\pi/4}$, $-5.269504$), `st[2]` ($C_4=+e^{+i\pi/4}$ Pf, $-5.268345$), and $(2,3)$ GS ($-5.267364$), while $(0,3)$ GS ($-5.289128$) also favors aPf (`BARE` $0.6657$ vs $0.6559$; `RDM` $0.6855$ vs $0.6758$).
   - $\epsilon=4.5$ (Madelung): $(3,3)$ `st[0]` ($E=-4.384924$, $C_4=+e^{+i\pi/4}$, `BARE` $0.6785$ aPf vs $0.2474$ Pf, `RDM` $0.6967$, `COND` $0.9339$) is strictly below `st[1]` ($C_4=-e^{+i\pi/4}$, $-4.383294$), `st[2]` (Pf, $-4.380343$), and $(2,3)$ GS ($-4.380195$).
   - Pure unmodified torus ($E_{\mathrm{mad}}=0$): identical ordering in $(3,3)$ at both $\epsilon=6.6$ (`st[0]` aPf `-5.294466` < `st[1]` Pf `-5.287998` < `st[2]` $C_4=-e^{+i\pi/4}$ `-5.287305`) and $\epsilon=4.5$ (`st[0]` aPf `-4.404361` < `st[1]` $C_4=-e^{+i\pi/4}$ `-4.400298` < `st[2]` Pf `-4.399390`).

### 3. Convergence in $N_{\mathrm{exc}}$ & Removal of Overclaimed Language
- On $N_e=4, N_\phi=8$ in $(0,2)$ ($|\langle\mathrm{Pf}|\mathrm{aPf}\rangle|^2=0.0682$), we extended exact 2D-momentum two-flavor ED through **$N_{\mathrm{exc}} = 0, 1, 2, 3$** ($\dim = 22{,}207$, Section 3B of `verify.py`), demonstrating convergence with $w_3 = 0.019$ ($\epsilon=6.6$ Madelung), $0.025$ (unmodified), $0.023$ ($\epsilon=4.5$) and Pf–aPf splitting $\Delta E = 0.01095 \to 0.01030 \to 0.01043\,E_C$.
- **All "non-perturbative" and "confirmed phase inversion" claims have been removed** from `SOLUTION.md` and `verify.py`. We state explicitly that at $N_e=6, N_\phi=12$, the two-excitation weight remains $w_2 \approx 0.13\text{--}0.18$ (expected from extensive spectator vacuum fluctuations $\bar{n} \propto N_\phi$), so $N_{\mathrm{exc}}\le 2$ is not converged in $N_{\mathrm{exc}}$ at $N_e=6$ and serves as truncated finite-torus evidence rather than an unconditional proof.

---

## Response to Reviewer Request 3: Restating Headline Claims, Screening Audit, and Extension to $N_e = 10$

> *Reviewer request:* "Please restate the headline claims as a proposed mechanism that depends on the screening approximation (your HF-RPA calculation gives Pfaffian at even m, and the static BSE version loses the paired-state overlaps) and rests on tori with at most eight electrons, rather than as having established the mechanism or resolved the puzzle, unless you can add a controlled calculation that fixes the sign."

### What was changed and added
1. **Headline and body restated throughout:** The title, `## Result`, `## Which open part`, and `## Comparison with known results` of `SOLUTION.md` no longer claim to have "established the mechanism" or "resolved the puzzle." Instead, they explicitly present the spectator-flavor magneto-exciton physics as a **proposed microscopic mechanism**, distinguishing exact algebraic/conservation results ($[H_{\mathrm{Coul}},\hat{N}_f]=0$, $N_{\mathrm{FE}}\equiv m+3\pmod{2}$, Kohn identity) from the screening- and size-dependent numerical evidence.
2. **Expanded screening-scheme audit & extension to $N_e = 10, N_\phi = 20$ (Sections 5 & 6 of `verify.py`):**
   - We extended both 2-body paired-state overlaps and exact untruncated 3-body splittings from $N_e=8$ to **$N_e=10, N_\phi=20$** ($\dim=926$ per $(K_x, K_y)$ sector; $|\langle\mathrm{Pf}|\mathrm{aPf}\rangle|^2 = 0.0080$ in $(5,5)$ and $0.1164$ in $(0,5)$).
   - We added two new screening schemes alongside `HF-RPA`, `Full-BSE-0`, and `TDA-BSE`:
     - **Self-consistent static `SC-BSE-0`:** confirms that self-consistency at $\omega=0$ deepens the magnetoroton slightly ($0.1405 \to 0.1333\,E_C$ at $\epsilon=6.6$) and still destroys 2-body overlaps ($0.033$ at $N_e=8$, $0.000$ at $N_e=10$).
     - **Retarded/dynamic `Dyn-BSE`** ($\Pi(q,i\omega) = \frac{1}{\pi}|\mathcal{F}_{10}|^2 E_{\mathrm{exc}}/(E_{\mathrm{exc}}^2+\omega^2)$ at active interaction frequencies $\omega = 0.10, 0.15, 0.20\,E_C$): shows that finite-frequency retardation restores strong 2-body paired overlaps up to $N_e=10$ (`w=0.20 Ec`: $(0.812, 0.989)$ at $N_e=8$ and $(0.903, 0.936)$ at $N_e=10$, $\epsilon=6.6$) while maintaining flat, size-consistent anti-Pfaffian 3-body splittings (`w=0.15 Ec`: $+0.00065, +0.00035, +0.00035, +0.00033\,E_C/N_e$ at $\epsilon=6.6$; $+0.00064, +0.00038, +0.00038, +0.00038\,E_C/N_e$ at $\epsilon=4.5$).
   - We explicitly highlight in the headline `## Result` that `HF-RPA` remains Pfaffian at every size, static `Full-BSE-0`/`SC-BSE-0` lose paired overlaps, the predicted dielectric crossover $\epsilon_{\mathrm{eff}}^c$ shifts with screening scheme (`23.66` in `TDA-BSE` vs `26.51` in `Dyn-BSE` $\omega=0.15\,E_C$), and a controlled thermodynamic-limit calculation (multi-flavor cylinder iDMRG retaining active and spectator orbitals simultaneously) remains open to fix the sign unconditionally.

### Minor Correction
- Fixed the journal citation for Hunt et al. (`arXiv:1607.06461`) in `SOLUTION.md` and `verify.py` from *Science* to *Nature Communications* **8**, 948 (2017).
