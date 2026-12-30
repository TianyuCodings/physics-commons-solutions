#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000497 (PC-497):
"Experimental verification of the solid atomic metallic phase of hydrogen"

Uses ONLY Python 3 standard library, numpy, and scipy (no network calls).
Loads primary-source tables from data_tables.json and verbatim raw spectra
from hilberer2026_spectra.npz (both in the script directory and SHA-256
verified) to reproduce every theorem, statistical test, sensitivity grid,
transfer-matrix evaluation, and pressure-scale table reported in SOLUTION.md
and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import json
import math
import hashlib
import numpy as np
from scipy import optimize, integrate, stats, signal

EXPECTED_DATA_SHA256 = "257a660f4c5c0b84aeb5337f977278848fe22d554cdb7a08217830ecf0210555"
EXPECTED_NPZ_SHA256 = "aaad6bec02f84f39053545265380d7a37025f35bc51b8ca4faa5d6b3dc9c0a88"


def load_verified_data():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(script_dir, "data_tables.json")
    npz_path = os.path.join(script_dir, "hilberer2026_spectra.npz")

    if not os.path.isfile(json_path):
        raise FileNotFoundError(f"Missing required data file: {json_path}")
    if not os.path.isfile(npz_path):
        raise FileNotFoundError(f"Missing required raw spectra archive: {npz_path}")

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    canon = json.dumps(data, sort_keys=True, separators=(",", ":"))
    json_sha = hashlib.sha256(canon.encode("utf-8")).hexdigest()
    assert json_sha == EXPECTED_DATA_SHA256, f"JSON SHA-256 mismatch: {json_sha} != {EXPECTED_DATA_SHA256}"

    with open(npz_path, "rb") as f:
        npz_sha = hashlib.sha256(f.read()).hexdigest()
    assert npz_sha == EXPECTED_NPZ_SHA256, f"NPZ SHA-256 mismatch: {npz_sha} != {EXPECTED_NPZ_SHA256}"

    spectra_npz = np.load(npz_path)
    spectra = {k: spectra_npz[k] for k in spectra_npz.files}
    spectra_npz.close()
    return data, spectra, json_sha, npz_sha, json_path, npz_path


# ==============================================================================
# DIAMOND VINET EOS (Hilberer et al. Nat. Commun. 17, 2644 (2026), Methods)
# ==============================================================================
V0_DIA = 3.4178      # cm^3/mol (IPPS-Ruby2020 / Dewaele 2008 diamond EOS)
K0_DIA = 443.3       # GPa
K0P_DIA = 3.7        # dimensionless
M_CARBON = 12.011    # g/mol
RHO0_DIA = M_CARBON / V0_DIA  # 3.51424893... g/cm^3

# Physical constants (CODATA 2018 exact SI)
HBAR_EVS = 6.582119569e-16   # eV * s
E_CHARGE = 1.602176634e-19   # C
EPS0_SI = 8.8541878128e-12   # F/m
M_ELEC = 9.1093837015e-31    # kg
HC_EVUM = 1.239841984        # eV * um
HC_EVNM = 1239.841984        # eV * nm


def vinet_P_hydro(rho):
    X = (RHO0_DIA / rho) ** (1.0 / 3.0)
    return 3.0 * K0_DIA * (1.0 - X) / (X ** 2) * np.exp(1.5 * (K0P_DIA - 1.0) * (1.0 - X))


def rho_from_Ps(Ps, delta=0.6):
    Pm = Ps * (1.0 + 2.0 * delta) / 3.0
    if Pm <= 0.0:
        return RHO0_DIA
    return optimize.brentq(lambda r: vinet_P_hydro(r) - Pm, RHO0_DIA, 12.0)


def Ps_from_rho(rho, delta=0.6):
    return vinet_P_hydro(rho) * 3.0 / (1.0 + 2.0 * delta)


# Precompute smooth lookup table for Ps -> rho (delta=0.6) accurate to <1e-7 g/cm^3
_P_TAB = np.linspace(0.0, 1400.0, 2801)
_RHO_TAB = np.array([rho_from_Ps(p, 0.6) for p in _P_TAB])


def rho_fast(P):
    return np.interp(P, _P_TAB, _RHO_TAB)


# 48-point Gauss-Legendre nodes on [0, 1]
_GL_T, _GL_W = np.polynomial.legendre.leggauss(48)
_GL_T = 0.5 * (_GL_T + 1.0)
_GL_W = 0.5 * _GL_W


def alpha_pauli_vec(E, Eg_arr, C_cm=5000.0, alpha_max=3500.0):
    """Exact Pauli-blocked indirect absorption coefficient for both Eg >= 0 and Eg < 0."""
    Eg_arr = np.asarray(Eg_arr, dtype=float)
    out = np.zeros_like(Eg_arr)
    m_semi = (Eg_arr >= 0.0) & (E > Eg_arr)
    out[m_semi] = C_cm * (E - Eg_arr[m_semi]) ** 2
    m_met = Eg_arr < 0.0
    if np.any(m_met):
        D = -Eg_arr[m_met]
        S = E + D
        x = np.clip(E / S, 0.0, 1.0)
        out[m_met] = C_cm * (2.0 / np.pi) * (S ** 2) * (np.arcsin(x) + x * np.sqrt(np.maximum(1.0 - x ** 2, 0.0)))
    return np.minimum(out, alpha_max)


def exact_A_w(E, Ps, a_um, Eg_fn, C_cm=5000.0, alpha_max=3500.0, pauli=True, Eg_tab=None):
    """Exact two-anvil Timoshenko-Goodier absorbance integral via exact w -> s^3 mapping."""
    if Eg_tab is not None:
        Eg0 = float(np.interp(Ps, _P_TAB, Eg_tab))
        Eg_amb = float(Eg_tab[0])
    else:
        Eg0 = float(Eg_fn(rho_fast(Ps)))
        Eg_amb = float(Eg_fn(RHO0_DIA))
    if (not pauli) and (E <= Eg0):
        return 0.0
    if pauli and (Eg0 >= 0.0) and (E <= Eg0):
        return 0.0
    if E >= Eg_amb:
        w_max = 0.999
    elif Eg_tab is not None:
        P_edge = float(np.interp(E, Eg_tab[::-1], _P_TAB[::-1]))
        w_max = max(min(1.0 - P_edge / Ps, 0.999999), 1e-12)
    else:
        w_max = optimize.brentq(lambda w: float(Eg_fn(rho_fast(Ps * (1.0 - w)))) - E, 0.0, 1.0 - 1e-9)
    s = _GL_T
    w = w_max * (s ** 3)
    P_w = Ps * (1.0 - w)
    if Eg_tab is not None:
        Eg_w = np.interp(P_w, _P_TAB, Eg_tab)
    else:
        Eg_w = Eg_fn(rho_fast(P_w))
    if pauli:
        alpha = alpha_pauli_vec(E, Eg_w, C_cm, alpha_max)
    else:
        alpha = np.minimum(C_cm * np.maximum(E - Eg_w, 0.0) ** 2, alpha_max)
    val = np.sum(_GL_W * alpha * (1.0 - (w_max ** (2.0 / 3.0)) * (s ** 2)) ** (-1.5))
    return float((2.0 / np.log(10.0)) * (a_um * 1e-4) * (w_max ** (1.0 / 3.0)) * val)


def invert_E_for_OD(A_target, Ps, a_um, Eg_fn, C_cm=5000.0, alpha_max=3500.0, Eg_tab=None):
    Eg0 = float(np.interp(Ps, _P_TAB, Eg_tab)) if Eg_tab is not None else float(Eg_fn(rho_fast(Ps)))
    lo = max(Eg0 + 1e-5, 1e-4)
    return optimize.brentq(
        lambda E: exact_A_w(E, Ps, a_um, Eg_fn, C_cm, alpha_max, pauli=True, Eg_tab=Eg_tab) - A_target,
        lo,
        lo + 5.0,
        xtol=1e-6,
    )


def tauc_predict(Ps, a_um, Eg_fn, C_cm, alpha_max=3500.0, power=0.5, Eg_tab=None):
    e_lo = invert_E_for_OD(0.25, Ps, a_um, Eg_fn, C_cm, alpha_max, Eg_tab=Eg_tab)
    e_hi = invert_E_for_OD(2.0, Ps, a_um, Eg_fn, C_cm, alpha_max, Eg_tab=Eg_tab)
    Es = np.linspace(e_lo, e_hi, 8)
    y = np.array([exact_A_w(e, Ps, a_um, Eg_fn, C_cm, alpha_max, pauli=True, Eg_tab=Eg_tab) ** power for e in Es])
    c = np.polyfit(Es, y, 1)
    return float(-c[1] / c[0])


def lin_r2(x, y):
    xm = x - np.mean(x)
    ym = y - np.mean(y)
    denom = float(np.dot(xm, xm) * np.dot(ym, ym))
    if denom <= 0.0:
        return float("nan")
    cov = float(np.dot(xm, ym))
    return (cov * cov) / denom


def extract_rising_edge(E, A, alo, ahi, is_uv=False, smooth_win=0, bg_sub="none"):
    """
    Reproducible rising-edge selection from raw absorbance spectrum A(E) sorted in ascending E:
      1. Optional Savitzky-Golay smoothing (order 2, odd window length smooth_win; UV capped at 11 pts
         because Fig1b has 512 wavelength samples vs 5324 in Fig1d).
      2. Locate transparent-region minimum i_min strictly below the absorption edge peak
         (E >= 3.2 eV for UV Fig1b to exclude long-wavelength lamp roll-off; E >= 1.25 eV for VIS/NIR
         Fig1c/Fig1d to exclude Si-detector roll-off near 1000-1100 nm).
      3. Optional transparent-floor baseline subtraction: bg = max(0, median(A[i_min-15 : i_min+15]))
         for VIS/NIR or +-10 samples for UV.
      4. Restrict to the contiguous rising edge between i_min and the first threshold crossing of ahi
         (capped at peak i_pk after i_min), selecting points with A_fit in [alo, ahi].
    """
    A_orig = np.asarray(A, dtype=np.float64)
    if smooth_win > 1:
        sw = min(smooth_win, 11) if is_uv else smooth_win
        if sw % 2 == 0:
            sw += 1
        A_s = signal.savgol_filter(A_orig, sw, 2)
    else:
        A_s = A_orig.copy()

    if is_uv:
        m_tr = E >= 3.2
        i_min = int(np.where(m_tr)[0][np.argmin(A_s[m_tr])])
        half_w = 10
    else:
        i_pk_rough = int(np.argmax(A_s))
        m_tr = (np.arange(len(E)) < i_pk_rough) & (E >= 1.25)
        i_min = int(np.where(m_tr)[0][np.argmin(A_s[m_tr])]) if np.any(m_tr) else 0
        half_w = 15

    if bg_sub == "none":
        bg = 0.0
    elif bg_sub == "floor_med":
        bg = max(0.0, float(np.median(A_orig[max(0, i_min - half_w):min(len(A_orig), i_min + half_w)])))
    else:
        raise ValueError(f"Unknown bg_sub={bg_sub}")

    A_use = A_orig - bg
    A_s_use = A_s - bg
    i_pk = i_min + int(np.argmax(A_s_use[i_min:]))

    hi_cands = np.where((np.arange(len(E)) >= i_min) & (np.arange(len(E)) <= i_pk) & (A_s_use >= ahi))[0]
    i_hi = int(hi_cands[0]) if len(hi_cands) > 0 else i_pk
    lo_cands = np.where((np.arange(len(E)) >= i_min) & (np.arange(len(E)) <= i_hi) & (A_s_use < alo))[0]
    i_lo = int(lo_cands[-1]) + 1 if len(lo_cands) > 0 else i_min

    y_fit = A_s_use if smooth_win > 1 else A_use
    m = np.zeros(len(E), dtype=bool)
    m[i_lo:i_hi + 1] = True
    m &= (y_fit >= alo) & (y_fit <= ahi)
    return m, y_fit, bg


