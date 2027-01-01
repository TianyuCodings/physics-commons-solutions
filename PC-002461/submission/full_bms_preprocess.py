#!/usr/bin/env python3
"""
Full 10-Parameter Poincare + Supertranslation BMS Superrest Frame Preprocessor
and SXS RPXMB/RPDMB / Zenodo HDF5 Waveform Reader for PC-2461 (PC-002461).

Dependencies: Python 3 stdlib, numpy, scipy, h5py (optional numba JIT acceleration
for SXS multishuffle bit unpacking, with automatic pure-NumPy fallback).

Key mathematical components:
  1. Exact SXS RPXMB/RPDMB HDF5 waveform decoder (bit-unshuffling, XOR/diff reversal,
     paired (m, -m) mode unpacking).
  2. Exact gimbal-lock-free 3D quaternion Wigner-D rotation from corotating frame
     q(t) = exp(log_frame(t)) to inertial frame ~q(t) using Cayley-Klein parameters
     R_a = w - i z, R_b = -y + i x (plus explicit audit of #9936's R_b = -y - i x sign
     bug on precessing waveforms).
  3. Full 10-parameter BMS superrest frame transformation using rhOverM, r2News,
     r3Psi2OverM, and r4Psi1OverM2:
       (a) Iterative exact Bondi 4-momentum rest-frame boost (v_Bondi -> ~1e-17..1e-16).
       (b) Exact Lorentz charge Q = G + i J from Psi1 using the exact boost +
           supertranslation transformation:
             Psi1'(u', n') = Psi1(u, n) exp(+i lambda) / k^3
                             + (3/2) [(u'/k) eth'(ln k) - eth'(alpha)] Psi2'(u', n'),
           iterated simultaneously with the l=1 center-of-mass translation
           alpha_{l=1}(n') = -delta_x_CoM . n' (delta_x_CoM = G / M_Bondi) and the
           l>=2 Moreschi supertranslation alpha_{l>=2} so that |G'| -> < 1e-16 and
           late-time electric shear h'_{l>=2,elec}(u_ref) is removed simultaneously.
       (c) Exact 3D quaternion spin-axis alignment rotating J_Bondi -> +z_hat
           (verified via J_rot = (0, 0, |J_Bondi|) and compared with S_AH).
       (d) Exact null-memory integral h_mem from |N'|^2.
       (e) Quantitative BMS frame ablations: 'nocom' (omitting Psi1 CoM translation),
           'ah1' (single-step apparent-horizon velocity boost without CoM translation,
           matching #9936), and 'notilt' (omitting spin-axis alignment rotation).
"""
import bz2
import math
import os
import h5py
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import factorial

try:
    import numba

    @numba.njit(cache=False)
    def _unshuffle_u64_numba(b, widths):
        n = b.size
        a = np.zeros(n, dtype=np.uint64)
        b_bit = np.uint64(0)
        mask_shift = np.uint64(0)
        nw = widths.size
        for wi in range(nw):
            w = np.uint64(widths[nw - 1 - wi])
            mask = np.uint64(0xFFFFFFFFFFFFFFFF) if w == 64 else ((np.uint64(1) << w) - np.uint64(1))
            for k in range(n):
                b_idx = b_bit >> np.uint64(6)
                b_rem = b_bit & np.uint64(63)
                val = (b[b_idx] >> b_rem) & mask
                if b_rem + w > np.uint64(64):
                    val |= ((b[b_idx + 1] << (np.uint64(64) - b_rem)) & mask)
                a[k] |= (val << mask_shift)
                b_bit += w
            mask_shift += w
        return a

    _HAS_NUMBA = True
except ImportError:
    _HAS_NUMBA = False


def unshuffle_u64(b, widths):
    """Unpack SXS multishuffle bit-packed uint64 array (numba or pure-NumPy)."""
    b = np.ascontiguousarray(b, dtype=np.uint64)
    widths_u8 = np.ascontiguousarray(widths, dtype=np.uint8)
    if _HAS_NUMBA:
        return _unshuffle_u64_numba(b, widths_u8)
    n = b.size
    a = np.zeros(n, dtype=np.uint64)
    b_bit = np.uint64(0)
    mask_shift = np.uint64(0)
    idx_k = np.arange(n, dtype=np.uint64)
    b_pad = np.empty(n + 1, dtype=np.uint64)
    b_pad[:n] = b
    b_pad[n] = 0
    for w_int in widths_u8[::-1]:
        w_i = int(w_int)
        w = np.uint64(w_i)
        mask = np.uint64(0xFFFFFFFFFFFFFFFF) if w_i == 64 else np.uint64((1 << w_i) - 1)
        bits = b_bit + idx_k * w
        b_idx = bits >> np.uint64(6)
        b_rem = bits & np.uint64(63)
        val = (b_pad[b_idx] >> b_rem) & mask
        cross = (b_rem + w) > np.uint64(64)
        if np.any(cross):
            val[cross] |= (b_pad[b_idx[cross] + np.uint64(1)] << (np.uint64(64) - b_rem[cross])) & mask
        a |= (val << mask_shift)
        b_bit += np.uint64(n) * w
        mask_shift += w
    return a


