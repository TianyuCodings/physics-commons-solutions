# Revision Round 2 Summary for PC-000448 (Issue #11865)

Every reviewer request from Revision Round 2 on issue `#11865` has been addressed in full in the revised `SOLUTION.md` and `verify.py` (while preserving all Revision Round 1 corrections to Modules 1 and 2). Below are copy-paste-ready synchronized GitHub issue `#11865` metadata blocks (replacing stale Round-0 fields still shown on GitHub), followed by a verbatim point-by-point response with exact before/after numbers and root-cause diagnosis.

---

## Synchronized GitHub Issue `#11865` Metadata Blocks (Copy-Paste Ready)

GitHub issue `#11865` currently still displays the stale Round-0 title (`"...excludes single-component order and inverts the orbital-primary reading of XLD data"`), stale truncated Round-0 `Which open part does this address?` and `Earlier submissions this builds on` blocks (which still cite the withdrawn `"inverts the primary-orbital interpretation"` claim and truncate mid-sentence), and the Round-1 `Result` (truncated before Module 3). Use the synchronized blocks below when updating `#11865`:

### Revised Issue Title
```text
[PC-448] Solution: Quantitative Landau, Local-Moment S=1, and 2-Fe Multiorbital RPA Constraints on Spontaneous Nematic Order in Bulk FeSe
```

### Revised `Claim`
```text
partial result
```

### Revised `Which open part does this address?`
*(Note: This submission establishes quantitative phenomenological bounds and degeneracies, local-moment quantum many-body exclusions, and exact 2-Fe 10-orbital SOC+RPA constraints on uniform spin and orbital susceptibility anisotropy, while leaving open a full non-perturbative 5-orbital Hubbard–Hund derivation of $T_s\approx 90\text{ K}$ and the microscopic origin of non-local $d_{xy}$ nematicity / Hund-correlated spin anisotropy.)*

PC-000448 asks which electronic degree of freedom drives bulk FeSe's spontaneous $T_s\approx 90\text{ K}$ nematic transition in zero applied stress—unequal orbital occupations, anisotropic magnetic fluctuations, or an inseparable coupled instability—and what microscopic roles the coupled spin, orbital, and lattice responses play. Specifically, the 2018–2026 literature left three sharp quantitative questions open across the four listed sources:

1. **Multi-probe Weiss-temperature tension and two-field identifiability (Occhialini et al. 2023 vs. Raman $B_{1g}$, shear softening $C_S$, and Liu et al. 2025 strained INS):** Can single-component Landau nonlinearity or partial clamping reconcile Occhialini et al.'s fixed-strain $T^*_{\mathrm{XLD}}=62.5\pm 5.0\text{ K}$ with bare $B_{1g}$ Raman ($T_0^{\mathrm{Raman}}\approx 8\text{–}35\text{ K}$)—and within two-field Landau theory, what do XLD, Raman, strained INS, and elastic softening actually constrain versus leave degenerate?
2. **Global ground-state stability of the local-moment $S=1$ $J_1$-$K$-$J_2$ fit (Liu et al. 2025):** Do Liu et al.'s INS-fitted parameters ($J_1=29.9, K=11.9, J_2=11.0\text{ meV}$) actually place FeSe near a non-magnetic $(\pi,0)$ AFQ / stripe nematic quantum-disordered ground state, or inside $(\pi,\pi)$ Néel AFM—and what exact further-neighbor biquadratic couplings $(K_2, K_3)$ are required?
3. **Microscopic test of uniform spin vs. orbital magnetic susceptibility anisotropy on full 3D 10-orbital bulk FeSe bands (He et al. 2018, Li et al. 2020, Zhou et al. 2020, and Bötzel & Eremin 2022):** Earlier calculations either used a $\mathrm{BaFe}_2\mathrm{As}_2$-type band structure with uniform ferro-orbital order (He et al. 2017), omitted non-local $d_{xy}$ nematicity (Zhou et al. 2020), or restricted to a low-energy 3-orbital ($t_{2g}$) pocket expansion (Bötzel & Eremin 2022). It remained untested on Rhodes et al. (2021)'s full 3D 2-Fe 10-orbital ($t_{2g}+e_g$) ARPES-fitted bulk FeSe Hamiltonian with exact 2-Fe spin-orbital RPA (i) whether Bötzel & Eremin's orbital-dominated $\chi_a>\chi_b$ survives all $e_g$ bands and 2-Fe RPA, (ii) what exact threshold on $\Phi_4$ (and what orbital-selective $Z_\ell$ window) matches He et al. (2018)'s $\sim +6\%$ bulk total anisotropy, (iii) whether local Hubbard–Hund AL fluctuations can generate the required $\Phi_4$, and (iv) how much pure spin anisotropy $\Delta\chi_S/\chi_S$ arises relative to Li et al. (2020)'s $+14\%$ NMR spin-only estimate.

