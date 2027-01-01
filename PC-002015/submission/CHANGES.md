# Summary of Revisions Addressing Reviewer Requests on Issue #12750 (PC-002015 / PC-2015)

Each of the three numbered reviewer requests on GitHub Issue `#12750` (`revision-1`, 2026-12-29) has been addressed in full in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Reframe $N_c = 3$ non-overlap as a heuristic estimate, soften "refuting quark-loop suppression", and state both caveats explicitly

### Reviewer request
> "1. Please present the statement that no density interval exists at N_c = 3 as a heuristic estimate rather than a proof, and likewise soften 'refuting quark-loop suppression': it applies the leading-order perturbative Debye mass at $\mu_q = 0.41$ GeV, where your own N3LO code gives a negative pressure at $X = 1$, and it depends on the chosen cut-offs ($m_E$ is about $0.91$ GeV at your 30% control threshold, so a confinement scale above that value would give an overlap)."

### How it was addressed (Before vs. After)
- **Non-overlap reframed as a heuristic perturbative scale estimate (not a proof)**:
  - *Before*: Claimed that comparing $m_E(\mu_q)$ against $\sqrt{\sigma}$ and $m_\rho$ and $\mu_q^{\rm pQCD}$ *"proves zero overlap at $N_c = 3$"* and *"no finite density interval at $N_c = 3$ simultaneously admits unscreened confinement ($m_E < \Lambda_{\rm conf}$) and a controlled perturbative quark-based description of $P(\mu_B)$"*.
  - *After*: Reframed explicitly as a **heuristic perturbative scale-overlap map** (not a proof) in Pillar II Sec. 4 and Result item 2, and applied the same caveat to the QCS ratio $R_{\rm DR}(3)$ in Pillar III.
- **Explicit nonperturbative breakdown caveat & massless/massive fix**:
  - *Before*: Evaluated LO $m_E = \sqrt{\sigma} = 0.440\,\mathrm{GeV}$ at $\mu_q = 0.412\,\mathrm{GeV}$ (inadvertently computing the massless crossing $0.4122\,\mathrm{GeV}$ while describing it as massive $m_s$) without noting that $\mathrm{N^3LO}$ $P(X=1)$ is negative there.
  - *After*: Explicitly computes and reports **both** crossings — $\mu_q = 0.4215\,\mathrm{GeV}$ (massive $m_s$) and $0.4122\,\mathrm{GeV}$ (massless) — and explicitly reports that our own $\mathrm{N^3LO}$ code gives **negative** pressure there: $P_{\rm N^3LO}(X=1)/P_{\rm free} = -0.9783$ at $\mu_q = 0.412\,\mathrm{GeV}$ and $-0.8335$ at $\mu_q = 0.4215\,\mathrm{GeV}$, crossing zero only at $\mu_q = 0.5302\,\mathrm{GeV}$ ($X = 1$) and $0.8691\,\mathrm{GeV}$ ($X = 1/2$).
- **Explicit cutoff & confinement-scale sensitivity map**:
  - *Before*: Reported only $\Lambda_{\rm conf} \in \{\sqrt{\sigma}, m_\rho\}$ at $\tau = 30\%, 20\%$ as if universal.
  - *After*: Maps the exact threshold $\Lambda_{\rm conf}^{\min}(\tau) \equiv m_E(\mu_q^{\rm pQCD}(\tau))$ across $\tau \in [15\%, 60\%]$ and $X \in [1/2, 2]$ for $P$ and $\chi_B$. Explicitly confirms $m_E(X=1) = 0.9080\,\mathrm{GeV}$ ($[0.7947, 1.1050]\,\mathrm{GeV}$ for $X \in [2, 1/2]$) at $\mu_q^{\rm pQCD}(P, 30\%) = 1.274\,\mathrm{GeV}$, and explicitly demonstrates that an overlap window **does** open at $N_c = 3$ for $\Lambda_{\rm conf} > 0.908\,\mathrm{GeV}$ (verified for $M_N = 0.9389\,\mathrm{GeV}$, giving $\mu_q^{\rm screen} = 1.330 > 1.274\,\mathrm{GeV}$), for a looser pressure cutoff $\tau > 59.4\%$ at $m_\rho$, or for $\chi_B$ alone at $\tau = 30\%$ ($\mu_q^{\rm pQCD}(\chi_B, 30\%) = 0.967\,\mathrm{GeV}$ fixed-$\bar\Lambda$ / $0.905\,\mathrm{GeV}$ fixed-$X$, giving $m_E = 0.737 / 0.703\,\mathrm{GeV} < m_\rho = 0.775\,\mathrm{GeV}$).
