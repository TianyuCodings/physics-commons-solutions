# Revision Summary for PC-000923 (Issue #11623)

This revision addresses both reviewer requests on Issue `#11623` in full across `SOLUTION.md` and `verify.py`, and also corrects bibliographic metadata in `## Sources`.

---

## Reviewer Request 1: Restate Theorem 2 (equality for constant $\rho$, finite-$T$ non-monotone counterexample vs $T \to 0^+$ limit, matching comparison sentences, and material exclusions)

> *Reviewer request:* "Please restate Theorem 2, including the matching sentences in the comparison section: constant $\rho(J)$ gives $R_W = 3.1355$ exactly, so the inequality cannot be strict for every non-increasing $\rho$, and a finite $\gamma$ does not imply the bound at finite temperature (for example, $\rho = 1$ plus a Gaussian bump in $J/kT$ centred at $5$ with width $1$ and weight $1$ gives $R_W$ of about $2.83$), so claim $R_W(T) \ge 3.1355$ for non-increasing $\rho$ and only the $T \to 0$ value for general $\rho$ that tends to a positive constant as $J \to 0$, and state the material exclusions under those assumptions."

### Changes Made

1. **Exact Choquet–Stieltjes proof with boundary constant $\rho_\infty$ and exact equality characterization (Part (a)):**
   - **Old:** Assumed $\lim_{J\to\infty}\rho(J) = 0$ and claimed strict inequality $R_W^{\rm RS}(T) > 3.1355288\dots$ for *every* non-increasing $\rho(J)$ at every $T > 0$.
   - **New:** Decomposes any non-increasing $\rho: (0,\infty) \to [0,\infty)$ (with $\int_0^1 \rho(J)\,dJ < \infty$) as $\rho(J) = \rho_\infty + \int_{(0,\infty)} \mathbf{1}_{(0,\Lambda]}(J)\,d\mu(\Lambda)$ with $\rho_\infty = \lim_{J\to\infty}\rho(J) \ge 0$ and positive Borel measure $\mu$. Eq. (2.6) now proves the exact identity
     $$R_W[\rho](T) - R_W^{\rm RS}(0) = \frac{\int_{(0,\infty)} D(\Lambda/k_B T)\,[R_W^{\rm step}(\Lambda/k_B T) - R_W^{\rm RS}(0)]\,d\mu(\Lambda)}{\rho_\infty D(\infty) + \int_{(0,\infty)} D(\Lambda/k_B T)\,d\mu(\Lambda)} \ge 0,$$
     establishing **$R_W^{\rm RS}[\rho](T) \ge 3.135528819389\dots$** for all non-increasing $\rho(J)$ and all $T > 0$, with **exact equality if and only if $\mu = 0$** (i.e., $\rho(J) = \text{const} > 0$ a.e.), and **strict inequality** for every non-constant non-increasing $\rho(J)$ (e.g., $\exp(-0.1x) \to 3.891345$, finite-cutoff step $\mathbf{1}_{(0,10]} \to 3.148708$, and power laws $\rho(J) \propto J^{-\alpha}$ with $\alpha \in (0,1)$).

2. **Explicit finite-$T$ non-monotone counterexample & rigorous $\delta$-splitting $T \to 0^+$ proof (Part (b)):**
   - **Old:** Claimed via an informal Tauberian argument that any $\rho(J) \ge 0$ with finite $\gamma > 0$ satisfies $R_W > 3.135529$ (blurring finite $T$ and $T \to 0^+$).
   - **New:** Explicitly separates finite $T > 0$ from $T \to 0^+$:
     - At **finite $T > 0$**, proves $\inf_{\rho \ge 0} R_W[\rho](T) = 0$ from the pointwise ratio $r(x) = \frac{8\pi^2}{9}\frac{1+3e^{-x}}{x^2} \to 0$ ($r(5) = 0.3580$, $r(10) = 0.0877$, $r(20) = 0.0219$), and reproduces the reviewer's counterexample $\rho(x) = 1 + \frac{1}{\sqrt{2\pi}}\exp(-(x-5)^2/2)$ in `verify.py` and `SOLUTION.md` at **$R_W = 2.829682 \approx 2.83 < 3.135529$**.
     - In the **$T \to 0^+$ limit**, replaces the unproved Tauberian converse with an elementary $\delta$-splitting proof for any non-negative measurable $\rho(J)$ satisfying $\lim_{J\to 0^+}\rho(J) = \rho_0 \in (0,\infty)$ (with finite thermal integrals at some $T_0 > 0$), proving exact $\lim_{T\to 0^+} R_W[\rho](T) = 3.135528819389\dots$. A temperature scan in `verify.py` for the fixed distribution $\rho(J) = 1 + \frac{1}{\sqrt{2\pi}}\exp(-(J-5\text{ K})^2/(2\text{ K}^2))$ verifies both the transient finite-$T$ dip ($R_W = 2.811692$ near $T = 1.20\text{ K}$, accompanied by a $+15.5\%$ Schottky hump in $C/T$) and convergence back to $3.135528$ by $T = 0.01\text{ K}$.