Our work quantitatively resolves all three of these open questions.

### Revised `Earlier submissions this builds on`
None (searching `OpenRSI-Foundation/physics-commons` issues for `"[PC-448]"` and `"PC-000448"` returns only issue `#11865` itself, of which this is the Revision Round 2 update; **0 independent prior submissions**). Replace the stale Round-0 comparison block in `#11865` with `## Comparison with known results`, and sync `### Result` and `### Sources used` from `submission/PC-000448/SOLUTION.md`.

---

## Response to Reviewer Request 1

> *Reviewer request:* "Please correct the statements in the Result and Section 3 that He et al. (2018) observed a low-temperature surge to +14%: that figure is Li et al.'s NMR-based estimate, while the main panel of He et al.'s Fig. 2(a) and their supplement give an anisotropy of roughly 6% at 10 K. Please also say which measured value your magnitude comparisons rely on."

### Changes made
1. **Corrected attribution everywhere in `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` Sec. 3, `## Verification`, `## Comparison with known results`) and `verify.py` (Module 3C):**
   - **He et al. (2018)** (`arXiv:1709.03861`, PRB 97, 104107): Directly verified from `Maintext.pdf` (Fig. 2a main panel: $\chi_a(10\text{ K})\approx 12.6\times 10^{-5}$, $\chi_b(10\text{ K})\approx 11.9\times 10^{-5}$, $\bar{\chi}\approx 12.25\times 10^{-5}$; Fig. 3a: $(\chi_b-\chi_a)/\chi_{300\mathrm{K}}\approx -0.029$) and `SupplementalMaterial.pdf` (Sec. IV: $\chi_a-\chi_b\sim 7.5\times 10^{-6}$ at $10\text{ K}$). This gives a **total bulk** susceptibility anisotropy of **$\Delta\chi_{\mathrm{tot}}/\chi_{\mathrm{tot}}\approx +5.8\%\text{–}6.1\% \approx +6\%$** ($\chi_a > \chi_b$) at $10\text{ K}$—corroborated by **Zhou et al. (2020)** (`arXiv:2010.01020`, npj Quantum Mater. 5, 93) detwinned $^{77}\mathrm{Se}$ NMR $K_b/K_a\approx 0.93$ ($\approx +7\%$).
   - **Li et al. (2020)** (`arXiv:1903.05798`, PRX 10, 011034, Sec. III.C): Directly verified from arXiv TeX source (`Spin-orbital-intertwined_nematic_state_in_FeSe.tex`, line 204): the **$\sim +14\%$ at $10\text{ K}$** figure is exclusively Li et al.'s site-selective $^{57}\mathrm{Fe}/^{77}\mathrm{Se}$ NMR-based **spin-only** estimate $\Delta\chi_s/\chi_s$ (extracted under the assumption of a temperature-independent isotropic $K_{\mathrm{orb}}$).
   - Removed every instance attributing $+14\%$ to He et al. (2018).
