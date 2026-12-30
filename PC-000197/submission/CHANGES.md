# Changes Addressing Revision Round-2 Reviewer Feedback on Issue #11527 (`PC-000197`)

Both points raised by the reviewer in Revision Round 2 on issue `#11527` (`2026-12-29T16:03:26Z`)—along with independent audit fixes for GitHub `## Sources` truncation, citation accuracy, continuum spectral certification in Theorem 1A, and the exact hypertriton PCE chemical potential in Section 4C—have been resolved completely and verified deterministically in `verify.py` (`python3 -W error`, exit 0, runtime `31.42 s`).

---

## Point 1: Theorem 3A Scope (Three-Sector Truncation vs. Full 78-Species HRG with $\Xi$ and $\Omega$)

**Reviewer request:**
> 1. Theorem 3A is presented as ruling out the canonical statistical model, but it keeps only the (B=1,S=0), (B=1,S=-1) and (B=0,S=+1) sectors and omits the Xi and Omega baryons in your own 78-species table; with them included under exact (B,S) conservation the bounds fail for some positive densities (for V_c times (n_N,n_Y,n_K,n_Xi,n_Omega) = (0.01,1,0.01,1,0) the ratio is about 4.25, and for (0.01,1,0.01,0,1) about 0.54), so please either prove the statement for the full hadron content at the physical densities, or label the theorem as a three-sector truncation and present the full-model conclusion as numerical (the ratio stays between 1 and 3 in our spot checks at your physical densities).

**Changes made in `SOLUTION.md` and `verify.py`:**

1. **Explicitly relabeled Theorem 3A as a three-sector canonical truncation ($N(1,0)$, $Y(1,-1)$, $K(0,+1)$ only):**
   - Throughout the title, `## Result`, `## Which open part`, `## Derivation` (§3A.1), `## Verification`, `## Comparison with known results`, and `verify.py`, Theorem 3A ($1 < \mathcal{R}_3^{\rm 3-sec}(V_c) < 3$ for all $V_c > 0$ and all positive $n_N, n_Y, n_K$) is explicitly labeled as a **three-sector truncation** omitting multi-strange $\Xi(1,-2)$ and $\Omega(1,-3)$ baryons (while keeping the non-monotonicity counterexample in $V_c$ for arbitrary $(n_N, n_Y, n_K)$).
2. **Reproduced both reviewer counterexamples to machine precision and explained their exact mechanisms (§3A.2 & `verify.py`):**
   - Verified exhaustively that the 78-species light-flavor PDG HRG table has **exactly five** charged $(B, S)$ sectors: $N(1,0)$, $Y(1,-1)$, $K(0,+1)$, $\Xi(1,-2)$, and $\Omega(1,-3)$ (neutral $S=0$ mesons factor out of $(B,S)$ projection).
   - Cross-checked exact 2D Fourier projection against exact 5-sector Bessel summation:
     - $V_c(n_N, n_Y, n_K, n_\Xi, n_\Omega) = (0.01, 1, 0.01, 1, 0) \implies \mathcal{R}_3^{\rm 5-sec} = \mathbf{4.252429} > 3$ (Fourier–Bessel diff $1.3\times 10^{-13}$). Analytically, in the pure $(Y, \Xi)$ limit ($x_N = x_K = x_\Omega = 0$), $(m_Y, m_\Xi) = (2B-q, q-B)$ collapses $Z(B,-q) = I_{|2B-q|}(2x_Y)I_{|q-B|}(2x_\Xi)$, giving $\mathcal{R}_3 \to 3 \times 3 = \mathbf{9}$ as $x_Y, x_\Xi \to 0^+$ ($8.999496$ at $x_Y = x_\Xi = 0.01$).
     - $V_c(n_N, n_Y, n_K, n_\Xi, n_\Omega) = (0.01, 1, 0.01, 0, 1) \implies \mathcal{R}_3^{\rm 5-sec} = \mathbf{0.536565} < 1$ (Fourier–Bessel diff $7.3\times 10^{-14}$). Analytically, $\Omega(1,-3)$ opens the $(B=3, S=0)$ pathway $N + 3Y + \bar{\Omega}$ relative to $(B=3, S=-1)$ pathway $4Y + \bar{\Omega}$, breaking 1D $\mathrm{STP}_2$ composition and contributing the exact negative degree-6 monomial $-\frac{1}{8} x_N x_Y^4 x_\Omega$ to $Z(3,-1)Z(1,0) - Z(1,-1)Z(3,0)$ (verified in exact rational arithmetic in `verify.py`).
   - Explicitly stated that **no unconditional all-density theorem** $1 < \mathcal{R}_3^{\rm 5-sec} < 3$ holds for arbitrary positive $(n_N, n_Y, n_K, n_\Xi, n_\Omega)$.
