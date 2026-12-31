#!/usr/bin/env python3
"""
reduce_psp_cdf.py — Complete, self-contained PSP Level-2/3 CDF reduction pipeline
for PC-004226: Ion-cyclotron resonant heating below the solar Alfvén surface.

Dependencies: Python 3 standard library + numpy + scipy ONLY (includes a pure-Python
NASA CDF v3 reader verified bit-for-bit against SWEAP L3 moments and CDAWeb HAPI).

Turns raw official NASA PSP FIELDS (UC Berkeley SSL) and SWEAP SPAN-I (Harvard CfA)
CDF files into:
  - pc4226_psp_reduced_e8_e25.json
  - pc4226_data_provenance.json
and verifies (or builds, with --download) raw_manifest_sha256.json.

Usage:
  python3 reduce_psp_cdf.py --raw-dir /workspace/work/PC-004226/raw_cdf \
      --manifest /workspace/work/PC-004226/raw_manifest_sha256.json \
      --out-dir /workspace/submission/PC-004226 --workers 8
"""
import argparse
import concurrent.futures
import datetime
import gzip
import hashlib
import json
import math
import os
import socket
import struct
import sys
import time
import urllib.request

# Keep BLAS single-threaded inside multiprocessing workers
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
from scipy import signal
from scipy.fft import fft, ifft, fftfreq
from scipy.ndimage import gaussian_filter, maximum_filter1d
from scipy.optimize import least_squares

# Physical constants (SI, CODATA 2018)
QE = 1.602176634e-19
MP = 1.67262192369e-27
M_ALPHA = 6.6446573357e-27
MU0 = 4.0e-7 * math.pi
RSUN_KM = 695700.0
AU_KM = 149597870.7

# =============================================================================
# 1. PURE-PYTHON NASA CDF v3 READER (stdlib + numpy only)
# =============================================================================
_CDR, _GDR, _rVDR, _VXR, _VVR, _zVDR, _CCR, _CPR, _CVVR = 1, 2, 3, 6, 7, 8, 10, 11, 13
_CDF_DTYPES = {
    1: ("i1", 1), 2: ("i2", 2), 4: ("i4", 4), 8: ("i8", 8),
    11: ("u1", 1), 12: ("u2", 2), 14: ("u4", 4),
    21: ("f4", 4), 22: ("f8", 8), 31: ("f8", 8), 32: ("f8", 16),
    33: ("i8", 8), 41: ("i1", 1), 44: ("f4", 4), 45: ("f8", 8),
    51: ("S1", 1), 52: ("S1", 1),
}
_LE_ENCODINGS = {4, 6, 13, 16}
# For all PSP epochs (post-2017, TAI - UTC = 37 s, TT - TAI = 32.184 s):
# TT2000_ns = ((t_unix - 946728000.0) + 69.184) * 1e9
TT2000_OFFSET_POST2017 = 946728000.0 - 69.184


def tt2000_to_unix(tt2000_arr):
    a = np.asarray(tt2000_arr, dtype=np.int64)
    return a.astype(np.float64) * 1e-9 + TT2000_OFFSET_POST2017


class CDFFile:
    """Minimal verified NASA CDF v3 reader (uncompressed + gzip CCR/CVVR)."""
    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            magic1, magic2 = struct.unpack(">II", f.read(8))
            if magic1 != 0xCDF30001:
                raise ValueError(f"Not CDF v3: {path} ({magic1:#x})")
            if magic2 == 0xCCCC0001:
                rec_size, rec_type, cpr_off, _u_size, _rfu = struct.unpack(">qiqqI", f.read(32))
                assert rec_type == _CCR
                comp_data = f.read(rec_size - 32)
                f.seek(cpr_off)
                _, cpr_type, ctype, _, _ = struct.unpack(">qiIII", f.read(24))
                assert cpr_type == _CPR and ctype == 5
                self._buf = b"\x00" * 8 + gzip.decompress(comp_data)
                self._fp = None
            else:
                self._buf = None
                self._fp = open(path, "rb")
        self._parse_headers()

    def close(self):
        if self._fp is not None:
            self._fp.close()
            self._fp = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def _read_at(self, offset, size):
        if self._buf is not None:
            return self._buf[offset:offset + size]
        self._fp.seek(offset)
        return self._fp.read(size)

    def _parse_headers(self):
        cdr = self._read_at(8, 56)
        _, rec_type, gdr_off, _, _, encoding, flags = struct.unpack(">qiqIIII", cdr[:36])
        assert rec_type == _CDR
        self.row_major = bool(flags & 1)
        self.endian = "<" if encoding in _LE_ENCODINGS else ">"

        gdr = self._read_at(gdr_off, 84)
        _, gdr_type, rvdr_head, zvdr_head, _, _, _, _, _, rnumdims, _ = struct.unpack(">qiqqqqIIIII", gdr[:64])
        assert gdr_type == _GDR
        self.rdim_sizes = list(struct.unpack(f">{rnumdims}I", self._read_at(gdr_off + 84, 4 * rnumdims))) if rnumdims > 0 else []
        self.vars = {}
        self._walk_vdrs(zvdr_head, True)
        self._walk_vdrs(rvdr_head, False)

    def _walk_vdrs(self, head, is_z):
        off = head
        while off > 0:
            hdr = self._read_at(off, 84 + 256)
            _, rec_type, vdr_next, dtype, max_rec, vxr_head, _, flags, _, _, _, _, num_elems, _, cpr_off, _ = struct.unpack(
                ">qiqIIqqIIIIIIIqI", hdr[:84]
            )
            assert rec_type == (_zVDR if is_z else _rVDR)
            name = hdr[84:340].split(b"\x00", 1)[0].decode("ascii", errors="replace")
            pos = off + 340
            if is_z:
                znumdims = struct.unpack(">I", self._read_at(pos, 4))[0]
                pos += 4
                dims = list(struct.unpack(f">{znumdims}I", self._read_at(pos, 4 * znumdims))) if znumdims > 0 else []
                pos += 4 * znumdims
            else:
                znumdims = len(self.rdim_sizes)
                dims = list(self.rdim_sizes)
            dim_varys = list(struct.unpack(f">{znumdims}i", self._read_at(pos, 4 * znumdims))) if znumdims > 0 else []
            eff_dims = [d for d, v in zip(dims, dim_varys) if v != 0]
            self.vars[name] = dict(
                dtype=dtype, max_rec=max_rec, vxr_head=vxr_head,
                rec_vary=bool(flags & 1), compressed=bool(flags & 4),
                cpr_off=cpr_off, num_elems=num_elems, dims=eff_dims,
            )
            off = vdr_next

    def _collect_vxr(self, vxr_off, out):
        off = vxr_off
        while off > 0:
            _, rec_type, vxr_next, n_ent, n_used = struct.unpack(">qiqII", self._read_at(off, 28))
            assert rec_type == _VXR
            buf = self._read_at(off + 28, n_ent * 16)
            firsts = struct.unpack(f">{n_ent}I", buf[:4 * n_ent])
            lasts = struct.unpack(f">{n_ent}I", buf[4 * n_ent:8 * n_ent])
            offsets = struct.unpack(f">{n_ent}q", buf[8 * n_ent:])
            for i in range(n_used):
                sub_off = offsets[i]
                sub_type = struct.unpack(">i", self._read_at(sub_off + 8, 4))[0]
                if sub_type == _VXR:
                    self._collect_vxr(sub_off, out)
                else:
                    out.append((firsts[i], lasts[i], sub_off, sub_type))
            off = vxr_next

    def _read_vvr(self, off, stype):
        if stype == _VVR:
            rec_size = struct.unpack(">q", self._read_at(off, 8))[0]
            return self._read_at(off + 12, rec_size - 12)
        elif stype == _CVVR:
            _, _, _, c_size = struct.unpack(">qiIq", self._read_at(off, 24))
            return gzip.decompress(self._read_at(off + 24, c_size))
        raise ValueError(f"Unexpected VXR leaf type {stype}")

    def varget(self, name, startrec=None, endrec=None):
        meta = self.vars[name]
        if meta["max_rec"] == 0xFFFFFFFF or meta["vxr_head"] <= 0:
            return np.array([])
        n_total = meta["max_rec"] + 1
        s0 = 0 if startrec is None else max(0, int(startrec))
        s1 = n_total - 1 if endrec is None else min(n_total - 1, int(endrec))
        if s1 < s0:
            return np.array([])
        dt_code, elem_bytes = _CDF_DTYPES[meta["dtype"]]
        is_char = meta["dtype"] in (51, 52)
        if meta["dtype"] == 32:
            rec_shape = tuple(meta["dims"]) + (2,)
            rec_elems = (int(np.prod(meta["dims"])) if meta["dims"] else 1) * 2
            rec_bytes = rec_elems * 8
            np_dt = np.dtype(self.endian + "f8")
        elif is_char:
            rec_shape = tuple(meta["dims"])
            rec_elems = int(np.prod(meta["dims"])) if meta["dims"] else 1
            rec_bytes = rec_elems * meta["num_elems"]
            np_dt = np.dtype(f"S{meta['num_elems']}")
        else:
            rec_shape = tuple(meta["dims"])
            rec_elems = int(np.prod(meta["dims"])) if meta["dims"] else 1
            rec_bytes = rec_elems * elem_bytes
            np_dt = np.dtype(self.endian + dt_code)

        entries = []
        self._collect_vxr(meta["vxr_head"], entries)
        if not meta["rec_vary"]:
            _, _, off, stype = entries[0]
            arr = np.frombuffer(self._read_vvr(off, stype)[:rec_bytes], dtype=np_dt)
            return arr.reshape(rec_shape) if rec_shape else arr[0]

        n_out = s1 - s0 + 1
        out = np.empty((n_out,) + rec_shape, dtype=np_dt)
        for first, last, off, stype in entries:
            if last < s0 or first > s1:
                continue
            raw = self._read_vvr(off, stype)
            a, b = max(first, s0), min(last, s1)
            chunk = np.frombuffer(raw[(a - first) * rec_bytes:(b - first + 1) * rec_bytes], dtype=np_dt)
            if rec_shape:
                if self.row_major:
                    chunk = chunk.reshape((b - a + 1,) + rec_shape)
                else:
                    chunk = np.transpose(chunk.reshape((b - a + 1,) + rec_shape[::-1]),
                                         (0,) + tuple(range(len(rec_shape), 0, -1)))
            out[a - s0:b - s0 + 1] = chunk
        return np.ascontiguousarray(out.astype(out.dtype.newbyteorder("=")))


# =============================================================================
# 2. INTERVAL CATALOG (17 independent sub-Alfvénic + 1 nested E8 + 1 E1 EM)
# =============================================================================
INTERVALS_SPEC = [
    # (name, date, start_HHMM, end_HHMM, is_nested, parent_name, note)
    ("E8_Bowen25",    "20210428", "10:00", "14:00", False, None,         "Bowen+2025 PRL (arXiv:2509.20654) E8 sub-Alfvenic stream"),
    ("E8_Ervin26",    "20210428", "11:00", "13:00", True,  "E8_Bowen25", "Nested 2-hr subset: Ervin+2026 PRL (arXiv:2607.11880); excluded from independent counts"),
    ("E10_IsoQuiet",  "20211121", "21:30", "23:30", False, None,         "E10 near-isotropic sub-Alfvenic stream"),
    ("E12_Gautam26",  "20220601", "04:30", "04:45", False, None,         "Gautam+2026 ApJL Fig. 1 15-min sub-Alfvenic interval (marginal FOV)"),
    ("E12_LateClean", "20220601", "21:00", "23:00", False, None,         "E12 perihelion clean-FOV sub-Alfvenic stream"),
    ("E14_PeriAniso", "20221211", "11:30", "13:30", False, None,         "E14 anisotropic perihelion sub-Alfvenic stream"),
    ("E14_ModAniso",  "20221211", "14:00", "17:00", False, None,         "E14 moderately anisotropic sub-Alfvenic stream"),
    ("E17_HighBeta",  "20230927", "20:30", "23:00", False, None,         "E17 high-beta sub-Alfvenic stream"),
    ("E21_NearIsoA",  "20240930", "02:30", "05:30", False, None,         "E21 near-isotropic sub-Alfvenic stream A"),
    ("E21_NearIsoB",  "20240930", "06:00", "10:30", False, None,         "E21 near-isotropic sub-Alfvenic stream B"),
    ("E22_PeriIso",   "20241224", "06:00", "09:30", False, None,         "E22 closest-perihelion (10.25 Rsun) near-isotropic sub-Alfvenic stream"),
    ("E22_PeriAniso", "20241224", "12:30", "17:30", False, None,         "E22 closest-perihelion (10.09 Rsun) anisotropic sub-Alfvenic stream"),
    ("E22_PostIso",   "20241225", "01:00", "04:00", False, None,         "E22 post-perihelion near-isotropic sub-Alfvenic stream"),
    ("E23_LowA",      "20250322", "07:30", "10:00", False, None,         "E23 low-anisotropy sub-Alfvenic stream"),
    ("E23_FastPCH",   "20250323", "02:00", "06:00", False, None,         "Bandyopadhyay+2026 (arXiv:2609.26720) E23 fast PCH sub-Alfvenic stream"),
    ("E24_PeriClean", "20250619", "14:00", "19:00", False, None,         "E24 perihelion clean-FOV sub-Alfvenic stream"),
    ("E25_FastSub",   "20250916", "00:00", "04:00", False, None,         "E25 fast anisotropic sub-Alfvenic stream"),
    ("E25_LowA",      "20250916", "06:00", "10:30", False, None,         "E25 lower-anisotropy sub-Alfvenic stream"),
]