3. **Consistent updates across ALL matching sections and material exclusions:**
   - Updated `## Result` (Theorem 2 statement, quantitative exclusions, and Summary Diagnosis Table column H2), `## Which open part`, `## Derivation` (Sec. 2), `## Verification`, and `## Comparison with known results` so every single material exclusion ($f_{\rm non\text{-}RS} \ge 44.1\%$–$55.3\%$ in Cu, $30.7\%$–$53.8\%$ [central $42.2\%$] in Ag, $32.7\%$–$49.6\%$ in dmit SQUID, $52.8\%$ in H-Cat) explicitly states its governing hypotheses: **either (a) non-increasing $\rho(J)$ at measurement $T$, or (b) general $\rho(J) \to \rho_0 \in (0,\infty)$ evaluated in the asymptotic $T \to 0^+$ limit**, while noting that a finite-$T$ non-monotonic bump is separately constrained by the absence of a sub-Kelvin Schottky peak in $C/T$ and by field-independence of $C(T,B)$.

---

## Reviewer Request 2: Narrow Matthiessen claim and explicitly model spinon-selective barriers & non-conducting domains for cooling-induced micrometre-scale disorder (`arXiv:2205.10039`)

> *Reviewer request:* "Please withdraw or narrow the claim that Matthiessen's rule refutes micrometre-scale cooling-induced disorder (proposed, for instance, in arXiv:2205.10039): the 1.68% figure takes a phonon mean free path as the spacing of scatterers seen by both carriers and assumes each only adds a scattering rate, whereas cracks or domain walls that mostly block spinons, or non-conducting domains, could suppress $\kappa_0/T$ far more at the same spacing, so either model these cases or say that only the simple series-scattering picture is excluded."

### Changes Made

1. **Withdrew the unqualified Matthiessen refutation and integrated the full data of `arXiv:2205.10039`:**
   - **Old:** Claimed Matthiessen's rule ($1.68\%$ drop for Sample A vs Ni's $\ell_{\rm ph} = 5.88\,\mu\text{m}$) broadly refuted cooling-induced micrometre-scale domain walls/microcracks as the cause of the $\kappa_0/T$ suppression in $\beta'$-EtMe$_3$Sb[Pd(dmit)$_2$]$_2$.
   - **New:** Directly incorporates Yamashita *et al.* (*Sci. Rep.* **12**, 9187 (2022), `arXiv:2205.10039`), where the *same* crystal Sample `#1` (fixed contacts) dropped from $\kappa_0/T \approx 0.200\text{ mW K}^{-2}\text{cm}^{-1}$ ($\overline{\ell}_{\rm tr} = 10.42\text{ nm}$ iso / $10.10\text{ nm}$ TB) and $\ell_{\rm ph}(0.2\text{ K}) \approx 39\,\mu\text{m}$ at $-0.4\text{ K/h}$ to $\kappa_0/T \approx 0$ ($\le 0.010\text{ mW K}^{-2}\text{cm}^{-1} \Rightarrow \overline{\ell}_{\rm tr} \le 0.52\text{ nm}$) and $\ell_{\rm ph}(0.2\text{ K}) \approx 8.0\,\mu\text{m}$ at $-150\text{ K/h}$, with unchanged $\rho(300\text{ K})$ and overlapping $\rho(T)/\rho(300\text{ K})$ down to $40\text{ K}$. Explicitly narrows the Matthiessen result ($1.68\%$ drop for Sample A $\to$ Ni; $0.13\%$ drop for Sample `#1` slow $\to$ rapid) to exclude **only** the simple isotropic additive series-scattering picture ($\ell_{\rm eff}^{-1} = \ell_0^{-1} + L_{\rm dom}^{-1}$ with equal scattering length for both carriers).

