# Revision Summary for PC-4262 (Issue #11931)

**Suggested revised issue title:**
`[PC-4262] Partial result: Sampled modulated loop-current textures in Emery and Varma models do not reach the 35–75 meV antinodal pseudogap scale`
*(Replacing previous title: `[PC-4262] Solution: Modulated loop-current supercells in Emery and Varma models do not open an antinodal pseudogap; neutron signal a companion order`)*

---

## Point-by-Point Response to Reviewers' Requests

### Request 1: Narrow headline, qualify overbroad statements, and report/discuss all counter-rows

1. **Narrowed headline and `## Result` claim**:
   - *Old wording*: Claimed unqualifiedly that "spatial modulation of $\Theta_{II}$ orbital loop currents does not causally open the observed $35\text{--}75\text{ meV}$ antinodal cuprate pseudogap while preserving gapless nodal Fermi arcs", that there is "zero antinodal pseudogap", and that "no texture produces an antinodal pseudogap while preserving nodal arcs".
   - *New wording*: Strictly narrowed to what the computations establish: across all 58 deterministic $p=0.12$ three-band supercell runs (plus disordered $10\times 10$ ensembles and targeted $p=0.08, 0.15$ sensitivity checks) in `Emery_D2` and `Weber14_Cu4s` and Varma's one-band supercell (`1903.04699`), **none of the sampled textures reaches the observed underdoped cuprate antinodal pseudogap scale of $35\text{--}75\text{ meV}$** (maximum bare $Z=1$ antinodal gap across all sampled $p=0.12$ runs is **$29.0\text{ meV}$** at `Emery_D2 Fock r/t=0.50 P=4`, and **$17.0\text{--}23.0\text{ meV}$** bare / **$5.8\text{--}10.1\text{ meV}$** after ARPES bandwidth renormalization $Z_{\rm ARPES}$ in the antinode-selective $P=4$ rows).

2. **Qualified both overbroad anisotropy statements**:
   - *Old wording*: Claimed unconditionally that "no texture produces an antinodal pseudogap while preserving nodal arcs" and that "modulation suppresses or gaps the node far more strongly than the antinode".
   - *New wording*: Explicitly separates three regimes in `## Result` item 3, `## Derivation` Sec. 3, and Table 3A:
     - *Nearly ungapped `pp` regime*: $\Delta_{\rm AN} = 0\text{--}4\text{ meV}$ in `Emery_D2` and $0\text{--}9\text{ meV}$ in `Weber14_Cu4s` ($A_{\rm AN}(0)/A_{\max} = 0.852\text{--}1.000$), noting also mild weight-only antinodal preference in some `Weber14_Cu4s` `pp` rows (e.g., $P=4$ `pp` $\Phi=1.20$: $\Delta_{\rm AN}=9.0\text{ meV}, A_{\rm AN}/A_0=0.473$ vs $\Delta_{\rm N}=1.0\text{ meV}, A_{\rm N}/A_0=0.539$).
     - *Node-dominated suppression regime*: Varma Eq. (14) ($1.73\times\text{--}5.30\times$ larger nodal matrix elements), short-period $P=1,2$ `dp`/Fock vortices ($\Delta_{\rm N}=147\text{--}250\text{ meV}$ vs $\Delta_{\rm AN}=0\text{--}6\text{ meV}$), `Emery_D2` $P=1$ `pp` at $\Phi=1.20$ ($\Delta_{\rm N}=67.0\text{ meV}$ vs $\Delta_{\rm AN}=1.0\text{ meV}$), `Emery_D2` $P=4$ `dp` at $\Phi=0.80, 1.20$ ($\Delta_{\rm N}=22.0, 106.0\text{ meV}$ vs $\Delta_{\rm AN}=4.0, 11.0\text{ meV}$), and disordered $10\times 10$ ensembles at $\Phi=0.80$ ($A_{\rm N}/A_0=0.408$ vs $A_{\rm AN}/A_0=0.640$).
     - *Antinode-selective $P=4$ `dp`/Fock counter-rows (below $35\text{ meV}$)*: Explicitly acknowledges that specific $P=4$ ($8\times 8$) runs in `dp` and Fock coupling **do** deplete the antinode more strongly than the node while keeping the nodal gap small ($0\text{--}6\text{ meV}$).