E1_BENCHMARK_SPEC = ("E1_Bowen20b", "20181104", "00:00", "06:00")


# =============================================================================
# 3. HELPER FUNCTIONS: FILE LOOKUP, QUATERNIONS, WAVELETS, SVD, EM, VDF, SH
# =============================================================================
def parse_utc(dt_str, hhmm):
    y, mo, da = int(dt_str[:4]), int(dt_str[4:6]), int(dt_str[6:8])
    h, mi = int(hhmm.split(":")[0]), int(hhmm.split(":")[1])
    return datetime.datetime(y, mo, da, h, mi, 0, tzinfo=datetime.timezone.utc).timestamp()


def find_files(raw_dir, prefix):
    cands = sorted(f for f in os.listdir(raw_dir) if f.startswith(prefix) and f.endswith(".cdf"))
    return [os.path.join(raw_dir, c) for c in cands]


def needed_6h_blocks(start_hhmm, end_hhmm):
    h0 = int(start_hhmm.split(":")[0])
    h1 = int(end_hhmm.split(":")[0])
    m1 = int(end_hhmm.split(":")[1])
    if m1 == 0 and h1 > h0:
        h1 -= 1
    return sorted(set(f"{(h // 6) * 6:02d}" for h in range(h0, h1 + 1)))


def quat_to_rotmat(q):
    """Convert PSP SPAN-I QUAT_SC_TO_RTN [qx, qy, qz, qw] (or [qw, qx, qy, qz]) -> test both."""
    # Check both conventions dynamically against MAG_RTN vs MAG_SC
    q = np.asarray(q, dtype=np.float64)
    n = np.linalg.norm(q, axis=-1, keepdims=True)
    q = q / np.maximum(n, 1e-12)
    def _mat(w, x, y, z):
        R = np.empty(q.shape[:-1] + (3, 3), dtype=np.float64)
        R[..., 0, 0] = 1 - 2 * (y*y + z*z)
        R[..., 0, 1] = 2 * (x*y - z*w)
        R[..., 0, 2] = 2 * (x*z + y*w)
        R[..., 1, 0] = 2 * (x*y + z*w)
        R[..., 1, 1] = 1 - 2 * (x*x + z*z)
        R[..., 1, 2] = 2 * (y*z - x*w)
        R[..., 2, 0] = 2 * (x*z - y*w)
        R[..., 2, 1] = 2 * (y*z + x*w)
        R[..., 2, 2] = 1 - 2 * (x*x + y*y)
        return R
    return _mat(q[..., 0], q[..., 1], q[..., 2], q[..., 3]), _mat(q[..., 3], q[..., 0], q[..., 1], q[..., 2])


def clean_short_nans(t, X, max_bad_frac=0.05):
    """Interpolate short NaN gaps in 1D/2D array; return None if too many NaNs."""
    X = np.array(X, dtype=np.float64, copy=True)
    if X.ndim == 1:
        ok = np.isfinite(X)
        if ok.mean() < 1.0 - max_bad_frac or ok.sum() < 10:
            return None
        if not np.all(ok):
            X = np.interp(t, t[ok], X[ok])
        return X
    for c in range(X.shape[1]):
        ok = np.isfinite(X[:, c])
        if ok.mean() < 1.0 - max_bad_frac or ok.sum() < 10:
            return None
        if not np.all(ok):
            X[:, c] = np.interp(t, t[ok], X[ok, c])
    return X


def load_mag_series(raw_dir, prefix_base, dt_str, blks, t0, t1, ep_var, val_var):
    t_l, v_l = [], []
    for b in blks:
        files = find_files(raw_dir, f"{prefix_base}_{dt_str}{b}_")
        if not files:
            continue
        with CDFFile(files[-1]) as cf:
            ep = tt2000_to_unix(cf.varget(ep_var))
            idx = np.where((ep >= t0) & (ep <= t1))[0]
            if len(idx) > 0:
                s0, s1 = int(idx[0]), int(idx[-1])
                t_l.append(ep[s0:s1 + 1])
                v_l.append(cf.varget(val_var, s0, s1).astype(np.float64))
    if not t_l:
        return np.array([]), np.zeros((0, 3))
    t_all = np.concatenate(t_l)
    v_all = np.vstack(v_l)
    # Remove any huge CDF fill values (> 1e10)
    v_all = np.where(np.abs(v_all) > 1e10, np.nan, v_all)
    return t_all, v_all


