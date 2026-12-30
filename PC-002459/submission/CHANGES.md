# Revision Summary for PC-002459 (GitHub Issue #11706)

This revision thoroughly addresses both reviewer requests on Issue #11706, adds exact symbolic and numerical verification against both newly audited papers in `verify.py`, and completes a full primary-source audit of every paper listed in `## Sources` (all 19 cited arXiv papers were downloaded and read directly from their arXiv LaTeX/PDF/ancillary files).

---

## Point-by-Point Response to Reviewer Requests

### Request 1 — Chatziioannou–Poisson–Yunes (`arXiv:1608.02899`), Redshift-Corrected 1PN Horizon Flux Credit, and Direct-Reading Audit

1. **Corrected arXiv identifier everywhere (`1606.00051` $\to$ `1608.02899`):**
   - **Old:** Cited `arXiv:1606.00051` (which is actually Zhengwei Liu and Jinsong Wu, *Uncertainty Principles for Kac Algebras*, J. Math. Phys. 2017, DOI `10.1063/1.4983755`) in `SOLUTION.md` (lines 68, 136, 195), `verify.py` (line 977), and `README.md`, and cited `Eqs. 42–43` secondhand from Isoyama & Nakano (`arXiv:1705.03869`, Sec. 2.2).
   - **New:** Replaced every occurrence with **`arXiv:1608.02899`** (K. Chatziioannou, E. Poisson, and N. Yunes, *Improved next-to-leading order tidal heating and torquing of a Kerr black hole*, Phys. Rev. D **94**, 084043 (2016), DOI `10.1103/PhysRevD.94.084043`) across `SOLUTION.md`, `verify.py`, and `README.md` (zero occurrences of `1606.00051` remain in any deliverable).
2. **Re-checked claimed agreement directly against `arXiv:1608.02899` (`paper.tex` and `1608.02899.pdf`, p. 5, Eqs. 40, 41, 43, 45, plus Eqs. 42, 46–47, 49):**
   - In CPY notation ($M = m_1$, $M_{\rm ext} = m_2$, $M_T = m$, $f = X_1$, $f_{\rm ext} = X_2$, $\eta = \nu$, $\sigma = \sqrt{1-\chi^2}$, $x_{\rm CPY} = (M_T \omega_{\rm orb})^{1/3} = v = x^{1/2}$):
     - **Eq. (40):** $\Omega = \epsilon \frac{v^3}{M_T}[1 - \eta v^2 + \mathcal{O}(v^3)]$;
     - **Eq. (41):** $t = [1 + \frac{1}{2}(2f+3f_{\rm ext})f_{\rm ext} v^2 + \mathcal{O}(v^4)]\bar t$ (the 1PN proper-time redshift transformation);
     - **Eq. (43):** $\langle dM/dt\rangle = \Omega(\Omega_H - \Omega) C_x$ (with angular-momentum flux Eq. 42: $\langle dJ/dt\rangle = (\Omega_H - \Omega) C_x$);
     - **Eq. (45):** $C_x = -\frac{16}{5} M^2 f^2 \eta^2 (1+\sigma) v^{12}\{1 + 3\chi^2 + \frac{1}{4}[3(2+\chi^2) + 2f(1+3\chi^2)(2+3f)]v^2 + \mathcal{O}(v^3)\}$.
   - Evaluating the nonspinning limit ($\chi = 0 \implies \sigma = 1, \Omega_H = 0$, $v^2 = x$) of **Eqs. (40), (43), and (45)** yields
     $$\left\langle\frac{dm_1}{dt}\right\rangle\bigg|_{\chi=0} = -\Omega^2 C_x\big|_{\chi=0} = \frac{32}{5} X_1^4 \nu^2 x^9\left[1 + \left(\frac{3}{2} + X_1 + \frac{3}{2}X_1^2 - 2\nu\right)x + \mathcal{O}(x^2)\right] = \frac{32}{5} X_1^4 \nu^2 x^9\left[1 + \left(\frac{3}{2} - X_1 + \frac{7}{2}X_1^2\right)x + \mathcal{O}(x^2)\right],$$
     verified in `verify.py` (Section 3) to match Taylor & Poisson (`arXiv:0806.3052` Eq. 9.4) converted from harmonic $M/r$ to $x$ and multiplied by the 1PN redshift (`0806.3052` Eq. 7.30 / `1608.02899` Eq. 41) **identically** (`diff == 0`, plus numerical spot-checks at $q=1,4,10$). In addition, `verify.py` checks CPY Eqs. (40), (47), and (49) for $\langle dM/dv\rangle = -\Omega^2 C'_x|_{\chi=0}$ through relative 1PN (`1247/336 + 7/4 X_1 + 3/4 X_1^2`, `diff == 0`).
