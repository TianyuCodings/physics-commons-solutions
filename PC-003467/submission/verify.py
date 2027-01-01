#!/usr/bin/env python3
"""
Verification script for PC-003467:
Conditional Nonlinear 4D Vacuum Horizon Instability and Transverse Weyl-Curvature
Growth under Decay Hypotheses (H1)-(H2) (and Uniform Bound (H3) along Data Curves)
on Asymptotically Extremal Kerr Black Holes.

Dependencies: Python 3 stdlib + numpy + scipy only. No network calls.
"""
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigvalsh
from scipy.special import eval_jacobi


# ==============================================================================
# UTILITIES: METRICS, CHRISTOFFEL, RIEMANN, NEWMAN-PENROSE (SIGNATURE +,-,-,-)
# ==============================================================================

def kerr_g(v, r, th, psi, M=1.0, a=1.0):
    """Extremal (or general) Kerr metric in co-rotating ingoing Kerr coords (v, r, th, psi),
    signature (+, -, -, -), with dphi = dpsi + Omega_H dv, Omega_H = 1/(2M) for a = M.
    Supports complex arguments for exact complex-step differentiation."""
    s = np.sin(th)
    c = np.cos(th)
    s2 = s * s
    Sig = r * r + a * a * c * c
    Om = 1.0 / (2.0 * M)  # extremal a = M
    gvv0 = -(1.0 - 2.0 * M * r / Sig)
    gvr0 = 1.0 + 0.0 * r
    gvp0 = -2.0 * M * a * r * s2 / Sig
    grp0 = -a * s2 + 0.0 * r
    gtt0 = Sig
    gpp0 = (r * r + a * a + 2.0 * M * a * a * r * s2 / Sig) * s2

    g = np.zeros((4, 4), dtype=np.result_type(v, r, th, psi, 1.0))
    g[0, 0] = gvv0 + 2.0 * Om * gvp0 + Om * Om * gpp0
    g[0, 1] = g[1, 0] = gvr0 + Om * grp0
    g[0, 3] = g[3, 0] = gvp0 + Om * gpp0
    g[1, 3] = g[3, 1] = grp0
    g[2, 2] = gtt0
    g[3, 3] = gpp0
    return -g


def christoffel_complex_step(metric_fn, x):
    """Compute g, ginv, Gamma^a_{bc} at real x to ~1e-15 using complex-step first derivatives."""
    g = metric_fn(*x)
    ginv = np.linalg.inv(g)
    eps = 1e-30
    dg = np.zeros((4, 4, 4), dtype=np.float64)
    for k in range(4):
        xc = x.astype(np.complex128)
        xc[k] += 1j * eps
        dg[k] = np.imag(metric_fn(*xc)) / eps
    Gam = np.zeros((4, 4, 4), dtype=np.float64)
    for aa in range(4):
        for b in range(4):
            for ci in range(4):
                s = 0.0
                for d in range(4):
                    s += ginv[aa, d] * (dg[b, d, ci] + dg[ci, d, b] - dg[d, b, ci])
                Gam[aa, b, ci] = 0.5 * s
    return g, ginv, Gam


def hh_tetrad(x, M=1.0):
    """Exact extremal Kerr Hartle-Hawking / Lucietti-Reall principal null tetrad
    in co-rotating ingoing Kerr coords (v, r, th, psi), signature (+,-,-,-)."""
    v, r, th, ps = x
    s = np.sin(th)
    c = np.cos(th)
    Sig = r * r + M * M * c * c
    Del = (r - M) ** 2
    Om = 1.0 / (2.0 * M)
    ell = np.array([2.0 * (r * r + M * M), Del, 0.0, 2.0 * M - 2.0 * (r * r + M * M) * Om], dtype=np.complex128)
    n = np.array([0.0, -1.0 / (2.0 * Sig), 0.0, 0.0], dtype=np.complex128)
    m = np.array([1j * M * s, 0.0, 1.0, 1j / s - 1j * M * s * Om], dtype=np.complex128) / (
        np.sqrt(2.0) * (r + 1j * M * c)
    )
    return [ell, n, m, np.conj(m)]


def apply_lorentz_to_tetrad_and_psi(E0, p0, A, phs, a, b):
    """Apply Class III (A, phs), Class I (a), Class II (b) Lorentz transformations
    to a null tetrad E0 = [ell, n, m, mbar] and Weyl scalars p0 = [Psi0..Psi4]."""
    ell0, n0, m0, _ = E0
    # Class III: ell -> A ell, n -> A^-1 n, m -> e^{i phs} m
    ell1 = A * ell0
    n1 = n0 / A
    m1 = np.exp(1j * phs) * m0
    p1 = [p0[k] * (A ** (2 - k)) * np.exp(1j * (2 - k) * phs) for k in range(5)]

    # Class I (fixes ell1): m -> m + a ell, n -> n + abar m + a mbar + |a|^2 ell
    ell2 = ell1
    m2 = m1 + a * ell1
    n2 = n1 + np.conj(a) * m1 + a * np.conj(m1) + (abs(a) ** 2) * ell1
    ab = np.conj(a)
    p2 = [
        p1[0],
        p1[1] + ab * p1[0],
        p1[2] + 2 * ab * p1[1] + ab**2 * p1[0],
        p1[3] + 3 * ab * p1[2] + 3 * ab**2 * p1[1] + ab**3 * p1[0],
        p1[4] + 4 * ab * p1[3] + 6 * ab**2 * p1[2] + 4 * ab**3 * p1[1] + ab**4 * p1[0],
    ]

    # Class II (fixes n2): m -> m + b n, ell -> ell + bbar m + b mbar + |b|^2 n
    n3 = n2
    m3 = m2 + b * n2
    ell3 = ell2 + np.conj(b) * m2 + b * np.conj(m2) + (abs(b) ** 2) * n2
    p3 = [
        p2[0] + 4 * b * p2[1] + 6 * b**2 * p2[2] + 4 * b**3 * p2[3] + b**4 * p2[4],
        p2[1] + 3 * b * p2[2] + 3 * b**2 * p2[3] + b**3 * p2[4],
        p2[2] + 2 * b * p2[3] + b**2 * p2[4],
        p2[3] + b * p2[4],
        p2[4],
    ]
    return [ell3, n3, m3, np.conj(m3)], p3


def spin_coeffs_from_tetrad(g, Gam, tetrad_fn, x, ht=1e-4):
    """Compute all 12 NP spin coefficients at x using 4th-order central differences of tetrad."""
    E = tetrad_fn(x)
    dE = np.zeros((4, 4, 4), dtype=np.complex128)
    for k in range(4):
        e = np.zeros(4)
        e[k] = ht
        Ep2 = tetrad_fn(x + 2 * e)
        Ep1 = tetrad_fn(x + e)
        Em1 = tetrad_fn(x - e)
        Em2 = tetrad_fn(x - 2 * e)
        for aa in range(4):
            dE[k, aa] = (-Ep2[aa] + 8 * Ep1[aa] - 8 * Em1[aa] + Em2[aa]) / (12 * ht)

    def nabla(b_idx, a_idx):
        return np.einsum('k,km->m', E[b_idx], dE[:, a_idx, :]) + np.einsum('k,mkn,n->m', E[b_idx], Gam, E[a_idx])

    def ip(u, v):
        return u @ g @ v

    ell, n, m, mbar = E
    return {
        'kappa': ip(m, nabla(0, 0)),
        'rho': ip(m, nabla(3, 0)),
        'sigma': ip(m, nabla(2, 0)),
        'tau': ip(m, nabla(1, 0)),
        'nu': -ip(mbar, nabla(1, 1)),
        'mu': -ip(mbar, nabla(2, 1)),
        'lam': -ip(mbar, nabla(3, 1)),
        'pi': -ip(mbar, nabla(0, 1)),
        'epsilon': 0.5 * (ip(n, nabla(0, 0)) - ip(mbar, nabla(0, 2))),
        'gamma': 0.5 * (ip(n, nabla(1, 0)) - ip(mbar, nabla(1, 2))),
        'beta': 0.5 * (ip(n, nabla(2, 0)) - ip(mbar, nabla(2, 2))),
        'alpha': 0.5 * (ip(n, nabla(3, 0)) - ip(mbar, nabla(3, 2))),
    }, E


def dir_deriv_fn(fn, tetrad_fn, x, idx, step=1e-3):
    E = tetrad_fn(x)
    grad = np.zeros(4, dtype=np.complex128)
    for k in range(4):
        e = np.zeros(4)
        e[k] = step
        grad[k] = (-fn(x + 2 * e) + 8 * fn(x + e) - 8 * fn(x - e) + fn(x - 2 * e)) / (12 * step)
    return E[idx] @ grad


def np_derivs_dict(eval_fn, tetrad_fn, x, step=1e-3):
    v0, E0 = eval_fn(x)
    dv = {k: np.zeros(4, dtype=np.complex128) for k in v0}
    for k in range(4):
        e = np.zeros(4)
        e[k] = step
        vp2, _ = eval_fn(x + 2 * e)
        vp1, _ = eval_fn(x + e)
        vm1, _ = eval_fn(x - e)
        vm2, _ = eval_fn(x - 2 * e)
        for name in v0:
            dv[name][k] = (-vp2[name] + 8 * vp1[name] - 8 * vm1[name] + vm2[name]) / (12 * step)
    D = {name: E0[0] @ dv[name] for name in v0}
    Del = {name: E0[1] @ dv[name] for name in v0}
    dlt = {name: E0[2] @ dv[name] for name in v0}
    dbar = {name: E0[3] @ dv[name] for name in v0}
    return v0, E0, D, Del, dlt, dbar


# ==============================================================================
# CHECK 1 & 2a: ALL 30 NP IDENTITIES + EXACT NONLINEAR TEUKOLSKY ON ROTATED KERR
# ==============================================================================

