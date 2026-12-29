# Changes Made in Response to Review of Issue #11576 (PC-000531)

Every numbered reviewer request from issue `#11576` has been addressed directly, alongside several secondary literature and crystal-rigidity corrections uncovered during full primary-PDF auditing.

---

## Reviewer Request 1: Correct Theorem 2 (dropped $+\frac{\pi z_{\text{eff}} b}{6\phi}$ constant, regularity assumptions, and nonzero-$b$ test)

> *"1. Please correct Theorem 2: the contact and non-contact cross term leaves a constant that the final expansion drops (for h_nc equal to the power-law singularity plus a finite part b at contact it is +pi z_eff b/(6 phi), for example about 4.91 for an added exp(-4(x-1)) with z=6 and phi=0.64), so include it with the needed regularity assumption on h_nc and test it on a model with nonzero b."*

### What was fixed
- **Mathematical derivation (`SOLUTION.md`, Derivation §2):** Replaced the incomplete Watson-lemma truncation of $\tau_{c,\text{nc}}(Q)$ with a direct Dirichlet-kernel derivation using Fubini's theorem:
  $$\tau_{c,\text{nc}}(Q) = \frac{z_{\text{eff}}}{3\phi}\int_1^\infty x h_{\text{nc}}(x)\left[\frac{\sin(Q(x-1))}{x-1} - \frac{\sin(Q(x+1))}{x+1}\right]dx.$$
  Decomposing $h_{\text{nc}}(x) = c_\alpha(x-1)^{-\alpha} + r(x)$ on $(1, 1+\delta)$ with $0 < \alpha < 1/2$ and finite right-hand contact limit $b := \lim_{x\to 1^+} r(x) \in \mathbb{R}$, the one-sided Dirichlet integral $\int_0^\delta b\frac{\sin(Qu)}{u}\,du = \frac{\pi}{2}b + O(Q^{-1})$ yields the previously dropped constant $+\frac{\pi z_{\text{eff}} b}{6\phi}$, which combines cleanly with the hard-core constant $-\frac{\pi z_{\text{eff}}}{6\phi}$ (from $h(1^-) = -1$) into the unified contact-jump constant
  $$+\frac{\pi z_{\text{eff}}(b - 1)}{6\phi}.$$
  We also derived and verified that the exact same constant $+\frac{\pi z_{\text{eff}}(b-1)}{6\phi}$ appears in the real-space Gaussian-smoothed cross term $\tau_{\text{Gauss}}(\epsilon)$.
- **Explicit regularity assumptions stated (`SOLUTION.md`, Result §2 & Derivation §2):**
  1. Global integrability: $x h_{\text{nc}} \in L^1(1,\infty) \cap L^2(1,\infty)$.
  2. Near-contact decomposition: $h_{\text{nc}}(x) = c_\alpha(x-1)^{-\alpha} + r(x)$ on $(1, 1+\delta)$ with $0 < \alpha < 1/2$ and finite limit $b = \lim_{x\to 1^+} r(x)$.
  3. Contact regularity: the Dini condition $\int_1^{1+\delta} \frac{|r(x)-b|}{x-1}\,dx < \infty$ suffices for $o(1)$ convergence of the $O(1)$ constant; additionally assuming Hölder regularity $r(x) - b = O((x-1)^\eta)$ with $\eta > 1 - 2\alpha$ and bounded variation of $x h_{\text{nc}}$ on $[1+\delta,\infty)$ ensures the remainder is $O(Q^{-\min(\eta,1-\alpha)}) = o(Q^{-(1-2\alpha)})$, separating the $Q^{-(1-2\alpha)}$ Parseval tail from the error term.
- **Numerical tests with nonzero $b$ (`verify.py`, Part 2):** Tested $h_{\text{nc}}(x) = 0.35(x-1)^{-0.41269} e^{-4(x-1)} + b e^{-\gamma(x-1)}$ at $z = 6, \phi = 0.64$ for four models up to $K\sigma = 6400$:

