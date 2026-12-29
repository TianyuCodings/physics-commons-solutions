# Summary of Changes Addressing Reviewer Requests on Issue #11864 (PC-000447)

Every reviewer request on Physics Commons issue `#11864` has been addressed in full in `SOLUTION.md` and `verify.py`. Below is a point-by-point record of withdrawn/revised claims, old vs. new numerical results, and added/verified citations.

---

## Reviewer Request 1 — $\mathrm{PuCoGa_5}$ Ceiling, Computed $\eta_{\mathrm{pair}}$, Daghero Broad Spectrum, and Millis–Sachdev–Varma (1988)

**Reviewer request:** Withdraw or make conditional the claim that pure spin fluctuations cannot reach $18.5\,\mathrm{K}$ in $\mathrm{PuCoGa_5}$ at any coupling (since the single $6.5\,\mathrm{meV}$ Einstein ceiling reaches $20.0\,\mathrm{K}$ at $\eta = 0.70$, and Daghero et al.'s broad spectrum with cutoff $4 \times 6.5 = 26\,\mathrm{meV}$ reaches $18.7\,\mathrm{K}$ even at $\eta = 0.65$). Compute $\eta$ and use Daghero's spectrum (or state the limit conditionally), and cite Millis, Sachdev, and Varma (*Phys. Rev. B* **37**, 4975, 1988) for strong-coupling $T_c$ saturation.

**Changes made:**
1. **Withdrew the unconditional infinite-coupling no-go claim**:
   - *Old claim*: Claimed pure AFM spin fluctuations at $\Omega_0 = 6.5\,\mathrm{meV}$ are strictly forbidden at any coupling ($T_c^\infty = 16.97\,\mathrm{K} < 18.5\,\mathrm{K}$), based on an assumed $\eta = 0.65$ and a single $6.5\,\mathrm{meV}$ Einstein mode.
   - *New conditional statement & verified numbers*: Replaced with a full side-by-side table (`verify.py` Sec. 3A-1; `SOLUTION.md` Sec. 3A) comparing both the single $6.5\,\mathrm{meV}$ Einstein mode and **Daghero et al.'s (2012) broad MMP spectrum** ($\alpha^2 F_d(\Omega) \propto \frac{\Omega\Omega_0\vartheta(\Omega_{\max}-\Omega)}{\Omega^2+\Omega_0^2}$, $\Omega_0 = 6.5\,\mathrm{meV}$, $\Omega_{\max} = 4\Omega_0 = 26.0\,\mathrm{meV}$, $\sqrt{\langle\Omega^2\rangle} = 9.231\,\mathrm{meV}$):
     - Single Einstein ($6.5\,\mathrm{meV}$): $T_c^\infty = 16.97\,\mathrm{K}$ ($\eta=0.65$), **$20.02\,\mathrm{K}$ ($\eta=0.70$)**; crossover threshold $\eta^*_{\mathrm{Ein}} = 0.6761$.
     - Daghero broad MMP ($6.5/26.0\,\mathrm{meV}$): **$T_c^\infty = 18.66\,\mathrm{K}$ ($\eta=0.65$)**, $23.00\,\mathrm{K}$ ($\eta=0.70$), $35.28\,\mathrm{K}$ ($\eta=0.80$), $60.09\,\mathrm{K}$ ($\eta=0.90$); crossover threshold $\eta^*_{\mathrm{Dag}} = 0.6479$.
     - The infinite-coupling ceiling excludes $18.5\,\mathrm{K}$ **only conditionally** for $\eta < 0.6479$ (Daghero broad MMP) or $\eta < 0.6761$ (single $6.5\,\mathrm{meV}$ Einstein mode).
2. **Computed $\eta_d$ microscopically on a realistic $\mathrm{PuCoGa_5}$ Fermi surface** (`verify.py` Sec. 3A-2; `SOLUTION.md` Sec. 3B):
   - Implemented the 5-orbital ($3f + 2p$) $j$-$j$ tight-binding Hamiltonian of Maehira, Hotta, Ueda, and Hasegawa (*Phys. Rev. Lett.* **90**, 207007, 2003; *J. Phys. Soc. Jpn.* **72**, 854, 2003; Hotta & Ueda, *Phys. Rev. B* **67**, 104518, 2003) with $(ff\sigma)=4500\,\mathrm{K}$, $(fp\sigma)=6000\,\mathrm{K}$, $(pp\sigma)=18630\,\mathrm{K}$, $n_f = 5$, $\Delta = 10000\,\mathrm{K}$ (plus sensitivity check at $\Delta = 2300\,\mathrm{K}$).
   - Computed $\eta_d(\xi/a)$ and Daghero-spectrum $T_c^\infty, \lambda_Z(18.5\,\mathrm{K})$ across three momentum lineshapes:
     - *Factorized Lorentzian* ($1/q^2$ tail, full 3-sheet FS): $\eta_d = 0.4130 \to 0.5876$ ($\xi/a = 1.5 \to 4.0$; $0.5092$ at $\Delta=2300\,\mathrm{K}, \xi/a=2.0$) $\implies T_c^\infty = 5.43 \to 14.21\,\mathrm{K} < 18.5\,\mathrm{K}$ (driven by $\Gamma$-centered band-16 intraband pair breaking; band 17 alone gives $\eta_d = 0.6745 \to 0.7809$, $T_c^\infty = 20.69 \to 32.39\,\mathrm{K}$ at $\lambda_Z = 36.33 \to 6.59$).
     - *$q$-dispersive MMP* ($\Gamma_{\mathbf{q}} = \Gamma_{\mathrm{sf}}(1+\xi^2\varepsilon_{\mathrm{AF}})$, cutoff $\omega_c = 26\,\mathrm{meV}$): $\eta_d(0) = 0.6656 \to 0.8320$ ($\xi/a = 1.5 \to 3.0$; $0.7926$ at $\Delta=2300\,\mathrm{K}, \xi/a=2.0$) $\implies T_c^\infty = 25.75 \to 51.89\,\mathrm{K}$, $\lambda_Z(18.5\,\mathrm{K}) = 9.52 \to 2.95$ (verified that increasing $\omega_c \to 10^5\,\mathrm{meV}$ relaxes $\eta_d(0)$ from $0.7648$ back to the factorized Lorentzian limit $0.4727 \approx 0.4725$ via $\arctan(\omega_c/\Gamma_{\mathbf{q}})$).
     - *Factorized Gaussian $S(\mathbf{q})$*: $\eta_d = 0.8688 \to 0.9371$ ($\xi/a = 1.5 \to 4.0$) $\implies T_c^\infty = 49.66 \to 80.57\,\mathrm{K}$, $\lambda_Z(18.5\,\mathrm{K}) = 2.86 \to 3.82$.
3. **Re-evaluated the finite-coupling Sommerfeld & gap-ratio analysis on Daghero's broad MMP spectrum** (`verify.py` Sec. 3A-3 & 3A-4; `SOLUTION.md` Sec. 3C):
   - Documented from Daghero et al.'s Supplementary Material Sec. 2 that their $\lambda = 2.37$ fit assumed $\alpha^2 F_s = \alpha^2 F_d$ ($\eta_{\mathrm{pair}} = 1.00$), and reproduced it cleanly ($T_c = 18.91\,\mathrm{K}, \Delta_0 = 4.95\,\mathrm{meV}, 2\Delta_0/k_B T_c = 6.08$ clean; $18.19\,\mathrm{K}, 4.69\,\mathrm{meV}, 5.99$ at unitary $\gamma_d = 0.25\,\mathrm{meV}$).
   - Replaced the Einstein-only finite-coupling numbers ($T_c = 4.28\text{--}10.39\,\mathrm{K}$, $2\Delta_0/k_B T_c \le 5.504$) with Daghero broad MMP numbers at the band-averaged Sommerfeld ceiling $\lambda_{\mathrm{elec}} = 2.056$: $T_c(\Omega_0=6.5) = 5.16\text{--}12.40\,\mathrm{K}$ ($\eta = 0.65\text{--}0.90$, $16.49\,\mathrm{K}$ at $\eta=1.00$), floating $\Omega_0(18.5\,\mathrm{K}) = 23.30\text{--}9.70\,\mathrm{meV}$ with $2\Delta_0/k_B T_c = 5.250\text{--}5.732$.
   - Explicitly stated **both** viable resolutions: (A) pure spin fluctuations with sharp $(\pi,\pi)$ confinement ($\eta \approx 0.85\text{--}0.94$) plus heavy-$5f$ selective coupling $\lambda_Z^{(5f)} \approx 2.9\text{--}4.2$ (giving $2\Delta_0/k_B T_c = 6.42\text{--}6.67$), OR (B) two-channel AFM + Ramshaw forward-$A_{1g}$ valence synergy evaluated on Daghero's broad MMP spectrum ($T_c = 15.41\text{--}20.90\,\mathrm{K}, 2\Delta_0/k_B T_c = 5.95\text{--}6.29$ at $\lambda_{\mathrm{tot}}^{(5f)} = 2.50\text{--}3.00$).
4. **Cited Millis, Sachdev, and Varma (*Phys. Rev. B* 37, 4975–4986, 1988, DOI `10.1103/PhysRevB.37.4975`)** prominently in `## Result`, `## Which open part`, `## Derivation` (Theorems 1–2), `## Sources` (Ref. 3), and `## Comparison with known results`, clearly crediting MSV (1988) for the $g = \eta_{\mathrm{pair}} < 1$ thermal pair-breaking and strong-coupling $T_c$ saturation mechanism while delineating our added non-separable multi-band identity and closed-form Gershgorin spectral/second-moment upper bound.

---

## Reviewer Request 2 — $\mathrm{CeCoIn_5}$ Stock Gaussian Fit, Lorentzian Uncertainties, and Continuum Role

**Reviewer request:** Revise the claim that Stock et al.'s (2008) central mode is forbidden and that the higher-energy magnetic continuum is therefore required. Stock et al. fit momentum dependence with a Gaussian (not a Lorentzian), which allows $2.3\,\mathrm{K}$ at strong coupling (ceiling $5.18\,\mathrm{K}$ at $0.30\,\mathrm{meV}$), and even Lorentzian cases within quoted uncertainties ($\xi/a = 2.28$ or $\Gamma = 0.45\,\mathrm{meV}$) have ceilings above $2.3\,\mathrm{K}$.

**Changes made:**
1. **Withdrew the false claims** that Stock et al.'s central mode is forbidden and that Park et al.'s higher-energy continuum is required for feasibility.
2. **Corrected the lattice constant to Stock et al.'s reported value and placed Stock's actual Gaussian fit first** (`verify.py` Sec. 2; `SOLUTION.md` Sec. 2A):
   - Noted explicitly that Stock et al. (*Phys. Rev. Lett.* **100**, 087001, 2008) report $a = b = 4.60\,\text{\AA}$, $c = 7.51\,\text{\AA}$ (giving $\xi_{ab}/a = 9.6/4.60 = 2.09 \pm 0.22$, vs. $a_0 = 4.65\,\text{\AA} \implies 2.06 \pm 0.22$ used in the previous submission; both are printed in `verify.py` for direct comparison) and fitted constant-$E$ in-plane momentum scans with a **single Gaussian**.
   - *Stock-Gaussian (actual fit)*: Central ($\xi/a = 2.09, \Gamma = 0.30\,\mathrm{meV}$) gives $\eta(0) = 0.8916$, **$T_c^\infty = 5.15\,\mathrm{K} > 2.30\,\mathrm{K}$** ($5.18\,\mathrm{K}$ at $a_0 = 4.65\,\text{\AA}$), $\lambda_Z(2.3\,\mathrm{K}) = 7.765$, $Z_{\max}(\alpha_1) = 10.534$ (5-harmonic $(\mathbf{k},i\omega_n)$ verification: `eig = 1.0449`). Across the entire $\pm 1\sigma$ box ($\xi/a \in [1.87, 2.30]$, $\Gamma \in [0.15, 0.45]\,\mathrm{meV}$), $T_c^\infty \in [3.29, 6.54]\,\mathrm{K}$ clears $2.30\,\mathrm{K}$ everywhere (with $\lambda_Z = 4.765, Z_{\max} = 6.850$ at $+1\sigma\ \Gamma = 0.45\,\mathrm{meV}$).
   - *MMP-Lorentzian (alternative lineshape)*: Central ($\xi/a = 2.09, \Gamma = 0.30\,\mathrm{meV}$) gives $T_c^\infty = 2.07\,\mathrm{K}$ ($2.01\,\mathrm{K}$ at $2.06$), marginally below $2.30\,\mathrm{K}$, while **both $+1\sigma$ uncertainty points exceed $2.30\,\mathrm{K}$**: $\xi/a = 2.30 \implies T_c^\infty = 2.53\,\mathrm{K}, \lambda_Z = 41.51$ ($2.48\,\mathrm{K}, \lambda_Z = 52.84$ at $\xi/a_0 = 2.28$) and $\Gamma = 0.45\,\mathrm{meV} \implies T_c^\infty = 3.24\,\mathrm{K}, \lambda_Z = 10.13$ ($3.16\,\mathrm{K}, \lambda_Z = 10.91$ at $2.06$).
3. **Reframed the role of Park et al.'s (2026) $\sim 1.5\,\mathrm{meV}$ continuum**:
   - *Old claim*: "strictly forbidden even as $\bar{U}\to\infty$" / "quantitatively requires the higher-energy magnetic continuum".
   - *New claim*: Stock's actual Gaussian fit (and $+1\sigma$ Lorentzian cases) **are feasible**, but demand strong extra Eliashberg renormalization ($\lambda_Z = 4.77\text{--}8.17$ Gaussian; $10.1\text{--}41.5$ Lorentzian) on top of Van Dyke's already-hybridized heavy bands; Park et al.'s broad continuum ($\Gamma_{\mathrm{eff}} = 1.0\text{--}1.5\,\mathrm{meV}$) is not required for feasibility, but **quantitatively relieves** the coupling demand down to moderate $\lambda_Z = 2.11\text{--}2.80$ ($Z_{\max} = 3.51\text{--}4.32$ Lorentzian; $\lambda_Z = 2.36$ Gaussian).
   - Updated the assertion in `verify.py` (removing the old central-mode-forbidden framing and asserting feasibility of all Stock-Gaussian $\pm 1\sigma$ points and $+1\sigma$ Lorentzian points) and updated the Section 6 summary table row.

---

## Reviewer Request 3 — LCCO Phenomenological Inputs, Sensitivity Analysis, and Honest Assessment

**Reviewer request:** Drop or qualify "zero additional free parameters" and the quantitative agreement claimed for LCCO. State and justify the hand-set inputs ($\xi/a = 5.0 \to 1.8$, $\omega_{\mathrm{sf}} = 18\,\mathrm{meV}$, $\omega_c = 200\,\mathrm{meV}$), show how $T_c$ depends on them (e.g., $\omega_{\mathrm{sf}} = 10 \to 30\,\mathrm{meV}$ shifts $T_c(x=0.149)$ from $\sim 8$ to $18\,\mathrm{K}$), and do not claim quantitative agreement where predictions give $1.8\,\mathrm{K}$ and $0\,\mathrm{K}$ against measured $7.5\,\mathrm{K}$ and $2.5\,\mathrm{K}$.

**Changes made:**
1. **Dropped "zero additional free parameters" and "quantitative agreement" everywhere** in `SOLUTION.md` and `verify.py`, recategorizing LCCO as a **semi-quantitative test** with three explicitly stated phenomenological MMP spectral inputs.
2. **Stated and justified all three phenomenological inputs** (`SOLUTION.md` Sec. 5A; `verify.py` Sec. 4A):
   - Explicitly noted that Duffy et al. (*Nat. Phys.* **22**, 1965–1972, 2026) state $\xi_{\mathrm{AFM}}$ is unmeasured in LCCO thin films (nor is $\omega_{\mathrm{sf}}$ measured in LCCO).
   - Benchmarked the plausible parameter ranges ($\xi(x)/a = 5.0 \to 1.8$, $\omega_{\mathrm{sf}} = 18\,\mathrm{meV}$, $\omega_c = 200\,\mathrm{meV}$) against INS measurements on the sister electron-doped cuprate PLCCO (Fujita et al., *PRL* **101**, 107003, 2008 & *JPSJ* **81**, 011007, 2012; Wilson et al., *PRB* **74**, 144514, 2006: commensurate excitations extending to $\omega_c \approx 180\text{--}200\,\mathrm{meV}$, resonance $E_r \approx 10\text{--}11\,\mathrm{meV}$, low-$E$ $\Gamma \sim 2.3\text{--}5\,\mathrm{meV}$ plus higher-$E$ paramagnon weight, and $\kappa/\omega$ broadening with Ce doping giving $\xi/a \sim 2\text{--}6$ at pairing energies).
3. **Added a full parameter sensitivity audit** (`verify.py` Sec. 4A; `SOLUTION.md` Sec. 5A):
   - $\omega_{\mathrm{sf}} = 10 \to 18 \to 30\,\mathrm{meV}$ across all 8 dopings:
     - $x=0.116$ (exp $25.0$): $59.04 \to 84.03 \to 109.59\,\mathrm{K}$
     - $x=0.138$ (exp $20.0$): $17.90 \to 27.10 \to 36.26\,\mathrm{K}$
     - $x=0.149$ (exp $16.0$): **$8.26 \to 13.17 \to 18.12\,\mathrm{K}$**
     - $x=0.159$ (exp $12.0$): $3.14 \to 5.48 \to 7.98\,\mathrm{K}$
     - $x=0.169$ (exp $7.5$): **$0.87 \to 1.80 \to 2.95\,\mathrm{K}$**
     - $x=0.180$ (exp $2.5$): **$0.00 \to 0.00 \to 0.38\,\mathrm{K}$**
   - Fixed $\xi/a \in \{2.0, 3.5, 5.0, 8.0\}$ (at $\omega_{\mathrm{sf}} = 18, \omega_c = 200\,\mathrm{meV}$): $x=0.149 \to [9.52, 13.17, 11.88, 11.41]\,\mathrm{K}$; $x=0.169 \to [1.29, 2.40, 2.04, 1.69]\,\mathrm{K}$; $x=0.180 \to [0.00, 0.37, 0.23, 0.00]\,\mathrm{K}$.
   - Cutoff $\omega_c \in \{100, 200, 300\}\,\mathrm{meV}$ (at $\omega_{\mathrm{sf}} = 18\,\mathrm{meV}$): $x=0.149 \to [9.97, 13.17, 14.49]\,\mathrm{K}$; $x=0.169 \to [1.71, 1.80, 1.66]\,\mathrm{K}$; $x=0.180 \to [0.26, 0.00, 0.00]\,\mathrm{K}$.
4. **Honestly reported the far-overdoped underprediction and its likely physical causes**: Explicitly highlighted the shortfall ($5.48, 1.80, 0.00\,\mathrm{K}$ vs. measured $12.0, 7.5, 2.5\,\mathrm{K}$ at $x=0.159, 0.169, 0.180$) across the entire parameter sweep, noting the high-$T$ equipartition approximation at $40\,\mathrm{K}$ ($k_B T = 3.45\,\mathrm{meV} \ll \hbar\omega_{\mathrm{sf}}$), S2's indirect zero-field $A_1$ scaling for $x > 0.159$, and possible doping-dependent $\omega_{\mathrm{sf}}(x)$.

---

## Additional Verification & Bibliography Fixes

- **Corrected mismatched arXiv titles/authors** discovered by directly checking primary `abs.html` / Crossref metadata for every listed reference:
  - `arXiv:2604.02481` (Park et al. 2026): *Superconductivity and fractionalized magnetic excitations in $\mathrm{CeCoIn_5}$*.
  - `arXiv:2607.11355` (Lu et al. 2026): *Iron-Based Superconductors: A Decade of Materials, Magnetism, and Mechanisms*.
  - `arXiv:2502.11709` (Torkzadeh et al. 2025): *Superconducting and spin-density wave phases probed by scanning tunneling spectroscopy in the organic conductor $(\mathrm{TMTSF})_2\mathrm{ClO_4}$*, Phys. Rev. B **112**, 045107 (2025).
  - `arXiv:2411.12468` (Huang & Lu 2024): *Tracing quasiparticle dynamics and hybridization dynamics in $\mathrm{PuCoGa_5}$*.
  - `arXiv:1807.11427` (Tazai & Kontani 2018): *Fully gapped $s$-wave superconductivity enhanced by magnetic criticality in heavy fermion system*, Phys. Rev. B **98**, 205107 (2018).
  - `arXiv:1211.0240` (Das, Zhu, Graf 2012): *Self-consistent spin-fluctuation spectrum and correlated electronic structure of actinides* (distinguished from their *PRL* **108**, 017001, 2012).
  - `arXiv:cond-mat/0603042` (Bang, Graf, Curro, Balatsky 2006): *The nuclear spin-lattice relaxation rate in the $\mathrm{PuMGa_5}$ materials* (properly separated from Curro et al., *Nature* **434**, 622–625, 2005).
  - `arXiv:1105.3322` (Doiron-Leyraud et al. 2010), `arXiv:0801.4506` (Maier, Poilblanc, Scalapino 2008), `arXiv:1010.0994` (Dhokarh & Chubukov 2011), `arXiv:cond-mat/0609040` (Anderson 2006), `arXiv:cond-mat/9710059` (Emery & Kivelson 1998), and `arXiv:1802.08007` (Dahm & Scalapino, *PRB* **97**, 184504, 2018).
- **Added new primary verified references**: Millis, Sachdev & Varma (*PRB* **37**, 4975–4986, 1988), Maehira et al. (*PRL* **90**, 207007, 2003 & *JPSJ* **72**, 854–864, 2003), Hotta & Ueda (*PRB* **67**, 104518, 2003), Fujita et al. (*PRL* **101**, 107003, 2008 & *JPSJ* **81**, 011007, 2012), Wilson et al. (*PRB* **74**, 144514, 2006), and updated Duffy et al. to published volume/pages *Nature Physics* **22**, 1965–1972 (2026).
- **Tightened wording**: Removed over-strong modifiers (`exact` on model fits, `first-principles`, `definitive`, `provably`) wherever statements rest on model assumptions rather than algebraic proofs.
- **Standalone verification**: `cd /tmp && PYTHONPATH="" python3 -u /workspace/submission/PC-000447/verify.py` exits `0` in `80.95 s` with stdlib + `numpy` + `scipy` only and zero network calls.