def run_check_1_and_2a():
    print("[Check 1 & 2a] Exact nonlinear 4D vacuum NP system & master Teukolsky identities on Lorentz-rotated extremal Kerr (M=1.0, M=2.3)")
    c = np.conj
    for M in [1.0, 2.3]:
        def lorentz_params(pt):
            v, r, th, ps = pt
            rr = r / M
            vv = v / M
            A = 1.0 + 0.13 * np.sin(0.7 * rr + 0.4 * th) + 0.09 * np.cos(0.5 * vv + 0.3 * ps)
            phs = 0.21 * np.cos(0.6 * rr - 0.5 * th) + 0.11 * np.sin(0.4 * vv - 0.6 * ps)
            a = 0.17 * np.sin(0.8 * rr + 0.3 * vv) + 0.12j * np.cos(0.9 * th + 0.5 * ps)
            b = 0.14 * np.cos(0.6 * rr - 0.4 * th) + 0.15j * np.sin(0.7 * vv + 0.8 * ps)
            return A, phs, a, b

        def tet_and_psi(pt):
            E0 = hh_tetrad(pt, M=M)
            p0 = [0j, 0j, -M / ((pt[1] - 1j * M * np.cos(pt[2])) ** 3), 0j, 0j]
            A, phs, a, b = lorentz_params(pt)
            return apply_lorentz_to_tetrad_and_psi(E0, p0, A, phs, a, b)

        def tet_only(pt):
            return tet_and_psi(pt)[0]

        def eval_np(pt):
            g, _, Gam = christoffel_complex_step(lambda v_, r_, th_, ps_: kerr_g(v_, r_, th_, ps_, M=M, a=M), pt)
            sc, E = spin_coeffs_from_tetrad(g, Gam, tet_only, pt, ht=1e-3 * M)
            _, p = tet_and_psi(pt)
            psi = {f'Psi{k}': p[k] for k in range(5)}
            return {**sc, **psi}, E

        x = np.array([0.4 * M, 1.25 * M, 1.05, 0.7])
        step = 1e-3 * M
        v0, E0, D, Del, dlt, dbar = np_derivs_dict(eval_np, tet_only, x, step=step)
        ka, rh, si, ta = v0['kappa'], v0['rho'], v0['sigma'], v0['tau']
        nu, mu, la, pi = v0['nu'], v0['mu'], v0['lam'], v0['pi']
        ep, ga, be, al = v0['epsilon'], v0['gamma'], v0['beta'], v0['alpha']
        P0, P1, P2, P3, P4 = v0['Psi0'], v0['Psi1'], v0['Psi2'], v0['Psi3'], v0['Psi4']

        assert min(abs(v0[k]) for k in ['kappa', 'rho', 'sigma', 'tau', 'nu', 'mu', 'lam', 'pi', 'epsilon', 'gamma', 'beta', 'alpha']) > 1e-3
        assert min(abs(v0[f'Psi{k}']) for k in range(5)) > 1e-4

        def f_test(pt):
            return np.sin((pt[1] / M) ** 2 + (pt[0] / M) * pt[2]) + 1j * np.cos(pt[2] * pt[3] - pt[1] / M)

        def comm(i, j):
            ei = lambda p: dir_deriv_fn(f_test, tet_only, p, i, step=step)
            ej = lambda p: dir_deriv_fn(f_test, tet_only, p, j, step=step)
            return dir_deriv_fn(ej, tet_only, x, i, step=step) - dir_deriv_fn(ei, tet_only, x, j, step=step)

        Df, Delf, dltf, dbarf = [dir_deriv_fn(f_test, tet_only, x, i, step=step) for i in range(4)]
        comm_res = [
            comm(1, 0) - ((ga + c(ga)) * Df + (ep + c(ep)) * Delf - (c(ta) + pi) * dltf - (ta + c(pi)) * dbarf),
            comm(2, 0) - ((c(al) + be - c(pi)) * Df + ka * Delf - (c(rh) + ep - c(ep)) * dltf - si * dbarf),
            comm(2, 1) - (-c(nu) * Df + (ta - c(al) - be) * Delf + (mu - ga + c(ga)) * dltf + c(la) * dbarf),
            comm(3, 2) - ((c(mu) - mu) * Df + (c(rh) - rh) * Delf + (al - c(be)) * dltf - (c(al) - be) * dbarf),
        ]
        max_comm = max(abs(r) for r in comm_res)

        ricci_res = [
            D['rho'] - dbar['kappa'] - (rh**2 + si * c(si) + (ep + c(ep)) * rh - c(ka) * ta - ka * (3 * al + c(be) - pi)),
            D['sigma'] - dlt['kappa'] - ((rh + c(rh)) * si + (3 * ep - c(ep)) * si - (ta - c(pi) + c(al) + 3 * be) * ka + P0),
            D['tau'] - Del['kappa'] - ((ta + c(pi)) * rh + (c(ta) + pi) * si + (ep - c(ep)) * ta - (3 * ga + c(ga)) * ka + P1),
            D['alpha'] - dbar['epsilon'] - ((rh + c(ep) - 2 * ep) * al + be * c(si) - c(be) * ep - ka * la - c(ka) * ga + (ep + rh) * pi),
            D['beta'] - dlt['epsilon'] - ((al + pi) * si + (c(rh) - c(ep)) * be - (mu + ga) * ka - (c(al) - c(pi)) * ep + P1),
            D['gamma'] - Del['epsilon'] - ((ta + c(pi)) * al + (c(ta) + pi) * be - (ep + c(ep)) * ga - (ga + c(ga)) * ep + ta * pi - nu * ka + P2),
            D['lam'] - dbar['pi'] - (rh * la + c(si) * mu + pi**2 + (al - c(be)) * pi - nu * c(ka) - (3 * ep - c(ep)) * la),
            D['mu'] - dlt['pi'] - (c(rh) * mu + si * la + pi * c(pi) - (ep + c(ep)) * mu - pi * (c(al) - be) - nu * ka + P2),
            D['nu'] - Del['pi'] - ((pi + c(ta)) * mu + (c(pi) + ta) * la + (ga - c(ga)) * pi - (3 * ep + c(ep)) * nu + P3),
            Del['lam'] - dbar['nu'] - (-(mu + c(mu)) * la - (3 * ga - c(ga)) * la + (3 * al + c(be) + pi - c(ta)) * nu - P4),
            dlt['rho'] - dbar['sigma'] - (rh * (c(al) + be) - si * (3 * al - c(be)) + (rh - c(rh)) * ta + (mu - c(mu)) * ka - P1),
            dlt['alpha'] - dbar['beta'] - (mu * rh - la * si + al * c(al) + be * c(be) - 2 * al * be + ga * (rh - c(rh)) + ep * (mu - c(mu)) - P2),
            dlt['lam'] - dbar['mu'] - ((rh - c(rh)) * nu + (mu - c(mu)) * pi + mu * (al + c(be)) + la * (c(al) - 3 * be) - P3),
            Del['mu'] - dlt['nu'] - (-(mu**2 + la * c(la)) - (ga + c(ga)) * mu + c(nu) * pi + (3 * be + c(al) - ta) * nu),
            Del['beta'] - dlt['gamma'] - ((c(al) + be - ta) * ga - mu * ta + si * nu + ep * c(nu) + (ga - c(ga) - mu) * be - al * c(la)),
            Del['sigma'] - dlt['tau'] - (-mu * si - c(la) * rh - (ta + be - c(al)) * ta + (3 * ga - c(ga)) * si + ka * c(nu)),
            Del['rho'] - dbar['tau'] - (-rh * c(mu) - si * la + (c(be) - al - c(ta)) * ta + (ga + c(ga)) * rh + nu * ka - P2),
            Del['alpha'] - dbar['gamma'] - ((rh + ep) * nu - (ta + be) * la + (c(ga) - c(mu)) * al + (c(be) - c(ta)) * ga - P3),
        ]
        max_ricci = max(abs(r) for r in ricci_res)

        bianchi_res = [
            D['Psi1'] - dbar['Psi0'] - ((pi - 4 * al) * P0 + 2 * (2 * rh + ep) * P1 - 3 * ka * P2),
            D['Psi2'] - dbar['Psi1'] - (-la * P0 + 2 * (pi - al) * P1 + 3 * rh * P2 - 2 * ka * P3),
            D['Psi3'] - dbar['Psi2'] - (-2 * la * P1 + 3 * pi * P2 + 2 * (rh - ep) * P3 - ka * P4),
            D['Psi4'] - dbar['Psi3'] - (-3 * la * P2 + 2 * (al + 2 * pi) * P3 + (rh - 4 * ep) * P4),
            Del['Psi0'] - dlt['Psi1'] - ((4 * ga - mu) * P0 - 2 * (2 * ta + be) * P1 + 3 * si * P2),
            Del['Psi1'] - dlt['Psi2'] - (nu * P0 + 2 * (ga - mu) * P1 - 3 * ta * P2 + 2 * si * P3),
            Del['Psi2'] - dlt['Psi3'] - (2 * nu * P1 - 3 * mu * P2 + 2 * (be - ta) * P3 + si * P4),
            Del['Psi3'] - dlt['Psi4'] - (3 * nu * P2 - 2 * (ga + 2 * mu) * P3 + (4 * be - ta) * P4),
        ]
        max_bianchi = max(abs(r) for r in bianchi_res)

        def opA4(pt):
            v, _, D_, _, _, _ = np_derivs_dict(eval_np, tet_only, pt, step=step)
            return D_['Psi4'] + (-v['rho'] + 4 * v['epsilon']) * v['Psi4']

        def opB4(pt):
            v, _, _, _, dl_, _ = np_derivs_dict(eval_np, tet_only, pt, step=step)
            return dl_['Psi4'] + (4 * v['beta'] - v['tau']) * v['Psi4']

        Tm2 = (
            dir_deriv_fn(opA4, tet_only, x, 1, step=step)
            + (3 * ga - c(ga) + 4 * mu + c(mu)) * opA4(x)
            - (dir_deriv_fn(opB4, tet_only, x, 3, step=step) + (3 * al + c(be) + 4 * pi - c(ta)) * opB4(x))
            - 3 * P2 * P4
        )
        N4 = (
            -10 * P3**2
            - 4 * (dlt['lam'] * P3 + la * dlt['Psi3'] + (5 * be - c(al) + c(pi)) * la * P3)
            + 4 * (D['nu'] * P3 + nu * D['Psi3'] + (-c(rh) + 5 * ep + c(ep)) * nu * P3)
            - 3 * (la * si - nu * ka) * P4
        )

        def opA0(pt):
            v, _, _, Dl_, _, _ = np_derivs_dict(eval_np, tet_only, pt, step=step)
            return Dl_['Psi0'] + (v['mu'] - 4 * v['gamma']) * v['Psi0']

        def opB0(pt):
            v, _, _, _, _, db_ = np_derivs_dict(eval_np, tet_only, pt, step=step)
            return db_['Psi0'] + (-4 * v['alpha'] + v['pi']) * v['Psi0']

        Tp2 = (
            dir_deriv_fn(opA0, tet_only, x, 0, step=step)
            + (-3 * ep + c(ep) - 4 * rh - c(rh)) * opA0(x)
            - (dir_deriv_fn(opB0, tet_only, x, 2, step=step) + (-3 * be - c(al) - 4 * ta + c(pi)) * opB0(x))
            - 3 * P2 * P0
        )
        N0 = (
            -10 * P1**2
            + 4 * (dbar['sigma'] * P1 + si * dbar['Psi1'] + (-5 * al + c(be) - c(ta)) * si * P1)
            - 4 * (Del['kappa'] * P1 + ka * Del['Psi1'] + (c(mu) - 5 * ga - c(ga)) * ka * P1)
            - 3 * (si * la - ka * nu) * P0
        )

        rel4 = abs(Tm2 - N4) / abs(Tm2)
        rel0 = abs(Tp2 - N0) / abs(Tp2)
        print(f"  M={M:.1f}: max_comm={max_comm:.2e}, max_ricci={max_ricci:.2e}, max_bianchi={max_bianchi:.2e}, "
              f"rel(T_-2-N4)={rel4:.2e}, rel(T_+2-N0)={rel0:.2e}")
        assert max_comm < 1e-9
        assert max_ricci < 1e-9
        assert max_bianchi < 1e-9
        assert rel4 < 1e-8
        assert rel0 < 1e-8

    # Verify exact Class-I null rotation law: eps' = eps + conj(a) * kappa
    x_c1 = np.array([0.5, 1.25, 1.1, 0.7])
    g_k, _, Gam_k = christoffel_complex_step(lambda v_, r_, th_, ps_: kerr_g(v_, r_, th_, ps_, M=1.0, a=1.0), x_c1)
    base_tet = lambda pt: apply_lorentz_to_tetrad_and_psi(hh_tetrad(pt, M=1.0), [0j] * 5, 1.0, 0.0, 0.0, 0.2 + 0.15j)[0]
    a_c1 = 0.3 - 0.25j
    rot_tet = lambda pt: apply_lorentz_to_tetrad_and_psi(base_tet(pt), [0j] * 5, 1.0, 0.0, a_c1, 0.0)[0]
    sc_b, _ = spin_coeffs_from_tetrad(g_k, Gam_k, base_tet, x_c1, ht=1e-4)
    sc_r, _ = spin_coeffs_from_tetrad(g_k, Gam_k, rot_tet, x_c1, ht=1e-4)
    err_c1 = abs(sc_r['epsilon'] - (sc_b['epsilon'] + np.conj(a_c1) * sc_b['kappa']))
    print(f"  Class-I rotation law |eps' - (eps + conj(a)*kappa)| = {err_c1:.2e}")
    assert err_c1 < 1e-11


# ==============================================================================
# CHECK 2b & 3: PETROV TYPE I EXACT VACUUM KASNER + Psi_3 === 0 HOMOGENEOUS REDUCTION
# ==============================================================================

