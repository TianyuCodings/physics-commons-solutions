#!/usr/bin/env python3
"""
Benchmark of Sahoo et al.'s 40-GTO Kinetic-Balance Basis (arXiv:2008.08941 Eqs. 556-568)
against a Converged DKB B-Spline Basis for 133Cs at DHF, CPDF, CPDF-RPA*, and PM-RPA+DCP.

Quantifies:
  1. DHF orbital energies (reproducing 2008.08941 Table 1 to 0.01 cm^-1 with k_start=0).
  2. DHF Main(6-8p) vs Tail(>=9p) compression in 40-GTO (Tail drops -0.00109 while Main rises
     +0.00112, conserving total DHF E_PV to +0.00003).
  3. High-energy virtual cutoff effects in CPDF, CPDF-RPA*, and PM-RPA+DCP:
     full (+E & -E), no-pair (+E all 40 GTOs), E < 2000 a.u. (Sahoo's 19s/19p/18d RCCSD space),
     and E < 500 a.u. (Sahoo's n <= 15 RCCSDT triples space).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "8")
os.environ.setdefault("OMP_NUM_THREADS", "8")

import json, math, sys, time
import numpy as np
from scipy import linalg

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import verify as V


SAHOO_GTO_PARAMS = {
    0: (0.0009, 2.15),  # s
    1: (0.0008, 2.15),  # p
    2: (0.0010, 2.15),  # d
    3: (0.0040, 2.25),  # f
    4: (0.0050, 2.35),  # g
    5: (0.0050, 2.35),  # h
    6: (0.0050, 2.35),  # i
}


class RadialGridGTO(V.RadialGridBSpline):
    """Composite Gauss-Legendre radial grid [0, r_max] resolving both nuclear interior and diffuse GTOs."""
    def __init__(self, r_max=500.0, c_nuc_fm=5.670729105, a_nuc_fm=0.52338, n_gauss=10):
        self.r_max = r_max
        self.n_gauss = n_gauss
        self.c_nuc_au = c_nuc_fm / V.BOHR_FM
        self.a_nuc_au = a_nuc_fm / V.BOHR_FM
        c = self.c_nuc_au
        pts_breaks = [0.0] + list(np.geomspace(1e-8, 0.8 * c, 22))
        pts_breaks += [0.85 * c, 0.95 * c, 1.0 * c, 1.05 * c, 1.15 * c, 1.5 * c, 3.0 * c]
        pts_breaks += list(np.geomspace(3.0 * c, r_max, 90)[1:])
        self.breaks = np.array(pts_breaks)
        self.n_cells = len(self.breaks) - 1
        gx, gw = np.polynomial.legendre.leggauss(n_gauss)
        self.gx, self.gw = gx, gw
        rs, ws = [], []
        for a, b in zip(self.breaks[:-1], self.breaks[1:]):
            mid = 0.5 * (a + b)
            half = 0.5 * (b - a)
            rs.append(mid + half * gx)
            ws.append(half * gw)
        self.r = np.concatenate(rs)
        self.w = np.concatenate(ws)
        self.n_pts = len(self.r)
        self._slater_cache = {}
        self._build_nucleus()
        self.v_nuc = self.V_nuc


def build_gto_basis_kappa(grid, kappa, n_gto=40, k_start=0):
    l, j = V.kappa_to_lj(kappa)
    alpha0, beta = SAHOO_GTO_PARAMS[min(l, 6)]
    r, w = grid.r, grid.w
    P = np.zeros((n_gto, len(r)))
    dP = np.zeros((n_gto, len(r)))
    Q = np.zeros((n_gto, len(r)))
    dQ = np.zeros((n_gto, len(r)))
    for idx in range(n_gto):
        k = k_start + idx
        zeta = alpha0 * (beta ** k)
        er = np.exp(-np.minimum(zeta * r * r, 700.0))
        rl = r ** (l + 1)
        p = rl * er
        dp = ((l + 1) * (r ** l) - 2.0 * zeta * (r ** (l + 2))) * er
        # Kinetic-balance small component: q = (d/dr + kappa/r) p
        q = ((l + 1 + kappa) * (r ** l) - 2.0 * zeta * (r ** (l + 2))) * er
        c1 = l + 1 + kappa
        dq = ((c1 * l * (r ** max(l - 1, 0)) if l > 0 else 0.0)
              - 2.0 * zeta * (c1 + l + 2) * (r ** (l + 1))
              + 4.0 * zeta * zeta * (r ** (l + 3))) * er
        np_norm = math.sqrt(float(np.sum(w * p * p)))
        nq_norm = math.sqrt(float(np.sum(w * q * q)))
        P[idx] = p / np_norm
        dP[idx] = dp / np_norm
        Q[idx] = q / nq_norm
        dQ[idx] = dq / nq_norm

    S_P = (P * w[None, :]) @ P.T
    S_Q = (Q * w[None, :]) @ Q.T
    V_P = (P * (w * grid.v_nuc)[None, :]) @ P.T
    V_Q = (Q * (w * grid.v_nuc)[None, :]) @ Q.T
    c_au = V.C_LIGHT
    # h_D = [[V, c(d/dr - k/r)], [-c(d/dr + k/r), V - 2c^2]]
    T_PQ = c_au * ((P * w[None, :]) @ (dQ - (kappa / r)[None, :] * Q).T)
    T_QP = -c_au * ((Q * w[None, :]) @ (dP + (kappa / r)[None, :] * P).T)
    T_sym = 0.5 * (T_PQ + T_QP.T)
    sym_err = float(np.max(np.abs(T_PQ - T_QP.T)))

    N = n_gto
    S = np.zeros((2 * N, 2 * N))
    S[:N, :N] = S_P
    S[N:, N:] = S_Q
    H0 = np.zeros((2 * N, 2 * N))
    H0[:N, :N] = V_P
    H0[N:, N:] = V_Q - 2.0 * (c_au ** 2) * S_Q
    H0[:N, N:] = T_sym
    H0[N:, :N] = T_sym.T

    class GTOBasis:
        pass
    b = GTOBasis()
    b.kappa, b.l, b.j, b.n_basis = kappa, l, j, N
    b.P, b.Q, b.S, b.H0, b.sym_err = P, Q, S, H0, sym_err
    return b


def solve_dhf_gto(grid, kappas=(-1, 1, -2, 2, -3, 3, -4, 4), n_gto=40, k_start=0, tol=1e-10, max_iter=80):
    bases = {k: build_gto_basis_kappa(grid, k, n_gto=n_gto, k_start=k_start) for k in kappas}
    core_counts = {-1: 5, 1: 4, -2: 4, 2: 2, -3: 2}
    w = grid.w
    ck2 = {}
    for k in kappas:
        _, j = V.kappa_to_lj(k)
        for kc in core_counts:
            _, jc = V.kappa_to_lj(kc)
            terms = []
            for L in range(int(abs(j - jc)), int(j + jc) + 1):
                ck = V.reduced_Ck(k, L, kc)
                if ck != 0.0:
                    terms.append((L, (ck ** 2) / (2.0 * j + 1.0)))
            ck2[(k, kc)] = terms

    core_P, core_Q = {}, {}
    for kc, nc in core_counts.items():
        b = bases[kc]; N = b.n_basis
        evals, evecs = linalg.eigh(b.H0, b.S)
        pos = np.where(evals > -1.5 * V.C_LIGHT ** 2)[0]
        c_idx = pos[:nc]
        core_P[kc] = evecs[:N, c_idx].T @ b.P
        core_Q[kc] = evecs[N:, c_idx].T @ b.Q

    F_prev = None
    prev_ec = {}
    for it in range(max_iter):
        rho_tot = np.zeros_like(grid.r)
        for kc in core_counts:
            _, jc = V.kappa_to_lj(kc)
            rho_tot += (2.0 * jc + 1.0) * np.sum(core_P[kc] ** 2 + core_Q[kc] ** 2, axis=0)
        y0_dir = grid.yk_batch(rho_tot[None, :], 0)[0]

        F_dict = {}
        for k in kappas:
            b = bases[k]; N = b.n_basis
            F = b.H0.copy()
            F[:N, :N] += (b.P * (w * y0_dir)[None, :]) @ b.P.T
            F[N:, N:] += (b.Q * (w * y0_dir)[None, :]) @ b.Q.T
            ex_PP = np.zeros((N, N)); ex_PQ = np.zeros((N, N)); ex_QQ = np.zeros((N, N))
            for kc, nc in core_counts.items():
                terms = ck2[(k, kc)]
                if not terms:
                    continue
                Pc_all, Qc_all = core_P[kc], core_Q[kc]
                for c_i in range(nc):
                    pc, qc = Pc_all[c_i], Qc_all[c_i]
                    rho_P = b.P * pc[None, :]
                    rho_Q = b.Q * qc[None, :]
                    rho_Pw = rho_P * w[None, :]
                    rho_Qw = rho_Q * w[None, :]
                    for L, coeff in terms:
                        yP = grid.yk_batch(rho_P, L)
                        yQ = grid.yk_batch(rho_Q, L)
                        ex_PP += coeff * (rho_Pw @ yP.T)
                        ex_PQ += coeff * (rho_Pw @ yQ.T)
                        ex_QQ += coeff * (rho_Qw @ yQ.T)
            F[:N, :N] -= ex_PP
            F[:N, N:] -= ex_PQ
            F[N:, :N] -= ex_PQ.T
            F[N:, N:] -= ex_QQ
            if F_prev is not None:
                F = 0.5 * F + 0.5 * F_prev[k]
            F_dict[k] = F

        max_de = 0.0
        new_P, new_Q = {}, {}
        for kc, nc in core_counts.items():
            b = bases[kc]; N = b.n_basis
            evals, evecs = linalg.eigh(F_dict[kc], b.S)
            pos = np.where(evals > -1.5 * V.C_LIGHT ** 2)[0]
            c_idx = pos[:nc]
            new_P[kc] = evecs[:N, c_idx].T @ b.P
            new_Q[kc] = evecs[N:, c_idx].T @ b.Q
            if it > 0:
                max_de = max(max_de, float(np.max(np.abs(evals[c_idx] - prev_ec[kc]))))
            prev_ec[kc] = evals[c_idx]
        core_P, core_Q = new_P, new_Q
        F_prev = F_dict
        if it > 2 and max_de < tol:
            break

    spectrum = {}
    i_ref = np.searchsorted(grid.r, 0.05)
    for k in kappas:
        b = bases[k]; N = b.n_basis
        evals, evecs = linalg.eigh(F_dict[k], b.S)
        P_orb = evecs[:N, :].T @ b.P
        Q_orb = evecs[N:, :].T @ b.Q
        for idx in range(len(evals)):
            if P_orb[idx, i_ref] < 0:
                P_orb[idx] = -P_orb[idx]; Q_orb[idx] = -Q_orb[idx]
        pos = np.where(evals > -1.5 * V.C_LIGHT ** 2)[0]
        neg = np.where(evals <= -1.5 * V.C_LIGHT ** 2)[0]
        nc = core_counts.get(k, 0)
        spectrum[k] = {
            'evals': evals, 'P': P_orb, 'Q': Q_orb, 'n_core': nc,
            'core_idx': pos[:nc], 'virt_idx': pos[nc:], 'neg_idx': neg
        }
    return {'grid': grid, 'bases': bases, 'spectrum': spectrum}


def main():
    t0 = time.time()
    out = {'nuclear_params': {'c_nuc_fm': 5.670729105, 'a_nuc_fm': 0.52338}}
    kappas = (-1, 1, -2, 2, -3, 3, -4, 4)

    # 1. Converged B-spline benchmark with identical Sahoo Fermi nucleus
    print("=== 1. Converged B-Spline Benchmark (R=100, N=70, Sahoo Fermi) ===", flush=True)
    g_bs = V.RadialGridBSpline(r_max=100.0, n_splines=70, k_order=7, n_gauss=8,
                               c_nuc_fm=5.670729105, a_nuc_fm=0.52338)
    dhf_bs = V.solve_dhf_cs(g_bs, kappas=kappas, tol=1e-10, max_iter=50, verbose=False)
    hw_bs = V.build_hw_reduced(dhf_bs)
    dL_bs = V.build_e1_reduced(dhf_bs, 'length', sign_charge=-1.0)
    if V.compute_epv_breakdown(dhf_bs, hw_bs, dL_bs)['sos_all'] < 0:
        hw_bs = {k: -v for k, v in hw_bs.items()}
    r_bs = V.compute_epv_breakdown(dhf_bs, hw_bs, dL_bs)
    vc_bs = V.ReducedCoulombPotential(dhf_bs)
    sp_bs = dhf_bs['spectrum']
    w_bs = float(sp_bs[-1]['evals'][sp_bs[-1]['virt_idx'][1]] - sp_bs[-1]['evals'][sp_bs[-1]['virt_idx'][0]])
    sW_bs = V.solve_standard_rpa(vc_bs, 0, 1, 0.0, hw_bs, include_neg=True, tol=1e-9)
    sD_bs = V.solve_standard_rpa(vc_bs, 1, 1, w_bs, dL_bs, include_neg=True, tol=1e-9)
    dcp_bs = V.solve_tdhf_dcp(vc_bs, sW_bs, sD_bs, w_bs, include_neg=True, tol=1e-9)
    rc_bs = V.compute_epv_breakdown(dhf_bs, sW_bs['T_full'], dL_bs)
    rr_bs = V.compute_epv_breakdown(dhf_bs, sW_bs['T_full'], sD_bs['T_full'], dcp_bs)
    out['bspline_ref'] = {
        'dhf_total': float(r_bs['sos_all']), 'dhf_core': float(r_bs['core']),
        'dhf_main68': float(r_bs['main68']), 'dhf_tail9': float(r_bs['sos_all'] - r_bs['core'] - r_bs['main68']),
        'cpdf': float(rc_bs['sos_all']), 'cpdf_rpa_star': float(rr_bs['sos_all']),
        'pm_rpa_dcp': float(rr_bs['total_with_dcp']), 'dcp': float(rr_bs['dcp_total']),
    }
    print(f"  B-spline: DHF={out['bspline_ref']['dhf_total']:.6f} (Main6-8={out['bspline_ref']['dhf_main68']:+.6f}, Tail>=9={out['bspline_ref']['dhf_tail9']:+.6f}), "
          f"CPDF={out['bspline_ref']['cpdf']:.6f}, CPDF-RPA*={out['bspline_ref']['cpdf_rpa_star']:.6f}, PM-RPA+DCP={out['bspline_ref']['pm_rpa_dcp']:.6f}", flush=True)

    # 2. Sahoo 40-GTO basis (k_start=0)
    print("\n=== 2. Sahoo 40-GTO Basis (k_start=0, exact 2008.08941 params) ===", flush=True)
    g_gto = RadialGridGTO(r_max=500.0, c_nuc_fm=5.670729105, a_nuc_fm=0.52338, n_gauss=10)
    dhf_gto = solve_dhf_gto(g_gto, kappas=kappas, n_gto=40, k_start=0)
    sp = dhf_gto['spectrum']
    eas = {
        '6s': float(-sp[-1]['evals'][sp[-1]['virt_idx'][0]] * V.HA_TO_CM),
        '7s': float(-sp[-1]['evals'][sp[-1]['virt_idx'][1]] * V.HA_TO_CM),
        '6p1/2': float(-sp[1]['evals'][sp[1]['virt_idx'][0]] * V.HA_TO_CM),
        '7p1/2': float(-sp[1]['evals'][sp[1]['virt_idx'][1]] * V.HA_TO_CM),
        '8p1/2': float(-sp[1]['evals'][sp[1]['virt_idx'][2]] * V.HA_TO_CM),
    }
    n_lt2000 = {
        name: int(np.sum(sp[k]['evals'][sp[k]['virt_idx']] < 2000.0)) + len(sp[k]['core_idx'])
        for k, name in [(-1, 's'), (1, 'p1/2'), (-2, 'p3/2'), (2, 'd3/2'), (-3, 'd5/2')]
    }
    hw = V.build_hw_reduced(dhf_gto)
    dL = V.build_e1_reduced(dhf_gto, 'length', sign_charge=-1.0)
    if V.compute_epv_breakdown(dhf_gto, hw, dL)['sos_all'] < 0:
        hw = {k: -v for k, v in hw.items()}
    r_dhf = V.compute_epv_breakdown(dhf_gto, hw, dL)
    out['gto_40_k0'] = {
        'ea_cm': eas,
        'n_tot_lt2000': n_lt2000,
        'dhf_total': float(r_dhf['sos_all']), 'dhf_core': float(r_dhf['core']),
        'dhf_main68': float(r_dhf['main68']), 'dhf_tail9': float(r_dhf['sos_all'] - r_dhf['core'] - r_dhf['main68']),
        'cutoffs': {},
    }
    print(f"  40-GTO EAs: {eas}", flush=True)
    print(f"  40-GTO DHF: Total={r_dhf['sos_all']:.6f}, Core={r_dhf['core']:+.6f}, Main6-8={r_dhf['main68']:+.6f}, Tail>=9={out['gto_40_k0']['dhf_tail9']:+.6f}", flush=True)

    w_hf = float(sp[-1]['evals'][sp[-1]['virt_idx'][1]] - sp[-1]['evals'][sp[-1]['virt_idx'][0]])
    for tag, emax, inc_neg in [
        ('full_pos_neg', 1e12, True),
        ('nopair_all40', 1e12, False),
        ('emax_2000_pos', 2000.0, False),
        ('emax_500_pos', 500.0, False),
    ]:
        t1 = time.time()
        dhf_c = {'grid': g_gto, 'bases': dhf_gto['bases'], 'spectrum': {}}
        for k, s in sp.items():
            vi = s['virt_idx'][s['evals'][s['virt_idx']] < emax]
            dhf_c['spectrum'][k] = {
                'evals': s['evals'], 'P': s['P'], 'Q': s['Q'], 'n_core': s['n_core'],
                'core_idx': s['core_idx'], 'virt_idx': vi,
                'neg_idx': s['neg_idx'] if inc_neg else np.array([], dtype=int)
            }
        vc = V.ReducedCoulombPotential(dhf_c)
        sW = V.solve_standard_rpa(vc, 0, 1, 0.0, hw, include_neg=inc_neg, tol=1e-9)
        sD = V.solve_standard_rpa(vc, 1, 1, w_hf, dL, include_neg=inc_neg, tol=1e-9)
        dcp = V.solve_tdhf_dcp(vc, sW, sD, w_hf, include_neg=inc_neg, tol=1e-9)
        rc = V.compute_epv_breakdown(dhf_c, sW['T_full'], dL, include_neg=inc_neg)
        rr = V.compute_epv_breakdown(dhf_c, sW['T_full'], sD['T_full'], dcp, include_neg=inc_neg)
        out['gto_40_k0']['cutoffs'][tag] = {
            'cpdf': float(rc['sos_all']), 'cpdf_core': float(rc['core']),
            'cpdf_rpa_star': float(rr['sos_all']), 'rpa_core': float(rr['core']),
            'pm_rpa_dcp': float(rr['total_with_dcp']), 'dcp': float(rr['dcp_total']),
        }
        print(f"  {tag:<16s}: CPDF={rc['sos_all']:.6f}, CPDF-RPA*={rr['sos_all']:.6f}, PM-RPA+DCP={rr['total_with_dcp']:.6f} (DCP={rr['dcp_total']:+.6f}) [{time.time()-t1:.1f}s]", flush=True)

    out_path = os.path.join(SCRIPT_DIR, "sahoo_gto_results.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved {out_path} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