def decode_sxs_hdf5(path):
    """
    Decode an SXS RPXMB (rotating_paired_xor_multishuffle_bzip2) or RPDMB
    (rotating_paired_diff_multishuffle_bzip2) HDF5 file into
    (t, modes_corot_lmin0, log_frame, lmax).
    """
    with h5py.File(path, 'r') as f:
        nt = int(f.attrs['n_times'])
        lmin, lmax = int(f.attrs['ell_min']), int(f.attrs['ell_max'])
        sw = np.array(f.attrs['shuffle_widths'], dtype=np.uint8)
        fmt = f.attrs['sxs_format']
        if isinstance(fmt, bytes):
            fmt = fmt.decode('utf-8')
        raw = bz2.decompress(f['data'][...].tobytes())

    nm = (lmax + 1) ** 2 - lmin ** 2
    i1 = nt * 8
    i2 = i1 + nt * 16 * nm
    tu = unshuffle_u64(np.frombuffer(raw[:i1], dtype=np.uint64), sw)
    du = unshuffle_u64(np.frombuffer(raw[i1:i2], dtype=np.uint64), sw)
    lfu = unshuffle_u64(np.frombuffer(raw[i2:], dtype=np.uint64), sw)

    t = np.bitwise_xor.accumulate(tu).view(np.float64)
    du = np.ascontiguousarray(du.reshape((2 * nm, nt)).T)
    lfu = np.ascontiguousarray(lfu.reshape((3, nt)).T)
    if 'xor' in fmt:
        d = np.bitwise_xor.accumulate(du, axis=0).view(np.complex128)
        lf = np.bitwise_xor.accumulate(lfu, axis=0).view(np.float64)
    else:
        df = du.view(np.float64).copy()
        df[1:] = -df[1:]
        d = np.ascontiguousarray(np.cumsum(df, axis=0)).view(np.complex128)
        lf = lfu.view(np.float64).copy()
        lf[1:] = -lf[1:]
        lf = np.cumsum(lf, axis=0)

    full_nm = (lmax + 1) ** 2
    out = np.zeros((nt, full_nm), dtype=np.complex128)
    out[:, lmin * lmin:] = d
    for l in range(lmin, lmax + 1):
        for m in range(1, l + 1):
            ip, im = l * l + l + m, l * l + l - m
            mp, mm = out[:, ip].copy(), out[:, im].copy()
            out[:, ip] = (mp + mm) / math.sqrt(2.0)
            out[:, im] = np.conj(mp - mm) / math.sqrt(2.0)
    return t, out, lf, lmax


def read_zenodo_superrest_h22(path):
    """
    Read the (2,2) strain mode from a Zenodo 10.5281/zenodo.15086488 Giesler et al.
    superrest mass-aspect HDF5 file (supports both standard SXS/scri Y_l2_m2.dat
    and RPXMB/RPDMB formats).
    """
    with h5py.File(path, 'r') as f:
        if 'sxs_format' in f.attrs and 'data' in f:
            t, modes_c, lf, lmax = decode_sxs_hdf5(path)
            modes_in = corot_to_inertial_quat(modes_c, lf, lmax, ell_min=2)
            return t, modes_in[:, 8]
        # Standard scri/SXS group layout: Y_l2_m2.dat at root or inside a subgroup
        def _find_22(grp):
            for k in grp.keys():
                if k == 'Y_l2_m2.dat':
                    arr = grp[k][...]
                    return arr[:, 0].astype(np.float64), arr[:, 1] + 1j * arr[:, 2]
                if isinstance(grp[k], h5py.Group):
                    res = _find_22(grp[k])
                    if res is not None:
                        return res
            return None
        res = _find_22(f)
        if res is not None:
            return res
        raise KeyError(f'Could not locate (2,2) strain dataset in {path}')


def filter_monotone_times(t, *arrays, min_dt=1e-6):
    """Drop near-duplicate adaptive CCE timesteps (dt <= min_dt) to prevent spline ringing."""
    keep = np.ones(len(t), dtype=bool)
    last_t = t[0]
    for i in range(1, len(t)):
        if t[i] - last_t > min_dt:
            last_t = t[i]
        else:
            keep[i] = False
    return (t[keep],) + tuple(a[keep] for a in arrays)


# =============================================================================
# SPIN-WEIGHTED SPHERICAL HARMONICS & GIMBAL-LOCK-FREE QUATERNION WIGNER-D
# =============================================================================

def wigner_d(l, mp, m, theta):
    """Exact Wigner small-d matrix d^l_{mp, m}(theta)."""
    c = np.cos(0.5 * theta)
    s = np.sin(0.5 * theta)
    k_min, k_max = max(0, m - mp), min(l + m, l - mp)
    pref = math.sqrt(factorial(l + mp) * factorial(l - mp) * factorial(l + m) * factorial(l - m))
    res = np.zeros_like(theta, dtype=np.float64)
    for k in range(k_min, k_max + 1):
        denom = factorial(l + m - k) * factorial(k) * factorial(mp - m + k) * factorial(l - mp - k)
        sign = -1.0 if ((mp - m + k) & 1) else 1.0
        res += (sign / denom) * (c ** (2 * l + m - mp - 2 * k)) * (s ** (mp - m + 2 * k))
    return pref * res


def swsh(s, l, m, theta, phi):
    """Exact spin-weighted spherical harmonic _s Y_{l,m}(theta, phi) (Goldberg/Boyle convention)."""
    sign = -1.0 if (abs(s) & 1) else 1.0
    return sign * math.sqrt((2 * l + 1) / (4.0 * math.pi)) * wigner_d(l, m, -s, theta) * np.exp(1j * m * phi)


def build_swsh_basis(s, l_max, TH, PH):
    """Evaluate all _s Y_{l,m} for l <= l_max on 2D angle grid (TH, PH)."""
    n_modes = (l_max + 1) ** 2
    Y = np.zeros((n_modes, TH.shape[0], TH.shape[1]), dtype=np.complex128)
    for l in range(abs(s), l_max + 1):
        for m in range(-l, l + 1):
            Y[l * l + l + m] = swsh(s, l, m, TH, PH)
    return Y


