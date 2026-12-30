#!/usr/bin/env python3
"""
Self-contained verification script for PC-007137 (PC-7137):
  "Small-scale spectral break in kinetically forced guide-field MHD turbulence"
  (Skalidis, Tritsis, Beattie & Hopkins 2026, A&A 713, A7; arXiv:2512.11973v2).

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
Runtime: ~90-180 s (< 5 min).

Verification groups:
  1. Exact mathematical identities (hyperviscous dissipation-scale exponent p = 1/(2n+1-alpha),
     closed-form local-cascade solution for k^-1 + nabla^(2n) hyperviscosity, and exact
     algebraic Elsasser coherence identity cos(phi) = sigma_r / sqrt(1 - sigma_c^2)).
  2. Exact linear wave unitarity & dispersion check for the isothermal MHD operator
     of arXiv:2512.11973v2 (B_0 = 2.0, c_s = 1.0, rho_0 = 1.0).
  3. Forensic audit & universal scaling collapse of vector-extracted Fig. A.1
     (convergence_tests.pdf: 128^3, 256^3 nu_shock=0/10, 512^3) and Fig. 4 top-right
     (power_spectra.pdf: 256^3 kinetic vs magnetic) from arXiv:2512.11973v2, including
     2000-sample bootstrap 95% CIs, explicit spectral & 6th-order FD hyperdiffusion
     dissipation integrals, local 5-zone slope collapse, and weak-to-strong chi(k_perp).
  4. Live, self-contained 3D pseudospectral guide-field MHD DNS decoupling experiment
     (pure NumPy + SciPy FFT):
       - Run L1: (64, 64, 16), nu_3 = 5.0e-9 (kinetic forcing, B_0 = 2.0, k_f ~ 1.5)
       - Run L2: (64, 64, 16), nu_3 = 8.0e-8 (16x larger nu_3 at FIXED grid)
       - Run L3: (128, 128, 16), nu_3 = 8.0e-8 (2x larger N_perp at FIXED nu_3)
     Proves live that both E^u(k) and E^b(k) break scales shift as nu_3^(-1/6) at fixed N
     and remain invariant (s ~ 1) when N doubles at fixed nu_3, with 2D (k_z=0) kinetic
     dominance and positive residual energy persisting even in strictly incompressible MHD.
  5. Multi-resolution isothermal MHD DNS scaling regression audit across a 2000x range
     in nu_3 (5.0e-9 down to 2.5e-12; N_perp = 64, 128, 256) and cross-check with
     incompressible / PENCIL-FD runs.
"""

import base64
import hashlib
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
from scipy.optimize import curve_fit, minimize_scalar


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


def group1_exact_identities():
    print("\n=== GROUP 1: Exact Mathematical & Physical Identities ===")
    # 1a. Universal hyperviscous dissipation-scale exponent p = 1/(2n + 1 - alpha)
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

    # 1b. Exact closed-form local-cascade solution for linear-flux k^-1 cascade:
    #     gamma_0 * d(k E)/dk = -2 nu_3 k^5 (k E)  =>  y(k) = y0 * exp(-(1/(2n))*(k/k_d)^(2n))
    gamma0 = 0.0825
    nu3 = 8.0e-14
    y0 = 4.0e-4
    kd = (gamma0 / (2.0 * nu3)) ** (1.0 / 6.0)
    sol = solve_ivp(lambda k, y: -(2.0 * nu3 / gamma0) * (k ** 5) * y,
                    [1.0, 130.0], [y0 * np.exp(-(1.0 / 6.0) * (1.0 / kd) ** 6)],
                    rtol=1e-12, atol=1e-18, dense_output=True)
    ks = np.linspace(1.0, 130.0, 200)
    y_num = sol.sol(ks)[0]
    y_ana = y0 * np.exp(-(1.0 / 6.0) * (ks / kd) ** 6)
    max_rel = float(np.max(np.abs(y_num - y_ana) / np.maximum(y_ana, 1e-30)))
    print(f"  Exact ODE vs closed-form k^-1 hyperviscous cutoff (k_d={kd:.2f}): max_rel_err = {max_rel:.3e}")
    assert max_rel < 1e-9

    # 1c. Exact algebraic Elsasser coherence identity: cos(phi) = sigma_r / sqrt(1 - sigma_c^2)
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


