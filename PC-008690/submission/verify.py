#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-008690 (revision for issue #15185):
Gap magnitude, nodelessness, and momentum anisotropy on the gamma Fermi-surface
sheet of pressurized bulk La3Ni2O7 near 19.5 GPa.

Dependencies: Python 3 standard library, numpy, scipy (no network, no external files).
Verifies all four pillars reported in SOLUTION.md:
  1. Electronic structure, exact C4v diagonal selection rule (crediting arXiv:2606.29470),
     quadratic diagonal vanishing of w_z and interorbital projections, exact local-pairing
     nodelessness theorem, 2D & 3D kz-dispersive orbital-to-band inversions across five
     published DFT-Wannier models, and comparison with the 4-parameter ansatz of arXiv:2606.29470.
  2. Self-consistent nonlinear 8x8 BdG on Jiang 19.7 GPa:
     (a) exact inverse-self-consistency diagnosis at the Raman target state proving why static
         local BdG under physical Kanamori (J'/U <= 0.25, U' = U - 2J' >= 0.5U > 0) and
         Hund-bounded J_perp^x <= J_perp^z cannot simultaneously eliminate all five residuals;
     (b) primary strictly physically constrained Kanamori + Hund-J_perp benchmarks (bare Z=1
         and ARPES-renormalized Z=0.33, plus cRPA V_perp^{zz} > V_perp^{xx} net-coupling row),
         reporting all residuals transparently, plus k-mesh convergence (Nk=64, 96, 128) on a
         strictly physical benchmark;
     (c) explicit contrasts: pure-dz2 (J_perp^x=0), no-U t-J-V, and one explicitly flagged
         unphysical phenomenological sensitivity check (J'_eff/U = 0.743) confirming robustness.
  3. Full 4-orbital (16x16) matrix-RPA + strictly physical Hund J_perp (J_perp^x <= J_perp^z
     <= 0.60 eV, Kanamori J_H/U = 0.15) and cRPA interlayer repulsion (V_perp^{zz} <= 0.40 U)
     on bare (Z=1) and ARPES-renormalized (Z=0.33) bands, explicitly verifying the exact
     Z-scaling identity and mapping nodal transition boundaries.
  4. Electronic Raman scattering & BTK consistency:
     (a) direct computation of B1g and B2g Raman spectra (and spline-converged low-frequency
         power laws) for anisotropic s-wave, d_{x2-y2}, pure-dz2, and pure-dz2 + Delta_xz;
     (b) closed-form Tsuneto-Maki, single-band Nambu Ward identity, and gauge-invariant 3-band
         Leggett limit checks (verified at both equal and unequal band damping);
     (c) cross-model A1g screening + conserving 3-band Leggett vertex corrections vs
         (Zz/Zx, Gamma_g, Dg), direct B1g/B2g gamma-visibility ceiling, nodal-gamma A1g check,
         and 3-band Dynes-BTK.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, root

t_start = time.time()

# ============================================================================
# Published Tight-Binding Parameters (all energies in eV)
# ============================================================================
# Jiang et al., PRL 134, 076001 (2025) [arXiv:2409.17861], Table 2 (I4/mmm)
JIANG_PARAMS = {
    16.1: dict(ex=0.737, ez=0.407, t1x=-0.476, t1z=-0.119, t3=0.238,
               tpx=0.009, tpz=-0.629, t2x=0.071, t2z=-0.018, t4=-0.037),
    19.7: dict(ex=0.747, ez=0.411, t1x=-0.483, t1z=-0.121, t3=0.242,
               tpx=0.009, tpz=-0.637, t2x=0.071, t2z=-0.018, t4=-0.037),
    21.3: dict(ex=0.749, ez=0.412, t1x=-0.486, t1z=-0.123, t3=0.243,
               tpx=0.008, tpz=-0.640, t2x=0.071, t2z=-0.018, t4=-0.037),
}
# Luo et al., PRL 131, 126001 (2023) [arXiv:2305.15564] (29.5 GPa)
LUO_PARAMS = dict(ex=0.776, ez=0.409, t1x=-0.483, t1z=-0.110, t3=0.239,
                  tpx=0.005, tpz=-0.635, t2x=0.069, t2z=-0.017, t4=-0.034)


def get_2d_blocks(model, kx, ky):
    """Return bonding H_+ and antibonding H_- 2x2 blocks in [d_{x2-y2}, d_{z2}] basis."""
    cx, cy = np.cos(kx), np.cos(ky)
    if model.startswith("jiang_") or model == "luo":
        p = JIANG_PARAMS[float(model.split("_")[1])] if model.startswith("jiang_") else LUO_PARAMS
        Tx = p["ex"] + 2 * p["t1x"] * (cx + cy) + 4 * p["t2x"] * cx * cy
        Tz = p["ez"] + 2 * p["t1z"] * (cx + cy) + 4 * p["t2z"] * cx * cy
        Vp = 2 * (p["t3"] + p["t4"]) * (cx - cy)
        Vm = 2 * (p["t3"] - p["t4"]) * (cx - cy)
        Hp = np.array([[Tx + p["tpx"], Vp], [Vp, Tz + p["tpz"]]])
        Hm = np.array([[Tx - p["tpx"], Vm], [Vm, Tz - p["tpz"]]])
        return Hp, Hm
    elif model == "gu2d":
        # Gu et al., PRB 111, 174506 (2025) [arXiv:2306.07275] Appendix C, Eqs. (10)-(11)
        c2x, c2y = np.cos(2 * kx), np.cos(2 * ky)
        h11 = 10.929 + 2 * (-0.505) * (cx + cy) + 4 * 0.060 * cx * cy + 2 * (-0.047) * (c2x + c2y)
        h22 = 10.474 + 2 * (-0.126) * (cx + cy) + 4 * (-0.003) * cx * cy + 2 * (-0.021) * (c2x + c2y)
        h12 = 2 * 0.253 * (cx - cy) + 2 * 0.037 * (c2x - c2y)
        h13 = -0.049 + 2 * 0.001 * (cx + cy) + 4 * 0.035 * cx * cy + 2 * (-0.022) * (c2x + c2y)
        h14 = 2 * (-0.038) * (cx - cy) + 2 * (-0.009) * (c2x - c2y)
        h24 = -0.628 + 2 * 0.011 * (cx + cy) + 4 * (-0.032) * cx * cy + 2 * 0.024 * (c2x + c2y)
        return np.array([[h11 + h13, h12 + h14], [h12 + h14, h22 + h24]]), \
               np.array([[h11 - h13, h12 - h14], [h12 - h14, h22 - h24]])
    raise ValueError(f"Unknown model {model}")


def get_2d_mu(model, Nk=240):
    ks = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(ks, ks, indexing="ij")
    cx, cy = np.cos(KX), np.cos(KY)
    if model.startswith("jiang_") or model == "luo":
        p = JIANG_PARAMS[float(model.split("_")[1])] if model.startswith("jiang_") else LUO_PARAMS
        Tx = p["ex"] + 2 * p["t1x"] * (cx + cy) + 4 * p["t2x"] * cx * cy
        Tz = p["ez"] + 2 * p["t1z"] * (cx + cy) + 4 * p["t2z"] * cx * cy
        Vp = 2 * (p["t3"] + p["t4"]) * (cx - cy)
        Vm = 2 * (p["t3"] - p["t4"]) * (cx - cy)
        ap = 0.5 * (Tx + p["tpx"] + Tz + p["tpz"])
        dp = np.hypot(0.5 * (Tx + p["tpx"] - Tz - p["tpz"]), Vp)
        am = 0.5 * (Tx - p["tpx"] + Tz - p["tpz"])
        dm = np.hypot(0.5 * (Tx - p["tpx"] - Tz + p["tpz"]), Vm)
    else:
        c2x, c2y = np.cos(2 * KX), np.cos(2 * KY)
        h11 = 10.929 + 2 * (-0.505) * (cx + cy) + 4 * 0.060 * cx * cy + 2 * (-0.047) * (c2x + c2y)
        h22 = 10.474 + 2 * (-0.126) * (cx + cy) + 4 * (-0.003) * cx * cy + 2 * (-0.021) * (c2x + c2y)
        h12 = 2 * 0.253 * (cx - cy) + 2 * 0.037 * (c2x - c2y)
        h13 = -0.049 + 2 * 0.001 * (cx + cy) + 4 * 0.035 * cx * cy + 2 * (-0.022) * (c2x + c2y)
        h14 = 2 * (-0.038) * (cx - cy) + 2 * (-0.009) * (c2x - c2y)
        h24 = -0.628 + 2 * 0.011 * (cx + cy) + 4 * (-0.032) * cx * cy + 2 * 0.024 * (c2x + c2y)
        ap = 0.5 * (h11 + h13 + h22 + h24)
        dp = np.hypot(0.5 * (h11 + h13 - h22 - h24), h12 + h14)
        am = 0.5 * (h11 - h13 + h22 - h24)
        dm = np.hypot(0.5 * (h11 - h13 - h22 + h24), h12 - h14)
    E = np.stack([ap - dp, ap + dp, am - dm, am + dm], axis=0)
    return brentq(lambda m: 2.0 * np.mean(np.sum(E < m, axis=0)) - 3.0, -2.0, 12.0)


def trace_fs_2d(model, Nth=90):
    """Trace alpha, beta, gamma FS segments in [0, pi/4], computing DOS weights,
    orbital eigenvectors (ux, uz) and weights, and both MO and BA Raman vertices."""
    mu = get_2d_mu(model, Nk=240)

    def eval_b(kx, ky, b):
        Hp, Hm = get_2d_blocks(model, kx, ky)
        H = Hp if b < 2 else Hm
        idx = b if b < 2 else b - 2
        ev, vec = np.linalg.eigh(H)
        u = vec[:, idx].copy()
        if u[0] < 0:
            u = -u
        return ev[idx] - mu, u, H

    def eval_H_sec_derivs(kx, ky, b):
        h = 1e-4
        Hp, Hm = get_2d_blocks(model, kx, ky)
        H0 = Hp if b < 2 else Hm
        def Hget(x, y):
            p0, m0 = get_2d_blocks(model, x, y)
            return p0 if b < 2 else m0
        Hxx = (Hget(kx + h, ky) + Hget(kx - h, ky) - 2 * H0) / h**2
        Hyy = (Hget(kx, ky + h) + Hget(kx, ky - h) - 2 * H0) / h**2
        Hxy = (Hget(kx + h, ky + h) - Hget(kx + h, ky - h) - Hget(kx - h, ky + h) + Hget(kx - h, ky - h)) / (4 * h**2)
        return Hxx, Hyy, Hxy

    thetas = np.linspace(0.0, np.pi / 4.0, Nth + 1)
    th_mids = 0.5 * (thetas[:-1] + thetas[1:])
    fs = {}
    for name, b, (cx0, cy0), sgn, (rmin, rmax) in [
        ("alpha", 1, (0.0, 0.0), +1.0, (0.05, np.pi)),
        ("beta",  2, (np.pi, np.pi), -1.0, (0.05, np.pi * 1.35)),
        ("gamma", 0, (np.pi, np.pi), -1.0, (0.02, np.pi * 0.7)),
    ]:
        ends = []
        for th in thetas:
            rm = min(rmax, np.pi / max(np.cos(th), 1e-6))
            rs = np.linspace(rmin, rm, 100)
            vals = [eval_b(cx0 + sgn * r * np.cos(th), cy0 + sgn * r * np.sin(th), b)[0] for r in rs]
            i0 = next(i for i in range(len(rs) - 1) if vals[i] * vals[i + 1] <= 0)
            rF = brentq(lambda r: eval_b(cx0 + sgn * r * np.cos(th), cy0 + sgn * r * np.sin(th), b)[0], rs[i0], rs[i0 + 1])
            ends.append([cx0 + sgn * rF * np.cos(th), cy0 + sgn * rF * np.sin(th)])
        ends = np.array(ends)
        ds_seg = np.hypot(np.diff(ends[:, 0]), np.diff(ends[:, 1]))

        rows_th, rows_k, rows_w, rows_ux, rows_uz, rows_wZ, rows_gMO, rows_gBA = [], [], [], [], [], [], [], []
        for iseg, th in enumerate(th_mids):
            rm = min(rmax, np.pi / max(np.cos(th), 1e-6))
            rs = np.linspace(rmin, rm, 100)
            vals = [eval_b(cx0 + sgn * r * np.cos(th), cy0 + sgn * r * np.sin(th), b)[0] for r in rs]
            i0 = next(i for i in range(len(rs) - 1) if vals[i] * vals[i + 1] <= 0)
            rF = brentq(lambda r: eval_b(cx0 + sgn * r * np.cos(th), cy0 + sgn * r * np.sin(th), b)[0], rs[i0], rs[i0 + 1])
            kx, ky = cx0 + sgn * rF * np.cos(th), cy0 + sgn * rF * np.sin(th)
            e0, u, _ = eval_b(kx, ky, b)
            h = 1e-4
            ex1, exm = eval_b(kx + h, ky, b)[0], eval_b(kx - h, ky, b)[0]
            ey1, eym = eval_b(kx, ky + h, b)[0], eval_b(kx, ky - h, b)[0]
            exy1, exym = eval_b(kx + h, ky + h, b)[0], eval_b(kx + h, ky - h, b)[0]
            emxy, emxym = eval_b(kx - h, ky + h, b)[0], eval_b(kx - h, ky - h, b)[0]
            vF = np.hypot((ex1 - exm) / (2 * h), (ey1 - eym) / (2 * h))
            w_seg = 8.0 * ds_seg[iseg] / (vF * (2 * np.pi) ** 2)  # full BZ DOS per spin
            Hxx, Hyy, Hxy = eval_H_sec_derivs(kx, ky, b)
            mxx, myy, mxy = u @ Hxx @ u, u @ Hyy @ u, u @ Hxy @ u
            bxx = (ex1 + exm - 2 * e0) / h**2
            byy = (ey1 + eym - 2 * e0) / h**2
            bxy = (exy1 - exym - emxy + emxym) / (4 * h**2)
            rows_th.append(th); rows_k.append([kx, ky]); rows_w.append(w_seg)
            rows_ux.append(u[0]); rows_uz.append(u[1]); rows_wZ.append(u[1] ** 2)
            rows_gMO.append([0.5 * (mxx + myy), 0.5 * (mxx - myy), mxy])
            rows_gBA.append([0.5 * (bxx + byy), 0.5 * (bxx - byy), bxy])
        _, u0, _ = eval_b(ends[0, 0], ends[0, 1], b)
        _, u45, _ = eval_b(ends[-1, 0], ends[-1, 1], b)
        fs[name] = dict(
            th=np.array(rows_th), k=np.array(rows_k), w=np.array(rows_w),
            ux=np.array(rows_ux), uz=np.array(rows_uz), wZ=np.array(rows_wZ),
            gMO=np.array(rows_gMO), gBA=np.array(rows_gBA),
            wZ_0=float(u0[1] ** 2), wZ_pi4=float(u45[1] ** 2),
        )
    return mu, fs


def gu3d_H4(kx, ky, kz, mu, branch=+1):
    """Gu et al., PRB 111, 174506 (2025) Sec. D, 3D kz-dispersive block-diagonalized 4x4 H_k."""
    cx, cy = np.cos(kx), np.cos(ky)
    c2x, c2y = np.cos(2 * kx), np.cos(2 * ky)
    chx, chy = np.cos(0.5 * kx), np.cos(0.5 * ky)
    h11 = 10.920 + 2 * (-0.512) * (cx + cy) + 4 * 0.062 * cx * cy + 2 * (-0.053) * (c2x + c2y)
    h22 = 10.501 + 2 * (-0.123) * (cx + cy) + 4 * (-0.005) * cx * cy + 2 * (-0.022) * (c2x + c2y)
    h12 = 2 * 0.250 * (cx - cy) + 2 * 0.035 * (c2x - c2y)
    h13 = -0.030 + 2 * 0.001 * (cx + cy) + 4 * 0.023 * cx * cy + 2 * (-0.015) * (c2x + c2y)
    h14 = 2 * (-0.038) * (cx - cy) + 2 * (-0.006) * (c2x - c2y)
    h24 = -0.601 + 2 * 0.025 * (cx + cy) + 4 * (-0.011) * cx * cy + 2 * 0.011 * (c2x + c2y)
    hz11 = 8 * 0.001 * np.cos(0.5 * kz) * chx * chy
    hz22 = 8 * (-0.006) * np.cos(0.5 * kz) * chx * chy
    hz13 = 4 * 0.0004 * np.exp(-0.5j * kz) * chx * chy
    hz24 = 4 * (-0.031) * np.exp(-0.5j * kz) * chx * chy
    return np.array([
        [h11 + branch * hz11, h12, h13 + branch * hz13, h14],
        [h12, h22 + branch * hz22, h14, h24 + branch * hz24],
        [h13 + branch * np.conj(hz13), h14, h11 + branch * hz11, h12],
        [h14, h24 + branch * np.conj(hz24), h12, h22 + branch * hz22],
    ], dtype=complex) - mu * np.eye(4)


# ============================================================================
# PILLAR 1: Electronic Structure, Exact Algebraic Theorem & 2D/3D Inversion
# ============================================================================
print("=" * 78)
print("PILLAR 1: Electronic Structure & Symmetry-Constrained Orbital-to-Band Inversion")
print("=" * 78)

fs_cache = {}
for model in ("jiang_16.1", "jiang_19.7", "jiang_21.3", "luo", "gu2d"):
    mu, fs = trace_fs_2d(model, Nth=90)
    fs_cache[model] = (mu, fs)
    Na, Nb, Ng = [np.sum(fs[nm]["w"]) for nm in ("alpha", "beta", "gamma")]
    Ntot = Na + Nb + Ng
    assert fs["alpha"]["wZ_pi4"] < 1e-12, "C4v diagonal selection rule failed on alpha"
    assert fs["beta"]["wZ_pi4"] < 1e-12, "C4v diagonal selection rule failed on beta"
    assert fs["gamma"]["wZ"].min() > 0.97, "gamma must be >97% d_{z2}"
    wza0 = fs["alpha"]["wZ_0"]
    r_crit = wza0 / (2.0 - wza0)
    print(f"\nModel {model:10s}: mu={mu:+.5f} eV | DOS/spin=(a:{Na:.4f}, b:{Nb:.4f}, g:{Ng:.4f}; g={100*Ng/Ntot:.1f}%)")
    print(f"  w_z^a(0)={wza0:.4f}, w_z^b(0)={fs['beta']['wZ_0']:.4f}, w_z^g=[{fs['gamma']['wZ'].min():.4f}, {fs['gamma']['wZ'].max():.4f}], r_crit={r_crit:.4f}")

    Da_max, Db_max, r_exp = 9.0, 12.2, 0.05
    Aa, Ab, Ag = fs["alpha"], fs["beta"], fs["gamma"]
    cpa = np.cos(Aa["k"][:, 0]) + np.cos(Aa["k"][:, 1])
    cpb = np.cos(Ab["k"][:, 0]) + np.cos(Ab["k"][:, 1])
    cpg = np.cos(Ag["k"][:, 0]) + np.cos(Ag["k"][:, 1])
    phases = [("a:AN,b:AN", 0.0, 0.0), ("a:AN,b:DG", 0.0, np.pi / 4),
              ("a:DG,b:DG", np.pi / 4, np.pi / 4), ("a:DG,b:AN", np.pi / 4, 0.0)]
    for plab, th0a, th0b in phases:
        if model != "jiang_19.7" and plab == "a:DG,b:AN":
            continue
        Da_t = Da_max * (1.0 + r_exp * np.cos(4 * (Aa["th"] + th0a))) / (1.0 + r_exp)
        Db_t = -Db_max * (1.0 + r_exp * np.cos(4 * (Ab["th"] + th0b))) / (1.0 + r_exp)
        Xa = np.column_stack([1 - Aa["wZ"], Aa["wZ"]])
        Xg = np.column_stack([1 - Ag["wZ"], Ag["wZ"]])
        pp, _, _, _ = np.linalg.lstsq(Xa, Da_t, rcond=None)
        Dg_loc = Xg @ pp
        rg_loc = (Dg_loc.max() - Dg_loc.min()) / (Dg_loc.max() + Dg_loc.min())
        assert Dg_loc.min() > 0.0, "Local s_pm must be strictly nodeless on gamma"
        Da_0 = Da_max * (1.0 + r_exp * np.cos(4 * th0a)) / (1.0 + r_exp)
        Da_45 = Da_max * (1.0 + r_exp * np.cos(4 * (np.pi / 4 + th0a))) / (1.0 + r_exp)
        Dz_exact = Da_45 + (Da_0 - Da_45) / wza0
        assert abs((1.0 - wza0) * Da_45 + wza0 * Dz_exact - Da_0) < 1e-13
        assert abs(pp[1] - Dz_exact) < 0.25

        # No-onsite extended-s t-J-Jperp: [Dx_p, Dz_p, Dx1, Dz1]
        Ma = np.column_stack([+(1 - Aa["wZ"]), +Aa["wZ"], (1 - Aa["wZ"]) * cpa, Aa["wZ"] * cpa])
        Mb = np.column_stack([-(1 - Ab["wZ"]), -Ab["wZ"], (1 - Ab["wZ"]) * cpb, Ab["wZ"] * cpb])
        Mg = np.column_stack([+(1 - Ag["wZ"]), +Ag["wZ"], (1 - Ag["wZ"]) * cpg, Ag["wZ"] * cpg])
        sol_tj, _, _, _ = np.linalg.lstsq(np.vstack([Ma, Mb]), np.concatenate([Da_t, Db_t]), rcond=None)
        Dg_tj = Mg @ sol_tj
        rg_tj = (Dg_tj.max() - Dg_tj.min()) / (Dg_tj.max() + Dg_tj.min())
        err_tj = max(np.max(np.abs(Ma @ sol_tj - Da_t)), np.max(np.abs(Mb @ sol_tj - Db_t)))
        assert Dg_tj.min() > 0.0, "t-J-Jperp inversion must be strictly nodeless on gamma"
        print(f"  ({plab}): Local Dg=[{Dg_loc.min():5.2f},{Dg_loc.max():5.2f}] meV (r_g={rg_loc:.4f}) | "
              f"t-J Dg=[{Dg_tj.min():5.2f},{Dg_tj.max():5.2f}] meV (r_g={rg_tj:.4f}, err={err_tj:.2f})")

# Comparison with arXiv:2606.29470's 4-parameter ansatz (Dx_perp, Dz_perp, Dx_par, D_xz) on Jiang 19.7 GPa
_, fs19 = fs_cache["jiang_19.7"]
print("\nComparison with arXiv:2606.29470 4-parameter ansatz (Dx_perp, Dz_perp, Dx_par, D_xz) on Jiang 19.7 GPa:")
def build_cols_2606(d, sgn):
    wx, wz = d["ux"] ** 2, d["uz"] ** 2
    cp = np.cos(d["k"][:, 0]) + np.cos(d["k"][:, 1])
    cm = np.cos(d["k"][:, 0]) - np.cos(d["k"][:, 1])
    io = 2.0 * d["ux"] * d["uz"] * cm
    return np.column_stack([sgn * wx, sgn * wz, 2.0 * wx * cp, 2.0 * io])

Aa19, Ab19, Ag19 = fs19["alpha"], fs19["beta"], fs19["gamma"]
M26a, M26b, M26g = build_cols_2606(Aa19, +1), build_cols_2606(Ab19, -1), build_cols_2606(Ag19, +1)
for plab, th0a, th0b in [("a:DG,b:DG (2606.29470)", np.pi / 4, np.pi / 4),
                         ("a:AN,b:DG", 0.0, np.pi / 4),
                         ("a:AN,b:AN", 0.0, 0.0)]:
    Da_t = 9.0 * (1.0 + 0.05 * np.cos(4 * (Aa19["th"] + th0a))) / 1.05
    Db_t = -12.2 * (1.0 + 0.05 * np.cos(4 * (Ab19["th"] + th0b))) / 1.05
    s26, _, _, _ = np.linalg.lstsq(np.vstack([M26a, M26b]), np.concatenate([Da_t, Db_t]), rcond=None)
    Dg26 = M26g @ s26
    err26 = max(np.max(np.abs(M26a @ s26 - Da_t)), np.max(np.abs(M26b @ s26 - Db_t)))
    assert Dg26.min() > 0.0
    print(f"  {plab:22s}: (Dx_p,Dz_p,Dx_par,D_xz)=({s26[0]:+.2f},{s26[1]:+.2f},{s26[2]:+.2f},{s26[3]:+.2f}) meV | "
          f"Dg=[{Dg26.min():5.2f},{Dg26.max():5.2f}] meV (err={err26:.3f})")

# Gu 3D kz-dispersive check
print("\nGu 3D kz-dispersive model (Gu et al. PRB 111, 174506 Sec. D):")
ks3 = np.linspace(-np.pi, np.pi, 32, endpoint=False)
kzs3 = np.linspace(0, 2 * np.pi, 8, endpoint=False)
evals3 = np.array([np.linalg.eigvalsh(gu3d_H4(kx, ky, kz, 0.0)) for kz in kzs3 for kx in ks3 for ky in ks3])
mu_3d = brentq(lambda m: 2.0 * np.mean(np.sum(evals3 < m, axis=-1)) - 3.0, 9.5, 11.0)
assert np.max(np.abs(np.linalg.eigvalsh(gu3d_H4(2.5, 2.5, np.pi, mu_3d, +1))
                     - np.linalg.eigvalsh(gu3d_H4(2.5, 2.5, np.pi, mu_3d, -1)))) < 1e-13

def eval_gu3d_band(kx, ky, kz, target):
    ev, vec = np.linalg.eigh(gu3d_H4(kx, ky, kz, mu_3d))
    pars = np.array([2 * np.real(np.conj(vec[0, m]) * vec[2, m] + np.conj(vec[1, m]) * vec[3, m]) for m in range(4)])
    ib = np.argsort(pars)[-2:]; ib = ib[np.argsort(ev[ib])]
    ia = np.argsort(pars)[:2];  ia = ia[np.argsort(ev[ia])]
    m = ib[0] if target == "gamma" else (ib[1] if target == "alpha" else ia[0])
    u = vec[:, m]
    wx = abs(u[0]) ** 2 + abs(u[2]) ** 2; wz = abs(u[1]) ** 2 + abs(u[3]) ** 2
    px = 2 * np.real(np.conj(u[0]) * u[2]); pz = 2 * np.real(np.conj(u[1]) * u[3])
    return ev[m], wx, wz, px, pz

kz_vals = np.linspace(0, 2 * np.pi, 9)[:-1]
sl3d = {}
for kz in kz_vals:
    sl3d[kz] = {}
    for nm, (cx0, cy0), sgn, (rmin, rmax) in [
        ("alpha", (0, 0), +1, (0.05, np.pi)),
        ("beta",  (np.pi, np.pi), -1, (0.05, np.pi * 1.35)),
        ("gamma", (np.pi, np.pi), -1, (0.02, np.pi * 0.75)),
    ]:
        rows = []
        for th in np.linspace(0, np.pi / 4, 21):
            rm = min(rmax, np.pi / max(np.cos(th), 1e-6))
            rs = np.linspace(rmin, rm, 90)
            vs = [eval_gu3d_band(cx0 + sgn * r * np.cos(th), cy0 + sgn * r * np.sin(th), kz, nm)[0] for r in rs]
            i0 = next(i for i in range(len(rs) - 1) if vs[i] * vs[i + 1] <= 0)
            rF = brentq(lambda r: eval_gu3d_band(cx0 + sgn * r * np.cos(th), cy0 + sgn * r * np.sin(th), kz, nm)[0], rs[i0], rs[i0 + 1])
            kx, ky = cx0 + sgn * rF * np.cos(th), cy0 + sgn * rF * np.sin(th)
            _, wx, wz, px, pz = eval_gu3d_band(kx, ky, kz, nm)
            cp = np.cos(kx) + np.cos(ky)
            rows.append([th, rF, wx, wz, px, pz, wx * cp, wz * cp])
        sl3d[kz][nm] = np.array(rows)

rF0, rFpi = sl3d[0.0]["gamma"][-1, 1], sl3d[np.pi]["gamma"][-1, 1]
wz_3d_min = min(sl3d[kz]["gamma"][:, 3].min() for kz in kz_vals)
print(f"  mu_3D={mu_3d:.5f} eV | gamma rF(pi/4): {rF0:.3f} (kz=0) -> {rFpi:.3f} (kz=pi) (+{100*(rFpi/rF0-1):.1f}% warp), min w_z={wz_3d_min:.4f}")
assert wz_3d_min > 0.99
Aa3 = np.vstack([sl3d[kz]["alpha"] for kz in kz_vals])
Ab3 = np.vstack([sl3d[kz]["beta"]  for kz in kz_vals])
Ag3 = np.vstack([sl3d[kz]["gamma"] for kz in kz_vals])
for plab, th0a, th0b in [("a:AN,b:AN", 0.0, 0.0), ("a:AN,b:DG", 0.0, np.pi / 4), ("a:DG,b:DG", np.pi / 4, np.pi / 4)]:
    Da_t = 9.0 * (1.0 + 0.05 * np.cos(4 * (Aa3[:, 0] + th0a))) / 1.05
    Db_t = -12.2 * (1.0 + 0.05 * np.cos(4 * (Ab3[:, 0] + th0b))) / 1.05
    s_loc, _, _, _ = np.linalg.lstsq(np.vstack([Aa3[:, 2:6], Ab3[:, 2:6]]), np.concatenate([Da_t, Db_t]), rcond=None)
    Dg_loc = Ag3[:, 2:6] @ s_loc
    s_tj, _, _, _ = np.linalg.lstsq(np.vstack([Aa3[:, 4:8], Ab3[:, 4:8]]), np.concatenate([Da_t, Db_t]), rcond=None)
    Dg_tj = Ag3[:, 4:8] @ s_tj
    rl = (Dg_loc.max() - Dg_loc.min()) / (Dg_loc.max() + Dg_loc.min())
    rt = (Dg_tj.max() - Dg_tj.min()) / (Dg_tj.max() + Dg_tj.min())
    assert Dg_loc.min() > 0 and Dg_tj.min() > 0
    print(f"  Gu3D ({plab}): Local Dg=[{Dg_loc.min():.2f},{Dg_loc.max():.2f}] (r_3D={rl:.4f}) | "
          f"t-J Dg=[{Dg_tj.min():.2f},{Dg_tj.max():.2f}] (r_3D={rt:.4f})")

# ============================================================================
# PILLAR 2: Self-Consistent Nonlinear 8x8 BdG (Physical Kanamori + Hund J_perp)
# ============================================================================
print("\n" + "=" * 78)
print("PILLAR 2: Self-Consistent Nonlinear 8x8 BdG on Jiang 19.7 GPa")
print("=" * 78)

p19 = JIANG_PARAMS[19.7]


def build_bdg_engine(Nk=64, Zx=1.0, Zz=1.0, T=0.00026):
    ks = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(ks, ks, indexing="ij")
    cx, cy = np.cos(KX), np.cos(KY)
    fs_k = cx + cy
    sx, sz = np.sqrt(Zx), np.sqrt(Zz)
    Tx0 = p19["ex"] + 2 * p19["t1x"] * (cx + cy) + 4 * p19["t2x"] * cx * cy
    Tz0 = p19["ez"] + 2 * p19["t1z"] * (cx + cy) + 4 * p19["t2z"] * cx * cy
    Vp0 = 2 * (p19["t3"] + p19["t4"]) * (cx - cy)
    Vm0 = 2 * (p19["t3"] - p19["t4"]) * (cx - cy)
    ap0 = 0.5 * (Tx0 + p19["tpx"] + Tz0 + p19["tpz"])
    dp0 = np.hypot(0.5 * (Tx0 + p19["tpx"] - Tz0 - p19["tpz"]), Vp0)
    am0 = 0.5 * (Tx0 - p19["tpx"] + Tz0 - p19["tpz"])
    dm0 = np.hypot(0.5 * (Tx0 - p19["tpx"] - Tz0 + p19["tpz"]), Vm0)
    mu0 = get_2d_mu("jiang_19.7", Nk=240)
    Tx, Tz = Zx * (Tx0 - mu0), Zz * (Tz0 - mu0)
    tpx, tpz = Zx * p19["tpx"], Zz * p19["tpz"]
    Vp, Vm = sx * sz * Vp0, sx * sz * Vm0

    def eval_Hblk(kx, ky, sgn):
        c1, c2 = np.cos(kx), np.cos(ky)
        tx = Zx * (p19["ex"] + 2 * p19["t1x"] * (c1 + c2) + 4 * p19["t2x"] * c1 * c2 - mu0)
        tz = Zz * (p19["ez"] + 2 * p19["t1z"] * (c1 + c2) + 4 * p19["t2z"] * c1 * c2 - mu0)
        v = sx * sz * 2 * (p19["t3"] + sgn * p19["t4"]) * (c1 - c2)
        return np.array([[tx + sgn * tpx, v], [v, tz + sgn * tpz]])

    thetas = np.linspace(0, np.pi / 4, 37)
    fs_pts = {}
    for nm, sgn, idx, (cx0, cy0), rsgn, (rmin, rmax) in [
        ("alpha", +1, 1, (0.0, 0.0), +1.0, (0.05, np.pi)),
        ("beta",  -1, 0, (np.pi, np.pi), -1.0, (0.05, np.pi * 1.35)),
        ("gamma", +1, 0, (np.pi, np.pi), -1.0, (0.02, np.pi * 0.7)),
    ]:
        pts = []
        for th in thetas:
            rm = min(rmax, np.pi / max(np.cos(th), 1e-6))
            rs = np.linspace(rmin, rm, 90)
            vs = [np.linalg.eigvalsh(eval_Hblk(cx0 + rsgn * r * np.cos(th), cy0 + rsgn * r * np.sin(th), sgn))[idx] for r in rs]
            i0 = next(i for i in range(len(rs) - 1) if vs[i] * vs[i + 1] <= 0)
            rF = brentq(lambda r: np.linalg.eigvalsh(eval_Hblk(cx0 + rsgn * r * np.cos(th), cy0 + rsgn * r * np.sin(th), sgn))[idx], rs[i0], rs[i0 + 1])
            kx, ky = cx0 + rsgn * rF * np.cos(th), cy0 + rsgn * rF * np.sin(th)
            Hb = eval_Hblk(kx, ky, sgn)
            _, vec = np.linalg.eigh(Hb)
            pts.append((th, kx, ky, Hb, vec[:, idx], sgn))
        fs_pts[nm] = pts

    def eval_anomalous(params, Tval=T):
        Dz_p, Dx_p, Dz_s, Dx_s, Dz_0, Dx_0 = params
        F = {}
        for sgn, lab, Vh in [(+1, "p", Vp), (-1, "m", Vm)]:
            H = np.zeros((Nk, Nk, 4, 4))
            hx, hz = Tx + sgn * tpx, Tz + sgn * tpz
            dx = Dx_0 + sgn * Dx_p + Dx_s * fs_k
            dz = Dz_0 + sgn * Dz_p + Dz_s * fs_k
            H[:, :, 0, 0] = hx; H[:, :, 1, 1] = hz; H[:, :, 0, 1] = Vh; H[:, :, 1, 0] = Vh
            H[:, :, 2, 2] = -hx; H[:, :, 3, 3] = -hz; H[:, :, 2, 3] = -Vh; H[:, :, 3, 2] = -Vh
            H[:, :, 0, 2] = dx; H[:, :, 2, 0] = dx; H[:, :, 1, 3] = dz; H[:, :, 3, 1] = dz
            ev, vec = np.linalg.eigh(H)
            fo = 1.0 / (np.exp(np.clip(ev / Tval, -60, 60)) + 1.0)
            F[lab] = (np.sum(vec[:, :, 2, :] * vec[:, :, 0, :] * fo, -1),
                      np.sum(vec[:, :, 3, :] * vec[:, :, 1, :] * fo, -1))
        Fxp, Fzp = F["p"]; Fxm, Fzm = F["m"]
        return np.array([
            np.mean(Fzp - Fzm), np.mean(Fxp - Fxm),
            np.mean(fs_k * (Fzp + Fzm)), np.mean(fs_k * (Fxp + Fxm)),
            np.mean(Fzp + Fzm), np.mean(Fxp + Fxm),
        ])

    def eval_F(params, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, Tval=T):
        av = eval_anomalous(params, Tval=Tval)
        return np.array([
            -(Jpz / 2.0) * av[0],
            -(Jpx / 2.0) * av[1],
            -(Jsz / 2.0) * av[2],
            -(Jsx / 2.0) * av[3],
            +(Uz / 2.0) * av[4] + (Jpr / 2.0) * av[5],
            +(Ux / 2.0) * av[5] + (Jpr / 2.0) * av[4],
        ])

    def solve_and_analyze(Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, init=(0.011, 0.010, -0.001, 0.0, -0.004, +0.001)):
        sol = root(lambda x: eval_F(x, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr) - x, np.array(init), method="hybr", tol=1e-10)
        x = sol.x
        res_err = np.linalg.norm(eval_F(x, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr) - x)
        assert res_err < 1e-8, f"BdG failed to converge: err={res_err}"
        Dz_p, Dx_p, Dz_s, Dx_s, Dz_0, Dx_0 = x
        out = {}
        for nm in ("alpha", "beta", "gamma"):
            ds, qps = [], []
            for th, kx, ky, Hb, u, sgn in fs_pts[nm]:
                cp = np.cos(kx) + np.cos(ky)
                dx = Dx_0 + sgn * Dx_p + Dx_s * cp
                dz = Dz_0 + sgn * Dz_p + Dz_s * cp
                ds.append((u[0] ** 2 * dx + u[1] ** 2 * dz) * 1e3)
                H4 = np.block([[Hb, np.diag([dx, dz])], [np.diag([dx, dz]), -Hb]])
                qps.append(np.min(np.abs(np.linalg.eigvalsh(H4))) * 1e3)
            ds, qps = np.array(ds), np.array(qps)
            ths = np.linspace(0, np.pi / 4, len(ds))
            A_h = np.column_stack([np.ones_like(ths), np.cos(4 * ths), np.cos(8 * ths)])
            ch, _, _, _ = np.linalg.lstsq(A_h, np.abs(ds), rcond=None)
            out[nm] = dict(qmin=qps.min(), qmax=qps.max(), r=(qps.max() - qps.min()) / (qps.max() + qps.min()),
                           d0=ds[0], dpi4=ds[-1], D0=ch[0], r4=ch[1] / ch[0], r8=ch[2] / ch[0],
                           nodeless=(ds.min() * ds.max() > 0))
        eps = 1e-5
        def max_eig(Tval):
            Jmat = np.zeros((6, 6))
            for j in range(6):
                ej = np.zeros(6); ej[j] = eps
                Jmat[:, j] = eval_F(ej, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, Tval=Tval) / eps
            return max(e.real for e in np.linalg.eigvals(Jmat) if abs(e.imag) < 1e-4) - 1.0
        Tc = brentq(max_eig, 0.0003, 0.05, xtol=1e-5) / 8.617333e-5
        return x * 1e3, res_err, Tc, out

    return eval_anomalous, solve_and_analyze


# 2a. Exact inverse-self-consistency diagnosis at the Raman local-s_pm target state
print("2a. Exact inverse self-consistency diagnosis at Raman local-s_pm target")
print("    (Dz_p=+8.9, Dx_p=+10.6, Dz_0=-2.2, Dx_0=-1.6 meV => Da(pi/4)=+9.0, Db(pi/4)=-12.2, Dg=+6.7):")
x_tgt = np.array([8.9e-3, 10.6e-3, 0.0, 0.0, -2.2e-3, -1.6e-3])
for lab_z, Zx, Zz in [("Bare Z=(1,1)", 1.0, 1.0),
                      ("Unif Z=(0.33,0.33)", 0.33, 0.33),
                      ("OS Z=(0.4,0.2)", 0.4, 0.2),
                      ("OS Z=(0.5,0.10)", 0.5, 0.10)]:
    ev_av, _ = build_bdg_engine(Nk=64, Zx=Zx, Zz=Zz)
    av = ev_av(x_tgt)
    Jpz_req = -2.0 * x_tgt[0] / av[0]
    Jpx_req = -2.0 * x_tgt[1] / av[1]
    j_thresh = -av[5] / av[4]
    M2 = 0.5 * np.array([[av[4], av[5]], [av[5], av[4]]])
    U_req, Jpr_req = np.linalg.solve(M2, np.array([x_tgt[4], x_tgt[5]]))
    print(f"  {lab_z:18s}: Fz_diff={av[0]:+.5f}, Fx_diff={av[1]:+.5f} => g_x/g_z={Jpx_req/Jpz_req:.2f} | "
          f"Fx_loc/|Fz_loc|={j_thresh:.3f} (exact J'/U={Jpr_req/U_req:.3f})")
    if Zx == Zz:
        assert j_thresh > 0.50, "At equal Z, Dx0 < 0 requires J'/U > 0.5 (violating U'=U-2J'>0)"
        assert Jpx_req / Jpz_req > 1.35

# 2b. Primary STRICTLY PHYSICALLY CONSTRAINED Kanamori + Hund-J_perp BdG benchmarks
# All physical rows satisfy: J'/U <= 0.25 (so U' = U - 2J' >= 0.5 U > 0) and Jpx <= Jpz <= 0.65 eV
# (except the single cRPA-Vperp row where net g_z = Jpz - Vp_zz < g_x = Jpx - Vp_xx, still with J'/U=0.25).
print("\n2b. Primary strictly physically constrained BdG benchmarks (J'/U <= 0.25, U'=U-2J' >= 0.5 U > 0):")
bdg_physical = [
    # (label, Nk, Zx, Zz, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, strict_hierarchy)
    ("Bare Hund Jp=(0.60,0.60) U=1.0 J'/U=.25",  96, 1.0,  1.0,  0.60, 0.60, 0.00, 0.00, 1.00, 1.00, 0.250, True),
    ("Bare Hund Jp=(0.60,0.60) U=1.0 J'/U=.15",  96, 1.0,  1.0,  0.60, 0.60, 0.00, 0.00, 1.00, 1.00, 0.150, True),
    ("Bare Hund Jp=(0.63,0.52) U=1.0 J'/U=.25",  96, 1.0,  1.0,  0.63, 0.52, 0.00, 0.00, 1.00, 1.00, 0.250, True),
    ("Bare Hund Jp=(0.62,0.62) U=1.5 J'/U=.25",  96, 1.0,  1.0,  0.62, 0.62, 0.00, 0.00, 1.50, 1.50, 0.375, True),
    ("Bare Hund Jp=(0.64,0.64) U=2.0 J'/U=.25",  96, 1.0,  1.0,  0.64, 0.64, 0.00, 0.00, 2.00, 2.00, 0.500, True),
    ("Bare Hund+Js=(.05,.05) U=1.5 J'/U=.25",    96, 1.0,  1.0,  0.61, 0.61, 0.05, 0.05, 1.50, 1.50, 0.375, True),
    ("Unif Z=.33 Jp=(0.24,0.24) U=.6 J'/U=.25",  64, 0.33, 0.33, 0.24, 0.24, 0.00, 0.00, 0.60, 0.60, 0.150, True),
    ("Unif Z=.33 Jp=(0.25,0.22) U=.6 J'/U=.25",  64, 0.33, 0.33, 0.25, 0.22, 0.00, 0.00, 0.60, 0.60, 0.150, True),
    ("Unif Z=.33 Jp=(0.25,0.25) U=1.0 J'/U=.25", 64, 0.33, 0.33, 0.25, 0.25, 0.00, 0.00, 1.00, 1.00, 0.250, True),
    ("Unif Z=.33 cRPA-Vp g=(.20,.26) U=.6 J'=.15", 64, 0.33, 0.33, 0.20, 0.26, 0.00, 0.00, 0.60, 0.60, 0.150, False),
]
phys_dg_vals = []
for lab, Nk_b, Zx, Zz, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, strict_h in bdg_physical:
    assert Jpr / Ux <= 0.25 + 1e-12 and (Ux - 2 * Jpr) >= 0.5 * Ux - 1e-12, "Kanamori positivity violated!"
    if strict_h:
        assert Jpx <= Jpz + 1e-12, "Hund hierarchy Jpx <= Jpz violated!"
    _, eng = build_bdg_engine(Nk=Nk_b, Zx=Zx, Zz=Zz)
    x_meV, err, Tc, g = eng(Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr)
    ga, gb, gg = g["alpha"], g["beta"], g["gamma"]
    assert gg["nodeless"], f"gamma must be nodeless in {lab}"
    assert x_meV[5] > 0.0, "Strict Kanamori J'/U<=0.25 at equal Z must yield Dx0 > 0"
    if strict_h:
        phys_dg_vals.extend([gg["qmin"], gg["qmax"]])
    print(f"  {lab:43s} | Tc={Tc:5.1f}K | a={ga['qmax']:4.1f}(r={ga['r']:.3f}) b={gb['qmax']:4.1f}(r={gb['r']:.3f}) | "
          f"g=[{gg['qmin']:4.2f},{gg['qmax']:4.2f}](r4={gg['r4']:+.4f},r8={gg['r8']:+.4f}) | Dx0={x_meV[5]:+.2f}")

print(f"  Strictly physical (J'/U<=0.25, Jpx<=Jpz) nodeless gamma span: [{min(phys_dg_vals):.2f}, {max(phys_dg_vals):.2f}] meV")

# 2c. Explicit Contrasts & Unphysical Phenomenological Sensitivity Check
print("\n2c. Contrasts and explicitly flagged unphysical phenomenological sensitivity check:")
bdg_contrasts = [
    ("Contrast: Pure-dz2 Jp=(0.66,0.0) U=1 J'=.25",    96, 1.0, 1.0, 0.660, 0.000, 0.00,  0.00, 1.00, 1.00, 0.250, (0.011, 0.001, 0, 0, -0.004, 0.001)),
    ("Contrast: No-U t-J-V (V_par=4.0)",               64, 1.0, 1.0, 0.414, 0.613, 0.12, -4.00, 0.00, 0.00, 0.000, (0.012, 0.010, -0.002, -0.001, 0, 0)),
    ("Phenom (UNPHYS J'/U=.743,U'<0): Z=.33 U=.35",    64, 0.33, 0.33, 0.210, 0.250, 0.00, 0.00, 0.35, 0.35, 0.260, (0.011, 0.010, -0.001, 0, -0.003, -0.001)),
]
for lab, Nk_b, Zx, Zz, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, init_v in bdg_contrasts:
    _, eng = build_bdg_engine(Nk=Nk_b, Zx=Zx, Zz=Zz)
    x_meV, err, Tc, g = eng(Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, init=init_v)
    ga, gb, gg = g["alpha"], g["beta"], g["gamma"]
    assert gg["nodeless"]
    print(f"  {lab:44s} | Tc={Tc:5.1f}K | a={ga['qmax']:4.1f}(r={ga['r']:.3f}) b={gb['qmax']:4.1f}(r={gb['r']:.3f}) | "
          f"g=[{gg['qmin']:5.2f},{gg['qmax']:5.2f}](r4={gg['r4']:+.4f}) | Dx0={x_meV[5]:+.2f}")

# 2d. k-mesh convergence check (Nk = 64, 96, 128) on a STRICTLY PHYSICAL Kanamori benchmark
print("\n2d. k-mesh convergence on strictly physical benchmark (Unif Z=(0.33,0.33), Jp=(0.245,0.245), U=0.60, J'=0.15):")
conv_ratios = []
for Nk_c in (64, 96, 128):
    _, eng_c = build_bdg_engine(Nk=Nk_c, Zx=0.33, Zz=0.33)
    x_c, _, Tc_c, g_c = eng_c(0.245, 0.245, 0.0, 0.0, 0.60, 0.60, 0.15)
    rat = g_c["gamma"]["qmax"] / g_c["beta"]["qmax"]
    conv_ratios.append(rat)
    print(f"  Nk={Nk_c:3d}: Da={g_c['alpha']['qmax']:.3f}(r={g_c['alpha']['r']:.3f}), "
          f"Db={g_c['beta']['qmax']:.3f}(r={g_c['beta']['r']:.3f}), "
          f"Dg=[{g_c['gamma']['qmin']:.3f},{g_c['gamma']['qmax']:.3f}] meV, Dg/Db={rat:.4f}, Tc={Tc_c:.2f}K")
assert abs(conv_ratios[2] - conv_ratios[1]) / conv_ratios[2] < 0.005, "k-mesh ratio must converge within 0.5%"

# ============================================================================
# PILLAR 3: 4-Orbital (16x16) Matrix-RPA + Physical Hund J_perp <= 0.6 eV
# ============================================================================
print("\n" + "=" * 78)
print("PILLAR 3: 4-Orbital Matrix-RPA, Physical J_perp <= 0.6 eV & Nodal Boundaries")
print("=" * 78)


def build_U_rpa(U, J, Vp_zz=0.0, Vp_xx=0.0, Vp_xz=0.0):
    Up = U - 2 * J
    assert Up > 0.0, "Kanamori positivity U' = U - 2J > 0 violated in RPA!"
    Us = np.zeros((16, 16)); Uc = np.zeros((16, 16))
    for loff in (0, 2):
        for o1 in (0, 1):
            a = loff + o1
            Us[a * 4 + a, a * 4 + a] = U; Uc[a * 4 + a, a * 4 + a] = U
            for o2 in (0, 1):
                if o1 == o2:
                    continue
                b = loff + o2
                Us[a * 4 + a, b * 4 + b] = J;       Us[a * 4 + b, b * 4 + a] = Up;      Us[a * 4 + b, a * 4 + b] = J
                Uc[a * 4 + a, b * 4 + b] = 2 * Up - J; Uc[a * 4 + b, b * 4 + a] = 2 * J - Up; Uc[a * 4 + b, a * 4 + b] = J
    for o1, o2, val in [(0, 0, Vp_xx), (1, 1, Vp_zz), (0, 1, Vp_xz), (1, 0, Vp_xz)]:
        if val != 0.0:
            a, b = o1, 2 + o2
            Uc[a * 4 + a, b * 4 + b] += 2.0 * val; Uc[b * 4 + b, a * 4 + a] += 2.0 * val
    return Us, Uc


def compute_rpa_chi0(p, Nk=40, target_n=3.0, T=0.02, Z=1.0):
    ks = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(ks, ks, indexing="ij")
    cx, cy = np.cos(KX), np.cos(KY)
    Tx = p["ex"] + 2 * p["t1x"] * (cx + cy) + 4 * p["t2x"] * cx * cy
    Tz = p["ez"] + 2 * p["t1z"] * (cx + cy) + 4 * p["t2z"] * cx * cy
    V = 2 * p["t3"] * (cx - cy); Vp = 2 * p["t4"] * (cx - cy)
    H = np.zeros((Nk, Nk, 4, 4))
    H[:, :, 0, 0] = Tx; H[:, :, 2, 2] = Tx; H[:, :, 1, 1] = Tz; H[:, :, 3, 3] = Tz
    H[:, :, 0, 1] = V;  H[:, :, 1, 0] = V;  H[:, :, 2, 3] = V;  H[:, :, 3, 2] = V
    H[:, :, 0, 2] = p["tpx"]; H[:, :, 2, 0] = p["tpx"]; H[:, :, 1, 3] = p["tpz"]; H[:, :, 3, 1] = p["tpz"]
    H[:, :, 0, 3] = Vp; H[:, :, 3, 0] = Vp; H[:, :, 1, 2] = Vp; H[:, :, 2, 1] = Vp
    E0, Uvec = np.linalg.eigh(H)
    mu0 = brentq(lambda m: 2.0 * np.mean(np.sum(1.0 / (np.exp(np.clip(Z * (E0 - m) / T, -50, 50)) + 1.0), -1)) - target_n, -2.0, 2.0)
    xi = Z * (E0 - mu0)
    f = 1.0 / (np.exp(np.clip(xi / T, -50, 50)) + 1.0)
    df = -f * (1.0 - f) / T
    P = (Uvec[:, :, :, None, :] * Uvec[:, :, None, :, :]).reshape(Nk, Nk, 16, 4)
    chi0 = np.zeros((Nk, Nk, 16, 16))
    sgn_swap = np.array([-1 if o in (0, 2) else 1 for o in range(4)])
    mask_swap = np.outer(sgn_swap, sgn_swap).reshape(16)
    swap_mat = np.outer(mask_swap, mask_swap)
    N = Nk * Nk
    for iqx in range(Nk // 2 + 1):
        for iqy in range(iqx, Nk // 2 + 1):
            xi_q = np.roll(np.roll(xi, -iqx, axis=0), -iqy, axis=1)
            f_q = np.roll(np.roll(f, -iqx, axis=0), -iqy, axis=1)
            P_q = np.roll(np.roll(P, -iqx, axis=0), -iqy, axis=1)
            dxi = xi[:, :, :, None] - xi_q[:, :, None, :]
            L = np.where(np.abs(dxi) > 1e-7, -(f[:, :, :, None] - f_q[:, :, None, :]) / np.where(np.abs(dxi) > 1e-7, dxi, 1.0), -df[:, :, :, None])
            A = np.einsum("xyan,xynm->xyam", P, L)
            M = np.einsum("xyam,xybm->ab", A, P_q) / N
            c_q = M.reshape(4, 4, 4, 4).transpose(0, 2, 3, 1).reshape(16, 16)
            for sx in (iqx, (Nk - iqx) % Nk):
                for sy in (iqy, (Nk - iqy) % Nk):
                    chi0[sx, sy] = c_q
            if iqx != iqy:
                c_sw = c_q * swap_mat
                for sx in (iqy, (Nk - iqy) % Nk):
                    for sy in (iqx, (Nk - iqx) % Nk):
                        chi0[sx, sy] = c_sw
    return mu0, chi0


def rpa_fs_kernel(p, mu0, chi0, U, J_over_U=0.15, Z=1.0, Vp_zz=0.0, Vp_xx=0.0, Vp_xz=0.0, Nfs_wedge=12):
    Nk = chi0.shape[0]
    Us, Uc = build_U_rpa(U, J_over_U * U, Vp_zz=Vp_zz, Vp_xx=Vp_xx, Vp_xz=Vp_xz)
    I16 = np.eye(16)
    Vp_grid = np.zeros((Nk, Nk, 16, 16))
    for i in range(Nk):
        for j in range(Nk):
            c0 = chi0[i, j]
            Vp_grid[i, j] = 0.5 * (3 * Us @ c0 @ np.linalg.inv(I16 - Us @ c0) @ Us
                                   - Uc @ c0 @ np.linalg.inv(I16 + Uc @ c0) @ Uc + Us + Uc)

    def eb(kx, ky, b):
        cx, cy = np.cos(kx), np.cos(ky)
        Tx = p["ex"] - mu0 + 2 * p["t1x"] * (cx + cy) + 4 * p["t2x"] * cx * cy
        Tz = p["ez"] - mu0 + 2 * p["t1z"] * (cx + cy) + 4 * p["t2z"] * cx * cy
        V = 2 * p["t3"] * (cx - cy); Vp = 2 * p["t4"] * (cx - cy)
        H = Z * (np.array([[Tx + p["tpx"], V + Vp], [V + Vp, Tz + p["tpz"]]]) if b < 2
                 else np.array([[Tx - p["tpx"], V - Vp], [V - Vp, Tz - p["tpz"]]]))
        ev, vec = np.linalg.eigh(H)
        v2 = vec[:, b if b < 2 else b - 2]
        v4 = np.array([v2[0], v2[1], v2[0], v2[1]]) / np.sqrt(2) if b < 2 \
             else np.array([v2[0], v2[1], -v2[0], -v2[1]]) / np.sqrt(2)
        return ev[b if b < 2 else b - 2], v4, (+1 if b < 2 else -1)

    ths = np.linspace(0, np.pi / 4, Nfs_wedge + 1)
    thm = 0.5 * (ths[:-1] + ths[1:])
    pts = []
    for bn, b, (c0x, c0y), sgn, (r0, r1) in [
        ("alpha", 1, (0, 0), +1, (0.05, np.pi)),
        ("beta",  2, (np.pi, np.pi), -1, (0.05, np.pi * 1.35)),
        ("gamma", 0, (np.pi, np.pi), -1, (0.02, np.pi * 0.85)),
    ]:
        ep = []
        for th in ths:
            rm = min(r1, np.pi / max(np.cos(th), 1e-6))
            rs = np.linspace(r0, rm, 90)
            vs = [eb(c0x + sgn * r * np.cos(th), c0y + sgn * r * np.sin(th), b)[0] for r in rs]
            i0 = next(i for i in range(len(rs) - 1) if vs[i] * vs[i + 1] <= 0)
            rF = brentq(lambda r: eb(c0x + sgn * r * np.cos(th), c0y + sgn * r * np.sin(th), b)[0], rs[i0], rs[i0 + 1])
            ep.append([c0x + sgn * rF * np.cos(th), c0y + sgn * rF * np.sin(th)])
        ep = np.array(ep); ds = np.hypot(np.diff(ep[:, 0]), np.diff(ep[:, 1]))
        for iseg, th in enumerate(thm):
            rm = min(r1, np.pi / max(np.cos(th), 1e-6))
            rs = np.linspace(r0, rm, 90)
            vs = [eb(c0x + sgn * r * np.cos(th), c0y + sgn * r * np.sin(th), b)[0] for r in rs]
            i0 = next(i for i in range(len(rs) - 1) if vs[i] * vs[i + 1] <= 0)
            rF = brentq(lambda r: eb(c0x + sgn * r * np.cos(th), c0y + sgn * r * np.sin(th), b)[0], rs[i0], rs[i0 + 1])
            kx0, ky0 = c0x + sgn * rF * np.cos(th), c0y + sgn * rF * np.sin(th); h = 1e-4
            vF = np.hypot((eb(kx0 + h, ky0, b)[0] - eb(kx0 - h, ky0, b)[0]) / (2 * h),
                          (eb(kx0, ky0 + h, b)[0] - eb(kx0, ky0 - h, b)[0]) / (2 * h))
            w = ds[iseg] / (vF * (2 * np.pi) ** 2)
            dx0, dy0 = kx0 - c0x, ky0 - c0y
            for (dx, dy) in [(dx0, dy0), (dy0, dx0), (-dy0, dx0), (-dx0, dy0),
                             (-dx0, -dy0), (-dy0, -dx0), (dy0, -dx0), (dx0, -dy0)]:
                kx = ((c0x + dx + np.pi) % (2 * np.pi)) - np.pi
                ky = ((c0y + dy + np.pi) % (2 * np.pi)) - np.pi
                _, v4, par = eb(kx, ky, b)
                pts.append((bn, kx, ky, w, v4, par))

    Mfs = len(pts)
    ka = np.array([[x[1], x[2]] for x in pts]); wa = np.array([x[3] for x in pts])
    va = np.array([x[4] for x in pts]); par = np.array([x[5] for x in pts]); na = np.array([x[0] for x in pts])
    G = np.zeros((Mfs, Mfs))
    for i in range(Mfs):
        for sq in (-1.0, +1.0):
            fx = ((ka[i, 0] + sq * ka[:, 0]) / (2 * np.pi) * Nk) % Nk
            fy = ((ka[i, 1] + sq * ka[:, 1]) / (2 * np.pi) * Nk) % Nk
            ix0 = np.floor(fx).astype(int) % Nk; ix1 = (ix0 + 1) % Nk
            iy0 = np.floor(fy).astype(int) % Nk; iy1 = (iy0 + 1) % Nk
            tx, ty = fx - np.floor(fx), fy - np.floor(fy)
            M = ((1 - tx) * (1 - ty))[:, None, None] * Vp_grid[ix0, iy0] + (tx * (1 - ty))[:, None, None] * Vp_grid[ix1, iy0] + \
                ((1 - tx) * ty)[:, None, None] * Vp_grid[ix0, iy1] + (tx * ty)[:, None, None] * Vp_grid[ix1, iy1]
            u = (va[i][None, :, None] * va[:, None, :]).reshape(Mfs, 16)
            G[i, :] += 0.5 * np.einsum("ji,jik,jk->j", u, M, u)
    return 0.5 * (G + G.T), ka, wa, va, par, na


def solve_gap_eig(G, wa, na, ka, scale_beta=12.2):
    sw = np.sqrt(wa)
    ev, evec = np.linalg.eigh(-(sw[:, None] * G * sw[None, :]))
    lam1, lam2 = ev[-1], ev[-2]
    g = evec[:, -1] / sw
    gb = g[na == "beta"]
    g *= scale_beta / np.max(np.abs(gb))
    if np.mean(g[na == "beta"]) > 0:
        g = -g
    gg, kg = g[na == "gamma"], ka[na == "gamma"]
    p_s = abs(np.mean(gg))
    p_dx2 = abs(np.mean(gg * (np.cos(kg[:, 0]) - np.cos(kg[:, 1]))))
    p_dxy = abs(np.mean(gg * np.sin(kg[:, 0]) * np.sin(kg[:, 1])))
    sym = ["s_pm", "d_x2-y2", "d_xy"][int(np.argmax([p_s, p_dx2, p_dxy]))]
    res = dict(sym=sym, lam1=lam1, lam2=lam2)
    for bn in ("alpha", "beta", "gamma"):
        a = g[na == bn]
        am, aM = np.min(np.abs(a)), np.max(np.abs(a))
        nod = (a.min() * a.max() < 0)
        res[bn] = (a.min(), a.max(), (aM - am) / (aM + am) if not nod else 1.0 + am / aM, nod)
    return res


Us1, _ = build_U_rpa(1.0, 0.15)
# 3a. Bare DFT bands (Z=1.0, T=0.02): bare RPA vs physical Hund J_perp <= 0.6 eV & cRPA V_perp <= 0.40 U
mu_rpa, chi0_rpa = compute_rpa_chi0(p19, Nk=40, target_n=3.0, T=0.02, Z=1.0)
Uc_19 = 1.0 / max(np.max(np.linalg.eigvals(Us1 @ chi0_rpa[i, j]).real) for i in range(21) for j in range(i, 21))
print(f"3a. Bare DFT bands (Z=1.0, Nk=40, T=0.02): mu={mu_rpa:.5f}, U_c={Uc_19:.4f} eV")
for Uf, vfrac, Jpairs in [
    (0.90, 0.00, [(0.0, 0.0), (0.5, 0.5), (0.6, 0.6)]),
    (0.70, 0.00, [(0.5, 0.5), (0.6, 0.6)]),
    (0.50, 0.00, [(0.6, 0.4), (0.6, 0.6)]),
    (0.50, 0.30, [(0.6, 0.5), (0.6, 0.6)]),
    (0.50, 0.40, [(0.5, 0.5), (0.6, 0.6)]),
]:
    Uval = Uf * Uc_19
    Vzz, Vxx, Vxz = vfrac * Uval, 0.5 * vfrac * Uval, 0.75 * vfrac * Uval
    assert Vzz <= 0.40 * Uval + 1e-12
    _, Uc_chk = build_U_rpa(Uval, 0.15 * Uval, Vp_zz=Vzz, Vp_xx=Vxx, Vp_xz=Vxz)
    assert max(np.max(np.linalg.eigvals(-Uc_chk @ chi0_rpa[i, j]).real) for i in range(21) for j in range(i, 21)) < 0.9
    G_rpa, ka, wa, va, par, na = rpa_fs_kernel(p19, mu_rpa, chi0_rpa, Uval, Z=1.0,
                                               Vp_zz=Vzz, Vp_xx=Vxx, Vp_xz=Vxz, Nfs_wedge=12)
    px = par * (va[:, 0] ** 2 + va[:, 2] ** 2); pz = par * (va[:, 1] ** 2 + va[:, 3] ** 2)
    for Jpz, Jpx in Jpairs:
        assert Jpx <= Jpz <= 0.60 + 1e-12
        G_tot = G_rpa - 0.5 * Jpz * np.outer(pz, pz) - 0.5 * Jpx * np.outer(px, px)
        r = solve_gap_eig(G_tot, wa, na, ka)
        vtag = f"Vzz={vfrac:.2f}U" if vfrac > 0 else "Vp=0     "
        print(f"  Bare U/Uc={Uf:.2f} {vtag} Jp=({Jpz:.1f},{Jpx:.1f}) | {r['sym']:5s} lam={r['lam1']:.2f} | "
              f"a=[{r['alpha'][0]:+5.2f},{r['alpha'][1]:+5.2f}](r={r['alpha'][2]:.2f}) | "
              f"b=[{r['beta'][0]:+6.2f},{r['beta'][1]:+5.2f}](r={r['beta'][2]:.2f},nod={r['beta'][3]}) | "
              f"g=[{r['gamma'][0]:+5.2f},{r['gamma'][1]:+5.2f}](r={r['gamma'][2]:.3f},nod={r['gamma'][3]})")
        if Jpz >= 0.5:
            assert r["sym"] == "s_pm" and not r["beta"][3] and not r["gamma"][3]

# 3b. ARPES-renormalized bands (Z=0.33, T=0.0066 = Z*0.02, ~3x mass enhancement):
#     RPA vertices U*, V_perp* <= 0.40 U* scale with Z; bare Mott superexchange J_perp <= 0.6 eV unrenormalized
#     (mathematically equivalent to bare Z=1 RPA with J_perp/Z = 1.52-1.82 eV, verified explicitly below).
mu_z, chi0_z = compute_rpa_chi0(p19, Nk=40, target_n=3.0, T=0.02 * 0.33, Z=0.33)
Uc_z = 1.0 / max(np.max(np.linalg.eigvals(Us1 @ chi0_z[i, j]).real) for i in range(21) for j in range(i, 21))
assert abs(Uc_z / Uc_19 - 0.33) < 1e-4, "Z-scaling of U_c* must equal Z=0.33"
print(f"\n3b. ARPES-renormalized bands (Z=0.33, Nk=40, T=0.0066): U_c*={Uc_z:.4f} eV (=0.3300*U_c),")
print("    cRPA V_perp^{zz*} <= 0.40 U*, unrenormalized Mott J_perp <= 0.6 eV (equiv. J_perp/Z <= 1.82 eV on bare bands):")
dg_z33_sym, dg_z33_all = [], []
for vlab, vfrac, rows_r in [
    ("V_perp*=0", 0.00, [(0.70, 0.5, 0.5), (0.70, 0.6, 0.6), (0.50, 0.5, 0.5), (0.50, 0.6, 0.6), (0.50, 0.6, 0.5)]),
    ("cRPA Vzz*=0.30 U*", 0.30, [(0.70, 0.6, 0.6), (0.50, 0.5, 0.5), (0.50, 0.6, 0.6), (0.50, 0.6, 0.5)]),
    ("cRPA Vzz*=0.40 U*", 0.40, [(0.70, 0.5, 0.5), (0.70, 0.6, 0.6), (0.50, 0.5, 0.5), (0.50, 0.6, 0.6), (0.50, 0.6, 0.5)]),
]:
    print(f"  [{vlab}]")
    by_uf = {}
    for Uf, Jpz, Jpx in rows_r:
        by_uf.setdefault(Uf, []).append((Jpz, Jpx))
    for Uf, jlist in by_uf.items():
        Uval = Uf * Uc_z
        Vzz, Vxx, Vxz = vfrac * Uval, 0.5 * vfrac * Uval, 0.75 * vfrac * Uval
        assert Vzz <= 0.40 * Uval + 1e-12, "Interlayer V_perp^{zz*} must not exceed 0.40 U*!"
        _, Uc_chk = build_U_rpa(Uval, 0.15 * Uval, Vp_zz=Vzz, Vp_xx=Vxx, Vp_xz=Vxz)
        assert max(np.max(np.linalg.eigvals(-Uc_chk @ chi0_z[i, j]).real) for i in range(21) for j in range(i, 21)) < 0.9
        Gz, kaz, waz, vaz, parz, naz = rpa_fs_kernel(p19, mu_z, chi0_z, Uval, Z=0.33,
                                                     Vp_zz=Vzz, Vp_xx=Vxx, Vp_xz=Vxz, Nfs_wedge=12)
        pxz = parz * (vaz[:, 0] ** 2 + vaz[:, 2] ** 2); pzz = parz * (vaz[:, 1] ** 2 + vaz[:, 3] ** 2)
        for Jpz, Jpx in jlist:
            assert Jpx <= Jpz <= 0.60 + 1e-12
            r = solve_gap_eig(Gz - 0.5 * Jpz * np.outer(pzz, pzz) - 0.5 * Jpx * np.outer(pxz, pxz), waz, naz, kaz)
            assert r["sym"] == "s_pm" and not r["beta"][3] and not r["gamma"][3]
            dg_z33_all.extend([r["gamma"][0], r["gamma"][1]])
            if abs(Jpx - Jpz) < 1e-12:
                dg_z33_sym.extend([r["gamma"][0], r["gamma"][1]])
            print(f"    U*/Uc*={Uf:.2f}(U*={Uval:.3f},Vzz*={Vzz:.3f}) Jp=({Jpz:.1f},{Jpx:.1f}) | {r['sym']:5s} lam={r['lam1']:.2f} | "
                  f"a=[{r['alpha'][0]:+5.2f},{r['alpha'][1]:+5.2f}](r={r['alpha'][2]:.2f}) | "
                  f"b=[{r['beta'][0]:+6.2f},{r['beta'][1]:+5.2f}](r={r['beta'][2]:.2f},nod={r['beta'][3]}) | "
                  f"g=[{r['gamma'][0]:+5.2f},{r['gamma'][1]:+5.2f}](r={r['gamma'][2]:.3f},nod={r['gamma'][3]})")
            if Uf == 0.50 and vfrac == 0.40 and Jpz == 0.6 and Jpx == 0.6:
                # Verify exact Z-scaling equivalence against bare Z=1 with (U/Z, V*/Z, Jp/Z)
                G_eq, kae, wae, vae, pare, nae = rpa_fs_kernel(
                    p19, mu_rpa, chi0_rpa, Uval / 0.33, Z=1.0,
                    Vp_zz=Vzz / 0.33, Vp_xx=Vxx / 0.33, Vp_xz=Vxz / 0.33, Nfs_wedge=12)
                pxe = pare * (vae[:, 0] ** 2 + vae[:, 2] ** 2); pze = pare * (vae[:, 1] ** 2 + vae[:, 3] ** 2)
                r_eq = solve_gap_eig(G_eq - 0.5 * (Jpz / 0.33) * np.outer(pze, pze) - 0.5 * (Jpx / 0.33) * np.outer(pxe, pxe), wae, nae, kae)
                assert abs(r["lam1"] - r_eq["lam1"]) < 1e-10 and abs(r["gamma"][0] - r_eq["gamma"][0]) < 1e-10
print(f"  Z=0.33 physical cRPA window nodeless gamma span: [{min(dg_z33_sym):.2f}, {max(dg_z33_sym):.2f}] meV (Jp^x=Jp^z); "
      f"[{min(dg_z33_all):.2f}, {max(dg_z33_all):.2f}] meV (incl. Jp^x<Jp^z); Z-scaling identity verified to <1e-10.")

# 3c. Nodal transition boundaries (bare Z=1.0: sharp low-T, interlayer V_perp, hole doping)
print("\n3c. Nodal transition boundaries (bare Z=1.0):")
mu_lo, chi0_lo = compute_rpa_chi0(p19, Nk=40, target_n=3.0, T=0.005, Z=1.0)
Uc_lo = 1.0 / max(np.max(np.linalg.eigvals(Us1 @ chi0_lo[i, j]).real) for i in range(21) for j in range(i, 21))
G_lo, ka_l, wa_l, va_l, par_l, na_l = rpa_fs_kernel(p19, mu_lo, chi0_lo, 0.90 * Uc_lo, Z=1.0, Nfs_wedge=12)
px_l = par_l * (va_l[:, 0] ** 2 + va_l[:, 2] ** 2); pz_l = par_l * (va_l[:, 1] ** 2 + va_l[:, 3] ** 2)
r_lo0 = solve_gap_eig(G_lo, wa_l, na_l, ka_l)
r_lo1 = solve_gap_eig(G_lo - 0.5 * 0.6 * np.outer(pz_l, pz_l) - 0.5 * 0.6 * np.outer(px_l, px_l), wa_l, na_l, ka_l)
print(f"  Sharp T=0.005 bare RPA (Jp=0): b_nod={r_lo0['beta'][3]}, g_nod={r_lo0['gamma'][3]} g=[{r_lo0['gamma'][0]:+.2f},{r_lo0['gamma'][1]:+.2f}]")
print(f"  Sharp T=0.005 + Jp=(0.6,0.6) : b_nod={r_lo1['beta'][3]}, g_nod={r_lo1['gamma'][3]} g=[{r_lo1['gamma'][0]:+.2f},{r_lo1['gamma'][1]:+.2f}]")
assert r_lo0["beta"][3] and r_lo0["gamma"][3] and not r_lo1["beta"][3] and not r_lo1["gamma"][3]

for lab_v, Vzz, Vxz in [("Vp_zz=0.35, Vp_xz=0.00 (pure)", 0.35, 0.0),
                        ("Vp_zz=0.70, Vp_xz=0.525 (cRPA)", 0.70, 0.525)]:
    Gv, kav, wav, _, _, nav = rpa_fs_kernel(p19, mu_rpa, chi0_rpa, 0.85 * Uc_19, Z=1.0, Vp_zz=Vzz, Vp_xz=Vxz, Nfs_wedge=10)
    rv = solve_gap_eig(Gv, wav, nav, kav)
    print(f"  {lab_v:32s}: leading={rv['sym']:5s} (lam1={rv['lam1']:.3f}), b_nod={rv['beta'][3]}, g_nod={rv['gamma'][3]}, "
          f"|a|/|b|={max(abs(rv['alpha'][0]),abs(rv['alpha'][1]))/12.2:.2f}")
    if Vxz == 0.0:
        assert rv["sym"] == "d_xy" and rv["gamma"][3]
    else:
        assert rv["sym"] == "s_pm" and not rv["beta"][3] and not rv["gamma"][3]

mu_28, chi0_28 = compute_rpa_chi0(p19, Nk=40, target_n=2.80, T=0.02, Z=1.0)
Uc_28 = 1.0 / max(np.max(np.linalg.eigvals(Us1 @ chi0_28[i, j]).real) for i in range(21) for j in range(i, 21))
G28, ka28, wa28, _, _, na28 = rpa_fs_kernel(p19, mu_28, chi0_28, 0.90 * Uc_28, Z=1.0, Nfs_wedge=10)
r28 = solve_gap_eig(G28, wa28, na28, ka28)
print(f"  Hole doping n=2.80 (bare RPA): leading={r28['sym']} (lam1={r28['lam1']:.3f}), g_nod={r28['gamma'][3]}")
assert r28["sym"] == "d_xy" and r28["gamma"][3]

# ============================================================================
# PILLAR 4: Direct Pure-dz2 B1g/B2g Spectra, Screened+Leggett A1g & BTK Check
# ============================================================================
print("\n" + "=" * 78)
print("PILLAR 4: Direct Pure-dz2 B1g/B2g Spectra, Screened+Leggett A1g & BTK")
print("=" * 78)


def tsuneto_complex(z, D):
    """Exact analytic Tsuneto-Maki function int_{-inf}^{inf} dxi 4 D^2 / [E (4 E^2 - z^2)]."""
    z = np.asarray(z, dtype=complex)
    D = np.asarray(D, dtype=float)
    z_b, D_b = np.broadcast_arrays(z, D)
    out = np.zeros_like(z_b, dtype=complex)
    mask = np.abs(D_b) > 1e-12
    zm, Dm = z_b[mask], np.abs(D_b[mask])
    a = zm / (2.0 * Dm)
    s = np.sqrt(1.0 - a * a + 0j)
    s = np.where(s.real < 0, -s, s)
    w = a / s
    val = (2.0 / (a * s)) * np.arctan(w)
    out[mask] = np.where(np.abs(a) < 1e-6, 2.0, val)
    return out


# 4a. Direct B1g/B2g Raman spectra for pure-d_z2 vs d_{x2-y2} vs anisotropic s-wave (Request 3)
print("4a. Direct B1g & B2g Raman spectra: quadratic diagonal node of pure-dz2 pairing (Jiang 19.7 GPa)")
_, fs19_hi = trace_fs_2d("jiang_19.7", Nth=180)
for nm in ("alpha", "beta"):
    d = fs19_hi[nm]
    phi = np.pi / 4.0 - d["th"]
    c_wz = d["wZ"][-10:] / (phi[-10:] ** 2)
    io_term = np.abs(2.0 * d["ux"] * d["uz"] * (np.cos(d["k"][:, 0]) - np.cos(d["k"][:, 1])))
    c_io = io_term[-10:] / (phi[-10:] ** 2)
    print(f"  {nm:5s} quadratic diagonal coeff: w_z/(pi/4-th)^2={c_wz[-1]:.3f}, |2*ux*uz*(cx-cy)|/(pi/4-th)^2={c_io[-1]:.3f}")
    assert c_wz.std() / c_wz[-1] < 0.02

# Cubic-spline angular refinement onto Nth_fine=2000 eliminates grid aliasing in clean low-Omega power-law fits
dth_hi = (np.pi / 4.0) / 180.0
Nth_fine = 2000
th_edges_f = np.linspace(0.0, np.pi / 4.0, Nth_fine + 1)
th_fine = 0.5 * (th_edges_f[:-1] + th_edges_f[1:])
dth_fine = (np.pi / 4.0) / Nth_fine
fs19_fine = {}
for nm in ("alpha", "beta"):
    d = fs19_hi[nm]
    ux_f = CubicSpline(d["th"], d["ux"])(th_fine)
    uz_f = CubicSpline(d["th"], d["uz"])(th_fine)
    kx_f = CubicSpline(d["th"], d["k"][:, 0])(th_fine)
    ky_f = CubicSpline(d["th"], d["k"][:, 1])(th_fine)
    w_f = CubicSpline(d["th"], d["w"] / dth_hi)(th_fine) * dth_fine
    gMO_f = np.column_stack([CubicSpline(d["th"], d["gMO"][:, c])(th_fine) for c in range(3)])
    gBA_f = np.column_stack([CubicSpline(d["th"], d["gBA"][:, c])(th_fine) for c in range(3)])
    fs19_fine[nm] = dict(th=th_fine, k=np.column_stack([kx_f, ky_f]), w=w_f,
                         ux=ux_f, uz=uz_f, wZ=uz_f ** 2, gMO=gMO_f, gBA=gBA_f)

omegas_b = np.linspace(0.5, 45.0, 446)
d_a19, d_b19 = fs19_hi["alpha"], fs19_hi["beta"]
# Exact arXiv:2606.29470 convention: Delta^{xz}(k) = 2*D_xz*(cos kx - cos ky) => band projection 4*ux*uz*(cos kx - cos ky)*D_xz
io4_a0 = 4.0 * d_a19["ux"][0] * d_a19["uz"][0] * (np.cos(d_a19["k"][0, 0]) - np.cos(d_a19["k"][0, 1]))
io4_b0 = 4.0 * d_b19["ux"][0] * d_b19["uz"][0] * (np.cos(d_b19["k"][0, 0]) - np.cos(d_b19["k"][0, 1]))
Dzp_pure = 9.0 / d_a19["wZ"][0]; Dzm_pure = -12.2 / d_b19["wZ"][0]
Dxz_cal = 2.0
Dzp_io = (9.0 - Dxz_cal * abs(io4_a0)) / d_a19["wZ"][0]
Dzm_io = -(12.2 - Dxz_cal * abs(io4_b0)) / d_b19["wZ"][0]
print(f"  Calibrated amplitudes: pure-dz2 (Dz+={Dzp_pure:.1f}, Dz-={Dzm_pure:.1f} meV); "
      f"pure-dz2 + D_xz=2.0 meV (2606.29470 conv: Dz+={Dzp_io:.1f}, Dz-={Dzm_io:.1f} meV)")

def gap_swave(nm, d):
    if nm == "alpha": return 9.0 * (1.0 + 0.05 * np.cos(4 * (d["th"] + np.pi / 4))) / 1.05
    if nm == "beta":  return 12.2 * (1.0 + 0.05 * np.cos(4 * (d["th"] + np.pi / 4))) / 1.05
    return np.full_like(d["th"], 6.7)

def gap_dwave(nm, d):
    return (9.0 if nm == "alpha" else (12.2 if nm == "beta" else 6.7)) * np.cos(2 * d["th"])

def gap_pure_dz2(nm, d):
    return d["wZ"] * (Dzm_pure if nm == "beta" else Dzp_pure)

def gap_pure_dz2_io(nm, d):
    # io4_a0 > 0 and io4_b0 < 0, so +Dxz_cal * io4 adds constructively with Dz+ > 0 on alpha and Dz- < 0 on beta
    io4 = 4.0 * d["ux"] * d["uz"] * (np.cos(d["k"][:, 0]) - np.cos(d["k"][:, 1]))
    return d["wZ"] * (Dzm_io if nm == "beta" else Dzp_io) + Dxz_cal * io4

w_pl_asym = np.geomspace(0.05, 0.5, 25)
w_pl_mid = np.geomspace(0.3, 3.0, 25)
m_lo_b = (omegas_b >= 1.5) & (omegas_b <= 12.4)  # 12..100 cm^-1 sub-gap window
for mode in ("BA", "MO"):
    print(f"  [{mode} vertices, Gam=1.5 meV (converged Nth_fine=2000 power laws: asym 0.05-0.5 @ Gam=0.005, mid 0.3-3.0 @ Gam=0.02)]:")
    for lab, fn, is_nodal in [("Aniso s-wave (r=0.05,DG)", gap_swave, False),
                              ("d_{x2-y2} (linear node)",  gap_dwave, True),
                              ("Pure d_z2 (Dx=0)",         gap_pure_dz2, True),
                              ("Pure d_z2 + D_xz=2meV",    gap_pure_dz2_io, True)]:
        B1 = np.zeros_like(omegas_b); B2 = np.zeros_like(omegas_b)
        for nm in ("alpha", "beta"):
            d = fs19_hi[nm]; g = d["gMO"] if mode == "MO" else d["gBA"]
            lam = tsuneto_complex(omegas_b[:, None] + 1.5j, fn(nm, d)[None, :]).imag
            B1 += np.sum(d["w"][None, :] * (g[:, 1] ** 2)[None, :] * lam, axis=1)
            B2 += np.sum(d["w"][None, :] * (g[:, 2] ** 2)[None, :] * lam, axis=1)
        wB1, wB2 = omegas_b[np.argmax(B1)], omegas_b[np.argmax(B2)]
        lo_rat = np.mean(B2[m_lo_b]) / np.max(B2)
        p_str = "gapped"
        if is_nodal:
            ps = []
            for warr, gam in [(w_pl_asym, 0.005), (w_pl_mid, 0.02)]:
                B2_pl = np.zeros_like(warr)
                for nm in ("alpha", "beta"):
                    d = fs19_fine[nm]; g = d["gMO"] if mode == "MO" else d["gBA"]
                    lam_pl = tsuneto_complex(warr[:, None] + 1j * gam, fn(nm, d)[None, :]).imag
                    B2_pl += np.sum(d["w"][None, :] * (g[:, 2] ** 2)[None, :] * lam_pl, axis=1)
                ps.append(np.polyfit(np.log(warr), np.log(B2_pl), 1)[0])
            p_asym, p_mid = ps
            p_str = f"p_asym={p_asym:.3f}, p_mid={p_mid:.3f}"
            assert wB2 < wB1 - 5.0 and lo_rat > 0.65, "Nodal state must invert B2g<B1g and flood sub-gap B2g"
            if "Pure d_z2" in lab:
                assert 0.45 < p_asym < 0.55, f"Pure d_z2 asymptotic B2g exponent must be ~0.50, got {p_asym}"
            else:
                assert 0.95 < p_asym < 1.03, f"Linear-node d-wave asymptotic B2g exponent must be ~1.00, got {p_asym}"
        else:
            assert wB2 > wB1 and lo_rat < 0.03
        print(f"    {lab:25s} | B1_pk={wB1:4.1f} meV ({wB1*8.0655:5.1f} cm-1) | "
              f"B2_pk={wB2:4.1f} meV ({wB2*8.0655:5.1f} cm-1) | B2_lo/pk={lo_rat:.3f} | {p_str}")

# 4b. Exact quadrature + single-band Ward identity verification
xis_q = np.linspace(-2000, 2000, 100001)
Eq = np.hypot(xis_q, 10.0)
for zq in (15.0 + 1.0j, 25.0 + 1.0j):
    Inum = np.trapezoid(400.0 / (Eq * (4 * Eq**2 - zq**2)), xis_q)
    Iana = tsuneto_complex(zq, 10.0)
    assert abs(Inum - Iana) < 5e-5

t0 = np.eye(2, dtype=complex); t1 = np.array([[0, 1], [1, 0]], dtype=complex)
t2 = np.array([[0, -1j], [1j, 0]], dtype=complex); t3 = np.array([[1, 0], [0, -1]], dtype=complex)
xis_w = np.linspace(-500, 500, 20001); Ew = np.hypot(xis_w, 10.0)
c3, c1 = xis_w / Ew, 10.0 / Ew
Pp = 0.5 * (t0[None] + c3[:, None, None] * t3[None] + c1[:, None, None] * t1[None])
Pm = 0.5 * (t0[None] - c3[:, None, None] * t3[None] - c1[:, None, None] * t1[None])
def Pi_ab(A, B, zv):
    return np.trapezoid(np.einsum("ab,kbc,cd,kda->k", A, Pm, B, Pp) / (zv - 2 * Ew)
                        - np.einsum("ab,kbc,cd,kda->k", A, Pp, B, Pm) / (zv + 2 * Ew), xis_w)
zw0 = 15.0 + 1.0j
ward_res = Pi_ab(t3, t3, zw0) - Pi_ab(t3, t2, zw0) * Pi_ab(t2, t3, zw0) / (Pi_ab(t2, t2, zw0) - Pi_ab(t2, t2, 1e-7j))
print(f"\n4b. Single-band Nambu Ward identity residual: {abs(ward_res):.2e} (exact zero!)")
assert abs(ward_res) < 1e-12


def raman_3band_leggett(fs, Da=9.0, Db=12.2, Dg=10.5, Zx=1.0, Zz=1.0, Gamma_ab=2.5, Gamma_g=2.5,
                        mode="MO", coupling="pure_interband", g_override=None, fix_idx=0):
    omegas = np.linspace(0.5, 50.0, 200)
    names = ("alpha", "beta", "gamma")
    Ds = np.array([Da, -Db, Dg], dtype=float)
    Pn = np.zeros((3, len(omegas)), dtype=complex)
    Pg1 = np.zeros((3, len(omegas)), dtype=complex)
    Pgg = np.zeros((3, len(omegas)), dtype=complex)
    B1 = np.zeros(len(omegas)); B2 = np.zeros(len(omegas))
    Ns = np.zeros(3)
    for ib, nm in enumerate(names):
        d = fs[nm]
        Zn = 1.0 / ((1 - d["wZ"]) / Zx + d["wZ"] / Zz)
        w_eff = d["w"] * Zn
        Ns[ib] = np.sum(w_eff)
        Gam = Gamma_g if nm == "gamma" else Gamma_ab
        z = omegas + 1j * Gam
        g = d["gMO"] if mode == "MO" else d["gBA"]
        gA1 = np.full_like(g[:, 0], g_override) if g_override is not None else g[:, 0]
        lam = tsuneto_complex(z, abs(Ds[ib]))
        Pn[ib] = np.sum(w_eff) * lam
        Pg1[ib] = np.sum(w_eff * gA1) * lam
        Pgg[ib] = np.sum(w_eff * gA1**2) * lam
        B1 += np.sum(w_eff * g[:, 1] ** 2) * lam.imag
        B2 += np.sum(w_eff * g[:, 2] ** 2) * lam.imag

    chi_scr = (np.sum(Pgg, 0) - np.sum(Pg1, 0) ** 2 / np.sum(Pn, 0)).imag
    chi_ind = np.sum(Pgg - Pg1**2 / np.where(np.abs(Pn) > 1e-12, Pn, 1e-12), 0).imag
    if Dg <= 1e-6:
        return omegas, chi_scr, chi_ind, chi_scr, B1, B2

    L = np.log(2.0 * 100.0 / np.abs(Ds))
    x = Ns * L * Ds
    if coupling == "pure_interband":
        M_lin = np.array([[x[1], 0, x[2]], [x[0], x[2], 0], [0, x[1], x[0]]])
        u_ab, u_bg, u_ag = np.linalg.solve(M_lin, Ds)
        U_mat = np.array([[0, u_ab, u_ag], [u_ab, 0, u_bg], [u_ag, u_bg, 0]])
    elif coupling == "interlayer":
        U_mat = 0.85 * np.outer(Ds, Ds) / np.dot(Ds, x) + 0.15 * np.diag(Ds / x)
    elif coupling == "uncoupled":
        U_mat = np.diag(Ds / x)
    elif coupling == "rigid":
        U_mat = (1 - 1e-5) * np.outer(Ds, Ds) / np.dot(Ds, x) + 1e-5 * np.diag(Ds / x)

    Uinv = np.linalg.inv(U_mat)
    NL = (Uinv @ Ds) / Ds
    Q = 2.0 * np.outer(Ds, Ds) * Uinv
    for n in range(3):
        Q[n, n] -= 2.0 * (Ds[n] ** 2) * NL[n]
    assert np.max(np.abs(np.sum(Q, axis=1))) < 1e-7 * (np.max(np.abs(Q)) + 1.0)

    # Use common external complex frequency z_ext = omega + i*Gamma_ab in the Nambu Ward factors so
    # global U(1) gauge invariance (independence of fix_idx) and spectral positivity hold even for Gamma_g != Gamma_ab.
    keep = [i for i in range(3) if i != fix_idx]
    chi_leg = np.zeros(len(omegas), dtype=complex)
    for iw in range(len(omegas)):
        z_ext = omegas[iw] + 1j * Gamma_ab
        K = Q - np.diag((z_ext**2 / 4.0) * Pn[:, iw])
        A = np.zeros((3, 3), dtype=complex)
        A[:2, :2] = K[np.ix_(keep, keep)]
        A[:2, 2] = -1j * (z_ext / 2.0) * Pn[keep, iw]
        A[2, :2] = +1j * (z_ext / 2.0) * Pn[keep, iw]
        A[2, 2] = -np.sum(Pn[:, iw])
        uL = np.array([+1j * (z_ext / 2.0) * Pg1[keep[0], iw], +1j * (z_ext / 2.0) * Pg1[keep[1], iw], -np.sum(Pg1[:, iw])])
        uR = np.array([-1j * (z_ext / 2.0) * Pg1[keep[0], iw], -1j * (z_ext / 2.0) * Pg1[keep[1], iw], -np.sum(Pg1[:, iw])])
        chi_leg[iw] = np.sum(Pgg[:, iw]) + uL @ np.linalg.solve(A, uR)
    return omegas, chi_scr, chi_ind, chi_leg.imag, B1, B2


w_r, c_scr0, c_ind0, c_unc, _, _ = raman_3band_leggett(fs19, coupling="uncoupled")
_, _, _, c_rig, _, _ = raman_3band_leggett(fs19, coupling="rigid")
_, _, _, c_const, _, _ = raman_3band_leggett(fs19, coupling="pure_interband", g_override=1.0)
_, _, _, c_g0, _, _ = raman_3band_leggett(fs19, Gamma_g=15.0, coupling="pure_interband", fix_idx=0)
_, _, _, c_g2, _, _ = raman_3band_leggett(fs19, Gamma_g=15.0, coupling="pure_interband", fix_idx=2)
_, _, _, c_const_neq, _, _ = raman_3band_leggett(fs19, Gamma_g=15.0, coupling="pure_interband", g_override=1.0)
print(f"    3-band exact limits: |uncoupled - indep|={np.max(np.abs(c_unc - c_ind0)):.2e}, "
      f"|rigid - Coulomb|={np.max(np.abs(c_rig - c_scr0)):.2e}, |const-vertex|={np.max(np.abs(c_const)):.2e}, "
      f"|gauge(Gg=15)|={np.max(np.abs(c_g0 - c_g2)):.2e}")
assert np.max(np.abs(c_unc - c_ind0)) < 1e-13
assert np.max(np.abs(c_rig - c_scr0)) < 5e-5
assert np.max(np.abs(c_const)) < 1e-13
assert np.max(np.abs(c_g0 - c_g2)) < 1e-13, "3-band Leggett must remain U(1) gauge-invariant for Gamma_g != Gamma_ab"
assert np.max(np.abs(c_const_neq)) < 1e-13, "Constant-vertex Ward identity must hold for Gamma_g != Gamma_ab"

# 4c. Cross-model A1g vertex sign and screening anomaly (Jiang 19.7, Luo 29.5, Gu 2D)
print("\n4c. Cross-model A1g vertex means and MO screened/Leggett A1g/B1g peak ratios (clean Gamma=2.5 meV):")
for mname in ("jiang_19.7", "luo", "gu2d"):
    _, fsm = fs_cache[mname]
    g_means = [np.sum(fsm[nm]["w"] * fsm[nm]["gMO"][:, 0]) / np.sum(fsm[nm]["w"]) for nm in ("alpha", "beta", "gamma")]
    assert g_means[0] > 0 and g_means[1] > 0 and g_means[2] < 0, f"Opposite A1g sign failed on {mname}"
    ratios = []
    for Dg in (0.0, 6.0, 10.5, 18.0, 23.0):
        w, cs, _, cl, B1, _ = raman_3band_leggett(fsm, Dg=Dg, mode="MO", coupling="pure_interband")
        _, _, _, cli, _, _ = raman_3band_leggett(fsm, Dg=Dg, mode="MO", coupling="interlayer")
        assert cli.min() >= -1e-12, f"Negative spectral weight in interlayer {mname} Dg={Dg}"
        if mname != "gu2d":
            assert cl.min() >= -1e-12, f"Negative spectral weight in pure_interband {mname} Dg={Dg}"
        r_scr, r_leg = np.max(cs) / np.max(B1), np.max(cl) / np.max(B1)
        if mname == "jiang_19.7" and Dg in (6.0, 10.5):
            assert r_leg >= 0.45 and r_scr >= 0.52, "Clean Branch I must exceed 0.45 (does NOT naturally match A1g suppression!)"
        ratios.append(f"Dg={Dg:4.1f}:scr={r_scr:.2f},leg={r_leg:.2f}")
    print(f"  {mname:10s} <gA1>_MO=({g_means[0]:+.3f},{g_means[1]:+.3f},{g_means[2]:+.3f}) | " + " | ".join(ratios))

print("\n    Jiang 19.7 GPa MO A1g_Leggett / B1g vs (Zz/Zx, Gamma_g, Dg):")
for cpl in ("pure_interband", "interlayer"):
    for ratio, Gg in [(1.0, 2.5), (0.4, 2.5), (0.4, 10.0), (0.4, 20.0), (0.1, 2.5)]:
        vals = []
        for Dg in (6.0, 10.5, 16.0, 18.0, 23.0):
            w, _, _, cl, B1, _ = raman_3band_leggett(fs19, Dg=Dg, Zx=0.5, Zz=0.5 * ratio, Gamma_g=Gg, mode="MO", coupling=cpl)
            assert cl.min() >= -1e-12, f"Causality violation (negative chi'') in {cpl} ratio={ratio} Gg={Gg} Dg={Dg}"
            vals.append(f"Dg={Dg:4.1f}:{np.max(cl)/np.max(B1):.2f}@{w[np.argmax(cl)]:4.1f}")
        print(f"    {cpl:14s} Zz/Zx={ratio:3.1f} Gg={Gg:4.1f}: " + " | ".join(vals))

# 4d. Direct B1g/B2g gamma visibility ceiling + BA A1g + nodal gamma A1g check
omegas_v = np.linspace(0.5, 50.0, 200); zv = omegas_v + 1j * 2.5
for mode in ("MO", "BA"):
    B1ab = sum(np.sum(fs19[nm]["w"] * (fs19[nm]["gMO" if mode == "MO" else "gBA"][:, 1] ** 2)) * tsuneto_complex(zv, D0).imag
               for nm, D0 in [("alpha", 9.0), ("beta", 12.2)])
    B2ab = sum(np.sum(fs19[nm]["w"] * (fs19[nm]["gMO" if mode == "MO" else "gBA"][:, 2] ** 2)) * tsuneto_complex(zv, D0).imag
               for nm, D0 in [("alpha", 9.0), ("beta", 12.2)])
    g_arr = fs19["gamma"]["gMO" if mode == "MO" else "gBA"]
    gB1_18 = np.max(np.sum(fs19["gamma"]["w"] * g_arr[:, 1] ** 2) * tsuneto_complex(zv, 18.0).imag) / np.max(B1ab)
    gB2_18 = np.max(np.sum(fs19["gamma"]["w"] * g_arr[:, 2] ** 2) * tsuneto_complex(zv, 18.0).imag) / np.max(B2ab)
    print(f"  Direct gamma visibility at Dg=18 meV ({mode}, Zz/Zx=1): gB1/B1={gB1_18:.4f}, gB2/B2={gB2_18:.4f}")
    assert gB1_18 < 0.08
    if mode == "BA":
        ba_r = []
        for Dg in (0.0, 6.0, 10.5, 18.0, 23.0):
            _, cs_b, _, cl_b, B1_b, _ = raman_3band_leggett(fs19, Dg=Dg, mode="BA", coupling="pure_interband")
            ba_r.append(f"Dg={Dg:4.1f}:scr={np.max(cs_b)/np.max(B1_b):.2f},leg={np.max(cl_b)/np.max(B1_b):.2f}")
        print("  Jiang 19.7 GPa BA A1g/B1g (pure_interband): " + " | ".join(ba_r))

B1_mo_pk = np.max(sum(np.sum(fs19[nm]["w"] * fs19[nm]["gMO"][:, 1] ** 2) * tsuneto_complex(zv, D0).imag
                      for nm, D0 in [("alpha", 9.0), ("beta", 12.2)]))
for gtype in ("dxy", "dx2y2"):
    vals_n = []
    for Dg in (6.0, 10.5, 18.0):
        Pgg = np.zeros(len(omegas_v), dtype=complex); Pg1 = np.zeros(len(omegas_v), dtype=complex); P11 = np.zeros(len(omegas_v), dtype=complex)
        for nm, D0 in [("alpha", 9.0), ("beta", 12.2), ("gamma", Dg)]:
            d = fs19[nm]; gA = d["gMO"][:, 0][None, :]
            Dk = (Dg * (np.sin(2 * d["th"]) if gtype == "dxy" else np.cos(2 * d["th"])))[None, :] if nm == "gamma" else np.full_like(d["th"], D0)[None, :]
            lam = tsuneto_complex(zv[:, None], Dk)
            w = d["w"][None, :]
            Pgg += np.sum(w * gA**2 * lam, 1); Pg1 += np.sum(w * gA * lam, 1); P11 += np.sum(w * lam, 1)
        r_n = np.max((Pgg - Pg1**2 / P11).imag) / B1_mo_pk
        assert r_n > 0.35
        vals_n.append(f"Dg={Dg:4.1f}:{r_n:.2f}")
    print(f"  Nodal gamma ({gtype:5s}) MO screened A1g/B1g: " + " | ".join(vals_n))

# 4e. 3-band Dynes-BTK Andreev conductance check
def btk_3K(Vs, D, Z=0.6, Gam=1.2, T_K=3.0):
    kBT = 0.08617333 * T_K
    Es = np.linspace(-45.0, 45.0, 1801); dE = Es[1] - Es[0]
    Ec = Es + 1j * Gam
    sq = np.sqrt(Ec**2 - D**2 + 0j)
    g1, g2 = (Ec - sq) / D, (Ec + sq) / D
    gam = np.where(np.abs(g1) <= np.abs(g2), g1, g2)
    Den = 1.0 + Z**2 * (1.0 - gam**2)
    sigma = (1.0 + Z**2) * (1.0 + np.abs(gam / Den) ** 2 - np.abs(-(1 - gam**2) * (Z**2 + 1j * Z) / Den) ** 2)
    out = np.zeros(len(Vs))
    for i, V in enumerate(Vs):
        x = np.clip((Es - V) / kBT, -40, 40)
        out[i] = np.sum(sigma * np.exp(x) / ((np.exp(x) + 1.0) ** 2 * kBT)) * dE
    return out

Vs = np.linspace(0.0, 35.0, 351)
ga_b = btk_3K(Vs, 9.0); gb_b = btk_3K(Vs, 12.2)
print("\n4e. 3-band Dynes-BTK (Z=0.6, T=3 K) c-axis vs ab-plane peaks:")
for lab, Dg in [("Phys-BdG (Dg=5.5)", 5.5), ("Local-DG (Dg=6.7)", 6.7),
                ("Local-AN (Dg=10.4)", 10.4), ("t-J best-fit (Dg=16.0)", 16.0), ("t-J AN (Dg=21.5)", 21.5)]:
    gg_b = btk_3K(Vs, Dg, Gam=1.5)
    Gab = 0.30 * ga_b + 0.55 * gb_b + 0.15 * gg_b
    Gc = 0.15 * ga_b + 0.25 * gb_b + 0.60 * gg_b
    pab = [f"{Vs[i]:.1f}" for i in range(1, len(Vs) - 1) if Vs[i] > 2 and Gab[i] > Gab[i - 1] and Gab[i] > Gab[i + 1]]
    pc = [f"{Vs[i]:.1f}" for i in range(1, len(Vs) - 1) if Vs[i] > 2 and Gc[i] > Gc[i - 1] and Gc[i] > Gc[i + 1]]
    print(f"  {lab:24s} | ab-plane peaks(meV)={pab} | c-axis peaks(meV)={pc}")

print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.1f} s.")
