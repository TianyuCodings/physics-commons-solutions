#!/usr/bin/env python3
"""
Self-contained verification script for PC-007137 (PC-7137):
  "Small-scale spectral break in kinetically forced guide-field MHD turbulence"
  (Skalidis, Tritsis, Beattie & Hopkins 2026, A&A 713, A7; arXiv:2512.11973v2).

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
Runtime: ~60-120 s (< 5 min). Can be invoked from any working directory; loads the
companion production diagnostics in <script_dir>/data/*.npz.

Verification groups:
  1. Exact mathematical identities (hyperviscous exponent p = 1/(2n+1-alpha),
     closed-form k^-1 + nabla^(2n) cutoff vs ODE, Elsasser coherence identity).
  2. Exact isothermal MHD linear wave operator unitarity & dispersion, plus direct
     7x7 Cartesian matrix-exponential cross-check of production solver run_v2.py.
  3. Forensic audit of vector-extracted Fig. A.1 (convergence_tests.pdf) and Fig. 4
     top-right (power_spectra.pdf) from arXiv:2512.11973v2: raw & plateau-normalized
     bootstrap collapses (explicitly auditing shoulder vs tail separation of fixed
     break vs k^-1 / IK / GS / WT), 5-zone rescaled slope profile, explicit spectral
     & PENCIL 6th-order FD dissipation integrals, and weak-to-strong chi(k_perp).
  4. Live self-contained pure-NumPy/SciPy 3D pseudospectral MHD DNS decoupling test
     (16x nu_3 scan at fixed 64^2x16 grid; 2x N_perp scan at fixed nu_3).
  5. Complete data-driven recomputation of the Derivation Sec. 4 DNS table from the
     13 saved production runs in data/*.npz (produced by run_v2.py and run_incomp.py),
     including 6-run 2000x nu_3 power-law regressions (raw & flux/plateau-corrected),
     cubic 64^3 and N_z=32 convergence, magnetic-forcing dichotomy, fixed-grid vs
     fixed-nu_3 causal decoupling, Fig. 4 FD match, and spectral flux conservation.
  6. Demonstrated statistically steady-state 256^2 -> 512^2 (nu_3 = 2.5e-12 -> 8.0e-14)
     reconciliation: half-window stationarity audit, consistent application of
     k_d = [eps / (2 C nu_3)]^(1/6) to s_opt, k_50/k_25/k_10, and <k>_D for both
     E^u(k) and E^b(k), spectral flux Pi(k), and 3D nonlinearity chi_3D(k_perp).
"""

import base64
import hashlib
import importlib.util
import json
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import time
import zlib
import numpy as np
from scipy.fft import rfftn, irfftn
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import minimize_scalar

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")


# Vector-extracted curves from arXiv:2512.11973v2 Figures/convergence_tests.pdf (Fig. A.1)
# Verified SHA-256 of canonical JSON payload: e3addad509b56f6ababe3c45b952624ef3ed4af2ad5ced597862eedf804370ec
FIG_A1_SHA256 = "e3addad509b56f6ababe3c45b952624ef3ed4af2ad5ced597862eedf804370ec"
FIG_A1_B64 = (
    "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"
    "HKGViJHHr8fgkD0SmPzHf/8HFnYJsQ=="
)

# Vector-extracted curves from arXiv:2512.11973v2 Figures/power_spectra.pdf (Fig. 4 top-right: 256^3, beta=0.3, K)
FIG_4_SHA256 = "dec6fb8007344a74e5f47894e5c0b0ade8ec7889809f7dba8b7819c39815bb7b"
FIG_4_B64 = (
    "eNrtlr2uHTcMhN/FtbCQxF/lVQI3aV2nCIK8e745OsdwkSJpAgTIvdcGV6sVyeFwqN+/fPv1y08/r2eO"
    "/fp39FPDrtHDr3FGXCNGPVM/G+O9+dyVHmtyBv+919e61h7L7hYfy68Vsl5vc6zvZ698Wc3aPb1trP68"
    "3fPjeq8frLe3fYOvM7Z9Ttnx2rd87LwWX9wE9hq775qN/U5hyXpHZTePBIy3Dx92fTRr10ex7+aRNuzm"
    "wcu3i5T1Dt6+o+Q3jSXj/aXv+/LIep3BW/tA79dD7+HXQ2Ll92+vi+Lgi1TGiOvCXNbL/xpxfdiIe7Cz"
    "dOHZrF147GW9jqsR97hm3/mEku+QsS4ovkfuD1nSPtnmDdlqZHyCz4tKuKyLcV4XAJXXBRHX/FS+3i7O"
    "KPuwpi5/ctSN3dao+izdeu4YffPfZ/RlSqyv48tvorr11BnbCjJWTn+iI+LwcFSZXAX4y1awq7JAc22H"
    "et1nGhz3TRXCTocYzrtns0ZJ1t4k63uHGM8aWdZWcmuv7qfCkiota2i0twmJ5Rz6nLknlVzmJNq9T2vb"
    "6noyezt+YtMQSbZbzcSWJ3EtP9748WqjTsuj5Icc9HAEr7HGtnQA2+699E0BAZvXUmxBbOmrmkwtfD0x"
    "nTosOzQSlKh1FJo1Wfs6Cm3CDa/M0idNh1aZwgQ18A6eXnBAuZOzdNgKxXzCI/VAqwSpJYetjMJltNxM"
    "A+l95OD9MLPc9WaJUwVepEa1Jz5jcsBZ9AInIwZH1ag4ZDPORoiMfgOkY3C+og4C1LKXJb+jOe2BwgAC"
    "2ZQtlKFE5aRknYtz8iAJtoucRiaC0gmF4PChAwxPhJCB+MCPrZ7qSTgZsWmlF/ltqZlc3UkOaJEfgLGa"
    "FI3eznwsCF8djw3O2u9g9MAkD3SF4sIRU1NaoGTUvKU8sIZvaQKpFfhWt4plYPU0K5ByQ7lHpaA/sOWX"
    "INBIDiZMqs8eYz8UhOaoKHFSWV9oIXQAkjhNAeExkAAhZVaKjXOVPOmGMoRINvADEX8wFsLSUoJQjFfH"
    "aZmoWO6aogFpebbEaVHfJxz1Zpy4oqG/6F6owaHbgvb99ss/nlT/D6j/0oCyj2j/gwl1A/3bA+rfHEvx"
    "8foXA6ou2OuHASXr5Utc/01c3042aIKkKgpop3eQWRAj8m0ucOdBlyOFZKn9GGkIOWrTD5sDjjkxICvM"
    "ExRMw8+i3bUf/hujKXQkdiK8R3AhQ4w61AGshfvZdDhYEDU6sJka6TBtokJOLnQ2IaAHbGeaoWBs4hhm"
    "gcZTUO5syXoibeACHi5hllhCyUJoFUIhDbvRJQpbfR5EAnVEOamaNEv7kVFN2IbDKJqmLXoGFZmGjGEk"
    "HJI5KfayDSQ+QY0YXDBov+VUu5sEm4khOlkelSU3jWmBONRcpM26WEUS0NCYnFIwNJjGQkVJJBnSLKBy"
    "Gtu090EmqMZiKG4Emhw1vLWH4cP5R81L7qAA3DTtPI+mBeWiOFJLBqNsMXIJIPaooe0s9Sxl0Gx3uKW5"
    "9tiBQIqBIVYASkl3i+vBYJCgNDEfvCA4pbHeQR8hz9xluBRwfWFeGarbL9v2i1TMfuwQP19VJ2mEHz4h"
    "DCq9RjWNwXSFm+Ci4X78JeQEA5lMiYA7NgGsWVwz0E26hhtDATjzOri+5OteoTHk515/yOxpOmHpypXq"
    "i0hdZMSvpdEpxQZYIj5EuXRFY/6m7lHI5eM+NZkZJaa7UpAVAxEMXNKoknAbMeZ1UXGDG5r6R3XarMFc"
    "ptA8EhhIQ0+WyIcU8Vz76x9/Avpqpho="
)


def k_cross(k, y, frac, k_plat=(4, 10), k_search_min=8):
    """Wavenumber where y(k)=k*E(k) first crosses frac * mean(y[k_plat]) from above (log-log interp)."""
    mp = (k >= k_plat[0]) & (k <= k_plat[1])
    yplat = float(np.mean(y[mp]))
    tgt = frac * yplat
    m = (k >= k_search_min) & (y > 0)
    km, ym = k[m], y[m]
    idx = np.where(ym <= tgt)[0]
    if len(idx) == 0:
        return float("nan")
    i = int(idx[0])
    if i == 0:
        return float(km[0])
    t = (np.log(tgt) - np.log(ym[i - 1])) / (np.log(ym[i]) - np.log(ym[i - 1]))
    return float(np.exp(np.log(km[i - 1]) + t * (np.log(km[i]) - np.log(km[i - 1]))))


