#!/usr/bin/env python3
"""
Verification suite for PC-002064:
Definitive superconducting order-parameter symmetry of the A, B, and C phases of UPt3.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Verifies all 6 analytical and numerical suites reported in SOLUTION.md with explicit
assertions, convergence checks, and parameter sensitivity sweeps.
"""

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

# Real-space primitive lattice vectors (a1, a2, a3) and Wyckoff 2c U positions
# (Chosen so the 3 NN vectors pos2 + R - pos1 match Yanase's r_vecs with dz = +1/2!)
a1 = np.array([1.0, 0.0, 0.0])
a2 = np.array([0.5, np.sqrt(3.0) / 2.0, 0.0])
a3 = np.array([0.0, 0.0, 1.0])
A_lat = np.column_stack([a1, a2, a3])
A_inv = np.linalg.inv(A_lat)
pos1 = np.array([0.0, -1.0 / np.sqrt(3.0), -0.25])  # Wyckoff 2c sublattice 1
pos2 = -pos1                                         # Wyckoff 2c sublattice 2 (I-related)


def eval_lattice_funcs(kx, ky):
    """Evaluate hexagonal lattice harmonics at (kx, ky)."""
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
    # C2 rotation about in-plane axis at angle ang from x
    c2, s2 = np.cos(2.0 * ang), np.sin(2.0 * ang)
    return np.array([[c2, s2, 0.0], [s2, -c2, 0.0], [0.0, 0.0, -1.0]])


def spin_su2(R):
    # Proper part R_prop = det(R) * R (spin is an axial vector)
    detR = np.linalg.det(R)
    Rp = detR * R
    # Extract axis-angle from Rp in SO(3)
    tr = np.clip((np.trace(Rp) - 1.0) / 2.0, -1.0, 1.0)
    ang = np.arccos(tr)
    if ang < 1e-12:
        return s0.copy()
    if abs(ang - np.pi) < 1e-10:
        # Eigenvector with eigenvalue +1
        vals, vecs = np.linalg.eig(Rp)
        idx = np.argmin(np.abs(vals - 1.0))
        n = np.real(vecs[:, idx])
        n = n / np.linalg.norm(n)
    else:
        n = np.array([Rp[2, 1] - Rp[1, 2], Rp[0, 2] - Rp[2, 0], Rp[1, 0] - Rp[0, 1]]) / (2.0 * np.sin(ang))
    return np.cos(ang / 2.0) * s0 - 1.0j * np.sin(ang / 2.0) * (n[0] * sx + n[1] * sy + n[2] * sz)


# Construct 12 conjugacy class representatives of P6_3/mmc (origin at Wyckoff 2a inversion center)
tau_c = np.array([0.0, 0.0, 0.5])
classes_P63mmc = [
    ("E",       np.eye(3),                                 np.zeros(3), False),
    ("2C6",     rot_z(np.pi / 3.0),                        tau_c,       True),
    ("2C3",     rot_z(2.0 * np.pi / 3.0),                  np.zeros(3), False),
    ("C2",      rot_z(np.pi),                              tau_c,       True),
    ("3C2'",    rot_axis_inplane(np.pi / 6.0),             np.zeros(3), False),  # preserves 2c
    ("3C2''",   rot_axis_inplane(0.0),                     tau_c,       True),   # swaps 2c
    ("I",       -np.eye(3),                                np.zeros(3), True),
    ("2S3",     -rot_z(np.pi / 3.0),                       tau_c,       False),  # -C6 = S3? Wait: check S3 = sigma_h C3!
    ("2S6",     -rot_z(2.0 * np.pi / 3.0),                 np.zeros(3), True),   # I * C3 = S6^-1
    ("sigma_h", np.diag([1.0, 1.0, -1.0]),                 tau_c,       False),  # {sigma_h | c/2} preserves 2c
    ("3sig_d",  -rot_axis_inplane(np.pi / 6.0),            tau_c,       False),  # mirror perp to y-like axis
    ("3sig_v",  -rot_axis_inplane(0.0),                    np.zeros(3), True),   # mirror x -> -x swaps 2c? Check below!
]
# Wait: verify EVERY operation {R | tau} maps {pos1, pos2} onto {pos1, pos2} mod lattice A_lat!
# Note: in D_6h: S3 = sigma_h * C3 = -rot_z(pi/3 + pi)? Wait: rot_z(2pi/3) * diag(1,1,-1) = -rot_z(-pi/3),
# and S6 = I * C3 = -rot_z(2pi/3)! Let's check exact sublattice action directly from pos1, pos2!
def check_spacegroup_op(R, tau):
    """Verify {R|tau} maps Wyckoff 2c sites onto themselves mod Bravais lattice,
    returning sublattice permutation matrix P_sub (s0 or sx) and phase shifts."""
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

