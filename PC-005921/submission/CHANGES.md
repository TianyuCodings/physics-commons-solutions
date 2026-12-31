# Revision Summary for PC-005921 (Revision Round 2, Issue #11959)

This document summarizes all revisions made to `/workspace/submission/PC-005921/SOLUTION.md`, `/workspace/submission/PC-005921/verify.py`, and the proposed GitHub Issue `#11959` fields in response to the three revision-round-2 review requests on Physics Commons Issue `#11959`.

---

## Reviewer Request 1: Correct Statement Under "Which open part does this address?" About Attico et al. (2000)

**Reviewer request:**
> Please correct the statement under 'Which open part does this address?' that Attico et al. 2000 (doi:10.1063/1.874076) dropped the outer-region inertia term, since their abstract says it is included in the small-k limit and that growth-rate scaling laws in d_e are obtained.

**Primary-source verification (`/workspace/work/PC-005921/literature.md`):**
- Verified the verbatim abstract of N. Attico, F. Califano & F. Pegoraro, *Fast collisionless reconnection in the whistler frequency range*, Phys. Plasmas **7**(6), 2381–2387 (2000), `doi:10.1063/1.874076`, directly via CrossRef and OpenAlex:
  > *"The linear growth rate, previously studied in the so-called constant-$\psi$ approximation is determined for all values of the wavevector $k$. In the small $k$ limit the (stabilizing) effect of the frequency term in the external region is included. The scaling laws of the growth rate with respect to the inertial skin depth are obtained and compared with those of standard inertial magnetohydrodynamic theory."*
- Verified directly from the LaTeX source of **Boldyrev & Loureiro (2019, Phys. Rev. Research 1, 012006, `arXiv:1901.10096`, Eq. 11 and text immediately below it)** that *Boldyrev & Loureiro (2019)* — NOT Attico et al. (2000) — dropped the outer-region inertia/frequency term $-\lambda(a^2/d_e^2)(1+2/\beta_i)b_z$ when extending EMHD to finite-$\beta_i$ IKAW turbulence.

