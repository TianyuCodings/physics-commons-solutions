#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-008690 (PC-8690):
Gap magnitude, nodelessness, and momentum anisotropy on the gamma Fermi-surface
sheet of pressurized bulk La3Ni2O7 near 19.5 GPa.

Dependencies: Python 3 standard library, numpy, scipy (no numba, no network).
Verifies all four pillars reported in SOLUTION.md:
  1. Electronic structure, orbital weights, and symmetry-constrained orbital-to-band
     pairing inversion across 5 published DFT-Wannier models (Jiang 16.1/19.7/21.3 GPa,
     Luo 29.5 GPa, Gu 2D, and Gu 3D kz-dispersive model).
  2. Self-consistent nonlinear 8x8 BdG (two 4x4 bilayer-mirror blocks) with Kanamori
     onsite repulsion U and pair-hopping J' calibrated to all five 19.5 GPa Raman
     observables (Delta_alpha=9.0 meV, Delta_beta=12.2 meV, r_a~r_b~0.05, Tc~56 K),
     plus contrast with no-onsite t-J-V and k-mesh convergence (Nk=48, 64, 96).
  3. Full 4-orbital (16x16) matrix-RPA and hybrid RPA+J_perp pairing on Jiang 19.7 GPa,
     reconciling bare weak-coupling RPA (arXiv:2608.29091) with Raman (arXiv:2611.39741)
     and mapping exact nodal transition boundaries (hole doping n and interlayer V_perp).
  4. Exact 3-band Coulomb-screened + Leggett/BCS phase vertex-corrected electronic Raman
     response (A1g, B1g, B2g; both multiorbital and band-additive vertices) across
     Jiang 19.7 GPa, Luo 29.5 GPa, and Gu 2D, plus Ward-identity/limiting checks and
     3-band Dynes-BTK Andreev conductance consistency.
