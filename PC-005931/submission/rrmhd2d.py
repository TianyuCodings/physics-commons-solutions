#!/usr/bin/env python3
"""
2D Shock-Capturing Single-Fluid Resistive Relativistic MHD (RRMHD) Solver
=========================================================================
Equations: Antiparallel 2D RRMHD (B_z = 0, v_z = 0, E_x = E_y = 0, J = J_z z_hat)
with uniform magnetic diffusivity eta and relativistic ideal-gas EOS Gamma_a = 4/3
(w = rho + 4p, Lorentz-Heaviside units c = 1, 4*pi -> 1).

Numerical scheme:
  - Spatial reconstruction: 5th-order WENO5-Z with local positivity-preserving MC fallback
  - Hyperbolic fluxes: Split Fluid-HLL (RMHD fast-wave speed bounds) + exact upwind Maxwell
    stresses and Poynting flux (consistent with Faraday/Ampere upwind states)
  - Magnetic divergence control: Staggered Constrained Transport (CT) with 2D WENO5-Z upwind
    corner E_z preserving div(B) = 0 to machine precision (~1e-15)
  - Time integration: 3-stage Globally Stiffly Accurate (GSA) A/L-stable IMEX-SSP2(3,3,2)
  - Implicit Ohm + con2prim: Globally convergent bracketed Newton solver on the strictly concave
    admissible E_z interval, zero-NaN guaranteed with floor-energy accounting.

Supports both pure NumPy (zero extra dependencies, used by verify.py) and optional Numba
JIT acceleration (for high-resolution 2D parameter sweeps).
"""

import math
import numpy as np

try:
    from numba import njit, prange
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    prange = range
    def njit(*args, **kwargs):
        def dec(f):
            return f
        return dec


# ==============================================================================
# Core Scalar Con2Prim & Implicit Ohm Solver (Numba-compiled & Pure-NumPy)
# ==============================================================================

@njit(cache=True)
def _srhd_con2prim_scalar(D, Sx, Sy, tau, p_floor):
    S2 = Sx * Sx + Sy * Sy
    E_min = math.sqrt(D * D + S2)
    if D < 1e-14:
        D = 1e-14
    if tau <= E_min * (1.0 + 1e-14):
        tau = E_min * (1.0 + 1e-12)
    # Tight analytic initial guess for y = D * h (exact in ultrarelativistic limit, near-exact in cold limit)
    # Solving (3y^2 + 4S^2 + Dy)/(4*sqrt(y^2+S^2)) = tau
    y = (4.0 / 3.0) * tau - (1.0 / 3.0) * D
    if y < D * 1.00001:
        y = D * 1.00001
    tol_F = 1e-13 * max(1.0, tau)
    for _ in range(25):
        Z = math.sqrt(y * y + S2)
        invZ = 1.0 / Z
        F = 0.25 * (3.0 * y * y + 4.0 * S2 + D * y) * invZ - tau
        if abs(F) < tol_F:
            break
        invZ3 = invZ * invZ * invZ
        dF = 0.25 * (3.0 * y * invZ - S2 * y * invZ3 + D * S2 * invZ3)
        if dF <= 1e-30:
            break
        y_new = y - F / dF
        if y_new <= D:
            y = 0.5 * (y + D)
        else:
            y = y_new
    Z = math.sqrt(y * y + S2)
    invZ = 1.0 / Z
    G = Z / y
    rho = D / G
    if rho < 1e-14:
        rho = 1e-14
    p = 0.25 * y * (y - D) * invZ
    if p < p_floor:
        p = p_floor
        Z = G * G * (rho + 4.0 * p)
        invZ = 1.0 / Z
    vx = Sx * invZ
    vy = Sy * invZ
    v2 = vx * vx + vy * vy
    if v2 >= 0.9999:
        sc = math.sqrt(0.9999 / v2)
        vx *= sc
        vy *= sc
        G = 1.0 / math.sqrt(1.0 - 0.9999)
    return rho, p, vx, vy, G, Z


@njit(cache=True)
def _g_margin(Ez, D, mx, my, En, Bx, By, B2):
    tau = En - 0.5 * (B2 + Ez * Ez)
    Sx = mx + Ez * By
    Sy = my - Ez * Bx
    return tau - math.sqrt(D * D + Sx * Sx + Sy * Sy)


@njit(cache=True)
def _implicit_ohm_cell(D, mx, my, En, Bx, By, Ez_star, lam, p_floor):
    """Solve Ez - Ez_star + lam * Gamma(Ez) * (Ez + vx(Ez)*By - vy(Ez)*Bx) = 0."""
    B2 = Bx * Bx + By * By
    cross_mB = mx * By - my * Bx
    floor_dE = 0.0

    Z_est = En - 0.5 * B2
    if Z_est < D:
        Z_est = D
    Ez = (Ez_star - lam * cross_mB / Z_est) / (1.0 + lam * (1.0 + B2 / Z_est))

    margin_tol = 1e-13 * max(1.0, En)
    g_val = _g_margin(Ez, D, mx, my, En, Bx, By, B2)
    if g_val <= margin_tol:
        Ez_p = -cross_mB / (B2 + max(Z_est, D))
        for _ in range(20):
            Sx = mx + Ez_p * By
            Sy = my - Ez_p * Bx
            Emin = math.sqrt(D * D + Sx * Sx + Sy * Sy)
            num = cross_mB + B2 * Ez_p
            gp = -Ez_p - num / Emin
            gpp = -1.0 - B2 / Emin + (num * num) / (Emin * Emin * Emin)
            if abs(gp) < 1e-12 * max(1.0, math.sqrt(B2) + abs(Ez_p)):
                break
            Ez_p -= gp / min(gpp, -1e-12)
        g_peak = _g_margin(Ez_p, D, mx, my, En, Bx, By, B2)
        if g_peak <= 1e-12 * max(1.0, En):
            Sx = mx + Ez_p * By
            Sy = my - Ez_p * Bx
            Emin = math.sqrt(D * D + Sx * Sx + Sy * Sy)
            En_new = 0.5 * (B2 + Ez_p * Ez_p) + Emin + 4.0 * p_floor
            floor_dE = max(0.0, En_new - En)
            En = En_new
            Ez = Ez_p
            rho, p, vx, vy, G, Z = _srhd_con2prim_scalar(D, Sx, Sy, En - 0.5 * (B2 + Ez * Ez), p_floor)
            ez_com = G * (Ez + vx * By - vy * Bx)
            return Ez, En, rho, p, G * vx, G * vy, ez_com, floor_dE
        Ez = Ez_p

    Sx = mx + Ez * By
    Sy = my - Ez * Bx
    tau = En - 0.5 * (B2 + Ez * Ez)
    rho, p, vx, vy, G, Z = _srhd_con2prim_scalar(D, Sx, Sy, tau, p_floor)
    ez_com = G * (Ez + vx * By - vy * Bx)
    r = Ez - Ez_star + lam * ez_com
    tol = 1e-12 * (1.0 + lam) * max(1.0, abs(Ez_star), math.sqrt(B2))

    has_lo = False
    has_hi = False
    Ez_lo = Ez
    Ez_hi = Ez
    if r < 0.0:
        has_lo = True
        Ez_lo = Ez
    else:
        has_hi = True
        Ez_hi = Ez

    for _ in range(35):
        if abs(r) <= tol:
            break
        dR = 1.0 + lam * G * (1.0 + B2 / max(Z, 1e-15))
        step = r / dR
        Ez_try = Ez - step
        if has_lo and has_hi:
            if Ez_try <= Ez_lo or Ez_try >= Ez_hi:
                Ez_try = 0.5 * (Ez_lo + Ez_hi)
        alpha = 1.0
        while _g_margin(Ez_try, D, mx, my, En, Bx, By, B2) <= margin_tol and alpha > 1e-10:
            alpha *= 0.5
            Ez_try = Ez - alpha * step
        if _g_margin(Ez_try, D, mx, my, En, Bx, By, B2) <= margin_tol:
            if has_lo and has_hi:
                Ez_try = 0.5 * (Ez_lo + Ez_hi)
            else:
                # Bisect to the exact edge of g(Ez) > margin_tol to see if r changes sign inside
                e_in = Ez
                e_out = Ez - step
                for _ in range(30):
                    e_mid = 0.5 * (e_in + e_out)
                    if _g_margin(e_mid, D, mx, my, En, Bx, By, B2) > margin_tol:
                        e_in = e_mid
                    else:
                        e_out = e_mid
                Sx_e = mx + e_in * By
                Sy_e = my - e_in * Bx
                tau_e = En - 0.5 * (B2 + e_in * e_in)
                _, _, vx_e, vy_e, G_e, _ = _srhd_con2prim_scalar(D, Sx_e, Sy_e, tau_e, p_floor)
                r_e = e_in - Ez_star + lam * G_e * (e_in + vx_e * By - vy_e * Bx)
                if (r < 0.0 and r_e >= 0.0) or (r > 0.0 and r_e <= 0.0):
                    if r_e < 0.0:
                        Ez_lo = e_in
                        has_lo = True
                    else:
                        Ez_hi = e_in
                        has_hi = True
                    Ez_try = 0.5 * (Ez_lo + Ez_hi)
                else:
                    # Root lies slightly outside g > 0; clamp cleanly at admissible boundary
                    Ez = e_in
                    Sx = mx + Ez * By
                    Sy = my - Ez * Bx
                    tau = En - 0.5 * (B2 + Ez * Ez)
                    rho, p, vx, vy, G, Z = _srhd_con2prim_scalar(D, Sx, Sy, tau, p_floor)
                    ez_com = G * (Ez + vx * By - vy * Bx)
                    return Ez, En, rho, p, G * vx, G * vy, ez_com, floor_dE
        Ez = Ez_try
        Sx = mx + Ez * By
        Sy = my - Ez * Bx
        tau = En - 0.5 * (B2 + Ez * Ez)
        rho, p, vx, vy, G, Z = _srhd_con2prim_scalar(D, Sx, Sy, tau, p_floor)
        ez_com = G * (Ez + vx * By - vy * Bx)
        r = Ez - Ez_star + lam * ez_com
        if r < 0.0:
            if (not has_lo) or Ez > Ez_lo:
                Ez_lo = Ez
                has_lo = True
        else:
            if (not has_hi) or Ez < Ez_hi:
                Ez_hi = Ez
                has_hi = True

    return Ez, En, rho, p, G * vx, G * vy, ez_com, floor_dE


