# Changes Made for PC-003393 (Revision of Issue #12804)

## Reviewer's Request (Verbatim from Issue #12804, Comment #1)

> 1. Please restate the yield claim in the title, the summary and comparison text, and the README per species and model with signs: your tables give quark shifts from +0.4% to -30% and lepton shifts from +26% to +2% over v_w = 0.2 to 0.6, and about -5% to -90% for the 5-species network, so "10-60%" does not hold, and the statements that the network shifts are "even more" and 2-3 times the quark ones should be corrected to match the same tables.

---

## 1. Direct Fixes to Every Point Raised by the Reviewer

### 1.1 Title (GitHub Issue #12804, `SOLUTION.md`, and Materials `README.md`)

- **Old GitHub issue `#12804` title:**
  `[PC-3393] Solution: Weak-sphaleron weight W(p) ~ 1/|p|^2 for CP-odd delta f; shifts baryon yield by 10-60% for wall speeds 0.2-0.6`
- **Recommended updated GitHub issue `#12804` title:**
  `[PC-3393] Solution: Weak-sphaleron weight W(p) ~ 1/|p|^2; yield shifts over v_w=0.2-0.6: +0.4% to -30% (quark), +26% to +2% (lepton), -5% to -90% (5-species network)`
- **Updated `SOLUTION.md` H1 title:**
  `# Weak Sphaleron Bias from a Non-Equilibrium Fermion Momentum Distribution (PC-3393): $W_{\rm pl}(p) \propto 1/|\mathbf{p}|^2$ Weight and Species-Dependent Baryon-Yield Shifts`
- **Materials `README.md` (`TianyuCodings/physics-commons-solutions/PC-003393/README.md`):**
  Inspection of commit `775e99624b46e366335f574afeca5e3e8bb04ba0` confirmed via `diff -u` that `README.md` is generated directly from `SOLUTION.md` (prepending `# PC-3393: Weak sphaleron bias from a non-equilibrium fermion momentum distribution` and appending `## Reproduce` and `## Provenance`). Regenerating `README.md` from the revised `submission/PC-003393/SOLUTION.md` therefore updates both the summary (`## Result`) and comparison (`## Comparison with known results`) text in `README.md` simultaneously. If a standalone top-of-README summary bullet is also used, the exact table-consistent wording is:
  > Over $v_w \in [0.20, 0.60]$ in the fiducial `dim5` ($L_w T = 5$) benchmark, replacing the standard constant weight $W_{\rm std}$ by $W_{\rm pl}(p) \propto 1/|\mathbf{p}|^2$ shifts $\Delta\eta_B/\eta_B$ from **$+0.44\%$ to $-29.99\%$** for single-species quarks, from **$+26.01\%$ (peaking at $+26.16\%$ at $v_w=0.30$) to $+2.45\%$** for single-species leptons, and from **$-4.69\%$ to $-90.39\%$** across the four collision-kernel variants of the coupled 5-species top-bottom-light-quark-Higgs network.

### 1.2 Exact Per-Species, Per-Model Table and Network-to-Quark Ratios (`dim5`, $L_w T = 5$)

All values are reproduced by `verify.py` (Sections 5b, 5e, and the new Section 5f) and locked by explicit assertions:

| $v_w$ | Single-sp. Quark (20x14) | Single-sp. Lepton (20x14) | 5-sp. Therm. (`ratio/Q`) | 5-sp. Mom.-Pres. (`ratio/Q`) | 5-sp. $1/p$ Yukawa (`ratio/Q`) | 5-sp. $1/p^2$ SS (`ratio/Q`) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | $+2.98\%$ | $+16.35\%$ | $+1.46\%$ ($+0.49\times$) | $+1.26\%$ ($+0.42\times$) | $-3.99\%$ ($-1.34\times$) | $-2.81\%$ ($-0.94\times$) |
| 0.10 | $+2.45\%$ | $+20.59\%$ | $-0.30\%$ ($-0.12\times$) | $-0.25\%$ ($-0.10\times$) | $-5.80\%$ ($-2.37\times$) | $-4.39\%$ ($-1.79\times$) |
| **0.20** | **$+0.44\%$** | **$+26.01\%$** | **$-5.74\%$** ($-13.17\times$) | **$-4.69\%$** ($-10.77\times$) | **$-12.00\%$** ($-27.55\times$) | **$-9.11\%$** ($-20.92\times$) |
| **0.30** | **$-3.40\%$** | **$+26.16\%$** | **$-16.63\%$** ($+4.89\times$) | **$-13.18\%$** ($+3.87\times$) | **$-22.88\%$** ($+6.72\times$) | **$-18.45\%$** ($+5.42\times$) |
| **0.40** | **$-9.52\%$** | **$+21.96\%$** | **$-35.60\%$** ($+3.74\times$) | **$-27.16\%$** ($+2.85\times$) | **$-37.47\%$** ($+3.94\times$) | **$-34.64\%$** ($+3.64\times$) |
| **0.50** | **$-18.21\%$** | **$+14.05\%$** | **$-61.57\%$** ($+3.38\times$) | **$-44.69\%$** ($+2.45\times$) | **$-52.02\%$** ($+2.86\times$) | **$-57.31\%$** ($+3.15\times$) |
| **0.60** | **$-29.99\%$** | **$+2.45\%$** | **$-90.39\%$** ($+3.01\times$) | **$-61.98\%$** ($+2.07\times$) | **$-64.08\%$** ($+2.14\times$) | **$-84.07\%$** ($+2.80\times$) |
| 0.70 | $-47.03\%$ | $-13.42\%$ | $-122.68\%$ ($+2.61\times$) | $-80.59\%$ ($+1.71\times$) | $-76.38\%$ ($+1.62\times$) | $-116.30\%$ ($+2.47\times$) |