3. **Derived exact small-$V_c$ and large-$V_c$ analytical asymptotics for the full 5-sector model (§3A.2 & `verify.py`):**
   - *Small $V_c \to 0^+$:* Proved via exact degree-6 rational expansion that **both** $\mathcal{R}_3^{\rm 5-sec}(0^+) = 3$ and the $\mathcal{O}(V_c)$ slope $-n_K(2n_N/n_Y + 3n_Y/n_N)$ are **identically independent** of $n_\Xi, n_\Omega$ (the degree-5 $\Xi$ terms cancel identically in $\text{Num} - 3\,\text{Den} = 0$). Derived the exact closed-form $\mathcal{O}(V_c^2)$ multi-strange shift $\Delta c_2^{\Xi,\Omega}$, yielding $+9.232531 \times 10^{-4}\text{ fm}^{-6}$ at $T_{\rm ch} = 156.5\text{ MeV}$ (matching $(\mathcal{R}_3^{\rm 5-sec} - \mathcal{R}_3^{\rm 3-sec})/V_c^2 = 9.232171 \times 10^{-4}\text{ fm}^{-6}$ at $V_c = 10^{-4}\text{ fm}^3$).
   - *Large $V_c \to \infty$:* Proved $\mathcal{R}_3^{\rm 5-sec}(V_c) = 1 + \frac{2\chi_{Bq}}{V_c \det\chi_{(B,S)}} + \mathcal{O}(V_c^{-2}) \to 1^+$ strictly from above for all positive densities, and proved via exact isospin symmetry ($I_3({}^3_\Lambda\text{H})^2 + I_3(p)^2 = I_3(\Lambda)^2 + I_3({}^3\text{He})^2 = \frac{1}{4}$) that full 3D $(B,S,Q)$ matches full 5-sector 2D $(B,S)$ identically at $\mathcal{O}(1/V_c)$: $c_1^{\rm 3D} = c_1^{\rm 5-sec} = \mathbf{8.2674\text{ fm}^3}$ vs 3-sector $6.7705\text{ fm}^3$ ($+22.1\%$ larger enhancement from $2n_\Xi + 3n_\Omega$ in $\chi_{Bq}$).
4. **Presented the full 78-species HRG conclusion explicitly as a numerical physical-density result (§3A.2 & `verify.py`):**
   - Scanned **37 temperatures** $T_{\rm ch} \in [140, 175]\text{ MeV}$ (step $1\text{ MeV}$ plus $156.5\text{ MeV}$) $\times$ **100 log-spaced correlation volumes** $V_c \in [10^{-3}, 10^4]\text{ fm}^3$ ($3{,}700$ exact evaluations, Bessel vs Fourier cross-check diff $\le 1.10\times 10^{-13}$):
     - Global minimum $\mathcal{R}_3^{\rm 5-sec} = \mathbf{1.000389}$ ($T = 175\text{ MeV}, V_c = 10^4\text{ fm}^3$; strictly $> 1$).
     - Global maximum $\mathcal{R}_3^{\rm 5-sec} = \mathbf{2.999879}$ ($T = 140\text{ MeV}, V_c = 10^{-3}\text{ fm}^3$; strictly $< 3$).
     - Strictly monotonically decreasing in $V_c$ for **all** $T_{\rm ch} \in [140, 175]\text{ MeV}$.
     - $\Xi + \Omega$ shift ($\mathcal{R}_3^{\rm 5-sec} - \mathcal{R}_3^{\rm 3-sec}$) is strictly $> 0$ everywhere on the physical HRG domain (min $+2.54\times 10^{-10}$, max absolute $+0.02608$ at $T = 145\text{ MeV}, V_c = 46.4\text{ fm}^3$, max relative $+2.11\%$ at $T = 143\text{ MeV}, V_c = 64.3\text{ fm}^3$).
   - Also scanned the **full 78-species 3D $(B, S, Q)$** ensemble across $T_{\rm ch} \in [140, 175]\text{ MeV}$: exact $V_c \to 0^+$ limit is $2.3806\text{–}2.4609$ ($2.4189$ at $156.5\text{ MeV}$), decreasing monotonically and remaining strictly inside $(1, 2.47) \subset (1, 3)$.
   - Updated Section 3B(ii) Andronic *et al.* CSM$\times$Müller double-counting check to use the full 5-sector partition function (pp MB: $1.15\times 10^{-9} \to 1.19\times 10^{-9}$; Pb–Pb 0–10%: $1.58\times 10^{-6}$ unchanged).