@njit(cache=True)
def _weno5z_scalar_lr(vm2, vm1, v0, vp1, vp2):
    c13 = 13.0 / 12.0
    eps = 1e-40
    t0a = vm2 - 2.0 * vm1 + v0
    t0b = vm2 - 4.0 * vm1 + 3.0 * v0
    b0 = c13 * t0a * t0a + 0.25 * t0b * t0b
    t1a = vm1 - 2.0 * v0 + vp1
    t1b = vm1 - vp1
    b1 = c13 * t1a * t1a + 0.25 * t1b * t1b
    t2a = v0 - 2.0 * vp1 + vp2
    t2b = 3.0 * v0 - 4.0 * vp1 + vp2
    b2 = c13 * t2a * t2a + 0.25 * t2b * t2b
    t5 = abs(b0 - b2)
    r0 = t5 / (b0 + eps)
    r1 = t5 / (b1 + eps)
    r2 = t5 / (b2 + eps)
    w0 = 1.0 + r0 * r0
    w1 = 1.0 + r1 * r1
    w2 = 1.0 + r2 * r2
    a0r = 0.1 * w0
    a1r = 0.6 * w1
    a2r = 0.3 * w2
    vr = (a0r * (2.0 * vm2 - 7.0 * vm1 + 11.0 * v0)
          + a1r * (-vm1 + 5.0 * v0 + 2.0 * vp1)
          + a2r * (2.0 * v0 + 5.0 * vp1 - vp2)) / (6.0 * (a0r + a1r + a2r))
    a0l = 0.3 * w0
    a1l = 0.6 * w1
    a2l = 0.1 * w2
    vl = (a0l * (2.0 * v0 + 5.0 * vm1 - vm2)
          + a1l * (-vp1 + 5.0 * v0 + 2.0 * vm1)
          + a2l * (2.0 * vp2 - 7.0 * vp1 + 11.0 * v0)) / (6.0 * (a0l + a1l + a2l))
    return vl, vr


@njit(cache=True)
def _weno5z_pos_scalar_lr(vm2, vm1, v0, vp1, vp2):
    vl, vr = _weno5z_scalar_lr(vm2, vm1, v0, vp1, vp2)
    if vl <= 0.25 * v0 or vr <= 0.25 * v0 or vl >= 4.0 * v0 or vr >= 4.0 * v0:
        dl = v0 - vm1
        dr = vp1 - v0
        if dl * dr <= 0.0:
            sl = 0.0
        else:
            dc = 0.5 * (vp1 - vm1)
            s = 2.0 * min(abs(dl), abs(dr))
            if abs(dc) < s:
                sl = dc
            else:
                sl = s if dl > 0.0 else -s
        vl = v0 - 0.5 * sl
        vr = v0 + 0.5 * sl
    return vl, vr


@njit(cache=True)
def _rmhd_fast_bounds_scalar(p, vn, vt, Bn, Bt, Ez, w):
    cs2 = (4.0 / 3.0) * p / w
    b2 = Bn * Bn + Bt * Bt - Ez * Ez
    if b2 < 0.0:
        b2 = 0.0
    cA2 = b2 / (w + b2)
    a2 = cs2 + cA2 - cs2 * cA2
    if a2 > 0.999999:
        a2 = 0.999999
    v2 = vn * vn + vt * vt
    omv2 = 1.0 - v2
    if omv2 < 1e-15:
        omv2 = 1e-15
    den = 1.0 - v2 * a2
    rad = den - vn * vn * (1.0 - a2)
    if rad < 0.0:
        rad = 0.0
    s = math.sqrt(a2 * omv2 * rad)
    return (vn * (1.0 - a2) - s) / den, (vn * (1.0 - a2) + s) / den