# Build verified exact 12 conjugacy classes of P6_3/mmc (origin at 2a):
exact_classes = []
candidates = [
    ("E",       np.eye(3),                              np.zeros(3)),
    ("2C6",     rot_z(np.pi / 3.0),                     tau_c),
    ("2C3",     rot_z(2.0 * np.pi / 3.0),               np.zeros(3)),
    ("C2",      rot_z(np.pi),                           tau_c),
    ("3C2'",    rot_axis_inplane(np.pi / 2.0),          tau_c),       # x -> -x, y -> y, z -> -z + 1/2 -> check!
    ("3C2''",   rot_axis_inplane(0.0),                  np.zeros(3)), # x -> x, y -> -y, z -> -z -> swaps 2c!
    ("I",       -np.eye(3),                             np.zeros(3)),
    ("2S3",     np.diag([1.0, 1.0, -1.0]) @ rot_z(2.0 * np.pi / 3.0), tau_c),
    ("2S6",     -rot_z(2.0 * np.pi / 3.0),              np.zeros(3)),
    ("sigma_h", np.diag([1.0, 1.0, -1.0]),              tau_c),
    ("3sig_d",  -rot_axis_inplane(0.0),                 np.zeros(3)), # x -> -x, y -> y, z -> z (preserves 2c!)
    ("3sig_v",  -rot_axis_inplane(np.pi / 2.0),         tau_c),       # x -> x, y -> -y, z -> z+1/2 (swaps 2c!)
]
for name, R, tau in candidates:
    perm, shifts = check_spacegroup_op(R, tau)
    assert perm is not None, f"Operation {name} failed Wyckoff 2c closure!"
    exact_classes.append((name, R, tau, perm, shifts))

# Check exact D_6h character table for E_2u, E_1g, E_1u, B_2u
# Columns: [E, 2C6, 2C3, C2, 3C2', 3C2'', I, 2S3(=I*C6), 2S6(=I*C3), sigma_h, 3sig_d, 3sig_v]
char_ref = {
    "E2u": [2, -1, -1,  2,  0,  0, -2,  1,  1, -2,  0,  0],
    "E1g": [2,  1, -1, -2,  0,  0,  2,  1, -1, -2,  0,  0],
    "E1u": [2,  1, -1, -2,  0,  0, -2, -1,  1,  2,  0,  0],
    "B2u": [1, -1,  1, -1,  1, -1, -1,  1, -1,  1,  1, -1],
}

# Canonical sublattice-position Bloch basis (Yanase 2016):
# Under g = {R|tau}: U_g(k) = P_sub(g) kron U_spin(R) * exp(-i (Rk).tau).
# Since exp(-i (Rk).tau) cancels in U_g(k) Delta(k) U_g(-k)^T, Delta'(Rk) = U_g Delta(k) U_g^T!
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

# Test at 3 generic k-points to extract exact 2x2 representation matrices D(g)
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

# Verify exact characters AND exact partner-matrix alignment between E2u_f, E2u_ss, E2u_fd!
for ch, irrep in [("E2u_f", "E2u"), ("E2u_ss", "E2u"), ("E2u_fd", "E2u"), ("E1g", "E1g"), ("E1u", "E1u")]:
    chars = [np.trace(M).real for M in rep_mats[ch]]
    char_err = np.max(np.abs(np.array(chars) - np.array(char_ref[irrep])))
    print(f"  {ch:8s} ({irrep}): max_closure_err={max_fit_err[ch]:.2e}, max_char_err={char_err:.2e}, chars={[int(round(c)) for c in chars]}")
    assert max_fit_err[ch] < 1e-13 and char_err < 1e-13

# Partner-matrix alignment across ALL 12 classes:
align_ss = max(np.linalg.norm(rep_mats["E2u_f"][i] - rep_mats["E2u_ss"][i]) for i in range(12))
align_fd = max(np.linalg.norm(rep_mats["E2u_f"][i] - rep_mats["E2u_fd"][i]) for i in range(12))
print(f"  Partner-matrix alignment ||D(E2u_f) - D(E2u_ss)||_max = {align_ss:.2e}")
print(f"  Partner-matrix alignment ||D(E2u_f) - D(E2u_fd)||_max = {align_fd:.2e}")
assert align_ss < 1e-13 and align_fd < 1e-13

# Explicit check of 6_3 screw {C6z|c/2} and inversion I sublattice permutation:
c6_perm = exact_classes[1][3]
I_perm = exact_classes[6][3]
c3v_indices = [0, 2, 10]  # E, 2C3, 3sig_d (the exact operations preserving Wyckoff 2c sublat 1 & z=0!)
for idx in c3v_indices:
    assert exact_classes[idx][3] == [0, 1], f"{exact_classes[idx][0]} must preserve sublattices!"
c3v_chars_e2u = [round(np.trace(rep_mats["E2u_ss"][i]).real) for i in c3v_indices]
c3v_chars_e1g = [round(np.trace(rep_mats["E1g"][i]).real) for i in c3v_indices]
print(f"  6_3 screw sublattice perm={c6_perm} (swaps 1<->2), Inversion I perm={I_perm} (swaps 1<->2)")
print(f"  (0001) C_3v chars (E, 2C3, 3sig_d): E2u|C3v = {c3v_chars_e2u}, E1g|C3v = {c3v_chars_e1g} (IDENTICAL irrep E!)")
assert c6_perm == [1, 0] and I_perm == [1, 0] and c3v_chars_e2u == c3v_chars_e1g == [2, -1, 0]