- **"Refuting quark-loop suppression" softened**:
  - *Before*: *"refuting quark-loop suppression in the weak-coupling quark regime at $N_c = 3$"*.
  - *After*: Removed `"refuting"` completely; replaced with the quantitative statement that the large-$N_c$ 't Hooft quark-loop-suppression approximation incurs large quantitative corrections in the weak-coupling $\mathrm{N^3LO}$ quark regime ($34.86\%$ in $P$ and $19.83\%$ in fixed-$\bar\Lambda$ $\chi_B$ at $\mu_B = 3.0\,\mathrm{GeV}, X = 1$; $52.80\%$ and $27.41\%$ at $2.6\,\mathrm{GeV}$; $42.2\%$ $\mathrm{N^2LO}$ and $54.3\%$ $\mathrm{N^3LO}$ quark-loop cancellations), while explicitly noting this does not rule out nonperturbative suppression of quark-loop screening at lower strongly coupled densities.
- **Additional quantitative strengthening in Pillar II**:
  - Added the closed-form planar 't Hooft four-loop series cross-checked against both `2612.27161` ($c_{\rm 4L} = -9.0315$) and the 20-digit Table I of `2612.26762` ($c_{\rm 4L} = -9.03491$), the complete $\mathrm{N^3LO}$ flavor-resolved susceptibility matrix $(\chi_B, \chi_I, \chi_{uu}, \chi_{ud})$ from `2612.26762` Table III (passing five RG consistency checks, showing $\chi_{ud}/\chi_{uu} \in [0.0055, 0.0080]$ vs. $+0.50\text{--}0.80$ in confined baryon gases), and the complete-$\mathrm{N^3LO}$ Komoltsev–Kurkela bound also at the $30\%$-control anchor $\mu_H = 3.822\,\mathrm{GeV}$ ($-8.1\%$ tightening at $\mu_B = 2.0\,\mathrm{GeV}$ in addition to $-19.3\%$ at $\mu_H = 2.6\,\mathrm{GeV}$).

---

## Request 2: Correct two-step counting for Eq. (12) of `arXiv:2306.04304`, withdraw "$+26\,n_{\rm bulk}$", and state Pillar I as a conditional consistency constraint

### Reviewer request
> "2. In Pillar I, Eq. (12) of arXiv:2306.04304 has momentum-space steps at both $k_{\rm bu}$ and $k_{\rm sh}$, so please justify why only the outer one is counted or withdraw the '+26 $n_{\rm bulk}$' figure (counting both gives $n_B - n_{\rm bulk}$), and state the result as a consistency constraint conditional on H1–H3 that leaves route E4 open and does not decide whether quarkyonic matter exists, without 'strictly forbids', 'exhaustive' or the claim to address all four open clauses."

### How it was addressed (Before vs. After)
- **Withdrew the "$+26\,n_{\rm bulk}$" headline figure for Eq. (12) of `arXiv:2306.04304`**:
  - *Before*: Classified `2306.04304`, `2606.00943`, and `2604.00247` as *"Single-outer-surface diluted-bulk shells"* overcounting by $+(N_c^3 - 1)n_B^{\rm bulk} = +26\,n_B^{\rm bulk}$ (reporting `V_out/nB` up to `8.00` at $32.1\,n_0$).
  - *After*: Explicitly notes that Eq. (12) of `arXiv:2306.04304`, $f_B(k) = N_c^{-3}\Theta(k_{\rm bu}-k) + \Theta(k_{\rm sh}-k)\Theta(k-k_{\rm bu})$, has sharp momentum-space discontinuities at **both** $k_{\rm bu}$ (upward step $+(1-N_c^{-3})$) and $k_{\rm sh}$ (downward step $-1$). Because Oshikawa–Luttinger weights each particle-like ($+$) or hole-like ($-$) Fermi surface by $\pm 1$ independently of step height $Z \in (0, 1]$, counting **both** steps gives identically
    $$\mathcal{V}_{\rm two\text{-}FS} = g_B\frac{k_{\rm sh}^3 - k_{\rm bu}^3}{6\pi^2} = n_B^{\rm shell} = n_B - n_B^{\rm bulk}$$
    (deficit **$-n_B^{\rm bulk}$**, unifying Eq. (12) of `2306.04304` with the empty-core shells of `1811.12503` and `1908.04799`; in `verify.py`, `V_out/nB` is replaced by `V_2FS/nB = 1 - n_bulk/nB`, yielding deficits $-1.14\%, -4.53\%, -9.75\%, -26.93\%$ at $2.03, 4.10, 7.79, 32.12\,n_0$). Verified the analogous flavor-by-flavor deficits $(-N_c n_f^{\rm bulk})$ for the multi-flavor $(n, \Lambda_0)$ hyperon system of `2606.00943` Sec. 4.
  - Separately audited the restricted-Fock-space factorization $f_B(k) = g(k) f_{\rm FD}(k)$ of `arXiv:2604.00247`: on $T^3$, deleting $(1 - N_c^{-3})$ of bulk momentum eigenstates via $g_i \in \{0,1\}$ either violates (H1) or requires coarsening the bulk momentum lattice to $\Delta k_\alpha = N_c(2\pi/L_\alpha)$ (isomorphic to quark momenta $q_\alpha = k_\alpha/N_c$, violating H3); only if $k_{\rm bu}$ is instead treated as a non-Fermi-surface boundary (e.g. a Luttinger zero surface) on an unrestricted Fock space would counting solely the outer surface at $k_{\rm sh}$ give $g_B k_{\rm sh}^3/(6\pi^2) = n_B + (N_c^3 - 1)n_B^{\rm bulk} \neq n_B$.