3. **Explicit reporting and physical analysis of EVERY counter-row** (in `## Result`, `## Derivation` Sec. 3, Tables 3A–3B, and `verify.py` Pillar 3D):
   - **`Emery_D2` True Vortex $P=4$ ($8\times 8$) `dp` at $\Phi=0.40$** ($M_c^{\rm eff}=0.0228\,\mu_B$): $\Delta_{\rm AN} = 23.0\text{ meV}$ ($A_{\rm AN}/A_0 = 0.317$, $A_{\rm AN}(0)/A_{\max} = 0.446$, $\omega_{\rm peak}(k_G)=+24.0\text{ meV}$; $Z_{\rm ARPES}\Delta_{\rm AN}=7.8\text{ meV}$) vs $\Delta_{\rm N} = 3.0\text{ meV}$ ($A_{\rm N}/A_0 = 0.623$, $A_{\rm N}(0)/A_{\max} = 0.976$).
   - **`Weber14_Cu4s` True Vortex $P=4$ ($8\times 8$) `dp` at $\Phi=1.20$** ($M_c^{\rm eff}=0.0254\,\mu_B$): $\Delta_{\rm AN} = 21.0\text{ meV}$ ($A_{\rm AN}/A_0 = 0.277$, $A_{\rm AN}(0)/A_{\max} = 0.722$, $\omega_{\rm peak}(k_G)=-21.0\text{ meV}$; $Z_{\rm ARPES}\Delta_{\rm AN}=10.1\text{ meV}$) vs $\Delta_{\rm N} = 0.0\text{ meV}$ ($A_{\rm N}/A_0 = 0.294$, $A_{\rm N}(0)/A_{\max} = 0.994$).
   - **`Emery_D2` Fock $r/t=0.20$ True Vortex $P=4$ ($8\times 8$)** ($M_c^{\rm eff}=0.0342\,\mu_B$): $\Delta_{\rm AN} = 17.0\text{ meV}$ ($A_{\rm AN}/A_0 = 0.431$, $A_{\rm AN}(0)/A_{\max} = 0.818$, $\omega_{\rm peak}(k_G)=+48.0\text{ meV}$; $Z_{\rm ARPES}\Delta_{\rm AN}=5.8\text{ meV}$) vs $\Delta_{\rm N} = 6.0\text{ meV}$ ($A_{\rm N}/A_0 = 0.673$, $A_{\rm N}(0)/A_{\max} = 0.920$).
   - **`Emery_D2` Fock $r/t=0.50$ True Vortex $P=4$ ($8\times 8$)** ($M_c^{\rm eff}=0.0774\,\mu_B$): $\Delta_{\rm AN} = 29.0\text{ meV}$ ($A_{\rm AN}/A_0 = 0.147$, $A_{\rm AN}(0)/A_{\max} = 0.317$, $\omega_{\rm peak}(k_G)=+30.0\text{ meV}$; $Z_{\rm ARPES}\Delta_{\rm AN}=9.8\text{ meV}$) vs $\Delta_{\rm N} = 6.0\text{ meV}$ ($A_{\rm N}/A_0 = 0.100$, $A_{\rm N}(0)/A_{\max} = 0.910$; nodal zero-energy weight is suppressed even below antinodal weight).
   - **Microscopic explanation added in `SOLUTION.md` and verified in `verify.py` Pillar 3A & 3D**: Extended the Inter-Cell Curl–Flux audit to $P=4$ ($8\times 8$), showing that tangential vortices carry **$\pm 2\Phi$ flux along every domain wall** and **$\pm 4\Phi$ at every vortex core**, placed on $\mathrm{Cu_4O_4}$ plaquettes in `dp`/Fock (versus $\mathrm{O}_4$ diamonds in `pp`). Added Pillar 3D checking exact $\mathrm{AN}_x=\mathrm{AN}_y$ and $\mathrm{N}_+=\mathrm{N}_-$ symmetry, ARPES $Z$-renormalization ($5.8\text{--}10.1\text{ meV}$), the non-monotonic $\Phi$-scan of `Emery_D2 dp P=4` (`4.0, 20.0, 23.0, 16.0, 10.0, 4.0, 19.0, 11.0 meV` for $\Phi=0.20\to 1.20$), and doping sensitivity at $p=0.08, 0.15$ (all $<35\text{ meV}$, max $33.0\text{ meV}$ bare / $11.2\text{ meV}$ renormalized at $p=0.08$, collapsing to $1\text{--}3\text{ meV}$ at $p=0.15$ in three of four rows).

---

### Request 2: Companion-order interpretation, drop "rigorously resolve branch (1)", and state exact scope limitations & Hg1201-UD55 bound

