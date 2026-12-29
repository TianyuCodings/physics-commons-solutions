# Revision Summary for PC-001782 (Addressing Issue #11671 Review Requests)

This revision addresses every technical point raised by the reviewer in Comment 2 of Issue #11671 (`pc-intake:revision-1`), updates every dependent theorem, table, formula, and numerical check across `SOLUTION.md` and `verify.py`, and verifies all results cleanly from scratch.

---

## Request 1: Dual-Cell Geometry of BCC and Diamond (Removal + 3D Voronoi Polyhedron Auditor + All Dependent Updates)

### What the reviewer pointed out
- Assumed space-filling dual cells with one perpendicular-bisector face per nearest-neighbor (NN) edge do **not** exist for 8-valent `BCC` or 4-valent `DIAMOND`.
- With cubic lattice constant $a = 1$, the NN bisector planes bound volumes $0.5625$ (`BCC`) and $0.140625$ (`DIAMOND`) against true cell volumes $0.5$ and $0.125$.
- The true Voronoi cells have 14 faces (`BCC`, truncated octahedron) and 16 faces (`DIAMOND`, triakis truncated tetrahedron), with NN hexagonal face area $3\sqrt{3}/16 \approx 0.32476$ rather than the erroneous $\sqrt{3}/4 \approx 0.43301$ set by formula `6.0 * vol_unit / (z * nn_dist)` on line 147 of the previous `verify.py`.
- Requested removing `BCC` and `DIAMOND` (or redoing their dual geometry with the extra faces accounted for) and updating every dependent statement (`1/48` and `1/96` volume normalizations, $\sqrt{2}$ raw-AL overestimate, area-gap ratios $g_\gamma$, bounce densities, $\Lambda_{\mathrm{eff}}$, low-density $c_\rho$, and fluctuation coefficients).

### How we addressed Request 1
1. **Replaced formula-assumed face areas with an explicit 3D Voronoi polyhedron auditor in `verify.py`:**
   - Removed the formula `A_face = 6.0 * vol_unit / (z * nn_dist)` from `build_lattice`.
   - Implemented `polyhedron_from_bisectors` and `audit_voronoi_geometry` using `scipy.spatial.HalfspaceIntersection` and `scipy.spatial.ConvexHull`, which construct **both** the NN-only bisector polyhedron and the true multi-shell 3D Voronoi cell directly from lattice coordinates, computing exact polyhedron volumes, vertex counts, face counts, polygon areas, outward normals, and face centroids.
   - `build_lattice` now enforces `n_faces_vor == z_nn`, `|vol_vor - V_cell| < 1e-13`, `|vol_nn - V_cell| < 1e-13`, exact outward-normal-to-edge correspondence, and the exact single-cell centroid divergence theorem $\sum_f A_f (\bar{x}_f - v)^a \hat{n}_f^b = V_{\mathrm{cell}}\delta^{ab}$ before accepting any lattice, taking `A_face` directly from the 3D Voronoi polygon vertices.
   - Also corrected the Section 2 derivation of $\sum_f \ell_f A_f = 6 V_{\mathrm{cell}}$ to use the exact single-cell face-centroid divergence theorem and perpendicular-bisector pyramid volume sum $V_{\mathrm{cell}} = \frac{1}{3}\sum_f (\ell_f/2) A_f$, noting that the midpoint tensor $\frac{1}{2}\sum_f \ell_f A_f \hat{u}_f^a \hat{u}_f^b$ equals $V_{\mathrm{cell}}\delta^{ab}$ only at locally cubic vertices (`SC`, `FCC`) or after unit-cell averaging (`PYRO`, `PERM`).

