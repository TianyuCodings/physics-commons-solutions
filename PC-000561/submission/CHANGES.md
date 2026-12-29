# Revision Summary for PC-000561 (GitHub Issue #11577)

This revision directly addresses both reviewer requests on issue #11577, withdraws the overclaimed no-go theorems that do not hold unconditionally, reconciles our analysis with Pourovskii *et al.* (PRB 75, 235107, 2007, Table 1) and the orbitally degenerate Periodic Anderson Model / single-site DMFT literature, reframes the pure-$5f^5$ and $w_6$ constraints strictly as conditional estimates parametrized by $\chi_{\rm bg}$, and fixes the arXiv title/identifier mismatches flagged during intake.

---

## Verbatim Reviewer Requests and Point-by-Point Response

### Reviewer Request 1
> 1. Please prove that the Wilson-ratio range used in Theorem 3 (R_W at least 1, taken from a degenerate impurity model, with the 293 K neutron susceptibility as its zero-temperature value) holds for a mixed-valence 5f4/5f5/5f6 lattice, or withdraw the claims that single-site DMFT is capped at 10.5 mJ/mol/K^2 and that all single-scale proposals are eliminated; please also address Pourovskii et al., Phys. Rev. B 75, 235107 (2007), Table 1, where single-site LDA+FLEX DMFT gives 37.9 mJ/mol/K^2 for delta-Pu.

#### How Addressed
1. **Explicit Withdrawal of Overclaimed No-Go Bounds:**
   - The $R_W \in [1, N/(N-1)]$ bound taken from an idealized $T=0$ single-multiplet $SU(N)$ Anderson impurity model does **not** hold as a general bound for a mixed-valence $5f^4/5f^5/5f^6$ periodic lattice evaluated with the $T=293\text{ K}$ ARCS neutron susceptibility $\chi^{\rm INS}(0) = 0.8\times 10^{-4}\text{ cm}^3/\text{mol}$.
   - We therefore **explicitly withdraw** both:
     - the claim that single-site DMFT is capped at $\gamma_{\rm corr} \le 10.5\text{ mJ mol}^{-1}\text{ K}^{-2}$, and
     - the claim that all single-scale microscopic proposals in the literature are eliminated.
   - The former "Theorem 3 (No-Go Bound on Single-Scale High-$T_K$ DMFT)" has been replaced by **Proposition 3** (and the former Theorem 4 renumbered to **Theorem 3**).

2. **Direct Reconciliation with Pourovskii *et al.* (PRB 75, 235107, 2007, Table 1) and Other Single-Site DMFT Results:**
   - Verified directly from the LaTeX source (`arXiv:cond-mat/0702342`) and published PRB Table 1: **Pourovskii *et al.* (2007)** use single-site FPLMTO LDA+DMFT with a spin-orbital T-matrix FLEX impurity solver ($U=3\text{ eV}, J=0.55\text{ eV}, T=950\text{ K}$) starting from open-shell LDA ($5f^5+$) and obtain **$m^*/m = 4.02$ and $\gamma = 37.9\text{ mJ mol}^{-1}\text{ K}^{-2}$** for $\delta$-Pu (vs. $20.7$ for $\alpha$-Pu, and $8.6$ for closed-shell $5f^6-$ LDA+U+FLEX). This exceeds the withdrawn $10.5\text{ mJ mol}^{-1}\text{ K}^{-2}$ cap by **$3.59\times$** (corresponding to $\gamma = \frac{\pi^2}{3} k_B^2 \mathrm{Tr}[N(E_F) Z^{-1}]$ with effective lattice DOS $N_{\rm eff}(E_F) \approx 4.00\text{ eV}^{-1}$). We also note transparently the solver caveats stated by Pourovskii *et al.* themselves (perturbative FLEX at $T=950\text{ K}$, omitting full atomic multiplet structure and not computing $\chi_{\rm spin}(0)$).
   - We also cite two additional non-perturbative single-site CTQMC DMFT results that independently refute the $10.5$ cap:
     - **Marianetti *et al.* (PRL 101, 056403, 2008, `arXiv:0805.1604`):** single-site CTQMC with full rotationally invariant Slater exchange ($U=4\text{ eV}, 80\%$ Cowan) gives $Z_{5/2}=0.26, Z_{7/2}=0.32$ and **$\gamma = 20.4\text{ mJ mol}^{-1}\text{ K}^{-2}$** ($1.93\times$ above $10.5$, rising to $30.6\text{--}40.8\text{ mJ mol}^{-1}\text{ K}^{-2}$ with electron–phonon coupling $\lambda_{\rm el-ph} = 0.5\text{--}1.0$) alongside a Pauli-like local susceptibility below $600\text{ K}$.
     - **Huang & Lu (PRB 101, 125123, 2020, Table III):** single-site CTQMC DMFT finds even smaller quasiparticle weights $Z_{5/2} = 0.120$ ($m^*_{5/2} = 8.35\,m_e$) and $Z_{7/2} = 0.154$ ($m^*_{7/2} = 6.51\,m_e$).