3. **Explicit credit for the redshift-corrected 1PN horizon flux:**
   - **Old:** Framed the proper-time redshift correction primarily as a finding of this submission relative to Nagar & Akcay (`arXiv:1112.2840`), mentioning Chatziioannou–Poisson–Yunes only parenthetically under the wrong arXiv ID.
   - **New:** Explicitly credits Chatziioannou, Poisson, and Yunes (`arXiv:1608.02899`, Eqs. 40, 41, 43, 45) in `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` for deriving the redshift-corrected barycentric 1PN horizon energy flux for arbitrary spins and mass ratios, clarifying that our contribution in the horizon sector is taking the $\chi_i=0$ limit of their result ($h_5(\nu) = 4 - 22\nu + \frac{59}{2}\nu^2 - 7\nu^3$, contrasting with `arXiv:1112.2840` Sec. II which omitted $z_i$) and combining it with all remaining 5PN mechanisms (including secular mass growth and 5PN tidal spin-up $\delta S_i \propto x_I^{7/2}$ feeding 1.5PN spin-orbit) into the complete 6-mechanism phase $\psi_{H,5}(\nu)$ and $\Psi_{H,5}^{\rm SPA}(\nu)$.
4. **Full primary-source audit of every listed reference (`## Sources`):**
   - Downloaded and directly opened **every single paper** listed in `## Sources` (all 19 cited arXiv papers, verified from their downloaded arXiv LaTeX/PDF/ancillary sources), and corrected all additional errors discovered during the audit:
     - **Removed 4 uncited preprints** from old item 17 (`2504.20204`, `2610.42057`, `2612.37714`, `2612.40536`) so that every source in `## Sources` is both directly opened and cited in the text (1-to-1 match across all 19 arXiv IDs).
     - **Fixed `arXiv:2407.00366` metadata** (Warburton et al.): corrected title from *Comparing post-Newtonian and second-order self-force fluxes* to *Comparison of 4.5PN and 2SF gravitational energy fluxes from quasicircular compact binaries*, updated journal from PRD 110, 084014 (2024) to **Phys. Rev. D 113, 084050 (2026)** (DOI `10.1103/tzsw-kcyt`), and corrected author order (`L. Durkan, G. Faye`).
     - **Fixed `arXiv:2604.09545` section references:** updated stale `Sec. 7` references to the actual v3 sections (`Sec. 4.2` Eq. 4.45 for isotropic in-in/PB Hamiltonian, `Sec. 4.3` Eqs. 4.48–4.49 for PB EOB coefficients, and `Sec. 6` Eqs. 6.7–6.8 for $\gamma$-3 EOB coefficients, plus `anc-5PNFull.m`).
     - **Fixed `arXiv:2212.13095` (Saketh et al., Sec. V) factor-of-2 description:** the previous write-up inaccurately stated $\delta\psi_{8(l)}^{(\rm PN)} = -\frac{20}{3}(1-4\nu+2\nu^2)$ multiplying $\ln x = 2\ln v$. Direct reading of `2212.13095/arxiv_ver.tex` shows that at $\chi_1 = \chi_2 = 0$ BOTH $\delta\psi_8^{(\rm PN),a}$ and $\delta\psi_8^{(\rm PN),b}$ equal $+\frac{20}{9}(1-4\nu+2\nu^2)$, so $\delta\psi_{8(l)}^{(\rm PN)} = -3(\delta\psi_8^{(\rm PN),a}+\delta\psi_8^{(\rm PN),b}) = -\frac{40}{3}(1-4\nu+2\nu^2) = \Psi_{H,4}^{\rm SPA}(\nu)$ multiplies $v^8\ln v$ directly (now verified symbolically in `verify.py`).
     - **Fixed `arXiv:2504.13245`, `arXiv:1703.08107`, `arXiv:2410.23950`, and `arXiv:0806.3052` metadata/equations:** updated full titles, journals/DOIs/errata, author lists, and exact equation numbers (`0806.3052` Eqs. 7.30, 7.31, 7.37, 9.4 & Sec. IX for the rigid-rotation relation).

