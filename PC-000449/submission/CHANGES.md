# Summary of Changes Addressing Issue #11866 Review Requests

Every numbered reviewer request on GitHub issue #11866 has been addressed in full in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct the $Fmmm$ mixing claim and drop "no hand-tuned parameters"

**Reviewer request:**
> Please correct the Fmmm mixing claim: the 23-65% B2g weight at bare strain (eta=0.05) is obtained only after moving the crystal field from the published 0.367 eV (Luo) to 0.320 eV and from 0.222 eV (Xia) to 0.295 eV, whereas at the unmodified values, including the Jiang models at 14.1-40 GPa, your code gives mixing of under 1% at eta=0.05 and about 2% or less at eta=0.10, so the summary should lead with this, present large mixing as conditional on fine-tuning to the crossover, and drop the statement that no parameters are hand-tuned.

**Changes made:**
1. **Lead with unmodified published crystal fields (`SOLUTION.md` Result item 3, Verification item 5, Comparison; `verify.py` Section 5a):**
   - Added explicit verification across **all 7 $Fmmm$-regime Jiang *et al.* pressures ($14.1\text{–}40.0\text{ GPa}$)** at $U=1.15\text{ eV}$ (plus $U=0.88U_c$ and $U=1.22\text{ eV}$ at $19.7\text{ GPa}$), **unmodified Luo ($\Delta=0.367\text{ eV}$)**, and **unmodified Xia 3NN ($\Delta=0.222\text{ eV}$)** at both $\eta_{B_{2g}} = 0.05$ and $\eta_{B_{2g}} = 0.10$.
   - **Old claim:** Highlighted $W_{B_{2g}} = 22.7\%\text{–}65.4\%$ at bare strain $\eta_{B_{2g}} = 0.05$ as the main $Fmmm$ mixing result.
   - **New headline result:** At **all unmodified published crystal fields**, minority $C_{4v}$ mixing weight is **strictly $< 0.6\%$ ($0.04\%\text{–}0.57\%$) at bare strain $\eta_{B_{2g}} = 0.05$** and **$\le 2.11\%$ ($0.14\%\text{–}2.11\%$) at $\eta_{B_{2g}} = 0.10$**:
     - Jiang $14.1\text{–}40.0\text{ GPa}$ ($U=1.15\text{ eV}$): $W_{B_{2g}} = 0.09\%\text{–}0.44\%$ at $\eta=0.05$, $0.34\%\text{–}1.64\%$ at $\eta=0.10$ ($0.06\%\text{–}0.27\%$ / $0.23\%\text{–}1.03\%$ at $U=0.88U_c$; $0.21\%$ / $0.80\%$ at $19.7\text{ GPa}, U=1.22\text{ eV}$).
     - Unmodified Luo ($\Delta=0.367\text{ eV}, U=1.20\text{ eV}$): $W_{B_{2g}} = 0.57\%$ at $\eta=0.05$, $2.11\%$ at $\eta=0.10$.
     - Unmodified Xia 3NN ($\Delta=0.222\text{ eV}, U=1.20\text{–}1.25\text{ eV}$, $d_{xy}$-leading): minority $W_{A_{1g}} = 0.04\%$ at $\eta=0.05$, $0.14\%\text{–}0.16\%$ at $\eta=0.10$.
2. **Present large mixing strictly as a conditional fine-tuning result with quantified window widths (`SOLUTION.md` Result item 3, Derivation Sec. 3, Verification item 5; `verify.py` Section 5b):**
   - Explicitly report that $22.7\%\text{–}65.4\%$ mixing at $\eta=0.05$ occurs **only after shifting $\Delta$** into a narrow crossover window around $\Delta_c$, located $43\text{–}71\text{ meV}$ away from the unmodified published crystal fields:
     - Luo ($U=1.20\text{ eV}$): $\Delta_c = 0.3243\text{ eV}$ ($-42.7\text{ meV}$ from published $0.367\text{ eV}$); $\ge 10\%$ minority weight spans only $31.3\text{ meV}$ ($\Delta \in [0.305, 0.336]\text{ eV}$) at $\eta=0.05$ and $55.9\text{ meV}$ at $\eta=0.10$ ($\ge 20\%$: $16.8\text{ meV}$ at $\eta=0.05$, $33.9\text{ meV}$ at $\eta=0.10$).
     - Xia 3NN ($U=1.20\text{ eV}$): $\Delta_c = 0.2927\text{ eV}$ ($+70.7\text{ meV}$ from published $0.222\text{ eV}$); $\ge 10\%$ minority weight spans only $10.7\text{ meV}$ ($\Delta \in [0.287, 0.298]\text{ eV}$) at $\eta=0.05$ and $22.0\text{ meV}$ at $\eta=0.10$ ($\ge 20\%$: $6.1\text{ meV}$ at $\eta=0.05$, $11.8\text{ meV}$ at $\eta=0.10$).
     - Jiang $19.7\text{ GPa}$ ($U=1.22\text{ eV}$): $\Delta_c \approx 0.2681\text{ eV}$ ($-67.9\text{ meV}$ from published $0.336\text{ eV}$).
   - Derived the analytical window-width formula $\delta\Delta_{10\%} \approx \frac{16|g_{\text{mix}}\eta_{B_{2g}}|}{3\alpha_\Delta}$ explaining quantitatively why unmodified models sit far outside the mixing window.
