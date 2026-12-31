# Changes in Revision of PC-000227 (Issue #12585)

This revision directly addresses both numbered reviewer requests on issue #12585 (plus the arXiv title audit on cited references) by replacing the previous constant-factor approximation of the three-body continuum with a coupled-channel separable three-body Faddeev calculation of all three mesonic decay channels ($^3\mathrm{He}\pi^-$, $pd\pi^-$, and $ppn\pi^-$), and by correcting and narrowing the account of prior work.

---

## Reviewer Request 1

> *1. Please either calculate the three-body continuum (pd and ppn) widths with your corrections, or withdraw the claims that you reproduce the lifetime and resolve the theory discrepancy (and qualify the R3 tensions with MAMI that rest on the same construction): in verify.py the total width is essentially the Hildenbrand-Hammer LO total times an exchange factor and the constants 1.06 and 1.023, the 3He partial width almost cancels out, and these constants do not go to 1 as B_Lambda goes to 0, so near zero binding your function gives a central lifetime of roughly 235 to 244 ps instead of the free Lambda value of about 263 ps.*

### How it was addressed

1. **Replaced ad-hoc continuum rescaling with a coupled-channel separable 3-body Faddeev solver for $^3\mathrm{He}\pi^-$, $pd\pi^-$, and $ppn\pi^-$:**
   - Removed the previous `theory_eval` construction in `verify.py` (which scaled HH2020's LO total width by a Pauli factor and $B_\Lambda$-independent constants `1.060` [FSI bracket `1.000`–`1.119`] and `1.023`, causing $\Gamma({}^3\mathrm{He}\pi^-)$ to nearly cancel out of $\Gamma_{\mathrm{tot}}$ and yielding $\tau(B_\Lambda \to 0^+) = 242.72\,\mathrm{ps}$, FSI bracket $229.9\text{--}257.3\,\mathrm{ps}$).
   - Implemented a coupled-channel separable 3-body Faddeev solver in `verify.py` (Section 3) using rank-1 separable Yamaguchi $NN$ ($^3S_1$ & $^1S_0$) potentials plus a Hermitian rank-1 $3N$ force tuned to $B({}^3\mathrm{H}) = 8.4818\,\mathrm{MeV}$ (yielding $a_{1/2} = 0.637\,\mathrm{fm}$ vs. exp. $0.65\pm 0.04\,\mathrm{fm}$, $a_{3/2} = 6.314\,\mathrm{fm}$ vs. exp. $6.35\,\mathrm{fm}$) and physical daughter $B({}^3\mathrm{He}) = 7.7180\,\mathrm{MeV}$.
   - Verified the 3-body optical theorem below $ppn$ breakup ($E = -1.5, -0.2\,\mathrm{MeV}$, including 3NF and $\Sigma NN$) to $5\text{--}8 \times 10^{-8}$ ($LL$), $6\text{--}7 \times 10^{-15}$ ($SL$), and $7 \times 10^{-16}\text{--}1.2 \times 10^{-15}$ ($SS$), contour-angle invariance above breakup ($E = +5.0\,\mathrm{MeV}$) to $1.1 \times 10^{-4}$ ($LL$) and $3.9 \times 10^{-5}$ ($SL$), and partial-wave/quadrature convergence ($L_{\max}=2, n_k=7$ vs. $L_{\max}=3, n_k=9$ at $0.167\,\mathrm{MeV}$) to $0.06\%$ on $\Gamma_{\mathrm{tot}}$.

2. **Included explicit $\Sigma NN$ ($^{31}S_0$) interference directly inside the 3-body Faddeev equations for all three channels:**
   - Proved in the 64-dim spin-isospin algebra that $\langle T_{3N}=\frac{3}{2}|v_\Sigma\rangle \equiv 0$ and $\langle\xi_s|v_\Sigma\rangle/\langle\xi_t|v_\Lambda\rangle = +1/\sqrt{2}$ identically in both $\pi^-$ and $\pi^0$.
   - Propagated $|\Phi_\Sigma\rangle$ through the separable $3N$ Faddeev resolvent with $P_\Sigma(B_\Lambda) \propto \rho_{\Lambda N}(B_\Lambda) \to 0$, finding (robustly across three tested $\Sigma NN$ momentum scales, total-width spread $0.05\%$) that $-10.86\%$ destructive interference in $^3\mathrm{He}\pi^-$ at $0.167\,\mathrm{MeV}$ is accompanied by **constructive** interference of $+0.75\%$ in $pd\pi^-$ and $+6.62\%$ in $ppn\pi^-$, yielding a net PW total-width shift of $-3.35\%$ ($+8.0\,\mathrm{ps}$ on full $\tau$, from $221.4$ to $229.4\,\mathrm{ps}$).

3. **Replaced $B_\Lambda$-independent constants (`1.06`, `1.023`) with $B_\Lambda$-dependent pion FSI and non-pionic decay satisfying the exact $B_\Lambda \to 0^+$ limit:**
   - Continuum $pd\pi^-$ / $nd\pi^0$ pion FSI is computed explicitly from spectator $\pi$–$d$ strong ($s+p$-wave, $f_0 = -0.037\,\mathrm{fm}, f_1 = +0.083\,\mathrm{fm}$) plus angle-averaged $O(\eta_C)$ $Z_d = 1$ Coulomb scattering at $k_{\mathrm{peak}}(B_\Lambda)$ (strictly $\to 0$ as $B_\Lambda \to 0^+$), with uncalculated 4-body short-range continuum $\pi$–$3N$ FSI bracketed explicitly over $d_{pd}^{\mathrm{short}}(0.167) \in [0, 5]\% \times \rho_{\Lambda N}(B_\Lambda)/\rho_{\Lambda N}(0.167)$ and $F_\pi^{ppn} \in [1.00, 1.15]$.
   - Non-pionic decay scales as $\Gamma_{\mathrm{np}}(B_\Lambda)/\Gamma_\Lambda = (0.023 \pm 0.006)\,\rho_{\Lambda N}(B_\Lambda)/\rho_{\Lambda N}(0.167) \to 0$.
   - **Verified free-$\Lambda$ limit:** At $B_\Lambda = 10\,\mathrm{eV}$ ($10^{-5}\,\mathrm{MeV}$), $\tau = 262.74\,\mathrm{ps}$ (FSI band $262.67\text{--}262.81\,\mathrm{ps}$) in Framework I and $262.65\,\mathrm{ps}$ ($262.59\text{--}262.72\,\mathrm{ps}$) in Framework II, converging smoothly to $\tau_\Lambda^{\mathrm{free}} = 263.20\,\mathrm{ps}$.

4. **Qualified the lifetime predictions and $R_3$ tensions with MAMI 2026 transparently (old vs. new numbers; previous FW B / FW A map to revised FW I / FW II respectively):**

| Quantity | Previous #12585 (FW B / FW A) | Revised Separable 3-Body Faddeev (FW I / FW II) |
|:---|---:|---:|
| $\tau(B_\Lambda \to 0^+)$ central (FSI bracket) | $242.7\,\mathrm{ps}$ ($229.9\text{--}257.3\,\mathrm{ps}$, **unphysical**) | **$262.7\,\mathrm{ps}$ at $10\,\mathrm{eV} \to 263.2\,\mathrm{ps}$** (band $262.6\text{--}262.8\,\mathrm{ps}$) |
| $\tau(0.102\,\mathrm{MeV})$ (ALICE 2023) | $238.5 / 238.7\,\mathrm{ps}$ (band $229.7\text{--}248.1 / 230.8\text{--}247.3$) | **$234.1 \pm 5.8 / 229.8 \pm 6.2\,\mathrm{ps}$** |
| $\tau(0.167\,\mathrm{MeV})$ (Gazda benchmark) | $237.1 / 237.4\,\mathrm{ps}$ (band $229.2\text{--}245.8 / 230.5\text{--}244.8$) | **$229.4 \pm 6.6 / 224.7 \pm 7.1\,\mathrm{ps}$** |
| $\tau(0.523\,\mathrm{MeV})$ (MAMI PRL 2026) | $232.4 \pm 9.1 / 232.8 \pm 8.2\,\mathrm{ps}$ ($z_{\mathrm{Mainz}} = -0.45\sigma / -0.44\sigma$) | **$218.7 \pm 8.5 / 213.9 \pm 9.3\,\mathrm{ps}$** ($z_{\mathrm{Mainz}} = -1.60\sigma / -1.91\sigma$; $z_{\mathrm{ALICE23}} = -2.26\sigma / -2.50\sigma$) |
| $R_3(0.167\,\mathrm{MeV})$ | $0.378 / 0.465$ (band $0.366\text{--}0.392 / 0.451\text{--}0.479$) | **$0.359 \pm 0.025 / 0.436 \pm 0.025$** |
| $R_3(0.523\,\mathrm{MeV})$ (MAMI PRL 2026) | $0.556 / 0.680$ (band $0.543\text{--}0.571 / 0.668\text{--}0.693$) | **$0.508 \pm 0.028_{\mathrm{th}} / 0.606 \pm 0.026_{\mathrm{th}}$** (drops to $0.466$ at $r_{\Lambda d}=3.30\,\mathrm{fm}$) |
| $R_3$ tension vs. $R_3^{\mathrm{pub}} = 0.362(28)$ at MAMI | $+3.74\sigma / +6.79\sigma$ | **$+3.32\sigma / +5.60\sigma$** ($+1.77\sigma / +3.06\sigma$ under extreme $\pm 28\%$ LO-EFT error) |
| Weak-decay-only $B_\Lambda$ ($2\sigma$, pub $R_3$) | $150\,\mathrm{keV}$ ($2\sigma: 85\text{--}265$, FW B) / $90\,\mathrm{keV}$ ($2\sigma: 55\text{--}135$, FW A) | **$160\,\mathrm{keV}$ ($2\sigma: 90\text{--}290\,\mathrm{keV}$, FW I)** / **$92.5\,\mathrm{keV}$ ($2\sigma: 55\text{--}157.5\,\mathrm{keV}$, FW II)** |

- **Qualification added explicitly in `SOLUTION.md`:** We no longer claim a model-independent $3.7\text{--}6.8\sigma$ $R_3$ exclusion of MAMI or complete resolution of the full ab initio $\chi$EFT lifetime/continuum problem. Instead, we show explicitly that while $\tau(B_\Lambda)$ is insensitive to short-range nuclear structure ($\le 4.9\,\mathrm{ps}$ spread between FW I and FW II), $R_3(0.523)$ varies by $0.098$ ($0.508 \to 0.606$) between pure $S$-wave separable Faddeev ($r_{\Lambda d} = 2.78\,\mathrm{fm}$, matching Kamada 1998) and Gazda-normalized $\chi$EFT ($r_{\Lambda d}^{\mathrm{eff}} = 1.501\,\mathrm{fm}$, capturing $^{13}D_1$ tensor), and softens to $+1.77\sigma$ in FW I under extreme $\pm 28\%$ EFT uncertainty.

---

## Reviewer Request 2

> *2. Please correct the account of prior work and narrow the headline: Hildenbrand and Hammer (arXiv:2007.10122) already found that the total width depends weakly on B_Lambda while the 3He branching ratio depends strongly on it and is the better probe, and Gazda et al. (arXiv:2310.03087) state that no heavy-ion lifetime value can be excluded, so they did not use the lifetime to exclude the MAMI binding energy; state clearly what your result adds beyond these.*

### How it was addressed

1. **Corrected attribution to Hildenbrand & Hammer (2020, `arXiv:2007.10122`; 2023, `arXiv:2309.12822`):**
   - Explicitly credited `2007.10122` right in the opening paragraph of `## Result` and in `## Comparison with known results` for already establishing that $\Gamma_{\mathrm{tot}}$ depends weakly on $B_\Lambda$ while $R_3$ depends strongly on $B_\Lambda$ and is better suited to determine $B_\Lambda$ indirectly.
   - Explicitly credited `2309.12822` for estimating $\pi^-{}^3\mathrm{He}$ FSI ($\sim 18\%$), warning that their Scenario (i) fails as $B_\Lambda \to 0^+$, and identifying continuum $pd$ pion FSI as an open problem.
2. **Corrected attribution to Gazda et al. (2024, `arXiv:2310.03087`) vs. Gal (Oct 2026, `arXiv:2610.40173`):**
   - Removed every statement implying that Gazda et al. (2024) used $\tau({}^3_\Lambda\mathrm{H})$ to exclude MAMI's $B_\Lambda$. Explicitly stated that `2310.03087` predated MAMI 2026 (`2601.08694`) and explicitly concluded that *"none of the recent RHI reported $\tau({}^3_\Lambda\mathrm{H})$ values can be excluded"*.
   - Accurately attributed the fixed-$R_3$ exclusion of MAMI's $B_\Lambda \sim 0.5\,\mathrm{MeV}$ via Gazda et al.'s Fig. 7 curve to **Gal (Oct 2026, `arXiv:2610.40173`, Fig. 4)**.
3. **Narrowed the headline and itemized what is genuinely new:**
   - Reframed `## Result` and `## Which open part` to state explicitly what is added beyond `2007.10122`, `2309.12822`, and `2310.03087`: (i) coupled-channel separable 3-body Faddeev calculation of all three mesonic channels with $3N$ Pauli antisymmetrization, $3N$ force, and exact $\tau(B_\Lambda \to 0^+) = 263.2\,\mathrm{ps}$; (ii) exact 64-dim $T_{3N}=3/2$ vanishing proof and first explicit Faddeev evaluation of $\Sigma NN$ interference in $pd\pi^-$ ($+0.75\%$) and $ppn\pi^-$ ($+6.6\%$); (iii) $B_\Lambda$-dependent spectator $\pi$–$d$ strong+Coulomb continuum FSI without $\pi$–$N_3$ double counting plus 3-body unitarity diagnosis of the fixed-$R_3$ lifetime drop; (iv) analytical audits of GG19 Frullani double counting, Gazda PRC 2024 Eqs. (10)/(A1)/(A3) typo (vs. PLB 2020 Eq. (4)), and Gazda's $394\,\mathrm{keV}$ polynomial turnover; and (v) 2026 global experimental synthesis including the MAMI ${}^4_\Lambda\mathrm{H}$ calibration anchor shift ($0.523 \to 0.583 \pm 0.044\,\mathrm{MeV}$), STAR 2026 $d$–$\Lambda$ posterior, ALICE 2026 femtometry, and Mainz DB 2026 WASA-FRS preliminary lifetime.
4. **Fixed arXiv citation titles (automated check on #12585):**
   - Verified every title in `## Sources` verbatim against the arXiv API metadata, correcting `2504.01601` (*"Binding energy of ${}^3_\Lambda\mathrm{H}$ and ${}^4_\Lambda\mathrm{H}$ via image analyses of nuclear emulsions using deep-learning"*), `2201.02368` (*"Systematic treatment of hypernuclear data and application to the hypertriton"*), `2606.06873`, `2604.07949`, and `2610.40173`.
