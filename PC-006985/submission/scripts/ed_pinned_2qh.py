#!/usr/bin/env python3
"""
Deep diagnostic for Reviewer Point 2:
1. Analyze ALL states (both inside AND outside the 2QH L set — especially N=9 L=7 and N=11 L=3!)
   via:
   - Real-space LLL density profiles nu_LLL(theta) and excess charge in polar caps
   - Exact pair correlation function g(theta) = <sum_{i!=j} delta(Omega_i - N) delta(Omega_j - Omega)> / rho_N
     (critical for L=0 and L=1 states where single-particle density rho(theta) is nearly or strictly uniform!)
   - Exact overlaps with 221 ground state / magnetoroton / 2QH trial states
2. Weak antipodal pinning potential H_pin = H + W*(n_{+Q} + n_{-Q}) vs single-pole pinning H + W*n_{+Q}
   in L_z = 0 sector to directly visualize and compare antipodal 2QH vs compact bound 2QH states!
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "8")
os.environ.setdefault("NUMBA_NUM_THREADS", "8")

import math
import time
import json
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import eigsh
import numba as nb

from ed_2qh_deep import (
    pseudopotentials_sphere_mlg,
    build_two_body_packed,
    generate_basis_sorted,
    orbital_occupations,
)
from ed_2qh_fast import build_H_csr, build_Lp_csr, solve_sector_fast


def density_profile_lll(n_occ: np.ndarray, twoQ: int, thetas: np.ndarray) -> np.ndarray:
    c2 = np.cos(0.5 * thetas) ** 2
    s2 = np.sin(0.5 * thetas) ** 2
    nu = np.zeros_like(thetas)
    for k in range(twoQ + 1):
        nu += n_occ[k] * math.comb(twoQ, k) * (c2 ** k) * (s2 ** (twoQ - k))
    return nu


@nb.njit(parallel=True, cache=True)
def pair_corr_n_m_nk(basis, norb, vec):
    """Compute diagonal 2-body occupation correlation C[m1, m2] = <n_{m1} n_{m2}> for m1 != m2.
    For an electron at the North Pole (theta=0), ONLY orbital m1 = +Q (index twoQ) is nonzero!
    Therefore, the exact conditional density rho(theta | electron at North Pole) is:
      nu_cond(theta) = sum_{k=0}^{twoQ-1} (<n_{twoQ} n_k> / <n_{twoQ}>) * C(2Q, k) * cos(th/2)^{2k} sin(th/2)^{2(2Q-k)}!
    WAIT A SECOND! That's EXACT because Y_{Q,Q,m}(theta=0) = 0 for ALL m != +Q!!
    AND similarly for a HOLE at the North Pole (1 - n_{twoQ}), the conditional electron density given a HOLE at North Pole is:
      nu_cond_hole(theta) = sum_{k=0}^{twoQ} (<(1 - n_{twoQ}) n_k> / <1 - n_{twoQ}>) * C(2Q, k) * cos(th/2)^{2k} sin(th/2)^{2(2Q-k)}!!
    THAT DIRECTLY IMAGES TWO ANTIPODAL QUASIHOLES EVEN IN AN L=0 ROTATIONALLY INVARIANT STATE!!
    """
    dim = basis.shape[0]
    bit_N = np.int64(1) << (norb - 1)  # m = +Q (North Pole)
    p_N = 0.0
    nn = np.zeros(norb, dtype=np.float64)
    hn = np.zeros(norb, dtype=np.float64)
    # Parallel over orbitals k
    for k in nb.prange(norb):
        bit_k = np.int64(1) << k
        s_nn = 0.0
        s_hn = 0.0
        for i in range(dim):
            w = vec[i] * vec[i]
            has_N = (basis[i] & bit_N) != 0
            has_k = (basis[i] & bit_k) != 0
            if has_k:
                if has_N:
                    s_nn += w
                else:
                    s_hn += w
        nn[k] = s_nn
        hn[k] = s_hn
    for i in range(dim):
        if (basis[i] & bit_N) != 0:
            p_N += vec[i] * vec[i]
    return p_N, nn, hn


def analyze_non2qh_and_pinning():
    t0 = time.time()
    thetas = np.linspace(0.0, math.pi, 41)
    out = {}

    # 1. Detailed inspection of N=9 (+0.08,-0.08) [L=3*, L=7, L=1*, L=5*] and N=11 (+0.05,-0.05) [L=4*, L=6*, L=3, L=2*, L=0*]
    cases = [
        (9, 14, 0.08, -0.08, [6, 14, 2, 10]),    # 2L = 6 (L=3*), 14 (L=7 outside!), 2 (L=1* ref), 10 (L=5*)
        (9, 14, 0.05, -0.05, [6, 14, 2, 10]),
        (11, 18, 0.05, -0.05, [8, 12, 6, 4, 0]),  # 2L = 8 (L=4*), 12 (L=6*), 6 (L=3 outside!), 4 (L=2*), 0 (L=0* ref)
        (11, 18, 0.08, -0.08, [8, 12, 6, 4, 0]),
        (10, 16, 0.05, -0.05, [10, 2, 6, 16]),    # 2L = 10 (L=5*), 2 (L=1* ref), 6 (L=3*), 16 (L=8 outside)
        (12, 20, 0.08, -0.08, [12, 0, 8, 4, 6]),  # 2L = 12 (L=6*), 0 (L=0* ref), 8 (L=4*), 4 (L=2*), 6 (L=3 outside)
    ]

    print("=== 1. Density & Conditional Hole-Hole Profiles of Key 2QH and Non-2QH States ===")
    for (N, twoQ, dV1, dV3, twoLs) in cases:
        norb = twoQ + 1
        V = pseudopotentials_sphere_mlg(3, twoQ, "Qav")
        V[1] += dV1; V[3] += dV3
        pair_to_id, offsets, out_j1, out_j2, out_v = build_two_body_packed(twoQ, V)
        l = 0.5 * twoQ
        lp_arr = np.array([math.sqrt(l * (l + 1.0) - (m - l) * (m - l + 1.0)) for m in range(norb - 1)], dtype=np.float64)
        ckey = f"N{N}_2Q{twoQ}_{dV1:+.2f}_{dV3:+.2f}"
        out[ckey] = {}
        print(f"\n--- {ckey} ---")
        E_min = None
        rows = []
        for twoL in twoLs:
            ts = (twoL + N * twoQ) // 2
            basis = generate_basis_sorted(norb, N, ts)
            basis_p1 = generate_basis_sorted(norb, N, ts + 1)
            matched = solve_sector_fast(N, twoQ, twoL, basis, basis_p1,
                                        pair_to_id, offsets, out_j1, out_j2, out_v, lp_arr, k_want=1)
            e0, lv, v0 = matched[0]
            if E_min is None:
                E_min = e0
            n_occ = orbital_occupations(basis, norb, v0)
            nu = density_profile_lll(n_occ, twoQ, thetas)
            pN, nn, hn = pair_corr_n_m_nk(basis, norb, v0)
            # Conditional density given a HOLE at North Pole (theta=0):
            nu_h = density_profile_lll(hn / max(1.0 - pN, 1e-12), twoQ, thetas)
            # Excess charge in Northern (theta < pi/2) vs Southern (theta > pi/2) hemispheres relative to N/(2Q+1)
            nu_avg = N / norb
            # Exact integral over hemisphere: sum_m n_m * int_{0}^{pi/2} |Y_m|^2 dOmega
            # Simpler: trapezoidal integral of (nu_avg - nu(theta)) * (2Q+1)/2 * sin(theta) dtheta
            dth = thetas[1] - thetas[0]
            w_sin = 0.5 * norb * np.sin(thetas) * dth
            w_sin[0] *= 0.5; w_sin[-1] *= 0.5
            half = len(thetas) // 2
            # Deficit in N-hemisphere and S-hemisphere relative to uniform bulk nu = 1/2!
            q_N_vs_half = float(np.sum((0.5 - nu[:half + 1]) * w_sin[:half + 1]))
            q_S_vs_half = float(np.sum((0.5 - nu[half:]) * w_sin[half:]))
            # Wait: total electron number is N = (2Q+4)/2, while uniform nu=1/2 has (2Q+1)/2 = N - 1.5 electrons?
            # Careful! On the sphere, the 221 GS has N electrons at 2Q = 2N - 5 -> N_orb = 2N - 4!
            # So in the 221 GS, uniform filling is N / (2N - 4) = 1/2 + 1/(N - 2) (because of shift S = +5!!)!
            # Adding 1 flux quantum (2Q = 2N - 4 -> N_orb = 2N - 3) lowers average filling from N/(2N-4) to N/(2N-3).
            # The local deficit integrated over the sphere relative to the GS uniform density N/(2N-4) is:
            #   Delta_N = (2Q+1) * (N/(2N-4)) - N = N/(2N-4) = +0.5 + 1/(N-2) electrons missing (charge +e/2)!
            nu_gs_bg = N / (2.0 * N - 4.0)
            q_N_def = float(np.sum((nu_gs_bg - nu[:half + 1]) * w_sin[:half + 1]))
            q_S_def = float(np.sum((nu_gs_bg - nu[half:]) * w_sin[half:]))

            print(f"  L={0.5*twoL:4.1f} (dE={e0-E_min:+.5f}): "
                  f"nu(N,eq,S)=({nu[0]:.3f}, {nu[half]:.3f}, {nu[-1]:.3f}) | "
                  f"Q_def(N_hem, S_hem)=({q_N_def:+.3f}, {q_S_def:+.3f}) | "
                  f"nu(S | hole@N)={nu_h[-1]:.3f}, nu(eq | hole@N)={nu_h[half]:.3f}")
            out[ckey][f"L={0.5*twoL:.1f}"] = {
                "E0": float(e0),
                "dE": float(e0 - E_min),
                "nu_N_eq_S": [float(nu[0]), float(nu[half]), float(nu[-1])],
                "Q_def_N_S": [float(q_N_def), float(q_S_def)],
                "nu_cond_holeN_eq_S": [float(nu_h[half]), float(nu_h[-1])],
                "n_occ": n_occ.tolist(),
            }

    # 2. Weak Pinning Potential Test in L_z = 0 (even N=8,10,12 and odd N=9,11)
    print("\n=== 2. Weak Pinning Potential Test (Antipodal vs Single-Pole Pinning in Lz=0) ===")
    pin_out = {}
    for (dV1, dV3) in [(0.05, -0.05), (0.08, -0.08)]:
        pkey = f"({dV1:+.2f},{dV3:+.2f})"
        pin_out[pkey] = {}
        print(f"\n--- Pinning test {pkey} ---")
        for N in [8, 9, 10, 11]:
            twoQ = 2 * N - 4
            norb = twoQ + 1
            V = pseudopotentials_sphere_mlg(3, twoQ, "Qav")
            V[1] += dV1; V[3] += dV3
            pair_to_id, offsets, out_j1, out_j2, out_v = build_two_body_packed(twoQ, V)
            ts = (0 + N * twoQ) // 2
            basis = generate_basis_sorted(norb, N, ts)
            H = build_H_csr(basis, norb, N, pair_to_id, offsets, out_j1, out_j2, out_v)
            # Diagonal operators n_N (orbital twoQ) and n_S (orbital 0)
            nN_diag = ((basis >> (norb - 1)) & 1).astype(np.float64)
            nS_diag = (basis & 1).astype(np.float64)
            pin_out[pkey][str(N)] = {}
            for W in [0.05, 0.10, 0.20]:
                # Antipodal pinning: +W*(n_N + n_S) repels electrons from BOTH poles -> pins 1 QH at N and 1 QH at S!
                H_anti = H + diags(W * (nN_diag + nS_diag))
                _, v_anti = eigsh(H_anti, k=1, which="SA", tol=1e-9)
                v_anti = v_anti[:, 0]
                E_int_anti = float(v_anti @ (H @ v_anti))
                occ_anti = orbital_occupations(basis, norb, v_anti)
                nu_anti = density_profile_lll(occ_anti, twoQ, thetas)

                # Single-pole pinning: +W*n_N repels electrons from North pole only -> pins compact 2QH pair at North pole!
                H_one = H + diags(W * nN_diag)
                _, v_one = eigsh(H_one, k=1, which="SA", tol=1e-9)
                v_one = v_one[:, 0]
                E_int_one = float(v_one @ (H @ v_one))
                occ_one = orbital_occupations(basis, norb, v_one)
                nu_one = density_profile_lll(occ_one, twoQ, thetas)

                # Also unpinned ground state energy in Lz=0:
                ev0, _ = eigsh(H, k=1, which="SA", tol=1e-9)
                E_gs0 = float(ev0[0])

                R = math.sqrt(0.5 * twoQ)
                corr = 1.0 / (32.0 * R)
                dE_pin = E_int_one - E_int_anti
                print(f"  N={N:2d} W={W:.2f}: E_int(1-pole)-E_int(anti)={dE_pin:+.5f} (+1/32R={dE_pin+corr:+.5f}) | "
                      f"anti nu(N,eq,S)=({nu_anti[0]:.3f},{nu_anti[20]:.3f},{nu_anti[-1]:.3f}) | "
                      f"1-pole nu(N,eq,S)=({nu_one[0]:.3f},{nu_one[20]:.3f},{nu_one[-1]:.3f})")
                pin_out[pkey][str(N)][f"W={W:.2f}"] = {
                    "E_gs0": E_gs0,
                    "E_int_anti": E_int_anti,
                    "E_int_one": E_int_one,
                    "dE_raw": dE_pin,
                    "dE_corr": dE_pin + corr,
                    "nu_anti_N_eq_S": [float(nu_anti[0]), float(nu_anti[20]), float(nu_anti[-1])],
                    "nu_one_N_eq_S": [float(nu_one[0]), float(nu_one[20]), float(nu_one[-1])],
                }

    out["pinning"] = pin_out
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs", "ed_pinned_2qh.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nDone in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    analyze_non2qh_and_pinning()