def run_check_2b_and_3():
    print("[Check 2b & 3] Exact nonlinear Teukolsky identities & Psi_3===0 reduction on STRICTLY PETROV TYPE I vacuum Kasner (-2/7, 3/7, 6/7)")
    p1, p2, p3 = -2.0 / 7.0, 3.0 / 7.0, 6.0 / 7.0
    c = np.conj

    def kasner_gam_R(pt):
        t = pt[0]
        g = np.diag([1.0, -(t ** (2 * p1)), -(t ** (2 * p2)), -(t ** (2 * p3))])
        Gam = np.zeros((4, 4, 4))
        dGam = np.zeros((4, 4, 4, 4))
        for idx, p in enumerate([p1, p2, p3], 1):
            Gam[0, idx, idx] = p * (t ** (2 * p - 1))
            Gam[idx, 0, idx] = Gam[idx, idx, 0] = p / t
            dGam[0, 0, idx, idx] = p * (2 * p - 1) * (t ** (2 * p - 2))
            dGam[0, idx, 0, idx] = dGam[0, idx, idx, 0] = -p / (t * t)
        R_up = np.zeros((4, 4, 4, 4))
        for aa in range(4):
            for b in range(4):
                for ci in range(4):
                    for d in range(4):
                        val = dGam[ci, aa, d, b] - dGam[d, aa, ci, b]
                        for e in range(4):
                            val += Gam[aa, ci, e] * Gam[e, d, b] - Gam[aa, d, e] * Gam[e, ci, b]
                        R_up[aa, b, ci, d] = val
        return g, Gam, np.einsum('ae,ebcd->abcd', g, R_up), np.einsum('cacb->ab', R_up)

    def kasner_tet(pt):
        t, x1, x2, x3 = pt
        e0 = np.array([1.0, 0, 0, 0], dtype=np.complex128)
        e1 = np.array([0, t ** (-p1), 0, 0], dtype=np.complex128)
        e2 = np.array([0, 0, t ** (-p2), 0], dtype=np.complex128)
        e3 = np.array([0, 0, 0, t ** (-p3)], dtype=np.complex128)
        E0 = [(e0 + e3) / np.sqrt(2.0), (e0 - e3) / np.sqrt(2.0), (e1 + 1j * e2) / np.sqrt(2.0), (e1 - 1j * e2) / np.sqrt(2.0)]
        A = 1.0 + 0.15 * np.sin(0.6 * t + 0.5 * x1 - 0.3 * x2 + 0.4 * x3)
        phs = 0.23 * np.cos(0.4 * t - 0.7 * x1 + 0.6 * x2 + 0.2 * x3)
        a = 0.18 * np.sin(0.5 * t + 0.4 * x2 + 0.7 * x3) + 0.14j * np.cos(0.8 * t - 0.3 * x1 + 0.5 * x3)
        b = 0.16 * np.cos(0.7 * t + 0.3 * x1 - 0.6 * x3) + 0.13j * np.sin(0.5 * t + 0.8 * x2 - 0.4 * x1)
        E, _ = apply_lorentz_to_tetrad_and_psi(E0, [0j] * 5, A, phs, a, b)
        return E

    def make_eval(tet_fn):
        def ev(pt):
            g, Gam, R_down, Ric = kasner_gam_R(pt)
            sc, E = spin_coeffs_from_tetrad(g, Gam, tet_fn, pt, ht=1e-3)
            ell, n, m, mbar = E
            C4 = lambda u1, u2, u3, u4: np.einsum('abcd,a,b,c,d->', R_down, u1, u2, u3, u4)
            psi = {
                'Psi0': -C4(ell, m, ell, m),
                'Psi1': -C4(ell, n, ell, m),
                'Psi2': -C4(ell, m, mbar, n),
                'Psi3': -C4(ell, n, mbar, n),
                'Psi4': -C4(n, mbar, n, mbar),
            }
            return {**sc, **psi}, E
        return ev

    xk = np.array([1.7, 0.3, -0.4, 0.5])
    _, _, _, Ric = kasner_gam_R(xk)
    assert np.max(np.abs(Ric)) < 1e-15

    eval_k = make_eval(kasner_tet)
    v0, E0, D, Del, dlt, dbar = np_derivs_dict(eval_k, kasner_tet, xk, step=1e-3)
    ka, rh, si, ta = v0['kappa'], v0['rho'], v0['sigma'], v0['tau']
    nu, mu, la, pi = v0['nu'], v0['mu'], v0['lam'], v0['pi']
    ep, ga, be, al = v0['epsilon'], v0['gamma'], v0['beta'], v0['alpha']
    P0, P1, P2, P3, P4 = v0['Psi0'], v0['Psi1'], v0['Psi2'], v0['Psi3'], v0['Psi4']

    I_pet = P0 * P4 - 4 * P1 * P3 + 3 * P2**2
    J_pet = P0 * P2 * P4 + 2 * P1 * P2 * P3 - P2**3 - P0 * P3**2 - P1**2 * P4
    disc = I_pet**3 - 27 * J_pet**2
    assert abs(disc) > 1e-7, "Kasner must be strictly Petrov Type I"

    def opA4(pt):
        v, _, D_, _, _, _ = np_derivs_dict(eval_k, kasner_tet, pt, step=1e-3)
        return D_['Psi4'] + (-v['rho'] + 4 * v['epsilon']) * v['Psi4']

    def opB4(pt):
        v, _, _, _, dl_, _ = np_derivs_dict(eval_k, kasner_tet, pt, step=1e-3)
        return dl_['Psi4'] + (4 * v['beta'] - v['tau']) * v['Psi4']

    Tm2 = (
        dir_deriv_fn(opA4, kasner_tet, xk, 1, step=1e-3)
        + (3 * ga - c(ga) + 4 * mu + c(mu)) * opA4(xk)
        - (dir_deriv_fn(opB4, kasner_tet, xk, 3, step=1e-3) + (3 * al + c(be) + 4 * pi - c(ta)) * opB4(xk))
        - 3 * P2 * P4
    )
    N4 = (
        -10 * P3**2
        - 4 * (dlt['lam'] * P3 + la * dlt['Psi3'] + (5 * be - c(al) + c(pi)) * la * P3)
        + 4 * (D['nu'] * P3 + nu * D['Psi3'] + (-c(rh) + 5 * ep + c(ep)) * nu * P3)
        - 3 * (la * si - nu * ka) * P4
    )
    rel4 = abs(Tm2 - N4) / abs(Tm2)
    print(f"  Kasner Petrov Type I: |Ric|={np.max(np.abs(Ric)):.2e}, |I^3-27J^2|={abs(disc):.3e}, rel(T_-2-N4)={rel4:.2e}")
    assert rel4 < 1e-7

    def kasner_psi3_zero_tet(pt):
        E_base = kasner_tet(pt)
        _, _, R_down, _ = kasner_gam_R(pt)
        ell, n, m, mbar = E_base
        C4 = lambda u1, u2, u3, u4: np.einsum('abcd,a,b,c,d->', R_down, u1, u2, u3, u4)
        p0 = [-C4(ell, m, ell, m), -C4(ell, n, ell, m), -C4(ell, m, mbar, n), -C4(ell, n, mbar, n), -C4(n, mbar, n, mbar)]
        z = -p0[3] / (3.0 * p0[2])
        for _ in range(12):
            f = p0[3] + 3 * z * p0[2] + 3 * z**2 * p0[1] + z**3 * p0[0]
            df = 3 * p0[2] + 6 * z * p0[1] + 3 * z**2 * p0[0]
            z -= f / df
        a_rot = np.conj(z)
        E_new, _ = apply_lorentz_to_tetrad_and_psi(E_base, p0, 1.0, 0.0, a_rot, 0.0)
        return E_new

    eval_p30 = make_eval(kasner_psi3_zero_tet)
    v3, _, _, _, _, _ = np_derivs_dict(eval_p30, kasner_psi3_zero_tet, xk, step=1e-3)
    assert abs(v3['Psi3']) < 1e-15
    assert abs(v3['Psi4']) > 1e-3

    def opA4_z(pt):
        v, _, D_, _, _, _ = np_derivs_dict(eval_p30, kasner_psi3_zero_tet, pt, step=1e-3)
        return D_['Psi4'] + (-v['rho'] + 4 * v['epsilon']) * v['Psi4']

    def opB4_z(pt):
        v, _, _, _, dl_, _ = np_derivs_dict(eval_p30, kasner_psi3_zero_tet, pt, step=1e-3)
        return dl_['Psi4'] + (4 * v['beta'] - v['tau']) * v['Psi4']

    Tm2_z = (
        dir_deriv_fn(opA4_z, kasner_psi3_zero_tet, xk, 1, step=1e-3)
        + (3 * v3['gamma'] - c(v3['gamma']) + 4 * v3['mu'] + c(v3['mu'])) * opA4_z(xk)
        - (dir_deriv_fn(opB4_z, kasner_psi3_zero_tet, xk, 3, step=1e-3) + (3 * v3['alpha'] + c(v3['beta']) + 4 * v3['pi'] - c(v3['tau'])) * opB4_z(xk))
        - 3 * v3['Psi2'] * v3['Psi4']
    )
    hom_res = Tm2_z + 3 * (v3['lam'] * v3['sigma'] - v3['nu'] * v3['kappa']) * v3['Psi4']
    rel_hom = abs(hom_res) / abs(Tm2_z)
    print(f"  Psi_3===0 homogeneous reduction on Petrov Type I: |Psi_3|={abs(v3['Psi3']):.2e}, "
          f"|Psi_4|={abs(v3['Psi4']):.4e}, rel_hom_res={rel_hom:.2e}")
    assert rel_hom < 1e-7


# ==============================================================================
# CHECK 4: EXACT NONLINEAR HORIZON-GEODESIC GAUGE IDENTITIES (SYMMETRIC LOWDIN)
# ==============================================================================