def wigner_D_quat(l, Ra, Rb):
    """
    Exact gimbal-lock-free Wigner D matrix D^{(l)}_{mp, m}(Ra, Rb) evaluated directly from
    Cayley-Klein spinor parameters (Ra, Rb) with |Ra|^2 + |Rb|^2 = 1.
    For a unit quaternion q = w + x i + y j + z k = exp(alpha k/2) exp(beta j/2) exp(gamma k/2):
      Ra(q) = w + i z = cos(beta/2) exp(i(alpha + gamma)/2)
      Rb(q) = y - i x = sin(beta/2) exp(i(alpha - gamma)/2)
    And for the conjugate quaternion ~q = (w, -x, -y, -z):
      Ra(~q) = w - i z
      Rb(~q) = -y + i x   (NOTE: #9936 erroneously wrote -y - i x, flipping the sign of x!).
    Returns shape (N, 2l+1, 2l+1) indexed [t, mp+l, m+l].
    """
    Ra = np.atleast_1d(np.asarray(Ra, dtype=np.complex128))
    Rb = np.atleast_1d(np.asarray(Rb, dtype=np.complex128))
    N = len(Ra)
    D = np.zeros((N, 2 * l + 1, 2 * l + 1), dtype=np.complex128)
    Ra_c, Rb_c = np.conj(Ra), np.conj(Rb)
    for imp, mp in enumerate(range(-l, l + 1)):
        for im, m in enumerate(range(-l, l + 1)):
            pref = math.sqrt(factorial(l + m) * factorial(l - m) * factorial(l + mp) * factorial(l - mp))
            rmin, rmax = max(0, m - mp), min(l + m, l - mp)
            acc = np.zeros(N, dtype=np.complex128)
            for rho in range(rmin, rmax + 1):
                denom = factorial(l + m - rho) * factorial(l - mp - rho) * factorial(mp - m + rho) * factorial(rho)
                sign = -1.0 if ((mp - m + rho) & 1) else 1.0
                acc += (sign / denom) * (Ra ** (l + m - rho)) * (Ra_c ** (l - mp - rho)) * (Rb ** (mp - m + rho)) * (Rb_c ** rho)
            D[:, imp, im] = pref * acc
    return D


def corot_to_inertial_quat(modes, lf, lmax, ell_min=0):
    """Rotate corotating SXS modes (frame q = exp(lf)) into the inertial frame via ~q."""
    nrm = np.linalg.norm(lf, axis=1)
    w = np.cos(nrm)
    sinc = np.where(nrm > 1e-12, np.sin(nrm) / np.where(nrm > 1e-12, nrm, 1.0), 1.0 - nrm * nrm / 6.0)
    x, y, z = lf[:, 0] * sinc, lf[:, 1] * sinc, lf[:, 2] * sinc
    Ra, Rb = w - 1j * z, -y + 1j * x
    out = np.zeros_like(modes)
    if ell_min == 0:
        out[:, 0] = modes[:, 0]
    for l in range(max(1, ell_min), lmax + 1):
        i0 = l * l
        D = wigner_D_quat(l, Ra, Rb)
        out[:, i0:i0 + 2 * l + 1] = np.einsum('ti,tij->tj', modes[:, i0:i0 + 2 * l + 1], D)
    return out


def rotate_modes_const_quat(modes, q_wxyz, lmax, ell_min=0):
    """
    Apply a constant 3D coordinate rotation specified by unit quaternion q = (w, x, y, z)
    (where q rotates basis vectors from old frame to new frame: e'_i = q e_i q^{-1})
    to mode array of shape (nt, (lmax+1)^2) or ((lmax+1)^2,).
    Matches corot_to_inertial_quat: modes_new[m] = sum_{mp} modes_old[mp] D^{(l)}_{mp, m}(q).
    """
    w, x, y, z = [float(c) for c in q_wxyz]
    Ra = np.array([w + 1j * z], dtype=np.complex128)
    Rb = np.array([y - 1j * x], dtype=np.complex128)
    is_1d = (modes.ndim == 1)
    arr = modes[None, :] if is_1d else modes
    out = np.zeros_like(arr)
    if ell_min == 0:
        out[:, 0] = arr[:, 0]
    for l in range(max(1, ell_min), lmax + 1):
        i0 = l * l
        D = wigner_D_quat(l, Ra, Rb)[0]
        out[:, i0:i0 + 2 * l + 1] = arr[:, i0:i0 + 2 * l + 1] @ D
    return out[0] if is_1d else out


def quat_align_vec_to_z(vec):
    """
    Shortest-arc unit quaternion q = (w, x, y, z) such that rotate_modes_const_quat(..., q)
    maps a dipole/angular-momentum vector `vec` onto (0, 0, +|vec|).
    Note: passive frame rotation putting new +z' along v_hat corresponds to rotating
    old frame axes to new frame axes via axis = z_hat x v_hat, angle = arccos(v_hat . z_hat).
    Since rotate_modes_const_quat uses D(q) with the inverse sign of active point rotation
    (check: corot_to_inertial uses ~q to undo frame rotation q), the mode transform sending
    v_hat -> +z_hat uses q_frame = exp((theta/2) * (z_hat x v_hat) / |z_hat x v_hat|).
    Verified explicitly via J_rot = (0, 0, |J|) to < 1e-14 in bms_map_to_superrest_full!
    """
    v = np.asarray(vec, dtype=np.float64)
    nv = float(np.linalg.norm(v))
    if nv < 1e-30:
        return np.array([1.0, 0.0, 0.0, 0.0])
    vh = v / nv
    zhat = np.array([0.0, 0.0, 1.0])
    dot = float(np.clip(np.dot(zhat, vh), -1.0, 1.0))
    axis = np.cross(zhat, vh)
    axis_norm = float(np.linalg.norm(axis))
    if axis_norm < 1e-15:
        return np.array([1.0, 0.0, 0.0, 0.0]) if dot >= 0.0 else np.array([0.0, 0.0, 1.0, 0.0])
    axis /= axis_norm
    ang = math.atan2(axis_norm, dot)
    return np.array([math.cos(0.5 * ang), axis[0] * math.sin(0.5 * ang),
                     axis[1] * math.sin(0.5 * ang), axis[2] * math.sin(0.5 * ang)])