*(5-species grid convergence from `(Np=12, L=8)` to `(Np=16, L=10)` at $v_w = 0.20, 0.40, 0.60$ was also verified to hold within `0.10–0.36` percentage points across all four variants.)*

### 1.3 Summary Text (`## Result`, Item 3)

- **Removed:** `"amplifies the suppression by a factor of $2\text{--}3\times$"` (inaccurate because at $v_w = 0.20$ the network flips the sign relative to single-species quarks [$+0.44\%$ vs $-4.69\%$ to $-12.00\%$], at $v_w = 0.30$ the suppression ratio is $3.87\times$–$6.72\times$, at $v_w = 0.40$ it is $2.85\times$–$3.94\times$, at $v_w = 0.50$ it is $2.45\times$–$3.38\times$, at $v_w = 0.60$ it is $2.07\times$–$3.01\times$, and at $v_w = 0.70$ it is $1.62\times$–$2.61\times$; and at $v_w = 0.05$–$0.10$ thermalizing/momentum-preserving Yukawa shifts are smaller in magnitude than single-species quarks).
- **Replaced with:** Explicit signed ranges over both $v_w \in [0.20, 0.60]$ and the full scan $v_w \in [0.05, 0.90]$ for each species and model:
  - Single-species quark: $+0.44\%$ ($0.20$) through zero near $v_w \approx 0.215$ to $-29.99\%$ ($0.60$) [and $+2.98\%$ at $0.05$ to $-87.50\%$ at $0.80$].
  - Single-species lepton: strictly positive over $[0.20, 0.60]$, from $+26.01\%$ ($0.20$) and a peak of $+26.16\%$ ($0.30$) down to $+2.45\%$ ($0.60$) [crossing zero near $v_w \approx 0.618$ and reaching $-63.44\%$ at $0.90$].
  - Coupled 5-species network: strictly negative over $[0.20, 0.60]$, spanning $-4.69\%$ to $-90.39\%$ across all four variants, with exact per-$v_w$ signed ranges and exact ratios against single-species quarks (and explicit comparison against single-species leptons, noting that the network shift is smaller in magnitude than leptons at $v_w = 0.20\text{--}0.30$ and larger for $v_w \ge 0.40$).

### 1.4 Comparison Text (`## Comparison with known results`)

- **Old text:**
  `and shifts the baryon yield by $\mathcal{O}(10\%\text{--}60\%)$ at realistic wall speeds $v_w \in [0.2, 0.6]$ (and even more in coupled multi-species top-quark networks due to cancellation inside $q_3 = t_L + b_L$).`
- **New text:**
  Eliminated both `$\mathcal{O}(10\%\text{--}60\%)$` and `"and even more"`. Replaced with a structured per-species, per-model breakdown over $v_w \in [0.20, 0.60]$ quoting exact signed ranges (`+0.44%` to `-29.99%` for single-species quarks, `+26.01%` peaking at `+26.16%` down to `+2.45%` for single-species leptons, `-4.69%` to `-90.39%` for the 5-species network) and exact relative comparisons against both single-species quarks and single-species leptons.
- Also sharpened the strong-sphaleron comparison sentence from `"-4 to +6 percentage points"` to `"-4.3 to +6.4 percentage points relative to the thermalizing-Yukawa baseline across v_w in [0.05, 0.70]"` (exact range `-4.27` to `+6.38` pp).

### 1.5 Verification Script (`verify.py`)