@njit(parallel=True, cache=True)
def _compute_rhs_2d_numba(P, Ez, Bx_c, By_c, Bx_f, By_f, nx, ny, ng, dx, dy, bc_y_wall):
    """Parallel Numba RHS computation: WENO5-Z + Split Fluid-HLL + Upwind Maxwell CT."""
    dU_x = np.zeros((5, nx, ny))
    dU_y = np.zeros((5, nx, ny))
    dBx_f = np.zeros((nx + 1, ny))
    dBy_f = np.zeros((nx, ny + 1))

    Ez_x_avg = np.empty((nx + 1, ny + 2 * ng))
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy

    # 1a. Ghost-j rows of Ez_x_avg for CT
    for jg in range(2 * ng):
        j = jg if jg < ng else (ny + jg)
        ez_l = np.empty(nx + 2)
        ez_r = np.empty(nx + 2)
        for k in range(nx + 2):
            i = ng - 1 + k
            vl, vr = _weno5z_scalar_lr(Ez[i-2, j], Ez[i-1, j], Ez[i, j], Ez[i+1, j], Ez[i+2, j])
            ez_l[k] = vl
            ez_r[k] = vr
        for fi in range(nx + 1):
            Ez_x_avg[fi, j] = 0.5 * (ez_r[fi] + ez_l[fi + 1])

    # 1b. Active X-fluxes + active Ez_x_avg (fused, parallel over j0)
    for j0 in prange(ny):
        j = ng + j0
        rho_l = np.empty(nx + 2); rho_r = np.empty(nx + 2)
        p_l   = np.empty(nx + 2); p_r   = np.empty(nx + 2)
        ux_l  = np.empty(nx + 2); ux_r  = np.empty(nx + 2)
        uy_l  = np.empty(nx + 2); uy_r  = np.empty(nx + 2)
        by_l  = np.empty(nx + 2); by_r  = np.empty(nx + 2)
        ez_l  = np.empty(nx + 2); ez_r  = np.empty(nx + 2)
        Fx = np.empty((5, nx + 1))

        for k in range(nx + 2):
            i = ng - 1 + k
            rho_l[k], rho_r[k] = _weno5z_pos_scalar_lr(P[0, i-2, j], P[0, i-1, j], P[0, i, j], P[0, i+1, j], P[0, i+2, j])
            p_l[k],   p_r[k]   = _weno5z_pos_scalar_lr(P[1, i-2, j], P[1, i-1, j], P[1, i, j], P[1, i+1, j], P[1, i+2, j])
            ux_l[k],  ux_r[k]  = _weno5z_scalar_lr(P[2, i-2, j], P[2, i-1, j], P[2, i, j], P[2, i+1, j], P[2, i+2, j])
            uy_l[k],  uy_r[k]  = _weno5z_scalar_lr(P[3, i-2, j], P[3, i-1, j], P[3, i, j], P[3, i+1, j], P[3, i+2, j])
            by_l[k],  by_r[k]  = _weno5z_scalar_lr(By_c[i-2, j], By_c[i-1, j], By_c[i, j], By_c[i+1, j], By_c[i+2, j])
            ez_l[k],  ez_r[k]  = _weno5z_scalar_lr(Ez[i-2, j], Ez[i-1, j], Ez[i, j], Ez[i+1, j], Ez[i+2, j])
        for fi in range(nx + 1):
            rL = rho_r[fi]; rR = rho_l[fi + 1]
            pL = p_r[fi];   pR = p_l[fi + 1]
            uL = ux_r[fi];  uR = ux_l[fi + 1]
            vL = uy_r[fi];  vR = uy_l[fi + 1]
            ByL = by_r[fi]; ByR = by_l[fi + 1]
            EzL = ez_r[fi]; EzR = ez_l[fi + 1]
            Ez_x_avg[fi, j] = 0.5 * (EzL + EzR)
            BxS = Bx_f[ng + fi, j]

            GL = math.sqrt(1.0 + uL * uL + vL * vL)
            GR = math.sqrt(1.0 + uR * uR + vR * vR)
            vxL = uL / GL; vyL = vL / GL
            vxR = uR / GR; vyR = vR / GR
            wL = rL + 4.0 * pL; wR = rR + 4.0 * pR
            ZL = GL * GL * wL;  ZR = GR * GR * wR
            DL = GL * rL;       DR = GR * rR

            mxfL = ZL * vxL; mxfR = ZR * vxR
            myfL = ZL * vyL; myfR = ZR * vyR
            EfL  = ZL - pL;  EfR  = ZR - pR

            lmL, lpL = _rmhd_fast_bounds_scalar(pL, vxL, vyL, BxS, ByL, EzL, wL)
            lmR, lpR = _rmhd_fast_bounds_scalar(pR, vxR, vyR, BxS, ByR, EzR, wR)
            sL = min(0.0, min(lmL, lmR))
            sR = max(0.0, max(lpL, lpR))
            ds = sR - sL
            if ds < 1e-14:
                ds = 1e-14
            inv_ds = 1.0 / ds
            sLsR = sL * sR

            EzS = 0.5 * (EzL + EzR + ByR - ByL)
            ByS = 0.5 * (ByL + ByR + EzR - EzL)

            Fx[0, fi] = (sR * (DL * vxL) - sL * (DR * vxR) + sLsR * (DR - DL)) * inv_ds
            Fx[1, fi] = (sR * (ZL * vxL * vxL + pL) - sL * (ZR * vxR * vxR + pR) + sLsR * (mxfR - mxfL)) * inv_ds + 0.5 * (ByS * ByS - BxS * BxS + EzS * EzS)
            Fx[2, fi] = (sR * (ZL * vxL * vyL) - sL * (ZR * vxR * vyR) + sLsR * (myfR - myfL)) * inv_ds - BxS * ByS
            Fx[3, fi] = (sR * mxfL - sL * mxfR + sLsR * (EfR - EfL)) * inv_ds - EzS * ByS
            Fx[4, fi] = -ByS

        for i0 in range(nx):
            dU_x[0, i0, j0] = -(Fx[0, i0 + 1] - Fx[0, i0]) * inv_dx
            dU_x[1, i0, j0] = -(Fx[1, i0 + 1] - Fx[1, i0]) * inv_dx
            dU_x[2, i0, j0] = -(Fx[2, i0 + 1] - Fx[2, i0]) * inv_dx
            dU_x[3, i0, j0] = -(Fx[3, i0 + 1] - Fx[3, i0]) * inv_dx
            dU_x[4, i0, j0] = -(Fx[4, i0 + 1] - Fx[4, i0]) * inv_dx

    # 2. Active Y-fluxes (parallel over i0, contiguous in j!)
    for i0 in prange(nx):
        i = ng + i0
        rho_b = np.empty(ny + 2); rho_t = np.empty(ny + 2)
        p_b   = np.empty(ny + 2); p_t   = np.empty(ny + 2)
        ux_b  = np.empty(ny + 2); ux_t  = np.empty(ny + 2)
        uy_b  = np.empty(ny + 2); uy_t  = np.empty(ny + 2)
        bx_b  = np.empty(ny + 2); bx_t  = np.empty(ny + 2)
        ez_b  = np.empty(ny + 2); ez_t  = np.empty(ny + 2)
        Gy = np.empty((5, ny + 1))

        for k in range(ny + 2):
            j = ng - 1 + k
            rho_b[k], rho_t[k] = _weno5z_pos_scalar_lr(P[0, i, j-2], P[0, i, j-1], P[0, i, j], P[0, i, j+1], P[0, i, j+2])
            p_b[k],   p_t[k]   = _weno5z_pos_scalar_lr(P[1, i, j-2], P[1, i, j-1], P[1, i, j], P[1, i, j+1], P[1, i, j+2])
            ux_b[k],  ux_t[k]  = _weno5z_scalar_lr(P[2, i, j-2], P[2, i, j-1], P[2, i, j], P[2, i, j+1], P[2, i, j+2])
            uy_b[k],  uy_t[k]  = _weno5z_scalar_lr(P[3, i, j-2], P[3, i, j-1], P[3, i, j], P[3, i, j+1], P[3, i, j+2])
            bx_b[k],  bx_t[k]  = _weno5z_scalar_lr(Bx_c[i, j-2], Bx_c[i, j-1], Bx_c[i, j], Bx_c[i, j+1], Bx_c[i, j+2])
            ez_b[k],  ez_t[k]  = _weno5z_scalar_lr(Ez[i, j-2], Ez[i, j-1], Ez[i, j], Ez[i, j+1], Ez[i, j+2])
        for fj in range(ny + 1):
            rB = rho_t[fj]; rT = rho_b[fj + 1]
            pB = p_t[fj];   pT = p_b[fj + 1]
            uB = ux_t[fj];  uT = ux_b[fj + 1]
            vB = uy_t[fj];  vT = uy_b[fj + 1]
            BxB = bx_t[fj]; BxT = bx_b[fj + 1]
            EzB = ez_t[fj]; EzT = ez_b[fj + 1]
            ByS = By_f[i, ng + fj]

            GB = math.sqrt(1.0 + uB * uB + vB * vB)
            GT = math.sqrt(1.0 + uT * uT + vT * vT)
            vxB = uB / GB; vyB = vB / GB
            vxT = uT / GT; vyT = vT / GT
            wB = rB + 4.0 * pB; wT = rT + 4.0 * pT
            ZB = GB * GB * wB;  ZT = GT * GT * wT
            DB = GB * rB;       DT = GT * rT

            mxfB = ZB * vxB; mxfT = ZT * vxT
            myfB = ZB * vyB; myfT = ZT * vyT
            EfB  = ZB - pB;  EfT  = ZT - pT

            lmB, lpB = _rmhd_fast_bounds_scalar(pB, vyB, vxB, ByS, BxB, EzB, wB)
            lmT, lpT = _rmhd_fast_bounds_scalar(pT, vyT, vxT, ByS, BxT, EzT, wT)
            sL = min(0.0, min(lmB, lmT))
            sR = max(0.0, max(lpB, lpT))
            ds = sR - sL
            if ds < 1e-14:
                ds = 1e-14
            inv_ds = 1.0 / ds
            sLsR = sL * sR

            EzS = 0.5 * (EzB + EzT + BxB - BxT)
            BxS = 0.5 * (BxB + BxT + EzB - EzT)

            Gy[0, fj] = (sR * (DB * vyB) - sL * (DT * vyT) + sLsR * (DT - DB)) * inv_ds
            Gy[1, fj] = (sR * (ZB * vyB * vxB) - sL * (ZT * vyT * vxT) + sLsR * (mxfT - mxfB)) * inv_ds - BxS * ByS
            Gy[2, fj] = (sR * (ZB * vyB * vyB + pB) - sL * (ZT * vyT * vyT + pT) + sLsR * (myfT - myfB)) * inv_ds + 0.5 * (BxS * BxS - ByS * ByS + EzS * EzS)
            Gy[3, fj] = (sR * myfB - sL * myfT + sLsR * (EfT - EfB)) * inv_ds + EzS * BxS
            Gy[4, fj] = BxS

        for j0 in range(ny):
            dU_y[0, i0, j0] = -(Gy[0, j0 + 1] - Gy[0, j0]) * inv_dy
            dU_y[1, i0, j0] = -(Gy[1, j0 + 1] - Gy[1, j0]) * inv_dy
            dU_y[2, i0, j0] = -(Gy[2, j0 + 1] - Gy[2, j0]) * inv_dy
            dU_y[3, i0, j0] = -(Gy[3, j0 + 1] - Gy[3, j0]) * inv_dy
            dU_y[4, i0, j0] = -(Gy[4, j0 + 1] - Gy[4, j0]) * inv_dy

    dU = dU_x + dU_y

    # 3. Staggered CT Corner E_z (parallel)
    Ez_c = np.empty((nx + 1, ny + 1))
    for fi in prange(nx + 1):
        ixf = ng + fi
        ez_b2 = np.empty(ny + 2); ez_t2 = np.empty(ny + 2)
        bx_b2 = np.empty(ny + 2); bx_t2 = np.empty(ny + 2)
        for k in range(ny + 2):
            j = ng - 1 + k
            ez_b2[k], ez_t2[k] = _weno5z_scalar_lr(Ez_x_avg[fi, j-2], Ez_x_avg[fi, j-1], Ez_x_avg[fi, j], Ez_x_avg[fi, j+1], Ez_x_avg[fi, j+2])
            bx_b2[k], bx_t2[k] = _weno5z_scalar_lr(Bx_f[ixf, j-2], Bx_f[ixf, j-1], Bx_f[ixf, j], Bx_f[ixf, j+1], Bx_f[ixf, j+2])
        for fj in range(ny + 1):
            Ez_c[fi, fj] = 0.5 * (ez_t2[fj] + ez_b2[fj + 1]) - 0.5 * (bx_b2[fj + 1] - bx_t2[fj])

    for fj in prange(ny + 1):
        jyf = ng + fj
        by_l2 = np.empty(nx + 2); by_r2 = np.empty(nx + 2)
        for k in range(nx + 2):
            i = ng - 1 + k
            by_l2[k], by_r2[k] = _weno5z_scalar_lr(By_f[i-2, jyf], By_f[i-1, jyf], By_f[i, jyf], By_f[i+1, jyf], By_f[i+2, jyf])
        for fi in range(nx + 1):
            Ez_c[fi, fj] += 0.5 * (by_l2[fi + 1] - by_r2[fi])

    if bc_y_wall:
        for fi in range(nx + 1):
            Ez_c[fi, 0] = 0.0
            Ez_c[fi, ny] = 0.0

    for fi in prange(nx + 1):
        for j0 in range(ny):
            dBx_f[fi, j0] = -(Ez_c[fi, j0 + 1] - Ez_c[fi, j0]) * inv_dy
    for i0 in prange(nx):
        for fj in range(ny + 1):
            dBy_f[i0, fj] = (Ez_c[i0 + 1, fj] - Ez_c[i0, fj]) * inv_dx

    return dU, dBx_f, dBy_f