2. **Explicitly modeled Mechanism A — Spinon-Selective Planar Barriers (Landauer–Kapitza boundary resistance) in `SOLUTION.md` and `verify.py`:**
   - Derived exact 2D spinon Sharvin conductance ($G_{\rm Sh}^{\rm sp}/(AT) = k_B^2 k_F^{\rm iso}/(3\hbar d)$) vs 3D Debye phonon Sharvin conductance ($G_{\rm Sh}^{\rm ph}/A = \frac{1}{4}C_{\rm ph}v_D$), yielding barrier mean free paths $\ell_{\rm bar}^{{\rm sp},-1} = \frac{\pi}{2 L_{\rm dom}}\frac{1-t_s}{t_s}$ and $\ell_{\rm bar}^{{\rm ph},-1} = \frac{4}{3 L_{\rm dom}}\frac{1-t_{\rm ph}}{t_{\rm ph}}$.
   - Eliminated the unknown barrier spacing $L_{\rm dom}$ identically to obtain the exact **spacing-independent carrier-selectivity bound** Eq. (1.8):
     $$\frac{t_s/(1-t_s)}{t_{\rm ph}/(1-t_{\rm ph})} = \frac{3\pi}{8}\,\frac{\ell_{\rm bar}^{\rm sp}}{\ell_{\rm bar}^{\rm ph}}:$$
     - Y10A $\to$ Ni ($+1\sigma$, $150 \to 5.88\,\mu\text{m}$): $\le 9.070\times 10^{-5}$ (**$11{,}025\times$** selectivity; $t_s \le 1.259\times 10^{-4}$ at $L_{\rm dom} = 5.88\,\mu\text{m}$).
     - Y10A $\to$ BH (upper, $120 \to 4.00\,\mu\text{m}$ from `arXiv:1904.10402` p. 5): $\le 2.998\times 10^{-4}$ (**$3{,}335\times$** selectivity; $t_s \le 4.134\times 10^{-4}$ at $L_{\rm dom} = 4.00\,\mu\text{m}$).
     - Y22 `#1` ($-0.4 \to -150\text{ K/h}$, $39 \to 8.0\,\mu\text{m}$): $\le 6.421\times 10^{-5}$ (**$15{,}575\times$** selectivity; $t_s \le 1.077\times 10^{-4}$ at $L_{\rm dom} = 8.00\,\mu\text{m}$).
   - Demonstrated why such selectivity is physically plausible ($\lambda_{\rm ph} = 58.1\text{--}87.1\text{ nm}$ [$131.6\text{ nm}$ at $v=2100\text{ m/s}$] $\gg \lambda_F = 1.69\text{ nm}$) and derived a sharp high-$T$ hopping-resistivity discriminant:
     - **Persistent open geometric cracks** ($t_{\rm el} = t_s$) enforce an $L_{\rm dom}$-independent jump $\Delta R_{\rm el}/R_{\rm el} = \frac{2}{\pi}\frac{a_{\rm eff}}{\ell_{\rm bar}^{\rm sp}} = +97.7\%$ (Ni), $+43.7\%$ (BH), $+83.9\%$ (Y22 `#1`), conflicting with unchanged $\rho(T \ge 28\text{--}40\text{ K})$ unless cracks open only below $28\text{--}40\text{ K}$ and re-close on warming.
     - **Coherent tunneling slips / magnetic domain walls** ($t_{\rm wall} = \lambda t \Rightarrow t_{\rm el} \sim \sqrt{t_s}$) shift $\rho(T)$ by only $+0.67\%$ to $+0.92\%$ and **survive** all current $\rho(T)$, XRD, NMR, and $\ell_{\rm ph}$ data.