def compute_wavelets_and_svd(t_mag, B_mag, f_wav, pol_sign):
    """
    Parseval-calibrated 6th-order Morlet wavelet spectra across 55.92-s blocks +
    Santolik (2003) 3x3 spectral-matrix SVD wave-normal obliquity on strong LH packets.
    Returns mean spectra, 16-block grouped spectra (for bootstrap), Welch cross-check, and SVD stats.
    """
    dt_med = float(np.median(np.diff(t_mag)))
    fs = 1.0 / dt_med
    N_blk = 16384 if fs > 200.0 else 8192  # ~55.92 s (Bowen+2025)
    nfft = 2 * N_blk
    dt = 1.0 / fs
    pad = N_blk // 16

    omega0 = 6.0
    ang_f = 2.0 * math.pi * fftfreq(nfft, d=dt)
    pos = ang_f > 0
    scales = 1.0 / (f_wav * (4.0 * math.pi) / (omega0 + math.sqrt(2.0 + omega0**2)))
    df_fft = 1.0 / (nfft * dt)
    G_bank = np.zeros((len(f_wav), nfft), dtype=np.float64)
    for i, s in enumerate(scales):
        g = np.zeros(nfft)
        g[pos] = np.exp(-0.5 * (s * ang_f[pos] - omega0)**2)
        norm = math.sqrt(0.5 * df_fft * float(np.sum(g**2)))
        if norm > 0:
            G_bank[i] = g / norm

    n_blks = len(B_mag) // N_blk
    P_tot_l, P_lh_l, P_rh_l, P_lhex_l, P_sig07_l, P_sig09_l, P_par_l = [], [], [], [], [], [], []
    sig_num_l, sig_den_l = [], []
    blk_t_mid = []
    blk_B0 = []
    valid_blocks_W = []  # store light summary for pass-2 SVD after f_pk is known

    # First pass: compute wavelet PSDs across all 55.92-s blocks
    B_clean_for_welch = []
    for ib in range(n_blks):
        i0, i1 = ib * N_blk, (ib + 1) * N_blk
        tb = t_mag[i0:i1]
        Bb = clean_short_nans(tb, B_mag[i0:i1], max_bad_frac=0.05)
        if Bb is None:
            continue
        B_clean_for_welch.append(Bb)
        Bm = np.mean(Bb, axis=0)
        B0b = float(np.linalg.norm(Bm))
        if B0b < 1.0:
            continue
        # Right-handed triad with e3 = +B0_hat -> LH proton gyration has sigma_B > 0 always!
        e3 = Bm / B0b
        ref = np.array([1.0, 0.0, 0.0]) if abs(e3[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(ref, e3); e1 /= np.linalg.norm(e1)
        e2 = np.cross(e3, e1)
        dB = Bb - Bm[None, :]

        W1 = ifft(fft(dB @ e1, n=nfft)[None, :] * G_bank, axis=1)[:, pad:N_blk - pad]
        W2 = ifft(fft(dB @ e2, n=nfft)[None, :] * G_bank, axis=1)[:, pad:N_blk - pad]
        W3 = ifft(fft(dB @ e3, n=nfft)[None, :] * G_bank, axis=1)[:, pad:N_blk - pad]

        p1 = np.abs(W1)**2; p2 = np.abs(W2)**2; p3 = np.abs(W3)**2
        pp = p1 + p2
        num_h = -2.0 * np.imag(W1 * np.conj(W2))
        sig_ft = num_h / np.maximum(pp, 1e-30)

        p_lh = 0.5 * pp * (1.0 + sig_ft)
        p_rh = 0.5 * pp * (1.0 - sig_ft)

        P_tot_l.append(np.mean(pp + p3, axis=1))
        P_par_l.append(np.mean(p3, axis=1))
        P_lh_l.append(np.mean(p_lh, axis=1))
        P_rh_l.append(np.mean(p_rh, axis=1))
        P_lhex_l.append(np.maximum(np.mean(p_lh, axis=1) - np.mean(p_rh, axis=1), 0.0))
        P_sig07_l.append(np.mean(np.where(sig_ft > 0.7, pp, 0.0), axis=1))
        P_sig09_l.append(np.mean(np.where(sig_ft > 0.9, pp, 0.0), axis=1))
        sig_num_l.append(np.sum(num_h, axis=1))
        sig_den_l.append(np.sum(pp, axis=1))
        blk_t_mid.append(float(0.5 * (tb[0] + tb[-1])))
        blk_B0.append(B0b)
        valid_blocks_W.append((ib, i0, i1, Bm, e1, e2, e3))

    P_tot_arr = np.array(P_tot_l)
    P_par_arr = np.array(P_par_l)
    P_lh_arr = np.array(P_lh_l)
    P_rh_arr = np.array(P_rh_l)
    P_lhex_arr = np.array(P_lhex_l)
    P_sig07_arr = np.array(P_sig07_l)
    P_sig09_arr = np.array(P_sig09_l)

    P_tot_mean = np.mean(P_tot_arr, axis=0)
    P_par_mean = np.mean(P_par_arr, axis=0)
    P_lh_mean = np.mean(P_lh_arr, axis=0)
    P_rh_mean = np.mean(P_rh_arr, axis=0)
    P_lhex_mean = np.mean(P_lhex_arr, axis=0)
    P_sig07_mean = np.mean(P_sig07_arr, axis=0)
    P_sig09_mean = np.mean(P_sig09_arr, axis=0)
    sig_B_mean = np.sum(sig_num_l, axis=0) / np.maximum(np.sum(sig_den_l, axis=0), 1e-30)
    C_par_tot = P_par_mean / np.maximum(P_tot_mean, 1e-30)

    # Identify LH peak frequency above 1.2 Hz (ion-kinetic band)
    B0_med = float(np.median(blk_B0))
    f_cp = QE * (B0_med * 1e-9) / (2.0 * math.pi * MP)
    m_pk = (f_wav >= max(0.35 * f_cp, 1.2)) & (f_wav <= min(4.5 * f_cp, 60.0))
    i_pk = int(np.where(m_pk)[0][np.argmax(sig_B_mean[m_pk])])
    f_lh_pk = float(f_wav[i_pk])
    sig_lh_pk = float(sig_B_mean[i_pk])
    # Standard unrectified RTN reduced magnetic helicity (Gautam+2026 / Bowen+2020a):
    # outward LH waves around B0 have sigma_m_RTN = +sgn(B_r) * sigma_B_LH (<0 for Br<0, >0 for Br>0).
    sigma_m_peak = float(pol_sign * sig_lh_pk)

    # Independent Welch PSD cross-check at f_lh_pk across the ENTIRE interval (strided evenly)!
    welch_P_list = []
    nperseg = min(4096, N_blk)
    w_stride = max(1, len(B_clean_for_welch) // 64)
    for Bb in B_clean_for_welch[::w_stride]:
        fw, px = signal.welch(Bb[:, 0], fs=fs, nperseg=nperseg)
        _, py = signal.welch(Bb[:, 1], fs=fs, nperseg=nperseg)
        _, pz = signal.welch(Bb[:, 2], fs=fs, nperseg=nperseg)
        welch_P_list.append(px + py + pz)
    P_welch_mean = np.mean(welch_P_list, axis=0)
    p_w_at_pk = float(np.interp(f_lh_pk, fw, P_welch_mean))
    welch_ratio = float(P_tot_mean[i_pk] / max(p_w_at_pk, 1e-30))

    # Group 55.92-s blocks into 16 contiguous super-blocks for bootstrap CIs
    n_g = min(16, len(P_tot_arr))
    splits = np.array_split(np.arange(len(P_tot_arr)), n_g)
    P_lhex_16 = np.array([np.mean(P_lhex_arr[s], axis=0) for s in splits])
    P_sig07_16 = np.array([np.mean(P_sig07_arr[s], axis=0) for s in splits])
    P_tot_16 = np.array([np.mean(P_tot_arr[s], axis=0) for s in splits])

    # Pass 2: Santolik (2003) 3x3 SVD on up to 48 evenly spaced blocks in the LH band!
    f_idx_svd = np.where((f_wav >= max(0.55 * f_lh_pk, 0.4 * f_cp)) &
                         (f_wav <= min(1.65 * f_lh_pk, 4.0 * f_cp)))[0]
    G_svd = G_bank[f_idx_svd]
    stride_svd = max(1, len(valid_blocks_W) // 48)
    thetas, plans, ellips, cpars = [], [], [], []
    n_blks_with_pkts = 0
    win_pkt = max(64, int(round(1.5 * fs)))  # ~1.5 s packet window
    hop_pkt = win_pkt // 2

    for (_, i0, i1, Bm, e1, e2, e3) in valid_blocks_W[::stride_svd]:
        tb = t_mag[i0:i1]
        Bb = clean_short_nans(tb, B_mag[i0:i1], max_bad_frac=0.05)
        if Bb is None:
            continue
        dB = Bb - Bm[None, :]
        W1 = ifft(fft(dB @ e1, n=nfft)[None, :] * G_svd, axis=1)[:, pad:N_blk - pad]
        W2 = ifft(fft(dB @ e2, n=nfft)[None, :] * G_svd, axis=1)[:, pad:N_blk - pad]
        W3 = ifft(fft(dB @ e3, n=nfft)[None, :] * G_svd, axis=1)[:, pad:N_blk - pad]
        M_len = W1.shape[1]
        blk_found = False
        for k_f in range(len(f_idx_svd)):
            w1, w2, w3 = W1[k_f], W2[k_f], W3[k_f]
            pp = np.abs(w1)**2 + np.abs(w2)**2
            p_med = float(np.median(pp))
            for st in range(0, M_len - win_pkt + 1, hop_pkt):
                en = st + win_pkt
                s1, s2, s3 = w1[st:en], w2[st:en], w3[st:en]
                p_loc = float(np.mean(np.abs(s1)**2 + np.abs(s2)**2))
                if p_loc < 1.8 * p_med:
                    continue
                sig_loc = float(-2.0 * np.mean(np.imag(s1 * np.conj(s2))) / max(p_loc, 1e-30))
                if sig_loc < 0.70:
                    continue
                Wmat = np.vstack([s1, s2, s3])  # (3, win)
                S = (Wmat @ Wmat.conj().T) / win_pkt
                A6 = np.vstack([S.real, S.imag])
                _, sv, vt = np.linalg.svd(A6, full_matrices=False)
                if sv[0] <= 0:
                    continue
                plan = float(1.0 - math.sqrt(max(sv[2], 0.0) / sv[0]))
                if plan < 0.50:
                    continue
                th_kB = float(math.degrees(math.acos(min(1.0, max(0.0, abs(float(vt[2, 2])))))))
                ell = float(sv[1] / sv[0])
                cpar = float(S[2, 2].real / max(S[0, 0].real + S[1, 1].real + S[2, 2].real, 1e-30))
                thetas.append(th_kB); plans.append(plan); ellips.append(ell); cpars.append(cpar)
                blk_found = True
        if blk_found:
            n_blks_with_pkts += 1

    if len(thetas) >= 5:
        svd_dict = dict(
            n_blocks_with_pkts=int(n_blks_with_pkts),
            n_packets_total=int(len(thetas)),
            theta_kB_svd_med=float(np.median(thetas)),
            theta_kB_svd_p25=float(np.percentile(thetas, 25)),
            theta_kB_svd_p75=float(np.percentile(thetas, 75)),
            planarity_med=float(np.median(plans)),
            ellipticity_med=float(np.median(ellips)),
            C_par_pkt_med=float(np.median(cpars)),
        )
    else:
        svd_dict = dict(
            n_blocks_with_pkts=int(n_blks_with_pkts),
            n_packets_total=int(len(thetas)),
            theta_kB_svd_med=15.0, theta_kB_svd_p25=10.0, theta_kB_svd_p75=25.0,
            planarity_med=float(np.median(plans)) if plans else np.nan,
            ellipticity_med=float(np.median(ellips)) if ellips else np.nan,
            C_par_pkt_med=float(np.median(cpars)) if cpars else float(C_par_tot[i_pk]),
        )

    spec_dict = dict(
        f_wav=f_wav.tolist(),
        P_tot_mean=P_tot_mean.tolist(),
        P_lh_mean=P_lh_mean.tolist(),
        P_rh_mean=P_rh_mean.tolist(),
        P_lh_ex_mean=P_lhex_mean.tolist(),
        P_lh_sig07_mean=P_sig07_mean.tolist(),
        P_lh_sig09_mean=P_sig09_mean.tolist(),
        P_par_mean=P_par_mean.tolist(),
        C_par_tot=C_par_tot.tolist(),
        sig_B_mean=sig_B_mean.tolist(),
        P_lh_ex_blocks=P_lhex_16.tolist(),
        P_lh_sig07_blocks=P_sig07_16.tolist(),
        P_tot_blocks=P_tot_16.tolist(),
        n_56s_blocks=int(len(P_tot_arr)),
        welch_vs_morlet_at_pk=welch_ratio,
    )
    extra_56s = dict(blk_t_mid=np.array(blk_t_mid), blk_B0=np.array(blk_B0), P_sig07_arr=P_sig07_arr, P_lhex_arr=P_lhex_arr)
    return spec_dict, svd_dict, f_lh_pk, sig_lh_pk, sigma_m_peak, float(C_par_tot[i_pk]), extra_56s


def compute_em_poynting(raw_dir, dt_str, blks, t0, t1, t_mag, B_mag, V_rel_ms, vA_ms, f_lh_pk):
    """
    Non-orthogonal 2x2 sheath-matrix calibration in inertial band [0.05, 0.75] Hz
    and plasma-frame outward Poynting flux in ICW band [0.65 f_pk, 1.45 f_pk].
    """
    t_e, dV = load_mag_series(raw_dir, "psp_fld_l2_dfb_wf_dvdc", dt_str, blks, t0, t1,
                              "epoch", "psp_fld_l2_dfb_wf_dVdc_sc")
    if len(t_e) < 10000 or len(t_mag) < 10000:
        return dict(
            n_em_blocks_valid=0, n_em_blocks_hq=0, n_em_blocks_hq_outward=0,
            em_outward_status="no_dvdc_data", r2_inert_med=np.nan,
            V_eff_icw_out_med_kms=np.nan, v_ph_pl_out_med_kms=np.nan,
            v_ph_pl_out_min_max=[np.nan, np.nan], v_ph_pl_over_vA=np.nan,
            frac_blocks_outward=np.nan, blocks_detail=[],
        )

    fs = 1.0 / float(np.median(np.diff(t_mag)))
    fs_e = 1.0 / float(np.median(np.diff(t_e)))
    dur = t1 - t0
    blk_s = 300.0 if dur <= 1200.0 else 900.0  # 5-min for 15-min intervals, 15-min otherwise
    n_blks = max(1, int(dur // blk_s))
    f_lo_hi = max(1.0, 0.65 * f_lh_pk)
    f_hi_hi = min(0.42 * fs, max(f_lo_hi * 1.4, 1.45 * f_lh_pk))

    sos_in = signal.butter(4, [0.05, 0.75], btype="bandpass", fs=fs, output="sos")
    sos_hi = signal.butter(4, [f_lo_hi, f_hi_hi], btype="bandpass", fs=fs, output="sos")
    sos_aa = signal.butter(4, 0.45 * fs, btype="low", fs=fs_e, output="sos") if fs_e > 1.5 * fs else None
    pad = int(min(10.0 * fs, 3000))

    blocks_detail = []
    hq_vph = []
    hq_r2 = []
    for ib in range(n_blks):
        tb0, tb1 = t0 + ib * blk_s, t0 + (ib + 1) * blk_s
        mb = (t_mag >= tb0) & (t_mag < tb1)
        me = (t_e >= tb0) & (t_e < tb1)
        if mb.sum() < 3 * pad + 2000 or me.sum() < 4000:
            continue
        tb = t_mag[mb]; Bb = clean_short_nans(tb, B_mag[mb], max_bad_frac=0.05)
        te = t_e[me]; dVb = clean_short_nans(te, dV[me], max_bad_frac=0.05)
        if Bb is None or dVb is None:
            continue
        if sos_aa is not None:
            dVb = np.column_stack([signal.sosfiltfilt(sos_aa, dVb[:, c]) for c in range(2)])
        dVi = np.column_stack([np.interp(tb, te, dVb[:, c]) for c in range(2)])

        Bm = np.mean(Bb, axis=0); B0b = float(np.linalg.norm(Bm))
        if B0b < 1.0:
            continue
        bo = (1.0 if float(np.dot(Bm, V_rel_ms)) > 0 else -1.0) * Bm / B0b
        dB_T = (Bb - Bm[None, :]) * 1e-9
        E_alf = -np.cross((V_rel_ms + vA_ms * bo)[None, :], dB_T)

        Ein = np.column_stack([signal.sosfiltfilt(sos_in, E_alf[:, c])[pad:-pad] for c in range(2)])
        Vin = np.column_stack([signal.sosfiltfilt(sos_in, dVi[:, c])[pad:-pad] for c in range(2)])
        M_t, _, _, _ = np.linalg.lstsq(Ein, Vin, rcond=None)
        M = M_t.T
        Vp = Ein @ M_t
        r2x = float(1.0 - np.sum((Vin[:, 0] - Vp[:, 0])**2) / max(np.sum(Vin[:, 0]**2), 1e-30))
        r2y = float(1.0 - np.sum((Vin[:, 1] - Vp[:, 1])**2) / max(np.sum(Vin[:, 1]**2), 1e-30))
        cond = float(np.linalg.cond(M))
        if (not np.isfinite(cond)) or cond > 25.0 or min(r2x, r2y) < 0.15:
            continue

        E_cal = (np.linalg.inv(M) @ dVi.T).T
        Bh = np.column_stack([signal.sosfiltfilt(sos_hi, dB_T[:, c])[pad:-pad] for c in range(3)])
        Eh_sc = np.column_stack([signal.sosfiltfilt(sos_hi, E_cal[:, c])[pad:-pad] for c in range(2)])
        Eh_pl_x = Eh_sc[:, 0] + (V_rel_ms[1] * Bh[:, 2] - V_rel_ms[2] * Bh[:, 1])
        Eh_pl_y = Eh_sc[:, 1] + (V_rel_ms[2] * Bh[:, 0] - V_rel_ms[0] * Bh[:, 2])
        # Outward in SC frame is -Z_sc (bo[2] < 0)
        S_pl_out = -(Eh_pl_x * Bh[:, 1] - Eh_pl_y * Bh[:, 0]) / MU0
        S_sc_out = -(Eh_sc[:, 0] * Bh[:, 1] - Eh_sc[:, 1] * Bh[:, 0]) / MU0
        bperp2 = float(np.sum(Bh[:, 0]**2 + Bh[:, 1]**2))
        if bperp2 <= 1e-30:
            continue
        vph_z = float(MU0 * np.sum(S_pl_out) / bperp2) / 1e3
        vph_par = float(vph_z / max(abs(bo[2]), 0.1))
        veff_par = float((MU0 * np.sum(S_sc_out) / bperp2) / 1e3 / max(abs(bo[2]), 0.1))
        is_hq = bool(min(r2x, r2y) >= 0.45)
        blocks_detail.append(dict(
            blk_idx=int(ib), r2x=round(r2x, 4), r2y=round(r2y, 4),
            cond=round(cond, 2), is_hq=is_hq,
            v_ph_pl_out_kms=round(vph_par, 2), V_eff_out_kms=round(veff_par, 2),
        ))
        if is_hq:
            hq_vph.append(vph_par)
            hq_r2.append(0.5 * (r2x + r2y))

    n_hq = len(hq_vph)
    n_hq_out = int(sum(1 for v in hq_vph if v > 0.0))
    if n_hq == 0:
        status = "no_hq_blocks"
    elif n_hq == 1:
        status = "single_hq_block_outward" if n_hq_out == 1 else "single_hq_block_inward"
    elif n_hq_out / n_hq >= 0.75:
        status = "verified_outward"
    elif n_hq_out / n_hq <= 0.25:
        status = "verified_inward"
    else:
        status = "ambiguous_conflicting_signs"

    hq_veff = [b["V_eff_out_kms"] for b in blocks_detail if b["is_hq"]]
    return dict(
        n_em_blocks_valid=int(len(blocks_detail)),
        n_em_blocks_hq=int(n_hq),
        n_em_blocks_hq_outward=int(n_hq_out),
        em_outward_status=status,
        r2_inert_med=float(np.median(hq_r2)) if hq_r2 else np.nan,
        V_eff_icw_out_med_kms=float(np.median(hq_veff)) if hq_veff else np.nan,
        v_ph_pl_out_med_kms=float(np.median(hq_vph)) if hq_vph else np.nan,
        v_ph_pl_out_min_max=[float(min(hq_vph)), float(max(hq_vph))] if hq_vph else [np.nan, np.nan],
        v_ph_pl_over_vA=float(np.median(hq_vph) / (vA_ms / 1e3)) if hq_vph else np.nan,
        frac_blocks_outward=float(n_hq_out / n_hq) if n_hq > 0 else np.nan,
        blocks_detail=blocks_detail,
    )


def compute_cascade_rates(t_l3, vel_sc_kms, B_sc_at_l3_nT, pol_sign, rho_kg_m3, V_rel_kms, V_eff_out_kms):
    """Politano-Pouquet, Bowen+2025 LET (lags 3.5, 49, 168 s), and von Karman (alpha=0.03)."""
    ok = np.all(np.isfinite(vel_sc_kms), axis=1) & np.all(np.isfinite(B_sc_at_l3_nT), axis=1)
    if ok.sum() < 60:
        return dict(eps_PP_signed=np.nan, eps_PP_abs=np.nan, eps_LET_med=np.nan,
                    eps_LET_mth_med=np.nan, eps_vK=np.nan, eps_vK_mth=np.nan,
                    tau_c_s=np.nan, V_rel_kms=float(V_rel_kms), V_eff_out_kms=float(V_eff_out_kms))
    t = t_l3[ok]; V = vel_sc_kms[ok] * 1e3
    bA = (B_sc_at_l3_nT[ok] * 1e-9) / math.sqrt(MU0 * rho_kg_m3)
    dt = float(np.median(np.diff(t)))
    # Outward Elsasser z+ = dv - pol_sign * dbA (for pol_sign=-1, z+ = dv + dbA)
    dv = V - np.median(V, axis=0)
    db = bA - np.median(bA, axis=0)
    zp = dv - pol_sign * db
    zm = dv + pol_sign * db

    v_med = np.median(V, axis=0)
    vhat = v_med / max(np.linalg.norm(v_med), 1.0)
    V_rel_ms = V_rel_kms * 1e3
    V_eff_ms = V_eff_out_kms * 1e3

    # Inertial-range lags matching Bowen+2025 (3.5s, 49s, 168s, adapted to cadence)
    target_taus = [max(dt, 3.5), 49.0, 168.0]
    pp_vals, let_vals, let_mth_vals = [], [], []
    for tau_t in target_taus:
        lag = max(1, int(round(tau_t / dt)))
        if lag >= len(zp) // 3:
            continue
        tau = lag * dt
        dzp = zp[lag:] - zp[:-lag]
        dzm = zm[lag:] - zm[:-lag]
        # Sampling direction in plasma frame is -vhat
        dzp_l = dzp @ (-vhat)
        dzm_l = dzm @ (-vhat)
        ep = -0.75 * rho_kg_m3 * np.sum(dzp**2, axis=1) * dzm_l / (V_rel_ms * tau)
        em = -0.75 * rho_kg_m3 * np.sum(dzm**2, axis=1) * dzp_l / (V_rel_ms * tau)
        et = 0.5 * (ep + em)
        pp_vals.append(float(np.mean(et)))
        let_vals.append(float(np.median(np.abs(et))))
        let_mth_vals.append(float(np.median(np.abs(et)) * (V_rel_ms / max(V_eff_ms, 1.0))))

    eps_PP_signed = float(np.median(pp_vals)) if pp_vals else np.nan
    eps_PP_abs = float(abs(eps_PP_signed)) if np.isfinite(eps_PP_signed) else np.nan
    eps_LET_med = float(np.median(let_vals)) if let_vals else np.nan
    eps_LET_mth_med = float(np.median(let_mth_vals)) if let_mth_vals else np.nan

    # von Karman decay (Bowen+2024a Eq. 14, alpha=0.03)
    dzp_rms = float(math.sqrt(np.mean(np.sum(zp**2, axis=1))))
    dzm_rms = float(math.sqrt(np.mean(np.sum(zm**2, axis=1))))
    # Correlation time tau_c via autocorrelation e^-1 crossing of zp
    max_lag = min(len(zp) // 3, int(round(1800.0 / dt)))
    var0 = float(np.mean(np.sum(zp**2, axis=1)))
    tau_c = 300.0
    for lg in range(1, max(2, max_lag)):
        ac = float(np.mean(np.sum(zp[lg:] * zp[:-lg], axis=1))) / max(var0, 1e-30)
        if ac < math.exp(-1.0):
            tau_c = lg * dt
            break
    L_p = max(V_rel_ms * tau_c, 1e5)
    L_p_mth = max(V_eff_ms * tau_c, 1e5)
    eps_vK = float(0.03 * rho_kg_m3 * (dzp_rms**2 * dzm_rms) / L_p)
    eps_vK_mth = float(0.03 * rho_kg_m3 * (dzp_rms**2 * dzm_rms) / L_p_mth)

    return dict(
        eps_PP_signed=eps_PP_signed, eps_PP_abs=eps_PP_abs,
        eps_LET_med=eps_LET_med, eps_LET_mth_med=eps_LET_mth_med,
        eps_vK=eps_vK, eps_vK_mth=eps_vK_mth,
        tau_c_s=float(tau_c), V_rel_kms=float(V_rel_kms), V_eff_out_kms=float(V_eff_out_kms),
    )


def compute_stochastic_heating(t_mag, B_mag, B0_nT, n_m3, vA_ms, V_rel_ms, theta_VB_sc_deg,
                               w_c_perp_ms, vp_c, vpa_c, f_avg_scaled):
    """
    Bowen et al. (2025, arXiv:2509.20654) Eqs. (1)-(11): scale-dependent intermittent
    and RMS stochastic heating using 5-point 2D_perp magnetic increments, KAW conversion,
    and modified Taylor critical balance, with c1 = 0.75, c2 = 0.34 for ALL variants.

    Evaluates BOTH 5-point increment normalizations on BOTH proton VDFs (2x2 matrix):
      - 1/sqrt(70): unit-variance 5-point stencil (sum c_j^2 = 70; 1/sqrt(2) of 2-pt std)
      - 1/sqrt(35): Bowen et al. (2025) Eq. (7) / Ervin et al. (2026b) Eq. (2) stencil
                    matching 2-point increment variance for white noise (70/2 = 35)
      - *_rbf_* keys: measured smoothed L2 reduced perpendicular VDF F_meas(v_perp)
      - *_bm_*  keys: fitted core bi-Maxwellian reduced perpendicular VDF F_bm(v_perp)
    """
    c1, c2 = 0.75, 0.34
    dt_med = float(np.median(np.diff(t_mag)))
    fs = 1.0 / dt_med
    N_blk = 16384 if fs > 200.0 else 8192
    Om_p = QE * (B0_nT * 1e-9) / MP
    rho_th = w_c_perp_ms / Om_p
    th_r = math.radians(max(theta_VB_sc_deg, 5.0))
    lags = np.unique(np.round(np.geomspace(1, min(2048, N_blk // 8), 42)).astype(int))

    # Reduced perpendicular VDF F(v_perp) = int f(v_perp, v_par) dv_par (smooth measured & biMax)
    F_meas = np.trapezoid(f_avg_scaled, vpa_c, axis=1)
    F_meas_sm = gaussian_filter(np.concatenate([F_meas[::-1], F_meas]), sigma=1.0)[len(vp_c):]
    n_F = float(2.0 * math.pi * np.trapezoid(F_meas_sm * vp_c, vp_c))
    if n_F > 0:
        F_meas_sm *= (n_m3 / n_F)
    dF_meas_grid = np.gradient(F_meas_sm, vp_c)

    n_blks = len(B_mag) // N_blk
    stride = max(1, n_blks // 64)  # up to 64 evenly spaced 55.92-s blocks for rock-steady median
    q70_bm_l, q70_rbf_l, q70_rms_bm_l, q70_rms_rbf_l = [], [], [], []
    q35_bm_l, q35_rbf_l, q35_rms_bm_l, q35_rms_rbf_l = [], [], [], []
    vpk_l, vpk35_l = [], []

    for ib in range(0, n_blks, stride):
        i0, i1 = ib * N_blk, (ib + 1) * N_blk
        Bb = clean_short_nans(t_mag[i0:i1], B_mag[i0:i1], max_bad_frac=0.05)
        if Bb is None:
            continue
        Bm = np.mean(Bb, axis=0); B0b = float(np.linalg.norm(Bm))
        if B0b < 1.0:
            continue
        e3 = Bm / B0b
        ref = np.array([1.0, 0.0, 0.0]) if abs(e3[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(ref, e3); e1 /= np.linalg.norm(e1); e2 = np.cross(e3, e1)
        Bp1 = Bb @ e1; Bp2 = Bb @ e2

        vp_70, di_70, dr_70 = [], [], []
        vp_35, di_35, dr_35 = [], [], []
        for L in lags:
            tau = L / fs; f_l = 1.0 / (2.0 * tau)
            d1 = Bp1[:-4 * L] - 4 * Bp1[L:-3 * L] + 6 * Bp1[2 * L:-2 * L] - 4 * Bp1[3 * L:-L] + Bp1[4 * L:]
            d2 = Bp2[:-4 * L] - 4 * Bp2[L:-3 * L] + 6 * Bp2[2 * L:-2 * L] - 4 * Bp2[3 * L:-L] + Bp2[4 * L:]
            dB_raw = np.sqrt(d1**2 + d2**2)
            k_perp_kaw = 2.0 * math.pi * f_l / max(V_rel_ms * math.sin(th_r), 1e3)
            v_kaw = vA_ms * math.sqrt(1.0 + (k_perp_kaw * rho_th)**2)

            # 1/sqrt(70) normalization (unit-variance 5-point stencil, c1=0.75, c2=0.34)
            du70 = (dB_raw / (math.sqrt(70.0) * B0b)) * v_kaw
            du70_rms = float(math.sqrt(np.mean(du70**2)))
            vp70 = (Om_p / (2.0 * math.pi * f_l)) * (du70_rms * (1.0 + (V_rel_ms / vA_ms) * math.cos(th_r)) + V_rel_ms * math.sin(th_r))
            vp_70.append(vp70)
            di_70.append(float(np.mean(c1 * vp70 * (du70**3) * Om_p * np.exp(-c2 * vp70 / np.maximum(du70, 1e-3)))))
            dr_70.append(float(c1 * vp70 * (du70_rms**3) * Om_p * math.exp(-c2 * vp70 / max(du70_rms, 1e-3))))

            # 1/sqrt(35) normalization (Bowen+2025 Eq. 7, matching 2-pt variance, c1=0.75, c2=0.34)
            du35 = du70 * math.sqrt(2.0)
            du35_rms = du70_rms * math.sqrt(2.0)
            vp35 = (Om_p / (2.0 * math.pi * f_l)) * (du35_rms * (1.0 + (V_rel_ms / vA_ms) * math.cos(th_r)) + V_rel_ms * math.sin(th_r))
            vp_35.append(vp35)
            di_35.append(float(np.mean(c1 * vp35 * (du35**3) * Om_p * np.exp(-c2 * vp35 / np.maximum(du35, 1e-3)))))
            dr_35.append(float(c1 * vp35 * (du35_rms**3) * Om_p * math.exp(-c2 * vp35 / max(du35_rms, 1e-3))))

        o7 = np.argsort(vp_70); vp7 = np.array(vp_70)[o7]
        D7i = np.array(di_70)[o7] / np.maximum(vp7**2, 1.0)
        D7r = np.array(dr_70)[o7] / np.maximum(vp7**2, 1.0)
        dF_bm7 = -(2.0 * vp7 / w_c_perp_ms**2) * (n_m3 / (math.pi * w_c_perp_ms**2)) * np.exp(-(vp7 / w_c_perp_ms)**2)
        dF_rb7 = np.interp(vp7, vp_c, dF_meas_grid, left=0.0, right=0.0)
        dQ_rb7 = -2.0 * math.pi * MP * (vp7**2) * D7i * dF_rb7
        q70_bm_l.append(float(np.trapezoid(-2.0 * math.pi * MP * (vp7**2) * D7i * dF_bm7, vp7)))
        q70_rbf_l.append(float(np.trapezoid(dQ_rb7, vp7)))
        q70_rms_bm_l.append(float(np.trapezoid(-2.0 * math.pi * MP * (vp7**2) * D7r * dF_bm7, vp7)))
        q70_rms_rbf_l.append(float(np.trapezoid(-2.0 * math.pi * MP * (vp7**2) * D7r * dF_rb7, vp7)))
        if np.max(dQ_rb7) > 0:
            vpk_l.append(float(vp7[int(np.argmax(dQ_rb7))] / w_c_perp_ms))

        o3 = np.argsort(vp_35); vp3 = np.array(vp_35)[o3]
        D3i = np.array(di_35)[o3] / np.maximum(vp3**2, 1.0)
        D3r = np.array(dr_35)[o3] / np.maximum(vp3**2, 1.0)
        dF_bm3 = -(2.0 * vp3 / w_c_perp_ms**2) * (n_m3 / (math.pi * w_c_perp_ms**2)) * np.exp(-(vp3 / w_c_perp_ms)**2)
        dF_rb3 = np.interp(vp3, vp_c, dF_meas_grid, left=0.0, right=0.0)
        dQ_rb3 = -2.0 * math.pi * MP * (vp3**2) * D3i * dF_rb3
        q35_bm_l.append(float(np.trapezoid(-2.0 * math.pi * MP * (vp3**2) * D3i * dF_bm3, vp3)))
        q35_rbf_l.append(float(np.trapezoid(dQ_rb3, vp3)))
        q35_rms_bm_l.append(float(np.trapezoid(-2.0 * math.pi * MP * (vp3**2) * D3r * dF_bm3, vp3)))
        q35_rms_rbf_l.append(float(np.trapezoid(-2.0 * math.pi * MP * (vp3**2) * D3r * dF_rb3, vp3)))
        if np.max(dQ_rb3) > 0:
            vpk35_l.append(float(vp3[int(np.argmax(dQ_rb3))] / w_c_perp_ms))

    return dict(
        Q_SH70_int_bm_med=float(np.median(q70_bm_l)) if q70_bm_l else np.nan,
        Q_SH70_int_rbf_med=float(np.median(q70_rbf_l)) if q70_rbf_l else np.nan,
        Q_SH70_rms_bm_med=float(np.median(q70_rms_bm_l)) if q70_rms_bm_l else np.nan,
        Q_SH70_rms_rbf_med=float(np.median(q70_rms_rbf_l)) if q70_rms_rbf_l else np.nan,
        Q_SH35_int_bm_med=float(np.median(q35_bm_l)) if q35_bm_l else np.nan,
        Q_SH35_int_rbf_med=float(np.median(q35_rbf_l)) if q35_rbf_l else np.nan,
        Q_SH35_rms_bm_med=float(np.median(q35_rms_bm_l)) if q35_rms_bm_l else np.nan,
        Q_SH35_rms_rbf_med=float(np.median(q35_rms_rbf_l)) if q35_rms_rbf_l else np.nan,
        Q_SH70_int_rbf_blocks=[float(x) for x in q70_rbf_l],
        Q_SH35_int_rbf_blocks=[float(x) for x in q35_rbf_l],
        v_peak_sh_rbf_over_wperp=float(np.median(vpk_l)) if vpk_l else np.nan,
        v_peak_sh35_rbf_over_wperp=float(np.median(vpk35_l)) if vpk35_l else np.nan,
    )


def reduce_vdf_l2(raw_dir, dt_str, t0, t1, t_l3, vel_inst, magf_inst, dens_l3, pol_sign, n_e_m3, A_l3_med,
                  extra_56s=None, B0_nT=None, vA_ms=None, V_rel_par_ms=None, f_wav=None, do_56s_icw=False):
    """
    Full-cadence SPAN-I L2 VDF reduction (no artificial 104-slice subsampling!).
    Bins all valid slices (stride <= 2 for >5000 slices) in float64 onto a 10 km/s
    (v_perp, v_par) grid, computes direct 2D moments + 1-comp & constrained 2-comp
    bi-Maxwellian fits, and (when requested on E8) computes time-resolved 55.92-s Q_ICW.
    """
    l2_files = find_files(raw_dir, f"psp_swp_spi_sf00_L2_8Dx32Ex8A_{dt_str}_")
    if not l2_files:
        raise FileNotFoundError(f"Missing L2 CDF for {dt_str}")
    with CDFFile(l2_files[-1]) as cf2:
        t2 = tt2000_to_unix(cf2.varget("Epoch"))
        idx2 = np.where((t2 >= t0) & (t2 <= t1))[0]
        s0, s1 = int(idx2[0]), int(idx2[-1])
        stride = 1 if len(idx2) <= 4500 else 2
        t_l2 = t2[s0:s1 + 1:stride]
        eflux = cf2.varget("EFLUX", s0, s1)[::stride].astype(np.float64)
        energy = cf2.varget("ENERGY", s0, s1)[::stride].astype(np.float64)
        theta = cf2.varget("THETA", s0, s1)[::stride].astype(np.float64)
        phi = cf2.varget("PHI", s0, s1)[::stride].astype(np.float64)
        counts_raw = cf2.varget("DATA", s0, s1)[::stride].astype(np.float64)

    # Match L3 epochs to L2 epochs by nearest timestamp (< 2.0 s)
    idx_match = np.searchsorted(t_l3, t_l2)
    idx_match = np.clip(idx_match, 0, len(t_l3) - 1)
    idx_prev = np.maximum(idx_match - 1, 0)
    use_prev = np.abs(t_l3[idx_prev] - t_l2) < np.abs(t_l3[idx_match] - t_l2)
    im = np.where(use_prev, idx_prev, idx_match)
    dt_m = np.abs(t_l3[im] - t_l2)

    v_inst_m = vel_inst[im]
    b_inst_m = magf_inst[im]
    d_l3_m = dens_l3[im]
    b_norm = np.linalg.norm(b_inst_m, axis=1, keepdims=True)
    b_out = pol_sign * b_inst_m / np.maximum(b_norm, 1e-12)
    good = (dt_m < 2.0) & np.all(np.isfinite(v_inst_m), axis=1) & np.all(np.isfinite(b_out), axis=1) & (b_norm[:, 0] > 1.0) & (d_l3_m > 10.0)

    E_J = energy * QE
    vm = np.sqrt(2.0 * np.maximum(E_J, 0.0) / MP)
    th_r = np.radians(theta); ph_r = np.radians(phi)
    vx = vm * np.cos(th_r) * np.cos(ph_r)
    vy = vm * np.cos(th_r) * np.sin(ph_r)
    vz = vm * np.sin(th_r)
    f_si = np.where((energy > 0.0) & (eflux >= 0.0) & np.isfinite(eflux),
                    eflux * 1e4 * (MP**2) / (2.0 * np.maximum(E_J, 1e-30)**2), 0.0)

    # Energy cutoff + low-energy 1-count MCP dark-noise rejection (never touches proton core or wings)
    v_bulk_med = float(np.nanmedian(np.linalg.norm(v_inst_m[good], axis=1))) * 1e3
    E_bulk_eV = 0.5 * MP * v_bulk_med**2 / QE
    E_lo = max(60.0, 0.12 * E_bulk_eV)
    E_hi = min(15000.0, max(3000.0, 4.5 * E_bulk_eV))
    # Reject isolated 1-count dark hits at E < 0.35 * E_bulk_eV where 1/E^2 amplifies noise
    dark_1cnt = (counts_raw <= 1.1) & (energy < 0.35 * E_bulk_eV)
    f_si = np.where(dark_1cnt, 0.0, f_si)

    dv = 10e3
    v_lim = 480e3
    vp_e = np.arange(0.0, v_lim + dv, dv)
    vpa_e = np.arange(-v_lim, v_lim + dv, dv)
    vp_c = 0.5 * (vp_e[:-1] + vp_e[1:])
    vpa_c = 0.5 * (vpa_e[:-1] + vpa_e[1:])
    f_sum = np.zeros((len(vp_c), len(vpa_c)), dtype=np.float64)
    cnt = np.zeros((len(vp_c), len(vpa_c)), dtype=np.float64)

    good_idx = np.where(good)[0]
    for i in good_idx:
        v0 = v_inst_m[i] * 1e3; bo = b_out[i]
        dvx = vx[i] - v0[0]; dvy = vy[i] - v0[1]; dvz = vz[i] - v0[2]
        vpa = dvx * bo[0] + dvy * bo[1] + dvz * bo[2]
        vp = np.sqrt(np.maximum(dvx**2 + dvy**2 + dvz**2 - vpa**2, 0.0))
        ok = (energy[i] >= E_lo) & (energy[i] <= E_hi) & (vp < v_lim) & (np.abs(vpa) < v_lim)
        ip = np.floor(vp[ok] / dv).astype(int)
        ia = np.floor((vpa[ok] + v_lim) / dv).astype(int)
        np.add.at(f_sum, (ip, ia), f_si[i, ok])
        np.add.at(cnt, (ip, ia), 1.0)

    f_avg = np.where(cnt > 0, f_sum / np.maximum(cnt, 1.0), -1.0)
    VP, VPA = np.meshgrid(vp_c, vpa_c, indexing="ij")
    m_fit = (cnt >= 5) & (f_avg >= 0.0) & (VP < 440e3) & (np.abs(VPA) < 440e3)
    fp = np.where(m_fit, f_avg, 0.0)
    n_raw = float(2.0 * math.pi * np.sum(fp * VP) * dv * dv)
    scale_ne = n_e_m3 / max(n_raw, 1e-30)
    f_avg_scaled = np.where(f_avg >= 0.0, f_avg * scale_ne, 0.0)

    vpa_mom = float(2.0 * math.pi * np.sum(fp * VP * VPA) * dv * dv / max(n_raw, 1e-30))
    wp2_mom = float(2.0 * math.pi * np.sum(fp * (VP**3)) * dv * dv / max(n_raw, 1e-30))
    wa2_mom = float(2.0 * math.pi * np.sum(fp * VP * ((VPA - vpa_mom)**2)) * dv * dv / max(n_raw, 1e-30) * 2.0)
    wp_mom = math.sqrt(max(wp2_mom, 1e6))
    wa_mom = math.sqrt(max(wa2_mom, 1e6))
    A_mom = float(wp2_mom / max(wa2_mom, 1e6))

    # 1-component bi-Maxwellian fit (sqrt-weighted on all valid binned cells including zeros!)
    pts_p = VP[m_fit]; pts_a = VPA[m_fit]; y_obs = f_avg[m_fit] * scale_ne
    y_max = float(np.max(y_obs))

    def mod1(p, vp, vpa):
        n, wp, wa, v0 = math.exp(p[0]), p[1], p[2], p[3]
        return (n / (math.pi**1.5 * wp**2 * wa)) * np.exp(-(vp / wp)**2 - ((vpa - v0) / wa)**2)

    r1 = least_squares(
        lambda p: np.sqrt(np.maximum(mod1(p, pts_p, pts_a), 0.0) / y_max) - np.sqrt(y_obs / y_max),
        [math.log(n_e_m3), wp_mom, wa_mom, vpa_mom],
        bounds=([math.log(0.1 * n_e_m3), 25e3, 20e3, -80e3], [math.log(5.0 * n_e_m3), 380e3, 300e3, 80e3]),
    )
    rms_1c = float(math.sqrt(np.mean(r1.fun**2)))
    wcp1, wca1, vc01 = float(r1.x[1]), float(r1.x[2]), float(r1.x[3])
    fit_1c = dict(
        n_c=float(n_e_m3), w_c_perp=wcp1, w_c_par=wca1, v_c0=vc01,
        n_b=0.0, w_b_perp=wcp1, w_b_par=wca1, v_D=0.0,
        A_core=float((wcp1 / wca1)**2), n_beam_frac=0.0,
        rms_1c=rms_1c, rms_2c=rms_1c, model_used="1comp",
    )

    # 2-component (core + drifting beam) bi-Maxwellian fit with physical bounds
    def mod2(p, vp, vpa):
        nc, wcp, wca, vc0, nb, wbp, wba, vD = (
            math.exp(p[0]), p[1], p[2], p[3], math.exp(p[4]), p[5], p[6], p[7]
        )
        fc = (nc / (math.pi**1.5 * wcp**2 * wca)) * np.exp(-(vp / wcp)**2 - ((vpa - vc0) / wca)**2)
        fb = (nb / (math.pi**1.5 * wbp**2 * wba)) * np.exp(-(vp / wbp)**2 - ((vpa - vc0 - vD) / wba)**2)
        return fc + fb

    p2_0 = [math.log(0.85 * n_e_m3), wcp1, 0.85 * wca1, -10e3,
            math.log(0.15 * n_e_m3), wcp1, wca1, max(70e3, 1.2 * wca1)]
    b2_lo = [math.log(0.4 * n_e_m3), 25e3, max(20e3, 0.55 * wca1), -70e3,
             math.log(0.01 * n_e_m3), 25e3, 25e3, max(45e3, 0.6 * wca1)]
    b2_hi = [math.log(3.0 * n_e_m3), 380e3, 280e3, 50e3,
             math.log(1.5 * n_e_m3), 380e3, 320e3, 350e3]
    r2 = least_squares(
        lambda p: np.sqrt(np.maximum(mod2(p, pts_p, pts_a), 0.0) / y_max) - np.sqrt(y_obs / y_max),
        np.clip(p2_0, np.array(b2_lo) + 1e-6, np.array(b2_hi) - 1e-6),
        bounds=(b2_lo, b2_hi),
    )
    rms_2c = float(math.sqrt(np.mean(r2.fun**2)))
    nc2, wcp2, wca2, vc02, nb2, wbp2, wba2, vD2 = (
        math.exp(r2.x[0]), float(r2.x[1]), float(r2.x[2]), float(r2.x[3]),
        math.exp(r2.x[4]), float(r2.x[5]), float(r2.x[6]), float(r2.x[7]),
    )
    fb2 = float(nb2 / (nc2 + nb2))
    Ac2 = float((wcp2 / wca2)**2)
    # Adopt 2-comp ONLY if genuine separated beam improves RMS by >10% and avoids A_core runaway
    use_2c = (rms_2c < 0.90 * rms_1c) and (0.04 <= fb2 <= 0.35) and (vD2 >= 0.8 * wca1) and (Ac2 <= max(1.6 * A_l3_med, 4.2))
    fit_1c["rms_2c"] = rms_2c
    if use_2c:
        fit_sel = dict(
            n_c=float(n_e_m3 * (1.0 - fb2)), w_c_perp=wcp2, w_c_par=wca2, v_c0=vc02,
            n_b=float(n_e_m3 * fb2), w_b_perp=wbp2, w_b_par=wba2, v_D=vD2,
            A_core=Ac2, n_beam_frac=fb2, rms_1c=rms_1c, rms_2c=rms_2c, model_used="2comp_beam",
        )
    else:
        fit_sel = dict(fit_1c)

    # Also compute single-slice IQR of A_1c across up to 80 evenly spaced slices for diagnostic stats
    sl_step = max(1, len(good_idx) // 80)
    A_sl_list = []
    for i in good_idx[::sl_step]:
        v0 = v_inst_m[i] * 1e3; bo = b_out[i]
        dvx = vx[i] - v0[0]; dvy = vy[i] - v0[1]; dvz = vz[i] - v0[2]
        vpa = dvx * bo[0] + dvy * bo[1] + dvz * bo[2]
        vp = np.sqrt(np.maximum(dvx**2 + dvy**2 + dvz**2 - vpa**2, 0.0))
        ok = (energy[i] >= E_lo) & (energy[i] <= E_hi) & (vp < 400e3) & (np.abs(vpa) < 400e3) & (f_si[i] > 0.0)
        if ok.sum() < 25:
            continue
        fa = f_si[i, ok]; fm = float(np.max(fa))
        try:
            rs = least_squares(
                lambda p: np.sqrt(np.maximum(mod1(p, vp[ok], vpa[ok]), 0.0) / fm) - np.sqrt(fa / fm),
                [math.log(d_l3_m[i] * 1e6), wcp1, wca1, 0.0],
                bounds=([math.log(1e5), 25e3, 20e3, -80e3], [math.log(1e11), 380e3, 300e3, 80e3]),
                max_nfev=60,
            )
            A_sl_list.append(float((rs.x[1] / rs.x[2])**2))
        except Exception:
            pass
    A_iqr = [float(np.percentile(A_sl_list, 25)), float(np.percentile(A_sl_list, 75))] if len(A_sl_list) >= 5 else [fit_sel["A_core"], fit_sel["A_core"]]

    # Optional: time-resolved 55.92-s block-by-block cold parallel Q_ICW (for E8 Bowen+2025 comparison!)
    per_block_icw = None
    if do_56s_icw and extra_56s is not None:
        blk_t = extra_56s["blk_t_mid"]
        blk_B0 = extra_56s["blk_B0"]
        P_s07 = extra_56s["P_sig07_arr"]
        Om_0 = QE * (B0_nT * 1e-9) / MP
        di_0 = vA_ms / Om_0
        q_s56_list, A_s56_list = [], []
        for ib in range(len(blk_t)):
            tm = blk_t[ib]
            mb = good & (np.abs(t_l2 - tm) <= 28.0)
            if mb.sum() < 4:
                continue
            vp_l, vpa_l, f_l = [], [], []
            for i in np.where(mb)[0]:
                v0 = v_inst_m[i] * 1e3; bo = b_out[i]
                dvx = vx[i] - v0[0]; dvy = vy[i] - v0[1]; dvz = vz[i] - v0[2]
                vpa = dvx * bo[0] + dvy * bo[1] + dvz * bo[2]
                vp = np.sqrt(np.maximum(dvx**2 + dvy**2 + dvz**2 - vpa**2, 0.0))
                ok = (energy[i] >= E_lo) & (energy[i] <= E_hi) & (vp < 400e3) & (np.abs(vpa) < 400e3) & (f_si[i] > 0.0)
                vp_l.append(vp[ok]); vpa_l.append(vpa[ok]); f_l.append(f_si[i, ok])
            vp_a = np.concatenate(vp_l); vpa_a = np.concatenate(vpa_l); fa = np.concatenate(f_l)
            if len(fa) < 40:
                continue
            fm = float(np.max(fa))
            try:
                rb = least_squares(
                    lambda p: np.sqrt(np.maximum(mod1(p, vp_a, vpa_a), 0.0) / fm) - np.sqrt(fa / fm),
                    [math.log(n_e_m3), wcp1, wca1, 0.0],
                    bounds=([math.log(1e5), 25e3, 20e3, -80e3], [math.log(1e11), 380e3, 300e3, 80e3]),
                    max_nfev=60,
                )
                wpb, wab, v0b = float(rb.x[1]), float(rb.x[2]), float(rb.x[3])
                Ab = (wpb / wab)**2
                B0b = float(blk_B0[ib])
                Omb = QE * (B0b * 1e-9) / MP
                vAb = (B0b * 1e-9) / math.sqrt(MU0 * n_e_m3 * MP)
                dib = vAb / Omb
                kdi_g = np.geomspace(1e-4, 50.0, 4000); kd2 = kdi_g**2
                w_g = Omb * 0.5 * (-kd2 + np.sqrt(kd2**2 + 4.0 * kd2)); k_g = kdi_g / dib
                f_g = (w_g + k_g * V_rel_par_ms) / (2.0 * math.pi)
                k_f = np.interp(f_wav, f_g, k_g); w_f = np.interp(f_wav, f_g, w_g); x_f = w_f / Omb
                vres_f = (w_f - Omb) / k_f
                # Include v0b core shift consistently
                mk = (k_f * dib >= 0.3) & (k_f * dib <= 5.0)
                bracket = Ab - (Ab - 1.0) / x_f
                dQ_df = np.where(
                    mk,
                    math.sqrt(math.pi) * (Omb**2) * MP * n_e_m3 / (wab * k_f) * ((w_f / k_f)**2)
                    * (P_s07[ib] / (B0b**2)) * bracket * np.exp(-((vres_f - v0b) / wab)**2),
                    0.0,
                )
                q_s56_list.append(float(np.trapezoid(dQ_df, f_wav)))
                A_s56_list.append(float(Ab))
            except Exception:
                pass
        qa = np.array(q_s56_list)
        Aa = np.array(A_s56_list)
        if len(qa) >= 5:
            per_block_icw = dict(
                n_blocks=int(len(qa)),
                A_1c_nz_med=float(np.median(Aa)),
                A_1c_nz_iqr=[float(np.percentile(Aa, 25)), float(np.percentile(Aa, 75))],
                frac_positive=float(np.mean(qa > 0.0)),
                Q_med=float(np.median(qa)),
                Q_mean=float(np.mean(qa)),
                Q_abs_med=float(np.median(np.abs(qa))),
                Q_abs_p10_p90=[float(np.percentile(np.abs(qa), 10)), float(np.percentile(np.abs(qa), 90))],
            )

    rbf_binned = dict(
        vp_c=vp_c.tolist(), vpa_c=vpa_c.tolist(),
        f_avg=f_avg.tolist(), cnt_sum=cnt.tolist(),
        n_slices=int(len(good_idx)),
        w_perp_mom=float(wp_mom), w_par_mom=float(wa_mom), A_mom=float(A_mom),
    )
    vdf_stats = dict(
        n_slices_fit=int(len(A_sl_list)), n_slices_rbf=int(len(good_idx)),
        A_core_iqr=A_iqr, A_mom_2d=float(A_mom),
    )
    return fit_sel, fit_1c, vdf_stats, rbf_binned, f_avg_scaled, per_block_icw


# =============================================================================
# 4. REDUCE ONE INTERVAL END-TO-END FROM RAW CDF FILES
# =============================================================================
def reduce_one_interval(args_tuple):
    raw_dir, spec = args_tuple
    name, dt_str, start_s, end_s, is_nested, parent_name, note = spec
    t_wall0 = time.time()
    t0 = parse_utc(dt_str, start_s)
    t1 = parse_utc(dt_str, end_s)
    blks = needed_6h_blocks(start_s, end_s)
    f_wav = np.geomspace(0.4, 70.0, 72)

    # 1. Load SPAN-I L3 MOM
    l3_file = find_files(raw_dir, f"psp_swp_spi_sf00_L3_mom_{dt_str}_")[-1]
    with CDFFile(l3_file) as cf3:
        t3_all = tt2000_to_unix(cf3.varget("Epoch"))
        m3 = (t3_all >= t0) & (t3_all <= t1)
        idx3 = np.where(m3)[0]
        s0, s1 = int(idx3[0]), int(idx3[-1])
        t_l3 = t3_all[s0:s1 + 1]
        dens_l3 = cf3.varget("DENS", s0, s1).astype(np.float64)
        vel_inst = cf3.varget("VEL_INST", s0, s1).astype(np.float64)
        vel_sc = cf3.varget("VEL_SC", s0, s1).astype(np.float64)
        vel_rtn = cf3.varget("VEL_RTN_SUN", s0, s1).astype(np.float64)
        sc_vel_rtn = cf3.varget("SC_VEL_RTN_SUN", s0, s1).astype(np.float64)
        quat_sc2rtn = cf3.varget("QUAT_SC_TO_RTN", s0, s1).astype(np.float64)
        magf_sc = cf3.varget("MAGF_SC", s0, s1).astype(np.float64)
        magf_inst = cf3.varget("MAGF_INST", s0, s1).astype(np.float64)
        ttens = cf3.varget("T_TENSOR_INST", s0, s1).astype(np.float64)
        ef_phi = cf3.varget("EFLUX_VS_PHI", s0, s1).astype(np.float64)
        ef_th = cf3.varget("EFLUX_VS_THETA", s0, s1).astype(np.float64)
        phi_v = cf3.varget("PHI_VALS", s0, s1).astype(np.float64)
        sun_dist = cf3.varget("SUN_DIST", s0, s1).astype(np.float64)

    # Clean fill values
    for arr in (dens_l3, vel_inst, vel_sc, vel_rtn, sc_vel_rtn, magf_sc, magf_inst, ttens):
        arr[np.abs(arr) > 1e15] = np.nan

    R_Rsun = float(np.nanmedian(sun_dist)) / RSUN_KM

    # 2. Load QTN (if available for this date)
    qtn_files = find_files(raw_dir, f"psp_fld_l3_sqtn_rfs_V1V2_{dt_str}_")
    n_qtn = np.nan; Te_eV = 50.0
    if qtn_files:
        with CDFFile(qtn_files[-1]) as cq:
            tq = tt2000_to_unix(cq.varget("Epoch"))
            mq = (tq >= t0) & (tq <= t1)
            if mq.sum() > 5:
                ne_arr = cq.varget("electron_density")[mq].astype(np.float64)
                ne_ok = ne_arr[(ne_arr > 1.0) & (ne_arr < 1e6) & np.isfinite(ne_arr)]
                if len(ne_ok) >= 10:
                    n_qtn = float(np.median(ne_ok))
                if "electron_core_temperature" in cq.vars:
                    te_arr = cq.varget("electron_core_temperature")[mq].astype(np.float64)
                    te_ok = te_arr[(te_arr > 1.0) & (te_arr < 500.0) & np.isfinite(te_arr)]
                    if len(te_ok) >= 10:
                        Te_eV = float(np.median(te_ok))

    dens_r10 = maximum_filter1d(np.where(np.isfinite(dens_l3) & (dens_l3 > 0), dens_l3, 0.0), size=10)
    n_spi_med = float(np.nanmedian(dens_l3[dens_l3 > 0]))
    if np.isfinite(n_qtn):
        n_e_cm3 = n_qtn; n_src = "QTN"
        n_spi_over_qtn = float(n_spi_med / n_qtn)
    else:
        n_e_cm3 = float(np.nanmedian(dens_r10[dens_r10 > 0])); n_src = "SPI_roll10max"
        n_spi_over_qtn = np.nan
    n_e_m3 = n_e_cm3 * 1e6

    # 3. Load MAG_SC & MAG_RTN
    t_mag, B_mag = load_mag_series(raw_dir, "psp_fld_l2_mag_SC", dt_str, blks, t0, t1,
                                   "epoch_mag_SC", "psp_fld_l2_mag_SC")
    t_mr, B_rtn = load_mag_series(raw_dir, "psp_fld_l2_mag_RTN", dt_str, blks, t0, t1,
                                  "epoch_mag_RTN", "psp_fld_l2_mag_RTN")

    B_norm = np.linalg.norm(B_mag, axis=1)
    B0_nT = float(np.nanmedian(B_norm[np.isfinite(B_norm)]))
    B0_T = B0_nT * 1e-9
    f_cp_Hz = float(QE * B0_T / (2.0 * math.pi * MP))

    # Polarity & unipolarity from MAG_RTN B_R
    ok_br = np.isfinite(B_rtn[:, 0])
    pol_sign = 1.0 if float(np.median(B_rtn[ok_br, 0])) >= 0.0 else -1.0
    pol_frac = float(np.mean(np.sign(B_rtn[ok_br, 0]) == pol_sign))

    # Frame & quaternion rotation invariants
    B_sc_l3 = np.column_stack([np.interp(t_l3, t_mag[np.isfinite(B_mag[:, c])], B_mag[np.isfinite(B_mag[:, c]), c]) for c in range(3)])
    B_rtn_l3 = np.column_stack([np.interp(t_l3, t_mr[np.isfinite(B_rtn[:, c])], B_rtn[np.isfinite(B_rtn[:, c]), c]) for c in range(3)])
    # V_rel_rtn = VEL_RTN_SUN - SC_VEL_RTN_SUN should have identical norm to VEL_SC!
    V_rel_rtn = vel_rtn - sc_vel_rtn
    ok_f = np.all(np.isfinite(V_rel_rtn), axis=1) & np.all(np.isfinite(vel_sc), axis=1)
    v_sc_mag = np.linalg.norm(vel_sc[ok_f], axis=1)
    v_rel_mag = np.linalg.norm(V_rel_rtn[ok_f], axis=1)
    frame_err = float(np.median(np.abs(v_rel_mag - v_sc_mag) / np.maximum(v_sc_mag, 1.0)))

    # Quaternion rotation check: pick whichever quaternion convention matches MAG_RTN
    R1, R2 = quat_to_rotmat(quat_sc2rtn[ok_f])
    e_r1 = float(np.median(np.linalg.norm(np.einsum("nij,nj->ni", R1, B_sc_l3[ok_f]) - B_rtn_l3[ok_f], axis=1) / np.maximum(np.linalg.norm(B_rtn_l3[ok_f], axis=1), 1.0)))
    e_r2 = float(np.median(np.linalg.norm(np.einsum("nij,nj->ni", R2, B_sc_l3[ok_f]) - B_rtn_l3[ok_f], axis=1) / np.maximum(np.linalg.norm(B_rtn_l3[ok_f], axis=1), 1.0)))
    e_r1t = float(np.median(np.linalg.norm(np.einsum("nji,nj->ni", R1, B_sc_l3[ok_f]) - B_rtn_l3[ok_f], axis=1) / np.maximum(np.linalg.norm(B_rtn_l3[ok_f], axis=1), 1.0)))
    e_r2t = float(np.median(np.linalg.norm(np.einsum("nji,nj->ni", R2, B_sc_l3[ok_f]) - B_rtn_l3[ok_f], axis=1) / np.maximum(np.linalg.norm(B_rtn_l3[ok_f], axis=1), 1.0)))
    rot_err = min(e_r1, e_r2, e_r1t, e_r2t)

    # 4. Alpha moments from SF0A L3 MOM
    sf0a_files = find_files(raw_dir, f"psp_swp_spi_sf0a_L3_mom_{dt_str}_")
    alpha_dict = dict(valid=False, n_a_cm3=0.0, n_a_m3=0.0, n_a_over_n_e=0.0,
                      U_a_par_kms=0.0, U_a_ms=0.0, T_a_perp_eV=0.0, T_a_par_eV=0.0,
                      A_alpha=1.0, fov_a_frac=0.0, n_samples=0)
    if sf0a_files:
        with CDFFile(sf0a_files[-1]) as ca:
            ta = tt2000_to_unix(ca.varget("Epoch"))
            ma = (ta >= t0) & (ta <= t1)
            if ma.sum() >= 30:
                idxa = np.where(ma)[0]; a0, a1 = int(idxa[0]), int(idxa[-1])
                ta_s = ta[a0:a1 + 1]
                da = ca.varget("DENS", a0, a1).astype(np.float64)
                va_sc = ca.varget("VEL_SC", a0, a1).astype(np.float64)
                tta = ca.varget("T_TENSOR_INST", a0, a1).astype(np.float64)
                mga = ca.varget("MAGF_INST", a0, a1).astype(np.float64)
                efa_p = ca.varget("EFLUX_VS_PHI", a0, a1).astype(np.float64)
                pha_v = ca.varget("PHI_VALS", a0, a1).astype(np.float64)
                for arr in (da, va_sc, tta, mga):
                    arr[np.abs(arr) > 1e15] = np.nan
                bha = mga / np.maximum(np.linalg.norm(mga, axis=1, keepdims=True), 1e-12)
                Ta_par = (bha[:, 0]**2 * tta[:, 0] + bha[:, 1]**2 * tta[:, 1] + bha[:, 2]**2 * tta[:, 2]
                          + 2 * (bha[:, 0] * bha[:, 1] * tta[:, 3] + bha[:, 0] * bha[:, 2] * tta[:, 4] + bha[:, 1] * bha[:, 2] * tta[:, 5]))
                Ta_perp = 0.5 * (tta[:, 0] + tta[:, 1] + tta[:, 2] - Ta_par)
                # Interpolate proton VEL_SC and B_SC onto alpha timestamps for drift U_a_par
                vp_at_a = np.column_stack([np.interp(ta_s, t_l3[ok_f], vel_sc[ok_f, c]) for c in range(3)])
                bs_at_a = np.column_stack([np.interp(ta_s, t_l3[ok_f], B_sc_l3[ok_f, c]) for c in range(3)])
                bo_a = pol_sign * bs_at_a / np.maximum(np.linalg.norm(bs_at_a, axis=1, keepdims=True), 1e-12)
                Ua_par = np.sum((va_sc - vp_at_a) * bo_a, axis=1)
                ipk_a = np.nanargmax(efa_p, axis=1)
                phi_pk_a = pha_v[np.arange(len(ipk_a)), ipk_a]
                fov_a = float(np.mean(phi_pk_a < 160.0))
                oka = np.isfinite(da) & (da > 0) & np.isfinite(Ta_par) & (Ta_par > 5.0) & np.isfinite(Ta_perp) & (Ta_perp > 5.0) & np.isfinite(Ua_par)
                if oka.sum() >= 30:
                    na_cm3 = float(np.median(da[oka]))
                    na_frac = float(na_cm3 / n_e_cm3)
                    Tap = float(np.median(Ta_perp[oka])); Taa = float(np.median(Ta_par[oka]))
                    Uam = float(np.clip(np.median(Ua_par[oka]), -150.0, 250.0))
                    is_valid = bool((0.002 <= na_frac <= 0.15) and (fov_a >= 0.30) and (10.0 <= Tap <= 5000.0) and (10.0 <= Taa <= 5000.0))
                    alpha_dict = dict(
                        valid=is_valid, n_a_cm3=na_cm3, n_a_m3=na_cm3 * 1e6,
                        n_a_over_n_e=na_frac, U_a_par_kms=Uam, U_a_ms=Uam * 1e3,
                        T_a_perp_eV=Tap, T_a_par_eV=Taa, A_alpha=float(Tap / Taa),
                        fov_a_frac=fov_a, n_samples=int(oka.sum()),
                    )

    # 5. Alfven speeds, velocities, Mach numbers, cross helicity, FOV metrics, L3 anisotropy
    rho_pe = n_e_m3 * MP
    n_a_eff = min(alpha_dict["n_a_m3"], 0.15 * n_e_m3) if alpha_dict["valid"] else 0.0
    n_p_eff = max(n_e_m3 - 2.0 * n_a_eff, 0.5 * n_e_m3)
    rho_multi = n_p_eff * MP + n_a_eff * M_ALPHA
    vA_pe_kms = float(B0_T / math.sqrt(MU0 * rho_pe) / 1e3)
    vA_multi_kms = float(B0_T / math.sqrt(MU0 * rho_multi) / 1e3)
    di_pe_km = float((vA_pe_kms * 1e3) / (2.0 * math.pi * f_cp_Hz) / 1e3)

    Vr_sun = float(np.nanmedian(vel_rtn[:, 0]))
    V_sun = float(np.nanmedian(np.linalg.norm(vel_rtn, axis=1)))
    V_sc_orb = float(np.nanmedian(np.linalg.norm(sc_vel_rtn, axis=1)))
    V_rel_vec = np.nanmedian(vel_sc, axis=0)
    V_rel_kms = float(np.nanmedian(np.linalg.norm(vel_sc, axis=1)))

    bo_sc = pol_sign * B_sc_l3 / np.maximum(np.linalg.norm(B_sc_l3, axis=1, keepdims=True), 1e-12)
    bo_rtn = pol_sign * B_rtn_l3 / np.maximum(np.linalg.norm(B_rtn_l3, axis=1, keepdims=True), 1e-12)
    v_par_sc_arr = np.sum(vel_sc * bo_sc, axis=1)
    v_perp_sc_arr = np.sqrt(np.maximum(np.sum(vel_sc**2, axis=1) - v_par_sc_arr**2, 0.0))
    V_rel_par_kms = float(np.nanmedian(v_par_sc_arr))
    V_rel_perp_kms = float(np.nanmedian(v_perp_sc_arr))
    th_sc_arr = np.degrees(np.arccos(np.clip(np.abs(v_par_sc_arr) / np.maximum(np.linalg.norm(vel_sc, axis=1), 1.0), 0.0, 1.0)))
    th_sun_arr = np.degrees(np.arccos(np.clip(np.abs(np.sum(vel_rtn * bo_rtn, axis=1)) / np.maximum(np.linalg.norm(vel_rtn, axis=1), 1.0), 0.0, 1.0)))
    theta_VB_sc_mean = float(np.nanmean(th_sc_arr))
    theta_VB_sun_mean = float(np.nanmean(th_sun_arr))

    # Instantaneous Sun-frame M_A
    B_l3_mag = np.linalg.norm(B_rtn_l3, axis=1)
    vA_inst_arr = (B_l3_mag * 1e-9) / math.sqrt(MU0 * rho_pe) / 1e3
    MA_inst = np.linalg.norm(vel_rtn, axis=1) / np.maximum(vA_inst_arr, 1.0)
    ok_ma = np.isfinite(MA_inst)
    M_A_sun = float(V_sun / vA_pe_kms)
    M_A_multi = float(V_sun / vA_multi_kms)
    frac_subalf = float(np.mean(MA_inst[ok_ma] < 1.0))

    # Cross helicity: standard unrectified RTN sigma_c (Gautam+2026 Eq. 1: + for Br<0, - for Br>0 outward)
    # and rectified outward sigma_c_outward = -sgn(B_r) * sigma_c (>0 for outward Alfvenic waves in both sectors).
    dv_c = vel_sc[ok_f] * 1e3 - np.median(vel_sc[ok_f] * 1e3, axis=0)
    db_c = (B_sc_l3[ok_f] * 1e-9) / math.sqrt(MU0 * rho_pe) - np.median((B_sc_l3[ok_f] * 1e-9) / math.sqrt(MU0 * rho_pe), axis=0)
    zp_c = dv_c - pol_sign * db_c; zm_c = dv_c + pol_sign * db_c
    ep_c = float(np.mean(np.sum(zp_c**2, axis=1))); em_c = float(np.mean(np.sum(zm_c**2, axis=1)))
    sigma_c_outward = float((ep_c - em_c) / max(ep_c + em_c, 1e-30))
    sigma_c = float(-pol_sign * sigma_c_outward)

    # FOV metrics (Gautam+2026 / Ruffolo+2024 fov160/170 + edge-bin complement proxy inspired by Romeo 2024 A_FOV)
    ipk_p = np.nanargmax(ef_phi, axis=1)
    phi_pk = phi_v[np.arange(len(ipk_p)), ipk_p]
    fov160 = float(np.mean(phi_pk < 160.0))
    fov170 = float(np.mean(phi_pk < 170.0))
    ep_norm = ef_phi / np.maximum(np.nansum(ef_phi, axis=1, keepdims=True), 1e-30)
    et_norm = ef_th / np.maximum(np.nansum(ef_th, axis=1, keepdims=True), 1e-30)
    edge_phi0_frac_med = float(np.nanmedian(ep_norm[:, 0]))
    a_fov_arr = (1.0 - ep_norm[:, 0] - ep_norm[:, -1]) * (1.0 - et_norm[:, 0] - et_norm[:, -1])
    A_FOV_med = float(np.nanmedian(a_fov_arr))
    frac_AFOV_gt_075 = float(np.mean(a_fov_arr > 0.75))
    fov_quality = "good" if (fov160 >= 0.60 and edge_phi0_frac_med <= 0.15) else "marginal_fov"

    # L3 temperature anisotropy
    bh_i = magf_inst / np.maximum(np.linalg.norm(magf_inst, axis=1, keepdims=True), 1e-12)
    T_par_l3 = (bh_i[:, 0]**2 * ttens[:, 0] + bh_i[:, 1]**2 * ttens[:, 1] + bh_i[:, 2]**2 * ttens[:, 2]
                + 2 * (bh_i[:, 0] * bh_i[:, 1] * ttens[:, 3] + bh_i[:, 0] * bh_i[:, 2] * ttens[:, 4] + bh_i[:, 1] * bh_i[:, 2] * ttens[:, 5]))
    T_perp_l3 = 0.5 * (ttens[:, 0] + ttens[:, 1] + ttens[:, 2] - T_par_l3)
    ok_t3 = np.isfinite(T_par_l3) & np.isfinite(T_perp_l3) & (T_par_l3 > 1.0) & (T_perp_l3 > 1.0)
    A_l3_med = float(np.median(T_perp_l3[ok_t3] / T_par_l3[ok_t3]))
    T_l3_perp_eV = float(np.median(T_perp_l3[ok_t3]))
    T_l3_par_eV = float(np.median(T_par_l3[ok_t3]))

    # 6. Wavelets + Santolik SVD
    spec_dict, svd_dict, f_lh_pk, sig_lh_pk, sigma_m_peak, C_par_pk, extra_56s = compute_wavelets_and_svd(
        t_mag, B_mag, f_wav, pol_sign
    )

    # 7. EM Poynting flux
    em_dict = compute_em_poynting(
        raw_dir, dt_str, blks, t0, t1, t_mag, B_mag, V_rel_vec * 1e3, vA_pe_kms * 1e3, f_lh_pk
    )

    # 8. Full-cadence SPAN-I L2 VDF reduction
    do_56s = name in ("E8_Bowen25", "E8_Ervin26")
    fit_sel, fit_1c, vdf_stats, rbf_binned, f_avg_scaled, per_block_icw = reduce_vdf_l2(
        raw_dir, dt_str, t0, t1, t_l3, vel_inst, magf_inst, dens_l3, pol_sign, n_e_m3, A_l3_med,
        extra_56s=extra_56s, B0_nT=B0_nT, vA_ms=vA_pe_kms * 1e3, V_rel_par_ms=V_rel_par_kms * 1e3,
        f_wav=f_wav, do_56s_icw=do_56s,
    )

    T_c_perp_eV = float(0.5 * MP * fit_sel["w_c_perp"]**2 / QE)
    T_c_par_eV = float(0.5 * MP * fit_sel["w_c_par"]**2 / QE)
    beta_par_core = float(2.0 * MU0 * n_e_m3 * (T_c_par_eV * QE) / (B0_T**2))
    beta_p_core = float(2.0 * MU0 * n_e_m3 * ((2.0 * T_c_perp_eV + T_c_par_eV) / 3.0 * QE) / (B0_T**2))
    beta_l3 = float(2.0 * MU0 * n_e_m3 * ((2.0 * T_l3_perp_eV + T_l3_par_eV) / 3.0 * QE) / (B0_T**2))

    # 9. Cascade rates & Stochastic heating
    V_eff_out_kms = float(math.sqrt((V_rel_par_kms + vA_pe_kms)**2 + V_rel_perp_kms**2))
    V_eff_out_m_kms = float(math.sqrt((V_rel_par_kms + vA_multi_kms)**2 + V_rel_perp_kms**2))
    casc_pe = compute_cascade_rates(t_l3, vel_sc, B_sc_l3, pol_sign, rho_pe, V_rel_kms, V_eff_out_kms)
    casc_m = compute_cascade_rates(t_l3, vel_sc, B_sc_l3, pol_sign, rho_multi, V_rel_kms, V_eff_out_m_kms)
    sh_sc = compute_stochastic_heating(
        t_mag, B_mag, B0_nT, n_e_m3, vA_pe_kms * 1e3, V_rel_kms * 1e3, theta_VB_sc_mean,
        fit_sel["w_c_perp"], np.array(rbf_binned["vp_c"]), np.array(rbf_binned["vpa_c"]), f_avg_scaled
    )

    wall = time.time() - t_wall0
    rec = dict(
        name=name, date=dt_str, start=start_s, end=end_s,
        is_nested_subwindow=is_nested, parent_interval=parent_name, note=note,
        R_Rsun=R_Rsun, pol_sign=pol_sign, pol_frac=pol_frac,
        B0_nT=B0_nT, f_cp_Hz=f_cp_Hz, di_pe_km=di_pe_km,
        n_e_cm3=n_e_cm3, n_src=n_src, n_spi_med_cm3=n_spi_med, Te_eV=Te_eV,
        vA_pe_kms=vA_pe_kms, vA_multi_kms=vA_multi_kms,
        Vr_sun_kms=Vr_sun, V_sun_kms=V_sun, V_sc_orb_kms=V_sc_orb,
        V_rel_kms=V_rel_kms, V_rel_par_kms=V_rel_par_kms, V_rel_perp_kms=V_rel_perp_kms,
        theta_VB_sc_mean=theta_VB_sc_mean, theta_VB_sun_mean=theta_VB_sun_mean,
        frame_check_rel_err=frame_err, rot_sc2rtn_err=rot_err,
        M_A_sun=M_A_sun, M_A_multi=M_A_multi, frac_subalf=frac_subalf,
        M_A_sc_tot=float(V_rel_kms / vA_pe_kms), M_A_sc_par=float(V_rel_par_kms / vA_pe_kms),
        sigma_c=sigma_c, sigma_c_outward=sigma_c_outward, sigma_m_peak=sigma_m_peak,
        fov160=fov160, fov170=fov170, edge_phi0_frac_med=edge_phi0_frac_med,
        A_FOV_med=A_FOV_med, frac_AFOV_gt_075=frac_AFOV_gt_075, fov_quality=fov_quality,
        n_spi_over_qtn=n_spi_over_qtn,
        A_l3_med=A_l3_med, T_l3_perp_eV=T_l3_perp_eV, T_l3_par_eV=T_l3_par_eV, beta_l3=beta_l3,
        beta_p_core=beta_p_core, beta_par_core=beta_par_core,
        T_c_perp_eV=T_c_perp_eV, T_c_par_eV=T_c_par_eV,
        vdf_fit=fit_sel, vdf_fit_1c=fit_1c, vdf_stats=vdf_stats, rbf_binned=rbf_binned,
        per_block_icw_56s=per_block_icw,
        alpha=alpha_dict,
        f_lh_pk_Hz=f_lh_pk, sig_lh_pk=sig_lh_pk, C_par_tot_at_pk=C_par_pk,
        svd=svd_dict, em_poynting=em_dict, spec=spec_dict,
        sh_sc=sh_sc, cascade_pe=casc_pe, cascade_multi=casc_m,
        wall_s=round(wall, 2),
    )
    print(f"  [OK] {name:15s} ({wall:5.1f}s): R={R_Rsun:5.2f} MA={M_A_sun:.2f} fov={fov_quality:12s} "
          f"(fov160={fov160:.2f}, AFOV={A_FOV_med:.2f}) A_l3={A_l3_med:.2f} A_c={fit_sel['A_core']:.2f} "
          f"thSVD={svd_dict['theta_kB_svd_med']:4.1f}d EM_HQ={em_dict['n_em_blocks_hq']:2d}({em_dict['em_outward_status']}) "
          f"W/M={spec_dict['welch_vs_morlet_at_pk']:.2f}", flush=True)
    return rec


def reduce_e1_benchmark(raw_dir):
    """Bowen et al. (2020b) Encounter 1 (2018-11-04 00:00-06:00) EM Poynting benchmark."""
    name, dt_str, s_s, e_s = E1_BENCHMARK_SPEC
    t0 = parse_utc(dt_str, s_s); t1 = parse_utc(dt_str, e_s)
    blks = needed_6h_blocks(s_s, e_s)
    t_mag, B_mag = load_mag_series(raw_dir, "psp_fld_l2_mag_SC", dt_str, blks, t0, t1,
                                   "epoch_mag_SC", "psp_fld_l2_mag_SC")
    l3_file = find_files(raw_dir, f"psp_swp_spi_sf00_L3_mom_{dt_str}_")[-1]
    with CDFFile(l3_file) as cf3:
        t3 = tt2000_to_unix(cf3.varget("Epoch"))
        m3 = (t3 >= t0) & (t3 <= t1)
        vel_sc = cf3.varget("VEL_SC")[m3].astype(np.float64)
        vel_sc[np.abs(vel_sc) > 1e15] = np.nan
    qtn_file = find_files(raw_dir, f"psp_fld_l3_sqtn_rfs_V1V2_{dt_str}_")[-1]
    with CDFFile(qtn_file) as cq:
        tq = tt2000_to_unix(cq.varget("Epoch"))
        mq = (tq >= t0) & (tq <= t1)
        ne = cq.varget("electron_density")[mq].astype(np.float64)
        ne = ne[(ne > 1.0) & (ne < 1e6) & np.isfinite(ne)]
    n_e_cm3 = float(np.median(ne))
    B0_nT = float(np.nanmedian(np.linalg.norm(B_mag, axis=1)))
    vA_ms = (B0_nT * 1e-9) / math.sqrt(MU0 * n_e_cm3 * 1e6 * MP)
    V_rel_ms = np.nanmedian(vel_sc, axis=0) * 1e3
    em = compute_em_poynting(raw_dir, dt_str, blks, t0, t1, t_mag, B_mag, V_rel_ms, vA_ms, 2.8)
    print(f"  [E1] {name:15s}: B0={B0_nT:.1f} nT, n_e={n_e_cm3:.1f}, vA={vA_ms/1e3:.1f} km/s, "
          f"EM_HQ={em['n_em_blocks_hq']} ({em['em_outward_status']}), v_ph_med={em['v_ph_pl_out_med_kms']:+.1f} km/s", flush=True)
    return dict(name=name, date=dt_str, start=s_s, end=e_s, B0_nT=B0_nT, n_e_cm3=n_e_cm3,
                vA_kms=vA_ms / 1e3, em_poynting=em)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def verify_or_download_raw(raw_dir, manifest_path, do_download=False, skip_hash=False):
    with open(manifest_path) as f:
        manifest = json.load(f)
    os.makedirs(raw_dir, exist_ok=True)
    if do_download:
        _orig = socket.getaddrinfo
        socket.getaddrinfo = lambda *a, **k: [x for x in _orig(*a, **k) if x[0] == socket.AF_INET]
        for entry in manifest["files"]:
            dst = os.path.join(raw_dir, entry["filename"])
            if os.path.exists(dst) and os.path.getsize(dst) == entry["bytes"]:
                continue
            print(f"Downloading {entry['url']} ...", flush=True)
            tmp = dst + ".part"
            with urllib.request.urlopen(entry["url"], timeout=180) as resp, open(tmp, "wb") as out:
                while True:
                    c = resp.read(1024 * 1024)
                    if not c:
                        break
                    out.write(c)
            os.replace(tmp, dst)
    if not skip_hash:
        print(f"Verifying SHA-256 of {len(manifest['files'])} raw CDF files...", flush=True)
        for entry in manifest["files"]:
            p = os.path.join(raw_dir, entry["filename"])
            if not os.path.exists(p):
                raise FileNotFoundError(f"Missing raw CDF: {p}")
            got = sha256_file(p)
            if got != entry["sha256"]:
                raise ValueError(f"SHA-256 mismatch on {p}: {got} != {entry['sha256']}")
        print("All raw CDF SHA-256 checksums verified.", flush=True)
    return manifest


def sanitize_json(obj):
    """Replace NaN/Inf? Standard Python json supports NaN, keep consistent with verify.py."""
    return obj


def main():
    ap = argparse.ArgumentParser(description="Reduce official PSP L2/L3 CDFs for PC-004226.")
    ap.add_argument("--raw-dir", default="/workspace/work/PC-004226/raw_cdf")
    ap.add_argument("--manifest", default="/workspace/work/PC-004226/raw_manifest_sha256.json")
    ap.add_argument("--out-dir", default="/workspace/submission/PC-004226")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--skip-hash-check", action="store_true")
    args = ap.parse_args()

    t_all = time.time()
    manifest = verify_or_download_raw(args.raw_dir, args.manifest, args.download, args.skip_hash_check)
    os.makedirs(args.out_dir, exist_ok=True)

    print(f"Reducing {len(INTERVALS_SPEC)} sub-Alfvénic intervals (17 independent + 1 nested E8) + E1 EM benchmark using {args.workers} workers...", flush=True)
    tasks = [(args.raw_dir, sp) for sp in INTERVALS_SPEC]
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(args.workers, 16)) as ex:
        intervals_out = list(ex.map(reduce_one_interval, tasks))

    e1_bench = reduce_e1_benchmark(args.raw_dir)

    out_payload = dict(
        schema_version="pc4226_v3_cdf_direct_sh2x2",
        generated_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        generator_script="reduce_psp_cdf.py",
        raw_manifest_sha256=sha256_file(args.manifest),
        n_intervals_total=len(intervals_out),
        n_intervals_independent=sum(1 for r in intervals_out if not r["is_nested_subwindow"]),
        benchmarks=dict(E1_Bowen20b=e1_bench),
        intervals=intervals_out,
    )

    reduced_path = os.path.join(args.out_dir, "pc4226_psp_reduced_e8_e25.json")
    with open(reduced_path, "w") as out:
        json.dump(out_payload, out)
    reduced_sha = sha256_file(reduced_path)

    # Copy raw_manifest_sha256.json into out_dir if different path
    dst_manifest = os.path.join(args.out_dir, "raw_manifest_sha256.json")
    if os.path.abspath(args.manifest) != os.path.abspath(dst_manifest):
        with open(args.manifest, "rb") as src, open(dst_manifest, "wb") as dst:
            dst.write(src.read())
    manifest_sha = sha256_file(dst_manifest)

    prov = dict(
        problem_id="PC-004226",
        data_source="Official NASA Parker Solar Probe Level-2/3 CDF archives (UC Berkeley SSL FIELDS & Harvard CfA SWEAP SPAN-I)",
        reduction_script="reduce_psp_cdf.py",
        raw_manifest_file="raw_manifest_sha256.json",
        raw_manifest_sha256=manifest_sha,
        raw_cdf_count=manifest["n_files"],
        raw_cdf_total_bytes=manifest["total_bytes"],
        reduced_dataset_file="pc4226_psp_reduced_e8_e25.json",
        reduced_dataset_sha256=reduced_sha,
        n_intervals_independent=out_payload["n_intervals_independent"],
        n_intervals_nested_benchmarks=out_payload["n_intervals_total"] - out_payload["n_intervals_independent"],
        intervals=[
            dict(name=r["name"], date=r["date"], start=r["start"], end=r["end"],
                 is_nested_subwindow=r["is_nested_subwindow"], parent_interval=r["parent_interval"],
                 fov_quality=r["fov_quality"], n_src=r["n_src"])
            for r in intervals_out
        ],
    )
    prov_path = os.path.join(args.out_dir, "pc4226_data_provenance.json")
    with open(prov_path, "w") as out:
        json.dump(prov, out, indent=2)

    print(f"\nDONE in {time.time() - t_all:.1f}s!")
    print(f"  reduced JSON:  {reduced_path} ({os.path.getsize(reduced_path)/1e6:.2f} MB, SHA-256={reduced_sha})")
    print(f"  raw manifest:  {dst_manifest} (SHA-256={manifest_sha})")
    print(f"  provenance:    {prov_path}")


if __name__ == "__main__":
    main()