@njit(parallel=True, cache=True)
def _imex_stage_numba(U_n, Bx_f_n, By_f_n, dU_comb, dBx_comb, dBy_comb, J_comb, cr_cur, dt, eta, nx, ny, ng, p_floor):
    U_out = U_n.copy()
    Bx_f_out = Bx_f_n.copy()
    By_f_out = By_f_n.copy()
    P_out = np.zeros((4, nx + 2 * ng, ny + 2 * ng))
    Jz_out = np.zeros((nx, ny))

    for fi in prange(nx + 1):
        for j0 in range(ny):
            Bx_f_out[ng + fi, ng + j0] = Bx_f_n[ng + fi, ng + j0] + dt * dBx_comb[fi, j0]
    for i0 in prange(nx):
        for fj in range(ny + 1):
            By_f_out[ng + i0, ng + fj] = By_f_n[ng + i0, ng + fj] + dt * dBy_comb[i0, fj]

    lam = cr_cur * dt / eta
    inv_eta = 1.0 / eta
    floor_per_i = np.zeros(nx)

    for i0 in prange(nx):
        i = ng + i0
        fsum = 0.0
        for j0 in range(ny):
            j = ng + j0
            D = U_n[0, i, j] + dt * dU_comb[0, i0, j0]
            mx = U_n[1, i, j] + dt * dU_comb[1, i0, j0]
            my = U_n[2, i, j] + dt * dU_comb[2, i0, j0]
            En = U_n[3, i, j] + dt * dU_comb[3, i0, j0]
            Ez_star = U_n[4, i, j] + dt * (dU_comb[4, i0, j0] - J_comb[i0, j0])

            Bx = 0.5 * (Bx_f_out[i, j] + Bx_f_out[i + 1, j])
            By = 0.5 * (By_f_out[i, j] + By_f_out[i, j + 1])

            Ez, En_new, rho, p, ux, uy, ez_com, fdE = _implicit_ohm_cell(D, mx, my, En, Bx, By, Ez_star, lam, p_floor)
            fsum += fdE

            U_out[0, i, j] = D
            U_out[1, i, j] = mx
            U_out[2, i, j] = my
            U_out[3, i, j] = En_new
            U_out[4, i, j] = Ez
            P_out[0, i, j] = rho
            P_out[1, i, j] = p
            P_out[2, i, j] = ux
            P_out[3, i, j] = uy
            Jz_out[i0, j0] = ez_com * inv_eta
        floor_per_i[i0] = fsum

    return U_out, Bx_f_out, By_f_out, P_out, Jz_out, float(np.sum(floor_per_i))


# ==============================================================================
# Pure-NumPy Vectorized Backend (exact same algorithm, zero Numba needed!)
# ==============================================================================

def _weno5z_np_axis0(A, pos=False):
    vm2, vm1, v0, vp1, vp2 = A[:-4], A[1:-3], A[2:-2], A[3:-1], A[4:]
    c13, eps = 13.0 / 12.0, 1e-40
    b0 = c13 * (vm2 - 2.0 * vm1 + v0) ** 2 + 0.25 * (vm2 - 4.0 * vm1 + 3.0 * v0) ** 2
    b1 = c13 * (vm1 - 2.0 * v0 + vp1) ** 2 + 0.25 * (vm1 - vp1) ** 2
    b2 = c13 * (v0 - 2.0 * vp1 + vp2) ** 2 + 0.25 * (3.0 * v0 - 4.0 * vp1 + vp2) ** 2
    t5 = np.abs(b0 - b2)
    w0 = 1.0 + (t5 / (b0 + eps)) ** 2
    w1 = 1.0 + (t5 / (b1 + eps)) ** 2
    w2 = 1.0 + (t5 / (b2 + eps)) ** 2
    a0r, a1r, a2r = 0.1 * w0, 0.6 * w1, 0.3 * w2
    vr = (a0r * (2.0 * vm2 - 7.0 * vm1 + 11.0 * v0)
          + a1r * (-vm1 + 5.0 * v0 + 2.0 * vp1)
          + a2r * (2.0 * v0 + 5.0 * vp1 - vp2)) / (6.0 * (a0r + a1r + a2r))
    a0l, a1l, a2l = 0.3 * w0, 0.6 * w1, 0.1 * w2
    vl = (a0l * (2.0 * v0 + 5.0 * vm1 - vm2)
          + a1l * (-vp1 + 5.0 * v0 + 2.0 * vm1)
          + a2l * (2.0 * vp2 - 7.0 * vp1 + 11.0 * v0)) / (6.0 * (a0l + a1l + a2l))
    if pos:
        bad = (vl <= 0.25 * v0) | (vr <= 0.25 * v0) | (vl >= 4.0 * v0) | (vr >= 4.0 * v0)
        if np.any(bad):
            dl, dr, dc = v0 - vm1, vp1 - v0, 0.5 * (vp1 - vm1)
            s = 2.0 * np.minimum(np.abs(dl), np.abs(dr))
            sl = np.where(dl * dr <= 0.0, 0.0, np.where(np.abs(dc) < s, dc, np.copysign(s, dl)))
            vl = np.where(bad, v0 - 0.5 * sl, vl)
            vr = np.where(bad, v0 + 0.5 * sl, vr)
    return vl, vr


def _weno5z_np_axis1(A, pos=False):
    vl, vr = _weno5z_np_axis0(np.swapaxes(A, 0, 1), pos=pos)
    return np.swapaxes(vl, 0, 1), np.swapaxes(vr, 0, 1)