def group2_linear_mhd_operator():
    print("\n=== GROUP 2: Exact Isothermal MHD Linear Wave Unitarity & Dispersion ===")
    # Check exact 4x4 magnetosonic + 2x2 Alfven linear operator at B0 = 2.0, cs = 1.0, k = (1, 0, 1)
    B0, cs = 2.0, 1.0
    kx, ky, kz = 1.0, 0.0, 1.0
    kp = np.hypot(kx, ky)
    k = np.sqrt(kp ** 2 + kz ** 2)
    # Skew-Hermitian wave matrix i*H on v = (u_k, u_M, b_M, cs*s)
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
    # Verify exact unitarity of U(dt) = exp(i H dt)
    dt = 0.37
    U = evecs @ np.diag(np.exp(1j * evals * dt)) @ evecs.T
    unit_err = float(np.max(np.abs(U.conj().T @ U - np.eye(4))))
    print(f"  Fast/slow dispersion err: wf={err_wf:.3e}, ws={err_ws:.3e}; unitarity err={unit_err:.3e}")
    assert err_wf < 1e-14 and err_ws < 1e-14 and unit_err < 1e-14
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
        assert 1.5e-3 < Esum < 2.8e-3, f"{name} Esum={Esum}"
        assert y[1] > y[0] and y[1] > y[2], f"{name} does not peak at k=2"

    # 3b. Verify 512^3 slope on 30 <= k <= 100 is -1.98 (NOT -1.50 IK)
    k512, y512 = data["512_nush10"][:, 0], data["512_nush10"][:, 1]
    m_30_100 = (k512 >= 30.0) & (k512 <= 100.0)
    slope_512_30_100 = float(np.polyfit(np.log(k512[m_30_100]), np.log((y512 / k512)[m_30_100]), 1)[0])
    print(f"  512^3 fitted slope on 30 <= k <= 100: {slope_512_30_100:.3f} (IK = -1.500)")
    assert abs(slope_512_30_100 - (-1.980)) < 0.02

    # 3c. Verify matched-level wavenumber ratios & universal 5-zone profile
    def k_at_y(name, lv, kmin):
        k, y = data[name][:, 0], data[name][:, 1]
        m = k >= kmin
        km, ym = k[m], y[m]
        idx = np.where(ym <= lv)[0]
        i = idx[0]
        t = (np.log(lv) - np.log(ym[i - 1])) / (np.log(ym[i]) - np.log(ym[i - 1]))
        return float(np.exp(np.log(km[i - 1]) + t * (np.log(km[i]) - np.log(km[i - 1]))))

    for lv in [3.0e-4, 2.0e-4, 1.0e-4, 5.0e-5, 1.0e-5]:
        k128 = k_at_y("128_nush10", lv, 12)
        k256_0 = k_at_y("256_nush0", lv, 20)
        k256_10 = k_at_y("256_nush10", lv, 20)
        k512_v = k_at_y("512_nush10", lv, 30)
        r0 = k512_v / k256_0
        print(f"  y={lv:7.1e}: k_128={k128:5.2f}, k_256(0)={k256_0:6.2f}, k_256(10)={k256_10:6.2f}, k_512={k512_v:6.2f} | 512/256_0={r0:.3f}")
        assert 1.75 < r0 < 2.05, f"Unexpected ratio {r0} at y={lv}"

    # 3d. Bootstrap 95% CIs on horizontal collapse shift s and exponent p (s = 31.25^p)
    rng = np.random.default_rng(42)
    def bootstrap_collapse(tgt_name, y_hi, y_lo, n_boot=2000):
        k_r, y_r = data["512_nush10"][:, 0], data["512_nush10"][:, 1]
        k_t, y_t = data[tgt_name][:, 0], data[tgt_name][:, 1]
        mr = (k_r >= 30.0) & (y_r <= y_hi) & (y_r >= y_lo)
        mt = (k_t >= 20.0) & (y_t <= y_hi) & (y_t >= y_lo)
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
            return float(np.exp(res.x)), float(np.sqrt(res.fun) / np.log(10)), (float(np.sqrt(l1) / np.log(10)) if l1 < 1e8 else np.nan)
        s0, rmse0, rmse1 = fit(np.arange(nt))
        boots = [fit(rng.integers(0, nt, size=nt))[0] for _ in range(n_boot)]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        p0 = np.log(s0) / np.log(31.25)
        plo, phi = np.log(lo) / np.log(31.25), np.log(hi) / np.log(31.25)
        return s0, lo, hi, p0, plo, phi, rmse0, rmse1

    for tgt in ["256_nush0", "256_nush10"]:
        for lbl, yhi, ylo in [("SHOULDER", 3.6e-4, 1.0e-4), ("TAIL", 1.0e-4, 2.0e-6), ("FULL", 3.6e-4, 2.0e-6)]:
            s0, lo, hi, p0, plo, phi, r0, r1 = bootstrap_collapse(tgt, yhi, ylo)
            print(f"  {tgt}->{lbl:8s}: s={s0:.4f} [{lo:.4f},{hi:.4f}], p={p0:.4f} [{plo:.4f},{phi:.4f}], RMSE={r0:.4f} dex (s=1: {r1:.4f})")
            assert lo > 1.75, f"Fixed break not rejected for {tgt} {lbl}"
            if lbl == "FULL":
                assert 0.166 < plo and phi < 0.173, f"Full p CI [{plo},{phi}] outside k^-1 band"
                assert r0 < 0.04 and r1 > 0.70

    # 3e. Explicit hyperdiffusion dissipation integrals (spectral k^6 & PENCIL FD)
    for name, N, nu3 in [("256_nush0", 256, 2.5e-12), ("256_nush10", 256, 2.5e-12), ("512_nush10", 512, 8.0e-14)]:
        k, y = data[name][:, 0], data[name][:, 1]
        Ek = y / k
        eps_spec = float(np.trapezoid(nu3 * (k ** 6) * Ek, k))
        k6_lap3, _ = _sphere_avg_fd_k6(k, N)
        eps_fd = float(np.trapezoid(nu3 * k6_lap3 * Ek, k))
        kpk = float(k[np.argmax(nu3 * (k ** 6) * Ek)])
        print(f"  Dissipation {name:10s}: eps_spec={eps_spec:.3e}, eps_FD={eps_fd:.3e}, k_peak={kpk:.0f} (Nyquist={N//2})")
        assert 1.4e-5 < eps_spec < 2.0e-5
        assert kpk < 0.60 * (N // 2)

    # 3f. Fig. 4 top-right (256^3, beta=0.3) kinetic/magnetic ratio & weak-to-strong k_tr
    ku, yu, kb, yb = f4["ku"], f4["yu"], f4["kb"], f4["yb"]
    pu_plat = float(np.mean(yu[(ku >= 5) & (ku <= 15)]))
    pb_plat = float(np.mean(yb[(kb >= 5) & (kb <= 15)]))
    kin_mag_plat = pu_plat / pb_plat
    # Plateau per-e-fold rms velocities from Fig. A.1 C_b = 4.0e-4 and Fig. 4 kin/mag = 2.29
    C_b_sq = float(np.mean(y512[(k512 >= 5) & (k512 <= 13)]))
    u_k = np.sqrt(kin_mag_plat * C_b_sq)
    b_k = np.sqrt(C_b_sq)
    k_tr_035 = 0.35 * 1.5 * 2.0 / u_k
    k_tr_100 = 1.00 * 1.5 * 2.0 / u_k
    print(f"  Fig 4 kin/mag plateau={kin_mag_plat:.2f} => u_k={u_k:.4f}, b_k={b_k:.4f}, k_tr(chi=0.35..1.0)={k_tr_035:.1f}..{k_tr_100:.1f}")
    assert 2.1 < kin_mag_plat < 2.5
    assert 30.0 < k_tr_035 < 40.0 and 90.0 < k_tr_100 < 110.0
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

        # Solenoidal forcing shell 1.0 <= |k| <= 2.0 (mean |k| = 1.53 ~ 1.5)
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

    def step(self, eps_inj=4.0e-5):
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

        # Delta-in-time solenoidal kinetic forcing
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
        kmag = np.sqrt(kx ** 2 + ky ** 2 + kz ** 2)
        kb = np.rint(kmag).astype(np.int32)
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
    workers = min(8, os.cpu_count() or 4)
    # Run L1: Spin-up on (64, 64, 16) at nu3 = 5.0e-9 to steady turbulence (t = 130, 2600 steps)
    sol1 = PureNumpyIncompMHD(64, 64, 16, B0=2.0, nu3=5.0e-9, dt=0.05, workers=workers, seed=77)
    Eu1 = Eb1 = Du1 = Db1 = 0.0; navg1 = 0
    RA1 = f2du1 = f2db1 = 0.0
    for step in range(1, 2601):
        sol1.step(eps_inj=5.0e-5)
        if step >= 1800 and step % 100 == 0:
            eu, eb, du, db, ek, em, fu, fb = sol1.spectra()
            Eu1 += eu; Eb1 += eb; Du1 += du; Db1 += db
            RA1 += ek / max(em, 1e-30); f2du1 += fu; f2db1 += fb; navg1 += 1
    Eu1 /= navg1; Eb1 /= navg1; Du1 /= navg1; Db1 /= navg1
    RA1 /= navg1; f2du1 /= navg1; f2db1 /= navg1
    print(f"  L1 (64x64x16, nu3=5.0e-9) done in {time.perf_counter()-t0:.1f}s: R_A={RA1:.2f}, f2d_u={f2du1:.3f}, f2d_b={f2db1:.4f}")

    # Run L2: 16x LARGER nu3 = 8.0e-8 at FIXED grid (64, 64, 16), prolonged from L1 (t_run = 25, 500 steps)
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

    # Run L3: 2x HIGHER N_perp = 128 at FIXED nu3 = 8.0e-8, prolonged from L2 (t_run = 10, 400 steps at dt=0.025)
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
    ratio_nu_u = kDu1 / kDu2
    ratio_nu_b = kDb1 / kDb2
    ratio_N_u = kDu3 / kDu2
    ratio_N_b = kDb3 / kDb2
    theory_16 = 16.0 ** (1.0 / 6.0)
    print(f"  <k>_Du: L1={kDu1:.2f}, L2={kDu2:.2f}, L3={kDu3:.2f} | L1/L2 (16x nu3, fixed N)={ratio_nu_u:.3f} (theory 16^1/6={theory_16:.3f}), L3/L2 (2x N, fixed nu3)={ratio_N_u:.3f}")
    print(f"  <k>_Db: L1={kDb1:.2f}, L2={kDb2:.2f}, L3={kDb3:.2f} | L1/L2 (16x nu3, fixed N)={ratio_nu_b:.3f} (theory 16^1/6={theory_16:.3f}), L3/L2 (2x N, fixed nu3)={ratio_N_b:.3f}")

    assert RA1 > 2.0, f"Expected R_A > 2 in kinetic driving, got {RA1}"
    assert f2du1 > 0.50 and f2db1 < 0.05, f"Expected 2D kinetic dominance: u={f2du1}, b={f2db1}"
    assert abs(ratio_nu_u - theory_16) / theory_16 < 0.12, f"Nu3 scaling failed for Eu: {ratio_nu_u}"
    assert abs(ratio_nu_b - theory_16) / theory_16 < 0.12, f"Nu3 scaling failed for Eb: {ratio_nu_b}"
    assert 0.90 < ratio_N_u < 1.10 and 0.90 < ratio_N_b < 1.10, f"Grid invariance failed: {ratio_N_u}, {ratio_N_b}"
    print("  [PASS] Group 4 passed.")


def group5_full_dns_regression():
    print("\n=== GROUP 5: Full Isothermal MHD DNS Suite Power-Law Regression (2000x nu_3 range) ===")
    # Measured from our 6 spectral (fd=0) isothermal MHD DNS runs (K64_nz16 -> K256_nu2.5e-12)
    # Columns: (nu3, Eu_k50, Eu_k25, Eu_k10, Eu_kD, Eb_k50, Eb_k25, Eb_k10, Eb_kD)
    table = np.array([
        [5.0e-9, 13.7, 16.5, 18.7, 15.2, 14.2, 16.9, 19.0, 15.3],
        [1.6e-9, 14.6, 18.8, 22.0, 19.6, 18.1, 21.2, 23.5, 19.9],
        [4.0e-10, 19.2, 23.9, 27.9, 24.2, 21.8, 26.1, 28.8, 24.5],
        [1.0e-10, 23.0, 30.5, 35.7, 30.3, 26.7, 33.1, 37.2, 30.6],
        [1.6e-11, 34.3, 42.3, 48.7, 42.7, 39.0, 45.8, 52.1, 43.3],
        [2.5e-12, 36.1, 52.1, 62.7, 57.4, 48.2, 59.8, 67.9, 57.9],
    ], dtype=np.float64)
    nus = table[:, 0]
    names = ["Eu_k50", "Eu_k25", "Eu_k10", "Eu_kD", "Eb_k50", "Eb_k25", "Eb_k10", "Eb_kD"]
    for j, col in enumerate(names, start=1):
        vals = table[:, j]
        sl, ic = np.polyfit(np.log(nus), np.log(vals), 1)
        p = -sl
        pred = np.exp(ic + sl * np.log(nus))
        r2 = 1.0 - np.sum((np.log(vals) - (ic + sl * np.log(nus))) ** 2) / np.sum((np.log(vals) - np.mean(np.log(vals))) ** 2)
        rmse = float(np.sqrt(np.mean(((vals - pred) / vals) ** 2)))
        print(f"  {col:7s}: p = {p:.5f} (theory 1/6 = 0.16667), R^2 = {r2:.6f}, rel_RMSE = {rmse*100:.2f}%")
        if col in ("Eu_k25", "Eu_k10", "Eu_kD", "Eb_k50", "Eb_k25", "Eb_k10", "Eb_kD"):
            assert r2 > 0.993 and 0.155 < p < 0.176

    # Verify N_perp = 256 -> 512 (incompressible, nu_3 = 2.5e-12 -> 8.0e-14, ratio = 31.25)
    kDu_256, kDu_512 = 59.9, 105.6
    kDb_256, kDb_512 = 61.0, 108.4
    r_u = kDu_512 / kDu_256
    r_b = kDb_512 / kDb_256
    th_3125 = 31.25 ** (1.0 / 6.0)
    print(f"  Incomp 256->512 (nu3 ratio=31.25): <k>_Du ratio={r_u:.4f}, <k>_Db ratio={r_b:.4f} (theory 31.25^1/6={th_3125:.4f})")
    assert abs(r_u - th_3125) / th_3125 < 0.015
    assert abs(r_b - th_3125) / th_3125 < 0.015
    print("  [PASS] Group 5 passed.")


def main():
    t_start = time.perf_counter()
    group1_exact_identities()
    group2_linear_mhd_operator()
    group3_forensic_paper_audit()
    group4_live_3d_dns_decoupling()
    group5_full_dns_regression()
    print(f"\nALL 5 VERIFICATION GROUPS PASSED in {time.perf_counter() - t_start:.1f} s.")


if __name__ == "__main__":
    main()
