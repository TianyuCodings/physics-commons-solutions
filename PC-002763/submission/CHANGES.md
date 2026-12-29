# Revision Changelog for PC-002763 (GitHub Issue #10594)

This revision addresses Reviewer Request 1 (`pc-intake:revision-1`, comment on `https://github.com/OpenRSI-Foundation/physics-commons/issues/10594`) and all five review notes recorded in Issue #10594, bringing `SOLUTION.md`, `verify.py`, and the corresponding `README.md` summary into 1-to-1 alignment with the Issue #10594 text.

---

## 1. Point-by-Point Response to Reviewer Request 1

> **Reviewer Request 1**: *"Please bring SOLUTION.md and README.md into line with the issue text by removing the untuned caps (4.45e-24, 3.87e-22 and 3.36e-20 G) and the statements that every SU(2)xU(1) kinetic-coupling model needs this tuning as a proved or structural result, including in the summary, classification and comparison sections, and by stating the tuning only for couplings that change the Z mass and reach order one after electroweak symmetry breaking at a total energy density below the potential step; the cap step does not follow, because on your own background I_Y is still about 4e5 at H_trans and the uncancelled loop force there is negligible compared with the bare potential slope, so the transition is not prompt (a simple slow-roll estimate gives tens of thousands of e-folds of vacuum-driven expansion before I_Y nears 1, which the assumed matter, radiation or kination history leaves out)."*

### Every Change Implemented

1. **Complete removal of the invalid untuned $B_0$ caps (`4.45e-24 G`, `3.87e-22 G`, `3.36e-20 G`)**:
   - **Removed** from `SOLUTION.md` (`## Result`, `## Derivation` Proposition 4, and `## Comparison with known results`) and from `verify.py` (removed `B_untuned_MD`, `B_untuned_RD`, `B_untuned_kin`, `B_base_5`, their print lines, and `assert B_untuned_kin < 1e-18`).
   - Verified via grep that zero occurrences of `4.45`, `3.87`, `3.36`, or `B_untuned` remain in `SOLUTION.md` or `verify.py`.

2. **Complete removal of all claims that *every* $SU(2)_L \times U(1)_Y$ kinetic-coupling model requires this tuning as a proved or structural result**:
   - Removed every instance of "universal SM $Z$-boson 1-loop obstruction", "every weak-coupling $SU(2)_L \times U(1)_Y$ kinetic-coupling model", "unavoidable", "irreducible radiative cost", "structural no-go", and "proved in Proposition 4" across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`, as well as in `verify.py` docstrings and Test 8 headers.
   - Re-scoped Proposition 1–3 labels as model-class bounds derived inside our specific $I_Y \ge 1$, $k_{\mathrm{IR}} = 0.03\,\mathrm{Mpc}^{-1}$ weak-coupling setup, and replaced "is structurally mandatory" in Proposition 1 with accurate setup-scoped phrasing.

3. **Exact scoping of Proposition 4 (radiative-naturalness requirement, not a dynamical no-go)**:
   - Proposition 4 is now stated **strictly and exclusively** for kinetic couplings that:
     1. modify the broken-phase $Z$-boson mass $m_Z(\phi)$ (such as $-\frac{1}{4} I_Y^2(\phi) Y_{\mu\nu}Y^{\mu\nu}$ or equal-$SU(2)_L \times U(1)_Y$ $-\frac{1}{4} I^2(\phi)(Y_{\mu\nu}^2 + W_{\mu\nu}^a W^{a\,\mu\nu})$), **and**
     2. reach $I_Y(\phi) \sim \mathcal{O}(1)$ **after electroweak symmetry breaking** while the total cosmic energy density satisfies $\rho_{\mathrm{tot}} < |\Delta V_{\mathrm{CW}}^{(Z)}|$.
   - Explicitly lists the uncovered model classes across `## Result`, `## Which open part`, `## Derivation` (Proposition 4), and `## Comparison with known results`: models where $I_Y$ reaches $\mathcal{O}(1)$ while $\rho_{\mathrm{tot}} \gg (16\,\mathrm{GeV})^4$ or prior to EWSB (e.g., Kobayashi & Sloth 2019), photon-only couplings built from Higgs-dependent gauge-invariant operators that leave $m_Z$ fixed, and purely axial couplings ($I \equiv 1$, e.g., Yanagihara et al. 2024).

