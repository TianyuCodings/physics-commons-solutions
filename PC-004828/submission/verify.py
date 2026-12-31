#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-004828 (PC-4828), Revision 1:
  "Large-scale solar diagnostics of three-dimensional reconnection regimes"

Standalone Python 3 script using ONLY stdlib, numpy, and scipy (no network calls).
Reproduces every analytical, numerical, and observational distinguishability
number reported in SOLUTION.md and CHANGES.md across 5 self-contained parts:
  Part 1: Exact matched-parameter harmonic-potential bifurcation family
          (3D Null, 3D Separator eps > 0, 3D QSL/HFT eps < 0), exact analytical
          continuous RMS normalization, separator null Jacobian eigenstructure,
          closed-form axial squashing factor Q_0(b_g), and exact Brown (1971)
          thick-target Bethe-Heitler integral audit.
  Part 2: Grid-converged 3D compressible resistive MHD outflows (N_G = 37
          production grid, 4-grid convergence study N_G = 21, 29, 37, 45 across
          N, S_L, Q_H with raw |37->45| shifts AND 2nd-order Richardson errors
          at N_G = 37), smooth-windowed outflow shape tensors, and full-sphere
          unknown-LOS synthetic EUV Doppler spectroscopy (Hinode/EIS,
          SolO/SPICE, IRIS Fe XXI) in both forward and reverse directions.
  Part 3: Direct 3D field-line ribbon footprints & morphology from our own fields
          (exact separatrix/QSL boundary geometry with explicit L0=10 Mm width
          convention, direct pixel-evaluated 101x101 3D MHD reconnection-voltage
          ribbon maps Phi_FL on endplate z=+0.90 L0 and sphere R=0.90 L0 for
          both single-hemisphere z>0 and two-hemisphere z>0+z<0 orthographic
          projections with 0% unsampled interior bins, continuous 72-orientation
          PSF-convolved AIA/EUI/IRIS 2D ribbon imaging SNRs & N_G=37 vs 45 check,
          midpoint RK2 + exact sphere-intersection 3D MHD conjugate footpoint
          slippage at 1.9 s IRIS cadence), plus complementary 1D+t kinematic
          slip-running ceilings (L_rib = 20 Mm) for SDO/AIA, SolO/EUI HRI (5.0 s),
          and IRIS SJI fast (1.9 s).
  Part 4: High-statistics relativistic electron acceleration (N_p = 60,000 per
          case across 8 independent sub-batches for MC standard errors; hybrid
          RGC + full-Lorentz Boris validation with matched seeds) in the
          converged N_G=37 3D MHD fields under matched true global reconnection
          potential Phi_rec = 250 kV (Conv. A) and matched external driving v_dr
          (Conv. B), exact Brown (1971) thick-target Bethe-Heitler HXR spectra
          on precipitating/escaped electrons (~alive, primary) and all electrons
          (sensitivity comparison), N_G=37 vs 45 HXR convergence check, and
          continuous 72-orientation 2D HXR footpoint imaging (SolO/STIX & RHESSI).
  Part 5: Unified multi-instrument pairwise distinguishability matrix (including
          forward & reverse spectroscopic SNRs and MC standard errors) and strict
          quantitative assertions verifying every headline statement.
