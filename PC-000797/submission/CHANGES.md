# Changes Made in Revision 1 of PC-000797 (Addressing Issue #11886)

This revision directly addresses all three reviewer requests raised on `OpenRSI-Foundation/physics-commons#11886`, verified offline by [verify.py](verify.py) (exit code `0`, runtime `~16–31 s`, zero `RuntimeWarning`s).

---

## Reviewer Request 1
> *Please limit the loss-exponent floor of 1/4 to the transient-limit truncation ($M_{qq} = a_2 q^2$), because Chen et al.'s full model at their published parameters, evaluated with your own function, gives $\beta''$ below 0.25 inside your fitted band (at 7.2 Pa about 0.245 at 2 Hz and 0.158 at 10 Hz), and revise the statements that their model or every affine model cannot do this, including the claimed refutation of their transition-mobility explanation, which your comparison of their two equations tests only for the published form of that mobility.*

### Exact Changes Made
1. **Strictly limited Theorem 1 (and Theorems 2–3) to the transient-limit truncation ($M_{qq} = a_2 q^2$):**
   - Revised the title, statement, derivation, and all discussions of Theorem 1 in [SOLUTION.md](SOLUTION.md) and [verify.py](verify.py) so that the exact floor $\beta'' > 1/4$ (and its affine/Voigt convexity corollary) applies **strictly to the transient-limit truncation** (`arXiv:2104.11868` Eqs. `e19`–`e21`, $M_{qq} = a_2 q^2$ for all $q > 0$, plus its single-power-law generalization $M_{qq} \propto q^{\alpha_{\rm mob}}$).
   - Removed all claims that Chen et al.'s full model Eq. (`e37`) or "every affine model" cannot produce $\beta'' < 0.25$ or is universally trapped at $\text{RMSLE} \ge 0.2218$. Scoped the Mulla et al. (2019) fit comparison explicitly to **the tested homogeneous and affine Voigt models using Chen et al.'s published mobility Eq. (`e34`)**.
2. **Added explicit verification of Chen et al.'s full model Eq. (`e37`) dropping below $\beta'' = 0.25$ inside the fitted band:**
   - Added Section 1f and Section 4c local-slope diagnostics in [verify.py](verify.py) confirming that at Chen et al.'s published parameters ($\gamma_1 = 1.71, \gamma_2 = 35.9, \tau_{\rm off} = 0.0085\text{ s}$) and $\sigma = 7.2\text{ Pa}$, full Eq. (`e37`) crosses $\beta'' = 0.25$ at **$\omega = 1.727\text{ Hz}$**, giving **$\beta''(2\text{ Hz}) = 0.2447$** and **$\beta''(10\text{ Hz}) = 0.1578$** (peaking at $57.45\text{ Hz}$), and crosses $0.25$ inside $[1.727, 8.757]\text{ Hz}$ across all 8 prestresses.
   - Also documented that Chen et al.'s joint refit ($\tau_{\rm off} = 0.05520\text{ s}$) drops below $0.25$ by $0.5\text{ Hz}$ ($+0.2204 \to -0.0101$ at $10\text{ Hz}$), while still remaining governed by the transient-limit truncation at $0.015\text{–}0.1\text{ Hz}$ ($\beta'' = +0.2891 \to +0.2706$).
3. **Narrowed the transition-mobility statement strictly to the published form Eq. (`e34`):**
   - Replaced the earlier "refutation of Chen et al.'s cusp/transition-mobility hypothesis" with an exact, narrow statement: comparing Eq. (`e20`) against Eq. (`e37`) tests **only Chen et al.'s published transition mobility Eq. (`e34`)**.
   - Added dominant-wavenumber quantiles in Section 4a of [verify.py](verify.py): for Eq. (`e34`) at $\sigma = 7.2\text{ Pa}$, the $q \sim q_c$ factor and $\tilde\chi_p$ change $K''$ by only $-1.41\%$ at $0.015\text{ Hz}$ ($0.46\%$ of $\operatorname{Im}\tilde\chi_t$ at $q/q_c > 0.5$) and $-4.53\%$ at $0.100\text{ Hz}$ ($2.13\%$ at $q/q_c > 0.5$), whereas at $2\text{–}10\text{ Hz}$ they lower $K''$ by $-20.29\%$ to $-38.49\%$. Explicitly noted that alternative transition mobilities modifying $M_{qq}$ well below $q_c$ are **not** excluded by this comparison.

---

## Reviewer Request 2
> *Please either remove the claimed match to the living-cell stiffness–exponent hinge slope or fix $\sigma/\sigma_c$ from independent data, since `verify.py` sets it by hand (23.4 and 15) and the computed slope varies from about 0.11 to 0.01 as that value goes from 1 to 200.*

### Exact Changes Made
1. **Completely removed the claimed match to the living-cell Kollmannsberger–Fabry hinge slope ($0.03542$):**
   - Deleted the previous claim that Regime-I Reuss-Gamma ($\alpha \in [0, 0.25]$) matches the living-cell hinge slope ($0.03410\text{–}0.03601$ vs. $0.03542$) from Result, Which open part, Verification, Comparison with known results, and [verify.py](verify.py) (removing the hand-chosen `x_ref = 23.4` and `15.0` match assertions).
   - Stated plainly that independent living-cell measurements do not tightly fix $\sigma/\sigma_c(\omega)$ (which depends on unmeasured in-vivo $\ell_c, \tau_{\rm off}, \rho, \alpha$), and that the previous $x = 23.4$ and $15$ values were set by hand.