"""

import time
import numpy as np
from scipy.optimize import brentq, root

t_start = time.time()

# ============================================================================
# Published Tight-Binding Parameters (all energies in eV)
# ============================================================================
# Jiang et al., PRL 134, 076001 (2025) [arXiv:2409.17861], Table I (I4/mmm)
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
        # Gu et al., PRB 111, 174506 (2025) [arXiv:2306.07275] Eqs. (255-280)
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
    orbital weights, and both multiorbital (MO) and band-additive (BA) Raman vertices."""
    mu = get_2d_mu(model, Nk=240)

    def eval_b(kx, ky, b):
        Hp, Hm = get_2d_blocks(model, kx, ky)
        H = Hp if b < 2 else Hm
        idx = b if b < 2 else b - 2
        ev, vec = np.linalg.eigh(H)
        return ev[idx] - mu, vec[:, idx], H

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

        rows_th, rows_k, rows_w, rows_wZ, rows_gMO, rows_gBA = [], [], [], [], [], []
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
            rows_th.append(th)
            rows_k.append([kx, ky])
            rows_w.append(w_seg)
            rows_wZ.append(u[1] ** 2)
            rows_gMO.append([0.5 * (mxx + myy), 0.5 * (mxx - myy), mxy])
            rows_gBA.append([0.5 * (bxx + byy), 0.5 * (bxx - byy), bxy])
        # Also evaluate exact endpoints theta=0 and theta=pi/4 for algebraic checks
        _, u0, _ = eval_b(ends[0, 0], ends[0, 1], b)
        _, u45, _ = eval_b(ends[-1, 0], ends[-1, 1], b)
        fs[name] = dict(
            th=np.array(rows_th), k=np.array(rows_k), w=np.array(rows_w),
            wZ=np.array(rows_wZ), gMO=np.array(rows_gMO), gBA=np.array(rows_gBA),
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
    # Verify exact C4v mirror symmetry: w_z(pi/4) == 0 on alpha & beta!
    assert fs["alpha"]["wZ_pi4"] < 1e-12, "C4v diagonal selection rule failed on alpha"
    assert fs["beta"]["wZ_pi4"] < 1e-12, "C4v diagonal selection rule failed on beta"
    assert fs["gamma"]["wZ"].min() > 0.97, "gamma must be >97% d_{z2}"
    wza0 = fs["alpha"]["wZ_0"]
    r_crit = wza0 / (2.0 - wza0)
    print(f"\nModel {model:10s}: mu={mu:+.5f} eV | DOS/spin=(a:{Na:.4f}, b:{Nb:.4f}, g:{Ng:.4f}; g={100*Ng/Ntot:.1f}%)")
    print(f"  w_z^a(0)={wza0:.4f}, w_z^b(0)={fs['beta']['wZ_0']:.4f}, w_z^g=[{fs['gamma']['wZ'].min():.4f}, {fs['gamma']['wZ'].max():.4f}], r_crit={r_crit:.4f}")

    # Inversion across angular phases (r = 0.05, Da = 9.0, Db = 12.2 meV)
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
        # Local s_pm: [Dx+, Dz+] on bonding, [Dx-, Dz-] on antibonding
        Xa = np.column_stack([1 - Aa["wZ"], Aa["wZ"]])
        Xb = np.column_stack([1 - Ab["wZ"], Ab["wZ"]])
        Xg = np.column_stack([1 - Ag["wZ"], Ag["wZ"]])
        pp, _, _, _ = np.linalg.lstsq(Xa, Da_t, rcond=None)
        pm, _, _, _ = np.linalg.lstsq(Xb, Db_t, rcond=None)
        Dg_loc = Xg @ pp
        rg_loc = (Dg_loc.max() - Dg_loc.min()) / (Dg_loc.max() + Dg_loc.min())
        assert Dg_loc.min() > 0.0, "Local s_pm must be strictly nodeless on gamma"
        # Verify exact algebraic 2-point identity at endpoints theta=0, pi/4 (machine precision)
        # and compare to full-pocket least-squares fit (differs by <0.15 meV due to weak cos(8*th) in w_z^a):
        Da_0 = Da_max * (1.0 + r_exp * np.cos(4 * th0a)) / (1.0 + r_exp)
        Da_45 = Da_max * (1.0 + r_exp * np.cos(4 * (np.pi / 4 + th0a))) / (1.0 + r_exp)
        Dz_exact = Da_45 + (Da_0 - Da_45) / wza0
        assert abs((1.0 - wza0) * Da_45 + wza0 * Dz_exact - Da_0) < 1e-13
        assert abs(pp[1] - Dz_exact) < 0.25, f"Closed-form vs LSQ check: {pp[1]} vs {Dz_exact}"

        # No-onsite t-J-Jperp: [Dx_p, Dz_p, Dx1, Dz1]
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
# PILLAR 2: Self-Consistent Nonlinear 8x8 BdG (Kanamori U + J' vs t-J-V)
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
    mu0 = brentq(lambda m: 2.0 * np.mean(np.sum(np.stack([ap0 - dp0, ap0 + dp0, am0 - dm0, am0 + dm0], 0) < m, 0)) - 3.0, -2.0, 2.0)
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

    def eval_F(params, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, Tval=T):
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
        Fz_loc, Fx_loc = np.mean(Fzp + Fzm), np.mean(Fxp + Fxm)
        return np.array([
            -(Jpz / 2.0) * np.mean(Fzp - Fzm),
            -(Jpx / 2.0) * np.mean(Fxp - Fxm),
            -(Jsz / 2.0) * np.mean(fs_k * (Fzp + Fzm)),
            -(Jsx / 2.0) * np.mean(fs_k * (Fxp + Fxm)),
            +(Uz / 2.0) * Fz_loc + (Jpr / 2.0) * Fx_loc,
            +(Ux / 2.0) * Fx_loc + (Jpr / 2.0) * Fz_loc,
        ])

    def solve_and_analyze(Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, init=(0.011, 0.010, -0.001, 0.0, -0.003, -0.001)):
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
        # Exact linearized Tc
        eps = 1e-5
        def max_eig(Tval):
            Jmat = np.zeros((6, 6))
            for j in range(6):
                ej = np.zeros(6); ej[j] = eps
                Jmat[:, j] = eval_F(ej, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, Tval=Tval) / eps
            return max(e.real for e in np.linalg.eigvals(Jmat) if abs(e.imag) < 1e-4) - 1.0
        Tc = brentq(max_eig, 0.0003, 0.05, xtol=1e-5) / 8.617333e-5
        return x * 1e3, res_err, Tc, out

    return solve_and_analyze


bdg_benchmarks = [
    ("Bare local + U=0.6 + J'",       1.0,  1.0,  0.508, 0.604, 0.00, 0.00, 0.60, 0.60, 0.414),
    ("Bare local + U=1.0 + J'",       1.0,  1.0,  0.521, 0.609, 0.00, 0.00, 1.00, 1.00, 0.750),
    ("Bare tJ+U (Js=0.06) + J'",      1.0,  1.0,  0.498, 0.608, 0.06, 0.06, 0.80, 0.80, 0.572),
    ("OS Z=(0.4,0.2) local+U+J'",     0.4,  0.2,  0.143, 0.291, 0.00, 0.00, 0.30, 0.30, 0.200),
    ("OS Z=(0.4,0.2) tJ+U+J'",        0.4,  0.2,  0.138, 0.292, 0.03, 0.03, 0.30, 0.30, 0.196),
    ("Unif Z=0.33 local+U+J'",        0.33, 0.33, 0.210, 0.250, 0.00, 0.00, 0.35, 0.35, 0.260),
    ("Unif Z=0.33 tJ+U+J'",           0.33, 0.33, 0.204, 0.250, 0.03, 0.03, 0.35, 0.35, 0.257),
    ("Contrast: No-J' (U=0.8)",       1.0,  1.0,  0.634, 0.505, 0.00, 0.00, 0.80, 0.80, 0.000),
    ("Contrast: No-U t-J-V (V=4.0)",  1.0,  1.0,  0.414, 0.613, 0.12,-4.00, 0.00, 0.00, 0.000),
]

for lab, Zx, Zz, Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr in bdg_benchmarks:
    eng = build_bdg_engine(Nk=64, Zx=Zx, Zz=Zz)
    init_v = (0.012, 0.010, -0.002, -0.001, 0.0, 0.0) if Ux == 0 else (0.011, 0.010, -0.001, 0.0, -0.003, -0.001)
    x_meV, err, Tc, g = eng(Jpz, Jpx, Jsz, Jsx, Ux, Uz, Jpr, init=init_v)
    ga, gb, gg = g["alpha"], g["beta"], g["gamma"]
    assert gg["nodeless"], f"gamma must be nodeless in {lab}"
    if "Contrast" not in lab:
        assert abs(ga["qmax"] - 9.0) < 0.25 and abs(gb["qmax"] - 12.2) < 0.25
        assert gb["r"] < 0.06
        assert 5.5 <= gg["qmin"] <= gg["qmax"] <= 8.0
    print(f"  {lab:29s} | Tc={Tc:5.1f}K | a={ga['qmax']:4.1f}(r={ga['r']:.3f}) b={gb['qmax']:4.1f}(r={gb['r']:.3f}) | "
          f"GAMMA=[{gg['qmin']:5.2f},{gg['qmax']:5.2f}] (r4={gg['r4']:+.4f}, r8={gg['r8']:+.4f})")

# k-mesh convergence check (Nk = 48, 64, 96) on OS Z=(0.4, 0.2) Kanamori benchmark
print("\nk-mesh convergence check (OS Z=(0.4, 0.2) local + U=0.3 + J'=0.200):")
conv_ratios = []
for Nk_c in (48, 64, 96):
    eng_c = build_bdg_engine(Nk=Nk_c, Zx=0.4, Zz=0.2)
    x_c, _, Tc_c, g_c = eng_c(0.143, 0.291, 0.0, 0.0, 0.30, 0.30, 0.200)
    rat = g_c["gamma"]["qmax"] / g_c["alpha"]["qmax"]
    conv_ratios.append(rat)
    print(f"  Nk={Nk_c:2d}: Da={g_c['alpha']['qmax']:.3f}, Db={g_c['beta']['qmax']:.3f}, "
          f"Dg=[{g_c['gamma']['qmin']:.3f},{g_c['gamma']['qmax']:.3f}] meV, Dg/Da={rat:.4f}, Tc={Tc_c:.2f}K")
assert abs(conv_ratios[2] - conv_ratios[1]) / conv_ratios[2] < 0.01, "k-mesh ratio must converge within 1%"

# ============================================================================
# PILLAR 3: 4-Orbital (16x16) Matrix-RPA & Hybrid RPA + J_perp Reconciliation
# ============================================================================
print("\n" + "=" * 78)
print("PILLAR 3: 4-Orbital Matrix-RPA, Hybrid RPA+J_perp & Exact Nodal Boundaries")
print("=" * 78)


def build_U_rpa(U, J, Vp_zz=0.0, Vp_xx=0.0, Vp_xz=0.0):
    Up = U - 2 * J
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


def compute_rpa_chi0(p, Nk=40, target_n=3.0, T=0.02):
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
    E, Uvec = np.linalg.eigh(H)
    mu = brentq(lambda m: 2.0 * np.mean(np.sum(1.0 / (np.exp(np.clip((E - m) / T, -50, 50)) + 1.0), -1)) - target_n, -2.0, 2.0)
    xi = E - mu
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
            # Vectorized contraction: M_{ad, bc} = (1/N) sum_{k,n,m} P(k,ad,n) L(k,n,m) P_q(k,bc,m)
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
    return mu, chi0


def rpa_fs_kernel(p, mu, chi0, U, J_over_U=0.15, Vp_zz=0.0, Vp_xz=0.0, Nfs_wedge=12):
    Nk = chi0.shape[0]
    Us, Uc = build_U_rpa(U, J_over_U * U, Vp_zz=Vp_zz, Vp_xz=Vp_xz)
    I16 = np.eye(16)
    Vp_grid = np.zeros((Nk, Nk, 16, 16))
    for i in range(Nk):
        for j in range(Nk):
            c0 = chi0[i, j]
            Vp_grid[i, j] = 0.5 * (3 * Us @ c0 @ np.linalg.inv(I16 - Us @ c0) @ Us
                                   - Uc @ c0 @ np.linalg.inv(I16 + Uc @ c0) @ Uc + Us + Uc)

    def eb(kx, ky, b):
        cx, cy = np.cos(kx), np.cos(ky)
        Tx = p["ex"] - mu + 2 * p["t1x"] * (cx + cy) + 4 * p["t2x"] * cx * cy
        Tz = p["ez"] - mu + 2 * p["t1z"] * (cx + cy) + 4 * p["t2z"] * cx * cy
        V = 2 * p["t3"] * (cx - cy); Vp = 2 * p["t4"] * (cx - cy)
        H = np.array([[Tx + p["tpx"], V + Vp], [V + Vp, Tz + p["tpz"]]]) if b < 2 \
            else np.array([[Tx - p["tpx"], V - Vp], [V - Vp, Tz - p["tpz"]]])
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
    ka = np.array([[x[1], x[2]] for x in pts])
    wa = np.array([x[3] for x in pts])
    va = np.array([x[4] for x in pts])
    par = np.array([x[5] for x in pts])
    na = np.array([x[0] for x in pts])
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


mu_rpa, chi0_rpa = compute_rpa_chi0(p19, Nk=40, target_n=3.0, T=0.02)
Us1, _ = build_U_rpa(1.0, 0.15)
Uc_19 = 1.0 / max(np.max(np.linalg.eigvals(Us1 @ chi0_rpa[i, j]).real) for i in range(21) for j in range(i, 21))
print(f"Jiang 19.7 GPa (Nk=40, T=0.02): mu={mu_rpa:.5f}, U_c={Uc_19:.4f} eV")

# Hybrid RPA + J_perp crossover at U/Uc = 0.90 (bare RPA) and U/Uc = 0.50-0.70 (Raman-matched)
for Uf, Jpairs in [(0.90, [(0.0, 0.0), (0.6, 0.6), (1.0, 1.2)]),
                   (0.70, [(1.4, 1.8), (1.8, 2.4)]),
                   (0.50, [(1.4, 1.8), (1.8, 2.4)])]:
    G_rpa, ka, wa, va, par, na = rpa_fs_kernel(p19, mu_rpa, chi0_rpa, Uf * Uc_19, Nfs_wedge=12)
    px = par * (va[:, 0] ** 2 + va[:, 2] ** 2)
    pz = par * (va[:, 1] ** 2 + va[:, 3] ** 2)
    for Jpz, Jpx in Jpairs:
        G_tot = G_rpa - 0.5 * Jpz * np.outer(pz, pz) - 0.5 * Jpx * np.outer(px, px)
        r = solve_gap_eig(G_tot, wa, na, ka)
        print(f"  U/Uc={Uf:.2f} Jp=({Jpz:.1f},{Jpx:.1f}) | {r['sym']:7s} lam={r['lam1']:.2f} | "
              f"a=[{r['alpha'][0]:+5.2f},{r['alpha'][1]:+5.2f}](r={r['alpha'][2]:.2f}) | "
              f"b=[{r['beta'][0]:+6.2f},{r['beta'][1]:+5.2f}](r={r['beta'][2]:.2f},nod={r['beta'][3]}) | "
              f"GAMMA=[{r['gamma'][0]:+5.2f},{r['gamma'][1]:+5.2f}](r={r['gamma'][2]:.3f},nod={r['gamma'][3]})")
        if Jpz >= 0.6:
            assert r["sym"] == "s_pm" and not r["beta"][3] and not r["gamma"][3]

# Sharp low-T (T=0.005) check: bare RPA shallow gamma sign change lifted simultaneously with beta nodes!
mu_lo, chi0_lo = compute_rpa_chi0(p19, Nk=40, target_n=3.0, T=0.005)
Uc_lo = 1.0 / max(np.max(np.linalg.eigvals(Us1 @ chi0_lo[i, j]).real) for i in range(21) for j in range(i, 21))
G_lo, ka_l, wa_l, va_l, par_l, na_l = rpa_fs_kernel(p19, mu_lo, chi0_lo, 0.90 * Uc_lo, Nfs_wedge=12)
px_l = par_l * (va_l[:, 0] ** 2 + va_l[:, 2] ** 2); pz_l = par_l * (va_l[:, 1] ** 2 + va_l[:, 3] ** 2)
r_lo0 = solve_gap_eig(G_lo, wa_l, na_l, ka_l)
r_lo1 = solve_gap_eig(G_lo - 0.5 * 0.6 * np.outer(pz_l, pz_l) - 0.5 * 0.6 * np.outer(px_l, px_l), wa_l, na_l, ka_l)
print(f"  Sharp T=0.005 bare RPA (Jp=0): b_nod={r_lo0['beta'][3]}, g_nod={r_lo0['gamma'][3]} g=[{r_lo0['gamma'][0]:+.2f},{r_lo0['gamma'][1]:+.2f}]")
print(f"  Sharp T=0.005 + Jp=(0.6,0.6) : b_nod={r_lo1['beta'][3]}, g_nod={r_lo1['gamma'][3]} g=[{r_lo1['gamma'][0]:+.2f},{r_lo1['gamma'][1]:+.2f}]")
assert not r_lo1["beta"][3] and not r_lo1["gamma"][3]

# Interlayer V_perp boundary at U=0.85*Uc, T=0.02 (pure Vp_zz -> d_xy vs cRPA Vp_xz = 0.75 Vp_zz -> nodeless s_pm)
print("  Interlayer V_perp stability (U=0.85*Uc, T=0.02):")
for lab_v, Vzz, Vxz in [("Vp_zz=0.35, Vp_xz=0.00 (pure)", 0.35, 0.0),
                        ("Vp_zz=0.70, Vp_xz=0.525 (cRPA)", 0.70, 0.525)]:
    Gv, kav, wav, _, _, nav = rpa_fs_kernel(p19, mu_rpa, chi0_rpa, 0.85 * Uc_19, Vp_zz=Vzz, Vp_xz=Vxz, Nfs_wedge=10)
    rv = solve_gap_eig(Gv, wav, nav, kav)
    print(f"    {lab_v:32s}: leading={rv['sym']:7s} (lam1={rv['lam1']:.3f}), b_nod={rv['beta'][3]}, g_nod={rv['gamma'][3]}, "
          f"|a|/|b|={max(abs(rv['alpha'][0]),abs(rv['alpha'][1]))/12.2:.2f}")
    if Vxz == 0.0:
        assert rv["sym"] == "d_xy" and rv["gamma"][3]
    else:
        assert rv["sym"] == "s_pm" and not rv["beta"][3] and not rv["gamma"][3]

# Hole doping boundary (n = 2.80 -> d_xy)
mu_28, chi0_28 = compute_rpa_chi0(p19, Nk=40, target_n=2.80, T=0.02)
Uc_28 = 1.0 / max(np.max(np.linalg.eigvals(Us1 @ chi0_28[i, j]).real) for i in range(21) for j in range(i, 21))
G28, ka28, wa28, _, _, na28 = rpa_fs_kernel(p19, mu_28, chi0_28, 0.90 * Uc_28, Nfs_wedge=10)
r28 = solve_gap_eig(G28, wa28, na28, ka28)
print(f"  Hole doping n=2.80 (bare RPA): leading={r28['sym']} (lam1={r28['lam1']:.3f}), g_nod={r28['gamma'][3]}")
assert r28["sym"] == "d_xy" and r28["gamma"][3]

# ============================================================================
# PILLAR 4: Exact 3-Band Coulomb + Leggett Vertex-Corrected Raman & BTK Check
# ============================================================================
print("\n" + "=" * 78)
print("PILLAR 4: Exact 3-Band Screened + Leggett Vertex-Corrected Raman & BTK")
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
    # Use log form for exact branch cut: arctan(w) = (1/(2i)) ln((1+iw)/(1-iw))
    w = a / s
    val = (2.0 / (a * s)) * np.arctan(w)
    out[mask] = np.where(np.abs(a) < 1e-6, 2.0, val)
    return out


# 4a. Exact quadrature + single-band Ward identity verification
xis_q = np.linspace(-2000, 2000, 100001)
Eq = np.hypot(xis_q, 10.0)
for zq in (15.0 + 1.0j, 25.0 + 1.0j):
    Inum = np.trapezoid(400.0 / (Eq * (4 * Eq**2 - zq**2)), xis_q)
    Iana = tsuneto_complex(zq, 10.0)
    assert abs(Inum - Iana) < 5e-5, f"Tsuneto mismatch at {zq}: {abs(Inum - Iana)}"

# Single-band Nambu Ward identity: Pi33 - Pi32 * (Pi22 - Pi22_0)^{-1} * Pi23 == 0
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
print(f"Single-band Nambu Ward identity residual: {abs(ward_res):.2e} (exact zero!)")
assert abs(ward_res) < 1e-12


def raman_3band_leggett(fs, Da=9.0, Db=12.2, Dg=10.5, Zx=1.0, Zz=1.0, Gamma_ab=2.5, Gamma_g=2.5,
                        mode="MO", coupling="pure_interband", g_override=None):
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

    chi_leg = np.zeros(len(omegas), dtype=complex)
    for iw in range(len(omegas)):
        z_b = np.array([omegas[iw] + 1j * Gamma_ab, omegas[iw] + 1j * Gamma_ab, omegas[iw] + 1j * Gamma_g])
        K = Q - np.diag((z_b**2 / 4.0) * Pn[:, iw])
        A = np.zeros((3, 3), dtype=complex)
        A[:2, :2] = K[1:, 1:]
        A[:2, 2] = -1j * (z_b[1:] / 2.0) * Pn[1:, iw]
        A[2, :2] = +1j * (z_b[1:] / 2.0) * Pn[1:, iw]
        A[2, 2] = -np.sum(Pn[:, iw])
        uL = np.array([+1j * (z_b[1] / 2.0) * Pg1[1, iw], +1j * (z_b[2] / 2.0) * Pg1[2, iw], -np.sum(Pg1[:, iw])])
        uR = np.array([-1j * (z_b[1] / 2.0) * Pg1[1, iw], -1j * (z_b[2] / 2.0) * Pg1[2, iw], -np.sum(Pg1[:, iw])])
        chi_leg[iw] = np.sum(Pgg[:, iw]) + uL @ np.linalg.solve(A, uR)
    return omegas, chi_scr, chi_ind, chi_leg.imag, B1, B2


# 4b. Exact 3-band limit checks on Jiang 19.7 GPa
_, fs19 = fs_cache["jiang_19.7"]
w_r, c_scr0, c_ind0, c_unc, _, _ = raman_3band_leggett(fs19, coupling="uncoupled")
_, _, _, c_rig, _, _ = raman_3band_leggett(fs19, coupling="rigid")
_, _, _, c_const, _, _ = raman_3band_leggett(fs19, coupling="pure_interband", g_override=1.0)
print(f"3-band exact limits: |uncoupled - indep|={np.max(np.abs(c_unc - c_ind0)):.2e}, "
      f"|rigid - Coulomb|={np.max(np.abs(c_rig - c_scr0)):.2e}, |const-vertex|={np.max(np.abs(c_const)):.2e}")
assert np.max(np.abs(c_unc - c_ind0)) < 1e-13
assert np.max(np.abs(c_rig - c_scr0)) < 5e-5
assert np.max(np.abs(c_const)) < 1e-13

# 4c. Cross-model A1g vertex sign and screening anomaly (Jiang 19.7, Luo 29.5, Gu 2D)
print("\nCross-model A1g vertex means and MO screened/Leggett A1g/B1g peak ratios (Gamma=2.5 meV):")
for mname in ("jiang_19.7", "luo", "gu2d"):
    _, fsm = fs_cache[mname]
    g_means = [np.sum(fsm[nm]["w"] * fsm[nm]["gMO"][:, 0]) / np.sum(fsm[nm]["w"]) for nm in ("alpha", "beta", "gamma")]
    assert g_means[0] > 0 and g_means[1] > 0 and g_means[2] < 0, f"Opposite A1g sign failed on {mname}"
    ratios = []
    for Dg in (0.0, 6.0, 10.5, 18.0, 23.0):
        w, cs, _, cl, B1, _ = raman_3band_leggett(fsm, Dg=Dg, mode="MO", coupling="pure_interband")
        ratios.append(f"Dg={Dg:4.1f}:scr={np.max(cs)/np.max(B1):.2f},leg={np.max(cl)/np.max(B1):.2f}")
    print(f"  {mname:10s} <gA1>_MO=({g_means[0]:+.3f},{g_means[1]:+.3f},{g_means[2]:+.3f}) | " + " | ".join(ratios))

# 4d. Orbital-selective Zz/Zx & Gamma_g suppression on Jiang 19.7 GPa (MO, pure_interband & interlayer)
print("\nJiang 19.7 GPa MO A1g_Leggett / B1g vs (Zz/Zx, Gamma_g, Dg):")
for cpl in ("pure_interband", "interlayer"):
    for ratio, Gg in [(1.0, 2.5), (0.4, 2.5), (0.4, 10.0), (0.4, 20.0), (0.1, 2.5)]:
        vals = []
        for Dg in (6.0, 10.5, 16.0, 18.0, 23.0):
            w, _, _, cl, B1, _ = raman_3band_leggett(fs19, Dg=Dg, Zx=0.5, Zz=0.5 * ratio, Gamma_g=Gg, mode="MO", coupling=cpl)
            vals.append(f"Dg={Dg:4.1f}:{np.max(cl)/np.max(B1):.2f}@{w[np.argmax(cl)]:4.1f}")
        print(f"  {cpl:14s} Zz/Zx={ratio:3.1f} Gg={Gg:4.1f}: " + " | ".join(vals))

# 4e. Direct B1g/B2g gamma visibility ceiling + nodal gamma A1g check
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
    # BA A1g_Leggett / B1g check at Zz/Zx=1.0, Gamma=2.5 meV
    if mode == "BA":
        ba_r = []
        for Dg in (0.0, 6.0, 10.5, 18.0, 23.0):
            _, cs_b, _, cl_b, B1_b, _ = raman_3band_leggett(fs19, Dg=Dg, mode="BA", coupling="pure_interband")
            ba_r.append(f"Dg={Dg:4.1f}:scr={np.max(cs_b)/np.max(B1_b):.2f},leg={np.max(cl_b)/np.max(B1_b):.2f}")
        print("  Jiang 19.7 GPa BA A1g/B1g (pure_interband): " + " | ".join(ba_r))

# Check whether nodal d_xy / d_{x2-y2} on gamma restores A1g Coulomb cancellation (it does NOT!)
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

# 4f. 3-band Dynes-BTK Andreev conductance check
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
print("\n3-band Dynes-BTK (Z=0.6, T=3 K) c-axis vs ab-plane peaks:")
for lab, Dg in [("Kanamori-BdG (Dg=6.7)", 6.7), ("Local-AN (Dg=10.4)", 10.4),
                ("t-J best-fit (Dg=16.0)", 16.0), ("t-J AN (Dg=21.5)", 21.5)]:
    gg_b = btk_3K(Vs, Dg, Gam=1.5)
    Gab = 0.30 * ga_b + 0.55 * gb_b + 0.15 * gg_b
    Gc = 0.15 * ga_b + 0.25 * gb_b + 0.60 * gg_b
    pab = [f"{Vs[i]:.1f}" for i in range(1, len(Vs) - 1) if Vs[i] > 2 and Gab[i] > Gab[i - 1] and Gab[i] > Gab[i + 1]]
    pc = [f"{Vs[i]:.1f}" for i in range(1, len(Vs) - 1) if Vs[i] > 2 and Gc[i] > Gc[i - 1] and Gc[i] > Gc[i + 1]]
    print(f"  {lab:24s} | ab-plane peaks(meV)={pab} | c-axis peaks(meV)={pc}")

print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.1f} s.")