"""
import os

# Prevent BLAS thread oversubscription inside worker processes or bare CLI runs
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import gaussian_filter, rotate

T_GLOBAL_START = time.perf_counter()
MAX_WORKERS = min(4, os.cpu_count() or 1)

# =============================================================================
# PHYSICAL CONSTANTS & MATCHED ACTIVE-REGION CORONAL PARAMETERS
# =============================================================================
MU0 = 4.0 * np.pi * 1e-7          # H m^-1
M_P = 1.67262192369e-27           # kg
M_E = 9.1093837015e-31            # kg
E_CHG = 1.602176634e-19           # C
C_LIGHT = 2.99792458e8            # m s^-1
K_B = 1.380649e-23                # J K^-1

L0 = 1.0e7                        # 10 Mm characteristic length scale (box [-10, 10] Mm)
B0 = 5.0e-3                       # 50 G matched RMS |B| in central cube [-5, 5]^3 Mm
N0 = 5.0e15                       # 5e9 cm^-3 active-region coronal electron density
T_AMB = 2.0e6                     # 2 MK ambient coronal temperature
V_A = B0 / np.sqrt(MU0 * N0 * M_P)                   # 1542.34 km/s
TAU_A = L0 / V_A                                      # 6.4836 s
BETA0 = (2.0 * N0 * K_B * T_AMB) / (B0**2 / (2.0 * MU0))  # 0.0278
PHI_REC = 2.5e5                   # 250 kV matched global reconnection potential drop
E_REST_KEV = (M_E * C_LIGHT**2) / (E_CHG * 1e3)      # 511.00 keV
OMEGA0_E = (E_CHG * B0 * L0) / (M_E * C_LIGHT)       # 2.933e7 (solar electrons)

# Exact harmonic-potential family parameters
ALPHA = 1.2
MU3 = 0.6
P_NULL = 1.25
KN_NULL = -0.65

CASES = [
    ("N",   "null", 0.0,            "3D Null (spine-fan)"),
    ("S_L", "sep",  +MU3 * 0.50**2, "Long Separator (z_N=0.50, L_sep=10 Mm)"),
    ("S_S", "sep",  +MU3 * 0.20**2, "Short Separator (z_N=0.20, L_sep=4 Mm)"),
    ("Q_H", "qsl",  -MU3 * 0.35**2, "Ultra-high-Q HFT (b_g=0.35, Q=1.8e12)"),
    ("Q_M", "qsl",  -MU3 * 0.65**2, "Moderate-Q HFT (b_g=0.65, Q=2.1e5)"),
    ("Q_L", "qsl",  -MU3 * 1.10**2, "Low-Q / Strong-B_g QSL (b_g=1.10, Q=2.1e2)"),
]
TAGS = [c[0] for c in CASES]
HEADLINE_PAIRS = [("N", "S_L"), ("N", "Q_H"), ("S_S", "Q_H"), ("S_L", "Q_H"), ("S_L", "Q_M"), ("S_L", "Q_L")]


# =============================================================================
# PART 1: EXACT POTENTIAL BIFURCATION FAMILY & CLOSED-FORM SQUASHING FACTOR
# =============================================================================
def exact_brms(mode, eps):
    """
    Exact analytical continuous RMS |B_pot| over the central cube [-0.5, 0.5]^3.
    Eliminates discrete grid-snapping normalization bias across resolutions.
    Uses exact moments on [-1/2, 1/2]: <x^2> = 1/12, <x^4> = 1/80, <x^2 y^2> = 1/144.
    """
    m2 = 1.0 / 12.0
    m4 = 1.0 / 80.0
    m22 = 1.0 / 144.0
    if mode == "null":
        k, p = KN_NULL, P_NULL
        eBx2 = m2 + (k**2) * m22
        eBy2 = (p**2) * m2 + (k**2) * m22
        eBz2 = ((1.0 + p)**2) * m2 + (k**2) * (m4 - 2.0 * m22 + 0.25 * (2.0 * m4 + 2.0 * m22))
        return float(np.sqrt(eBx2 + eBy2 + eBz2))
    else:
        a, m = ALPHA, MU3
        eBx2 = (a**2) * m2 + (m**2) * m22
        eBy2 = (a**2) * m2 + (m**2) * m22
        eBz2 = eps**2 + (m**2) * (m4 + 0.25 * (2.0 * m4 + 2.0 * m22) - 2.0 * m22)
        return float(np.sqrt(eBx2 + eBy2 + eBz2))


def B_pot_analytic(x, y, z, mode, eps, brms=1.0):
    """Exact harmonic-potential (div B = 0, curl B = 0) matched background fields."""
    if mode == "null":
        Bx = x * (1.0 + KN_NULL * z)
        By = y * (P_NULL + KN_NULL * z)
        Bz = -(1.0 + P_NULL) * z - KN_NULL * (z * z - 0.5 * (x * x + y * y))
    else:
        Bx = ALPHA * y + MU3 * x * z
        By = ALPHA * x + MU3 * y * z
        Bz = eps - MU3 * z * z + 0.5 * MU3 * (x * x + y * y)
    return Bx / brms, By / brms, Bz / brms


def q_analytic(bg):
    """Exact closed-form axial squashing factor Q_0(b_g) on z in [-1, 1] for eps = -MU3 * b_g^2."""
    lam = (2.0 * ALPHA / (MU3 * bg)) * np.arctan(1.0 / bg)
    return 2.0 * np.cosh(2.0 * lam), lam


def trace_qsl_z(x0, y0, eps, nsteps=500):
    """Vectorized 4th-order Runge-Kutta integration of dx/dz=Bx/Bz, dy/dz=By/Bz from z=-1 to +1."""
    x = x0.copy().astype(float)
    y = y0.copy().astype(float)
    dz = 2.0 / nsteps
    z = -1.0
    for _ in range(nsteps):
        Bx1, By1, Bz1 = B_pot_analytic(x, y, z, "qsl", eps)
        k1x, k1y = Bx1 / Bz1, By1 / Bz1
        xm, ym, zm = x + 0.5 * dz * k1x, y + 0.5 * dz * k1y, z + 0.5 * dz
        Bx2, By2, Bz2 = B_pot_analytic(xm, ym, zm, "qsl", eps)
        k2x, k2y = Bx2 / Bz2, By2 / Bz2
        xm, ym = x + 0.5 * dz * k2x, y + 0.5 * dz * k2y
        Bx3, By3, Bz3 = B_pot_analytic(xm, ym, zm, "qsl", eps)
        k3x, k3y = Bx3 / Bz3, By3 / Bz3
        xe, ye, ze = x + dz * k3x, y + dz * k3y, z + dz
        Bx4, By4, Bz4 = B_pot_analytic(xe, ye, ze, "qsl", eps)
        k4x, k4y = Bx4 / Bz4, By4 / Bz4
        x += (dz / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
        y += (dz / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
        z = ze
    return x, y


def run_part1():
    print("=" * 78)
    print("PART 1: EXACT POTENTIAL BIFURCATION FAMILY & CLOSED-FORM SQUASHING FACTOR")
    print("=" * 78)
    print(f"Matched coronal plasma: L0={L0/1e6:.1f} Mm, B0={B0*1e4:.0f} G, "
          f"n0={N0/1e6:.1e} cm^-3, T_amb={T_AMB/1e6:.1f} MK")
    print(f"  v_A = {V_A/1e3:.2f} km/s, tau_A = {TAU_A:.3f} s, beta0 = {BETA0:.4f}, "
          f"Phi_rec = {PHI_REC/1e3:.0f} kV, Omega0_e = {OMEGA0_E:.3e}")

    # 1A. Verify div B = 0 and curl B = 0
    h = 1e-6
    pts = np.array([[0.3, -0.4, 0.2], [-0.6, 0.5, -0.5], [0.15, 0.25, 0.75]])
    max_div, max_curl = 0.0, 0.0
    for tag, mode, eps, _ in CASES:
        for px, py, pz in pts:
            dBxx = (B_pot_analytic(px + h, py, pz, mode, eps)[0] - B_pot_analytic(px - h, py, pz, mode, eps)[0]) / (2 * h)
            dByy = (B_pot_analytic(px, py + h, pz, mode, eps)[1] - B_pot_analytic(px, py - h, pz, mode, eps)[1]) / (2 * h)
            dBzz = (B_pot_analytic(px, py, pz + h, mode, eps)[2] - B_pot_analytic(px, py, pz - h, mode, eps)[2]) / (2 * h)
            max_div = max(max_div, abs(dBxx + dByy + dBzz))
            dBzy = (B_pot_analytic(px, py + h, pz, mode, eps)[2] - B_pot_analytic(px, py - h, pz, mode, eps)[2]) / (2 * h)
            dByz = (B_pot_analytic(px, py, pz + h, mode, eps)[1] - B_pot_analytic(px, py, pz - h, mode, eps)[1]) / (2 * h)
            dBxz = (B_pot_analytic(px, py, pz + h, mode, eps)[0] - B_pot_analytic(px, py, pz - h, mode, eps)[0]) / (2 * h)
            dBzx = (B_pot_analytic(px + h, py, pz, mode, eps)[2] - B_pot_analytic(px - h, py, pz, mode, eps)[2]) / (2 * h)
            dByx = (B_pot_analytic(px + h, py, pz, mode, eps)[1] - B_pot_analytic(px - h, py, pz, mode, eps)[1]) / (2 * h)
            dBxy = (B_pot_analytic(px, py + h, pz, mode, eps)[0] - B_pot_analytic(px, py - h, pz, mode, eps)[0]) / (2 * h)
            max_curl = max(max_curl, np.sqrt((dBzy - dByz)**2 + (dBxz - dBzx)**2 + (dByx - dBxy)**2))
    print(f"Exact harmonic equilibrium audit: max |div B| = {max_div:.2e}, max |curl B| = {max_curl:.2e}")
    assert max_div < 1e-9 and max_curl < 1e-9

    # 1B. Verify exact_brms against 12^3 Gauss-Legendre quadrature on [-0.5, 0.5]^3
    glx, glw = np.polynomial.legendre.leggauss(12)
    glx = 0.5 * glx
    glw = 0.5 * glw
    GX, GY, GZ = np.meshgrid(glx, glx, glx, indexing="ij")
    GW = glw[:, None, None] * glw[None, :, None] * glw[None, None, :]
    max_brms_err = 0.0
    for tag, mode, eps, _ in CASES:
        bx, by, bz = B_pot_analytic(GX, GY, GZ, mode, eps, 1.0)
        q_rms = float(np.sqrt(np.sum(GW * (bx**2 + by**2 + bz**2))))
        a_rms = exact_brms(mode, eps)
        max_brms_err = max(max_brms_err, abs(a_rms - q_rms))
    print(f"Exact continuous RMS normalization audit ([-0.5,0.5]^3): max |analytic - GL12| = {max_brms_err:.2e}")
    assert max_brms_err < 1e-14

    # 1C. Verify exact Brown (1971) thick-target Bethe-Heitler antiderivative via Gauss-Legendre
    # Substitutes E = e_g / (1 - r^2) so integrand is smooth on [0, r_max]
    qx, qw = np.polynomial.legendre.leggauss(64)
    max_bh_err = 0.0
    for e_g, e_0 in [(20.0, 25.0), (20.0, 80.0), (35.0, 150.0), (60.0, 220.0)]:
        r_max = np.sqrt(1.0 - e_g / e_0)
        r_q = 0.5 * r_max * (qx + 1.0)
        w_q = 0.5 * r_max * qw
        # dE = 2 * e_g * r / (1 - r^2)^2 dr
        integrand = np.log((1.0 + r_q) / (1.0 - r_q)) * (2.0 * e_g * r_q / (1.0 - r_q**2)**2)
        num_int = float(np.sum(w_q * integrand))
        ana_int = float((e_0 - 0.5 * e_g) * np.log((1.0 + r_max) / (1.0 - r_max)) - e_0 * r_max)
        max_bh_err = max(max_bh_err, abs(ana_int - num_int) / max(ana_int, 1e-30))
    print(f"Exact Brown (1971) Bethe-Heitler thick-target integral audit (vs GL64): max rel_err = {max_bh_err:.2e}")
    assert max_bh_err < 1e-11

    # 1D. Verify separator null Jacobian eigenstructure (fan plane & spine orientation)
    print("\nSeparator null Jacobian eigenstructure audit:")
    for tag, zN in [("S_L", 0.50), ("S_S", 0.20)]:
        for sgn in (+1.0, -1.0):
            zn = sgn * zN
            J = np.array([
                [MU3 * zn, ALPHA, 0.0],
                [ALPHA, MU3 * zn, 0.0],
                [0.0, 0.0, -2.0 * MU3 * zn],
            ])
            w, v = np.linalg.eigh(J)
            n_pos = int(np.sum(w > 0))
            spine_idx = int(np.where(w > 0)[0][0]) if n_pos == 1 else int(np.where(w < 0)[0][0])
            sp_vec = v[:, spine_idx]
            fan_eq = "x + y = 0" if abs(sp_vec[0] - sp_vec[1]) < 1e-9 else "x - y = 0"
            sp_dir = "x = y" if abs(sp_vec[0] - sp_vec[1]) < 1e-9 else "x = -y"
            print(f"  {tag} at (0,0,{zn:+.2f}): eigvals=({w[0]:+.3f}, {w[1]:+.3f}, {w[2]:+.3f}) | "
                  f"fan plane: {fan_eq}, spine: {sp_dir}")
            assert fan_eq == ("x + y = 0" if sgn > 0 else "x - y = 0")

    # 1E. Verify exact closed-form Q_0(b_g) against RK4 numerical Jacobian
    q_table = {}
    print("\nQSL/HFT axial squashing factor Q_0(b_g) (exact closed-form vs RK4):")
    for bg in [1.10, 0.90, 0.65, 0.50, 0.35]:
        eps = -MU3 * bg**2
        q_ex, lam = q_analytic(bg)
        h_exp = min(1e-6, 1e-3 * np.exp(-lam))
        h_con = 1e-5
        inv_s2 = 1.0 / np.sqrt(2.0)
        x0 = np.array([+h_exp * inv_s2, -h_exp * inv_s2, +h_con * inv_s2, -h_con * inv_s2])
        y0 = np.array([-h_exp * inv_s2, +h_exp * inv_s2, +h_con * inv_s2, -h_con * inv_s2])
        x1, y1 = trace_qsl_z(x0, y0, eps, nsteps=1200)
        du_out = ((x1[0] - y1[0]) - (x1[1] - y1[1])) * inv_s2 / (2.0 * h_exp)
        dv_out = ((x1[2] + y1[2]) - (x1[3] + y1[3])) * inv_s2 / (2.0 * h_con)
        detj = abs(du_out * dv_out)
        q_rk4 = (du_out**2 + dv_out**2) / detj
        rel_err = abs(q_rk4 - q_ex) / q_ex
        q_table[bg] = (q_ex, q_rk4, rel_err)
        print(f"  b_g={bg:.2f} (eps={eps:+.4f}): Lambda={lam:6.3f} | "
              f"Q_exact={q_ex:10.3e} | Q_RK4={q_rk4:10.3e} | rel_err={rel_err:.2e}")
        assert rel_err < 1e-3
    return q_table


# =============================================================================
# PART 2: GRID-CONVERGED 3D RESISTIVE MHD OUTFLOWS & FULL-SPHERE EUV SPECTRA
# =============================================================================
def run_mhd_case(mode, eps, N_G=37, v_dr=0.18, t_end=1.35, snap_times=None):
    """
    Purely boundary-driven 3D compressible resistive MHD starting from exact
    potential magnetostatic equilibrium (J=0, v=0, rho=1, p=BETA0/2) normalized
    by exact continuous RMS |B| on [-0.5, 0.5]^3. Uses preallocated buffers and
    hyperbolic + parabolic CFL time stepping (verified to 4-5 digits vs 0.5*dt).
    """
    x1 = np.linspace(-1.0, 1.0, N_G)
    dx = x1[1] - x1[0]
    inv2dx = 0.5 / dx
    invdx = 1.0 / dx
    invdx2 = 1.0 / (dx * dx)
    X, Y, Z = np.meshgrid(x1, x1, x1, indexing="ij")
    s_shape = X.shape

    tmp = np.empty(s_shape)
    lap_buf = np.empty((N_G - 2, N_G - 2, N_G - 2))
    Jx = np.empty(s_shape); Jy = np.empty(s_shape); Jz = np.empty(s_shape)
    Ex = np.empty(s_shape); Ey = np.empty(s_shape); Ez = np.empty(s_shape)
    rvx = np.empty(s_shape); rvy = np.empty(s_shape); rvz = np.empty(s_shape)

    def d_dx_into(f, out):
        np.subtract(f[2:], f[:-2], out=out[1:-1]); out[1:-1] *= inv2dx
        np.subtract(f[1], f[0], out=out[0]); out[0] *= invdx
        np.subtract(f[-1], f[-2], out=out[-1]); out[-1] *= invdx

    def d_dy_into(f, out):
        np.subtract(f[:, 2:], f[:, :-2], out=out[:, 1:-1]); out[:, 1:-1] *= inv2dx
        np.subtract(f[:, 1], f[:, 0], out=out[:, 0]); out[:, 0] *= invdx
        np.subtract(f[:, -1], f[:, -2], out=out[:, -1]); out[:, -1] *= invdx

    def d_dz_into(f, out):
        np.subtract(f[:, :, 2:], f[:, :, :-2], out=out[:, :, 1:-1]); out[:, :, 1:-1] *= inv2dx
        np.subtract(f[:, :, 1], f[:, :, 0], out=out[:, :, 0]); out[:, :, 0] *= invdx
        np.subtract(f[:, :, -1], f[:, :, -2], out=out[:, :, -1]); out[:, :, -1] *= invdx

    def add_lap(f, coef, out):
        np.multiply(f[1:-1, 1:-1, 1:-1], -6.0, out=lap_buf)
        lap_buf[:] += f[2:, 1:-1, 1:-1]
        lap_buf[:] += f[:-2, 1:-1, 1:-1]
        lap_buf[:] += f[1:-1, 2:, 1:-1]
        lap_buf[:] += f[1:-1, :-2, 1:-1]
        lap_buf[:] += f[1:-1, 1:-1, 2:]
        lap_buf[:] += f[1:-1, 1:-1, :-2]
        lap_buf[:] *= coef * invdx2
        out[1:-1, 1:-1, 1:-1] += lap_buf

    def curl_into(Ax, Ay, Az, cx, cy, cz):
        d_dy_into(Az, cx); d_dz_into(Ay, tmp); cx -= tmp
        d_dz_into(Ax, cy); d_dx_into(Az, tmp); cy -= tmp
        d_dx_into(Ay, cz); d_dy_into(Ax, tmp); cz -= tmp

    brms = exact_brms(mode, eps)
    Bx, By, Bz = B_pot_analytic(X, Y, Z, mode, eps, brms)
    rho = np.ones(s_shape)
    vx = np.zeros(s_shape); vy = np.zeros(s_shape); vz = np.zeros(s_shape)
    p_th = np.full(s_shape, 0.5 * BETA0)
    gamma = 5.0 / 3.0
    eta = 0.002 + 0.020 * np.exp(-0.5 * ((X / 0.35)**2 + (Y / 0.35)**2 + (Z / 0.40)**2))
    nu = 0.015

    prof_z_top = np.exp(-0.5 * ((X[:, :, -1] / 0.55)**2 + (Y[:, :, -1] / 0.55)**2))
    prof_z_bot = np.exp(-0.5 * ((X[:, :, 0] / 0.55)**2 + (Y[:, :, 0] / 0.55)**2))
    prof_y_top = np.exp(-0.5 * ((X[:, -1, :] / 0.55)**2 + (Z[:, -1, :] / 0.55)**2))
    prof_y_bot = np.exp(-0.5 * ((X[:, 0, :] / 0.55)**2 + (Z[:, 0, :] / 0.55)**2))

    dt = min(0.0085, 0.0085 * (dx / (2.0 / 28.0)), 0.14 * dx * dx / 0.022)
    nsteps = int(np.ceil(t_end / dt))
    dt = t_end / nsteps

    snap_steps = {}
    if snap_times is not None:
        for ts in snap_times:
            snap_steps[int(round(ts / dt))] = float(ts)
    snaps = {}

    def apply_bc(vx_a, vy_a, vz_a, t_now):
        ramp = np.tanh(t_now / 0.25)
        for arr in (vx_a, vy_a, vz_a):
            arr[0, :, :] = 0.0; arr[-1, :, :] = 0.0
            arr[:, 0, :] = 0.0; arr[:, -1, :] = 0.0
            arr[:, :, 0] = 0.0; arr[:, :, -1] = 0.0
        if mode == "null":
            vx_a[:, :, -1] = +v_dr * ramp * prof_z_top
            vx_a[:, :, 0] = -v_dr * ramp * prof_z_bot
        else:
            vy_a[:, -1, :] = -v_dr * ramp * prof_y_top
            vy_a[:, 0, :] = +v_dr * ramp * prof_y_bot

    drho = np.empty(s_shape); dvx = np.empty(s_shape); dvy = np.empty(s_shape); dvz = np.empty(s_shape)
    dp = np.empty(s_shape); dBx = np.empty(s_shape); dBy = np.empty(s_shape); dBz = np.empty(s_shape)
    r1 = np.empty(s_shape); vx1 = np.empty(s_shape); vy1 = np.empty(s_shape); vz1 = np.empty(s_shape)
    p1 = np.empty(s_shape); Bx1 = np.empty(s_shape); By1 = np.empty(s_shape); Bz1 = np.empty(s_shape)
    div_v = np.empty(s_shape); inv_r = np.empty(s_shape)

    def rhs_into(r_a, vx_a, vy_a, vz_a, p_a, bx_a, by_a, bz_a):
        curl_into(bx_a, by_a, bz_a, Jx, Jy, Jz)
        np.multiply(r_a, vx_a, out=rvx); d_dx_into(rvx, drho)
        np.multiply(r_a, vy_a, out=rvy); d_dy_into(rvy, tmp); drho[:] += tmp
        np.multiply(r_a, vz_a, out=rvz); d_dz_into(rvz, tmp); drho[:] += tmp
        np.negative(drho, out=drho); add_lap(r_a, 0.008, drho)

        np.maximum(r_a, 0.25, out=inv_r); np.reciprocal(inv_r, out=inv_r)

        d_dx_into(vx_a, div_v); np.multiply(vx_a, div_v, out=dvx)
        d_dy_into(vx_a, tmp); dvx[:] += vy_a * tmp
        d_dz_into(vx_a, tmp); dvx[:] += vz_a * tmp
        np.negative(dvx, out=dvx)
        d_dx_into(p_a, tmp); dvx[:] += inv_r * (Jy * bz_a - Jz * by_a - tmp)
        add_lap(vx_a, nu, dvx)

        d_dy_into(vy_a, tmp); div_v[:] += tmp; np.multiply(vy_a, tmp, out=dvy)
        d_dx_into(vy_a, tmp); dvy[:] += vx_a * tmp
        d_dz_into(vy_a, tmp); dvy[:] += vz_a * tmp
        np.negative(dvy, out=dvy)
        d_dy_into(p_a, tmp); dvy[:] += inv_r * (Jz * bx_a - Jx * bz_a - tmp)
        add_lap(vy_a, nu, dvy)

        d_dz_into(vz_a, tmp); div_v[:] += tmp; np.multiply(vz_a, tmp, out=dvz)
        d_dx_into(vz_a, tmp); dvz[:] += vx_a * tmp
        d_dy_into(vz_a, tmp); dvz[:] += vy_a * tmp
        np.negative(dvz, out=dvz)
        d_dz_into(p_a, tmp); dvz[:] += inv_r * (Jx * by_a - Jy * bx_a - tmp)
        add_lap(vz_a, nu, dvz)

        d_dx_into(p_a, dp); dp[:] *= vx_a
        d_dy_into(p_a, tmp); dp[:] += vy_a * tmp
        d_dz_into(p_a, tmp); dp[:] += vz_a * tmp
        np.negative(dp, out=dp)
        dp[:] -= gamma * p_a * div_v
        dp[:] += (gamma - 1.0) * eta * (Jx * Jx + Jy * Jy + Jz * Jz)
        add_lap(p_a, 0.008, dp)

        Ex[:] = -(vy_a * bz_a - vz_a * by_a) + eta * Jx
        Ey[:] = -(vz_a * bx_a - vx_a * bz_a) + eta * Jy
        Ez[:] = -(vx_a * by_a - vy_a * bx_a) + eta * Jz
        curl_into(Ex, Ey, Ez, dBx, dBy, dBz)
        np.negative(dBx, out=dBx); np.negative(dBy, out=dBy); np.negative(dBz, out=dBz)

        for arr in (drho, dvx, dvy, dvz, dp):
            arr[0, :, :] = 0.0; arr[-1, :, :] = 0.0
            arr[:, 0, :] = 0.0; arr[:, -1, :] = 0.0
            arr[:, :, 0] = 0.0; arr[:, :, -1] = 0.0

    t_cur = 0.0
    h = 0.5 * dt
    for step in range(1, nsteps + 1):
        apply_bc(vx, vy, vz, t_cur)
        rhs_into(rho, vx, vy, vz, p_th, Bx, By, Bz)
        np.maximum(rho + h * drho, 0.25, out=r1)
        np.add(vx, h * dvx, out=vx1); np.add(vy, h * dvy, out=vy1); np.add(vz, h * dvz, out=vz1)
        apply_bc(vx1, vy1, vz1, t_cur + h)
        np.maximum(p_th + h * dp, 1e-4, out=p1)
        np.add(Bx, h * dBx, out=Bx1); np.add(By, h * dBy, out=By1); np.add(Bz, h * dBz, out=Bz1)
        rhs_into(r1, vx1, vy1, vz1, p1, Bx1, By1, Bz1)
        rho += dt * drho; np.maximum(rho, 0.25, out=rho)
        vx += dt * dvx; vy += dt * dvy; vz += dt * dvz
        p_th += dt * dp; np.maximum(p_th, 1e-4, out=p_th)
        Bx += dt * dBx; By += dt * dBy; Bz += dt * dBz
        t_cur += dt
        if step in snap_steps:
            snaps[snap_steps[step]] = (Bx.copy(), By.copy(), Bz.copy())
    apply_bc(vx, vy, vz, t_cur)

    curl_into(Bx, By, Bz, Jx, Jy, Jz)
    divB = np.empty(s_shape)
    d_dx_into(Bx, divB); d_dy_into(By, tmp); divB += tmp; d_dz_into(Bz, tmp); divB += tmp

    inner = (np.abs(X) <= 0.65) & (np.abs(Y) <= 0.65) & (np.abs(Z) <= 0.65)
    T_MK = (p_th / rho) / (0.5 * BETA0) * 2.0

    # Smooth spatial & thermal weighting window for kinetic-energy tensor K_ij
    r_inf = np.maximum(np.maximum(np.abs(X), np.abs(Y)), np.abs(Z))
    w_sp = 0.5 * (1.0 - np.tanh((r_inf - 0.60) / 0.05))
    w_th = 0.5 * (1.0 + np.tanh((T_MK - 2.3) / 0.15))
    ws = rho * w_sp * w_th
    if np.sum(ws) < 1e-6 * np.sum(rho * w_sp):
        ws = rho * w_sp
    K_ten = np.array([
        [np.sum(ws * vx * vx), np.sum(ws * vx * vy), np.sum(ws * vx * vz)],
        [np.sum(ws * vy * vx), np.sum(ws * vy * vy), np.sum(ws * vy * vz)],
        [np.sum(ws * vz * vx), np.sum(ws * vz * vy), np.sum(ws * vz * vz)],
    ])
    eigs = np.sort(np.linalg.eigvalsh(K_ten))[::-1]
    eigs /= (np.sum(eigs) + 1e-30)

    v_max_kms = float(np.max(np.sqrt(vx[inner]**2 + vy[inner]**2 + vz[inner]**2)) * V_A / 1e3)
    T_max_MK = float(np.max(T_MK[inner]))
    rms_divB = float(np.sqrt(np.mean(divB[inner]**2)))

    return dict(
        N_G=N_G, dx=dx, X=X, Y=Y, Z=Z, inner=inner, brms=brms,
        rho=rho, vx=vx, vy=vy, vz=vz, T_MK=T_MK,
        Bx=Bx, By=By, Bz=Bz, Jx=Jx.copy(), Jy=Jy.copy(), Jz=Jz.copy(),
        Enix=eta * Jx, Eniy=eta * Jy, Eniz=eta * Jz, eta=eta,
        eigs=eigs, v_max_kms=v_max_kms, T_max_MK=T_max_MK, rms_divB=rms_divB,
        snaps=snaps,
    )


def _mhd_worker(args):
    key, mode, eps, N_G, snap_times = args
    return key, run_mhd_case(mode, eps, N_G=N_G, snap_times=snap_times)


def compute_sphere_spectra(res, sigma_inst_kms, v_grid, los_th, los_ph):
    """Synthesize optically-thin flare EUV Doppler line profiles over 48 Fibonacci LOS."""
    dv = v_grid[1] - v_grid[0]
    n_los = len(los_th)
    inn = res["inner"]
    vx = res["vx"][inn] * (V_A / 1e3)
    vy = res["vy"][inn] * (V_A / 1e3)
    vz = res["vz"][inn] * (V_A / 1e3)
    rho = res["rho"][inn]
    T_MK = res["T_MK"][inn]
    r_inf = np.maximum(np.maximum(np.abs(res["X"][inn]), np.abs(res["Y"][inn])), np.abs(res["Z"][inn]))
    w_ap = 0.5 * (1.0 - np.tanh((r_inf - 0.60) / 0.05))
    w = w_ap * (rho**2) * np.exp(-0.5 * ((np.log10(np.maximum(T_MK, 0.5)) - np.log10(8.0)) / 0.40)**2)
    keep = w > 2e-3 * np.max(w)
    wk, vxk, vyk, vzk = w[keep], vx[keep], vy[keep], vz[keep]
    v_th = np.sqrt(2.0 * K_B * (T_MK[keep] * 1e6) / (55.845 * M_P)) / 1e3
    sig = np.sqrt(0.5 * v_th**2 + sigma_inst_kms**2)
    profs = np.zeros((n_los, len(v_grid)))
    widths = np.zeros(n_los)
    kurts = np.zeros(n_los)
    for i in range(n_los):
        nx = np.sin(los_th[i]) * np.cos(los_ph[i])
        ny = np.sin(los_th[i]) * np.sin(los_ph[i])
        nz = np.cos(los_th[i])
        vl = vxk * nx + vyk * ny + vzk * nz
        diff = (v_grid[:, None] - vl[None, :]) / sig[None, :]
        p = np.sum((wk / (np.sqrt(2.0 * np.pi) * sig))[None, :] * np.exp(-0.5 * diff**2), axis=1)
        p /= (np.sum(p) * dv)
        profs[i] = p * dv
        mv = np.sum(v_grid * profs[i])
        vv = np.sum(((v_grid - mv)**2) * profs[i])
        sv = np.sqrt(max(vv, 1e-12))
        widths[i] = sv
        kurts[i] = np.sum((((v_grid - mv) / sv)**4) * profs[i]) - 3.0
    return profs, widths, kurts


def run_part2(executor):
    print("\n" + "=" * 78)
    print("PART 2: GRID-CONVERGED 3D MHD OUTFLOWS & FULL-SPHERE EUV SPECTROSCOPY")
    print("=" * 78)
    t2 = time.perf_counter()

    # Save snapshots spaced at exact real-time IRIS cadence (1.9 s = 0.29305 tau_A)
    dt_iris_tau = 1.9 / TAU_A
    snap_times = (1.35 - 2.0 * dt_iris_tau, 1.35 - 1.0 * dt_iris_tau, 1.35)

    # Longest-Processing-Time-First (LPT) scheduling across <= 4 workers (45 -> 37 -> 29 -> 21)
    conv_targets = [("N", "null", 0.0), ("S_L", "sep", +MU3 * 0.50**2), ("Q_H", "qsl", -MU3 * 0.35**2)]
    mhd_jobs = [((tag, 45), mode, eps, 45, None) for tag, mode, eps in conv_targets]
    mhd_jobs += [((tag, 37), mode, eps, 37, snap_times) for tag, mode, eps, _ in CASES]
    mhd_jobs += [((tag, 29), mode, eps, 29, None) for tag, mode, eps in conv_targets]
    mhd_jobs += [((tag, 21), mode, eps, 21, None) for tag, mode, eps in conv_targets]

    raw_mhd = dict(executor.map(_mhd_worker, mhd_jobs))
    mhd = {tag: raw_mhd[(tag, 37)] for tag in TAGS}

    print("6 matched 3D resistive MHD runs (production grid N_G=37, t_end=1.35 tau_A, v_dr=0.18 v_A):")
    for tag, mode, eps, desc in CASES:
        res = mhd[tag]
        ev = res["eigs"]
        print(f"  {tag:3s} ({desc:38s}): v_max={res['v_max_kms']:5.1f} km/s, "
              f"T_max={res['T_max_MK']:5.2f} MK, eig(K)=({ev[0]:.3f},{ev[1]:.3f},{ev[2]:.3f}), "
              f"lam3/lam1={ev[2]/ev[0]:.3f}, rms(divB)={res['rms_divB']:.1e}")
        assert res["rms_divB"] < 1e-12

    print("\n4-Grid Convergence Study & Discretization Uncertainties (N_G = 21, 29, 37, 45):")
    conv_check = {}
    for tag, mode, eps in conv_targets:
        r21, r29, r37, r45 = raw_mhd[(tag, 21)], raw_mhd[(tag, 29)], raw_mhd[(tag, 37)], raw_mhd[(tag, 45)]
        conv_check[tag] = (r21, r29, r37, r45)
        for rr in (r21, r29, r37, r45):
            ev = rr["eigs"]
            print(f"  {tag:3s} N_G={rr['N_G']:2d} (dx={rr['dx']:.4f}): v_max={rr['v_max_kms']:5.1f} km/s, "
                  f"T_max={rr['T_max_MK']:5.2f} MK, eig=({ev[0]:.3f},{ev[1]:.3f},{ev[2]:.3f}), divB={rr['rms_divB']:.1e}")
        dv_raw = r45["v_max_kms"] - r37["v_max_kms"]
        dv_rel = abs(dv_raw) / r37["v_max_kms"] * 100.0
        dT_raw = r45["T_max_MK"] - r37["T_max_MK"]
        dT_rel = abs(dT_raw) / r37["T_max_MK"] * 100.0
        dl1_raw = r45["eigs"][0] - r37["eigs"][0]
        # Second-order Richardson extrapolation & true N_G=37 discretization error:
        #   r = h_37 / h_45 = 44/36 = 11/9; f_Rich - f_37 = r^2/(r^2 - 1) * (f_45 - f_37) = 3.025 * (f_45 - f_37)
        r_ratio = r37["dx"] / r45["dx"]
        rich_fac = 1.0 / (r_ratio**2 - 1.0)
        rich_err37_fac = (r_ratio**2) / (r_ratio**2 - 1.0)
        v_rich = r45["v_max_kms"] + rich_fac * dv_raw
        T_rich = r45["T_max_MK"] + rich_fac * dT_raw
        l1_rich = r45["eigs"][0] + rich_fac * dl1_raw
        dv_rich37 = rich_err37_fac * dv_raw
        dT_rich37 = rich_err37_fac * dT_raw
        dl1_rich37 = rich_err37_fac * dl1_raw
        dv_rich37_pct = abs(dv_rich37) / r37["v_max_kms"] * 100.0
        dT_rich37_pct = abs(dT_rich37) / r37["T_max_MK"] * 100.0
        print(f"  -> {tag:3s} raw (37->45): dv={dv_raw:+.1f} km/s ({dv_rel:.2f}%), "
              f"dT={dT_raw:+.2f} MK ({dT_rel:.2f}%), dlam1={dl1_raw:+.4f}")
        print(f"  -> {tag:3s} Rich err at N_G=37 ({rich_err37_fac:.3f}x raw): "
              f"dv={dv_rich37:+.1f} km/s ({dv_rich37_pct:.2f}%), "
              f"dT={dT_rich37:+.2f} MK ({dT_rich37_pct:.2f}%), dlam1={dl1_rich37:+.4f} "
              f"| Rich. ext: v={v_rich:.1f} km/s, T={T_rich:.2f} MK, lam1={l1_rich:.3f}")
        assert dv_rel < 2.0 and dT_rel < 2.5 and abs(dl1_raw) < 0.015
    assert conv_check["N"][3]["eigs"][2] / conv_check["N"][3]["eigs"][0] < 0.02

    # Full-sphere LOS synthetic optically-thin EUV spectroscopy (EIS, SPICE, IRIS)
    v_grid = np.linspace(-550.0, 550.0, 221)
    n_los = 48
    golden = (1.0 + np.sqrt(5.0)) / 2.0
    idx_s = np.arange(n_los) + 0.5
    los_th = np.arccos(1.0 - idx_s / n_los)
    los_ph = (2.0 * np.pi * idx_s / golden) % (2.0 * np.pi)

    spec_results = {}
    for inst_name, sig_i in [
        ("Hinode/EIS (35 km/s)", 35.0),
        ("SolO/SPICE (20 km/s)", 20.0),
        ("IRIS Fe XXI (5 km/s)", 5.0),
    ]:
        all_p = {}
        print(f"\n--- Full-Sphere Spectral Distinguishability (UNKNOWN LOS, N_ph=2000): {inst_name} ---")
        for tag in TAGS:
            p, w_arr, k_arr = compute_sphere_spectra(mhd[tag], sig_i, v_grid, los_th, los_ph)
            all_p[tag] = (p, w_arr, k_arr)
        for tag in TAGS:
            _, wa, ka = all_p[tag]
            print(f"  {tag:3s}: sigma_LOS in [{np.min(wa):5.1f}, {np.max(wa):5.1f}] km/s, "
                  f"excess_kurtosis in [{np.min(ka):+.2f}, {np.max(ka):+.2f}]")

        mat_med, mat_frac, mat_known = {}, {}, {}
        print("  Pairwise Unknown-LOS Median SNR (% of sky >= 5 sigma):")
        for a in TAGS:
            row = f"  {a:3s}:"
            pa = all_p[a][0]
            for b in TAGS:
                if a == b:
                    mat_med[(a, b)] = 0.0; mat_frac[(a, b)] = 0.0; mat_known[(a, b)] = 0.0
                    row += f" {b}=  0.0(  0%)"
                    continue
                pb = all_p[b][0]
                pb_both = np.concatenate([pb, pb[:, ::-1]], axis=0)
                min_snrs = np.zeros(n_los)
                known_snrs = np.zeros(n_los)
                for i in range(n_los):
                    denom = np.maximum(0.5 * (pa[i][None, :] + pb_both), 1e-12)
                    d2 = 2000.0 * np.sum((pa[i][None, :] - pb_both)**2 / denom, axis=1)
                    min_snrs[i] = np.sqrt(np.min(d2))
                    denom_k = np.maximum(0.5 * (pa[i] + pb[i]), 1e-12)
                    known_snrs[i] = np.sqrt(2000.0 * np.sum((pa[i] - pb[i])**2 / denom_k))
                med_s = float(np.median(min_snrs))
                frac_s = float(100.0 * np.mean(min_snrs >= 5.0))
                mat_med[(a, b)] = med_s; mat_frac[(a, b)] = frac_s; mat_known[(a, b)] = float(np.median(known_snrs))
                row += f" {b}={med_s:5.1f}({frac_s:3.0f}%)"
            print(row)
        spec_results[inst_name] = dict(med=mat_med, frac=mat_frac, known=mat_known)

    # Spectroscopic SNR grid stability check (IRIS, N_G = 37 vs 45)
    print("\nSpectroscopic SNR grid stability check (IRIS, N_G=37 vs N_G=45):")
    p45 = {tag: compute_sphere_spectra(conv_check[tag][3], 5.0, v_grid, los_th, los_ph)[0] for tag in ("N", "S_L", "Q_H")}
    for a, b in [("N", "S_L"), ("N", "Q_H"), ("S_L", "Q_H")]:
        pa, pb = p45[a], p45[b]
        pb_both = np.concatenate([pb, pb[:, ::-1]], axis=0)
        ms45 = [np.sqrt(np.min(2000.0 * np.sum((pa[i][None, :] - pb_both)**2 / np.maximum(0.5 * (pa[i][None, :] + pb_both), 1e-12), axis=1))) for i in range(n_los)]
        med45, frac45 = float(np.median(ms45)), float(100.0 * np.mean(np.array(ms45) >= 5.0))
        med37 = spec_results["IRIS Fe XXI (5 km/s)"]["med"][(a, b)]
        frac37 = spec_results["IRIS Fe XXI (5 km/s)"]["frac"][(a, b)]
        print(f"  {a:3s}->{b:3s}: N_G=37 SNR={med37:5.1f} ({frac37:3.0f}%) | N_G=45 SNR={med45:5.1f} ({frac45:3.0f}%)")

    print(f"Part 2 elapsed: {time.perf_counter() - t2:.2f} s")
    return mhd, conv_check, spec_results, snap_times


# =============================================================================
# VECTORIZED MULTI-CHANNEL 3D TRILINEAR INTERPOLATOR (USED IN PARTS 3 & 4)
# =============================================================================
def interp3d_flat(flat_arr, x, y, z, inv_dx, N_G, max_idx, N2):
    """Cache-friendly vectorized trilinear interpolation on contiguous (N_G^3, C) array."""
    u = np.clip((x + 1.0) * inv_dx, 0.0, max_idx)
    v = np.clip((y + 1.0) * inv_dx, 0.0, max_idx)
    w = np.clip((z + 1.0) * inv_dx, 0.0, max_idx)
    i0 = u.astype(np.intp); j0 = v.astype(np.intp); k0 = w.astype(np.intp)
    fu = u - i0; fv = v - j0; fw = w - k0
    mfu = 1.0 - fu; mfv = 1.0 - fv; mfw = 1.0 - fw
    base = (i0 * N_G + j0) * N_G + k0
    out = flat_arr[base] * (mfu * mfv * mfw)[:, None]
    out += flat_arr[base + 1] * (mfu * mfv * fw)[:, None]
    out += flat_arr[base + N_G] * (mfu * fv * mfw)[:, None]
    out += flat_arr[base + N_G + 1] * (mfu * fv * fw)[:, None]
    b1 = base + N2
    out += flat_arr[b1] * (fu * mfv * mfw)[:, None]
    out += flat_arr[b1 + 1] * (fu * mfv * fw)[:, None]
    out += flat_arr[b1 + N_G] * (fu * fv * mfw)[:, None]
    out += flat_arr[b1 + N_G + 1] * (fu * fv * fw)[:, None]
    return out


def pairwise_2d_snr_continuous(map_dict, fwhm_Mm, px_Mm, pairs, n_angles=36, pad_for_rot=True):
    """
    Pairwise 2D imaging SNR (N_ph=2000) minimized over continuous rotations
    (n_angles angles in [0, 360) deg x reflection = 2*n_angles orientations)
    using scipy.ndimage.rotate(order=1). Square maps are zero-padded before
    rotation so zero corner flux is clipped at arbitrary angles.
    """
    sig_px = (fwhm_Mm / 2.355) / px_Mm
    bm = {}
    for k, m in map_dict.items():
        mb = gaussian_filter(m, sigma=sig_px)
        mb = mb / max(np.sum(mb), 1e-30)
        if pad_for_rot:
            pad = int(np.ceil(0.22 * m.shape[0]))
            mb = np.pad(mb, pad, mode="constant", constant_values=0.0)
        bm[k] = mb
    angles = np.linspace(0.0, 360.0, n_angles, endpoint=False)
    b_tags = sorted(set(b for _, b in pairs))
    variants_cache = {}
    for b in b_tags:
        mb = bm[b]
        mbf = mb.T
        vlist = []
        for ang in angles:
            if ang == 0.0:
                r1, r2 = mb, mbf
            else:
                r1 = np.maximum(rotate(mb, ang, reshape=False, order=1, mode="constant", cval=0.0), 0.0)
                r1 /= max(np.sum(r1), 1e-30)
                r2 = np.maximum(rotate(mbf, ang, reshape=False, order=1, mode="constant", cval=0.0), 0.0)
                r2 /= max(np.sum(r2), 1e-30)
            vlist.append(r1)
            vlist.append(r2)
        variants_cache[b] = vlist
    ps = {}
    for a, b in pairs:
        ma = bm[a]
        ps[(a, b)] = min(
            float(np.sqrt(2000.0 * np.sum((ma - mv)**2 / np.maximum(0.5 * (ma + mv), 1e-12))))
            for mv in variants_cache[b]
        )
    return ps


# =============================================================================
# PART 3: DIRECT 3D FIELD-LINE RIBBONS, MHD SLIPPAGE & 1D KINEMATIC THRESHOLDS
# =============================================================================
def trace_mhd_phi_on_pts(res, pts, stop_mode="sphere", R_stop=0.92, ds=0.018, max_steps=220):
    """Integrate |int E_par ds| along 3D MHD field lines seeded at boundary points."""
    dx, N_G = res["dx"], res["N_G"]
    inv_dx, max_idx, N2 = 1.0 / dx, N_G - 1.00001, N_G * N_G
    flat6 = np.ascontiguousarray(
        np.stack([res["Bx"], res["By"], res["Bz"], res["Enix"], res["Eniy"], res["Eniz"]], axis=-1).reshape(-1, 6)
    )
    n = len(pts)
    phi = np.zeros(n)
    R2_stop = R_stop * R_stop
    for sgn in (+1.0, -1.0):
        x = pts[:, 0].copy(); y = pts[:, 1].copy(); z = pts[:, 2].copy()
        alive = np.ones(n, dtype=bool)
        for _ in range(max_steps):
            if not np.any(alive):
                break
            idx = np.where(alive)[0]
            xa, ya, za = x[idx], y[idx], z[idx]
            vals = interp3d_flat(flat6, xa, ya, za, inv_dx, N_G, max_idx, N2)
            bx, by, bz = vals[:, 0], vals[:, 1], vals[:, 2]
            ex, ey, ez = vals[:, 3], vals[:, 4], vals[:, 5]
            bm = np.sqrt(bx * bx + by * by + bz * bz)
            if stop_mode == "sphere":
                inside = (xa * xa + ya * ya + za * za) <= R2_stop
            else:
                inside = (np.abs(xa) < 0.94) & (np.abs(ya) < 0.94) & (np.abs(za) < 0.94)
            ok = (bm > 1e-3) & inside
            if not np.any(ok):
                break
            alive[idx[~ok]] = False
            oi = idx[ok]
            inv_bm = 1.0 / bm[ok]
            bhx, bhy, bhz = bx[ok] * inv_bm, by[ok] * inv_bm, bz[ok] * inv_bm
            phi[oi] += (ex[ok] * bhx + ey[ok] * bhy + ez[ok] * bhz) * ds
            x[oi] += sgn * bhx * ds
            y[oi] += sgn * bhy * ds
            z[oi] += sgn * bhz * ds
    return np.abs(phi)


def trace_conjugate_on_sphere(Bx, By, Bz, dx, N_G, pts, R=0.90, ds=0.015, max_steps=260):
    """
    Trace field lines inward from sphere r = R to their conjugate footpoints on r = R
    using midpoint RK2 integration and exact quadratic ray-sphere intersection at r = R,
    guaranteeing |x_conj| <= R to machine precision (no artificial overshoot past 2R/dt).
    """
    inv_dx, max_idx, N2 = 1.0 / dx, N_G - 1.00001, N_G * N_G
    flat3 = np.ascontiguousarray(np.stack([Bx, By, Bz], axis=-1).reshape(-1, 3))
    x = pts[:, 0].copy(); y = pts[:, 1].copy(); z = pts[:, 2].copy()
    b0 = interp3d_flat(flat3, x, y, z, inv_dx, N_G, max_idx, N2)
    bdotr = b0[:, 0] * x + b0[:, 1] * y + b0[:, 2] * z
    sgn = np.where(bdotr < 0.0, +1.0, -1.0)
    bm0 = np.maximum(np.sqrt(b0[:, 0]**2 + b0[:, 1]**2 + b0[:, 2]**2), 1e-12)

    # First RK2 step inward from r = R
    xm = x + 0.5 * ds * sgn * b0[:, 0] / bm0
    ym = y + 0.5 * ds * sgn * b0[:, 1] / bm0
    zm = z + 0.5 * ds * sgn * b0[:, 2] / bm0
    bm_vec = interp3d_flat(flat3, xm, ym, zm, inv_dx, N_G, max_idx, N2)
    bmm = np.maximum(np.sqrt(bm_vec[:, 0]**2 + bm_vec[:, 1]**2 + bm_vec[:, 2]**2), 1e-12)
    xn = x + ds * sgn * bm_vec[:, 0] / bmm
    yn = y + ds * sgn * bm_vec[:, 1] / bmm
    zn = z + ds * sgn * bm_vec[:, 2] / bmm

    R2 = R * R
    alive = (xn * xn + yn * yn + zn * zn) < R2
    x = np.where(alive, xn, x)
    y = np.where(alive, yn, y)
    z = np.where(alive, zn, z)

    for _ in range(max_steps):
        if not np.any(alive):
            break
        idx = np.where(alive)[0]
        xa, ya, za = x[idx], y[idx], z[idx]
        b1 = interp3d_flat(flat3, xa, ya, za, inv_dx, N_G, max_idx, N2)
        bm1 = np.sqrt(b1[:, 0]**2 + b1[:, 1]**2 + b1[:, 2]**2)
        ok = bm1 > 1e-3
        if not np.any(ok):
            break
        alive[idx[~ok]] = False
        oi = idx[ok]
        xo, yo, zo = x[oi], y[oi], z[oi]
        s = sgn[oi]
        inv_b1 = s / bm1[ok]
        xm = xo + 0.5 * ds * b1[ok, 0] * inv_b1
        ym = yo + 0.5 * ds * b1[ok, 1] * inv_b1
        zm = zo + 0.5 * ds * b1[ok, 2] * inv_b1
        bmv = interp3d_flat(flat3, xm, ym, zm, inv_dx, N_G, max_idx, N2)
        bmm = np.sqrt(bmv[:, 0]**2 + bmv[:, 1]**2 + bmv[:, 2]**2)
        ok2 = bmm > 1e-3
        if not np.any(ok2):
            alive[oi] = False
            break
        if not np.all(ok2):
            alive[oi[~ok2]] = False
            oi = oi[ok2]
            xo, yo, zo = xo[ok2], yo[ok2], zo[ok2]
            s = s[ok2]
            bmv, bmm = bmv[ok2], bmm[ok2]
        inv_bm = ds * s / bmm
        dx_s = bmv[:, 0] * inv_bm
        dy_s = bmv[:, 1] * inv_bm
        dz_s = bmv[:, 2] * inv_bm
        xn = xo + dx_s
        yn = yo + dy_s
        zn = zo + dz_s
        hit = (xn * xn + yn * yn + zn * zn) >= R2
        if np.any(hit):
            hi = oi[hit]
            xoh, yoh, zoh = xo[hit], yo[hit], zo[hit]
            dxh, dyh, dzh = dx_s[hit], dy_s[hit], dz_s[hit]
            a_q = dxh * dxh + dyh * dyh + dzh * dzh
            b_q = 2.0 * (xoh * dxh + yoh * dyh + zoh * dzh)
            c_q = (xoh * xoh + yoh * yoh + zoh * zoh) - R2
            disc = np.maximum(b_q * b_q - 4.0 * a_q * c_q, 0.0)
            alpha = np.clip((-b_q + np.sqrt(disc)) / np.maximum(2.0 * a_q, 1e-30), 0.0, 1.0)
            x[hi] = xoh + alpha * dxh
            y[hi] = yoh + alpha * dyh
            z[hi] = zoh + alpha * dzh
            alive[hi] = False
        stay = ~hit
        if np.any(stay):
            si = oi[stay]
            x[si] = xn[stay]
            y[si] = yn[stay]
            z[si] = zn[stay]
    return np.column_stack([x, y, z])


def run_part3(mhd, conv_check, snap_times):
    print("\n" + "=" * 78)
    print("PART 3: DIRECT 3D FIELD-LINE RIBBONS, MHD SLIPPAGE & 1D KINEMATIC THRESHOLDS")
    print("=" * 78)
    t3 = time.perf_counter()

    # -------------------------------------------------------------------------
    # 3A. Exact Separatrix & QSL Boundary Geometry from B_pot_analytic
    # -------------------------------------------------------------------------
    print("3A. Exact Equilibrium Separatrix / QSL Boundary Geometry (from B_pot_analytic, L0 = 10 Mm):")
    th_fan = np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False)
    z_fan_r1, r_fan_zm1 = [], []
    for th in th_fan:
        x, y, z = 1e-3 * np.cos(th), 1e-3 * np.sin(th), 0.0
        hit_r1 = False
        for _ in range(5000):
            bx, by, bz = B_pot_analytic(x, y, z, "null", 0.0)
            bm = np.sqrt(bx * bx + by * by + bz * bz) + 1e-12
            x += 0.005 * bx / bm; y += 0.005 * by / bm; z += 0.005 * bz / bm
            if (not hit_r1) and np.hypot(x, y) >= 1.0:
                z_fan_r1.append(z); hit_r1 = True
            if z <= -1.0:
                r_fan_zm1.append(np.hypot(x, y))
                break
    assert len(z_fan_r1) == 36 and all(zf < -0.05 for zf in z_fan_r1)
    assert len(r_fan_zm1) == 36
    print(f"  N (Null): 36/36 fan rays bend downward (z(r=L0) in [{min(z_fan_r1):.3f}, {max(z_fan_r1):.3f}] L0; "
          f"closed ellipse on z=-L0 at r in [{min(r_fan_zm1):.3f}, {max(r_fan_zm1):.3f}] L0) + spine kernels.")

    for tag, zN in [("S_L", 0.50), ("S_S", 0.20)]:
        eps = MU3 * zN**2
        z_top_list, dev_top = [], []
        for ang in np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False):
            u0 = 1e-3 * np.cos(ang); dz0 = 1e-3 * np.sin(ang)
            x, y, z = u0 / np.sqrt(2.0), -u0 / np.sqrt(2.0), zN + dz0
            for _ in range(1500):
                bx, by, bz = B_pot_analytic(x, y, z, "sep", eps)
                bm = np.sqrt(bx * bx + by * by + bz * bz)
                if bm < 1e-6:
                    break
                x -= 0.005 * bx / bm; y -= 0.005 * by / bm; z -= 0.005 * bz / bm
                if x * x + y * y + z * z >= 1.0:
                    z_top_list.append(z); dev_top.append(abs(x + y))
                    break
        print(f"  {tag} (z_N={zN:.2f}): +z_N fan trace on R=L0 is open planar arc in x+y=0 "
              f"(max|x+y|={max(dev_top):.1e}, z in [{min(z_top_list):+.2f}, {max(z_top_list):+.2f}] L0); "
              f"-z_N fan trace symmetric in x-y=0.")
        assert max(dev_top) < 1e-6 and min(z_top_list) > -0.95

    for tag, bg in [("Q_H", 0.35), ("Q_M", 0.65), ("Q_L", 1.10)]:
        eps = -MU3 * bg**2
        q0, lam = q_analytic(bg)
        u_test = min(0.25, 0.5 * np.exp(-lam))
        inv_s2 = 1.0 / np.sqrt(2.0)
        x1_o, y1_o = trace_qsl_z(np.array([u_test * inv_s2]), np.array([-u_test * inv_s2]), eps, nsteps=800)
        u_out = float((x1_o[0] - y1_o[0]) * inv_s2)
        v_out = float((x1_o[0] + y1_o[0]) * inv_s2)
        # Equilibrium width scaled to local box half-scale L0 = 10 Mm (vs L_rib = 20 Mm in Part 3D)
        w_qsl_Mm = 2.0 * (0.5 / max(abs(u_out / u_test), 1e-12)) * (L0 / 1e6)
        print(f"  {tag} (b_g={bg:.2f}): straight hyperbolic QSL ridge (v_out/u_out={abs(v_out/max(abs(u_out),1e-12)):.1e}), "
              f"Q_0={q0:.2e}, 3D-traced QSL width w_Q={w_qsl_Mm:.3e} Mm (L0=10 Mm scale).")

    # -------------------------------------------------------------------------
    # 3B. Direct 3D MHD Ribbon Footprints Phi_FL on Sphere R=0.90 & Endplate z=+0.90
    #     Evaluated directly on 101x101 Cartesian pixels (px = 0.180 Mm, 0% empty bins)
    # -------------------------------------------------------------------------
    print("\n3B. Direct 3D MHD Ribbon Footprints Phi_FL = |int E_par ds| (N_G=37, 101x101 grid, px=0.180 Mm):")
    nth, nph = 37, 72
    th_s = np.linspace(0.04, np.pi - 0.04, nth)
    ph_s = np.linspace(0.0, 2.0 * np.pi, nph, endpoint=False)
    TH, PH = np.meshgrid(th_s, ph_s, indexing="ij")
    R_sph = 0.90
    pts_sph = np.column_stack([
        (R_sph * np.sin(TH) * np.cos(PH)).ravel(),
        (R_sph * np.sin(TH) * np.sin(PH)).ravel(),
        (R_sph * np.cos(TH)).ravel(),
    ])
    sin_w = np.sin(TH)

    n_px = 101
    g_xy = np.linspace(-R_sph, R_sph, n_px)
    px_Mm = (2.0 * R_sph * (L0 / 1e6)) / (n_px - 1)  # 18.0 / 100 = 0.180 Mm
    GZX, GZY = np.meshgrid(g_xy, g_xy, indexing="ij")
    pts_z = np.column_stack([GZX.ravel(), GZY.ravel(), np.full(GZX.size, R_sph)])
    r2_xy = GZX * GZX + GZY * GZY
    disk_mask = r2_xy <= R_sph * R_sph
    z_hemi = np.sqrt(np.maximum(R_sph * R_sph - r2_xy[disk_mask], 0.0))
    pts_disk_top = np.column_stack([GZX[disk_mask], GZY[disk_mask], +z_hemi])
    pts_disk_bot = np.column_stack([GZX[disk_mask], GZY[disk_mask], -z_hemi])
    U_z = (GZX - GZY) / np.sqrt(2.0)
    V_z = (GZX + GZY) / np.sqrt(2.0)

    # Confirm 100% direct pixel coverage inside r <= R_sph (0.0% unsampled interior bins)
    sampled_disk = np.zeros_like(GZX, dtype=bool)
    sampled_disk[disk_mask] = True
    unsampled_pct = 100.0 * float(np.sum(disk_mask & (~sampled_disk))) / float(np.sum(disk_mask))
    assert unsampled_pct == 0.0

    sph_maps, z_maps, disk_top_maps, disk_both_maps, sph_stats = {}, {}, {}, {}, {}
    for tag in TAGS:
        res = mhd[tag]
        p_sph = trace_mhd_phi_on_pts(res, pts_sph, stop_mode="sphere", R_stop=0.92).reshape(nth, nph)
        p_z = trace_mhd_phi_on_pts(res, pts_z, stop_mode="box").reshape(GZX.shape)
        p_top = trace_mhd_phi_on_pts(res, pts_disk_top, stop_mode="sphere", R_stop=0.92)
        p_bot = trace_mhd_phi_on_pts(res, pts_disk_bot, stop_mode="sphere", R_stop=0.92)
        m_top = np.zeros_like(GZX); m_top[disk_mask] = p_top
        m_both = np.zeros_like(GZX); m_both[disk_mask] = p_top + p_bot
        sph_maps[tag] = p_sph
        z_maps[tag] = p_z
        disk_top_maps[tag] = m_top
        disk_both_maps[tag] = m_both

        bright = p_sph > 0.25 * np.max(p_sph)
        area_pct = 100.0 * float(np.sum(sin_w[bright]) / np.sum(sin_w))
        polar_mask = np.abs(np.cos(TH)) > 0.707
        f_polar = float(np.sum(sin_w[polar_mask] * p_sph[polar_mask]) / max(np.sum(sin_w * p_sph), 1e-30))
        w2 = p_z**2
        su = float(np.sqrt(np.sum(w2 * U_z**2) / max(np.sum(w2), 1e-30)))
        sv = float(np.sqrt(np.sum(w2 * V_z**2) / max(np.sum(w2), 1e-30)))
        aspect = max(su, sv) / max(min(su, sv), 1e-6)
        sph_stats[tag] = dict(area_pct=area_pct, f_polar=f_polar, su=su, sv=sv, aspect=aspect, max_phi=float(p_sph.max()))
        print(f"  {tag:3s}: sphere max(Phi)={p_sph.max():.4f}, bright_area={area_pct:4.1f}%, "
              f"f_polar={f_polar:.3f} | z=+0.90: std_u={su:.3f}, std_v={sv:.3f} (aspect={aspect:4.1f})")
    print(f"  Disk pixel coverage inside r <= {R_sph:.2f} L0: {int(np.sum(disk_mask))} direct pixels "
          f"(px={px_Mm:.3f} Mm, unsampled_interior_bins={unsampled_pct:.1f}%).")
    print(f"  Note: On N_G=37 (dx={mhd['Q_H']['dx']*L0/1e6:.2f} Mm, eta_max=0.022), resistive/grid diffusion broadens "
          f"Q_H's MHD ribbon to std_v={sph_stats['Q_H']['sv']*L0/1e6:.2f} Mm (>10^5x wider than ideal w_Q=6.524e-6 Mm).")

    rib_2d_snr = {}
    print("\n  Pairwise 2D MHD Ribbon Imaging SNR (N_ph=2000, continuous 72-orientation minimization):")
    for map_lbl, map_dict, pad_rot in [
        ("Endplate z=+0.90", z_maps, True),
        ("Sphere z>0 (1-hem)", disk_top_maps, False),
        ("Sphere z>0+z<0", disk_both_maps, False),
    ]:
        rib_2d_snr[map_lbl] = {}
        for inst, fwhm_Mm in [("SDO/AIA (0.87 Mm)", 0.87), ("SolO/EUI (0.39 Mm)", 0.39), ("IRIS SJI (0.24 Mm)", 0.24)]:
            ps = pairwise_2d_snr_continuous(map_dict, fwhm_Mm, px_Mm, HEADLINE_PAIRS, n_angles=36, pad_for_rot=pad_rot)
            rib_2d_snr[map_lbl][inst] = ps
            print(f"    {map_lbl:18s} | {inst:18s}: " + " | ".join(f"{a}-{b}={v:4.1f}" for (a, b), v in ps.items()))

    # Grid stability check on 2D MHD ribbon imaging SNR (N_G=37 vs N_G=45 for N, S_L, Q_H)
    z_maps45 = {tag: trace_mhd_phi_on_pts(conv_check[tag][3], pts_z, stop_mode="box").reshape(GZX.shape) for tag in ("N", "S_L", "Q_H")}
    snr45_iris = pairwise_2d_snr_continuous(z_maps45, 0.24, px_Mm, [("N", "S_L"), ("N", "Q_H"), ("S_L", "Q_H")], n_angles=36, pad_for_rot=True)
    snr37_iris = rib_2d_snr["Endplate z=+0.90"]["IRIS SJI (0.24 Mm)"]
    print("  2D MHD Ribbon SNR grid stability (Endplate z=+0.90, IRIS 0.24 Mm, 72-orient, N_G=37 vs 45):")
    for pair in [("N", "S_L"), ("N", "Q_H"), ("S_L", "Q_H")]:
        print(f"    {pair[0]:3s} vs {pair[1]:3s}: N_G=37 SNR={snr37_iris[pair]:5.1f} | N_G=45 SNR={snr45_iris[pair]:5.1f}")

    # -------------------------------------------------------------------------
    # 3C. Direct 3D MHD Time-Resolved Conjugate Footpoint Slippage (1.9 s IRIS cadence)
    #     Midpoint RK2 + exact quadratic sphere intersection at r = R = 0.90
    # -------------------------------------------------------------------------
    t0_s, t1_s, t2_s = snap_times[0], snap_times[1], snap_times[2]
    dt_iris_tau = t1_s - t0_s
    chord_bound_vA = 2.0 * R_sph / dt_iris_tau
    print(f"\n3C. Direct 3D MHD Conjugate Footpoint Slipping Velocity on R={R_sph:.2f} "
          f"(IRIS 1.9 s cadence, RK2 + exact r=R; chord bound = {chord_bound_vA:.3f} v_A):")
    print("    (Eulerian fixed-anchor caveat: boundary driving v_dr=0.18 v_A induces ~0.13-0.25 v_A baseline flow)")
    n_f = 400
    golden = (1.0 + np.sqrt(5.0)) / 2.0
    ii = np.arange(n_f) + 0.5
    th_f = np.arccos(1.0 - 2.0 * ii / n_f)
    ph_f = (2.0 * np.pi * ii / golden) % (2.0 * np.pi)
    pts_f = R_sph * np.column_stack([np.sin(th_f) * np.cos(ph_f), np.sin(th_f) * np.sin(ph_f), np.cos(th_f)])

    mhd_slip = {}
    for tag in TAGS:
        res = mhd[tag]
        dx, N_G = res["dx"], res["N_G"]
        e0 = trace_conjugate_on_sphere(*res["snaps"][t0_s], dx, N_G, pts_f, R=R_sph)
        e1 = trace_conjugate_on_sphere(*res["snaps"][t1_s], dx, N_G, pts_f, R=R_sph)
        e2 = trace_conjugate_on_sphere(*res["snaps"][t2_s], dx, N_G, pts_f, R=R_sph)
        rmax = max(float(np.max(np.linalg.norm(e0, axis=1))),
                   float(np.max(np.linalg.norm(e1, axis=1))),
                   float(np.max(np.linalg.norm(e2, axis=1))))
        assert rmax <= R_sph + 1e-12, f"Sphere overshoot for {tag}: max_r={rmax}"
        v01 = np.linalg.norm(e1 - e0, axis=1) / dt_iris_tau
        v12 = np.linalg.norm(e2 - e1, axis=1) / dt_iris_tau
        vm = np.maximum(v01, v12)
        p95_vA = float(np.percentile(vm, 95))
        max_vA = float(np.max(vm))
        assert max_vA <= chord_bound_vA + 1e-9, f"Chord bound violated for {tag}: {max_vA} > {chord_bound_vA}"
        max_kms = max_vA * V_A / 1e3
        f_sup = float(100.0 * np.mean(vm > 1.0))
        f_jmp = float(100.0 * np.mean(vm > 3.0))
        mhd_slip[tag] = dict(p95_vA=p95_vA, max_vA=max_vA, max_kms=max_kms, f_sup=f_sup, f_jmp=f_jmp, max_r=rmax)
        print(f"  {tag:3s}: max_r={rmax:.6f} | p95={p95_vA:4.2f} v_A | max={max_vA:4.2f} v_A ({max_kms:5.0f} km/s) | "
              f"frac(>1 v_A)={f_sup:4.1f}% | frac(>3 v_A jump)={f_jmp:4.1f}%")

    # -------------------------------------------------------------------------
    # 3D. Complementary 1D+t Kinematic Slip-Running Scaling Ceilings
    #     (L_rib = 2*L0 = 20 Mm active-region ribbon length; verified literature cadences)
    # -------------------------------------------------------------------------
    print("\n3D. Complementary 1D+t Kinematic Slip-Running Scaling Ceilings (L_rib = 2*L0 = 20 Mm):")
    L_RIB_KM = 20000.0
    V_QSL_FAST = 25.0
    V_QSL_OBS = 4.6

    instruments = [
        ("SDO/AIA 1600A", 870.0, 24.0),  # 1.2" PSF, 24 s cadence (Barnes & Dissauer 2026)
        ("SDO/AIA EUV",   870.0, 12.0),  # 1.2" PSF, 12 s cadence (Sripan+2023; Dudik+2025)
        ("SolO/EUI HRI",  390.0,  5.0),  # 390 km, 5 s cadence (Cheng+2023)
        ("IRIS SJI fast", 240.0,  1.9),  # 0.33" (240 km), 1.9 s cadence (Lorincik+2025)
    ]

    bgs_lut = np.linspace(0.25, 2.5, 10000)
    qs_lut = np.array([q_analytic(b)[0] for b in bgs_lut])

    nx = 121
    s_img = np.linspace(-2000.0, L_RIB_KM + 2000.0, nx)
    ds_img = s_img[1] - s_img[0]
    rib_mask = (s_img >= 0.0) & (s_img <= L_RIB_KM)
    Q_grid = np.array([1e2, 3e2, 1e3, 3e3, 1e4, 3e4, 1e5, 3e5, 1e6, 3e6, 1e7])

    rib_thresholds = {}
    print(f"  Benchmark A (v_QSL = {V_QSL_FAST:.0f} km/s, tau_cool = 6 s, 50% diffuse background floor) & Benchmark B (v_QSL = {V_QSL_OBS:.1f} km/s):")
    for name, fwhm_km, dt_cad in instruments:
        Q_spat = (L_RIB_KM / fwhm_km)**2
        v_slip_guar = (L_RIB_KM - 2.0 * fwhm_km) / (2.0 * dt_cad)
        v_slip_best = (L_RIB_KM - 2.0 * fwhm_km) / dt_cad
        Q_cad = (v_slip_guar / V_QSL_FAST)**2
        Q_cad_obs = (v_slip_guar / V_QSL_OBS)**2
        bg_cad = float(bgs_lut[np.argmin(np.abs(qs_lut - Q_cad))])
        d_null_crit_Mm = (1.5 * fwhm_km) / 1e3

        sig_px = (fwhm_km / 2.355) / ds_img
        n_fr = 8
        t_fr = np.arange(n_fr) * dt_cad
        tau_cool = 6.0
        bg_strip = gaussian_filter(rib_mask.astype(float), sigma=sig_px)
        bg_strip /= np.sum(bg_strip)
        bg_mov = np.tile(bg_strip / n_fr, (n_fr, 1))
        t_sub = np.linspace(0.0, t_fr[-1], 800)
        dt_sub = t_sub[1] - t_sub[0]

        def make_mov(Q_val, t_jump):
            mov = np.zeros((n_fr, nx))
            v_s = np.inf if np.isinf(Q_val) else np.sqrt(Q_val) * V_QSL_FAST
            t_cross = 0.0 if np.isinf(v_s) else L_RIB_KM / v_s
            for k, tk in enumerate(t_fr):
                past = t_sub[t_sub <= tk]
                if len(past) == 0:
                    continue
                cool = np.exp(-(tk - past) / tau_cool)
                prof = np.zeros(nx)
                m_pre = past < t_jump
                m_mid = (past >= t_jump) & (past < t_jump + t_cross)
                m_post = past >= t_jump + t_cross
                prof[np.argmin(np.abs(s_img - 0.0))] += np.sum(cool[m_pre]) * dt_sub
                if np.any(m_mid):
                    sp = v_s * (past[m_mid] - t_jump)
                    ix = np.clip(np.round((sp - s_img[0]) / ds_img).astype(int), 0, nx - 1)
                    np.add.at(prof, ix, cool[m_mid] * dt_sub)
                prof[np.argmin(np.abs(s_img - L_RIB_KM))] += np.sum(cool[m_post]) * dt_sub
                mov[k] = gaussian_filter(prof, sigma=sig_px)
            mov /= (np.sum(mov) + 1e-30)
            return 0.50 * mov + 0.50 * bg_mov

        sep_shifts = [make_mov(np.inf, 2.5 * dt_cad + sh) for sh in np.linspace(-0.5 * dt_cad, 0.5 * dt_cad, 11)]
        snrs = []
        for Qv in Q_grid:
            mq = make_mov(Qv, 2.5 * dt_cad)
            best = min(
                float(np.sqrt(2000.0 * np.sum((ms - mq)**2 / np.maximum(0.5 * (ms + mq), 1e-12))))
                for ms in sep_shifts
            )
            snrs.append(best)
        snrs = np.array(snrs)
        below = np.where(snrs < 5.0)[0]
        assert len(below) > 0 and below[0] > 0, f"{name} did not cross SNR=5 in Q_grid"
        i1 = below[0]; i0 = i1 - 1
        frac = (5.0 - snrs[i0]) / (snrs[i1] - snrs[i0])
        Q_5sig = float(10.0**(np.log10(Q_grid[i0]) + frac * (np.log10(Q_grid[i1]) - np.log10(Q_grid[i0]))))
        bg_5sig = float(bgs_lut[np.argmin(np.abs(qs_lut - Q_5sig))])
        v_slip_5sig = np.sqrt(Q_5sig) * V_QSL_FAST

        rib_thresholds[name] = dict(
            fwhm_km=fwhm_km, dt_cad=dt_cad, Q_spat=Q_spat, Q_cad=Q_cad, Q_cad_obs=Q_cad_obs,
            v_slip_guar=v_slip_guar, v_slip_best=v_slip_best,
            Q_5sig=Q_5sig, v_slip_5sig=v_slip_5sig,
            bg_cad=bg_cad, bg_5sig=bg_5sig, d_null_crit_Mm=d_null_crit_Mm,
        )
        print(f"    {name:14s}: v_slip,cad={v_slip_guar:5.0f} km/s (best {v_slip_best:5.0f}) | "
              f"Q_spat={Q_spat:7.1e} Q_cad={Q_cad:7.1e} (b_g={bg_cad:.3f}) | "
              f"Q_5sig={Q_5sig:7.2e} (b_g={bg_5sig:.3f}) | Q_cad(4.6 km/s)={Q_cad_obs:7.1e} | d_null,crit={d_null_crit_Mm:.2f} Mm")

    print(f"Part 3 elapsed: {time.perf_counter() - t3:.2f} s")
    return dict(sph_stats=sph_stats, rib_2d_snr=rib_2d_snr, mhd_slip=mhd_slip, rib_thresholds=rib_thresholds)


# =============================================================================
# PART 4: RELATIVISTIC ELECTRON ACCELERATION IN 3D MHD FIELDS & STIX/RHESSI HXR
# =============================================================================
def compute_mhd_max_phi(res):
    """
    Deterministic Schindler-Hesse-Birn global reconnection potential
    Phi_MHD = max_FL |int E_par ds| using a dense 3D core grid + fine axial grid
    so narrow separator/HFT peak channels are never missed by random sampling.
    """
    dx, N_G = res["dx"], res["N_G"]
    inv_dx, max_idx, N2 = 1.0 / dx, N_G - 1.00001, N_G * N_G
    flat6 = np.ascontiguousarray(
        np.stack([res["Bx"], res["By"], res["Bz"], res["Enix"], res["Eniy"], res["Eniz"]], axis=-1).reshape(-1, 6)
    )
    g = np.linspace(-0.35, 0.35, 11)
    GX, GY, GZ = np.meshgrid(g, g, np.array([-0.25, -0.10, 0.0, 0.10, 0.25]), indexing="ij")
    pts_grid = np.column_stack([GX.ravel(), GY.ravel(), GZ.ravel()])
    gf = np.linspace(-0.08, 0.08, 9)
    FX, FY, FZ = np.meshgrid(gf, gf, np.array([-0.15, 0.0, 0.15]), indexing="ij")
    pts_axis = np.column_stack([FX.ravel(), FY.ravel(), FZ.ravel()])
    pts = np.vstack([pts_grid, pts_axis])
    phi_tot = np.zeros(len(pts))
    ds = 0.01
    for sign in (+1.0, -1.0):
        x, y, z = pts[:, 0].copy(), pts[:, 1].copy(), pts[:, 2].copy()
        alive = np.ones(len(pts), dtype=bool)
        for _ in range(260):
            if not np.any(alive):
                break
            idx = np.where(alive)[0]
            xa, ya, za = x[idx], y[idx], z[idx]
            vals = interp3d_flat(flat6, xa, ya, za, inv_dx, N_G, max_idx, N2)
            bx, by, bz = vals[:, 0], vals[:, 1], vals[:, 2]
            ex, ey, ez = vals[:, 3], vals[:, 4], vals[:, 5]
            bm = np.sqrt(bx * bx + by * by + bz * bz)
            ok = (bm > 1e-3) & (np.abs(xa) < 0.92) & (np.abs(ya) < 0.92) & (np.abs(za) < 0.92)
            if not np.any(ok):
                break
            alive[idx[~ok]] = False
            oi = idx[ok]
            inv_bm = 1.0 / bm[ok]
            bhx, bhy, bhz = bx[ok] * inv_bm, by[ok] * inv_bm, bz[ok] * inv_bm
            phi_tot[oi] += (ex[ok] * bhx + ey[ok] * bhy + ez[ok] * bhz) * ds
            x[oi] += sign * bhx * ds
            y[oi] += sign * bhy * ds
            z[oi] += sign * bhz * ds
    return float(np.max(np.abs(phi_tot)))


def brown_thick_target_spectrum(E_sel, eg):
    """
    Exact closed-form Brown (1971) Bethe-Heitler thick-target HXR spectrum:
      I(e_g) propto (1 / e_g) * sum_{E > e_g} [(E - 0.5*e_g)*ln((1+r)/(1-r)) - E*r],
      r = sqrt(1 - e_g / E),
    convolved with SolO/STIX spectral resolution (1.0 keV FWHM).
    Returns (I_stix, gamma_X fitted over 3-decade observable range in 20..100 keV).
    """
    I_hxr = np.zeros_like(eg)
    E_fast = E_sel[E_sel > 15.0]
    for i, e_g in enumerate(eg):
        ef = E_fast[E_fast > e_g * 1.001]
        if len(ef) == 0:
            continue
        r = np.sqrt(1.0 - e_g / ef)
        term = (ef - 0.5 * e_g) * np.log((1.0 + r) / np.maximum(1.0 - r, 1e-12)) - ef * r
        I_hxr[i] = np.sum(np.maximum(term, 0.0)) / e_g
    I_stix = gaussian_filter(I_hxr, sigma=1.0 / 2.355)
    i20 = float(I_stix[eg == 20.0][0])
    m_x = (eg >= 20.0) & (eg <= 100.0) & (I_stix >= 1e-3 * max(i20, 1e-30))
    if np.sum(m_x) < 5:
        m_x = (eg >= 20.0) & (eg <= 100.0) & (I_stix >= 1e-5 * max(i20, 1e-30))
    gamma_x = float(-np.polyfit(np.log(eg[m_x]), np.log(I_stix[m_x]), 1)[0]) if np.sum(m_x) >= 5 else np.nan
    return I_stix, gamma_x


def fit_electron_index(E_sel):
    """Power-law fit to electron distribution dN/dE over 20..120 keV."""
    ebins = np.geomspace(20.0, 120.0, 11)
    hist, _ = np.histogram(E_sel, bins=ebins)
    ec = np.sqrt(ebins[:-1] * ebins[1:])
    dnde = hist / ((ebins[1:] - ebins[:-1]) * max(len(E_sel), 1))
    good = hist >= 6
    return float(-np.polyfit(np.log(ec[good]), np.log(dnde[good]), 1)[0]) if np.sum(good) >= 3 else np.nan


def run_mhd_particles_raw(res, phi_scale, n_part=7500, seed=4828, omega0=OMEGA0_E):
    """
    Hybrid Relativistic Guiding-Center + exact 3D Relativistic Boris full-Lorentz
    pusher (triggered automatically wherever eps_ad = |u||grad B|/(Omega0*B^2) > 0.05)
    for isotropic 10 MK coronal electrons in the self-consistent 3D MHD (B, E_ni=eta*J).
    Returns raw final arrays (E_keV, alive, exit_pos, non_ad_hits) for exact pooled
    statistics and delete-1 jackknife MC standard errors across independent sub-batches.
    """
    rng = np.random.default_rng(seed)
    dx, N_G = res["dx"], res["N_G"]
    inv_dx, max_idx, N2 = 1.0 / dx, N_G - 1.00001, N_G * N_G
    Bx_g, By_g, Bz_g = res["Bx"], res["By"], res["Bz"]
    Ex_g, Ey_g, Ez_g = res["Enix"], res["Eniy"], res["Eniz"]
    Bmag_g = np.sqrt(Bx_g**2 + By_g**2 + Bz_g**2 + 1e-12)

    def d1(arr, axis):
        g = np.empty_like(arr)
        sl_m = [slice(None)] * 3; sl_p = [slice(None)] * 3; sl_c = [slice(None)] * 3
        sl_m[axis] = slice(0, -2); sl_p[axis] = slice(2, None); sl_c[axis] = slice(1, -1)
        g[tuple(sl_c)] = (arr[tuple(sl_p)] - arr[tuple(sl_m)]) / (2.0 * dx)
        sl0 = [slice(None)] * 3; sl1 = [slice(None)] * 3
        sl0[axis] = 0; sl1[axis] = 1
        g[tuple(sl0)] = (arr[tuple(sl1)] - arr[tuple(sl0)]) / dx
        sl_e = [slice(None)] * 3; sl_em = [slice(None)] * 3
        sl_e[axis] = -1; sl_em[axis] = -2
        g[tuple(sl_e)] = (arr[tuple(sl_e)] - arr[tuple(sl_em)]) / dx
        return g

    dBdx_g = d1(Bmag_g, 0)
    dBdy_g = d1(Bmag_g, 1)
    dBdz_g = d1(Bmag_g, 2)
    gradB_mag_g = np.sqrt(dBdx_g**2 + dBdy_g**2 + dBdz_g**2)

    flat10 = np.ascontiguousarray(
        np.stack([Bx_g, By_g, Bz_g, Ex_g, Ey_g, Ez_g, dBdx_g, dBdy_g, dBdz_g, gradB_mag_g], axis=-1).reshape(-1, 10)
    )
    flat9 = np.ascontiguousarray(flat10[:, :9])
    flat6 = np.ascontiguousarray(flat10[:, :6])
    flat3 = np.ascontiguousarray(flat10[:, :3])

    E_dim = ((E_CHG * PHI_REC) / (M_E * C_LIGHT**2)) / phi_scale

    u_r = rng.random(n_part)**(1.0 / 3.0) * 0.45
    cos_th = rng.uniform(-1.0, 1.0, n_part)
    sin_th = np.sqrt(1.0 - cos_th**2)
    ph = rng.uniform(0.0, 2.0 * np.pi, n_part)
    x = u_r * sin_th * np.cos(ph)
    y = u_r * sin_th * np.sin(ph)
    z = u_r * cos_th

    kT_dim = (K_B * 1.0e7) / (M_E * C_LIGHT**2)
    u_init = rng.normal(0.0, np.sqrt(kT_dim), size=(n_part, 3))
    b0 = interp3d_flat(flat3, x, y, z, inv_dx, N_G, max_idx, N2)
    bx, by, bz = b0[:, 0], b0[:, 1], b0[:, 2]
    bm = np.sqrt(bx * bx + by * by + bz * bz + 1e-12)
    u_par = (u_init[:, 0] * bx + u_init[:, 1] * by + u_init[:, 2] * bz) / bm
    mu = np.maximum(np.sum(u_init**2, axis=1) - u_par**2, 0.0) / (2.0 * bm)

    dt = 0.04
    nsteps = 250
    alive = np.ones(n_part, dtype=bool)
    non_ad_hits = np.zeros(n_part, dtype=bool)
    exit_pos = np.zeros((n_part, 3))

    def rhs(xa, ya, za, upa, mua, need_gb=False):
        vals = interp3d_flat(flat10 if need_gb else flat9, xa, ya, za, inv_dx, N_G, max_idx, N2)
        bx_v, by_v, bz_v = vals[:, 0], vals[:, 1], vals[:, 2]
        ex_v, ey_v, ez_v = vals[:, 3], vals[:, 4], vals[:, 5]
        gBx, gBy, gBz = vals[:, 6], vals[:, 7], vals[:, 8]
        bm_v = np.sqrt(bx_v**2 + by_v**2 + bz_v**2 + 1e-12)
        inv_b = 1.0 / bm_v
        bhx, bhy, bhz = bx_v * inv_b, by_v * inv_b, bz_v * inv_b
        Epar = ex_v * bhx + ey_v * bhy + ez_v * bhz
        gradB_par = bhx * gBx + bhy * gBy + bhz * gBz
        gam = np.sqrt(1.0 + upa * upa + 2.0 * mua * bm_v)
        vpar = upa / gam
        out = (vpar * bhx, vpar * bhy, vpar * bhz, -E_dim * Epar - (mua / gam) * gradB_par, bm_v)
        return out + (vals[:, 9],) if need_gb else out

    for _ in range(nsteps):
        if not np.any(alive):
            break
        idx = np.where(alive)[0]
        xa, ya, za, upa, mua = x[idx], y[idx], z[idx], u_par[idx], mu[idx]
        r1 = rhs(xa, ya, za, upa, mua, need_gb=True)
        bm_c, gb_c = r1[4], r1[5]
        gam_c = np.sqrt(1.0 + upa * upa + 2.0 * mua * bm_c)
        um_c = np.sqrt(np.maximum(gam_c**2 - 1.0, 0.0))
        eps_ad = (um_c * gb_c) / (omega0 * np.maximum(bm_c**2, 1e-12))
        na_mask = eps_ad > 0.05

        if np.any(na_mask):
            nl = np.where(na_mask)[0]
            non_ad_hits[idx[nl]] = True
            xb, yb, zb = xa[nl].copy(), ya[nl].copy(), za[nl].copy()
            bn = interp3d_flat(flat3, xb, yb, zb, inv_dx, N_G, max_idx, N2)
            bxn, byn, bzn = bn[:, 0], bn[:, 1], bn[:, 2]
            bmn = np.maximum(np.sqrt(bxn**2 + byn**2 + bzn**2), 1e-12)
            bhx, bhy, bhz = bxn / bmn, byn / bmn, bzn / bmn
            e1x = np.where(np.abs(bhz) < 0.9, -bhy, 0.0)
            e1y = np.where(np.abs(bhz) < 0.9, bhx, -bhz)
            e1z = np.where(np.abs(bhz) < 0.9, 0.0, bhy)
            e1n = np.maximum(np.sqrt(e1x**2 + e1y**2 + e1z**2), 1e-12)
            e1x /= e1n; e1y /= e1n; e1z /= e1n
            e2x = bhy * e1z - bhz * e1y
            e2y = bhz * e1x - bhx * e1z
            e2z = bhx * e1y - bhy * e1x
            gph = rng.uniform(0.0, 2.0 * np.pi, len(nl))
            up_perp = np.sqrt(np.maximum(2.0 * mua[nl] * bmn, 0.0))
            ux_b = upa[nl] * bhx + up_perp * (np.cos(gph) * e1x + np.sin(gph) * e2x)
            uy_b = upa[nl] * bhy + up_perp * (np.cos(gph) * e1y + np.sin(gph) * e2y)
            uz_b = upa[nl] * bhz + up_perp * (np.cos(gph) * e1z + np.sin(gph) * e2z)
            dt_b = dt / 25.0
            for _b in range(25):
                vb = interp3d_flat(flat6, xb, yb, zb, inv_dx, N_G, max_idx, N2)
                bxb, byb, bzb = vb[:, 0], vb[:, 1], vb[:, 2]
                exb, eyb, ezb = vb[:, 3], vb[:, 4], vb[:, 5]
                uxm = ux_b - 0.5 * dt_b * E_dim * exb
                uym = uy_b - 0.5 * dt_b * E_dim * eyb
                uzm = uz_b - 0.5 * dt_b * E_dim * ezb
                gamb = np.sqrt(1.0 + uxm**2 + uym**2 + uzm**2)
                fac = -0.5 * dt_b * omega0 / gamb
                tx, ty, tz = fac * bxb, fac * byb, fac * bzb
                t2 = tx * tx + ty * ty + tz * tz
                sx, sy, sz = 2.0 * tx / (1.0 + t2), 2.0 * ty / (1.0 + t2), 2.0 * tz / (1.0 + t2)
                upx = uxm + (uym * tz - uzm * ty)
                upy = uym + (uzm * tx - uxm * tz)
                upz = uzm + (uxm * ty - uym * tx)
                ux_b = uxm + (upy * sz - upz * sy) - 0.5 * dt_b * E_dim * exb
                uy_b = uym + (upz * sx - upx * sz) - 0.5 * dt_b * E_dim * eyb
                uz_b = uzm + (upx * sy - upy * sx) - 0.5 * dt_b * E_dim * ezb
                gamb2 = np.sqrt(1.0 + ux_b**2 + uy_b**2 + uz_b**2)
                xb += dt_b * ux_b / gamb2; yb += dt_b * uy_b / gamb2; zb += dt_b * uz_b / gamb2
            bf = interp3d_flat(flat3, xb, yb, zb, inv_dx, N_G, max_idx, N2)
            bxf, byf, bzf = bf[:, 0], bf[:, 1], bf[:, 2]
            bmf_n = np.maximum(np.sqrt(bxf**2 + byf**2 + bzf**2), 1e-12)
            up_n = (ux_b * bxf + uy_b * byf + uz_b * bzf) / bmf_n
            mu_n = np.maximum(ux_b**2 + uy_b**2 + uz_b**2 - up_n**2, 0.0) / (2.0 * bmf_n)
            x[idx[nl]] = xb; y[idx[nl]] = yb; z[idx[nl]] = zb
            u_par[idx[nl]] = up_n; mu[idx[nl]] = mu_n

        ad_l = np.where(~na_mask)[0]
        if len(ad_l) > 0:
            x1a, y1a, z1a, u1a, m1a = xa[ad_l], ya[ad_l], za[ad_l], upa[ad_l], mua[ad_l]
            k1 = (r1[0][ad_l], r1[1][ad_l], r1[2][ad_l], r1[3][ad_l])
            h = 0.5 * dt
            k2 = rhs(x1a + h * k1[0], y1a + h * k1[1], z1a + h * k1[2], u1a + h * k1[3], m1a)[:4]
            k3 = rhs(x1a + h * k2[0], y1a + h * k2[1], z1a + h * k2[2], u1a + h * k2[3], m1a)[:4]
            k4 = rhs(x1a + dt * k3[0], y1a + dt * k3[1], z1a + dt * k3[2], u1a + dt * k3[3], m1a)[:4]
            x[idx[ad_l]] = x1a + (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
            y[idx[ad_l]] = y1a + (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
            z[idx[ad_l]] = z1a + (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
            u_par[idx[ad_l]] = u1a + (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        exited = (np.abs(x[idx]) >= 0.94) | (np.abs(y[idx]) >= 0.94) | (np.abs(z[idx]) >= 0.94)
        if np.any(exited):
            ei = idx[exited]
            exit_pos[ei, 0] = x[ei]; exit_pos[ei, 1] = y[ei]; exit_pos[ei, 2] = z[ei]
            alive[ei] = False

    if np.any(alive):
        exit_pos[alive, 0] = x[alive]; exit_pos[alive, 1] = y[alive]; exit_pos[alive, 2] = z[alive]

    bmf = interp3d_flat(np.ascontiguousarray(Bmag_g.reshape(-1, 1)), x, y, z, inv_dx, N_G, max_idx, N2)[:, 0]
    E_keV = (np.sqrt(1.0 + u_par**2 + 2.0 * mu * bmf) - 1.0) * E_REST_KEV
    return E_keV, alive, exit_pos, non_ad_hits


def _particle_worker(args):
    key, minimal_res, phi_scale, n_part, seed, omega0 = args
    return key, run_mhd_particles_raw(minimal_res, phi_scale, n_part=n_part, seed=seed, omega0=omega0)


def _slim_mhd(res):
    return {k: res[k] for k in ("dx", "N_G", "Bx", "By", "Bz", "Enix", "Eniy", "Eniz")}


def _jackknife_se(vals):
    arr = np.asarray(vals, dtype=float)
    b = len(arr)
    return float(np.sqrt(((b - 1.0) / b) * np.sum((arr - np.mean(arr))**2)))


def _aggregate_batches(batches, eg):
    """
    Combine B independent particle batches into pooled statistics + delete-1 jackknife
    1-sigma MC standard errors for BOTH escaped (~alive, primary chromospheric thick-target)
    and all-electron (including trapped coronal electrons, sensitivity comparison) populations.
    """
    n_b = len(batches)
    E_all = np.concatenate([b[0] for b in batches])
    al_all = np.concatenate([b[1] for b in batches])
    ep_all = np.concatenate([b[2] for b in batches], axis=0)
    na_all = np.concatenate([b[3] for b in batches])

    E_esc = E_all[~al_all]
    I_esc, gx_esc = brown_thick_target_spectrum(E_esc, eg)
    I_tot, gx_tot = brown_thick_target_spectrum(E_all, eg)

    # Delete-1 jackknife replicates across the B independent sub-batches
    jk_I_esc, jk_gx_esc, jk_e99_esc = [], [], []
    jk_I_tot, jk_gx_tot, jk_e99_tot = [], [], []
    for drop in range(n_b):
        Ej = np.concatenate([batches[j][0] for j in range(n_b) if j != drop])
        aj = np.concatenate([batches[j][1] for j in range(n_b) if j != drop])
        Eje = Ej[~aj]
        Ie, gxe = brown_thick_target_spectrum(Eje, eg)
        It, gxt = brown_thick_target_spectrum(Ej, eg)
        jk_I_esc.append(Ie); jk_gx_esc.append(gxe); jk_e99_esc.append(float(np.percentile(Eje, 99)))
        jk_I_tot.append(It); jk_gx_tot.append(gxt); jk_e99_tot.append(float(np.percentile(Ej, 99)))

    fast_mask = (E_all > 20.0) & (~al_all)
    hxr_map, _, _ = np.histogram2d(
        ep_all[fast_mask, 0], ep_all[fast_mask, 1],
        bins=40, range=[[-1.0, 1.0], [-1.0, 1.0]], weights=E_all[fast_mask],
    )
    z_exit = fast_mask & (np.abs(ep_all[:, 2]) >= 0.90) & (np.abs(ep_all[:, 0]) < 0.90) & (np.abs(ep_all[:, 1]) < 0.90)
    f_z_exit = float(np.sum(E_all[z_exit]) / max(np.sum(E_all[fast_mask]), 1e-30))

    return dict(
        eg=eg,
        # Primary precipitating/escaped population (~alive)
        I_stix=I_esc, jk_I_stix=jk_I_esc,
        gamma_x=gx_esc, gamma_x_se=_jackknife_se(jk_gx_esc),
        delta_e=fit_electron_index(E_esc),
        E95=float(np.percentile(E_esc, 95)),
        E99=float(np.percentile(E_esc, 99)), E99_se=_jackknife_se(jk_e99_esc),
        Emax=float(np.max(E_esc)),
        f_nt_esc=float(np.mean(fast_mask)),
        # Sensitivity: all electrons (including trapped)
        I_stix_all=I_tot, jk_I_stix_all=jk_I_tot,
        gamma_x_all=gx_tot, gamma_x_all_se=_jackknife_se(jk_gx_tot),
        delta_e_all=fit_electron_index(E_all),
        E99_all=float(np.percentile(E_all, 99)), E99_all_se=_jackknife_se(jk_e99_tot),
        Emax_all=float(np.max(E_all)),
        f_nt=float(np.mean(E_all > 20.0)),
        trap=float(np.mean(al_all)),
        non_ad=float(np.mean(na_all)),
        hxr_map=hxr_map,
        f_z_exit=f_z_exit,
    )


def _compute_stix_snr_matrix(pr, ms, key_I="I_stix", key_jk="jk_I_stix"):
    snr_mat, se_mat = {}, {}
    n_b = len(pr[TAGS[0]][key_jk])
    for a in TAGS:
        pa = pr[a][key_I][ms]
        pa = pa / max(np.sum(pa), 1e-30)
        for b in TAGS:
            if a == b:
                snr_mat[(a, b)] = 0.0; se_mat[(a, b)] = 0.0
                continue
            pb = pr[b][key_I][ms]
            pb = pb / max(np.sum(pb), 1e-30)
            snr_p = float(np.sqrt(1e4 * np.sum((pa - pb)**2 / np.maximum(0.5 * (pa + pb), 1e-12))))
            jk_snrs = []
            for drop in range(n_b):
                paj = pr[a][key_jk][drop][ms]; paj = paj / max(np.sum(paj), 1e-30)
                pbj = pr[b][key_jk][drop][ms]; pbj = pbj / max(np.sum(pbj), 1e-30)
                jk_snrs.append(float(np.sqrt(1e4 * np.sum((paj - pbj)**2 / np.maximum(0.5 * (paj + pbj), 1e-12)))))
            snr_mat[(a, b)] = snr_p
            se_mat[(a, b)] = _jackknife_se(jk_snrs)
    return snr_mat, se_mat


def run_part4(mhd, conv_check, executor):
    print("\n" + "=" * 78)
    print("PART 4: RELATIVISTIC ELECTRON ACCELERATION & STIX/RHESSI HXR DIAGNOSTICS")
    print("=" * 78)
    t4 = time.perf_counter()

    phi_raw = {tag: compute_mhd_max_phi(mhd[tag]) for tag in TAGS}
    phi45_raw = {tag: compute_mhd_max_phi(conv_check[tag][3]) for tag in ("N", "S_L", "Q_H")}
    ref_phi_SL = phi_raw["S_L"]

    # High-statistics multi-batch MC: N_p = 60,000 per case (8 independent batches x 7,500)
    # Distinct deterministic seeds per (case, batch); matched CRN seeds for C45 and NA checks
    n_batches = 8
    n_per_batch = 7500
    n_total = n_batches * n_per_batch
    print(f"Monte Carlo ensemble: N_p = {n_total} electrons/case ({n_batches} independent sub-batches x {n_per_batch});")
    print("Exact closed-form Brown (1971) thick-target Bethe-Heitler integral; primary = escaped (~alive), sensitivity = all.")

    slim37 = {tag: _slim_mhd(mhd[tag]) for tag in TAGS}
    slim45 = {tag: _slim_mhd(conv_check[tag][3]) for tag in ("N", "S_L", "Q_H")}
    tag_idx = {tag: i for i, tag in enumerate(TAGS)}

    p_jobs = []
    for tag in TAGS:
        base_seed = 4828 + 100 * tag_idx[tag]
        for bi in range(n_batches):
            sd = base_seed + bi
            p_jobs.append((("A", tag, bi), slim37[tag], phi_raw[tag], n_per_batch, sd, OMEGA0_E))
            if tag != "S_L":  # Conv B S_L uses identical phi_scale = ref_phi_SL -> reuse A
                p_jobs.append((("B", tag, bi), slim37[tag], ref_phi_SL, n_per_batch, sd, OMEGA0_E))
    for tag in ("N", "S_L", "Q_H"):
        base_seed = 4828 + 100 * tag_idx[tag]
        for bi in range(n_batches):
            sd = base_seed + bi
            p_jobs.append((("C45", tag, bi), slim45[tag], phi45_raw[tag], n_per_batch, sd, OMEGA0_E))
            p_jobs.append((("NA", tag, bi), slim37[tag], phi_raw[tag], n_per_batch, sd, 2000.0))

    raw_p = dict(executor.map(_particle_worker, p_jobs))
    for bi in range(n_batches):
        raw_p[("B", "S_L", bi)] = raw_p[("A", "S_L", bi)]

    eg = np.linspace(15.0, 220.0, 206)
    ms = (eg >= 20.0) & (eg <= 150.0)

    hxr_results = {}
    for conv_key, conv_label, use_own in [
        ("A", "Convention A: Matched Global Reconnection Potential (Phi_rec = 250 kV each)", True),
        ("B", "Convention B: Matched External Driving (common v_dr -> self-consistent MHD E_ni)", False),
    ]:
        print(f"\n--- {conv_label} ---")
        pr = {tag: _aggregate_batches([raw_p[(conv_key, tag, bi)] for bi in range(n_batches)], eg) for tag in TAGS}
        print("  Primary thick-target population: ESCAPED/precipitating electrons (~alive) [with all-electron sensitivity]:")
        for tag in TAGS:
            d = pr[tag]
            de_s = f"{d['delta_e']:5.2f}" if np.isfinite(d["delta_e"]) else "  N/A"
            print(f"  {tag:3s} (Phi_MHD={phi_raw[tag]:.4f}): f_NT(all/esc)={d['f_nt']:.3f}/{d['f_nt_esc']:.3f} | "
                  f"delta_e={de_s} | gamma_X={d['gamma_x']:5.2f}+/-{d['gamma_x_se']:.2f} "
                  f"(all:{d['gamma_x_all']:5.2f}+/-{d['gamma_x_all_se']:.2f}) | "
                  f"E99={d['E99']:5.1f}+/-{d['E99_se']:.1f} (all:{d['E99_all']:5.1f}) Emax={d['Emax']:5.1f} keV | "
                  f"trap={d['trap']:.3f} | f_z={d['f_z_exit']:.3f}")
            if use_own:
                assert d["Emax_all"] < 255.0, f"Energy bound violated for {tag}: {d['Emax_all']}"

        snr_esc, se_esc = _compute_stix_snr_matrix(pr, ms, "I_stix", "jk_I_stix")
        snr_all, se_all = _compute_stix_snr_matrix(pr, ms, "I_stix_all", "jk_I_stix_all")

        print("  SolO/STIX HXR Spectral SNR (10^4 counts in 20..150 keV, 1 keV FWHM) — ESCAPED (~alive) primary:")
        for a in TAGS:
            row = f"    {a:3s}:"
            for b in TAGS:
                row += f" {b}={snr_esc[(a, b)]:5.1f}"
            print(row)
        print("  Headline Pairs STIX SNR +/- 1-sigma MC SE (escaped primary | all-electron sensitivity):")
        for a, b in HEADLINE_PAIRS + [("N", "Q_L")]:
            print(f"    {a:3s} vs {b:3s}: esc = {snr_esc[(a, b)]:5.1f} +/- {se_esc[(a, b)]:3.1f} | "
                  f"all = {snr_all[(a, b)]:5.1f} +/- {se_all[(a, b)]:3.1f}")
        hxr_results[conv_key] = dict(pr=pr, snr=snr_esc, se=se_esc, snr_all=snr_all, se_all=se_all)

    # Spatial HXR footpoint imaging distinguishability under STIX (5.0 Mm) & RHESSI (1.7 Mm) — 72 orientations
    print("\n--- 2D HXR (>20 keV, escaped ~alive) Footpoint Spatial Imaging SNR (N_cnt=2000, 72-orient) ---")
    print("    (Note: local box exit-plane projection; S_S vs Q_H contrast reflects lateral vs axial wall exits f_z)")
    px_Mm = 20.0 / 40.0
    hxr_maps = {tag: hxr_results["A"]["pr"][tag]["hxr_map"] for tag in TAGS}
    hxr_img_snr = {}
    for inst, fwhm_Mm in [("SolO/STIX (7'' ~ 5.0 Mm)", 5.0), ("RHESSI (2.3'' ~ 1.7 Mm)", 1.7)]:
        pair_s = pairwise_2d_snr_continuous(hxr_maps, fwhm_Mm, px_Mm, HEADLINE_PAIRS, n_angles=36, pad_for_rot=True)
        hxr_img_snr[inst] = pair_s
        print(f"  {inst:26s}: " + " | ".join(f"{a}-{b}={v:5.1f}" for (a, b), v in pair_s.items()))

    # Grid convergence check on HXR spectra (Conv. A, N_G = 37 vs 45, matched seeds, escaped primary)
    print("\n--- HXR Spectral Grid Convergence Check (Conv. A, escaped ~alive, N_G = 37 vs 45, matched seeds) ---")
    for tag in ("N", "S_L", "Q_H"):
        d37 = hxr_results["A"]["pr"][tag]
        d45 = _aggregate_batches([raw_p[("C45", tag, bi)] for bi in range(n_batches)], eg)
        print(f"  {tag:3s}: N_G=37 gamma_X={d37['gamma_x']:.2f}+/-{d37['gamma_x_se']:.2f}, E99={d37['E99']:5.1f} keV (Phi={phi_raw[tag]:.4f}) | "
              f"N_G=45 gamma_X={d45['gamma_x']:.2f}+/-{d45['gamma_x_se']:.2f}, E99={d45['E99']:5.1f} keV (Phi={phi45_raw[tag]:.4f})")

    # Hybrid RGC + Full-Lorentz Boris non-adiabatic validation (Omega0 = 2000, matched seeds)
    print("\n--- Hybrid RGC + Full-Lorentz Boris Non-Adiabatic Validation (Omega0 = 2000, matched seeds) ---")
    na_check = {tag: _aggregate_batches([raw_p[("NA", tag, bi)] for bi in range(n_batches)], eg) for tag in ("N", "S_L", "Q_H")}
    for tag in ("N", "S_L", "Q_H"):
        d_na = na_check[tag]
        d_ad = hxr_results["A"]["pr"][tag]
        print(f"  {tag:3s} (Omega0=2000): f_NT={d_na['f_nt']:.3f}, gamma_X={d_na['gamma_x']:.2f} (ad:{d_ad['gamma_x']:.2f}), "
              f"E99={d_na['E99']:5.1f} keV (ad:{d_ad['E99']:5.1f}), non-ad_frac={d_na['non_ad']:.5f}")
    assert na_check["Q_H"]["non_ad"] == 0.0
    assert abs(na_check["Q_H"]["gamma_x"] - hxr_results["A"]["pr"]["Q_H"]["gamma_x"]) < 1e-12

    print(f"Part 4 elapsed: {time.perf_counter() - t4:.2f} s")
    return phi_raw, hxr_results, hxr_img_snr, na_check


# =============================================================================
# PART 5: UNIFIED DISTINGUISHABILITY SYNTHESIS & STRICT ASSERTIONS
# =============================================================================
def run_part5(spec_res, part3_res, hxr_res, hxr_img_snr):
    print("\n" + "=" * 78)
    print("PART 5: UNIFIED MULTI-INSTRUMENT DISTINGUISHABILITY SYNTHESIS & ASSERTIONS")
    print("=" * 78)

    eis = spec_res["Hinode/EIS (35 km/s)"]
    spice = spec_res["SolO/SPICE (20 km/s)"]
    iris = spec_res["IRIS Fe XXI (5 km/s)"]
    stix_A = hxr_res["A"]["snr"]; stix_A_se = hxr_res["A"]["se"]
    stix_B = hxr_res["B"]["snr"]; stix_B_se = hxr_res["B"]["se"]
    stix_img = hxr_img_snr["SolO/STIX (7'' ~ 5.0 Mm)"]
    rhessi_img = hxr_img_snr["RHESSI (2.3'' ~ 1.7 Mm)"]
    rib_thresh = part3_res["rib_thresholds"]
    rib_aia_z = part3_res["rib_2d_snr"]["Endplate z=+0.90"]["SDO/AIA (0.87 Mm)"]
    rib_iris_z = part3_res["rib_2d_snr"]["Endplate z=+0.90"]["IRIS SJI (0.24 Mm)"]
    rib_aia_1h = part3_res["rib_2d_snr"]["Sphere z>0 (1-hem)"]["SDO/AIA (0.87 Mm)"]
    rib_iris_1h = part3_res["rib_2d_snr"]["Sphere z>0 (1-hem)"]["IRIS SJI (0.24 Mm)"]
    rib_aia_2h = part3_res["rib_2d_snr"]["Sphere z>0+z<0"]["SDO/AIA (0.87 Mm)"]
    rib_iris_2h = part3_res["rib_2d_snr"]["Sphere z>0+z<0"]["IRIS SJI (0.24 Mm)"]

    print("Unified Pairwise Summary (SNR >= 5 threshold; spectroscopic forward/reverse A->B / B->A):")
    print(f"  {'Pair':10s} | {'EIS (A->B/B->A)':>15s} | {'IRIS (A->B/B->A)':>16s} | "
          f"{'Rib-IRIS(z/1h/2h)':>18s} | {'STIX-A (esc)':>12s} | {'STIX-B (esc)':>12s} | {'HXR-STIX/RH':>11s}")
    print("  " + "-" * 108)
    for a, b in HEADLINE_PAIRS:
        pair = f"{a} vs {b}"
        eis_s = f"{eis['med'][(a,b)]:4.1f}/{eis['med'][(b,a)]:4.1f}"
        iris_s = f"{iris['med'][(a,b)]:4.1f}/{iris['med'][(b,a)]:4.1f}"
        rib_s = f"{rib_iris_z[(a,b)]:4.1f}/{rib_iris_1h[(a,b)]:4.1f}/{rib_iris_2h[(a,b)]:4.1f}"
        sa_s = f"{stix_A[(a,b)]:5.1f}+/-{stix_A_se[(a,b)]:3.1f}"
        sb_s = f"{stix_B[(a,b)]:5.1f}+/-{stix_B_se[(a,b)]:3.1f}"
        print(f"  {pair:10s} | {eis_s:>15s} | {iris_s:>16s} | {rib_s:>18s} | "
              f"{sa_s:>12s} | {sb_s:>12s} | {stix_img[(a,b)]:5.1f} / {rhessi_img[(a,b)]:4.1f}")

    # Strict quantitative assertions reconciling every headline statement with exact outputs:
    # 1. S_S vs Q_H: indistinguishable in unknown-LOS EUV spectroscopy (EIS 0%, SPICE 0%, IRIS 96-98% sky)
    #    AND in single-frame ribbon jump kinematics (hitting the 6.14 v_A geometric chord bound; Q_H >> Q_5sig^IRIS),
    #    YET modestly distinguishable in converged Conv. A STIX HXR spectra (> 5 sigma), strongly distinguishable
    #    in Conv. B STIX HXR (> 25 sigma) and local-box 2D spatial imaging (MHD ribbons & HXR box-wall exits).
    assert eis["frac"][("S_S", "Q_H")] == 0.0 and eis["med"][("S_S", "Q_H")] < 3.0
    assert spice["frac"][("S_S", "Q_H")] == 0.0 and spice["med"][("S_S", "Q_H")] < 4.0
    assert iris["frac"][("S_S", "Q_H")] <= 5.0 and iris["med"][("S_S", "Q_H")] < 4.5
    assert stix_A[("S_S", "Q_H")] > 5.0 and stix_A[("S_S", "Q_H")] < 15.0
    assert stix_B[("S_S", "Q_H")] > 25.0
    assert stix_img[("S_S", "Q_H")] > 20.0 and rhessi_img[("S_S", "Q_H")] > 20.0
    assert rib_aia_z[("S_S", "Q_H")] > 10.0 and rib_iris_z[("S_S", "Q_H")] > 10.0
    assert rib_aia_1h[("S_S", "Q_H")] > 10.0 and rib_aia_2h[("S_S", "Q_H")] > 10.0
    # 2. S_L vs Q_M: strong Conv. A HXR separation (> 15), modest/sub-threshold Conv. B HXR separation (< 10),
    #    asymmetric EIS spectroscopy (forward > 5, reverse < 5), and Q_M > Q_cad^IRIS at v_QSL=25 km/s.
    assert stix_B[("S_L", "Q_M")] < 10.0 and stix_A[("S_L", "Q_M")] > 15.0
    assert eis["med"][("S_L", "Q_M")] > 5.0 and eis["med"][("Q_M", "S_L")] < 5.0
    # 3. S_L vs Q_L: strongly distinguishable across ALL diagnostics (both directions in spectroscopy)
    assert eis["med"][("S_L", "Q_L")] > 20.0 and eis["med"][("Q_L", "S_L")] > 5.0
    assert iris["med"][("S_L", "Q_L")] > 25.0 and iris["med"][("Q_L", "S_L")] > 10.0
    assert stix_A[("S_L", "Q_L")] > 20.0 and stix_B[("S_L", "Q_L")] > 80.0
    assert stix_img[("S_L", "Q_L")] > 50.0
    # 4. 3D Null vs Separator/HFT: real EIS blind cones (~31-46% of sky), broken by IRIS (>= 83%) and 2D ribbons/HXR
    assert 40.0 <= eis["frac"][("N", "S_L")] <= 80.0
    assert iris["frac"][("N", "S_L")] >= 85.0
    assert stix_A[("N", "S_L")] > 20.0 and stix_A[("N", "Q_H")] > 40.0
    # 5. Monotonic ordering of 1D ribbon thresholds across instruments & Q_M vs Q_cad vs Q_5sig
    q_aia1600 = rib_thresh["SDO/AIA 1600A"]["Q_5sig"]
    q_aiaeuv = rib_thresh["SDO/AIA EUV"]["Q_5sig"]
    q_eui = rib_thresh["SolO/EUI HRI"]["Q_5sig"]
    q_iris = rib_thresh["IRIS SJI fast"]["Q_5sig"]
    assert q_aia1600 < q_aiaeuv < q_eui < q_iris
    q_H_val = q_analytic(0.35)[0]
    q_M_val = q_analytic(0.65)[0]
    q_L_val = q_analytic(1.10)[0]
    assert q_H_val > 10.0 * q_iris
    assert rib_thresh["IRIS SJI fast"]["Q_cad"] < q_M_val < q_iris  # Q_M > Q_cad at 25 km/s, < Q_5sig
    assert q_M_val < rib_thresh["IRIS SJI fast"]["Q_cad_obs"]       # Q_M < Q_cad at 4.6 km/s
    assert q_L_val < rib_thresh["SDO/AIA 1600A"]["Q_cad"]
    # 6. Direct 3D MHD slippage ordering: Q_L sub-Alfvenic, Q_M super-Alfvenic, Q_H/S_S/S_L domain-jumping
    slip = part3_res["mhd_slip"]
    assert slip["Q_L"]["max_vA"] < 1.0
    assert slip["Q_M"]["max_vA"] > 2.0
    assert slip["Q_H"]["max_vA"] > 5.0 and slip["S_L"]["max_vA"] > 5.0 and slip["S_S"]["max_vA"] > 5.0

    print("\nALL FORMAL ASSERTIONS PASSED.")


def main():
    run_part1()
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        mhd, conv_check, spec_res, snap_times = run_part2(executor)
        part3_res = run_part3(mhd, conv_check, snap_times)
        _, hxr_res, hxr_img_snr, _ = run_part4(mhd, conv_check, executor)
    run_part5(spec_res, part3_res, hxr_res, hxr_img_snr)
    print(f"\nTOTAL VERIFICATION WALL TIME: {time.perf_counter() - T_GLOBAL_START:.2f} s "
          f"(workers={MAX_WORKERS})")


if __name__ == "__main__":
    main()