3. **Quantitative Breakdown of Why the Idealized $SU(N)$ Impurity Bound Fails for $\delta$-Pu (Five Mechanisms, Verified in `verify.py` Sec. 3):**
   - We restrict $R_W \in [1, N/(N-1)]$ strictly to its proved domain (idealized $T=0$ single-multiplet repulsive $SU(N)$ impurity; Nishikawa, Crow & Hewson 2010 `arXiv:1005.5113`, `1007.4175`; Oguri & Sakano 2013 `arXiv:1210.3227`) as a **diagnostic benchmark** ($\gamma_{\rm imp} = 8.8\text{--}10.5\text{ mJ mol}^{-1}\text{ K}^{-2}$ at $\chi_{\rm imp}(0) = 0.8\times 10^{-4}$), and quantify five reasons why it fails for a mixed-valence $5f^4/5f^5/5f^6$ lattice at $T=293\text{ K}$:
     1. *Kontani & Yamada (1996, 1997) $1/z$-enhanced interband Van Vleck term $\chi_V$ in the $J=5/2$ Periodic Anderson Model:* $\chi_P^0/\chi_V^0 = 1.19$ ($A=1/3, C=0.152$), so $\chi_P/\chi_{\rm tot} = 0.5440$; omitting $\chi_V$ lowers the apparent $\gamma$ scale by **$1.84\times$** (lifting $8.8\text{--}10.5$ to $16.2\text{--}19.4\text{ mJ mol}^{-1}\text{ K}^{-2}$, or $22.2\text{--}26.6$ at $+1\sigma$).
     2. *Multi-orbital $5f_{5/2}/5f_{7/2}$ + $spd$ bands and mixed-valence non-magnetic $5f^6$ ($J=0$) singlet admixture* (no single fixed Landé $g_J$).
     3. *Finite-temperature ($T=293\text{ K}$) thermal suppression of $\chi^{\rm INS}(293\text{ K})$ vs. $\chi_{\rm spin}(0)$:* exact Lorentzian thermal integration gives $\chi(0)/\chi(293\text{ K}) = 1.20\times$ ($T^*=975\text{ K}$), $1.27\times$ ($800\text{ K}$), $1.51\times$ ($500\text{ K}$), $1.98\times$ ($300\text{ K}$), $2.59\times$ ($200\text{ K}$), and $4.44\times$ ($100\text{ K}$), plus $(Q,\omega)$ cutoff truncation at $250\text{ meV}$.
     4. *Lattice antiferromagnetic Landau suppression ($F_0^a > 0$):* allows $R_W^{\rm lat} = (1+F_0^a)^{-1} < 1$ beyond the local-vertex impurity approximation.
     5. *Electron–phonon enhancement $(1+\lambda_{\rm el-ph})$:* enhances $\gamma_{\rm el}$ without enhancing $\chi_{\rm spin}(0)$.
   - Combining just (1), (3), and (5) lifts the $N=6$ Kondo scale from $8.8$ to **$30.7\text{--}64.1\text{ mJ mol}^{-1}\text{ K}^{-2}$**, reconciling single-site DMFT with both Janoschek's $293\text{ K}$ INS data and experimental $\gamma_{\rm el}$.
   - The atomic $J=5/2$ completeness identity $\sum_{\alpha\in\Gamma_8}|\langle\Gamma_8,\alpha|J_z|\Gamma_7,\pm\rangle|^2 = 20/9$ ($\Delta_{\rm CEF} \ge 227\text{--}341\text{ meV}$) is retained strictly as an exact atomic-multiplet constraint against fixing the naive impurity estimate via isolated $\Gamma_7$ projection.