# Exact bulk PT Kramers band-basis projection at generic k = (2.8, 0.4, 1.1) (canonical gauge)
kx_g, ky_g, kz_g = 2.8, 0.4, 1.1
xi_p0, gz_u0, rx_u0, ry_u0, S_u0, _, _, _, _ = eval_lattice_funcs(kx_g, ky_g)
tp_t, alpha_t, tz_t = 0.4, 1.0, -2.0
xi_t = xi_p0 + 2.0 * tz_t * np.cos(kz_g) - xi_p0
gz_t = alpha_t * gz_u0
ak_can = 2.0 * tp_t * np.cos(0.5 * kz_g) * S_u0
ak_t = tp_t * (1.0 + np.exp(-1.0j * kz_g)) * S_u0  # periodic gauge (used in Suite 2)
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
# SUITE 2: THEOREM 1 — STAGGERED CHIRAL SYMMETRY, WINDINGS, PERTURBATION & GOR'KOV
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 2: THEOREM 1 — STAGGERED SPIN-SINGLET E2u PROTECTION & GOR'KOV MIXING")
print("=" * 78)

Gamma_p = np.kron(sx, np.kron(s0, sy))
Gamma_m = np.kron(sx, np.kron(sz, sy))

# Exact 8x8 Nambu blocks at k=(2.8, 0.4, 1.1) with CORRECT tau_0 for H_KM!
phi_ss = np.angle(rx_u0 - 1.0j * ry_u0)
U_phi = np.diag([np.exp(0.5j * phi_ss)] * 4 + [np.exp(-0.5j * phi_ss)] * 4)
H_xi_8 = (2.0 * np.cos(kz_g) - 0.5) * np.kron(sz, np.kron(s0, s0))
H_KM_8 = 1.3 * gz_u0 * np.kron(s0, np.kron(sz, sz))  # EXACT: -H_KM^T(-k) = +alpha*gz*sz*sz => tau_0!
P_R_ml = np.diag([1.0, 0.6065])
H_R_8 = np.block([
    [0.9 * np.kron(P_R_ml, sx * ry_u0 - sy * rx_u0), np.zeros((4, 4))],
    [np.zeros((4, 4)), 0.9 * np.kron(P_R_ml, sx * ry_u0 + sy * rx_u0)],
])
H_int_e = np.kron(np.array([[0, 1], [0, 0]]), ak_t * s0) + np.kron(np.array([[0, 0], [1, 0]]), np.conj(ak_t) * s0)
H_inter_8 = np.block([[H_int_e, np.zeros((4, 4))], [np.zeros((4, 4)), -H_int_e]])
D_ss_8raw = 0.2 * np.sin(kz_g) * (rx_u0 - 1.0j * ry_u0) * np.kron(sz, isy)
H_Dss_8 = U_phi.conj().T @ np.block([[np.zeros((4, 4)), D_ss_8raw], [D_ss_8raw.conj().T, np.zeros((4, 4))]]) @ U_phi

for lbl, M in [("H_xi", H_xi_8), ("H_KM (tau_0 sz sz)", H_KM_8), ("H_Rashba (multilayer)", H_R_8),
               ("H_Delta_ss (rotated)", H_Dss_8), ("H_inter (tp a_k)", H_inter_8)]:
    ac_p = np.linalg.norm(Gamma_p @ M + M @ Gamma_p)
    ac_m = np.linalg.norm(Gamma_m @ M + M @ Gamma_m)
    co_m = np.linalg.norm(Gamma_m @ M - M @ Gamma_m)
    print(f"  {lbl:22s} | ||{{G+,M}}||={ac_p:.2e} | ||{{G-,M}}||={ac_m:.2e} | ||[G-,M]||={co_m:.2e}")
    assert ac_p < 1e-14
    if "inter" in lbl:
        assert co_m < 1e-14 and ac_m > 1.0
    else:
        assert ac_m < 1e-14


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
        dHe = np.kron(s0, dxi * s0)
        dHh = -dHe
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


# Closed-form geometric-series perturbation theory vs exact slab diagonalization
def exact_1d_zero_mode(eps0, tz, D_abs):
    a_p = abs(tz) + 0.5 * D_abs
    a_m = abs(tz) - 0.5 * D_abs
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
                        hz=0.0, hx=0.0, Nz=80, e_cut=0.25):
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


def bulk_gap_1d(kx, ky, t, tz, tp, alpha, mu, mode, D_val):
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
        H = np.block([[He, D], [D.conj().T, -Hm.T]])
        emin = min(emin, float(np.min(np.abs(np.linalg.eigvalsh(H)))))
    return emin


print("  Analytical perturbation formula vs Nz=100 slab (lam_R=0, k=(2.8,0.4)):")
for a_v in [0.5, 1.0, 1.5]:
    E_an, _ = analytic_pert_E_zbs(kx_g, ky_g, -2.0, 0.02, a_v, 0.20)
    E_sl = build_and_diag_slab(kx_g, ky_g, 1.0, -2.0, 0.02, a_v, xi_p0, "ss", 0.20, lam_R=0.0, Nz=100)[0]
    rel = abs(E_an - E_sl) / E_sl
    print(f"    alpha={a_v:.1f}, tp=0.02 | E_analytic={E_an:.6f}, E_slab={E_sl:.6f}, rel_err={rel:.4e}")
    assert rel < 5e-3