- **Conditional framing & removal of overclaimed wording**:
  - *Before*: Called Pillar I an *"Exact ... no-go theorem"* that *"strictly forbids both published classes"*, listed *"four mutually exhaustive escape routes"*, and claimed in `## Which open part` *"Directly addresses all four open clauses of PC-002015"*.
  - *After*: Removed `"no-go theorem"`, `"strictly forbids"`, `"exhaustive"`, and `"Directly addresses all four open clauses"` everywhere. Pillar I is stated strictly as a **consistency constraint conditional on (H1)–(H3)**, with (E1)–(E4) presented as illustrative escape mechanisms, explicitly emphasizing that **route (E4) remains open even under (H1), (H2), and confinement**, and explicitly stating that Pillar I **does not decide whether quarkyonic matter exists** at $N_c = 3$.

---

## Request 3: Credit `arXiv:2306.04304` and `arXiv:1609.05213` and drop matching novelty claims

### Reviewer request
> "3. Please credit earlier results and drop the matching novelty claims: arXiv:2306.04304 already reports the drop in $\chi_B$ at saturation and the singular sound speed (your cusp follows from $\chi_B = n_B/(\mu_B c_s^2)$), and the soliton-lattice stationarity condition and threshold are the known chiral soliton lattice relations, Eqs. (13)–(14) of arXiv:1609.05213, here in a different setting."

### How it was addressed (Before vs. After)
- **IdylliQ saturation $\chi_B$ drop / singular sound speed**:
  - *Before*: Claimed in `## Result` and `## Comparison with known results` that *"exact differentiation of the unregularized IdylliQ EoS reveals a non-analytic baryon-susceptibility vanishing cusp $\chi_B(n_B \to n_{\rm sat}^+) \propto (n_B - n_{\rm sat})^{1/2} \to 0^+$"* and listed this as novel relative to `2306.04304`.
  - *After*: Removed this claim from `## Result` and dropped all novelty claims for it in `## Comparison with known results`. In Pillar I Sec. 5, explicitly credited `arXiv:2306.04304` (Eq. 18 and accompanying text) for reporting both the discontinuous drop in $\chi_B$ at saturation and the singular sound speed $\hat{v}_s^2 \sim N_c^{-3}\sqrt{k_{\rm sat}/\delta k}$, noting explicitly that $\chi_B \propto (n_B - n_{\rm sat})^{1/2} \to 0^+$ follows immediately via $\chi_B = n_B/(\mu_B v_s^2)$, and retaining only the numerical range $\chi_B^{\rm IdylliQ}/\chi_B^{\rm ideal} \in [0.18, 0.28]$ as a benchmark comparison against $\mathrm{N^3LO}$ quark susceptibility.
- **Chiral soliton lattice (CSL) stationarity condition and threshold**:
  - *Before*: Presented the stationarity condition $E(k)/k = \pi Q_0/(4 m_\pi)$ and threshold $Q_0^{\rm crit} = \frac{4}{\pi}m_\pi$ in `## Result`, Pillar III, and `## Comparison with known results` without citing Brauner & Yamamoto (`arXiv:1609.05213`).
  - *After*: Added `arXiv:1609.05213` (Brauner & Yamamoto, JHEP 04 (2017) 132) to `## Sources`, explicitly credited Eqs. (5), (13), and (14) of `arXiv:1609.05213` (and the earlier chiral-magnet soliton-lattice literature cited therein) in `## Result`, `## Which open part`, Pillar III Sec. 3, and `## Comparison with known results` as known CSL relations applied here to a zero-magnetic-field 1D chiral-phase modulation, and dropped all matching novelty claims.
- **Refinement of Pillar III Feynman–Hellmann numbers**:
  - Upgraded the perturbative explicit-mass scalar density from free-gas only to the two-loop **$\mathrm{NLO}$ $O(\alpha_s)$** massive quark pressure of `arXiv:0912.1856`, proving analytic cancellation of $\ln(\bar\Lambda/m_f)$ and one-loop RG invariance of $m_f(\bar\Lambda)\rho_{s,f}^{\rm NLO}(\mu_q; \bar\Lambda)$ (reducing the $X \in [1/2, 2]$ scale spread of $m_s\rho_{s,s}$ at $\mu_q = 1.0\,\mathrm{GeV}$ from $2.13\times$ to $1.56\times$, and updating the scale-matched ratios at $\mu_q = 0.867, 1.000, 1.274\,\mathrm{GeV}$ from free $0.0182, 0.0223, 0.0323$ [light] / $0.4707, 0.5862, 0.8577$ [strange] to $\mathrm{NLO}$ $0.0244, 0.0294, 0.0414$ [light] / $0.6110, 0.7534, 1.0839$ [strange] in units of $|\langle\bar u u\rangle_0(2\mu_q)|$).