---

### Reviewer Request 2
> 2. Please justify the conduction susceptibility window (at most 1.0 to 1.5 x 10^-4 cm^3/mol) on which the exclusion of pure 5f5 and the lower bound on the 5f6 weight rest, since your own evaluation of the Janoschek DMFT weights needs 1.75 to 2.39 x 10^-4 from conduction or interband terms, comparable to what pure 5f5 would need; otherwise state these results as conditional estimates rather than no-go theorems.

#### How Addressed
1. **Explicit Withdrawal of Unconditional Pure-$5f^5$ Exclusion and Unconditional $w_6$ Lower Bound:**
   - We agree with the reviewer: a hard ceiling $\chi_{\rm bg} \le 1.0\text{--}1.5\times 10^{-4}\text{ cm}^3/\text{mol}$ cannot be justified unconditionally. Three independent pieces of evidence in our own analysis confirm this:
     1. Even for **localized $5f^6$ Am metal** ($\chi_{\rm Am} = 8.3\times 10^{-4}\text{ cm}^3/\text{mol}$), atomic full-multiplet diagonalization gives $\chi_{\rm VV}^{\rm atom}(\text{Am}^{3+}) = 4.50\text{--}4.99\times 10^{-4}\text{ cm}^3/\text{mol}$, leaving a **$3.31\text{--}3.80\times 10^{-4}\text{ cm}^3/\text{mol}$** non-atomic metallic/interband gap.
     2. **Kontani & Yamada (1996, 1997)** prove that in an orbitally degenerate $J=5/2$ periodic Anderson lattice, the itinerant interband Kubo–Van Vleck susceptibility $\chi_V$ is correlation-enhanced by $1/z(0)$ and carries $\sim 46\%$ of the correlated $f$-electron susceptibility.
     3. **Janoschek *et al.*'s (2015) own DMFT weights** $(0.121, 0.667, 0.212)$ require $\chi_{\rm bg} = 1.75\text{--}2.39\times 10^{-4}\text{ cm}^3/\text{mol}$ ($2.16\times 10^{-4}$ at $80\%$ Cowan; $2.15\times 10^{-4}$ for Shick *et al.* 2013 parameters), only **$0.44\text{--}0.79\times 10^{-4}\text{ cm}^3/\text{mol}$** below pure $5f^5$'s $2.54\text{--}2.83\times 10^{-4}\text{ cm}^3/\text{mol}$ ($2.75\times 10^{-4}$ at $80\%$ Cowan; $2.71\times 10^{-4}$ for Shick 2013).