4. **Dynamical slow-roll and full coupled ODE verification of why a prompt-transition cap does NOT follow**:
   - Added `diagnose_uncancelled_cw()` to Test 8 of `verify.py` and documented the verified numbers in `SOLUTION.md` (`## Result`, `## Derivation` Proposition 4, `## Verification` Test 8b):
     - At $\mu = m_Z$: $H_{\mathrm{trans}} = 5.850 \times 10^{-17}\,\mathrm{GeV}$ ($N_{\mathrm{trans}} = 24.11$), $I_Y(N_{\mathrm{trans}}) = 4.176 \times 10^5$, bare potential slope $dV_{\mathrm{bare}}/d(\phi/M_{\mathrm{Pl}}) = -3.151 \times 10^3\,\mathrm{GeV}^4$, uncancelled 1-loop slope $dV_{\mathrm{CW}}^{(Z)}/d(\phi/M_{\mathrm{Pl}}) = -9.950 \times 10^{-6}\,\mathrm{GeV}^4$, ratio $|dV_{\mathrm{CW}}^{(Z)}/dV_{\mathrm{bare}}| = 3.16 \times 10^{-9} \ll 1$.
     - Slow-roll e-fold integral from $x_{\mathrm{trans}}$ to $x_{\mathrm{RH}}$: $N_{\mathrm{SR}} = 48{,}427.9$ e-folds (closed-form bottleneck formula: $48{,}307.2$ e-folds; full coupled Klein–Gordon + Friedmann ODE: $\Delta N_{\mathrm{vac}} = 48{,}428.2$ e-folds).
     - At $\mu = m_W$: $H_{\mathrm{trans}} = 3.895 \times 10^{-17}\,\mathrm{GeV}$ ($N_{\mathrm{trans}} = 24.38$), $I_Y(N_{\mathrm{trans}}) = 2.960 \times 10^5$, $dV_{\mathrm{bare}}/d(\phi/M_{\mathrm{Pl}}) = -1.376 \times 10^3\,\mathrm{GeV}^4$, $dV_{\mathrm{CW}}^{(Z)}/d(\phi/M_{\mathrm{Pl}}) = -1.143 \times 10^{-5}\,\mathrm{GeV}^4$, ratio $8.31 \times 10^{-9} \ll 1$, yielding $N_{\mathrm{SR}} = 28{,}983.2$ e-folds (analytic bottleneck $28{,}928.9$; full coupled ODE $\Delta N_{\mathrm{vac}} = 28{,}983.5$ e-folds).
     - This explicitly confirms the reviewer's diagnosis: the transition $I_Y \to 1$ is not prompt, and the tens of thousands of e-folds of vacuum-driven secondary expansion ($w \approx -1$) invalidate any assumed prompt matter, radiation, or kination history after $H_{\mathrm{trans}}$.