**Comparison at $T_{\rm ch} = 156.5\text{ MeV}$ ($n_N = 0.01685$, $n_Y = 0.00773$, $n_K = 0.04116$, $n_\Xi = 0.001510$, $n_\Omega = 0.0001240\text{ fm}^{-3}$):**

| System | $V_c$ ($\text{fm}^3$) | 3-sector $\mathcal{R}_3^{\rm 3-sec}$ | Full 5-sector $\mathcal{R}_3^{\rm 5-sec}$ | $\Xi+\Omega$ shift | Full 3D $(B,S,Q)$ $\mathcal{R}_3^{\rm 3D}$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Small-$V_c$ | $0.5$ | $2.88686$ | $2.88706$ | $+0.00021$ | $2.37543$ |
| Very-sm | $5.0$ | $2.18455$ | $2.19337$ | $+0.00882$ | $2.02509$ |
| pp MB | $17.7$ | $1.46567$ | $1.48893$ | $+0.02325$ | $1.48185$ |
| Iso 40–80% | $77.2$ | $1.09525$ | $1.11283$ | $+0.01758$ | $1.11429$ |
| pp HM | $79.2$ | $1.09270$ | $1.10996$ | $+0.01726$ | $1.11137$ |
| Iso 0–10% | $710.0$ | $1.00964$ | $1.01177$ | $+0.00212$ | $1.01179$ |
| Pb–Pb 0–10% | $4539.6$ | $1.00149$ | $1.00182$ | $+0.00033$ | $1.00182$ |

---

## Point 2: Complete Alignment of Issue Title, Open-Part Section, Result, Comparison Table, and Truncation Limits

**Reviewer request:**
> 2. The issue title still states B_d <= 0.154 at R0 = 1 fm, and the issue text (the open-part section and the comparison table) still claims that bound, the old three-body bounds, localization inside r < 2 fm and dS3/dV_c < 0 for all V_c, which your revision withdraws or disproves, so please update the issue title and body to match the revised SOLUTION.md.

