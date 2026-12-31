#!/usr/bin/env python3
"""Reusable 2D RRMHD reconnection simulation runner with exact diagnostics and snapshot output."""
import argparse, json, math, os, sys, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rrmhd2d import RRMHD2D, init_harris_reconnection


def count_opoints(By):
    ny = By.shape[1]
    j_mid = ny // 2
    By_mid = 0.5 * (By[:, j_mid - 1] + By[:, j_mid]) if ny % 2 == 0 else By[:, j_mid]
    k = np.ones(5) / 5.0
    sm = np.convolve(np.concatenate([By_mid[-2:], By_mid, By_mid[:2]]), k, mode="valid")
    cross = (sm[:-1] > 0.0) & (sm[1:] <= 0.0)
    thr = max(1e-4, 0.02 * np.max(np.abs(sm)))
    n_O = 0
    for idx in np.where(cross)[0]:
        lo = max(0, idx - 3)
        hi = min(len(sm), idx + 5)
        if np.max(sm[lo:idx + 1]) > thr and np.min(sm[idx + 1:hi]) < -thr:
            n_O += 1
    return int(n_O)


def run_simulation(tag, sigma, S, Theta0, nx, ny, outdir,
                   Lx=2.0, Ly=0.375, a_sheet=0.01, bc_x="periodic",
                   t_end_tA=6.0, snap_dt_tA=0.25, cfl=0.35, use_numba=True,
                   stop_phi_frac=0.78, diag_every=4):
    os.makedirs(outdir, exist_ok=True)
    vA = math.sqrt(sigma / (1.0 + sigma))
    uA = math.sqrt(sigma)
    L = 0.5 * Lx
    eta = L * vA / S
    tA = L / vA

    sim = RRMHD2D(nx, ny, Lx, Ly, eta=eta, bc_x=bc_x, bc_y="wall",
                  cfl=cfl, p_floor=1e-4 * Theta0, use_numba=use_numba)
    meta = init_harris_reconnection(sim, sigma=sigma, Theta0=Theta0, a_sheet=a_sheet)
    Phi_avail = meta["Phi_avail"]

    d0 = sim.diagnostics()
    dt_base = cfl * min(sim.dx, sim.dy)

    history = []
    def record_hist(dc, S_ohm_c, K_ohm_c, Q_ohm_c, JE_c, WL_c, nO):
        history.append({
            "t": dc["t"], "t_tA": dc["t"] / tA,
            "Phi_frac": dc["Phi_rec"] / Phi_avail,
            "E_tot": dc["E_tot"], "E_em": dc["E_em"], "E_kin": dc["E_kin"],
            "E_th": dc["E_th"], "E_int": dc["E_int"], "E_rest": dc["E_rest"],
            "S_tot": dc["S_tot"], "K_tot": dc["K_tot"],
            "S_ohm_cum": S_ohm_c, "K_ohm_cum": K_ohm_c,
            "Q_ohm_lab_cum": Q_ohm_c, "JE_cum": JE_c, "WL_cum": WL_c,
            "Sdot_ohm": dc["Sdot_ohm"], "Kdot_ohm": dc["Kdot_ohm"],
            "u_max": dc["u_max"], "u_max_over_uA": dc["u_max"] / uA,
            "Ms_max": dc["Ms_max"], "T_min": dc["T_min"],
            "max_divB": dc["max_divB"], "floor_dE": dc["floor_dE"], "n_O": nO,
        })

    S_ohm_c = K_ohm_c = Q_ohm_c = JE_c = WL_c = 0.0
    So_prev = d0["Sdot_ohm"]; Ko_prev = d0["Kdot_ohm"]
    Qo_prev = d0["Qdot_ohm_lab"]; JE_prev = d0["JE_dot"]; WL_prev = d0["WL_dot"]
    t_prev_int = 0.0
    record_hist(d0, 0.0, 0.0, 0.0, 0.0, 0.0, 1)

    t_end = t_end_tA * tA
    snap_dt = snap_dt_tA * tA
    next_snap = snap_dt
    hist_dt = 0.05 * tA
    next_hist = hist_dt

    snaps = []
    snap_idx = 0
    t_wall0 = time.time()

    def save_snapshot(dc_cur):
        nonlocal snap_idx
        rho, p, ux, uy, Bx, By, Ez, Jz = sim.active_fields()
        fname = f"snap_{snap_idx:03d}.npz"
        fpath = os.path.join(outdir, fname)
        np.savez_compressed(
            fpath,
            t=sim.t, t_tA=sim.t / tA, Phi_frac=dc_cur["Phi_rec"] / Phi_avail,
            dx=sim.dx, dy=sim.dy, eta=eta, sigma=sigma, S=S, Theta0=Theta0,
            B0=meta["B0"], vA=vA, uA=uA, Phi_avail=Phi_avail,
            rho=rho, p=p, ux=ux, uy=uy, Bx=Bx, By=By, Ez=Ez, Jz=Jz,
            S_tot=dc_cur["S_tot"], K_tot=dc_cur["K_tot"],
            S_ohm_cum=S_ohm_c, K_ohm_cum=K_ohm_c,
            Q_ohm_lab_cum=Q_ohm_c, JE_cum=JE_c, WL_cum=WL_c,
            E_em=dc_cur["E_em"], E_th=dc_cur["E_th"], E_kin=dc_cur["E_kin"],
        )
        snaps.append({
            "file": fname, "t": sim.t, "t_tA": sim.t / tA,
            "Phi_frac": dc_cur["Phi_rec"] / Phi_avail, "n_O": count_opoints(By),
        })
        snap_idx += 1

    save_snapshot(d0)
    dc = d0
    step_since_int = 0

    while sim.t < t_end - 1e-12:
        # Don't overshoot next_snap or t_end by much
        h = min(dt_base, t_end - sim.t)
        if sim.t + h > next_snap + 1e-12 and next_snap > sim.t + 1e-12:
            h = min(h, next_snap - sim.t)
        sim.step(h)
        step_since_int += 1

        do_snap = (sim.t >= next_snap - 1e-11)
        do_hist = (sim.t >= next_hist - 1e-11)
        do_end = (sim.t >= t_end - 1e-11)

        if step_since_int >= diag_every or do_snap or do_hist or do_end:
            dc = sim.diagnostics()
            dt_acc = dc["t"] - t_prev_int
            S_ohm_c += 0.5 * (So_prev + dc["Sdot_ohm"]) * dt_acc
            K_ohm_c += 0.5 * (Ko_prev + dc["Kdot_ohm"]) * dt_acc
            Q_ohm_c += 0.5 * (Qo_prev + dc["Qdot_ohm_lab"]) * dt_acc
            JE_c += 0.5 * (JE_prev + dc["JE_dot"]) * dt_acc
            WL_c += 0.5 * (WL_prev + dc["WL_dot"]) * dt_acc
            So_prev = dc["Sdot_ohm"]; Ko_prev = dc["Kdot_ohm"]
            Qo_prev = dc["Qdot_ohm_lab"]; JE_prev = dc["JE_dot"]; WL_prev = dc["WL_dot"]
            t_prev_int = dc["t"]
            step_since_int = 0

            if do_hist or do_snap or do_end:
                _, _, _, _, _, By_a, _, _ = sim.active_fields()
                nO = count_opoints(By_a)
                record_hist(dc, S_ohm_c, K_ohm_c, Q_ohm_c, JE_c, WL_c, nO)
                while next_hist <= sim.t + 1e-11:
                    next_hist += hist_dt

            if do_snap:
                save_snapshot(dc)
                while next_snap <= sim.t + 1e-11:
                    next_snap += snap_dt
                el = time.time() - t_wall0
                dE_rel = abs(dc["E_tot"] - d0["E_tot"]) / d0["E_tot"]
                print(f"[{tag}] t={sim.t/tA:5.2f}tA Phi={dc['Phi_rec']/Phi_avail:.3f} nO={nO:2d} "
                      f"u/uA={dc['u_max']/uA:.2f} Ms={dc['Ms_max']:.2f} Tmin={dc['T_min']:.4f} "
                      f"divB={dc['max_divB']:.1e} dE={dE_rel:.1e} floor={dc['floor_dE']:.1e} ({el:.0f}s)", flush=True)
                if dc["Phi_rec"] / Phi_avail >= stop_phi_frac:
                    print(f"[{tag}] Reached stop_phi_frac={stop_phi_frac}, stopping cleanly.", flush=True)
                    break

    summary = {
        "tag": tag, "sigma": sigma, "S": S, "Theta0": Theta0,
        "nx": nx, "ny": ny, "Lx": Lx, "Ly": Ly, "a_sheet": a_sheet,
        "bc_x": bc_x, "eta": eta, "vA": vA, "uA": uA, "tA": tA,
        "B0": meta["B0"], "Phi_avail": Phi_avail,
        "wall_seconds": time.time() - t_wall0,
        "nsteps": sim.nsteps, "t_final_tA": sim.t / tA,
        "Phi_final": dc["Phi_rec"] / Phi_avail,
        "dE_rel_final": abs(dc["E_tot"] - d0["E_tot"]) / d0["E_tot"],
        "max_divB_final": dc["max_divB"],
        "floor_dE_final": dc["floor_dE"],
        "snaps": snaps,
        "history": history,
    }
    with open(os.path.join(outdir, "run_meta.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[{tag}] DONE in {summary['wall_seconds']:.1f}s ({sim.nsteps} steps, t={sim.t/tA:.2f}tA, Phi={summary['Phi_final']:.3f})", flush=True)
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--sigma", type=float, required=True)
    ap.add_argument("--S", type=float, required=True)
    ap.add_argument("--Theta0", type=float, default=0.1)
    ap.add_argument("--nx", type=int, default=512)
    ap.add_argument("--ny", type=int, default=96)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--a_sheet", type=float, default=0.01)
    ap.add_argument("--bc_x", default="periodic")
    ap.add_argument("--t_end_tA", type=float, default=6.0)
    ap.add_argument("--snap_dt_tA", type=float, default=0.25)
    ap.add_argument("--cfl", type=float, default=0.35)
    ap.add_argument("--stop_phi_frac", type=float, default=0.78)
    args = ap.parse_args()
    run_simulation(
        tag=args.tag, sigma=args.sigma, S=args.S, Theta0=args.Theta0,
        nx=args.nx, ny=args.ny, outdir=args.outdir, a_sheet=args.a_sheet,
        bc_x=args.bc_x, t_end_tA=args.t_end_tA, snap_dt_tA=args.snap_dt_tA,
        cfl=args.cfl, stop_phi_frac=args.stop_phi_frac,
    )