- Added **Section 5f** (`Cross-model comparison & exact network-to-quark ratios`) printing side-by-side signed shifts and exact `net/quark` ratio ranges at every $v_w \in [0.05, 0.70]$, printing the locked signed ranges over $v_w \in [0.20, 0.60]$, and enforcing **explicit `assert` checks** on:
  - exact endpoints of the quark (`+0.44%` to `-29.99%`), lepton (`+26.01%`, peak `+26.16%`, to `+2.45%`), and 5-species network (`-4.69%` to `-90.39%`) ranges over $v_w \in [0.20, 0.60]$;
  - opposite sign between single-species quark and all four 5-species network variants at $v_w = 0.20$;
  - exact network-to-quark suppression ratio bands at $v_w = 0.30$ (`3.87x–6.72x`), $0.40$ (`2.85x–3.94x`), $0.50$ (`2.45x–3.38x`), $0.60$ (`2.07x–3.01x`), and $0.70$ (`1.62x–2.61x`);
  - the fact that the 5-species network shift magnitude is smaller than the single-species lepton enhancement at $v_w = 0.20, 0.30$ and larger for $v_w \ge 0.40$.

---

## 2. Additional Scientific, Equation-Number, and Citation Bugs Caught & Fixed in Full Audit

During our line-by-line audit of `SOLUTION.md`, `verify.py`, and all 24 downloaded source papers, we caught and fixed the following additional errors:

1. **1-loop Schwinger-Keldysh sign consistency (`SOLUTION.md` Sec. 2 & `verify.py` Sec. 2a):**
   - Previous `SOLUTION.md` had four interlocking sign errors in Sec. 2: $S_K(P)$ carried `-2\pi` and `-\theta(-p^0)` instead of $+2\pi$ and $+\theta(-p^0)$ (which caused $f_L + \bar f_L$ to cancel instead of producing the parity-even Debye mass $\Pi_R^{00} = +m_D^2$), the parity-odd Dirac trace carried $+2i$ instead of $-2i\epsilon^{\mu\nu\alpha\beta} P_\alpha K_\beta$ (for $\gamma_5 = i\gamma^0\gamma^1\gamma^2\gamma^3$, $\epsilon^{0123}=+1$, metric $(+,-,-,-)$), and $\Pi_{R,-}^{\mu\nu}$ / $\Pi_{R,-}^{ij}$ carried the opposite overall sign relative to $\delta j^\mu_{\rm ind} = -\Pi_R^{\mu\nu} A_\nu$ (where $\delta j^i = -\Pi_R^{ij} A_j = +\Pi_R^{ij} A^j$ via $A_j = -A^j$).
   - Corrected every equation in Sec. 2 (and Eq. for anisotropic $\Pi_{R,-}^{ij}$ in Sec. 4.3) and added a direct $4\times 4$ Weyl-representation Dirac-trace and 1-loop Keldysh numerical check in `verify.py` Sec. 2a verifying **both** $\Pi_R^{00}/(+m_D^2 L(w)) = +1.000000$ and $\Pi_{R,-}^{12}/(+(i g^2 \mu/8\pi^2) k F(w)) = +1.000001$ simultaneously, yielding the exact physical CME current $\delta\mathbf{j}_{\rm anom}^a = -\frac{g^2\mu_{{\rm eff},d}}{8\pi^2}\mathbf{B}^a$.
2. **Wrong equation number in Dorsch, Huber, and Konstandin (`arXiv:2106.06547`):**
   - Previous submission cited `Eq. (B.36)` throughout `SOLUTION.md` and `verify.py`. Direct inspection of `arXiv:2106.06547v2` PDF (p. 28) shows sequential numbering `(1)–(67)` with $\gamma_{\rm scatt}^{mnrs}$ given by **Eq. (67)** in **Appendix B.3** (the 35th equation in Appendix B). Fixed everywhere.
3. **Wrong equation number and misattribution in Laine (`hep-ph/0508195`):**
   - Previous `SOLUTION.md` cited `Eq. (3.12)` for the radial $1/p^2$ integral (in the PDF, Eq. (3.12) is the Vlasov current; the radial $1/p^2$ integral is **Eqs. (3.6)–(3.7)**) and attributed a "3-point anomalous HTL triangle diagram" to Laine (Sec. 3 of `hep-ph/0508195` computes the *Abelian* $\mathrm{U}(1)_Y$ 2-point anomalous HTL action, while Sec. 2 Eq. (2.2) recalls the static non-Abelian Chern-Simons density). Corrected both.