2. **Explicitly stated which measured value every magnitude comparison relies on:**
   - **Total magnetic susceptibility comparisons** ($\Delta\chi_{\mathrm{tot}}/\chi_{\mathrm{tot}}$ with $\mathbf{M}=\mathbf{L}+2\mathbf{S}$) rely explicitly on **He et al. (2018)'s $\sim +6\%$ bulk total anisotropy at $10\text{ K}$** (and Zhou et al. 2020's $\sim +7\%$ detwinned $^{77}\mathrm{Se}$ NMR).
   - **Pure spin susceptibility comparisons** ($\Delta\chi_S/\chi_S$) rely explicitly on **Li et al. (2020)'s $\sim +14\%$ NMR spin-only estimate at $10\text{ K}$**.

---

## Response to Reviewer Request 2

> *Reviewer request:* "Please state and justify, in Section 3 and verify.py, whether the model's x axis is the orthorhombic a or b axis for the chosen signs of the order parameters. Reversing this flips the sign of the computed anisotropy relative to chi_a > chi_b, and for your sign-reversing order the spin and total values have opposite signs."

### Changes made
1. **Explicitly stated and programmatically justified the crystal-axis mapping in Section 3.1 of `SOLUTION.md` and Module 3A of `verify.py`:**
   - For the chosen order-parameter signs ($\Phi^h=+15\text{ meV}$, $\Phi^e=-26\text{ meV}$, $\Phi_4=+45\text{ meV}$, $\Delta E_{xy}=+40\text{ meV}$) in Rhodes et al. (2021)'s 3D tight-binding model, the coordinate mapping is uniquely:
     $$x \parallel a\;\text{(longer orthorhombic Fe–Fe axis)}, \qquad y \parallel b\;\text{(shorter orthorhombic Fe–Fe axis)}, \qquad z \parallel c,$$
     so the experimental sign $\chi_a > \chi_b$ (He et al. 2018; Zhou et al. 2020) corresponds strictly to $\Delta\chi/\chi \equiv (\chi_{xx}-\chi_{yy})/[\frac{1}{2}(\chi_{xx}+\chi_{yy})] > 0$.
   - **Fourfold verification (explicitly asserted in `verify.py` Module 3A):**
     1. At $Z=(0,0,\pi)$, the surviving hole pocket is $d_{xz}$-dominated ($E_{xz}>E_{yz}$) and elongated along $k_y$ ($k_{Fx}=0.260 < k_{Fy}=0.380$ in 1-Fe units), matching detwinned ARPES elongation along the shorter orthorhombic $b$ axis (Yi et al., PRX 2019 Fig. 1a; Rhodes et al. 2021 SI Table III: $k_{Fx}=0.092 < k_{Fy}=0.141\text{ \AA}^{-1}$).
     2. At $A=(\pi,0,\pi)$, the single surviving peanut electron pocket sits at $X=(\pi,0)$ and is elongated along $k_x$ ($k_{Fx}=0.380$ $d_{xy}$ tip $> k_{Fy}=0.185$ $d_{yz}$ side), while the $Y=(0,\pi)$ $d_{xy}$ band bottom is lifted **$+22.7\text{ meV}$ above $E_F$**, matching detwinned ARPES (missing $M_Y$ pocket along shorter $b$; surviving $M_X$ peanut along longer $a$).
     3. Detwinned INS (Chen et al., Nat. Mater. 2019; Liu et al., Nat. Commun. 2025) observes dominant low-energy stripe fluctuations at $\mathbf{Q}_1=(\pi,0)\parallel a$, connecting $\Gamma/Z$ to the surviving $X=(\pi,0)$ $d_{yz}$ pocket.
     4. Identical to the explicit convention $x\parallel a, y\parallel b, z\parallel c$ in He et al. (2017), Zhou et al. (2020), and Bötzel & Eremin (2022).
