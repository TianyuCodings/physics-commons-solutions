#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005467 (PC-5467, Revision 1):
Superconducting gap pairing symmetry in Ruddlesden-Popper bilayer La3Ni2O7
(pressurized bulk and strained ambient-pressure thin films) and pressurized
bulk trilayer La4Ni3O10.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
All tight-binding Hamiltonians, pairing coefficients, and experimental
parameters are taken verbatim from published/arXiv primary sources listed in
SOLUTION.md.
"""

import time
import numpy as np
from scipy.optimize import brentq, differential_evolution, minimize


t0 = time.perf_counter()

MEV_TO_CM = 8.065544
GAMMA_16_EV = 16.0 / (MEV_TO_CM * 1e3)  # 16 cm^-1 = 1.9837 meV (arXiv:2612.27090 Fig. 2)
GAMMA_4_EV = 4.0 / (MEV_TO_CM * 1e3)    #  4 cm^-1 = 0.4959 meV (arXiv:2612.27090 Ext. Data Fig. 9)


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# PART 1: PRESSURIZED BULK BILAYER (I4/mmm 19.7 GPa, arXiv:2612.27090 Table 2)
# =============================================================================
banner("PART 1: BULK BILAYER I4/mmm MULTIORBITAL RAMAN, COMBINED B1g & GLOBAL BOUNDS")

# Exact parameters from arXiv:2612.27090 Extended Data Table 2 (Jiang et al. PRL 134, 076001)
BL = dict(
    t1x=-0.483, t1z=-0.121,
    t2x=0.071,  t2z=-0.018,
    t3xz=0.242, t4xz=-0.037,
    tpx=0.009,  tpz=-0.637,
    ex=0.747,   ez=0.411,
    mu=-0.0003,
)


def build_bilayer_system(Nk):
    """Build exact M_z-block-diagonalized bilayer eigenstates, vertices, and symmetry bases."""
    k1 = (np.arange(Nk) + 0.5) * np.pi / Nk
    KX, KY = np.meshgrid(k1, k1, indexing="ij")
    cx, cy, sx, sy = np.cos(KX), np.cos(KY), np.sin(KX), np.sin(KY)
    cxy = cx * cy

    Tx = 2 * BL["t1x"] * (cx + cy) + 4 * BL["t2x"] * cxy + BL["ex"] - BL["mu"]
    Tz = 2 * BL["t1z"] * (cx + cy) + 4 * BL["t2z"] * cxy + BL["ez"] - BL["mu"]
    V = 2 * BL["t3xz"] * (cx - cy)
    Vp = 2 * BL["t4xz"] * (cx - cy)

    # Sector ordering: 0=gamma (Pz=+1, lower), 1=alpha (Pz=+1, upper),
    #                  2=beta  (Pz=-1, lower), 3=unocc (Pz=-1, upper).
    E_sec = np.zeros((Nk, Nk, 4), dtype=float)
    U_sec = np.zeros((Nk, Nk, 4, 4), dtype=float)
    inv_rt2 = 1.0 / np.sqrt(2.0)
    for si, s in enumerate([+1.0, -1.0]):
        H2 = np.zeros((Nk, Nk, 2, 2), dtype=float)
        H2[..., 0, 0] = Tx + s * BL["tpx"]
        H2[..., 1, 1] = Tz + s * BL["tpz"]
        H2[..., 0, 1] = H2[..., 1, 0] = V + s * Vp
        ev2, ec2 = np.linalg.eigh(H2)
        for j in range(2):
            b = 2 * si + j
            E_sec[..., b] = ev2[..., j]
            U_sec[..., 0, b] = inv_rt2 * ec2[..., 0, j]
            U_sec[..., 1, b] = inv_rt2 * ec2[..., 1, j]
            U_sec[..., 2, b] = s * inv_rt2 * ec2[..., 0, j]
            U_sec[..., 3, b] = s * inv_rt2 * ec2[..., 1, j]

    # Velocities and diamagnetic Raman vertices in orbital basis (x1, z1, x2, z2)
    vx = np.zeros((Nk, Nk, 4, 4), dtype=float)
    vy = np.zeros_like(vx)
    RA = np.zeros_like(vx)
    RB1 = np.zeros_like(vx)
    RB2 = np.zeros_like(vx)

    vx[..., 0, 0] = vx[..., 2, 2] = -2 * BL["t1x"] * sx - 4 * BL["t2x"] * sx * cy
    vx[..., 1, 1] = vx[..., 3, 3] = -2 * BL["t1z"] * sx - 4 * BL["t2z"] * sx * cy
    vx[..., 0, 1] = vx[..., 1, 0] = vx[..., 2, 3] = vx[..., 3, 2] = -2 * BL["t3xz"] * sx
    vx[..., 0, 3] = vx[..., 3, 0] = vx[..., 1, 2] = vx[..., 2, 1] = -2 * BL["t4xz"] * sx

    vy[..., 0, 0] = vy[..., 2, 2] = -2 * BL["t1x"] * sy - 4 * BL["t2x"] * cx * sy
    vy[..., 1, 1] = vy[..., 3, 3] = -2 * BL["t1z"] * sy - 4 * BL["t2z"] * cx * sy
    vy[..., 0, 1] = vy[..., 1, 0] = vy[..., 2, 3] = vy[..., 3, 2] = 2 * BL["t3xz"] * sy
    vy[..., 0, 3] = vy[..., 3, 0] = vy[..., 1, 2] = vy[..., 2, 1] = 2 * BL["t4xz"] * sy

    RA[..., 0, 0] = RA[..., 2, 2] = -2 * BL["t1x"] * (cx + cy) - 8 * BL["t2x"] * cxy
    RA[..., 1, 1] = RA[..., 3, 3] = -2 * BL["t1z"] * (cx + cy) - 8 * BL["t2z"] * cxy
    RA[..., 0, 1] = RA[..., 1, 0] = RA[..., 2, 3] = RA[..., 3, 2] = -2 * BL["t3xz"] * (cx - cy)
    RA[..., 0, 3] = RA[..., 3, 0] = RA[..., 1, 2] = RA[..., 2, 1] = -2 * BL["t4xz"] * (cx - cy)

    RB1[..., 0, 0] = RB1[..., 2, 2] = -2 * BL["t1x"] * (cx - cy)
    RB1[..., 1, 1] = RB1[..., 3, 3] = -2 * BL["t1z"] * (cx - cy)
    RB1[..., 0, 1] = RB1[..., 1, 0] = RB1[..., 2, 3] = RB1[..., 3, 2] = -2 * BL["t3xz"] * (cx + cy)
    RB1[..., 0, 3] = RB1[..., 3, 0] = RB1[..., 1, 2] = RB1[..., 2, 1] = -2 * BL["t4xz"] * (cx + cy)

    RB2[..., 0, 0] = RB2[..., 2, 2] = 8 * BL["t2x"] * sx * sy
    RB2[..., 1, 1] = RB2[..., 3, 3] = 8 * BL["t2z"] * sx * sy

    R_dia = {
        "A1g": np.einsum("...ai,...ab,...bi->...i", U_sec, RA, U_sec),
        "B1g": np.einsum("...ai,...ab,...bi->...i", U_sec, RB1, U_sec),
        "B2g": np.einsum("...ai,...ab,...bi->...i", U_sec, RB2, U_sec),
    }

    # Exact static effective-mass (IB, w_I = 0) vertices via second-order Hellmann-Feynman
    vx_B = np.einsum("...ai,...ab,...bj->...ij", U_sec, vx, U_sec)
    vy_B = np.einsum("...ai,...ab,...bj->...ij", U_sec, vy, U_sec)
    de = E_sec[..., :, None] - E_sec[..., None, :]
    mask = ~np.eye(4, dtype=bool)
    denom = np.where(mask, 2.0 / np.where(mask, de, 1.0), 0.0)
    R_IB = {
        "A1g": R_dia["A1g"] + np.sum((vx_B**2 + vy_B**2) * denom, axis=-1),
        "B1g": R_dia["B1g"] + np.sum((vx_B**2 - vy_B**2) * denom, axis=-1),
        "B2g": R_dia["B2g"] + 2.0 * np.sum((vx_B * vy_B) * denom, axis=-1),
    }

    # Intraband symmetry-allowed gap basis functions
    f_d = 0.5 * (cx - cy)
    g_s = 0.5 * (cx + cy)
    f_d2 = 0.5 * (np.cos(2.0 * KX) - np.cos(2.0 * KY))
    s_band = np.array([+1.0, +1.0, -1.0, -1.0])
    wx = U_sec[..., 0, :] ** 2 + U_sec[..., 2, :] ** 2
    wz = U_sec[..., 1, :] ** 2 + U_sec[..., 3, :] ** 2
    wxz = 2.0 * (U_sec[..., 0, :] * U_sec[..., 1, :] + U_sec[..., 2, :] * U_sec[..., 3, :])
    basis = {
        # Local A1g (4 params): dx_ia, dz_ia, dx_ie, dz_ie
        "A1g_4": np.stack([wx, wz, s_band * wx, s_band * wz], axis=0),
        # Lowest-harmonic B1g (6 params): dxx_ia*f, dxx_ie*f, dzz_ia*f, dzz_ie*f, dxz_ia, dxz_ie
        "B1g_6": np.stack([
            wx * f_d[..., None], s_band * wx * f_d[..., None],
            wz * f_d[..., None], s_band * wz * f_d[..., None],
            wxz, s_band * wxz,
        ], axis=0),
        # Extended B1g (12 params): + f_d2 on xx, zz and g_s on xz
        "B1g_12": np.stack([
            wx * f_d[..., None], s_band * wx * f_d[..., None],
            wz * f_d[..., None], s_band * wz * f_d[..., None],
            wxz, s_band * wxz,
            wx * f_d2[..., None], s_band * wx * f_d2[..., None],
            wz * f_d2[..., None], s_band * wz * f_d2[..., None],
            wxz * g_s[..., None], s_band * wxz * g_s[..., None],
        ], axis=0),
    }

    return KX, KY, E_sec, U_sec, R_dia, R_IB, basis


class FastBasisRaman:
    """Fast vectorized Tsuneto-Maki Raman evaluator on a linear orbital-pairing basis."""

    def __init__(self, E_arr, R_dict, basis_arr, E_cut=None):
        self.Nk = E_arr.shape[0]
        self.N_tot = float(self.Nk * self.Nk)
        self.nb = E_arr.shape[-1]
        self.nparam = basis_arr.shape[0]
        self.ek, self.gA, self.gA2, self.gB1_2, self.gB2_2, self.phi, self.fs_mask = (
            [], [], [], [], [], [], []
        )
        for b in range(self.nb):
            eb = E_arr[..., b].ravel()
            m = (np.abs(eb) < E_cut) if (E_cut is not None) else np.ones_like(eb, dtype=bool)
            if not np.any(m):
                continue
            self.ek.append(eb[m])
            gA = np.real(R_dict["A1g"][..., b]).ravel()[m]
            self.gA.append(gA)
            self.gA2.append(gA * gA)
            self.gB1_2.append((np.abs(R_dict["B1g"][..., b]) ** 2).ravel()[m])
            self.gB2_2.append((np.abs(R_dict["B2g"][..., b]) ** 2).ravel()[m])
            self.phi.append(basis_arr[:, ..., b].reshape(self.nparam, -1)[:, m])
            self.fs_mask.append(np.abs(eb[m]) < 0.015)

    def eval_spectra(self, p_meV, w_eV, Gamma_eV):
        p_eV = np.asarray(p_meV, dtype=float) * 1e-3
        nw = len(w_eV)
        out_re = np.zeros((5, nw))
        out_im = np.zeros((5, nw))
        a_w = w_eV**2 - Gamma_eV**2
        b_w = 2.0 * w_eV * Gamma_eV
        b_w2 = b_w**2
        gap_stats = []
        for idx in range(len(self.ek)):
            ek = self.ek[idx]
            Dk_signed = p_eV @ self.phi[idx]
            Dk = np.abs(Dk_signed)
            if np.any(self.fs_mask[idx]):
                fs_d = Dk_signed[self.fs_mask[idx]] * 1e3
                gap_stats.append((
                    float(np.min(np.abs(fs_d))),
                    float(np.max(np.abs(fs_d))),
                    float(np.sqrt(np.mean(fs_d**2))),
                ))
            else:
                gap_stats.append((0.0, 0.0, 0.0))
            Ek = np.sqrt(ek**2 + Dk**2)
            fac = (Dk**2 / np.maximum(Ek**2, 1e-18)) / self.N_tot
            W = np.vstack((
                fac * self.gA2[idx], fac * self.gA[idx], fac,
                fac * self.gB1_2[idx], fac * self.gB2_2[idx],
            ))
            npts = len(Ek)
            for i0 in range(0, npts, 8192):
                i1 = min(i0 + 8192, npts)
                Ec = Ek[i0:i1]
                re_den = (4.0 * Ec**2)[:, None] - a_w[None, :]
                inv_d = (4.0 * Ec)[:, None] / (re_den * re_den + b_w2[None, :])
                Wc = W[:, i0:i1]
                out_re += Wc @ (inv_d * re_den)
                out_im += Wc @ (inv_d * b_w[None, :])
        chi_AA = out_re[0] + 1j * out_im[0]
        chi_A1 = out_re[1] + 1j * out_im[1]
        chi_11 = out_re[2] + 1j * out_im[2]
        chi_scr = chi_AA - (chi_A1**2) / np.where(np.abs(chi_11) > 1e-30, chi_11, 1e-30)
        return {
            "A1g_bare": np.imag(chi_AA),
            "A1g_scr": np.imag(chi_scr),
            "B1g": out_im[3],
            "B2g": out_im[4],
            "gaps": gap_stats,
        }


Nk_bl = 320
KX, KY, E_bl, U_bl, R_dia, R_IB, bl_basis = build_bilayer_system(Nk_bl)

# 1.1 Check electron filling, orbital content, DOS, MO & IB vertices, and Hellmann-Feynman identity
n_bl = np.mean(np.sum(E_bl < 0, axis=-1))
assert abs(n_bl - 1.500) < 1e-3, f"Unexpected bilayer filling {n_bl}"
print(f"1.1 Bilayer filling check: n = {n_bl:.4f} e/Ni (target 1.5000)")

dk = np.pi / Nk_bl
d2e_xy_num = 2.0 * (
    E_bl[2:, 2:, :] - E_bl[2:, :-2, :] - E_bl[:-2, 2:, :] + E_bl[:-2, :-2, :]
) / (4.0 * dk**2)
err_HF = np.max(np.abs(d2e_xy_num - R_IB["B2g"][1:-1, 1:-1, :])[np.abs(E_bl[1:-1, 1:-1, :]) < 0.05])
assert err_HF < 5e-4, f"Hellmann-Feynman mismatch {err_HF}"
print(f"    Exact Hellmann-Feynman B2g check on FS: max |2 d2e/dkxdky - (R_dia + R_para)| = {err_HF:.3e} eV")

sig = 0.015
w_fs = np.exp(-0.5 * (E_bl / sig) ** 2) / (np.sqrt(2.0 * np.pi) * sig)
dos_tot = np.sum(np.mean(w_fs[..., :3], axis=(0, 1)))
bl_names = ["gamma (Pz=+)", "alpha (Pz=+)", "beta  (Pz=-)"]
print(f"\n    Sheet properties (total DOS = {dos_tot:.4f} states/eV):")
print(f"    {'Sheet':<14} {'DOS%':>5} {'<w_z>':>6} {'MO<A1g>':>9} {'IB<A1g>':>9} {'IB_A1g[min,max]':>18} {'<B2^2>MO':>9} {'<B2^2>IB':>9} {'IB/MO':>6}")
beta_b2_ratio = None
gamma_rA_mo = None
gamma_rA_ib = None
for b in range(3):
    wb = w_fs[..., b]
    db = np.mean(wb)
    on = np.abs(E_bl[..., b]) < 0.015
    wz = np.mean(wb * (U_bl[..., 1, b] ** 2 + U_bl[..., 3, b] ** 2)) / db
    mA_mo = np.mean(wb * R_dia["A1g"][..., b]) / db
    mA_ib = np.mean(wb * R_IB["A1g"][..., b]) / db
    mn_ib, mx_ib = R_IB["A1g"][..., b][on].min(), R_IB["A1g"][..., b][on].max()
    b2d = np.mean(wb * R_dia["B2g"][..., b] ** 2) / db
    b2i = np.mean(wb * R_IB["B2g"][..., b] ** 2) / db
    if b == 0:
        gamma_rA_mo, gamma_rA_ib = mA_mo, mA_ib
    if b == 2:
        beta_b2_ratio = b2i / b2d
        assert mn_ib < -0.50 and mx_ib > 0.85, "IB R_A1g must change sign along beta"
    print(f"    {bl_names[b]:<14} {100*db/dos_tot:5.1f} {wz:6.3f} {mA_mo:+9.4f} {mA_ib:+9.4f} [{mn_ib:+6.3f},{mx_ib:+6.3f}] {b2d:9.4f} {b2i:9.4f} {b2i/b2d:5.2f}x")

assert gamma_rA_mo < -0.15 and gamma_rA_ib < -0.45
assert beta_b2_ratio > 5.0, "Expected >5x paramagnetic B2g enhancement on beta"


def make_bilayer_gap(KX_g, KY_g, U_g, state_name):
    """Return intraband gap Delta_n(k) (complex, eV) for candidate bilayer gap states."""
    cx, cy, sx, sy = np.cos(KX_g), np.cos(KY_g), np.sin(KX_g), np.sin(KY_g)
    sh = KX_g.shape
    if state_name == "s_2611":
        Db = np.zeros(sh + (4,), dtype=complex)
        Db[..., 0], Db[..., 1], Db[..., 2], Db[..., 3] = 5.3e-3, 9.0e-3, -12.2e-3, -12.2e-3
        return Db
    D_orb = np.zeros(sh + (4, 4), dtype=complex)
    if state_name == "spm_1":
        dx, dz, dxp, dzp = -1.8e-3, -6.5e-3, 4.4e-3, 11.8e-3
        D_orb[..., 0, 0] = D_orb[..., 2, 2] = dx
        D_orb[..., 1, 1] = D_orb[..., 3, 3] = dz
        D_orb[..., 0, 2] = D_orb[..., 2, 0] = dxp
        D_orb[..., 1, 3] = D_orb[..., 3, 1] = dzp
    elif state_name == "spm_2":
        dx, dz, dxp, dzp = -4.3e-3, -2.3e-3, 6.9e-3, 7.7e-3
        D_orb[..., 0, 0] = D_orb[..., 2, 2] = dx
        D_orb[..., 1, 1] = D_orb[..., 3, 3] = dz
        D_orb[..., 0, 2] = D_orb[..., 2, 0] = dxp
        D_orb[..., 1, 3] = D_orb[..., 3, 1] = dzp
    elif state_name == "spm_4_node":
        dx, dz, dxp, dzp = 1.4e-3, -11.3e-3, 1.4e-3, 16.6e-3
        D_orb[..., 0, 0] = D_orb[..., 2, 2] = dx
        D_orb[..., 1, 1] = D_orb[..., 3, 3] = dz
        D_orb[..., 0, 2] = D_orb[..., 2, 0] = dxp
        D_orb[..., 1, 3] = D_orb[..., 3, 1] = dzp
    elif state_name == "spp":
        dx, dz, dxp, dzp = 8.7e-3, 4.3e-3, -4.3e-3, -2.2e-3
        D_orb[..., 0, 0] = D_orb[..., 2, 2] = dx
        D_orb[..., 1, 1] = D_orb[..., 3, 3] = dz
        D_orb[..., 0, 2] = D_orb[..., 2, 0] = dxp
        D_orb[..., 1, 3] = D_orb[..., 3, 1] = dzp
    elif state_name == "d_x2y2":
        D_orb[..., 0, 0] = D_orb[..., 2, 2] = 21.1e-3 * 0.5 * (cx - cy)
    elif state_name == "d_xz":
        D_orb[..., 0, 1] = D_orb[..., 1, 0] = D_orb[..., 2, 3] = D_orb[..., 3, 2] = 11.3e-3
    elif state_name == "d_xy":
        D_orb[..., 0, 0] = D_orb[..., 2, 2] = D_orb[..., 1, 1] = D_orb[..., 3, 3] = 13.5e-3 * sx * sy
    elif state_name == "spm_plus_id":
        dx, dz, dxp, dzp = -1.8e-3, -6.5e-3, 4.4e-3, 11.8e-3
        D_orb[..., 0, 0] = D_orb[..., 2, 2] = 0.8 * dx + 1j * 0.6 * 21.1e-3 * 0.5 * (cx - cy)
        D_orb[..., 1, 1] = D_orb[..., 3, 3] = 0.8 * dz
        D_orb[..., 0, 2] = D_orb[..., 2, 0] = 0.8 * dxp
        D_orb[..., 1, 3] = D_orb[..., 3, 1] = 0.8 * dzp
    else:
        raise ValueError(f"Unknown state {state_name}")
    return np.einsum("...ai,...ab,...bi->...i", U_g, D_orb, U_g)


def compute_raman_fullbz(E_arr, D_band, R_dict, w_eV, Gamma_eV):
    """Exact full-BZ (all bands, zero energy cutoff) Tsuneto-Maki Raman with Coulomb screening."""
    Nk_t = E_arr.shape[0]
    nb = E_arr.shape[-1]
    N_tot = float(Nk_t * Nk_t)
    nw = len(w_eV)
    out_re = np.zeros((5, nw), dtype=float)
    out_im = np.zeros((5, nw), dtype=float)
    a_w = w_eV**2 - Gamma_eV**2
    b_w = 2.0 * w_eV * Gamma_eV
    b_w2 = b_w**2

    for b in range(nb):
        ek = E_arr[..., b].ravel()
        Dk = np.abs(D_band[..., b]).ravel()
        nz = Dk > 0.0
        if not np.any(nz):
            continue
        ek, Dk = ek[nz], Dk[nz]
        Ek = np.sqrt(ek**2 + Dk**2)
        fac = (Dk**2 / np.maximum(Ek**2, 1e-18)) / N_tot
        gA = np.real(R_dict["A1g"][..., b]).ravel()[nz]
        gB1 = (np.abs(R_dict["B1g"][..., b]) ** 2).ravel()[nz]
        gB2 = (np.abs(R_dict["B2g"][..., b]) ** 2).ravel()[nz]
        W = np.vstack((fac * gA * gA, fac * gA, fac, fac * gB1, fac * gB2))
        for i0 in range(0, len(Ek), 8192):
            i1 = min(i0 + 8192, len(Ek))
            Ec = Ek[i0:i1]
            re_den = (4.0 * Ec**2)[:, None] - a_w[None, :]
            inv_d = (4.0 * Ec)[:, None] / (re_den * re_den + b_w2[None, :])
            Wc = W[:, i0:i1]
            out_re += Wc @ (inv_d * re_den)
            out_im += Wc @ (inv_d * b_w[None, :])

    chi_AA = out_re[0] + 1j * out_im[0]
    chi_A1 = out_re[1] + 1j * out_im[1]
    chi_11 = out_re[2] + 1j * out_im[2]
    chi_scr = chi_AA - (chi_A1**2) / np.where(np.abs(chi_11) > 1e-30, chi_11, 1e-30)
    return {
        "A1g_bare": np.imag(chi_AA),
        "A1g_scr": np.imag(chi_scr),
        "B1g": out_im[3],
        "B2g": out_im[4],
    }


# 1.2 Exact constant-vertex Coulomb-screening null test
Db_spm1 = make_bilayer_gap(KX, KY, U_bl, "spm_1")
R_const = {"A1g": np.ones_like(E_bl), "B1g": R_dia["B1g"], "B2g": R_dia["B2g"]}
sp_const = compute_raman_fullbz(E_bl, Db_spm1, R_const, np.array([10e-3, 22.5e-3, 30e-3]), GAMMA_16_EV)
err_null = np.max(np.abs(sp_const["A1g_scr"]))
assert err_null < 1e-14, f"Constant-vertex screening null test failed: {err_null}"
print(f"\n1.2 Constant-vertex Coulomb-screening null check: max |Im chi_scr(R_A1g=1)| = {err_null:.3e}")

# 1.3 Full-BZ 9-state comparison at Gamma = 16 cm^-1 (arXiv:2612.27090 Fig. 2 broadening)
w_bl_meV = np.linspace(1.0, 34.0, 133)  # 0.25 meV step
w_bl_eV = w_bl_meV * 1e-3
iw6 = int(np.argmin(np.abs(w_bl_meV - 6.0)))
iw8 = int(np.argmin(np.abs(w_bl_meV - 8.0)))

print(f"\n1.3 Full-BZ Raman across 9 reference states (Nk={Nk_bl}, Gamma=16 cm^-1 = 1.984 meV):")
summary_bl = {}
for vname, R_d in [("MO_diamagnetic (2612.27090)", R_dia), ("IB_effmass (w_I=0)", R_IB)]:
    print(f"\n    Vertices: {vname}")
    print(f"    {'State':<12} {'B1g_pk':>7} {'Abare/B1':>9} {'Ascr/B1':>8} {'Ascr_pk':>8} {'B2g/B1g':>8} {'B2g_pk':>7} {'LowE(6)/pk':>11}")
    for st in ["spm_1", "spm_2", "spm_4_node", "s_2611", "spp", "d_x2y2", "d_xz", "d_xy", "spm_plus_id"]:
        Db = make_bilayer_gap(KX, KY, U_bl, st)
        sp = compute_raman_fullbz(E_bl, Db, R_d, w_bl_eV, GAMMA_16_EV)
        ib1, ib2 = int(np.argmax(sp["B1g"])), int(np.argmax(sp["B2g"]))
        iab, ias = int(np.argmax(sp["A1g_bare"])), int(np.argmax(sp["A1g_scr"]))
        b1m = sp["B1g"][ib1]
        abm, asm, b2m = sp["A1g_bare"][iab], sp["A1g_scr"][ias], sp["B2g"][ib2]
        low_r = sp["B1g"][iw6] / b1m
        summary_bl[(vname[:2], st)] = (w_bl_meV[ib1], abm / b1m, asm / b1m, w_bl_meV[ias], b2m / b1m, w_bl_meV[ib2], low_r)
        print(
            f"    {st:<12} {w_bl_meV[ib1]:7.2f} {abm/b1m:9.3f} {asm/b1m:8.3f} {w_bl_meV[ias]:8.2f} "
            f"{b2m/b1m:8.3f} {w_bl_meV[ib2]:7.2f} {low_r:11.4f}"
        )

assert summary_bl[("MO", "d_x2y2")][2] < 0.08
assert summary_bl[("MO", "spm_1")][2] > 0.55
assert summary_bl[("MO", "d_xz")][3] < 12.0
assert summary_bl[("MO", "d_xy")][2] > 1.0
assert summary_bl[("IB", "spm_1")][4] > 0.30 and summary_bl[("MO", "spm_1")][4] < 0.08

# 1.4 Single-component / in-layer d_{x^2-y^2} orbital-ratio sweep (Delta_z/Delta_x in [0, 1])
print("\n1.4 In-layer-only B1g (d_{x^2-y^2}) orbital-ratio sweep (rescaled to max|Delta_beta|=11.5 meV, MO):")
print(f"    {'dz/dx':>6} {'max|Dg|':>8} {'B1g_pk':>7} {'Ascr_pk':>8} {'Ascr_pk/B1pk':>13} {'Ascr@B1pk/B1pk':>15}")
ff_d = 0.5 * (np.cos(KX) - np.cos(KY))
for r_zx in [0.0, 0.063, 0.20, 0.50, 1.00]:
    D0 = np.zeros((Nk_bl, Nk_bl, 4, 4), dtype=complex)
    D0[..., 0, 0] = D0[..., 2, 2] = ff_d
    D0[..., 1, 1] = D0[..., 3, 3] = r_zx * ff_d
    Db0 = np.einsum("...ai,...ab,...bi->...i", U_bl, D0, U_bl)
    max_b = np.max(np.abs(Db0[..., 2][np.abs(E_bl[..., 2]) < 0.02]))
    Db = Db0 * (11.5e-3 / max_b)
    max_g = np.max(np.abs(Db[..., 0][np.abs(E_bl[..., 0]) < 0.02])) * 1e3
    sp = compute_raman_fullbz(E_bl, Db, R_dia, w_bl_eV, GAMMA_16_EV)
    ib1, ias = int(np.argmax(sp["B1g"])), int(np.argmax(sp["A1g_scr"]))
    at_b1 = sp["A1g_scr"][ib1] / sp["B1g"][ib1]
    assert at_b1 < 0.40
    print(f"    {r_zx:6.3f} {max_g:8.2f} {w_bl_meV[ib1]:7.2f} {w_bl_meV[ias]:8.2f} {sp['A1g_scr'][ias]/sp['B1g'][ib1]:13.3f} {at_b1:15.3f}")

# 1.5 Single-parameter |Delta_gamma| TREND (alpha, beta fixed at Delta'(1)) in BOTH MO and IB
print("\n1.5 Single-parameter |Delta_gamma| TREND (alpha, beta fixed at Delta'(1), window 12-30 meV):")
w_win_meV = np.linspace(12.0, 30.0, 73)
w_win_eV = w_win_meV * 1e-3
iw225 = int(np.argmin(np.abs(w_win_meV - 22.5)))
print(f"    {'|D_gam|':>7} | {'MO_Apk':>6} {'MO_A/B1':>8} {'MO@22.5':>8} | {'IB_Apk':>6} {'IB_A/B1':>8} {'IB@22.5':>8}")
for Dg in [0.0, 2.0, 5.3, 7.0, 9.0, 10.5]:
    Db = Db_spm1.copy()
    Db[..., 0] = Dg * 1e-3
    sp_mo = compute_raman_fullbz(E_bl, Db, R_dia, w_win_eV, GAMMA_16_EV)
    sp_ib = compute_raman_fullbz(E_bl, Db, R_IB, w_win_eV, GAMMA_16_EV)
    iam, ibm = int(np.argmax(sp_mo["A1g_scr"])), int(np.argmax(sp_mo["B1g"]))
    iai, ibi = int(np.argmax(sp_ib["A1g_scr"])), int(np.argmax(sp_ib["B1g"]))
    print(
        f"    {Dg:7.1f} | {w_win_meV[iam]:6.2f} {sp_mo['A1g_scr'][iam]/sp_mo['B1g'][ibm]:8.4f} {sp_mo['A1g_scr'][iw225]/sp_mo['B1g'][iw225]:8.4f} | "
        f"{w_win_meV[iai]:6.2f} {sp_ib['A1g_scr'][iai]/sp_ib['B1g'][ibi]:8.4f} {sp_ib['A1g_scr'][iw225]/sp_ib['B1g'][iw225]:8.4f}"
    )

# 1.6 & 1.7 Reviewer's combined-B1g counterexample in MO, IB, and full 8x8 BdG Kubo
print("\n1.6 Reviewer's combined-B1g counterexample (MO Nk=320, IB Nk=320, and 8x8 BdG Nk=100):")
p_rev = np.array([-21.2, 28.9, 12.2, -36.2, 3.6, 4.7])
ev_mo_b6 = FastBasisRaman(E_bl, R_dia, bl_basis["B1g_6"], E_cut=None)
ev_ib_b6 = FastBasisRaman(E_bl, R_IB, bl_basis["B1g_6"], E_cut=None)
sp_rev_mo = ev_mo_b6.eval_spectra(p_rev, w_bl_eV, GAMMA_16_EV)
sp_rev_ib = ev_ib_b6.eval_spectra(p_rev, w_bl_eV, GAMMA_16_EV)
sp_rev_mo4 = ev_mo_b6.eval_spectra(p_rev, w_bl_eV, GAMMA_4_EV)
sp_rev_ib4 = ev_ib_b6.eval_spectra(p_rev, w_bl_eV, GAMMA_4_EV)

for lbl, sp, sp4 in [("MO_dia (Nk=320)", sp_rev_mo, sp_rev_mo4), ("IB_w0  (Nk=320)", sp_rev_ib, sp_rev_ib4)]:
    ib1, ias, ib2 = int(np.argmax(sp["B1g"])), int(np.argmax(sp["A1g_scr"])), int(np.argmax(sp["B2g"]))
    b1m, asm, b2m = sp["B1g"][ib1], sp["A1g_scr"][ias], sp["B2g"][ib2]
    print(
        f"    {lbl}: B1g_pk={w_bl_meV[ib1]:.2f}, Ascr_pk={w_bl_meV[ias]:.2f}, Ascr/B1={asm/b1m:.4f}, "
        f"B2g/B1g={b2m/b1m:.4f} (@{w_bl_meV[ib2]:.2f}) | Ascr(8)/pk={sp['A1g_scr'][iw8]/asm:.4f} (Gam=4: {sp4['A1g_scr'][iw8]/sp4['A1g_scr'].max():.4f})"
    )
g_rev = sp_rev_mo["gaps"]
print(f"    Sheet max/rms |Delta| (meV): gamma=({g_rev[0][1]:.2f}, rms {g_rev[0][2]:.2f}), alpha=({g_rev[1][1]:.2f}, rms {g_rev[1][2]:.2f}), beta=({g_rev[2][1]:.2f}, rms {g_rev[2][2]:.2f})")

# Exact assertions reproducing reviewer point #1 & #2
assert abs(sp_rev_mo["A1g_scr"].max() / sp_rev_mo["B1g"].max() - 0.7727) < 0.005
assert abs(w_bl_meV[int(np.argmax(sp_rev_mo["A1g_scr"]))] - 23.50) < 0.01
assert abs(w_bl_meV[int(np.argmax(sp_rev_mo["B1g"]))] - 23.75) < 0.01
assert abs(sp_rev_mo["B2g"].max() / sp_rev_mo["B1g"].max() - 0.0862) < 0.005
assert abs(sp_rev_ib["A1g_scr"].max() / sp_rev_ib["B1g"].max() - 0.5900) < 0.005
assert abs(w_bl_meV[int(np.argmax(sp_rev_ib["A1g_scr"]))] - 21.25) < 0.01

# Full 8x8 BdG Kubo cross-check for spm_1, d_x2y2, and reviewer combined-B1g
Nk_bdg = 100
kb = (np.arange(Nk_bdg) + 0.5) * np.pi / Nk_bdg
KXb, KYb = np.meshgrid(kb, kb, indexing="ij")
cxb, cyb = np.cos(KXb), np.cos(KYb)
cxyb = cxb * cyb
Txb = 2 * BL["t1x"] * (cxb + cyb) + 4 * BL["t2x"] * cxyb + BL["ex"] - BL["mu"]
Tzb = 2 * BL["t1z"] * (cxb + cyb) + 4 * BL["t2z"] * cxyb + BL["ez"] - BL["mu"]
Vb = 2 * BL["t3xz"] * (cxb - cyb)
Vpb = 2 * BL["t4xz"] * (cxb - cyb)

Hb = np.zeros((Nk_bdg, Nk_bdg, 4, 4))
Hb[..., 0, 0] = Hb[..., 2, 2] = Txb
Hb[..., 1, 1] = Hb[..., 3, 3] = Tzb
Hb[..., 0, 1] = Hb[..., 1, 0] = Hb[..., 2, 3] = Hb[..., 3, 2] = Vb
Hb[..., 0, 2] = Hb[..., 2, 0] = BL["tpx"]
Hb[..., 1, 3] = Hb[..., 3, 1] = BL["tpz"]
Hb[..., 0, 3] = Hb[..., 3, 0] = Hb[..., 1, 2] = Hb[..., 2, 1] = Vpb

RAb = np.zeros_like(Hb)
RB1b = np.zeros_like(Hb)
RAb[..., 0, 0] = RAb[..., 2, 2] = -2 * BL["t1x"] * (cxb + cyb) - 8 * BL["t2x"] * cxyb
RAb[..., 1, 1] = RAb[..., 3, 3] = -2 * BL["t1z"] * (cxb + cyb) - 8 * BL["t2z"] * cxyb
RAb[..., 0, 1] = RAb[..., 1, 0] = RAb[..., 2, 3] = RAb[..., 3, 2] = -2 * BL["t3xz"] * (cxb - cyb)
RAb[..., 0, 3] = RAb[..., 3, 0] = RAb[..., 1, 2] = RAb[..., 2, 1] = -2 * BL["t4xz"] * (cxb - cyb)
RB1b[..., 0, 0] = RB1b[..., 2, 2] = -2 * BL["t1x"] * (cxb - cyb)
RB1b[..., 1, 1] = RB1b[..., 3, 3] = -2 * BL["t1z"] * (cxb - cyb)
RB1b[..., 0, 1] = RB1b[..., 1, 0] = RB1b[..., 2, 3] = RB1b[..., 3, 2] = -2 * BL["t3xz"] * (cxb + cyb)
RB1b[..., 0, 3] = RB1b[..., 3, 0] = RB1b[..., 1, 2] = RB1b[..., 2, 1] = -2 * BL["t4xz"] * (cxb + cyb)
I4b = np.broadcast_to(np.eye(4), (Nk_bdg, Nk_bdg, 4, 4))


def exact_bdg_raman(D_orb_b, w_eval, Gam=GAMMA_16_EV):
    Hbdg = np.zeros((Nk_bdg, Nk_bdg, 8, 8))
    Hbdg[..., :4, :4] = Hb
    Hbdg[..., 4:, 4:] = -Hb
    Hbdg[..., :4, 4:] = D_orb_b
    Hbdg[..., 4:, :4] = D_orb_b
    Ebdg, Ubdg = np.linalg.eigh(Hbdg)

    def nambu_proj(R):
        M = np.zeros((Nk_bdg, Nk_bdg, 8, 8))
        M[..., :4, :4] = R
        M[..., 4:, 4:] = -R
        return np.einsum("...ai,...ab,...bj->...ij", Ubdg, M, Ubdg)

    GA, GB1, G1 = nambu_proj(RAb), nambu_proj(RB1b), nambu_proj(I4b)
    dE_pn = Ebdg[..., None, 4:] - Ebdg[..., :4, None]
    wAA = np.abs(GA[..., :4, 4:]) ** 2
    wA1 = GA[..., :4, 4:] * np.conj(G1[..., :4, 4:])
    w11 = np.abs(G1[..., :4, 4:]) ** 2
    wB1 = np.abs(GB1[..., :4, 4:]) ** 2
    N_tot = float(Nk_bdg * Nk_bdg)
    cAA = np.zeros(len(w_eval), dtype=complex)
    cA1 = np.zeros_like(cAA)
    c11 = np.zeros_like(cAA)
    cB1 = np.zeros_like(cAA)
    for iw, w in enumerate(w_eval):
        z = w + 1j * Gam
        kern = (1.0 / (dE_pn - z) + 1.0 / (dE_pn + z)) / N_tot
        cAA[iw] = np.sum(wAA * kern)
        cA1[iw] = np.sum(wA1 * kern)
        c11[iw] = np.sum(w11 * kern)
        cB1[iw] = np.sum(wB1 * kern)
    cAs = cAA - cA1**2 / c11
    return np.imag(cAA), np.imag(cAs), np.imag(cB1)


for st_name in ["spm_1", "d_x2y2", "rev_B1g"]:
    D_o = np.zeros((Nk_bdg, Nk_bdg, 4, 4))
    if st_name == "spm_1":
        D_o[..., 0, 0] = D_o[..., 2, 2] = -1.8e-3
        D_o[..., 1, 1] = D_o[..., 3, 3] = -6.5e-3
        D_o[..., 0, 2] = D_o[..., 2, 0] = 4.4e-3
        D_o[..., 1, 3] = D_o[..., 3, 1] = 11.8e-3
        w_chk = np.array([22.5e-3])
        ab_b, asc_b, b1_b = exact_bdg_raman(D_o, w_chk)
        print(f"    8x8 BdG spm_1   @ 22.5 meV: Abare/B1={ab_b[0]/b1_b[0]:.4f}, Ascr/B1={asc_b[0]/b1_b[0]:.4f}")
        assert asc_b[0] / b1_b[0] > 0.45
    elif st_name == "d_x2y2":
        D_o[..., 0, 0] = D_o[..., 2, 2] = 21.1e-3 * 0.5 * (cxb - cyb)
        w_chk = np.array([22.5e-3])
        ab_b, asc_b, b1_b = exact_bdg_raman(D_o, w_chk)
        print(f"    8x8 BdG d_x2y2  @ 22.5 meV: Abare/B1={ab_b[0]/b1_b[0]:.4f}, Ascr/B1={asc_b[0]/b1_b[0]:.4f}")
        assert asc_b[0] / b1_b[0] < 0.06
    else:
        fb = 0.5 * (cxb - cyb)
        D_o[..., 0, 0] = D_o[..., 2, 2] = -21.2e-3 * fb
        D_o[..., 0, 2] = D_o[..., 2, 0] = 28.9e-3 * fb
        D_o[..., 1, 1] = D_o[..., 3, 3] = 12.2e-3 * fb
        D_o[..., 1, 3] = D_o[..., 3, 1] = -36.2e-3 * fb
        D_o[..., 0, 1] = D_o[..., 1, 0] = D_o[..., 2, 3] = D_o[..., 3, 2] = 3.6e-3
        D_o[..., 0, 3] = D_o[..., 3, 0] = D_o[..., 1, 2] = D_o[..., 2, 1] = 4.7e-3
        w_bdg = np.linspace(21.0, 26.5, 12) * 1e-3  # 0.5 meV step
        _, asc_b, b1_b = exact_bdg_raman(D_o, w_bdg)
        ia, ib = int(np.argmax(asc_b)), int(np.argmax(b1_b))
        print(f"    8x8 BdG rev_B1g : B1g_pk={w_bdg[ib]*1e3:.2f}, Ascr_pk={w_bdg[ia]*1e3:.2f}, Ascr/B1={asc_b[ia]/b1_b[ib]:.4f}")
        assert abs(asc_b[ia] / b1_b[ib] - 0.7472) < 0.01
        assert abs(w_bdg[ia] * 1e3 - 24.5) < 0.01 and abs(w_bdg[ib] * 1e3 - 24.0) < 0.01

# 1.7 Global multi-parameter |Delta_gamma| bound audit under BOTH MO and IB vertices
print("\n1.7 Global multi-parameter |Delta_gamma| bound (joint ratio, peak[23,25] & B2g criteria, Nk=320):")
w_ext_meV = np.concatenate([np.linspace(1.0, 36.0, 141), np.linspace(38.0, 80.0, 22)])
w_ext_eV = w_ext_meV * 1e-3
iw8_e = int(np.argmin(np.abs(w_ext_meV - 8.0)))

ev_mo_a4 = FastBasisRaman(E_bl, R_dia, bl_basis["A1g_4"], E_cut=None)
ev_ib_a4 = FastBasisRaman(E_bl, R_IB, bl_basis["A1g_4"], E_cut=None)
ev_mo_b12 = FastBasisRaman(E_bl, R_dia, bl_basis["B1g_12"], E_cut=None)
ev_ib_b12 = FastBasisRaman(E_bl, R_IB, bl_basis["B1g_12"], E_cut=None)

# Live zero-gamma-gap global ceiling verification on Nk=160 + Nk=320 polish & exact full-BZ eval
_, _, E160, _, Rd160, Rib160, b160 = build_bilayer_system(160)
w_fast_meV = np.unique(np.concatenate([
    np.array([6.0, 8.0, 10.0, 12.0, 14.0, 18.0, 21.0, 22.0, 22.5, 22.75]),
    np.linspace(23.0, 25.0, 9),
    np.array([25.25, 26.0, 27.5, 29.0, 31.0, 33.0, 35.0, 38.0, 44.0]),
]))
w_fast_eV = w_fast_meV * 1e-3
in_23_25 = (w_fast_meV >= 23.0) & (w_fast_meV <= 25.0)


def to_a1g4(dxp, dzp, dxm, dzm):
    return np.array([0.5 * (dxp + dxm), 0.5 * (dzp + dzm), 0.5 * (dxp - dxm), 0.5 * (dzp - dzm)])


def live_zero_gamma_ceiling(vname, b2_max, nodeless_beta):
    ev_f = FastBasisRaman(E160, Rd160 if vname == "MO" else Rib160, b160["A1g_4"], E_cut=0.20)
    ev_p = FastBasisRaman(E_bl, R_dia if vname == "MO" else R_IB, bl_basis["A1g_4"], E_cut=0.20)
    ev_ex = ev_mo_a4 if vname == "MO" else ev_ib_a4

    def make_obj(ev):
        def obj(q):
            p = to_a1g4(q[0], 0.0, q[1], q[2])
            sp = ev.eval_spectra(p, w_fast_eV, GAMMA_16_EV)
            b1, a1, b2 = sp["B1g"], sp["A1g_scr"], sp["B2g"]
            b1m, asm, b2m = b1.max(), a1.max(), b2.max()
            if b1m < 1e-7 or asm < 1e-7:
                return 1e6
            pen = 5000.0 * max(0.0, b1[~in_23_25].max() / b1[in_23_25].max() - 0.9995) ** 2
            pen += 5000.0 * max(0.0, a1[~in_23_25].max() / a1[in_23_25].max() - 0.9995) ** 2
            if b2_max is not None:
                pen += 50000.0 * max(0.0, b2m / b1m - (b2_max - 0.003)) ** 2
            if nodeless_beta:
                pen += 200.0 * max(0.0, 2.0 - sp["gaps"][2][0]) ** 2
            mx = max(sp["gaps"][0][1], sp["gaps"][1][1], sp["gaps"][2][1])
            pen += 100.0 * max(0.0, mx - 18.0) ** 2
            return -(asm / b1m) + pen
        return obj

    obj_f = make_obj(ev_f)
    obj_p = make_obj(ev_p)
    res = differential_evolution(obj_f, [(-18, 18), (0, 20), (-25, 25)], seed=7, maxiter=45, popsize=9, tol=1e-3, polish=False)
    res_nm = minimize(obj_p, res.x, method="Nelder-Mead", options={"maxfev": 80})
    qx = res_nm.x if res_nm.fun < obj_p(res.x) else res.x
    p_opt = to_a1g4(qx[0], 0.0, qx[1], qx[2])
    sp = ev_ex.eval_spectra(p_opt, w_ext_eV, GAMMA_16_EV)
    ib1, ias, ib2 = int(np.argmax(sp["B1g"])), int(np.argmax(sp["A1g_scr"])), int(np.argmax(sp["B2g"]))
    return (
        sp["A1g_scr"][ias] / sp["B1g"][ib1],
        sp["B2g"][ib2] / sp["B1g"][ib1],
        sp["gaps"][0][2],
        w_ext_meV[ib1], w_ext_meV[ias], w_ext_meV[ib2],
    )


ceil_mo, b2_mo_z, dg_mo_z, b1_mz, a_mz, b2p_mz = live_zero_gamma_ceiling("MO", 0.15, True)
ceil_ib40, b2_ib40_z, dg_ib40_z, b1_i4, a_i4, b2p_i4 = live_zero_gamma_ceiling("IB", 0.40, True)
ceil_ib15, b2_ib15_z, dg_ib15_z, b1_i1, a_i1, b2p_i1 = live_zero_gamma_ceiling("IB", 0.15, False)
print(f"    Live zero-gamma global ceiling (d_z+=0, peaks in [23,25] meV, max|D|<=18 meV):")
print(f"      MO (B2<=0.15, nodeless beta): max Ascr/B1 = {ceil_mo:.4f} (pk={b1_mz:.1f}/{a_mz:.1f}, B2/B1={b2_mo_z:.3f}@{b2p_mz:.1f}, |Dg|rms={dg_mo_z:.2f})")
print(f"      IB (B2<=0.40, nodeless beta): max Ascr/B1 = {ceil_ib40:.4f} (pk={b1_i4:.1f}/{a_i4:.1f}, B2/B1={b2_ib40_z:.3f}@{b2p_i4:.1f}, |Dg|rms={dg_ib40_z:.2f})")
print(f"      IB (B2<=0.15, any beta)     : max Ascr/B1 = {ceil_ib15:.4f} (pk={b1_i1:.1f}/{a_i1:.1f}, B2/B1={b2_ib15_z:.3f}@{b2p_i1:.1f}, |Dg|rms={dg_ib15_z:.2f})")
assert ceil_mo < 0.15, f"Expected MO zero-gamma ceiling < 0.15, got {ceil_mo}"
assert ceil_ib40 < 0.45, f"Expected IB zero-gamma ceiling < 0.45, got {ceil_ib40}"
assert ceil_ib15 < 0.35, f"Expected IB(B2<=0.15) zero-gamma ceiling < 0.35, got {ceil_ib15}"

# Verify uncapped-IB zero-gamma loophole (demonstrating why the B2g constraint is essential in IB)
sp_ib_nocap = ev_ib_a4.eval_spectra([0.25, -5.35, -12.49, 5.35], w_ext_eV, GAMMA_16_EV)
rA_nc = sp_ib_nocap["A1g_scr"].max() / sp_ib_nocap["B1g"].max()
rB2_nc = sp_ib_nocap["B2g"].max() / sp_ib_nocap["B1g"].max()
print(f"      IB (NO B2 cap, loophole)    : Ascr/B1 = {rA_nc:.4f} requires huge B2/B1 = {rB2_nc:.3f} (|Dg|rms={sp_ib_nocap['gaps'][0][2]:.2f})")
assert rA_nc > 0.70 and rB2_nc > 0.80

# Exact full-BZ Nk=320 verification of multi-parameter threshold solutions (both MO & IB, A1g_4 & B1g_6)
print("\n    Exact full-BZ Nk=320 multi-parameter boundary solutions (global peaks over [1, 80] meV):")
print(f"    {'Case':<26} {'Vtx':<3} {'B1pk':>5} {'Apk':>5} {'A/B1':>7} {'B2/B1':>7} {'|Dg|rms':>7} {'|Dg|max':>7} {'bet[min,max]':>13} {'A8/Apk':>7}")
bound_cases = [
    ("MO A1g_4 min (any beta)",    "MO", "A1g_4", [3.120, 19.630, 3.640, -12.030],  True,  0.15),
    ("MO A1g_4 min (nodeless b)",  "MO", "A1g_4", [1.030, 17.870, -1.000, -10.030], True,  0.15),
    ("MO A1g_4 min (all gapped)",  "MO", "A1g_4", [9.115, 8.976, -3.901, -0.776],   True,  0.15),
    ("MO B1g_6 min rms (B2<=.15)", "MO", "B1g_6", [22.001, 4.645, -37.377, 1.565, -8.600, 2.638], True, 0.15),
    ("IB A1g_4 min (B2<=.40 nod)", "IB", "A1g_4", [10.246, 12.243, 1.908, -6.743],  True,  0.40),
    ("IB A1g_4 min (rel [70-85])", "IB", "A1g_4", [9.917, 12.424, 2.200, -7.526],   False, 0.40),
    ("IB A1g_4 (B2<=.15 nodal b)", "IB", "A1g_4", [5.910, 19.920, 5.910, -11.920],  False, 0.15),
    ("IB B1g_6 min rms (B2<=.15)", "IB", "B1g_6", [-50.326836, -24.546914, 36.646783, 4.750526, 3.196325, 18.589068], True, 0.15),
]
for lbl, vn, bk, params, strict_r, b2_cap in bound_cases:
    ev_use = {"MO": {"A1g_4": ev_mo_a4, "B1g_6": ev_mo_b6}, "IB": {"A1g_4": ev_ib_a4, "B1g_6": ev_ib_b6}}[vn][bk]
    sp = ev_use.eval_spectra(params, w_ext_eV, GAMMA_16_EV)
    ib1, ias, ib2 = int(np.argmax(sp["B1g"])), int(np.argmax(sp["A1g_scr"])), int(np.argmax(sp["B2g"]))
    b1pk, apk = w_ext_meV[ib1], w_ext_meV[ias]
    rA = sp["A1g_scr"][ias] / sp["B1g"][ib1]
    rB2 = sp["B2g"][ib2] / sp["B1g"][ib1]
    a8 = sp["A1g_scr"][iw8_e] / sp["A1g_scr"][ias]
    g = sp["gaps"]
    print(f"    {lbl:<26} {vn:<3} {b1pk:5.2f} {apk:5.2f} {rA:7.4f} {rB2:7.4f} {g[0][2]:7.2f} {g[0][1]:7.2f} [{g[2][0]:4.2f},{g[2][1]:5.2f}] {a8:7.4f}")
    assert 23.0 <= b1pk <= 25.0 and 23.0 <= apk <= 25.0, f"Peak out of [23,25] for {lbl}: {b1pk},{apk}"
    if strict_r:
        assert 0.749 <= rA <= 0.801, f"Ratio out of [0.75,0.80] for {lbl}: {rA}"
    assert rB2 <= b2_cap + 0.002, f"B2/B1 exceeded cap for {lbl}: {rB2}"
    assert g[0][2] >= 4.95, f"All B2-respecting fits require substantial |Delta_gamma|: {g[0][2]}"

# 1.8 Global A1g_4 vs symmetry-allowed B1g_6 / B1g_12 sub-gap discriminants (2612.27090 & 2611.39741)
print("\n1.8 Global A1g vs all symmetry-allowed B1g sub-gap discriminants (BOTH MO & IB, Nk=320):")
print("    (a) arXiv:2612.27090 single-peak criteria (B1,A1 peaks in [23,25], A/B1 in [0.75,0.80], max|D|<=18):")
print(f"    {'State':<22} {'Vtx':<3} {'B1pk':>5} {'Apk':>5} {'A/B1':>7} {'B2/B1':>7} {'A8(16cm-1)':>11} {'A8(4cm-1)':>10}")
disc_2612 = [
    ("A1g_4 cleanest (MO)",    "MO", "A1g_4", [14.581874, 11.910148, 3.387885, 1.508875]),
    ("B1g_6 cleanest (MO)",    "MO", "B1g_6", [30.574913, 56.852022, -16.175024, -20.537803, -0.768542, -1.317059]),
    ("B1g_6 reviewer (MO)",    "MO", "B1g_6", [-21.2, 28.9, 12.2, -36.2, 3.6, 4.7]),
    ("A1g_4 cleanest (IB)",    "IB", "A1g_4", [13.810, 11.260, 1.870, -0.800]),
    ("B1g_6 cleanest (IB)",    "IB", "B1g_6", [-1.656325, 11.471292, 19.866835, 6.372198, -9.860708, 4.943055]),
]
a8_vals = {}
for lbl, vn, bk, params in disc_2612:
    ev_use = {"MO": {"A1g_4": ev_mo_a4, "B1g_6": ev_mo_b6}, "IB": {"A1g_4": ev_ib_a4, "B1g_6": ev_ib_b6}}[vn][bk]
    sp16 = ev_use.eval_spectra(params, w_ext_eV, GAMMA_16_EV)
    sp4 = ev_use.eval_spectra(params, w_ext_eV, GAMMA_4_EV)
    ib1, ias, ib2 = int(np.argmax(sp16["B1g"])), int(np.argmax(sp16["A1g_scr"])), int(np.argmax(sp16["B2g"]))
    a8_16 = sp16["A1g_scr"][iw8_e] / sp16["A1g_scr"][ias]
    a8_4 = sp4["A1g_scr"][iw8_e] / sp4["A1g_scr"].max()
    a8_vals[lbl] = (a8_16, a8_4)
    print(f"    {lbl:<22} {vn:<3} {w_ext_meV[ib1]:5.2f} {w_ext_meV[ias]:5.2f} {sp16['A1g_scr'][ias]/sp16['B1g'][ib1]:7.4f} {sp16['B2g'][ib2]/sp16['B1g'][ib1]:7.4f} {a8_16:11.4f} {a8_4:10.4f}")
    assert 23.0 <= w_ext_meV[ib1] <= 25.0 and 23.0 <= w_ext_meV[ias] <= 25.0
    assert 0.749 <= sp16["A1g_scr"][ias] / sp16["B1g"][ib1] <= 0.801

assert a8_vals["B1g_6 cleanest (MO)"][0] > 5.0 * a8_vals["A1g_4 cleanest (MO)"][0]
assert a8_vals["B1g_6 cleanest (IB)"][0] > 4.5 * a8_vals["A1g_4 cleanest (IB)"][0]
assert a8_vals["B1g_6 cleanest (MO)"][1] > 15.0 * a8_vals["A1g_4 cleanest (MO)"][1]
assert a8_vals["B1g_6 cleanest (IB)"][1] > 15.0 * a8_vals["A1g_4 cleanest (IB)"][1]

print("\n    (b) arXiv:2611.39741 simultaneous B1g+B2g criteria (B1pk in [23.5,26], B2pk>=B1pk, sharp onset):")
print(f"    {'State':<26} {'Vtx':<3} {'B1pk':>5} {'B2pk':>5} {'B2/B1':>7} {'A/B1':>7} {'B2_8(16cm-1)':>13} {'B2_8(4cm-1)':>12}")
# Scale T3 (IB B1g_6) by 25.0/26.25 so B1pk lies strictly inside [23.5, 26.0] while preserving ratios!
p_t3_sc = [x * (25.0 / 26.25) for x in [21.331, -6.221, 47.117, -50.771, 16.762, -20.768]]
disc_2611 = [
    ("A1g_4 IB (weak A1g, T1)",  "IB", "A1g_4",  [5.702, 5.946, -5.717, -5.939]),
    ("A1g_4 IB (min B2_8)",      "IB", "A1g_4",  [13.809, 9.192, 0.086, 3.235]),
    ("B1g_6 IB (best 6-param)",  "IB", "B1g_6",  p_t3_sc),
    ("B1g_12 IB (best 12-param)","IB", "B1g_12", [-14.894, 12.582, -32.958, 38.091, -6.812, 25.829, -29.363, -23.773, -50.908, 48.958, -11.179, 23.522]),
    ("A1g_4 MO (min B2_8)",      "MO", "A1g_4",  [13.685, 11.439, -0.017, 2.141]),
    ("B1g_6 MO (best 6-param)",  "MO", "B1g_6",  [-54.509, 191.265, 11.891, -45.089, -75.056, 38.674]),
    ("B1g_12 MO (best 12-param)","MO", "B1g_12", [-17.673, 0.099, 57.893, 3.615, -2.910, -17.860, 0.034, 25.927, 14.857, -5.924, -29.396, 7.195]),
]
b2_8_vals = {}
for lbl, vn, bk, params in disc_2611:
    ev_use = {
        "MO": {"A1g_4": ev_mo_a4, "B1g_6": ev_mo_b6, "B1g_12": ev_mo_b12},
        "IB": {"A1g_4": ev_ib_a4, "B1g_6": ev_ib_b6, "B1g_12": ev_ib_b12},
    }[vn][bk]
    sp16 = ev_use.eval_spectra(params, w_ext_eV, GAMMA_16_EV)
    sp4 = ev_use.eval_spectra(params, w_ext_eV, GAMMA_4_EV)
    ib1, ias, ib2 = int(np.argmax(sp16["B1g"])), int(np.argmax(sp16["A1g_scr"])), int(np.argmax(sp16["B2g"]))
    b1pk, b2pk = w_ext_meV[ib1], w_ext_meV[ib2]
    b2_8_16 = sp16["B2g"][iw8_e] / sp16["B2g"][ib2]
    b2_8_4 = sp4["B2g"][iw8_e] / sp4["B2g"].max()
    b2_8_vals[lbl] = (b2_8_16, b2_8_4)
    print(f"    {lbl:<26} {vn:<3} {b1pk:5.2f} {b2pk:5.2f} {sp16['B2g'][ib2]/sp16['B1g'][ib1]:7.4f} {sp16['A1g_scr'][ias]/sp16['B1g'][ib1]:7.4f} {b2_8_16:13.4f} {b2_8_4:12.4f}")
    assert 23.5 <= b1pk <= 26.0 and b2pk >= b1pk, f"Peak criteria violated for {lbl}: B1={b1pk}, B2={b2pk}"
    if vn == "IB":
        assert sp16["B2g"][ib2] / sp16["B1g"][ib1] >= 0.245

assert b2_8_vals["A1g_4 IB (weak A1g, T1)"][0] < 0.025 and b2_8_vals["A1g_4 IB (min B2_8)"][0] < 0.02
assert b2_8_vals["B1g_6 IB (best 6-param)"][0] > 0.25 and b2_8_vals["B1g_12 IB (best 12-param)"][0] > 0.20
assert b2_8_vals["A1g_4 MO (min B2_8)"][0] < 0.02
assert b2_8_vals["B1g_6 MO (best 6-param)"][0] > 0.12 and b2_8_vals["B1g_12 MO (best 12-param)"][0] > 0.12

# Live global DE sanity check confirming B1g_6 in IB cannot achieve B2_8 < 0.20 under 2611 criteria
ev_ib_b6_160 = FastBasisRaman(E160, Rib160, b160["B1g_6"], E_cut=0.15)
w_2611_meV = np.unique(np.concatenate([np.array([8.0, 18.0, 22.0]), np.linspace(23.5, 28.0, 19), np.array([32.0, 45.0])]))
w_2611_eV = w_2611_meV * 1e-3
iw8_2611 = int(np.argmin(np.abs(w_2611_meV - 8.0)))


def obj_live_2611_b6(p):
    sp = ev_ib_b6_160.eval_spectra(p, w_2611_eV, GAMMA_16_EV)
    b1, b2 = sp["B1g"], sp["B2g"]
    b1m, b2m = b1.max(), b2.max()
    if b1m < 1e-7 or b2m < 1e-7:
        return 1e6
    wb1, wb2 = w_2611_meV[int(np.argmax(b1))], w_2611_meV[int(np.argmax(b2))]
    pen = 50.0 * (max(0.0, 23.5 - wb1) ** 2 + max(0.0, wb1 - 26.0) ** 2)
    pen += 50.0 * (max(0.0, wb1 - wb2) ** 2 + max(0.0, wb2 - 28.0) ** 2)
    pen += 1000.0 * max(0.0, 0.25 - b2m / b1m) ** 2
    mx = max(sp["gaps"][0][1], sp["gaps"][1][1], sp["gaps"][2][1])
    pen += 30.0 * max(0.0, mx - 18.0) ** 2
    return (b2[iw8_2611] / b2m) + pen


res_b6_live = differential_evolution(
    obj_live_2611_b6, [(-55, 55)] * 4 + [(-25, 25)] * 2, seed=3, maxiter=45, popsize=8, tol=1e-3, polish=False
)
sp_live = ev_ib_b6.eval_spectra(res_b6_live.x, w_ext_eV, GAMMA_16_EV)
live_b2_8 = sp_live["B2g"][iw8_e] / sp_live["B2g"].max()
print(f"    Live DE global check (IB B1g_6, 2611 criteria): best B2(8)/B2pk = {live_b2_8:.4f} (>> 0.012-0.018 for A1g_4)")
assert live_b2_8 > 0.20, f"Unexpectedly low IB B1g_6 B2(8)/B2pk: {live_b2_8}"


# =============================================================================
# PART 2: QUANTITATIVE AUDIT OF DIRECTIONAL PCAR (arXiv:2509.12606)
# =============================================================================
banner("PART 2: BULK DIRECTIONAL PCAR (arXiv:2509.12606) AUDIT & RECONCILIATION")


def gamma_wexler(K):
    g_inf = 9.0 * np.pi**2 / 128.0
    return (1.0 + 1.2 * g_inf * K) / (1.0 + 1.2 * K)


def wexler_R(a, rho, ell):
    K = ell / a
    R_S = 4.0 * rho * ell / (3.0 * np.pi * a**2)
    R_M = gamma_wexler(K) * rho / (2.0 * a)
    return R_S + R_M, R_S, R_M


def solve_wexler_a(R_target, rho, ell):
    log_a = brentq(lambda la: wexler_R(10.0**la, rho, ell)[0] - R_target, -12.0, -2.0)
    a = 10.0**log_a
    R_tot, R_S, R_M = wexler_R(a, rho, ell)
    return a, ell / a, R_M / R_tot


L0 = (np.pi**2 / 3.0) * (1.380649e-23 / 1.602176634e-19) ** 2  # 2.443e-8 W*Ohm/K^2
print(f"2.1 Kohlrausch thermal-limit T_eff (T_bath=2.0 K, L0={L0:.4e} W*Ohm/K^2):")
for V_mV in [6.0, 9.7, 13.0, 15.0, 20.0]:
    T_eff = np.sqrt(2.0**2 + (V_mV * 1e-3) ** 2 / (4.0 * L0))
    print(f"    V = {V_mV:4.1f} mV -> T_eff = {T_eff:5.1f} K")

contacts_2509 = [
    ("S#3 Pt3 (2K 60mV)", 1.0 / 1.350, 13.0),
    ("S#1 Pt3 (2K 60mV)", 1.0 / 0.610, 9.7),
    ("S#1 Pt3 (80K)",     1.0 / 0.525, 9.7),
    ("S#2 Pt1 (100K)",    1.0 / 0.224, 6.5),
    ("Methods lower",     5.0,         9.7),
    ("Methods upper",     20.0,        9.7),
]

print("\n2.2 Wexler contact-regime diagnostics:")
for plabel, rho, ell in [
    ("Guo:2025 published (rho=900 uOhm*cm, l=1.6 nm)", 9.0e-6, 1.6e-9),
    ("Ultra-clean bound  (rho=50 uOhm*cm,  l=10 nm)",  0.5e-6, 10.0e-9),
]:
    R_k1, R_S1, _ = wexler_R(ell, rho, ell)
    print(f"    {plabel} | R_c(K=1) = {R_k1:.1f} Ohm (R_S = {R_S1:.1f} Ohm)")
    print(f"    {'Contact':<19} {'R_N(O)':>7} {'a_c(nm)':>9} {'K=l/a':>9} {'f_Maxw':>7} {'N_ball':>8} {'I(V=D)mA':>9}")
    for nm, R_N, d_mV in contacts_2509:
        a_c, K, f_M = solve_wexler_a(R_N, rho, ell)
        N_ball = R_S1 / R_N
        I_mA = d_mV / R_N
        if "S#" in nm:
            assert K < 0.20 and f_M > 0.85, f"Expected non-ballistic contact for {nm}: K={K}"
        print(f"    {nm:<19} {R_N:7.2f} {a_c*1e9:9.1f} {K:9.5f} {f_M:7.3f} {N_ball:8.1f} {I_mA:9.2f}")


def tk_2d_btk(E_arr, Z, Gamma, mode="s", alpha=0.0, n_theta=401):
    """Warning-free exact Tanaka-Kashiwaya 2D-BTK conductance G_S(E)/G_N at T=0."""
    theta = np.linspace(-np.pi / 2.0 + 1e-4, np.pi / 2.0 - 1e-4, n_theta)
    dtheta = theta[1] - theta[0]
    cos_t = np.cos(theta)
    sigma_N = cos_t**2 / (cos_t**2 + Z**2)
    denom_norm = np.sum(cos_t * sigma_N) * dtheta

    if mode == "s":
        Dp = np.ones_like(theta)
        Dm = np.ones_like(theta)
    elif mode == "s_aniso":
        Dp = (8.6 + 2.4 * np.cos(4.0 * (theta - alpha))) / 11.0
        Dm = (8.6 + 2.4 * np.cos(4.0 * (np.pi - theta - alpha))) / 11.0
    elif mode == "d":
        Dp = np.cos(2.0 * (theta - alpha))
        Dm = np.cos(2.0 * (np.pi - theta - alpha))
    else:
        raise ValueError(mode)

    abs_Dp, abs_Dm = np.abs(Dp), np.abs(Dm)
    phase = np.exp(1j * (np.where(Dm >= 0, 0.0, np.pi) - np.where(Dp >= 0, 0.0, np.pi)))

    out = np.zeros_like(E_arr, dtype=float)
    for idx, E in enumerate(E_arr):
        Ec = E + 1j * Gamma
        sq_p = np.sqrt(Ec**2 - abs_Dp**2)
        sq_p = np.where(np.imag(sq_p) < 0, -sq_p, sq_p)
        sq_m = np.sqrt(Ec**2 - abs_Dm**2)
        sq_m = np.where(np.imag(sq_m) < 0, -sq_m, sq_m)
        gp = np.divide(abs_Dp, Ec + sq_p, out=np.zeros_like(sq_p), where=abs_Dp > 1e-12)
        gm = np.divide(abs_Dm, Ec + sq_m, out=np.zeros_like(sq_m), where=abs_Dm > 1e-12)
        gp = np.divide(1.0, gp, out=gp.copy(), where=np.abs(gp) > 1.0)
        gm = np.divide(1.0, gm, out=gm.copy(), where=np.abs(gm) > 1.0)
        num = 1.0 + sigma_N * np.abs(gp) ** 2 + (sigma_N - 1.0) * np.abs(gp * gm) ** 2
        den = np.abs(1.0 + (sigma_N - 1.0) * gp * gm * phase) ** 2
        out[idx] = np.sum(cos_t * sigma_N * np.real(num / den)) * dtheta / denom_norm
    return out


print("\n2.3 Exact 2D-BTK Tanaka-Kashiwaya: intermediate-Z nodeless s-wave vs Z=10 d-wave:")
E_btk = np.linspace(0.0, 2.5, 251)
print(f"    {'Mode':<9} {'Z':>5} {'Gam/D':>6} {'G(0)/GN':>8} {'Gpk/GN':>8} {'Vpk/D':>7}")
for mode, Z, Gam in [
    ("s", 0.4, 0.10), ("s", 0.6, 0.10), ("s", 0.6, 0.25),
    ("s_aniso", 0.4, 0.10), ("s_aniso", 0.6, 0.10),
    ("d", 10.0, 0.10), ("d", 10.0, 0.25),
]:
    G = tk_2d_btk(E_btk, Z, Gam, mode=mode, alpha=0.0)
    ipk = int(np.argmax(G))
    print(f"    {mode:<9} {Z:5.1f} {Gam:6.2f} {G[0]:8.4f} {G[ipk]:8.4f} {E_btk[ipk]:7.3f}")
    if mode == "d" and Z == 10.0:
        assert G[0] < 0.45


def twoband_coherent_btk(E_arr, D1, D2, Z, w2, Gamma=0.30):
    """Exact 6x6 coherent single-channel-to-two-band BTK conductance (Golubov et al. PRL 2009)."""
    t1, t2 = np.sqrt(1.0 - w2), np.sqrt(w2)
    T_N = 1.0 / (1.0 + Z**2)
    out = np.zeros_like(E_arr, dtype=float)
    for idx, E in enumerate(E_arr):
        Ec = E + 1j * Gamma
        g = []
        for Dj in (D1, D2):
            sq = np.sqrt(Ec**2 - Dj**2)
            if np.imag(sq) < 0:
                sq = -sq
            gj = Dj / (Ec + sq)
            if np.abs(gj) > 1.0:
                gj = 1.0 / gj
            g.append(gj)
        g1, g2 = g
        M = np.zeros((6, 6), dtype=complex)
        rhs = np.zeros(6, dtype=complex)
        M[0, 2], M[0, 3], M[0, 4], M[0, 5] = -t2, -t2 * g1, t1, t1 * g2
        M[1, 2], M[1, 3], M[1, 4], M[1, 5] = -t2 * g1, -t2, t1 * g2, t1
        M[2, 1], M[2, 2], M[2, 3], M[2, 4], M[2, 5] = -1.0, t1, t1 * g1, t2, t2 * g2
        rhs[2] = 1.0
        M[3, 0], M[3, 2], M[3, 3], M[3, 4], M[3, 5] = -1.0, t1 * g1, t1, t2 * g2, t2
        M[4, 1] = 1.0 + 2j * Z
        M[4, 2], M[4, 3], M[4, 4], M[4, 5] = t1, -t1 * g1, t2, -t2 * g2
        rhs[4] = 1.0 - 2j * Z
        M[5, 0] = -1.0 + 2j * Z
        M[5, 2], M[5, 3], M[5, 4], M[5, 5] = t1 * g1, -t1, t2 * g2, -t2
        sol = np.linalg.solve(M, rhs)
        out[idx] = (1.0 + np.abs(sol[0]) ** 2 - np.abs(sol[1]) ** 2) / T_N
    return out


def beenakker_2band(E_arr, D1, D2, Z, chi, Gamma=0.35):
    """Exact 2-channel TRS-invariant Beenakker-BTK scattering conductance."""
    U_sym = np.array([[np.cos(chi), np.sin(chi)], [np.sin(chi), -np.cos(chi)]], dtype=complex)
    Z_mat = Z * U_sym
    I2 = np.eye(2, dtype=complex)
    t_mat = np.linalg.inv(I2 + 1j * Z_mat)
    r_mat = t_mat - I2
    assert np.allclose(t_mat.conj().T @ t_mat + r_mat.conj().T @ r_mat, I2, atol=1e-12)
    T_N_tot = np.real(np.trace(t_mat.conj().T @ t_mat))

    out = np.zeros(len(E_arr), dtype=float)
    for idx, E in enumerate(E_arr):
        Ec = E + 1j * Gamma
        g = []
        for Dj in (D1, D2):
            sq = np.sqrt(Ec**2 - Dj**2)
            if np.imag(sq) < 0:
                sq = -sq
            gj = Dj / (Ec + sq)
            if np.abs(gj) > 1.0:
                gj = 1.0 / gj
            g.append(gj)
        rA = np.diag(g)
        Out_e_S = np.linalg.solve(I2 - r_mat @ rA @ r_mat.conj() @ rA, t_mat)
        r_ee = r_mat + t_mat @ rA @ r_mat.conj() @ rA @ Out_e_S
        r_he = t_mat.conj() @ rA @ Out_e_S
        out[idx] = np.real(np.trace(I2 + r_he.conj().T @ r_he - r_ee.conj().T @ r_ee)) / T_N_tot
    return out


print("\n2.4 Exact two-band s_+- Andreev interference (6x6 coherent BTK & 2-channel Beenakker):")
E_2b = np.linspace(0.0, 18.0, 361)
G_spm_c = twoband_coherent_btk(E_2b, 3.6, -11.0, Z=0.5, w2=0.5, Gamma=0.30)
G_spp_c = twoband_coherent_btk(E_2b, 3.6, +11.0, Z=0.5, w2=0.5, Gamma=0.30)
print(
    f"    6x6 coherent BTK (Z=0.5, w2=0.5, D1=3.6, |D2|=11.0 meV): "
    f"s_+- G(0)/GN={G_spm_c[0]:.3f} (pk {G_spm_c.max():.3f} @ {E_2b[np.argmax(G_spm_c)]:.2f} meV) "
    f"vs s_++ G(0)/GN={G_spp_c[0]:.3f}"
)
assert G_spm_c[0] < 0.20 and G_spp_c[0] > 1.05

G_chk_1b = beenakker_2band(np.array([0.0]), 10.0, 10.0, Z=1.0, chi=0.0, Gamma=1e-6)[0]
assert abs(G_chk_1b - 4.0 / 9.0) < 1e-6
G_b0 = beenakker_2band(E_2b, 9.0, -12.2, Z=1.0, chi=0.0, Gamma=0.35)
G_b90 = beenakker_2band(E_2b, 9.0, -12.2, Z=1.0, chi=np.pi / 2.0, Gamma=0.35)
G_b90_pp = beenakker_2band(E_2b, 9.0, +12.2, Z=1.0, chi=np.pi / 2.0, Gamma=0.35)
print(
    f"    Beenakker 2-ch check: 1-band G(0)/GN={G_chk_1b:.6f} (exact 4/9={4/9:.6f}); "
    f"s_+- (Z=1, 9.0/-12.2 meV) chi=0->90 deg: G(0)/GN={G_b0[0]:.3f}->{G_b90[0]:.3f} "
    f"(s_++ invariant {G_b90_pp[0]:.3f})"
)
assert G_b90[0] > G_b0[0] + 0.30 and abs(G_b90_pp[0] - G_b0[0]) < 1e-3
G_b0_clean = beenakker_2band(np.array([0.0]), 9.0, +12.2, Z=1.0, chi=0.0, Gamma=1e-7)[0]
G_b90_clean = beenakker_2band(np.array([0.0]), 9.0, +12.2, Z=1.0, chi=np.pi / 2.0, Gamma=1e-7)[0]
assert abs(G_b90_clean - G_b0_clean) < 1e-10


# =============================================================================
# PART 3: STRAINED BILAYER THIN FILMS (arXiv:2507.20287 Table I + 2501.14665)
# =============================================================================
banner("PART 3: STRAINED BILAYER THIN FILMS — M_z BREAKING & GAMMA LIFSHITZ RAMAN")

TF = dict(
    t1z=-0.0889, t2z=-0.0167, t3z=-0.0147, tpz=-0.6408, tp1z=0.0100, tp2z=0.0104,
    t1x=-0.4765, t2x=0.0772,  t3x=-0.0613, tpx=0.0065,
    t3xz=0.2158, t4xz=-0.0268, t5xz=0.0273,
    ez=9.0974, ex=9.8963,
)

Nk_f = 240
kf = (np.arange(Nk_f) + 0.5) * np.pi / Nk_f
KXf, KYf = np.meshgrid(kf, kf, indexing="ij")
cxf, cyf = np.cos(KXf), np.cos(KYf)
c2xf, c2yf = np.cos(2 * KXf), np.cos(2 * KYf)
cxyf = cxf * cyf


def build_film_H(mu_val, dV=0.0):
    h1x = 2 * TF["t1x"] * (cxf + cyf) + 4 * TF["t2x"] * cxyf + 2 * TF["t3x"] * (c2xf + c2yf) + TF["ex"] - mu_val
    h1z = 2 * TF["t1z"] * (cxf + cyf) + 4 * TF["t2z"] * cxyf + 2 * TF["t3z"] * (c2xf + c2yf) + TF["ez"] - mu_val
    h2 = 2 * TF["t3xz"] * (cxf - cyf) + 2 * TF["t5xz"] * (c2xf - c2yf)
    h3z = TF["tpz"] + 2 * TF["tp1z"] * (cxf + cyf) + 4 * TF["tp2z"] * cxyf
    h4 = 2 * TF["t4xz"] * (cxf - cyf)
    H = np.zeros((Nk_f, Nk_f, 4, 4), dtype=float)
    H[..., 0, 0] = h1x + 0.5 * dV
    H[..., 2, 2] = h1x - 0.5 * dV
    H[..., 1, 1] = h1z + 0.5 * dV
    H[..., 3, 3] = h1z - 0.5 * dV
    H[..., 0, 1] = H[..., 1, 0] = H[..., 2, 3] = H[..., 3, 2] = h2
    H[..., 0, 2] = H[..., 2, 0] = TF["tpx"]
    H[..., 1, 3] = H[..., 3, 1] = h3z
    H[..., 0, 3] = H[..., 3, 0] = H[..., 1, 2] = H[..., 2, 1] = h4
    return H


ev_f0 = np.linalg.eigvalsh(build_film_H(0.0, dV=0.0))


def find_mu_film(target_n):
    return brentq(lambda m: np.mean(np.sum(ev_f0 - m < 0, axis=-1)) - target_n, 7.5, 10.5, xtol=1e-6)


mu_f150 = find_mu_film(1.50)

# 3.1 Exact M_z-breaking diagonal gap collapse formula verification
D_ie = np.array([[0, 0, 10, 0], [0, 0, 0, 10], [10, 0, 0, 0], [0, 10, 0, 0]], dtype=float)  # meV
print(f"3.1 Exact M_z-breaking diagonal gap collapse (2|t_perp^x| = {2*abs(TF['tpx'])*1e3:.1f} meV, n=1.50):")
print(f"    {'dV(meV)':>7} {'Num_diag':>9} {'Analytic':>9} {'Err':>9} {'Antinode':>9} {'LayerPol':>9} {'FS_Intra%':>10}")
for dV in [0.0, 0.005, 0.015, 0.030, 0.050, 0.100, 0.230]:
    ev, ec = np.linalg.eigh(build_film_H(mu_f150, dV=dV))
    ev_diag = np.diagonal(ev, axis1=0, axis2=1).T
    ec_diag = np.diagonal(ec, axis1=0, axis2=1).transpose(2, 0, 1)
    kc1 = int(np.argmin(np.abs(ev_diag[:, 1])))
    v1 = ec_diag[kc1, :, 1]
    D_num = abs(v1 @ D_ie @ v1)
    D_ana = 10.0 * (2.0 * abs(TF["tpx"])) / np.sqrt(4.0 * TF["tpx"] ** 2 + dV**2)
    lpol = abs((v1[0] ** 2 + v1[1] ** 2) - (v1[2] ** 2 + v1[3] ** 2))
    ka = int(np.argmin(np.abs(ev[:, 0, 1])))
    D_anti = abs(ec[ka, 0, :, 1] @ D_ie @ ec[ka, 0, :, 1])
    on_fs = np.abs(ev) < 0.02
    intra_n = tot_d = 0.0
    for b in range(4):
        idx = np.where(on_fs[..., b])
        if len(idx[0]) == 0:
            continue
        vecs = ec[idx[0], idx[1], :, b]
        Dv = vecs @ D_ie
        intra_n += np.sum(np.sum(vecs * Dv, axis=-1) ** 2)
        tot_d += np.sum(np.sum(Dv**2, axis=-1))
    assert abs(D_num - D_ana) < 1e-4
    print(f"    {dV*1e3:7.1f} {D_num:9.4f} {D_ana:9.4f} {abs(D_num-D_ana):9.2e} {D_anti:9.3f} {lpol:9.4f} {100*intra_n/tot_d:10.2f}")

# 3.2 Thin-film screened Raman across the gamma-pocket Lifshitz transition (including combined B1g)
print("\n3.2 Thin-film screened Raman across the gamma-pocket Lifshitz transition:")
RA_f = np.zeros((Nk_f, Nk_f, 4, 4))
RB1_f = np.zeros_like(RA_f)
RA_f[..., 0, 0] = RA_f[..., 2, 2] = -2 * TF["t1x"] * (cxf + cyf) - 8 * TF["t2x"] * cxyf - 8 * TF["t3x"] * (c2xf + c2yf)
RA_f[..., 1, 1] = RA_f[..., 3, 3] = -2 * TF["t1z"] * (cxf + cyf) - 8 * TF["t2z"] * cxyf - 8 * TF["t3z"] * (c2xf + c2yf)
RA_f[..., 0, 1] = RA_f[..., 1, 0] = RA_f[..., 2, 3] = RA_f[..., 3, 2] = -2 * TF["t3xz"] * (cxf - cyf) - 8 * TF["t5xz"] * (c2xf - c2yf)
RA_f[..., 1, 3] = RA_f[..., 3, 1] = -2 * TF["tp1z"] * (cxf + cyf) - 8 * TF["tp2z"] * cxyf
RA_f[..., 0, 3] = RA_f[..., 3, 0] = RA_f[..., 1, 2] = RA_f[..., 2, 1] = -2 * TF["t4xz"] * (cxf - cyf)

RB1_f[..., 0, 0] = RB1_f[..., 2, 2] = -2 * TF["t1x"] * (cxf - cyf) - 8 * TF["t3x"] * (c2xf - c2yf)
RB1_f[..., 1, 1] = RB1_f[..., 3, 3] = -2 * TF["t1z"] * (cxf - cyf) - 8 * TF["t3z"] * (c2xf - c2yf)
RB1_f[..., 0, 1] = RB1_f[..., 1, 0] = RB1_f[..., 2, 3] = RB1_f[..., 3, 2] = -2 * TF["t3xz"] * (cxf + cyf) - 8 * TF["t5xz"] * (c2xf + c2yf)
RB1_f[..., 1, 3] = RB1_f[..., 3, 1] = -2 * TF["tp1z"] * (cxf - cyf)
RB1_f[..., 0, 3] = RB1_f[..., 3, 0] = RB1_f[..., 1, 2] = RB1_f[..., 2, 1] = -2 * TF["t4xz"] * (cxf + cyf)

w_f_eV = np.linspace(1.0, 34.0, 67) * 1e-3
ff_f = 0.5 * (cxf - cyf)
D_spm_f = np.zeros((Nk_f, Nk_f, 4, 4), dtype=complex)
D_spm_f[..., 0, 0] = D_spm_f[..., 2, 2] = -1.8e-3
D_spm_f[..., 1, 1] = D_spm_f[..., 3, 3] = -6.5e-3
D_spm_f[..., 0, 2] = D_spm_f[..., 2, 0] = 4.4e-3
D_spm_f[..., 1, 3] = D_spm_f[..., 3, 1] = 11.8e-3
D_d_f = np.zeros((Nk_f, Nk_f, 4, 4), dtype=complex)
D_d_f[..., 0, 0] = D_d_f[..., 2, 2] = 21.1e-3 * ff_f
D_comb_f = np.zeros((Nk_f, Nk_f, 4, 4), dtype=complex)
D_comb_f[..., 0, 0] = D_comb_f[..., 2, 2] = -21.2e-3 * ff_f
D_comb_f[..., 0, 2] = D_comb_f[..., 2, 0] = 28.9e-3 * ff_f
D_comb_f[..., 1, 1] = D_comb_f[..., 3, 3] = 12.2e-3 * ff_f
D_comb_f[..., 1, 3] = D_comb_f[..., 3, 1] = -36.2e-3 * ff_f
D_comb_f[..., 0, 1] = D_comb_f[..., 1, 0] = D_comb_f[..., 2, 3] = D_comb_f[..., 3, 2] = 3.6e-3
D_comb_f[..., 0, 3] = D_comb_f[..., 3, 0] = D_comb_f[..., 1, 2] = D_comb_f[..., 2, 1] = 4.7e-3

film_ratios = []
for lbl, n_t in [("NO gamma (n=1.50)", 1.50), ("Incipient (n=1.35)", 1.35), ("Active gamma (n=1.20)", 1.20)]:
    mu_v = find_mu_film(n_t)
    Ef, Uf = np.linalg.eigh(build_film_H(mu_v, dV=0.0))
    EgM = Ef[-1, -1, 0] * 1e3
    Rf = {
        "A1g": np.einsum("...ai,...ab,...bi->...i", Uf, RA_f, Uf),
        "B1g": np.einsum("...ai,...ab,...bi->...i", Uf, RB1_f, Uf),
        "B2g": np.zeros_like(Ef),
    }
    sp_s = compute_raman_fullbz(Ef, np.einsum("...ai,...ab,...bi->...i", Uf, D_spm_f, Uf), Rf, w_f_eV, GAMMA_16_EV)
    sp_d = compute_raman_fullbz(Ef, np.einsum("...ai,...ab,...bi->...i", Uf, D_d_f, Uf), Rf, w_f_eV, GAMMA_16_EV)
    sp_c = compute_raman_fullbz(Ef, np.einsum("...ai,...ab,...bi->...i", Uf, D_comb_f, Uf), Rf, w_f_eV, GAMMA_16_EV)
    rs = sp_s["A1g_scr"].max() / sp_s["B1g"].max()
    rd = sp_d["A1g_scr"].max() / sp_d["B1g"].max()
    rc = sp_c["A1g_scr"].max() / sp_c["B1g"].max()
    film_ratios.append((rs, rd, rc))
    print(
        f"    {lbl:<22} mu={mu_v:.4f} eV, E_gam(M)={EgM:+6.1f} meV | "
        f"s_pm={rs:.3f} | cuprate-d={rd:.3f} | comb-B1g={rc:.3f}"
    )

assert film_ratios[2][0] / film_ratios[0][0] > 18.0
assert all(rd < 0.08 for _, rd, _ in film_ratios)
assert film_ratios[2][2] / film_ratios[0][2] > 8.0, "Combined B1g also tracks gamma Lifshitz activation"


# =============================================================================
# PART 4: PRESSURIZED BULK TRILAYER La4Ni3O10 (DUAL-MODEL VERIFICATION)
# =============================================================================
banner("PART 4: PRESSURIZED TRILAYER La4Ni3O10 — DUAL-MODEL M_z & RAMAN PREDICTIONS")

Nk3 = 240
k3 = (np.arange(Nk3) + 0.5) * np.pi / Nk3
KX3, KY3 = np.meshgrid(k3, k3, indexing="ij")
cx3, cy3, sx3, sy3 = np.cos(KX3), np.cos(KY3), np.sin(KX3), np.sin(KY3)
c2x3, c2y3, s2x3, s2y3 = np.cos(2 * KX3), np.cos(2 * KY3), np.sin(2 * KX3), np.sin(2 * KY3)
cxy3 = cx3 * cy3

inv_rt2 = 1.0 / np.sqrt(2.0)
P_mirror = np.array([
    [inv_rt2, 0, inv_rt2, 0, 0, 0],
    [0,       1, 0,       0, 0, 0],
    [0,       0, 0, inv_rt2, 0, inv_rt2],
    [0,       0, 0, 0,       1, 0],
    [inv_rt2, 0, -inv_rt2, 0, 0, 0],
    [0,       0, 0, inv_rt2, 0, -inv_rt2],
], dtype=float).T


def build_trilayer_model(which, mu=0.0):
    """Build trilayer H, vx, vy, R_A1g, R_B1g, R_B2g in basis (x1,x2,x3,z1,z2,z3)."""
    H = np.zeros((Nk3, Nk3, 6, 6))
    vx = np.zeros_like(H)
    vy = np.zeros_like(H)
    RA = np.zeros_like(H)
    RB1 = np.zeros_like(H)
    RB2 = np.zeros_like(H)
    mats = (H, vx, vy, RA, RB1, RB2)

    def d_t(e0, t1, t2, t3=0.0):
        h = e0 - mu + 2 * t1 * (cx3 + cy3) + 4 * t2 * cxy3 + 2 * t3 * (c2x3 + c2y3)
        hx = -2 * t1 * sx3 - 4 * t2 * sx3 * cy3 - 4 * t3 * s2x3
        hy = -2 * t1 * sy3 - 4 * t2 * cx3 * sy3 - 4 * t3 * s2y3
        hxx = -2 * t1 * cx3 - 4 * t2 * cxy3 - 8 * t3 * c2x3
        hyy = -2 * t1 * cy3 - 4 * t2 * cxy3 - 8 * t3 * c2y3
        hxy = 4 * t2 * sx3 * sy3
        return h, hx, hy, hxx + hyy, hxx - hyy, 2.0 * hxy

    def h_t(t1, t3=0.0):
        h = 2 * t1 * (cx3 - cy3) + 2 * t3 * (c2x3 - c2y3)
        hx = -2 * t1 * sx3 - 4 * t3 * s2x3
        hy = 2 * t1 * sy3 + 4 * t3 * s2y3
        hxx = -2 * t1 * cx3 - 8 * t3 * c2x3
        hyy = 2 * t1 * cy3 + 8 * t3 * c2y3
        return h, hx, hy, hxx + hyy, hxx - hyy, np.zeros_like(cx3)

    def st(vals, i, j):
        for M, v in zip(mats, vals):
            M[..., i, j] = v
            if i != j:
                M[..., j, i] = v

    if which == "CLY":
        st(d_t(0.867, -0.511, 0.065, -0.074), 0, 0)
        st(d_t(0.867, -0.511, 0.065, -0.074), 2, 2)
        st(d_t(1.094, -0.521, 0.069, -0.076), 1, 1)
        st(d_t(0.683, -0.143, -0.015, -0.017), 3, 3)
        st(d_t(0.683, -0.143, -0.015, -0.017), 5, 5)
        st(d_t(1.081, -0.168, -0.018, -0.018), 4, 4)
        st(h_t(0.274, 0.039), 0, 3)
        st(h_t(0.274, 0.039), 2, 5)
        st(h_t(0.298, 0.040), 1, 4)
        st(d_t(0.035 + mu, 0.0, 0.0, 0.0), 0, 1)
        st(d_t(0.035 + mu, 0.0, 0.0, 0.0), 1, 2)
        st(d_t(-0.738 + mu, 0.033, 0.0, 0.0), 3, 4)
        st(d_t(-0.738 + mu, 0.033, 0.0, 0.0), 4, 5)
        st(h_t(-0.057, 0.0), 0, 4)
        st(h_t(-0.057, 0.0), 1, 3)
        st(h_t(-0.057, 0.0), 1, 5)
        st(h_t(-0.057, 0.0), 2, 4)
        st(d_t(-0.078 + mu, 0.0, 0.0, 0.0), 3, 5)
    elif which == "YW":
        st(d_t(0.858, -0.507, 0.069), 0, 0)
        st(d_t(0.858, -0.507, 0.069), 2, 2)
        st(d_t(1.116, -0.507, 0.063), 1, 1)
        st(d_t(0.676, -0.146, 0.0), 3, 3)
        st(d_t(0.676, -0.146, 0.0), 5, 5)
        st(d_t(1.059, -0.158, 0.0), 4, 4)
        st(h_t(0.275), 0, 3)
        st(h_t(0.275), 2, 5)
        st(h_t(0.282), 1, 4)
        st(d_t(0.004 + mu, 0.0, 0.0), 0, 1)
        st(d_t(0.004 + mu, 0.0, 0.0), 1, 2)
        st(d_t(-0.684 + mu, 0.036, 0.0), 3, 4)
        st(d_t(-0.684 + mu, 0.036, 0.0), 4, 5)
        st(h_t(-0.039), 0, 4)
        st(h_t(-0.039), 1, 3)
        st(h_t(-0.039), 1, 5)
        st(h_t(-0.039), 2, 4)
        st(d_t(-0.087 + mu, 0.0, 0.0), 3, 5)
    else:
        raise ValueError(which)
    return H, vx, vy, RA, RB1, RB2


w3_meV = np.linspace(0.25, 16.0, 127)
w3_eV = w3_meV * 1e-3
Gam3_eV = 0.6e-3  # ~4.8 cm^-1
f1p = 2.0 * (cx3 + cy3)
f1m = 2.0 * (cx3 - cy3)

D3_adj = np.zeros((Nk3, Nk3, 6, 6))
D3_adj[..., 0, 1] = D3_adj[..., 1, 0] = D3_adj[..., 1, 2] = D3_adj[..., 2, 1] = 2.5e-3
D3_adj[..., 3, 4] = D3_adj[..., 4, 3] = D3_adj[..., 4, 5] = D3_adj[..., 5, 4] = 5.0e-3

D3_smfrg = np.zeros((Nk3, Nk3, 6, 6))
D3_smfrg[..., 4, 4] = 0.620
D3_smfrg[..., 3, 5] = D3_smfrg[..., 5, 3] = -0.440
D3_smfrg[..., 0, 0] = D3_smfrg[..., 2, 2] = -0.203 + 0.003 * f1p
D3_smfrg[..., 3, 3] = D3_smfrg[..., 5, 5] = -0.029 + 0.094 * f1p
D3_smfrg[..., 0, 3] = D3_smfrg[..., 3, 0] = D3_smfrg[..., 2, 5] = D3_smfrg[..., 5, 2] = -0.057 * f1m
D3_smfrg[..., 3, 4] = D3_smfrg[..., 4, 3] = D3_smfrg[..., 4, 5] = D3_smfrg[..., 5, 4] = -0.030

D3_dx2y2 = np.zeros((Nk3, Nk3, 6, 6))
D3_dx2y2[..., 0, 0] = D3_dx2y2[..., 1, 1] = D3_dx2y2[..., 2, 2] = 7.0e-3 * 0.5 * (cx3 - cy3)

D3_comb_b1g = np.zeros((Nk3, Nk3, 6, 6))
D3_comb_b1g[..., 0, 0] = D3_comb_b1g[..., 1, 1] = D3_comb_b1g[..., 2, 2] = 7.0e-3 * 0.5 * (cx3 - cy3)
D3_comb_b1g[..., 3, 3] = D3_comb_b1g[..., 4, 4] = D3_comb_b1g[..., 5, 5] = 16.0e-3 * 0.5 * (cx3 - cy3)

D3_dxy = np.zeros((Nk3, Nk3, 6, 6))
for i in range(6):
    D3_dxy[..., i, i] = 6.0e-3 * sx3 * sy3

for which, mlabel, tune_n in [
    ("CLY", "Chen-Luo-Yao (2402.07196 Table II, mu=0)", None),
    ("YW",  "Yang-Wang (2402.05447 Table I, nominal n=4/3)", 4.0 / 3.0),
]:
    H0, *_ = build_trilayer_model(which, mu=0.0)
    if tune_n is None:
        mu_use = 0.0
    else:
        ev0 = np.linalg.eigvalsh(H0)
        mu_use = brentq(lambda m: np.mean(np.sum(ev0 - m < 0, axis=-1)) * 2.0 / 3.0 - tune_n, -0.5, 0.5, xtol=1e-6)
    H3, vx3, vy3, RA3, RB1_3, RB2_3 = build_trilayer_model(which, mu=mu_use)

    H3_m = np.einsum("ba,...bc,cd->...ad", P_mirror, H3, P_mirror)
    off_blk = np.max(np.abs(H3_m[..., :4, 4:]))
    assert off_blk < 1e-15
    ev_e, Ue = np.linalg.eigh(H3_m[..., :4, :4])
    ev_o, Uo = np.linalg.eigh(H3_m[..., 4:, 4:])
    E3 = np.concatenate([ev_e, ev_o], axis=-1)
    U3_m = np.zeros((Nk3, Nk3, 6, 6))
    U3_m[..., :4, :4] = Ue
    U3_m[..., 4:, 4:] = Uo
    U3 = np.einsum("ab,...bc->...ac", P_mirror, U3_m)

    n_tri = np.mean(np.sum(E3 < 0, axis=-1)) * 2.0 / 3.0
    w3 = np.exp(-0.5 * (E3 / 0.015) ** 2) / (np.sqrt(2.0 * np.pi) * 0.015)
    dos3 = np.sum(np.mean(w3, axis=(0, 1)))

    w_in_bp = np.max(U3[..., 1, 4] ** 2 + U3[..., 4, 4] ** 2)
    Db_adj = np.einsum("...ai,...ab,...bi->...i", U3, D3_adj, U3)
    assert w_in_bp < 1e-30 and np.max(np.abs(Db_adj[..., 4])) < 1e-16

    dos_bp_pct = 100.0 * np.mean(w3[..., 4]) / dos3
    print(f"\n4.{1 if which=='CLY' else 2} Model: {mlabel}")
    print(
        f"    mu={mu_use:+.4f} eV, n={n_tri:.4f} e/Ni, max|H_even,odd|={off_blk:.2e} eV, "
        f"max w_inner(beta')={w_in_bp:.2e}, N_beta'(0)/N_tot(0)={dos_bp_pct:.2f}%"
    )

    R3_dia = {k: np.einsum("...ai,...ab,...bi->...i", U3, M, U3) for k, M in [("A1g", RA3), ("B1g", RB1_3), ("B2g", RB2_3)]}
    vx3B = np.einsum("...ai,...ab,...bj->...ij", U3, vx3, U3)
    vy3B = np.einsum("...ai,...ab,...bj->...ij", U3, vy3, U3)
    de3 = E3[..., :, None] - E3[..., None, :]
    m3 = ~np.eye(6, dtype=bool)
    den3 = np.where(m3, 2.0 / np.where(m3, de3, 1.0), 0.0)
    R3_IB = {
        "A1g": R3_dia["A1g"] + np.sum((vx3B**2 + vy3B**2) * den3, axis=-1),
        "B1g": R3_dia["B1g"] + np.sum((vx3B**2 - vy3B**2) * den3, axis=-1),
        "B2g": R3_dia["B2g"] + 2.0 * np.sum((vx3B * vy3B) * den3, axis=-1),
    }

    Db_sm = np.einsum("...ai,...ab,...bi->...i", U3, D3_smfrg, U3)
    max_sm = max(np.max(np.abs(Db_sm[..., b][np.abs(E3[..., b]) < 0.02])) for b in [0, 1, 2, 4])
    Db_sm *= 5.0e-3 / max_sm
    Db_d = np.einsum("...ai,...ab,...bi->...i", U3, D3_dx2y2, U3)
    Db_cb = np.einsum("...ai,...ab,...bi->...i", U3, D3_comb_b1g, U3)
    Db_xy = np.einsum("...ai,...ab,...bi->...i", U3, D3_dxy, U3)

    for vnm, Rd in [("MO_dia", R3_dia), ("IB_w0", R3_IB)]:
        print(f"    Full-BZ Raman ({vnm}):")
        print(f"      {'State':<12} {'B1g_pk':>7} {'Abare/B1':>9} {'Ascr/B1':>8} {'Ascr_pk':>8} {'B2g/B1g':>8} {'B2g_pk':>7}")
        rec = {}
        for st, Db in [("adj_s_pm", Db_adj), ("smfrg_s_pm", Db_sm), ("d_x2y2", Db_d), ("comb_B1g", Db_cb), ("d_xy", Db_xy)]:
            sp = compute_raman_fullbz(E3, Db, Rd, w3_eV, Gam3_eV)
            ib1, ib2 = int(np.argmax(sp["B1g"])), int(np.argmax(sp["B2g"]))
            iab, ias = int(np.argmax(sp["A1g_bare"])), int(np.argmax(sp["A1g_scr"]))
            b1m = sp["B1g"][ib1]
            rec[st] = (w3_meV[ib1], sp["A1g_scr"][ias] / b1m, sp["B2g"][ib2] / b1m, w3_meV[ib2])
            print(
                f"      {st:<12} {w3_meV[ib1]:7.2f} {sp['A1g_bare'][iab]/b1m:9.3f} {sp['A1g_scr'][ias]/b1m:8.3f} "
                f"{w3_meV[ias]:8.2f} {sp['B2g'][ib2]/b1m:8.3f} {w3_meV[ib2]:7.2f}"
            )
        if vnm == "MO_dia":
            assert rec["adj_s_pm"][1] > 0.65 and rec["smfrg_s_pm"][1] > 0.70
            assert rec["d_x2y2"][1] < 0.12
            assert rec["comb_B1g"][1] > 0.60, "Large-d_z2 combined B1g restores screened A1g in trilayer too"
        if vnm == "IB_w0":
            assert rec["smfrg_s_pm"][2] > 2.0 * rec["adj_s_pm"][2]
            assert rec["smfrg_s_pm"][3] > rec["smfrg_s_pm"][0]
            assert rec["comb_B1g"][3] < 0.45 * rec["comb_B1g"][0], "Nodal comb_B1g collapses IB B2g peak energy"

elapsed = time.perf_counter() - t0
banner(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s (zero warnings)")