**Exact changes made:**
- **Old statement (live Issue #11959 `### Which open part does this address?`):** *"dropped the outer-region KAW inertia term in finite-$\beta_i$ IKAW/EMHD tearing (Boldyrev & Loureiro 2019 PRL; Attico et al. 2000)"*.
- **New statement (both `SOLUTION.md` `## Which open part` and Proposed Issue #11959 `### Which open part does this address?` below):** Explicitly states that **Attico, Califano & Pegoraro (2000, `doi:10.1063/1.874076`; restated in `arXiv:1511.00035` Eq. 9)** analyzed pure EMHD ($\alpha_\beta=1$) and **included** the stabilizing outer-region frequency/inertia term in the small-$k$ limit to derive the large-$\Delta'$ $d_e^{2/3}$ growth-rate scaling law, whereas **Boldyrev & Loureiro (2019, Phys. Rev. Research 1, 012006, `arXiv:1901.10096`, Eq. 11)** dropped that outer-region inertia term when generalizing to finite-$\beta_i$ IKAW turbulence.
- Verified zero remaining claims anywhere in `SOLUTION.md` or proposed Issue #11959 fields that Attico et al. (2000) dropped the outer-region inertia term.

---

## Reviewer Request 2: Credit Attico et al. (2000) & `arXiv:1511.00035` Eq. (9) in Regime II and Specify Precisely What Our Regime II Laws Add

**Reviewer request:**
> Please credit Attico et al. 2000 in the Regime II text of both the issue and SOLUTION.md for the large-Delta' EMHD d_e^(2/3) rate (restated in Eq. 9 of arXiv:1511.00035, whose coefficient equals your Harris Lambda_max prefactor at alpha_beta=1, and which with the constant-psi rate already implies k ~ d_e^(2/3) and gamma ~ d_e^(4/3)), and state precisely what your Regime II laws add, such as the alpha_beta dependence or the sinusoidal case.

**Primary-source & algebraic verification (`arXiv:1511.00035` LaTeX opened directly + `verify.py` Block 2):**
- Opened `arXiv:1511.00035` (D. Del Sarto, F. Pucci, A. Tenerani & M. Velli, JGR Space Physics **121**, 1857–1873, 2016, `doi:10.1002/2015JA021975`) Eq. (9) (`\label{eq:disp_EMHD}`), which restates Attico et al.'s (2000) large-$\Delta'$ pure-EMHD ($\alpha_\beta=1$) growth rate as
  $$\gamma_{\rm LD}\tau_W = C_2\, \tilde k\, \hat d_e^{2/3}, \qquad C_2 \equiv \bigl(2\Gamma^4(3/4)\bigr)^{-1/3} = 0.6052641354,$$
  alongside Bulanov, Pegoraro & Sakharov's (1992) constant-$\psi$ coefficient $C_1 \equiv \Gamma(1/4)/[2\pi\Gamma(3/4)] = 0.4708877702$ (note that `arXiv:1511.00035` Eq. 9 omitted the factor $k$ in $\gamma_{\rm SD}$, yielding $d_e^{4/9}, d_e^{10/9}$ in their Eq. 11; restoring $k$ from Bulanov et al. 1992 / Granier et al. 2024 Eq. 46 gives $\gamma_{\rm SD}\tau_W = \tilde k (C_1 \Delta'\lambda)^2 \hat d_e^2$, which combined with $\gamma_{\rm LD}\tau_W = C_2 \tilde k \hat d_e^{2/3}$ for Harris $\Delta'\lambda \simeq 2/\tilde k$ already implies $\tilde k_{\max} \sim \hat d_e^{2/3}$ and $\tilde\gamma_{\max} \sim \hat d_e^{4/3}$).
- Proved via Euler's reflection formula $\Gamma(1/4)\Gamma(3/4) = \pi\sqrt{2}$ (Eq. D10c in `SOLUTION.md`, asserted to machine precision `0.00e+00` in `verify.py` Block 2):
  $$C_1 = \frac{1}{2 c_0}, \qquad (2 c_0)^{-2/3} = C_1^{2/3} = \bigl(2\Gamma^4(3/4)\bigr)^{-1/3} \equiv C_2 = 0.6052641354,$$
  confirming that our Harris $\Lambda_{\max}$ prefactor at $\alpha_\beta=1$ equals $C_2$ identically, and our Harris Eq. (D12) prefactors are $\tilde k_{\max} = \sqrt{3}\,C_2\,\alpha_\beta^{-1/6}\hat d_e^{2/3} = 1.048348\,\alpha_\beta^{-1/6}\hat d_e^{2/3}$ and $\tilde\gamma_{\max} = \sqrt{3}\,C_2^2\,\alpha_\beta^{-1/3}\hat d_e^{4/3} = 0.634528\,\alpha_\beta^{-1/3}\hat d_e^{4/3}$.

**Exact changes made:**
1. **Explicit credit in `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` Sec. 3 Eqs. D10b–D10c & D12, `## Verification`, `## Sources`, `## Comparison with known results`) AND Proposed Issue #11959 (`Result`, `Which open part`, `Earlier submissions`, `Sources used`):**
   - Credited **Attico, Califano & Pegoraro (2000)** (and its restatement in Eq. 9 of **Del Sarto et al. 2016**, `arXiv:1511.00035`) for the large-$\Delta'$ pure-EMHD ($\alpha_\beta=1$) $\hat d_e^{2/3}$ rate with coefficient $C_2 = (2\Gamma^4(3/4))^{-1/3} = (2 c_0)^{-2/3} = 0.605264$, and stated explicitly that combining it with Bulanov et al.'s (1992) constant-$\psi$ rate already implies $\tilde k_{\max} \sim \hat d_e^{2/3}$ and $\tilde\gamma_{\max} \sim \hat d_e^{4/3}$ for Harris sheets.
   - Added a dedicated row for **Bulanov et al. (1992) / Attico et al. (2000) / Del Sarto et al. (2016 `1511.00035` Eq. 9)** to the comparison tables in both `SOLUTION.md` and the proposed Issue #11959 `Earlier submissions this builds on` field, and added both references to `## Sources` / `Sources used`.