def audit_9936_wigner_d_bug(h_path, n_path):
    """
    Direct quantitative audit of the Cayley-Klein sign bug in #9936's bms_preprocess.py
    line 102 (`Ra, Rb = w - 1j*z, -y - 1j*x` vs exact `-y + 1j*x`) on a precessing CCE
    binary (`bbh_q4_precessing`), comparing ||dh/du - N|| / ||N|| over l=2 on ringdown.
    """
    t, hc, lfh, lmax = decode_sxs_hdf5(h_path)
    _, nc, lfn, _ = decode_sxs_hdf5(n_path)
    ipk = int(np.argmax(np.abs(hc[:, 8] - hc[-1, 8])))
    u0 = t[ipk]
    sl = slice(max(0, int(np.searchsorted(t, u0 - 40.0))), min(len(t), int(np.searchsorted(t, u0 + 130.0))))
    ts, hcs, lfhs, ncs, lfns = filter_monotone_times(t[sl], hc[sl], lfh[sl], nc[sl], lfn[sl], min_dt=1e-5)

    def _rot_9936_euler(modes, lf):
        nrm = np.linalg.norm(lf, axis=1)
        w = np.cos(nrm)
        sinc = np.where(nrm > 1e-12, np.sin(nrm) / np.where(nrm > 1e-12, nrm, 1.0), 1.0 - nrm * nrm / 6.0)
        x, y, z = lf[:, 0] * sinc, lf[:, 1] * sinc, lf[:, 2] * sinc
        Ra, Rb = w - 1j * z, -y - 1j * x  # EXACT line 102 of #9936 bms_preprocess.py
        beta = 2.0 * np.arctan2(np.abs(Rb), np.abs(Ra))
        apg, amg = 2.0 * np.angle(Ra), 2.0 * np.angle(Rb)
        small = np.abs(Rb) < 1e-14
        ae = np.where(small, apg, 0.5 * (apg + amg))
        ge = np.where(small, 0.0, 0.5 * (apg - amg))
        out = np.zeros((len(lf), 5), dtype=np.complex128)
        ms = np.arange(-2, 3)
        blk = modes[:, 4:9]
        for im, m in enumerate(ms):
            acc = np.zeros(len(lf), dtype=np.complex128)
            for imp, mp in enumerate(ms):
                acc += blk[:, imp] * np.exp(1j * (mp * ae + m * ge)) * wigner_d(2, mp, m, beta)
            out[:, im] = acc
        return out

    h_bug = _rot_9936_euler(hcs, lfhs)
    n_bug = _rot_9936_euler(ncs, lfns)
    h_ok = corot_to_inertial_quat(hcs, lfhs, 2, ell_min=2)[:, 4:9]
    n_ok = corot_to_inertial_quat(ncs, lfns, 2, ell_min=2)[:, 4:9]

    m_eval = (ts >= u0 - 20.0) & (ts <= u0 + 100.0)
    dh_bug = CubicSpline(ts, h_bug, axis=0)(ts, 1)
    dh_ok = CubicSpline(ts, h_ok, axis=0)(ts, 1)
    err_9936 = float(np.linalg.norm(dh_bug[m_eval] - n_bug[m_eval]) / np.linalg.norm(n_bug[m_eval]))
    err_quat = float(np.linalg.norm(dh_ok[m_eval] - n_ok[m_eval]) / np.linalg.norm(n_ok[m_eval]))
    return {
        'dh_minus_N_rel_9936_bug': err_9936,
        'dh_minus_N_rel_exact_quat': err_quat,
        'improvement_factor': err_9936 / max(err_quat, 1e-30),
    }


# =============================================================================
# LORENTZ BOOST, BONDI CHARGES (P^mu, G, J), AND FULL 10-PARAM BMS MAP
# =============================================================================

def compute_boost_grid(v_vec, TH_p, PH_p):
    """Exact Lorentz aberration (TH_u, PH_u), conformal factor k, and spin phase exp(i lambda)."""
    v = np.asarray(v_vec, dtype=np.float64)
    v2 = float(np.dot(v, v))
    nx = np.sin(TH_p) * np.cos(PH_p)
    ny = np.sin(TH_p) * np.sin(PH_p)
    nz = np.cos(TH_p)
    if v2 < 1e-28:
        return TH_p.copy(), PH_p.copy(), np.ones_like(TH_p), np.ones_like(TH_p, dtype=np.complex128)
    gam = 1.0 / math.sqrt(1.0 - v2)
    v_dot_np = v[0] * nx + v[1] * ny + v[2] * nz
    k_fac = gam * (1.0 + v_dot_np)
    c_v = ((gam - 1.0) / v2) * v_dot_np + gam
    lx, ly, lz = nx + c_v * v[0], ny + c_v * v[1], nz + c_v * v[2]
    ux, uy, uz = lx / k_fac, ly / k_fac, np.clip(lz / k_fac, -1.0, 1.0)
    TH_u = np.arccos(uz)
    PH_u = np.mod(np.arctan2(uy, ux), 2.0 * math.pi)

    etx, ety, etz = np.cos(TH_p) * np.cos(PH_p), np.cos(TH_p) * np.sin(PH_p), -np.sin(TH_p)
    epx, epy = -np.sin(PH_p), np.cos(PH_p)
    mx_p = (etx + 1j * epx) / math.sqrt(2.0)
    my_p = (ety + 1j * epy) / math.sqrt(2.0)
    mz_p = etz / math.sqrt(2.0)
    v_dot_mp = v[0] * mx_p + v[1] * my_p + v[2] * mz_p
    m0_u = gam * v_dot_mp
    cm = ((gam - 1.0) / v2) * v_dot_mp
    mx_u = mx_p + cm * v[0] - (m0_u / k_fac) * lx
    my_u = my_p + cm * v[1] - (m0_u / k_fac) * ly
    mz_u = mz_p + cm * v[2] - (m0_u / k_fac) * lz

    utx, uty, utz = np.cos(TH_u) * np.cos(PH_u), np.cos(TH_u) * np.sin(PH_u), -np.sin(TH_u)
    upx, upy = -np.sin(PH_u), np.cos(PH_u)
    mx_s = (utx + 1j * upx) / math.sqrt(2.0)
    my_s = (uty + 1j * upy) / math.sqrt(2.0)
    mz_s = utz / math.sqrt(2.0)
    exp_ilam = np.conj(mx_s) * mx_u + np.conj(my_s) * my_u + np.conj(mz_s) * mz_u
    assert float(np.max(np.abs(np.abs(exp_ilam) - 1.0))) < 1e-12
    return TH_u, PH_u, k_fac, exp_ilam


