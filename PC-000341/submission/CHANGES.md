# Summary of Revisions Addressing Review on Issue #11545 (PC-000341)

This revision addresses both numbered reviewer requests on issue `#11545` in full across `SOLUTION.md` and `verify.py`.

---

## Request 1: Credit earlier perfect-correlation results and narrow the novelty claim of Theorem 1

**Reviewer request:** Credit Toro\v{s} et al. (arXiv:2007.15029, Sec. III, after Eqs. 53–57) for already stating that common technical noise does not change the degree of entanglement (only the value of a particular witness), and credit Bulling et al. (arXiv:2604.22593, Eqs. 104–105) for already deriving the closed-form logarithmic negativity for a single perfectly correlated noise source; present the new part of Theorem 1 as the extension to general correlation $r$ with local dephasing rather than as overturning Toro\v{s} et al.

**Changes made:**
1. **Removed all framing claiming to "overturn" Toro\v{s} et al.:** In `SOLUTION.md` (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Comparison with known results`) and `verify.py`, we explicitly credit Toro\v{s} et al. (arXiv:2007.15029, Sec. III, immediately after Eqs. 53–57) for already stating that common technical acceleration noise leaves the degree of entanglement intact and only degrades the value of a particular witness (such as the fixed Chevalier witness $W_1$ that they evaluate in Eqs. 64–67).
2. **Explicitly credited Bulling et al. (arXiv:2604.22593, Appendix D.2.2, Eqs. 104–105) and fixed equation numbering:**
   - Credited Eqs. (104)–(105) for already providing the closed-form logarithmic negativity for a single perfectly correlated ($r=+1, \Gamma_D=0$) shield-movement noise source.
   - Corrected the mislabeled equation citation from `"Eq. (D15)"` to the actual arXiv equation numbers **`Appendix D.2.2, Eqs. (103)–(105)`** (noting that the printed asymmetric Eq. 104 omits the square on $\sinh(2\gamma_A\gamma_B)$, whereas their symmetric Eq. 105 already has $\sinh^2(2\gamma^2)$).
   - Added explicit numerical checks in `verify.py` (Sec. 1.3) for all three equations: Eq. (105) exact match ($E_N = 0.30343414$), Eq. (104) fixed vs. typo ($0.17172163$ vs. $0.18365379$), and the multi-interaction Eq. (103) at effective partial correlation $r_{\rm eff} = 0.4472$ ($E_N = 0.13407497$, error $3.1\times 10^{-16}$).
3. **Narrowed and sharpened the novelty claim of Theorem 1:** Reframed Theorem 1 accurately as the **extension of these $r=1, \Gamma_D=0$ results to arbitrary correlation $r \in [-1, 1]$, arbitrary asymmetric local dephasing $\Gamma_{D,k} \ge 0$, and arbitrary sums of independent Gaussian noise channels** (solving Bulling et al. Eq. 103 in closed form), yielding:
   - the Sylvester Law of Inertia entanglement-breaking boundary over all separable initial two-qubit states;
   - the sharp **universal logarithmic RAN ceiling** $\Gamma_R^{\max}(|r|=1) = \operatorname{arsinh}(\sin^2(\phi_{\rm ent}/2)/\sinh\Gamma_D) - \Gamma_D$ showing that *any* nonzero local dephasing $\Gamma_D > 0$ introduces sudden death on the ensemble-averaged state (illustrated on Toro\v{s} et al.'s $\Phi_{\rm eff}=0.015\,\text{rad}$ benchmark, where $\Gamma_D=10^{-3}$ gives $\Gamma_{\rm n}^{\max}=0.0552$);
   - the explicit passive 5-setting adaptive local-Pauli witness $\mathcal{W}_{\rm opt}(\theta,\beta)$ saturating PPT without active real-time noise tracking.
4. **Source hygiene:** Trimmed `## Sources` strictly to the 13 sources actually downloaded, unpacked, and verified verbatim (removing 4 uncited references from the earlier draft), with verified arXiv IDs, DOIs, and URLs.

---

## Request 2: State exact-gradient-matching & zero-differential-rotation assumptions next to every tabletop-noise result, and correct the open-requirements paragraph

**Reviewer request:** State next to each tabletop-noise result ($\Gamma_R \approx 9\times 10^{13}$, $N_{3\sigma} = 1{,}650$, and the 10 Hz benchmark) that it assumes exactly matched magnetic gradients and no differential rotation, and correct the open-requirements paragraph because $10^{-8}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$ requires $\delta\eta/\eta \approx 5\times 10^{-8}$ for uncorrelated mismatch ($\approx 2\times 10^{-7}$ if fully correlated between $A$ and $B$, at $\Gamma_D = 10^{-3}$), whereas $\delta\eta/\eta \sim 10^{-4}\text{–}10^{-6}$ leaves no entanglement at that noise level.

**Changes made:**
1. **Explicit caveats attached to EVERY tabletop-noise figure:** Across `Result`, `Derivation`, `Verification`, `Comparison with known results`, and `verify.py` console output, every single occurrence of the tabletop-noise results ($\Gamma_R = 8.99\times 10^{13}$, $N_{3\sigma} = 1{,}650$ / $561$, the 25% mass-mismatch immunity check, and the fast 10 Hz benchmark $\Gamma_R = 8.99\times 10^{14}$, $N_{3\sigma} \approx 5.2$) now explicitly states alongside it that it assumes **idealized, exact magnetic-gradient matching ($\delta\eta/\eta = 0$) and zero differential rotation ($\delta\ddot{\alpha}_y = 0$)**.
2. **Corrected the open-requirements paragraph (`## Which open part`) and aligned all engineering budgets:**
   - Replaced the erroneous claim that $\delta\eta/\eta \lesssim 10^{-4}\text{–}10^{-6}$ suffices at tabletop $10^{-8}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$ with the exact self-consistent trade-off:
     - **Direct operation at $S_{aa}^{1/2} = 10^{-8}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$** requires:
       - Benchmark I ($\Gamma_D = 10^{-3}, F=1.00$): $\delta\eta/\eta < 5.40\times 10^{-8}$ (uncorrelated $r_{\rm res}=0$) or $\delta\eta/\eta < 1.79\times 10^{-7}$ (fully correlated $|r_{\rm res}|=1$, using the adaptive 13-setting logical witness $\mathcal{W}_{\rm DFS,opt}$; $5.79\times 10^{-8}$ with fixed 9-setting $\mathcal{W}_{\rm DFS}$).
       - Benchmark I ($N_{3\sigma}=1{,}650$ point, $\Gamma_D = 10^{-2}, F=0.98$): $\delta\eta/\eta < 4.70\times 10^{-8}$ ($r_{\rm res}=0$) or $< 7.26\times 10^{-8}$ ($|r_{\rm res}|=1$, adaptive PPT; $4.94\times 10^{-8}$ with fixed $\mathcal{W}_{\rm DFS}$).
       - Benchmark II (10 Hz fast protocol, $m=10^{-13}\,\text{kg}, \tau=0.1\,\text{s}, \Gamma_D=10^{-2}, F=0.98$): $\delta\eta/\eta < 4.29\times 10^{-8}$ ($r_{\rm res}=0$) or $< 6.67\times 10^{-8}$ ($|r_{\rm res}|=1$, adaptive PPT; $5.31\times 10^{-8}$ with fixed $\mathcal{W}_{\rm DFS}$).
       - Rotational stability at $L_z = 100\,\mu\text{m}, \Gamma_D=10^{-3}, F=1$: $S_{\ddot\alpha_y}^{1/2} \le 5.40\times 10^{-12}\,\text{rad s}^{-2}/\sqrt{\text{Hz}}$ (differential twist, $r_{\rm rot}=0$) or $\le 1.79\times 10^{-11}\,\text{rad s}^{-2}/\sqrt{\text{Hz}}$ (rigid-body chip rotation, $r_{\rm rot}=+1$).
     - **Realistic gradient matching $\delta\eta/\eta \in [10^{-6}, 10^{-4}]$:** Leaves **identically zero entanglement ($E_N = 0$)** at $S_{aa}^{1/2} = 10^{-8}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$, and instead pairs with intermediate seismic isolation down to $S_{aa}^{1/2} \le 5.40\times 10^{-12}\text{--}5.40\times 10^{-10}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$ ($r_{\rm res}=0$) or $1.79\times 10^{-11}\text{--}1.79\times 10^{-9}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$ ($|r_{\rm res}|=1$, at $\Gamma_D=10^{-3}, F=1$; $4.70\times 10^{-12}\text{--}7.26\times 10^{-10}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$ at $\Gamma_D=10^{-2}, F=0.98$).
3. **New full $16\times 16$ numerical verifications added in `verify.py` (Sec. 2.4) & tables in `SOLUTION.md` (`Verification`, item 5):**
   - Verified every cutoff directly on the $16\times 16$ density matrix ($0.99\times$ cutoff strictly entangled, $1.01\times$ cutoff $E_N = 0$).
   - Verified with assertions that $\delta\eta/\eta \in \{10^{-4}, 10^{-5}, 10^{-6}\}$ gives $E_N = 0$ at $10^{-8}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$ across all three operating points and both $r_{\rm res}=0$ and $|r_{\rm res}|=1$.
   - Added a full quantitative $(\lambda_{\min}, E_N)$ survival sweep vs. $\delta\eta/\eta$ at $S_{aa}^{1/2}=10^{-8}\,\text{m s}^{-2}/\sqrt{\text{Hz}}$, a table of compatible $S_{aa,\max}^{1/2}$ vs. $\delta\eta/\eta \in \{10^{-4}, 10^{-5}, 10^{-6}, 10^{-7}, 10^{-8}\}$, and verification of the 13-setting adaptive logical witness $\mathcal{W}_{\rm DFS,opt}$ saturating the correlated-mismatch $16\times 16$ PPT eigenvalue to $<10^{-13}$.
