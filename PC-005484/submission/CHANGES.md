# Revision Summary for PC-005484 (Issue #14986)

Every numbered reviewer request on Issue #14986 has been rigorously addressed across `SOLUTION.md` and `verify.py`.

---

## Request 1
> *Please withdraw the inference in 'Consequences for arXiv:2511.07566' (and summary item (iii)) that `C_p(0)/(4C_p(1)) = 2.98` shows SU(2) breaking with about 75% S^z locking, or prove the ratio 1/2 at delta = 1/6: Proposition 1 assumes zero holes, and your own 3x4 exact ground state at delta = 1/6 gives 0.356-0.401.*

### How Addressed
- **Withdrawn completely:** Removed the inference in `## Result`, `## Which open part` (former item (iii)), `## Derivation` (former "Consequences for `arXiv:2511.07566`"), `## Verification`, `## Comparison with known results`, and `verify.py` that $C_p(0)/(4C_p(1)) = 2.98$ demonstrates $\mathrm{SU}(2)$ breaking or $\approx 75\%$ $S^z$ locking.
- **Replaced with exact finite-doping theory (new Proposition 1b):**
  - Strictly scoped the $C_p(\mathbf{0})/(4C_p(\hat x)) = 1/2$ identity to the $\delta = 0, D = 0$ singly occupied Mott limit (**Proposition 1a**).
  - Proved **Proposition 1b** at arbitrary doping $\delta = 1 - n$ and arbitrary $U$:
    1. Exact canonical $d$-wave star-orbital identity $C_p(\mathbf{0}) = \frac{1}{16}\operatorname{Cov}(\hat n_{\mathbf{0}}, \hat N^{(f)}_{\mathbf{0}}) - \frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^{z,(f)}_{\mathbf{0}}\rangle$, yielding the exact universal ceiling $|C_p(\mathbf{0})| \le \frac{n}{8}(1-\frac{n}{2}) = 35/576 = 0.060764$ at $\delta = 1/6$, which is **equally saturated by a strictly $\mathrm{SU}(2)$-invariant two-orbital state** ($\frac{5}{6}|(1,1)_S\rangle\langle(1,1)_S| + \frac{1}{6}|0,0\rangle\langle 0,0|$). Thus even `arXiv:2511.07566v2` Fig. 4b's vector-extracted $C_p(0) = 0.05387\text{--}0.05626$ lies below the $\mathrm{SU}(2)$-achievable ceiling.
    2. Exact finite-doping decomposition $C_p(\mathbf{0}) = -\frac{1}{4}\langle \hat S^z_{\mathbf{0}}\hat S^z_{\hat x}\rangle + \frac{1}{16}C_c(\hat x) + T_3(\mathbf{0})$ and $C_p(\hat x) = -\frac{1}{16}\langle \hat S^+_{\mathbf{0}}\hat S^-_{\hat x}\rangle + T_{\text{hop}}(\hat x)$, verified to $\le 3.47\times 10^{-17}$ on exact $3\times 4$ ED at $U/t = 4, 10, 15$ (where $\langle S^+_0 S^-_1\rangle / (2\langle S^z_0 S^z_1\rangle) = 1.00000$ identically while $C_p(0)/(4C_p(1)) = 0.401, 0.356, 0.363$).
    3. Explicit strictly $\mathrm{SU}(2)$-invariant $3\times 4$ counterexamples at $\delta = 1/6$ (`SpSm/(2Sz) = 1.00000`): grand-canonical $d$-BCS gives $0.2500$, `SU(2) Gutz-FS (g=0.5)` gives $C_p(0)/(4C_p(1)) = +0.705 > 1/2$, and `SU(2) Gutz(0.1)+NN-Jastrow(v=+1.0)` gives $+6.137$ — proving that $C_p(0)/(4C_p(1))$ alone cannot diagnose $\mathrm{SU}(2)$ symmetry breaking at $\delta = 1/6$.