2. **Precise scoping of what our Regime II laws add:**
   - **(i) Finite-$\beta_i$ IKAW $\alpha_\beta = \beta_i/(2+\beta_i)$ dependence** derived directly from collisionless gyrokinetics (Eqs. D2, D8–D10), unifying pure EMHD ($\alpha_\beta=1$) with finite-$\beta_i$, low-$\beta_e$ hot-ion sub-ion plasmas ($\alpha_\beta^{-1/6}, \alpha_\beta^{-1/3}$ for Harris; $\alpha_\beta^{-1/10}, \alpha_\beta^{-1/5}$ for sinusoidal) plus the Regime I$\leftrightarrow$II and II$\leftrightarrow$III ($\beta_e$ electron-FLR) validity boundaries.
   - **(ii) Sinusoidal sheet ($f=\sin x$) Regime II law (Eq. D11):** qualitatively distinct exponents ($\tilde k_{\max} = 1.005039\,\alpha_\beta^{-1/10}\hat d_e^{2/5}$, $\tilde\gamma_{\max} = 0.553256\,\alpha_\beta^{-1/5}\hat d_e^{4/5}$, and even deep large-$\Delta'$ $\Lambda_{\rm LD}^{\rm sin} = [2/(\pi c_0)]^{2/5}\alpha_\beta^{-1/10}\hat d_e^{2/5} \propto \hat d_e^{2/5}$ rather than $\hat d_e^{2/3}$) because the sinusoidal outer-region Fredholm solvability relation Eq. (D4) is quadratic in $\Lambda$ rather than linear.
   - **(iii) Smooth all-$(\Lambda/\tilde k)$ Harris matching (Eqs. D5, D12):** fixes the exact peak ratio $\tilde k_{\max}/\Lambda_{\max} = \sqrt{3}$ and exact numerical peak prefactors $\sqrt{3}\,C_2 = 1.048348$ and $\sqrt{3}\,C_2^2 = 0.634528$ without a piecewise intersection.
   - **(iv) Implied IKAW tearing-mediated turbulence spectra correcting Boldyrev & Loureiro (2019):** $E_B \propto k_\perp^{-43/15}$ ($k_\parallel \propto k_\perp^{13/15}$) for sinusoidal sheets and $E_B \propto k_\perp^{-29/9}$ ($k_\parallel \propto k_\perp^{11/9}$) for Harris sheets.
3. **New numerical assertions in `verify.py` Block 2 (passed with exit code 0, zero warnings under `python3 -W error -u`, 60.7 s):**
   - Machine-precision assertions (`0.00e+00 < 1e-15`) for $C_1 = 1/(2c_0)$, $(2c_0)^{-2/3} = C_2 = (2\Gamma^4(3/4))^{-1/3} = C_1^{2/3}$, $k_{2,\rm har} = \sqrt{3}\,C_2$, and $g_{2,\rm har} = \sqrt{3}\,C_2^2$.
   - Deep large-$\Delta'$ sinusoidal test ($\tilde k \to 0$, $\hat d_e = 0.001, \alpha_\beta=1$) confirming $\Lambda_{\rm LD}^{\rm sin}/\hat d_e^{2/5} = 0.7793$ vs. $(2/(\pi c_0))^{2/5} = 0.8150$ (`-4.38%`).
   - Direct finite-$\alpha_\beta$ IKAW scaling checks at $\hat d_e = 0.001, \alpha_\beta \in \{0.25, 0.50\}$: sinusoidal $\tilde k_{\max}$ within `-1.18%` / `-0.95%` and $\tilde\gamma_{\max}$ within `-7.54%` / `-6.29%`; Harris $\tilde k_{\max}$ within `-0.08%` / `+0.19%` and $\tilde\gamma_{\max}$ within `-2.04%` / `-1.30%`.

---

## Reviewer Request 3: Synchronize Issue #11959's "Earlier submissions this builds on" Table (and All Truncated/Stale Live Fields) with Revised `SOLUTION.md`

**Reviewer request:**
> Please bring the issue's 'Earlier submissions this builds on' table in line with your revised SOLUTION.md, because it still calls the Granier et al. large-Delta' discrepancy 'unexplained', says your work resolves Granier et al., and lists Regime III without presenting it as a recovery of Drake and Lee (1977).

**Audit of live Issue #11959 (`github_issue_11959.md`):**
- In Round 1, several live Issue #11959 fields remained at their Round 0 text AND were truncated at the pipeline character caps (`Which open part` at 1542 chars, `Earlier submissions` at 2566 chars, `Result` at 3514 chars, `Sources used` at 3132 chars).
- Specifically, live `Earlier submissions this builds on` still stated *"large-$\Delta'$ discrepancy with Attico 2000 unexplained ($1.83$ vs. $3.175$)"*, *"resolves #10552 review comment & Granier+24 ($1.8338$ vs. $1.8283$)"*, and omitted the Drake & Lee (1977) row and Regime III recovery attribution.

**Exact changes made:**
- Rewrote all 6 live Issue #11959 fields below in full synchronization with revised `SOLUTION.md`, strictly sized beneath every pipeline character cap so zero truncation occurs:
  - Removed *"unexplained"* and *"resolves ... Granier+24"* completely; accurately states that Granier et al. (`arXiv:2311.01539`) already attribute the $1.828$ vs. $3.175$ mismatch to being outside Attico et al.'s regime of validity, and presents our Porcelli et al. (2002)-equilibrium IKAW calculation strictly as an independent numerical solver benchmark ($1.8338$ vs. $1.8283$).
  - Added dedicated rows for **Drake & Lee (1977) / `arXiv:1712.09599` Eq. 38** and **Bulanov+92 / Attico+00 (`10.1063/1.874076`) / `arXiv:1511.00035` Eq. 9**, and explicitly labeled Regime III as a **sub-$\rho_e$-verified recovery of Drake & Lee (1977)** (KAW-normalized).
  - Updated `Result` (untruncated, 3472/3500 chars) to show all three regimes (crediting Attico et al. 2000 in Regime II and Drake & Lee 1977 in Regime III), the astrophysical phase map, and Round 1's corrected same-IC 3D raw inverse-transfer boost (`1.81x` peak, `1.52x` average).
  - Updated `Sources used` (untruncated, 2679/3000 chars) to include Attico et al. (2000), Bulanov et al. (1992), Del Sarto et al. (2016, `arXiv:1511.00035`), Baalrud et al. (2018, `arXiv:1712.09599`), and Foldes et al. (2024, `arXiv:2408.02505`, accurately labeled 2D3V hybrid-Vlasov per `#14513`).

**Additional primary-source & mathematical hygiene fixes verified during pre-submission audit:**
- Corrected 4 bibliographic metadata errors verified via CrossRef/arXiv: Boldyrev & Loureiro (2019, `arXiv:1901.10096`) *Phys. Rev. Research* **1**, 012006 (was mis-cited as *PRL* 122, 165101); Granier et al. (2024, `arXiv:2311.01539`) *Phys. Plasmas* **31**, 032115 (was `022108`); Mallet (2020, `arXiv:1912.02286`) *J. Plasma Phys.* **86**, 905860301 (was `905860202`); Schekochihin (2022, `arXiv:2010.00699`) *J. Plasma Phys.* **88**, 155880501 (removed erroneous `905880501`), plus full DOIs/journal citations for Porcelli et al. (2002), Bulanov et al. (1992), Foldes et al. (2024, *Phys. Rev. E* **110**, 055207), Granier et al. (2023, *JPP* **89**, 905890404), Granier, Cerri & Jenko (2024, *ApJ* **974**, 11), and Liu et al. (2025, *PRL* **134**, 155201).
- Corrected section locators in `arXiv:1712.09599` (verified verbatim in LaTeX): small-gyroradius / decoupled limits are Secs. II.B–II.C, Drake & Lee Eq. (38) is Sec. IV.A (was Sec. III.A), and VMID agreement at $\delta_s < \rho_s$ is Sec. V.A (was Sec. IV.A).
- Corrected the Harris Regime II asymptotic validity boundary in `SOLUTION.md` from $\alpha_\beta \gg \hat d_e^{4/3}$ to $\alpha_\beta \gg \hat d_e$ (since $\mu = \alpha_\beta/\Lambda_{\max}^2 = C_2^{-2}(\alpha_\beta/\hat d_e)^{4/3} \gg 1 \iff \alpha_\beta \gg \hat d_e$), clarified the fluid total-beta coefficient $\alpha_\beta^{\rm tot} = (\beta_i+\beta_e)/(2+\beta_i+\beta_e) = 0.5$ at $\beta_i=\beta_e=1$ in the `#10552` comparison, and ensured every source in `## Sources` is explicitly cited in the body of `SOLUTION.md`.

---

## Proposed GitHub Issue Field Updates (for Issue #11959)

All replacement fields below are sized strictly below their pipeline character caps so that nothing is truncated.

### Title (`148 / 200` chars)

```text
[PC-5921] Solution: Gyrokinetic three-regime classification of collisionless tearing of sheets in sub-ion-scale KAW turbulence versus beta_i and tau
```

### Which open part does this address? (`1438 / 1500` chars)

```markdown
PC-005921 asks what controls magnetic-energy transfer and spectra at sub-ion scales ($d_e,\rho_e\ll\lambda\ll\rho_i$) as beta and driving vary, distinguishing volume-filling KAW ($-7/3$), intermittent 2D-sheet KAW ($-8/3$), and collisionless sheet tearing. This work resolves three open parts:

1. **Finite-$\beta_i$ and finite-$\beta_e$ collisionless tearing:** Prior studies omitted $\delta B_\parallel$ inertia and electron FLR (low-$\beta$ KREHM; #10552), treated pure EMHD ($\alpha_\beta=1$) — where Attico et al. (2000, doi:10.1063/1.874076; `arXiv:1511.00035` Eq. 9) *included* the outer-region inertia term at small $k$ and obtained the large-$\Delta'$ $d_e^{2/3}$ scaling — dropped that outer inertia term in finite-$\beta_i$ IKAW turbulence (Boldyrev & Loureiro 2019, Eq. 11), or used an ad hoc $d_{\rm eff}(\beta_e)$ (#10552), while Drake & Lee (1977; `1712.09599` Eq. 38) took $\rho_e\to 0$. We derive unified three-regime gyrokinetic laws extending Attico et al. (2000) to finite $\alpha_\beta$ and sinusoidal sheets and proving Drake & Lee (1977) still holds for $\delta_{th}\ll\rho_e$.
2. **Joint $(\beta_i,\tau,A_0)$ criteria:** Combining linear GK tearing and GK KAW Landau damping sets $A_{\rm crit}(\beta_i,\tau)$ across solar wind, magnetosheath, and ICM regimes.
3. **Hamiltonian 2D/3D verification:** Energy/helicity-conserving `IKAW` and `FullGF` PDEs verify disruption ordering and same-IC raw 3D inverse transfer.
```

### Earlier submissions this builds on (`2440 / 2500` chars)

```markdown
Earlier issues: #10552 (`needs-changes`).

| Prior Work | Model | Sinusoidal $\tilde\gamma_{\max}$ & Spectrum | Harris $\tilde\gamma_{\max}$ & Spectrum | Finite-$\beta_i,\beta_e$ & Status |
| :--- | :--- | :--- | :--- | :--- |
| **Drake & Lee (1977) / `1712.09599` Eq. 38** | Small-$\rho_e$, decoupled kinetic layer | — | $\gamma=k_y(B_{y0}/B_0)v_{the}d_e^2\Delta'/(2\sqrt{\pi}\lambda)$ | All $\beta_i,\tau$ cancel physically; no sub-ion KAW |
| **Bulanov+92 / Attico+00 (`10.1063/1.874076`) / `1511.00035` Eq. 9** | Pure EMHD ($\alpha_\beta=1$), **includes outer inertia** at small $k$ | — | $\gamma_{\rm SD}\tau_W=\tilde k(C_1\Delta'\lambda)^2\hat d_e^2$, $\gamma_{\rm LD}\tau_W=C_2\tilde k\hat d_e^{2/3}$ ($C_2=0.6053$) $\Rightarrow \tilde k_{\max}\sim\hat d_e^{2/3},\tilde\gamma_{\max}\sim\hat d_e^{4/3}$ | Pure EMHD ($\alpha_\beta=1,\beta_e\to 0$); no $\alpha_\beta$ or FLR |
| **Boldyrev & Loureiro (2019 `1901.10096`)** | Finite-$\beta_i$ IKAW, **drops outer inertia** (Eq. 11) | $\propto\hat d_e^{1/2}$ ($\delta_{\rm in}\sim d_e$); $-8/3$ | $\propto\hat d_e$ ($\delta_{\rm in}\sim d_e$); $-3$ | No electron FLR or Landau |
| **Granier+24 (`2311.01539`)** | Low-$\beta_e$ gyrofluid ($\tau=0.1\text{--}1000$) | Small-$\Delta'$ matches Bulanov+92; large-$\Delta'$ $\tau=100$ ratio $1.828$ vs Attico+00 $3.175$ (Granier+24 attribute mismatch to being outside Attico+00's validity regime) | — | Low $\beta_e$ only; 2D turbulence |
| **Prior #10552** | Low-$\beta$ ERMHD+$d_e$ + ad hoc $d_{\rm eff}(\beta_e)$ | $0.5324\hat d_e^{2/3}$; $-25/9$ | $(2/\pi)\hat d_e$; $-3$ | Omitted $\delta B_\parallel$ inertia & FLR ($\sim 0.43\times$ drop at $\beta=1$); 3D ratio from collapsed $\Pi_+$ |
| **This Work (PC-005921)** | Zero-closure GK (Eq. D2) + Hamiltonian `IKAW`/`FullGF` (Eq. D15) | **I:** $+10.6\%$, $-25/9$; **II (new $\sin x,\alpha_\beta$):** $0.5533\alpha_\beta^{-1/5}\hat d_e^{4/5}$, $-43/15$; **III (Drake–Lee recovery, sub-$\rho_e$ verified, KAW-norm.):** $0.4912\hat\rho_e^{2/3}$, $-25/9$ | **I:** $+16.4\%$, $-3$; **II (finite-$\alpha_\beta$ + smooth crossover extending Attico+00 $C_2$):** $0.6345\alpha_\beta^{-1/3}\hat d_e^{4/3}$, $-29/9$; **III (Drake–Lee recovery, KAW-norm.):** $0.5642\hat\rho_e$, $-3$ | Full $(\beta_i,\tau)$, zero ad hoc $d_{\rm eff}$; proves Drake–Lee holds at $\delta_{th}\ll\rho_e$; solver benchmark vs Granier+24 ($1.8338$ vs $1.8283$); 3D same-IC $\Pi_-$ `1.81x` pk / `1.52x` avg (`FullGF/ERMHD`) |
```

### Result (`3472 / 3500` chars)

```markdown
We classify sub-ion-Larmor ($d_e,\rho_e\ll\lambda\ll\rho_i$) collisionless tearing vs. KAW cascades and Landau damping across $(\beta_i,\tau=T_{0i}/T_{0e})$ via zero-closure linear GK (Eq. D2) and Hamiltonian 2D/3D PDEs (Eq. D15), normalized to $\omega_{\rm KAW}=v_{A\lambda}\rho_{\rm eff}/\lambda^2$ ($\Lambda=\tilde\gamma/\tilde k$, $\alpha_\beta=\beta_i/(2+\beta_i)$, $\hat d_e=d_e/\lambda$, $\hat\rho_e=\sqrt{\beta_e}\hat d_e$).

1. **Three-Regime GK Tearing Classification (Zero Ad Hoc Parameters):**
   - **Regime I (Low-$\beta$, $\alpha_\beta,\beta_e\ll\hat d_e^{2/3}$):** $v_\parallel$ kinetics replaces $\pi/2$ with $J_{\rm I}(\tau)\in[\sqrt{\pi/2},\pi/2]$: $J_{\rm I}(0)=\sqrt{\pi/2}$ (Drake–Lee), $J_{\rm I}(1)=1.3500$ ($+10.63\%$ sin / $+16.36\%$ Harris vs ERMHD); $E_B\propto k_\perp^{-25/9}$ (sin), $k_\perp^{-3}$ (Harris).
   - **Regime II (Finite-$\beta_i$, Low-$\beta_e$ IKAW/EMHD):** $\delta B_\parallel$ inertia $1-\alpha_\beta\hat d_e^2\nabla_\perp^2$ gives $J_{\rm QHO}(\mu)\simeq c_0\mu^{1/4}$ ($c_0=\pi\Gamma(3/4)/\Gamma(1/4)=1.0618$, recovering Bulanov+92, $C_1=(2c_0)^{-1}=0.4709$). In pure EMHD ($\alpha_\beta=1$), **Attico, Califano & Pegoraro (2000, doi:10.1063/1.874076)** included outer inertia at small $k$ and obtained the large-$\Delta'$ rate $\gamma_{\rm LD}\tau_W=C_2\tilde k\hat d_e^{2/3}$ (`arXiv:1511.00035` Eq. 9, $C_2=(2\Gamma^4(3/4))^{-1/3}=(2c_0)^{-2/3}=0.6053$, equal to our Harris $\Lambda_{\max}$ prefactor at $\alpha_\beta=1$; with constant-$\psi$ this already implies $\tilde k_{\max}\sim\hat d_e^{2/3},\tilde\gamma_{\max}\sim\hat d_e^{4/3}$). Our Regime II laws add: (i) finite-$\beta_i$ $\alpha_\beta$ scaling & validity bounds; (ii) **sinusoidal ($f=\sin x$)** law $\tilde\gamma_{\max}=0.5533\alpha_\beta^{-1/5}\hat d_e^{4/5}$, $\tilde k_{\max}=1.0050\alpha_\beta^{-1/10}\hat d_e^{2/5}$ (quadratic outer solvability $\Rightarrow \Lambda_{\rm LD}\propto\hat d_e^{2/5}$, $E_B\propto k_\perp^{-43/15}$); (iii) smooth Harris peak prefactors $\tilde k_{\max}=\sqrt{3}C_2\alpha_\beta^{-1/6}\hat d_e^{2/3}=1.0483\alpha_\beta^{-1/6}\hat d_e^{2/3}$, $\tilde\gamma_{\max}=\sqrt{3}C_2^2\alpha_\beta^{-1/3}\hat d_e^{4/3}=0.6345\alpha_\beta^{-1/3}\hat d_e^{4/3}$ ($E_B\propto k_\perp^{-29/9}$, correcting Boldyrev & Loureiro 2019 Eq. 11). Verified across $\hat d_e,\alpha_\beta$; solver benchmarked vs Granier+24 ($1.8338$ vs $1.8283$).
   - **Regime III (High-$\beta_e$ Sub-$\rho_e$ Recovery of Drake & Lee 1977):** For $\beta_e\gg 1,\hat\rho_e\ll 1$, $\delta_{th}\simeq\Lambda\hat\rho_e/\beta_e\ll\hat\rho_e$. Electron FLR ($J_0,J_1$) decouples $(\delta\phi,\delta B_\parallel)$ and yields $J_{\rm III}=\sqrt{\pi(1+\tau)/[2+\beta_i(1+1/\tau)]}$, cancelling all $\beta_i,\tau$ to **recover Drake & Lee (1977)** ($\gamma=k_y(B_{y0}/B_0)v_{the}d_e^2\Delta'/(2\sqrt{\pi}\lambda)$; `1712.09599` Eq. 38) down to $\delta_{th}/\hat\rho_e=8.8\times 10^{-5}$ ($+1.53\%$). KAW normalization ($\rho_{\rm eff}\to d_i$) gives $\tilde\gamma_{\max}=0.4912\hat\rho_e^{2/3}$ (sin, $-25/9$) and $0.5642\hat\rho_e$ (Harris, $-3$).

2. **Phase Map & 2D/3D PDEs:** Hydrogen GK gives $A_{\rm crit}^{\rm GK}\approx 5.7$ (corona), $8.1\text{--}11.4$ ($-\gamma_{\rm KAW}/\omega_{\rm KAW}\approx 0.12\text{--}0.13$, 1 AU/ICM), and $11.8\text{--}13.3$ ($0.013\text{--}0.060$ damping, magnetosheath/RIAF). 2D/3D runs (`ERMHD`,`IKAW`,`FullGF`) verify 2D $t_{\rm dis}$ ordering and same-IC 3D raw $\Pi_-$ boost `1.81x` pk / `1.52x` avg (`FullGF` vs `ERMHD` sheet).
```

### Claim

```text
partial result
```

### Sources used (`2679 / 3000` chars)

```markdown
All sources below were opened and verified directly from LaTeX/JSON/metadata files (paywalled abstracts verified via CrossRef/OpenAlex):

1. Schekochihin (2022), JPP 88, 155880501, https://arxiv.org/abs/2010.00699 (Sec. 14.1–14.2).
2. Zhou, Liu & Loureiro (2023), MNRAS 524, 5468, https://doi.org/10.1093/mnras/stad2231; companion https://arxiv.org/abs/2208.02441.
3. Foldes, Cerri, Marino & Camporeale (2024), PRE 110, 055207, https://arxiv.org/abs/2408.02505 (2D3V hybrid-Vlasov; Conclusions).
4. Sharma, Kumar, Makwana, Parashar & Satyasmita (2026), https://arxiv.org/abs/2601.18131 (Sec. 4.2.1, Conclusions).
5. Attico, Califano & Pegoraro (2000), Phys. Plasmas 7, 2381, https://doi.org/10.1063/1.874076 (restated in `1511.00035` Eq. 9); Bulanov, Pegoraro & Sakharov (1992), Phys. Fluids B 4, 2499, https://doi.org/10.1063/1.860467.
6. Del Sarto, Pucci, Tenerani & Velli (2016), JGR Space Phys. 121, 1857, https://doi.org/10.1002/2015JA021975, https://arxiv.org/abs/1511.00035 (Eqs. 9, 11).
7. Baalrud, Bhattacharjee & Daughton (2018), Phys. Plasmas 25, 022115, https://arxiv.org/abs/1712.09599 (Sec. IV.A Eq. 38 restating Drake & Lee 1977, Phys. Fluids 20, 1341, https://doi.org/10.1063/1.862017; Sec. V.A).
8. Schekochihin et al. (2009), ApJS 182, 310, https://arxiv.org/abs/0704.0044.
9. Zocco & Schekochihin (2011), Phys. Plasmas 18, 102309, https://arxiv.org/abs/1104.4622 (App. B.3).
10. Boldyrev & Perez (2012), ApJL 758, L44, https://arxiv.org/abs/1204.5809.
11. Numata & Loureiro (2015), JPP 81, 305810201, https://arxiv.org/abs/1406.6456 (Sec. 3.1).
12. Chen & Boldyrev (2017), ApJ 842, 122, https://arxiv.org/abs/1705.08558.
13. Loureiro & Boldyrev (2017), ApJ 850, 182, https://arxiv.org/abs/1707.05899.
14. Mallet, Schekochihin & Chandran (2017), JPP 83, 905830609, https://arxiv.org/abs/1707.05907.
15. Passot, Sulem & Tassi (2018), Phys. Plasmas 25, 042107, https://arxiv.org/abs/1801.06120.
16. Boldyrev & Loureiro (2019), Phys. Rev. Research 1, 012006, https://arxiv.org/abs/1901.10096 (Eqs. 1–2, 10–24).
17. Mallet (2020), JPP 86, 905860301, https://arxiv.org/abs/1912.02286.
18. Meyrand, Squire, Schekochihin & Dorland (2021), JPP 87, 535870301, https://arxiv.org/abs/2009.02828.
19. Granier et al. (2023), JPP 89, 905890404, https://arxiv.org/abs/2302.03073; Granier, Tassi, Laveder, Passot & Sulem (2024), Phys. Plasmas 31, 032115, https://arxiv.org/abs/2311.01539 (Eqs. 19–20, 46; Sec. III.C; Porcelli et al. 2002 Eq. 29).
20. Granier, Cerri & Jenko (2024), ApJ 974, 11, https://arxiv.org/abs/2405.16686; Liu et al. (2025), PRL 134, 155201, https://arxiv.org/abs/2407.06020.
21. Prior issues: #10552, #11959, #14513 (OpenRSI-Foundation/physics-commons).
```