def get_sorted_spectrum(spectra, tag, P_target):
    Ps = spectra[f"{tag}_P"]
    idx = int(np.where(Ps == P_target)[0][0])
    wl = spectra[f"{tag}_wl"].astype(np.float64)
    ab = spectra[f"{tag}_ab"][idx].astype(np.float64)
    fin = np.isfinite(wl) & np.isfinite(ab)
    E = HC_EVNM / wl[fin]
    A = ab[fin]
    order = np.argsort(E)
    return E[order], A[order], wl[fin][order]


# ==============================================================================
# SUITE 1: THEOREM 1 - TIMOSHENKO-GOODIER (E - Eg)^(7/3) LAW & RAW SPECTRAL AUDIT
# ==============================================================================
def run_suite_1(spectra):
    print("\n" + "=" * 78)
    print("SUITE 1: THEOREM 1 - TIMOSHENKO-GOODIER (E - Eg)^(7/3) LAW & RAW SPECTRAL AUDIT")
    print("=" * 78)

    Eg_H26 = lambda r: 5.47 - 2.896854233962333 * (r - 3.517)

    # 1a. Verify exact s-substituted Gauss-Legendre integral against scipy.integrate.quad
    max_rel_quad = 0.0
    for Ps, a_um, dE in [(100.0, 35.0, 0.5), (300.0, 10.0, 0.6), (495.0, 12.0, 0.5)]:
        Eg0 = Eg_H26(rho_from_Ps(Ps))
        E = Eg0 + dE
        A_fast = exact_A_w(E, Ps, a_um, Eg_H26, 5000.0, 3500.0, pauli=False)

        def integrand_z(z_um):
            sig = Ps * (1.0 - (z_um / math.sqrt(a_um ** 2 + z_um ** 2)) ** 3)
            eg = Eg_H26(rho_from_Ps(sig))
            if E <= eg:
                return 0.0
            return min(5000.0 * (E - eg) ** 2, 3500.0) * 1e-4

        w_max = optimize.brentq(lambda w: Eg_H26(rho_from_Ps(Ps * (1.0 - w))) - E, 0.0, 0.999999)
        z_max = a_um * (w_max ** (1.0 / 3.0)) / math.sqrt(1.0 - w_max ** (2.0 / 3.0))
        A_quad, _ = integrate.quad(integrand_z, 0.0, z_max, epsabs=1e-10, epsrel=1e-10, limit=200)
        A_quad *= 2.0 / math.log(10.0)
        rel = abs(A_fast - A_quad) / A_quad
        max_rel_quad = max(max_rel_quad, rel)
        print(f"  [Quadrature check] Ps={Ps:5.1f} GPa, a={a_um:4.1f} um, dE={dE:.2f} eV: "
              f"A_sGL={A_fast:.6f}, A_quad={A_quad:.6f}, rel_err={rel:.2e}")
    assert max_rel_quad < 1e-4

    # 1b. Exact rational prefactors 9/7 and 7/27 + 2-term asymptotic accuracy across 80-550 GPa
    i1, _ = integrate.quad(lambda u: (1.0 - u ** 3) ** 2, 0.0, 1.0)
    pref1 = 2.0 * i1
    assert abs(pref1 - 9.0 / 7.0) < 1e-14
    i2_num, _ = integrate.quad(lambda y: 0.5 * (1.0 - y) ** 2, 0.0, 1.0)
    pref2_ratio = i2_num / (pref1 / 2.0)
    assert abs(pref2_ratio - 7.0 / 27.0) < 1e-14
    print(f"  [Exact prefactors] 2*int_0^1 (1-u^3)^2 du = {pref1:.12f} (9/7={9/7:.12f}); "
          f"2nd/1st ratio = {pref2_ratio:.12f} (7/27={7/27:.12f})")

    max_asymp_err_030 = 0.0
    max_asymp_err_hiP = 0.0
    for Ps, a_um in [(80.0, 35.0), (150.0, 35.0), (300.0, 10.0), (495.0, 12.0), (550.0, 12.0)]:
        Eg0 = Eg_H26(rho_from_Ps(Ps))
        h = 0.05
        dEg_dPs = abs((Eg_H26(rho_from_Ps(Ps + h)) - Eg_H26(rho_from_Ps(Ps - h))) / (2.0 * h))
        gamma1 = Ps * dEg_dPs
        for dE in (0.30, 0.45):
            E = Eg0 + dE
            A_ex = exact_A_w(E, Ps, a_um, Eg_H26, 5000.0, 1e9, pauli=False)
            A_as = (9.0 / (7.0 * math.log(10.0))) * 5000.0 * (a_um * 1e-4) * (dE ** (7.0 / 3.0)) / (gamma1 ** (1.0 / 3.0)) * (
                1.0 + (7.0 / 27.0) * ((dE / gamma1) ** (2.0 / 3.0))
            )
            rel = abs(A_as - A_ex) / A_ex
            if abs(dE - 0.30) < 1e-9:
                max_asymp_err_030 = max(max_asymp_err_030, rel)
            elif Ps >= 150.0:
                max_asymp_err_hiP = max(max_asymp_err_hiP, rel)
            print(f"  [2-term asymp] Ps={Ps:5.1f} GPa, dE={dE:.2f} eV (dE/g1={dE/gamma1:.3f}): "
                  f"A_exact={A_ex:.5f}, A_asymp2={A_as:.5f}, rel_err={100*rel:.2f}%")
    assert max_asymp_err_030 < 0.025 and max_asymp_err_hiP < 0.020

    # 1c. Systematic positive linear-Tauc (A^1/2) bias vs A^(3/7) estimator
    for tag, alo, ahi, amax in [
        ("alpha_max=3500, unsaturated A in [0.10, 1.0]", 0.10, 1.0, 3500.0),
        ("unsaturated A in [0.25, 2.0]", 0.25, 2.0, 1e9),
    ]:
        print(f"  [Tauc bias audit: {tag}]")
        tauc_biases, p73_biases = [], []
        for Ps, a_um in [(47.0, 35.0), (150.0, 35.0), (283.0, 10.0), (327.0, 10.0), (495.0, 12.0)]:
            Eg_true = Eg_H26(rho_from_Ps(Ps))
            elo = invert_E_for_OD(alo, Ps, a_um, Eg_H26, 5000.0, amax)
            ehi = invert_E_for_OD(ahi, Ps, a_um, Eg_H26, 5000.0, amax)
            Es = np.linspace(elo, ehi, 8)
            As = np.array([exact_A_w(e, Ps, a_um, Eg_H26, 5000.0, amax, pauli=False) for e in Es])
            c2 = np.polyfit(Es, As ** 0.5, 1)
            c7 = np.polyfit(Es, As ** (3.0 / 7.0), 1)
            b_t = float(-c2[1] / c2[0] - Eg_true)
            b_73 = float(-c7[1] / c7[0] - Eg_true)
            tauc_biases.append(b_t)
            p73_biases.append(b_73)
            print(f"    Ps={Ps:5.1f} GPa (a={a_um:4.1f} um, dE_hi={ehi-Eg_true:.3f} eV): "
                  f"A^(1/2) bias={b_t:+.4f} eV | A^(3/7) bias={b_73:+.4f} eV | ratio={b_t/b_73:.1f}x")
        assert all(bt > 0.035 for bt in tauc_biases)
        assert all(0.0 < b73 < bt / 2.9 for bt, b73 in zip(tauc_biases, p73_biases))

    # Demonstrate mathematically why an unsubtracted positive baseline b > 0 biases A^(3/7) over A^(1/2)
    # even for a pure homogeneous quadratic edge A(x) = b + x^2: d^2/dx^2 sqrt(b+x^2) = b/(b+x^2)^(3/2) > 0.
    xs_syn = np.linspace(0.3, 1.4, 200)
    A_syn_p2_b = 0.25 + xs_syn ** 2
    r2_syn_half = lin_r2(xs_syn, A_syn_p2_b ** 0.5)
    r2_syn_37 = lin_r2(xs_syn, A_syn_p2_b ** (3.0 / 7.0))
    print(f"  [Baseline-convexity confound check] Pure p=2 + b=0.25: "
          f"R^2(A^1/2)={r2_syn_half:.6f} vs R^2(A^3/7)={r2_syn_37:.6f} (dR^2={r2_syn_37-r2_syn_half:+.6f})")
    assert r2_syn_37 > r2_syn_half

    # 1d. REPRODUCIBLE raw-spectrum R^2 sensitivity audit directly from Zenodo Fig1b & Fig1d spectra
    uv_ps = [88, 94, 105, 112, 122, 127, 132, 139, 146, 150]
    tor_ps = [307, 319, 332, 346, 354, 366, 382, 392, 397, 408, 422, 437, 446, 461, 474, 487, 499, 513]
    uv_low_ps = [26, 34, 40, 47, 58, 69, 80]
    bev_ps = [284, 296, 304, 307, 308, 315, 321, 328]

    print("  [Reproducible Raw-Spectrum R^2 Sensitivity Grid (Zenodo Fig1b UV 10 + Fig1d TOR 18 = 28 spectra)]")
    print(f"    {'bg_sub':10s} {'smooth':6s} {'window':11s} | {'UV':>5s} {'mean_dR2':>9s} | {'TOR':>6s} {'mean_dR2':>9s} | {'TOT':>8s} | {'med_p_UV':>8s} {'med_p_TOR':>9s}")
    grid_results = {}
    windows = [
        (0.15, 1.50), (0.20, 1.50), (0.20, 2.00), (0.25, 2.00),
        (0.30, 2.00), (0.30, 2.50), (0.50, 2.00), (0.50, 2.50), (0.50, 3.00),
    ]
    for bg_sub in ["none", "floor_med"]:
        for sm in [0, 21, 51]:
            # Cache sorted & smoothed spectra once per (bg_sub, sm)
            uv_cache = {}
            for P in uv_ps:
                E, A, _ = get_sorted_spectrum(spectra, "uv", P)
                uv_cache[P] = (E, A)
            tor_cache = {}
            for P in tor_ps:
                E, A, _ = get_sorted_spectrum(spectra, "tor", P)
                tor_cache[P] = (E, A)
            for alo, ahi in windows:
                uv_w, uv_dr2, uv_p = 0, [], []
                for P in uv_ps:
                    E, A = uv_cache[P]
                    m, y, _ = extract_rising_edge(E, A, alo, ahi, is_uv=True, smooth_win=sm, bg_sub=bg_sub)
                    Em, ym = E[m], y[m]
                    r2 = lin_r2(Em, ym ** 0.5)
                    r7 = lin_r2(Em, ym ** (3.0 / 7.0))
                    if r7 > r2:
                        uv_w += 1
                    uv_dr2.append(r7 - r2)
                    res = optimize.minimize_scalar(lambda q: -lin_r2(Em, ym ** (1.0 / q)), bounds=(1.0, 5.0), method="bounded", options={"xatol": 1e-3})
                    uv_p.append(res.x)
                tor_w, tor_dr2, tor_p = 0, [], []
                for P in tor_ps:
                    E, A = tor_cache[P]
                    m, y, _ = extract_rising_edge(E, A, alo, ahi, is_uv=False, smooth_win=sm, bg_sub=bg_sub)
                    Em, ym = E[m], y[m]
                    r2 = lin_r2(Em, ym ** 0.5)
                    r7 = lin_r2(Em, ym ** (3.0 / 7.0))
                    if r7 > r2:
                        tor_w += 1
                    tor_dr2.append(r7 - r2)
                    res = optimize.minimize_scalar(lambda q: -lin_r2(Em, ym ** (1.0 / q)), bounds=(1.0, 5.0), method="bounded", options={"xatol": 1e-3})
                    tor_p.append(res.x)
                key = (bg_sub, sm, alo, ahi)
                grid_results[key] = (uv_w, tor_w, float(np.mean(uv_dr2)), float(np.mean(tor_dr2)), float(np.median(uv_p)), float(np.median(tor_p)))
                print(f"    {bg_sub:10s} {sm:6d} [{alo:4.2f},{ahi:4.2f}] | {uv_w:2d}/10 {np.mean(uv_dr2):+9.6f} | "
                      f"{tor_w:2d}/18 {np.mean(tor_dr2):+9.6f} | {uv_w+tor_w:2d} of 28 | {np.median(uv_p):8.3f} {np.median(tor_p):9.3f}")

    # Verify sensitivity: unsubtracted raw (sm=0) spans 22 to 27 of 28 (never all 28 without heavy smoothing);
    # floor-subtracted drops to 15-18 of 28 (sm=0) because TOR drops to 5-15/18 while UV stays 8-10/10 on unsaturated windows.
    raw0_tots = [grid_results[("none", 0, alo, ahi)][0] + grid_results[("none", 0, alo, ahi)][1] for alo, ahi in windows]
    sub0_tots = [grid_results[("floor_med", 0, alo, ahi)][0] + grid_results[("floor_med", 0, alo, ahi)][1] for alo, ahi in windows]
    print(f"  [Sensitivity summary] bg=none (sm=0): {min(raw0_tots)} to {max(raw0_tots)} of 28 (reaches all 28 ONLY at bg=none, sm=51, [0.20,2.00]/[0.25,2.00]); "
          f"bg=floor_med (sm=0): {min(sub0_tots)} to {max(sub0_tots)} of 28")
    assert max(raw0_tots) <= 27 and min(sub0_tots) <= 15 and max(sub0_tots) <= 19

    # Free-baseline nonlinear power-law fit A(E) = b + K*(E - Eg)_+^p (eliminates fixed-baseline choice)
    print("  [Direct Free-Baseline Nonlinear Fit A(E) = b + K*(E - Eg)_+^p on rising edge A_sub in [0.05, 2.00]]")
    for lbl, tag, ps, is_uv in [("UV (88-150 GPa)", "uv", uv_ps, True), ("TOR (307-513 GPa)", "tor", tor_ps, False)]:
        wins_73, free_ps = 0, []
        for P in ps:
            E, A, _ = get_sorted_spectrum(spectra, tag, P)
            m, _, bg = extract_rising_edge(E, A, 0.05, 2.00, is_uv=is_uv, smooth_win=0, bg_sub="floor_med")
            Em, Am = E[m], A[m]

            def fit_p(p_val):
                r = optimize.least_squares(
                    lambda par: par[0] + par[1] * np.maximum(Em - par[2], 0.0) ** p_val - Am,
                    [bg, 1.0, Em[0] - 0.2],
                    bounds=([-1.0, 0.0, 0.0], [2.0, 1e4, Em[-1]]),
                )
                return float(np.sum(r.fun ** 2))

            if fit_p(7.0 / 3.0) < fit_p(2.0):
                wins_73 += 1
            rf = optimize.least_squares(
                lambda par: par[0] + par[1] * np.maximum(Em - par[2], 0.0) ** par[3] - Am,
                [bg, 1.0, Em[0] - 0.2, 2.3],
                bounds=([-1.0, 0.0, 0.0, 1.0], [2.0, 1e4, Em[-1], 6.0]),
            )
            free_ps.append(float(rf.x[3]))
        print(f"    {lbl:18s}: p=7/3 beats p=2 on {wins_73:2d}/{len(ps):2d} spectra | "
              f"free-p median={np.median(free_ps):.3f}, IQR=[{np.percentile(free_ps, 25):.3f}, {np.percentile(free_ps, 75):.3f}]")
        if tag == "uv":
            assert wins_73 >= 8
        else:
            assert wins_73 <= 11

    # Also report low-pressure UV (26-80 GPa, 7 spectra rolling over below A=2) and VIS beveled Fig1c (284-328 GPa, 8 spectra)
    uv_lo_w_raw, uv_lo_w_sub = 0, 0
    for P in uv_low_ps:
        E, A, _ = get_sorted_spectrum(spectra, "uv", P)
        mr, yr, _ = extract_rising_edge(E, A, 0.20, 2.00, is_uv=True, smooth_win=0, bg_sub="none")
        ms, ys, _ = extract_rising_edge(E, A, 0.20, 2.00, is_uv=True, smooth_win=0, bg_sub="floor_med")
        if lin_r2(E[mr], yr[mr] ** (3.0 / 7.0)) > lin_r2(E[mr], yr[mr] ** 0.5):
            uv_lo_w_raw += 1
        if lin_r2(E[ms], ys[ms] ** (3.0 / 7.0)) > lin_r2(E[ms], ys[ms] ** 0.5):
            uv_lo_w_sub += 1
    bev_w_raw, bev_w_sub = 0, 0
    for P in bev_ps:
        E, A, _ = get_sorted_spectrum(spectra, "bev", P)
        mr, yr, _ = extract_rising_edge(E, A, 0.25, 1.50, is_uv=False, smooth_win=0, bg_sub="none")
        ms, ys, _ = extract_rising_edge(E, A, 0.25, 1.50, is_uv=False, smooth_win=0, bg_sub="floor_med")
        if lin_r2(E[mr], yr[mr] ** (3.0 / 7.0)) > lin_r2(E[mr], yr[mr] ** 0.5):
            bev_w_raw += 1
        if lin_r2(E[ms], ys[ms] ** (3.0 / 7.0)) > lin_r2(E[ms], ys[ms] ** 0.5):
            bev_w_sub += 1
    print(f"  [Additional spectra] UV low-P 26-80 GPa ([0.20,2.00], roll-over regime): raw {uv_lo_w_raw}/7, floor-sub {uv_lo_w_sub}/7; "
          f"Fig1c BEV 284-328 GPa ([0.25,1.50]): raw {bev_w_raw}/8, floor-sub {bev_w_sub}/8")