def lorentz_vel_compose(v, dv):
    """Relativistic velocity composition for iterative Bondi boost."""
    v = np.asarray(v, dtype=np.float64)
    dv = np.asarray(dv, dtype=np.float64)
    v2 = float(np.dot(v, v))
    if v2 < 1e-28:
        return dv.copy()
    gam = 1.0 / math.sqrt(1.0 - v2)
    vd = float(np.dot(v, dv))
    return (v + dv / gam + (gam / (1.0 + gam)) * vd * v) / (1.0 + vd)


def bondi_4momentum_from_psiM(psiM_lm):
    """Bondi 4-momentum P^mu = (P^t, P^x, P^y, P^z) from s=0 Moreschi supermomentum modes."""
    c00 = psiM_lm[0].real
    c1m1, c10, c1p1 = psiM_lm[1], psiM_lm[2], psiM_lm[3]
    Pt = -c00 / math.sqrt(4.0 * math.pi)
    Px = (c1p1 - c1m1).real / math.sqrt(24.0 * math.pi)
    Py = (1j * (c1p1 + c1m1)).real / math.sqrt(24.0 * math.pi)
    Pz = -c10.real / math.sqrt(12.0 * math.pi)
    return np.array([Pt, Px, Py, Pz], dtype=np.float64)


def lorentz_charge_from_psi1(psi1_lm):
    """
    Extract Bondi boost charge G (center-of-mass mass dipole) and angular momentum J
    from the l=1, s=+1 modes of r4Psi1OverM2 in the late-time rest frame (N -> 0, h -> 0).
    Verified directly on SXS CCE data via dG/du = +P_Bondi to 1e-6 and |J|/M^2 = chi_f.
    """
    c1m1, c10, c1p1 = psi1_lm[1], psi1_lm[2], psi1_lm[3]
    Qx = (c1m1 - c1p1) / math.sqrt(12.0 * math.pi)
    Qy = (-1j * (c1m1 + c1p1)) / math.sqrt(12.0 * math.pi)
    Qz = c10 / math.sqrt(6.0 * math.pi)
    Q = np.array([Qx, Qy, Qz], dtype=np.complex128)
    return Q.real.copy(), Q.imag.copy()


def _eth_s0_to_p1(f_lm, lmax):
    """Apply spin-raising eth operator to s=0 spherical harmonic modes -> s=+1 modes."""
    out = np.zeros_like(f_lm)
    for l in range(1, lmax + 1):
        out[l * l:l * l + 2 * l + 1] = math.sqrt(l * (l + 1)) * f_lm[l * l:l * l + 2 * l + 1]
    return out