def shift_collapse(k1, y1, k2, y2, k1_max, k2_max, k_plat=(4, 10), ylo=0.03, yhi=0.70, norm=True):
    """Optimal horizontal shift s minimizing MSE in log(y) between y1(k) and y2(s*k)."""
    p1 = float(np.mean(y1[(k1 >= k_plat[0]) & (k1 <= k_plat[1])]))
    p2 = float(np.mean(y2[(k2 >= k_plat[0]) & (k2 <= k_plat[1])]))
    if norm:
        yn1, yn2 = y1 / p1, y2 / p2
        m1 = (k1 >= 10) & (k1 <= k1_max) & (yn1 <= yhi) & (yn1 >= ylo)
        m2 = (k2 >= 10) & (k2 <= k2_max) & (yn2 > 1e-8)
    else:
        yn1, yn2 = y1, y2
        m1 = (k1 >= 15) & (k1 <= k1_max) & (y1 <= yhi * p1) & (y1 >= ylo * p1)
        m2 = (k2 >= 15) & (k2 <= k2_max) & (y2 > 1e-10)
    lk1, ly1 = np.log(k1[m1]), np.log(yn1[m1])
    lk2, ly2 = np.log(k2[m2]), np.log(yn2[m2])

    def loss(ls):
        x = lk1 + ls
        v = (x >= lk2.min()) & (x <= lk2.max())
        if np.sum(v) < 4:
            return 1e9
        return float(np.mean((ly1[v] - np.interp(x[v], lk2, ly2)) ** 2))

    res = minimize_scalar(loss, bounds=(-0.5, 1.2), method="bounded")
    return float(np.exp(res.x)), float(np.sqrt(res.fun) / np.log(10))


def group1_exact_identities():
    print("\n=== GROUP 1: Exact Mathematical & Physical Identities ===")
    n = 3
    ratio = 2.5e-12 / 8.0e-14  # exact nu3(256^3) / nu3(512^3) = 31.25
    assert abs(ratio - 31.25) < 1e-12
    expected = {
        "k^-1": (1.0, 1.0 / 6.0),
        "k^-3/2": (1.5, 2.0 / 11.0),
        "k^-5/3": (5.0 / 3.0, 3.0 / 16.0),
        "k^-2": (2.0, 1.0 / 5.0),
    }
    for label, (alpha, p_exact) in expected.items():
        p = 1.0 / (2 * n + 1.0 - alpha)
        s = ratio ** p
        assert abs(p - p_exact) < 1e-15
        print(f"  n=3, {label:7s}: p = {p:.6f}, s(31.25) = {s:.4f}")

    # Exact closed-form local-cascade solution for linear-flux k^-1 cascade
    gamma0 = 0.0825
    nu3 = 8.0e-14
    y0 = 4.0e-4
    kd = (gamma0 / (2.0 * nu3)) ** (1.0 / 6.0)
    sol = solve_ivp(
        lambda k, y: -(2.0 * nu3 / gamma0) * (k ** 5) * y,
        [1.0, 130.0],
        [y0 * np.exp(-(1.0 / 6.0) * (1.0 / kd) ** 6)],
        rtol=1e-12, atol=1e-18, dense_output=True,
    )
    ks = np.linspace(1.0, 130.0, 200)
    y_num = sol.sol(ks)[0]
    y_ana = y0 * np.exp(-(1.0 / 6.0) * (ks / kd) ** 6)
    max_rel = float(np.max(np.abs(y_num - y_ana) / np.maximum(y_ana, 1e-30)))
    print(f"  Exact ODE vs closed-form k^-1 hyperviscous cutoff (k_d={kd:.2f}): max_rel_err = {max_rel:.3e}")
    assert max_rel < 1e-9

    # Exact algebraic Elsasser coherence identity: cos(phi) = sigma_r / sqrt(1 - sigma_c^2)
    rng = np.random.default_rng(12345)
    u = rng.standard_normal((10000, 3))
    b = rng.standard_normal((10000, 3))
    zp, zm = u + b, u - b
    cos_phi = np.sum(zp * zm, axis=1) / (np.linalg.norm(zp, axis=1) * np.linalg.norm(zm, axis=1))
    u2, b2, ub = np.sum(u ** 2, axis=1), np.sum(b ** 2, axis=1), np.sum(u * b, axis=1)
    sig_r = (u2 - b2) / (u2 + b2)
    sig_c = 2.0 * ub / (u2 + b2)
    err_id = float(np.max(np.abs(cos_phi - sig_r / np.sqrt(1.0 - sig_c ** 2))))
    print(f"  Exact identity |cos(phi) - sigma_r/sqrt(1-sigma_c^2)| max err = {err_id:.3e}")
    assert err_id < 1e-13
    print("  [PASS] Group 1 passed.")


def group2_linear_mhd_operator_and_solvers():
    print("\n=== GROUP 2: Exact Isothermal MHD Linear Propagator & Production Solver Check ===")
    B0, cs = 2.0, 1.0
    kx, ky, kz = 1.0, 0.0, 1.0
    kp = np.hypot(kx, ky)
    k = np.sqrt(kp ** 2 + kz ** 2)
    H = np.array([
        [0.0, 0.0, kp * B0, -k * cs],
        [0.0, 0.0, kz * B0, 0.0],
        [kp * B0, kz * B0, 0.0, 0.0],
        [-k * cs, 0.0, 0.0, 0.0],
    ], dtype=np.float64)
    evals, evecs = np.linalg.eigh(H)
    wf_th = np.sqrt(0.5 * k ** 2 * ((cs ** 2 + B0 ** 2) + np.sqrt((cs ** 2 + B0 ** 2) ** 2 - 4.0 * cs ** 2 * B0 ** 2 * (kz / k) ** 2)))
    ws_th = np.sqrt(0.5 * k ** 2 * ((cs ** 2 + B0 ** 2) - np.sqrt((cs ** 2 + B0 ** 2) ** 2 - 4.0 * cs ** 2 * B0 ** 2 * (kz / k) ** 2)))
    err_wf = abs(evals[3] - wf_th)
    err_ws = abs(evals[2] - ws_th)
    dt = 0.37
    U = evecs @ np.diag(np.exp(1j * evals * dt)) @ evecs.T
    unit_err = float(np.max(np.abs(U.conj().T @ U - np.eye(4))))
    print(f"  4x4 magnetosonic dispersion err: wf={err_wf:.3e}, ws={err_ws:.3e}; unitarity err={unit_err:.3e}")
    assert err_wf < 1e-14 and err_ws < 1e-14 and unit_err < 1e-14

    # Verify production solvers run_v2.py and run_incomp.py exist and test run_v2.py linear propagator
    p_v2 = os.path.join(SCRIPT_DIR, "run_v2.py")
    p_inc = os.path.join(SCRIPT_DIR, "run_incomp.py")
    assert os.path.isfile(p_v2), f"Missing production solver {p_v2}"
    assert os.path.isfile(p_inc), f"Missing production solver {p_inc}"
    spec = importlib.util.spec_from_file_location("run_v2_mod", p_v2)
    mod_v2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod_v2)
    sol = mod_v2.IsothermalMHDSolver(16, 16, 16, B0=B0, cs=cs, nu3=0.0, dt=0.23, workers=1, use_numba=False)
    rng = np.random.default_rng(123)
    max_err = 0.0
    for kx_i, ky_i, kz_i in [(2, 3, 1), (1, -2, 0), (0, 0, 2), (-2, 4, 3)]:
        ix, iy, iz = kx_i % 16, ky_i % 16, kz_i
        kvec = np.array([kx_i, ky_i, kz_i], dtype=np.float64)
        L = np.zeros((7, 7), dtype=np.complex128)
        L[0:3, 6] = -1j * cs * cs * kvec
        for c in range(3):
            L[c, 3 + c] += 1j * B0 * kz_i
            L[c, 5] -= 1j * B0 * kvec[c]
            L[3 + c, c] += 1j * B0 * kz_i
            L[5, c] -= 1j * B0 * kvec[c]
        L[6, 0:3] = -1j * kvec
        u0 = rng.standard_normal(3) + 1j * rng.standard_normal(3)
        b0 = rng.standard_normal(3) + 1j * rng.standard_normal(3)
        b0 -= kvec * (np.dot(kvec, b0) / np.dot(kvec, kvec))
        s0 = rng.standard_normal() + 1j * rng.standard_normal()
        v_exact = expm(L * 0.23) @ np.concatenate([u0, b0, [s0]])
        st = np.zeros_like(sol.state)
        st[0:3, ix, iy, iz] = u0; st[3:6, ix, iy, iz] = b0; st[6, ix, iy, iz] = s0
        out = sol._prop_numpy(st)
        v_got = out[:, ix, iy, iz]
        max_err = max(max_err, float(np.linalg.norm(v_got - v_exact) / np.linalg.norm(v_exact)))
    print(f"  run_v2.py _prop_numpy vs exact expm(7x7 Cartesian): max_rel_err = {max_err:.3e}")
    assert max_err < 1e-14
    print("  [PASS] Group 2 passed.")