| Model $(b, \gamma)$ | Exact $+\frac{\pi z_{\text{eff}} b}{6\phi}$ | Old (uncorrected) residual at $K\sigma=6400$ | New (corrected) residual at $K\sigma=6400$ | Empirical decay ratio $\|\text{err}(1600)/\text{err}(6400)\|$ (asymptotic $4^{1-\alpha}=2.257$) |
|---|---:|---:|---:|---:|
| $(0.0,\; 4.0)$ | $+0.00000000$ | $-0.0611$ | $-0.0611$ | $2.159$ |
| $(+1.0,\; 4.0)$ *(reviewer example)* | $+4.90873852$ | $+4.8106$ *(fails to vanish)* | $-0.0981$ | $2.250$ |
| $(-0.5,\; 3.0)$ | $-2.45436926$ | $-2.4977$ | $-0.0433$ | $2.086$ |
| $(+2.0,\; 5.0)$ | $+9.81747704$ | $+9.6801$ | $-0.1373$ | $2.319$ |

  Gaussian real-space cross-term numerical integration at $\epsilon = 0.0005$ also confirms the $+\frac{\pi z_{\text{eff}}(b-1)}{6\phi}$ shift ($b=0$: $+46.3048$ vs predicted $+46.4001$, err $-0.0953$; $b=1$: $+51.2052$ vs predicted $+51.3088$, err $-0.1036$).

---

## Reviewer Request 2: Narrow the three headline conclusions

> *"2. Please narrow the headline conclusions: your seven-grain packing has global Q8 of about 0.235 and Q12 of about 0.196 (and Torquato et al. also used a translational order parameter), so Q1 to Q6 vanishing does not show that local metrics are necessary; the 0.63946 bound assumes g2_nc at most 1 near contact, which the singularity assumed in Theorem 2 rules out, so it does not bound random close packing; and Theorem 3B does not resolve the Zaccone and Song-Wang-Makse dispute, since its diluted crystals are not random packings, Chen and Ni (arXiv:2201.06129) already raised equation-of-state dependence and a z=6 crystal example, and Song-Wang-Makse take the geometrical coordination number to be at most 6, so z=12 is outside their range."*

### 2a. Seven-grain FCC polycrystal (Theorem 1)
- **Withdrawn claim:** Withdrew the claim that $Q_1 = \dots = Q_6 = 0$ proves local order metrics are mathematically necessary.
- **Added verification (`verify.py`, Part 1):** Explicitly computed and asserted global $Q_\ell$ for $\ell = 1, \dots, 12$ on the 7-orientation FCC polycrystal:
  - $Q_1 = \dots = Q_7 = Q_9 = Q_{11} = 0$ ($< 10^{-14}$),
  - **$Q_8 = 0.23482691$** ($\approx 0.235$, vs single FCC $0.40391456$),
  - $Q_{10} = 0.00450044$ (vs single FCC $0.01285704$),
  - **$Q_{12} = 0.19645177$** ($\approx 0.196$, vs single FCC $0.60008302$).
- **Radial translational order $T$:** Explicitly evaluated Torquato, Truskett & Debenedetti's (2000, Eq. 2) radial translational order parameter $T$ ($N_C = 7$ FCC shells, $\delta = 0.196\sigma$, denominator $\sum_{i=1}^7 (n_i^{\text{FCC}} - n_i^{\text{ideal}}) = 36.3918$), noting that because radial shell counts are rotation-invariant, $T = 1 - O(\sigma/L_g) \to 1$ on any macroscopic FCC polycrystal.
- **Narrowed claim:** Theorem 1 strictly proves only that global Steinhardt invariants through $\ell = 6$ alone do not exclude macroscopic close-packed polycrystals ($\phi \to \phi_{\text{fcc}}$) and that global $Q_6$ and radial $T$ are not equivalent across all jammed states.

### 2b. Voronoi lune bound and $0.63946$ (Theorem 3A)
- **Withdrawn claim:** Withdrew any claim that $\Phi_{\text{BM}}(3) = 0.63946286$ bounds random close packing.
- **Clarified hypothesis and contradiction with Theorem 2 (`SOLUTION.md`, Result §3 & Derivation §3; `verify.py`, Part 3A):** Explicitly separated:
  1. The **unconditional** packing inequality $\phi \le \Phi_{\text{BM}}[z_{\text{eff}}, g_{2,\text{nc}}]$ using the packing's actual $g_{2,\text{nc}}$, which remains rigorous and holds on all 7 audited real $N=256$ jammed packings ($\Phi_{\text{BM}} \approx 0.663\text{--}0.697$, slack $+0.024\text{--}0.036$).
  2. The **conditional** uncorrelated-bulk reference threshold $\Phi_{\text{BM}}(3) = 0.63946286$ ($u_* = 1.296118$), which holds **only** under the extra hypothesis $g_{2,\text{nc}}(r) \le 1$ on $(\sigma, 1.296118\sigma]$. Because Theorem 2's near-contact singularity $g_{2,\text{nc}}(r) \sim c_\alpha(r/\sigma - 1)^{-\alpha} \to +\infty$ directly violates $g_{2,\text{nc}} \le 1$ near contact, $0.63946286$ does not bound RCP; its valid content is purely the contrapositive that any isostatic ($z_{\text{eff}} = 6$) packing denser than $0.63946286$ necessarily has $g_{2,\text{nc}}(r) > 1$ inside $(\sigma, 1.296118\sigma]$.