2. **Full Conditional Parametrization $w_{6,\min}(\chi_{\rm bg}^{\max})$ (Verified in `verify.py` Sec. 1):**
   - Theorem 1 now cleanly separates the **atomic multiplet laws** (anti-correlation $\partial B/\partial\kappa < 0, \partial\chi_{\rm VV}^{\rm atom}/\partial\kappa > 0$, exact $\chi_{\rm VV}^{\rm atom}(5f^{4,5,6})$ values, and correction of Janoschek Table 2) from **conditional susceptibility-budget estimates** parametrized by $\chi_{\rm bg}^{\max} \in [0.50, 3.00]\times 10^{-4}\text{ cm}^3/\text{mol}$, where $\chi_{\rm bg} \equiv \chi_{\rm cond} + \chi_{\rm interband}^{\rm itinerant} + \chi_{\rm core\ dia} + \delta\chi_{\rm INS}$.
   - We also corrected an arithmetic tightening in our previous `verify.py`: using the full simultaneous error band $\chi_{\rm Bulk}\in[5.0,5.5]$ and $\chi^{\rm INS}\in[0.5,1.1]$ gives $\chi_{\rm VV}^{\rm atom}\ge 3.9 - \chi_{\rm bg}^{\max}$ (whereas the previous script used $4.2 - \chi_{\rm bg}^{\max}$, corresponding to fixed $\chi_{\rm Bulk}=5.3$ with $+1\sigma$ $\chi^{\rm INS}=1.1$). Both curves plus the central curve ($4.5 - \chi_{\rm bg}^{\max}$) are now tabulated explicitly:
     - *Old unconditional claim:* "$w_6 \ge 0.17$ ($N_{4,5}$) / $w_6 \ge 0.23$ ($M_{4,5}$) for $\kappa\le 0.85$; $w_6 \ge 0.09$ at $\chi_{spd}\le 1.5$; pure $5f^5$ eliminated."
     - *New conditional result:*
       - Full error band ($\chi_{\rm VV}^{\rm atom} \ge 3.9 - \chi_{\rm bg}^{\max}$, $\kappa \le 0.85$): $w_{6,\min} = 0.12$ ($N_{4,5}$) / $0.16$ ($M_{4,5}$) if $\chi_{\rm bg} \le 1.0$; $0.04$ / $0.10$ if $\chi_{\rm bg} \le 1.5$; **$0.00$** once $\chi_{\rm bg}^{\max} \ge 1.75\text{--}2.00\times 10^{-4}\text{ cm}^3/\text{mol}$.
       - Fixed $\chi_{\rm Bulk}=5.3, \chi^{\rm INS}\le 1.1$ ($\chi_{\rm VV}^{\rm atom} \ge 4.2 - \chi_{\rm bg}^{\max}$, $\kappa \le 0.85$): reproduces $0.17$ / $0.23$ at $\chi_{\rm bg}^{\max} = 1.0$ and $0.09$ / $0.13$ at $\chi_{\rm bg}^{\max} = 1.5$, dropping to **$0.00$** by $\chi_{\rm bg}^{\max} = 2.00\text{--}2.50\times 10^{-4}$.
       - Central values ($\chi_{\rm Bulk}=5.3, \chi^{\rm INS}=0.8$): drops to **$0.00$** at $\chi_{\rm bg}^{\max} = 2.50\text{--}2.75\times 10^{-4}$.
   - We explicitly highlight that because bulk $\chi_{\rm Bulk}$ leaves pure $5f^5$ and Janoschek DMFT nearly degenerate in $\chi_{\rm bg}$, the $5f$-selective $55\text{ T}$ $M_{4,5}$ XMCD and static polarized-neutron $C_2^{\rm eff}(0)$ probes of Theorem 2 provide the decisive experimental separation.

---

## Additional Verification & Citation Improvements

- **Fixed arXiv title/ID mismatches flagged at intake:**
  - Replaced unverified `arXiv:1412.2489` (which points to a PuO$_2$ photoemission preprint) with the directly opened and verified **Shick *et al.*, PRB 87, 020505(R) (2013), `arXiv:1301.3713`** parameter set ($F^2=7.76, F^4=5.05, F^6=3.07, \zeta_{5f}=0.29\text{ eV}$).
  - Corrected titles to match the exact opened arXiv records for `arXiv:cond-mat/0508694` (Heffner *et al.*, *New limits on the ordered moments in $\alpha$-Pu and Ga-stabilized $\delta$-Pu*) and `arXiv:cond-mat/0512185` (Pourovskii *et al.*, *Nature of non-magnetic strongly-correlated state in $\delta$-plutonium*), and verified every single reference in `## Sources` directly against opened files.
- **Strengthened Harrison *et al.* (2019) audit in Theorem 3:** Verified that replacing $T$ by Harrison's valence-fluctuation smoothed $T_0 = \sqrt{T^2 + T_*^2}$ ($T_* = 50\text{ K}$) and extending $\mu_1^*$ down to $1.3\,\mu_B$ leaves the Curie–Schottky peak height strictly invariant ($366.6\text{--}971.9\times 10^{-6}\text{ emu/mol}$, $20\text{--}54\times$ above $\Delta\chi_{\rm exp}$).
- **Single-core verification:** `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 taskset -c 0 python3 -W error /workspace/submission/PC-000561/verify.py` exits with code `0`, zero warnings, bit-for-bit identical output across repeated runs, in `~6.1 s`.