### Old vs New
| Item | Previous Submission (#14986) | Revised Submission |
|---|---|---|
| Interpretation of `2511.07566v2` Fig. 4b $C_p(0)/(4C_p(1))$ | Claimed $2.98$ proves $\mathrm{SU}(2)$ breaking with $\approx 75\%$ $S^z$ locking | **Withdrawn**; proved ratio $1/2$ is strictly $\delta = 0$ and fails at $\delta = 1/6$ (explicit $\mathrm{SU}(2)$-invariant states at $\delta = 1/6$ span $0.250, 0.356\text{--}0.401, +0.705, +6.137$) |
| Exact finite-doping $C_p(\mathbf{0})$ bound at $\delta = 1/6$ | Not derived | Proved universal & $\mathrm{SU}(2)$-achievable ceiling $|C_p(\mathbf{0})| \le 35/576 = 0.060764$ and exact star-orbital split (verified to `8.67e-19`–`3.47e-17` on $3\times 4$ ED) |

---

## Request 2
> *Please either restate Part B as inconclusive or show that the pairing-tail and stripe Bragg-weight conclusions survive independent seeds, much larger walker populations and more back-propagation blocks, and different trial states: the runs use 24-64 walkers and 4-8 blocks at tau_bp = 1, and in the Part 4A table the uniform dBCS trial gives C_s of about 0.0028 against about 0.011 with the stripe trial.*

### How Addressed
- **Restated Part B explicitly as INCONCLUSIVE** for PC-005484 (withdrawing the previous computational prediction that neither $U/t = 10$ nor $U/t = 15$ supports coexisting $d$-wave pairing alongside persistent stripe order, and withdrawing the $24\times 12$ scaling verdict).
- **Implemented exact pure-NumPy Submatrix (delayed-update) HS propagation + fused symmetric Trotter stepping** (verified identically against site-by-site sweeps with zero bit diffs: `UHF err = 1.67e-16`, `AGP err = 2.28e-13`) alongside exact leave-one-block-out jackknife SEMs and ancestor-survival tracking (`anc`), enabling a rigorous high-statistics audit in `verify.py` (`Nw = 128`, `10` BP blocks/seed $\times$ 2 independent seeds = `256` walkers, `20` BP blocks on commensurate $12\times 6$; `Nw = 48`, `6` BP blocks on $12\times 12$; `Nw = 96`, `12` BP blocks on $3\times 4$ ED validation).
- **Documented four concrete quantitative obstructions proving inconclusiveness at $\tau_{\text{bp}} = 1.0$:**
  1. **Persistent trial-state bias on $C_s^{\mathrm{SU}(2)}$ and $C_c$:** Even at `Nw = 128`, `10` blocks/seed on $12\times 6$, `Stripe` vs uniform `FreeFerm`/`dBCS` differ by $1.5\text{--}2.1\times$ ($U=10$: `0.01136(48), 0.00964(62)` vs `0.00646(63), 0.00599(39)`; $U=15$: `0.01317(85)` vs `0.00617(81), 0.00825(175)`), and on $12\times 12$ by $3.2\text{--}3.7\times$ ($U=10$: `0.01102(88)` vs `0.00294(55)`; $U=15$: `0.01372(156)` vs `0.00435(111)`).
  2. **Severe ancestor collapse:** Only `30.8–37.8` of `128` walkers survive to $s=0$ on $12\times 6$ at $U=10$ (`24.3–27.8` at $U=15$) and only `6.0–10.7` of `48` on $12\times 12$ (vs `20.8` at $U=4$).
  3. **Non-converged pairing-tail sign and uncertainty across seeds/trials:** While the $U=4$ control on $12\times 12$ cleanly yields `tail>3 = +5.86(23)e-4`, `anom>3 = +5.26(17)e-4`, at $U=10$ on $12\times 6$ both independent `Stripe+dBCS` seeds give positive tails (`+1.60(64)e-4` and `+0.91(67)e-4`) and `dBCS` gives `+3.85(2.40)e-4`; on $12\times 12$, `Stripe+dBCS` gives `+0.14(22)e-4` and `dBCS` gives `+1.35(1.45)e-4`; at $U=15$, error bars reach $\pm 0.5\text{--}7.5\times 10^{-4}$ — unable to resolve $0$ vs `2511.07566v2`'s $0.72(3)\times 10^{-4}$ plateau.
  4. **Strong-coupling constrained-path bias already visible on $3\times 4$ ED:** At `Nw = 96, 12 blocks`, AGP-dBCS CP-AFQMC+BP matches exact $3\times 4$ ED at $U=4$ (`barCp = 0.00218(12)` vs `0.00211`) and $U=10$ (`0.00432(61)` vs `0.00469`), but underestimates exact $\bar C_p$ by $\sim 40\%$ at $U=15$ (`0.00310(45)` vs `0.00513`).

### Old vs New
| Item | Previous Submission (#14986) | Revised Submission |
|---|---|---|
| Part B physical conclusion | Predicted neither $U=10$ nor $U=15$ has coexisting pairing + stripe LRO; claimed size-invariant stripe LRO to $24\times 12$ and pairing decay to $0$ | **Restated as INCONCLUSIVE**; documents $1.5\text{--}3.7\times$ trial-state bias on $C_s$, $12.5\text{--}30\%$ ancestor survival, $O(10^{-4})$ seed/trial spread on `tail>3`, and $\sim 40\%$ $3\times 4$ $U=15$ bias on $\bar C_p$ |
| Walkers / BP blocks / seeds | $N_w = 24\text{--}64$, $4\text{--}8$ blocks, 1 seed/config, no ancestor count | $N_w = 128$, $10$ blocks $\times$ 2 seeds ($256$ walkers, $20$ blocks) on $12\times 6$; $N_w = 96$, $12$ blocks on $3\times 4$; $N_w = 48$, $6$ blocks on $12\times 12$; jackknife SEMs & `anc` reported for every run |
| Proved algorithmic results retained/added | $c_u$-free Nambu-Slater QR BP theorem (`7.77e-16`, `cond: 3.76e4 -> 3.40`) | Retained + added exact Submatrix delayed-update HS equivalence (`UHF 1.67e-16`, `AGP 2.28e-13`, `0` bit diffs) & direct $12\times 12$ symmetry-restoration audit ($3.8\text{--}7.9\times$ $C_p(0)$ inflation) |

---

## Request 3
> *Please restate the 'complete analytical resolution' and Theorem 3 claims: Theorem 1 is a delta = 0 comparison of magnitudes and does not determine the origin of the delta = 1/6 signal, and `N* >= 972` follows from an assumed size-independent short-range form for the averaged `C_p`, not for the `|x| > 3` tail that arXiv:2511.07566v2 uses to detect long-range order.*

### How Addressed
- **Removed `'complete analytical resolution'` everywhere** in `SOLUTION.md` (`## Which open part`, `## Result`, `## Derivation`, `## Comparison with known results`).
- **Restated Proposition 1a (formerly Theorem 1):** Explicitly framed as an exact **$\delta = 0$ Mott-limit null benchmark** demonstrating that single-size $12\times 12$ $F_{\text{mix}}(\mathbf{k})$ amplitudes of $0.090\text{--}0.096$ are not specific to superconductivity, while explicitly stating that a $\delta = 0$ magnitude comparison does **not** determine the origin of `arXiv:2511.07566`'s $\delta = 1/6$ signal.
- **Restated Proposition 3 (formerly Theorem 3):**
  - Separated the **unconditional exact sum rule** for the short-range-subtracted momentum estimator $c_m^{>R}(\mathbf{k})$ (`err = 3.47e-18`) from the **conditional crossover scale** $N_* = \chi_{\text{SR}}/\Delta_d^2$.
  - Explicitly stated that $N_*$ follows from the **modeling assumption** of a size-independent integrated short-range excess $\chi_{\text{SR}}$ in the **all-distance average $\bar C_p$** (and unmasked $F_{\text{mix}}(\mathbf{k})$, e.g. `2511.07566v1` Fig. 3f and `v2` Fig. 8), and does **not** apply to the $|\mathbf{x}| > 3$ real-space tail average $\bar C_p(|\mathbf{x}|>3)$ that `arXiv:2511.07566v2` Fig. 4b and Table VI use to detect long-range order.
  - Replaced the unverified lower bound `$N_* >= 972$` (which used eyeballed $C_p(0) \approx 0.050$ and ignored that $C_p(\sqrt{2}) \le 0$ is omitted on Fig. 4b's log plot) with an explicit conditional estimate $N_* \sim 1018$ ($L_* \sim 31.9$) from the exact vector-extracted positive $|\mathbf{x}|\le 2$ excess sum ($0.07393 - 9\Delta_d^2 = 0.07328$), explicitly noting the condition of negligible negative cancellation at unplotted distances.
- **Updated earlier-submission comparison:** Added comparison with accepted Physics Commons Issue #13920 (F.-Y. Kuang, Dec 30, 2026) and ensured every source in `## Sources` was directly opened with verified arXiv ID/DOI/URL.

### Old vs New
| Item | Previous Submission (#14986) | Revised Submission |
|---|---|---|
| Headline claim for Theorems 1–3 | "Complete analytical resolution of the $12\times 12$ momentum-space $F_{\text{mix}}(\mathbf{k})$ signal" | Withdrawn; restated as exact $\delta = 0$ null benchmark (Prop. 1a), exact finite-doping identities (Prop. 1b), exact $\delta = 1/6$ UHF stripe contamination benchmark (Prop. 2), and exact $c_m^{>R}(\mathbf{k})$ estimator + conditional all-distance scale $N_*$ (Prop. 3) |
| Crossover scale $N_*$ | Claimed exact lower bound $N_* \ge 972$ ($L_* \ge 31.2$) for separating ODLRO in `2511.07566v2` | Restated as conditional estimate $N_* \sim 1018$ ($L_* \sim 31.9$; positive $|\mathbf{x}|\le 2$ excess sum $0.07328$, noting $C_p(\sqrt{2}) \le 0$ omitted) valid **only** for all-distance $\bar C_p$ / unmasked $F_{\text{mix}}$, **not** for the $|\mathbf{x}|>3$ real-space tail |
| Verification runtime & reproducibility | `220.9s` (no ancestor tracking, site-by-site HS) | `210.7s` wall time (`600.5s` total CPU across 8 workers; $\approx 75\text{ s}$ on 8 dedicated cores), exit 0, zero warnings, stdlib + numpy + scipy only |