2. **Reproduced the exact 3D Voronoi obstruction and excluded 8-valent `BCC` and 4-valent `DIAMOND`:**
   - In `verify.py` (Theorem 1 exclusion audit), we reproduce every number cited by the reviewer and verify why both lattices fail the uniform-edge 1-face-per-edge Voronoi-dual criterion:
     - **`BCC` ($a = 1, V_{\mathrm{cell}} = 0.5$):** 8 NN bisector planes ($\ell_{\mathrm{NN}} = \sqrt{3}/2$) bound a regular octahedron of volume $9/16 = 0.5625$ ($9/8\times$ excess). The true Voronoi cell is the 14-face truncated octahedron ($24$ vertices, exact volume $0.5$) with 8 hexagonal NN faces of area $3\sqrt{3}/16 \approx 0.32475953$ (not $0.43301270$) plus 6 square NNN faces ($\ell_{\mathrm{NNN}} = 1$, area $1/8 = 0.125$). Including all 14 Voronoi faces breaks uniform edge length / edge transitivity and shifts the Ashtekar–Lewandowski normalization from $48$ to $1/\kappa_v = 381/8 = 47.625$.
     - **`DIAMOND` ($a = 1, V_{\mathrm{cell}} = 0.125$):** 4 NN bisector planes ($\ell_{\mathrm{NN}} = \sqrt{3}/4$) bound a regular tetrahedron of volume $9/64 = 0.140625$ ($9/8\times$ excess). The true Voronoi cell is the 16-face triakis truncated tetrahedron ($16$ vertices, exact volume $0.125$) with 4 hexagonal NN faces of area $3\sqrt{3}/16 \approx 0.32475953$ (not $0.43301270$) plus 12 triangular NNN faces ($\ell_{\mathrm{NNN}} = 1/\sqrt{2}$, area $\sqrt{2}/64 \approx 0.02209709$). Including all 16 Voronoi faces breaks uniform edge length and shifts $1/\kappa_v$ from $96$ to $78$ (no $\sqrt{2}$ raw-AL overestimate).
   - Both 8-valent `BCC` and 4-valent `DIAMOND` have been **completely removed** from our uniform-edge Voronoi-dual suite and from all Theorems 2–5 dynamical and fluctuation results.

3. **Verified all four retained/added lattices pass exact 3D 1-face-per-edge Voronoi duality (`SC`, `FCC`, `PYRO`, `PERM`) and updated every dependent quantity:**