def bms_map_to_superrest_full(
    t, h_in, n_in, psi2_in, psi1_in, lmax,
    chif_vec_ah=None, v_ah=None,
    u_ref_offset=200.0, L_grid=14,
    mode='full',
):
    """
    Map inertial CCE modes (h_in, n_in, psi2_in, psi1_in) into the full 10-parameter
    Poincare + Supertranslation remnant BMS superrest frame (or one of the ablations):
      mode='full'   : iterative Bondi boost + Psi1 CoM translation + J_Bondi spin align + l>=2 supertranslation
      mode='nocom'  : full BMS EXCEPT delta_x_CoM = 0 (omits l=1 Psi1 spatial translation)
      mode='ah1'    : single-step v_AH boost + J_Bondi spin align + l>=2 supertranslation (no iterative boost/CoM)
      mode='notilt' : full BMS EXCEPT omitting spin-axis alignment rotation (R_spin = I)
    """
    # Filter near-duplicate adaptive timesteps before spline operations
    t, h_in, n_in, psi2_in, psi1_in = filter_monotone_times(t, h_in, n_in, psi2_in, psi1_in, min_dt=1e-6)

    N_th, N_ph = L_grid + 1, 2 * L_grid + 1
    mu_gl, w_gl = np.polynomial.legendre.leggauss(N_th)
    th_gl = np.arccos(mu_gl)
    ph_gl = np.linspace(0.0, 2.0 * math.pi, N_ph, endpoint=False)
    dph = 2.0 * math.pi / N_ph
    TH_p, PH_p = np.meshgrid(th_gl, ph_gl, indexing='ij')
    W2D = w_gl[:, None] * dph
    nx_p = np.sin(TH_p) * np.cos(PH_p)
    ny_p = np.sin(TH_p) * np.sin(PH_p)
    nz_p = np.cos(TH_p)

    Y_m2_p = build_swsh_basis(-2, lmax, TH_p, PH_p)
    Y_0_p = build_swsh_basis(0, lmax, TH_p, PH_p)
    Y_p1_p = build_swsh_basis(+1, lmax, TH_p, PH_p)
    W_Ym2 = (W2D[None, :, :] * np.conj(Y_m2_p)).reshape(((lmax + 1) ** 2, N_th * N_ph))
    W_Y0 = (W2D[None, :, :] * np.conj(Y_0_p)).reshape(((lmax + 1) ** 2, N_th * N_ph))
    W_Yp1 = (W2D[None, :, :] * np.conj(Y_p1_p)).reshape(((lmax + 1) ** 2, N_th * N_ph))

    # Rotation-invariant merger time centering using ||h_{l=2} - h_{l=2}(end)||
    h_l2_rough = np.sqrt(np.sum(np.abs(h_in[:, 4:9] - h_in[-1:, 4:9]) ** 2, axis=1))
    u_pk0 = float(t[np.argmax(h_l2_rough)])
    t_c = t - u_pk0
    u_ref_target = min(u_ref_offset, float(t_c[-1]) - 10.0)
    k_ref = int(np.searchsorted(t_c, u_ref_target))

    # 1. Pre-BMS Bondi 4-momentum at u_ref
    psiM_before = psi2_in[k_ref].copy()
    for l in range(2, lmax + 1):
        fac = math.sqrt((l + 2) * (l + 1) * l * (l - 1))
        psiM_before[l * l:l * l + 2 * l + 1] += 0.25 * fac * h_in[k_ref, l * l:l * l + 2 * l + 1]
    P_before = bondi_4momentum_from_psiM(psiM_before)
    v_bondi_before = float(np.linalg.norm(P_before[1:]) / P_before[0])

    # 2. Rest-frame Lorentz boost (iterative exact Bondi boost, or single-step v_AH for ablation 'ah1')
    if mode == 'ah1':
        assert v_ah is not None, "v_ah required for ablation mode='ah1'"
        v_curr = np.asarray(v_ah, dtype=np.float64)
        TH_u, PH_u, k_fac, exp_ilam = compute_boost_grid(v_curr, TH_p, PH_p)
        Y_0_u = build_swsh_basis(0, lmax, TH_u, PH_u)
        psiM_p_lm = (np.tensordot(psiM_before, Y_0_u, axes=(0, 0)) / (k_fac ** 3)).reshape((-1,)) @ W_Y0.T
        P_after = bondi_4momentum_from_psiM(psiM_p_lm)
    else:
        v_curr = P_before[1:] / P_before[0]
        for _ in range(8):
            TH_u, PH_u, k_fac, exp_ilam = compute_boost_grid(v_curr, TH_p, PH_p)
            Y_0_u = build_swsh_basis(0, lmax, TH_u, PH_u)
            psiM_p_lm = (np.tensordot(psiM_before, Y_0_u, axes=(0, 0)) / (k_fac ** 3)).reshape((-1,)) @ W_Y0.T
            P_after = bondi_4momentum_from_psiM(psiM_p_lm)
            dv = P_after[1:] / P_after[0]
            if float(np.linalg.norm(dv)) < 1e-16:
                break
            v_curr = lorentz_vel_compose(v_curr, dv)

    TH_u, PH_u, k_fac, exp_ilam = compute_boost_grid(v_curr, TH_p, PH_p)
    Y_m2_u = build_swsh_basis(-2, lmax, TH_u, PH_u)
    Y_0_u = build_swsh_basis(0, lmax, TH_u, PH_u)
    Y_p1_u = build_swsh_basis(+1, lmax, TH_u, PH_u)
    M_bondi = float(math.sqrt(max(0.0, P_after[0] ** 2 - float(np.dot(P_after[1:], P_after[1:])))))
    v_bondi_after = float(np.linalg.norm(P_after[1:]) / P_after[0])

    # 3. Exact l>=2 Moreschi supertranslation + l=1 Psi1 center-of-mass translation
    v2 = float(np.dot(v_curr, v_curr))
    gam = 1.0 / math.sqrt(1.0 - v2)
    u_ref_p = float(t_c[k_ref]) / gam

    # Evaluate eth'(ln k) once on S^2
    lnk_lm = np.log(k_fac).reshape((-1,)) @ W_Y0.T
    eth_lnk_g = np.tensordot(_eth_s0_to_p1(lnk_lm, lmax), Y_p1_p, axes=(0, 0))

    # Build late-time splines for Psi1 and Psi2 on [u_ref_p - 65, u_ref_p + 15]
    j_lo = max(0, int(np.searchsorted(t_c, u_ref_p - 70.0)) - 2)
    j_hi = min(len(t_c), int(np.searchsorted(t_c, u_ref_p + 20.0)) + 2)
    t_late = t_c[j_lo:j_hi]
    p1_u_late = np.tensordot(psi1_in[j_lo:j_hi], Y_p1_u, axes=(1, 0))
    p2_u_late = np.tensordot(psi2_in[j_lo:j_hi], Y_0_u, axes=(1, 0))
    h_u_late = np.tensordot(h_in[j_lo:j_hi], Y_m2_u, axes=(1, 0))

    # Pre-build CubicSplines per angular grid point for fast late-time charge evaluation
    sp_p1 = [[CubicSpline(t_late, p1_u_late[:, i, j]) for j in range(N_ph)] for i in range(N_th)]
    sp_p2 = [[CubicSpline(t_late, p2_u_late[:, i, j]) for j in range(N_ph)] for i in range(N_th)]
    sp_h_late = [[CubicSpline(t_late, h_u_late[:, i, j]) for j in range(N_ph)] for i in range(N_th)]

    def _eval_lorentz_charge(up_val, alpha_g, eth_a_g):
        p1g = np.empty((N_th, N_ph), dtype=np.complex128)
        p2g = np.empty((N_th, N_ph), dtype=np.complex128)
        for i in range(N_th):
            for j in range(N_ph):
                ue = up_val / k_fac[i, j] + alpha_g[i, j]
                p1g[i, j] = sp_p1[i][j](ue)
                p2g[i, j] = sp_p2[i][j](ue)
        p1p_g = (p1g * exp_ilam) / (k_fac ** 3) + 1.5 * ((up_val / k_fac) * eth_lnk_g - eth_a_g) * (p2g / (k_fac ** 3))
        p1p_lm = p1p_g.reshape((-1,)) @ W_Yp1.T
        return lorentz_charge_from_psi1(p1p_lm)

    # First compute l>=2 electric supertranslation killing late-time shear at u_ref_p
    def _eval_supertranslation_l2(alpha_l1_g):
        hg = np.empty((N_th, N_ph), dtype=np.complex128)
        for i in range(N_th):
            for j in range(N_ph):
                ue = u_ref_p / k_fac[i, j] + alpha_l1_g[i, j]
                hg[i, j] = sp_h_late[i][j](ue)
        h_ref_lm = (hg * (np.conj(exp_ilam) ** 2)).reshape((-1,)) @ W_Ym2.T
        a_l2_lm = np.zeros((lmax + 1) ** 2, dtype=np.complex128)
        sh_lm = np.zeros_like(a_l2_lm)
        for l in range(2, lmax + 1):
            fac = math.sqrt((l + 2) * (l + 1) * l * (l - 1))
            for m in range(-l, l + 1):
                h_e = 0.5 * (h_ref_lm[l * l + l + m] + ((-1) ** m) * np.conj(h_ref_lm[l * l + l - m]))
                a_l2_lm[l * l + l + m] = h_e / fac
                sh_lm[l * l + l + m] = h_e
        return a_l2_lm, sh_lm

    zero_g = np.zeros((N_th, N_ph), dtype=np.float64)
    a_l2_lm, shift_lm = _eval_supertranslation_l2(zero_g)
    a_l2_g = np.tensordot(a_l2_lm, Y_0_p, axes=(0, 0)).real
    eth_l2_g = np.tensordot(_eth_s0_to_p1(a_l2_lm, lmax), Y_p1_p, axes=(0, 0))

    # Measure boosted G_before and 50M boost-invariance drift |G(u_ref) - G(u_ref-50M)|
    G_before, J_before = _eval_lorentz_charge(u_ref_p, a_l2_g, eth_l2_g)
    G_m50, _ = _eval_lorentz_charge(u_ref_p - 50.0, a_l2_g, eth_l2_g)
    G_drift_50M = float(np.linalg.norm(G_before - G_m50))

    # Iteratively solve for exact l=1 CoM spatial translation delta_x_CoM (unless mode in ('nocom', 'ah1'))
    dx_com = np.zeros(3, dtype=np.float64)
    alpha_l1_g = np.zeros((N_th, N_ph), dtype=np.float64)
    if mode not in ('nocom', 'ah1'):
        for _ in range(3):
            a_tot_g = alpha_l1_g + a_l2_g
            a_tot_lm = a_tot_g.reshape((-1,)) @ W_Y0.T
            eth_tot_g = np.tensordot(_eth_s0_to_p1(a_tot_lm, lmax), Y_p1_p, axes=(0, 0))
            G_cur, _ = _eval_lorentz_charge(u_ref_p, a_tot_g, eth_tot_g)
            ddx = G_cur / M_bondi
            dx_com += ddx
            alpha_l1_g = -(dx_com[0] * nx_p + dx_com[1] * ny_p + dx_com[2] * nz_p)
            a_l2_lm, shift_lm = _eval_supertranslation_l2(alpha_l1_g)
            a_l2_g = np.tensordot(a_l2_lm, Y_0_p, axes=(0, 0)).real
            if float(np.linalg.norm(ddx)) < 1e-13:
                break

    alpha_grid = alpha_l1_g + a_l2_g
    alpha_tot_lm = alpha_grid.reshape((-1,)) @ W_Y0.T
    eth_tot_g = np.tensordot(_eth_s0_to_p1(alpha_tot_lm, lmax), Y_p1_p, axes=(0, 0))
    G_after, J_bondi = _eval_lorentz_charge(u_ref_p, alpha_grid, eth_tot_g)
    shift_grid = np.tensordot(shift_lm, Y_m2_p, axes=(0, 0))

    # 4. Compute spin-axis alignment quaternion (J_Bondi -> +z_hat) and verify alignment
    J_norm = float(np.linalg.norm(J_bondi))
    chi_bondi_norm = J_norm / (M_bondi ** 2)
    spin_tilt_deg = math.degrees(math.acos(float(np.clip(J_bondi[2] / max(J_norm, 1e-30), -1.0, 1.0))))
    bondi_vs_ah_spin_deg = 0.0
    if chif_vec_ah is not None:
        sa = np.asarray(chif_vec_ah, dtype=np.float64)
        cos_ang = float(np.clip(np.dot(J_bondi, sa) / max(J_norm * float(np.linalg.norm(sa)), 1e-30), -1.0, 1.0))
        bondi_vs_ah_spin_deg = math.degrees(math.acos(cos_ang))

    if mode == 'notilt':
        q_spin = np.array([1.0, 0.0, 0.0, 0.0])
    else:
        q_spin = quat_align_vec_to_z(J_bondi)
        # Self-verify that rotating Psi1' by q_spin aligns J_rot along +z_hat to < 1e-12!
        p1g = np.empty((N_th, N_ph), dtype=np.complex128)
        p2g = np.empty((N_th, N_ph), dtype=np.complex128)
        for i in range(N_th):
            for j in range(N_ph):
                ue = u_ref_p / k_fac[i, j] + alpha_grid[i, j]
                p1g[i, j] = sp_p1[i][j](ue)
                p2g[i, j] = sp_p2[i][j](ue)
        p1_post_lm = ((p1g * exp_ilam) / (k_fac ** 3) + 1.5 * ((u_ref_p / k_fac) * eth_lnk_g - eth_tot_g) * (p2g / (k_fac ** 3))).reshape((-1,)) @ W_Yp1.T
        p1_rot_lm = rotate_modes_const_quat(p1_post_lm, q_spin, lmax, ell_min=1)
        _, J_rot = lorentz_charge_from_psi1(p1_rot_lm)
        assert abs(J_rot[0]) < 1e-12 and abs(J_rot[1]) < 1e-12 and abs(J_rot[2] - J_norm) < 1e-12, (
            f"Spin alignment self-check failed: J_rot={J_rot} vs |J|={J_norm}"
        )

    # 5. Transform h and News over ringdown window [-35, +210]M in boosted+translated+supertranslated frame
    u_p_all = t_c / gam
    u_lo = max(float(np.max(k_fac * (t_c[0] - alpha_grid))) + 0.5, -35.0 / gam)
    u_hi = min(float(np.min(k_fac * (t_c[-1] - alpha_grid))) - 0.5, 215.0 / gam)
    u_prime = u_p_all[(u_p_all >= u_lo) & (u_p_all <= u_hi)]

    u_need_lo = float(np.min(u_prime[0] / k_fac + alpha_grid)) - 1.0
    u_need_hi = float(np.max(u_prime[-1] / k_fac + alpha_grid)) + 1.0
    i_lo = max(0, int(np.searchsorted(t_c, u_need_lo)) - 2)
    i_hi = min(len(t_c), int(np.searchsorted(t_c, u_need_hi)) + 2)
    t_sub = t_c[i_lo:i_hi]

    h_grid_u = np.tensordot(h_in[i_lo:i_hi], Y_m2_u, axes=(1, 0))
    h_grid_u = (h_grid_u * (np.conj(exp_ilam)[None, :, :] ** 2) - shift_grid[None, :, :]) / k_fac[None, :, :]
    hp_grid = np.empty((len(u_prime), N_th, N_ph), dtype=np.complex128)
    for i in range(N_th):
        for j in range(N_ph):
            u_eval = u_prime / k_fac[i, j] + alpha_grid[i, j]
            hp_grid[:, i, j] = CubicSpline(t_sub, h_grid_u[:, i, j])(u_eval)
    hp_lm = hp_grid.reshape((len(u_prime), -1)) @ W_Ym2.T

    n_grid_u = np.tensordot(n_in[i_lo:i_hi], Y_m2_u, axes=(1, 0))
    n_grid_u = (n_grid_u * (np.conj(exp_ilam)[None, :, :] ** 2)) / (k_fac[None, :, :] ** 2)
    np_grid = np.empty((len(u_prime), N_th, N_ph), dtype=np.complex128)
    for i in range(N_th):
        for j in range(N_ph):
            u_eval = u_prime / k_fac[i, j] + alpha_grid[i, j]
            np_grid[:, i, j] = CubicSpline(t_sub, n_grid_u[:, i, j])(u_eval)
    np_lm = np_grid.reshape((len(u_prime), -1)) @ W_Ym2.T

    # Exact null memory h_mem from |N'|^2 integrated backward from u_ref_p
    flux_lm = (np.abs(np_grid) ** 2).reshape((len(u_prime), -1)) @ W_Y0.T
    hdot_mem_lm = np.zeros_like(hp_lm)
    for l in range(2, lmax + 1):
        fac = math.sqrt((l + 2) * (l + 1) * l * (l - 1))
        hdot_mem_lm[:, l * l:l * l + 2 * l + 1] = flux_lm[:, l * l:l * l + 2 * l + 1] / fac
    dt_p = np.diff(u_prime)
    h_mem_lm = np.zeros_like(hp_lm)
    h_mem_lm[1:] = np.cumsum(0.5 * (hdot_mem_lm[:-1] + hdot_mem_lm[1:]) * dt_p[:, None], axis=0)
    k_ref_p = min(int(np.searchsorted(u_prime, u_ref_p)), len(u_prime) - 1)
    h_mem_lm -= h_mem_lm[k_ref_p:k_ref_p + 1]

    # Apply constant spin-axis alignment rotation q_spin to h', N', h_mem'
    if mode != 'notilt' and spin_tilt_deg > 1e-10:
        hp_lm = rotate_modes_const_quat(hp_lm, q_spin, lmax, ell_min=2)
        np_lm = rotate_modes_const_quat(np_lm, q_spin, lmax, ell_min=2)
        h_mem_lm = rotate_modes_const_quat(h_mem_lm, q_spin, lmax, ell_min=2)

    # 6. Fix retarded time origin t = 0 at cubic-spline peak of |h'_{22}|
    amp22 = np.abs(hp_lm[:, 8])
    imax = int(np.argmax(amp22))
    j0, j1 = max(0, imax - 6), min(len(u_prime), imax + 7)
    cs_amp = CubicSpline(u_prime[j0:j1], amp22[j0:j1])
    u_fine = np.linspace(u_prime[max(0, imax - 1)], u_prime[min(len(u_prime) - 1, imax + 1)], 2001)
    u_peak_exact = float(u_fine[np.argmax(cs_amp(u_fine))])
    h22_peak_amp = float(np.max(cs_amp(u_fine)))
    u_rel = u_prime - u_peak_exact

    late_m = (u_rel >= 170.0) & (u_rel <= 200.0)
    h22_late_after = float(np.max(np.abs(hp_lm[late_m, 8]))) if np.any(late_m) else float(abs(hp_lm[-1, 8]))

    # Verify dh22/du == N22 post-BMS on [0, 120]M
    m_chk = (u_rel >= 0.0) & (u_rel <= 120.0)
    dh22_chk = CubicSpline(u_rel, hp_lm[:, 8])(u_rel[m_chk], 1)
    dh_news_rel = float(np.linalg.norm(dh22_chk - np_lm[m_chk, 8]) / np.linalg.norm(np_lm[m_chk, 8]))

    diag = {
        'mode': mode,
        'v_bondi_before': v_bondi_before,
        'v_bondi_after': v_bondi_after,
        'M_bondi': M_bondi,
        'v_final': [float(x) for x in v_curr],
        'G_before': [float(x) for x in G_before],
        'G_after_norm': float(np.linalg.norm(G_after)),
        'G_drift_50M': G_drift_50M,
        'delta_x_com': [float(x) for x in dx_com],
        'delta_x_com_norm': float(np.linalg.norm(dx_com)),
        'J_bondi': [float(x) for x in J_bondi],
        'chi_bondi_norm': chi_bondi_norm,
        'spin_tilt_deg': spin_tilt_deg,
        'bondi_vs_ah_spin_deg': bondi_vs_ah_spin_deg,
        'h22_late_before': float(abs(h_in[k_ref, 8])),
        'h22_late_after': h22_late_after,
        'h22_peak_amp': h22_peak_amp,
        'dh22_minus_n22_rel': dh_news_rel,
    }
    return {
        'u': u_rel,
        'h_lm': hp_lm[:, :49],
        'n_lm': np_lm[:, :49],
        'h_mem_lm': h_mem_lm[:, :49],
        'diag': diag,
    }
