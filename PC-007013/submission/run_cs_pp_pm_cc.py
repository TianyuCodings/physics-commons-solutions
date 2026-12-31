#!/usr/bin/env python3
"""
Full-Basis Production Solver for 133Cs Parity-Proper (PP-SD, PP-CCSD) and
Parity-Mixed (PM-SD, PM-CCSD) Relativistic Coupled-Cluster Calculations.

Uses the exact angular-reduced engines from verify.py (verified to 2.7e-12
against an independent 36-spin-orbital complex finite-difference solver).
Saves complete machine-readable JSON and human-readable log outputs.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")
os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")

import sys
import json
import math
import time
import argparse
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import verify as V


def run_cs_production(r_max=75.0, n_splines=55, lmax=3, n_virt=20,
                      c_nuc_fm=None, tol_pp=1e-7, tol_pm=1e-6,
                      methods=('SD', 'CCSD'), out_json=None):
    t_start = time.time()
    if c_nuc_fm is None:
        c_nuc_fm = V.NUC_C_PORSEV_FM

    kappas_all = []
    for l in range(lmax + 2):
        if l == 0:
            kappas_all.append(-1)
        else:
            kappas_all.append(l)
            kappas_all.append(-(l + 1))
    kappas_all = tuple(kappas_all)

    print("=" * 96, flush=True)
    print(f"133Cs FULL-BASIS PRODUCTION RUN: R={r_max} a_0, N={n_splines}, lmax={lmax}, "
          f"N_virt={n_virt}, c={c_nuc_fm} fm, methods={list(methods)}", flush=True)
    print("=" * 96, flush=True)

    # 1. Relativistic V^(N-1) DHF + DKB B-splines
    t0 = time.time()
    grid = V.RadialGridBSpline(r_max=r_max, n_splines=n_splines, k_order=8, n_gauss=8,
                               c_nuc_fm=c_nuc_fm, a_nuc_fm=V.NUC_A_FM)
    dhf = V.solve_dhf_cs(grid, kappas=kappas_all, tol=1e-10, verbose=False)
    sp = dhf['spectrum']
    print(f"[1] DHF solved in {time.time()-t0:.2f}s (kappas={kappas_all})", flush=True)

    hw_bare = V.build_hw_reduced(dhf)
    dL_bare = V.build_e1_reduced(dhf, 'length', sign_charge=-1.0)
    if V.compute_epv_breakdown(dhf, hw_bare, dL_bare)['sos_all'] < 0:
        hw_bare = {k: -v for k, v in hw_bare.items()}
    hfs_bare = V.build_hfs_reduced(dhf, mag_model='ball', r_mag_fm=c_nuc_fm)

    # 2. Stage 2 RPA reference in same basis
    kappas_rpa = tuple(k for k in kappas_all if V.kappa_to_lj(k)[0] <= 4)
    dhf_rpa = {'grid': grid, 'bases': {k: dhf['bases'][k] for k in kappas_rpa},
               'spectrum': {k: sp[k] for k in kappas_rpa}}
    vc_rpa = V.ReducedCoulombPotential(dhf_rpa)
    sol_W = V.solve_standard_rpa(vc_rpa, 0, 1, 0.0, hw_bare, include_neg=True, tol=1e-11)
    i6s, i7s = sp[-1]['virt_idx'][0], sp[-1]['virt_idx'][1]
    w_hf = float(sp[-1]['evals'][i7s] - sp[-1]['evals'][i6s])
    sol_D = V.solve_standard_rpa(vc_rpa, 1, 1, w_hf, dL_bare, include_neg=True, tol=1e-11)
    dcp = V.solve_tdhf_dcp(vc_rpa, sol_W, sol_D, w_hf, include_neg=True, tol=1e-11)
    r_dhf = V.compute_epv_breakdown(dhf_rpa, hw_bare, dL_bare)
    r_cpdf = V.compute_epv_breakdown(dhf_rpa, sol_W['T_full'], dL_bare)
    r_pmrpa = V.compute_epv_breakdown(dhf_rpa, sol_W['T_full'], sol_D['T_full'], dcp)
    print(f"[2] Reference in same DKB grid: DHF={r_dhf['sos_all']:.6f}, CPDF={r_cpdf['sos_all']:.6f}, "
          f"PM-RPA={r_pmrpa['total_with_dcp']:.6f} (DCP={r_pmrpa['dcp_total']:+.6f})", flush=True)

    ic = V.IntegralCachePP(dhf, lmax=lmax, n_virt=n_virt)
    pm = V.IntegralCachePM(ic, dhf, sol_W, hw_bare, verbose=True)

    # CPDF weak mixing amplitudes c_{np}(vs) = <np1/2 | bar_{vs}>
    w_grid = grid.w
    c_cpdf = {}
    for v_name, v_pos in [('6s', 0), ('7s', 1)]:
        c_cpdf[v_name] = {}
        for p_pos in range(4):
            ov = float(np.sum(w_grid * (pm.Pv[1][p_pos] * pm.Pbar_v[-1][v_pos]
                                        + pm.Qv[1][p_pos] * pm.Qbar_v[-1][v_pos])))
            c_cpdf[v_name][f'{6 + p_pos}p'] = ov

    results = {
        'params': dict(r_max=r_max, n_splines=n_splines, lmax=lmax, n_virt=n_virt, c_nuc_fm=c_nuc_fm),
        'reference': dict(
            dhf_epv=float(r_dhf['sos_all']),
            cpdf_epv=float(r_cpdf['sos_all']),
            pm_rpa_epv=float(r_pmrpa['total_with_dcp']),
            dcp_rpa=float(r_pmrpa['dcp_total']),
            c_cpdf=c_cpdf,
        ),
        'methods': {}
    }

    for m_name in methods:
        inc_cc = (m_name == 'CCSD')
        tm = time.time()
        print("\n" + "-" * 96, flush=True)
        print(f"RUNNING {m_name} (include_cc={inc_cc}) for PP & PM on 133Cs...", flush=True)
        print("-" * 96, flush=True)

        # 1. Core PP
        core_pp = V.solve_core_pp_sd(ic, include_cc=inc_cc, tol=tol_pp, max_iter=50, verbose=True)

        # 2. Valence PP states: 6s, 7s, 6p1/2..9p1/2, 6p3/2..9p3/2
        val_pp = {}
        for st_name, kv, vp in [
            ('6s', -1, 0), ('7s', -1, 1),
            ('6p1/2', +1, 0), ('7p1/2', +1, 1), ('8p1/2', +1, 2), ('9p1/2', +1, 3),
            ('6p3/2', -2, 0), ('7p3/2', -2, 1), ('8p3/2', -2, 2), ('9p3/2', -2, 3),
        ]:
            val_pp[st_name] = V.solve_valence_pp_sd(ic, core_pp, kv, vp, include_cc=inc_cc, tol=tol_pp, max_iter=50, verbose=False)
            ev_dhf = -val_pp[st_name]['ev_dhf'] * V.HA_TO_CM
            ev_tot = -val_pp[st_name]['E_tot'] * V.HA_TO_CM
            print(f"  PP-{m_name} {st_name:<6s}: EA_DHF={ev_dhf:9.2f}, EA_tot={ev_tot:9.2f} cm^-1 (dE={ev_tot-ev_dhf:+8.2f})", flush=True)

        # 3. PP E1, H_W, HFS, Main(6p-9p), and vector transition polarizability beta
        e1_me = {}
        hw_me = {}
        for p_n in range(6, 10):
            pn = f'{p_n}p1/2'
            for s_n in ['6s', '7s']:
                r_d = V.compute_pp_sd_me(ic, core_pp, val_pp[pn], val_pp[s_n], dL_bare, K=1, parity_change=1, include_cc_scsv=inc_cc)
                r_w = V.compute_pp_sd_me(ic, core_pp, val_pp[pn], val_pp[s_n], hw_bare, K=0, parity_change=1, include_cc_scsv=inc_cc)
                e1_me[f'{pn}-{s_n}'] = float(r_d['total'])
                hw_me[f'{pn}-{s_n}'] = float(r_w['total'])

        hfs_A = {}
        for st_name, kv, vp in [('6s', -1, 0), ('7s', -1, 1), ('6p1/2', +1, 0), ('7p1/2', +1, 1)]:
            r_hfs = V.compute_pp_sd_me(ic, core_pp, val_pp[st_name], val_pp[st_name], hfs_bare, K=1, parity_change=0, include_cc_scsv=inc_cc)
            idx_orb = ic.v_idx[kv][vp]
            a_dhf = V.hfs_A_mhz(grid, sp[kv]['P'][idx_orb], sp[kv]['Q'][idx_orb], kv, mag_model='ball', r_mag_fm=c_nuc_fm)
            hfs_A[st_name] = float(a_dhf * (r_hfs['total'] / hfs_bare[(kv, kv)][idx_orb, idx_orb]))

        we1 = V.wigner3j(0.5, 1, 0.5, -0.5, 0.0, 0.5)
        e6s = val_pp['6s']['E_tot']
        e7s = val_pp['7s']['E_tot']
        pp_main_terms = {}
        pp_main_tot = 0.0
        c_pp = {'6s': {}, '7s': {}}
        for p_n in range(6, 10):
            pn = f'{p_n}p1/2'
            ep = val_pp[pn]['E_tot']
            d_p7, d_p6 = e1_me[f'{pn}-7s'], e1_me[f'{pn}-6s']
            w_p6, w_p7 = hw_me[f'{pn}-6s'], hw_me[f'{pn}-7s']
            t6 = (we1 * d_p7) * (w_p6 / math.sqrt(2.0)) / (e6s - ep)
            t7 = (-w_p7 / math.sqrt(2.0)) * (we1 * d_p6) / (e7s - ep)
            pp_main_terms[pn] = {'6s_pert': float(t6), '7s_pert': float(t7), 'sum': float(t6 + t7)}
            pp_main_tot += t6 + t7
            c_pp['6s'][f'{p_n}p'] = float((w_p6 / math.sqrt(2.0)) / (e6s - ep))
            c_pp['7s'][f'{p_n}p'] = float((w_p7 / math.sqrt(2.0)) / (e7s - ep))

        # Vector transition polarizability beta (Main 6p-9p, standard negative convention beta ~ -27 a.u.)
        beta_main = 0.0
        for p_n in range(6, 10):
            pn1, pn3 = f'{p_n}p1/2', f'{p_n}p3/2'
            ep1, ep3 = val_pp[pn1]['E_tot'], val_pp[pn3]['E_tot']
            d1_7, d1_6 = e1_me[f'{pn1}-7s'], e1_me[f'{pn1}-6s']
            d3_7 = V.compute_pp_sd_me(ic, core_pp, val_pp[pn3], val_pp['7s'], dL_bare, K=1, parity_change=1, include_cc_scsv=inc_cc)['total']
            d3_6 = V.compute_pp_sd_me(ic, core_pp, val_pp[pn3], val_pp['6s'], dL_bare, K=1, parity_change=1, include_cc_scsv=inc_cc)['total']
            beta_main -= (1.0 / 6.0) * (
                (d1_7 * d1_6) * (1.0 / (e7s - ep1) - 1.0 / (e6s - ep1))
                - 0.5 * (d3_7 * d3_6) * (1.0 / (e7s - ep3) - 1.0 / (e6s - ep3))
            )

        print(f"\n  PP-{m_name} Main(6p-9p) = {pp_main_tot:+.6f}  (beta_Main = {beta_main:+.3f} a.u.)", flush=True)
        print(f"  PP-{m_name} E1: |6p-6s|={abs(e1_me['6p1/2-6s']):.4f}, |6p-7s|={abs(e1_me['6p1/2-7s']):.4f}, |7p-7s|={abs(e1_me['7p1/2-7s']):.4f}", flush=True)
        print(f"  PP-{m_name} HFS A (MHz): 6s={hfs_A['6s']:.2f}, 7s={hfs_A['7s']:.2f}, 6p1/2={hfs_A['6p1/2']:.2f}, 7p1/2={hfs_A['7p1/2']:.2f}", flush=True)

        # 4. Core PM & Valence PM (6s and 7s ONLY)
        core_pm = V.solve_core_pm_sd(pm, core_pp, include_cc=inc_cc, tol=tol_pm, max_iter=35, verbose=True)
        val_6s_pm = V.solve_valence_pm_sd(pm, core_pp, core_pm, val_pp['6s'], include_cc=inc_cc, tol=tol_pm, max_iter=35, verbose=True)
        val_7s_pm = V.solve_valence_pm_sd(pm, core_pp, core_pm, val_pp['7s'], include_cc=inc_cc, tol=tol_pm, max_iter=35, verbose=True)

        pm_res = V.compute_pm_epv(pm, core_pp, core_pm, val_pp['7s'], val_7s_pm, val_pp['6s'], val_6s_pm, dL_bare, include_cc_scsv=inc_cc)
        pm_res_alt = V.compute_pm_epv(pm, core_pp, core_pm, val_pp['7s'], val_7s_pm, val_pp['6s'], val_6s_pm, dL_bare, include_cc_scsv=not inc_cc)

        c_pm = {'6s': {}, '7s': {}}
        for v_name, v_pos, vpp, vpm in [('6s', 0, val_pp['6s'], val_6s_pm), ('7s', 1, val_pp['7s'], val_7s_pm)]:
            for p_pos in range(4):
                c0 = c_cpdf[v_name][f'{6 + p_pos}p']
                ov_sv = 0.0
                for m_pos in range(len(ic.v_idx[-1])):
                    if abs(vpp['S_v'][m_pos]) > 1e-15:
                        ov_m = float(np.sum(w_grid * (pm.Pv[1][p_pos] * pm.Pbar_v[-1][m_pos]
                                                      + pm.Qv[1][p_pos] * pm.Qbar_v[-1][m_pos])))
                        ov_sv += ov_m * float(vpp['S_v'][m_pos])
                c_tot = c0 + float(vpm['S_vW'][p_pos]) + ov_sv
                c_pm[v_name][f'{6 + p_pos}p'] = {'c_cpdf': c0, 'S_vW': float(vpm['S_vW'][p_pos]),
                                                 'ov_Sv0': ov_sv, 'c_total': c_tot}

        print(f"\n  PM-{m_name} ZERO-SPLICING TOTAL E_PV = {pm_res['E_PV']:+.6f}  (alt scsv={not inc_cc}: {pm_res_alt['E_PV']:+.6f}, elapsed {time.time()-tm:.1f}s)", flush=True)
        print(f"    Sectors: PM_DHF={pm_res['PM_DHF']:+.6f}, Z_Sv_p={pm_res['Z_Sv_p']:+.6f}, Z_Sv_s={pm_res['Z_Sv_s']:+.6f}, "
              f"Z_Sc={pm_res['Z_Sc']:+.6f}, Z_Dv={pm_res['Z_Dv']:+.6f}, Z_SwSv={pm_res['Z_SwSv']:+.6f}, "
              f"Z_SwDv={pm_res['Z_SwDv']:+.6f}, Z_DwDv={pm_res['Z_DwDv']:+.6f}, Z_other={pm_res['Z_other']:+.6f}, denom={pm_res['denom']:.6f}", flush=True)
        print(f"    c_6p(6s): PP={c_pp['6s']['6p']:+.5f}, PM={c_pm['6s']['6p']['c_total']:+.5f} (CPDF={c_cpdf['6s']['6p']:+.5f})", flush=True)
        print(f"    c_6p(7s): PP={c_pp['7s']['6p']:+.5f}, PM={c_pm['7s']['6p']['c_total']:+.5f} (CPDF={c_cpdf['7s']['6p']:+.5f})", flush=True)
        print(f"    c_7p(7s): PP={c_pp['7s']['7p']:+.5f}, PM={c_pm['7s']['7p']['c_total']:+.5f} (CPDF={c_cpdf['7s']['7p']:+.5f})", flush=True)

        results['methods'][m_name] = {
            'EA_cm': {k: float(-val_pp[k]['E_tot'] * V.HA_TO_CM) for k in val_pp},
            'E1_reduced': e1_me,
            'HW_reduced': hw_me,
            'HFS_A_MHz': hfs_A,
            'beta_Main69': float(beta_main),
            'PP_Main69': float(pp_main_tot),
            'PP_Main_terms': pp_main_terms,
            'c_pp': c_pp,
            'PM_total_EPV': float(pm_res['E_PV']),
            'PM_total_EPV_alt_scsv': float(pm_res_alt['E_PV']),
            'PM_sectors': {k: float(v) for k, v in pm_res.items()},
            'c_pm': c_pm,
            'elapsed_s': float(time.time() - tm),
        }
        if out_json:
            with open(out_json, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"  [Checkpoint] Saved {out_json}", flush=True)

    if 'SD' in results['methods'] and 'CCSD' in results['methods']:
        sd = results['methods']['SD']
        cc = results['methods']['CCSD']
        print("\n" + "=" * 96, flush=True)
        print(f"SUMMARY (R={r_max}, N={n_splines}, lmax={lmax}, N_virt={n_virt}, total time {time.time()-t_start:.1f}s):", flush=True)
        print(f"  PP Main(6p-9p): SD={sd['PP_Main69']:+.6f} -> CCSD={cc['PP_Main69']:+.6f}  (shift={cc['PP_Main69']-sd['PP_Main69']:+.6f})", flush=True)
        print(f"  PM Total E_PV : SD={sd['PM_total_EPV']:+.6f} -> CCSD={cc['PM_total_EPV']:+.6f}  (shift={cc['PM_total_EPV']-sd['PM_total_EPV']:+.6f})", flush=True)
        print("=" * 96, flush=True)
    return results


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--r_max', type=float, default=75.0)
    ap.add_argument('--n_splines', type=int, default=55)
    ap.add_argument('--lmax', type=int, default=3)
    ap.add_argument('--n_virt', type=int, default=20)
    ap.add_argument('--methods', type=str, default='SD,CCSD')
    ap.add_argument('--out_json', type=str, default=os.path.join(SCRIPT_DIR, 'cs_pp_pm_cc_l3_nv20.json'))
    args = ap.parse_args()
    methods = tuple(m.strip() for m in args.methods.split(',') if m.strip())
    run_cs_production(r_max=args.r_max, n_splines=args.n_splines, lmax=args.lmax,
                      n_virt=args.n_virt, methods=methods, out_json=args.out_json)