def _rmhd_fast_bounds_np(p, vn, vt, Bn, Bt, Ez, w):
    cs2 = (4.0 / 3.0) * p / w
    b2 = np.maximum(0.0, Bn * Bn + Bt * Bt - Ez * Ez)
    cA2 = b2 / (w + b2)
    a2 = np.minimum(0.999999, cs2 + cA2 - cs2 * cA2)
    v2 = vn * vn + vt * vt
    omv2 = np.maximum(1e-15, 1.0 - v2)
    den = 1.0 - v2 * a2
    s = np.sqrt(a2 * omv2 * np.maximum(0.0, den - vn * vn * (1.0 - a2)))
    return (vn * (1.0 - a2) - s) / den, (vn * (1.0 - a2) + s) / den


def _compute_rhs_2d_numpy(P, Ez, Bx_c, By_c, Bx_f, By_f, nx, ny, ng, dx, dy, bc_y_wall):
    dU = np.zeros((5, nx, ny))
    js = slice(ng, ng + ny)
    is_ = slice(ng, ng + nx)

    ez_xl_all, ez_xr_all = _weno5z_np_axis0(Ez, pos=False)
    Ez_x_avg = 0.5 * (ez_xr_all[:-1, :] + ez_xl_all[1:, :])

    r_l, r_r = _weno5z_np_axis0(P[0, :, js], pos=True)
    p_l, p_r = _weno5z_np_axis0(P[1, :, js], pos=True)
    u_l, u_r = _weno5z_np_axis0(P[2, :, js], pos=False)
    v_l, v_r = _weno5z_np_axis0(P[3, :, js], pos=False)
    by_l, by_r = _weno5z_np_axis0(By_c[:, js], pos=False)

    rL, rR = r_r[:-1], r_l[1:]
    pL, pR = p_r[:-1], p_l[1:]
    uL, uR = u_r[:-1], u_l[1:]
    vL, vR = v_r[:-1], v_l[1:]
    ByL, ByR = by_r[:-1], by_l[1:]
    EzL, EzR = ez_xr_all[:-1, js], ez_xl_all[1:, js]
    BxS = Bx_f[ng:ng + nx + 1, js]

    GL = np.sqrt(1.0 + uL * uL + vL * vL)
    GR = np.sqrt(1.0 + uR * uR + vR * vR)
    vxL, vyL = uL / GL, vL / GL
    vxR, vyR = uR / GR, vR / GR
    wL, wR = rL + 4.0 * pL, rR + 4.0 * pR
    ZL, ZR = GL * GL * wL, GR * GR * wR
    DL, DR = GL * rL, GR * rR
    mxfL, mxfR = ZL * vxL, ZR * vxR
    myfL, myfR = ZL * vyL, ZR * vyR
    EfL, EfR = ZL - pL, ZR - pR

    lmL, lpL = _rmhd_fast_bounds_np(pL, vxL, vyL, BxS, ByL, EzL, wL)
    lmR, lpR = _rmhd_fast_bounds_np(pR, vxR, vyR, BxS, ByR, EzR, wR)
    sL = np.minimum(0.0, np.minimum(lmL, lmR))
    sR = np.maximum(0.0, np.maximum(lpL, lpR))
    inv_ds = 1.0 / np.maximum(1e-14, sR - sL)
    sLsR = sL * sR

    EzS = 0.5 * (EzL + EzR + ByR - ByL)
    ByS = 0.5 * (ByL + ByR + EzR - EzL)

    Fx0 = (sR * (DL * vxL) - sL * (DR * vxR) + sLsR * (DR - DL)) * inv_ds
    Fx1 = (sR * (ZL * vxL * vxL + pL) - sL * (ZR * vxR * vxR + pR) + sLsR * (mxfR - mxfL)) * inv_ds + 0.5 * (ByS * ByS - BxS * BxS + EzS * EzS)
    Fx2 = (sR * (ZL * vxL * vyL) - sL * (ZR * vxR * vyR) + sLsR * (myfR - myfL)) * inv_ds - BxS * ByS
    Fx3 = (sR * mxfL - sL * mxfR + sLsR * (EfR - EfL)) * inv_ds - EzS * ByS
    Fx4 = -ByS

    dU[0] -= (Fx0[1:] - Fx0[:-1]) / dx
    dU[1] -= (Fx1[1:] - Fx1[:-1]) / dx
    dU[2] -= (Fx2[1:] - Fx2[:-1]) / dx
    dU[3] -= (Fx3[1:] - Fx3[:-1]) / dx
    dU[4] -= (Fx4[1:] - Fx4[:-1]) / dx

    r_b, r_t = _weno5z_np_axis1(P[0, is_, :], pos=True)
    p_b, p_t = _weno5z_np_axis1(P[1, is_, :], pos=True)
    u_b, u_t = _weno5z_np_axis1(P[2, is_, :], pos=False)
    v_b, v_t = _weno5z_np_axis1(P[3, is_, :], pos=False)
    bx_b, bx_t = _weno5z_np_axis1(Bx_c[is_, :], pos=False)
    ez_b, ez_t = _weno5z_np_axis1(Ez[is_, :], pos=False)

    rB, rT = r_t[:, :-1], r_b[:, 1:]
    pB, pT = p_t[:, :-1], p_b[:, 1:]
    uB, uT = u_t[:, :-1], u_b[:, 1:]
    vB, vT = v_t[:, :-1], v_b[:, 1:]
    BxB, BxT = bx_t[:, :-1], bx_b[:, 1:]
    EzB, EzT = ez_t[:, :-1], ez_b[:, 1:]
    ByS = By_f[is_, ng:ng + ny + 1]

    GB = np.sqrt(1.0 + uB * uB + vB * vB)
    GT = np.sqrt(1.0 + uT * uT + vT * vT)
    vxB, vyB = uB / GB, vB / GB
    vxT, vyT = uT / GT, vT / GT
    wB, wT = rB + 4.0 * pB, rT + 4.0 * pT
    ZB, ZT = GB * GB * wB, GT * GT * wT
    DB, DT = GB * rB, GT * rT
    mxfB, mxfT = ZB * vxB, ZT * vxT
    myfB, myfT = ZB * vyB, ZT * vyT
    EfB, EfT = ZB - pB, ZT - pT

    lmB, lpB = _rmhd_fast_bounds_np(pB, vyB, vxB, ByS, BxB, EzB, wB)
    lmT, lpT = _rmhd_fast_bounds_np(pT, vyT, vxT, ByS, BxT, EzT, wT)
    sL = np.minimum(0.0, np.minimum(lmB, lmT))
    sR = np.maximum(0.0, np.maximum(lpB, lpT))
    inv_ds = 1.0 / np.maximum(1e-14, sR - sL)
    sLsR = sL * sR

    EzS = 0.5 * (EzB + EzT + BxB - BxT)
    BxS = 0.5 * (BxB + BxT + EzB - EzT)

    Gy0 = (sR * (DB * vyB) - sL * (DT * vyT) + sLsR * (DT - DB)) * inv_ds
    Gy1 = (sR * (ZB * vyB * vxB) - sL * (ZT * vyT * vxT) + sLsR * (mxfT - mxfB)) * inv_ds - BxS * ByS
    Gy2 = (sR * (ZB * vyB * vyB + pB) - sL * (ZT * vyT * vyT + pT) + sLsR * (myfT - myfB)) * inv_ds + 0.5 * (BxS * BxS - ByS * ByS + EzS * EzS)
    Gy3 = (sR * myfB - sL * myfT + sLsR * (EfT - EfB)) * inv_ds + EzS * BxS
    Gy4 = BxS

    dU[0] -= (Gy0[:, 1:] - Gy0[:, :-1]) / dy
    dU[1] -= (Gy1[:, 1:] - Gy1[:, :-1]) / dy
    dU[2] -= (Gy2[:, 1:] - Gy2[:, :-1]) / dy
    dU[3] -= (Gy3[:, 1:] - Gy3[:, :-1]) / dy
    dU[4] -= (Gy4[:, 1:] - Gy4[:, :-1]) / dy

    ez_cb, ez_ct = _weno5z_np_axis1(Ez_x_avg, pos=False)
    bx_cb, bx_ct = _weno5z_np_axis1(Bx_f[ng:ng + nx + 1, :], pos=False)
    by_cl, by_cr = _weno5z_np_axis0(By_f[:, ng:ng + ny + 1], pos=False)
    Ez_c = (0.5 * (ez_ct[:, :-1] + ez_cb[:, 1:])
            - 0.5 * (bx_cb[:, 1:] - bx_ct[:, :-1])
            + 0.5 * (by_cl[1:, :] - by_cr[:-1, :]))
    if bc_y_wall:
        Ez_c[:, 0] = 0.0
        Ez_c[:, ny] = 0.0

    dBx_f = -(Ez_c[:, 1:] - Ez_c[:, :-1]) / dy
    dBy_f = (Ez_c[1:, :] - Ez_c[:-1, :]) / dx
    return dU, dBx_f, dBy_f