# Multi-layer Rashba comparison at generic k=(2.8, 0.4), lam_R = 1.0, ell_R = 1.0c:
print("  Multi-layer Rashba (lam_R=1.0, ell_R=1.0c) at generic k=(2.8,0.4):")
for m_lbl, mode_k in [("f-wave triplet E2u", "f0"), ("staggered singlet E2u", "ss"), ("uniform singlet E1g", "e1g")]:
    for a_v, tp_v in [(1.0, 0.0), (1.0, 0.1), (1.5, 0.4)]:
        bg = bulk_gap_1d(kx_g, ky_g, 1.0, -2.0, tp_v, a_v, xi_p0, mode_k, 0.20)
        st = build_and_diag_slab(kx_g, ky_g, 1.0, -2.0, tp_v, a_v, xi_p0, mode_k, 0.20, lam_R=1.0, ell_R=1.0, Nz=90, e_cut=bg * 0.98)
        ratios = [round(e / bg, 5) for e in st[:2]]
        print(f"    {m_lbl:22s} (alpha={a_v:.1f}, tp={tp_v:.1f}) | bg={bg:.4f} | E_ZBS/bg = {ratios}")
        if mode_k == "ss" and tp_v == 0.0:
            assert ratios[0] < 5e-4
        if mode_k == "ss" and a_v == 1.0 and tp_v == 0.1:
            assert ratios[0] < 0.035
        if mode_k == "f0" and a_v == 1.0 and tp_v == 0.1:
            assert ratios[0] > 0.40

# Slab thickness convergence check (Nz = 60 vs 80):
e60 = build_and_diag_slab(kx_g, ky_g, 1.0, -2.0, 0.1, 1.0, xi_p0, "ss", 0.20, lam_R=1.0, ell_R=1.0, Nz=60)[0]
e80 = build_and_diag_slab(kx_g, ky_g, 1.0, -2.0, 0.1, 1.0, xi_p0, "ss", 0.20, lam_R=1.0, ell_R=1.0, Nz=80)[0]
print(f"  Slab Nz convergence (ss, alpha=1.0, tp=0.1, lam_R=1.0): E(Nz=60)={e60:.6f}, E(Nz=80)={e80:.6f}, diff={abs(e60-e80):.2e}")
assert abs(e60 - e80) < 1e-4


# Bulk Gor'kov pair-susceptibility correlation |chi_{f,ss}| / sqrt(chi_ff * chi_ss)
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
    ("Gamma-FS (Yanase)", (1.0, 4.0, 1.0, 2.0, 10.0)),
    ("A-FS (Yanase)",     (1.0, -4.0, 1.0, 2.0, 12.0)),
    ("K-FS (Yanase)",     (1.0, -1.0, 0.4, 1.2, -5.2)),
]:
    fp, fm, c_fss = gorkov_pair_corr(*pars)
    print(f"    {fs_lbl:18s} | DOS(+/-)=({fp:.3f},{fm:.3f}) | corr(f,ss) = {c_fss:+.4f}")
    assert abs(c_fss) > 0.55


# ==============================================================================
# SUITE 3: THEOREM 2 — K-VALLEY PURE SPIN-TRIPLET E2u PROTECTION
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 3: THEOREM 2 — K-VALLEY PURE TRIPLET d||c E2u RASHBA-NULL PROTECTION")
print("=" * 78)

K_pt = np.array([4.0 * np.pi / 3.0, 0.0])
_, gz_K, rx_K, ry_K, S_K, fd1_K, fd2_K, _, _ = eval_lattice_funcs(K_pt[0], K_pt[1])
print(f"  Exact K-point values: |gz(K)|={abs(gz_K):.6f} (3sqrt(3)/2={1.5*np.sqrt(3):.6f}), |gR(K)|={np.hypot(rx_K,ry_K):.2e}, |S(K)|={abs(S_K):.2e}")
assert abs(abs(gz_K) - 1.5 * np.sqrt(3.0)) < 1e-14 and np.hypot(rx_K, ry_K) < 1e-14 and abs(S_K) < 1e-14


def sr_multilayer_ldos(kx, ky, t, tz, tp, alpha, mu, mode, D_val, lam_R=0.5, ell_R=1.0,
                       eta1=1.0, eta2=1.0j, hz=0.0, hx=0.0, omegas=None, eta=0.004, n_surf=4):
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


def bz_surface_ldos(t, tz, tp, alpha, mu, mode, D_val, lam_R, omegas, Nk=20, eta=0.004,
                    eta1=1.0, eta2=1.0j, hz=0.0, hx=0.0):
    u = (np.arange(Nk) + 0.5) / Nk; v = (np.arange(Nk) + 0.5) / Nk
    uu, vv = np.meshgrid(u, v, indexing="ij")
    kxs = (uu * b1[0] + vv * b2[0]).ravel()
    kys = (uu * b1[1] + vv * b2[1]).ravel()
    tot = np.zeros(len(omegas)); norm = 0.0
    for kx, ky in zip(kxs, kys):
        xi_p0, gz_u, _, _, S_u, _, _, _, _ = eval_lattice_funcs(kx, ky)
        xi_p = t * xi_p0 - mu
        if abs(xi_p) > 2.0 * abs(tz) + np.hypot(alpha * gz_u, 2.0 * abs(tp) * abs(S_u)) + 0.4:
            continue
        tot += sr_multilayer_ldos(kx, ky, t, tz, tp, alpha, mu, mode, D_val, lam_R=lam_R,
                                  eta1=eta1, eta2=eta2, hz=hz, hx=hx, omegas=omegas, eta=eta)
        norm += sr_multilayer_ldos(kx, ky, t, tz, tp, alpha, mu, "norm", 0.0, lam_R=lam_R,
                                   omegas=np.array([0.0]), eta=eta)[0]
    return tot / norm


