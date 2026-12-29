#!/usr/bin/env python3
"""
Reproducible data-bundle builder for Physics Commons PC-001790 (PC-1790):
Origin of the Excess Lensing-Like Smoothing in the Planck CMB Spectra.

This script builds EVERY array embedded in `verify.py` directly from five named
public CMB likelihood releases and CAMB (Planck 2018 fiducial LambdaCDM theory
spectra and 7-parameter finite-difference derivatives):

  1. Planck PR3 Plik-lite 2018 + 2-bin low-ell TT (PLA R3.01 / planck-lite-py; arXiv:1907.12875):
     https://github.com/heatherprince/planck-lite-py
       - data/planck2018_plik_lite/{cl_cmb_plik_v22.dat, c_matrix_plik_v22.dat,
                                    blmin.dat, blmax.dat, bweight.dat}
       - data/planck2018_low_ell/{CTT_bin_low_ell_2018.dat, blmin_low_ell.dat,
                                  blmax_low_ell.dat, bweight_low_ell.dat}

  2. Planck PR4 CamSpec-NPIPE-lite v1.0 (Jense et al. 2025, arXiv:2510.09430;
     Rosenberg, Gratton & Efstathiou 2022, arXiv:2205.10869):
     https://github.com/HTJense/camspec_npipe-lite/releases/download/v1.0/CamSpec_NPIPE_cmb_sacc.tar.gz
       - CamSpec_NPIPE_cmb_sacc.fits

  3. Planck PR4 HiLLiPoP V4.2 binned (Tristram et al. 2024, arXiv:2309.10034;
     code: https://github.com/planck-npipe/hillipop):
     https://portal.nersc.gov/cfs/cmb/planck2020/likelihoods/planck_2020_hillipop_TTTEEE_bin_v4.2.tar.gz
       - planck_2020/hillipop/data/binning_v4.2.fits
       - planck_2020/hillipop/data/invfll_PR4_v4.2_TTTEEE_bin.fits (4872 x 4872)
       - planck_2020/hillipop/data/dl_PR4_v4.2_{m1}x{m2}.fits (36 auto/cross files)
       - planck_2020/hillipop/foregrounds/{DUST_Planck_PR4_model_v4.2_{TT,EE,TE,ET}.txt,
           CIB_Planck_PR4_model.txt, SZ_Planck_PR4_model.txt,
           kSZ_Planck_PR4_model.txt, SZxCIB_Planck_PR4_model.txt}

  4. ACT DR6 CMB-only v1.0 (Louis et al. 2025, arXiv:2503.14452;
     code: https://github.com/ACTCollaboration/DR6-ACT-lite):
     https://lambda.gsfc.nasa.gov/data/act/pspipe/sacc_files/dr6_data_cmbonly.tar.gz
       - v1.0/dr6_data_cmbonly.fits

  5. SPT-3G D1-lite (SPT3G_D1_TnE_v0/lite; Camphuis et al. 2025, arXiv:2506.20707):
     https://github.com/SouthPoleTelescope/spt_candl_data
       - spt_candl_data/SPT3G_D1_TnE_v0/lite/{SPT3G_D1_TnE_lite_bdp.txt,
           SPT3G_D1_TnE_lite_cov.txt, windows/{TT,TE,EE}_lxl_window_functions.txt}

Dependencies:
  - Python 3 stdlib, numpy, scipy only when using `--theory-from verify.py`
    (includes a self-contained FITS IMAGE/BINTABLE reader fallback when
    `astropy` is not installed); `camb` is required only to regenerate the
    13 fiducial LambdaCDM theory/derivative arrays from scratch.

Usage examples:
  # Download all 5 public releases and verify all arrays embedded in verify.py:
  python3 build_arrays.py --data-dir ./cmb_data --download --check-verify verify.py

  # Rebuild from already-downloaded files without CAMB (using theory spectra from verify.py):
  python3 build_arrays.py --data-dir ./cmb_data --theory-from verify.py --check-verify verify.py

  # Rebuild everything from scratch (CAMB + public files) and save .npz / update verify.py:
  python3 build_arrays.py --data-dir ./cmb_data --out-npz bundle.npz --update-verify verify.py
"""

import argparse
import base64
import io
import os
import re
import tarfile
import time
import urllib.request
from itertools import combinations

import numpy as np
import scipy.linalg as la
from scipy.io import FortranFile
from scipy.ndimage import gaussian_filter1d

try:
    from astropy.io import fits