---

### Request 2 — Blümlein, Maier, Marquard & Schäfer (`arXiv:2110.13822`, Eq. 83) and Replacement of the "First Closed-Form Derivation" Claim

1. **Cited Blümlein, Maier, Marquard & Schäfer (`arXiv:2110.13822`, Nucl. Phys. B 983, 115900 (2022)) throughout:**
   - **Old:** Omitted `arXiv:2110.13822` completely and claimed in `## Which open part` a *"first closed-form derivation combining Bini–Damour–Geralico [arXiv:2003.11891] with the 2026 Porto–Riva determination of $a_6^{\nu^2}$"*.
   - **New:** Explicitly cites Blümlein, Maier, Marquard, and Schäfer (`arXiv:2110.13822`, Eqs. 47, 81, 83) in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, `## Comparison with known results`, `verify.py`, and `README.md`, acknowledging that Eq. (83) of `arXiv:2110.13822` already provides the complete circular-orbit relation $j(x)$ through 5PN (and Eq. 81 gives local $E^{\rm circ,h}(j)$), which fixes the closed-form 5PN circular binding energy $E(x)$ immediately via the First Law $\frac{d(E/\mu)}{dx} = x^{3/2}\frac{dj}{dx}$. Zero occurrences of *"first closed-form"* remain anywhere.
2. **Exact term-by-term cross-check and pinpoint analytical delta in `verify.py` (Section 1):**
   - Verified the conservative circular First Law $\frac{d(E/\mu)}{dx} = x^{3/2}\frac{dj}{dx}$ identically across 0PN–5PN (`diff == 0`).
   - Verified **exact zero-difference identity** across EVERY 0PN–5PN term ($\nu^0\dots\nu^5$ and all $\pi^2, \gamma_{\rm E}, \ln 2, \ln 3, \ln x$ terms) of `arXiv:2110.13822` Eq. (83) ($j(x)$) and Eq. (81) ($E^{\rm circ,h}(j)$) when setting $a_6^{\nu^2} = a_{6,{\rm loc}}^{\nu^2,({\rm BMMS})} = -\frac{1749043}{1575} + \frac{25911}{256}\pi^2$ (Eq. 47 of `2110.13822`), corresponding to $e_5^{(\nu^2,{\rm BMMS})} = -\frac{300675521}{100800} + \frac{289595}{1024}\pi^2 - \frac{1312}{5}\gamma_{\rm E} - \frac{3488}{35}\ln 2 - \frac{2916}{7}\ln 3 - \frac{656}{5}\ln x$.
   - Pinpointed the **exact and sole analytical difference** from updating $a_6^{\nu^2}$ to Porto & Riva (`arXiv:2604.09545`v3, Eqs. 4.49 & 6.8):
     - **PB / Feynman minus BMMS (`2110.13822`):**
       $$\Delta a_6^{\nu^2} = +\frac{10148}{525}, \quad \Delta e_5 = +\frac{10148}{175}\nu^2, \quad \Delta j_5 = -\frac{20296}{525}\nu^2, \quad \Delta\psi_5 = -\frac{60888}{175}\nu^2, \quad \Delta\Psi_5^{\rm SPA} = +\frac{243552}{175}\nu^2$$
       (updating the rational $x^5\nu^2$ coefficient in $j(x)$ from $+\frac{99980267}{50400}$ to $+\frac{98031851}{50400}$ and in $e_5(x)$ from $-\frac{300675521}{100800}$ to $-\frac{294830273}{100800}$; adds a new `PB - BMMS` cycle column in Section 4 of `verify.py` and `SOLUTION.md`, e.g. $+0.00946$ cycles for LIGO $10+10\,M_\odot$ and $+0.00981$ cycles for ET $1.4+1.4\,M_\odot$ and LISA $10^5+10^5\,M_\odot$).
     - **$\gamma$-3 minus BMMS (`2110.13822`):**
       $$\Delta a_6^{\nu^2} = \frac{311359}{6300} - \frac{907}{400}\pi^2, \quad \Delta e_5 = \left(\frac{311359}{2100} - \frac{2721}{400}\pi^2\right)\nu^2, \quad \Delta j_5 = \left(-\frac{311359}{3150} + \frac{907}{200}\pi^2\right)\nu^2.$$
