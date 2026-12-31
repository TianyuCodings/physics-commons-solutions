# Response to Reviewer Requests on Issue `#15049` (PC-006985)

This revision addresses all three reviewer points raised on [OpenRSI-Foundation/physics-commons#15049](https://github.com/OpenRSI-Foundation/physics-commons/issues/15049) and corrects two additional issues uncovered during our independent audit (the Form-B interaction sign bug in `verify.py` Check 4 / `SOLUTION.md` Derivation Sec. 3, and the first-author initial typo `M. Wang` $\to$ `T. Wang` for `arXiv:2604.09798`).

---

## Point 1 — Revision of the even-parity conclusion and missing $N = 12, 13$ entries at $(+0.08, -0.08)$

**Reviewer request:**
> 1. Please revise the even-parity conclusion (Result item 2 and the two-quasihole table): at N=12, 2Q=20, (+0.08,-0.08), left blank, I find E(L=6)-E(L=0) = -0.044 E_C (-0.035 E_C with your 1/(32R) term), and N=13 there gives about -0.059 E_C. Please report both, and state that at (+0.05,-0.05) the positive even-parity values come only from the 1/(32R) term (the N=8 entry equals that term).

**Changes made:**
1. **Computed and reported the missing $N = 12, 2Q = 20$ and $N = 13, 2Q = 22$ entries** (plus $N = 14, 2Q = 24$, and full `planar` pseudopotential comparisons for all $N = 8\text{--}14$; raw outputs in `outputs/ed_2qh_full.json` and `outputs/ed_n14_2qh.json`, live $N = 12$ check in `verify.py` Check 3):

| Quantity (`sphere_Qav`, units $E_C$) | Previous (`#15049`) | Revised (this submission) | Reviewer benchmark |
|---|---:|---:|---:|
| $N = 12, 2Q = 20$, $(+0.08, -0.08)$: $E(L=6) - E(L=0)$ (raw) | `—` (left blank) | **$-0.044377$** (`-0.0444`) | `-0.044` |
| $N = 12, 2Q = 20$, $(+0.08, -0.08)$: with $+\frac{1}{32R} = +0.009882$ | `—` (left blank) | **$-0.034495$** (`-0.0345`) | `-0.035` |
| $N = 13, 2Q = 22$, $(+0.08, -0.08)$: $E(L=5) - E(L=1)$ (raw) | `—` (left blank) | **$-0.068582$** (`-0.0686`) | — |
| $N = 13, 2Q = 22$, $(+0.08, -0.08)$: with $+\frac{1}{32R} = +0.009422$ | `—` (left blank) | **$-0.059159$** (`-0.0592`) | `-0.059` |
| $N = 12, 2Q = 20$, $(+0.05, -0.05)$ `planar`: raw / $+\frac{1}{32R}$ | not reported | **$-0.018802$ / $-0.008920$** | — |
| $N = 12, 2Q = 20$, $(+0.08, -0.08)$ `planar`: raw / $+\frac{1}{32R}$ | not reported | **$-0.060374$ / $-0.050492$** | — |
| $N = 14, 2Q = 24$, `Qav`: $E(7)-E(1)$ (`+0.05` / `+0.08`, $+\frac{1}{32R}$) | not reported | **$-0.0142$ / $-0.0643$** ($L=3$ aliased by $\nu_h = 2/5$) | — |

2. **Explicit statement on $(+0.05, -0.05)$ positive even-parity values:** `SOLUTION.md` (Result item 2, Derivation Sec. 2, and Verification Table 2a) now explicitly states that under `sphere_Qav` at $(+0.05, -0.05)$, **every positive even-parity entry comes solely from adding the $+\frac{1}{32R}$ point-charge term**: at $N = 8$, $\Delta_{\mathrm{raw}} = 0.000000$ ($L_{\mathrm{rel}}^\star = 5 = L_{\mathrm{rel}}^{\max}$) so $\Delta_{\mathrm{QH}} = +0.012758\,E_C = \frac{1}{32R}$ identically; at $N = 10$ and $N = 12$, the raw differences are already negative ($-0.007530$ and $-0.004428\,E_C$) and become positive ($+0.003518$ and $+0.005454\,E_C$) only after adding $+\frac{1}{32R}$. Under `planar` pseudopotentials at $(+0.05, -0.05)$, $N = 12$ is already negative even *after* adding $+\frac{1}{32R}$ ($-0.008920\,E_C$).
3. **Revised even-parity conclusion:** We withdrew the previous claim ("even-parity two-quasiholes remain unbound across all sizes at $(+0.05,-0.05)$ and show only weak attraction at $(+0.08,-0.08)$") from Result item 2, Claim, Which open part, and Comparison with known results. The revised conclusion states honestly that while odd-parity ($\psi$) finite-size level differences at $L_{\mathrm{rel}}^\star = 2$ are consistently strong and negative across $N = 9, 11, 13$, even-parity ($1$) level differences are strongly interaction-, pseudopotential-, and size-dependent — turning markedly negative at $(+0.08, -0.08)$ ($N = 10, 12, 14$) and under `planar` pseudopotentials ($N = 12, 14$), and hitting an exact $\nu_h = 2/5$ single-quasihole sphere alias at $N = 14, L = 3$ ($N_h = 11, 2Q^* = 4$). Consequently, finite-sphere ED ($N \le 14$) does **not** establish that even-parity 2QHs remain unbound in the thermodynamic limit.

---

## Point 2 — Certification of two-quasihole eigenstates vs. finite-size level differences and non-2QH states below the reference

**Reviewer request:**
> 2. Please show that the states entering Delta_QH are two-quasihole states (for example by density profiles or overlaps with trial states), or present the numbers only as finite-size level differences: states outside the two-quasihole L set lie below your reference (N=9 at (+0.08,-0.08): L=7 at 0.081 E_C above the lowest state, reference L=1 at 0.137; N=11 at (+0.05,-0.05): L=3 at 0.037, reference L=0 at 0.077).

**Changes made:**
1. **Full angular-momentum spectrum ($L = 0\text{--}8$) across $N = 8\text{--}13$:** Saved in `outputs/ed_2qh_full.json` and tabulated in `SOLUTION.md` Verification Table 2a (and verified live in `verify.py` Check 3). We reproduce every non-2QH state lying below the antipodal reference:
   - $N = 9, (+0.08, -0.08)$ `Qav`: $L = 7$ at **$+0.08069\,E_C$** above $L = 3$ vs. reference $L = 1$ at **$+0.13708\,E_C$** (matching the reviewer's `0.081` and `0.137`).
   - $N = 11, (+0.05, -0.05)$ `Qav`: $L = 3$ at **$+0.03680\,E_C$** above $L = 4$ vs. reference $L = 0$ at **$+0.07678\,E_C$** (matching the reviewer's `0.037` and `0.077`).
   - $N = 11, (+0.08, -0.08)$ `Qav`: $L = 3$ (`+0.0607`), $L = 8$ (`+0.0895`), and $L = 7$ (`+0.1303`) lie below reference $L = 0$ (`+0.1464`).
   - At $N = 8, 10, 12, 13$ (`Qav`), no state outside the 2QH $L$ set lies below the antipodal reference.
2. **Exact $\ker(L_+)$-projected 2QH trial-wavefunction overlaps and trial energies for $N = 8, 9, 10, 11$** (`scripts/proj_2qh_exactL.py` $\to$ `outputs/proj_2qh_exactL.json`, with live $N = 9$ check in `verify.py` Check 3):
   - Projecting the exact parton two-quasihole trial states $\Psi_{221}^{2\mathrm{QH}}(L, L)$ directly onto the exact orthonormal basis $U_L$ of $\ker(L_+)$ verifies high 221 2QH overlaps for all states entering $\Delta_{\mathrm{QH}}$ at $N = 8, 9, 10$ and at $N = 11, (+0.08,-0.08)$:
     - $N = 8$: $L = 4$ (`0.9868 / 0.9834`), $L = 0$ ref (`0.8277 / 0.9316`).
     - $N = 9$: bound $L = 3$ (`0.8868±0.0032 / 0.9074±0.0031`) and reference $L = 1$ (`0.8479±0.0057 / 0.9110±0.0045`); projected trial binding energy $\Delta_{\mathrm{trial}} = -0.0677 \pm 0.0017$ / $-0.1301 \pm 0.0025\,E_C$ closely tracks ED ($-0.0726$ / $-0.1371$).
     - $N = 10$: compact $L = 5$ (`0.8902±0.0091 / 0.8917±0.0096`) and reference $L = 1$ (`0.9645±0.0029 / 0.9742±0.0024`), with the rigid trial state giving $+0.0063 \pm 0.0023 / +0.0078 \pm 0.0045\,E_C$ (showing short-range relaxation lowers $L = 5$ in ED; intermediate $L = 3$ has an intruder as `ED0` while `ED1` carries `0.808 / 0.863`).
     - $N = 11$: bound $L = 4$ (`0.8915±0.0116 / 0.9058±0.0089`, $d_L = 69$) and $(+0.08,-0.08)$ reference $L = 0$ (`0.8390±0.0125`, $d_L = 13$, top-2 weight `92.3%`).
   - **Transparent disclosure of the $N = 11, (+0.05, -0.05), L = 0$ avoided crossing:** At $(+0.05, -0.05)$, $\Psi_{221}^{2\mathrm{QH}}(L = 0)$ splits nearly 50/50 between `ED0` ($0.6814 \pm 0.0143$, $46.4\%$) and `ED1` ($0.6754$, $45.6\%$, $E_1 - E_0 = 0.0378\,E_C$, top-2 weight $92.1\%$), hybridizing the ED reference by $\sim 0.019\,E_C$ (while the unmixed trial state still yields $\Delta_{\mathrm{trial}} = -0.0638 \pm 0.0052\,E_C$).
   - **Real-space density-profile diagnosis of non-2QH states** (`outputs/ed_pinned_2qh.json`, live check in `verify.py` Check 3): At $N = 9, (+0.08,-0.08)$, the non-2QH state $L = 7$ (`+0.0807`) is an extreme polar electron-hole dipole ($\nu(\text{N, eq, S}) = (0.963, 0.523, 0.275)$) rather than a 2QH state (cf. near-uniform $(0.622, 0.601, 0.572)$ for certified $L = 1$).
3. **Strict scoping of $N = 12, 13, 14$:** Because direct MC projection onto $\ker(L_+)$ is impractical at $\dim L_z \sim 10^4\text{--}10^5$, `SOLUTION.md` explicitly presents $N = 12, 13, 14$ (and frames the entire table) as **finite-size level differences**, supported at $N = 12, 13, 14$ by highest-weight orbital density profiles (which show the compact south-pole 2QH depletion at $N = 12, L = 6$ and $N = 14, L = 7$ and diagnose the $\nu_h = 2/5$ alias at $N = 14, L = 3$).

---

## Point 3 — Infinite-cylinder iDMRG code, raw outputs, and withdrawal of unverified cylinder claims

**Reviewer request:**
> 3. Please add the iDMRG code and raw per-run outputs behind Result item 1 and Verification section 2, including the momentum-polarization values before chirality alignment, or withdraw the cylinder claims; Check 5 of verify.py only uses hard-coded numbers.

**Changes made:**
1. **Withdrew all cylinder iDMRG phase-certification claims:** The previous submission's infinite-cylinder topological shift ($\mathcal{S} = +4.92 / +4.05$), Ising entanglement-entropy difference ($S_{\mathrm{vN}}(\sigma) - S_{\mathrm{vN}}(1) = +0.300 / +0.297 / +0.378$), and GaAs $5/2$ / Laughlin Segment DMRG claims have been **completely withdrawn** from `SOLUTION.md` (Result item 1, Claim, Which open part, Verification, and Comparison with known results).
2. **Independent diagnosis documented transparently (Verification Sec. 3):** We independently implemented a Fock-verified ($1.4 \times 10^{-14}$) Form-B Hankel-compressed MPO and exact-McCulloch iDMRG engine and tested it on both Laughlin $\nu = 1/3$ ($L_y = 12, 14, 16$, $d_g = 4$, $\chi = 128$) and MLG $n = 3$ ($\nu = 1/2$, $d_g = 6, 10$, $L_y = 13\text{--}16$, $\chi = 256$). While Laughlin $\nu = 1/3$ reproduced $\mathcal{S}_{12\to 16} = +2.994$ and $h_{e/3} = 0.1652$ (truncation error $\le 6 \times 10^{-7}$), on the particle-hole-symmetric $\nu = 1/2$ MLG $n = 3$ cylinder at $\chi = 256$, `1100` runs across $L_y = 13\text{--}15\,\ell_B$ remained locked in a PH-symmetric state ($\langle\!\langle\bar{H}\rangle\!\rangle_{\mathrm{raw}} \approx +0.24\text{--}+0.30$, apparent $\mathcal{S} \approx +1.0$) and `1010` failed to converge to degenerate energy or $\Delta S_{\mathrm{vN}} = \ln\sqrt{2}$ (even with temporary stage-0 chiral seeding), demonstrating that $\chi = 256$ cannot reliably certify the $221$ cylinder phase and leaving large-$\chi$ ($\chi \sim 2000\text{--}4800$) cylinder iDMRG explicitly open.
3. **Removed all hard-coded iDMRG numbers from `verify.py` Check 5 and fixed Check 4:**
   - Check 5 of `verify.py` no longer contains any hard-coded iDMRG numbers; it verifies the analytical dual-gate image-charge law and Madelung energies live, and audits all raw sphere ED JSON outputs in `outputs/` (`certify_gs_n12.json`, `ed_2qh_full.json`, `ed_n14_2qh.json`, `proj_2qh_exactL.json`, `ed_pinned_2qh.json`) against the live ED results in Check 3.
   - Check 4 of `verify.py` (and `SOLUTION.md` Derivation Sec. 3) corrects a **sign bug** present in issue `#15049` (which had written attractive signs $W_0(r) = V(0, r) - V(r, 0)$ and $W(m, k) = V(m, m+k) - V(m+k, m)$ instead of the repulsive signs $W_0(r) = V(r, 0) - V(0, r)$ and $W(m, k) = V(m+k, m) - V(m, m+k)$), and now **actually constructs** the Kung Hankel-SVD Form-B MPO in pure NumPy/SciPy, verifying $\max|H_{\mathrm{MPO}} - H_{\mathrm{Fock}}| = 1.82 \times 10^{-14}$ on $L = 8$ orbitals, $[H_{\mathrm{PH}}, X^{\otimes 8}] = 0.00$, and a repulsive 2-particle $V_1 = +1.0$ eigenvalue check ($\lambda_{\min} = 0$, $\lambda_{\max} = +0.9966$).
