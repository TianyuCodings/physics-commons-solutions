#!/usr/bin/env python3
"""
Verification suite for PC-002064 (Revision Round 2 for issue #11692):
Order-parameter symmetry constraints for the A, B, and C phases of nonsymmorphic P6_3/mmc UPt3.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no external files, no network).
Verifies all analytical and numerical suites (Suites 1-6, including Suite 3B: full combined
Gamma + A + K (0001) multi-sheet tunneling spectrum audit) reported in SOLUTION.md and CHANGES.md
with explicit assertions, convergence checks, and parameter sensitivity sweeps.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import time
import numpy as np
from scipy.linalg import eigh, inv
from scipy.integrate import solve_bvp

t_start = time.time()

# Pauli matrices
s0 = np.eye(2, dtype=complex)
sx = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
sy = np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=complex)
sz = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
isy = 1.0j * sy

# P6_3/mmc (hcp) geometry (in-plane a = 1, c = 1 dimensionless lattice units)
e_vecs = np.array([
    [1.0, 0.0],
    [-0.5, np.sqrt(3.0) / 2.0],
    [-0.5, -np.sqrt(3.0) / 2.0],
])
r_vecs = np.array([
    [0.5, 1.0 / (2.0 * np.sqrt(3.0))],
    [-0.5, 1.0 / (2.0 * np.sqrt(3.0))],
    [0.0, -1.0 / np.sqrt(3.0)],
])
b1 = np.array([2.0 * np.pi, -2.0 * np.pi / np.sqrt(3.0)])
b2 = np.array([0.0, 4.0 * np.pi / np.sqrt(3.0)])

# Real-space primitive lattice vectors and Wyckoff 2c U positions
a1 = np.array([1.0, 0.0, 0.0])
a2 = np.array([0.5, np.sqrt(3.0) / 2.0, 0.0])
a3 = np.array([0.0, 0.0, 1.0])
A_lat = np.column_stack([a1, a2, a3])
A_inv = np.linalg.inv(A_lat)
pos1 = np.array([0.0, -1.0 / np.sqrt(3.0), -0.25])  # Wyckoff 2c sublattice 1
pos2 = -pos1                                         # Wyckoff 2c sublattice 2 (I-related)

# Physical constants for Tersoff-Hamann vacuum tunneling
HBAR = 1.054571817e-34
M_E = 9.1093837015e-31
EV_J = 1.602176634e-19
A_UPT3 = 5.764e-10


def eval_lattice_funcs(kx, ky):
    """Evaluate hexagonal lattice harmonics at scalar or array (kx, ky)."""
    xi_p = sum(2.0 * np.cos(kx * e[0] + ky * e[1]) for e in e_vecs)
    gz = sum(np.sin(kx * e[0] + ky * e[1]) for e in e_vecs)
    rx = sum(e[0] * np.sin(kx * e[0] + ky * e[1]) for e in e_vecs)
    ry = sum(e[1] * np.sin(kx * e[0] + ky * e[1]) for e in e_vecs)
    S = sum(np.exp(1.0j * (kx * r[0] + ky * r[1])) for r in r_vecs)
    fd1 = sum(np.cos(2.0 * np.arctan2(e[1], e[0])) * np.cos(kx * e[0] + ky * e[1]) for e in e_vecs)
    fd2 = sum(np.sin(2.0 * np.arctan2(e[1], e[0])) * np.cos(kx * e[0] + ky * e[1]) for e in e_vecs)
    W1 = (0.5 * np.exp(1.0j * (kx * r_vecs[0, 0] + ky * r_vecs[0, 1]))
          + 0.5 * np.exp(1.0j * (kx * r_vecs[1, 0] + ky * r_vecs[1, 1]))
          - np.exp(1.0j * (kx * r_vecs[2, 0] + ky * r_vecs[2, 1])))
    W2 = (np.sqrt(3.0) / 2.0) * (
        np.exp(1.0j * (kx * r_vecs[0, 0] + ky * r_vecs[0, 1]))
        - np.exp(1.0j * (kx * r_vecs[1, 0] + ky * r_vecs[1, 1]))
    )
    return xi_p, gz, rx, ry, S, fd1, fd2, W1, W2


def min_k_norm_1bz(kxs, kys):
    """Fold (kx, ky) into the 1st hexagonal BZ to obtain physical |k_parallel| in units of 1/a."""
    k2_min = np.full(len(kxs), 1e30)
    for n1 in (-2, -1, 0, 1, 2):
        for n2 in (-2, -1, 0, 1, 2):
            Gx = n1 * b1[0] + n2 * b2[0]
            Gy = n1 * b1[1] + n2 * b2[1]
            k2 = (kxs - Gx) ** 2 + (kys - Gy) ** 2
            k2_min = np.minimum(k2_min, k2)
    return np.sqrt(k2_min)


# ==============================================================================
# SUITE 1: EXACT P6_3/mmc SPACE-GROUP SYMMETRY, C_3v REDUCTION & PSEUDOSPIN
# ==============================================================================
print("=" * 78)
print("SUITE 1: P6_3/mmc (Wyckoff 2c) SYMMETRY, C_3v REDUCTION & BAND PROJECTION")
print("=" * 78)


def rot_z(ang):
    c, s = np.cos(ang), np.sin(ang)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def rot_axis_inplane(ang):
    c2, s2 = np.cos(2.0 * ang), np.sin(2.0 * ang)
    return np.array([[c2, s2, 0.0], [s2, -c2, 0.0], [0.0, 0.0, -1.0]])


def spin_su2(R):
    detR = np.linalg.det(R)
    Rp = detR * R
    tr = np.clip((np.trace(Rp) - 1.0) / 2.0, -1.0, 1.0)
    ang = np.arccos(tr)
    if ang < 1e-12:
        return s0.copy()
    if abs(ang - np.pi) < 1e-10:
        vals, vecs = np.linalg.eig(Rp)
        idx = np.argmin(np.abs(vals - 1.0))
        n = np.real(vecs[:, idx])
        n = n / np.linalg.norm(n)
    else:
        n = np.array([Rp[2, 1] - Rp[1, 2], Rp[0, 2] - Rp[2, 0], Rp[1, 0] - Rp[0, 1]]) / (2.0 * np.sin(ang))
    return np.cos(ang / 2.0) * s0 - 1.0j * np.sin(ang / 2.0) * (n[0] * sx + n[1] * sy + n[2] * sz)


def check_spacegroup_op(R, tau):
    sites = [pos1, pos2]
    perm = []
    shifts = []
    for p in sites:
        p_new = R @ p + tau
        matched = False
        for j, q in enumerate(sites):
            diff = A_inv @ (p_new - q)
            if np.max(np.abs(diff - np.round(diff))) < 1e-10:
                perm.append(j)
                shifts.append(p_new - q)
                matched = True
                break
        if not matched:
            return None, None
    return perm, shifts


tau_c = np.array([0.0, 0.0, 0.5])
candidates = [
    ("E",       np.eye(3),                              np.zeros(3)),
    ("2C6",     rot_z(np.pi / 3.0),                     tau_c),
    ("2C3",     rot_z(2.0 * np.pi / 3.0),               np.zeros(3)),
    ("C2",      rot_z(np.pi),                           tau_c),
    ("3C2'",    rot_axis_inplane(np.pi / 2.0),          tau_c),
    ("3C2''",   rot_axis_inplane(0.0),                  np.zeros(3)),
    ("I",       -np.eye(3),                             np.zeros(3)),
    ("2S3",     np.diag([1.0, 1.0, -1.0]) @ rot_z(2.0 * np.pi / 3.0), tau_c),
    ("2S6",     -rot_z(2.0 * np.pi / 3.0),              np.zeros(3)),
    ("sigma_h", np.diag([1.0, 1.0, -1.0]),              tau_c),
    ("3sig_d",  -rot_axis_inplane(0.0),                 np.zeros(3)),
    ("3sig_v",  -rot_axis_inplane(np.pi / 2.0),         tau_c),
]
exact_classes = []
for name, R, tau in candidates:
    perm, shifts = check_spacegroup_op(R, tau)
    assert perm is not None, f"Operation {name} failed Wyckoff 2c closure!"
    exact_classes.append((name, R, tau, perm, shifts))

char_ref = {
    "E2u": [2, -1, -1,  2,  0,  0, -2,  1,  1, -2,  0,  0],
    "E1g": [2,  1, -1, -2,  0,  0,  2,  1, -1, -2,  0,  0],
    "E1u": [2,  1, -1, -2,  0,  0, -2, -1,  1,  2,  0,  0],
    "B2u": [1, -1,  1, -1,  1, -1, -1,  1, -1,  1,  1, -1],
}


def build_Delta_pair(k, channel, eta1, eta2):
    kx, ky, kz = k
    _, _, rx, ry, _, fd1, fd2, W1, W2 = eval_lattice_funcs(kx, ky)
    if channel == "E2u_f":
        return np.sin(kz) * (eta1 * fd1 + eta2 * fd2) * np.kron(s0, sz @ isy)
    elif channel == "E2u_ss":
        return np.sin(kz) * (eta1 * rx - eta2 * ry) * np.kron(sz, isy)
    elif channel == "E2u_fd":
        Wp = eta1 * W1 + eta2 * W2
        Wm = eta1 * np.conj(W1) + eta2 * np.conj(W2)
        sp = sz @ isy
        return np.sin(0.5 * kz) * (
            np.kron(np.array([[0, 1], [0, 0]], dtype=complex), Wp * sp)
            + np.kron(np.array([[0, 0], [1, 0]], dtype=complex), Wm * sp)
        )
    elif channel == "E1g":
        return np.sin(kz) * (eta1 * rx + eta2 * ry) * np.kron(s0, isy)
    elif channel == "E1u":
        return (np.cos(kz) - 0.3) * (eta1 * rx + eta2 * ry) * np.kron(s0, sz @ isy)
    raise ValueError(channel)


test_ks = [np.array([1.23, 0.71, 0.94]), np.array([2.41, -0.53, 1.87]), np.array([-0.82, 1.65, 2.31])]
rep_mats = {ch: [] for ch in ["E2u_f", "E2u_ss", "E2u_fd", "E1g", "E1u"]}
max_fit_err = {ch: 0.0 for ch in rep_mats}

for name, R, tau, perm, shifts in exact_classes:
    Us = spin_su2(R)
    P_sub = s0 if perm == [0, 1] else sx
    Ug = np.kron(P_sub, Us)
    for ch in rep_mats:
        A_sys = []
        B_sys = []
        for k in test_ks:
            Rk = R @ k
            D1_k = build_Delta_pair(k, ch, 1.0, 0.0)
            D2_k = build_Delta_pair(k, ch, 0.0, 1.0)
            D1_Rk = build_Delta_pair(Rk, ch, 1.0, 0.0)
            D2_Rk = build_Delta_pair(Rk, ch, 0.0, 1.0)
            T1 = Ug @ D1_k @ Ug.T
            T2 = Ug @ D2_k @ Ug.T
            A_sys.append(np.column_stack([D1_Rk.ravel(), D2_Rk.ravel()]))
            B_sys.append(np.column_stack([T1.ravel(), T2.ravel()]))
        A_all = np.vstack(A_sys)
        B_all = np.vstack(B_sys)
        Dmat, _, _, _ = np.linalg.lstsq(A_all, B_all, rcond=None)
        err = np.linalg.norm(A_all @ Dmat - B_all) / np.linalg.norm(B_all)
        max_fit_err[ch] = max(max_fit_err[ch], err)
        rep_mats[ch].append(Dmat)

for ch, irrep in [("E2u_f", "E2u"), ("E2u_ss", "E2u"), ("E2u_fd", "E2u"), ("E1g", "E1g"), ("E1u", "E1u")]:
    chars = [np.trace(M).real for M in rep_mats[ch]]
    char_err = np.max(np.abs(np.array(chars) - np.array(char_ref[irrep])))
    print(f"  {ch:8s} ({irrep}): max_closure_err={max_fit_err[ch]:.2e}, max_char_err={char_err:.2e}, chars={[int(round(c)) for c in chars]}")
    assert max_fit_err[ch] < 1e-13 and char_err < 1e-13

align_ss = max(np.linalg.norm(rep_mats["E2u_f"][i] - rep_mats["E2u_ss"][i]) for i in range(12))
align_fd = max(np.linalg.norm(rep_mats["E2u_f"][i] - rep_mats["E2u_fd"][i]) for i in range(12))
print(f"  Partner-matrix alignment ||D(E2u_f) - D(E2u_ss)||_max = {align_ss:.2e}")
print(f"  Partner-matrix alignment ||D(E2u_f) - D(E2u_fd)||_max = {align_fd:.2e}")
assert align_ss < 1e-13 and align_fd < 1e-13

c6_perm = exact_classes[1][3]
I_perm = exact_classes[6][3]
c3v_indices = [0, 2, 10]
for idx in c3v_indices:
    assert exact_classes[idx][3] == [0, 1]
c3v_chars_e2u = [round(np.trace(rep_mats["E2u_ss"][i]).real) for i in c3v_indices]
c3v_chars_e1g = [round(np.trace(rep_mats["E1g"][i]).real) for i in c3v_indices]
print(f"  6_3 screw sublattice perm={c6_perm} (swaps 1<->2), Inversion I perm={I_perm} (swaps 1<->2)")
print(f"  (0001) C_3v chars (E, 2C3, 3sig_d): E2u|C3v = {c3v_chars_e2u}, E1g|C3v = {c3v_chars_e1g} (identical irrep E)")
assert c6_perm == [1, 0] and I_perm == [1, 0] and c3v_chars_e2u == c3v_chars_e1g == [2, -1, 0]

# Exact bulk PT Kramers band-basis projection at generic k = (2.8, 0.4, 1.1)
kx_g, ky_g, kz_g = 2.8, 0.4, 1.1
xi_p0, gz_u0, rx_u0, ry_u0, S_u0, fd1_u0, fd2_u0, _, _ = eval_lattice_funcs(kx_g, ky_g)
tp_t, alpha_t, tz_t = 0.4, 1.0, -2.0
xi_t = 2.0 * tz_t * np.cos(kz_g)
gz_t = alpha_t * gz_u0
ak_can = 2.0 * tp_t * np.cos(0.5 * kz_g) * S_u0
ak_t = tp_t * (1.0 + np.exp(-1.0j * kz_g)) * S_u0
Hn_k = (np.kron(s0, xi_t * s0) + np.kron(sz, gz_t * sz)
        + np.kron(np.array([[0, 1], [0, 0]]), ak_can * s0)
        + np.kron(np.array([[0, 0], [1, 0]]), np.conj(ak_can) * s0))
P_op = np.kron(sx, s0)
PT_op = np.kron(sx, isy)
ev_u, vec_u = eigh(Hn_k[np.ix_([0, 2], [0, 2])])
psi_p_up = np.zeros(4, dtype=complex); psi_p_up[[0, 2]] = vec_u[:, 1]
psi_p_dn = PT_op @ psi_p_up.conj()
psi_m_up = np.zeros(4, dtype=complex); psi_m_up[[0, 2]] = vec_u[:, 0]
psi_m_dn = PT_op @ psi_m_up.conj()
Up_k = np.column_stack([psi_p_up, psi_p_dn]); Up_mk = P_op @ Up_k
Um_k = np.column_stack([psi_m_up, psi_m_dn]); Um_mk = P_op @ Um_k
cos_th_ex = gz_t / np.hypot(gz_t, abs(ak_can))
for ch in ["E2u_f", "E2u_ss", "E2u_fd", "E1g"]:
    Dmat = build_Delta_pair(np.array([kx_g, ky_g, kz_g]), ch, 1.0, 1.0j)
    Mpp = Up_k.conj().T @ Dmat @ Up_mk.conj()
    Mmm = Um_k.conj().T @ Dmat @ Um_mk.conj()
    Xpp = Mpp @ (-isy); Xmm = Mmm @ (-isy)
    d_pp = [0.5 * np.trace(Xpp @ p) for p in [s0, sx, sy, sz]]
    d_mm = [0.5 * np.trace(Xmm @ p) for p in [s0, sx, sy, sz]]
    if ch.startswith("E2u"):
        assert abs(d_pp[0]) < 1e-14 and abs(d_pp[1]) < 1e-14 and abs(d_pp[2]) < 1e-14 and abs(d_pp[3]) > 1e-3
        rel_sign = (d_pp[3] / d_mm[3]).real
        print(f"  Band projection {ch:7s}: PURE pseudospin d_z (|d0,dx,dy|<1e-14), d_z(+)/d_z(-) = {rel_sign:+.4f}")
        if ch == "E2u_ss":
            ratio_intra = np.linalg.norm(Mpp) / np.sqrt(np.linalg.norm(Mpp)**2 + np.linalg.norm(Up_k.conj().T @ Dmat @ Um_mk.conj())**2)
            assert abs(ratio_intra - abs(cos_th_ex)) < 1e-14
            print(f"    Verified |intra|/sqrt(|intra|^2+|inter|^2) = {ratio_intra:.6f} == |cos(theta)| = {abs(cos_th_ex):.6f}")
    else:
        assert abs(d_pp[0]) > 1e-3 and max(abs(x) for x in d_pp[1:]) < 1e-14
        print(f"  Band projection {ch:7s}: PURE pseudospin singlet d_0 (|dx,dy,dz|<1e-14), d_0(+)/d_0(-) = {(d_pp[0]/d_mm[0]).real:+.4f}")


# ==============================================================================
# SHARED SURFACE GREEN'S FUNCTION (VECTORIZED SANCHO-RUBIO + SCALAR CROSS-CHECK)
# ==============================================================================
def _sr_scalar_single(kx, ky, t, tz, tp, alpha, mu, mode, D_val, lam_R=0.5, ell_R=1.0,
                      eta1=1.0, eta2=1.0j, hz=0.0, hx=0.0, omegas=None, eta=0.004, n_surf=4, D_f_val=0.0):
    xi_p0, gz_u, rx_u, ry_u, S_u, fd1, fd2, _, _ = eval_lattice_funcs(kx, ky)
    xi_p = t * xi_p0 - mu
    gz = alpha * gz_u
    H00_n = np.kron(s0, xi_p * s0 + hx * sx + hz * sz) + np.kron(sz, gz * sz)
    H00_n += tp * np.kron(np.array([[0, 1], [0, 0]]), S_u * s0) + tp * np.kron(np.array([[0, 0], [1, 0]]), np.conj(S_u) * s0)
    H01_n = np.kron(s0, tz * s0) + tp * np.kron(np.array([[0, 0], [1, 0]]), np.conj(S_u) * s0)
    H00_nm = np.kron(s0, xi_p * s0 + hx * sx + hz * sz) + np.kron(sz, (-gz) * sz)
    H00_nm += tp * np.kron(np.array([[0, 1], [0, 0]]), np.conj(S_u) * s0) + tp * np.kron(np.array([[0, 0], [1, 0]]), S_u * s0)
    H01_hole = -(np.kron(s0, tz * s0) + tp * np.kron(np.array([[0, 0], [1, 0]]), S_u * s0)).conj()
    H_Ru = sx * ry_u - sy * rx_u
    F = np.zeros((4, 4), dtype=complex)
    if mode == "f0":
        F = D_val * (eta1 * fd1 + eta2 * fd2) * np.kron(s0, sz @ isy)
    elif mode == "ss":
        F = D_val * (eta1 * rx_u - eta2 * ry_u) * np.kron(sz, isy)
    elif mode == "e1g":
        F = D_val * (eta1 * rx_u + eta2 * ry_u) * np.kron(s0, isy)
    elif mode == "hybrid_plus":
        F = (D_val * (eta1 * rx_u - eta2 * ry_u) * np.kron(sz, isy)
             + D_f_val * (eta1 * fd1 + eta2 * fd2) * np.kron(s0, sz @ isy))
    elif mode == "hybrid_minus":
        F = (D_val * (eta1 * rx_u - eta2 * ry_u) * np.kron(sz, isy)
             - D_f_val * (eta1 * fd1 + eta2 * fd2) * np.kron(s0, sz @ isy))
    H00 = np.block([[H00_n, np.zeros((4, 4))], [np.zeros((4, 4)), -H00_nm.T]])
    H01 = np.block([[H01_n, -0.5j * F], [(0.5j * F).conj().T, H01_hole]])
    Hlayers = []
    for n in range(n_surf):
        w1 = np.exp(-n / ell_R); w2 = np.exp(-(n + 0.5) / ell_R)
        P_R = np.diag([w1, w2])
        Hn = H00_n + lam_R * np.kron(P_R, H_Ru)
        Hnm = H00_nm + lam_R * np.kron(P_R, -H_Ru)
        Hlayers.append(np.block([[Hn, np.zeros((4, 4))], [np.zeros((4, 4)), -Hnm.T]]))
    I8 = np.eye(8, dtype=complex)
    ldos = np.zeros(len(omegas))
    for iw, w in enumerate(omegas):
        z = (w + 1.0j * eta) * I8
        eps_s = H00.copy(); eps = H00.copy(); al = H01.copy(); be = H01.conj().T.copy()
        for _ in range(20):
            g = inv(z - eps); ag = al @ g; bg = be @ g
            eps_s = eps_s + ag @ be; eps = eps + ag @ be + bg @ al
            al = ag @ al; be = bg @ be
            if np.max(np.abs(al)) < 1e-11:
                break
        G = inv(z - eps_s)
        for Hl in reversed(Hlayers):
            G = inv(z - Hl - H01 @ G @ H01.conj().T)
        ldos[iw] = -np.imag(G[0, 0] + G[1, 1]) / np.pi
    return ldos


def _sr_batch(kxs, kys, t, tz, tp, alpha, mu, mode, D_val, lam_R=0.5, ell_R=1.0,
              eta1=1.0, eta2=1.0j, hz=0.0, hx=0.0, omegas=None, eta=0.004, n_surf=4,
              D_f_val=0.0, k_weights=None, extra_weights=None):
    """Exact batched Sancho-Rubio multilayer surface LDOS over active k-points."""
    M = len(kxs)
    if M == 0:
        z_out = np.zeros(len(omegas))
        return (z_out, z_out.copy()) if extra_weights is not None else z_out
    if k_weights is None:
        k_weights = np.ones(M)
    xi_p0, gz_u, rx_u, ry_u, S_u, fd1, fd2, _, _ = eval_lattice_funcs(kxs, kys)
    xi_p = t * xi_p0 - mu
    gz = alpha * gz_u

    H00_n = np.zeros((M, 4, 4), dtype=complex)
    H00_nm = np.zeros((M, 4, 4), dtype=complex)
    H00_n[:, 0, 0] = xi_p + hz + gz; H00_n[:, 1, 1] = xi_p - hz - gz
    H00_n[:, 2, 2] = xi_p + hz - gz; H00_n[:, 3, 3] = xi_p - hz + gz
    H00_n[:, 0, 1] = hx; H00_n[:, 1, 0] = hx; H00_n[:, 2, 3] = hx; H00_n[:, 3, 2] = hx
    H00_n[:, 0, 2] = tp * S_u; H00_n[:, 1, 3] = tp * S_u
    H00_n[:, 2, 0] = tp * np.conj(S_u); H00_n[:, 3, 1] = tp * np.conj(S_u)

    H00_nm[:, 0, 0] = xi_p + hz - gz; H00_nm[:, 1, 1] = xi_p - hz + gz
    H00_nm[:, 2, 2] = xi_p + hz + gz; H00_nm[:, 3, 3] = xi_p - hz - gz
    H00_nm[:, 0, 1] = hx; H00_nm[:, 1, 0] = hx; H00_nm[:, 2, 3] = hx; H00_nm[:, 3, 2] = hx
    H00_nm[:, 0, 2] = tp * np.conj(S_u); H00_nm[:, 1, 3] = tp * np.conj(S_u)
    H00_nm[:, 2, 0] = tp * S_u; H00_nm[:, 3, 1] = tp * S_u

    H01_n = np.zeros((M, 4, 4), dtype=complex)
    for j in range(4):
        H01_n[:, j, j] = tz
    H01_n[:, 2, 0] = tp * np.conj(S_u)
    H01_n[:, 3, 1] = tp * np.conj(S_u)
    H01_hole = -H01_n.copy()

    F = np.zeros((M, 4, 4), dtype=complex)
    if mode == "f0":
        F = (D_val * (eta1 * fd1 + eta2 * fd2))[:, None, None] * np.kron(s0, sz @ isy)[None, :, :]
    elif mode == "ss":
        F = (D_val * (eta1 * rx_u - eta2 * ry_u))[:, None, None] * np.kron(sz, isy)[None, :, :]
    elif mode == "e1g":
        F = (D_val * (eta1 * rx_u + eta2 * ry_u))[:, None, None] * np.kron(s0, isy)[None, :, :]
    elif mode == "hybrid_plus":
        F = ((D_val * (eta1 * rx_u - eta2 * ry_u))[:, None, None] * np.kron(sz, isy)[None, :, :]
             + (D_f_val * (eta1 * fd1 + eta2 * fd2))[:, None, None] * np.kron(s0, sz @ isy)[None, :, :])
    elif mode == "hybrid_minus":
        F = ((D_val * (eta1 * rx_u - eta2 * ry_u))[:, None, None] * np.kron(sz, isy)[None, :, :]
             - (D_f_val * (eta1 * fd1 + eta2 * fd2))[:, None, None] * np.kron(s0, sz @ isy)[None, :, :])

    H00 = np.zeros((M, 8, 8), dtype=complex)
    H00[:, :4, :4] = H00_n
    H00[:, 4:, 4:] = -np.transpose(H00_nm, (0, 2, 1))

    H01 = np.zeros((M, 8, 8), dtype=complex)
    H01[:, :4, :4] = H01_n
    H01[:, 4:, 4:] = H01_hole
    H01[:, :4, 4:] = -0.5j * F
    H01[:, 4:, :4] = np.transpose((0.5j * F).conj(), (0, 2, 1))
    H01_dag = np.transpose(H01.conj(), (0, 2, 1))

    H_Ru = ry_u[:, None, None] * sx[None, :, :] - rx_u[:, None, None] * sy[None, :, :]
    Hlayers = []
    for n in range(n_surf):
        w1 = np.exp(-n / ell_R); w2 = np.exp(-(n + 0.5) / ell_R)
        Hn = H00_n.copy(); Hnm = H00_nm.copy()
        Hn[:, :2, :2] += (lam_R * w1) * H_Ru; Hn[:, 2:, 2:] += (lam_R * w2) * H_Ru
        Hnm[:, :2, :2] -= (lam_R * w1) * H_Ru; Hnm[:, 2:, 2:] -= (lam_R * w2) * H_Ru
        Hl = np.zeros((M, 8, 8), dtype=complex)
        Hl[:, :4, :4] = Hn
        Hl[:, 4:, 4:] = -np.transpose(Hnm, (0, 2, 1))
        Hlayers.append(Hl)

    I8 = np.eye(8, dtype=complex)[None, :, :]
    ldos_sum = np.zeros(len(omegas))
    ldos_sum_ex = np.zeros(len(omegas)) if extra_weights is not None else None
    for iw, w in enumerate(omegas):
        z = (w + 1.0j * eta) * I8
        eps_s = H00.copy(); eps = H00.copy(); al = H01.copy(); be = H01_dag.copy()
        for _ in range(20):
            g = np.linalg.inv(z - eps)
            ag = al @ g; bg = be @ g
            eps_s = eps_s + ag @ be
            eps = eps + ag @ be + bg @ al
            al = ag @ al; be = bg @ be
            if np.max(np.abs(al)) < 1e-11:
                break
        G = np.linalg.inv(z - eps_s)
        for Hl in reversed(Hlayers):
            G = np.linalg.inv(z - Hl - H01 @ G @ H01_dag)
        ldos_k = -np.imag(G[:, 0, 0] + G[:, 1, 1]) / np.pi
        ldos_sum[iw] = float(np.sum(k_weights * ldos_k))
        if extra_weights is not None:
            ldos_sum_ex[iw] = float(np.sum(extra_weights * ldos_k))
    return (ldos_sum, ldos_sum_ex) if extra_weights is not None else ldos_sum


_NORM_CACHE = {}


def bz_surface_ldos(t, tz, tp, alpha, mu, mode, D_val, lam_R, omegas, Nk=20, eta=0.004,
                    eta1=1.0, eta2=1.0j, hz=0.0, hx=0.0, D_f_val=0.0, return_norm=False,
                    return_all=False, use_th_k=False, zA=5.0, Phi_eV=4.5, also_th=False):
    u = (np.arange(Nk) + 0.5) / Nk; v = (np.arange(Nk) + 0.5) / Nk
    uu, vv = np.meshgrid(u, v, indexing="ij")
    kxs = (uu * b1[0] + vv * b2[0]).ravel()
    kys = (uu * b1[1] + vv * b2[1]).ravel()
    xi_p0, gz_u, _, _, S_u, _, _, _, _ = eval_lattice_funcs(kxs, kys)
    xi_p = t * xi_p0 - mu
    mask = np.abs(xi_p) <= 2.0 * abs(tz) + np.hypot(alpha * gz_u, 2.0 * abs(tp) * np.abs(S_u)) + 0.4
    kxa, kya = kxs[mask], kys[mask]
    kw_th = None
    if use_th_k or also_th:
        kap0 = np.sqrt(2.0 * M_E * Phi_eV * EV_J) / HBAR
        knorm = min_k_norm_1bz(kxa, kya) / A_UPT3
        kapk = np.sqrt(kap0 ** 2 + knorm ** 2)
        kw_th = np.exp(-2.0 * (kapk - kap0) * zA * 1e-10)
    kw = kw_th if use_th_k else np.ones(len(kxa))
    nkey = (t, tz, tp, alpha, mu, lam_R, Nk, eta, use_th_k, zA if use_th_k else 0.0, Phi_eV if use_th_k else 0.0)
    if also_th:
        tot, tot_th = _sr_batch(kxa, kya, t, tz, tp, alpha, mu, mode, D_val, lam_R=lam_R,
                                eta1=eta1, eta2=eta2, hz=hz, hx=hx, omegas=omegas, eta=eta,
                                D_f_val=D_f_val, k_weights=kw, extra_weights=kw_th)
        nkey_th = (t, tz, tp, alpha, mu, lam_R, Nk, eta, True, zA, Phi_eV)
        if nkey not in _NORM_CACHE or nkey_th not in _NORM_CACHE:
            n0, nth = _sr_batch(kxa, kya, t, tz, tp, alpha, mu, "norm", 0.0, lam_R=lam_R,
                                omegas=np.array([0.0]), eta=eta, k_weights=kw, extra_weights=kw_th)
            _NORM_CACHE[nkey] = n0[0]
            _NORM_CACHE[nkey_th] = nth[0]
        norm, norm_th = _NORM_CACHE[nkey], _NORM_CACHE[nkey_th]
        return (tot / norm, tot / (Nk * Nk), norm / (Nk * Nk)), (tot_th / norm_th, tot_th / (Nk * Nk), norm_th / (Nk * Nk))
    tot = _sr_batch(kxa, kya, t, tz, tp, alpha, mu, mode, D_val, lam_R=lam_R,
                    eta1=eta1, eta2=eta2, hz=hz, hx=hx, omegas=omegas, eta=eta,
                    D_f_val=D_f_val, k_weights=kw)
    if nkey not in _NORM_CACHE:
        _NORM_CACHE[nkey] = _sr_batch(kxa, kya, t, tz, tp, alpha, mu, "norm", 0.0, lam_R=lam_R,
                                      omegas=np.array([0.0]), eta=eta, k_weights=kw)[0]
    norm = _NORM_CACHE[nkey]
    spec = tot / norm
    if return_all:
        return spec, tot / (Nk * Nk), norm / (Nk * Nk)
    return (spec, norm) if return_norm else spec


# Cross-check batched vs scalar Sancho-Rubio to machine precision:
_w_chk = np.array([0.0, 0.015, 0.03])
_sc = _sr_scalar_single(2.8, 0.4, 1.0, 4.0, 1.0, 2.0, 10.0, "hybrid_plus", 0.06, lam_R=0.5, hz=0.015, hx=0.02, omegas=_w_chk, D_f_val=0.06)
_ba = _sr_batch(np.array([2.8]), np.array([0.4]), 1.0, 4.0, 1.0, 2.0, 10.0, "hybrid_plus", 0.06, lam_R=0.5, hz=0.015, hx=0.02, omegas=_w_chk, D_f_val=0.06)
assert np.max(np.abs(_sc - _ba)) < 1e-12


# ==============================================================================
# SUITE 2: STAGGERED SINGLET E2u — IDEALIZED t'=0 ALGEBRA & BREAKDOWN AUDIT
# (WITHDRAWING MECHANISM 1 AS A REFUTATION OF THE (0001) STM ARGUMENT)
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 2: STAGGERED SINGLET E2u — IDEALIZED t'=0 LIMIT & REALISTIC BREAKDOWN")
print("=" * 78)

Gamma_p = np.kron(sx, np.kron(s0, sy))
Gamma_m = np.kron(sx, np.kron(sz, sy))

phi_ss = np.angle(rx_u0 - 1.0j * ry_u0)
U_phi = np.diag([np.exp(0.5j * phi_ss)] * 4 + [np.exp(-0.5j * phi_ss)] * 4)
H_xi_8 = (2.0 * np.cos(kz_g) - 0.5) * np.kron(sz, np.kron(s0, s0))
H_KM_8 = 1.3 * gz_u0 * np.kron(s0, np.kron(sz, sz))
P_R_ml = np.diag([1.0, 0.6065])
H_R_8 = np.block([
    [0.9 * np.kron(P_R_ml, sx * ry_u0 - sy * rx_u0), np.zeros((4, 4))],
    [np.zeros((4, 4)), 0.9 * np.kron(P_R_ml, sx * ry_u0 + sy * rx_u0)],
])
H_int_e = np.kron(np.array([[0, 1], [0, 0]]), ak_t * s0) + np.kron(np.array([[0, 0], [1, 0]]), np.conj(ak_t) * s0)
H_inter_8 = np.block([[H_int_e, np.zeros((4, 4))], [np.zeros((4, 4)), -H_int_e]])
D_ss_8raw = 0.2 * np.sin(kz_g) * (rx_u0 - 1.0j * ry_u0) * np.kron(sz, isy)
H_Dss_8 = U_phi.conj().T @ np.block([[np.zeros((4, 4)), D_ss_8raw], [D_ss_8raw.conj().T, np.zeros((4, 4))]]) @ U_phi
D_f_8raw = 0.2 * np.sin(kz_g) * (fd1_u0 + 1.0j * fd2_u0) * np.kron(s0, sz @ isy)
H_Df_8 = U_phi.conj().T @ np.block([[np.zeros((4, 4)), D_f_8raw], [D_f_8raw.conj().T, np.zeros((4, 4))]]) @ U_phi

for lbl, M in [("H_xi", H_xi_8), ("H_KM (tau_0 sz sz)", H_KM_8), ("H_Rashba (multilayer)", H_R_8),
               ("H_Delta_ss (rotated)", H_Dss_8), ("H_inter (tp a_k)", H_inter_8), ("H_Delta_f (in ss gauge)", H_Df_8)]:
    ac_p = np.linalg.norm(Gamma_p @ M + M @ Gamma_p)
    ac_m = np.linalg.norm(Gamma_m @ M + M @ Gamma_m)
    co_m = np.linalg.norm(Gamma_m @ M - M @ Gamma_m)
    print(f"  {lbl:24s} | ||{{G+,M}}||={ac_p:.2e} | ||{{G-,M}}||={ac_m:.2e} | ||[G-,M]||={co_m:.2e}")
    if "Delta_f" in lbl:
        assert ac_m > 0.2
    elif "inter" in lbl:
        assert ac_p < 1e-14 and co_m < 1e-14 and ac_m > 1.0
    else:
        assert ac_p < 1e-14 and ac_m < 1e-14


def compute_1d_windings(kx, ky, tz, alpha, D_ss, lam_R, Nkz=400):
    xi_p, gz_u, rx_u, ry_u, _, _, _, _, _ = eval_lattice_funcs(kx, ky)
    gz = alpha * gz_u
    mag = np.hypot(rx_u, ry_u)
    H_Re = lam_R * np.kron(s0, sx * ry_u - sy * rx_u)
    H_Rh = lam_R * np.kron(s0, sx * ry_u + sy * rx_u)
    kzs = np.linspace(0.0, 2.0 * np.pi, Nkz, endpoint=False)
    dk = 2.0 * np.pi / Nkz
    Wp = 0.0j; Wm = 0.0j
    for kz in kzs:
        xi = 2.0 * tz * np.cos(kz)
        dxi = -2.0 * tz * np.sin(kz)
        He = np.kron(s0, xi * s0) + np.kron(sz, gz * sz) + H_Re
        Hh = -np.kron(s0, xi * s0) + np.kron(sz, gz * sz) + H_Rh
        dHe = np.kron(s0, dxi * s0); dHh = -dHe
        D = D_ss * np.sin(kz) * mag * np.kron(sz, isy)
        dD = D_ss * np.cos(kz) * mag * np.kron(sz, isy)
        H = np.block([[He, D], [D.conj().T, Hh]])
        dH = np.block([[dHe, dD], [dD.conj().T, dHh]])
        Hd = inv(H) @ dH
        Wp += np.trace(Gamma_p @ Hd) * dk
        Wm += np.trace(Gamma_m @ Hd) * dk
    return (Wp / (4.0j * np.pi)).real, (Wm / (4.0j * np.pi)).real


for Nkz_w in [400, 800]:
    Wp_v, Wm_v = compute_1d_windings(kx_g, ky_g, -2.0, 1.3, 0.2, 0.9, Nkz=Nkz_w)
    print(f"  1D windings (tp=0, alpha=1.3, lam_R=0.9, Nkz={Nkz_w}): W_+ = {Wp_v:+.8f}, W_- = {Wm_v:+.8f}")
    assert abs(Wp_v) < 1e-10 and abs(Wm_v + 4.0) < 1e-8


def exact_1d_zero_mode(eps0, tz, D_abs):
    a_p = abs(tz) + 0.5 * D_abs; a_m = abs(tz) - 0.5 * D_abs
    sgn = np.sign(tz)
    sq = 1.0j * np.sqrt(4.0 * a_p * a_m - eps0**2)
    z1 = (-eps0 + sq) / (2.0 * sgn * a_p)
    z2 = (-eps0 - sq) / (2.0 * sgn * a_p)
    Sn = (abs(z1)**2 / (1.0 - abs(z1)**2) + abs(z2)**2 / (1.0 - abs(z2)**2)
          - 2.0 * np.real(z1 * np.conj(z2) / (1.0 - z1 * np.conj(z2))))
    return z1, z2, 1.0 / np.sqrt(Sn)


def analytic_pert_E_zbs(kx, ky, tz, tp, alpha, D_ss):
    _, gz_u, rx_u, ry_u, S_u, _, _, _, _ = eval_lattice_funcs(kx, ky)
    D_eff = D_ss * np.hypot(rx_u, ry_u)
    z1a, z1b, C1 = exact_1d_zero_mode(+alpha * gz_u, tz, D_eff)
    z2a, z2b, C2 = exact_1d_zero_mode(-alpha * gz_u, tz, D_eff)
    def gs(a, b, ex=0):
        return (a**(1 + ex)) * b / (1.0 - a * b)
    ov0 = C1 * C2 * (gs(np.conj(z1a), z2a) - gs(np.conj(z1a), z2b) - gs(np.conj(z1b), z2a) + gs(np.conj(z1b), z2b))
    ov1 = C1 * C2 * (gs(np.conj(z1a), z2a, 1) - gs(np.conj(z1a), z2b, 1) - gs(np.conj(z1b), z2a, 1) + gs(np.conj(z1b), z2b, 1))
    return abs(tp * S_u * (ov0 + ov1)), D_eff


def build_and_diag_slab(kx, ky, t, tz, tp, alpha, mu, mode, D_val, lam_R=0.0, ell_R=1.0,
                        hz=0.0, hx=0.0, Nz=90, e_cut=0.25, D_f_val=0.0):
    xi_p0, gz_u, rx_u, ry_u, S_u, fd1, fd2, _, _ = eval_lattice_funcs(kx, ky)
    xi_p = t * xi_p0 - mu
    gz = alpha * gz_u
    H00_n = np.kron(s0, xi_p * s0 + hx * sx + hz * sz) + np.kron(sz, gz * sz)
    H00_n += tp * np.kron(np.array([[0, 1], [0, 0]]), S_u * s0) + tp * np.kron(np.array([[0, 0], [1, 0]]), np.conj(S_u) * s0)
    H01_n = np.kron(s0, tz * s0) + tp * np.kron(np.array([[0, 0], [1, 0]]), np.conj(S_u) * s0)
    H00_nm = np.kron(s0, xi_p * s0 + hx * sx + hz * sz) + np.kron(sz, (-gz) * sz)
    H00_nm += tp * np.kron(np.array([[0, 1], [0, 0]]), np.conj(S_u) * s0) + tp * np.kron(np.array([[0, 0], [1, 0]]), S_u * s0)
    H01_hole = -(np.kron(s0, tz * s0) + tp * np.kron(np.array([[0, 0], [1, 0]]), S_u * s0)).conj()
    H_Ru = sx * ry_u - sy * rx_u
    if mode == "ss":
        F = D_val * (rx_u - 1.0j * ry_u) * np.kron(sz, isy)
    elif mode == "f0":
        F = D_val * (fd1 + 1.0j * fd2) * np.kron(s0, sz @ isy)
    elif mode == "e1g":
        F = D_val * (rx_u + 1.0j * ry_u) * np.kron(s0, isy)
    elif mode == "hybrid_plus":
        F = D_val * (rx_u - 1.0j * ry_u) * np.kron(sz, isy) + D_f_val * (fd1 + 1.0j * fd2) * np.kron(s0, sz @ isy)
    elif mode == "hybrid_minus":
        F = D_val * (rx_u - 1.0j * ry_u) * np.kron(sz, isy) - D_f_val * (fd1 + 1.0j * fd2) * np.kron(s0, sz @ isy)
    H01 = np.block([[H01_n, -0.5j * F], [(0.5j * F).conj().T, H01_hole]])
    H = np.zeros((8 * Nz, 8 * Nz), dtype=complex)
    V_bot = np.diag([5.0, 3.0, 7.0, 2.0, -5.0, -3.0, -7.0, -2.0])
    for n in range(Nz):
        w1 = np.exp(-n / ell_R) if (lam_R > 0 and n < 12) else 0.0
        w2 = np.exp(-(n + 0.5) / ell_R) if (lam_R > 0 and n < 12) else 0.0
        P_R = np.diag([w1, w2])
        Hn = H00_n + lam_R * np.kron(P_R, H_Ru)
        Hnm = H00_nm + lam_R * np.kron(P_R, -H_Ru)
        Hloc = np.block([[Hn, np.zeros((4, 4))], [np.zeros((4, 4)), -Hnm.T]])
        if n == Nz - 1:
            Hloc = Hloc + V_bot
        H[8 * n:8 * (n + 1), 8 * n:8 * (n + 1)] = Hloc
        if n + 1 < Nz:
            H[8 * n:8 * (n + 1), 8 * (n + 1):8 * (n + 2)] = H01
            H[8 * (n + 1):8 * (n + 2), 8 * n:8 * (n + 1)] = H01.conj().T
    evals, evecs = eigh(H)
    n_top = 8 * (Nz // 3)
    return [float(ev) for i, ev in enumerate(evals)
            if -1e-10 <= ev < e_cut and np.sum(np.abs(evecs[:n_top, i])**2) > 0.70]


def bulk_gap_1d(kx, ky, t, tz, tp, alpha, mu, mode, D_val, D_f_val=0.0):
    xi_p0, gz_u, rx_u, ry_u, S_u, fd1, fd2, _, _ = eval_lattice_funcs(kx, ky)
    xi_p = t * xi_p0 - mu
    gz = alpha * gz_u
    kzs = np.linspace(0.0, 2.0 * np.pi, 241, endpoint=False)
    emin = 1e9
    for kz in kzs:
        xi = xi_p + 2.0 * tz * np.cos(kz)
        ak = tp * (1.0 + np.exp(-1.0j * kz)) * S_u
        He = (np.kron(s0, xi * s0) + np.kron(sz, gz * sz)
              + np.kron(np.array([[0, 1], [0, 0]]), ak * s0) + np.kron(np.array([[0, 0], [1, 0]]), np.conj(ak) * s0))
        Hm = (np.kron(s0, xi * s0) + np.kron(sz, (-gz) * sz)
              + np.kron(np.array([[0, 1], [0, 0]]), np.conj(ak) * s0) + np.kron(np.array([[0, 0], [1, 0]]), ak * s0))
        if mode == "ss":
            D = D_val * np.sin(kz) * (rx_u - 1.0j * ry_u) * np.kron(sz, isy)
        elif mode == "f0":
            D = D_val * np.sin(kz) * (fd1 + 1.0j * fd2) * np.kron(s0, sz @ isy)
        elif mode == "e1g":
            D = D_val * np.sin(kz) * (rx_u + 1.0j * ry_u) * np.kron(s0, isy)
        elif mode == "hybrid_plus":
            D = np.sin(kz) * (D_val * (rx_u - 1.0j * ry_u) * np.kron(sz, isy) + D_f_val * (fd1 + 1.0j * fd2) * np.kron(s0, sz @ isy))
        elif mode == "hybrid_minus":
            D = np.sin(kz) * (D_val * (rx_u - 1.0j * ry_u) * np.kron(sz, isy) - D_f_val * (fd1 + 1.0j * fd2) * np.kron(s0, sz @ isy))
        H = np.block([[He, D], [D.conj().T, -Hm.T]])
        emin = min(emin, float(np.min(np.abs(np.linalg.eigvalsh(H)))))
    return emin


print("  Small-t' perturbation theory vs Nz=100 slab (lam_R=0, k=(2.8,0.4)):")
for a_v in [0.5, 1.0, 1.5]:
    E_an, _ = analytic_pert_E_zbs(kx_g, ky_g, -2.0, 0.02, a_v, 0.20)
    E_sl = build_and_diag_slab(kx_g, ky_g, 1.0, -2.0, 0.02, a_v, xi_p0, "ss", 0.20, lam_R=0.0, Nz=100)[0]
    rel = abs(E_an - E_sl) / E_sl
    print(f"    alpha={a_v:.1f}, tp=0.02 | E_analytic={E_an:.6f}, E_slab={E_sl:.6f}, rel_err={rel:.4e}")
    assert rel < 5e-3

print("  Single-k test at k=(2.8,0.4), lam_R=1.0, ell_R=1.0c (ALL positive surface levels!):")
for m_lbl, mode_k, df_v in [
    ("f-wave triplet E2u",       "f0",           0.0),
    ("staggered singlet E2u",    "ss",           0.0),
    ("hybrid E2u (ss + f0)",     "hybrid_plus",  0.20),
    ("hybrid E2u (ss - f0)",     "hybrid_minus", 0.20),
    ("uniform singlet E1g",      "e1g",          0.0),
]:
    for a_v, tp_v in [(1.0, 0.0), (1.0, 0.1), (1.5, 0.4)]:
        bg = bulk_gap_1d(kx_g, ky_g, 1.0, -2.0, tp_v, a_v, xi_p0, mode_k, 0.20, D_f_val=df_v)
        st = build_and_diag_slab(kx_g, ky_g, 1.0, -2.0, tp_v, a_v, xi_p0, mode_k, 0.20, lam_R=1.0, ell_R=1.0, Nz=90, e_cut=bg * 0.99, D_f_val=df_v)
        ratios = [round(e / bg, 5) for e in st[:4]]
        print(f"    {m_lbl:22s} (alpha={a_v:.1f}, tp={tp_v:.1f}) | bg={bg:.4f} | ALL E/bg = {ratios}")
        if mode_k == "ss" and tp_v == 0.0:
            assert max(ratios) < 5e-4
        if mode_k == "ss" and a_v == 1.0 and tp_v == 0.1:
            assert abs(ratios[0] - 0.02794) < 1e-3 and ratios[1] > 0.12
        if mode_k == "ss" and a_v == 1.5 and tp_v == 0.4:
            assert abs(ratios[0] - 0.07561) < 1e-3 and ratios[1] > 0.35
        if mode_k.startswith("hybrid"):
            assert min(ratios) > 0.22 and max(ratios) < 0.78

# Full 2D-BZ-integrated multi-layer Sancho-Rubio breakdown audit on Gamma-FS and A-FS
# (cache results for reuse in Suite 3B!)
print("  Full 2D-BZ surface LDOS on heavy Gamma-FS (1,4,1,2,10) and A-FS (1,-4,1,2,12), D=0.06:")
oms_g_fine = np.linspace(0.0, 0.06, 25)    # step 0.0025
oms_g_coarse = np.linspace(0.0, 0.06, 13)  # step 0.005
s3b_cache = {}
s3b_th = {}
for sh_lbl, sh_key, pars, Nk_list in [
    ("Gamma-FS", "G_mod", (1.0,  4.0, 1.0, 2.0, 10.0), [24, 36]),
    ("A-FS",     "A_pub", (1.0, -4.0, 1.0, 2.0, 12.0), [24]),
]:
    for mk in ["ss", "e1g", "f0"]:
        for lr in [0.0, 0.5, 1.0]:
            for Nk in Nk_list:
                if Nk == 36 and (mk == "f0" or lr == 0.5):
                    continue
                if Nk == 24 and lr == 1.0 and mk in ("f0", "e1g"):
                    (sp, raw, nrm), th_res = bz_surface_ldos(*pars, mk, 0.06, lr, oms_g_fine, Nk=Nk, also_th=True)
                    s3b_cache[(sh_key, mk, lr)] = (sp, raw, nrm)
                    s3b_th[(sh_key, mk, lr)] = th_res
                else:
                    sp, raw, nrm = bz_surface_ldos(*pars, mk, 0.06, lr, oms_g_fine, Nk=Nk, return_all=True)
                    if Nk == 24:
                        s3b_cache[(sh_key, mk, lr)] = (sp, raw, nrm)
                ip = int(np.argmax(sp))
                extra = ""
                if sh_lbl == "Gamma-FS" and mk == "ss" and lr == 1.0 and Nk == 24:
                    spc = bz_surface_ldos(*pars, mk, 0.06, lr, oms_g_coarse, Nk=Nk)
                    extra = f" (coarse dw=0.005 peak @ {oms_g_coarse[int(np.argmax(spc))]:.3f})"
                print(f"    {sh_lbl:8s} {mk:3s} lr={lr:.1f} Nk={Nk:2d} | rho(0)/rho_N={sp[0]:6.3f} | max={sp[ip]:6.3f} @ w={oms_g_fine[ip]:.4f}{extra}")
                if sh_lbl == "Gamma-FS" and mk == "ss" and lr == 0.0:
                    assert 3.5 < sp[0] < 3.8
                if sh_lbl == "Gamma-FS" and mk == "ss" and lr == 1.0:
                    assert sp[0] < 0.95 and oms_g_fine[ip] >= 0.015
                if sh_lbl == "Gamma-FS" and mk == "e1g":
                    assert sp[0] > 15.5 and ip == 0
                if sh_lbl == "A-FS" and mk == "ss":
                    assert sp[0] < 1.25
                if sh_lbl == "A-FS" and mk == "e1g":
                    assert sp[0] > 6.0 and ip == 0


# Bulk Gor'kov pair-susceptibility overlap chi_{f,ss} / sqrt(chi_ff * chi_ss)
def gorkov_pair_corr(t, tz, tp, alpha, mu, Nk=48, Nkz=96, beta_sm=12.0):
    u = (np.arange(Nk) + 0.5) / Nk; v = (np.arange(Nk) + 0.5) / Nk
    uu, vv = np.meshgrid(u, v, indexing="ij")
    kx_a = uu * b1[0] + vv * b2[0]; ky_a = uu * b1[1] + vv * b2[1]
    kzs = (np.arange(Nkz) + 0.5) / Nkz * 2.0 * np.pi
    xi2d = sum(2.0 * t * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs) - mu
    gz0 = sum(alpha * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    S_k = sum(np.exp(1.0j * (kx_a * r[0] + ky_a * r[1])) for r in r_vecs)
    rx = sum(e[0] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    ry = sum(e[1] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    fd1 = sum(np.cos(2.0 * np.arctan2(e[1], e[0])) * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    fd2 = sum(np.sin(2.0 * np.arctan2(e[1], e[0])) * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    O = np.zeros((2, 2), dtype=complex)
    dp = 0.0; dm = 0.0
    for kz in kzs:
        xi = xi2d + 2.0 * tz * np.cos(kz)
        ak = tp * (1.0 + np.exp(-1.0j * kz)) * S_k
        h = np.sqrt(gz0**2 + np.abs(ak)**2 + 1e-30)
        cos_th = gz0 / h
        pf = np.sin(kz) * (fd1 + 1.0j * fd2)
        pss = cos_th * np.sin(kz) * (rx - 1.0j * ry)
        for sgn, s_ss in [(+1, +1), (-1, -1)]:
            E = xi + sgn * h
            x = np.clip(0.5 * beta_sm * E, -30.0, 30.0)
            w = 0.25 * beta_sm / (np.cosh(x)**2)
            if sgn == 1: dp += float(np.sum(w))
            else: dm += float(np.sum(w))
            vec = [pf, s_ss * pss]
            for i in range(2):
                for j in range(2):
                    O[i, j] += np.sum(w * np.conj(vec[i]) * vec[j])
    corr = O[0, 1] / np.sqrt(abs(O[0, 0] * O[1, 1]))
    return dp / (dp + dm), dm / (dp + dm), corr.real


print("  Bulk logarithmic Gor'kov susceptibility overlap chi_{f,ss}/sqrt(chi_ff chi_ss):")
for fs_lbl, pars in [
    ("Gamma-FS (mu=10, a=2)",        (1.0,  4.0, 1.0, 2.0, 10.0)),
    ("A-FS (Yanase pub a=2)",        (1.0, -4.0, 1.0, 2.0, 12.0)),
    ("K-FS (Yanase pub a=0.2)",      (1.0, -1.0, 0.4, 0.2, -5.2)),
    ("K-FS (strong SOC a=1.2)",      (1.0, -1.0, 0.4, 1.2, -5.2)),
]:
    fp, fm, c_fss = gorkov_pair_corr(*pars)
    print(f"    {fs_lbl:24s} | DOS(+/-)=({fp:.3f},{fm:.3f}) | corr(f,ss) = {c_fss:+.4f}")
    assert abs(c_fss) > 0.55


# ==============================================================================
# SUITE 3A: ISOLATED K-VALLEY RASHBA-NULL + ISING PROTECTION FOR E2u
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 3A: ISOLATED K-VALLEY RASHBA-NULL + ISING PROTECTION FOR E2u")
print("=" * 78)

K_pt = np.array([4.0 * np.pi / 3.0, 0.0])
_, gz_K, rx_K, ry_K, S_K, fd1_K, fd2_K, _, _ = eval_lattice_funcs(K_pt[0], K_pt[1])
print(f"  Exact K-point values: |gz(K)|={abs(gz_K):.6f} (3sqrt(3)/2={1.5*np.sqrt(3):.6f}), |gR(K)|={np.hypot(rx_K,ry_K):.2e}, |S(K)|={abs(S_K):.2e}")
assert abs(abs(gz_K) - 1.5 * np.sqrt(3.0)) < 1e-14 and np.hypot(rx_K, ry_K) < 1e-14 and abs(S_K) < 1e-14

oms_k = np.linspace(0.0, 0.10, 21)
sym_f0_lr0 = bz_surface_ldos(1.0, 1.0, 0.0, 0.0, 0.3, "f0", 0.05, 0.0, oms_k, Nk=14)
sym_f0_lr5 = bz_surface_ldos(1.0, 1.0, 0.0, 0.0, 0.3, "f0", 0.05, 0.5, oms_k, Nk=14)
sym_e1g_lr5 = bz_surface_ldos(1.0, 1.0, 0.0, 0.0, 0.3, "e1g", 0.05, 0.5, oms_k, Nk=14)
print(f"  Symmorphic control (Bisset model): f0(lr=0) rho(0)={sym_f0_lr0[0]:.3f} -> f0(lr=0.5) rho(0)={sym_f0_lr5[0]:.3f} (DESTROYED); E1g(lr=0.5) rho(0)={sym_e1g_lr5[0]:.3f}")
assert sym_f0_lr0[0] > 2.0 and sym_f0_lr5[0] < 1.15 and sym_e1g_lr5[0] > 3.0

mu_ctrl_02 = -5.2 + 0.2 * abs(gz_K)
mu_ctrl_12 = -5.2 + 1.2 * abs(gz_K)
print(f"  Yanase & Shiozaki (2017) published K-FS (alpha=0.2, mu=-5.2) vs matched alpha=0 control (mu={mu_ctrl_02:.4f}):")
for lbl, a_v, mu_v, mk, lr in [
    ("K-FS pub f0  (a=0.2, lr=0.0)", 0.2, -5.2,       "f0",  0.0),
    ("K-FS pub f0  (a=0.2, lr=0.5)", 0.2, -5.2,       "f0",  0.5),
    ("K-FS pub f0  (a=0.2, lr=1.0)", 0.2, -5.2,       "f0",  1.0),
    ("K-FS pub e1g (a=0.2, lr=0.5)", 0.2, -5.2,       "e1g", 0.5),
    ("Matched a=0 f0  (lr=0.0)",     0.0, mu_ctrl_02, "f0",  0.0),
    ("Matched a=0 f0  (lr=0.5)",     0.0, mu_ctrl_02, "f0",  0.5),
    ("Matched a=0 f0  (lr=1.0)",     0.0, mu_ctrl_02, "f0",  1.0),
    ("Matched a=0 e1g (lr=0.5)",     0.0, mu_ctrl_02, "e1g", 0.5),
]:
    sp, nrm = bz_surface_ldos(1.0, -1.0, 0.4, a_v, mu_v, mk, 0.05, lr, oms_k, Nk=24, return_norm=True)
    ip = int(np.argmax(sp))
    print(f"    {lbl:32s} (norm={nrm:6.2f}) | rho(0)/rho_N={sp[0]:6.3f} | max={sp[ip]:6.3f} @ w={oms_k[ip]:.3f}")
    if lbl == "K-FS pub f0  (a=0.2, lr=0.5)":
        assert ip == 0 and sp[0] > 2.0
    if lbl == "Matched a=0 f0  (lr=0.0)":
        assert ip == 0 and sp[0] > 5.0
    if lbl == "Matched a=0 f0  (lr=0.5)":
        assert sp[0] < 1.15 and oms_k[ip] > 0.0
    if lbl == "Matched a=0 e1g (lr=0.5)":
        assert ip == 0 and sp[0] > 2.8

print(f"  Stronger-SOC K-FS (alpha=0.6, 1.2, mu=-5.2) vs matched alpha=0 control (mu={mu_ctrl_12:.4f}):")
for lbl, a_v, mu_v, mk, df_v, lr, e2_v, Nk_v in [
    ("K-FS f0   (a=0.6, lr=0.5, Nk=24)",   0.6, -5.2,       "f0",           0.0,  0.5, 1.0j, 24),
    ("K-FS f0   (a=0.6, lr=1.0, Nk=24)",   0.6, -5.2,       "f0",           0.0,  1.0, 1.0j, 24),
    ("K-FS f0   (a=1.2, lr=0.0, Nk=24)",   1.2, -5.2,       "f0",           0.0,  0.0, 1.0j, 24),
    ("K-FS f0   (a=1.2, lr=0.5, Nk=20)",   1.2, -5.2,       "f0",           0.0,  0.5, 1.0j, 20),
    ("K-FS f0   (a=1.2, lr=0.5, Nk=24)",   1.2, -5.2,       "f0",           0.0,  0.5, 1.0j, 24),
    ("K-FS f0   (a=1.2, lr=1.0, Nk=24)",   1.2, -5.2,       "f0",           0.0,  1.0, 1.0j, 24),
    ("K-FS f0+ss(a=1.2, lr=0.5, Nk=24)",   1.2, -5.2,       "hybrid_plus",  0.05, 0.5, 1.0j, 24),
    ("K-FS f0+ss(a=1.2, lr=1.0, Nk=24)",   1.2, -5.2,       "hybrid_plus",  0.05, 1.0, 1.0j, 24),
    ("K-FS f0-ss(a=1.2, lr=0.5, Nk=24)",   1.2, -5.2,       "hybrid_minus", 0.05, 0.5, 1.0j, 24),
    ("K-FS f0-ss(a=1.2, lr=1.0, Nk=24)",   1.2, -5.2,       "hybrid_minus", 0.05, 1.0, 1.0j, 24),
    ("K-FS f0 C-phase (a=1.2, lr=0.5)",    1.2, -5.2,       "f0",           0.0,  0.5, 0.0,  24),
    ("Matched a=0 f0  (lr=0.0, Nk=24)",    0.0, mu_ctrl_12, "f0",           0.0,  0.0, 1.0j, 24),
    ("Matched a=0 f0  (lr=0.5, Nk=24)",    0.0, mu_ctrl_12, "f0",           0.0,  0.5, 1.0j, 24),
    ("Matched a=0 f0  (lr=1.0, Nk=24)",    0.0, mu_ctrl_12, "f0",           0.0,  1.0, 1.0j, 24),
    ("Matched a=0 e1g (lr=0.5, Nk=24)",    0.0, mu_ctrl_12, "e1g",          0.0,  0.5, 1.0j, 24),
]:
    sp, nrm = bz_surface_ldos(1.0, -1.0, 0.4, a_v, mu_v, mk, 0.05, lr, oms_k, Nk=Nk_v, eta2=e2_v, D_f_val=df_v, return_norm=True)
    ip = int(np.argmax(sp))
    print(f"    {lbl:34s} (norm={nrm:6.2f}) | rho(0)/rho_N={sp[0]:6.3f} | max={sp[ip]:6.3f} @ w={oms_k[ip]:.3f}")
    if "Matched a=0 f0  (lr=0.5" in lbl or "Matched a=0 f0  (lr=1.0" in lbl:
        assert sp[0] < 0.40 and oms_k[ip] > 0.02
    elif "Matched a=0" in lbl:
        assert ip == 0 and sp[0] > 8.0
    else:
        assert ip == 0 and sp[0] > 1.75

print("  Single-k K-FS slab spectra (alpha=1.2, D=0.15, Nz=90, ALL positive surface levels):")
for dq in [(0.35, 0.15), (0.50, 0.25), (0.60, 0.0)]:
    for lr in [0.5, 1.0]:
        for mk, df_v in [("f0", 0.0), ("hybrid_plus", 0.15)]:
            if dq == (0.35, 0.15) and mk == "hybrid_plus":
                continue
            kx_k, ky_k = K_pt[0] + dq[0], K_pt[1] + dq[1]
            bg_k = bulk_gap_1d(kx_k, ky_k, 1.0, -1.0, 0.4, 1.2, -5.2, mk, 0.15, D_f_val=df_v)
            st_k = build_and_diag_slab(kx_k, ky_k, 1.0, -1.0, 0.4, 1.2, -5.2, mk, 0.15, lam_R=lr, ell_R=1.0, Nz=90, e_cut=bg_k * 0.98, D_f_val=df_v)
            rats = [round(e / bg_k, 4) for e in st_k]
            print(f"    K+{str(dq):12s} lr={lr:.1f} {mk:11s} | bg={bg_k:.4f} | ALL E_ZBS/bg = {rats}")
            assert len(rats) == 1 and rats[0] < 0.04

K_inv_m = 4.0 * np.pi / (3.0 * A_UPT3)
print(f"  Vacuum tunneling K/Gamma (a=5.764 A, |K|={K_inv_m*1e-10:.3f} A^-1):")
for Phi_eV in [4.0, 4.5, 5.0]:
    kap_0 = np.sqrt(2.0 * M_E * Phi_eV * EV_J) / HBAR
    kap_K = np.sqrt(kap_0**2 + K_inv_m**2)
    vals_z = [round(float(np.exp(-2.0 * (kap_K - kap_0) * zA * 1e-10)), 3) for zA in [4.0, 5.0, 6.0]]
    print(f"    Phi={Phi_eV:.1f} eV (dkap={(kap_K-kap_0)*1e-10:.3f} A^-1) | T_K/T_G(z=4,5,6 A) = {vals_z}")
    if Phi_eV == 4.5:
        assert abs(vals_z[1] - 0.110) < 0.002


# ==============================================================================
# SUITE 3B: COMBINED (0001) GAMMA + A + K MULTI-SHEET SPECTRUM AUDIT
# (DIRECT RESPONSE TO REVISION ROUND 2 REVIEWER REQUEST)
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 3B: COMBINED (0001) GAMMA + A + K MULTI-SHEET SPECTRUM AUDIT")
print("=" * 78)

s3b_sheets = {
    "G_mod": (1.0,  4.0, 1.0, 2.0, 10.0),   # Modified Gamma-FS (1,4,1,2,10)
    "G_pub": (1.0,  4.0, 1.0, 0.0, 16.0),   # Yanase published alpha=0 Gamma-FS (1,4,1,0,16)
    "A_pub": (1.0, -4.0, 1.0, 2.0, 12.0),   # Yanase published A-FS (1,-4,1,2,12)
    "K_02":  (1.0, -1.0, 0.4, 0.2, -5.2),   # Yanase published K-FS (alpha=0.2)
    "K_12":  (1.0, -1.0, 0.4, 1.2, -5.2),   # Strong-SOC K-FS (alpha=1.2)
}


def compute_sheet_fs_gap_stats(pars, D_val=0.06, Nk=48, Nkz=96):
    """Compute bulk DOS, <|k_par|a>, <T_TH(k)>, and physical bulk gap max for f0 and e1g."""
    t, tz, tp, alpha, mu = pars
    u = (np.arange(Nk) + 0.5) / Nk; v = (np.arange(Nk) + 0.5) / Nk
    uu, vv = np.meshgrid(u, v, indexing="ij")
    kxs = (uu * b1[0] + vv * b2[0]).ravel()
    kys = (uu * b1[1] + vv * b2[1]).ravel()
    kn = min_k_norm_1bz(kxs, kys)
    kap0 = np.sqrt(2.0 * M_E * 4.5 * EV_J) / HBAR
    Tk = np.exp(-2.0 * (np.sqrt(kap0**2 + (kn / A_UPT3)**2) - kap0) * 5.0e-10)
    xi_p0, gz_u, rx_u, ry_u, S_u, fd1, fd2, _, _ = eval_lattice_funcs(kxs, kys)
    xi2d = t * xi_p0 - mu
    gz = alpha * gz_u
    fd_amp = np.hypot(fd1, fd2)
    r_amp = np.hypot(rx_u, ry_u)
    kzs = (np.arange(Nkz) + 0.5) / Nkz * 2.0 * np.pi
    wt_tot = 0.0; k_avg = 0.0; T_avg = 0.0
    gap_f_max = 0.0; gap_e_max = 0.0
    beta_sm = 16.0
    for kz in kzs:
        xi = xi2d + 2.0 * tz * np.cos(kz)
        ak = tp * (1.0 + np.exp(-1.0j * kz)) * S_u
        h = np.sqrt(gz**2 + np.abs(ak)**2 + 1e-30)
        gf = D_val * abs(np.sin(kz)) * fd_amp
        ge = D_val * abs(np.sin(kz)) * r_amp
        for sgn in (+1, -1):
            E = xi + sgn * h
            x = np.clip(0.5 * beta_sm * E, -30.0, 30.0)
            w = 0.25 * beta_sm / (np.cosh(x)**2)
            wt_tot += float(np.sum(w))
            k_avg += float(np.sum(w * kn))
            T_avg += float(np.sum(w * Tk))
            m = np.abs(E) < 0.25
            if np.any(m):
                gap_f_max = max(gap_f_max, float(np.max(gf[m])))
                gap_e_max = max(gap_e_max, float(np.max(ge[m])))
    return wt_tot / (Nk * Nk * Nkz), k_avg / wt_tot, T_avg / wt_tot, gap_f_max, gap_e_max


print("  1) Per-sheet Fermi-surface geometry & physical bulk gap max at code D=0.06:")
f0_gap_max = {}
for nm, pars in s3b_sheets.items():
    dos, ka, Ta, gfmax, gemax = compute_sheet_fs_gap_stats(pars, D_val=0.06)
    f0_gap_max[nm] = gfmax
    print(f"    {nm:6s} | bulkDOS={dos:.5f} | <|k_par|a>={ka:.3f} | <T_TH(k)>={Ta:.4f} | Delta_max(f0)={gfmax:.4f} | Delta_max(e1g)={gemax:.4f}")
assert f0_gap_max["G_pub"] < 0.020 and f0_gap_max["G_mod"] > 0.050

# Populate missing (sheet, mode, lr) spectra on oms_g_fine (0..0.06, step 0.0025, D=0.06, Nk=24):
for lr in [0.25, 0.5, 1.0]:
    modes_lr = [("f0", 0.0)] if lr == 0.25 else [("f0", 0.0), ("hybrid_plus", 0.06), ("e1g", 0.0)]
    for mk, df_v in modes_lr:
        for nm, pars in s3b_sheets.items():
            if (nm, mk, lr) not in s3b_cache:
                if lr == 1.0 and mk in ("f0", "e1g"):
                    s3b_cache[(nm, mk, lr)], s3b_th[(nm, mk, lr)] = bz_surface_ldos(
                        *pars, mk, 0.06, lr, oms_g_fine, Nk=24, D_f_val=df_v, also_th=True)
                else:
                    s3b_cache[(nm, mk, lr)] = bz_surface_ldos(
                        *pars, mk, 0.06, lr, oms_g_fine, Nk=24, D_f_val=df_v, return_all=True)

# Ensure exact k-resolved Tersoff-Hamann (z=5 A, Phi=4.5 eV) cache is complete at lr=1.0 for f0 and e1g:
for mk in ["f0", "e1g"]:
    for nm, pars in s3b_sheets.items():
        if (nm, mk, 1.0) not in s3b_th:
            s3b_th[(nm, mk, 1.0)] = bz_surface_ldos(*pars, mk, 0.06, 1.0, oms_g_fine, Nk=24, return_all=True, use_th_k=True)

T_K_nom = 0.110  # z=5 A, Phi=4.5 eV
print("  2) Individual sheet spectra at D=0.06, Nk=24, eta=0.004 (f0 & e1g, lr=0.5, 1.0):")
for lr in [0.5, 1.0]:
    for mk in ["f0", "e1g"]:
        for nm in ["G_mod", "G_pub", "A_pub", "K_02", "K_12"]:
            sp, _, nrm = s3b_cache[(nm, mk, lr)]
            ip = int(np.argmax(sp))
            print(f"    {nm:6s} {mk:3s} lr={lr:.1f} | norm={nrm:.5f} | rho(0)={sp[0]:6.3f} | rho(.0025)={sp[1]:6.3f} | max={sp[ip]:6.3f} @ w={oms_g_fine[ip]:.4f} | loc0={sp[0]>sp[1]}")

print("  3) Combined (0001) Gamma + A + K spectra (D=0.06, T_K/T_G=0.110, Nk=24, dw=0.0025):")
for lr, mlist in [(0.25, ["f0"]), (0.5, ["f0", "hybrid_plus", "e1g"]), (1.0, ["f0", "hybrid_plus", "e1g"])]:
    for mk in mlist:
        print(f"    --- mode={mk}, lambda_R={lr:.2f} ---")
        for g_nm in ["G_mod", "G_pub"]:
            for k_nm in ["K_02", "K_12"]:
                sG, rG, nG = s3b_cache[(g_nm, mk, lr)]
                sA, rA, nA = s3b_cache[("A_pub", mk, lr)]
                sK, rK, nK = s3b_cache[(k_nm, mk, lr)]
                c_dosT = (0.55 * sG + 0.35 * sA + 0.10 * T_K_nom * sK) / (0.90 + 0.10 * T_K_nom)
                c_eqT = (sG + sA + T_K_nom * sK) / (2.0 + T_K_nom)
                c_s5 = 0.55 * sG + 0.35 * sA + 0.10 * sK
                c_rawT = (rG + rA + T_K_nom * rK) / (nG + nA + T_K_nom * nK)
                fK_raw = (T_K_nom * nK) / (nG + nA + T_K_nom * nK)
                schemes = [
                    ("DOS*T (fK=0.012)", c_dosT),
                    ("Norm*(1,1,0.11) (fK=0.052)", c_eqT),
                    ("Suite5-w (fK=0.100)", c_s5),
                    (f"RawTB*(1,1,0.11) (fK={fK_raw:.3f})", c_rawT),
                ]
                if lr == 1.0 and mk in ("f0", "e1g"):
                    _, rGt, nGt = s3b_th[(g_nm, mk, 1.0)]
                    _, rAt, nAt = s3b_th[("A_pub", mk, 1.0)]
                    _, rKt, nKt = s3b_th[(k_nm, mk, 1.0)]
                    c_th = (rGt + rAt + rKt) / (nGt + nAt + nKt)
                    fK_th = nKt / (nGt + nAt + nKt)
                    schemes.append((f"Exact k-TH (fK={fK_th:.3f})", c_th))
                print(f"      [{g_nm} + A_pub + {k_nm}]:")
                for slbl, sp in schemes:
                    ip = int(np.argmax(sp))
                    loc0 = bool(sp[0] > sp[1])
                    print(f"        {slbl:30s} | rho(0)={sp[0]:7.4f} | max={sp[ip]:7.4f} @ w={oms_g_fine[ip]:.4f} | loc0={loc0}")
                    # Rigorous assertions reproducing reviewer's findings:
                    if mk == "f0" and lr == 1.0 and g_nm == "G_mod":
                        assert (not loc0) and 0.025 <= oms_g_fine[ip] <= 0.032
                    if mk == "f0" and lr == 1.0 and g_nm == "G_pub":
                        assert (not loc0) and 0.004 <= oms_g_fine[ip] <= 0.008
                    if mk == "f0" and lr == 0.5 and g_nm == "G_mod":
                        assert (not loc0) and abs(oms_g_fine[ip] - 0.015) < 1e-9
                    if mk == "e1g":
                        assert loc0 and ip == 0 and sp[0] > 6.0

# 4) Critical K-sheet tunneling fraction f_K for pure triplet f0:
print("  4) Critical K-tunneling fraction f_K (mixing heavy 55:35 G:A with f_K*K, pure triplet f0, D=0.06):")
fK_grid = np.linspace(0.0, 1.0, 1001)
for lr in [0.25, 0.5, 1.0]:
    for g_nm in ["G_mod", "G_pub"]:
        sH = (0.55 * s3b_cache[(g_nm, "f0", lr)][0] + 0.35 * s3b_cache[("A_pub", "f0", lr)][0]) / 0.90
        for k_nm in ["K_02", "K_12"]:
            sK = s3b_cache[(k_nm, "f0", lr)][0]
            ip_H = int(np.argmax(sH))
            f_loc = None; f_glob = None; f_beat = 0.0 if ip_H == 0 else None
            for fk in fK_grid:
                sp = (1.0 - fk) * sH + fk * sK
                if f_loc is None and sp[0] > sp[1]:
                    f_loc = fk
                if f_glob is None and int(np.argmax(sp)) == 0:
                    f_glob = fk
                if f_beat is None and sp[0] > sp[ip_H]:
                    f_beat = fk
            s_loc = f"{f_loc:.3f}" if f_loc is not None else "NONE"
            s_glb = f"{f_glob:.3f}" if f_glob is not None else "NONE"
            s_bt = f"{f_beat:.3f}" if f_beat is not None else "NONE"
            print(f"    lr={lr:.2f} | {g_nm}+A + {k_nm} | fK(locmax0)={s_loc:>6s} | fK(globmax0)={s_glb:>6s} | fK(rho0>rho_split)={s_bt:>6s}")
            if lr == 1.0:
                assert f_loc is not None and f_loc > 0.50
            if lr == 0.5:
                assert f_loc is not None and f_loc > 0.30

# 5) Gap-matched combined spectrum (physical bulk gap Delta_max = 0.06 on EVERY sheet, lr=1.0, f0):
print("  5) Gap-matched combined spectrum (Delta_max_bulk = 0.06 on every sheet, f0, lr=1.0, Nk=24):")
gm_cache = {}
for nm, pars in s3b_sheets.items():
    D_sc = 0.06 * (0.06 / f0_gap_max[nm])
    sp, raw, nrm = bz_surface_ldos(*pars, "f0", D_sc, 1.0, oms_g_fine, Nk=24, return_all=True)
    gm_cache[nm] = (sp, raw, nrm, D_sc)
    ip = int(np.argmax(sp))
    print(f"    Sheet {nm:6s} (D={D_sc:.4f}) | rho(0)={sp[0]:6.3f} | max={sp[ip]:6.3f} @ w={oms_g_fine[ip]:.4f} | loc0={sp[0]>sp[1]}")
for g_nm in ["G_mod", "G_pub"]:
    for k_nm in ["K_02", "K_12"]:
        sG, rG, nG, _ = gm_cache[g_nm]; sA, rA, nA, _ = gm_cache["A_pub"]; sK, rK, nK, _ = gm_cache[k_nm]
        c_dos = (0.55 * sG + 0.35 * sA + 0.10 * T_K_nom * sK) / (0.90 + 0.10 * T_K_nom)
        c_eq = (sG + sA + T_K_nom * sK) / (2.0 + T_K_nom)
        c_raw = (rG + rA + T_K_nom * rK) / (nG + nA + T_K_nom * nK)
        for lbl, sp in [("DOS*T", c_dos), ("Norm*(1,1,0.11)", c_eq), ("RawTB*(1,1,0.11)", c_raw)]:
            ip = int(np.argmax(sp))
            print(f"    Gap-matched {g_nm}+A+{k_nm} {lbl:16s} | rho(0)={sp[0]:.4f} | max={sp[ip]:.4f} @ w={oms_g_fine[ip]:.4f} | loc0={sp[0]>sp[1]}")
            assert (sp[0] < sp[1]) and oms_g_fine[ip] >= 0.0125

# 6) Experimental STM resolution broadening (Gaussian HWHM = 0.006 [~0.10 Delta_max] and 0.010):
print("  6) Experimental resolution Gaussian broadening (D=0.06, lr=1.0, f0, HWHM=0.006 and 0.010):")
w_sym = np.concatenate([-oms_g_fine[:0:-1], oms_g_fine])


def gauss_broaden_pos(sp_pos, hwhm):
    sp_sym = np.concatenate([sp_pos[:0:-1], sp_pos])
    sig = hwhm / np.sqrt(2.0 * np.log(2.0))
    out = np.zeros_like(sp_pos)
    for i, w in enumerate(oms_g_fine):
        ker = np.exp(-0.5 * ((w - w_sym) / sig) ** 2)
        ker /= np.sum(ker)
        out[i] = float(np.sum(ker * sp_sym))
    return out


for g_nm in ["G_mod", "G_pub"]:
    for k_nm in ["K_02", "K_12"]:
        sG, rG, nG = s3b_cache[(g_nm, "f0", 1.0)]
        sA, rA, nA = s3b_cache[("A_pub", "f0", 1.0)]
        sK, rK, nK = s3b_cache[(k_nm, "f0", 1.0)]
        for lbl, sp in [
            ("DOS*T", (0.55 * sG + 0.35 * sA + 0.10 * T_K_nom * sK) / (0.90 + 0.10 * T_K_nom)),
            ("Norm*(1,1,0.11)", (sG + sA + T_K_nom * sK) / (2.0 + T_K_nom)),
            ("RawTB*(1,1,0.11)", (rG + rA + T_K_nom * rK) / (nG + nA + T_K_nom * nK)),
        ]:
            sb6 = gauss_broaden_pos(sp, 0.006); ip6 = int(np.argmax(sb6))
            sb10 = gauss_broaden_pos(sp, 0.010); ip10 = int(np.argmax(sb10))
            print(f"    {g_nm}+{k_nm} {lbl:16s} | HWHM=0.006: {sb6[0]:.4f} (pk {sb6[ip6]:.4f}@{oms_g_fine[ip6]:.4f}) | "
                  f"HWHM=0.010: {sb10[0]:.4f} (pk {sb10[ip10]:.4f}@{oms_g_fine[ip10]:.4f})")
            if g_nm == "G_mod":
                assert oms_g_fine[ip6] >= 0.025 and oms_g_fine[ip10] >= 0.0225

# 7) Convergence check Nk=24 vs Nk=36 and scale-invariance check D=0.03, 0.06, 0.10 (lr=1.0, f0):
print("  7) Combined spectrum convergence check (Nk=24 vs Nk=36, D=0.06, lr=1.0, f0):")
res36 = {nm: bz_surface_ldos(*pars, "f0", 0.06, 1.0, oms_g_fine, Nk=36, return_all=True) for nm, pars in s3b_sheets.items()}
for g_nm in ["G_mod", "G_pub"]:
    for k_nm in ["K_02", "K_12"]:
        for Nk_lbl, src in [("Nk=24", s3b_cache), ("Nk=36", res36)]:
            if Nk_lbl == "Nk=24":
                sG, rG, nG = src[(g_nm, "f0", 1.0)]; sA, rA, nA = src[("A_pub", "f0", 1.0)]; sK, rK, nK = src[(k_nm, "f0", 1.0)]
            else:
                sG, rG, nG = src[g_nm]; sA, rA, nA = src["A_pub"]; sK, rK, nK = src[k_nm]
            c_dos = (0.55 * sG + 0.35 * sA + 0.10 * T_K_nom * sK) / (0.90 + 0.10 * T_K_nom)
            c_eq = (sG + sA + T_K_nom * sK) / (2.0 + T_K_nom)
            ip_d = int(np.argmax(c_dos)); ip_e = int(np.argmax(c_eq))
            print(f"    {Nk_lbl} {g_nm}+A+{k_nm} | DOS*T: {c_dos[0]:.4f} (pk {c_dos[ip_d]:.4f}@{oms_g_fine[ip_d]:.4f}) | "
                  f"Norm: {c_eq[0]:.4f} (pk {c_eq[ip_e]:.4f}@{oms_g_fine[ip_e]:.4f})")
            if g_nm == "G_mod":
                assert 0.025 <= oms_g_fine[ip_e] <= 0.030

print("  8) Gap-scale invariance check (D=0.03, 0.06, 0.10 with eta/D=0.0667, lr=1.0, f0, Norm*(1,1,0.11)):")
for D_v in [0.03, 0.06, 0.10]:
    oms_d = np.linspace(0.0, D_v, 25)
    eta_v = 0.004 * (D_v / 0.06)
    if abs(D_v - 0.06) < 1e-12:
        sGm = s3b_cache[("G_mod", "f0", 1.0)][0]
        sGp = s3b_cache[("G_pub", "f0", 1.0)][0]
        sAp = s3b_cache[("A_pub", "f0", 1.0)][0]
        sK1 = s3b_cache[("K_12",  "f0", 1.0)][0]
    else:
        sGm = bz_surface_ldos(*s3b_sheets["G_mod"], "f0", D_v, 1.0, oms_d, Nk=24, eta=eta_v)
        sGp = bz_surface_ldos(*s3b_sheets["G_pub"], "f0", D_v, 1.0, oms_d, Nk=24, eta=eta_v)
        sAp = bz_surface_ldos(*s3b_sheets["A_pub"], "f0", D_v, 1.0, oms_d, Nk=24, eta=eta_v)
        sK1 = bz_surface_ldos(*s3b_sheets["K_12"],  "f0", D_v, 1.0, oms_d, Nk=24, eta=eta_v)
    for g_nm, sGv in [("G_mod", sGm), ("G_pub", sGp)]:
        c_eq = (sGv + sAp + T_K_nom * sK1) / (2.0 + T_K_nom)
        ip = int(np.argmax(c_eq))
        print(f"    D={D_v:.2f} (eta={eta_v:.4f}) {g_nm}+A+K_12 | rho(0)={c_eq[0]:.4f} | max={c_eq[ip]:.4f} @ w={oms_d[ip]:.4f} (w/D={oms_d[ip]/D_v:.3f})")
        if g_nm == "G_mod":
            assert 0.45 <= oms_d[ip] / D_v <= 0.51
        else:
            assert abs(oms_d[ip] / D_v - 0.125) < 0.01


# ==============================================================================
# SUITE 4: MULTI-SHEET GL C1, SELF-CONSISTENT 6-ODE WALL & EXACT TETRACRITICAL
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 4: MICROSCOPIC GL C1, SELF-CONSISTENT CHIRAL WALL & TETRACRITICAL POINT")
print("=" * 78)


def compute_gl_C1_band(t, tz, tp, alpha, mu, mode, Nk=56, Nkz=96, beta_sm=12.0):
    u = (np.arange(Nk) + 0.5) / Nk; v = (np.arange(Nk) + 0.5) / Nk
    uu, vv = np.meshgrid(u, v, indexing="ij")
    kx_a = uu * b1[0] + vv * b2[0]; ky_a = uu * b1[1] + vv * b2[1]
    kzs = (np.arange(Nkz) + 0.5) / Nkz * 2.0 * np.pi
    xi2d = -mu + sum(2.0 * t * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    vx2d = sum(-2.0 * t * e[0] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    vy2d = sum(-2.0 * t * e[1] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    gz0 = sum(alpha * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    dgzx = sum(alpha * e[0] * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    dgzy = sum(alpha * e[1] * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    rx = sum(e[0] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    ry = sum(e[1] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    fd1 = sum(np.cos(2.0 * np.arctan2(e[1], e[0])) * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    fd2 = sum(np.sin(2.0 * np.arctan2(e[1], e[0])) * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    S_k = sum(np.exp(1.0j * (kx_a * r[0] + ky_a * r[1])) for r in r_vecs)
    dSx = sum(1.0j * r[0] * np.exp(1.0j * (kx_a * r[0] + ky_a * r[1])) for r in r_vecs)
    dSy = sum(1.0j * r[1] * np.exp(1.0j * (kx_a * r[0] + ky_a * r[1])) for r in r_vecs)
    W1 = (0.5 * np.exp(1.0j * (kx_a * r_vecs[0, 0] + ky_a * r_vecs[0, 1]))
          + 0.5 * np.exp(1.0j * (kx_a * r_vecs[1, 0] + ky_a * r_vecs[1, 1]))
          - np.exp(1.0j * (kx_a * r_vecs[2, 0] + ky_a * r_vecs[2, 1])))
    W2 = (np.sqrt(3.0) / 2.0) * (
        np.exp(1.0j * (kx_a * r_vecs[0, 0] + ky_a * r_vecs[0, 1]))
        - np.exp(1.0j * (kx_a * r_vecs[1, 0] + ky_a * r_vecs[1, 1]))
    )
    K = np.zeros((2, 2, 2, 2), dtype=float)
    for kz in kzs:
        xi = xi2d + 2.0 * tz * np.cos(kz)
        fz = 1.0 + np.exp(-1.0j * kz)
        ak = tp * fz * S_k; dax = tp * fz * dSx; day = tp * fz * dSy
        h = np.sqrt(gz0**2 + np.abs(ak)**2 + 1e-30)
        dhx = (gz0 * dgzx + np.real(np.conj(ak) * dax)) / h
        dhy = (gz0 * dgzy + np.real(np.conj(ak) * day)) / h
        cos_th = gz0 / h
        szs = np.sin(kz)
        if mode == "E1g":
            p1, p2 = szs * rx, szs * ry
        elif mode == "E2u_f":
            p1, p2 = szs * fd1, szs * fd2
        elif mode == "E2u_ss":
            p1, p2 = cos_th * szs * rx, -cos_th * szs * ry
        elif mode == "E2u_fd":
            p1 = np.real(np.conj(ak) * 0.5j * (1.0 - np.exp(-1.0j * kz)) * W1) / h
            p2 = np.real(np.conj(ak) * 0.5j * (1.0 - np.exp(-1.0j * kz)) * W2) / h
        elif mode == "E1u":
            p1, p2 = (np.cos(kz) - 0.3) * rx, (np.cos(kz) - 0.3) * ry
        for sgn in (+1, -1):
            E = xi + sgn * h
            x = np.clip(0.5 * beta_sm * E, -30.0, 30.0)
            w = 0.25 * beta_sm / (np.cosh(x)**2)
            vs = [vx2d + sgn * dhx, vy2d + sgn * dhy]
            ps = [p1, p2]
            for a in range(2):
                for b in range(2):
                    for i in range(2):
                        for j in range(2):
                            K[a, b, i, j] += float(np.sum(w * vs[i] * vs[j] * ps[a] * ps[b]))
    K1 = 0.5 * (K[0, 0, 1, 1] + K[1, 1, 0, 0])
    K23 = 0.5 * (K[0, 0, 0, 0] + K[1, 1, 1, 1]) - K1
    return K23 / (2.0 * K1), K[0, 1, 0, 1] / K1


print("  Band-projected C1 = (K2+K3)/(2K1) across UPt3 Fermi surfaces:")
C1_table = {}
for fs_lbl, pars in [
    ("Gamma-FS (mu=10,a=2)",  (1.0,  4.0, 1.0, 2.0, 10.0)),
    ("Gamma-FS (mu=16,a=2)",  (1.0,  4.0, 1.0, 2.0, 16.0)),
    ("Gamma-FS (pub a=0)",    (1.0,  4.0, 1.0, 0.0, 16.0)),
    ("A-FS (Yanase pub)",     (1.0, -4.0, 1.0, 2.0, 12.0)),
    ("K-FS (Yanase a=0.2)",   (1.0, -1.0, 0.4, 0.2, -5.2)),
    ("K-FS (strong a=1.2)",   (1.0, -1.0, 0.4, 1.2, -5.2)),
    ("Cylindrical",           (1.0,  0.5, 0.2, 1.0,  4.5)),
]:
    row = {}
    for m in ["E1g", "E2u_f", "E2u_ss", "E2u_fd", "E1u"]:
        if pars[3] == 0.0 and m == "E2u_ss":
            row[m] = (np.nan, np.nan)
            continue
        cd, co = compute_gl_C1_band(*pars, m)
        row[m] = (cd, co)
    C1_table[fs_lbl] = row
    ss_str = f"{row['E2u_ss'][0]:+.3f}" if not np.isnan(row["E2u_ss"][0]) else "  N/A "
    print(f"    {fs_lbl:20s} | E1g={row['E1g'][0]:+.3f} | E2u_f={row['E2u_f'][0]:+.3f} | E2u_ss={ss_str} | E2u_fd={row['E2u_fd'][0]:+.3f} | E1u={row['E1u'][0]:+.3f}")
    assert row["E1g"][0] > 0.75 and row["E1u"][0] > 0.60
    if not np.isnan(row["E2u_ss"][0]):
        assert row["E2u_ss"][0] > 0.75
    if not fs_lbl.startswith("K-FS"):
        assert row["E2u_f"][0] < 0.0 and row["E2u_fd"][0] < 0.0
    else:
        assert row["E2u_f"][0] > 0.60

c_conv_1 = compute_gl_C1_band(1.0, 4.0, 1.0, 2.0, 10.0, "E1g", Nk=48, Nkz=96, beta_sm=12.0)[0]
c_conv_2 = compute_gl_C1_band(1.0, 4.0, 1.0, 2.0, 10.0, "E1g", Nk=64, Nkz=128, beta_sm=12.0)[0]
print(f"  C1 grid convergence (Gamma-FS E1g): (48,96)={c_conv_1:+.4f}, (64,128)={c_conv_2:+.4f}, diff={abs(c_conv_1-c_conv_2):.4f}")
assert abs(c_conv_1 - c_conv_2) < 0.015

C1_heavy_f = 0.60 * C1_table["Gamma-FS (mu=10,a=2)"]["E2u_f"][0] + 0.40 * C1_table["A-FS (Yanase pub)"]["E2u_f"][0]
C1_pos_avg = 0.50 * C1_table["K-FS (strong a=1.2)"]["E2u_f"][0] + 0.50 * C1_table["Gamma-FS (mu=10,a=2)"]["E2u_ss"][0]
w_cancel = -C1_heavy_f / (C1_pos_avg - C1_heavy_f)
w_lo = (-0.093 - C1_heavy_f) / (C1_pos_avg - C1_heavy_f)
w_hi = (+0.115 - C1_heavy_f) / (C1_pos_avg - C1_heavy_f)
print(f"  Multi-sheet E2u cancellation: C1_heavy={C1_heavy_f:+.3f}, C1_pos={C1_pos_avg:+.3f} -> exact zero at w_pos={w_cancel:.3f}; |Delta B_SQUID|<=1.5 uT window: w_pos in [{w_lo:.3f}, {w_hi:.3f}]")
assert 0.08 < w_cancel < 0.22 and 0.20 < w_hi < 0.35


def gorkov_4x4_C1_all(t, tz, tp, alpha, mu, Nk=24, Nkz=32, T=0.15, n_mats=8):
    u = (np.arange(Nk) + 0.5) / Nk; v = (np.arange(Nk) + 0.5) / Nk
    uu, vv = np.meshgrid(u, v, indexing="ij")
    kx_a = (uu * b1[0] + vv * b2[0]).ravel(); ky_a = (uu * b1[1] + vv * b2[1]).ravel()
    kzs = (np.arange(Nkz) + 0.5) / Nkz * 2.0 * np.pi
    wns = (2 * np.arange(0, n_mats) + 1) * np.pi * T
    N = len(kx_a)
    I4 = np.eye(4, dtype=complex)[None, :, :]
    rx = sum(e[0] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    ry = sum(e[1] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    fd1 = sum(np.cos(2.0 * np.arctan2(e[1], e[0])) * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    fd2 = sum(np.sin(2.0 * np.arctan2(e[1], e[0])) * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    modes = ["E1g", "E2u_f", "E2u_ss"]
    mats = {"E1g": np.kron(s0, isy), "E2u_f": np.kron(s0, sz @ isy), "E2u_ss": np.kron(sz, isy)}
    f12 = {"E1g": (rx, ry), "E2u_f": (fd1, fd2), "E2u_ss": (rx, -ry)}

    def build_H(kxa, kya, kza):
        xi = 2.0 * tz * np.cos(kza) - mu + sum(2.0 * t * np.cos(kxa * e[0] + kya * e[1]) for e in e_vecs)
        gz = sum(alpha * np.sin(kxa * e[0] + kya * e[1]) for e in e_vecs)
        Sk = sum(np.exp(1.0j * (kxa * r[0] + kya * r[1])) for r in r_vecs)
        ak = tp * (1.0 + np.exp(-1.0j * kza)) * Sk
        H = np.zeros((N, 4, 4), dtype=complex)
        H[:, 0, 0] = xi + gz; H[:, 1, 1] = xi - gz; H[:, 2, 2] = xi - gz; H[:, 3, 3] = xi + gz
        H[:, 0, 2] = ak; H[:, 1, 3] = ak; H[:, 2, 0] = np.conj(ak); H[:, 3, 1] = np.conj(ak)
        return H

    def eval_Pi_all(qx, qy):
        Pi = {m: np.zeros(2, dtype=float) for m in modes}
        for kz in kzs:
            Hp = build_H(kx_a + 0.5 * qx, ky_a + 0.5 * qy, kz)
            HmT = np.transpose(build_H(-kx_a + 0.5 * qx, -ky_a + 0.5 * qy, -kz), (0, 2, 1))
            s2 = np.sin(kz)**2
            for wn in wns:
                Gp = np.linalg.inv(1.0j * wn * I4 - Hp)
                GmT = np.linalg.inv(-1.0j * wn * I4 - HmT)
                for m in modes:
                    M0 = mats[m]
                    tr_n = np.einsum("nij,jk,nkl,li->n", Gp, M0, GmT, M0.conj().T).real
                    Pi[m][0] += 2.0 * T * float(np.sum(s2 * (f12[m][0]**2) * tr_n))
                    Pi[m][1] += 2.0 * T * float(np.sum(s2 * (f12[m][1]**2) * tr_n))
        return {m: Pi[m] / (Nk * Nk * Nkz) for m in modes}

    dq = 2e-3
    P0 = eval_Pi_all(0.0, 0.0); Px = eval_Pi_all(dq, 0.0); Py = eval_Pi_all(0.0, dq)
    res = {}
    for m in modes:
        Kxx = -(Px[m] - P0[m]) / (dq**2); Kyy = -(Py[m] - P0[m]) / (dq**2)
        K1 = 0.5 * (Kyy[0] + Kxx[1])
        K23 = 0.5 * (Kxx[0] + Kyy[1]) - K1
        res[m] = K23 / (2.0 * K1)
    return res


gk_res = gorkov_4x4_C1_all(1.0, 4.0, 1.0, 2.0, 10.0)
c_g_e1g, c_g_f, c_g_ss = gk_res["E1g"], gk_res["E2u_f"], gk_res["E2u_ss"]
print(f"  Full 4x4 Matsubara Gor'kov Gamma-FS check: E1g={c_g_e1g:+.4f}, E2u_f={c_g_f:+.4f}, E2u_ss={c_g_ss:+.4f}")
assert c_g_e1g > 0.88 and c_g_f < -0.12 and c_g_ss > 0.65

Phi0 = 2.067833848e-15
mu0 = 4.0 * np.pi * 1e-7
xi_expt = 11.0e-9
lam_p_900 = 900.0e-9
lam_p_750 = 750.0e-9
Bc_250 = Phi0 / (2.0 * np.sqrt(2.0) * np.pi * xi_expt * lam_p_750)
f_cond_250 = Bc_250**2 / (2.0 * mu0)


def solve_chiral_wall_single(C1, lam_p, beta2_b1=0.54, L=1000.0, z_sq=1.8e-6):
    c_eff = abs(C1)
    k_diag = 1.0 + C1
    b_perp = 0.5 + beta2_b1
    kappa = (lam_p / xi_expt) * (1.0 + C1)
    detK = k_diag**2 - c_eff**2

    def ode(x, y):
        u, up, v, vp, a, ap = y
        ru = -u + u**3 + 2.0 * b_perp * u * v**2 + k_diag * a**2 * u - c_eff * a**2 * v + 2.0 * c_eff * a * vp + c_eff * ap * v
        rv = -v + v**3 + 2.0 * b_perp * v * u**2 + k_diag * a**2 * v - c_eff * a**2 * u - 2.0 * c_eff * a * up - c_eff * ap * u
        upp = (k_diag * ru - c_eff * rv) / detK
        vpp = (-c_eff * ru + k_diag * rv) / detK
        app = ((k_diag * (u**2 + v**2) - 2.0 * c_eff * u * v) * a + c_eff * (u * vp - v * up)) / (kappa**2)
        return np.vstack([up, upp, vp, vpp, ap, app])

    def bc(ya, yb):
        return np.array([ya[0] - 1.0, ya[2], ya[5], yb[0], yb[2] - 1.0, yb[5]])

    t_g = np.linspace(-1.0, 1.0, 301)
    x_m = L * np.sinh(5.5 * t_g) / np.sinh(5.5)
    th0 = 0.25 * np.pi * (1.0 + np.tanh(x_m / 2.0))
    yi = np.zeros((6, len(x_m))); yi[0] = np.cos(th0); yi[2] = np.sin(th0)
    sol = solve_bvp(ode, bc, x_m, yi, tol=1e-6, max_nodes=6000)
    assert sol.success
    x_e = L * np.sinh(5.5 * np.linspace(-1.0, 1.0, 1601)) / np.sinh(5.5)
    u, up, v, vp, a, B = sol.sol(x_e)
    B_sc = B * (kappa**2)
    dB_sc = float(np.max(B_sc) - np.min(B_sc))
    dB_an = (np.pi / 2.0) * c_eff / np.sqrt(1.0 + beta2_b1)
    f_hom = -0.5 * (u**2 + v**2) + 0.25 * (u**4 + v**4) + b_perp * u**2 * v**2 + 0.25
    f_grad = 0.5 * k_diag * (up**2 + vp**2 + a**2 * (u**2 + v**2)) + c_eff * (up * vp - a**2 * u * v + a * (u * vp - v * up))
    f_mag = 0.5 * (kappa**2) * (B**2)
    I_dim = float(np.trapezoid(f_hom + f_grad + f_mag, x_e))
    xi0 = xi_expt / np.sqrt(1.0 + C1)
    gamma_SI = I_dim * (4.0 * f_cond_250) * xi0
    lam = lam_p * np.sqrt(1.0 + C1)
    assert abs(lam / kappa - xi0) / xi0 < 1e-14
    B_uT = (Phi0 / (2.0 * np.pi * lam**2)) * 1e6
    B_bulk = B_sc * B_uT
    B_surf = 0.5 * B_bulk
    x_phys = x_e * xi0
    x_obs = np.linspace(-10e-6, 10e-6, 201)
    Bz = np.array([np.trapezoid(B_surf * (z_sq / np.pi) / ((xo - x_phys)**2 + z_sq**2), x_phys) for xo in x_obs])
    return dB_sc, dB_an, float(np.max(B_bulk) - np.min(B_bulk)), float(np.max(Bz) - np.min(Bz)), gamma_SI


print("  Self-consistent nonlinear 6-ODE GL+Maxwell chiral wall (kappa=(lam_p/xi)(1+C1), beta2/beta1=0.54, z=1.8 um, L=1200 xi0):")
for C1_v in [1.0, 0.95, 0.50, 0.115, 0.10, -0.093, -0.15, 0.0]:
    dBs, dBa, b9, s9, _ = solve_chiral_wall_single(C1_v, lam_p_900, L=1200.0)
    _, _, _, s7, g7 = solve_chiral_wall_single(C1_v, lam_p_750, L=1200.0)
    nl_corr = (1.0 - dBs / dBa) * 100.0 if dBa > 1e-12 else 0.0
    print(f"    C1={C1_v:+.3f} | NL_corr={nl_corr:4.1f}% | B_bulk(900)={b9:5.1f} uT | SQUID(900/750)={s9:4.2f}/{s7:4.2f} uT | gamma(250mK)={g7:.2e} J/m^2")
    if C1_v == 1.0:
        assert abs(nl_corr - 13.4) < 0.3 and 7.0 < s9 < 7.25 and 7.8 < s7 < 8.1
    if C1_v == 0.0:
        assert 5.4e-6 < g7 < 5.7e-6

_, _, _, s9_1000, _ = solve_chiral_wall_single(1.0, lam_p_900, L=1000.0)
_, _, _, s9_1400, _ = solve_chiral_wall_single(1.0, lam_p_900, L=1400.0)
print(f"  Domain-wall BVP convergence: SQUID(L=1000)={s9_1000:.4f} uT, SQUID(L=1400)={s9_1400:.4f} uT, diff={abs(s9_1000-s9_1400):.2e}")
assert abs(s9_1000 - s9_1400) < 3e-3


def tetracritical_gap_chiral(C1, eps_g=1.0 / 3.0, N_LL=30):
    def eval_gap(h):
        M = np.zeros((2 * N_LL, 2 * N_LL), dtype=float)
        for n in range(N_LL):
            d = (1.0 + C1) * h * (2 * n + 1)
            M[n, n] = d; M[N_LL + n, N_LL + n] = d
            sbf = -0.5 + eps_g * (1.0 + C1) * h * (2 * n + 1)
            M[n, N_LL + n] = sbf; M[N_LL + n, n] = sbf
        for n in range(N_LL - 2):
            c = -2.0 * C1 * h * np.sqrt((n + 1) * (n + 2))
            M[n, N_LL + n + 2] = c; M[N_LL + n + 2, n] = c
        ev = np.linalg.eigvalsh(M)
        return ev[1] - ev[0]
    h_nom = 0.5 / (eps_g * (1.0 + C1))
    hs = np.linspace(0.3 * h_nom, 1.8 * h_nom, 200)
    g1 = [eval_gap(h) for h in hs]
    im = int(np.argmin(g1))
    hs2 = np.linspace(hs[max(0, im - 2)], hs[min(len(hs) - 1, im + 2)], 160)
    return float(min(eval_gap(h) for h in hs2))


def tetracritical_gap_real_basis(C1, eps_g=1.0 / 3.0, N_LL=30):
    def eval_gap(h):
        a = np.zeros((N_LL, N_LL), dtype=complex)
        for n in range(N_LL - 1):
            a[n, n + 1] = np.sqrt(n + 1)
        ad = a.conj().T
        dx = np.sqrt(h / 2.0) * (a - ad); dy = 1.0j * np.sqrt(h / 2.0) * (a + ad)
        lap = dx.conj().T @ dx + dy.conj().T @ dy
        h11 = (1.0 + 2.0 * C1) * (dx.conj().T @ dx) + (dy.conj().T @ dy) - 0.5 * np.eye(N_LL) + eps_g * (1.0 + C1) * lap
        h22 = (dx.conj().T @ dx) + (1.0 + 2.0 * C1) * (dy.conj().T @ dy) + 0.5 * np.eye(N_LL) - eps_g * (1.0 + C1) * lap
        h12 = C1 * (dx.conj().T @ dy + dy.conj().T @ dx)
        ev = np.linalg.eigvalsh(np.block([[h11, h12], [h12.conj().T, h22]]))
        return ev[1] - ev[0]
    h_nom = 0.5 / (eps_g * (1.0 + C1))
    hs = np.linspace(0.3 * h_nom, 1.8 * h_nom, 200)
    g1 = [eval_gap(h) for h in hs]
    im = int(np.argmin(g1))
    hs2 = np.linspace(hs[max(0, im - 2)], hs[min(len(hs) - 1, im + 2)], 160)
    return float(min(eval_gap(h) for h in hs2))


print("  Exact H||c bulk tetracritical-point avoided crossing (N_LL=30, Delta_Tc=50 mK; cross-checked real vs chiral):")
for C1_v in [0.0, 0.10, -0.10, -0.15, 0.20, 0.50, 0.95, 1.00]:
    gc = tetracritical_gap_chiral(C1_v, eps_g=1.0 / 3.0, N_LL=30)
    gr = tetracritical_gap_real_basis(C1_v, eps_g=1.0 / 3.0, N_LL=30)
    assert abs(gc - gr) < 1e-12
    print(f"    C1={C1_v:+.2f} | Delta_T_rep / Delta_Tc = {gc:.4f} ({gc*50.0:5.2f} mK) [|chiral-real|={abs(gc-gr):.1e}]")
    if C1_v == 1.0:
        g50 = tetracritical_gap_chiral(1.0, eps_g=1.0 / 3.0, N_LL=50)
        assert abs(gc - g50) < 1e-12 and 28.5 < gc * 50.0 < 29.2
    if C1_v == 0.10:
        assert gc * 50.0 < 1.50
g_e15 = tetracritical_gap_chiral(0.95, eps_g=0.15, N_LL=40) * 50.0
g_e25 = tetracritical_gap_chiral(0.95, eps_g=0.25, N_LL=40) * 50.0
g_e33 = tetracritical_gap_chiral(0.95, eps_g=1.0 / 3.0, N_LL=40) * 50.0
g_e40 = tetracritical_gap_chiral(0.95, eps_g=0.40, N_LL=40) * 50.0
print(f"  Sensitivity at C1=0.95 (E1g): Delta_T_rep(eps_g=0.15/0.25/0.33/0.40) = {g_e15:.2f} / {g_e25:.2f} / {g_e33:.2f} / {g_e40:.2f} mK (all >> 13 mK expt resolution)")
assert g_e15 > g_e25 > g_e33 > g_e40 > 25.0


# ==============================================================================
# SUITE 5: MULTI-SHEET PAULI-LIMITING FIELD-FITNESS AUDIT (E1g vs E2u)
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 5: MULTI-SHEET PAULI-LIMITING FIELD-FITNESS AUDIT (NODE ANTI-CORRELATION)")
print("=" * 78)


def sheet_pauli_stats(t, tz, tp, alpha, mu, Nk=48, Nkz=96, beta_sm=12.0):
    u = (np.arange(Nk) + 0.5) / Nk; v = (np.arange(Nk) + 0.5) / Nk
    uu, vv = np.meshgrid(u, v, indexing="ij")
    kx_a = uu * b1[0] + vv * b2[0]; ky_a = uu * b1[1] + vv * b2[1]
    kzs = (np.arange(Nkz) + 0.5) / Nkz * 2.0 * np.pi
    xi2d = -mu + sum(2.0 * t * np.cos(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    gz0 = sum(alpha * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    S_k = sum(np.exp(1.0j * (kx_a * r[0] + ky_a * r[1])) for r in r_vecs)
    rx = sum(e[0] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    ry = sum(e[1] * np.sin(kx_a * e[0] + ky_a * e[1]) for e in e_vecs)
    wt = 0.0; su = 0.0; we = 0.0; se = 0.0
    for kz in kzs:
        xi = xi2d + 2.0 * tz * np.cos(kz)
        ak = tp * (1.0 + np.exp(-1.0j * kz)) * S_k
        sin2 = np.abs(ak)**2 / (gz0**2 + np.abs(ak)**2 + 1e-30)
        d2 = (np.sin(kz)**2) * (rx**2 + ry**2)
        for sgn in (+1, -1):
            E = xi + sgn * np.sqrt(gz0**2 + np.abs(ak)**2 + 1e-30)
            x = np.clip(0.5 * beta_sm * E, -30.0, 30.0)
            w = 0.25 * beta_sm / (np.cosh(x)**2)
            wt += float(np.sum(w)); su += float(np.sum(w * sin2))
            we += float(np.sum(w * d2)); se += float(np.sum(w * d2 * sin2))
    return su / wt, se / we


su_G10, se_G10 = sheet_pauli_stats(1.0,  4.0, 1.0, 2.0, 10.0)
su_G16, se_G16 = sheet_pauli_stats(1.0,  4.0, 1.0, 2.0, 16.0)
su_Gp0, se_Gp0 = sheet_pauli_stats(1.0,  4.0, 1.0, 0.0, 16.0)
su_A,   se_A   = sheet_pauli_stats(1.0, -4.0, 1.0, 2.0, 12.0)
su_K02, se_K02 = sheet_pauli_stats(1.0, -1.0, 0.4, 0.2, -5.2)
su_K12, se_K12 = sheet_pauli_stats(1.0, -1.0, 0.4, 1.2, -5.2)
for lbl, su, se in [
    ("Gamma-FS (mu=10, a=2)",  su_G10, se_G10),
    ("Gamma-FS (mu=16, a=2)",  su_G16, se_G16),
    ("Gamma-FS (pub a=0)",     su_Gp0, se_Gp0),
    ("A-FS (Yanase pub a=2)",  su_A,   se_A),
    ("K-FS (Yanase pub a=0.2)", su_K02, se_K02),
    ("K-FS (strong a=1.2)",    su_K12, se_K12),
]:
    print(f"  {lbl:24s} | <sin^2 th>_FS = {su:.4f} | <sin^2 th>_E1g = {se:.4f} | E1g H_P^par/H_P^perp = {np.sqrt(2.0*se):.3f}")
assert se_A > su_A + 0.10 and np.sqrt(2.0 * se_A) > 1.35

for lbl, seG, seK in [("strong-SOC K (a=1.2), G(mu=10)", se_G10, se_K12),
                       ("Yanase pub K (a=0.2), G(pub a=0)", se_Gp0, se_K02)]:
    for wG, wA, wK in [(0.55, 0.35, 0.10), (0.40, 0.50, 0.10), (0.0, 1.0, 0.0)]:
        r_tot = np.sqrt(2.0 * (wG * seG + wA * se_A + wK * seK))
        print(f"  Multi-sheet E1g [{lbl}] (w={wG:.2f},{wA:.2f},{wK:.2f}) -> H_P^par/H_P^perp = {r_tot:.3f} (wrong sign vs 0.75)")
        assert r_tot > 1.25


# ==============================================================================
# SUITE 6: APPLES-TO-APPLES SAME-SHEET (0001) STM ZEEMAN AUDIT
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 6: APPLES-TO-APPLES SAME-SHEET (0001) STM ZEEMAN AUDIT")
print("=" * 78)

oms_z = np.linspace(0.0, 0.06, 21)  # step 0.003
hz_val = 0.015
hx_val = hz_val * np.sqrt(2.0)

for sh_lbl, pars, Nk_list in [
    ("K-FS strong SOC (1,-1,0.4,1.2,-5.2)",  (1.0, -1.0, 0.4, 1.2, -5.2), [16, 24]),
    ("K-FS Yanase pub (1,-1,0.4,0.2,-5.2)",  (1.0, -1.0, 0.4, 0.2, -5.2), [24]),
    ("Gamma-FS (1,4,1,2.0,10.0)",            (1.0,  4.0, 1.0, 2.0, 10.0), [16]),
    ("Gamma-FS (1,4,1,1.0,10.0)",            (1.0,  4.0, 1.0, 1.0, 10.0), [16]),
    ("A-FS Yanase pub (1,-4,1,2.0,12.0)",    (1.0, -4.0, 1.0, 2.0, 12.0), [16]),
]:
    print(f"  --- Same-sheet comparison on {sh_lbl} (D=0.06, lam_R=0.5, hz=0.015, hx=sqrt(2)*hz) ---")
    for mk in ["f0", "ss", "e1g"]:
        for Nk in Nk_list:
            r0 = bz_surface_ldos(*pars, mk, 0.06, 0.5, oms_z, Nk=Nk, hz=0.0, hx=0.0)
            rz = bz_surface_ldos(*pars, mk, 0.06, 0.5, oms_z, Nk=Nk, hz=hz_val, hx=0.0)
            rx = bz_surface_ldos(*pars, mk, 0.06, 0.5, oms_z, Nk=Nk, hz=0.0, hx=hx_val)
            p0, pz, px = oms_z[int(np.argmax(r0))], oms_z[int(np.argmax(rz))], oms_z[int(np.argmax(rx))]
            print(f"    {mk:3s} Nk={Nk:2d} | B=0: rho(0)={r0[0]:6.3f} (pk={np.max(r0):6.3f}@{p0:.3f}) | "
                  f"H||c: rho(0)={rz[0]:5.3f} (pk={np.max(rz):5.3f}@{pz:.3f}) | "
                  f"H_perp: rho(0)={rx[0]:6.3f} (pk={np.max(rx):6.3f}@{px:.3f})")
            if "strong SOC" in sh_lbl and mk == "e1g":
                assert abs(pz - 0.015) < 1e-9 and px <= 0.003 + 1e-9
                assert 0.45 * r0[0] < rx[0] < 0.60 * r0[0]
            if "strong SOC" in sh_lbl and mk in ("f0", "ss"):
                assert abs(pz - 0.015) < 1e-9 and px == 0.0 and abs(rx[0] - r0[0]) / r0[0] < 0.005
            if "Yanase pub (1,-1" in sh_lbl and mk == "e1g":
                assert abs(pz - 0.015) < 1e-9 and px >= 0.009
            if "Gamma-FS" in sh_lbl and mk == "e1g":
                assert abs(pz - 0.015) < 1e-9 and px >= 0.018

print("\n" + "=" * 78)
print(f"ALL VERIFICATION SUITES (1-6, INCLUDING 3B) PASSED CLEANLY in {time.time() - t_start:.2f} s!")
print("=" * 78)