3. **Precise statement of what is new relative to Blümlein et al. (`arXiv:2110.13822`):**
   - Updating the $\mathcal{O}(\nu^2)$ circular binding energy $E(x)$ and $j(x)$ using Porto & Riva's (`2604.09545`v3) PB and $\gamma$-3 determinations of $a_6^{\nu^2}$ (quantifying the exact shifts relative to `2110.13822` Eq. 83);
   - Computing the gauge-invariant circular energy/angular-momentum shifts ($\delta\hat E|_\Omega = \frac{204766}{4725}\nu^2 x^6$, $\delta\hat L|_\Omega = \frac{4192}{75}\nu^2 x^{9/2}$) and circular First-Law defect ($\frac{13388}{1575}\nu^2 x^5$) of the full non-Hamiltonian in-in 5PN dynamics of `2604.09545`v3 (proving harmonic $=$ isotropic gauge invariance);
   - Propagating the updated $E_{\rm 5PN}(x)$ explicitly into the 5PN gravitational-wave phasing $\psi(x)$, observable $\psi_{22}(x_{22})$, $\Psi_{22}^{\rm SPA}(v_{22})$, and $x(\tau)$ together with Fujita's 5PN $\nu^0$ flux, 0PN–4.5PN mixing, 5PN $(2,2)$ mode phase modulation, complete 6-mechanism 5PN nonspinning BH horizon-absorption phasing, and 5PN tidal phasing.

---

## Verification Status

Ran `python3 -I -W error /workspace/submission/PC-002459/verify.py`: **ALL VERIFICATION CHECKS PASSED (exit code 0) in 1.00 s** (zero warnings, zero network access, stdlib + `numpy` + `scipy` only).

---

## Ready-to-Sync Replacement Blocks for GitHub Issue #11706

### Replacement Issue Title

```text
[PC-2459] Solution: Fifth post-Newtonian gravitational-wave phase for nonspinning compact binaries in closed form (updating O(nu^2) 5PN dynamics, with O(nu^>=1) 5PN radiative flux parameterized)
```

### Replacement `### Which open part does this address?` (1381 chars $\le$ 1400)

```markdown
PC-2459 asks for all relative 5PN contributions to the $(2,2)$ GW phase of a nonspinning quasicircular binary. Building on Blümlein et al. (arXiv:2110.13822 Eq. 83, giving circular $j(x)$ through 5PN) and Chatziioannou–Poisson–Yunes (arXiv:1608.02899 Eqs. 40, 41, 43, 45, giving the redshift-corrected 1PN barycentric horizon flux), we derive in closed rational form:
1. **Updated 5PN circular $E(x)$, $j(x)$ & in-in shifts:** updating $a_6^{\nu^2}$ from arXiv:2110.13822 Eq. 47 to Porto & Riva (arXiv:2604.09545, PB & $\gamma$-3), plus the gauge-invariant circular energy/AM shifts and First-Law defect of their non-Hamiltonian in-in 5PN dynamics.
2. **5PN point-particle phasing & $(2,2)$ modulation:** closed-form $\psi_{22}(x_{22})$, $\Psi_{22}^{\rm SPA}(v_{22})$, and $x(\tau)$ combining updated $E_{\rm 5PN}(x)$, 0PN–4.5PN mixing, Fujita's $\nu^0$ 5PN flux, and the 5PN $\arg H_{22}$ shift ($+256\nu^2$ TD / $-1024\nu^2$ SPA).
3. **Complete 6-mechanism 5PN nonspinning BH horizon phase $\psi_{H,5}(\nu)$, $\Psi_{H,5}^{\rm SPA}(\nu)$** (combining arXiv:1608.02899's redshift-corrected flux with secular mass shift and 5PN tidal spin-up feeding 1.5PN SO) unified with the 5PN tidal phase (arXiv:2005.13367).

**Still open:** comparable-mass ($\nu^{\ge 1}$) 5PN radiative flux $\delta\hat{\mathcal{F}}_{\infty,5}^{(\nu\ge 1)}$ and conservative/dissipative prescription matching.
```