# Bisset et al. symmorphic 1-band control (tp=0, alpha=0, mu=0.3, t=1, tz=1, D=0.05) vs P6_3/mmc K-FS:
oms_k = np.linspace(0.0, 0.10, 21)
sym_f0_lr0 = bz_surface_ldos(1.0, 1.0, 0.0, 0.0, 0.3, "f0", 0.05, 0.0, oms_k, Nk=14)
sym_f0_lr5 = bz_surface_ldos(1.0, 1.0, 0.0, 0.0, 0.3, "f0", 0.05, 0.5, oms_k, Nk=14)
sym_e1g_lr5 = bz_surface_ldos(1.0, 1.0, 0.0, 0.0, 0.3, "e1g", 0.05, 0.5, oms_k, Nk=14)
print(f"  Symmorphic control (Bisset model): f0(lr=0) rho(0)={sym_f0_lr0[0]:.3f} -> f0(lr=0.5) rho(0)={sym_f0_lr5[0]:.3f} (DESTROYED); E1g(lr=0.5) rho(0)={sym_e1g_lr5[0]:.3f}")
assert sym_f0_lr0[0] > 2.0 and sym_f0_lr5[0] < 1.15 and sym_e1g_lr5[0] > 3.0

# Yanase-Shiozaki (2017) K-FS (t=1, tz=-1, tp=0.4, mu=-5.2) with multi-layer Rashba ell_R=1.0c:
for lbl, a_v, lr_v, e2_v, Nk_v in [
    ("K-FS Pure Triplet f0 (alpha=1.2, lr=0.0, Nk=20)", 1.2, 0.0, 1.0j, 20),
    ("K-FS Pure Triplet f0 (alpha=1.2, lr=0.5, Nk=20)", 1.2, 0.5, 1.0j, 20),
    ("K-FS Pure Triplet f0 (alpha=1.2, lr=0.5, Nk=24)", 1.2, 0.5, 1.0j, 24),
    ("K-FS Pure Triplet f0 (alpha=1.2, lr=1.0, Nk=20)", 1.2, 1.0, 1.0j, 20),
    ("K-FS Pure Triplet f0 CONTROL (alpha=0.0, lr=0.5)", 0.0, 0.5, 1.0j, 20),
    ("K-FS Pure Triplet f0 C-phase (alpha=1.2, lr=0.5)", 1.2, 0.5, 0.0,  20),
]:
    spec = bz_surface_ldos(1.0, -1.0, 0.4, a_v, -5.2, "f0", 0.05, lr_v, oms_k, Nk=Nk_v, eta2=e2_v)
    ipk = int(np.argmax(spec))
    print(f"  {lbl:52s} | rho(0)/rho_N={spec[0]:.3f}, peak_w={oms_k[ipk]:.3f}")
    if "CONTROL" in lbl:
        assert spec[0] < 1.05
    else:
        assert ipk == 0 and spec[0] > 2.5

# Single-k slab verification on K-FS at K+(0.35, 0.15):
bg_k = bulk_gap_1d(K_pt[0] + 0.35, K_pt[1] + 0.15, 1.0, -1.0, 0.4, 1.2, -5.2, "f0", 0.15)
st_k = build_and_diag_slab(K_pt[0] + 0.35, K_pt[1] + 0.15, 1.0, -1.0, 0.4, 1.2, -5.2, "f0", 0.15, lam_R=0.5, ell_R=1.0, Nz=80, e_cut=bg_k * 0.98)
print(f"  Single-k K+(0.35,0.15) pure triplet f0 (alpha=1.2, lam_R=0.5): E_ZBS/Delta_bulk = {st_k[0]/bg_k:.4f} (<< 0.10 Bisset HWHM)")
assert st_k[0] / bg_k < 0.02


# ==============================================================================
# SUITE 4: MULTI-SHEET GL C1, NONLINEAR CHIRAL DOMAIN WALL BVP & TETRACRITICAL
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 4: MICROSCOPIC GL C1, NONLINEAR CHIRAL WALL BVP & TETRACRITICAL POINT")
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
    ("Gamma-FS",    (1.0,  4.0, 1.0, 2.0, 10.0)),
    ("A-FS",        (1.0, -4.0, 1.0, 2.0, 12.0)),
    ("K-FS",        (1.0, -1.0, 0.4, 1.2, -5.2)),
    ("Cylindrical", (1.0,  0.5, 0.2, 1.0,  4.5)),
]:
    row = {}
    for m in ["E1g", "E2u_f", "E2u_ss", "E2u_fd", "E1u"]:
        cd, co = compute_gl_C1_band(*pars, m)
        row[m] = (cd, co)
    C1_table[fs_lbl] = row
    print(f"    {fs_lbl:11s} | E1g={row['E1g'][0]:+.3f} | E2u_f={row['E2u_f'][0]:+.3f} | E2u_ss={row['E2u_ss'][0]:+.3f} | E2u_fd={row['E2u_fd'][0]:+.3f} | E1u={row['E1u'][0]:+.3f}")
    assert row["E1g"][0] > 0.75 and row["E1u"][0] > 0.60 and row["E2u_ss"][0] > 0.75
    if fs_lbl != "K-FS":
        assert row["E2u_f"][0] < 0.0 and row["E2u_fd"][0] < 0.0
    else:
        assert row["E2u_f"][0] > 0.70

