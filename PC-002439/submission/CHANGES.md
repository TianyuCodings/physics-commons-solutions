# Changes Addressing Reviewer Requests on Issue #12762 (PC-2439)

This revision addresses every numbered request from the review of Issue #12762 and updates comparisons against the now-accepted revised version of GitHub Issue #11937. Every updated number is independently verified by `verify.py` (exit code `0`, runtime `0.04 s`).

---

## Request 1: Electronic graviton-to-photon ratio as a known result, Halpern & Laurent citation (`arXiv:cond-mat/0208276` Sec. 2), and exact factor of 2

**Reviewer request:**
> 1. Please present the electronic graviton-to-photon ratio of order $G m_e^2/e^2$ as a known result rather than a new ceiling (including in the title), cite the earlier statement by Halpern and Laurent as reported in Section 2 of `arXiv:cond-mat/0208276` ($4.8\times 10^{-43}$ for the electron), and explain the factor of two relative to your $9.60\times 10^{-43}$.

**Changes made:**
- **Title updated:** Changed from *"PC-2439: Photon-Suppressed Vibrational Quadrupole Transitions, Universal Electronic and E2-Cancelled Ceilings, and Astrophysical Graviton Observability"* (Issue #12762 title: *"Graviton-to-photon emission ratio for electronic quadrupole transitions capped at 9.60e-43..."*) to *"PC-2439: Photon-Suppressed Homonuclear Vibrational Quadrupole Transitions ($^{14}\mathrm{N}_2$ and $^{1}\mathrm{H}_2$ $1\text{-}0\,O(2)$), In-Band Astrophysical Graviton Observability, and Quadrupole Sum-Rule Bounds"*, removing the claim of a new electronic ceiling from the title, `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`.
- **Citation added:** Explicitly cited **L. Halpern & B. Laurent (1964)** (*Il Nuovo Cimento* **33**, 728–751) as reported in Section 2 of **G. Fontana (2002), `arXiv:cond-mat/0208276`** ($4.8\times 10^{-43}$ for the electron and $1.6\times 10^{-36}$ for the proton) and Eq. (11) of **G. Fontana (2001), `arXiv:physics/0110042`** ($R = \chi^2 (mc)^2/e^2$, along with Halpern & Laurent's qualitative remark that molecular transitions can enhance this ratio by $\sim 10^4\times$ over the proton value).
- **Exact factor-of-2 derivation and numerical verification:** Derived in `SOLUTION.md` Section 1 and verified to $<10^{-14}$ in `verify.py` Module 1:
  - **Before:** Presented $A_g/A_{E2} = 4 G m_e^2/(\alpha\hbar c) = 9.6024\times 10^{-43}$ as a standalone "universal electronic quadrupole ceiling" without citing Halpern & Laurent (1964) or reconciling the factor of 2.
  - **After:** Showed that Halpern & Laurent's bare coupling-constant ratio in rationalized Heaviside–Lorentz units ($\chi = \sqrt{8\pi G}/c$, $e_{\mathrm{HL}}^2 = 4\pi \alpha \hbar c$; in natural units $\hbar = c = 1$, $\chi = \frac{1}{2}\kappa_G = \sqrt{8\pi G}$ and $e_{\mathrm{HL}}^2 = 4\pi\alpha$) is
    $$R_{\mathrm{HL}} = \frac{\chi^2 (m c)^2}{e_{\mathrm{HL}}^2} = \frac{2 G m^2}{\alpha \hbar c} = \begin{cases} 4.8012\times 10^{-43} & (m = m_e,\ \text{quoted as } 4.8\times 10^{-43}), \\ 1.6187\times 10^{-36} & (m = m_p,\ \text{quoted as } 1.6\times 10^{-36}). \end{cases}$$
    Both the spin-1 E2 amplitude $\mathcal{M}_{E2} = \frac{1}{2} e_{\mathrm{HL}} \omega^2 \hat{k}_j \epsilon^{(\lambda)*}_k Q_{jk}$ and the spin-2 graviton amplitude $\mathcal{M}_g = -\frac{1}{2} \chi m_e \omega^2 \epsilon^{(\lambda)*}_{jk} Q_{jk}$ share the same $\frac{1}{2}\omega^2$ factor, but their solid-angle-averaged polarization sums over $S^2$ differ by an exact factor of 2 (verified by 16-node Gauss–Legendre quadrature in `verify.py` Module 1 to $<10^{-14}$):
    $$\left\langle \sum_{\lambda=+,\times} |\epsilon^{(\lambda)*}_{jk} Q_{jk}|^2 \right\rangle_\Omega = \frac{2}{5}\sum_{j,k}|Q_{jk}|^2 \qquad \text{vs} \qquad \left\langle \sum_{\lambda=1,2} |\hat{k}_j \epsilon^{(\lambda)*}_k Q_{jk}|^2 \right\rangle_\Omega = \frac{1}{5}\sum_{j,k}|Q_{jk}|^2,$$
    yielding $A_g/A_{E2} = 2 R_{\mathrm{HL}} = 4 G m_e^2/(\alpha \hbar c) = 9.6024\times 10^{-43}$. Clarified that our specific atomic additions are the exact $N_e$-electron CM recoil identities (including positronium's $Q^{(e)}_{jk} \equiv 0$) and NIST-calibrated benchmarks.

---

## Request 2: Strictly in-band direct strain, background, and detector sensitivity comparisons at $f \sim 10^{14}\,\mathrm{Hz}$

**Reviewer request:**
> 2. Please redo or remove the direct-detection strain comparison: the IAXO figure $h_c \sim 10^{-29}$ in `arXiv:2407.18297` is quoted at $10^{18}\,\mathrm{Hz}$, while your lines lie near $10^{14}\,\mathrm{Hz}$, so use a sensitivity or background level that applies at the line frequencies (the solar and stellar strain comparisons should likewise be made in the same band).

**Changes made:**
- **Removed all out-of-band comparisons:** Removed the $10^{18}\,\mathrm{Hz}$ X-ray IAXO figure ($h_c \sim 10^{-29}$), the keV-peak broadband solar figure ($h_{c,\odot} \approx 1.2\times 10^{-43}$ at $3.15\times 10^{17}\,\mathrm{Hz}$), the keV stellar figure ($10^{-47}$), and Dyson's atomic-ionization cross section ($4\pi^2\ell_{\mathrm{Pl}}^2$, which requires $f \gtrsim 10^{15}\,\mathrm{Hz}$, above atomic ionization thresholds).
- **Replaced with strictly in-band benchmarks at the exact line frequencies** $f_{\mathrm{N}_2} = 6.949\times 10^{13}\,\mathrm{Hz}$ ($^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$) and $f_{\mathrm{H}_2} = 1.141\times 10^{14}\,\mathrm{Hz}$ ($^{1}\mathrm{H}_2\ 1\text{-}0\,O(2)$), explicitly reconciling the one-sided $h_c^{(1)}$ (`arXiv:2407.18297`) and two-sided $\sqrt{S_h^{(2)}} = h_c^{(1)}/\sqrt{2 f}$ (`arXiv:2501.11723`) conventions:

| Benchmark | Previous (out-of-band) | Updated (strictly in-band at $f_{\mathrm{N}_2} = 6.95\times 10^{13}\,\mathrm{Hz}$ / $f_{\mathrm{H}_2} = 1.14\times 10^{14}\,\mathrm{Hz}$) |
|---|---|---|
| Solar thermal GW background (`arXiv:2407.18297` Figs. 1–2) | $L_{g,\odot} = 1.3\times 10^8\,\mathrm{W}$, $h_{c,\odot} = 1.2\times 10^{-43}$ at $3.15\times 10^{17}\,\mathrm{Hz}$ | $\omega\,\mathrm{d}P_\odot/\mathrm{d}\omega = 1.21\times 10^3\,\mathrm{W}$ ($h_{c,\odot} = 1.68\times 10^{-42}$) at $6.95\times 10^{13}\,\mathrm{Hz}$; $4.85\times 10^3\,\mathrm{W}$ ($h_{c,\odot} = 2.05\times 10^{-42}$) at $1.14\times 10^{14}\,\mathrm{Hz}$ (Fig. 1 vs Fig. 2 self-consistent to $0.08\text{--}0.28\%$!) |
| Milky Way main-sequence stars (`arXiv:2407.18297` Fig. 2) | $h_{c,\mathrm{stars}} \sim 10^{-47}$ at keV | $h_{c,\mathrm{stars}} = 1.59\times 10^{-46}$ ($6.95\times 10^{13}\,\mathrm{Hz}$); $1.94\times 10^{-46}$ ($1.14\times 10^{14}\,\mathrm{Hz}$) |
| Cosmic dark radiation / BBN bound (`arXiv:2407.18297` Fig. 2) | not compared in-band | $h_{c,\mathrm{BBN}} = 1.36\times 10^{-35}$ ($6.95\times 10^{13}\,\mathrm{Hz}$); $8.27\times 10^{-36}$ ($1.14\times 10^{14}\,\mathrm{Hz}$) |
| Inverse-Gertsenshtein detector (`arXiv:2501.11723` Sec. 4.3.1, `LF IAXO-SPD`) | IAXO $h_c \sim 10^{-29}$ at $10^{18}\,\mathrm{Hz}$ (21.2–21.5 dex gap) | `LF IAXO-SPD` at $6.95\times 10^{13}\,\mathrm{Hz}$: $\sqrt{S_h^{\mathrm{noise}}} = 9.22\times 10^{-35}\,\mathrm{Hz}^{-1/2}$ ($h_c^{(1)} = 1.09\times 10^{-27}$, 26.0–27.2 dex gap); at $1.14\times 10^{14}\,\mathrm{Hz}$: $5.61\times 10^{-35}\,\mathrm{Hz}^{-1/2}$ ($h_c^{(1)} = 8.48\times 10^{-28}$, 23.1–23.4 dex gap). Zero-bg counts: IAXO-IR $\le 8.2\times 10^{-48}\,\mathrm{yr}^{-1}$, JURA-res ($\mathcal{F}=10^5$) $\le 1.3\times 10^{-40}\,\mathrm{yr}^{-1}$ |
| Other in-band detectors (`arXiv:2501.11723` Secs. 4.3–4.4) | not included | Galactic $B$-field conversion $h_c \lesssim 10^{-23}\text{--}10^{-24}$ at $10^{14}\,\mathrm{Hz}$; high-energy pulsed lasers $h_0 \lesssim 10^{-20}\text{--}10^{-26}$ across $10^{13}\text{--}10^{19}\,\mathrm{Hz}$ |
| Matter absorption detector | Dyson ionization $\sigma_g = 4\pi^2\ell_{\mathrm{Pl}}^2$ (requires $f \gtrsim 10^{15}\,\mathrm{Hz}$): $\le 2.4\times 10^{-31}\,\mathrm{yr}^{-1}$ | Exact in-band resonant molecular absorption ($S_a = 617\,\ell_{\mathrm{Pl}}^2$ for $^{14}\mathrm{N}_2$, $38.6\,\ell_{\mathrm{Pl}}^2$ for $^{1}\mathrm{H}_2$, Doppler-matched $\sigma_{\mathrm{eff}} = (f/\Delta f) S_a$): Earth-mass resonant gas captures $\le 9.4\times 10^{-36}\,\mathrm{yr}^{-1}$ ($^{14}\mathrm{N}_2$ line), $\le 1.2\times 10^{-27}\,\mathrm{yr}^{-1}$ ($\mathrm{H}_2$ $2000\,\mathrm{K}$ shock), $\le 3.5\times 10^{-28}\,\mathrm{yr}^{-1}$ (MW warm $\mathrm{H}_2$) |

- **Resulting strain gaps vs in-band solar / stellar backgrounds:**
  - $^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ ($100\,M_\odot$): **12.4 dex** (line) / **11.2 dex** (band) below the in-band Sun; **8.4 dex** / **7.2 dex** below Milky Way stars.
  - $^{1}\mathrm{H}_2\ v=1\to 0$ ($2000\,\mathrm{K}$ shock / MW warm $\mathrm{H}_2$): **8.5 dex** / **8.8 dex** below the in-band Sun; **4.5 dex** / **4.8 dex** below Milky Way stars.

---

## Request 3: Scope of the negative conclusion and assumption-explicit general quadrupole sum-rule bound

**Reviewer request:**
> 3. Please limit the conclusion that no nonrelativistic atomic or molecular transition offers an observable signature to the species and transitions you actually computed, or supply a derivation that bounds the graviton signal for all other molecules and states.

**Changes made:**
- **Removed the unqualified universal claim:** Deleted *"no nonrelativistic bound atomic or molecular transition offers an observable indirect or direct astrophysical spontaneous-graviton signature."*
- **Explicitly scoped the conclusion:** Limited the unqualified negative detectability conclusion to (i) the electronic atomic/ionic transitions computed here ($\mathrm{H\,\textsc{i}}$, $\mathrm{He\,\textsc{ii}}$, $\mathrm{Fe\,\textsc{xxvi}}$, $\mathrm{Ca\,\textsc{ii}}$, $[\mathrm{O\,\textsc{ii}}]$, $\mathrm{Ps}$), (ii) the specific homonuclear diatomic transitions computed here ($^{14}\mathrm{N}_2$ and $^{1}\mathrm{H}_2$ $1\text{-}0\,O(2)$ and $0\text{-}0\,S(0)$) in our specified dilute cloud and Milky Way warm-$\mathrm{H}_2$ models, and (iii) the hypothetical E2-cancelled pure-rotational $J=2\to 0$ family up to $I_{\mathrm{CMB}}$.
- **Added an exact, assumption-explicit general quadrupole sum-rule derivation (`SOLUTION.md` Section 5 & `verify.py` Module 6):**
  - Proved the exact CM-frame $N$-particle mass-quadrupole energy-weighted sum rule $\sum_n (E_n - E_0)\sum_{j,k}|\langle n|Q^{(m)}_{jk}|0\rangle|^2 = \frac{10}{3}\hbar^2\langle 0|I_{\mathrm{tr}}|0\rangle$ (with zero CM recoil correction; double commutator verified numerically for $N = 2, 3, 5, 10$ to $<10^{-9}$, plus the exact $(E_f - E_0)$ generalization for low-lying final states verified on $^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$).
  - Derived the species-independent direct-emission upper bound $L_g(i\to 0) \le \frac{4 G \hbar \omega^5}{3 c^5}(\frac{g_0}{g_i} f_i) M_{\mathrm{cloud}} R_{\mathrm{gyr}}^2$ (molecular mass $M_{\mathrm{mol}}$ cancels identically).
  - Evaluated strictly in-band at $\hbar\omega = 0.5\,\mathrm{eV}$ ($f = 1.209\times 10^{14}\,\mathrm{Hz}$, where $h_{c,\odot} = 2.09\times 10^{-42}$ and $h_{c,\mathrm{stars}} = 1.98\times 10^{-46}$): for *any* compact molecule ($R_{\mathrm{gyr}} \le 10\,\text{Å}$, covering diatomics, polyatomics, fullerenes, and PAHs) even at maximal excitation ($f_{\mathrm{eff}} = 1$), $h_c^{(1)} \le 1.43\times 10^{-48}$ in $100\,M_\odot$ at $414\,\mathrm{pc}$ (6.2 dex below Sun, 2.1 dex below stars) and $h_c^{(1)} \le 2.87\times 10^{-47}$ even for $10^9\,M_\odot$ at $8\,\mathrm{kpc}$ (4.9 dex below Sun, 0.8 dex below stars).
  - Explicitly stated the assumptions and remaining caveats (does not bound *indirect* spectral-deficit branching ratios $B_g$ of uncomputed polyatomic species without their EM/multiphoton/collisional budgets, nor extended structures $R_{\mathrm{gyr}} \gg 10\,\text{Å}$, relativistic/nuclear transitions, or stimulated/coherent emission).

---

## Additional Synchronization: Updated Comparison Against Accepted Issue #11937

- During this revision, GitHub Issue #11937 (Q. Qian 2026) was revised and accepted with Born–Oppenheimer radial vibrational averaging ($A_g = 4.618\times 10^{-46}\,\mathrm{s}^{-1}$, $B_g = 1.571\times 10^{-35}$, $1\,M_\odot$ cloud $L_g = 4.453\times 10^{-11}\,\mathrm{W}$), superseding its initial rigid-rotor value ($4.15\times 10^{-46}\,\mathrm{s}^{-1}$, $1.41\times 10^{-35}$, $4.00\times 10^{-11}\,\mathrm{W}$).
- Updated all comparative gain factors against the accepted revised Issue #11937:
  - $^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ $A_g$ gain: $1.823\times 10^5\times \to \mathbf{1.638\times 10^5\times}$.
  - $^{14}\mathrm{N}_2\ 1\text{-}0\,O(2)$ $B_g$ gain: $212.7\times \to \mathbf{190.9\times}$.
  - $^{1}\mathrm{H}_2\ 1\text{-}0\,O(2)$ $A_g$ gain: $5.05\times 10^4\times \to \mathbf{4.539\times 10^4\times}$.
  - $2000\,\mathrm{K}$ $\mathrm{H}_2$ shock band luminosity gain: $8.48\times 10^7\times \to \mathbf{7.614\times 10^7\times}$.
  - Reframed our para-$\mathrm{H}_2\ 0\text{-}0\,S(0)$ calculation ($4.626\times 10^{-46}\,\mathrm{s}^{-1}$, including exact electronic inertia) as an independent confirmation of accepted Issue #11937 ($4.618\times 10^{-46}\,\mathrm{s}^{-1}$) to $+0.18\%$ (rather than a $+11.5\%$ refinement of a rigid-rotor result).
- Also fixed a stale comment in `verify.py` (previously noting `~ 4.18e-15` where the code computed `1.961e-14 cm^3/s`).