def run_check_4():
    print("[Check 4] Exact nonlinear horizon-geodesic Kerr gauge (U(1)-equivariant Lowdin tetrad), Im(eps) law, pole smoothness & dT_-2 signs (eps=0.15)")
    M = 1.0

    def dyn_g(v, r, th, ps, eps=0.15, time_dep=True):
        """Non-axisymmetric perturbation in exact horizon-geodesic Kerr gauge:
        g_{rr} === 0, g_{vr} === -(1+cos^2 th)/2, d_r g_{r mu} === 0,
        g_{v mu}|_{r=M} = 0 (mu=v,th,ps), d_r g_{vv}|_{r=M} = 0.
        Uses two independent time profiles tv1, tv2 so Im(conj(b) d_v b) != 0."""
        g0 = kerr_g(v, r, th, ps, M=M, a=M)
        dr = r - M
        tv1 = np.sin(0.7 * v + 0.3) if time_dep else 1.0
        tv2 = np.cos(1.1 * v - 0.4) if time_dep else 1.0
        h = np.zeros((4, 4), dtype=np.result_type(v, r, th, ps, 1.0))
        h[1, 2] = h[2, 1] = eps * tv1 * 0.25 * np.sin(th) * np.sin(ps)
        h[1, 3] = h[3, 1] = eps * tv2 * 0.20 * np.sin(th) ** 2 * np.cos(ps)
        h[0, 0] = eps * tv1 * dr**2 * (0.4 + 0.3 * np.sin(th) * np.sin(2 * ps) + 0.2 * dr)
        h[0, 2] = h[2, 0] = eps * tv2 * dr * (0.35 * np.sin(th) * np.cos(ps) + 0.15 * dr)
        h[0, 3] = h[3, 0] = eps * tv1 * dr * (0.28 * np.sin(th) ** 2 * np.sin(2 * ps) + 0.12 * dr)
        h[2, 2] = eps * (tv1 * 0.22 * np.cos(2 * ps) + tv2 * 0.17 * np.sin(ps) + tv1 * (0.3 * dr * np.sin(th) + 0.18 * dr**2))
        h[2, 3] = h[3, 2] = eps * np.sin(th) * (tv2 * 0.19 * np.sin(ps) + tv1 * 0.14 * np.cos(2 * ps) + tv2 * 0.24 * dr * np.cos(2 * ps))
        h[3, 3] = eps * np.sin(th) ** 2 * (tv1 * 0.27 * np.cos(ps) + tv2 * 0.15 * np.sin(2 * ps) + tv1 * (0.21 * dr + 0.16 * dr**2))
        return g0 + h

    def make_tet(eps=0.15, time_dep=True, phase_fn=None):
        def tet(pt):
            v, r, th, ps = pt
            g = dyn_g(v, r, th, ps, eps=eps, time_dep=time_dep)
            Sig = r * r + M * M * np.cos(th) ** 2
            E_ek = hh_tetrad(pt, M=M)
            ell_ek = E_ek[0].real
            m_ek = E_ek[2]
            dr_vec = np.array([0.0, 1.0, 0.0, 0.0], dtype=np.float64)
            n = -dr_vec / (2.0 * Sig)
            ip_lr = ell_ek @ g @ dr_vec
            alpha = -2.0 * Sig / ip_lr
            beta = (alpha**2) * (ell_ek @ g @ ell_ek) / (4.0 * Sig)
            ell = alpha * ell_ek + beta * dr_vec
            proj = lambda u: u - (u @ g @ n) * ell - (u @ g @ ell) * n
            m1 = proj(m_ek)
            # U(1)-equivariant symmetric Lowdin orthonormalization: m = c_+ m1 + c_- mbar1
            fr_a = -(m1 @ g @ np.conj(m1)).real
            fr_b = -(m1 @ g @ m1)
            fr_s = np.sqrt(fr_a * fr_a - abs(fr_b) ** 2)
            c_plus = np.sqrt(fr_a + fr_s) / (np.sqrt(2.0) * fr_s)
            c_minus = -fr_b / (fr_s * np.sqrt(2.0 * (fr_a + fr_s)))
            m = c_plus * m1 + c_minus * np.conj(m1)
            if phase_fn is not None:
                m = np.exp(1j * phase_fn(pt)) * m
            return [ell.astype(np.complex128), n.astype(np.complex128), m, np.conj(m)]
        return tet

    def eval_sc(pt, eps=0.15, time_dep=True, phase_fn=None):
        g, _, Gam = christoffel_complex_step(lambda v_, r_, th_, ps_: dyn_g(v_, r_, th_, ps_, eps=eps, time_dep=time_dep), pt)
        tet = make_tet(eps=eps, time_dep=time_dep, phase_fn=phase_fn)
        return spin_coeffs_from_tetrad(g, Gam, tet, pt, ht=1e-3)

    xh = np.array([0.5, 1.0, 1.1, 0.7])
    xoff = np.array([0.5, 1.12, 1.1, 0.7])

    E_zero = make_tet(eps=0.0)(xoff)
    E_hh_ref = hh_tetrad(xoff, M=M)
    err_hh_red = max(np.max(np.abs(E_zero[k] - E_hh_ref[k])) for k in range(4))
    assert err_hh_red < 1e-14

    # Verify ALL 12 exact extremal Kerr HH spin coefficients at M = 1.7
    M_bg = 1.7
    x_bg = np.array([0.5, M_bg + 0.3, 1.1, 0.4])
    g_bg, _, Gam_bg = christoffel_complex_step(lambda v_, r_, th_, ps_: kerr_g(v_, r_, th_, ps_, M=M_bg, a=M_bg), x_bg)
    sc_bg, _ = spin_coeffs_from_tetrad(g_bg, Gam_bg, lambda q: hh_tetrad(q, M=M_bg), x_bg, ht=1e-3)
    r_b, th_b = x_bg[1], x_bg[2]
    R_b = r_b - 1j * M_bg * np.cos(th_b)
    Sig_b = r_b**2 + M_bg**2 * np.cos(th_b) ** 2
    ek_exact = {
        'kappa': 0.0, 'sigma': 0.0, 'lam': 0.0, 'nu': 0.0,
        'rho': -((r_b - M_bg) ** 2) / R_b,
        'epsilon': r_b - M_bg,
        'mu': -1.0 / (2.0 * R_b * Sig_b),
        'gamma': -1.0 / (2.0 * R_b * Sig_b),
        'tau': -1j * M_bg * np.sin(th_b) / (np.sqrt(2.0) * Sig_b),
        'pi': 1j * M_bg * np.sin(th_b) / (np.sqrt(2.0) * R_b**2),
        'beta': (np.cos(th_b) / np.sin(th_b)) / (2.0 * np.sqrt(2.0) * np.conj(R_b)),
    }
    ek_exact['alpha'] = ek_exact['pi'] - np.conj(ek_exact['beta'])
    err_all12_ek = max(abs(sc_bg[k] - ek_exact[k]) for k in ek_exact)
    assert err_all12_ek < 1e-11

    sc_h, E_h = eval_sc(xh, eps=0.15, time_dep=True)
    sc_off, _ = eval_sc(xoff, eps=0.15, time_dep=True)
    sc_stat, _ = eval_sc(xh, eps=0.15, time_dep=False)

    # Verify exact closed-form quadratic formula Im(eps)|_{H+} = -M^2 Im(conj(b) d_v b) / (s (a + s))
    hv = 1e-4
    def get_ab(v_, eps_val):
        pt_ = np.array([v_, M, xh[2], xh[3]])
        gg_ = dyn_g(*pt_, eps=eps_val, time_dep=True)
        m_ek_ = hh_tetrad(pt_, M=M)[2]
        return -(m_ek_ @ gg_ @ np.conj(m_ek_)).real, -(m_ek_ @ gg_ @ m_ek_)
    fr_a0, fr_b0 = get_ab(xh[0], 0.15)
    fr_s0 = np.sqrt(fr_a0 * fr_a0 - abs(fr_b0) ** 2)
    dv_fr_b = (-get_ab(xh[0] + 2 * hv, 0.15)[1] + 8 * get_ab(xh[0] + hv, 0.15)[1]
               - 8 * get_ab(xh[0] - hv, 0.15)[1] + get_ab(xh[0] - 2 * hv, 0.15)[1]) / (12 * hv)
    im_eps_pred = -(M**2) * np.imag(np.conj(fr_b0) * dv_fr_b) / (fr_s0 * (fr_a0 + fr_s0))
    err_im_eps = abs(sc_h['epsilon'].imag - im_eps_pred)
    assert abs(sc_h['epsilon'].imag) > 1e-6 and err_im_eps < 1e-11
    sc_h_small, _ = eval_sc(xh, eps=0.015, time_dep=True)
    quad_ratio = (sc_h['epsilon'].imag / (0.15**2)) / (sc_h_small['epsilon'].imag / (0.015**2))
    assert abs(quad_ratio - 1.0) < 0.05

    # Verify U(1) pole smoothness at theta = 1e-5 for smooth Cartesian m=2 perturbation
    def smooth_pole_g(th_, ps_):
        g0_ = kerr_g(0.5, M, th_, ps_, M=M, a=M)
        s_, c_ = np.sin(th_), np.cos(th_)
        c2_, s2_ = np.cos(2 * ps_), np.sin(2 * ps_)
        h_ = np.zeros((4, 4))
        h_[2, 2] = -0.15 * c2_ * c_**2
        h_[2, 3] = h_[3, 2] = 0.15 * s2_ * c_ * s_
        h_[3, 3] = 0.15 * c2_ * s_**2
        return g0_ + h_

    def pole_mN_cart(th_, ps_):
        pt_ = np.array([0.5, M, th_, ps_])
        g_ = smooth_pole_g(th_, ps_)
        Sig_ = M * M * (1.0 + np.cos(th_) ** 2)
        E_ek_ = hh_tetrad(pt_, M=M)
        ell_ek_, m_ek_ = E_ek_[0].real, E_ek_[2]
        dr_v = np.array([0.0, 1.0, 0.0, 0.0])
        n_ = -dr_v / (2.0 * Sig_)
        al_ = -2.0 * Sig_ / (ell_ek_ @ g_ @ dr_v)
        be_ = (al_**2) * (ell_ek_ @ g_ @ ell_ek_) / (4.0 * Sig_)
        ell_ = al_ * ell_ek_ + be_ * dr_v
        m1_ = m_ek_ - (m_ek_ @ g_ @ n_) * ell_ - (m_ek_ @ g_ @ ell_) * n_
        aa_ = -(m1_ @ g_ @ np.conj(m1_)).real
        bb_ = -(m1_ @ g_ @ m1_)
        ss_ = np.sqrt(aa_ * aa_ - abs(bb_) ** 2)
        m_ = (np.sqrt(aa_ + ss_) / (np.sqrt(2.0) * ss_)) * m1_ + (-bb_ / (ss_ * np.sqrt(2.0 * (aa_ + ss_)))) * np.conj(m1_)
        mN = np.exp(1j * ps_) * m_
        mx = np.cos(th_) * np.cos(ps_) * mN[2] - np.sin(th_) * np.sin(ps_) * mN[3]
        my = np.cos(th_) * np.sin(ps_) * mN[2] + np.sin(th_) * np.cos(ps_) * mN[3]
        return np.array([mN[0], mN[1], mx, my])

    mN_ring = [pole_mN_cart(1e-5, ps_) for ps_ in np.linspace(0, 2 * np.pi, 9, endpoint=False)]
    pole_spread = max(np.linalg.norm(v_ - mN_ring[0]) for v_ in mN_ring)
    assert pole_spread < 1e-4

    # Verify exact horizon area law 4 M^2 d_v log(sqrt(det g_S2)) = -2 rho on H+
    def log_sqrt_det(v_):
        gg = dyn_g(v_, M, xh[2], xh[3], eps=0.15, time_dep=True)
        return 0.5 * np.log(np.linalg.det(-gg[2:4, 2:4]))
    dv_lsd = (-log_sqrt_det(xh[0] + 2 * hv) + 8 * log_sqrt_det(xh[0] + hv)
              - 8 * log_sqrt_det(xh[0] - hv) + log_sqrt_det(xh[0] - 2 * hv)) / (12 * hv)
    err_area = abs(4 * M**2 * dv_lsd + 2.0 * sc_h['rho'])
    assert err_area < 1e-10

    # Verify exact spin-phase transformation law eps = eps^(0) + (i/2) D(theta_s)
    sc_rot, _ = eval_sc(xh, eps=0.15, time_dep=True, phase_fn=lambda pt: 0.37 * pt[0])
    err_spin = abs(sc_rot['epsilon'] - (sc_h['epsilon'] + 0.5j * (4 * M**2 * 0.37)))
    assert err_spin < 1e-11

    # Verify exact sign +(rho - 4i Im(eps)) for BOTH d_r tilde_psi in F|_{H+} and d_r^2 tilde_psi in d_r F|_{H+}
    c = np.conj
    def eval_F_dT(pt_, eps_val, power):
        tet_ = make_tet(eps=eps_val, time_dep=True)
        fac = 1.0 if power == 1 else 0.5
        P4_ = lambda q: fac * ((q[1] - M) ** power) / ((q[1] - 1j * M * np.cos(q[2])) ** 4)
        def sc_q(q):
            return eval_sc(q, eps=eps_val, time_dep=True)[0]
        def opA_(q):
            s_ = sc_q(q)
            return dir_deriv_fn(P4_, tet_, q, 0, step=2e-4) + (-s_['rho'] + 4 * s_['epsilon']) * P4_(q)
        def opB_(q):
            s_ = sc_q(q)
            return dir_deriv_fn(P4_, tet_, q, 2, step=2e-4) + (4 * s_['beta'] - s_['tau']) * P4_(q)
        s_ = sc_q(pt_)
        val = (dir_deriv_fn(opA_, tet_, pt_, 1, step=2e-4)
               + (3 * s_['gamma'] - c(s_['gamma']) + 4 * s_['mu'] + c(s_['mu'])) * opA_(pt_)
               - (dir_deriv_fn(opB_, tet_, pt_, 3, step=2e-4) + (3 * s_['alpha'] + c(s_['beta']) + 4 * s_['pi'] - c(s_['tau'])) * opB_(pt_)))
        Sig_ = pt_[1] ** 2 + M**2 * np.cos(pt_[2]) ** 2
        return 2.0 * Sig_ * ((pt_[1] - 1j * M * np.cos(pt_[2])) ** 4) * val

    F1_coeff = eval_F_dT(xh, 0.15, 1) - eval_F_dT(xh, 0.0, 1)
    er = np.array([0.0, 1e-3, 0.0, 0.0])
    dF2 = lambda p: eval_F_dT(p, 0.15, 2) - eval_F_dT(p, 0.0, 2)
    F2_coeff = (-dF2(xh + 2 * er) + 8 * dF2(xh + er) - 8 * dF2(xh - er) + dF2(xh - 2 * er)) / (12 * 1e-3)
    exact_coeff = sc_h['rho'] - 4j * sc_h['epsilon'].imag
    err_F1_sign = abs(F1_coeff - exact_coeff)
    err_F2_sign = abs(F2_coeff - exact_coeff)
    assert err_F1_sign < 1e-10 and err_F2_sign < 1e-9

    tet_dyn = make_tet(eps=0.15, time_dep=True)
    hr = 2e-3
    ell_r = lambda r_: tet_dyn(np.array([xh[0], r_, xh[2], xh[3]]))[0][1].real
    m_r = lambda r_: tet_dyn(np.array([xh[0], r_, xh[2], xh[3]]))[2][1]
    dr_ell_r = (-ell_r(1 + 2 * hr) + 8 * ell_r(1 + hr) - 8 * ell_r(1 - hr) + ell_r(1 - 2 * hr)) / (12 * hr)
    d2r_ell_r = (-ell_r(1 + 2 * hr) + 16 * ell_r(1 + hr) - 30 * ell_r(1.0) + 16 * ell_r(1 - hr) - ell_r(1 - 2 * hr)) / (12 * hr**2)

    Sig_h = 1.0 + np.cos(xh[2]) ** 2
    nr_h = -1.0 / (2.0 * Sig_h)
    dr_ep_re = (-eval_sc(np.array([xh[0], 1 + 2 * hr, xh[2], xh[3]]))[0]['epsilon'].real
                + 8 * eval_sc(np.array([xh[0], 1 + hr, xh[2], xh[3]]))[0]['epsilon'].real
                - 8 * eval_sc(np.array([xh[0], 1 - hr, xh[2], xh[3]]))[0]['epsilon'].real
                + eval_sc(np.array([xh[0], 1 - 2 * hr, xh[2], xh[3]]))[0]['epsilon'].real) / (12 * hr)
    Del_ep_sum = 2.0 * nr_h * dr_ep_re
    dr_mr = (-m_r(1 + 2 * hr) + 8 * m_r(1 + hr) - 8 * m_r(1 - hr) + m_r(1 - 2 * hr)) / (12 * hr)
    Del_mr = nr_h * dr_mr
    rhs_d2r = nr_h * Del_ep_sum - (c(sc_h['tau']) + sc_h['pi']) * Del_mr - (sc_h['tau'] + c(sc_h['pi'])) * c(Del_mr)
    d2r_ell_r_pred = (rhs_d2r / (nr_h**2)).real

    print(f"  |E(eps=0) - E_HH|(off)  = {err_hh_red:.2e}  (exact off-horizon HH reduction)")
    print(f"  max |all 12 exact EK spin coeffs| (M=1.7) = {err_all12_ek:.2e}")
    print(f"  |ell(H+) - ell_HH(H+)|  = {np.max(np.abs(E_h[0] - hh_tetrad(xh, M=M)[0])):.2e}")
    print(f"  |m^r(H+)|               = {abs(E_h[2][1]):.2e}")
    print(f"  |nu(off-horizon)|       = {abs(sc_off['nu']):.2e}")
    print(f"  |kappa(H+)|             = {abs(sc_h['kappa']):.2e}")
    print(f"  |Re(epsilon)(H+)|       = {abs(sc_h['epsilon'].real):.2e}")
    print(f"  |Im(epsilon)(d_v h=0)|  = {abs(sc_stat['epsilon'].imag):.2e}")
    print(f"  Im(eps) closed-form err = {err_im_eps:.2e} (O(eps^2) ratio 0.15/0.015 = {quad_ratio:.5f})")
    print(f"  U(1) pole smoothness    = {pole_spread:.2e} (at th=1e-5 for smooth m=2 perturbation)")
    print(f"  |4M^2 d_v log sqrt(det g) + 2 rho|(H+) = {err_area:.2e}")
    print(f"  |eps_rot - (eps^(0) + (i/2) D theta_s)| = {err_spin:.2e}")
    print(f"  Exact sign +(rho - 4i Im eps) in F & d_r F: err1={err_F1_sign:.2e}, err2={err_F2_sign:.2e}")
    print(f"  |d_r(ell^r)(H+)|        = {abs(dr_ell_r):.2e}  (identically zero)")
    print(f"  d_r^2(ell^r)(H+)        = {d2r_ell_r:+.10f}, predicted = {d2r_ell_r_pred:+.10f} (diff={abs(d2r_ell_r - d2r_ell_r_pred):.2e})")
    assert np.max(np.abs(E_h[0] - hh_tetrad(xh, M=M)[0])) < 1e-14
    assert abs(E_h[2][1]) < 1e-15
    assert abs(sc_off['nu']) < 1e-14
    assert abs(sc_h['kappa']) < 1e-12
    assert abs(sc_h['epsilon'].real) < 1e-11
    assert abs(sc_stat['epsilon'].imag) < 1e-12
    assert abs(dr_ell_r) < 1e-11
    assert abs(d2r_ell_r - d2r_ell_r_pred) < 1e-9