5. **Additional fixes addressing Issue #10594 Notes 1–5**:
   - **Scheme & on-shell robustness (Note 4)**: Verified in `verify.py` (Test 8a) that switching from $\overline{\mathrm{MS}}$ $\sin^2\theta_W = 0.23122$ to on-shell $\sin^2\theta_W^{\mathrm{OS}} \equiv 1 - m_W^2/m_Z^2 = 0.22305$ (so $m_Z c_W^{\mathrm{OS}} = m_W = 80.377\,\mathrm{GeV}$ identically) changes $\Delta V_{\mathrm{CW}}^{(Z)}$ only from $+6.0884 \times 10^4$ to $+5.8434 \times 10^4\,\mathrm{GeV}^4$ ($\mu = m_Z$) and from $+2.6989 \times 10^4$ to $+2.5585 \times 10^4\,\mathrm{GeV}^4$ ($\mu = m_W$), with $\mu$-independent third derivative $+8.1188 \times 10^3 \to +7.2884 \times 10^3\,\mathrm{GeV}^4$. Across all four combinations, $|\Delta V_{\mathrm{CW}}^{(Z)}|/\rho_{\mathrm{tot}}(N_{\mathrm{RH}}) \in (3.81\text{–}9.07) \times 10^{12}$, confirming robustness of the $\sim 10^{12}\text{–}10^{13}$ tuning ratio.
   - **Full literature audit & comparison (Notes 1 & 2)**: Opened and read all 8 relevant arXiv papers (`1303.7121`, `1403.5168`, `1408.4141`, `1602.05673`, `1903.02561`, `1904.11428`, `2312.07938`, `hep-ph/0112059`) plus GitHub Issue #10594 and repository search; recorded detailed notes in `work/PC-002763/literature.md`; replaced the old offline-environment note in `## Sources` and `## Comparison with known results`; explicitly connected Proposition 4 to Banks, Dine & Douglas (`hep-ph/0112059`) and compared Propositions 1–3 and the benchmark field strength against Kobayashi (2014), Kobayashi & Afshordi (2014), Fujita & Namba (2016), Kobayashi & Sloth (2019), Fujita & Durrer (2019), and Yanagihara et al. (2024).
   - **Benchmark conditionality and internal clarity (Note 5)**: Explicitly stated that $B_0(1\,\mathrm{Mpc}) = 4.93 \times 10^{-16}\,\mathrm{G}$ ($\gamma = 0$) and $9.57 \times 10^{-16}\,\mathrm{G}$ ($\gamma = 1.0$) are conditional on the counterterm cancellation and hand-chosen functions (and are not stronger than published $\sim 10^{-15}\,\mathrm{G}$ benchmarks), clarified that $T_{\mathrm{RH}} = 6.60\,\mathrm{MeV}$ is the nominal onset temperature ($\rho_{\mathrm{tot}}(N_{\mathrm{RH}}) = \frac{\pi^2}{30} g_* T_{\mathrm{RH}}^4$) vs the finite-rate Boltzmann peak plasma temperature $T_{\max} = 5.06\,\mathrm{MeV}$, and stated openly the $1.99 \times 10^{30}\times$ post-inflationary Stage-3 boost and the UV peak of $1.21 \times 10^{-11}\,\mathrm{G}$ at $k \sim 1.8 \times 10^5\,\mathrm{Mpc}^{-1}$.

---

## 2. Old vs. New Claims & Numbers Summary Table