# Grid convergence check for Gamma-FS C1:
c_conv_1 = compute_gl_C1_band(1.0, 4.0, 1.0, 2.0, 10.0, "E1g", Nk=48, Nkz=96, beta_sm=12.0)[0]
c_conv_2 = compute_gl_C1_band(1.0, 4.0, 1.0, 2.0, 10.0, "E1g", Nk=64, Nkz=128, beta_sm=12.0)[0]
print(f"  C1 grid convergence (Gamma-FS E1g): (48,96)={c_conv_1:+.4f}, (64,128)={c_conv_2:+.4f}, diff={abs(c_conv_1-c_conv_2):.4f}")
assert abs(c_conv_1 - c_conv_2) < 0.015

# Multi-sheet E2u cancellation window vs uniformly positive E1g & E1u:
# Total C1^tot = sum_n w_n C1_n where w_n = K_{1,n} / sum_m K_{1,m}.
# Heavy Gamma+A f-wave gives C1_heavy ~ -0.14 (60% Gamma at -0.18 + 40% A at -0.07);
# K-FS / staggered-singlet channel gives C1_pos ~ +0.81.
C1_heavy_f = 0.60 * C1_table["Gamma-FS"]["E2u_f"][0] + 0.40 * C1_table["A-FS"]["E2u_f"][0]
C1_pos_avg = 0.50 * C1_table["K-FS"]["E2u_f"][0] + 0.50 * C1_table["Gamma-FS"]["E2u_ss"][0]
w_cancel = -C1_heavy_f / (C1_pos_avg - C1_heavy_f)
w_lo = (-0.093 - C1_heavy_f) / (C1_pos_avg - C1_heavy_f)
w_hi = (+0.115 - C1_heavy_f) / (C1_pos_avg - C1_heavy_f)
print(f"  Multi-sheet E2u cancellation: C1_heavy={C1_heavy_f:+.3f}, C1_pos={C1_pos_avg:+.3f} -> exact zero at w_pos={w_cancel:.3f}; |Delta B_SQUID|<=1.5 uT window: w_pos in [{w_lo:.3f}, {w_hi:.3f}]")
assert 0.08 < w_cancel < 0.22 and 0.20 < w_hi < 0.35

# Full 4x4 Matsubara Gor'kov cross-check on Gamma-FS (includes all inter-band terms!)
# Uses exact positive-Matsubara symmetry (2 Re sum_{w_n>0}) and shared G inversions across all 3 channels.
def gorkov_4x4_C1_all(t, tz, tp, alpha, mu, Nk=24, Nkz=32, T=0.15, n_mats=8):
    u = (np.arange(Nk) + 0.5) / Nk; v = (np.arange(Nk) + 0.5) / Nk
    uu, vv = np.meshgrid(u, v, indexing="ij")
    kx_a = (uu * b1[0] + vv * b2[0]).ravel(); ky_a = (uu * b1[1] + vv * b2[1]).ravel()
    kzs = (np.arange(Nkz) + 0.5) / Nkz * 2.0 * np.pi
    wns = (2 * np.arange(0, n_mats) + 1) * np.pi * T  # positive frequencies only (x2 Re)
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
        Pi = {m: np.zeros(2, dtype=float) for m in modes}  # diagonal [Pi_11, Pi_22]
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

# Exact coupled nonlinear 6-ODE GL + Maxwell chiral domain-wall BVP (García-Campos 2025/2026)
Phi0 = 2.067833848e-15
mu0 = 4.0 * np.pi * 1e-7
xi_expt = 11.0e-9
lam_p_900 = 900.0e-9
lam_p_750 = 750.0e-9
Bc_250 = Phi0 / (2.0 * np.sqrt(2.0) * np.pi * xi_expt * lam_p_750)
f_cond_250 = Bc_250**2 / (2.0 * mu0)


def solve_chiral_wall(C1, beta2_b1=0.54, L=700.0):
    c_eff = abs(C1)
    k_diag = 1.0 + C1
    b_perp = 0.5 + beta2_b1
    kappa = (lam_p_900 / xi_expt) * np.sqrt(1.0 + C1)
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
    x_m = L * np.sinh(5.0 * t_g) / np.sinh(5.0)
    th0 = 0.25 * np.pi * (1.0 + np.tanh(x_m / 2.0))
    yi = np.zeros((6, len(x_m))); yi[0] = np.cos(th0); yi[2] = np.sin(th0)
    sol = solve_bvp(ode, bc, x_m, yi, tol=1e-6, max_nodes=5000)
    assert sol.success
    x_e = L * np.sinh(5.0 * np.linspace(-1.0, 1.0, 1401)) / np.sinh(5.0)
    u, up, v, vp, a, B = sol.sol(x_e)
    B_sc = B * (kappa**2)
    dB_sc = float(np.max(B_sc) - np.min(B_sc))
    dB_an = (np.pi / 2.0) * c_eff / np.sqrt(1.0 + beta2_b1)
    # Wall energy at T=0.25 K (xi=11 nm, lam_p=750 nm)
    f_hom = -0.5 * (u**2 + v**2) + 0.25 * (u**4 + v**4) + b_perp * u**2 * v**2 + 0.25
    f_grad = 0.5 * k_diag * (up**2 + vp**2 + a**2 * (u**2 + v**2)) + c_eff * (up * vp - a**2 * u * v + a * (u * vp - v * up))
    f_mag = 0.5 * (kappa**2) * (B**2)
    I_dim = float(np.trapezoid(f_hom + f_grad + f_mag, x_e))
    gamma_SI = I_dim * (4.0 * f_cond_250) * (xi_expt / np.sqrt(1.0 + C1))

    def squid_sig(lam_p, z_sq=1.8e-6):
        lam = lam_p * np.sqrt(1.0 + C1)
        B_uT = (Phi0 / (2.0 * np.pi * lam**2)) * 1e6
        B_bulk = B_sc * B_uT
        B_surf = 0.5 * B_bulk  # Approximation (i) of 2512.03908
        x_phys = x_e * (lam / kappa)
        x_obs = np.linspace(-10e-6, 10e-6, 201)
        Bz = np.array([np.trapezoid(B_surf * (z_sq / np.pi) / ((xo - x_phys)**2 + z_sq**2), x_phys) for xo in x_obs])
        return float(np.max(B_bulk) - np.min(B_bulk)), float(np.max(Bz) - np.min(Bz))

    bb900, sq900 = squid_sig(lam_p_900)
    bb750, sq750 = squid_sig(lam_p_750)
    return dB_sc, dB_an, bb900, sq900, sq750, gamma_SI


