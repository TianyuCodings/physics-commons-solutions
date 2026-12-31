# Revision Summary for Issue #12703 (`PC-1283` / `PC-001283`)

Every numbered reviewer request from issue #12703 has been directly evaluated, verified in `/workspace/submission/PC-001283/verify.py`, and incorporated into `/workspace/submission/PC-001283/SOLUTION.md`.

---

## Reviewer Request 1: RbCs at 7 V/cm Discrepancy

> *"Please correct the statement that $E_c = 8.7\,\text{V/cm}$ reconciles theory with the unmixed RbCs lifetime below $7\,\text{V/cm}$: your own crossover model (Eqs. 1 and 7, with the RbCs parameters in `verify.py`) gives at $7\,\text{V/cm}$ an enhancement of about 2.4, 25 and 455 times $\tau_0$ for $\Gamma = 10^4, 316$ and $10\,\text{s}^{-1}$, and a dark ($\Gamma = 0$) half-life of about $175\,\text{ms}$ against $0.175\,\text{ms}$ at zero field, so either evaluate and explain this discrepancy or withdraw the claim."*

### What Was Changed
1. **Withdrew the false reconciliation claim** in `## Result` and `## Comparison with known results`: we now explicitly state that $E_c = 8.7\,\text{V/cm}$ (under Man *et al.*'s published $S_d = 39{,}264\,\text{a.u.}$) does **not** reconcile statistical theory with an unmixed RbCs lifetime at $E = 7\,\text{V/cm}$.
2. **Evaluated and confirmed every reviewer diagnostic number in `verify.py` Suite 6b and `SOLUTION.md` Sec. 6(b):** Using Man *et al.*'s $S_d = 39{,}264\,\text{a.u.}$ ($\tau_0 = 253\,\mu\text{s}, R_{\rm sat} = 38{,}382$), at $E = 7\,\text{V/cm}$ ($\Omega = 0.80$) Eqs. (1) and (7) yield $\tau_{\rm eff}/\tau_0 = 2.42$ ($\Gamma=10^4\,\text{s}^{-1}$), $7.68$ ($\Gamma=1500\,\text{s}^{-1}$, Gregory *et al.* CW $1/e$ intensity scale), $24.83$ ($\Gamma=316\,\text{s}^{-1}$), and $455.5$ ($\Gamma=10\,\text{s}^{-1}$), a dark ($\Gamma=0$) half-life $\tau_{1/2} = 175.4\,\text{ms}$ vs. $0.175\,\text{ms}$ at $E=0$, and a chopped-trap equivalent lifetime $\tau_{\rm chop}(t_{\rm dark}=0.50\,\text{ms}) = 0.984\,\text{ms}$.
3. **Derived the analytical cause of sub-$E_c$ mixing (Eq. (4)):** For $s$-wave collisions, $W_{0\to 1}^{\rm FGR}\tau_0 = \frac{3\pi^2}{4}\Omega_{0,1}^2 \approx 7.402\,\Omega_{0,1}^2$, so FGR escape into $J \ge 1$ equals $\tau_0^{-1}$ already at $\Omega^* = \frac{2}{\pi\sqrt{3}} = 0.3676$ ($E_{\rm FGR} = 3.20\,\text{V/cm}$ under Man *et al.*'s $S_d$), giving $W_{0\to 1}^{\rm FGR}\tau_0 = 4.78$ at $7\,\text{V/cm}$. Under Man *et al.*'s $S_d$, matching Gregory *et al.*'s chopped-trap measurement ($0.53 \pm 0.06\,\text{ms}$, `2002.04431`) requires actual stray field $E_{\rm stray} \le 4.48\,\text{V/cm}$ (below their $7\,\text{V/cm}$ experimental upper bound).
4. **Added direct chopped-trap mapping Eq. (11) and audited Man *et al.*'s RbCs dipole curve (`diatom_dipole.pdf`):** Extracting the vector curve from `2203.13598` Supplemental Fig. 3 reveals that Man *et al.*'s RbCs diatom dipole curve ($d(8.30\,a_0) = 2.31\,\text{D}$, peak $2.42\,\text{D}$) is **$1.92\times$ larger** ($3.67\times$ in $d^2$) than experiment ($1.225\,\text{D}$) and converged *ab initio* curves of Aymar & Dulieu (`quant-ph/0502059`, $1.205\,\text{D}$ Basis C / $1.278\,\text{D}$ Basis B). Re-evaluating pairwise $S_d$ on the same RbCs DIM MD trajectories with Aymar & Dulieu's $d_{\rm RbCs}(r)$ yields $S_d = 9{,}204 \pm 351$ (Basis C) / $10{,}171 \pm 388\,\text{a.u.}$ (Basis B), raising $E_c(\text{RbCs})$ to **$17.1\text{--}18.0\,\text{V/cm}$** ($E_{\rm FGR} = 6.29\text{--}6.61\,\text{V/cm}$). We report both sets of numbers side by side.

### Old vs. New Numbers (RbCs at $E = 7\,\text{V/cm}$, $\tau_0 = 253\,\mu\text{s}$)

| Quantity | Previous Submission | Revised (Man $S_d = 39{,}264\,\text{a.u.}$) | Revised (Aymar-Dulieu C / B: $S_d = 9{,}204 / 10{,}171\,\text{a.u.}$) |
|---|---:|---:|---:|
| $E_c$ ($\Omega=1$) | $8.7\,\text{V/cm}$ | $8.71\,\text{V/cm}$ | **$17.99 / 17.11\,\text{V/cm}$** |
| $E_{\rm FGR}$ ($W_{0\to 1}^{\rm FGR}\tau_0=1$) | *not computed* | $3.20\,\text{V/cm}$ | **$6.61 / 6.29\,\text{V/cm}$** |
| $\tau_{\rm eff}/\tau_0$ at $7\,\text{V/cm}$ ($\Gamma=10^4\,\text{s}^{-1}$) | *not evaluated* | $2.42\times$ | $1.38\times / 1.42\times$ |
| $\tau_{\rm eff}/\tau_0$ at $7\,\text{V/cm}$ ($\Gamma=1500\,\text{s}^{-1}$) | *not evaluated* | $7.68\times$ | $2.44\times / 2.65\times$ |
| $\tau_{\rm eff}/\tau_0$ at $7\,\text{V/cm}$ ($\Gamma=316\,\text{s}^{-1}$) | *not evaluated* | $24.83\times$ | $5.39\times / 6.21\times$ |
| $\tau_{\rm eff}/\tau_0$ at $7\,\text{V/cm}$ ($\Gamma=10\,\text{s}^{-1}$) | *not evaluated* | $455.5\times$ | $86.6\times / 102.7\times$ |
| Dark half-life $\tau_{1/2}$ at $7\,\text{V/cm}$ ($\Gamma=0$) | *not evaluated* | $175.4\,\text{ms}$ (vs. $0.175\,\text{ms}$) | **$0.222 / 0.241\,\text{ms}$** |
| Chopped-trap $\tau_{\rm chop}(t_{\rm dark}=0.50\,\text{ms})$ at $7\,\text{V/cm}$ | *not computed* | $0.984\,\text{ms}$ | **$0.349 / 0.373\,\text{ms}$** |
| Field where $\tau_{\rm chop}(0.50\,\text{ms}) = 0.53\,\text{ms}$ (Gregory *et al.*) | claimed "$<7\,\text{V/cm}$ unmixed" | $4.48\,\text{V/cm}$ | **$9.25 / 8.80\,\text{V/cm}$** |

---

## Reviewer Request 2: Dark-Trap Stray Electric-Field Conclusion Below 10 V/cm

> *"Please also revise the conclusion that the dark-trap losses cannot be due to stray electric fields below $10\,\text{V/cm}$: the less-than-10% enhancement you cite applies only below $1\,\text{V/cm}$ for NaK at $\Gamma = 316\,\text{s}^{-1}$, while your own table gives about $3.6$ times $\tau_0$ at $10\,\text{V/cm}$, so state the range and loss rates actually supported (and, if the conclusion rests on a comparison with the millisecond experimental bounds, make that argument explicitly)."*

### What Was Changed
1. **Withdrew the overbroad "$<10\%$ enhancement" claim** across $E < 5\,\text{V/cm}$ (NaRb) and $E < 10\,\text{V/cm}$ (NaK).
2. **Stated the $<10\%$ regimes supported by `verify.py` Suite 6a & 6c (`brentq`):**
   - $^{23}\text{Na}^{39}\text{K}$: $E_{10\%}(\Gamma) = 1.05\,\text{V/cm}$ ($\Gamma=316\,\text{s}^{-1}$), $3.00\,\text{V/cm}$ ($\Gamma=2712\,\text{s}^{-1}$, Bause *et al.* non-levitated box trap with residual $I = 6\,\text{W/cm}^2$), and $5.32\,\text{V/cm}$ ($\Gamma=10^4\,\text{s}^{-1}$).
   - $^{23}\text{Na}^{87}\text{Rb}$ ($\tau_0 = 19.0\,\mu\text{s}$): $E_{10\%}(\Gamma) = 0.83\,\text{V/cm}$ ($\Gamma=316\,\text{s}^{-1}$) and $3.52\,\text{V/cm}$ ($\Gamma=10^4\,\text{s}^{-1}$).
3. **Computed full enhancement tables across $E = 0.5\text{--}1000\,\text{V/cm}$ and $\Gamma = 10^4, 2712, 316, 10, 2, 0\,\text{s}^{-1}$ plus chopped-trap $\tau_{\rm chop}(t_{\rm dark})$** for both NaK and NaRb (`SOLUTION.md` Secs. 6(a) and 6(c)), and made the **explicit quantitative comparison against each experiment's lower bound**:
   - **Bause *et al.* non-levitated NaK box (`2103.00889`, $E < 1\,\text{V/cm}$, $\Gamma=2712\,\text{s}^{-1}$, bound $>133\,\mu\text{s}$):** $\tau_{\rm eff}(1\,\text{V/cm}) = 6.02\,\mu\text{s}$ ($1.01\times\tau_0$; $18\,\mu\text{s}$ with $\mathcal{N}_s = 3$ recollisions) — $>7\text{--}22\times$ below the bound.
   - **Gersema *et al.* chopped $^{23}\text{Na}^{39}\text{K}$ ODT (`2103.00510`, $E < 10\,\text{V/cm}$, $t_{\rm dark}=0.50\,\text{ms}$, $\Gamma_{\rm dark}=0$ chopper / $<2\,\text{s}^{-1}$ AOM, bounds $>0.35\,\text{ms}$ single-point / $>1.0\,\text{ms}$ combined):** At $10\,\text{V/cm}$, CW $\tau_{\rm eff}$ is $21.6\,\mu\text{s}$ ($3.63\times$ at $\Gamma=316$, $P_{\rm loss}=0.0068$) and $64.4\,\mu\text{s}$ ($10.8\times$ at $\Gamma=2$, $P_{\rm loss}=1.3\times 10^{-4}$), dark $\tau_{1/2} = 4.16\,\mu\text{s}$, and $\tau_{\rm chop}(0.50\,\text{ms}) = 12.8\,\mu\text{s}$ ($2.15\times\tau_0$) — all **$5.4\text{--}27\times$ below** $>0.35\,\text{ms}$. Reaching $\tau_{\rm chop} = 0.35 / 1.0\,\text{ms}$ requires **$E = 49.9 / 98.8\,\text{V/cm}$**.
   - **Gersema *et al.* chopped $^{23}\text{Na}^{87}\text{Rb}$ ODT (`2103.00510`, `2211.10223` Table I, $E < 5\,\text{V/cm}$, $t_{\rm dark}=0.67\,\text{ms}$, bounds $>1.2\,\text{ms}$ conservative / $>4.0\,\text{ms}$ combined):** At $5\,\text{V/cm}$, CW $\tau_{\rm eff}$ is $54.3\,\mu\text{s}$ ($2.86\times$ at $\Gamma=316$) and $187\,\mu\text{s}$ ($9.82\times$ at $\Gamma=2$), dark $\tau_{1/2} = 13.3\,\mu\text{s}$, and $\tau_{\rm chop}(0.67\,\text{ms}) = 31.5\,\mu\text{s}$ ($1.66\times\tau_0$) — all **$6.4\text{--}38\times$ below** $>1.2\,\text{ms}$. Reaching $\tau_{\rm chop} = 1.2 / 4.0\,\text{ms}$ requires **$E = 38.0 / 79.8\,\text{V/cm}$**. Explicitly noted the caveat that in a *continuous* low-$\Gamma$ trap ($\Gamma \le 10\,\text{s}^{-1}$) at $E = 10\,\text{V/cm}$ (twice Gersema *et al.*'s NaRb bound), CW Laplace $\tau_{\rm eff}$ reaches $6.7\text{--}28.7\,\text{ms}$, even though $\tau_{\rm chop}(0.67\,\text{ms}) = 77.3\,\mu\text{s}$ remains $15\times$ below $1.2\,\text{ms}$.

### Old vs. New Statements & Numbers (Dark-Trap Stray Fields)

| Regime & Observable | Previous Submission | Revised Submission |
|---|---|---|
| NaK $<10\%$ CW enhancement threshold | Implied up to $10\,\text{V/cm}$ (cited $<1\,\text{V/cm}$) | **$E \le 1.05\,\text{V/cm}$ ($\Gamma=316$), $3.00\,\text{V/cm}$ ($\Gamma=2712$), $5.32\,\text{V/cm}$ ($\Gamma=10^4$)** |
| NaK at $E = 10\,\text{V/cm}$ | $3.63\times\tau_0$ ($21.6\,\mu\text{s}$) at $\Gamma=316$; other $\Gamma$ / $\tau_{\rm chop}$ omitted | **$1.88\times$ ($\Gamma=2712$), $3.63\times$ ($316$), $7.91\times$ ($10$), $10.80\times$ ($2$, $64.4\,\mu\text{s}$); $\tau_{\rm chop}=12.8\,\mu\text{s}$ ($27\times$ below $>0.35\,\text{ms}$)** |
| NaRb $<10\%$ CW enhancement threshold | Claimed "$<10\%$ at $E < 5\,\text{V/cm}$" | **$E \le 0.83\,\text{V/cm}$ ($\Gamma=316$), $3.52\,\text{V/cm}$ ($\Gamma=10^4$)** |
| NaRb at $E = 5\,\text{V/cm}$ | Claimed "$<10\%$" | **$2.86\times$ ($\Gamma=316$, $54.3\,\mu\text{s}$), $9.82\times$ ($\Gamma=2$, $187\,\mu\text{s}$); $\tau_{\rm chop}=31.5\,\mu\text{s}$ ($38\times$ below $>1.2\,\text{ms}$)** |
| Field needed to match Gersema *et al.* bounds ($\tau_{\rm chop}$) | *not computed* | **NaK: $49.9\,\text{V/cm}$ ($0.35\,\text{ms}$) / $98.8\,\text{V/cm}$ ($1.0\,\text{ms}$); NaRb: $38.0\,\text{V/cm}$ ($1.2\,\text{ms}$) / $79.8\,\text{V/cm}$ ($4.0\,\text{ms}$)** |

---

## Reviewer Request 3: KRb $S_d = 6500\,\text{a.u.}$ Provenance & Suite 5 Master-Equation Error

> *"Please derive or source the KRb dipole spectral density $S_d = 6500\,\text{a.u.}$, which is hard-coded in `verify.py` and not mentioned in the write-up although all KRb electric-field scales depend on it (or remove those results), and replace the claim that the localized master equation captures the random-matrix results quantitatively with a stated error, since your own Suite 5 output shows differences of about a factor of two near onset (for example $4.32$ against $8.91$ at $\Omega = 0.5$) in a test limited to $J = 0$ to $2$."*

### What Was Changed
1. **Removed hard-coded `S_d = 6500 a.u.` completely and derived $S_d(\text{KRb+KRb})$ directly inside `verify.py` Suite 3:**
   - Implemented Man *et al.*'s pairwise heteronuclear dipole autocorrelation model (`2203.13598` Supplement Eq. (584)) directly inside Suite 3 DIM MD, validated to $0.6\%$ on NaK ($23{,}995 \pm 940$ vs. published $23{,}860\,\text{a.u.}$) and $1.3\%$ on RbCs ($38{,}771 \pm 1{,}491$ vs. published $39{,}264\,\text{a.u.}$) using Man *et al.*'s `diatom_dipole.pdf` curves.
   - Evaluated $S_d(\text{KRb+KRb})$ directly on $^{40}\text{K}^{87}\text{Rb}$ DIM MD trajectories using the published *ab initio* Aymar & Dulieu (`quant-ph/0502059` Basis B) $d_{\rm KRb}(r)$ curve ($d(7.64\,a_0)=0.589\,\text{D}$ vs. exp $0.574\,\text{D}$), yielding **$S_d(\text{KRb+KRb}) = 1{,}439 \pm 54\,\text{a.u.}$** ($\langle d^2\rangle/3 = 0.39\,\text{D}^2$), documented transparently in `SOLUTION.md` Sec. 2 along with a $+20\text{--}40\%$ relativistic dipole sensitivity bracket.
2. **Withdrew "captures quantitatively" for Eq. (7), expanded Suite 5 to both $J=0..2$ and $J=0..4$, and stated explicit errors + analytical Porter-Thomas formula (Eq. (8)):**
   - Replaced "captured quantitatively" with an explicit classification of Eq. (7) as a **semi-quantitative localization closure** carrying a stated error envelope benchmarked across $J=0..2$ ($R_{\rm sat}=9, \dim=108, 24$ realizations) and $J=0..4$ ($R_{\rm sat}=25, \dim=200, 16$ realizations) for both $s$-wave ($C^{-2}=1$) and $p$-wave ($C^{-2}=0.0037$).
   - Explicitly tabulated all `Loc/RMT` discrepancies (`SOLUTION.md` Sec. 5): $-61\%$ to $+10\%$ below onset ($\Omega \le 0.20$, still rejecting unlocalized FGR's $4.9\text{--}7.8\times$ premature jump), **$1.65\text{--}2.01\times$ ($s$-wave) and $2.68\text{--}3.70\times$ ($p$-wave) overshoot** in the onset window $\Omega \in [0.4, 1.0]$ due to the sharp self-consistent $\tanh$ cascade, and a **$1.62\text{--}1.97\times$ high-$\Omega$ offset** analytically explained by single-channel isolated-resonance Porter-Thomas skewness Eq. (8) (verified to $0.2\%$ on $N_0=60$ GOE: $0.654$ vs. $0.653$, reducing $R=25$ saturation from $25.00 \to 15.32$ vs. our $J=0..4$ $p$-wave RMT $15.43$).

### Old vs. New Numbers (KRb $S_d$ & Suite 5 RMT Benchmark)

| Quantity | Previous Submission | Revised Submission |
|---|---:|---:|
| $S_d(^{40}\text{K}^{87}\text{Rb})$ | `6500 a.u.` (hard-coded, unsourced) | **$1{,}439 \pm 54\,\text{a.u.}$** (direct DIM MD + Aymar-Dulieu Basis B) |
| KRb static $E_c$ ($\tau_0 = 23\,\mu\text{s}$) | $56.1\,\text{V/cm}$ | **$119.3\,\text{V/cm}$** |
| KRb reactive $E_c^{\rm react}$ ($360 / 170\,\text{ns}$) | $255.4 / 371.7\,\text{V/cm}$ | **$542.9 / 790.0\,\text{V/cm}$** ($387.8\text{--}542.9$ / $564.3\text{--}790.0\,\text{V/cm}$ rel. bracket) |
| Suite 5 RMT test scope | $J=0..2$ ($R_{\rm sat}=9$) only | **$J=0..2$ ($R_{\rm sat}=9$) AND $J=0..4$ ($R_{\rm sat}=25$) + $N_0=60$ Porter-Thomas test** |
| Stated Eq. (7) vs. RMT accuracy | Claimed "captured quantitatively" | **Semi-quantitative closure: $-61\%$ to $+10\%$ ($\Omega \le 0.2$), up to $1.65\text{--}2.01\times$ ($s$) / $2.68\text{--}3.70\times$ ($p$) overshoot in $\Omega \in [0.4, 1.0]$, $1.62\text{--}1.97\times$ Porter-Thomas offset at $\Omega=2.0$** |

---

## Additional Audit & Reproducibility Improvements
- **Updated DIM MD statistical sample and parallelization (`verify.py`):** Added `OPENBLAS_NUM_THREADS=1` before importing `numpy`/`scipy` (eliminating BLAS thread oversubscription on high-core-count hosts) and parallelized Suite 3 across 4 species (`48` trajectories, $0.68\,\text{ns}$ production), reducing total `verify.py` runtime from $178.7\,\text{s}$ ($423\,\text{s}$ on 256-core hosts) to **$66.7\,\text{s}$** while keeping all magnetic/Y20 ACFs within statistical error bars (e.g., $^{23}\text{Na}^{39}\text{K}$ $B_c^{\rm rot} = 31.9\text{--}43.2\,\text{T}$ vs. $30.9\text{--}41.7\,\text{T}$; $B_c^{\rm dia} = 67.5\,\text{T}$ vs. $69.3\,\text{T}$; $^{87}\text{Rb}^{133}\text{Cs}$ $B_c^{\rm rot} = 6.1\text{--}8.5\,\text{T}$, $B_c^{\rm dia} = 19.7\,\text{T}$ vs. $20.0\,\text{T}$). All tables in `SOLUTION.md` match the numbers reproduced by the revised `verify.py`.
- **Citation and metadata corrections:** Fixed the first-author initial on `arXiv:2604.12063` from "H. Xu" to **K. B. Xu** (Kevin B. Xu & John L. Bohn); added the four newly opened primary sources (`quant-ph/0502059`, `2002.04431`, `2109.08016`, `2002.05140`) to `## Sources`; and updated the GitHub prior-submissions check in `## Comparison with known results` to record issue `#12703`.