4. **Wrong equation number in Kumar, Bhatt, and Kaw (`arXiv:1405.2865`):**
   - Previous `SOLUTION.md` cited `Eq. (323)` — which was TeX line 323 of `draft2.tex`! Verified directly from `arXiv:1405.2865v2` PDF (p. 5) that the anisotropic parity-odd self-energy is **Eq. (20)**, and added a programmatic check in `verify.py` Sec. 2a confirming $\max|\Pi + \Pi^T|/\max|\Pi| = 0.2102$ at $\xi = 1.5, \omega/k = 0.4, \theta_k = 0.7$.
5. **Minor numerical precision corrections in `## Result`:**
   - Lepton IR-regulator shift range: corrected from `(0.4-4.4)` percentage points across $v_w \in [0.05, 0.70]$ to `0.41–2.90` percentage points across $v_w \in [0.05, 0.70]$ (reaching `4.35` percentage points at $v_w = 0.90$).
   - Single-species quark standard-yield (`dim5`) zero crossing: corrected from `v_w \approx 0.85` to `v_w \approx 0.881` (with $Y_{\rm sph}$ crossing zero near $v_w \approx 0.813$).
6. **Transparent rate attribution and verified bibliographic metadata (`SOLUTION.md` Sec. 6 & `## Sources`):**
   - Clarified that in the 5-species network, $\hat\Gamma_y = 4.2\times 10^{-3}$, $\hat\Gamma_{\rm SS} = 2.7\times 10^{-4}$, and $\hat D_H \approx 20$ are from `arXiv:2407.13639` Sec. 7.1, while $\Gamma_W = 5\times 10^{-3} T$, $\Gamma_{\rm hf} = \Gamma_h = 10^{-3} T$, and $\epsilon_B = 10^{-7} T$ are constant proxy rates.
   - Corrected exact arXiv titles (`2001.00568`, `hep-ph/9801430`), added verified journal references and DOIs for all published sources (confirmed via arXiv, INSPIRE-HEP, and Crossref), and ensured all 24 opened sources in `## Sources` are explicitly cited in the text.
   - Updated the "Earlier Physics Commons submissions" bullet in `## Comparison with known results` to reflect that this submission revises issue `#12804`.
7. **Exact $z$-dependent broken-phase damping solver (`verify.py` Sec. 5g & `SOLUTION.md`):**
   - Implemented an exact step-matched Green's function + exponentially-localized rank-2 Lippmann–Schwinger solver for physical broken-phase damping profiles $\Gamma_{\rm hf,h}(z) = \Gamma_{{\rm hf,h},0}[h(z)/v_n]^2$ (vanishing in the symmetric phase $z \to +\infty$, validated against the constant-rate matrix-exponential solver at $v_w = 0.40$ to `5.35e-13`, with $|B_3|/|B_L| \le 6.1\times 10^{-11}$ and `eps_reg = 1e-7` vs `1e-8` invariance `0.0029 pp`). Confirms the 5-species suppression is robust under $z$-dependent broken-phase damping: $-6.54\%$ ($0.20$), $-51.95\%$ ($0.40$), $-114.98\%$ ($0.60$) at $(\Gamma_{\rm hf,0}, \Gamma_{h,0})=(10^{-3}, 10^{-3})\,T$, and $-5.35\%, -30.53\%, -82.21\%$ at $(5\times 10^{-3}, 2\times 10^{-3})\,T$.
8. **Exact leading-log $2\to 2$ SM top-Yukawa collision operator (`verify.py` Sec. 5h & `SOLUTION.md`):**
   - Derived and implemented the exact positive-semidefinite leading-log $2\to 2$ soft-fermion-exchange top-Yukawa bilinear form summing all three crossings ($q_L+g \leftrightarrow t_R+\bar H$, $q_L+H \leftrightarrow t_R+g$, $q_L+\bar t_R \leftrightarrow g+\bar H$ for $q_L \in \{t_L, b_L\}$) with measure $w_{\rm tilde}(p) = p/(2\sinh p)$ ($\gamma_y^{\rm LL}(p) \propto \frac{1}{p}\coth(p/2)$; verified PSD $\lambda_{\min} = +5.32\times 10^{-20}$, chemical equilibrium residual $8.07\times 10^{-19}$, microscopic baryon conservation $1.77\times 10^{-18}$). Confirms robust 5-species suppression: $-15.62\%$ ($0.20$), $-36.60\%$ ($0.40$), $-60.57\%$ ($0.60$) with all $\ell$ (and $-18.31\%, -44.65\%, -68.98\%$ for $\ell = 0$ only; grid convergence $0.01\text{--}0.10\text{ pp}$), while verifying exact baryon-current conservation ($J_{B_3}/J_{B_L} \propto \epsilon_B \to 0$) alongside a regulator-independent $+6.7\%\text{--}+8.9\%$ symmetric-phase baryon dipole arising from $D_{t_L} > D_{t_R}$.