print("  Exact nonlinear 6-ODE GL+Maxwell chiral domain wall (beta2/beta1=0.54, z=1.8 um, L=700 xi):")
for C1_v in [1.0, 0.95, 0.50, 0.115, 0.10, -0.093, -0.15, 0.0]:
    dBs, dBa, b9, s9, s7, gSI = solve_chiral_wall(C1_v)
    nl_corr = (1.0 - dBs / dBa) * 100.0 if dBa > 1e-12 else 0.0
    print(f"    C1={C1_v:+.3f} | NL_corr={nl_corr:4.1f}% | B_bulk(900)={b9:5.1f} uT | SQUID(900/750)={s9:4.2f}/{s7:4.2f} uT | gamma={gSI:.2e} J/m^2")
    if C1_v == 1.0:
        assert abs(nl_corr - 14.6) < 0.5 and 7.0 < s9 < 7.3 and 7.7 < s7 < 8.1
    if C1_v == 0.0:
        assert 5.0e-6 < gSI < 5.7e-6

# Convergence check in domain size L=700 vs L=900 for C1=1.0:
_, _, _, s9_700, _, _ = solve_chiral_wall(1.0, L=700.0)
_, _, _, s9_900, _, _ = solve_chiral_wall(1.0, L=900.0)
print(f"  Domain-wall BVP convergence: SQUID(L=700)={s9_700:.4f} uT, SQUID(L=900)={s9_900:.4f} uT, diff={abs(s9_700-s9_900):.2e}")
assert abs(s9_700 - s9_900) < 0.01

# Exact 60-level H||c tetracritical-point Landau-level secular equation (bulk constraint!)
def tetracritical_gap(C1, eps_g=1.0 / 3.0, N_LL=30):
    def eval_gap(h):
        M = np.zeros((2 * N_LL, 2 * N_LL), dtype=float)
        for n in range(N_LL):
            d = (1.0 + C1) * h * (2 * n + 1)
            M[n, n] = d; M[N_LL + n, N_LL + n] = d
            sbf = -0.5 + eps_g * (1.0 + C1) * h * (2 * n + 1)
            M[n, N_LL + n] = sbf; M[N_LL + n, n] = sbf
        for n in range(N_LL - 2):
            c = -C1 * h * np.sqrt((n + 1) * (n + 2))
            M[n, N_LL + n + 2] = c; M[N_LL + n + 2, n] = c
        ev = np.linalg.eigvalsh(M)
        return ev[1] - ev[0]
    h_nom = 0.5 / (eps_g * (1.0 + C1))
    hs = np.linspace(0.5 * h_nom, 1.5 * h_nom, 160)
    g1 = [eval_gap(h) for h in hs]
    im = int(np.argmin(g1))
    hs2 = np.linspace(hs[max(0, im - 2)], hs[min(len(hs) - 1, im + 2)], 160)
    return float(min(eval_gap(h) for h in hs2))


print("  Exact H||c bulk tetracritical-point avoided crossing (N_LL=30, Delta_Tc=50 mK):")
for C1_v in [0.0, 0.10, 0.20, 0.50, 0.95, 1.00, -0.15]:
    g30 = tetracritical_gap(C1_v, eps_g=1.0 / 3.0, N_LL=30)
    print(f"    C1={C1_v:+.2f} | Delta_T_rep / Delta_Tc = {g30:.4f} ({g30*50.0:5.2f} mK)")
    if C1_v == 1.0:
        g40 = tetracritical_gap(1.0, eps_g=1.0 / 3.0, N_LL=40)
        assert abs(g30 - g40) < 1e-6 and 9.8 < g30 * 50.0 < 10.2
    if C1_v == 0.10:
        assert g30 * 50.0 < 0.40
# Sensitivity to SBF gradient-anisotropy slope eps_g in [0.25, 0.40] at C1 = 0.95:
g_e25 = tetracritical_gap(0.95, eps_g=0.25, N_LL=30) * 50.0
g_e40 = tetracritical_gap(0.95, eps_g=0.40, N_LL=30) * 50.0
print(f"  Sensitivity at C1=0.95 (E1g): Delta_T_rep(eps_g=0.25)={g_e25:.2f} mK, (eps_g=1/3)={tetracritical_gap(0.95,1/3,30)*50:.2f} mK, (eps_g=0.40)={g_e40:.2f} mK")
assert g_e25 > g_e40 > 8.0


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