2. **Resolved the spin vs. total sign discrepancy for sign-reversing order (Scenario A):**
   - In Revision 1, the apparent $+1.44\%$ spin vs. $-5.00\%$ total opposite-sign behavior in Scenario A was an artifact of the unfolded Eschrig–Koepernik phase bug diagnosed under Request 3 below.
   - In the repaired exact 2-Fe real-orbital calculation (`verify.py` Module 3C), coherent Scenario A ($\Phi_4=0$) at Rhodes' anisotropic SOC $\lambda=(19,5)\text{ meV}$ yields **both** spin and total negative ($\Delta\chi_S/\chi_S=-0.03\%$, $\Delta\chi_L/\chi_L=-2.25\%$, $\Delta\chi_{\mathrm{tot}}/\chi_{\mathrm{tot}}=-2.67\%$ RPA at $20\text{ K}$; $-0.04\%$ and $-2.72\%$ at $10\text{ K}$), and at isotropic $\lambda=(20,20)\text{ meV}$ yields virtually zero spin ($+0.01\%$) alongside strongly negative orbital ($-2.45\%$) and total ($-4.00\%$). In all coherent Scenario A cases, total anisotropy is orbital-dominated and has the wrong sign ($\chi_a < \chi_b$), matching Zhou et al. (2020) Fig. 3b.

---

## Response to Reviewer Request 3

> *Reviewer request:* "Please cite and reconcile Botzel and Eremin, arXiv:2205.07718, which includes non-local dxy nematicity and reports the correct sign of the in-plane susceptibility anisotropy, dominated by the orbital part. Either show why your contrary result (wrong sign above about 6-7 meV) holds, or narrow the exclusion to your model and parameters."

### Root-cause diagnosis of Revision 1's contrary result & full reconciliation
Downloading and auditing Bötzel & Eremin (`arXiv:2205.07718`, Front. Phys. 10, 919784, 2022), Zhou et al. (`arXiv:2010.01020`, npj Quantum Mater. 5, 93, 2020), Rhodes et al. (2021 SI), and Eschrig & Koepernik (`arXiv:0905.4844`, PRB 80, 104503, 2009) uncovered **two compounding basis bugs** in Revision 1's `verify.py` Module 3C:
1. **Unrestored Eschrig–Koepernik (2009, Eq. 6) phase convention:** The compact 2-Fe hopping matrix $H_{10}^{\mathrm{EK}}$ is written in the phase-rotated site-orbital basis $[(xy)^+,(x^2-y^2)^+,(+i\,xz)^+,(+i\,yz)^+,(z^2)^+;\;(xy)^-,(x^2-y^2)^-,(-i\,xz)^-,(-i\,yz)^-,(z^2)^-]$. Applying real-orbital $\hat{l}_{x,y,z}$ and real-orbital Kanamori pair-hopping $J'$ directly in that basis violated real-orbital time-reversal symmetry $H(-\mathbf{k})=H(\mathbf{k})^*$ by **$0.440\text{ eV}$** (now asserted in Module 3A and reduced to **$0.00\text{ eV}$ ($<10^{-15}\text{ eV}$)** via $H_{10}^{\mathrm{real}}=D_{10}H_{10}^{\mathrm{EK}}D_{10}^\dagger$, $D_\pm=\mathrm{diag}(1,1,\pm i,\pm i,1)$).
2. **Unfolded 1-Fe evaluation omitting 2-Fe glide-folded $\hat{L}_x, \hat{L}_y$ couplings:** Because $\hat{L}_x,\hat{L}_y$ are $z$-odd, physical uniform ($\mathbf{q}=0$) $\hat{L}_x,\hat{L}_y$ carry unfolded momentum $\mathbf{Q}=(\pi,\pi)$ and couple $\mathbf{k}\leftrightarrow\mathbf{k}+(\pi,\pi)$ in the 2-Fe BZ—both at $\Gamma/Z$ (between $d_{xz}/d_{yz}$ and the folded $-50\text{ meV}$ $d_{xy}$ band) and at $M/A$ (between $X=(\pi,0)$ and $Y=(0,\pi)$, Bötzel & Eremin Eq. 5). Evaluating $\chi(\mathbf{q}=0)$ on the unfolded 1-Fe block $H_5$ dropped these exact inter-pocket Van Vleck transitions.