def _srhd_con2prim_np(D, Sx, Sy, tau, p_floor):
    S2 = Sx * Sx + Sy * Sy
    D_s = np.maximum(D, 1e-14)
    E_min = np.sqrt(D_s * D_s + S2)
    tau_s = np.maximum(tau, E_min * (1.0 + 1e-12))
    y = np.maximum(D_s * 1.00001, (4.0 / 3.0) * tau_s - (1.0 / 3.0) * D_s)
    for _ in range(22):
        Z = np.sqrt(y * y + S2)
        invZ = 1.0 / Z
        F = 0.25 * (3.0 * y * y + 4.0 * S2 + D_s * y) * invZ - tau_s
        if np.max(np.abs(F) / np.maximum(1.0, tau_s)) < 1e-13:
            break
        invZ3 = invZ * invZ * invZ
        dF = 0.25 * (3.0 * y * invZ - S2 * y * invZ3 + D_s * S2 * invZ3)
        y_new = y - F / np.maximum(dF, 1e-30)
        y = np.where(y_new <= D_s, 0.5 * (y + D_s), y_new)
    Z = np.sqrt(y * y + S2)
    invZ = 1.0 / Z
    G = Z / y
    rho = np.maximum(D_s / G, 1e-14)
    p_raw = 0.25 * y * (y - D_s) * invZ
    low = p_raw < p_floor
    p = np.where(low, p_floor, p_raw)
    if np.any(low):
        Z = np.where(low, G * G * (rho + 4.0 * p), Z)
        invZ = 1.0 / Z
    vx = Sx * invZ
    vy = Sy * invZ
    v2 = vx * vx + vy * vy
    hi = v2 >= 0.9999
    if np.any(hi):
        sc = np.sqrt(0.9999 / np.maximum(v2, 0.9999))
        vx = np.where(hi, vx * sc, vx)
        vy = np.where(hi, vy * sc, vy)
        G = np.where(hi, 1.0 / math.sqrt(1.0 - 0.9999), G)
    return rho, p, vx, vy, G, Z


def _imex_stage_numpy(U_n, Bx_f_n, By_f_n, dU_comb, dBx_comb, dBy_comb, J_comb, cr_cur, dt, eta, nx, ny, ng, p_floor):
    U_out = U_n.copy()
    Bx_f_out = Bx_f_n.copy()
    By_f_out = By_f_n.copy()
    P_out = np.zeros((4, nx + 2 * ng, ny + 2 * ng))

    is_ = slice(ng, ng + nx)
    js = slice(ng, ng + ny)
    Bx_f_out[ng:ng + nx + 1, js] = Bx_f_n[ng:ng + nx + 1, js] + dt * dBx_comb
    By_f_out[is_, ng:ng + ny + 1] = By_f_n[is_, ng:ng + ny + 1] + dt * dBy_comb

    D = U_n[0, is_, js] + dt * dU_comb[0]
    mx = U_n[1, is_, js] + dt * dU_comb[1]
    my = U_n[2, is_, js] + dt * dU_comb[2]
    En = U_n[3, is_, js] + dt * dU_comb[3]
    Ez_star = U_n[4, is_, js] + dt * (dU_comb[4] - J_comb)

    Bx = 0.5 * (Bx_f_out[ng:ng + nx, js] + Bx_f_out[ng + 1:ng + nx + 1, js])
    By = 0.5 * (By_f_out[is_, ng:ng + ny] + By_f_out[is_, ng + 1:ng + ny + 1])

    B2 = Bx * Bx + By * By
    cross_mB = mx * By - my * Bx
    lam = cr_cur * dt / eta
    Z_est = np.maximum(D, En - 0.5 * B2)
    Ez = (Ez_star - lam * cross_mB / Z_est) / (1.0 + lam * (1.0 + B2 / Z_est))

    Sx = mx + Ez * By
    Sy = my - Ez * Bx
    tau = En - 0.5 * (B2 + Ez * Ez)
    bad_init = (tau - np.sqrt(D * D + Sx * Sx + Sy * Sy)) <= 1e-13 * np.maximum(1.0, En)

    rho, p, vx, vy, G, Z = _srhd_con2prim_np(D, Sx, Sy, tau, p_floor)
    ez_com = G * (Ez + vx * By - vy * Bx)
    r = Ez - Ez_star + lam * ez_com
    tol = 1e-12 * (1.0 + lam) * np.maximum(1.0, np.maximum(np.abs(Ez_star), np.sqrt(B2)))

    for _ in range(25):
        active = (np.abs(r) > tol) & (~bad_init)
        if not np.any(active):
            break
        dR = 1.0 + lam * G * (1.0 + B2 / np.maximum(Z, 1e-15))
        step = np.where(active, r / dR, 0.0)
        Ez_t = Ez - step
        Sx_t = mx + Ez_t * By
        Sy_t = my - Ez_t * Bx
        tau_t = En - 0.5 * (B2 + Ez_t * Ez_t)
        ok = (tau_t - np.sqrt(D * D + Sx_t * Sx_t + Sy_t * Sy_t)) > 1e-13 * np.maximum(1.0, En)
        bad_init |= (active & (~ok))
        Ez = np.where(active & ok, Ez_t, Ez)
        Sx = mx + Ez * By
        Sy = my - Ez * Bx
        tau = En - 0.5 * (B2 + Ez * Ez)
        rho, p, vx, vy, G, Z = _srhd_con2prim_np(D, Sx, Sy, tau, p_floor)
        ez_com = G * (Ez + vx * By - vy * Bx)
        r = Ez - Ez_star + lam * ez_com

    bad_any = bad_init | (np.abs(r) > tol)
    floor_dE_tot = 0.0
    if np.any(bad_any):
        py_cell = _implicit_ohm_cell.py_func if hasattr(_implicit_ohm_cell, "py_func") else _implicit_ohm_cell
        idxs = np.argwhere(bad_any)
        ux = G * vx
        uy = G * vy
        for ii, jj in idxs:
            e_i, en_i, r_i, p_i, ux_i, uy_i, ezc_i, fdE = py_cell(
                float(D[ii, jj]), float(mx[ii, jj]), float(my[ii, jj]), float(En[ii, jj]),
                float(Bx[ii, jj]), float(By[ii, jj]), float(Ez_star[ii, jj]), float(lam), float(p_floor)
            )
            Ez[ii, jj] = e_i
            En[ii, jj] = en_i
            rho[ii, jj] = r_i
            p[ii, jj] = p_i
            ux[ii, jj] = ux_i
            uy[ii, jj] = uy_i
            ez_com[ii, jj] = ezc_i
            floor_dE_tot += fdE
    else:
        ux = G * vx
        uy = G * vy

    U_out[0, is_, js] = D
    U_out[1, is_, js] = mx
    U_out[2, is_, js] = my
    U_out[3, is_, js] = En
    U_out[4, is_, js] = Ez
    P_out[0, is_, js] = rho
    P_out[1, is_, js] = p
    P_out[2, is_, js] = ux
    P_out[3, is_, js] = uy
    Jz_out = ez_com / eta
    return U_out, Bx_f_out, By_f_out, P_out, Jz_out, floor_dE_tot