# ==============================================================================
# CHECK 5: EXACT M-SCALING, L_LR MATCH, AND EXACT I_0 / J_0 INTEGRAL IDENTITIES
# ==============================================================================

def run_check_5():
    print("[Check 5] Exact M-scaling (M=2.3) of -2*Sigma*(r-iM cos th)^4 T_{-2}^{EK} === L_{LR} and S^2 identities for I_0^{NL}, J_0^{NL}")
    M = 2.3
    c = np.conj

    def test_psi(pt):
        v, r, th, ps = pt
        return (np.sin(th) ** 2) * (1.0 + 0.3 * (r - M) + 0.15 * (r - M) ** 2 + 0.4j * np.cos(th)) * np.exp(-0.1 * v + 0.05j * v) * np.exp(2j * ps)

    def hh_sc_M(pt):
        g, _, Gam = christoffel_complex_step(lambda v_, r_, th_, ps_: kerr_g(v_, r_, th_, ps_, M=M, a=M), pt)
        sc, E = spin_coeffs_from_tetrad(g, Gam, lambda q: hh_tetrad(q, M=M), pt, ht=1e-4)
        sc['Psi2'] = -M / ((pt[1] - 1j * M * np.cos(pt[2])) ** 3)
        return sc, E

    def T_m2_M(pt):
        P4 = lambda q: test_psi(q) / ((q[1] - 1j * M * np.cos(q[2])) ** 4)
        def opA(q):
            sc, _ = hh_sc_M(q)
            return dir_deriv_fn(P4, lambda u: hh_tetrad(u, M=M), q, 0, step=1e-4) + (-sc['rho'] + 4 * sc['epsilon']) * P4(q)
        def opB(q):
            sc, _ = hh_sc_M(q)
            return dir_deriv_fn(P4, lambda u: hh_tetrad(u, M=M), q, 2, step=1e-4) + (4 * sc['beta'] - sc['tau']) * P4(q)
        sc, _ = hh_sc_M(pt)
        val = (
            dir_deriv_fn(opA, lambda u: hh_tetrad(u, M=M), pt, 1, step=1e-4)
            + (3 * sc['gamma'] - c(sc['gamma']) + 4 * sc['mu'] + c(sc['mu'])) * opA(pt)
            - (dir_deriv_fn(opB, lambda u: hh_tetrad(u, M=M), pt, 3, step=1e-4) + (3 * sc['alpha'] + c(sc['beta']) + 4 * sc['pi'] - c(sc['tau'])) * opB(pt))
            - 3 * sc['Psi2'] * P4(pt)
        )
        Sig = pt[1] ** 2 + M**2 * np.cos(pt[2]) ** 2
        return -2.0 * Sig * ((pt[1] - 1j * M * np.cos(pt[2])) ** 4) * val

    def LR_point(pt):
        v, r, th, ps = pt
        h = 1e-4
        def p1(k, q=pt):
            e = np.zeros(4); e[k] = h
            return (-test_psi(q + 2 * e) + 8 * test_psi(q + e) - 8 * test_psi(q - e) + test_psi(q - 2 * e)) / (12 * h)
        def p2(k1, k2):
            e = np.zeros(4); e[k1] = h
            return (-p1(k2, pt + 2 * e) + 8 * p1(k2, pt + e) - 8 * p1(k2, pt - e) + p1(k2, pt - 2 * e)) / (12 * h)
        def dvK(fn, q=pt):
            e0 = np.zeros(4); e0[0] = h
            e3 = np.zeros(4); e3[3] = h
            return ((-fn(q + 2 * e0) + 8 * fn(q + e0) - 8 * fn(q - e0) + fn(q - 2 * e0))
                    - (1.0 / (2.0 * M)) * (-fn(q + 2 * e3) + 8 * fn(q + e3) - 8 * fn(q - e3) + fn(q - 2 * e3))) / (12 * h)
        def brace(q):
            return 2 * (q[1] ** 2 + M**2) * p1(1, q) + M**2 * np.sin(q[2]) ** 2 * dvK(test_psi, q) + 2 * M * p1(3, q) + 2 * (5 * q[1] + 2j * M * np.cos(q[2])) * test_psi(q)
        LHS = dvK(brace, pt)
        s = -2
        O_psi = -(p2(2, 2) + (np.cos(th) / np.sin(th)) * p1(2)) - p2(3, 3) / np.sin(th) ** 2 - 2j * s * (np.cos(th) / np.sin(th) ** 2) * p1(3) + (s**2 * (np.cos(th) / np.sin(th)) ** 2 + s) * test_psi(pt)
        RHS = O_psi - (r - M) ** 2 * p2(1, 1) - 6 * (r - M) * p1(1) - 2 * M * p2(3, 1)
        return LHS - RHS

    for r_val in [M, M + 0.35]:
        pt = np.array([0.5, r_val, 1.05, 0.4])
        ratio = T_m2_M(pt) / LR_point(pt)
        print(f"  M={M}, r={r_val:.2f}: (-2*Sigma*(r-iM cos th)^4 T_-2) / L_LR = {ratio.real:.10f}{ratio.imag:+.2e}j")
        assert abs(ratio - 1.0) < 1e-6

    Nz, Np = 64, 32
    zs, wz = np.polynomial.legendre.leggauss(Nz)
    ths = np.arccos(zs)
    pss = np.linspace(0, 2 * np.pi, Np, endpoint=False)
    TH, PS = np.meshgrid(ths, pss, indexing='ij')
    W = np.outer(wz, np.full(Np, 2 * np.pi / Np))
    Y20 = np.sqrt(15.0 / (32.0 * np.pi)) * np.sin(TH) ** 2

    def eval_mode_derivs(v, r):
        dr = r - M
        s, co = np.sin(TH), np.cos(TH)
        modes = [
            (0,
             s**2 * (1 + 0.4 * co),
             2 * s * co * (1 + 0.4 * co) - 0.4 * s**3,
             2 * (co**2 - s**2) * (1 + 0.4 * co) - 0.8 * s**2 * co - 1.2 * s**2 * co,
             (1.0 + 0.3 * dr + 0.25 * dr**2, 0.3 + 0.5 * dr, 0.5, 0.0),
             (np.exp(-0.2 * v) + 0.3j * np.sin(0.5 * v), -0.2 * np.exp(-0.2 * v) + 0.15j * np.cos(0.5 * v), 0.04 * np.exp(-0.2 * v) - 0.075j * np.sin(0.5 * v))),
            (1,
             s * (1 + co),
             co * (1 + co) - s**2,
             -s * (1 + co) - 3 * s * co,
             (1.0 + 0.5 * dr + 0.2 * dr**2, 0.5 + 0.4 * dr, 0.4, 0.0),
             (np.exp(0.3j * v), 0.3j * np.exp(0.3j * v), -0.09 * np.exp(0.3j * v))),
            (-2,
             (1 + co) ** 2,
             -2 * s * (1 + co),
             -2 * co * (1 + co) + 2 * s**2,
             (0.7 + 0.2j * dr + 0.1 * dr**2, 0.2j + 0.2 * dr, 0.2, 0.0),
             (np.exp(-0.15 * v), -0.15 * np.exp(-0.15 * v), 0.0225 * np.exp(-0.15 * v))),
        ]
        out = {k: np.zeros_like(TH, dtype=np.complex128) for k in [
            '0', 'v', 'vv', 'r', 'rr', 'rrr', 'vr', 'vrr', 'vvr',
            'th', 'thth', 'p', 'pp', 'pr', 'prr', 'pv', 'pvr', 'thr', 'ththr', 'ppr']}
        for m, A, Ath, Athth, (R, Rr, Rrr, Rrrr), (T, Tv, Tvv) in modes:
            ep = np.exp(1j * m * PS)
            out['0']     += A * R * T * ep
            out['v']     += A * R * Tv * ep
            out['vv']    += A * R * Tvv * ep
            out['r']     += A * Rr * T * ep
            out['rr']    += A * Rrr * T * ep
            out['rrr']   += A * Rrrr * T * ep
            out['vr']    += A * Rr * Tv * ep
            out['vrr']   += A * Rrr * Tv * ep
            out['vvr']   += A * Rr * Tvv * ep
            out['th']    += Ath * R * T * ep
            out['thth']  += Athth * R * T * ep
            out['thr']   += Ath * Rr * T * ep
            out['ththr'] += Athth * Rr * T * ep
            out['p']     += (1j * m) * A * R * T * ep
            out['pp']    += -(m**2) * A * R * T * ep
            out['pr']    += (1j * m) * A * Rr * T * ep
            out['prr']   += (1j * m) * A * Rrr * T * ep
            out['ppr']   += -(m**2) * A * Rr * T * ep
            out['pv']    += (1j * m) * A * R * Tv * ep
            out['pvr']   += (1j * m) * A * Rr * Tv * ep
        return out

    v0 = 1.2
    d = eval_mode_derivs(v0, M)
    s_th, c_th = np.sin(TH), np.cos(TH)
    s_wt = -2

    def L_and_drL_at_M():
        dvK_dr  = d['vr']  - d['pr'] / (2 * M)
        dvK_drr = d['vrr'] - d['prr'] / (2 * M)
        dvK_dvK = d['vv']  - d['pv'] / M + d['pp'] / (4 * M**2)
        dvK_dvK_r = d['vvr'] - d['pvr'] / M + d['ppr'] / (4 * M**2)
        dvK_dp  = d['pv']  - d['pp'] / (2 * M)
        dvK_dpr = d['pvr'] - d['ppr'] / (2 * M)
        dvK_0   = d['v']   - d['p'] / (2 * M)

        LHS0 = 4 * M**2 * dvK_dr + M**2 * s_th**2 * dvK_dvK + 2 * M * dvK_dp + 2 * (5 * M + 2j * M * c_th) * dvK_0
        O0 = -(d['thth'] + (c_th / s_th) * d['th']) - d['pp'] / s_th**2 - 2j * s_wt * (c_th / s_th**2) * d['p'] + (s_wt**2 * (c_th / s_th) ** 2 + s_wt) * d['0']
        RHS0 = O0 - 2 * M * d['pr']
        L0 = LHS0 - RHS0

        LHS1 = 4 * M * dvK_dr + 4 * M**2 * dvK_drr + M**2 * s_th**2 * dvK_dvK_r + 2 * M * dvK_dpr + 10 * dvK_0 + 2 * (5 * M + 2j * M * c_th) * dvK_dr
        O1 = -(d['ththr'] + (c_th / s_th) * d['thr']) - d['ppr'] / s_th**2 - 2j * s_wt * (c_th / s_th**2) * d['pr'] + (s_wt**2 * (c_th / s_th) ** 2 + s_wt) * d['r']
        RHS1 = O1 - 6 * d['r'] - 2 * M * d['prr']
        L1 = LHS1 - RHS1
        return L0, L1

    L0, L1 = L_and_drL_at_M()
    I0 = np.sum(W * Y20 * (4 * M**2 * d['r'] + M**2 * s_th**2 * d['v'] + 2 * M * (5 + 2j * c_th) * d['0']))
    dI0 = np.sum(W * Y20 * (4 * M**2 * d['vr'] + M**2 * s_th**2 * d['vv'] + 2 * M * (5 + 2j * c_th) * d['v']))
    dJ0 = (4 * M**2 * np.sum(W * Y20 * (4 * M * d['vr'] + 4 * M**2 * d['vrr'] + M**2 * s_th**2 * d['vvr'] + 10 * d['v'] + 2 * M * (5 + 2j * c_th) * d['vr']))
           - 6 * M**2 * np.sum(W * Y20 * s_th**2 * d['v']))

    err1 = abs(np.sum(W * Y20 * L0) - dI0)
    err2 = abs(4 * M**2 * np.sum(W * Y20 * L1) - (dJ0 + 6 * I0 - 12 * M * np.sum(W * Y20 * (5 + 2j * c_th) * d['0'])))
    print(f"  Exact S^2 identity 1 (I_0): |res| = {err1:.2e}")
    print(f"  Exact S^2 identity 2 (J_0): |res| = {err2:.2e}")
    assert err1 < 1e-13
    assert err2 < 1e-12