3. **Dropped "without hand-tuned parameters":** Completely removed the statement `"directly without hand-tuned parameters"` from `SOLUTION.md` (Derivation Sec. 1) and explicitly separated unmodified published DFT-Wannier parameterizations from parameter-sensitivity sweeps ($\Delta$, $|t_\perp^z|$, $V_\perp$, $\eta_{B_{2g}}$).

---

## Request 2: Withdraw/qualify the Andreev "reconciliation" and report the true $c$-axis peak ratio ($2.5$ vs. $3.8$)

**Reviewer request:**
> Please withdraw or clearly qualify the 'reconciliation' of the Andreev experiments, because the case with a [100] zero-bias peak uses a shifted crystal field (0.310 eV) and eta=0.10 (about twice your bare-strain estimate), and the quoted gap ratio 3.4 is max(beta)/mean(alpha) while the computed c-axis peaks at 0.40 and 1.00 give a ratio of 2.5, compared with the experimental 3.8.

**Changes made:**
1. **Withdrew the "reconciliation" claim (`SOLUTION.md` Result item 4, Which open part, Comparison):**
   - Explicitly state that static RPA + 3-pocket BTK on unmodified DFT-Wannier models **does not reconcile** Guo *et al.* (Nat. Commun. 16, 10838, 2025) and Cao *et al.* (arXiv:2509.12606).
2. **Evaluated and reported BTK spectra on ALL unmodified models alongside tuned cases (`verify.py` Section 6; `SOLUTION.md` Result item 4, Verification item 6):**
   - **Unmodified $s_\pm$-leading models** (Jiang $19.7\text{ GPa}$, $\Delta=0.336\text{ eV}$; Luo $\Delta=0.367\text{ eV}$) produce **no $[100]_T$ ZBCP** at $\eta = 0, 0.05,$ or $0.10$ ($\sigma(0)=0.25\text{–}0.29$, $f_{\text{ABS}} \le 6.4\%$).
   - **Tuned crossover cases** producing a $[100]_T$ ZBCP are explicitly labeled as shifted crystal-field cases: Luo shifted to $\Delta=0.310\text{ eV}$ with $\eta=0.10$ ($\approx 2\times$ bare strain; $\sigma(0)=2.98$, $[110]_T/[1\bar{1}0]_T$ splitting $1.89\times$, $c$-axis peak ratio $1.90$) and Luo shifted to $\Delta=0.320\text{ eV}$ with $\eta=0.05$ ($\sigma(0)=2.56$, $1.92\times$ splitting, $c$-axis peak ratio $1.90$). Unmodified Xia 3NN ($\Delta=0.222\text{ eV}, \eta=0\text{–}0.10$) yields a $[100]_T$ ZBCP ($\sigma(0)=5.01\text{–}5.26$) with nearly symmetric $[110]_T/[1\bar{1}0]_T$ gap edges ($<4\%$ asymmetry).
3. **Corrected and distinguished the $c$-axis peak ratio vs. bare pocket-gap ratio (`SOLUTION.md` Result item 4, Verification item 6; `verify.py` Section 6):**
   - **Old presentation:** Quoted $\Delta_\beta^{\max}/\Delta_\alpha^{\text{mean}} \approx 3.4$ alongside Guo *et al.*'s $23/6 = 3.83$ without highlighting the actual $c$-axis peak ratio.
   - **New presentation:** Leads with the **actual computed $c$-axis BTK coherence peak ratio**: **$2.50$** (uniform, peaks at $0.40$ and $1.00$) and **$2.44$** ($d_{z^2}$-weighted, peaks at $0.41$ and $1.00$) in unmodified Jiang $19.7\text{ GPa}$, and **$2.70\text{–}2.78$** (peaks at $0.36\text{–}0.37$ and $1.00$) in unmodified Luo — all distinctly smaller than Guo *et al.*'s experimental $3.83$. Explicitly explains that the larger bare pocket ratio $\max|\Delta_\beta|/\mathrm{mean}|\Delta_\alpha| = 3.41\text{–}3.42$ (Jiang) or $3.94\text{–}4.01$ (Luo) is **not** resolved as a separate $c$-axis coherence peak because the $\alpha$ pocket contributes only $15.6\%\text{–}16.9\%$ of total DOS ($5.2\%\text{–}5.8\%$ of $d_{z^2}$ DOS) compared to $53.8\%\text{–}55.5\%$ on $\gamma$, so $\alpha$ merges into the low-bias shoulder of the $\gamma$ peak at $\Gamma = 0.05\Delta_{\max}$.
   - Reframed Section 6 strictly as a theoretical 4-way Laue-indexed in-plane experimental discriminator.