- **Corrected Song–Wang–Makse contact-slope diagnosis:** Removed the erroneous claim from the previous submission that SWM's exponential ansatz underestimates contact exclusion via $e^{-x} > 1 - x$. Reading Song, Wang, Jin & Makse (`arXiv:0808.2186`, Eqs. 38–41) directly shows their contact factor is $P_C(c) = \exp(-\frac{\sqrt{3}}{2} z (1 - 1/c))$, whose initial slope $-\frac{\sqrt{3}}{2} z$ ($-5.1962$ at $z=6$) is actually $\sqrt{3} \approx 1.7321\times$ **steeper** than the exact Bernoulli Lune Lemma slope $-\frac{1}{2} z$ ($-3.0000$ at $z=6$).

### 2c. Zaccone (2022) and Song–Wang–Makse (2008) audit (Section 3B)
- **Withdrawn claim:** Withdrew the claim that Theorem 3B resolves the Zaccone vs. Song–Wang–Makse dispute, and reframed Section 3B strictly as a supplementary quantitative audit.
- **Explicit credit to Chen & Ni (`arXiv:2201.06129v4`):** Explicitly credited Chen & Ni (including their Addendum on Zaccone's Erratum *PRL* **129**, 039901(E) (2022)) for already pointing out equation-of-state dependence, the invalidity of applying equilibrium fluid EOSs ($g^{\text{PY/CS}}$, which lack a Dirac-$\delta$ contact peak) to jammed crystals and jammed states, and the $z=6$ simple cubic crystal counterexample ($\phi_{\text{SC}} = \pi/6 \approx 0.5236$ vs Zaccone-PY $0.658963$), alongside Charbonneau & Morse (`2201.07629`), Blumenfeld (`2201.10550`), and Kranz (`2204.13901`).
- **Explicit domain qualifications:** Noted explicitly that diluted crystals are **not** random packings, and that Song, Wang & Makse (`Nature 2008`; `arXiv:0808.2196` Sec. 4.1, Eqs. 12–13; `arXiv:0808.2186` p. 17) restrict their geometrical coordination number to $Z(\mu) \le z \le 6$ (and themselves noted the $z=12$ FCC discrepancy), so $z > 6$ crystals lie outside their domain.
- **Fixed crystal rigidity errors relative to Torquato & Stillinger (2007, `arXiv:0707.4263`):**
  - Previous submission claimed unreinforced tunneled FCC ($N=18$, $3\times 3\times 3$) is collectively jammed — that was a finite-size periodic boundary artifact. Testing $6\times 6\times 3$ ($N=72$) confirms rank $211/213$ (not collectively jammed), while replacing one honeycomb layer with a triangular layer (`3x3x6` $N=39$, `3x3x9` $N=57$) yields certified strict jamming, matching Torquato & Stillinger (2007, Sec. III.D).
  - Previous submission claimed $L1_2$ (3/4-FCC, $N=24, z=8, \phi = 0.555360$) is unjammed based on first-order rank $63/69$; corrected to note that it admits a strictly compressive isotropic self-stress and is strictly jammed via second-order / prestress stability (Torquato & Stillinger 2007, Sec. II).

---

## Reviewer Request 3: Audit non-determinism, report only stable effects, and state spread

> *"3. Please correct or qualify the protocol statistics: a rerun of your verify.py on one CPU core passed all assertions but gave 28/31 jammed packings (not 29/31), an N=256 veto0 minus ohern density difference of 0.0034 (not 0.0065) and a Gaussian tau difference of +1.13 at eps=0.0005 (not +26.8), so report only what is stable across runs and state the spread."*

### Root-cause diagnosis
1. **Chaotic inherent-structure sensitivity to cross-platform floating-point rounding:** Injecting a $10^{-14}$ coordinate perturbation (comparable to cross-CPU/BLAS rounding differences inside L-BFGS-B) into the exact old `ohern_256` seeds caused every trajectory to switch jammed basins, shifting individual $\phi_J$ by $-0.0080$ to $+0.0093$ and flipping marginal seeds between jammed and unjammed. With only $n = 4$ amorphous-filtered packings per protocol at $N=256$ in the old script, switching 1–2 basins moves `dphi` by $\sim 0.003$ (e.g., $0.0065 \to 0.0034$) and swings the $\epsilon = 0.0005$ Gaussian $\tau$ difference (whose single-packing rattler/quasi-contact spread is $\text{sd} \approx 15\text{--}20$, giving $\text{SEM} \approx 12\text{--}14$ at $n=4$) from $+26.8$ to $+1.13$.
2. **Exit-condition bug in `jam_secant_exact`:** Occasional marginal seeds underwent a late decompression avalanche that relaxed $U/N \to 0$, causing the old secant loop to return an unjammed state (`Nb = 0`).

### Fixes implemented in `verify.py` & old vs. new statistics
- **Determinism & runtime hygiene:** Removed `multiprocessing.Pool` in favor of deterministic single-process execution with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, added canonical lexicographic pair sorting (`np.lexsort`) in `sorted_pairs`, added clean avalanche recovery to `jam_secant_exact`, and optimized pairwise squared-distance evaluation so an expanded **45-packing ensemble** completes in **~192–201s** on 1 single CPU core (verified bit-for-bit identical across two consecutive single-core runs with `python3 -W error`, zero warnings, `diff` exit code 0).
- **Expanded ensembles, explicit spread (`sd` and `SEM`), and cross-platform $10^{-14}$ perturbation validation:**

| Quantity | Old `verify.py` (31 packings) | Old 1-core reviewer rerun | New `verify.py` (45 packings, 1-core Run 1 & Run 2 identical) | New $10^{-14}$ cross-platform stress test |
|---|---|---|---|---|
| Certified collectively jammed | 29/31 (93.5%) | 28/31 (90.3%) | **44/45 (97.8%)** | **44/45 (97.8%)** |
| $N=128$ amorphous `veto0 - ohern` ($f_{\text{cr7}} \le 0.01$) | $+0.01237 \pm 0.00182$ ($n=3,4$; no `sd`) | — | **$+0.00538 \pm 0.00109$** ($4.9\sigma$; `oh` $n=9$, `sd` $0.00253$; `vt` $n=9$, `sd` $0.00207$) | **$+0.00573 \pm 0.00124$** ($4.6\sigma$; `oh` $n=10$, `vt` $n=9$) |
| $N=256$ amorphous `veto0 - ohern` ($f_{\text{cr7}} \le 0.01$) | $+0.00646 \pm 0.00165$ ($n=4,4$; no `sd`) | $+0.0034$ | **$+0.00737 \pm 0.00154$** ($4.8\sigma$; `oh` $n=7$, `sd` $0.00397$; `vt` $n=6$, `sd` $0.00090$) | **$+0.00527 \pm 0.00163$** ($3.2\sigma$; `oh` $n=7$, `vt` $n=6$) |
| Real-packing Thm 2 scaling at $\epsilon=0.0005$ (single-packing) | *(not reported)* | — | **$\tau_{\text{Gauss}}/\tau_{\text{asym}} = 1.0643 \pm 0.0044$** [`sd` $0.0160$], $r = 0.7652$ | **$\tau_{\text{Gauss}}/\tau_{\text{asym}} = 1.0669 \pm 0.0047$** [`sd` $0.0169$], $r = 0.8066$ |
| Real-packing $\tau_{\text{Gauss}}(0.05)$ diff (`oh - vt`) | $-0.849$ (pooled, no spread) | — | **$-0.62 \pm 0.18$** ($-3.36\sigma$; `sd` $0.35 / 0.32$) | **$-0.43 \pm 0.21$** ($-2.08\sigma$; `sd` $0.35 / 0.39$) |
| Real-packing $\tau_{\text{Gauss}}(0.0005)$ diff (`oh - vt`) | $+26.844$ (pooled, asserted $>0$, no spread) | $+1.13$ | **$+25.36 \pm 6.91$** [`sd` $13.92 / 10.95$; **not asserted $>0$** due to large finite-$N$ rattler spread] | **$+21.39 \pm 8.52$** [`sd` $17.61 / 13.02$] |

- **Additional literature & citation corrections:** Corrected the attribution of the $\tau$ order metric to Torquato, Zhang & Stillinger (*Phys. Rev. X* **5**, 021020 (2015), Sec. VII.C, Eqs. 80–81) rather than Torquato & Stillinger (2003) / Klatt & Torquato (2016, 2018); corrected Kapfer et al. (2012) crystallinity onset from $\approx 0.640$ to the published $\phi_c \approx 0.649$ ($\in [0.6492, 0.6499]$); removed all unopened/unverified citations and retained only the 21 directly downloaded and opened primary arXiv PDFs in `## Sources`; and removed an unsubstantiated BRO $\epsilon$-trend between $\epsilon = 0.015$ and $\epsilon = 0.005$ (which our off-line $n=16$ check showed were statistically indistinguishable at $N=256$).