2. **Added transparent full sensitivity sweep over $x = \sigma/\sigma_c \in [1, 200]$ and matched-$\beta'$ comparison:**
   - Section 4e of [verify.py](verify.py) and Verification §3 of [SOLUTION.md](SOLUTION.md) now tabulate $-\frac{d\beta'}{d\ln K'}$ across $x \in \{1, 2, 5, 10, 15, 23.4, 50, 100, 200\}$:
     - Homogeneous: `0.14475` ($x=1$) $\to$ `0.00320` ($x=200$)
     - Reuss-Gamma $\alpha = 0.65$: `0.12484` ($x=1$) $\to$ `0.01594` ($x=200$)
     - Reuss-Gamma $\alpha = 0.25$: `0.11763` ($x=1$) $\to$ `0.01438` ($x=200$)
     - Reuss-Gamma $\alpha = 0.00$: `0.11060` ($x=1$) $\to$ `0.01091` ($x=200$)
   - Also tabulated $-\frac{d\beta'}{d\ln K'}$ at matched $\beta' \in \{0.15, 0.20, 0.25\}$, showing that fixed-$\alpha$ models do **not** yield a constant Kollmannsberger–Fabry hinge slope.
3. **Retained only the data-pinned reconstituted-actin comparison (zero hand-chosen $x$):**
   - On Mulla et al. (2019) ACTN4–actin across the actual experimental stress range $\sigma \in [0.2, 7.2]\text{ Pa}$ ($[0.015, 1.0]\text{ Hz}$ $\beta'$ vs. $\ln K'(0.0894\text{ Hz})$), the data-pinned slopes are: Experiment `0.07960`, Chen published Eq. (`e37`) `0.09773`, Non-Affine Reuss-Gamma global fit ($\alpha = 0.655$) `0.07434`.

---

## Reviewer Request 3
> *Please describe the living-cell percentages as the split between the two terms of Rigato et al.'s fitted double power law rather than as resolved mechanism proportions, unless you fit the competing models to the cell data, because that split alone does not distinguish glassy barrier hopping from crosslinked filament bending.*

### Exact Changes Made
1. **Relabeled all Rigato et al. (2017) percentages everywhere as the phenomenological split between the two terms of Rigato et al.'s fitted double power law:**
   - Replaced all wording referring to a "multi-mechanism budget" or "resolved mechanism proportions" ("slow collective relaxation" vs. "single-filament tensed bending modes") in [SOLUTION.md](SOLUTION.md) and [verify.py](verify.py) with **the phenomenological split between the low-frequency weak power-law term $A(if/f_0)^\alpha$ and the high-frequency steep power-law term $B(if/f_0)^\beta$ of Rigato et al.'s (2017) fitted double power law** ($f_0 = 1\text{ kHz}$ in Table 1).
   - Explicitly noted in [SOLUTION.md](SOLUTION.md) and [data/PROVENANCE.md](data/PROVENANCE.md) that raw broadband $(G', G'')$ cell measurements from Rigato et al. (2017) are not openly deposited (available only upon request), so direct competing-model fits to raw living-cell prestress-and-frequency data remain open.
2. **Added a direct quantitative linear-rheology degeneracy proof in Section 5e of [verify.py](verify.py):**
   - Mapped all 7 Rigato et al. low-frequency exponents $\alpha \in [0.05, 0.27]$ simultaneously into passive SGR ($x_{\rm SGR} = 1 + \alpha \in [1.05, 1.27]$) and Regime-I Non-Affine Transient Networks ($\alpha_{\rm tens} = \frac{1-6\alpha}{2} \in [-0.31, +0.35]$).
   - Verified numerically on Rigato et al.'s Untreated 3T3 low-frequency term $A(if/f_0)^{0.21}$ across $[1\text{ Hz}, 1\text{ kHz}]$ that passive SGR ($x_{\rm SGR} = 1.21, \Gamma_0 = 10^8\text{ Hz}$) matches to **$0.0028\%$** max complex relative error and Regime-I Non-Affine Reuss-Gamma ($\alpha_{\rm tens} = -0.13, x_{1\rm kHz} = 10^5$) matches to **$0.1048\%$**, directly demonstrating why the two-term double-power-law split alone cannot distinguish glassy barrier hopping from crosslinked filament bending.

---

## Additional Accuracy & Hygiene Improvements
- **Converged Peak-vs-Trough threshold $\Pi_c(\alpha, \bar X)$:** Increased frequency grid resolution (`ngrid = 450 -> 2000`) and evaluated the exact permanent plateau modulus $\hat G_p(\bar X) = [\tilde\chi_p(\bar X)]^{-1}$ (instead of finite-$\bar W = 10^3$ approximation), refining $\Pi_c(\bar X=0)$ from `0.01050` to **`0.01024`** ($\bar W_{\rm pk}: 0.5660 \to 0.5615$) and $\Pi_c(\bar X=5)$ from `0.00219` (`4.79x`) to **`0.00216`** (**`4.74x`**, homogeneous), `0.00475` (`2.21x`) to **`0.00472`** (**`2.17x`**, Reuss $\alpha = 0.00$), and `0.00362` (`2.90x`) to **`0.00354`** (**`2.89x`**, Reuss $\alpha = 0.65$).
- **Links, provenance, and prior-submission record:** Removed all absolute filesystem paths from [SOLUTION.md](SOLUTION.md) (replaced with relative links `[verify.py](verify.py)`, `[CHANGES.md](CHANGES.md)`, `[data/PROVENANCE.md](data/PROVENANCE.md)`), updated `Comparison with known results` to record issue `#11886`, and verified directly that every source listed in `## Sources` was opened and inspected.