class RRMHD2D:
    def __init__(self, nx, ny, Lx, Ly, eta, bc_x="periodic", bc_y="wall",
                 cfl=0.35, p_floor=1e-7, use_numba=True):
        self.nx = int(nx)
        self.ny = int(ny)
        self.Lx = float(Lx)
        self.Ly = float(Ly)
        self.dx = self.Lx / self.nx
        self.dy = self.Ly / self.ny
        self.eta = float(eta)
        self.bc_x = bc_x
        self.bc_y = bc_y
        self.cfl = float(cfl)
        self.p_floor = float(p_floor)
        self.use_numba = bool(use_numba and HAS_NUMBA)

        self.ng = 3
        self.Nx = self.nx + 2 * self.ng
        self.Ny = self.ny + 2 * self.ng

        self.U = np.zeros((5, self.Nx, self.Ny))
        self.P = np.zeros((4, self.Nx, self.Ny))
        self.Bx_f = np.zeros((self.nx + 1 + 2 * self.ng, self.Ny))
        self.By_f = np.zeros((self.Nx, self.ny + 1 + 2 * self.ng))
        self.Bx_c = np.zeros((self.Nx, self.Ny))
        self.By_c = np.zeros((self.Nx, self.Ny))
        self.Jz = np.zeros((self.nx, self.ny))

        self.t = 0.0
        self.nsteps = 0
        self.floor_dE_cum = 0.0

        self.xc = -0.5 * self.Lx + (np.arange(self.nx) + 0.5) * self.dx
        self.yc = -0.5 * self.Ly + (np.arange(self.ny) + 0.5) * self.dy
        self.xf = -0.5 * self.Lx + np.arange(self.nx + 1) * self.dx
        self.yf = -0.5 * self.Ly + np.arange(self.ny + 1) * self.dy

    def set_initial(self, rho, p, vx, vy, Bx_f_act, By_f_act, Ez_act):
        ng, nx, ny = self.ng, self.nx, self.ny
        is_, js = slice(ng, ng + nx), slice(ng, ng + ny)
        self.Bx_f[ng:ng + nx + 1, js] = Bx_f_act
        self.By_f[is_, ng:ng + ny + 1] = By_f_act
        Bx = 0.5 * (Bx_f_act[:-1, :] + Bx_f_act[1:, :])
        By = 0.5 * (By_f_act[:, :-1] + By_f_act[:, 1:])

        G = 1.0 / np.sqrt(1.0 - vx * vx - vy * vy)
        Z = G * G * (rho + 4.0 * p)
        self.U[0, is_, js] = G * rho
        self.U[1, is_, js] = Z * vx - Ez_act * By
        self.U[2, is_, js] = Z * vy + Ez_act * Bx
        self.U[3, is_, js] = Z - p + 0.5 * (Bx * Bx + By * By + Ez_act * Ez_act)
        self.U[4, is_, js] = Ez_act
        self.P[0, is_, js] = rho
        self.P[1, is_, js] = p
        self.P[2, is_, js] = G * vx
        self.P[3, is_, js] = G * vy
        self.Jz[:, :] = (G / self.eta) * (Ez_act + vx * By - vy * Bx)
        self.apply_bc(self.U, self.P, self.Bx_f, self.By_f)
        self._update_cc_B(self.Bx_f, self.By_f, self.Bx_c, self.By_c)

    def _update_cc_B(self, Bx_f, By_f, Bx_c, By_c):
        Bx_c[:, :] = 0.5 * (Bx_f[:-1, :] + Bx_f[1:, :])
        By_c[:, :] = 0.5 * (By_f[:, :-1] + By_f[:, 1:])

    def apply_bc(self, U, P, Bx_f, By_f):
        ng, nx, ny = self.ng, self.nx, self.ny
        if self.bc_x == "periodic":
            U[:, :ng, :] = U[:, nx:nx + ng, :]
            U[:, ng + nx:, :] = U[:, ng:2 * ng, :]
            P[:, :ng, :] = P[:, nx:nx + ng, :]
            P[:, ng + nx:, :] = P[:, ng:2 * ng, :]
            Bx_f[ng + nx, :] = Bx_f[ng, :]
            Bx_f[:ng, :] = Bx_f[nx:nx + ng, :]
            Bx_f[ng + nx + 1:, :] = Bx_f[ng + 1:2 * ng + 1, :]
            By_f[:ng, :] = By_f[nx:nx + ng, :]
            By_f[ng + nx:, :] = By_f[ng:2 * ng, :]
        elif self.bc_x == "outflow":
            U[:, :ng, :] = U[:, ng:ng + 1, :]
            U[:, ng + nx:, :] = U[:, ng + nx - 1:ng + nx, :]
            P[:, :ng, :] = P[:, ng:ng + 1, :]
            P[:, ng + nx:, :] = P[:, ng + nx - 1:ng + nx, :]
            P[2, :ng, :] = np.minimum(P[2, :ng, :], 0.0)
            P[2, ng + nx:, :] = np.maximum(P[2, ng + nx:, :], 0.0)
            Bx_f[:ng, :] = Bx_f[ng:ng + 1, :]
            Bx_f[ng + nx + 1:, :] = Bx_f[ng + nx:ng + nx + 1, :]
            By_f[:ng, :] = By_f[ng:ng + 1, :]
            By_f[ng + nx:, :] = By_f[ng + nx - 1:ng + nx, :]

        if self.bc_y == "wall":
            for g in range(ng):
                ig = ng - 1 - g
                ii = ng + g
                U[:, :, ig] = U[:, :, ii]
                U[2, :, ig] = -U[2, :, ii]
                U[4, :, ig] = -U[4, :, ii]
                P[:, :, ig] = P[:, :, ii]
                P[3, :, ig] = -P[3, :, ii]
                Bx_f[:, ig] = Bx_f[:, ii]
                By_f[:, ng - 1 - g] = -By_f[:, ng + 1 + g]

                ig = ng + ny + g
                ii = ng + ny - 1 - g
                U[:, :, ig] = U[:, :, ii]
                U[2, :, ig] = -U[2, :, ii]
                U[4, :, ig] = -U[4, :, ii]
                P[:, :, ig] = P[:, :, ii]
                P[3, :, ig] = -P[3, :, ii]
                Bx_f[:, ig] = Bx_f[:, ii]
                By_f[:, ng + ny + 1 + g] = -By_f[:, ng + ny - 1 - g]
            By_f[:, ng] = 0.0
            By_f[:, ng + ny] = 0.0
        elif self.bc_y == "periodic":
            U[:, :, :ng] = U[:, :, ny:ny + ng]
            U[:, :, ng + ny:] = U[:, :, ng:2 * ng]
            P[:, :, :ng] = P[:, :, ny:ny + ng]
            P[:, :, ng + ny:] = P[:, :, ng:2 * ng]
            Bx_f[:, :ng] = Bx_f[:, ny:ny + ng]
            Bx_f[:, ng + ny:] = Bx_f[:, ng:2 * ng]
            By_f[:, ng + ny] = By_f[:, ng]
            By_f[:, :ng] = By_f[:, ny:ny + ng]
            By_f[:, ng + ny + 1:] = By_f[:, ng + 1:2 * ng + 1]
        elif self.bc_y == "outflow":
            U[:, :, :ng] = U[:, :, ng:ng + 1]
            U[:, :, ng + ny:] = U[:, :, ng + ny - 1:ng + ny]
            P[:, :, :ng] = P[:, :, ng:ng + 1]
            P[:, :, ng + ny:] = P[:, :, ng + ny - 1:ng + ny]
            Bx_f[:, :ng] = Bx_f[:, ng:ng + 1]
            Bx_f[:, ng + ny:] = Bx_f[:, ng + ny - 1:ng + ny]
            By_f[:, :ng] = By_f[:, ng:ng + 1]
            By_f[:, ng + ny + 1:] = By_f[:, ng + ny:ng + ny + 1]

    def compute_rhs(self, U, P, Bx_f, By_f):
        Bx_c = 0.5 * (Bx_f[:-1, :] + Bx_f[1:, :])
        By_c = 0.5 * (By_f[:, :-1] + By_f[:, 1:])
        bc_wall = (self.bc_y == "wall")
        if self.use_numba:
            return _compute_rhs_2d_numba(P, U[4], Bx_c, By_c, Bx_f, By_f,
                                         self.nx, self.ny, self.ng, self.dx, self.dy, bc_wall)
        return _compute_rhs_2d_numpy(P, U[4], Bx_c, By_c, Bx_f, By_f,
                                     self.nx, self.ny, self.ng, self.dx, self.dy, bc_wall)

    def _imex_stage(self, U_n, Bx_f_n, By_f_n, dU_c, dBx_c, dBy_c, J_c, cr, dt):
        if self.use_numba:
            U1, Bx1, By1, P1, J1, fdE = _imex_stage_numba(
                U_n, Bx_f_n, By_f_n, dU_c, dBx_c, dBy_c, J_c, cr, dt,
                self.eta, self.nx, self.ny, self.ng, self.p_floor
            )
        else:
            U1, Bx1, By1, P1, J1, fdE = _imex_stage_numpy(
                U_n, Bx_f_n, By_f_n, dU_c, dBx_c, dBy_c, J_c, cr, dt,
                self.eta, self.nx, self.ny, self.ng, self.p_floor
            )
        self.apply_bc(U1, P1, Bx1, By1)
        return U1, Bx1, By1, P1, J1, fdE

    def step(self, dt=None):
        if dt is None:
            dt = self.cfl * min(self.dx, self.dy)
        dU0, dBx0, dBy0 = self.compute_rhs(self.U, self.P, self.Bx_f, self.By_f)
        zeros_J = np.zeros((self.nx, self.ny))
        U1, Bx1, By1, P1, J1, f1 = self._imex_stage(
            self.U, self.Bx_f, self.By_f, 0.5 * dU0, 0.5 * dBx0, 0.5 * dBy0, zeros_J, 0.5, dt
        )
        dU1, dBx1, dBy1 = self.compute_rhs(U1, P1, Bx1, By1)
        U2, Bx2, By2, P2, J2, f2 = self._imex_stage(
            self.U, self.Bx_f, self.By_f,
            0.5 * (dU0 + dU1), 0.5 * (dBx0 + dBx1), 0.5 * (dBy0 + dBy1),
            0.5 * J1, 0.5, dt
        )
        dU2, dBx2, dBy2 = self.compute_rhs(U2, P2, Bx2, By2)
        self.U, self.Bx_f, self.By_f, self.P, self.Jz, f3 = self._imex_stage(
            self.U, self.Bx_f, self.By_f,
            (1.0 / 3.0) * (dU0 + dU1 + dU2),
            (1.0 / 3.0) * (dBx0 + dBx1 + dBx2),
            (1.0 / 3.0) * (dBy0 + dBy1 + dBy2),
            J1 - 0.5 * J2, 0.5, dt
        )
        self._update_cc_B(self.Bx_f, self.By_f, self.Bx_c, self.By_c)
        self.t += dt
        self.nsteps += 1
        self.floor_dE_cum += f3 * self.dx * self.dy
        return dt

    def active_fields(self):
        ng, nx, ny = self.ng, self.nx, self.ny
        is_, js = slice(ng, ng + nx), slice(ng, ng + ny)
        return (
            self.P[0, is_, js].copy(),
            self.P[1, is_, js].copy(),
            self.P[2, is_, js].copy(),
            self.P[3, is_, js].copy(),
            self.Bx_c[is_, js].copy(),
            self.By_c[is_, js].copy(),
            self.U[4, is_, js].copy(),
            self.Jz.copy(),
        )

    def max_divB(self):
        ng, nx, ny = self.ng, self.nx, self.ny
        is_, js = slice(ng, ng + nx), slice(ng, ng + ny)
        divB = ((self.Bx_f[ng + 1:ng + nx + 1, js] - self.Bx_f[ng:ng + nx, js]) / self.dx
                + (self.By_f[is_, ng + 1:ng + ny + 1] - self.By_f[is_, ng:ng + ny]) / self.dy)
        return float(np.max(np.abs(divB)))

    def diagnostics(self):
        ng, nx, ny = self.ng, self.nx, self.ny
        is_, js = slice(ng, ng + nx), slice(ng, ng + ny)
        dA = self.dx * self.dy

        D = self.U[0, is_, js]
        En = self.U[3, is_, js]
        Ez = self.U[4, is_, js]
        rho = self.P[0, is_, js]
        p = self.P[1, is_, js]
        ux = self.P[2, is_, js]
        uy = self.P[3, is_, js]
        Bx = self.Bx_c[is_, js]
        By = self.By_c[is_, js]
        Jz = self.Jz

        G = np.sqrt(1.0 + ux * ux + uy * uy)
        vx = ux / G
        vy = uy / G
        K = p / (rho ** (4.0 / 3.0))
        s_th = 3.0 * np.log(K)

        E_tot = float(np.sum(En) * dA)
        E_em = float(np.sum(0.5 * (Bx * Bx + By * By + Ez * Ez)) * dA)
        E_rest = float(np.sum(D) * dA)
        E_kin = float(np.sum((G - 1.0) * D + 4.0 * p * (G * G - G)) * dA)
        E_th = float(np.sum((4.0 * G - 1.0) * p) * dA)
        E_int = float(np.sum(3.0 * G * p) * dA)

        S_tot = float(np.sum(D * s_th) * dA)
        K_tot = float(np.sum(D * K) * dA)
        Sdot_ohm = float(np.sum(self.eta * Jz * Jz * rho / p) * dA)
        Kdot_ohm = float(np.sum(self.eta * Jz * Jz / (3.0 * np.cbrt(rho))) * dA)
        Qdot_ohm_lab = float(np.sum(self.eta * Jz * Jz / G) * dA)
        JE_dot = float(np.sum(Jz * Ez) * dA)
        WL_dot = float(np.sum(Jz * (-vx * By + vy * Bx)) * dA)

        # Exact topological reconnected magnetic flux via staggered vector potential on y=0:
        # Since Ez=0 on conducting top wall y=+Ly/2, Az(x, 0) = const - sum_{j >= ny/2} Bx_f * dy
        j_mid = ny // 2
        Bx_upper = self.Bx_f[ng:ng + nx + 1, ng + j_mid:ng + ny]
        Az_mid = -np.sum(Bx_upper, axis=1) * self.dy
        Phi_rec = float(np.max(Az_mid) - np.min(Az_mid))

        # Count plasmoid O-points along midplane (sign changes of By with dBy/dx matching O-point:
        # for Bx > 0 for y > 0, an O-point has Bx = +dAz/dy > 0 above and By = -dAz/dx > 0 on left, < 0 on right)
        u_mag = np.sqrt(ux * ux + uy * uy)
        cs2 = (4.0 / 3.0) * p / (rho + 4.0 * p)
        us = np.sqrt(cs2 / (1.0 - cs2))
        Ms_max = float(np.max(u_mag / np.maximum(us, 1e-12)))
        u_max = float(np.max(u_mag))
        T_min = float(np.min(p / rho))

        return {
            "t": self.t, "E_tot": E_tot, "E_em": E_em, "E_rest": E_rest,
            "E_kin": E_kin, "E_th": E_th, "E_int": E_int,
            "S_tot": S_tot, "K_tot": K_tot,
            "Sdot_ohm": Sdot_ohm, "Kdot_ohm": Kdot_ohm,
            "Qdot_ohm_lab": Qdot_ohm_lab, "JE_dot": JE_dot, "WL_dot": WL_dot,
            "Phi_rec": Phi_rec, "u_max": u_max, "Ms_max": Ms_max, "T_min": T_min,
            "max_divB": self.max_divB(), "floor_dE": self.floor_dE_cum,
        }