1. **Companion-order reading framed as an interpretation**:
   - *Old wording*: Stated that our obstructions "establish that the near-$\mathbf{q}=0$... signal must be an ancillary or fluctuating companion", "quantitatively constrain the magnetic signal to a fluctuating... companion channel", and "cannot be the direct band-theory cause... must arise as a fluctuating/ancillary companion order".
   - *New wording*: Consistently presented across `## Result`, `## Which open part`, `## Derivation` Sec. 5, and `## Comparison with known results` as a **physically motivated companion-order interpretation** consistent with the sampled model constraints, NMR bounds, and neutron data—explicitly distinguished from an established proof.

2. **Dropped the claim to "rigorously resolve branch (1)"**:
   - *Old wording* (`## Which open part`): "we rigorously resolve branch (1) in the negative".
   - *New wording* (`## Which open part`): Dropped entirely; replaced by an explicit separation between what is established here (exact refutation of `1903.04699`, exact three-band calibrations/Curl–Flux/Squires/Biot-Savart/selection-rule identities, and spectral-unfolding results across our finite sampled texture set) and what remains open—explicitly noting that **branch (1) is not exhaustively settled in full generality**.

3. **Explicitly stated all three reviewer-noted limitations**:
   - *(a) Finite texture sample with imposed fluxes at $p=0.12$*: Stated explicitly in `## Result`, `## Which open part`, and `## Comparison with known results` that the supercell calculations test a finite set of textures with imposed classical Peierls/Fock fields primarily at $p=0.12$ (with targeted sensitivity checks at $p=0.08, 0.15$), not an exhaustive self-consistent many-body calculation.
   - *(b) Pair-breaking test scope*: Relabeled Pillar 5 and `## Derivation` Sec. 5 explicitly to **"Static $(\mathbf{k},-\mathbf{k})$ $d$-Wave Pair-Breaking Constraint"**, noting explicitly that the $2\times 2$ Nambu–Bogoliubov test covers only a static zero-momentum $(\mathbf{k},-\mathbf{k})$ $d$-wave pairing gap ($\Delta_0 = 55\text{ meV}$) and does not cover finite-momentum PDW, density-wave, or strong-coupling Mott/AF gap mechanisms.
   - *(c) Exact Hg1201-UD55 (`arXiv:2412.03524`) upper bound & author fix*: Replaced all mentions of "empirical absence" / "decoupling" with the exact experimental statement from Z. W. Anderson et al. (`2412.03524`, p. 5 & Fig. 5b): the ILL D7 measurement on Hg1201-UD55 ($p\approx 0.064$, $T^*\sim 370\text{ K}$) places an **upper bound of $1.7\text{ mbarn}$** on $\mathbf{q}=0$ scattering at $(1,0,0)$—markedly smaller than the $\sim 13\text{ mbarn}$ signal in Hg1201-UD71, but **comparable to the $\sim 1.7\text{ mbarn}$ $\mathbf{q}=0$ signal previously reported near optimal doping in Hg1201-OP95 on the 4F1 triple-axis spectrometer** (which likewise falls below D7's detection limit)—and therefore does **not** demonstrate an absence of IUC magnetism. Also corrected the first-author initials in `## Sources` #17 from `C. R. Anderson` to `Z. W. Anderson`.

---

## Verification Script Changes (`verify.py`)

- Preserved all Pillars 1–5 computations and verified exact numerical agreement with `prev_verify_out.txt`.
- Extended Pillar 3A to audit `True Vortex P=4 (8x8)` and print the full set of inter-cell flux values ($0, 2\Phi, 4\Phi$), documenting both domain-wall ($\pm 2\Phi$) and vortex-core ($\pm 4\Phi$) fluxes.
- Added global $p=0.12$ assertion (`assert rAN["min_gap_meV"] < 35.0` across all 58 deterministic runs, confirming `max Delta_AN = 29.0 meV`) and printed `A0/Amax` for all Fock runs in Pillar 3C.
- Added **Pillar 3D**: explicit audit of all four $P=4$ `dp`/Fock counter-rows (`AN_x=AN_y`, `N+=N-`, bare vs $Z_{\rm ARPES}\Delta_{\rm AN}$, peak energy $\omega_{\rm peak}(k_G)$, doping sensitivity at $p=0.08, 0.15$, and the 8-point $\Phi$-scan of `Emery_D2 dp P=4`).
- Updated Pillar 5 header to explicitly scope it to a static $(\mathbf{k},-\mathbf{k})$ $d$-wave pairing gap.
- Verified clean execution under `python3 -W error /workspace/submission/PC-004262/verify.py` (exit code `0`, wall time **30.12 s**).