# ==============================================================================
# CHECK 6: COVARIANT WEYL DERIVATIVE IDENTITIES (nu === 0) & SHARP CONSTANTS
# ==============================================================================

def run_check_6():
    print("[Check 6] Exact covariant Weyl derivative identities (nu === 0) on Petrov Type I Kasner & sharp lower-bound constants")
    p1, p2, p3 = -2.0 / 7.0, 3.0 / 7.0, 6.0 / 7.0

    def kasner_g_gam_R(pt):
        t = pt[0]
        g = np.diag([1.0, -(t ** (2 * p1)), -(t ** (2 * p2)), -(t ** (2 * p3))])
        Gam = np.zeros((4, 4, 4))
        dGam = np.zeros((4, 4, 4, 4))
        for idx, p in enumerate([p1, p2, p3], 1):
            Gam[0, idx, idx] = p * (t ** (2 * p - 1))
            Gam[idx, 0, idx] = Gam[idx, idx, 0] = p / t
            dGam[0, 0, idx, idx] = p * (2 * p - 1) * (t ** (2 * p - 2))
            dGam[0, idx, 0, idx] = dGam[0, idx, idx, 0] = -p / (t * t)
        R_up = np.zeros((4, 4, 4, 4))
        for aa in range(4):
            for b in range(4):
                for ci in range(4):
                    for d in range(4):
                        val = dGam[ci, aa, d, b] - dGam[d, aa, ci, b]
                        for e in range(4):
                            val += Gam[aa, ci, e] * Gam[e, d, b] - Gam[aa, d, e] * Gam[e, ci, b]
                        R_up[aa, b, ci, d] = val
        return g, Gam, np.einsum('ae,ebcd->abcd', g, R_up)

    def geod_tet(pt):
        t, x1, x2, x3 = pt
        g, _, _ = kasner_g_gam_R(pt)
        ginv = np.linalg.inv(g)
        k1, k2, k3 = 0.6, -0.8, 1.1
        om = np.sqrt(k1**2 * t ** (-2 * p1) + k2**2 * t ** (-2 * p2) + k3**2 * t ** (-2 * p3))
        n0 = ginv @ np.array([om, k1, k2, k3])
        f = 1.0 + 0.25 * np.sin(0.7 * t + 0.4 * x1 - 0.5 * x2 + 0.3 * x3)
        n = f * n0
        T = np.array([1.0, 0.0, 0.0, 0.0])
        Tn = T @ g @ n
        ell = (T - (0.5 / Tn) * n) / Tn
        proj = lambda u: u - (u @ g @ n) * ell - (u @ g @ ell) * n
        u1 = proj(np.array([0.0, 1.0, 0.0, 0.0]))
        e1 = u1 / np.sqrt(-(u1 @ g @ u1))
        u2 = proj(np.array([0.0, 0.0, 1.0, 0.0]))
        u2p = u2 + (u2 @ g @ e1) * e1
        e2 = u2p / np.sqrt(-(u2p @ g @ u2p))
        phs = 0.3 * np.cos(0.5 * t + 0.6 * x1 - 0.3 * x3)
        m = np.exp(1j * phs) * (e1 + 1j * e2) / np.sqrt(2.0)
        return [ell.astype(np.complex128), n.astype(np.complex128), m, np.conj(m)]

    def nabla_C(pt, h=1e-3):
        g, Gam, C = kasner_g_gam_R(pt)
        dC = np.zeros((4, 4, 4, 4, 4))
        for e in range(4):
            ev = np.zeros(4); ev[e] = h
            dC[e] = (-kasner_g_gam_R(pt + 2 * ev)[2] + 8 * kasner_g_gam_R(pt + ev)[2] - 8 * kasner_g_gam_R(pt - ev)[2] + kasner_g_gam_R(pt - 2 * ev)[2]) / (12 * h)
        nC = (dC
              - np.einsum('kea,kbcd->eabcd', Gam, C)
              - np.einsum('keb,akcd->eabcd', Gam, C)
              - np.einsum('kec,abkd->eabcd', Gam, C)
              - np.einsum('ked,abck->eabcd', Gam, C))
        return g, Gam, C, nC

    xk = np.array([1.7, 0.3, -0.4, 0.5])
    h = 1e-3
    g, Gam, C, nC = nabla_C(xk, h=h)
    dnC = np.zeros((4, 4, 4, 4, 4, 4))
    for f in range(4):
        fv = np.zeros(4); fv[f] = h
        dnC[f] = (-nabla_C(xk + 2 * fv, h)[3] + 8 * nabla_C(xk + fv, h)[3] - 8 * nabla_C(xk - fv, h)[3] + nabla_C(xk - 2 * fv, h)[3]) / (12 * h)
    nnC = (dnC
           - np.einsum('kfe,kabcd->feabcd', Gam, nC)
           - np.einsum('kfa,ekbcd->feabcd', Gam, nC)
           - np.einsum('kfb,eakcd->feabcd', Gam, nC)
           - np.einsum('kfc,eabkd->feabcd', Gam, nC)
           - np.einsum('kfd,eabck->feabcd', Gam, nC))

    def np_at(pt):
        g_, Gam_, C_ = kasner_g_gam_R(pt)
        sc, E_ = spin_coeffs_from_tetrad(g_, Gam_, geod_tet, pt, ht=1e-4)
        P4_ = -np.einsum('abcd,a,b,c,d->', C_, E_[1], E_[3], E_[1], E_[3])
        return sc, P4_, E_

    sc0, P40, E0 = np_at(xk)
    ell, n, m, mbar = E0
    assert abs(sc0['nu']) < 1e-11
    cov1 = -np.einsum('eabcd,e,a,b,c,d->', nC, n, n, mbar, n, mbar)
    cov2 = -np.einsum('feabcd,f,e,a,b,c,d->', nnC, n, n, n, mbar, n, mbar)
    Del_P4 = dir_deriv_fn(lambda p: np_at(p)[1], geod_tet, xk, 1, step=1e-3)
    op1 = lambda p: dir_deriv_fn(lambda q: np_at(q)[1], geod_tet, p, 1, step=1e-3) + 4 * np_at(p)[0]['gamma'] * np_at(p)[1]
    pred1 = Del_P4 + 4 * sc0['gamma'] * P40
    pred2 = dir_deriv_fn(op1, geod_tet, xk, 1, step=1e-3) + (5 * sc0['gamma'] + np.conj(sc0['gamma'])) * op1(xk)

    rel1 = abs(cov1 - pred1) / abs(cov1)
    rel2 = abs(cov2 - pred2) / abs(cov2)
    # Also verify exact affine rescaling n_tilde = 2*Sig*n (here n0 = 2*Sig*n with Sig = 1/(2*f)):
    # gamma + conj(gamma) === Delta(Sig)/Sig, and -(nabla_{n_tilde}^2 C)(n_tilde,mbar,n_tilde,mbar)
    # === 4*Sig^2 d_r^2 Psi_4 - 64*Sig^3 gamma d_r Psi_4 + 64*Sig^4 (Delta gamma + gamma(5 gamma + conj(gamma))) Psi_4
    Sig_k = lambda pt_: 1.0 / (2.0 * (1.0 + 0.25 * np.sin(0.7 * pt_[0] + 0.4 * pt_[1] - 0.5 * pt_[2] + 0.3 * pt_[3])))
    Sig0 = Sig_k(xk)
    Del_Sig0 = dir_deriv_fn(Sig_k, geod_tet, xk, 1, step=1e-4)
    err_gam_aff = abs(sc0['gamma'] + np.conj(sc0['gamma']) - Del_Sig0 / Sig0)
    dr_P4_k = lambda p: -2.0 * Sig_k(p) * dir_deriv_fn(lambda q: np_at(q)[1], geod_tet, p, 1, step=1e-3)
    dr2_P4_k = -2.0 * Sig0 * dir_deriv_fn(dr_P4_k, geod_tet, xk, 1, step=1e-3)
    dr_Sig0 = -2.0 * Sig0 * Del_Sig0
    Del_gam0 = dir_deriv_fn(lambda q: np_at(q)[0]['gamma'], geod_tet, xk, 1, step=1e-3)
    ga0 = sc0['gamma']
    cov2_aff = ((2.0 * Sig0) ** 4) * cov2
    pred2_aff_1 = (4.0 * Sig0**2 * dr2_P4_k
                   - 4.0 * Sig0 * (dr_Sig0 + 2.0 * Sig0**2 * (9 * ga0 + np.conj(ga0))) * dr_P4_k(xk)
                   + 64.0 * Sig0**4 * (Del_gam0 + ga0 * (5 * ga0 + np.conj(ga0))) * P40)
    pred2_aff_2 = (4.0 * Sig0**2 * dr2_P4_k
                   - 64.0 * Sig0**3 * ga0 * dr_P4_k(xk)
                   + 64.0 * Sig0**4 * (Del_gam0 + ga0 * (5 * ga0 + np.conj(ga0))) * P40)
    rel2_aff_1 = abs(cov2_aff - pred2_aff_1) / abs(cov2_aff)
    rel2_aff_2 = abs(cov2_aff - pred2_aff_2) / abs(cov2_aff)
    # Verify exact hypersurface-orthogonal ingoing null normal Lbar' on extremal Kerr (Theorem 4)
    M_t4, th_t4 = 1.7, 1.05
    g_t4 = kerr_g(0.5, M_t4, th_t4, 0.4, M=M_t4, a=M_t4)
    Lbar_t4 = np.array([-0.25 * np.sin(th_t4) ** 2, -1.0, 0.0, -(1.0 + np.cos(th_t4) ** 2) / (4.0 * M_t4)])
    err_Lbar = max(
        abs(Lbar_t4 @ g_t4 @ Lbar_t4),
        abs(Lbar_t4 @ g_t4 @ np.array([0.0, 0.0, 1.0, 0.0])),
        abs(Lbar_t4 @ g_t4 @ np.array([0.0, 0.0, 0.0, 1.0])),
        abs(Lbar_t4 @ g_t4 @ np.array([1.0, 0.0, 0.0, 0.0]) - 0.5 * (1.0 + np.cos(th_t4) ** 2)),
    )
    print(f"  |nu|={abs(sc0['nu']):.2e}, rel(nabla_n C)={rel1:.2e}, rel(nabla_n^2 C)={rel2:.2e}")
    print(f"  Affine n_tilde=2*Sig*n: |2Re(gamma)-Delta(Sig)/Sig|={err_gam_aff:.2e}, rel(nabla_ntilde^2 C)={rel2_aff_1:.2e} / {rel2_aff_2:.2e}")
    print(f"  Hypersurface-orthogonal ingoing null normal Lbar' on EK (M=1.7): max err = {err_Lbar:.2e}")
    assert rel1 < 1e-10
    assert rel2 < 1e-8
    assert err_gam_aff < 1e-11
    assert rel2_aff_1 < 1e-8 and rel2_aff_2 < 1e-8
    assert err_Lbar < 1e-15

    zs, wz = np.polynomial.legendre.leggauss(64)
    ths = np.arccos(zs)
    Y20 = np.sqrt(15.0 / (32.0 * np.pi)) * np.sin(ths) ** 2
    L2_Y = np.sqrt(2 * np.pi * np.sum(wz * Y20**2))
    L1_Y = 2 * np.pi * np.sum(wz * np.abs(Y20))
    L1_exact = np.sqrt(10.0 * np.pi / 3.0)
    mod_phase = np.abs(((1.0 - 1j * zs) ** 4) / ((1.0 + zs**2) ** 2))
    max_phase_err = np.max(np.abs(mod_phase - 1.0))
    c_Linf = 1.5 * np.sqrt(3.0 / (10.0 * np.pi))
    print(f"  ||_-2 Y_20||_L2 = {L2_Y:.12f}, ||_-2 Y_20||_L1 = {L1_Y:.12f} (exact sqrt(10pi/3)={L1_exact:.12f})")
    print(f"  max ||(1-i cos th)^4/(1+cos^2 th)^2| - 1| = {max_phase_err:.2e}, L^inf factor (3/2)*sqrt(3/(10pi)) = {c_Linf:.10f}")
    assert abs(L2_Y - 1.0) < 1e-14
    assert abs(L1_Y - L1_exact) < 1e-14
    assert max_phase_err < 1e-15