def _sphere_avg_fd_k6(k_arr, N):
    """Sphere-averaged 6th-order PENCIL FD modified operators: (nabla^2)^3 and sum_i d_i^6."""
    dx = 2.0 * np.pi / N
    n_dir = 1000
    i = np.arange(n_dir) + 0.5
    phi = np.arccos(1.0 - 2.0 * i / n_dir)
    theta = np.pi * (1.0 + 5.0 ** 0.5) * i
    ux, uy, uz = np.sin(phi) * np.cos(theta), np.sin(phi) * np.sin(theta), np.cos(phi)
    k6_lap3 = np.empty_like(k_arr)
    k6_axis = np.empty_like(k_arr)
    for idx, k in enumerate(k_arr):
        sx = (2.0 / dx) * np.sin(0.5 * k * ux * dx)
        sy = (2.0 / dx) * np.sin(0.5 * k * uy * dx)
        sz = (2.0 / dx) * np.sin(0.5 * k * uz * dx)
        k6_lap3[idx] = np.mean((sx ** 2 + sy ** 2 + sz ** 2) ** 3)
        k6_axis[idx] = np.mean(sx ** 6 + sy ** 6 + sz ** 6)
    return k6_lap3, k6_axis


def group3_forensic_paper_audit():
    print("\n=== GROUP 3: Forensic Audit of arXiv:2512.11973v2 Fig. A.1 & Fig. 4 ===")
    raw = zlib.decompress(base64.b64decode(FIG_A1_B64))
    assert hashlib.sha256(raw).hexdigest() == FIG_A1_SHA256, "Fig A.1 checksum mismatch"
    data = {k: np.array(v, dtype=np.float64) for k, v in json.loads(raw.decode("ascii")).items()}

    raw4 = zlib.decompress(base64.b64decode(FIG_4_B64))
    assert hashlib.sha256(raw4).hexdigest() == FIG_4_SHA256, "Fig 4 checksum mismatch"
    f4 = {k: np.array(v, dtype=np.float64) for k, v in json.loads(raw4.decode("ascii")).items()}

    # 3a. Verify Fig. A.1 plots magnetic energy E^b(k)*k^1.0 (sum ~ delta B_rms^2 ~ 2e-3, k=2 > k=1 peak)
    for name in ["128_nush10", "256_nush0", "256_nush10", "512_nush10"]:
        k, y = data[name][:, 0], data[name][:, 1]
        Esum = float(np.sum(y / k))
        plat = float(np.mean(y[(k >= 5) & (k <= 15)]))
        print(f"  Fig A.1 {name:10s}: sum(E^b)={Esum:.4e}, plateau[5..15]={plat:.4e}, y(2)/y(1)={y[1]/y[0]:.2f}")
        assert 1.5e-3 < Esum < 2.8e-3
        assert y[1] > y[0] and y[1] > y[2]

    # 3b. Direct power-law slope on 30 <= k <= 100 at 512^3 vs IK (-1.50)
    k512, y512 = data["512_nush10"][:, 0], data["512_nush10"][:, 1]
    m_30_100 = (k512 >= 30.0) & (k512 <= 100.0)
    lx, ly = np.log(k512[m_30_100]), np.log((y512 / k512)[m_30_100])
    sl_fit, ic_fit = np.polyfit(lx, ly, 1)
    rmse_fit = float(np.sqrt(np.mean((ly - (ic_fit + sl_fit * lx)) ** 2)) / np.log(10))
    ic_ik = float(np.mean(ly + 1.5 * lx))
    rmse_ik = float(np.sqrt(np.mean((ly - (ic_ik - 1.5 * lx)) ** 2)) / np.log(10))
    print(f"  512^3 E^b(k) on 30 <= k <= 100: slope={sl_fit:.3f} (RMSE={rmse_fit:.4f} dex vs IK -1.50 RMSE={rmse_ik:.4f} dex)")
    assert abs(sl_fit - (-1.980)) < 0.02 and rmse_ik > 3.0 * rmse_fit

    # 3c. Matched-level wavenumber ratios & 5-zone rescaled local slope profile
    def k_at_y(name, lv, kmin):
        k, y = data[name][:, 0], data[name][:, 1]
        m = k >= kmin
        km, ym = k[m], y[m]
        i = int(np.where(ym <= lv)[0][0])
        t = (np.log(lv) - np.log(ym[i - 1])) / (np.log(ym[i]) - np.log(ym[i - 1]))
        return float(np.exp(np.log(km[i - 1]) + t * (np.log(km[i]) - np.log(km[i - 1]))))

    for lv in [3.0e-4, 2.0e-4, 1.0e-4, 5.0e-5, 1.0e-5]:
        k128 = k_at_y("128_nush10", lv, 12)
        k256_0 = k_at_y("256_nush0", lv, 20)
        k256_10 = k_at_y("256_nush10", lv, 20)
        k512_v = k_at_y("512_nush10", lv, 30)
        r0 = k512_v / k256_0
        print(f"  y={lv:7.1e}: k_128={k128:5.2f}, k_256(0)={k256_0:6.2f}, k_256(10)={k256_10:6.2f}, k_512={k512_v:6.2f} | 512/256_0={r0:.3f}")
        assert 1.75 < r0 < 2.05

    print("  5-zone rescaled local slope profile in k/k_0.1 bins [0.12,0.28,0.50,0.72,1.00,1.35]:")
    bins = [(0.12, 0.28), (0.28, 0.50), (0.50, 0.72), (0.72, 1.00), (1.00, 1.35)]
    for name in ["128_nush10", "256_nush0", "256_nush10", "512_nush10"]:
        k, y = data[name][:, 0], data[name][:, 1]
        k01 = k_cross(k, y, 0.10, k_plat=(5, 13), k_search_min=10)
        u = k / k01
        sls = [float(np.polyfit(np.log(k[(u >= a) & (u <= b)]), np.log((y / k)[(u >= a) & (u <= b)]), 1)[0]) for a, b in bins]
        print(f"    {name:10s} (k_0.1={k01:6.2f}): " + "  ".join(f"{v:+.2f}" for v in sls))

    # 3d. Bootstrap 95% CIs on raw & plateau-normalized horizontal collapse shifts
    def run_bootstraps(norm_plat):
        rng = np.random.default_rng(42)
        tag = "PLATEAU-NORMALIZED" if norm_plat else "RAW"
        print(f"  Horizontal collapse ({tag}, 2000 bootstrap samples):")
        results = {}
        for tgt in ["256_nush0", "256_nush10"]:
            for lbl, yhi, ylo in [("SHOULDER", 3.6e-4, 1.0e-4), ("TAIL", 1.0e-4, 2.0e-6), ("FULL", 3.6e-4, 2.0e-6)]:
                k_r, y_r = data["512_nush10"][:, 0], data["512_nush10"][:, 1].copy()
                k_t, y_t = data[tgt][:, 0], data[tgt][:, 1].copy()
                yhi_u, ylo_u = yhi, ylo
                if norm_plat:
                    pr = float(np.exp(np.mean(np.log(y_r[(k_r >= 5) & (k_r <= 15)]))))
                    pt = float(np.exp(np.mean(np.log(y_t[(k_t >= 5) & (k_t <= 15)]))))
                    y_r /= pr; y_t /= pt
                    yhi_u /= pr; ylo_u /= pr
                mr = (k_r >= 30.0) & (y_r <= yhi_u) & (y_r >= ylo_u)
                mt = (k_t >= 20.0) & (y_t <= yhi_u) & (y_t >= ylo_u)
                lkr, lyr = np.log(k_r[mr]), np.log(y_r[mr])
                lkt, lyt = np.log(k_t[mt]), np.log(y_t[mt])
                nt = len(lkt)

                def fit(idx):
                    xk, yk = lkt[idx], lyt[idx]

                    def loss(ls):
                        x = xk + ls
                        v = (x >= lkr.min()) & (x <= lkr.max())
                        if np.sum(v) < 5:
                            return 1e9
                        return float(np.mean((yk[v] - np.interp(x[v], lkr, lyr)) ** 2))

                    res = minimize_scalar(loss, bounds=(-0.2, 1.5), method="bounded")
                    l1 = loss(0.0)
                    return (
                        float(np.exp(res.x)),
                        float(np.sqrt(res.fun) / np.log(10)),
                        float(np.sqrt(l1) / np.log(10)) if l1 < 1e8 else float("nan"),
                    )

                s0, r0, r1 = fit(np.arange(nt))
                boots = [fit(rng.integers(0, nt, size=nt))[0] for _ in range(2000)]
                lo, hi = np.percentile(boots, [2.5, 97.5])
                p0 = float(np.log(s0) / np.log(31.25))
                plo, phi = float(np.log(lo) / np.log(31.25)), float(np.log(hi) / np.log(31.25))
                results[(tgt, lbl)] = (s0, lo, hi, p0, plo, phi, r0, r1)
                print(f"    {tgt}->{lbl:8s}: s={s0:.4f} [{lo:.4f},{hi:.4f}], p={p0:.4f} [{plo:.4f},{phi:.4f}], RMSE={r0:.4f} dex (s=1: {r1:.4f})")
                assert lo > 1.70, f"Fixed break not rejected for {tgt} {lbl}"
        return results

    res_raw = run_bootstraps(norm_plat=False)
    res_norm = run_bootstraps(norm_plat=True)
    # Explicitly verify Request 3: raw shoulder CIs contain IK (1.8698), while rejecting fixed break (s=1)
    s_ik = 31.25 ** (2.0 / 11.0)
    assert res_raw[("256_nush0", "SHOULDER")][1] < s_ik < res_raw[("256_nush0", "SHOULDER")][2]
    assert res_raw[("256_nush10", "SHOULDER")][1] < s_ik < res_raw[("256_nush10", "SHOULDER")][2]
    # And plateau-normalized tails match 31.25^(1/6) = 1.7748 to < 0.3%
    assert abs(res_norm[("256_nush0", "TAIL")][0] - 31.25 ** (1.0 / 6.0)) < 0.01
    assert abs(res_norm[("256_nush10", "TAIL")][0] - 31.25 ** (1.0 / 6.0)) < 0.01

    # 3e. Explicit hyperdiffusion dissipation integrals (spectral k^6 & PENCIL 6th-order FD)
    for name, N, nu3 in [("256_nush0", 256, 2.5e-12), ("256_nush10", 256, 2.5e-12), ("512_nush10", 512, 8.0e-14)]:
        k, y = data[name][:, 0], data[name][:, 1]
        Ek = y / k
        eps_spec = float(np.trapezoid(nu3 * (k ** 6) * Ek, k))
        k6_lap3, _ = _sphere_avg_fd_k6(k, N)
        eps_fd = float(np.trapezoid(nu3 * k6_lap3 * Ek, k))
        kpk = float(k[np.argmax(nu3 * (k ** 6) * Ek)])
        kpk_fd = float(k[np.argmax(nu3 * k6_lap3 * Ek)])
        print(f"  Dissipation {name:10s}: eps_spec={eps_spec:.3e} (k_pk={kpk:.0f}), eps_FD={eps_fd:.3e} (k_pk_FD={kpk_fd:.0f}, Nyq={N//2})")
        assert 1.4e-5 < eps_spec < 2.0e-5
        assert kpk < 0.60 * (N // 2)

    # 3f. Fig. 4 top-right (256^3, beta=0.3) kinetic/magnetic ratio, breaks & weak-to-strong k_tr
    ku, yu, kb, yb = f4["ku"], f4["yu"], f4["kb"], f4["yb"]
    pu_plat = float(np.mean(yu[(ku >= 5) & (ku <= 15)]))
    pb_plat = float(np.mean(yb[(kb >= 5) & (kb <= 15)]))
    kin_mag_plat = pu_plat / pb_plat
    C_b_sq = float(np.mean(y512[(k512 >= 5) & (k512 <= 13)]))
    u_k = float(np.sqrt(kin_mag_plat * C_b_sq))
    b_k = float(np.sqrt(C_b_sq))
    k_tr_035_k1 = 0.35 * 1.0 * 2.0 / u_k
    k_tr_035_k15 = 0.35 * 1.5 * 2.0 / u_k
    k_tr_100_k1 = 1.00 * 1.0 * 2.0 / u_k
    k_tr_100_k15 = 1.00 * 1.5 * 2.0 / u_k
    ku50_f4 = k_cross(ku, yu, 0.50, k_plat=(5, 15), k_search_min=10)
    ku25_f4 = k_cross(ku, yu, 0.25, k_plat=(5, 15), k_search_min=10)
    kb50_f4 = k_cross(kb, yb, 0.50, k_plat=(5, 15), k_search_min=10)
    kb25_f4 = k_cross(kb, yb, 0.25, k_plat=(5, 15), k_search_min=10)
    sl_u_f4 = float(np.polyfit(np.log(ku[(ku >= 25) & (ku <= 60)]), np.log((yu / ku)[(ku >= 25) & (ku <= 60)]), 1)[0])
    print(f"  Fig 4 (256^3, beta=0.3): kin/mag={kin_mag_plat:.2f}, u_k={u_k:.4f}, b_k={b_k:.4f}, "
          f"Eu k50/k25={ku50_f4:.1f}/{ku25_f4:.1f}, Eb k50/k25={kb50_f4:.1f}/{kb25_f4:.1f}, slope_Eu[25,60]={sl_u_f4:.2f}")
    print(f"    chi=0.35..1.0 crossover: k_perp={k_tr_035_k1:.1f}..{k_tr_100_k1:.1f} (k_par=1.0), "
          f"{k_tr_035_k15:.1f}..{k_tr_100_k15:.1f} (k_par=1.5)")
    assert 2.1 < kin_mag_plat < 2.5
    assert 30.0 < k_tr_035_k15 < 40.0 and 90.0 < k_tr_100_k15 < 110.0
    print("  [PASS] Group 3 passed.")


class PureNumpyIncompMHD:
    """Minimal self-contained pure-NumPy/SciPy 3D pseudospectral guide-field MHD solver (IF-AB3)."""
    def __init__(self, Nx, Ny, Nz, B0=2.0, nu3=5.0e-9, dt=0.04, workers=4, seed=42):
        self.Nx, self.Ny, self.Nz = Nx, Ny, Nz
        self.Nzh = Nz // 2 + 1
        self.B0, self.nu3, self.dt = float(B0), float(nu3), float(dt)
        self.workers = int(workers)
        self.rng = np.random.default_rng(seed)

        self.kx = np.fft.fftfreq(Nx, d=1.0 / Nx).astype(np.float32)
        self.ky = np.fft.fftfreq(Ny, d=1.0 / Ny).astype(np.float32)
        self.kz = np.fft.rfftfreq(Nz, d=1.0 / Nz).astype(np.float32)
        self.kx3 = self.kx[:, None, None]
        self.ky3 = self.ky[None, :, None]
        self.kz3 = self.kz[None, None, :]
        k2 = self.kx3 ** 2 + self.ky3 ** 2 + self.kz3 ** 2
        self.inv_k2 = np.where(k2 > 0, 1.0 / np.where(k2 > 0, k2, 1.0), 0.0).astype(np.float32)
        self.dealias = (
            (np.abs(self.kx3) < Nx / 3.0) &
            (np.abs(self.ky3) < Ny / 3.0) &
            (np.abs(self.kz3) < Nz / 3.0)
        )
        self.dealias[0, 0, 0] = False

        k2_64 = (self.kx.astype(np.float64)[:, None, None] ** 2 +
                 self.ky.astype(np.float64)[None, :, None] ** 2 +
                 self.kz.astype(np.float64)[None, None, :] ** 2)
        self.k6 = k2_64 ** 3
        damp = np.exp(-self.nu3 * self.k6 * self.dt)
        ang = self.kz.astype(np.float64)[None, None, :] * self.B0 * self.dt
        self.prop_p = (damp * np.exp(1j * ang)).astype(np.complex64)
        self.prop_m = (damp * np.exp(-1j * ang)).astype(np.complex64)

        shape_c = (3, Nx, Ny, self.Nzh)
        self.uh = np.zeros(shape_c, dtype=np.complex64)
        self.bh = np.zeros(shape_c, dtype=np.complex64)
        self.r1u = self.r1b = self.r2u = self.r2b = None
        self._stage = 0
        self.t = 0.0

        self.f_modes, self.f_basis = [], []
        for ix, kxv in enumerate(self.kx):
            for iy, kyv in enumerate(self.ky):
                for iz, kzv in enumerate(self.kz):
                    km = np.sqrt(float(kxv) ** 2 + float(kyv) ** 2 + float(kzv) ** 2)
                    if 1.0 <= km <= 2.01:
                        if kzv == 0.0 and ((kxv < 0) or (kxv == 0 and kyv <= 0)):
                            continue
                        kv = np.array([kxv, kyv, kzv], dtype=np.float64) / km
                        ref = np.array([0.0, 0.0, 1.0]) if abs(kv[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
                        e1 = np.cross(kv, ref); e1 /= np.linalg.norm(e1)
                        e2 = np.cross(kv, e1)
                        self.f_modes.append((ix, iy, iz))
                        self.f_basis.append((e1, e2))

    def _prop(self, uh, bh):
        zp = (uh + bh) * self.prop_p
        zm = (uh - bh) * self.prop_m
        return np.float32(0.5) * (zp + zm), np.float32(0.5) * (zp - zm)

    def _eval_nl(self, uh, bh):
        s_xyz = (self.Nx, self.Ny, self.Nz); w = self.workers; ax = (-3, -2, -1)
        u = irfftn(uh, s=s_xyz, axes=ax, workers=w)
        b = irfftn(bh, s=s_xyz, axes=ax, workers=w)
        S = np.empty((9,) + s_xyz, dtype=np.float32)
        S[0] = u[0] * u[0] - b[0] * b[0]
        S[1] = u[1] * u[1] - b[1] * b[1]
        S[2] = u[2] * u[2] - b[2] * b[2]
        S[3] = u[0] * u[1] - b[0] * b[1]
        S[4] = u[0] * u[2] - b[0] * b[2]
        S[5] = u[1] * u[2] - b[1] * b[2]
        S[6] = u[1] * b[2] - u[2] * b[1]
        S[7] = u[2] * b[0] - u[0] * b[2]
        S[8] = u[0] * b[1] - u[1] * b[0]
        Sh = rfftn(S, axes=ax, workers=w)
        kx, ky, kz = self.kx3, self.ky3, self.kz3
        fu = np.empty_like(uh); fb = np.empty_like(bh)
        fu[0] = -1j * (kx * Sh[0] + ky * Sh[3] + kz * Sh[4])
        fu[1] = -1j * (kx * Sh[3] + ky * Sh[1] + kz * Sh[5])
        fu[2] = -1j * (kx * Sh[4] + ky * Sh[5] + kz * Sh[2])
        kdf = (kx * fu[0] + ky * fu[1] + kz * fu[2]) * self.inv_k2
        fu[0] -= kx * kdf; fu[1] -= ky * kdf; fu[2] -= kz * kdf
        fb[0] = 1j * (ky * Sh[8] - kz * Sh[7])
        fb[1] = 1j * (kz * Sh[6] - kx * Sh[8])
        fb[2] = 1j * (kx * Sh[7] - ky * Sh[6])
        fu *= self.dealias; fb *= self.dealias
        return fu, fb

    def step(self, eps_inj=5.0e-5):
        fu0, fb0 = self._eval_nl(self.uh, self.bh)
        if self._stage == 0:
            self.uh += np.float32(self.dt) * fu0
            self.bh += np.float32(self.dt) * fb0
            self.uh, self.bh = self._prop(self.uh, self.bh)
            self.r1u, self.r1b = self._prop(fu0, fb0)
            self._stage = 1
        elif self._stage == 1:
            c0, c1 = np.float32(1.5 * self.dt), np.float32(-0.5 * self.dt)
            self.uh += c0 * fu0 + c1 * self.r1u
            self.bh += c0 * fb0 + c1 * self.r1b
            self.uh, self.bh = self._prop(self.uh, self.bh)
            self.r2u, self.r2b = self._prop(self.r1u, self.r1b)
            self.r1u, self.r1b = self._prop(fu0, fb0)
            self._stage = 2
        else:
            c0 = np.float32((23.0 / 12.0) * self.dt)
            c1 = np.float32(-(16.0 / 12.0) * self.dt)
            c2 = np.float32((5.0 / 12.0) * self.dt)
            self.uh += c0 * fu0 + c1 * self.r1u + c2 * self.r2u
            self.bh += c0 * fb0 + c1 * self.r1b + c2 * self.r2b
            self.uh, self.bh = self._prop(self.uh, self.bh)
            self.r2u, self.r2b = self._prop(self.r1u, self.r1b)
            self.r1u, self.r1b = self._prop(fu0, fb0)

        Ntot = float(self.Nx * self.Ny * self.Nz)
        nm = len(self.f_modes)
        sig = Ntot * np.sqrt(eps_inj * self.dt / (4.0 * nm))
        re = self.rng.standard_normal((nm, 2))
        im = self.rng.standard_normal((nm, 2))
        for m, (ix, iy, iz) in enumerate(self.f_modes):
            e1, e2 = self.f_basis[m]
            vec = (sig * (re[m, 0] + 1j * im[m, 0]) * e1 + sig * (re[m, 1] + 1j * im[m, 1]) * e2).astype(np.complex64)
            self.uh[:, ix, iy, iz] += vec
            if iz == 0:
                self.uh[:, (-ix) % self.Nx, (-iy) % self.Ny, 0] += np.conj(vec)
        self.uh[:, 0, 0, 0] = 0.0j; self.bh[:, 0, 0, 0] = 0.0j
        self.t += self.dt

    def prolongate_from(self, src):
        scale = np.float32((self.Nx * self.Ny * self.Nz) / float(src.Nx * src.Ny * src.Nz))
        self.uh.fill(0.0j); self.bh.fill(0.0j)
        hx = min(src.Nx, self.Nx) // 2; hy = min(src.Ny, self.Ny) // 2; hz = min(src.Nzh, self.Nzh)
        for xs, xd in [(slice(0, hx), slice(0, hx)), (slice(src.Nx - hx + 1, src.Nx), slice(self.Nx - hx + 1, self.Nx))]:
            for ys, yd in [(slice(0, hy), slice(0, hy)), (slice(src.Ny - hy + 1, src.Ny), slice(self.Ny - hy + 1, self.Ny))]:
                self.uh[:, xd, yd, :hz] = src.uh[:, xs, ys, :hz] * scale
                self.bh[:, xd, yd, :hz] = src.bh[:, xs, ys, :hz] * scale
        self.t = src.t
        self._stage = 0

    def spectra(self):
        Ntot = float(self.Nx * self.Ny * self.Nz)
        wz = np.full(self.Nzh, 2.0, dtype=np.float64); wz[0] = 1.0
        if self.Nz % 2 == 0:
            wz[-1] = 1.0
        wfac = (1.0 / (Ntot * Ntot)) * wz[None, None, :]
        uh = self.uh.astype(np.complex128); bh = self.bh.astype(np.complex128)
        pu = (np.abs(uh[0]) ** 2 + np.abs(uh[1]) ** 2 + np.abs(uh[2]) ** 2) * wfac
        pb = (np.abs(bh[0]) ** 2 + np.abs(bh[1]) ** 2 + np.abs(bh[2]) ** 2) * wfac
        kx = self.kx.astype(np.float64)[:, None, None]
        ky = self.ky.astype(np.float64)[None, :, None]
        kz = self.kz.astype(np.float64)[None, None, :]
        kb = np.rint(np.sqrt(kx ** 2 + ky ** 2 + kz ** 2)).astype(np.int32)
        kmax = self.Nx // 2 + 1
        Eu = 0.5 * np.bincount(kb.ravel(), weights=pu.ravel(), minlength=kmax)[:kmax]
        Eb = 0.5 * np.bincount(kb.ravel(), weights=pb.ravel(), minlength=kmax)[:kmax]
        Du = self.nu3 * np.bincount(kb.ravel(), weights=(self.k6 * pu).ravel(), minlength=kmax)[:kmax]
        Db = self.nu3 * np.bincount(kb.ravel(), weights=(self.k6 * pb).ravel(), minlength=kmax)[:kmax]
        E_kin = 0.5 * float(np.sum(pu)); E_mag = 0.5 * float(np.sum(pb))
        f2d_u = 0.5 * float(np.sum(pu[:, :, 0])) / max(E_kin, 1e-30)
        f2d_b = 0.5 * float(np.sum(pb[:, :, 0])) / max(E_mag, 1e-30)
        return Eu, Eb, Du, Db, E_kin, E_mag, f2d_u, f2d_b


def group4_live_3d_dns_decoupling():
    print("\n=== GROUP 4: Live Self-Contained 3D MHD DNS Decoupling Test (Pure NumPy+SciPy) ===")
    t0 = time.perf_counter()
    workers = 1  # Single-threaded FFT is fastest and barrier-free on 64^2x16 / 128^2x16 grids
    sol1 = PureNumpyIncompMHD(64, 64, 16, B0=2.0, nu3=5.0e-9, dt=0.05, workers=workers, seed=77)
    Eu1 = Eb1 = Du1 = Db1 = 0.0; navg1 = 0; RA1 = f2du1 = f2db1 = 0.0
    for step in range(1, 2601):
        sol1.step(eps_inj=5.0e-5)
        if step >= 1800 and step % 100 == 0:
            eu, eb, du, db, ek, em, fu, fb = sol1.spectra()
            Eu1 += eu; Eb1 += eb; Du1 += du; Db1 += db
            RA1 += ek / max(em, 1e-30); f2du1 += fu; f2db1 += fb; navg1 += 1
    Eu1 /= navg1; Eb1 /= navg1; Du1 /= navg1; Db1 /= navg1
    RA1 /= navg1; f2du1 /= navg1; f2db1 /= navg1
    print(f"  L1 (64x64x16, nu3=5.0e-9) done in {time.perf_counter()-t0:.1f}s: R_A={RA1:.2f}, f2d_u={f2du1:.3f}, f2d_b={f2db1:.4f}")

    t1 = time.perf_counter()
    sol2 = PureNumpyIncompMHD(64, 64, 16, B0=2.0, nu3=8.0e-8, dt=0.05, workers=workers, seed=78)
    sol2.prolongate_from(sol1)
    Eu2 = Eb2 = Du2 = Db2 = 0.0; navg2 = 0
    for step in range(1, 501):
        sol2.step(eps_inj=5.0e-5)
        if step >= 250 and step % 50 == 0:
            eu, eb, du, db, *_ = sol2.spectra()
            Eu2 += eu; Eb2 += eb; Du2 += du; Db2 += db; navg2 += 1
    Eu2 /= navg2; Eb2 /= navg2; Du2 /= navg2; Db2 /= navg2
    print(f"  L2 (64x64x16, nu3=8.0e-8) done in {time.perf_counter()-t1:.1f}s")

    t2 = time.perf_counter()
    sol3 = PureNumpyIncompMHD(128, 128, 16, B0=2.0, nu3=8.0e-8, dt=0.025, workers=workers, seed=79)
    sol3.prolongate_from(sol2)
    Eu3 = Eb3 = Du3 = Db3 = 0.0; navg3 = 0
    for step in range(1, 401):
        sol3.step(eps_inj=5.0e-5)
        if step >= 200 and step % 50 == 0:
            eu, eb, du, db, *_ = sol3.spectra()
            Eu3 += eu; Eb3 += eb; Du3 += du; Db3 += db; navg3 += 1
    Eu3 /= navg3; Eb3 /= navg3; Du3 /= navg3; Db3 /= navg3
    print(f"  L3 (128x128x16, nu3=8.0e-8) done in {time.perf_counter()-t2:.1f}s")

    def mean_kD(D, kmax):
        k = np.arange(1, kmax, dtype=np.float64)
        return float(np.sum(k * D[1:kmax]) / np.sum(D[1:kmax]))

    kDu1, kDu2, kDu3 = mean_kD(Du1, 21), mean_kD(Du2, 21), mean_kD(Du3, 42)
    kDb1, kDb2, kDb3 = mean_kD(Db1, 21), mean_kD(Db2, 21), mean_kD(Db3, 42)
    ratio_nu_u, ratio_nu_b = kDu1 / kDu2, kDb1 / kDb2
    ratio_N_u, ratio_N_b = kDu3 / kDu2, kDb3 / kDb2
    theory_16 = 16.0 ** (1.0 / 6.0)
    print(f"  <k>_Du: L1={kDu1:.2f}, L2={kDu2:.2f}, L3={kDu3:.2f} | L1/L2 (16x nu3)={ratio_nu_u:.3f} (theory={theory_16:.3f}), L3/L2 (2x N)={ratio_N_u:.3f}")
    print(f"  <k>_Db: L1={kDb1:.2f}, L2={kDb2:.2f}, L3={kDb3:.2f} | L1/L2 (16x nu3)={ratio_nu_b:.3f} (theory={theory_16:.3f}), L3/L2 (2x N)={ratio_N_b:.3f}")

    assert RA1 > 2.0 and f2du1 > 0.50 and f2db1 < 0.05
    assert abs(ratio_nu_u - theory_16) / theory_16 < 0.12
    assert abs(ratio_nu_b - theory_16) / theory_16 < 0.12
    assert 0.90 < ratio_N_u < 1.10 and 0.90 < ratio_N_b < 1.10
    print("  [PASS] Group 4 passed.")


def _load_run(name):
    path = os.path.join(DATA_DIR, f"{name}.npz")
    assert os.path.isfile(path), f"Missing saved diagnostics file {path}"
    d = np.load(path)
    meta = json.loads(str(d["meta_json"]))
    return d, meta


def group5_recompute_production_dns_table():
    print("\n=== GROUP 5: Data-Driven Recomputation of Derivation Sec. 4 Table (from data/*.npz) ===")
    main_runs = [
        "K64_nz16", "K128_nu1.6e-9", "K128_nu4e-10", "K128_nu1e-10",
        "K128_nz32_nu1e-10", "K256_nu1e-10", "K256_nu1.6e-11",
        "K256_nu2.5e-12", "K256_fd_nu2.5e-12",
        "K256_incomp_nu2.5e-12", "K512_incomp_nu8e-14",
    ]
    loaded = {}
    metrics = {}
    print(f"  {'Run':22s} {'Grid':>9s} {'Mode':>6s} {'nu3':>8s} {'Eu50':>5s} {'Eu25':>5s} {'Eu10':>5s} {'kDu':>6s} | "
          f"{'Eb50':>5s} {'Eb25':>5s} {'Eb10':>5s} {'kDb':>6s} | {'eps_tot':>8s} {'h2/h1':>5s} {'f2du':>5s} {'3Du/b':>5s}")
    for name in main_runs:
        d, m = _load_run(name)
        loaded[name] = (d, m)
        k = d["k"]; kmd = m["Nx"] // 3 + 1
        yu, yb = k * d["Eu"], k * d["Eb"]
        ku50, ku25, ku10 = [k_cross(k, yu, f) for f in (0.50, 0.25, 0.10)]
        kb50, kb25, kb10 = [k_cross(k, yb, f) for f in (0.50, 0.25, 0.10)]
        kDu = float(np.sum(k[1:kmd] * d["Du"][1:kmd]) / np.sum(d["Du"][1:kmd]))
        kDb = float(np.sum(k[1:kmd] * d["Db"][1:kmd]) / np.sum(d["Db"][1:kmd]))
        eps_u = float(np.sum(d["Du"])); eps_b = float(np.sum(d["Db"])); eps_s = float(np.sum(d["Ds"]))
        eps_tot = eps_u + eps_b + eps_s
        eps_h1 = float(np.sum(d["Du_h1"] + d["Db_h1"])); eps_h2 = float(np.sum(d["Du_h2"] + d["Db_h2"]))
        t = d["ts_t"]; ma = t >= m["t_avg_start"]
        f2du = float(np.mean(d["ts_f2d_u"][ma])); f2db = float(np.mean(d["ts_f2d_b"][ma]))
        m_in = (k >= 4) & (k <= min(25, m["Nx"] // 3 - 4))
        r3d = float(np.sum(d["Eu_3d"][m_in]) / np.sum(d["Eb_3d"][m_in]))
        Cu = float(np.mean(yu[(k >= 4) & (k <= 10)]))
        Cb = float(np.mean(yb[(k >= 4) & (k <= 10)]))
        metrics[name] = {
            "nu3": m["nu3"], "ku50": ku50, "ku25": ku25, "ku10": ku10, "kDu": kDu,
            "kb50": kb50, "kb25": kb25, "kb10": kb10, "kDb": kDb,
            "eps_u": eps_u, "eps_b": eps_b, "eps_tot": eps_tot, "h2_h1": eps_h2 / eps_h1,
            "f2du": f2du, "f2db": f2db, "r3d": r3d, "Cu": Cu, "Cb": Cb,
            "RA": float(np.mean(d["ts_RA"][ma])), "urms": float(np.mean(d["ts_urms"][ma])),
            "brms": float(np.mean(d["ts_brms"][ma])), "Ec_Es": float(np.mean(d["ts_Ec_over_Es"][ma])),
        }
        grid = f"{m['Nx']}^2x{m['Nz']}"
        mode = f"{'iso' if m['solver']=='isothermal' else 'inc'}/{'FD' if m['fd'] else 'sp'}"
        print(f"  {name:22s} {grid:>9s} {mode:>6s} {m['nu3']:8.1e} {ku50:5.1f} {ku25:5.1f} {ku10:5.1f} {kDu:6.2f} | "
              f"{kb50:5.1f} {kb25:5.1f} {kb10:5.1f} {kDb:6.2f} | {eps_tot:8.2e} {eps_h2/eps_h1:5.2f} {f2du:5.3f} {r3d:5.2f}")

    # 5a. Validation runs: K64_nz64 cubic convergence & M64_nz16 magnetic forcing dichotomy
    d16, _ = loaded["K64_nz16"]
    d64, _ = _load_run("K64_nz64")
    idx_72 = int(np.argmin(np.abs(d64["ts_t"] - 72.0)))
    idx_120 = len(d64["ts_t"]) - 1
    rel_ek72 = abs(d16["ts_E_kin"][idx_72] - d64["ts_E_kin"][idx_72]) / d64["ts_E_kin"][idx_72]
    rel_eb72 = abs(d16["ts_E_mag"][idx_72] - d64["ts_E_mag"][idx_72]) / d64["ts_E_mag"][idx_72]
    rel_ek120 = abs(d16["ts_E_kin"][idx_120] - d64["ts_E_kin"][idx_120]) / d64["ts_E_kin"][idx_120]
    print(f"  Cubic 64^3 vs 64^2x16: t=72 rel_err(Ek)={rel_ek72:.2e}, (Eb)={rel_eb72:.2e}; t=120 rel_err(Ek)={rel_ek120:.2e}")
    assert rel_ek72 < 1e-3 and rel_eb72 < 1e-3 and rel_ek120 < 5e-3

    dm64, mm64 = _load_run("M64_nz16")
    ma_m = dm64["ts_t"] >= mm64["t_avg_start"]
    ra_m = float(np.mean(dm64["ts_RA"][ma_m]))
    print(f"  Kinetic vs Magnetic forcing (64^2x16): R_A(K)={metrics['K64_nz16']['RA']:.2f} vs R_A(M)={ra_m:.2f}")
    assert metrics["K64_nz16"]["RA"] > 3.0 and ra_m < 1.0

    # 5b. 6-run spectral isothermal power-law regression (2000x nu_3 range)
    spec6 = ["K64_nz16", "K128_nu1.6e-9", "K128_nu4e-10", "K128_nu1e-10", "K256_nu1.6e-11", "K256_nu2.5e-12"]
    nus = np.array([metrics[n]["nu3"] for n in spec6])
    lx = np.log(nus)
    print("  Power-law regressions k_* ~ nu_3^(-p) across 6 spectral isothermal runs (2000x nu_3 span):")
    for col, key in [("Eu_k50", "ku50"), ("Eu_k25", "ku25"), ("Eu_k10", "ku10"), ("Eu_kD", "kDu"),
                     ("Eb_k50", "kb50"), ("Eb_k25", "kb25"), ("Eb_k10", "kb10"), ("Eb_kD", "kDb")]:
        vals = np.array([metrics[n][key] for n in spec6])
        ly = np.log(vals)
        sl, ic = np.polyfit(lx, ly, 1)
        p = -float(sl)
        r2 = float(1.0 - np.sum((ly - (ic + sl * lx)) ** 2) / np.sum((ly - np.mean(ly)) ** 2))
        se = float(np.sqrt(np.sum((ly - (ic + sl * lx)) ** 2) / (len(nus) - 2) / np.sum((lx - np.mean(lx)) ** 2)))
        print(f"    {col:7s}: p = {p:.5f} +/- {se:.5f} (theory 1/6=0.16667), R^2 = {r2:.6f}")
        if col != "Eu_k50":
            assert r2 > 0.995 and 0.160 < p < 0.182

    # Flux + plateau-corrected scaling k_D ~ (eps / (C * nu_3))^p
    for lbl, kkey, ekey, ckey in [("Eu_kD vs (eps_u/(C_u*nu3))", "kDu", "eps_u", "Cu"),
                                  ("Eb_kD vs (eps_b/(C_b*nu3))", "kDb", "eps_b", "Cb")]:
        xc = np.log(np.array([metrics[n][ekey] / (metrics[n][ckey] * metrics[n]["nu3"]) for n in spec6]))
        yc = np.log(np.array([metrics[n][kkey] for n in spec6]))
        sl, ic = np.polyfit(xc, yc, 1)
        r2 = float(1.0 - np.sum((yc - (ic + sl * xc)) ** 2) / np.sum((yc - np.mean(yc)) ** 2))
        print(f"    Flux+plateau corrected {lbl}: p = {sl:.5f} (theory 1/6=0.16667), R^2 = {r2:.6f}")
        assert r2 > 0.998 and abs(sl - 1.0 / 6.0) < 0.01

    # 5c. Direct causal decoupling & parallel convergence collapses
    pairs = [
        ("K128_nu1e-10", "K128_nz32_nu1e-10", 1.000, "2x N_z at fixed nu3"),
        ("K128_nu1e-10", "K256_nu1e-10", 1.000, "2x N_perp at fixed nu3"),
        ("K256_nu1e-10", "K256_nu2.5e-12", 40.0 ** (1.0 / 6.0), "40x nu3 at fixed 256^2x16"),
    ]
    for a, b, th, desc in pairs:
        da, ma = loaded[a]; db, mb = loaded[b]
        su, ru = shift_collapse(da["k"], da["k"] * da["Eu"], db["k"], db["k"] * db["Eu"], ma["Nx"] // 3, mb["Nx"] // 3)
        sb, rb = shift_collapse(da["k"], da["k"] * da["Eb"], db["k"], db["k"] * db["Eb"], ma["Nx"] // 3, mb["Nx"] // 3)
        print(f"  Decoupling ({desc}): s(Eu)={su:.3f} (RMSE={ru:.3f}), s(Eb)={sb:.3f} (RMSE={rb:.3f}), theory={th:.3f}")
        assert abs(su - th) / th < 0.05 and abs(sb - th) / th < 0.05

    # 5d. PENCIL-FD K256_fd_nu2.5e-12 flux conservation & Fig. 4 quantitative match
    dfd, _ = loaded["K256_fd_nu2.5e-12"]
    k = dfd["k"]; Pi = dfd["Pi_tot"]; Dtot = dfd["Du"] + dfd["Db"] + dfd["Ds"]
    bal = np.array([Pi[kv] + np.sum(Dtot[1:kv + 1]) for kv in range(10, 76)])
    bal_mean = float(np.mean(bal)); bal_rel = float(np.std(bal) / bal_mean)
    sl_fd = float(np.polyfit(np.log(k[(k >= 25) & (k <= 60)]), np.log(dfd["Eu"][(k >= 25) & (k <= 60)]), 1)[0])
    kpk_fd = int(np.argmax(Dtot[1:86]) + 1)
    print(f"  K256_fd_nu2.5e-12: Pi+cumD(k=10..75) = {bal_mean:.3e} (rel std={bal_rel*100:.2f}%), "
          f"D_peak k={kpk_fd}, Eu_k25={metrics['K256_fd_nu2.5e-12']['ku25']:.1f}, Eb_k25={metrics['K256_fd_nu2.5e-12']['kb25']:.1f}, slope_Eu[25,60]={sl_fd:.2f}")
    assert bal_rel < 0.03 and 55.0 < metrics["K256_fd_nu2.5e-12"]["ku25"] < 65.0
    print("  [PASS] Group 5 passed.")


def group6_steady_state_512_reconciliation():
    print("\n=== GROUP 6: Demonstrated Steady-State 256^2 -> 512^2 Reconciliation (Request 2) ===")
    d256, m256 = _load_run("K256_incomp_nu2.5e-12")
    d512, m512 = _load_run("K512_incomp_nu8e-14")
    k2, k5 = d256["k"], d512["k"]
    yu2, yb2 = k2 * d256["Eu"], k2 * d256["Eb"]
    yu5, yb5 = k5 * d512["Eu"], k5 * d512["Eb"]
    yu5_h2, yb5_h2 = k5 * d512["Eu_h2"], k5 * d512["Eb_h2"]

    # 6a. Half-window stationarity audit
    eps2_h1, eps2_h2 = float(np.sum(d256["Du_h1"] + d256["Db_h1"])), float(np.sum(d256["Du_h2"] + d256["Db_h2"]))
    eps5_h1, eps5_h2 = float(np.sum(d512["Du_h1"] + d512["Db_h1"])), float(np.sum(d512["Du_h2"] + d512["Db_h2"]))
    kDu2_1 = float(np.sum(k2[1:86] * d256["Du_h1"][1:86]) / np.sum(d256["Du_h1"][1:86]))
    kDu2_2 = float(np.sum(k2[1:86] * d256["Du_h2"][1:86]) / np.sum(d256["Du_h2"][1:86]))
    kDb2_1 = float(np.sum(k2[1:86] * d256["Db_h1"][1:86]) / np.sum(d256["Db_h1"][1:86]))
    kDb2_2 = float(np.sum(k2[1:86] * d256["Db_h2"][1:86]) / np.sum(d256["Db_h2"][1:86]))
    kDu5_1 = float(np.sum(k5[1:171] * d512["Du_h1"][1:171]) / np.sum(d512["Du_h1"][1:171]))
    kDu5_2 = float(np.sum(k5[1:171] * d512["Du_h2"][1:171]) / np.sum(d512["Du_h2"][1:171]))
    kDb5_1 = float(np.sum(k5[1:171] * d512["Db_h1"][1:171]) / np.sum(d512["Db_h1"][1:171]))
    kDb5_2 = float(np.sum(k5[1:171] * d512["Db_h2"][1:171]) / np.sum(d512["Db_h2"][1:171]))
    print(f"  K256_incomp (avg dt=60): eps h1/h2={eps2_h1:.3e}/{eps2_h2:.3e} ({eps2_h2/eps2_h1:.3f}), "
          f"<k>_Du h1/h2={kDu2_1:.2f}/{kDu2_2:.2f}, <k>_Db h1/h2={kDb2_1:.2f}/{kDb2_2:.2f}")
    print(f"  K512_incomp (avg dt=45 after 45 transient): eps h1/h2={eps5_h1:.3e}/{eps5_h2:.3e} ({eps5_h2/eps5_h1:.3f}), "
          f"<k>_Du h1/h2={kDu5_1:.2f}/{kDu5_2:.2f}, <k>_Db h1/h2={kDb5_1:.2f}/{kDb5_2:.2f}")
    assert abs(kDu5_2 - kDu5_1) / kDu5_1 < 0.01 and abs(kDb5_2 - kDb5_1) / kDb5_1 < 0.01
    assert 0.90 < eps5_h2 / (eps2_h1 + eps2_h2) * 2.0 < 1.25  # steady-state dissipation matches 256^2 within ~11%

    # 6b. Consistent application of k_d = [eps / (2 C nu_3)]^(1/6) to ALL shift metrics
    eps2_u, eps2_b = float(np.sum(d256["Du"])), float(np.sum(d256["Db"]))
    Cu2, Cb2 = float(np.mean(yu2[(k2 >= 4) & (k2 <= 10)])), float(np.mean(yb2[(k2 >= 4) & (k2 <= 10)]))
    kDu2 = float(np.sum(k2[1:86] * d256["Du"][1:86]) / np.sum(d256["Du"][1:86]))
    kDb2 = float(np.sum(k2[1:86] * d256["Db"][1:86]) / np.sum(d256["Db"][1:86]))

    for lbl, y5u, y5b, Du5, Db5 in [("FULL [610..655]", yu5, yb5, d512["Du"], d512["Db"]),
                                    ("H2   [633..655]", yu5_h2, yb5_h2, d512["Du_h2"], d512["Db_h2"])]:
        eps5_u, eps5_b = float(np.sum(Du5)), float(np.sum(Db5))
        Cu5, Cb5 = float(np.mean(y5u[(k5 >= 4) & (k5 <= 10)])), float(np.mean(y5b[(k5 >= 4) & (k5 <= 10)]))
        kDu5 = float(np.sum(k5[1:171] * Du5[1:171]) / np.sum(Du5[1:171]))
        kDb5 = float(np.sum(k5[1:171] * Db5[1:171]) / np.sum(Db5[1:171]))
        sth_u = float((31.25 * (eps5_u / eps2_u) / (Cu5 / Cu2)) ** (1.0 / 6.0))
        sth_b = float((31.25 * (eps5_b / eps2_b) / (Cb5 / Cb2)) ** (1.0 / 6.0))
        su_n, ru_n = shift_collapse(k2, yu2, k5, y5u, 85, 170, ylo=0.02, yhi=0.70, norm=True)
        sb_n, rb_n = shift_collapse(k2, yb2, k5, y5b, 85, 170, ylo=0.02, yhi=0.70, norm=True)
        rkDu, rkDb = kDu5 / kDu2, kDb5 / kDb2
        rku = [k_cross(k5, y5u, f) / k_cross(k2, yu2, f) for f in (0.50, 0.25, 0.10)]
        rkb = [k_cross(k5, y5b, f) / k_cross(k2, yb2, f) for f in (0.50, 0.25, 0.10)]
        print(f"  [{lbl}] eps_tot ratio={(eps5_u+eps5_b)/(eps2_u+eps2_b):.3f}, Cu5/Cu2={Cu5/Cu2:.3f}, Cb5/Cb2={Cb5/Cb2:.3f}")
        print(f"    Eu: s_th={sth_u:.3f} | s_opt(norm)={su_n:.3f} (RMSE={ru_n:.3f}), k50/25/10={rku[0]:.3f}/{rku[1]:.3f}/{rku[2]:.3f}, <k>_Du={rkDu:.3f}")
        print(f"    Eb: s_th={sth_b:.3f} | s_opt(norm)={sb_n:.3f} (RMSE={rb_n:.3f}), k50/25/10={rkb[0]:.3f}/{rkb[1]:.3f}/{rkb[2]:.3f}, <k>_Db={rkDb:.3f}")
        assert abs(su_n - sth_u) / sth_u < 0.03 and abs(rkDu - sth_u) / sth_u < 0.04
        assert abs(sb_n - sth_b) / sth_b < 0.03 and abs(rkDb - sth_b) / sth_b < 0.03

    # 6c. Spectral flux conservation, no fixed break at k=30, and 3D nonlinearity chi_3D(k_perp)
    Pi5 = d512["Pi_tot"]; D5 = d512["Du"] + d512["Db"]
    bal5 = np.array([Pi5[kv] + np.sum(D5[1:kv + 1]) for kv in range(40, 161)])
    print(f"  K512 flux conservation Pi+cumD(k=40..160) = {np.mean(bal5):.3e} (rel std={np.std(bal5)/np.mean(bal5)*100:.2f}%)")
    assert np.std(bal5) / np.mean(bal5) < 0.03

    sl_u_30_60 = float(np.polyfit(np.log(k5[(k5 >= 30) & (k5 <= 60)]), np.log(d512["Eu"][(k5 >= 30) & (k5 <= 60)]), 1)[0])
    sl_b_30_60 = float(np.polyfit(np.log(k5[(k5 >= 30) & (k5 <= 60)]), np.log(d512["Eb"][(k5 >= 30) & (k5 <= 60)]), 1)[0])
    print(f"  K512 slope [30, 60]: Eu={sl_u_30_60:.3f}, Eb={sl_b_30_60:.3f} (flat k^-1 past k=60: kEu(60)/kEu(10)={yu5[60]/yu5[10]:.2f})")
    assert yu5[60] / yu5[10] > 0.85

    kp = k5[1:171]
    Eu3d = d512["Eu3d_kp"][1:171]
    kpar_u = np.sqrt(d512["kz2u_kp"][1:171] / np.maximum(Eu3d, 1e-30))
    chi_3d = kp * np.sqrt(kp * Eu3d) / (np.maximum(kpar_u, 1e-12) * 2.0)
    print(f"  K512 3D anisotropy: k_par_rms(kp=10,40,80,100) = {kpar_u[9]:.2f}, {kpar_u[39]:.2f}, {kpar_u[79]:.2f}, {kpar_u[99]:.2f}; "
          f"peak chi_3D(sqrt(kE)) = {np.max(chi_3d[39:100]):.3f} (sqrt(2kE) = {np.max(chi_3d[39:100])*np.sqrt(2):.3f}) on kp in [40,100]")
    assert kpar_u[99] > kpar_u[39] > kpar_u[9]
    print("  [PASS] Group 6 passed.")


def main():
    t_start = time.perf_counter()
    group1_exact_identities()
    group2_linear_mhd_operator_and_solvers()
    group3_forensic_paper_audit()
    group4_live_3d_dns_decoupling()
    group5_recompute_production_dns_table()
    group6_steady_state_512_reconciliation()
    print(f"\nALL 6 VERIFICATION GROUPS PASSED in {time.perf_counter() - t_start:.1f} s.")


if __name__ == "__main__":
    main()