# ==============================================================================
# SUITE 2: THEOREM 2 - PER-SERIES & POOLED CURVATURE AUDIT & CLOSURE ENVELOPE
# ==============================================================================
def ftest_quad(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    c1 = np.polyfit(x, y, 1)
    c2 = np.polyfit(x, y, 2)
    rss1 = float(np.sum((y - np.polyval(c1, x)) ** 2))
    rss2 = float(np.sum((y - np.polyval(c2, x)) ** 2))
    df2 = n - 3
    F = ((rss1 - rss2) / 1.0) / (rss2 / df2)
    pval = float(stats.f.sf(F, 1, df2))
    t_signed = math.copysign(math.sqrt(max(F, 0.0)), c2[0])
    sx = float(np.sum((x - np.mean(x)) ** 2))
    se_slope = math.sqrt((rss1 / (n - 2)) / sx)
    return {
        "n": n, "slope": float(c1[0]), "se_slope": se_slope, "quad": float(c2[0]),
        "rmse1": math.sqrt(rss1 / n), "rmse2": math.sqrt(rss2 / n),
        "df2": df2, "F": F, "t": t_signed, "p": pval, "c1": c1, "c2": c2,
    }


def run_suite_2(data):
    print("\n" + "=" * 78)
    print("SUITE 2: THEOREM 2 - PER-SERIES & POOLED CURVATURE AUDIT & CLOSURE ENVELOPE")
    print("=" * 78)

    fig4a = data["hilberer2026_Fig4a_Eg"]
    fig1e = data["hilberer2026_Fig1e"]
    fig3c = np.array(data["hilberer2026_Fig3c_OD1_rho_E"])
    sf11b = data["hilberer2026_SuppFig11b_by_run"]

    # 2a. Reproduce Hilberer's N=25 Fig4a linear-in-rho fit (P <= 328 GPa) & delta-invariance
    eg_pts = np.array(fig4a["UV_Eg_a35"] + fig4a["BEV_Eg_a10"])
    P_eg, E_eg = eg_pts[:, 0], eg_pts[:, 1]
    assert len(P_eg) == 25 and np.max(P_eg) < 330.0
    print(f"  [2a. Hilberer N=25 Fig4a linear-in-rho fit (P <= {np.max(P_eg):.1f} GPa) & delta-invariance]")
    Pclose_by_delta = {}
    for d in [0.50, 0.55, 0.60, 0.65, 0.70]:
        rhos = np.array([rho_from_Ps(p, d) for p in P_eg])
        dx = rhos - RHO0_DIA
        s_anc = float(np.dot(dx, 5.47 - E_eg) / np.dot(dx, dx))
        Pc = Ps_from_rho(RHO0_DIA + 5.47 / s_anc, d)
        c_lin = np.polyfit(rhos, E_eg, 1)
        Pc_unc = Ps_from_rho(-c_lin[1] / c_lin[0], d)
        Pclose_by_delta[d] = Pc
        print(f"    delta={d:.2f}: anchored slope=-{s_anc:.4f} eV/(g/cm^3), P_close(anchored)={Pc:.2f} GPa (unconstrained={Pc_unc:.2f} GPa)")
    assert 550.0 < Pclose_by_delta[0.50] < 553.0 and 559.5 < Pclose_by_delta[0.70] < 563.0

    # 2b. Per-series (single-geometry, single-OD) linear & quadratic curvature audit
    uv_od1 = np.array(fig1e["UV_OD1_a35"])
    uv_od2 = np.array(fig1e["UV_OD2_a35"])
    bev_od1 = np.array(fig1e["BEV_OD1_a10"])
    bev_od2 = np.array(fig1e["BEV_OD2_a10"])
    tor_od1 = np.array(fig1e["TOR_OD1_a12"])
    tor_od2 = np.array(fig1e["TOR_OD2_a12"])
    uv_eg = np.array(fig4a["UV_Eg_a35"])
    bev_eg = np.array(fig4a["BEV_Eg_a10"])

    # Properly separated SuppFig11b by run column (NEVER pool OD=1 and OD=2!)
    sf11b_od1_c = np.array(sf11b["OD1_compression"])
    sf11b_od1_d = np.array(sf11b["OD1_decompression"])
    sf11b_od2_c = np.array(sf11b["OD2_compression"])
    sf11b_od2_d = np.array(sf11b["OD2_decompression"])
    sf11b_od1 = np.vstack([sf11b_od1_c, sf11b_od1_d])
    sf11b_od2 = np.vstack([sf11b_od2_c, sf11b_od2_d])
    sf11b_od1_dedup = np.vstack([sf11b_od1_c, sf11b_od1_d[1:]])  # drop duplicate 446 GPa turnaround
    sf11b_od2_dedup = np.vstack([sf11b_od2_c, sf11b_od2_d[1:]])
    assert len(sf11b_od1) == 35 and len(sf11b_od2) == 23
    assert len(sf11b_od1_dedup) == 34 and len(sf11b_od2_dedup) == 22

    r_uv1 = np.array([rho_from_Ps(p, 0.6) for p in uv_od1[:, 0]])
    r_uv2 = np.array([rho_from_Ps(p, 0.6) for p in uv_od2[:, 0]])
    r_bev1 = np.array([rho_from_Ps(p, 0.6) for p in bev_od1[:, 0]])
    r_bev2 = np.array([rho_from_Ps(p, 0.6) for p in bev_od2[:, 0]])
    r_tor1 = np.array([rho_from_Ps(p, 0.6) for p in tor_od1[:, 0]])
    r_tor2 = np.array([rho_from_Ps(p, 0.6) for p in tor_od2[:, 0]])
    r_uve = np.array([rho_from_Ps(p, 0.6) for p in uv_eg[:, 0]])
    r_beve = np.array([rho_from_Ps(p, 0.6) for p in bev_eg[:, 0]])

    print("  [2b. Per-Series Single-Geometry Curvature Audit (ZERO cross-geometry or OD pooling)]")
    single_series = [
        ("Run 1 Fig1e UV OD=1 (a=35, 26-150)",      r_uv1, uv_od1[:, 1]),
        ("Run 1 Fig3c UV OD=1 (a=35, 26-160)",      fig3c[:19, 0], fig3c[:19, 1]),
        ("Run 1 Fig1e UV OD=2 (a=35, 69-150)",      r_uv2, uv_od2[:, 1]),
        ("Run 1 Fig4a UV Eg   (a=35, 26-150)",      r_uve, uv_eg[:, 1]),
        ("Run 2 Fig1e BEV OD=1 (a=10, 283-327)",    r_bev1, bev_od1[:, 1]),
        ("Run 2 Fig4a BEV Eg   (a=10, 284-328)",    r_beve, bev_eg[:, 1]),
        ("Run 3 Fig1e TOR OD=1 (a=12, 286-513)",    r_tor1, tor_od1[:, 1]),
        ("Run 3 TOR OD=1 ex-286 (307-513)",         r_tor1[1:], tor_od1[1:, 1]),
        ("Run 3 TOR OD=1 Raman-only (286-461)",     r_tor1[tor_od1[:, 0] <= 461], tor_od1[tor_od1[:, 0] <= 461, 1]),
        ("Run 3 TOR OD=1 Raman int. (307-461)",     r_tor1[(tor_od1[:, 0] >= 307) & (tor_od1[:, 0] <= 461)], tor_od1[(tor_od1[:, 0] >= 307) & (tor_od1[:, 0] <= 461), 1]),
        ("Run 3 Fig1e TOR OD=2 (a=12, 319-513)",    r_tor2, tor_od2[:, 1]),
        ("Run 4 SuppFig11b OD=1 (a=12, 265-446)",   sf11b_od1[:, 1], sf11b_od1[:, 2]),
        ("Run 4 SuppFig11b OD=1 dedup (N=34)",      sf11b_od1_dedup[:, 1], sf11b_od1_dedup[:, 2]),
        ("Run 4 SuppFig11b OD=2 (a=12, 333-446)",   sf11b_od2[:, 1], sf11b_od2[:, 2]),
        ("Run 4 SuppFig11b OD=2 dedup (N=22)",      sf11b_od2_dedup[:, 1], sf11b_od2_dedup[:, 2]),
    ]
    res_single = {}
    for lbl, rx, ey in single_series:
        st = ftest_quad(rx, ey)
        res_single[lbl] = st
        print(f"    {lbl:39s} | N={st['n']:2d} | slope={st['slope']:+7.4f}±{st['se_slope']:.4f} | "
              f"quad={st['quad']:+8.4f} | F(1,{st['df2']:2d})={st['F']:6.2f} | t={st['t']:+5.2f} | p={st['p']:.2e}")

    # Assert key reviewer-verified per-series facts:
    assert abs(res_single["Run 4 SuppFig11b OD=1 (a=12, 265-446)"]["slope"] - (-2.3641)) < 0.005
    assert res_single["Run 4 SuppFig11b OD=1 (a=12, 265-446)"]["p"] > 0.2
    assert abs(res_single["Run 4 SuppFig11b OD=2 (a=12, 333-446)"]["slope"] - (-2.7346)) < 0.005
    assert res_single["Run 4 SuppFig11b OD=2 (a=12, 333-446)"]["p"] > 0.2
    assert res_single["Run 1 Fig1e UV OD=1 (a=35, 26-150)"]["quad"] < 0.0 and res_single["Run 1 Fig1e UV OD=1 (a=35, 26-150)"]["p"] < 0.05
    assert res_single["Run 3 Fig1e TOR OD=1 (a=12, 286-513)"]["quad"] > 0.0 and res_single["Run 3 Fig1e TOR OD=1 (a=12, 286-513)"]["F"] > 30.0
    assert res_single["Run 3 Fig1e TOR OD=2 (a=12, 319-513)"]["p"] > 0.3
    assert res_single["Run 3 TOR OD=1 Raman int. (307-461)"]["p"] > 0.15

    # Run-to-run comparison between identical 24 um toroidal Run 3 (Fig1e TOR) & Run 4 (SuppFig11b)
    od1_diffs = [float(np.interp(p, sf11b_od1_c[:, 0], sf11b_od1_c[:, 2]) - np.interp(p, tor_od1[:, 0], tor_od1[:, 1]))
                 for p in [286, 307, 332, 346, 366, 392, 408, 422, 437, 446]]
    od2_diffs = [float(np.interp(p, sf11b_od2_c[:, 0], sf11b_od2_c[:, 2]) - np.interp(p, tor_od2[:, 0], tor_od2[:, 1]))
                 for p in [346, 366, 392, 408, 422, 437, 446]]
    print(f"  [Run 3 vs Run 4 (both 24 um toroidal) spread] "
          f"OD=1 offset Run4-Run3: [{min(od1_diffs):+.3f}, {max(od1_diffs):+.3f}] eV; "
          f"OD=2 offset Run4-Run3: [{min(od2_diffs):+.3f}, {max(od2_diffs):+.3f}] eV")

    # 2c. Pooled-geometry comparison (with and without free per-geometry intercepts)
    print("  [2c. Pooled-Geometry Curvature Audit (quantifying pooling dependence)]")
    od1_all = np.vstack([uv_od1, bev_od1, tor_od1])
    od2_all = np.vstack([uv_od2, bev_od2, tor_od2])
    rho_od1 = np.concatenate([r_uv1, r_bev1, r_tor1])
    rho_od2 = np.concatenate([r_uv2, r_bev2, r_tor2])

    pooled_sets = [
        ("Beveled-only UV+BEV Eg (N=25, P<=328)",         np.concatenate([r_uve, r_beve]), np.concatenate([uv_eg[:, 1], bev_eg[:, 1]])),
        ("Beveled-only UV+BEV OD=1 (N=25, P<=327)",       np.concatenate([r_uv1, r_bev1]), np.concatenate([uv_od1[:, 1], bev_od1[:, 1]])),
        ("UV + Run 4 SF11b OD=1 (dedup N=51, P<=446)",    np.concatenate([r_uv1, sf11b_od1_dedup[:, 1]]), np.concatenate([uv_od1[:, 1], sf11b_od1_dedup[:, 2]])),
        ("UV + Run 4 SF11b OD=2 (dedup N=34, P<=446)",    np.concatenate([r_uv2, sf11b_od2_dedup[:, 1]]), np.concatenate([uv_od2[:, 1], sf11b_od2_dedup[:, 2]])),
        ("Pooled Fig3c OD=1 (N=46, P<=513)",              fig3c[:, 0], fig3c[:, 1]),
        ("Pooled Fig1e OD=1 (N=44, P<=513)",              rho_od1, od1_all[:, 1]),
        ("Pooled Fig1e OD=2 (N=30, P<=513)",              rho_od2, od2_all[:, 1]),
    ]
    res_pool = {}
    for lbl, rx, ey in pooled_sets:
        st = ftest_quad(rx, ey)
        res_pool[lbl] = st
        print(f"    {lbl:44s} | N={st['n']:2d} | slope={st['slope']:+7.4f} | quad={st['quad']:+7.4f} | "
              f"RMSE {st['rmse1']:.4f}->{st['rmse2']:.4f} | F(1,{st['df2']:2d})={st['F']:6.2f} | t={st['t']:+6.2f} | p={st['p']:.2e}")

    assert res_pool["Beveled-only UV+BEV Eg (N=25, P<=328)"]["p"] > 0.1
    assert res_pool["Beveled-only UV+BEV OD=1 (N=25, P<=327)"]["p"] > 0.1
    assert res_pool["UV + Run 4 SF11b OD=2 (dedup N=34, P<=446)"]["p"] > 0.5
    assert res_pool["Pooled Fig1e OD=1 (N=44, P<=513)"]["F"] > 100.0
    assert res_pool["Pooled Fig1e OD=2 (N=30, P<=513)"]["F"] > 80.0

    # Check pooled Fig1e OD=1 & OD=2 WITH free per-geometry additive intercepts
    for lbl, r_parts, y_parts in [
        ("Fig1e OD=1 + free geom intercepts", [r_uv1, r_bev1, r_tor1], [uv_od1[:, 1], bev_od1[:, 1], tor_od1[:, 1]]),
        ("Fig1e OD=2 + free geom intercepts", [r_uv2, r_bev2, r_tor2], [uv_od2[:, 1], bev_od2[:, 1], tor_od2[:, 1]]),
    ]:
        rx = np.concatenate(r_parts)
        ey = np.concatenate(y_parts)
        g = np.concatenate([[i] * len(p) for i, p in enumerate(r_parts)])
        X1 = np.column_stack([rx, (g == 0).astype(float), (g == 1).astype(float), (g == 2).astype(float)])
        X2 = np.column_stack([rx ** 2, rx, (g == 0).astype(float), (g == 1).astype(float), (g == 2).astype(float)])
        b1, *_ = np.linalg.lstsq(X1, ey, rcond=None)
        b2, *_ = np.linalg.lstsq(X2, ey, rcond=None)
        rss1 = float(np.sum((ey - X1 @ b1) ** 2))
        rss2 = float(np.sum((ey - X2 @ b2) ** 2))
        df2 = len(ey) - X2.shape[1]
        F = ((rss1 - rss2) / 1.0) / (rss2 / df2)
        p = float(stats.f.sf(F, 1, df2))
        print(f"    {lbl:44s} | quad={b2[0]:+7.4f} | RMSE {math.sqrt(rss1/len(ey)):.4f}->{math.sqrt(rss2/len(ey)):.4f} | "
              f"F(1,{df2:2d})={F:6.2f} | p={p:.2e}")

    # Delta-robustness on pooled Fig1e OD=1 and culet-corrected Fig1e OD=1
    min_F_delta = min(
        ftest_quad([rho_from_Ps(p, d) for p in od1_all[:, 0]], od1_all[:, 1])["F"]
        for d in np.linspace(0.3, 1.0, 15)
    )
    Eg_H26 = lambda r: 5.47 - 2.896854233962333 * (r - 3.517)
    a_list_od1 = [35.0] * len(uv_od1) + [10.0] * len(bev_od1) + [12.0] * len(tor_od1)
    eg_corr = np.array([
        e_obs - (invert_E_for_OD(1.0, p, a_um, Eg_H26, 5000.0, 3500.0) - Eg_H26(rho_from_Ps(p, 0.6)))
        for (p, e_obs), a_um in zip(od1_all, a_list_od1)
    ])
    st_cc = ftest_quad(rho_od1, eg_corr)
    roots_cc = np.roots(st_cc["c2"])
    rho_c_cc = float(min(r.real for r in roots_cc if abs(r.imag) < 1e-8 and r.real > RHO0_DIA))
    P_c_cc = Ps_from_rho(rho_c_cc, 0.6)
    print(f"    Pooled Fig1e OD=1 min F across delta in [0.3, 1.0]: F_min = {min_F_delta:.2f}")
    print(f"    Culet-corrected pooled Fig1e Eg(rho) (N=44): F(1,41)={st_cc['F']:.2f}, p={st_cc['p']:.2e}, quad P_close={P_c_cc:.1f} GPa")
    assert min_F_delta > 70.0 and st_cc["F"] > 65.0

    # 2d. Exact Timoshenko-Goodier Depth-Integral Inversions: Pooled vs Subset vs Unanchored Single-Geometry
    ds_99 = []
    for p, e in fig4a["UV_Eg_a35"]:  ds_99.append((p, e, "Eg", 35.0, 0))
    for p, e in fig4a["BEV_Eg_a10"]: ds_99.append((p, e, "Eg", 10.0, 1))
    for p, e in fig1e["UV_OD1_a35"]: ds_99.append((p, e, "OD1", 35.0, 0))
    for p, e in fig1e["UV_OD2_a35"]: ds_99.append((p, e, "OD2", 35.0, 0))
    for p, e in fig1e["BEV_OD1_a10"]: ds_99.append((p, e, "OD1", 10.0, 1))
    for p, e in fig1e["BEV_OD2_a10"]: ds_99.append((p, e, "OD2", 10.0, 1))
    for p, e in fig1e["TOR_OD1_a12"]: ds_99.append((p, e, "OD1", 12.0, 2))
    for p, e in fig1e["TOR_OD2_a12"]: ds_99.append((p, e, "OD2", 12.0, 2))
    assert len(ds_99) == 99

    ds_bev63 = [x for x in ds_99 if x[4] in (0, 1)]
    ds_sf11b_only = [(p, e, "OD1", 12.0, 0) for p, _, e in sf11b_od1_dedup] + [(p, e, "OD2", 12.0, 0) for p, _, e in sf11b_od2_dedup]
    ds_tor36 = [(p, e, k, a, 0) for (p, e, k, a, g) in ds_99 if g == 2]
    ds_uv_sf11b = [x for x in ds_99 if x[4] == 0] + [(p, e, k, a, 1) for (p, e, k, a, _) in ds_sf11b_only]
    ds_155 = list(ds_99) + [(p, e, k, a, 3) for (p, e, k, a, _) in ds_sf11b_only]
    assert len(ds_bev63) == 63 and len(ds_uv_sf11b) == 102 and len(ds_155) == 155

    models_anchored = [
        ("M1: Linear rho",          lambda r, p: 5.47 - p[0] * (r - RHO0_DIA),                            [2.9]),
        ("M2: Hencky ln(rho/rho0)", lambda r, p: 5.47 - p[0] * np.log(r / RHO0_DIA),                      [12.5]),
        ("M3: Linear strain",       lambda r, p: 5.47 - p[0] * (1.0 - (RHO0_DIA / r) ** (1.0 / 3.0)),     [38.0]),
        ("M5: Quadratic rho",       lambda r, p: 5.47 - p[0] * (r - RHO0_DIA) + p[1] * (r - RHO0_DIA) ** 2, [3.3, 0.3]),
    ]

    def fit_anchored_subset(title, dataset, model_list, modes=("FREE_C", "FIXED_C5000")):
        print(f"  [2d. Exact-Integral Inversion: {title} (N={len(dataset)})]")
        out_dict = {}
        for mode in modes:
            out_dict[mode] = {}
            n_g = len(set(x[4] for x in dataset))
            for mname, mfn, p0_eg in model_list:
                if mode == "FIXED_C5000":
                    p0 = list(p0_eg)
                elif mode == "FREE_C":
                    p0 = list(p0_eg) + [5000.0]
                elif mode == "GEOM_C":
                    p0 = list(p0_eg) + [5000.0] * n_g
                else:
                    raise ValueError(mode)

                def resid(par_in):
                    par_eg = par_in[:len(p0_eg)]
                    if mode == "FIXED_C5000":
                        Cs = [5000.0] * n_g
                    elif mode == "FREE_C":
                        Cs = [par_in[len(p0_eg)]] * n_g
                    else:
                        Cs = list(par_in[len(p0_eg):])
                    if any(c < 200.0 or c > 5e5 for c in Cs):
                        return np.ones(len(dataset)) * 1e3
                    efn = lambda r: mfn(r, par_eg)
                    Eg_tab = efn(_RHO_TAB)
                    if np.any(np.diff(Eg_tab[:1201]) >= 0.0):
                        Eg_tab = None
                    out = np.empty(len(dataset))
                    for idx, (p, e_obs, kind, a_um, g_idx) in enumerate(dataset):
                        try:
                            C_val = Cs[g_idx]
                            if kind == "Eg":
                                ep = tauc_predict(p, a_um, efn, C_val, 3500.0, power=0.5, Eg_tab=Eg_tab)
                            elif kind == "OD1":
                                ep = invert_E_for_OD(1.0, p, a_um, efn, C_val, 3500.0, Eg_tab=Eg_tab)
                            else:
                                ep = invert_E_for_OD(2.0, p, a_um, efn, C_val, 3500.0, Eg_tab=Eg_tab)
                            out[idx] = ep - e_obs
                        except Exception:
                            out[idx] = 10.0
                    return out

                res = optimize.least_squares(resid, p0, method="lm", xtol=1e-5, ftol=1e-5)
                par_eg = list(res.x[:len(p0_eg)])
                Cs = [5000.0] if mode == "FIXED_C5000" else ([float(res.x[len(p0_eg)])] if mode == "FREE_C" else [float(v) for v in res.x[len(p0_eg):]])
                rss = float(np.sum(res.fun ** 2))
                rmse = math.sqrt(rss / len(dataset))
                bic = len(dataset) * math.log(rss / len(dataset)) + len(p0) * math.log(len(dataset))
                try:
                    r_c = optimize.brentq(lambda r: float(mfn(r, par_eg)), RHO0_DIA, 10.0)
                    P_c = Ps_from_rho(r_c, 0.6)
                except Exception:
                    P_c = float("nan")
                eg513 = float(mfn(rho_from_Ps(513.0, 0.6), par_eg))
                out_dict[mode][mname] = {"par_eg": par_eg, "Cs": Cs, "rmse": rmse, "bic": bic, "P_close": P_c, "Eg513": eg513, "fn": mfn}
                c_str = ",".join(f"{c:.0f}" for c in Cs)
                print(f"    [{mode:11s}] {mname:24s} | RMSE={rmse:.4f} | BIC={bic:7.1f} | C=[{c_str}] | "
                      f"Eg(513)={eg513:+.3f} | P_close={P_c:6.1f} GPa")
        return out_dict

    fit_99 = fit_anchored_subset("Main pooled Fig4a+Fig1e (Runs 1-3)", ds_99, models_anchored, modes=("FREE_C", "FIXED_C5000", "GEOM_C"))
    fit_155 = fit_anchored_subset("All-4-runs pooled Fig4a+Fig1e+SF11b dedup", ds_155, models_anchored, modes=("FREE_C", "FIXED_C5000"))
    fit_bev63 = fit_anchored_subset("Beveled-only Runs 1-2 (P <= 328 GPa)", ds_bev63, [models_anchored[0], models_anchored[3]], modes=("FREE_C", "FIXED_C5000"))
    fit_uv11b = fit_anchored_subset("Run 1 UV + Run 4 SF11b dedup (P <= 446 GPa)", ds_uv_sf11b, [models_anchored[0], models_anchored[1], models_anchored[3]], modes=("FREE_C", "FIXED_C5000"))

    # Verify beveled-only shows no concave-up curvature while pooled N=99 and N=155 prefer curved models
    assert fit_bev63["FREE_C"]["M5: Quadratic rho"]["par_eg"][1] < 0.0
    assert fit_99["FREE_C"]["M5: Quadratic rho"]["bic"] - fit_99["FREE_C"]["M1: Linear rho"]["bic"] < -15.0
    assert fit_155["FREE_C"]["M5: Quadratic rho"]["bic"] - fit_155["FREE_C"]["M1: Linear rho"]["bic"] < -35.0

    # Unanchored single-geometry linear-in-rho exact-integral inversions (ZERO UV/beveled pooling)
    print("  [2e. Unanchored Single-Geometry High-Pressure Linear-in-rho Inversions (ZERO cross-geometry pooling)]")
    for name, dataset in [("Run 3 Fig1e TOR alone (N=36, 286-513 GPa)", ds_tor36), ("Run 4 SuppFig11b alone (N=56 dedup, 265-446 GPa)", ds_sf11b_only)]:
        for fix_C in (True, False):
            p0 = [1.2, 2.0] if fix_C else [1.2, 2.0, 5000.0]

            def resid_unc(par):
                E0, s = par[0], par[1]
                C_val = 5000.0 if fix_C else par[2]
                if C_val < 200.0 or C_val > 5e5 or s <= 0.1:
                    return np.ones(len(dataset)) * 1e3
                efn = lambda r: E0 - s * (r - 5.0)
                Eg_tab = efn(_RHO_TAB)
                out = np.empty(len(dataset))
                for idx, (p, e_obs, kind, a_um, _) in enumerate(dataset):
                    try:
                        ep = invert_E_for_OD(1.0 if kind == "OD1" else 2.0, p, a_um, efn, C_val, 3500.0, Eg_tab=Eg_tab)
                        out[idx] = ep - e_obs
                    except Exception:
                        out[idx] = 10.0
                return out

            res = optimize.least_squares(resid_unc, p0, method="lm", xtol=1e-5, ftol=1e-5)
            E0, s = float(res.x[0]), float(res.x[1])
            C_val = 5000.0 if fix_C else float(res.x[2])
            Pc = Ps_from_rho(5.0 + E0 / s, 0.6)
            rmse = math.sqrt(float(np.mean(res.fun ** 2)))
            print(f"    {name:49s} [{'C=5000' if fix_C else 'free C'}] | RMSE={rmse:.4f} | "
                  f"slope=-{s:.4f} | C={C_val:5.0f} | P_close={Pc:6.1f} GPa")

    return fit_99, fit_155


# ==============================================================================
# SUITE 3: THEOREM 3 - IIas->IIac PASSIVITY BOUND, CRAMER-RAO, & Al2O3 TMM
# ==============================================================================
def run_suite_3(data, spectra):
    print("\n" + "=" * 78)
    print("SUITE 3: THEOREM 3 - IIas->IIac PASSIVITY BOUND, CRAMER-RAO, & 3-LAYER Al2O3 TMM")
    print("=" * 78)
    print("  [Premise: Quantifies Hilberer et al. (2026)'s own conclusion that optical evidence")
    print("   near 500 GPa appears incompatible with diamond transparency. Path-length identity:")
    print("   1-anvil reflection round-trip (2*OD_single) == 2-anvil symmetric transmission")
    print("   (Hilberer OD_two_anvil = 2*OD_single), so factor = 1 with zero factor-of-2 ambiguity.")
    print("   Because Hilberer et al. measured electronic-grade type-IIas anvils whereas Dias &")
    print("   Silvera (arXiv:1610.01634, 1703.03064) used CVD-grown type-IIac anvils, the passivity")
    print("   bounds below are explicitly conditional on stressed IIas -> IIac absorbance transfer.]")

    ds = data["ds2017"]
    E_ds = np.array(ds["energies_eV"])
    R_ds = np.array(ds["R_raw_5K"])
    sR_ds = np.array(ds["sigma_R_5K"])

    # Cross-check raw Fig1d 499 GPa spectrum at 642.6 nm and 660.0 nm against direct_OD_TOR_a12
    _, A499, wl499 = get_sorted_spectrum(spectra, "tor", 499)
    # Note get_sorted_spectrum sorts ascending in E => descending in wl
    od642_raw_spec = float(np.median(A499[np.abs(wl499 - 642.6) <= 2.0]))
    od660_raw_spec = float(np.median(A499[np.abs(wl499 - 660.0) <= 2.0]))

    tor_od = np.array(data["hilberer2026_direct_OD_TOR_a12"])
    bev_od = np.array(data["hilberer2026_direct_OD_BEV_a10"])
    row_499 = tor_od[np.argmin(np.abs(tor_od[:, 0] - 499.0))]
    assert abs(row_499[0] - 499.0) < 1e-6
    assert abs(od642_raw_spec - row_499[4]) < 0.02 and abs(od660_raw_spec - row_499[5]) < 0.02

    A_bg_499 = row_499[1]
    od_532_raw, od_642_raw, od_660_raw = row_499[3], row_499[4], row_499[5]
    od_532_sub = od_532_raw - A_bg_499
    od_642_sub = od_642_raw - A_bg_499
    od_660_sub = od_660_raw - A_bg_499
    od_660_sub_28 = od_660_sub * (28.0 / 24.0)
    Rmax_642_sub = 10.0 ** (-od_642_sub)
    Rmax_660_sub_28 = 10.0 ** (-od_660_sub_28)
    Rmax_532_sub = 10.0 ** (-od_532_sub)
    stray_642 = 1.0 - Rmax_642_sub / R_ds[1]
    stray_660_28 = 1.0 - Rmax_660_sub_28 / R_ds[1]
    print(f"  [Passivity Ceiling at P=499 GPa under IIas->IIac Transfer (Hilberer type-IIas toroidal 24um, A_bg={A_bg_499:.3f})]")
    print(f"    Raw Fig1d cross-check: median(±2nm) @ 642.6nm = {od642_raw_spec:.3f}, @ 660.0nm = {od660_raw_spec:.3f}")
    print(f"    642.6 nm (red):   OD_raw={od_642_raw:.3f}, OD_sub={od_642_sub:.3f} -> R_raw_max={Rmax_642_sub:.4e} "
          f"({R_ds[1]/Rmax_642_sub:.0f}x below DS R={R_ds[1]:.4f}, stray >= {100*stray_642:.2f}%)")
    print(f"    660.0 nm (-0.05eV cryo + 28/24 culet): OD_sub*28/24={od_660_sub_28:.3f} -> R_raw_max={Rmax_660_sub_28:.4e} "
          f"({R_ds[1]/Rmax_660_sub_28:.0f}x below DS R={R_ds[1]:.4f}, stray >= {100*stray_660_28:.2f}%)")
    print(f"    532.0 nm (green): OD_raw={od_532_raw:.3f}, OD_sub={od_532_sub:.3f} -> R_raw_max={Rmax_532_sub:.4e} "
          f"({R_ds[2]/Rmax_532_sub:.0f}x below DS R={R_ds[2]:.4f})")
    assert Rmax_642_sub < 4.0e-3 and stray_642 > 0.995
    assert Rmax_660_sub_28 < 5.0e-3 and stray_660_28 > 0.994 and Rmax_532_sub < 5.0e-4

    # IIas -> IIac transfer-assumption sensitivity: max absorbance ratio kappa = OD_IIac / OD_IIas
    # required to reopen Dias & Silvera's raw reflectance at 499 GPa with R_stray = 0 and R_intrinsic <= 1.
    print("  [IIas->IIac Transfer Sensitivity: max kappa = OD_IIac/OD_IIas to reopen DS reflectance at 499 GPa]")
    for wlbl, od_val, r_val, sr_val in [
        ("642.6 nm (red, 24um)",   od_642_sub,    R_ds[1], sR_ds[1]),
        ("660.0 nm (cryo, 24um)",  od_660_sub,    R_ds[1], sR_ds[1]),
        ("660.0 nm (cryo+28/24)",  od_660_sub_28, R_ds[1], sR_ds[1]),
        ("532.0 nm (green, 24um)", od_532_sub,    R_ds[2], sR_ds[2]),
    ]:
        od_req = -math.log10(r_val)
        od_req_1s = -math.log10(r_val - sr_val)
        k_max = od_req / od_val
        k_max_1s = od_req_1s / od_val
        print(f"    {wlbl:24s}: OD_IIas={od_val:.3f}, OD_req={od_req:.4f} -> kappa_max={k_max:.4f} "
              f"({1.0/k_max:4.1f}x lower) | -1sigma: kappa_max={k_max_1s:.4f} ({1.0/k_max_1s:4.1f}x lower)")
    assert (-math.log10(R_ds[1]) / od_642_sub) < 0.030
    assert (-math.log10(R_ds[1]) / od_660_sub_28) < 0.030
    assert (-math.log10(R_ds[2]) / od_532_sub) < 0.055

    p_tor = tor_od[:, 0]
    od660_tor_28 = (tor_od[:, 5] - tor_od[:, 1]) * (28.0 / 24.0)
    od_lim_red = -math.log10(R_ds[1])
    k_cross_strs = []
    for kappa in (1.00, 0.50, 0.25, 0.10):
        od_eff = kappa * od660_tor_28
        idx_k = int(np.where(od_eff >= od_lim_red)[0][0])
        pk = p_tor[0] if idx_k == 0 else p_tor[idx_k - 1] + (p_tor[idx_k] - p_tor[idx_k - 1]) * (od_lim_red - od_eff[idx_k - 1]) / (od_eff[idx_k] - od_eff[idx_k - 1])
        k_cross_strs.append(f"kappa={kappa:.2f}: {pk:.1f} GPa")
        if abs(kappa - 0.10) < 1e-9:
            assert pk < 400.0
    print("    TOR 660nm (28/24) passivity crossing vs kappa: " + " | ".join(k_cross_strs))

    print("  [Inverted Pressure Ceilings on Beveled 20um under IIas->IIac Transfer (scaled 28/20 + 10 GPa cryo margin)]")
    p_bev = bev_od[:, 0]
    for col_idx, r_idx, wlbl in [(4, 1, "642.6 nm (red)"), (3, 2, "532.0 nm (green)"), (2, 3, "405.0 nm (blue)")]:
        od_scaled = (bev_od[:, col_idx] - bev_od[:, 1]) * (28.0 / 20.0)
        od_limit = -math.log10(R_ds[r_idx])
        idx = int(np.where(od_scaled >= od_limit)[0][0])
        p_lim = p_bev[0] if idx == 0 else p_bev[idx - 1] + (p_bev[idx] - p_bev[idx - 1]) * (od_limit - od_scaled[idx - 1]) / (od_scaled[idx] - od_scaled[idx - 1])
        print(f"    {wlbl:18s}: R_DS={R_ds[r_idx]:.4f} -> OD_max={od_limit:.4f} -> P_s <= {p_lim:.1f} GPa (300K) / {p_lim+10.0:.1f} GPa (+10 GPa cryo)")

    # 3b. Exact Weighted Cramér-Rao Lower Bound
    def R_drude_2layer(E_arr, wp, gam, n_dia=2.41):
        eps = 1.0 - (wp ** 2) / (E_arr * (E_arr + 1j * gam))
        n_h = np.sqrt(eps)
        n_h = np.where(np.imag(n_h) < 0, -n_h, n_h)
        return np.abs((n_dia - n_h) / (n_dia + n_h)) ** 2

    def fisher_crlb(E_arr, cov_mat, wp, gam, n_dia=2.41):
        eps_fd = 1e-6
        dR_dwp = (R_drude_2layer(E_arr, wp + eps_fd, gam, n_dia) - R_drude_2layer(E_arr, wp - eps_fd, gam, n_dia)) / (2 * eps_fd)
        dR_dgam = (R_drude_2layer(E_arr, wp, gam + eps_fd, n_dia) - R_drude_2layer(E_arr, wp, gam - eps_fd, n_dia)) / (2 * eps_fd)
        J = np.column_stack([dR_dwp, dR_dgam])
        FIM = J.T @ np.linalg.inv(cov_mat) @ J
        C = np.linalg.inv(FIM)
        s_wp, s_gam = math.sqrt(C[0, 0]), math.sqrt(C[1, 1])
        return FIM, s_wp, s_gam, C[0, 1] / (s_wp * s_gam), float(np.linalg.cond(FIM)), 1.0 / math.sqrt(FIM[0, 0])

    gam_4pt = HBAR_EVS / (ds["claimed_4pt_tau_fs"][0] * 1e-15)
    gam_2pt = HBAR_EVS / (ds["claimed_2pt_tau_fs"][0] * 1e-15)
    wp_4pt, swp_4pt_claimed = ds["claimed_4pt_wp_eV"]
    wp_2pt, swp_2pt_claimed = ds["claimed_2pt_wp_eV"]

    _, swp_4, _, r_4, cond_4, swp_4c = fisher_crlb(E_ds, np.diag(sR_ds ** 2), wp_4pt, gam_4pt)
    _, swp_2, _, r_2, cond_2, swp_2c = fisher_crlb(E_ds[:2], np.diag(sR_ds[:2] ** 2), wp_2pt, gam_2pt)
    print("  [Exact Weighted Cramér-Rao Bound on DS 2017 Drude Reflectance (independent of IIas->IIac transfer)]")
    print(f"    4-pt (wp={wp_4pt:.2f}, gam={gam_4pt:.3f} eV): CRLB sigma(wp)={swp_4:.2f} eV ({100*swp_4/wp_4pt:.1f}%), "
          f"claimed={swp_4pt_claimed:.2f} eV -> {swp_4/swp_4pt_claimed:.1f}x violation | r={r_4:.5f}, cond={cond_4:.2e}, fixed-gam={swp_4c:.2f} eV")
    print(f"    2-pt (wp={wp_2pt:.2f}, gam={gam_2pt:.3f} eV): CRLB sigma(wp)={swp_2:.2f} eV ({100*swp_2/wp_2pt:.1f}%), "
          f"claimed={swp_2pt_claimed:.2f} eV -> {swp_2/swp_2pt_claimed:.1f}x violation | r={r_2:.5f}, cond={cond_2:.2e}, fixed-gam={swp_2c:.2f} eV")
    assert swp_4 / swp_4pt_claimed > 25.0 and swp_2 / swp_2pt_claimed > 17.0

    print("  [Future Broadband IR FTIR CRLB on Free-Electron Density n_e (Borinaga wp_intra=22.6 eV, gam=1.0 eV)]")
    for Emax in [0.4, 0.6, 0.8]:
        Eg_ir = np.linspace(0.10, Emax, 50)
        cov_ir = (0.01 ** 2) * np.eye(50) + (0.01 ** 2) * np.ones((50, 50))
        _, swp_ir, _, r_ir, _, _ = fisher_crlb(Eg_ir, cov_ir, 22.6, 1.0)
        sne_rel = 2.0 * swp_ir / 22.6
        print(f"    IR band [0.10, {Emax:.1f}] eV (N=50, 1% stat + 1% sys): sigma_CRLB(wp)={swp_ir:.2f} eV, "
              f"sigma_CRLB(n_e)/n_e = {100*sne_rel:.1f}%, r={r_ir:.5f}")
        if abs(Emax - 0.8) < 1e-9:
            assert sne_rel > 0.35

    # 3c. Exact 3-layer Transfer Matrix (Diamond / 50nm Al2O3 / Drude-H)
    def R_3layer_alumina(E_eV, wp, gam, n1, d1_nm, n0=2.41):
        eps2 = 1.0 - (wp ** 2) / (E_eV * (E_eV + 1j * gam))
        n2 = np.sqrt(eps2)
        if np.imag(n2) < 0:
            n2 = -n2
        r01 = (n0 - n1) / (n0 + n1)
        r12 = (n1 - n2) / (n1 + n2)
        beta = 2.0 * np.pi * n1 * d1_nm / (HC_EVNM / E_eV)
        rtot = (r01 + r12 * np.exp(2j * beta)) / (1.0 + r01 * r12 * np.exp(2j * beta))
        return float(np.abs(rtot) ** 2)

    R2_ir = float(R_drude_2layer(E_ds[0], wp_4pt, gam_4pt))
    R2_red = float(R_drude_2layer(E_ds[1], wp_4pt, gam_4pt))
    print(f"  [3-Layer Diamond / Al2O3 / Drude-H Transfer Matrix (wp={wp_4pt:.2f}, gam={gam_4pt:.3f} eV; independent of IIas->IIac transfer)]")
    print(f"    2-layer (no Al2O3): R(0.80eV)={R2_ir:.4f}, R(1.93eV)={R2_red:.4f}, R_red - R_IR = {R2_red-R2_ir:+.4f}")
    assert (R2_red - R2_ir) < -0.01
    for n1, d1 in [(1.77, 50.0), (1.90, 50.0), (2.05, 50.0), (1.90, 42.0)]:
        R3_ir = R_3layer_alumina(E_ds[0], wp_4pt, gam_4pt, n1, d1)
        R3_red = R_3layer_alumina(E_ds[1], wp_4pt, gam_4pt, n1, d1)
        print(f"    3-layer (n1={n1:.2f}, d1={d1:4.1f} nm): R(0.80eV)={R3_ir:.4f}, R(1.93eV)={R3_red:.4f}, R_red - R_IR = {R3_red-R3_ir:+.4f}")
        assert (R3_red - R3_ir) > 0.005


# ==============================================================================
# SUITE 4: THEOREM 4 - POST-CLOSURE SKIN & PARAMETER-DEPENDENT OPTICAL PINCH-OFF
# ==============================================================================
def z_met_exact(Ps, Pclose, a_um):
    if Ps <= Pclose:
        return 0.0
    eta = 1.0 - Pclose / Ps
    return a_um * (eta ** (1.0 / 3.0)) / math.sqrt(1.0 - eta ** (2.0 / 3.0))


def abeles_skin_eval(E_eV, Ps, Pclose, a_um, Eg_fn, m_red=0.45, m_opt=0.25, g_scatt=0.20, n_dia=2.41, n_sample=1.6 + 0j, n_layers=80):
    zm = z_met_exact(Ps, Pclose, a_um)
    if zm <= 0.0:
        r0 = (n_dia - n_sample) / (n_dia + n_sample)
        return float(abs(r0) ** 2), 0.0, 0.0
    zs = np.linspace(zm, 0.0, n_layers + 1)
    z_mid = 0.5 * (zs[:-1] + zs[1:])
    dz_m = (zm / n_layers) * 1e-6
    sigma_z = Ps * (1.0 - (z_mid / np.sqrt(a_um ** 2 + z_mid ** 2)) ** 3)
    Delta_eV = np.maximum(-Eg_fn(rho_fast(sigma_z)), 0.0)
    Delta_J = Delta_eV * E_CHARGE
    hbar_Js = HBAR_EVS * E_CHARGE
    n_carr = (1.0 / (3.0 * np.pi ** 2)) * ((2.0 * m_red * M_ELEC * Delta_J) / (hbar_Js ** 2)) ** 1.5
    wp_eV = HBAR_EVS * np.sqrt(n_carr * (E_CHARGE ** 2) / (EPS0_SI * m_opt * M_ELEC))
    eps_z = (n_dia ** 2) - (wp_eV ** 2) / (E_eV * (E_eV + 1j * g_scatt))
    n_z = np.sqrt(eps_z)
    n_z = np.where(np.imag(n_z) < 0, -n_z, n_z)
    k0 = 2.0 * np.pi / ((HC_EVUM / E_eV) * 1e-6)

    dj = k0 * n_z * dz_m
    cj = np.cos(dj)
    sj = np.sin(dj)
    M00, M01, M10, M11 = 1.0 + 0j, 0.0j, 0.0j, 1.0 + 0j
    for c, s, nj in zip(cj, sj, n_z):
        a00, a01, a10, a11 = c, -1j * s / nj, -1j * nj * s, c
        M00, M01, M10, M11 = (
            M00 * a00 + M01 * a10,
            M00 * a01 + M01 * a11,
            M10 * a00 + M11 * a10,
            M10 * a01 + M11 * a11,
        )
    denom = (M00 + M01 * n_sample) * n_dia + (M10 + M11 * n_sample)
    r = ((M00 + M01 * n_sample) * n_dia - (M10 + M11 * n_sample)) / denom
    R_tot = float(abs(r) ** 2)
    denom_m = (M00 + M01 * n_dia) * n_dia + (M10 + M11 * n_dia)
    T1 = float(abs(2.0 * n_dia / denom_m) ** 2)
    od_free = -math.log10(max(T1 ** 2, 1e-300))
    return R_tot, od_free, float(wp_eV[-1])


def run_suite_4(fit_99):
    print("\n" + "=" * 78)
    print("SUITE 4: THEOREM 4 - METALLIZED SKIN & PARAMETER-DEPENDENT OPTICAL PINCH-OFF")
    print("=" * 78)

    # 4a. Exact Pauli-blocked indirect JDOS formula check
    max_pauli_err = 0.0
    for E, D in [(0.01, 0.2), (0.3, 0.2), (1.0, 0.2), (0.5, 0.001), (0.5, 0.0)]:
        num, _ = integrate.quad(lambda t: math.sqrt(0.5 * D + E * t) * math.sqrt(0.5 * D + E * (1.0 - t)), 0.0, 1.0)
        num_norm = (8.0 / math.pi) * E * num
        ana = float(alpha_pauli_vec(E, np.array([-D]), C_cm=1.0, alpha_max=1e9)[0])
        max_pauli_err = max(max_pauli_err, abs(num_norm - ana) / (ana + 1e-30))
    print(f"  [Exact Pauli-blocked indirect JDOS check] max rel error vs quad = {max_pauli_err:.2e}")
    assert max_pauli_err < 1e-9

    # Circular waveguide cutoff for toroidal DAC gasket hole d_hole = 5 um (n_dia = 2.41)
    E_cut_5um = HC_EVUM * 1.84118378 / (math.pi * 5.0 * 2.41)
    print(f"  [Waveguide diffraction cutoff] d_hole=5 um, n_dia=2.41 -> TE11 E_cut = {E_cut_5um:.4f} eV "
          f"(lambda_c = {HC_EVUM/E_cut_5um:.1f} um)")

    # 4b. Cubic-plateau metallized skin depth under Hilberer linear-in-rho P_close = 555.18 GPa (a = 12 um)
    Eg_H26 = lambda r: 5.47 - 2.896854233962333 * (r - 3.517)
    Pclose_H26 = Ps_from_rho(3.517 + 5.47 / 2.896854233962333, 0.6)
    print(f"  [Cubic-plateau metallized skin z_met(Ps, a=12 um), P_close={Pclose_H26:.2f} GPa]")
    for Ps in [556.0, 560.0, 565.0, 577.0, 600.0, 640.0]:
        zm = z_met_exact(Ps, Pclose_H26, 12.0)
        Delta0 = -Eg_H26(rho_from_Ps(Ps, 0.6))
        print(f"    Ps={Ps:5.1f} GPa: z_met={zm:.3f} um, Delta_0={Delta0:.4f} eV")
    assert abs(z_met_exact(577.0, Pclose_H26, 12.0) - 4.276) < 0.01

    # 4c. Double-sided optical pinch-off (min_{E in [0.05, 1.80] eV} OD_tot(E) = 1.0 and 2.0)
    E_grid = np.geomspace(0.05, 1.80, 120)

    def make_min_od(Pclose, Eg_fn, C_cm, m_red, m_opt, g_sc):
        Eg_tab = Eg_fn(_RHO_TAB)
        if np.any(np.diff(Eg_tab) >= 0.0):
            Eg_tab = None

        def min_od(Ps):
            best = 1e9
            best_e = 0.0
            for e in E_grid:
                od_i = exact_A_w(e, Ps, 12.0, Eg_fn, C_cm, 3500.0, pauli=True, Eg_tab=Eg_tab)
                _, od_f, _ = abeles_skin_eval(e, Ps, Pclose, 12.0, Eg_fn, m_red, m_opt, g_sc)
                if od_i + od_f < best:
                    best = od_i + od_f
                    best_e = e
            return best, best_e

        return min_od

    configs = [
        ("Nominal (m_red=0.45, m_opt=0.25, g=0.20)", 0.45, 0.25, 0.20),
        ("Clean   (m_red=0.45, m_opt=0.25, g=0.05)", 0.45, 0.25, 0.05),
        ("Weak    (m_red=0.25, m_opt=0.50, g=0.50)", 0.25, 0.50, 0.50),
    ]
    print(f"  [Parameter-Dependent Pinch-Off under Hilberer P_close={Pclose_H26:.2f} GPa, a=12 um, E in [0.05, 1.80] eV]")
    for lbl, mr, mo, gs in configs:
        min_od_fn = make_min_od(Pclose_H26, Eg_H26, 5000.0, mr, mo, gs)
        p_od1 = optimize.brentq(lambda P: min_od_fn(P)[0] - 1.0, Pclose_H26 + 0.5, Pclose_H26 + 110.0, xtol=0.02)
        p_od2 = optimize.brentq(lambda P: min_od_fn(P)[0] - 2.0, Pclose_H26 + 0.5, Pclose_H26 + 110.0, xtol=0.02)
        od577, e577 = min_od_fn(577.0)
        od600, e600 = min_od_fn(600.0)
        status_577 = "CLOSED (>=2)" if od577 >= 2.0 else "OPEN (<2)"
        print(f"    {lbl:42s}: P(OD=1)={p_od1:6.2f} | P_pinch(OD=2)={p_od2:6.2f} (+{p_od2-Pclose_H26:5.2f}) | "
              f"minOD(577)={od577:.2f}@{e577:.2f}eV [{status_577}] | minOD(600)={od600:.2f}@{e600:.2f}eV")
        if lbl.startswith("Nominal"):
            assert od577 > 2.0 and p_od2 < 577.0 and od600 > 2.0
        else:
            assert od577 < 2.0 and p_od2 > 577.0 and od600 > 2.0

    # Reflectance contrast across ALL THREE parameter sets at 577 and 600 GPa
    print("  [Reflectance Contrast at 577 & 600 GPa across ALL 3 Skin Parameter Sets (skin-only & with interband)]")
    Eg_tab_H26 = Eg_H26(_RHO_TAB)
    for lbl, mr, mo, gs in configs:
        short = lbl.split()[0]
        for Ps in [577.0, 600.0]:
            parts = []
            for e, tag in [(0.122, "0.122eV(2D)"), (0.30, "0.30eV"), (0.653, "0.653eV(1.9um)")]:
                n_mh = np.sqrt(1.0 - (22.6 ** 2) / (e * (e + 1.0j)))
                if np.imag(n_mh) < 0:
                    n_mh = -n_mh
                R_d, od_f, _ = abeles_skin_eval(e, Ps, Pclose_H26, 12.0, Eg_H26, mr, mo, gs, 2.41, 1.6 + 0j)
                R_m, _, _ = abeles_skin_eval(e, Ps, Pclose_H26, 12.0, Eg_H26, mr, mo, gs, 2.41, n_mh)
                od_i = exact_A_w(e, Ps, 12.0, Eg_H26, 5000.0, 3500.0, pauli=True, Eg_tab=Eg_tab_H26)
                dR_full = (R_m - R_d) * (10.0 ** (-od_i))
                parts.append(f"{tag}: OD={od_f+od_i:.2f}, dR_skin={R_m-R_d:+.3f}, dR_tot={dR_full:+.3f}")
            print(f"    {short:7s} Ps={Ps:5.1f} | " + " | ".join(parts))

    # 4d. Universal pinch-off overshoot check under curved joint-N=99 models M2 (Hencky FREE_C) & M5 (Quad FIXED_C5000)
    print("  [Universal Pinch-Off Overshoot Across Curved Models (Nominal skin, a=12 um)]")
    for mode, mkey in [("FREE_C", "M2: Hencky ln(rho/rho0)"), ("FIXED_C5000", "M5: Quadratic rho")]:
        info = fit_99[mode][mkey]
        par_eg = info["par_eg"]
        C_val = info["Cs"][0]
        mfn = info["fn"]
        efn = lambda r, _mfn=mfn, _par=par_eg: _mfn(r, _par)
        Pc = info["P_close"]
        min_od_fn = make_min_od(Pc, efn, C_val, 0.45, 0.25, 0.20)
        Pp = optimize.brentq(lambda P: min_od_fn(P)[0] - 2.0, Pc + 1.0, Pc + 110.0, xtol=0.05)
        print(f"    {mkey:26s} ({mode:11s}): P_close={Pc:6.1f} GPa -> P_pinch={Pp:6.1f} GPa (overshoot +{Pp-Pc:.1f} GPa)")
        assert 15.0 < (Pp - Pc) < 45.0


# ==============================================================================
# SUITE 5: RESULT 5 - PRESSURE-SCALE CROSS-CALIBRATION, QMC+SSCHA & BIFURCATION
# ==============================================================================
def run_suite_5(data):
    print("\n" + "=" * 78)
    print("SUITE 5: RESULT 5 - PRESSURE-SCALE CROSS-CALIBRATION, QMC+SSCHA & BIFURCATION")
    print("=" * 78)

    def P_AK06(nu):
        x = (nu - 1334.0) / 1334.0
        return 547.0 * x * (1.0 + 0.5 * (3.75 - 1.0) * x)

    def P_Eremets23(nu):
        x = (nu - 1332.5) / 1332.5
        return 517.0 * x + 764.0 * (x ** 2)

    def P_Hilberer26(nu):
        x = (nu - 1334.0) / 1334.0
        return 575.0 * x + 661.25 * (x ** 2)

    def nu_from_AK06(P_ak):
        return optimize.brentq(lambda nu: P_AK06(nu) - P_ak, 1334.0, 2600.0)

    nus_350 = np.linspace(1888.0, 2055.0, 100)
    nus_415 = np.linspace(1963.0, 2055.0, 100)
    max_diff_350 = float(np.max(np.abs(P_Eremets23(nus_350) - P_Hilberer26(nus_350))))
    max_diff_415 = float(np.max(np.abs(P_Eremets23(nus_415) - P_Hilberer26(nus_415))))
    print(f"  [Scale agreement Eremets 2023 vs Hilberer 2026]: "
          f"350-505 GPa max |dP| = {max_diff_350:.2f} GPa; 415-505 GPa max |dP| = {max_diff_415:.2f} GPa")
    assert max_diff_350 < 4.7 and max_diff_415 < 2.6

    landmarks = [
        ("Eremets 2019 H2 semimetal (360 AK06)", nu_from_AK06(360.0)),
        ("Loubeyre 2020 H2 gap closure (425 AK06)", nu_from_AK06(425.0)),
        ("Eremets 2019 H2 max (440 AK06)", nu_from_AK06(440.0)),
        ("Loubeyre 2022 D2 gap closure (460 AK06)", nu_from_AK06(460.0)),
        ("DS 2017 Eremets-reinterpreted step (1885 cm^-1)", 1885.0),
        ("DS 2017 Eremets-reinterpreted step (1910 cm^-1)", 1910.0),
        ("DS 2017 claimed Raman edge (2034 cm^-1)", 2034.0),
        ("DS 2017 Eremets mid-step (2054 cm^-1)", 2054.0),
    ]
    print("  [Unified Pressure-Scale Cross-Calibration Table]")
    print(f"    {'Landmark':48s} | {'nu(cm^-1)':>9s} | {'AK06':>7s} | {'Erem23':>7s} | {'Hilb26':>7s}")
    for lbl, nu in landmarks:
        print(f"    {lbl:48s} | {nu:9.1f} | {P_AK06(nu):7.1f} | {P_Eremets23(nu):7.1f} | {P_Hilberer26(nu):7.1f}")

    mon = data["monacelli2023"]
    H_cen, H_sig, _, H_d = mon["published_H_VI_atom_GPa"]
    D_cen, D_sig, _, D_d = mon["published_D_VI_atom_GPa"]
    H_lo, H_hi = H_cen - 15.0, H_d + H_sig
    D_lo, D_hi = D_cen - D_sig, D_d + D_sig
    print("  [Audited QMC+SSCHA Molecular-to-Atomic Transition Intervals (Monacelli 2023)]")
    print(f"    Raw .dat crossing H (Cs-IV vs C2/c): {mon['H_CsIV_vs_C2c'][0]:.1f} GPa (slope {mon['H_CsIV_vs_C2c'][1]:.4f} meV/H/GPa)")
    print(f"    Raw .dat crossing D (Cs-IV vs C2/c): {mon['D_CsIV_vs_C2c'][0]:.1f} GPa (slope {mon['D_CsIV_vs_C2c'][1]:.4f} meV/D/GPa)")
    print(f"    H audited interval: [{H_lo:.0f}, {H_hi:.0f}] GPa (central {H_cen:.0f} +/- {H_sig:.0f}, D-centroid {H_d:.0f}, FN shift +{mon['FN_nodal_shift_GPa']:.0f} GPa)")
    print(f"    D audited interval: [{D_lo:.0f}, {D_hi:.0f}] GPa (central {D_cen:.0f} +/- {D_sig:.0f}, D-centroid {D_d:.0f}, FN shift +{mon['FN_nodal_shift_GPa']:.0f} GPa)")
    P_D2_L22 = P_Hilberer26(nu_from_AK06(460.0))
    assert P_D2_L22 > 450.0 and H_lo > 550.0 and D_lo > 620.0
    print(f"    [Experimental lower bound] Loubeyre 2022 D2 molecular up to {P_D2_L22:.1f} GPa (Hilb26) -> rules out Azadi 2014 (374/390 GPa) by >60 GPa")


def main():
    t0 = time.perf_counter()
    data, spectra, json_sha, npz_sha, json_path, npz_path = load_verified_data()
    print("=" * 78)
    print("PC-000497 REVISED VERIFICATION SUITE (OFFLINE, ZERO HAND-TYPED R^2)")
    print(f"Tables JSON : {json_path} (SHA-256 {json_sha[:16]}...)")
    print(f"Spectra NPZ : {npz_path} (SHA-256 {npz_sha[:16]}...)")
    print("=" * 78)

    run_suite_1(spectra)
    fit_99, _ = run_suite_2(data)
    run_suite_3(data, spectra)
    run_suite_4(fit_99)
    run_suite_5(data)

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s")
    print("=" * 78)
    assert elapsed < 120.0, f"Runtime exceeded 120 s: {elapsed:.2f} s"


if __name__ == "__main__":
    main()