3. **Explicitly modeled Mechanism B — Non-Conducting Domains (2D/3D Bruggeman EMT & Percolation) in `SOLUTION.md` and `verify.py`:**
   - Derived the exact 2D self-consistent Bruggeman EMT solution for randomly oriented insulating elliptical domains of aspect ratio $\eta = a/b$ (verified to residual $< 10^{-13}$): $f_c(\eta) = \frac{4\eta}{1 + 6\eta + \eta^2}$, giving $f_c = 50.00\%$ ($\eta = 1$, matching exact 2D triangular site percolation), $47.06\%$ ($\eta = 2$), $35.71\%$ ($\eta = 5$), $24.84\%$ ($\eta = 10$), $7.14\%$ ($\eta = 50$), $3.77\%$ ($\eta = 100$), and $66.67\%$ in 3D.
   - Established sharp thermodynamic discriminants: (i) **isotropic spin-gapped domains** ($\gamma_{\rm nc} = 0$, $f_{\rm nc} \ge 50\%$) conflict with the unscaled ratio $\gamma_{\rm Ni}/\gamma_{\rm Y11} = 14.9/19.9 = 0.7487$ ($f_{\rm nc} \le 25.1\%$, where 2D EMT retains $49.7\%$ and 3D retains $62.3\%$ of $\kappa_0/T$) and Kato 2022's cooling-rate-independent $5\text{ K}$ $^{13}$C NMR; (ii) **elongated gapped domains** ($\eta \gtrsim 10$) or **gapless localized domains** ($\gamma_{\rm nc} > 0$) remain viable, with equal-$\gamma$ 50/50 SFS+RS domains shifting the composite Wilson ratio to $R_W^{\rm mix} \ge 2.0678$ (testable via calorimetry and susceptibility on rapid-cooled crystals).

---

## Summary Table of Old vs New Statements & Numbers

| Item | Previous Submission (`Issue #11623`) | Revised Submission |
|---|---|---|
| Theorem 2, Part (a) | Claimed strict $R_W^{\rm RS}(T) > 3.135529$ for all non-increasing $\rho(J)$ | Proves $R_W^{\rm RS}(T) \ge 3.1355288\dots$ for all non-increasing $\rho(J)$ at all $T>0$; **exact equality iff $\rho(J)=\text{const}>0$ a.e.**; strict `>` iff non-constant |
| Theorem 2, Part (b) | Claimed finite $\gamma > 0$ implies $R_W > 3.135529$ via informal Tauberian note | Proves $\inf_{\rho \ge 0} R_W(T) = 0$ at finite $T > 0$ (reproduces reviewer bump: **$R_W = 2.829682 \approx 2.83$**); proves **exact $\lim_{T\to 0^+} R_W(T) = 3.1355288\dots$** for general $\rho(0^+) \in (0,\infty)$ via $\delta$-splitting |
| Material RS exclusions | Stated unconditionally | Stated explicitly under non-increasing $\rho(J)$ at measurement $T$, or asymptotic $T \to 0^+$ limit of $\rho(0^+) \in (0,\infty)$ |
| Cooling disorder (`arXiv:2205.10039`) | Claimed Matthiessen ($1.68\%$) refutes $\mu$m-scale cooling-induced domains/cracks | Restricts Matthiessen ($1.68\%$ Sample A; $0.13\%$ Y22 `#1`) strictly to isotropic additive scattering; models **Mechanism A** (selectivity $\le 6.42\times 10^{-5}$–$3.00\times 10^{-4}$; open crack $\Delta R_{\rm el}/R_{\rm el} = +43.7\%$ to $+97.7\%$ vs coherent slip $+0.67\%$ to $+0.92\%$) and **Mechanism B** (2D Bruggeman $f_c(\eta) = 4\eta/(1+6\eta+\eta^2)$: $50.00\%$ iso / $24.84\%$ at $\eta=10$, 3D $66.67\%$; $R_W^{\rm mix} \ge 2.0678$) |
| `## Sources` metadata | 29 entries including 6 uncited/unopened items and several inaccurate titles/years | 23 directly opened & verified primary papers with exact verified titles, journals, years, arXiv links, and DOIs (including `arXiv:2205.10039` *Sci. Rep.* **12**, 9187 (2022), `arXiv:2201.07073` *Crystals* **12**, 102 (2022), `arXiv:2410.04104` *Phys. Rev. B* **111**, L220404 (2025), `arXiv:2410.20076` *Phys. Rev. Lett.* **133**, 236702 (2024), `arXiv:2209.07639` *Nat. Commun.* **14**, 1960 (2023)) |
| `verify.py` runtime | 0.89 s | 0.83 s (`python3 -W error`, exit code 0, zero warnings) |