---

## Request 3: Narrow priority statements and compare with Zhang *et al.* (`arXiv:2307.15276`) and Braz *et al.* (`arXiv:2609.05185`)

**Reviewer request:**
> Please narrow the priority statements ('first microscopic RPA solution' in Fmmm, and all earlier studies being tetragonal), since Zhang et al. (arXiv:2307.15276) already report RPA for the Fmmm phase (with a nearest-neighbour model) and Braz et al. (arXiv:2609.05185, not cited) do DFT+RPA on an orthorhombic Fmmm structure; state instead what you add, namely the explicit diagonal-hopping anisotropy and its effect on s+-/dxy mixing, and compare with these works.

**Changes made:**
1. **Removed all overbroad priority claims (`SOLUTION.md` Result item 3, Which open part, Comparison; `verify.py` Section 5 header):**
   - Deleted `"First microscopic RPA solution in the experimentally established orthorhombic Fmmm (D_2h) phase"` and `"All previous bilayer tight-binding RPA/FRG/CPMC studies imposed tetragonal D_4h (C_4v) symmetry"`.
2. **Downloaded, read, cited, and compared quantitatively with prior $Fmmm$-structure studies (`SOLUTION.md` Sources, Which open part, Derivation, Comparison):**
   - **Zhang *et al.* (Nat. Commun. 15, 2470, 2024; `arXiv:2307.15276`):** Credited for performing DFT+Wannier+RPA explicitly for the $Fmmm$ phase ($0\text{–}50\text{ GPa}$). Explained clearly that because their tight-binding model keeps only NN hoppings ($|t_{\vec{x}}|=|t_{\vec{y}}|$ along equal-length NN Ni–O–Ni bonds in $Fmmm$), it omits diagonal NNN hopping splitting $t_2^{(1,1)} \neq t_2^{(1,-1)}$ and thus retains effective $D_{4h}$ symmetry in the RPA kernel.
   - **Braz *et al.* (`arXiv:2609.05185`, Sept. 2026):** Newly added to `Sources` (#2) and compared in detail: DFT+mRPA on a VASP-relaxed orthorhombic $Fmmm$ structure at $29.5\text{ GPa}$ (orthorhombicity $<1\%$), contrasting full-spectrum $\text{O}\mathbb{P}\text{roj}$ ($n=2.5$ per Ni, $U_c=2.47\text{ eV}$, $\mathbf{Q}=\mathbf{X}/2$, $s^\pm$ stabilized by Ni–O hybridization) with an 8-cell Wannier90 model ($n_W=1.5$, $U_c^W=1.17\text{ eV}$, $\mathbf{Q}_W\sim\mathbf{M}/2$, $d_{x^2-y^2}$), without isolating diagonal-hopping anisotropy $\eta_{B_{2g}}$ or quantifying $D_{4h}\downarrow D_{2h}'(Fmmm)$ $s_\pm\text{–}d_{xy}$ mixing (and testing forced $I4/mmm$ symmetrization in Supp. Note S1 against numerical wavefunction asymmetry).
   - **Additional $Fmmm$ & interlayer-interaction literature verified and credited:** Lechermann *et al.* (PRB 2023, `arXiv:2306.05121`), Heier *et al.* (PRB 2024, `arXiv:2312.04401`), Bötzel *et al.* (`arXiv:2606.23022`, 2026, crediting their even/odd susceptibility decomposition $\chi^{e/o}=\chi_\parallel\pm\chi_\perp$ and orthorhombicity-SDW analysis), and Braz, Martins, & Dias da Silva (PRR 7, 033023, 2025, `arXiv:2502.08425`, crediting their numerical $U_\perp$-driven $s_\pm \to d_{xy}$ transition while positioning our algebraic $\langle v_{d_{xy}}|K_{V_\perp}|v_{d_{xy}}\rangle \equiv 0$ proof as its analytical underpinning).
3. **Precisely stated what this work adds:**
   - Explicit incorporation of $Fmmm$ diagonal NNN hopping anisotropy $\eta_{B_{2g}}$, the exact $D_{4h}\downarrow D_{2h}'(Fmmm)$ pairing subduction ($W_{B_{1g}} < 10^{-10}$), avoided-crossing coupling $g_{\text{mix}}$, and the quantitative result that mixing stays $<0.6\%$ ($\eta=0.05$) / $\le 2.11\%$ ($\eta=0.10$) at unmodified published crystal fields while requiring narrow $11\text{–}31\text{ meV}$ fine-tuning around $\Delta_c$ for $\ge 10\%$ mixing.
   - Exact mirror-parity ($q_z=\pi$ vs. $q_z=0$) and 5-block orbital pairing-kernel decomposition across all 12 pressures of Jiang *et al.* Table II ($14.1\text{–}90.0\text{ GPa}$), plus exact algebraic immunity of $B_{2g}(d_{xy})$ to bare vertical $V_\perp$.
   - Microscopic 3-pocket directional BTK diagnostic benchmarks across unmodified and crossover RPA eigenstates.