| Quantity / Claim | Previous Submission (Issue #11671) | Revised Submission |
|---|---|---|
| Included uniform-edge Voronoi-dual suite | `SC`, `BCC`, `FCC`, `DIAMOND`, `PERM` ($z \in \{4,6,8,12\}$) | **`SC`, `FCC`, `PYRO`, `PERM`** ($z \in \{4,6,12\}$); `BCC` & `DIAMOND` removed (with explicit 3D Voronoi exclusion audit) |
| Dual face area `A_face` source | Assumed formula `6*V_cell/(z*l_e)` (gave erroneous $0.433013$ for `BCC`/`DIAMOND`) | Computed directly from exact 3D `HalfspaceIntersection` + `ConvexHull` Voronoi faces (`SC`: $1$, `FCC`: $\sqrt{2}/8$, `PYRO`: $\sqrt{2}/8$, `PERM`: $4\sqrt{2}$) |
| AL volume normalization $1/\kappa_v$ | `SC`: $48$, `BCC`: $48$, `FCC`: $48$, `DIAMOND`: $96$ ($\sqrt{2}$ raw-AL overestimate), `PERM`: $108$ ($3/2$ factor) | `SC`: $48$, `FCC`: $48$, **`PYRO`: $48$** (proved via general parallelotope identity $\|\det(\vec{A}_1,\vec{A}_2,\vec{A}_3)\| = V_{\mathrm{cell}}^2$), `PERM`: $108$ ($3/2$ factor). `BCC` ($48$) and `DIAMOND` ($96$, $\sqrt{2}$) removed (true Voronoi: $47.625$ and $78$). |
| Transverse gradient invariant $\chi_\perp^\gamma$ | `SC`, `BCC`, `FCC`, `DIAMOND`: $0$; `PERM`: $1/9$ | `SC`, `FCC`: $0$; **`PYRO`: $1/2$** (centrosymmetric $D_{3d}$); `PERM`: $1/9$ (non-centrosymmetric $D_{2d}$) |
| Area-gap ratios $g_\gamma = \ell_e^2/A_f$ | `SC`: $1$, `BCC`: $\sqrt{3}$, `FCC`: $2\sqrt{2}$, `DIAMOND`: $\sqrt{3}/4$, `PERM`: $\sqrt{2}/4$ | `SC`: $1$, `FCC`: $2\sqrt{2}$, **`PYRO`: $1/\sqrt{2}$**, `PERM`: $\sqrt{2}/4$ (`BCC` and `DIAMOND` removed) |
| Theorem 2 axial-stabilizer models ($f_L = (\frac{1}{2}f_E')^2$) | `SC`, `BCC`, `DIAMOND`, `FCC-tri3`, `FCC-sq4`, `FCC-all` | `SC`, `FCC-tri3`, `FCC-sq4`, `FCC-all` (`BCC` and `DIAMOND` removed) |
| Theorem 3 non-Abelian breaking & Minkowski anomaly | Only `PERM` ($\chi_\perp=1/9$) analyzed; parity vs $\chi_\perp$ unseparated | Both **`PYRO`** ($\chi_\perp=1/2$, centrosymmetric, **zero Minkowski anomaly** under both $V_v$ and $V_{\mathrm{tot}}$, yet exact rational non-Abelian $f_L$ with $K_{\mathrm{flux}}\neq 0$ and $f_L<0$) and **`PERM`** ($\chi_\perp=1/9$, Minkowski anomaly uniquely canceled by $w_\alpha=1/n_\alpha$ under $V_v$) |
| Bounce density range $\rho_b^\gamma/\rho_c^{\mathrm{I}}$ (fixed $\Delta$, $\gamma_{\mathrm{DL}}$) | $[0.4684, 1.5870]$ (included invalid `BCC` $0.5774$, `DIAMOND` $1.0264$) | **$[0.4684, 2.3232]$** (`FCC-sq4` $0.468399$ to `PYRO-tri3` $2.323152$; `PERM(1/n)` $1.587047$) |
| Emergent $\Lambda_{\mathrm{eff}}^\gamma/\Lambda_{\mathrm{eff}}^{\mathrm{I}}$ range (fixed $\Delta$, $\gamma_{\mathrm{DL}}$) | $[0.3234, 5.9383]$ (included invalid `BCC` $0.5774$, `DIAMOND` $1.0264$) | **$[0.3234, 5.9383]$** (`FCC-sq4` $0.323355$, `PYRO-tri3` $4.898322$, `PERM(1/n)` $5.938330$); $\Lambda_{\mathrm{eff}}^\gamma/\Lambda_{\mathrm{eff}}^{\mathrm{I}} \propto \beta^{-2}$ ($\beta\to 0^+$) now proved on both `PYRO` and `PERM` |
| Low-density coefficient $c_\rho(\Delta)$ range | $[-9.1392, -2.5777]$ (included invalid `BCC` $-7.2214$, `DIAMOND` $-4.0620$) | **$[-9.1392, -1.7803]$** (`FCC-sq4` $-9.13916$ to `PYRO-tri3` $-1.78032$; `PERM(1/n)` $-2.57773$) |
| Theorem 5 $O(t)$ Giesel–Thiemann coefficients $(c_{\coth}, c_{P^{-2}})$ | `SC` $(-3/4, 21/32)$, `BCC` $(-3/4, 87/128)$, `FCC` $(-3/4, 45/64)$, `DIAMOND` $(-3/4, 39/64)$, `PERM` $(-49/64, 39/64)$ | `SC` $(-3/4, 21/32)$, `FCC` $(-3/4, 45/64)$, **`PYRO` $(-51/64, 21/32)$** ($7.0000\times$ same-valence $P=12$ variance enhancement over `SC`), `PERM` $(-49/64, 39/64)$ (`BCC` and `DIAMOND` removed) |

---

## Request 2: Completeness Claim, Pyrochlore Graph, and PERM Uniqueness Claim

### What the reviewer pointed out
- The statement that the previous five lattices are *all* isotropic, vertex-transitive, uniform-edge flat lattices is false: the **pyrochlore graph** (edges of the quarter cubic honeycomb, valence 6) has cubic symmetry, equivalent vertices and edges, and non-coplanar edges, and was omitted.
- Requested dropping the completeness claim (in the summary, result, and novelty/comparison statements) or proving completeness under exact selection criteria, and either proving or removing the claim that the `PERM` tetrahedral dual is unique.

### How we addressed Request 2
1. **Dropped all completeness / exhaustiveness claims everywhere:**
   - Removed every claim that our lattice list is exhaustive or complete (from `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`).
   - Explicitly frame `{SC, FCC, PYRO, PERM}` as a **four-lattice representative suite** of cubic-symmetry, vertex- and edge-transitive, uniform-edge-length, 1-face-per-edge Voronoi-dual flat 3D spin-network lattices spanning valences $z \in \{4, 6, 12\}$, explicitly noting that no exhaustiveness claim is made.
2. **Explicitly included and solved the pyrochlore graph (`PYRO`, $z=6$):**
   - Verified via our 3D Voronoi auditor that `PYRO` (edges of the quarter cubic honeycomb, 4-site FCC basis) is an exact 1-face-per-edge Voronoi-dual lattice whose dual cell is a congruent **trigonal rhombohedron (parallelotope)** with 6 rhombic faces ($V_{\mathrm{cell}} = 1/16$, $\ell_e = \sqrt{2}/4$, $A_f = \sqrt{2}/8$, $g_{\mathrm{PYRO}} = 1/\sqrt{2}$, $1/\kappa_v = 48$, $\chi_\perp^{\mathrm{PYRO}} = 1/2$).
   - Derived its full-phase-space Euclidean and Lorentzian effective Hamiltonians (`PYRO-tri3`, `PYRO-hex6`, `PYRO-all`, `PYRO-invlen`), verified them against dual-number differentiation ($\le 5.4\times 10^{-15}$) and an independent raw canonical $T^*\mathrm{SU}(2)^{324}$ Poisson-bracket calculation ($4.08\times 10^{-9}$), and verified its $O(t)$ Peter–Weyl quantum volume fluctuations.
   - Incorporating `PYRO` yields a sharp new physical separation: because `PYRO` is locally anisotropic ($\chi_\perp = 1/2$) yet **centrosymmetric** at every vertex, it is completely free of the Minkowski flat-space anomaly under both single-vertex $V_v$ and Liegener–Rudnicki $V_{\mathrm{tot}}$, while still activating non-Abelian $K_{\mathrm{flux}}$ at $O(t^0)$ (e.g., `PYRO-tri3` shares the identical $f_E$ with `FCC-tri3`, yet breaks $f_L = (\frac{1}{2}f_E')^2$ by $8/9$ at $\theta=\pi$, excites $\cos(4\theta),\cos(5\theta)$, receives a $29.73\%$ $K_{\mathrm{flux}}$ shift at $\theta=\pi/2$, and goes strictly negative with $\min f_L = -0.164097$).
3. **Removed the unproved uniqueness claim for the `PERM` tetrahedral dual:**
   - Removed every claim that the `PERM` dual is the "unique" uniform space-filling simplicial triangulation of $\mathbb{R}^3$ into congruent tetrahedra.
   - Accurately describe `PERM` as the 1-skeleton of the bitruncated cubic honeycomb (the Voronoi 1-skeleton of the BCC lattice, dual to the tetragonal-disphenoid / Sommerville #1 tetrahedral honeycomb, i.e., the Delaunay triangulation of BCC), explicitly noting that multiple distinct space-filling congruent-tetrahedron tilings of $\mathbb{R}^3$ exist and making no uniqueness claim.
4. **Tightened literature citations and attribution:**
   - Restricted `## Sources` strictly to primary sources directly downloaded and checked from arXiv LaTeX or GitHub (`1612.04551`, `2301.10215`, `1706.09833`, `1710.04015`, `1801.00768`, `1906.05315`, `1910.03763`, `1910.04710`, `2009.06311`, `2012.07813`, `2102.03591`, `2105.14067`, and Physics Commons Issues #8106, #11337, #11671), accurately crediting `1706.09833`/`1710.04015` for the cubic-graph full-LQG coherent-state calculation and `1801.00768` for its symmetry-reduced LQC quantization (consistent with upheld Challenge Issue #11337).
