# Changes Addressing Review Requests (Revision Round 2) on Issue #11768 (PC-004185)

This revision directly resolves both numbered reviewer requests in Comment 4 (`pc-intake:revision-2`) on [OpenRSI-Foundation/physics-commons#11768](https://github.com/OpenRSI-Foundation/physics-commons/issues/11768), updates `SOLUTION.md` consistently across `## Result`, `## Which open part`, Theorems 3.1 and 5.2, the Summary Classification Table, `## Verification`, `## Sources`, and `## Comparison with known results`, and updates `verify.py` to algebraically and numerically verify every revised claim and benchmark.

---

## Reviewer Request 1 — Elementary-Scalar Scope of the $AB$ UV No-Go (Result 3, Theorem 3.1, Summary Table)

> *"1. Please restrict the AB no-go (Result 3, Theorem 3.1 and the summary-table row) to theories in which the external scalar is elementary, or extend the proof to composite scalars. Steps (i)-(iii) use the quartic coupling or effective potential of an elementary field, so they do not exclude, for example, a scalar bound state of a renormalizable asymptotically free gauge theory."*

### How Addressed
- **Restricted scope cleanly to elementary external scalars (no overclaiming for composite scalars):**
  - **Before:** Result 3, Theorem 3.1, and the Summary Table row asserted without qualification that *no* unitary, stable-vacuum, renormalizable 4D Lagrangian QFT can realize the UV regime of the $AB$ arc ($T(s,t) \sim +32\pi^2/(3\log(3s/4)) > 0$).
  - **After:** Result 3, Theorem 3.1 (`#### 3.1`), `## Which open part`, the Summary Table row (`$AB$ UV Phase`), and `## Comparison with known results` explicitly **restrict** the UV no-go proof (steps (i)–(iii)) to unitary, stable-vacuum, renormalizable 4D Lagrangian QFTs **in which the external scalar $\phi$ is an elementary field** (also noting that logarithmic UV decay $T(s,t) \sim 1/\log s \to 0$ puts an elementary $\phi$ in the perturbative asymptotically free UV RG regime, and covering both gauge-singlet and Higgsed elementary scalars in step (iii)).
  - **Explicit composite-scalar scope limitation:** Theorem 3.1 and Result 3 now explicitly state why steps (i)–(iii) do **not** exclude a **composite** scalar bound state of a renormalizable asymptotically free confining gauge theory (e.g., a $0^{++}$ glueball, $0^{-+}$ $\eta'$-like meson, or light pNGB): there is no elementary quartic $\lambda_\phi(\mu)$ or UV effective potential $V_{\rm eff}(\phi)$ at $\phi \gg \Lambda$, and an attractive low-energy effective quartic $\lambda_{\rm eff} = -32\pi c_{0,0} < 0$ ($c_{0,0} > 0$) can be generated dynamically below the confinement scale $\Lambda$ without UV vacuum instability (as already occurs in $N_f = 2$ QCD $\pi^0\pi^0$ and $N_f = 1$ $\eta'\eta'$ scattering).
  - **Sharp distinction from Theorem 1:** We keep crystal clear that **exact elastic boundary saturation** ($|S_\ell(s)| = 1$ for $s > 64/3$) on $AB$ remains excluded unconditionally for **both** elementary and composite scalars by Theorem 1 + Aks strip, whereas whether a composite-scalar asymptotically free gauge theory could realize an attractive resonance-free logarithmic $AB$-like UV phase is now explicitly listed as **Open** (in the Summary Table and in `## Which open part`).

---

## Reviewer Request 2 — Correction of $M_{2^{++}} \ge 2.994\,m$, $g_3 \ge -0.827$, and $L = 0$ vs. $L = 2$ Ordering (Result 5, Theorem 5.2(i), Summary Table, `verify.py`)

> *"2. Please correct the bound M_2++ >= 2.994 m (and g_3 >= -0.827) in Result 5, Theorem 5.2(i) and the summary table. M_0++ < M_2++ with M_0++ >= 2m implies only M_2++ > 2m, and the ratio 1.497 is the pure SU(infinity) Yang-Mills value, so either restrict the number to that case or drop it (the central-potential L=0 versus L=2 argument also does not order quark-antiquark 0++ and 2++ states, which both have L=1)."*

### How Addressed
1. **Corrected the general mass-ordering bound and derived exact monotonicity of $g_3^{(J=2)}(M_2)$ (Result 5, Theorem 5.2(i), Summary Table, `verify.py` Section 6e):**
   - **Before:** Result 5, Theorem 5.2(i), and the Summary Table presented $M_{2^{++}} \ge 2.994\,m$ and $g_3 \ge -0.827$ as a general confining gauge-sector bound following from $M_{0^{++}} < M_{2^{++}}$ and $M_{0^{++}} \ge 2m$.
   - **After:** We explicitly state that $M_{0^{++}} < M_{2^{++}}$ together with $M_{0^{++}} \ge 2m$ implies **only the strict inequality $M_{2^{++}} > 2m$**, forbidding an exact spin-2 threshold bound state at $M_2 = 2m$—not a universal finite gap such as $2.994\,m$. Setting $u := 3(M_2^2 - 4) > 0$, we derive the closed-form single spin-2 pole formula
     $$g_3^{(J=2)}(M_2) = -\frac{9(3u^2 + 40u + 160)}{(u + 8)(u^2 + 24u + 96)}, \qquad \frac{dg_3^{(J=2)}}{du} = \frac{9(3u^4 + 80u^3 + 896u^2 + 5632u + 15360)}{(u + 8)^2(u^2 + 24u + 96)^2} > 0,$$
     proving algebraically (verified in `verify.py` Section 6e) that $M_{2^{++}} > 2m$ alone implies only **$g_3^{(J=2)}(M_2) > -15/8 = -1.875$** (approached arbitrarily closely as $M_2 \to 2m^+$; cusp $C$ sits at $g_3^C = -1.946 < -15/8$ due to negative $\ell \ge 4$ threshold contributions).
2. **Restricted the central-potential $L = 0$ vs. $L = 2$ argument to spinless constituents and explicitly addressed $L = 1$ $q\bar q$ mesons:**
   - **Before:** Theorem 5.2(i) invoked the Rayleigh–Ritz inequality $E_0(L=0) < E_0(L=2)$ in a central potential as a general confining-sector proof of $M_{0^{++}} < M_{2^{++}}$.
   - **After:** We restrict the $L = 0$ vs. $L = 2$ central-potential ordering strictly to bound states of **spinless constituents** ($\Phi\bar\Phi$). We explicitly acknowledge that for **quark–antiquark ($q\bar q$) mesons**, both $0^{++}$ (${}^3P_0$) and $2^{++}$ (${}^3P_2$) have **$L = 1$** ($S = 1$, $P = (-1)^{L+1} = +$, $C = (-1)^{L+S} = +$) and are strictly degenerate in any spin-independent central potential; their splitting is controlled by spin-dependent (spin–orbit/tensor) and nonperturbative dynamics (and rigorous Euclidean QCD inequalities [Weingarten 1983; Witten 1983; Nussinov–Lampert `hep-ph/9911532`] order $0^{-+}$ lightest rather than $0^{++}$ below $2^{++}$). We include verified PDG 2024 benchmarks (`verify.py` Section 6e): heavy quarkonium splittings are small ($\chi_{c2}(1P)/\chi_{c0}(1P) = 3556.17/3414.71 = 1.0414 \implies 2.083\,m$, $g_3^{(J=2)} \ge -1.675$; $\chi_{b2}(1P)/\chi_{b0}(1P) = 9912.21/9859.44 = 1.0054 \implies 2.011\,m$, $g_3^{(J=2)} \ge -1.846$), while light isovector $P$-wave $q\bar q$ states even **invert** ($a_2(1320) = 1318.2 \pm 0.6\,\mathrm{MeV} < a_0(1450) = 1439 \pm 34\,\mathrm{MeV}$, ratio $0.916 < 1$).
3. **Restricted the lattice ratio $1.4971(82)$ (and $2.994\,m$, $g_3 \ge -0.827$) strictly to pure $SU(\infty)$ Yang–Mills (and documented pure $SU(2), SU(3)$ YM benchmarks):**
   - We explicitly note (citing West `hep-ph/9603316` and Nussinov–Lampert `hep-ph/9911532`, Sec. `sec:glue`) that Euclidean $F^2$-correlator glueball inequalities face vacuum-condensate subtraction subtleties, so the pure-YM ordering and mass ratios rest on continuum lattice QCD.
   - Restricted strictly to a portal-coupled **pure $SU(N_c)$ Yang–Mills** glueball sector obeying $M_{0^{++}} \ge 2m$ (Athenodorou–Teper `2007.06422`, Table `table_MK_J`; `2106.00364`, Tables `table_MKJ_N2-5`, `table_MK_J_SUN`):
     - Pure $SU(2)$ YM: $M_{2^{++}}/M_{0^{++}} = 5.349(20)/3.781(23) = 1.4147(101) \implies M_{2^{++}} \ge 2.829(20)\,m$ ($g_3^{(J=2)} \ge -0.913$);
     - Pure $SU(3)$ YM: $M_{2^{++}}/M_{0^{++}} = 4.894(22)/3.405(21) = 1.4373(110) \implies M_{2^{++}} \ge 2.875(22)\,m$ ($g_3^{(J=2)} \ge -0.888$);
     - Pure $SU(\infty)$ YM: $M_{2^{++}}/M_{0^{++}} = 4.599(14)/3.072(14) = 1.4971(82) \implies M_{2^{++}} \ge 2.994(16)\,m$ ($g_3^{(J=2)} \ge -0.827$).
   - We also note explicitly that if $\phi$ itself were the lightest $0^{++}$ glueball of pure YM ($M_{0^{++}} = m$), then $M_{2^{++}} \approx 1.41\text{–}1.50\,m < 2m$ would be a stable below-threshold spin-2 bound state (violating the no-bound-states hypothesis of the island).

---

## Explicit Summary of Narrowed / Restricted / Withdrawn Claims (Revision Round 2)

| Location | Previous Claim (Rev. 1) | Revised Status (Rev. 2) |
|---|---|---|
| Result 3, Theorem 3.1, Summary Table (`$AB$ UV Phase`) | General no-go against *all* renormalizable 4D Lagrangian QFTs realizing the $AB$ UV regime | **Narrowed / Restricted** strictly to theories in which the external scalar $\phi$ is **elementary**; composite scalar bound states of asymptotically free confining gauge theories explicitly marked **Open** for the $AB$ UV regime (exact elastic saturation remains ruled out unconditionally by Theorem 1) |
| Result 5, Theorem 5.2(i), Summary Table (`spin-2 threshold`) | Universal confining-sector bound $M_{2^{++}} \ge 2.994\,m$ and $g_3 \ge -0.827$ | **Withdrawn as a general bound**; replaced by exact general consequence $M_{2^{++}} > 2m$ and $g_3^{(J=2)} > -15/8 = -1.875$ (whenever $M_{0^{++}} < M_{2^{++}}$ and $M_{0^{++}} \ge 2m$). The numerical bound $M_{2^{++}} \ge 2.994(16)\,m$ ($g_3^{(J=2)} \ge -0.827$) is **restricted strictly to pure $SU(\infty)$ Yang–Mills** (with pure $SU(3)$: $2.875(22)\,m$, $g_3 \ge -0.888$; pure $SU(2)$: $2.829(20)\,m$, $g_3 \ge -0.913$) |
| Result 5, Theorem 5.2(i), Summary Table (`L=0 vs L=2`) | Central-potential $E_0(L=0) < E_0(L=2)$ applied generically to confining gauge sectors | **Restricted strictly to spinless constituents ($\Phi\bar\Phi$)**; explicitly withdrawn for $q\bar q$ mesons, where both $0^{++}$ (${}^3P_0$) and $2^{++}$ (${}^3P_2$) have $L = 1$ (contrasted with PDG 2024 $\chi_{c2}/\chi_{c0}, \chi_{b2}/\chi_{b0}$, and inverted $a_2(1320) < a_0(1450)$) |

---

## Stale Text Audit of Live GitHub Issue #11768 Body (Ready-to-Paste Replacements)

Inspecting the live GitHub issue body of `#11768` reveals that four sections still carry stale v0/Rev-1 text that should be updated when posting Revision 2:
1. **`### Which open part does this address?`** — still carries v0 text AND is truncated mid-sentence (`Whether a nonperturbative, strongly coupled microscopic 4D QFT (outside weak`).
2. **`### Earlier submissions this builds on`** — still carries v0 text referring to the withdrawn heavy-fermion $\mathcal{L}_{\rm TAF}$ and old quartic $\mathcal{L}_{BC}$, and citing `Correia et al. 2025`.
3. **`### Result`** — carries Rev-1 text and should be updated to the Rev-2 `## Result` section of `submission/PC-004185/SOLUTION.md`.
4. **`### Sources used`** — still carries v0 entries, including the stale author lists previously fixed in Rev-1 (`J. Penedones` erroneously listed on `2506.04313`; `A. Zhiboedov` omitted on `2601.22145`) and missing all Rev-1 and Rev-2 references (`0808.3151`, `hep-lat/0510074`, `2007.06422`, PDG 2024, Weingarten 1983, Witten 1979/1983, West 1996, Nussinov–Lampert 2002, Barbieri–Gatto–Kögerler 1976, Kwong et al. 1988).
5. **`PC-004185/README.md`** — synchronized directly with the Revision-2 `SOLUTION.md` (with `## Reproduce` footer), every line of `## Verification`'s stdout block verified verbatim against `verify.py`, and two uncited background entries (`hep-ph/9707223`, `arXiv:2210.01502`) pruned from `## Sources` so 100% of listed references are cited in the body.

### Ready-to-Paste Replacement for `### Which open part does this address?` (< 1,500 chars)

```markdown
Addresses both open questions in PC-004185 (Sec. IV, Outlook of [arXiv:2605.06613](https://arxiv.org/abs/2605.06613)):
1. **Boundary realizability with inelasticity:** Proves unconditionally (elementary or composite scalars) that no nontrivial 4D QFT saturates any finite-order fixed-$t$ dual bound or realizes elastic-saturating ($|S_\ell|=1$ on $s>64/3$) amplitudes on $AB, AC, BC, B, C$ (Thm. 1).
2. **4D Lagrangian realizability of (M1)–(M3):** Universal $\ell\ge 2$ virtual states (Thm. 2); elementary-scalar $AB$ UV no-go vs. IR $\mathcal{L}_{2\text{S}}/\mathcal{L}_{\rm TAF,2S}$ (Thm. 3); withdrawal of heavy-fermion glueballs for M2 plus conditional resonant-fermion TAF $\mathcal{L}_{\rm TAF}^{\rm (adj)}$ (Thm. 4); all-even-spin M3 in $\mathcal{L}_{BC}^{\rm (Yuk)}$ and scope-specific spin-2 threshold obstructions separating general $M_{2^{++}}>2m$, $L=1$ $q\bar q$ states, pure-YM benchmarks, and Yukawa+contact binding (Thm. 5).

**Explicitly remaining open:**
- Whether infinite-truncation $\partial\mathcal{I}_2$ coincides with $|S_\ell|=1$;
- Whether a **composite** scalar bound state of an asymptotically free gauge theory (outside Thm. 3.1) can realize a resonance-free logarithmic $AB$-like UV phase;
- Nonperturbative check of $\Gamma_2/M_2\sim 0.15$ and $\lambda_{\rm eff}(\Lambda)>0$ in $\mathcal{L}_{\rm TAF}^{\rm (adj)}$ ($M_\psi\sim\Lambda$);
- Strongly coupled realizations of cusp $B$ ($c_{0,0}=2.66$) or threshold $\chi_2$ ($M_2=2m$).
```

### Ready-to-Paste Replacement for `### Earlier submissions this builds on` (`2,250` chars, strictly `< 2,500`)

```markdown
None (no prior submissions exist for PC-4185; this is revision round 2 of issue #11768).
- **Versus arXiv:2605.06613 (Elias Miró, Guerrieri, Gümüş 2026) and arXiv:2506.04313 (Correia, Georgoudis, Guerrieri 2025):** Those works mapped the primal/dual island, identified the three boundary phases ($AB, AC, BC$), numerically observed the virtual-state reversal between $B$ ($m_{V,4}^2\simeq 0.125$) and $C$ ($m_{V,4}^2\simeq 4.5\times 10^{-3}$), and left open both survival under particle production and microscopic 4D Lagrangian realizations. We resolve virtual states unconditionally via Froissart–Gribov positivity and two-class large-$\ell$ Chew–Frautschi laws ($4a_0^4/(\ell+1/2)^6$ vs. $[W_0(8)]^2/(\ell+1/2)^2$); prove a closed-form dual inelasticity deficit inequality excluding elastic-saturating boundary amplitudes via the large-spin Aks strip; restrict the $AB$ UV no-go to elementary external scalars while constructing renormalizable 4D Lagrangians for (M1) near $A$ ($\mathcal{L}_{2\text{S}}, \mathcal{L}_{\rm TAF,2S}$) and (M3) across all even spins ($\mathcal{L}_{BC}^{\rm (Yuk)}, \mathcal{L}_{BC}^{\rm (tri)}$); withdraw heavy-fermion glueballs for (M2) while identifying conditional resonant-fermion TAF ($\mathcal{L}_{\rm TAF}^{\rm (adj)}, M_\psi\sim\Lambda$); and prove scope-specific spin-2 threshold obstructions (Theorem 5.2).
- **Versus arXiv:2301.13219 (Antunes, Costa, Pereira 2023) and arXiv:2601.22145 (Gümüş, Leflot, Tourkine, Zhiboedov 2026):** Ref. 2301.13219 showed numerically that prescribed inelasticity shrinks primal regions; Ref. 2601.22145 studied 2PRR resummations of $-\lambda\phi^4$ and low-spin Aks screening. Theorem 1 proves an explicit dual inelasticity deficit paired with the unscreenable large-spin Aks strip ($s>64/3$), while Theorem 3 constructs stable-vacuum UV-complete Lagrangians achieving $c_{0,0}>0$ and virtual states.
- **Versus Physics Commons neighboring issues (PC-4186 #6425, PC-1039 #4125):** PC-4186 (#6425) studied large-$N_c$ $N_f=1$ QCD $\eta'$ scattering on edge $BD$; PC-1039 (#4125) computed SDP dual bounds on $\lambda$ and Chebyshev Aks-screening norm bounds. Our five theorems address the distinct general Lagrangian-realization and three-phase classification posed in PC-4185.
```

### Ready-to-Paste Replacement for `### Sources used`
Replace directly with the full `## Sources` list from `submission/PC-004185/SOLUTION.md` (every arXiv author list and Crossref DOI directly verified).