**Changes made in `SOLUTION.md`:**
1. **Updated Line 1 title** to remove `B_d <= 0.154 at R0 = 1 fm` and reflect the valid revised bounds and canonical/Wigner-PCE analysis (`176` chars, well below GitHub's 256-char title limit):
   > `[PC-197] Solution: Valid compact-droplet bounds (f_rms <= 0.302, B_exact <= 0.198 for MT-III d at R0 = 1 fm), Mehler-Wigner equivalence, and canonical S_3 / Wigner-PCE analysis`
2. **Removed EVERY withdrawn claim from all issue-synced sections** (`Title`, `## Result`, `## Which open part`, `## Comparison with known results`):
   - ZERO occurrences of the old invalid reversed-Jensen bounds (`0.154`, `0.0608–0.0757`, `0.0094–0.0117`, `91.0 MeV`).
   - ZERO occurrences of the withdrawn short-distance localization claim (`81–95%`, `92.6%`, "localization inside $r < 2\text{ fm}$"); replaced everywhere with the explicit oscillatory partial-integral caveat.
   - ZERO occurrences of the disproved global monotonicity claim (`dS_3/dV_c < 0` for all $V_c$) or unconditional full-HRG Theorem 3A overclaims.
   - Compacted `## Sources` from `5,439` chars down to **`2,857` chars** (strictly `< 2,900`, below GitHub's 3,000-char cap, with zero `###` subheadings), retaining all 26 verified arXiv IDs as clickable URLs while correcting author/journal metadata against arXiv (`H. Brunßen` for `2610.01289`, `Z. Tang et al.` for `2612.37108`, `K. Ingles` for `2408.03935`, `K.-J. Sun, C. M. Ko, B. Dönigus` for `1812.05175`, `JHEP 01 (2022) 106` for `2109.13026`, `PLB 860, 139066 (2025)` for `2405.19839`, `EPJC 80, 889 (2020)` for `2003.03184`, and `L.-Y. Zhang et al.` for `2511.10298`).
   - Added explicit continuum spectral assertion $\lambda_{\max}(A_0(\tau^*,\mu^*)) > 0$ (strictly above essential spectrum $(-\infty, 0]$) in `exact_boltzmann_bound` (Section 1A) and fixed Section 4C to use the exact hypertriton PCE factor $({}^3_\Lambda\text{H}/\Lambda)_{\rm PCE}/\text{SHM} = 1.198$ (via $\mu_{{}^3_\Lambda\text{H}} = 2\mu_N + \mu_\Lambda$ and $n_\Lambda^{\rm tot}$) rather than ${}^3\text{He}/p$'s `1.370`, giving Wigner-dressed Pb–Pb 0–10% ${}^3_\Lambda\text{H}/\Lambda = 0.4907\text{–}0.5181\times\text{SHM}$ ($1.93\text{–}2.04\times$ below SHM).
3. **Sized every issue-synced section strictly below GitHub issue sync truncation limits** (zero `###` subheadings inside any synced section):
   - Issue title (Line 1): **`176` chars** (limit: 256)
   - `## Result`: **`3,141` chars** (strictly `< 3,350`, below the 3,500-char sync limit)
   - `## Which open part`: **`1,372` chars** (strictly `< 1,450`, below the 1,500-char sync limit)
   - `## Comparison with known results`: **`2,385` chars** (strictly `< 2,400`, below the 2,500-char sync limit)
   - `## Sources`: **`2,857` chars** (strictly `< 2,900`, below the 3,000-char sync limit)

---

## GitHub Issue #11527 & Repo Sync Guide

When publishing Revision Round 2 to `OpenRSI-Foundation/physics-commons` issue `#11527` and `TianyuCodings/physics-commons-solutions`:

1. **Replace the GitHub Issue #11527 title** verbatim with:
   ```text
   [PC-197] Solution: Valid compact-droplet bounds (f_rms <= 0.302, B_exact <= 0.198 for MT-III d at R0 = 1 fm), Mehler-Wigner equivalence, and canonical S_3 / Wigner-PCE analysis
   ```
2. **Replace ALL FOUR content sections of the GitHub Issue #11527 body** from the revised `SOLUTION.md` (do NOT leave Round-0 text in `Which open part` or `Earlier submissions this builds on`!):
   - `### Which open part does this address?` $\leftarrow$ full revised `## Which open part` (`1,372` chars; no truncation).
   - `### Earlier submissions this builds on` $\leftarrow$ full revised `## Comparison with known results` (`2,385` chars; no truncation; removes all old `0.154`, `0.0094–0.0117`, `r < 2 fm`, and `dS3/dV_c < 0` rows).
   - `### Result` $\leftarrow$ full revised `## Result` (`3,141` chars; no truncation).
   - `### Sources used` $\leftarrow$ revised `## Sources` (`2,857` chars; no truncation; all 26 verified arXiv IDs with corrected author/journal metadata).
   - `### Materials` $\leftarrow$ update commit SHA to the new pinned Round-2 commit of `PC-000197/`.
3. **Sync the pinned materials repository (`PC-000197/`):**
   - Replace `PC-000197/submission/{SOLUTION.md,verify.py,CHANGES.md}` with the revised submission files.
   - Regenerate `PC-000197/verify_output.txt` from `python3 -W error verify.py`.
   - Update `PC-000197/README.md` (title, summary bounds, open-part text, and comparison table) to match the revised `SOLUTION.md` verbatim so zero stale Round-0/Round-1 claims remain in any file.