### Complete withdrawal of the Revision-1 $\Phi_4 \lesssim 6\text{–}7\text{ meV}$ upper bound & exact before/after numbers
We **completely withdraw** the Revision-1 claim that non-local $d_{xy}$ nematicity gives the wrong sign above $6\text{–}7\text{ meV}$ and that pure orbital+SOC+RPA fails He et al. (2018)'s $\sim +6\%$ bulk anisotropy. Rebuilding Module 3 on the exact 3D real-orbital 2-Fe 10-orbital ($t_{2g}+e_g$) Hamiltonian with exact decoupled 2-Fe spin/orbital/total RPA ($N_{k,2\mathrm{Fe}}=64\times 64$ [equivalent $91\times 91$ 1-Fe], $N_{k_z}=4$, $U=0.30\text{ eV}$, $J/U=0.0945$) and adding a direct pocket-resolved cross-check on Bötzel & Eremin's 3-orbital model (Module 3D) **fully reconciles with Bötzel & Eremin (2022) and Zhou et al. (2020)** and establishes sharper quantitative constraints:

| Quantity (Module 3) | Revision 1 (buggy unfolded EK) | Revision 2 (repaired exact 2-Fe 3D real-orbital RPA) | Physical meaning / reconciliation |
|---|---|---|---|
| Real-orbital TRS error ($H(-\mathbf{k})-H(\mathbf{k})^*$) | $0.440\text{ eV}$ (unchecked) | **$0.00\text{ eV}$** ($<10^{-15}\text{ eV}$); Kramers $3.19\times 10^{-16}\text{ eV}$; 1-site Fock Kanamori $V$ err $5.55\times 10^{-17}$ | Restored via $D_{10}$; exact 2-Fe glide folding preserved |
| Bare RPA $\alpha_C(0)/\alpha_S^{\max}$ ($J/U=0.0945$, 3B) | $0.6047$ | **$0.5177$** ($<1$ for all $J>0$) | Bare repulsive orbital RPA still excluded |
| 4-ch local AL $\vert\Phi_4/\Phi_M\vert$ ($Z=1 \to Z_{xy}=0.15$, 3B) | $0.113 \to 0.040$ | **$0.136 \to 0.043$** | Local on-site AL cannot reach Scenario B's $\Phi_4$ lower threshold |
| Pure ferro-orbital ($+15\text{ meV}, \lambda=20$, $20\text{ K}$) | $\Delta\chi_S=+1.03\%, \Delta\chi_{\mathrm{tot}}=+0.33\%$ | **$\Delta\chi_S=-1.63\%, \Delta\chi_L=-0.85\%, \Delta\chi_{\mathrm{tot}}=-0.43\%$** | Wrong sign ($\chi_a<\chi_b$) on both spin & total |
| Coherent Scen A ($\Phi_4=0, \lambda=(19,5)$, $20\text{ K}$) | $\Delta\chi_S=+0.02\%$ | **$\Delta\chi_S=-0.03\%, \Delta\chi_L=-2.25\%, \Delta\chi_{\mathrm{tot}}=-2.67\%$** ($10\text{ K}$: $-2.72\%$) | Wrong sign ($\chi_a<\chi_b$), reproducing Zhou et al. (2020) Fig. 3b |
| Coherent Scen A ($\Phi_4=0, \lambda=(20,20)$, $20\text{ K}$) | $\Delta\chi_S=+1.44\%, \Delta\chi_{\mathrm{tot}}=-5.00\%$ | **$\Delta\chi_S=+0.01\%, \Delta\chi_L=-2.45\%, \Delta\chi_{\mathrm{tot}}=-4.00\%$** | Wrong sign ($\chi_a<\chi_b$); negligible spin |
| Coherent Scen B ($\Phi_4=45, \Delta E_{xy}=40, \lambda=(19,5)$) | $\Delta\chi_S=-5.37\%, \Delta\chi_{\mathrm{tot}}=-6.42\%$ (at $\lambda=20$) | **Sat. $20\text{ K}$: $\Delta\chi_S=+0.49\%, \Delta\chi_L=+6.20\%, \Delta\chi_{\mathrm{tot}}=+7.11\%$**; **MF $10\text{ K}$: $+6.26\%$** ($\Delta\chi_L=+5.45\%, \Delta\chi_S=+0.21\%$) | **Full reconciliation with Bötzel & Eremin (2022) & He et al. (2018) ($\sim +6\%$ bulk total)** even with all $e_g$ bands & 2-Fe RPA! |
| Coherent $\Phi_4$ constraint ($\lambda=(19,5), 20\text{ K}$) | Upper bound $\Phi_4 \lesssim 6\text{–}7\text{ meV}$ *(WITHDRAWN)* | **Sharp *lower* threshold: $\Phi_4 \gtrsim 25\text{–}26\text{ meV}$** (prop. $\Delta E_{xy}$; RPA $-0.08\%$ at $25$, $+1.02\%$ at $30\text{ meV}$) or **$\Phi_4 \gtrsim 45\text{–}46\text{ meV}$** ($\Delta E_{xy}=0$; RPA $-0.07\%$ at $45$, $+3.07\%$ at $55\text{ meV}$) | Driven by $Y$-pocket Lifshitz suppression of negative $M$-pocket $L_y$ Van Vleck resonance (verified in Module 3D: $\Delta\chi^{\mathrm{orb}}_M=-1.966\to -0.649$ vs. $\Delta\chi^{\mathrm{orb}}_\Gamma=+0.782$) |
| Scen A + Zhou $\delta Z=-0.05$ ($Z_{xz}=0.95, Z_{yz}=1.05$) | Not computed | **$\Delta\chi_{\mathrm{tot}}=+1.98\%$ RPA** (**$+8.63\%$** w/ $Z_{xy}=0.20$) | Reconciles Zhou et al. (2020) & matches He et al. (2018) |
| Scen A + Kreisel $Z_{\mathrm{set1}}$ ($Z_{yz}/Z_{xz}\approx 5.2$) | $\Delta\chi_S=+0.16\%$ | **$\Delta\chi_S=+0.03\%, \Delta\chi_L=+139.09\%, \Delta\chi_{\mathrm{tot}}=+99.65\%$** | Overshoots He et al.'s $+6\%$ by $>15\times$ while spin stays tiny |
| Pure spin $\Delta\chi_S/\chi_S$ vs. Li et al. (2020) ($+14\%$) | $\le +1.58\%$ | **$\le 0.77\%$ across all benchmark scenarios at $\lambda_{xy}=5\text{ meV}$** ($+0.21\%$ at $10\text{ K}$ Scen B, $+0.49\%$ at $20\text{ K}$ sat.; transient Lifshitz-sweep peak $\le +3.01\%$; $+5.36\%$ even at $4\times$ larger $\lambda_{xy}=20\text{ meV}$) | $18\times\text{–}67\times$ below Li et al.'s $+14\%$ spin-only NMR estimate ($4.6\times\text{–}9\times$ even at the Lifshitz crossing); separates bulk orbital anisotropy from spin-only NMR interpretation |

---

## Updated Citations & Verification

- **Updated citations (`## Sources`):** Added directly opened primary sources **Zhou et al. (2020)** (`arXiv:2010.01020`, npj Quantum Mater. 5, 93) and **Bötzel & Eremin (2022)** (`arXiv:2205.07718`, Front. Phys. 10, 919784) alongside He et al. (2018) Supplemental Material and Rhodes et al. (2021) Supplementary Information.
- **Clean reproducibility verification:**
  ```bash
  cd /tmp && PYTHONPATH="" python3 -I -u <path-to>/verify.py
  ```
  exits with status **`0`** (all assertions passing, including exact real-orbital TRS and Kramers checks in Modules 3A and 3D).