### Replacement `### Earlier submissions this builds on` (`Comparison with known results`)

```markdown
- **Earlier Physics Commons submissions:** None (only our issue #11706 appears for `PC-2459` / `PC-002459`).
- **vs. Blümlein et al. (arXiv:2110.13822), Bini–Damour–Geralico (arXiv:2003.11891), and Porto–Riva (arXiv:2604.09545):** arXiv:2110.13822 (Eq. 83) already gave 5PN circular $j(x)$ (and local $E^{\rm circ,h}(j)$ in Eq. 81), fixing $E(x)$ via $d(E/\mu)/dx = x^{3/2} dj/dx$ for their Eq. (47) $a_6^{\nu^2} = -\frac{1749043}{1575}+\frac{25911}{256}\pi^2$. New relative to arXiv:2110.13822 and arXiv:2604.09545: (i) exact 0PN–5PN verification against Eqs. (81, 83) of arXiv:2110.13822 and updating $a_6^{\nu^2}$ to arXiv:2604.09545v3 (Eqs. 4.49, 6.8), shifting ONLY $\mathcal{O}(\nu^2)$ by $\Delta e_5 = +\frac{10148}{175}\nu^2$, $\Delta j_5 = -\frac{20296}{525}\nu^2$, $\Delta\psi_5 = -\frac{60888}{175}\nu^2$ in PB (and $\Delta e_5 = (\frac{311359}{2100}-\frac{2721}{400}\pi^2)\nu^2$ in $\gamma$-3); (ii) gauge-invariant circular shifts ($\delta\hat E|_\Omega = \frac{204766}{4725}\nu^2 x^6$, $\delta\hat L|_\Omega = \frac{4192}{75}\nu^2 x^{9/2}$, First-Law defect $\frac{13388}{1575}\nu^2 x^5$) of full in-in dynamics (harmonic $=$ isotropic); and (iii) propagating $E_{\rm 5PN}(x)$ into $\psi(x)$, $\Psi_{\rm SPA}(v)$, and $x(\tau)$.
- **vs. Blanchet et al. (arXiv:2304.11185):** Published nonspinning phasing stops at 4.5PN. We match 0PN–4.5PN identically and extend to 5PN with updated $E_{\rm 5PN}(x)$, Fujita's $\nu^0$ flux, 0PN–4.5PN mixing, $(2,2)$ mode shift ($+256\nu^2$ TD / $-1024\nu^2$ SPA), $(\ln\tau)^2$ chirp term, 4PN+5PN horizon absorption, and 5PN tidal phase, leaving $\delta\hat{\mathcal{F}}_{\infty,5}^{(\nu\ge 1)}$ open.
- **vs. Chatziioannou–Poisson–Yunes (arXiv:1608.02899), Nagar–Akcay (arXiv:1112.2840), Isoyama–Nakano (arXiv:1705.03869), and Saketh et al. (arXiv:2212.13095):** arXiv:1608.02899 (Eqs. 40, 41, 43, 45) derived the redshift-corrected 1PN barycentric horizon flux (used to 3.5PN in arXiv:1705.03869); arXiv:2212.13095 stopped at 4PN ($\psi_{H,4}$). Combining the $\chi_i=0$ limit of arXiv:1608.02899 ($h_5 = 4-22\nu+\frac{59}{2}\nu^2-7\nu^3$, vs. arXiv:1112.2840 without redshift) with secular mass growth and 5PN spin-up (1.5PN SO) gives complete $\psi_{H,5}(\nu) = \frac{1667}{168}-\frac{18047}{420}\nu+\frac{169}{6}\nu^2+\frac{106}{35}\nu^3$, proved three ways.
- **vs. Messina–Nagar (arXiv:1703.08107):** Extracting $c_{22}^{\rm 4PN}(\nu)$ from arXiv:2407.00366 App. A yields $+\frac{8819}{441}\mathrm{eulerlog}_2(x)$, showing naive EOB tail factorization misses $\nu^{\ge 1}\ln x$ at 5PN.
```