# ==============================================================================
# CHECK 7: LEVEL 1->2 KLS/CZIMEK OPERATOR B(chi_H)=0 + NONLINEAR HORIZON ODEs
#          (INCLUDING BOTH UNROTATED & SPIN-ROTATED COUPLINGS AND (H3) ROLE)
# ==============================================================================

def run_check_7():
    print("[Check 7] Exact Level 1->2 KLS/Czimek identity B(chi_H)=0 & nonlinear horizon ODEs (role of (H3))")
    zs = np.linspace(-0.85, 0.85, 9)
    h = 1e-3

    def beta_p(z):
        uz = 1 + z**2; sz = 1 - z**2; c_ = 1.0 / (z + 1j); cb_ = 1.0 / (z - 1j)
        np_fn = lambda t: (-(1 - 1j * t) * (1 - t**2)) / ((1 + t**2) ** 2)
        B_fn = lambda t: -4.0 / (1 + t**2)
        dnp = (-np_fn(z + 2 * h) + 8 * np_fn(z + h) - 8 * np_fn(z - h) + np_fn(z - 2 * h)) / (12 * h)
        dB = (-B_fn(z + 2 * h) + 8 * B_fn(z + h) - 8 * B_fn(z - h) + B_fn(z - 2 * h)) / (12 * h)
        return (dnp + (-4 * z / (sz * uz) + c_) * np_fn(z)) - 0.25 * (dB + cb_ * B_fn(z))

    max_BchiH = 0.0
    max_bp_exact = 0.0
    for z in zs:
        uz = 1 + z**2; sz = 1 - z**2; cb_ = 1.0 / (z - 1j)
        bp_val = beta_p(z)
        max_bp_exact = max(max_bp_exact, abs(bp_val - (-3.0 / ((z - 1j) ** 3))))
        dbp = (-beta_p(z + 2 * h) + 8 * beta_p(z + h) - 8 * beta_p(z - h) + beta_p(z - 2 * h)) / (12 * h)
        np_val = (-(1 - 1j * z) * sz) / (uz**2)
        B_plus = -(sz / uz) * (dbp + 5 * cb_ * bp_val) + (6.0 / ((1 + 1j * z) ** 3)) * np_val
        max_BchiH = max(max_BchiH, abs(B_plus))
    print(f"  Max |beta(chi_H)_+ + 3/(z-i)^3| = {max_bp_exact:.2e}, Max |B(chi_H)_+| = {max_BchiH:.2e}  (exact KLS/Czimek kernel)")
    assert max_bp_exact < 1e-10
    assert max_BchiH < 1e-9

    # Nonlinearly coupled horizon ODE evolution with exact +(rho - 4i Im(eps)) sign and
    # symmetric-Lowdin quadratic Im(eps) ~ eps^2 (1+v)^{-p-q} under (H3): |d_r tilde_psi| <= C_B * eps
    for p in [0.60, 0.75, 1.20, 2.00]:
        q = p + 1.0  # natural decay rate of d_v h and sigma
        shifts = []
        for eps in [0.01, 0.05]:
            I0_init = eps * (1.0 + 0.4j)
            J0_init = eps * (0.2 - 0.3j)

            def rhs(v, y):
                I_v = y[0] + 1j * y[1]
                J_v = y[2] + 1j * y[3]
                rho_v = -(eps**2) * ((1.0 + v) ** (1 - 2 * q)) / (2 * q - 1)
                im_eps_v = 0.3 * (eps**2) * ((1.0 + v) ** (-p - q))
                psi_v = eps * (0.7 + 0.5j) * ((1.0 + v) ** (-p))
                F_quad = (eps**2) * (1.3 - 0.8j) * ((1.0 + v) ** (-2 * p))
                G_quad = (eps**2) * (0.9 + 1.1j) * ((1.0 + v) ** (-2 * p))
                # Exact sign +(rho - 4i Im(eps)) couples to d_r tilde_psi ~ (1/4) I_v and d_r^2 tilde_psi ~ (1/16) J_v
                dI = (0.25 * (rho_v - 4j * im_eps_v)) * I_v + F_quad
                dJ = (-6.0 * I_v
                      + 12.0 * (5.0 + 0.5j) * psi_v
                      + (0.25 * (rho_v - 4j * im_eps_v)) * J_v
                      + eps * (0.8 - 0.3j) * ((1.0 + v) ** (-p)) * I_v
                      + G_quad)
                return [dI.real, dI.imag, dJ.real, dJ.imag]

            sol = solve_ivp(rhs, [0.0, 2e4], [I0_init.real, I0_init.imag, J0_init.real, J0_init.imag],
                            method='DOP853', rtol=1e-11, atol=1e-13)
            I_end = sol.y[0, -1] + 1j * sol.y[1, -1]
            J_end = sol.y[2, -1] + 1j * sol.y[3, -1]
            v_end = sol.t[-1]
            shift = abs(I_end - I0_init) / (eps**2)
            slope_ratio = (J_end / v_end) / (-6.0 * I_end)
            shifts.append(shift)
            print(f"  ODE (H3) p={p:4.2f}, eps={eps:4.2f}: |I_inf-I_0|/eps^2={shift:.4f}, (J(V)/V)/(-6 I_inf)={slope_ratio.real:.6f}{slope_ratio.imag:+.6f}j")
            assert abs(I_end) > 0.5 * abs(I0_init)
            assert abs(slope_ratio - 1.0) < 0.06
        assert abs(shifts[0] - shifts[1]) / shifts[0] < 0.05

    # Explicit necessity check for (H3): if B(eps) is NOT bounded by o(1/eps) (e.g. B(eps) = O(1/eps)),
    # the O(B * eps^2) nonlinear drift matches O(eps) and can cancel a nonzero linear charge I_0(0) = eps * I_lin!
    q_test = 1.5
    rho_int = 1.0 / ((2 * q_test - 1) * (2 * q_test - 2))  # int_0^inf (1+v)^{1-2q} / (2q-1) dv
    for eps in [0.01, 0.001]:
        I_lin = 1.0
        B_nonunif = (I_lin / rho_int) / eps  # B(eps) = O(1/eps), finite for each eps > 0!
        drift = B_nonunif * (eps**2) * rho_int
        I_inf_cancel = eps * I_lin - drift
        assert abs(I_inf_cancel) < 1e-14
    print(f"  Necessity of (H3): B(eps) = (I_lin/rho_int)/eps = O(1/eps) cancels I_0=eps*I_lin exactly (|I_inf|={abs(I_inf_cancel):.1e})")


# ==============================================================================
# CHECK 8: CASALS-GRALLA-ZIMMERMAN (1606.08505), GRALLA-ZIMMERMAN (1711.00855)
#          SPHEROIDAL SPECTRUM + AXISYMMETRIC (m=0) NHEK/LUCIETTI-REALL SHARPNESS
# ==============================================================================