su_G, se_G = sheet_pauli_stats(1.0, 4.0, 1.0, 2.0, 10.0)
su_A, se_A = sheet_pauli_stats(1.0, -4.0, 1.0, 2.0, 12.0)
su_K, se_K = sheet_pauli_stats(1.0, -1.0, 0.4, 1.2, -5.2)
for lbl, su, se in [("Gamma-FS (alpha=2)", su_G, se_G), ("A-FS (alpha=2)", su_A, se_A), ("K-FS (alpha=1.2)", su_K, se_K)]:
    print(f"  {lbl:20s} | <sin^2 th>_FS = {su:.4f} | <sin^2 th>_E1g = {se:.4f} | E1g H_P^par/H_P^perp = {np.sqrt(2.0*se):.3f}")
# Node-protection anti-correlation on A-FS: E1g gap weight pushes <sin^2 th> UP from 0.819 to 0.951!
assert se_A > su_A + 0.10 and np.sqrt(2.0 * se_A) > 1.35

# Multi-sheet sensitivity across (w_G, w_A, w_K) with mu_perp^2 / mu_par^2 = 2.0:
for wG, wA, wK in [(0.55, 0.35, 0.10), (0.40, 0.50, 0.10), (0.0, 1.0, 0.0)]:
    r_tot = np.sqrt(2.0 * (wG * se_G + wA * se_A + wK * se_K))
    print(f"  Multi-sheet E1g (w_G={wG:.2f}, w_A={wA:.2f}, w_K={wK:.2f}) -> H_P^par/H_P^perp = {r_tot:.3f} (WRONG SIGN vs expt Hc2_par/Hc2_perp=0.75!)")
    assert r_tot > 1.25


# ==============================================================================
# SUITE 6: FALSIFIABLE (0001) STM ZEEMAN-ANISOTROPY DISCRIMINANT & TUNNELING
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 6: FALSIFIABLE (0001) STM ZEEMAN-ANISOTROPY DISCRIMINANT & TUNNELING")
print("=" * 78)

# Vacuum tunneling factor at K vs Gamma for UPt3 (a=5.764 A, Phi=4.5 eV, z=5 A):
hbar = 1.054571817e-34; me = 9.1093837015e-31; eV = 1.602176634e-19
a_UPt3 = 5.764e-10; Phi_vac = 4.5 * eV; z_tip = 5.0e-10
K_inv_m = 4.0 * np.pi / (3.0 * a_UPt3)
kap_0 = np.sqrt(2.0 * me * Phi_vac) / hbar
kap_K = np.sqrt(kap_0**2 + K_inv_m**2)
T_ratio_K = np.exp(-2.0 * (kap_K - kap_0) * z_tip)
print(f"  Vacuum tunneling K/Gamma at z=5 A (a=5.764 A, Phi=4.5 eV): |K|={K_inv_m*1e-10:.3f} A^-1, dkap={(kap_K-kap_0)*1e-10:.3f} A^-1, ratio={T_ratio_K:.3f}")
assert 0.08 < T_ratio_K < 0.15

# Full 2D-BZ-integrated multi-layer Sancho-Rubio Zeeman anisotropy (H||c vs H perp c with chi_perp/chi_par = 2):
oms_z = np.linspace(0.0, 0.06, 13)
hz_val = 0.015
hx_val = hz_val * np.sqrt(2.0)

for lbl, pars, mode_k in [
    ("E2u Pure Triplet f0 (K-FS)",        (1.0, -1.0, 0.4, 1.2, -5.2), "f0"),
    ("E2u Staggered Singlet (K-FS)",      (1.0, -1.0, 0.4, 1.2, -5.2), "ss"),
    ("E1g Uniform Singlet (Gamma-FS)",    (1.0,  4.0, 1.0, 1.0, 10.0), "e1g"),
]:
    r0 = bz_surface_ldos(*pars, mode_k, 0.06, 0.5, oms_z, Nk=16, hz=0.0, hx=0.0)
    rz = bz_surface_ldos(*pars, mode_k, 0.06, 0.5, oms_z, Nk=16, hz=hz_val, hx=0.0)
    rx = bz_surface_ldos(*pars, mode_k, 0.06, 0.5, oms_z, Nk=16, hz=0.0, hx=hx_val)
    p0, pz, px = oms_z[int(np.argmax(r0))], oms_z[int(np.argmax(rz))], oms_z[int(np.argmax(rx))]
    print(f"  {lbl:32s} | B=0: rho(0)={r0[0]:6.3f} (w={p0:.3f}) | H||c: rho(0)={rz[0]:5.3f} (w={pz:.3f}) | H_perp: rho(0)={rx[0]:6.3f} (w={px:.3f})")
    if lbl.startswith("E2u"):
        # Strong H||c splitting, <0.5% change under H perp c!
        assert abs(rx[0] - r0[0]) / r0[0] < 0.005 and pz >= 0.010 and px == 0.0 and rz[0] < 0.25 * r0[0]
    else:
        # E1g splits MORE strongly under H perp c than under H||c!
        assert px > pz and rx[0] < rz[0] < 0.15 * r0[0]

print("\n" + "=" * 78)
print(f"ALL 6 VERIFICATION SUITES PASSED CLEANLY in {time.time() - t_start:.2f} s!")
print("=" * 78)