except ImportError:
    class _MinimalHDU:
        def __init__(self, header, data):
            self.header = header
            self.data = data

    class _MinimalHDUList(list):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def __getitem__(self, key):
            if isinstance(key, str):
                target = key.strip().upper()
                for hdu in self:
                    if str(hdu.header.get("EXTNAME", "")).strip().upper() == target:
                        return hdu
                raise KeyError(f"FITS extension {key!r} not found")
            return super().__getitem__(key)

    class _MinimalFits:
        _BITPIX = {8: ">u1", 16: ">i2", 32: ">i4", 64: ">i8", -32: ">f4", -64: ">f8"}
        _TFORM = {"L": "|b1", "B": "|u1", "I": ">i2", "J": ">i4", "K": ">i8", "E": ">f4", "D": ">f8"}

        @classmethod
        def _parse_header(cls, f):
            hdr = {}
            while True:
                blk = f.read(2880)
                if not blk:
                    return None
                ended = False
                for i in range(0, len(blk), 80):
                    card = blk[i : i + 80].decode("ascii", errors="replace")
                    key = card[:8].strip()
                    if key == "END":
                        ended = True
                        break
                    if card[8:10] != "= ":
                        continue
                    val_str = card[10:]
                    if val_str.lstrip().startswith("'"):
                        s = val_str.lstrip()[1:]
                        # Handle escaped '' quotes inside FITS string literals
                        out = []
                        j = 0
                        while j < len(s):
                            if s[j] == "'":
                                if j + 1 < len(s) and s[j + 1] == "'":
                                    out.append("'")
                                    j += 2
                                else:
                                    break
                            else:
                                out.append(s[j])
                                j += 1
                        hdr[key] = "".join(out).rstrip()
                    else:
                        tok = val_str.split("/")[0].strip()
                        if tok in ("T", "F"):
                            hdr[key] = tok == "T"
                        else:
                            try:
                                hdr[key] = int(tok)
                            except ValueError:
                                try:
                                    hdr[key] = float(tok)
                                except ValueError:
                                    hdr[key] = tok
                if ended:
                    return hdr

        @classmethod
        def open(cls, path):
            hdus = _MinimalHDUList()
            with open(path, "rb") as f:
                while True:
                    hdr = cls._parse_header(f)
                    if hdr is None:
                        break
                    naxis = int(hdr.get("NAXIS", 0))
                    dims = [int(hdr.get(f"NAXIS{k}", 0)) for k in range(1, naxis + 1)]
                    pcount = int(hdr.get("PCOUNT", 0))
                    gcount = int(hdr.get("GCOUNT", 1))
                    xt = str(hdr.get("XTENSION", "")).strip().upper()
                    if xt == "BINTABLE":
                        row_bytes, nrows = dims[0], dims[1]
                        raw_len = row_bytes * nrows + pcount
                        raw = f.read(row_bytes * nrows)
                        if pcount:
                            f.seek(pcount, os.SEEK_CUR)
                        rem = raw_len % 2880
                        if rem:
                            f.seek(2880 - rem, os.SEEK_CUR)
                        tfields = int(hdr.get("TFIELDS", 0))
                        fields = []
                        for j in range(1, tfields + 1):
                            name = str(hdr[f"TTYPE{j}"]).strip()
                            tform = str(hdr[f"TFORM{j}"]).strip()
                            m = re.match(r"^(\d*)([A-Z])", tform)
                            rep = int(m.group(1)) if m.group(1) else 1
                            code = m.group(2)
                            if code == "A":
                                fields.append((name, f"S{rep}"))
                            else:
                                dt = cls._TFORM[code]
                                if rep == 1:
                                    fields.append((name, dt))
                                else:
                                    fields.append((name, dt, (rep,)))
                        data = np.frombuffer(raw, dtype=np.dtype(fields), count=nrows).copy()
                    else:
                        bitpix = int(hdr.get("BITPIX", 8))
                        nelem = int(np.prod(dims)) if naxis > 0 else 0
                        nbytes = (abs(bitpix) // 8) * gcount * (pcount + nelem)
                        if nelem > 0:
                            raw = f.read(nelem * (abs(bitpix) // 8))
                            arr = np.frombuffer(raw, dtype=cls._BITPIX[bitpix], count=nelem).reshape(
                                tuple(reversed(dims))
                            ).copy()
                            bscale = float(hdr.get("BSCALE", 1.0))
                            bzero = float(hdr.get("BZERO", 0.0))
                            if bscale != 1.0 or bzero != 0.0:
                                arr = arr.astype(np.float64) * bscale + bzero
                            data = arr
                            extra = nbytes - len(raw)
                            if extra:
                                f.seek(extra, os.SEEK_CUR)
                        else:
                            data = None
                            if nbytes:
                                f.seek(nbytes, os.SEEK_CUR)
                        rem = nbytes % 2880
                        if rem:
                            f.seek(2880 - rem, os.SEEK_CUR)
                    hdus.append(_MinimalHDU(hdr, data))
            return hdus

        @classmethod
        def getdata(cls, path, ext=0):
            with cls.open(path) as h:
                return h[ext].data

    fits = _MinimalFits


# ==============================================================================
# PUBLIC RELEASE MANIFEST
# ==============================================================================
PLIK_BASE = "https://raw.githubusercontent.com/heatherprince/planck-lite-py/master/data"
PLIK_FILES = [
    ("planck2018_plik_lite/cl_cmb_plik_v22.dat", "cl_cmb_plik_v22.dat"),
    ("planck2018_plik_lite/c_matrix_plik_v22.dat", "c_matrix_plik_v22.dat"),
    ("planck2018_plik_lite/blmin.dat", "blmin.dat"),
    ("planck2018_plik_lite/blmax.dat", "blmax.dat"),
    ("planck2018_plik_lite/bweight.dat", "bweight.dat"),
    ("planck2018_low_ell/CTT_bin_low_ell_2018.dat", "CTT_bin_low_ell_2018.dat"),
    ("planck2018_low_ell/blmin_low_ell.dat", "blmin_low_ell.dat"),
    ("planck2018_low_ell/blmax_low_ell.dat", "blmax_low_ell.dat"),
    ("planck2018_low_ell/bweight_low_ell.dat", "bweight_low_ell.dat"),
]

SPT_BASE = (
    "https://raw.githubusercontent.com/SouthPoleTelescope/spt_candl_data/main/"
    "spt_candl_data/SPT3G_D1_TnE_v0/lite"
)
SPT_FILES = [
    ("SPT3G_D1_TnE_lite_bdp.txt", "SPT3G_D1_TnE_lite_bdp.txt"),
    ("SPT3G_D1_TnE_lite_cov.txt", "SPT3G_D1_TnE_lite_cov.txt"),
    ("windows/TT_lxl_window_functions.txt", "TT_lxl_window_functions.txt"),
    ("windows/TE_lxl_window_functions.txt", "TE_lxl_window_functions.txt"),
    ("windows/EE_lxl_window_functions.txt", "EE_lxl_window_functions.txt"),
]

ARCHIVE_URLS = {
    "camspec": (
        "https://github.com/HTJense/camspec_npipe-lite/releases/download/v1.0/"
        "CamSpec_NPIPE_cmb_sacc.tar.gz",
        "CamSpec_NPIPE_cmb_sacc.tar.gz",
        "CamSpec_NPIPE_cmb_sacc.fits",
    ),
    "hillipop": (
        "https://portal.nersc.gov/cfs/cmb/planck2020/likelihoods/"
        "planck_2020_hillipop_TTTEEE_bin_v4.2.tar.gz",
        "planck_2020_hillipop_TTTEEE_bin_v4.2.tar.gz",
        os.path.join("planck_2020", "hillipop", "data", "invfll_PR4_v4.2_TTTEEE_bin.fits"),
    ),
    "act": (
        "https://lambda.gsfc.nasa.gov/data/act/pspipe/sacc_files/"
        "dr6_data_cmbonly.tar.gz",
        "dr6_data_cmbonly.tar.gz",
        os.path.join("v1.0", "dr6_data_cmbonly.fits"),
    ),
}

# Fiducial Planck 2018 LambdaCDM parameters
PNAMES = ["ombh2", "omch2", "cosmomc_theta", "tau", "ln10As", "ns", "Alens"]
FID_VALS = np.array([0.02237, 0.1200, 0.0104092, 0.0544, 3.044, 0.9649, 1.0], dtype=np.float64)
FD_STEPS = [1e-4, 1e-3, 1e-5, 2e-3, 5e-3, 3e-3, 0.02]

# HiLLiPoP V4.2 physical constants & effective frequencies (matching planck_2020_hillipop/foregrounds.py)
T_CMB = 2.72548
K_B = 1.3806503e-23
H_PL = 6.626068e-34
F0 = 143.0
FSZ = {100: 100.24, 143: 143.0, 217: 222.044}
FDUST = {100: 105.2, 143: 147.5, 217: 228.1, 353: 370.5}
FCIB = FDUST
FRADIO = {100: 100.4, 143: 140.5, 217: 218.6}

HLP_FREQS = [100, 100, 143, 143, 217, 217]
HLP_MAPNAMES = ["100A", "100B", "143A", "143B", "217A", "217B"]
HLP_XFREQ_PAIRS = [(100, 100), (100, 143), (100, 217), (143, 143), (143, 217), (217, 217)]
HLP_XFREQ_LABELS = [f"{a}x{b}" for a, b in HLP_XFREQ_PAIRS]
HLP_XSPEC_PAIRS = list(combinations(range(6), 2))
HLP_XSPEC_FREQS = [(HLP_FREQS[i], HLP_FREQS[j]) for i, j in HLP_XSPEC_PAIRS]
HLP_XSPEC2XFREQ = [HLP_XFREQ_PAIRS.index(fp) for fp in HLP_XSPEC_FREQS]

# HiLLiPoP V4.2 15 nuisance parameters (Tristram et al. 2024 Table A.1 expansion point & priors)
HLP_NKEYS = [
    "A_planck", "c100", "cal143B", "c217", "AdustT", "AdustP",
    "beta_dustT", "beta_dustP", "Aradio", "Adusty", "Acib", "beta_cib",
    "Atsz", "Aksz", "xi",
]
HLP_BASE_P = dict(
    A_planck=0.9997, cal100A=1.003, cal100B=1.004, cal143B=1.004,
    cal217A=1.001, cal217B=1.001,
    AdustT=1.08, AdustP=1.20, beta_dustT=1.51, beta_dustP=1.59,
    Aradio=63.3, Adusty=6.07, Acib=1.03, beta_cib=1.85,
    Atsz=5.87, Aksz=1.5, xi=0.46,
)
HLP_T24_VAL = dict(
    A_planck=0.9997, c100=1.003, cal143B=1.004, c217=1.001,
    AdustT=1.08, AdustP=1.20, beta_dustT=1.51, beta_dustP=1.59,
    Aradio=63.3, Adusty=6.07, Acib=1.03, beta_cib=1.85,
    Atsz=5.87, Aksz=1.5, xi=0.46,
)
HLP_NPRIORS = {
    "A_planck": (1.0, 0.0025), "c100": (1.0035, 0.007), "cal143B": (1.004, 0.006),
    "c217": (1.001, 0.008), "AdustT": (1.0, 0.1), "AdustP": (1.0, 0.1),
    "beta_dustT": (1.51, 0.01), "beta_dustP": (1.59, 0.02),
    "beta_cib": (1.75, 0.06), "Aksz": (1.5, 5.0), "xi": (0.46, 0.5),
    "Aradio": (63.3, 100.0), "Adusty": (6.07, 100.0), "Acib": (1.03, 20.0), "Atsz": (5.87, 50.0),
}
HLP_EPS = {
    "A_planck": 1e-5, "c100": 1e-5, "cal143B": 1e-5, "c217": 1e-5,
    "AdustT": 1e-4, "AdustP": 1e-4, "beta_dustT": 1e-4, "beta_dustP": 1e-4,
    "Aradio": 1e-2, "Adusty": 1e-3, "Acib": 1e-3, "beta_cib": 1e-4,
    "Atsz": 1e-3, "Aksz": 1e-3, "xi": 1e-4,
}


# ==============================================================================
# DOWNLOAD & PACKING HELPERS
# ==============================================================================
def _download_file(url, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return
    print(f"  Downloading {url} -> {dst}")
    req = urllib.request.Request(url, headers={"User-Agent": "PC-001790-builder/1.0"})
    with urllib.request.urlopen(req) as resp, open(dst, "wb") as out:
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)


def download_all(data_dir):
    print("Ensuring all 5 public CMB likelihood releases are downloaded...")
    for rel_url, fname in PLIK_FILES:
        _download_file(f"{PLIK_BASE}/{rel_url}", os.path.join(data_dir, "plik", fname))
    for rel_url, fname in SPT_FILES:
        _download_file(f"{SPT_BASE}/{rel_url}", os.path.join(data_dir, "spt", fname))
    for key, (url, tar_name, sentinel) in ARCHIVE_URLS.items():
        sub = os.path.join(data_dir, key)
        os.makedirs(sub, exist_ok=True)
        if not os.path.exists(os.path.join(sub, sentinel)):
            tar_path = os.path.join(sub, tar_name)
            _download_file(url, tar_path)
            print(f"  Extracting {tar_path} -> {sub}")
            with tarfile.open(tar_path, "r:gz") as tf:
                tf.extractall(sub, filter="data")


def pack_sym(M, dtype=np.float64):
    M = 0.5 * (M + M.T)
    return M[np.triu_indices(M.shape[0])].astype(dtype)


def pack_sparse_W(W, eps=1e-8):
    nb = W.shape[0]
    starts = np.zeros(nb, dtype=np.int32)
    lens = np.zeros(nb, dtype=np.int32)
    vals = []
    for i in range(nb):
        nz = np.where(np.abs(W[i]) > eps)[0]
        if len(nz) == 0:
            starts[i], lens[i] = 0, 0
        else:
            a, z = int(nz[0]), int(nz[-1])
            starts[i], lens[i] = a, z - a + 1
            vals.append(W[i, a : z + 1].astype(np.float32))
    return starts, lens, np.concatenate(vals) if vals else np.array([], dtype=np.float32)


def load_embedded_from_verify(verify_path):
    with open(verify_path, "r") as f:
        src = f.read()
    b64 = src.split('EMBEDDED_NPZ_B64 = """')[1].split('"""')[0]
    return np.load(io.BytesIO(base64.b64decode(b64)))


# ==============================================================================
# 1. THEORY SPECTRA & DERIVATIVES (CAMB)
# ==============================================================================
def build_theory(theory_from=None):
    out = {}
    if theory_from is not None:
        print(f"[1/6] Loading fiducial theory spectra & derivatives from {theory_from}...")
        ref = load_embedded_from_verify(theory_from)
        for k in ["fid_vals", "lensed", "unlensed", "lens_pot", "lensed_12", "lensed_08"] + [f"d_{p}" for p in PNAMES]:
            out[k] = ref[k]
        return out

    import camb
    print("[1/6] Computing fiducial Planck 2018 LambdaCDM spectra & 7-param derivatives with CAMB...")

    def run_camb(p, lmax=6500, get_unl=False):
        cp = camb.CAMBparams()
        cp.set_cosmology(
            ombh2=float(p[0]), omch2=float(p[1]), cosmomc_theta=float(p[2]),
            tau=float(p[3]), mnu=0.06, nnu=3.046,
        )
        cp.InitPower.set_params(As=float(np.exp(p[4]) * 1e-10), ns=float(p[5]))
        cp.set_for_lmax(lmax, lens_potential_accuracy=4)
        cp.Alens = float(p[6])
        res = camb.get_results(cp)
        tot = res.get_lensed_scalar_cls(lmax=lmax, CMB_unit="muK")[:, [0, 1, 3]]  # [TT, EE, TE]
        if get_unl:
            unl = res.get_unlensed_scalar_cls(lmax=3500, CMB_unit="muK")[:, [0, 1, 3]]
            lpot = res.get_lens_potential_cls(lmax=3500)[:, 0]  # [L(L+1)]^2 C_L^{phiphi}/(2pi)
            return tot, unl, lpot
        return tot

    lensed, unlensed, lens_pot = run_camb(FID_VALS, lmax=6500, get_unl=True)
    out["fid_vals"] = FID_VALS.copy()
    out["lensed"] = lensed.astype(np.float32)
    out["unlensed"] = unlensed.astype(np.float64)
    out["lens_pot"] = lens_pot.astype(np.float64)

    p12 = FID_VALS.copy(); p12[6] = 1.2
    p08 = FID_VALS.copy(); p08[6] = 0.8
    out["lensed_12"] = run_camb(p12, lmax=6500)[:2501].astype(np.float32)
    out["lensed_08"] = run_camb(p08, lmax=6500)[:2501].astype(np.float32)

    for ip, (pn, h) in enumerate(zip(PNAMES, FD_STEPS)):
        pp = FID_VALS.copy(); pp[ip] += h
        pm = FID_VALS.copy(); pm[ip] -= h
        dp = (run_camb(pp, lmax=6500) - run_camb(pm, lmax=6500)) / (2.0 * h)
        out[f"d_{pn}"] = dp.astype(np.float32)
    return out


# ==============================================================================
# 2. PLIK PR3-LITE & LOW-ELL TT
# ==============================================================================
def build_plik(data_dir):
    print("[2/6] Building Plik PR3-lite 2018 & 2-bin low-ell TT arrays...")
    pdir = os.path.join(data_dir, "plik")
    out = {}

    # Low-ell TT (2 bins covering ell=2..29)
    _, low_cl, low_sig = np.genfromtxt(os.path.join(pdir, "CTT_bin_low_ell_2018.dat"), unpack=True)
    lblmin = np.loadtxt(os.path.join(pdir, "blmin_low_ell.dat")).astype(int)
    lblmax = np.loadtxt(os.path.join(pdir, "blmax_low_ell.dat")).astype(int)
    lbw = np.loadtxt(os.path.join(pdir, "bweight_low_ell.dat"))
    P_lo = np.zeros((2, 30), dtype=np.float64)
    for i in range(2):
        a, z = int(lblmin[i]) + 2, int(lblmax[i]) + 2
        ls = np.arange(a, z + 1, dtype=np.float64)
        P_lo[i, a : z + 1] = lbw[lblmin[i] : lblmax[i] + 1] * (2.0 * np.pi / (ls * (ls + 1.0)))
    out["lowTT_cl"] = low_cl.astype(np.float64)
    out["lowTT_sig"] = low_sig.astype(np.float64)
    out["lowTT_P"] = P_lo

    # High-ell Plik-lite v22 (613 bins: 215 TT, 199 TE, 199 EE)
    bval, cl_data, _ = np.genfromtxt(os.path.join(pdir, "cl_cmb_plik_v22.dat"), unpack=True)
    with FortranFile(os.path.join(pdir, "c_matrix_plik_v22.dat"), "r") as ff:
        cov_raw = ff.read_reals(dtype=np.float64).reshape((613, 613))
    cov_plik = np.tril(cov_raw) + np.tril(cov_raw, -1).T
    blmin = np.loadtxt(os.path.join(pdir, "blmin.dat")).astype(int)
    blmax = np.loadtxt(os.path.join(pdir, "blmax.dat")).astype(int)
    bw = np.loadtxt(os.path.join(pdir, "bweight.dat"))

    out["plik_data"] = cl_data.astype(np.float64)
    out["plik_cov_u"] = pack_sym(cov_plik, np.float32)
    out["plik_ell_tt"] = bval[0:215].astype(np.float64)
    out["plik_ell_te"] = bval[215:414].astype(np.float64)
    out["plik_ell_ee"] = bval[414:613].astype(np.float64)

    for m, nb in [("TT", 215), ("TE", 199), ("EE", 199)]:
        Pm = np.zeros((nb, 2509), dtype=np.float64)
        for i in range(nb):
            a, z = int(blmin[i]) + 30, int(blmax[i]) + 30
            ls = np.arange(a, z + 1, dtype=np.float64)
            Pm[i, a : z + 1] = bw[blmin[i] : blmax[i] + 1] * (2.0 * np.pi / (ls * (ls + 1.0)))
        s, l, v = pack_sparse_W(Pm)
        out[f"plik_W_{m}_s"], out[f"plik_W_{m}_l"], out[f"plik_W_{m}_v"] = s, l, v
    return out


# ==============================================================================
# 3. ACT DR6 CMB-ONLY v1.0
# ==============================================================================
def build_act(data_dir):
    print("[3/6] Building ACT DR6 CMB-only v1.0 arrays...")
    fpath = os.path.join(data_dir, "act", "v1.0", "dr6_data_cmbonly.fits")
    out = {}
    W_act = {}
    with fits.open(fpath) as h:
        d_tt = h["data:cl_00"].data
        d_te = h["data:cl_0e"].data
        d_ee = h["data:cl_ee"].data
        out["act_data"] = np.concatenate([d_tt["value"], d_te["value"], d_ee["value"]]).astype(np.float64)
        out["act_cov_u"] = pack_sym(h["covariance"].data.astype(np.float64), np.float64)
        out["act_ell_tt"] = d_tt["ell"].astype(np.float64)
        out["act_ell_te"] = d_te["ell"].astype(np.float64)
        out["act_ell_ee"] = d_ee["ell"].astype(np.float64)
        for m, hdu_idx in [("TT", 3), ("TE", 4), ("EE", 5)]:
            ls = h[hdu_idx].data["values"].astype(int)
            wt = h[hdu_idx].data["weight"].astype(np.float64)
            Wm = np.zeros((wt.shape[1], 6501), dtype=np.float64)
            sel = ls <= 6500
            Wm[:, ls[sel]] = wt[sel, :].T
            W_act[m] = Wm
            s, l, v = pack_sparse_W(Wm)
            out[f"act_W_{m}_s"], out[f"act_W_{m}_l"], out[f"act_W_{m}_v"] = s, l, v
    return out, W_act


# ==============================================================================
# 4. SPT-3G D1-LITE
# ==============================================================================
def build_spt(data_dir):
    print("[4/6] Building SPT-3G D1-lite arrays...")
    sdir = os.path.join(data_dir, "spt")
    out = {}
    W_spt = {}
    spt_d = np.loadtxt(os.path.join(sdir, "SPT3G_D1_TnE_lite_bdp.txt")).astype(np.float64)
    spt_cov = np.loadtxt(os.path.join(sdir, "SPT3G_D1_TnE_lite_cov.txt")).astype(np.float64)
    out["spt_data"] = spt_d
    out["spt_cov_u"] = pack_sym(spt_cov, np.float64)
    ells_full = np.arange(6501, dtype=np.float64)
    for m in ["TT", "TE", "EE"]:
        raw = np.loadtxt(os.path.join(sdir, f"{m}_lxl_window_functions.txt"))
        ls = raw[:, 0].astype(int)
        wt = raw[:, 1:].astype(np.float64)
        Wm = np.zeros((wt.shape[1], 6501), dtype=np.float64)
        sel = ls <= 6500
        Wm[:, ls[sel]] = wt[sel, :].T
        W_spt[m] = Wm
        out[f"spt_ell_{m.lower()}"] = (Wm @ ells_full) / np.sum(Wm, axis=1)
        s, l, v = pack_sparse_W(Wm)
        out[f"spt_W_{m}_s"], out[f"spt_W_{m}_l"], out[f"spt_W_{m}_v"] = s, l, v
    return out, W_spt


# ==============================================================================
# 5. CAMSPEC PR4-NPIPE-LITE (UNBINNED -> BINNED & ACT/SPT PROJECTIONS)
# ==============================================================================
def build_camspec(data_dir, theory, act_dict, W_act, spt_dict, W_spt):
    print("[5/6] Building CamSpec PR4-NPIPE-lite arrays & exact unbinned projections...")
    fpath = os.path.join(data_dir, "camspec", "CamSpec_NPIPE_cmb_sacc.fits")
    out = {}
    lensed = theory["lensed"].astype(np.float64)
    dl0 = dict(TT=lensed[:, 0], EE=lensed[:, 1], TE=lensed[:, 2])

    with fits.open(fpath) as h:
        cs_tt = h["data:cl_00"].data
        cs_te = h["data:cl_0e"].data
        cs_ee = h["data:cl_ee"].data
        cs_d = np.concatenate([cs_tt["value"], cs_te["value"], cs_ee["value"]]).astype(np.float64)
        cs_cov = h["covariance"].data.astype(np.float64)
        cs_cov = 0.5 * (cs_cov + cs_cov.T)

    # Delta_ell=10 binning: TT [30..2500] (248 bins), TE [30..2000] (198 bins), EE [30..2000] (198 bins) -> 644 bins
    edges = {
        "TT": np.concatenate([np.arange(30, 2501, 10), [2501]]).astype(np.int32),
        "TE": np.concatenate([np.arange(30, 2001, 10), [2001]]).astype(np.int32),
        "EE": np.concatenate([np.arange(30, 2001, 10), [2001]]).astype(np.int32),
    }
    B_rows = []
    off = 0
    for m, arr_ell in [("TT", cs_tt["ell"]), ("TE", cs_te["ell"]), ("EE", cs_ee["ell"])]:
        ed = edges[m]
        out[f"cs_edges_{m}"] = ed
        nb = len(ed) - 1
        Bm = np.zeros((nb, len(cs_d)), dtype=np.float64)
        for ib in range(nb):
            a, z = int(ed[ib]), int(ed[ib + 1]) - 1
            sel = np.where((arr_ell >= a) & (arr_ell <= z))[0]
            Bm[ib, off + sel] = 1.0 / len(sel)
        B_rows.append(Bm)
        off += len(arr_ell)
    B = np.vstack(B_rows)
    out["cs_bin_data"] = (B @ cs_d).astype(np.float64)
    out["cs_bin_cov_u"] = pack_sym(B @ cs_cov @ B.T, np.float32)

    # Exact unbinned residual vector relative to fiducial LambdaCDM
    r_cs_full = np.concatenate([
        cs_tt["value"].astype(np.float64) - dl0["TT"][30:2501],
        cs_te["value"].astype(np.float64) - dl0["TE"][30:2001],
        cs_ee["value"].astype(np.float64) - dl0["EE"][30:2001],
    ])
    sl_cs = {"TT": slice(0, 2471), "TE": slice(2471, 4442), "EE": slice(4442, 6413)}

    # Exact projection onto ACT DR6's 84 matched windows in [600, 2000]
    lmax_P = {"TT": 2500, "TE": 1990, "EE": 1990}
    M_cs2act = np.zeros((84, len(cs_d)), dtype=np.float64)
    cur = 0
    for m, lmax_m in [("TT", 2500), ("TE", 2000), ("EE", 2000)]:
        ell_m = act_dict[f"act_ell_{m.lower()}"]
        Wm = W_act[m]
        w_in = np.sum(Wm[:, 30 : lmax_P[m] + 1], axis=1) / np.sum(Wm, axis=1)
        keep = (ell_m >= 600) & (ell_m <= 2000) & (w_in > 0.95)
        Wk = Wm[keep, :]
        Wk_sub = Wk[:, 30 : lmax_m + 1].copy()
        Wk_sub = Wk_sub / np.sum(Wk_sub, axis=1, keepdims=True) * np.sum(Wk, axis=1, keepdims=True)
        nb = Wk_sub.shape[0]
        M_cs2act[cur : cur + nb, sl_cs[m]] = Wk_sub
        cur += nb
    assert cur == 84
    out["cs_on_act_res"] = (M_cs2act @ r_cs_full).astype(np.float64)
    out["cs_on_act_cov_u"] = pack_sym(M_cs2act @ cs_cov @ M_cs2act.T, np.float64)

    # Exact projection onto SPT-3G D1's 20 TT windows in [1000, 2000]
    W_s = W_spt["TT"]
    ell_s = spt_dict["spt_ell_tt"]
    keep_s = (ell_s >= 1000) & (ell_s <= 2000) & (np.sum(W_s[:, 30:2501], axis=1) / np.sum(W_s, axis=1) > 0.95)
    Wk_s = W_s[keep_s, :]
    Wk_s30 = Wk_s[:, 30:2501].copy()
    Wk_s30 = Wk_s30 / np.sum(Wk_s30, axis=1, keepdims=True) * np.sum(Wk_s, axis=1, keepdims=True)
    out["cs_on_spt_tt_res"] = (Wk_s30 @ r_cs_full[:2471]).astype(np.float64)
    out["cs_on_spt_tt_cov_u"] = pack_sym(Wk_s30 @ cs_cov[:2471, :2471] @ Wk_s30.T, np.float64)

    # Smooth-deprojected CamSpec TT residual (GLS fit of [1, (ell/1500)^2, (ell/1500)^4] on [30..2500])
    ell_cs = np.arange(30, 2501, dtype=np.float64)
    X_sm = np.column_stack([np.ones_like(ell_cs), (ell_cs / 1500.0) ** 2, (ell_cs / 1500.0) ** 4])
    cf_tt = la.cho_factor(cs_cov[:2471, :2471])
    CiX = la.cho_solve(cf_tt, X_sm)
    beta_sm = la.solve(X_sm.T @ CiX, CiX.T @ r_cs_full[:2471])
    r_cs_clean = r_cs_full[:2471] - X_sm @ beta_sm
    out["cs_tt_beta_sm"] = beta_sm.astype(np.float64)

    W_a_tt = W_act["TT"]
    cs_clean_act = W_a_tt[:, 30:2501] @ r_cs_clean
    out["cs_tt_clean_on_act"] = cs_clean_act
    out["cs_tt_clean_10ell_1420_1510"] = np.array(
        [np.mean(r_cs_clean[1421 + 10 * k - 30 : 1421 + 10 * (k + 1) - 30]) for k in range(9)],
        dtype=np.float64,
    )
    return out


# ==============================================================================
# 6. HILLIPOP PR4 V4.2 BINNED (FULL 4872x4872 LIKELIHOOD, 22x22 FISHERS, PROJECTIONS)
# ==============================================================================
def _f_tsz(f):
    x = H_PL * (f * 1e9) / (K_B * T_CMB)
    return x / np.tanh(x / 2.0) - 4.0

def _f_planck(f, T):
    nu = f * 1e9
    return (nu ** 3) / (np.exp(H_PL * nu / (K_B * T)) - 1.0)

def _dBdT(f):
    nu = f * 1e9
    x = H_PL * nu / (K_B * T_CMB)
    return (nu ** 4) * np.exp(x) / ((np.exp(x) - 1.0) ** 2)

def _tsz_ratio(f):
    return _f_tsz(f) / _f_tsz(F0)

def _cib_ratio(f, beta, T=25.0):
    return (f / F0) ** beta * (_f_planck(f, T) / _f_planck(F0, T)) / (_dBdT(f) / _dBdT(F0))

def _dust_ratio(f, fref, beta, T=19.6):
    return (f / fref) ** beta * (_f_planck(f, T) / _f_planck(fref, T)) / (_dBdT(f) / _dBdT(fref))

def _radio_ratio(f, beta=-0.8):
    return (f / F0) ** beta / (_dBdT(f) / _dBdT(F0))

def _read_dl_template(path, lmax=2500, lnorm=3000):
    l, val = np.loadtxt(path, unpack=True)
    l = l.astype(int)
    t = np.zeros(max(lmax, lnorm, int(l.max())) + 1, dtype=np.float64)
    t[l] = val
    return (t / t[lnorm])[: lmax + 1]


def build_hillipop(data_dir, theory, act_dict, W_act):
    print("[6/6] Building HiLLiPoP PR4 V4.2 binned arrays (4872x4872 -> 22x22 Fishers, covs, projections)...")
    hdir = os.path.join(data_dir, "hillipop", "planck_2020", "hillipop")
    out = {}
    LMAX = 2500

    lensed = theory["lensed"].astype(np.float64)
    dl0 = dict(TT=lensed[:, 0], EE=lensed[:, 1], TE=lensed[:, 2])
    d_th = {
        k: dict(
            TT=theory[f"d_{k}"][:, 0].astype(np.float64),
            EE=theory[f"d_{k}"][:, 1].astype(np.float64),
            TE=theory[f"d_{k}"][:, 2].astype(np.float64),
        )
        for k in PNAMES
    }

    # Predefined HiLLiPoP binned grid: Delta_ell=1 on [30..250], Delta_ell=10 on [251..2500]
    lower_l = np.arange(30, 251, 1)
    upper_l = np.arange(251, 2500, 10)
    bin_lmins = np.concatenate((lower_l, upper_l))
    bin_lmaxs = np.concatenate((lower_l, upper_l + 9))

    lmins, lmaxs = {}, {}
    with fits.open(os.path.join(hdir, "data", "binning_v4.2.fits")) as hdus:
        for hdu in hdus[1:]:
            tag = hdu.header["SPEC"]
            lmins[tag] = hdu.data["LMIN"].astype(int)
            lmaxs[tag] = hdu.data["LMAX"].astype(int)

    # Build 4872-bin metadata & binning operators (order: TT x6, EE x6, TE x6)
    bin_meta = []
    off = 0
    for mode in ["TT", "EE", "TE"]:
        for xf in range(6):
            i0 = HLP_XSPEC2XFREQ.index(xf)
            lm, lx = int(lmins[mode][i0]), int(lmaxs[mode][i0])
            sel = (bin_lmins >= lm) & (bin_lmaxs <= lx)
            b_lm, b_lx = bin_lmins[sel], bin_lmaxs[sel]
            nb = len(b_lm)
            P = np.zeros((nb, LMAX + 1), dtype=np.float64)
            for b, (a, z) in enumerate(zip(b_lm, b_lx)):
                P[b, a : z + 1] = 1.0 / (z - a + 1)
            bin_meta.append((mode, xf, HLP_XFREQ_LABELS[xf], b_lm, b_lx, P, off, off + nb))
            off += nb
    assert off == 4872, f"Expected 4872 bins, got {off}"

    modes_arr = np.empty(4872, dtype="<U2")
    xflab_arr = np.empty(4872, dtype="<U7")
    lmin_arr = np.empty(4872, dtype=int)
    lmax_arr = np.empty(4872, dtype=int)
    for mode, xf, lab, blm, blx, _, s0, s1 in bin_meta:
        modes_arr[s0:s1] = mode
        xflab_arr[s0:s1] = lab
        lmin_arr[s0:s1] = blm
        lmax_arr[s0:s1] = blx

    # Read 4872x4872 inverse covariance matrix & invert to full covariance Kll
    invkll = fits.getdata(os.path.join(hdir, "data", "invfll_PR4_v4.2_TTTEEE_bin.fits")).astype(np.float64)
    invkll = invkll.reshape((4872, 4872)) / 1e24
    invkll = 0.5 * (invkll + invkll.T)
    Kll = la.inv(invkll)
    Kll = 0.5 * (Kll + Kll.T)

    # Read all 36 auto/cross spectra (HDU 1 = Dl in K^2, HDU 2 = err in K^2 -> convert to muK^2)
    auto_s = {m: {} for m in ["TT", "EE", "TE"]}
    for mn in HLP_MAPNAMES:
        d = fits.getdata(os.path.join(hdir, "data", f"dl_PR4_v4.2_{mn}x{mn}.fits"), 1) * 1e12
        auto_s["TT"][mn] = d[0, : LMAX + 1]
        auto_s["EE"][mn] = d[1, : LMAX + 1]
        auto_s["TE"][mn] = d[3, : LMAX + 1]

    dldata = {m: np.zeros((15, LMAX + 1), dtype=np.float64) for m in ["TT", "EE", "TE", "ET"]}
    dlweight = {m: np.zeros((15, LMAX + 1), dtype=np.float64) for m in ["TT", "EE", "TE", "ET"]}
    for xs, (i1, i2) in enumerate(HLP_XSPEC_PAIRS):
        m1, m2 = HLP_MAPNAMES[i1], HLP_MAPNAMES[i2]
        d12 = fits.getdata(os.path.join(hdir, "data", f"dl_PR4_v4.2_{m1}x{m2}.fits"), 1) * 1e12
        d21 = fits.getdata(os.path.join(hdir, "data", f"dl_PR4_v4.2_{m2}x{m1}.fits"), 1) * 1e12
        e12 = fits.getdata(os.path.join(hdir, "data", f"dl_PR4_v4.2_{m1}x{m2}.fits"), 2) * 1e12
        e21 = fits.getdata(os.path.join(hdir, "data", f"dl_PR4_v4.2_{m2}x{m1}.fits"), 2) * 1e12
        for m, arr, err in [("TT", d12[0], e12[0]), ("EE", d12[1], e12[1]), ("TE", d12[3], e12[3]), ("ET", d21[3], e21[3])]:
            dldata[m][xs] = arr[: LMAX + 1]
            ee = err[: LMAX + 1].copy()
            ee[ee == 0] = np.inf
            dlweight[m][xs] = 1.0 / (ee ** 2)

    # Read foreground templates
    fg_dir = os.path.join(hdir, "foregrounds")
    tcib = _read_dl_template(os.path.join(fg_dir, "CIB_Planck_PR4_model.txt"), LMAX)
    ttsz = _read_dl_template(os.path.join(fg_dir, "SZ_Planck_PR4_model.txt"), LMAX)
    tksz = _read_dl_template(os.path.join(fg_dir, "kSZ_Planck_PR4_model.txt"), LMAX)
    tsxc = _read_dl_template(os.path.join(fg_dir, "SZxCIB_Planck_PR4_model.txt"), LMAX)
    hdr_d = ["ell", "100x100", "100x143", "100x217", "143x143", "143x217", "217x217"]
    tmpl_dust = {}
    for m in ["TT", "EE", "TE", "ET"]:
        dat = np.loadtxt(os.path.join(fg_dir, f"DUST_Planck_PR4_model_v4.2_{m}.txt")).T
        ll = dat[0].astype(int)
        arr = np.zeros((15, LMAX + 1), dtype=np.float64)
        for xs, (f1, f2) in enumerate(HLP_XSPEC_FREQS):
            tmp = np.zeros(int(ll.max()) + 1, dtype=np.float64)
            tmp[ll] = dat[hdr_d.index(f"{f1}x{f2}")]
            arr[xs] = tmp[: LMAX + 1]
        tmpl_dust[m] = arr

    ell_arr = np.arange(LMAX + 1, dtype=np.float64)
    ll2pi = ell_arr * (ell_arr + 1.0) / (3000.0 * 3001.0)

    def compute_fg(pars, mode, dust_only=False):
        fg = np.zeros((15, LMAX + 1), dtype=np.float64)
        if mode == "TT": b1, b2, a1, a2 = pars["beta_dustT"], pars["beta_dustT"], pars["AdustT"], pars["AdustT"]
        elif mode == "EE": b1, b2, a1, a2 = pars["beta_dustP"], pars["beta_dustP"], pars["AdustP"], pars["AdustP"]
        elif mode == "TE": b1, b2, a1, a2 = pars["beta_dustT"], pars["beta_dustP"], pars["AdustT"], pars["AdustP"]
        elif mode == "ET": b1, b2, a1, a2 = pars["beta_dustP"], pars["beta_dustT"], pars["AdustP"], pars["AdustT"]
        for xs, (f1, f2) in enumerate(HLP_XSPEC_FREQS):
            fg[xs] += (
                a1 * a2 * tmpl_dust[mode][xs]
                * _dust_ratio(FDUST[f1], FDUST[353], b1)
                * _dust_ratio(FDUST[f2], FDUST[353], b2)
            )
        if mode == "TT" and not dust_only:
            for xs, (f1, f2) in enumerate(HLP_XSPEC_FREQS):
                r1, r2 = _radio_ratio(FRADIO[f1]), _radio_ratio(FRADIO[f2])
                c1, c2 = _cib_ratio(FCIB[f1], pars["beta_cib"]), _cib_ratio(FCIB[f2], pars["beta_cib"])
                s1, s2 = _tsz_ratio(FSZ[f1]), _tsz_ratio(FSZ[f2])
                fg[xs] += (
                    pars["Aradio"] * ll2pi * r1 * r2
                    + pars["Adusty"] * ll2pi * c1 * c2
                    + pars["Acib"] * tcib * c1 * c2
                    + pars["Atsz"] * ttsz * s1 * s2
                    + pars["Aksz"] * tksz
                    - pars["xi"] * np.sqrt(pars["Acib"] * pars["Atsz"]) * tsxc * (s2 * c1 + s1 * c2)
                )
        return fg

    def compute_residuals_vec(dl_cmb, pars, return_15_tt=False):
        cals = {
            "100A": pars["cal100A"], "100B": pars["cal100B"],
            "143A": 1.0, "143B": pars["cal143B"],
            "217A": pars["cal217A"], "217B": pars["cal217B"],
        }
        pes = {"100A": 1.0, "100B": 1.0, "143A": 1.0, "143B": 1.0, "217A": 0.975, "217B": 0.975}
        ap2 = pars["A_planck"] ** 2

        def mode_res_15(m):
            fg = compute_fg(pars, m)
            R = np.zeros((15, LMAX + 1), dtype=np.float64)
            cm = dl_cmb["TE" if m == "ET" else m][: LMAX + 1]
            for xs, (i1, i2) in enumerate(HLP_XSPEC_PAIRS):
                m1, m2 = HLP_MAPNAMES[i1], HLP_MAPNAMES[i2]
                if m == "TT": c = cals[m1] * cals[m2] / ap2
                elif m == "EE": c = cals[m1] * pes[m1] * cals[m2] * pes[m2] / ap2
                elif m == "TE": c = cals[m1] * cals[m2] * pes[m2] / ap2
                elif m == "ET": c = cals[m1] * pes[m1] * cals[m2] / ap2
                R[xs] = dldata[m][xs] - c * (cm + fg[xs])
            return R

        def avg_xf(R, w, normed=True):
            xcl = np.zeros((6, LMAX + 1), dtype=np.float64)
            xw = np.zeros((6, LMAX + 1), dtype=np.float64)
            for xs in range(15):
                xcl[HLP_XSPEC2XFREQ[xs]] += w[xs] * R[xs]
                xw[HLP_XSPEC2XFREQ[xs]] += w[xs]
            xw[xw == 0] = np.inf
            return (xcl / xw) if normed else (xcl, xw)

        R15_tt = mode_res_15("TT")
        R_xf = {
            "TT": avg_xf(R15_tt, dlweight["TT"]),
            "EE": avg_xf(mode_res_15("EE"), dlweight["EE"]),
        }
        rte, wte = avg_xf(mode_res_15("TE"), dlweight["TE"], normed=False)
        ret, wet = avg_xf(mode_res_15("ET"), dlweight["ET"], normed=False)
        R_xf["TE"] = (rte + ret) / (wte + wet)

        vec = np.zeros(4872, dtype=np.float64)
        for mode, xf, _, _, _, P, s0, s1 in bin_meta:
            vec[s0:s1] = P @ R_xf[mode][xf]
        return (vec, R15_tt) if return_15_tt else vec

    # Base residual vector r0 at fiducial LambdaCDM & Tristram+2024 Table A.1 foregrounds/calibrations
    r0, R15_tt0 = compute_residuals_vec(dl0, HLP_BASE_P, return_15_tt=True)

    # Full 4872 x 22 Jacobian J = -d(r)/d(theta) = d(model)/d(theta)
    J = np.zeros((4872, 22), dtype=np.float64)
    for ip, pn in enumerate(PNAMES):
        dl_p = {m: dl0[m] + d_th[pn][m] for m in ["TT", "EE", "TE"]}
        J[:, ip] = -(compute_residuals_vec(dl_p, HLP_BASE_P) - r0)
    for jn, nk in enumerate(HLP_NKEYS):
        ep = HLP_EPS[nk]
        pp, pm = dict(HLP_BASE_P), dict(HLP_BASE_P)
        if nk == "c100":
            pp["cal100A"] += ep; pp["cal100B"] += ep
            pm["cal100A"] -= ep; pm["cal100B"] -= ep
        elif nk == "c217":
            pp["cal217A"] += ep; pp["cal217B"] += ep
            pm["cal217A"] -= ep; pm["cal217B"] -= ep
        else:
            pp[nk] += ep; pm[nk] -= ep
        J[:, 7 + jn] = -(compute_residuals_vec(dl0, pp) - compute_residuals_vec(dl0, pm)) / (2.0 * ep)

    # 14 exact data-subset 22x22 Fisher matrices & score vectors (including TEEE for the TE+EE swap test)
    is_dip = (lmin_arr >= 1441) & (lmax_arr <= 1500)
    is_217tt = (modes_arr == "TT") & np.isin(xflab_arr, ["100x217", "143x217", "217x217"])
    is_100tt = (modes_arr == "TT") & np.isin(xflab_arr, ["100x100", "100x143", "100x217"])
    subsets = {
        "TTTEEE": np.ones(4872, dtype=bool),
        "TTTEEE_noDip217": ~(is_217tt & is_dip),
        "TTTEEE_no217": ~is_217tt,
        "TT": modes_arr == "TT",
        "TT_no100": (modes_arr == "TT") & (~is_100tt),
        "TT_no217": (modes_arr == "TT") & (~is_217tt),
        "TT_noDip217": (modes_arr == "TT") & (~(is_217tt & is_dip)),
        "TT_143x143": (modes_arr == "TT") & (xflab_arr == "143x143"),
        "TT_143x217": (modes_arr == "TT") & (xflab_arr == "143x217"),
        "TT_217x217": (modes_arr == "TT") & (xflab_arr == "217x217"),
        "TT_217_noDip": (modes_arr == "TT") & (xflab_arr == "217x217") & (~is_dip),
        "TE": modes_arr == "TE",
        "EE": modes_arr == "EE",
        "TEEE": (modes_arr == "TE") | (modes_arr == "EE"),
    }
    for sname, msk in subsets.items():
        ii = np.where(msk)[0]
        if len(ii) == 4872:
            Ci = invkll
        else:
            Ci = la.inv(Kll[np.ix_(ii, ii)])
            Ci = 0.5 * (Ci + Ci.T)
        out[f"hlp_F_{sname}"] = (J[ii].T @ Ci @ J[ii]).astype(np.float64)
        out[f"hlp_g_{sname}"] = (J[ii].T @ Ci @ r0[ii]).astype(np.float64)

    # Fixed-cosmology 15-nuisance MAP residual vector (for MAP FG/cal sensitivity checks)
    F_nuis = out["hlp_F_TTTEEE"][7:, 7:].copy()
    g_nuis = out["hlp_g_TTTEEE"][7:].copy()
    for jn, nk in enumerate(HLP_NKEYS):
        pm, ps = HLP_NPRIORS[nk]
        # Note: cal100A=1.003, cal100B=1.004 has mean 1.0035 matching the c100 prior mean
        ref_v = 1.0035 if nk == "c100" else HLP_T24_VAL[nk]
        F_nuis[jn, jn] += 1.0 / (ps ** 2)
        g_nuis[jn] += (pm - ref_v) / (ps ** 2)
    dn_map = la.solve(0.5 * (F_nuis + F_nuis.T), g_nuis)
    p_map = dict(HLP_BASE_P)
    for jn, nk in enumerate(HLP_NKEYS):
        if nk == "c100":
            p_map["cal100A"] += dn_map[jn]; p_map["cal100B"] += dn_map[jn]
        elif nk == "c217":
            p_map["cal217A"] += dn_map[jn]; p_map["cal217B"] += dn_map[jn]
        else:
            p_map[nk] += dn_map[jn]
    r_map = compute_residuals_vec(dl0, p_map)

    # 725-bin inter-frequency TT block: 143x143, 143x217, 217x217 [251..2000] + 100x143, 100x217 [501..1500]
    idx_if = np.concatenate([
        np.where((modes_arr == "TT") & (xflab_arr == lab) & (lmin_arr >= l1) & (lmax_arr <= l2))[0]
        for lab, l1, l2 in [("143x143", 251, 2000), ("143x217", 251, 2000), ("217x217", 251, 2000),
                            ("100x143", 501, 1500), ("100x217", 501, 1500)]
    ])
    out["hlp_if_res_t24"] = r0[idx_if].astype(np.float64)
    out["hlp_if_res_map"] = r_map[idx_if].astype(np.float64)
    out["hlp_if_cov_u"] = pack_sym(Kll[np.ix_(idx_if, idx_if)], np.float32)

    # 17-spectrum x 6-bin [1441, 1500] TT/TE/EE isolation block (EE 100x100 ends at lmax=1200)
    keys_1460 = [
        "TT:100x100", "TT:100x143", "TT:100x217", "TT:143x143", "TT:143x217", "TT:217x217",
        "TE:100x100", "TE:100x143", "TE:100x217", "TE:143x143", "TE:143x217", "TE:217x217",
        "EE:100x143", "EE:100x217", "EE:143x143", "EE:143x217", "EE:217x217",
    ]
    idx_1460 = np.concatenate([
        np.where((modes_arr == k.split(":")[0]) & (xflab_arr == k.split(":")[1]) & (lmin_arr >= 1441) & (lmax_arr <= 1500))[0]
        for k in keys_1460
    ])
    out["hlp_1460_keys"] = np.array(keys_1460, dtype="<U10")
    out["hlp_1460_res_t24"] = r0[idx_1460].astype(np.float64)
    out["hlp_1460_res_map"] = r_map[idx_1460].astype(np.float64)
    out["hlp_1460_cov_u"] = pack_sym(Kll[np.ix_(idx_1460, idx_1460)], np.float64)

    # Mean calibrated dust and total foreground power in [1441, 1500] for the 6 TT cross-frequencies
    dust_15 = compute_fg(HLP_BASE_P, "TT", dust_only=True)
    fg_15 = compute_fg(HLP_BASE_P, "TT", dust_only=False)
    cals0 = {
        "100A": HLP_BASE_P["cal100A"], "100B": HLP_BASE_P["cal100B"],
        "143A": 1.0, "143B": HLP_BASE_P["cal143B"],
        "217A": HLP_BASE_P["cal217A"], "217B": HLP_BASE_P["cal217B"],
    }
    ap2 = HLP_BASE_P["A_planck"] ** 2
    cal15 = np.array([cals0[HLP_MAPNAMES[i1]] * cals0[HLP_MAPNAMES[i2]] / ap2 for i1, i2 in HLP_XSPEC_PAIRS])
    dust_6 = np.zeros(6, dtype=np.float64)
    fg_6 = np.zeros(6, dtype=np.float64)
    for xf in range(6):
        xs_list = [xs for xs in range(15) if HLP_XSPEC2XFREQ[xs] == xf]
        w_sum = np.sum([dlweight["TT"][xs, 1441:1501] for xs in xs_list], axis=0)
        d_avg = np.sum([dlweight["TT"][xs, 1441:1501] * cal15[xs] * dust_15[xs, 1441:1501] for xs in xs_list], axis=0) / w_sum
        f_avg = np.sum([dlweight["TT"][xs, 1441:1501] * cal15[xs] * fg_15[xs, 1441:1501] for xs in xs_list], axis=0) / w_sum
        dust_6[xf] = float(np.mean(d_avg))
        fg_6[xf] = float(np.mean(f_avg))
    out["hlp_dust_1460"] = dust_6
    out["hlp_fg_1460"] = fg_6

    # Equal-calibration detset residuals in [1000..1900] (6 pairs: 143Ax143B, 143Ax217A, 143Ax217B, 143Bx217A, 143Bx217B, 217Ax217B)
    ds_pairs = [("143A", "143B"), ("143A", "217A"), ("143A", "217B"), ("143B", "217A"), ("143B", "217B"), ("217A", "217B")]
    ds_arr = np.zeros((6, 901), dtype=np.float64)
    for k, (m1, m2) in enumerate(ds_pairs):
        xs = HLP_XSPEC_PAIRS.index((HLP_MAPNAMES.index(m1), HLP_MAPNAMES.index(m2)))
        ds_arr[k] = R15_tt0[xs, 1000:1901]
    out["hlp_detset_res_1000_1900"] = ds_arr

    # Joint 4872 -> unique (mode, lmin, lmax) GLS coaddition for native TT tomography & ACT 84-bin projection
    bin_keys = []
    bmap = {}
    for i in range(4872):
        k = (str(modes_arr[i]), int(lmin_arr[i]), int(lmax_arr[i]))
        if k not in bmap:
            bmap[k] = len(bin_keys)
            bin_keys.append(k)
    A_full = np.zeros((4872, len(bin_keys)), dtype=np.float64)
    for i in range(4872):
        A_full[i, bmap[(str(modes_arr[i]), int(lmin_arr[i]), int(lmax_arr[i]))]] = 1.0
    C_joint = la.inv(A_full.T @ invkll @ A_full)
    C_joint = 0.5 * (C_joint + C_joint.T)
    r_joint = C_joint @ (A_full.T @ invkll @ r0)

    tt_bins_sorted = sorted([(a, z) for (m, a, z) in bin_keys if m == "TT"])
    tt_order = [bmap[("TT", a, z)] for a, z in tt_bins_sorted]
    out["hlp_coadd_tt_lmin"] = np.array([a for a, _ in tt_bins_sorted], dtype=np.int32)
    out["hlp_coadd_tt_lmax"] = np.array([z for _, z in tt_bins_sorted], dtype=np.int32)
    out["hlp_coadd_tt_res"] = r_joint[tt_order].astype(np.float64)
    out["hlp_coadd_tt_cov_u"] = pack_sym(C_joint[np.ix_(tt_order, tt_order)], np.float32)

    # Project joint coadded HiLLiPoP TT/TE/EE onto ACT DR6's 84 windows [600, 2000]
    lmax_P = {"TT": 2500, "TE": 1990, "EE": 1990}
    M_j2a = np.zeros((84, len(bin_keys)), dtype=np.float64)
    cur = 0
    for m in ["TT", "TE", "EE"]:
        ell_m = act_dict[f"act_ell_{m.lower()}"]
        Wm = W_act[m]
        w_in = np.sum(Wm[:, 30 : lmax_P[m] + 1], axis=1) / np.sum(Wm, axis=1)
        keep = (ell_m >= 600) & (ell_m <= 2000) & (w_in > 0.95)
        Wk = Wm[keep, :]
        Wk30 = Wk[:, 30:2501].copy()
        Wk30 = Wk30 / np.sum(Wk30, axis=1, keepdims=True) * np.sum(Wk, axis=1, keepdims=True)
        L2B = np.zeros((2471, len(bin_keys)), dtype=np.float64)
        for bj, (bm, a, z) in enumerate(bin_keys):
            if bm == m:
                L2B[a - 30 : z - 30 + 1, bj] = 1.0
        nb = Wk30.shape[0]
        M_j2a[cur : cur + nb, :] = Wk30 @ L2B
        cur += nb
    assert cur == 84
    out["hlp_on_act_res"] = (M_j2a @ r_joint).astype(np.float64)
    out["hlp_on_act_cov_u"] = pack_sym(M_j2a @ C_joint @ M_j2a.T, np.float64)

    # Empirical PR4 noise curves for analytic & MC data-driven covariance bias test (Section 5)
    n_sm15 = {}
    for f, xs in [("143", 9), ("217", 14)]:
        n_raw = 0.5 * ((auto_s["TT"][f"{f}A"] - dldata["TT"][xs]) + (auto_s["TT"][f"{f}B"] - dldata["TT"][xs]))
        n_sm15[f] = np.maximum(gaussian_filter1d(n_raw, 15.0), 1.0)
    out["hlp_N143_TT"] = n_sm15["143"].astype(np.float32)
    out["hlp_N_eff_TT"] = np.maximum(1.0 / (1.0 / n_sm15["143"] + 1.0 / n_sm15["217"]), 0.5).astype(np.float32)

    # Real-data theory-CV diagonal variance rescaling preserving the full 4872x4872 correlation matrix
    fgs = {m: compute_fg(HLP_BASE_P, m) for m in ["TT", "EE", "TE", "ET"]}
    def SG5(y):
        return gaussian_filter1d(y, 5.0)
    s_scale = np.ones(4872, dtype=np.float64)
    for mode, xf, _, b_lm, b_lx, _, s0, s1 in bin_meta:
        xs_list = [xs for xs in range(15) if HLP_XSPEC2XFREQ[xs] == xf]
        v_dat_l = np.zeros(LMAX + 1, dtype=np.float64)
        v_th_l = np.zeros(LMAX + 1, dtype=np.float64)
        for xs in xs_list:
            i1, i2 = HLP_XSPEC_PAIRS[xs]
            m1, m2 = HLP_MAPNAMES[i1], HLP_MAPNAMES[i2]
            if mode in ("TT", "EE"):
                c11, c22, c12 = SG5(auto_s[mode][m1]), SG5(auto_s[mode][m2]), SG5(dldata[mode][xs])
                cth = dl0[mode][: LMAX + 1] + fgs[mode][xs]
                n1, n2 = np.maximum(c11 - c12, 0.0), np.maximum(c22 - c12, 0.0)
                v_dat_l += c11 * c22 + c12 ** 2
                v_th_l += (cth + n1) * (cth + n2) + cth ** 2
            else:
                c11, c22, c12 = SG5(auto_s["TT"][m1]), SG5(auto_s["EE"][m2]), SG5(dldata["TE"][xs])
                cth_tt = dl0["TT"][: LMAX + 1] + fgs["TT"][xs]
                cth_ee = dl0["EE"][: LMAX + 1] + fgs["EE"][xs]
                cth_te = dl0["TE"][: LMAX + 1] + fgs["TE"][xs]
                n1 = np.maximum(c11 - SG5(dldata["TT"][xs]), 0.0)
                n2 = np.maximum(c22 - SG5(dldata["EE"][xs]), 0.0)
                v_dat_l += c11 * c22 + c12 ** 2
                v_th_l += (cth_tt + n1) * (cth_ee + n2) + cth_te ** 2
        for b, (a, z) in enumerate(zip(b_lm, b_lx)):
            s_scale[s0 + b] = np.sqrt(max(float(np.mean(v_th_l[a : z + 1])) / float(np.mean(v_dat_l[a : z + 1])), 1e-6))
    invkll_th = invkll / np.outer(s_scale, s_scale)
    invkll_th = 0.5 * (invkll_th + invkll_th.T)
    out["hlp_F_TTTEEE_thCV"] = (J.T @ invkll_th @ J).astype(np.float64)
    out["hlp_g_TTTEEE_thCV"] = (J.T @ invkll_th @ r0).astype(np.float64)
    out["hlp_s_scale_stats"] = np.array(
        [s_scale.min(), np.median(s_scale), s_scale.max(), s_scale.std()], dtype=np.float64
    )
    return out


# ==============================================================================
# MAIN DRIVER: BUILD, CHECK, AND/OR UPDATE VERIFY.PY
# ==============================================================================
def build_all(data_dir, theory_from=None):
    t0 = time.time()
    bundle = {}
    theory = build_theory(theory_from=theory_from)
    bundle.update(theory)
    plik_dict = build_plik(data_dir)
    bundle.update(plik_dict)
    act_dict, W_act = build_act(data_dir)
    bundle.update(act_dict)
    spt_dict, W_spt = build_spt(data_dir)
    bundle.update(spt_dict)
    cs_dict = build_camspec(data_dir, theory, act_dict, W_act, spt_dict, W_spt)
    bundle.update(cs_dict)
    hlp_dict = build_hillipop(data_dir, theory, act_dict, W_act)
    bundle.update(hlp_dict)
    print(f"Built {len(bundle)} arrays from public release files in {time.time() - t0:.1f}s.")
    return bundle


def check_against_verify(bundle, verify_path, tol_rel=1e-5):
    print(f"\nChecking {len(bundle)} freshly built arrays against {verify_path}...")
    ref = load_embedded_from_verify(verify_path)
    ref_keys = set(ref.files)
    new_keys = set(bundle.keys())
    missing = ref_keys - new_keys
    extra = new_keys - ref_keys
    if missing:
        raise AssertionError(f"Missing keys compared to verify.py: {sorted(missing)}")
    if extra:
        print(f"  Note: {len(extra)} new keys not yet in reference: {sorted(extra)}")
    max_rel_overall = 0.0
    worst_key = ""
    for k in sorted(ref_keys):
        a = bundle[k]
        b = ref[k]
        assert a.shape == b.shape, f"Shape mismatch on {k}: {a.shape} vs {b.shape}"
        if a.dtype.kind in ("U", "S"):
            assert np.array_equal(a, b), f"String array mismatch on {k}"
            continue
        diff = np.abs(a.astype(np.float64) - b.astype(np.float64))
        scale = max(float(np.max(np.abs(b.astype(np.float64)))), 1e-12)
        rel = float(np.max(diff)) / scale
        if rel > max_rel_overall:
            max_rel_overall = rel
            worst_key = k
        if rel > tol_rel:
            print(f"  [WARN] {k:30s}: max_abs={np.max(diff):.3e}, max_rel={rel:.3e}")
    print(f"  All {len(ref_keys)} arrays checked! Worst max_rel = {max_rel_overall:.3e} ({worst_key}).")
    assert max_rel_overall <= tol_rel, f"Array {worst_key} exceeded tolerance {tol_rel}: {max_rel_overall}"
    print("  [PASS] Rebuilt arrays match verify.py embedded bundle.")


def update_verify_b64(bundle, verify_path):
    buf = io.BytesIO()
    np.savez_compressed(buf, **bundle)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    lines = [b64[i : i + 100] for i in range(0, len(b64), 100)]
    b64_block = 'EMBEDDED_NPZ_B64 = """' + "\n".join(lines) + '"""\n'
    with open(verify_path, "r") as f:
        src = f.read()
    prefix = src.split('EMBEDDED_NPZ_B64 = """')[0]
    suffix = src.split('EMBEDDED_NPZ_B64 = """')[1].split('"""', 1)[1]
    # Trim leading newline from suffix if present
    if suffix.startswith("\n"):
        suffix = suffix[1:]
    new_src = prefix + b64_block + suffix
    with open(verify_path, "w") as f:
        f.write(new_src)
    print(f"Updated EMBEDDED_NPZ_B64 in {verify_path} ({len(buf.getvalue())/1e6:.2f} MB compressed, {len(bundle)} arrays).")


def main():
    ap = argparse.ArgumentParser(description="Build verify.py arrays from named public CMB release files.")
    ap.add_argument("--data-dir", required=True, help="Directory holding (or to download) public release data.")
    ap.add_argument("--download", action="store_true", help="Download any missing public release files.")
    ap.add_argument("--theory-from", default=None, help="Optional verify.py path to load CAMB theory arrays instead of running CAMB.")
    ap.add_argument("--out-npz", default=None, help="Optional path to save compressed .npz bundle.")
    ap.add_argument("--check-verify", default=None, help="Check rebuilt arrays against EMBEDDED_NPZ_B64 in this verify.py.")
    ap.add_argument("--update-verify", default=None, help="Update EMBEDDED_NPZ_B64 inside this verify.py.")
    ap.add_argument("--tol", type=float, default=1e-5, help="Relative tolerance for --check-verify (default 1e-5).")
    args = ap.parse_args()

    if args.download:
        download_all(args.data_dir)
    bundle = build_all(args.data_dir, theory_from=args.theory_from)
    if args.out_npz:
        np.savez_compressed(args.out_npz, **bundle)
        print(f"Saved bundle to {args.out_npz} ({os.path.getsize(args.out_npz)/1e6:.2f} MB).")
    if args.check_verify:
        check_against_verify(bundle, args.check_verify, tol_rel=args.tol)
    if args.update_verify:
        update_verify_b64(bundle, args.update_verify)


if __name__ == "__main__":
    main()