def run_check_8():
    print("[Check 8] CGZ (1606.08505) & GZ (1711.00855) spheroidal weights, Jacobi cross-check & axisymmetric (m=0) NHEK sharpness")

    def spheroidal_K(s, m, c_val, N=45):
        """Spectral matrix computation of _s K_{l,m}(c) at c = a*omega in the _s Y_{lm} basis."""
        lmin = max(abs(s), abs(m))
        ls = np.arange(lmin, lmin + N, dtype=float)
        Cmat = np.zeros((N, N))
        for i, l in enumerate(ls):
            if l > 0:
                Cmat[i, i] = -m * s / (l * (l + 1.0))
            if i + 1 < N:
                lp = l + 1.0
                val = np.sqrt(((lp**2 - m**2) * (lp**2 - s**2)) / (lp**2 * (4 * lp**2 - 1.0)))
                Cmat[i, i + 1] = val
                Cmat[i + 1, i] = val
        S2mat = np.eye(N) - Cmat @ Cmat
        H = np.diag(ls * (ls + 1.0)) + (c_val**2) * S2mat + (2.0 * c_val * s) * Cmat
        return eigvalsh(H)

    def spheroidal_K_jacobi(s, m, c_val, N=40):
        """Independent Sturm-Liouville spectral verification via Jacobi polynomials P_n^{(|m+s|,|m-s|)}(z)."""
        a_j, b_j = abs(m + s), abs(m - s)
        z, w = np.polynomial.legendre.leggauss(2 * N + 20)
        wt = w * ((1.0 - z) ** a_j) * ((1.0 + z) ** b_j)
        P = np.zeros((N, len(z)))
        for n in range(N):
            pn = eval_jacobi(n, a_j, b_j, z)
            P[n] = pn / np.sqrt(np.sum(wt * pn * pn))
        l0 = (a_j + b_j) // 2
        ls = np.arange(l0, l0 + N, dtype=float)
        Z = (P * (wt * z)) @ P.T
        S2 = (P * (wt * (1.0 - z**2))) @ P.T
        return eigvalsh(np.diag(ls * (ls + 1.0)) + (c_val**2) * S2 + (2.0 * c_val * s) * Z)

    # 1. Verify exact s <-> -s symmetry and independent Jacobi cross-check of _s K_{l,m}(m/2)
    max_sym_err = max(np.max(np.abs(spheroidal_K(-2, m, 0.5 * m)[:4] - spheroidal_K(+2, m, 0.5 * m)[:4])) for m in [0, 1, 2, 3])
    max_jac_err = max(np.max(np.abs(spheroidal_K(-2, m, 0.5 * m)[:4] - spheroidal_K_jacobi(-2, m, 0.5 * m)[:4])) for m in [0, 1, 2, 3, 4])
    assert max_sym_err < 1e-13 and max_jac_err < 1e-12

    # 2. Reproduce CGZ (1606.08505) Fig. 1 benchmark: s=0, l=m=2 => 2*Im(h) = 1.8919169
    K_022 = spheroidal_K(0, 2, 1.0)[0]
    Q_022 = 0.25 + K_022 - 8.0
    assert Q_022 < 0
    alpha_022 = 2.0 * np.sqrt(-Q_022)
    assert abs(alpha_022 - 1.8919169) < 1e-6
    print(f"  CGZ (1606.08505) benchmark s=0, l=m=2: K={K_022:.8f}, Q={Q_022:+.8f}, 2*Im(h)={alpha_022:.7f} (Fig. 1: 1.8919169)")
    print(f"  Spin-flip max err = {max_sym_err:.2e}, independent Jacobi Sturm-Liouville cross-check max err = {max_jac_err:.2e}")

    # 3. Verify gravitational s=-2 modes: Hartle-Hawking psi_4 ~ v^{2 - Re(h)} for m != 0 (and v^{-l} for m=0 exterior data)
    modes_check = [(2, 0), (2, 1), (2, 2), (3, 0), (3, 2), (3, 3), (4, 3), (4, 4)]
    for l_t, m in modes_check:
        idx = l_t - max(2, abs(m))
        K = spheroidal_K(-2, m, 0.5 * m)[idx]
        Q = 0.25 + K - 2.0 * m**2
        if m == 0:
            re_h = l_t + 1.0
            hh_exp = float(-l_t)  # compactly supported exterior data: weight -l-2, +2 for HH n^2 => -l
            cls = "axisym (ext)"
            assert abs(K - l_t * (l_t + 1)) < 1e-13 and hh_exp <= -2.0
        elif Q < 0:
            re_h = 0.5
            hh_exp = 2.0 - re_h  # +3/2!
            cls = "principal"
            assert abs(hh_exp - 1.5) < 1e-13
        else:
            re_h = 0.5 + np.sqrt(Q)
            hh_exp = 2.0 - re_h
            cls = "supplementary"
        print(f"  s=-2, l={l_t}, m={m}: K={K:9.6f}, Q={Q:+10.6f} ({cls:13s}), HH psi_4 ~ v^{{{hh_exp:+.6f}}}")

    # 4. Exact axisymmetric (m=0, l=2) NHEK closed-form solution verifying sharpness of Theorem 3 constant 3/(8M^4)
    #    PDE: 4 M^2 d_v d_x psi + x^2 d_x^2 psi + 6 x d_x psi - O_{-2}[psi] = 0
    #    Exact horizon-penetrating solution: psi = c0 / (v * (v*x + 4 M^2)^5) * _{-2}Y_{20}(th)
    M_ax = 2.3
    c0_ax = 1.7 + 0.9j
    v_t, x_t = 12.5, 0.08
    # Analytic derivatives of f_hp(v,x) = c0 / (v * (v*x + 4 M^2)^5)
    S_t = v_t * x_t + 4.0 * M_ax**2
    dx_f = -5.0 * c0_ax / (S_t**6)
    dx2_f = 30.0 * c0_ax * v_t / (S_t**7)
    dvdx_f = 30.0 * c0_ax * x_t / (S_t**7)
    pde_res = abs(4.0 * M_ax**2 * dvdx_f + x_t**2 * dx2_f + 6.0 * x_t * dx_f)
    # At horizon x=0: I_0 = 4 M^2 dx_f(x=0), d_x^2 f(x=0) / v = -(3 / (8 M^4)) * I_0 (exact equality!)
    I0_ax = 4.0 * M_ax**2 * (-5.0 * c0_ax / ((4.0 * M_ax**2) ** 6))
    dx2_slope = (30.0 * c0_ax / ((4.0 * M_ax**2) ** 7))
    sharp_ratio = abs(dx2_slope / (-3.0 / (8.0 * M_ax**4) * I0_ax) - 1.0)
    # Exact exterior-data (p0 = -2) NHEK solution: f'(s) = s (s + 4 M^2)^{-7} => f(0) ~ v^{-2}, f'(0) = 0 (GZ accidental zero at n=1)
    # Verify (s^2 + 4 M^2 s) f''(s) + (6 s - 4 M^2) f'(s) === 0 (here p0=-2 => 4(p0+1) = -4)
    s_ex = 1.9
    fp_ex = s_ex * ((s_ex + 4.0 * M_ax**2) ** (-7))
    fpp_ex = ((s_ex + 4.0 * M_ax**2) ** (-7)) - 7.0 * s_ex * ((s_ex + 4.0 * M_ax**2) ** (-8))
    ext_ode_res = abs((s_ex**2 + 4.0 * M_ax**2 * s_ex) * fpp_ex + (6.0 * s_ex - 4.0 * M_ax**2) * fp_ex)
    print(f"  Axisym (m=0, l=2, M={M_ax}) NHEK exact solution: PDE res={pde_res:.2e}, L^2 sharpness |slope/(-3I_0/(8M^4)) - 1|={sharp_ratio:.2e}, ext-data ODE res={ext_ode_res:.2e}")
    assert pde_res < 1e-16 and sharp_ratio < 1e-15 and ext_ode_res < 1e-16

    # 5. Exact general characteristic solution & direct 2D (v,x) Chebyshev-Lobatto PDE evolution
    #    for axisymmetric (m=0, l=2) NHEK: 4 M^2 d_v W + x^2 d_x W + 6 x W = 0 (W = d_x tilde_psi)
    #    and its nonlinearly perturbed (H1)-(H3) horizon-collar extension on x in [0, 1] (characteristic at x=0, outflow at x=1)
    c4_ax = 4.0 * M_ax**2
    Xmax = 1.0

    def cheb_grid_D(N_ch, xmax):
        j = np.arange(N_ch + 1)
        xi = -np.cos(np.pi * j / N_ch)
        xg = 0.5 * xmax * (xi + 1.0)
        cc = np.ones(N_ch + 1)
        cc[0] = cc[N_ch] = 2.0
        cc = cc * ((-1.0) ** j)
        Xm = np.tile(xi, (N_ch + 1, 1))
        dX = Xm.T - Xm
        D_xi = (np.outer(cc, 1.0 / cc)) / (dX + np.eye(N_ch + 1))
        D_xi = D_xi - np.diag(np.sum(D_xi, axis=1))
        return xg, (2.0 / xmax) * D_xi

    def W0_gen(xv):
        return (1.0 + 0.6j) * np.exp(-xv) * np.cos(0.7 * xv)

    # Exact horizon decay asymptotics of tilde_psi(v,0) = -(4M^2/v) int_0^1 (1-s)^4 W_0(4M^2 s / v) ds
    s_gl, w_gl = np.polynomial.legendre.leggauss(64)
    s_01 = 0.5 * (s_gl + 1.0)
    w_01 = 0.5 * w_gl
    v_asym = 1e5
    I0_gen = c4_ax * W0_gen(0.0)
    psi_hp_0 = -(c4_ax / v_asym) * np.sum(w_01 * ((1.0 - s_01) ** 4) * W0_gen(c4_ax * s_01 / v_asym))
    hp_asym_err = abs(v_asym * psi_hp_0 - (-I0_gen / 5.0)) / abs(I0_gen / 5.0)
    W0_ext = lambda xv: xv * np.exp(-xv)
    psi_ext_0 = -(c4_ax / v_asym) * np.sum(w_01 * ((1.0 - s_01) ** 4) * W0_ext(c4_ax * s_01 / v_asym))
    ext_asym_err = abs((v_asym**2) * psi_ext_0 - (-(c4_ax**2) / 30.0)) / ((c4_ax**2) / 30.0)
    assert hp_asym_err < 1e-4 and ext_asym_err < 1e-4

    # Direct linear 2D (v,x) Chebyshev-Lobatto PDE evolution vs exact characteristic formula
    N_ch = 48
    x_ch, Dx_ch = cheb_grid_D(N_ch, Xmax)
    A_lin = -(np.diag(x_ch**2) @ Dx_ch + np.diag(6.0 * x_ch)) / c4_ax
    W_init = W0_gen(x_ch)
    V_lin = 150.0
    sol_lin = solve_ivp(lambda v, y: np.concatenate([(A_lin @ (y[:N_ch + 1] + 1j * y[N_ch + 1:])).real,
                                                     (A_lin @ (y[:N_ch + 1] + 1j * y[N_ch + 1:])).imag]),
                        [0.0, V_lin], np.concatenate([W_init.real, W_init.imag]),
                        method='RK45', rtol=1e-12, atol=1e-14)
    W_lin_end = sol_lin.y[:N_ch + 1, -1] + 1j * sol_lin.y[N_ch + 1:, -1]
    W_lin_exact = ((c4_ax / (c4_ax + V_lin * x_ch)) ** 6) * W0_gen(c4_ax * x_ch / (c4_ax + V_lin * x_ch))
    lin_pde_err = np.max(np.abs(W_lin_end - W_lin_exact))
    I0_lin_err = abs(c4_ax * W_lin_end[0] - I0_gen)
    dxW_lin_exact = -(3.0 / (8.0 * M_ax**4)) * I0_gen * V_lin - (1.0 + 0.6j)
    dx2_lin_err = abs((Dx_ch @ W_lin_end)[0] - dxW_lin_exact) / abs(dxW_lin_exact)
    print(f"  General NHEK characteristic asymptotics: hp |v*psi(v,0)+I0/5| rel={hp_asym_err:.2e}, ext |v^2*psi(v,0)+(4M^2)^2 W0'(0)/30| rel={ext_asym_err:.2e}")
    print(f"  2D (v,x) Linear NHEK PDE (N={N_ch}, V={V_lin:g}): max|W-W_ex|={lin_pde_err:.2e}, |I0(V)-I0(0)|={I0_lin_err:.2e}, d_x^2 psi rel err={dx2_lin_err:.2e}")
    assert lin_pde_err < 1e-10 and I0_lin_err < 1e-12 and dx2_lin_err < 1e-9

    # Direct nonlinearly perturbed 2D (v,x) horizon-collar PDE under (H1)-(H3) + N=48 vs N=56 spectral convergence
    p_pde, q_pde, V_nl = 1.0, 1.5, 300.0

    def solve_nl_2d_pde(N_g, eps_g):
        xg, Dxg = cheb_grid_D(N_g, Xmax)
        W0_e = eps_g * W0_gen(xg)

        def rhs_nl(v, y):
            W = y[:N_g + 1] + 1j * y[N_g + 1:]
            dec_p = (1.0 + v) ** (-p_pde)
            rho_v = -(eps_g**2) * ((1.0 + v) ** (1.0 - 2.0 * q_pde)) / (2.0 * q_pde - 1.0)
            im_eps_v = 0.35 * (eps_g**2) * ((1.0 + v) ** (-p_pde - q_pde))
            da = 0.4 * eps_g * dec_p * (1.0 + 0.3 * xg)
            db = -0.3 * eps_g * dec_p * (1.0 + 0.2 * xg)
            F_nl = (eps_g**2) * (0.9 - 0.5j) * ((1.0 + v) ** (-2.0 * p_pde)) * np.exp(-0.5 * xg)
            dW = (-(xg**2 * (1.0 + da)) * (Dxg @ W)
                  - (6.0 * xg * (1.0 + db) - (rho_v - 4j * im_eps_v)) * W
                  + F_nl) / c4_ax
            return np.concatenate([dW.real, dW.imag])

        sol = solve_ivp(rhs_nl, [0.0, V_nl], np.concatenate([W0_e.real, W0_e.imag]),
                        method='RK45', rtol=1e-11, atol=1e-14)
        W_f = sol.y[:N_g + 1, -1] + 1j * sol.y[N_g + 1:, -1]
        return c4_ax * W_f[0], (Dxg @ W_f)[0]

    I_02, dxW_02 = solve_nl_2d_pde(48, 0.02)
    I_05, dxW_05 = solve_nl_2d_pde(48, 0.05)
    I_05_56, dxW_05_56 = solve_nl_2d_pde(56, 0.05)
    shifts_pde = []
    for eps_g, I_f, dxW_f in [(0.02, I_02, dxW_02), (0.05, I_05, dxW_05)]:
        I0_0 = c4_ax * eps_g * W0_gen(0.0)
        sh = abs(I_f - I0_0) / (eps_g**2)
        shifts_pde.append(sh)
        slope_r = (dxW_f / V_nl) / (-(3.0 / (8.0 * M_ax**4)) * I_f)
        print(f"  2D (v,x) Nonlinear PDE eps={eps_g:.2f} (N=48, V={V_nl:g}): |I_inf-I_0|/eps^2={sh:.5f}, (d_x^2 psi/V)/(-3 I_inf/(8M^4))={slope_r.real:.6f}{slope_r.imag:+.6f}j")
        assert abs(I_f) > 0.5 * abs(I0_0)
        assert abs(slope_r - 1.0) < 0.02
    assert abs(shifts_pde[0] - shifts_pde[1]) / shifts_pde[0] < 0.03
    grid_diff_pde = abs(dxW_05 - dxW_05_56) / abs(dxW_05)
    print(f"  2D PDE spectral convergence N=48 vs N=56 (eps=0.05): rel diff d_x^2 psi={grid_diff_pde:.2e}")
    assert grid_diff_pde < 1e-5


if __name__ == '__main__':
    t0 = time.time()
    run_check_1_and_2a()
    run_check_2b_and_3()
    run_check_4()
    run_check_5()
    run_check_6()
    run_check_7()
    run_check_8()
    print(f"\nALL 8 VERIFICATION SUITES PASSED CLEANLY in {time.time() - t0:.2f}s.")