| Item / Section | Previous Submission (`previous/SOLUTION.md` & `previous/verify.py`) | Revised Submission (`submission/PC-002763/`) |
|---|---|---|
| Untuned $B_0(1\,\mathrm{Mpc})$ caps (`## Result`, Prop. 4, `## Comparison`, `verify.py` Test 8) | Claimed $B_0^{\mathrm{untuned}}(1\,\mathrm{Mpc}) \le 4.45 \times 10^{-24}\,\mathrm{G}$ (MD), $3.87 \times 10^{-22}\,\mathrm{G}$ (RD), $3.36 \times 10^{-20}\,\mathrm{G}$ (kination), asserted `B_untuned_kin < 1e-18` | **Removed completely** from `SOLUTION.md` and `verify.py`; replaced by verified slow-roll + full-ODE dynamical audit proving why no prompt-transition cap follows ($I_Y(N_{\mathrm{trans}}) = 4.18 \times 10^5$, $\|dV_{\mathrm{CW}}/dV_{\mathrm{bare}}\| = 3.16 \times 10^{-9}$, $N_{\mathrm{vac}} = 4.84 \times 10^4$ e-folds at $\mu = m_Z$; $2.90 \times 10^4$ e-folds at $\mu = m_W$) |
| Scope of Proposition 4 (`## Result`, `## Which open part`, Prop. 4, `## Comparison`) | Claimed "Universal SM $Z$-boson 1-loop obstruction" and "every weak-coupling $SU(2)_L \times U(1)_Y$ kinetic-coupling model achieving $B_0(1\,\mathrm{Mpc}) \ge 10^{-16}\,\mathrm{G}$ structurally requires a $\sim 10^{-13}$ counterterm cancellation" | **Scoped strictly** to couplings that change $m_Z(\phi)$ and reach $I_Y \sim \mathcal{O}(1)$ *after* EWSB at $\rho_{\mathrm{tot}} < \|\Delta V_{\mathrm{CW}}^{(Z)}\|$; explicitly excludes models relaxing at $\rho_{\mathrm{tot}} \gg (16\,\mathrm{GeV})^4$ (or pre-EWSB), Higgs-dependent photon-only operators keeping $m_Z$ fixed, and axial-only ($I \equiv 1$) models |
| Scheme / on-shell check of $\Delta V_{\mathrm{CW}}^{(Z)}$ | Reported $\overline{\mathrm{MS}}$ $\sin^2\theta_W = 0.23122$ only ($\Delta V = +6.0884 \times 10^4$ at $\mu = m_Z$, $+2.6989 \times 10^4\,\mathrm{GeV}^4$ at $\mu = m_W$; $d^3V/dx^3 = +8.1188 \times 10^3\,\mathrm{GeV}^4$) | Retains all three $\overline{\mathrm{MS}}$ values and adds on-shell $\sin^2\theta_W^{\mathrm{OS}} = 1 - m_W^2/m_Z^2 = 0.22305$ ($+5.8434 \times 10^4$ at $\mu = m_Z$, $+2.5585 \times 10^4\,\mathrm{GeV}^4$ at $\mu = m_W$, $d^3V/dx^3 = +7.2884 \times 10^3\,\mathrm{GeV}^4$) and equal-$SU(2)\times U(1)$ $I_Y = I_W$ ($+7.0410 \times 10^5\,\mathrm{GeV}^4$ at $\mu = m_Z$), confirming tuning ratio $(3.81\text{–}9.07) \times 10^{12}$ |
| `## Which open part` | Listed offline-container restriction as reason (a) for `partial result` and claimed Prop. 4 was proved for all weak-coupling $SU(2)_L \times U(1)_Y$ models | Aligned directly with Issue #10594: states explicitly that a natural (untuned) $SU(2)_L \times U(1)_Y$-embedded model reaching $10^{-16}\,\mathrm{G}$ at $1\,\mathrm{Mpc}$ (via $I_Y \to \mathcal{O}(1)$ at $\rho_{\mathrm{tot}} \gg (16\,\mathrm{GeV})^4$ or Higgs-dependent photon-only operators) remains open |
| `## Sources` & `## Comparison with known results` | Cited offline network failure; did not open `1303.7121`, `1904.11428`, `2312.07938`, or prior papers | Opened and directly compared 8 arXiv papers (`1303.7121`, `1403.5168`, `1408.4141`, `1602.05673`, `1903.02561`, `1904.11428`, `2312.07938`, `hep-ph/0112059`) and GitHub Issue #10594; confirmed no other PC-2763 submissions exist |
| Conditional benchmark values (Tests 1–7 & Test 8 viability scan) | $B_0(1\,\mathrm{Mpc}) = 4.9264 \times 10^{-16}\,\mathrm{G}$ ($\gamma = 0$), $9.5742 \times 10^{-16}\,\mathrm{G}$ ($\gamma = 1.0$), $n_B = +0.00281$, $\min S = 123.78$, $\beta_{\mathrm{iso}} = 4.35 \times 10^{-113}$, runtime `72.11s` | **All valid benchmark numbers unchanged** and re-verified (`verify.py` from `/tmp`, runtime `72.78s`, exit code `0`); explicitly stated as conditional on the counterterm cancellation and hand-chosen functions, with nominal $T_{\mathrm{RH}} = 6.60\,\mathrm{MeV}$ vs $T_{\max} = 5.06\,\mathrm{MeV}$ clarified |

---

## 3. Aligned `README.md` / Issue #10594 Summary Block