def init_harris_reconnection(sim, sigma, Theta0, a_sheet=0.01, amp_primary=0.02, amp_noise=0.002):
    nx, ny = sim.nx, sim.ny
    Lx, Ly = sim.Lx, sim.Ly
    rho0 = 1.0
    p0 = Theta0
    w0 = rho0 + 4.0 * p0
    B0 = math.sqrt(sigma * w0)
    vA = math.sqrt(sigma / (1.0 + sigma))

    X_c, Y_c = np.meshgrid(sim.xf, sim.yf, indexing="ij")
    ya = np.abs(Y_c) / a_sheet
    Az = B0 * a_sheet * (ya + np.log(0.5 * (1.0 + np.exp(-2.0 * ya))))

    env_y = np.cos(math.pi * Y_c / Ly) ** 2
    kx = 2.0 * math.pi / Lx
    dAz = (amp_primary * B0 / kx) * np.cos(kx * X_c) * env_y
    for m in range(2, 13):
        phase = 1.37 * m * m + 0.51 * m
        dAz += (amp_noise * B0 / (m * kx)) * np.cos(m * kx * X_c + phase) * env_y * np.exp(-0.5 * (Y_c / (3.0 * a_sheet)) ** 2)

    Az_tot = Az + dAz
    Bx_f = (Az_tot[:, 1:] - Az_tot[:, :-1]) / sim.dy
    By_f = -(Az_tot[1:, :] - Az_tot[:-1, :]) / sim.dx

    _, Y_cc = np.meshgrid(sim.xc, sim.yc, indexing="ij")
    rho = np.full((nx, ny), rho0)
    sech = 1.0 / np.cosh(np.clip(Y_cc / a_sheet, -40.0, 40.0))
    p = p0 + 0.5 * B0 * B0 * sech * sech
    vx = np.zeros((nx, ny))
    vy = np.zeros((nx, ny))
    Ez = -sim.eta * (B0 / a_sheet) * sech * sech

    sim.set_initial(rho, p, vx, vy, Bx_f, By_f, Ez)
    Phi_avail = B0 * a_sheet * (0.5 * Ly / a_sheet + math.log(0.5 * (1.0 + math.exp(-Ly / a_sheet))))
    return {"B0": B0, "vA": vA, "w0": w0, "Phi_avail": Phi_avail, "tA": (0.5 * Lx) / vA}