In the Physics Commons materials repository (`PC-002763/README.md`), `README.md` mirrors `SOLUTION.md` with the problem title header and a `Reproduce` footer. The following concise summary block confirms complete 1-to-1 alignment between `SOLUTION.md`, `README.md`, and GitHub Issue #10594:

```markdown
# PC-2763: Hypercharge kinetic-coupling magnetogenesis: the Z-boson one-loop potential shifts by 6.1e4 GeV^4, so relaxing I_Y at MeV scales needs ~1e-13 tuning

### Which open part does this address?

A natural (untuned) SU(2)_L x U(1)_Y-embedded model reaching 1e-16 G at 1 Mpc remains open. Such a model could, for example, let I_Y reach O(1) while rho_tot >> (16 GeV)^4, or couple only to the photon through Higgs-dependent operators that keep m_Z fixed, while still passing the Schwinger and baryon-isocurvature limits.

### Result

With -(1/4) I_Y^2(phi) Y_{mu nu} Y^{mu nu} in the electroweak broken phase, m_Z^2(phi) = m_Z^2 (c_W^2 + s_W^2 / I_Y^2), so the SM Z-boson one-loop Coleman-Weinberg potential depends on phi and shifts between I_Y >> 1 and I_Y = 1 by Delta V_CW^(Z) = +6.0884e4 GeV^4 = (15.71 GeV)^4 in MS-bar at mu = m_Z (+2.6989e4 GeV^4 = (12.82 GeV)^4 at mu = m_W), with an exact mu-independent third derivative d^3 V_CW^(Z) / d(I_Y^-2)^3 |_{I_Y=1} = 3 s_W^6 m_Z^4 / (32 pi^2) = +8.1188e3 GeV^4 (using on-shell s_W^2 = 1 - m_W^2/m_Z^2 = 0.22305 gives +5.8434e4 GeV^4 at mu = m_Z, +2.5585e4 GeV^4 at mu = m_W, and +7.2884e3 GeV^4 for the third derivative). For any kinetic coupling that modifies m_Z(phi) and reaches I_Y ~ O(1) after electroweak symmetry breaking at a total energy density rho_tot < |Delta V_CW^(Z)|, maintaining the intended scalar trajectory requires the bare potential V_bare(phi) to cancel V_CW^(Z) to precision ~ rho_tot / |Delta V_CW^(Z)|; in our benchmark where I_Y relaxes near nominal T_RH = 6.60 MeV (peak SM temperature T_max = 5.06 MeV, rho_tot(N_RH) = 6.71e-9 GeV^4), the ratio is 9.07e12 at mu = m_Z (3.81e12-9.07e12 across mu in {m_W, m_Z} and MS-bar vs on-shell s_W^2), requiring a ~1e-13 cancellation. This naturalness requirement does NOT apply to couplings that reach O(1) while rho_tot >> (16 GeV)^4 (or pre-EWSB) or to Higgs-dependent photon-only operators that leave m_Z fixed, and no prompt-transition untuned B_0 cap follows: at H_trans = 5.850e-17 GeV (N_trans = 24.11), I_Y = 4.176e5 and |dV_CW^(Z)/dV_bare| = 3.16e-9, so the uncancelled potential drives 48,428 e-folds (28,983 e-folds at mu = m_W) of vacuum-dominated slow-roll expansion before I_Y nears 1. Conditional on this ~1e-13 cancellation and its hand-chosen C^infty functions, the explicit quintessential-tracker benchmark gives B_0(1 Mpc) = 4.9264e-16 G (gamma = 0) and 9.5742e-16 G (gamma = 1.0), with n_B = +0.00281 over k in [0.2, 20] Mpc^-1 (not new in amplitude relative to published ~1e-15 G benchmarks), while passing all perturbative, continuous-FLRW, collider/EFT, Delta N_eff, 450-point Schwinger, 1-loop perturbation, finite-conductivity MHD, and baryon-isocurvature checks.

### Claim

partial result

### Reproduce

`python3 -I submission/PC-002763/verify.py` (Python 3 stdlib, numpy, scipy only; no network; runtime ~73s; exit code 0).
```
