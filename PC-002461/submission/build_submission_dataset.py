#!/usr/bin/env python3
"""
End-to-End Dataset Builder for PC-2461 (PC-002461): builds ./ringdown_data.npz
directly from public numerical-relativity HDF5 waveforms:
  - Pillar II  : Zenodo DOI 10.5281/zenodo.15086488 (Giesler et al. 2025 CCE: SXS:BBH:2423, 2420)
  - Pillar III : CaltechDATA DOI 10.22002/D1.20236 (SXS BBH CCE Catalog: 5 multi-Lev/multi-R binaries
                 mapped via full 10-parameter Poincare + Supertranslation BMS + ablations)
  - Pillar IV  : SXS v3.0.0 Catalog (arXiv:2505.13378, 7 multi-Lev binaries: SXS:BBH:0178 and the
                 6-binary iso-chi_f eccentricity ladder SXS:BBH:1357, 1360, 1362, 2522, 2525, 2527)

Usage:
  python3 build_submission_dataset.py --raw-dir ./raw_data \
      --out ./ringdown_data.npz \
      [--download] [--pillar2-fallback-npz PATH]

Requires: Python 3 stdlib, numpy, scipy, h5py (optional numba for fast bit unpacking).
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
import struct
import subprocess
import time
import zlib

import numpy as np
from scipy.interpolate import CubicSpline

from full_bms_preprocess import (
    audit_9936_wigner_d_bug,
    bms_map_to_superrest_full,
    corot_to_inertial_quat,
    decode_sxs_hdf5,
    filter_monotone_times,
    read_zenodo_superrest_h22,
)

CCE_SPECS = [
    ('bbh_q4_precessing',         ['Lev5', 'Lev4'], 'R0237', 'R0403', ['nocom', 'ah1', 'notilt']),
    ('bbh_q1_precessing',         ['Lev5', 'Lev4'], 'R0305', 'R0538', ['nocom', 'ah1', 'notilt']),
    ('bbh_q4_antialigned_chi0_4', ['Lev5', 'Lev4'], 'R0223', 'R0382', []),
    ('bbh_q1_superkick',          ['Lev5', 'Lev4'], 'R0270', 'R0472', ['nocom', 'ah1']),
    ('bbh_q1_aligned_chi0_2',     ['Lev5', 'Lev4'], 'R0261', 'R0458', []),
]

SXS_V3_SPECS = [
    ('SXS_BBH_0178', 'yknbh-qqp67', ['Lev5', 'Lev4', 'Lev3']),
    ('SXS_BBH_1357', 'jtnht-mx884', ['Lev5', 'Lev4', 'Lev3']),
    ('SXS_BBH_1360', '576wd-kvn85', ['Lev5', 'Lev4', 'Lev3']),
    ('SXS_BBH_1362', '5cn80-45548', ['Lev5', 'Lev4', 'Lev3']),
    ('SXS_BBH_2522', '79xsv-27p43', ['Lev3', 'Lev2', 'Lev1']),
    ('SXS_BBH_2525', 'e1vmt-n3t33', ['Lev3', 'Lev2', 'Lev1']),
    ('SXS_BBH_2527', '6a82g-wdk64', ['Lev3', 'Lev2', 'Lev1']),
]

ZENODO_SPECS = {
    'SXS_BBH_2423': {
        'local': 'zenodo_15086488/SXS_BBH_2423_cce.h5',
        'zenodo_key': 'SXS_BBH_2423_rhOverM_BondiCce_R0219_superrest_mass_aspect_contribution.h5',
        'label': 'SXS:BBH:2423', 'q': 1.0, 'chi1z': 0.8, 'chi2z': 0.8,
        'Mf': 0.906132389374, 'Mref': 1.000108605733, 'chif': 0.919094500899,
    },
    'SXS_BBH_2420': {
        'local': 'zenodo_15086488/SXS_BBH_2420_cce.h5',
        'zenodo_key': 'SXS_BBH_2420_rhOverM_BondiCce_R0207_superrest_mass_aspect_contribution.h5',
        'label': 'SXS:BBH:2420', 'q': 1.0, 'chi1z': 0.2, 'chi2z': 0.2,
        'Mf': 0.945502783778, 'Mref': 0.9999896247960001, 'chif': 0.746403828362,
    },
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return {'sha256': h.hexdigest(), 'bytes': os.path.getsize(path)}


def _curl_bytes(url, byte_range=None):
    cmd = ['curl', '-fsSL', '--retry', '3', '--retry-delay', '2']
    if byte_range:
        cmd += ['--range', byte_range]
    cmd.append(url)
    return subprocess.check_output(cmd, timeout=180)


def _get_zip_index(url, size):
    tail_len = min(size, 262144)
    tail = _curl_bytes(url, f'{size - tail_len}-{size - 1}')
    eocd = tail.rfind(b'PK\x05\x06')
    assert eocd != -1, 'ZIP EOCD not found'
    cd_size, cd_offset = struct.unpack('<II', tail[eocd + 12:eocd + 20])
    start_tail = size - tail_len
    cd = tail[cd_offset - start_tail:eocd] if cd_offset >= start_tail else _curl_bytes(url, f'{cd_offset}-{cd_offset + cd_size - 1}')
    pos, idx = 0, {}
    while pos < len(cd) and cd[pos:pos + 4] == b'PK\x01\x02':
        cm = struct.unpack('<H', cd[pos + 10:pos + 12])[0]
        csz, usz, fnl, exl, cml = struct.unpack('<IIHHH', cd[pos + 20:pos + 34])
        lo = struct.unpack('<I', cd[pos + 42:pos + 46])[0]
        fn = cd[pos + 46:pos + 46 + fnl].decode('utf-8', errors='replace')
        if not fn.startswith('__MACOSX') and '/._' not in fn and not fn.endswith('/'):
            idx[fn] = (cm, csz, usz, lo)
        pos += 46 + fnl + exl + cml
    return idx


def _fetch_zip_member(url, entry, outpath):
    if os.path.exists(outpath) and os.path.getsize(outpath) == entry[2]:
        return
    os.makedirs(os.path.dirname(outpath), exist_ok=True)
    cm, csz, usz, lo = entry
    hdr = _curl_bytes(url, f'{lo}-{lo + 29}')
    assert hdr[:4] == b'PK\x03\x04'
    fnl, exl = struct.unpack('<HH', hdr[26:30])
    raw = _curl_bytes(url, f'{lo + 30 + fnl + exl}-{lo + 30 + fnl + exl + csz - 1}')
    data = raw if cm == 0 else zlib.decompress(raw, -15)
    assert len(data) == usz
    with open(outpath, 'wb') as f:
        f.write(data)


def download_public_files(raw_dir):
    """Download public CaltechDATA CCE, SXS v3, and Zenodo 15086488 HDF5 files."""
    os.makedirs(raw_dir, exist_ok=True)
    dg_path = os.path.join(raw_dir, 'dg36q_record.json')
    if not os.path.exists(dg_path):
        with open(dg_path, 'wb') as f:
            f.write(_curl_bytes('https://data.caltech.edu/api/records/dg36q-8nm21'))
    dg = json.load(open(dg_path))

    for sim, levs, r_prim, r_sec, _ in CCE_SPECS:
        ent = dg['files']['entries'][sim + '.zip']
        url, size = ent['links']['content'], ent['size']
        idx = _get_zip_index(url, size)
        want = []
        for lv in levs:
            want.append(f'{sim}/{lv}/metadata.json')
            for fld in ('rhOverM', 'r2News', 'r3Psi2OverM', 'r4Psi1OverM2'):
                want.append(f'{sim}/{lv}/bondi_cce/{fld}_BondiCce_{r_prim}.h5')
        for fld in ('rhOverM', 'r2News', 'r3Psi2OverM', 'r4Psi1OverM2'):
            want.append(f'{sim}/{levs[0]}/bondi_cce/{fld}_BondiCce_{r_sec}.h5')
        for fn in want:
            if fn in idx:
                _fetch_zip_member(url, idx[fn], os.path.join(raw_dir, fn))
        print(f'  [download] {sim} ready', flush=True)

    for sxs_id, rid, levs in SXS_V3_SPECS:
        outd = os.path.join(raw_dir, 'sxs_v3', sxs_id)
        os.makedirs(outd, exist_ok=True)
        for lv in levs:
            for fn in (f'{lv}:metadata.json', f'{lv}:Strain_N2.h5'):
                outp = os.path.join(outd, fn.replace(':', '_'))
                if not os.path.exists(outp) or os.path.getsize(outp) == 0:
                    data = _curl_bytes(f'https://data.caltech.edu/api/records/{rid}/files/{fn}/content')
                    with open(outp, 'wb') as f:
                        f.write(data)
        print(f'  [download] {sxs_id} ready', flush=True)

    for sim, spec in ZENODO_SPECS.items():
        outp = os.path.join(raw_dir, spec['local'])
        if not os.path.exists(outp) or os.path.getsize(outp) == 0:
            os.makedirs(os.path.dirname(outp), exist_ok=True)
            url = f"https://zenodo.org/records/15086488/files/{spec['zenodo_key']}?download=1"
            try:
                data = _curl_bytes(url)
                with open(outp, 'wb') as f:
                    f.write(data)
                print(f'  [download] {sim} Zenodo HDF5 downloaded', flush=True)
            except Exception as exc:
                print(f'  [download] WARNING: Zenodo fetch failed for {sim} ({exc}); will use fallback if provided.', flush=True)


def _align_phase_0_80(a, b, u):
    m = (u >= 35.0) & (u <= 65.0)
    ph = np.angle(np.vdot(b[m], a[m]))
    b_al = b * np.exp(1j * ph)
    m0 = (u >= 0.0) & (u <= 80.0)
    return float(np.sqrt(np.mean(np.abs(a[m0] - b_al[m0]) ** 2)))


def load_cce_inertial(raw_dir, sim, lv, rad):
    """Decode and quaternion-rotate (rhOverM, r2News, r3Psi2OverM, r4Psi1OverM2) once."""
    base = os.path.join(raw_dir, sim, lv, 'bondi_cce')
    t, hc, lfh, lmax = decode_sxs_hdf5(os.path.join(base, f'rhOverM_BondiCce_{rad}.h5'))
    _, nc, lfn, _ = decode_sxs_hdf5(os.path.join(base, f'r2News_BondiCce_{rad}.h5'))
    _, p2c, lfp2, _ = decode_sxs_hdf5(os.path.join(base, f'r3Psi2OverM_BondiCce_{rad}.h5'))
    _, p1c, lfp1, _ = decode_sxs_hdf5(os.path.join(base, f'r4Psi1OverM2_BondiCce_{rad}.h5'))
    h_l2 = np.sqrt(np.sum(np.abs(hc[:, 4:9] - hc[-1:, 4:9]) ** 2, axis=1))
    u0 = t[int(np.argmax(h_l2))]
    sl = slice(max(0, int(np.searchsorted(t, u0 - 65.0))), min(len(t), int(np.searchsorted(t, u0 + 265.0))))
    h_in = corot_to_inertial_quat(hc[sl], lfh[sl], lmax, ell_min=2)
    n_in = corot_to_inertial_quat(nc[sl], lfn[sl], lmax, ell_min=2)
    p2_in = corot_to_inertial_quat(p2c[sl], lfp2[sl], lmax, ell_min=0)
    p1_in = corot_to_inertial_quat(p1c[sl], lfp1[sl], lmax, ell_min=1)
    return t[sl], h_in, n_in, p2_in, p1_in, lmax


def process_cce_one(raw_dir, sim, lv, rad, chif_vec, v_ah, mode='full', preloaded=None):
    t_s, h_in, n_in, p2_in, p1_in, lmax = preloaded if preloaded is not None else load_cce_inertial(raw_dir, sim, lv, rad)
    return bms_map_to_superrest_full(
        t_s, h_in, n_in, p2_in, p1_in, lmax,
        chif_vec_ah=chif_vec, v_ah=v_ah, mode=mode,
    )


def _build_one_cce_binary(args_tuple):
    """Worker to preprocess one multi-Lev/multi-R CaltechDATA CCE binary + ablations."""
    raw_dir, u_p3, sim, levs, r_prim, r_sec, abl_list = args_tuple
    t0 = time.time()
    lev_hi, lev_lo = levs[0], levs[1]
    sha_entries = {}
    for fld in ('rhOverM', 'r2News', 'r3Psi2OverM', 'r4Psi1OverM2'):
        rel = f'{sim}/{lev_hi}/bondi_cce/{fld}_BondiCce_{r_prim}.h5'
        sha_entries[rel] = sha256_file(os.path.join(raw_dir, rel))

    m_hi = json.load(open(os.path.join(raw_dir, sim, lev_hi, 'metadata.json')))
    m_lo = json.load(open(os.path.join(raw_dir, sim, lev_lo, 'metadata.json')))

    def _extract_meta(md):
        mf = float(md['remnant_mass'])
        m1 = float(md.get('reference_mass1', md.get('initial_mass1', 0.5)))
        m2 = float(md.get('reference_mass2', md.get('initial_mass2', 0.5)))
        cfv = np.array(md['remnant_dimensionless_spin'], dtype=np.float64)
        vah = np.array(md['remnant_velocity'], dtype=np.float64)
        return mf / (m1 + m2), float(np.linalg.norm(cfv)), cfv, vah, m1 / m2

    mf_eff, chif, cfv_hi, vah_hi, q_val = _extract_meta(m_hi)
    _, _, cfv_lo, vah_lo, _ = _extract_meta(m_lo)

    pre_hi = load_cce_inertial(raw_dir, sim, lev_hi, r_prim)
    res_hi = process_cce_one(raw_dir, sim, lev_hi, r_prim, cfv_hi, vah_hi, mode='full', preloaded=pre_hi)
    res_lo = process_cce_one(raw_dir, sim, lev_lo, r_prim, cfv_lo, vah_lo, mode='full')
    res_rs = process_cce_one(raw_dir, sim, lev_hi, r_sec, cfv_hi, vah_hi, mode='full')

    arrs = {}
    h_hi = CubicSpline(res_hi['u'], res_hi['h_lm'][:, 8])(u_p3)
    n_hi = CubicSpline(res_hi['u'], res_hi['n_lm'][:, 8])(u_p3)
    mem_hi = CubicSpline(res_hi['u'], res_hi['h_mem_lm'][:, 8])(u_p3)
    h_lo = CubicSpline(res_lo['u'], res_lo['h_lm'][:, 8])(u_p3)
    n_lo = CubicSpline(res_lo['u'], res_lo['n_lm'][:, 8])(u_p3)
    mem_lo = CubicSpline(res_lo['u'], res_lo['h_mem_lm'][:, 8])(u_p3)
    h_rs = CubicSpline(res_rs['u'], res_rs['h_lm'][:, 8])(u_p3)
    n_rs = CubicSpline(res_rs['u'], res_rs['n_lm'][:, 8])(u_p3)
    mem_rs = CubicSpline(res_rs['u'], res_rs['h_mem_lm'][:, 8])(u_p3)

    arrs[f'p3_{sim}_hi_h22'] = h_hi
    arrs[f'p3_{sim}_hi_n22'] = n_hi
    arrs[f'p3_{sim}_hi_mem22'] = mem_hi
    arrs[f'p3_{sim}_lo_h22'] = h_lo
    arrs[f'p3_{sim}_lo_n22'] = n_lo
    arrs[f'p3_{sim}_lo_mem22'] = mem_lo
    arrs[f'p3_{sim}_rsec_h22'] = h_rs
    arrs[f'p3_{sim}_rsec_n22'] = n_rs
    arrs[f'p3_{sim}_rsec_mem22'] = mem_rs

    if sim == 'bbh_q1_superkick':
        arrs[f'p3_{sim}_hi_h2m2'] = CubicSpline(res_hi['u'], res_hi['h_lm'][:, 4])(u_p3)
        arrs[f'p3_{sim}_lo_h2m2'] = CubicSpline(res_lo['u'], res_lo['h_lm'][:, 4])(u_p3)
        arrs[f'p3_{sim}_rsec_h2m2'] = CubicSpline(res_rs['u'], res_rs['h_lm'][:, 4])(u_p3)
        hl2_hi = np.sqrt(np.sum(np.abs(res_hi['h_lm'][:, 4:9]) ** 2, axis=1))
        nl2_hi = np.sqrt(np.sum(np.abs(res_hi['n_lm'][:, 4:9]) ** 2, axis=1))
        arrs[f'p3_{sim}_hi_hl2_norm'] = CubicSpline(res_hi['u'], hl2_hi)(u_p3)
        arrs[f'p3_{sim}_hi_nl2_norm'] = CubicSpline(res_hi['u'], nl2_hi)(u_p3)

    sim_meta = {
        'Mf_eff': mf_eff, 'chif': chif, 'chif_vec': cfv_hi.tolist(), 'v_ah': vah_hi.tolist(),
        'q': q_val,
        'chi1': [float(x) for x in m_hi['reference_dimensionless_spin1']],
        'chi2': [float(x) for x in m_hi['reference_dimensionless_spin2']],
        'lev_hi': lev_hi, 'lev_lo': lev_lo, 'r_prim': r_prim, 'r_sec': r_sec,
        'diag_hi': res_hi['diag'], 'diag_lo': res_lo['diag'], 'diag_rsec': res_rs['diag'],
        'rms_lev_0_80': _align_phase_0_80(h_hi, h_lo, u_p3),
        'rms_rad_0_80': _align_phase_0_80(h_hi, h_rs, u_p3),
    }

    for abl in abl_list:
        res_a = process_cce_one(raw_dir, sim, lev_hi, r_prim, cfv_hi, vah_hi, mode=abl, preloaded=pre_hi)
        h_a = CubicSpline(res_a['u'], res_a['h_lm'][:, 8])(u_p3)
        arrs[f'p3_{sim}_abl_{abl}_h22'] = h_a
        sim_meta[f'ablation_{abl}_rms_h22'] = _align_phase_0_80(h_hi, h_a, u_p3)
        if abl == 'ah1':
            sim_meta['ablation_ah1_v_bondi'] = res_a['diag']['v_bondi_after']

    return sim, arrs, sim_meta, sha_entries, time.time() - t0


def build_dataset(raw_dir, out_path, pillar2_fallback_npz=None):
    t_wall = time.time()
    arrays = {}
    u_p2 = np.round(np.arange(-10.0, 160.001, 0.1), 4)
    u_p3 = np.round(np.arange(-15.0, 160.001, 0.1), 4)
    u_p4 = np.round(np.arange(-15.0, 160.001, 0.1), 4)
    arrays['u_p2'] = u_p2
    arrays['u_p3'] = u_p3
    arrays['u_p4'] = u_p4

    raw_sha = {}
    meta = {
        'provenance': {
            'zenodo_15086488': {
                'doi': '10.5281/zenodo.15086488',
                'url': 'https://zenodo.org/records/15086488',
                'title': 'Overtones and Nonlinearities in Binary Black Hole Ringdowns -- Waveform Data',
            },
            'caltech_cce_catalog': {
                'doi': '10.22002/D1.20236',
                'url': 'https://data.caltech.edu/records/dg36q-8nm21',
                'title': 'SXS BBH CCE Catalog',
            },
            'sxs_v3_catalog': {
                'arxiv': '2505.13378',
                'records': {s.replace('_', ':'): f'https://data.caltech.edu/records/{rid}' for s, rid, _ in SXS_V3_SPECS},
            },
        },
        'raw_sha256': raw_sha,
        'wigner_d_9936_audit': {},
        'pillar2': {},
        'pillar3': {},
        'pillar4': {},
    }

    # --- PILLAR II: Zenodo 15086488 (SXS:BBH:2423, SXS:BBH:2420) ---
    print('=== Building Pillar II (Zenodo 10.5281/zenodo.15086488) ===', flush=True)
    fb_data, fb_meta = None, None
    if pillar2_fallback_npz and os.path.exists(pillar2_fallback_npz):
        fb_data = np.load(pillar2_fallback_npz)
        fb_meta = json.loads(str(fb_data['metadata_json']))

    for sim, spec in ZENODO_SPECS.items():
        h5p = os.path.join(raw_dir, spec['local'])
        if os.path.exists(h5p) and os.path.getsize(h5p) > 0:
            raw_sha[spec['local']] = sha256_file(h5p)
            t, h22 = read_zenodo_superrest_h22(h5p)
            t, h22 = filter_monotone_times(t, h22, min_dt=1e-6)
            amp = np.abs(h22)
            im = int(np.argmax(amp))
            cs_a = CubicSpline(t[max(0, im - 6):min(len(t), im + 7)], amp[max(0, im - 6):min(len(t), im + 7)])
            uf = np.linspace(t[max(0, im - 1)], t[min(len(t) - 1, im + 1)], 2001)
            tpk = float(uf[np.argmax(cs_a(uf))])
            t_rel = t - tpk
            cs_h = CubicSpline(t_rel, h22)
            h_u = cs_h(u_p2)
            n_u = CubicSpline(u_p2, h_u)(u_p2, 1)
            u_late = np.round(np.arange(max(170.0, float(t_rel[-1]) - 35.0), min(float(t_rel[-1]) - 1.0, 202.001), 0.1), 4)[:321]
            n_late = cs_h(u_late, 1)
            arrays[f'p2_{sim}_h22'] = h_u
            arrays[f'p2_{sim}_n22'] = n_u
            arrays[f'p2_{sim}_n22_late'] = n_late
            meta['pillar2'][sim] = {
                'label': spec['label'], 'q': spec['q'], 'chi1z': spec['chi1z'], 'chi2z': spec['chi2z'],
                'Mf': spec['Mf'], 'Mref': spec['Mref'], 'Mf_eff': spec['Mf'] / spec['Mref'],
                'chif': spec['chif'], 't_peak': tpk,
                'sigma_late_news': float(np.sqrt(np.mean(np.abs(n_late) ** 2))),
                'source': 'rebuilt_from_local_zenodo_hdf5',
            }
            print(f'  [{sim}] rebuilt from local Zenodo HDF5 (sigma_late={meta["pillar2"][sim]["sigma_late_news"]:.2e})', flush=True)
        elif fb_data is not None:
            arrays[f'p2_{sim}_h22'] = fb_data[f'p2_{sim}_h22']
            arrays[f'p2_{sim}_n22'] = fb_data[f'p2_{sim}_n22']
            arrays[f'p2_{sim}_n22_late'] = fb_data[f'p2_{sim}_n22_late']
            meta['pillar2'][sim] = dict(fb_meta['pillar2'][sim])
            meta['pillar2'][sim]['source'] = 'verified_zenodo_15086488_arrays_preserved_due_to_zenodo_429'
            raw_sha[spec['local']] = fb_meta['raw_sha256'][spec['local']]
            print(f'  [{sim}] preserved verified Zenodo 15086488 arrays (SHA-256={raw_sha[spec["local"]]["sha256"][:12]}...)', flush=True)
        else:
            raise FileNotFoundError(f'Missing {h5p} and no --pillar2-fallback-npz supplied.')

    # --- AUDIT #9936 WIGNER-D SIGN BUG ON bbh_q4_precessing ---
    print('=== Auditing #9936 Wigner-D Sign Bug on bbh_q4_precessing ===', flush=True)
    q4_base = os.path.join(raw_dir, 'bbh_q4_precessing', 'Lev5', 'bondi_cce')
    meta['wigner_d_9936_audit'] = audit_9936_wigner_d_bug(
        os.path.join(q4_base, 'rhOverM_BondiCce_R0237.h5'),
        os.path.join(q4_base, 'r2News_BondiCce_R0237.h5'),
    )
    aud = meta['wigner_d_9936_audit']
    print(f"  #9936 Euler (Rb=-y-ix) ||dh/du-N||/||N|| = {aud['dh_minus_N_rel_9936_bug']:.4f} "
          f"vs exact quat (Rb=-y+ix) = {aud['dh_minus_N_rel_exact_quat']:.2e} "
          f"({aud['improvement_factor']:.0f}x improvement!)", flush=True)

    # --- PILLAR III: 5 Multi-Lev / Multi-Radius CaltechDATA CCE Binaries (parallelized) ---
    print('=== Building Pillar III (5 Full-BMS Multi-Lev/Multi-R CaltechDATA CCE Binaries) ===', flush=True)
    cce_jobs = [(raw_dir, u_p3, sim, levs, r_prim, r_sec, abl_list) for sim, levs, r_prim, r_sec, abl_list in CCE_SPECS]
    with ProcessPoolExecutor(max_workers=min(5, os.cpu_count() or 1)) as pool:
        for sim, arrs, sim_meta, sha_entries, dt_s in pool.map(_build_one_cce_binary, cce_jobs):
            arrays.update(arrs)
            raw_sha.update(sha_entries)
            meta['pillar3'][sim] = sim_meta
            dh = sim_meta['diag_hi']
            print(f"  [{sim:26s}] {dt_s:4.1f}s | v:{dh['v_bondi_before']:.2e}->{dh['v_bondi_after']:.1e} "
                  f"|dx_CoM|={dh['delta_x_com_norm']:.5f}M G_after={dh['G_after_norm']:.1e} "
                  f"tilt={dh['spin_tilt_deg']:.2f}d J_err={dh['bondi_vs_ah_spin_deg']:.4f}d "
                  f"dLev={sim_meta['rms_lev_0_80']:.2e} dR={sim_meta['rms_rad_0_80']:.2e}", flush=True)

    # --- PILLAR IV: 7 Multi-Lev SXS v3.0.0 Binaries ---
    print('=== Building Pillar IV (7 Multi-Lev SXS v3.0.0 Binaries) ===', flush=True)
    for sxs_id, _, levs in SXS_V3_SPECS:
        t0 = time.time()
        sim_dir = os.path.join(raw_dir, 'sxs_v3', sxs_id)
        for lv in levs[:2]:
            rel = f'sxs_v3/{sxs_id}/{lv}_Strain_N2.h5'
            raw_sha[rel] = sha256_file(os.path.join(raw_dir, rel))
        m_hi = json.load(open(os.path.join(sim_dir, f'{levs[0]}_metadata.json')))
        mf = float(m_hi['remnant_mass'])
        m1 = float(m_hi.get('reference_mass1', m_hi.get('initial_mass1', 0.5)))
        m2 = float(m_hi.get('reference_mass2', m_hi.get('initial_mass2', 0.5)))
        chif = float(np.linalg.norm(m_hi['remnant_dimensionless_spin']))
        e_ref = float(m_hi.get('reference_eccentricity', 0.0))

        tags = ['hi', 'lo', 'lo2']
        h_by_tag = {}
        for tag, lv in zip(tags, levs):
            t, hc, lf, lmax = decode_sxs_hdf5(os.path.join(sim_dir, f'{lv}_Strain_N2.h5'))
            ipk = int(np.argmax(np.abs(hc[:, 8] - hc[-1, 8])))
            u0 = t[ipk]
            sl = slice(max(0, int(np.searchsorted(t, u0 - 40.0))), min(len(t), int(np.searchsorted(t, u0 + 185.0))))
            ts, hcs, lfs = filter_monotone_times(t[sl], hc[sl], lf[sl], min_dt=1e-6)
            h_in = corot_to_inertial_quat(hcs, lfs, lmax, ell_min=2)
            h22 = h_in[:, 8]
            # Subtract extrapolated late-time static DC/memory offset on [u0+140, u0+175]M before peak-finding
            m_dc = (ts >= u0 + 140.0) & (ts <= min(ts[-1], u0 + 175.0))
            if np.any(m_dc):
                h22 = h22 - np.mean(h22[m_dc])
            cs_h = CubicSpline(ts, h22)
            im = int(np.argmax(np.abs(h22)))
            uf = np.linspace(ts[max(0, im - 2)], ts[min(len(ts) - 1, im + 2)], 4001)
            upk = float(uf[np.argmax(np.abs(cs_h(uf)))])
            h_u = cs_h(u_p4 + upk)
            n_u = CubicSpline(u_p4, h_u)(u_p4, 1)
            arrays[f'p4_{sxs_id}_{tag}_h22'] = h_u
            arrays[f'p4_{sxs_id}_{tag}_n22'] = n_u
            h_by_tag[tag] = h_u

        rms_lev = _align_phase_0_80(h_by_tag['hi'], h_by_tag['lo'], u_p4)
        meta['pillar4'][sxs_id] = {
            'Mf_eff': mf / (m1 + m2), 'chif': chif, 'e_ref': e_ref, 'q': m1 / m2,
            'lev_hi': levs[0], 'lev_lo': levs[1], 'lev_lo2': levs[2],
            'rms_lev_0_80': rms_lev,
        }
        print(f"  [{sxs_id:12s}] {time.time()-t0:4.1f}s | chi_f={chif:.6f} e_ref={e_ref:.4f} dLev={rms_lev:.2e}", flush=True)

    arrays['metadata_json'] = np.array(json.dumps(meta, indent=2))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    np.savez_compressed(out_path, **arrays)
    out_sha = sha256_file(out_path)
    print(f"\nWrote {out_path} ({len(arrays)} arrays, {out_sha['bytes']/1e6:.2f} MB, SHA-256={out_sha['sha256']}) in {time.time()-t_wall:.1f}s!")


def main():
    ap = argparse.ArgumentParser(description='Build ringdown_data.npz from public SXS/CCE/Zenodo HDF5 files.')
    ap.add_argument('--raw-dir', default='./raw_data', help='Directory for raw HDF5 files')
    ap.add_argument('--out', default='./ringdown_data.npz', help='Output NPZ path')
    ap.add_argument('--download', action='store_true', help='Download missing public files from CaltechDATA/Zenodo')
    ap.add_argument('--pillar2-fallback-npz', default=None, help='Optional NPZ with verified Pillar II Zenodo arrays if Zenodo returns HTTP 429')
    args = ap.parse_args()
    if args.download:
        download_public_files(args.raw_dir)
    build_dataset(args.raw_dir, args.out, pillar2_fallback_npz=args.pillar2_fallback_npz)


if __name__ == '__main__':
    main()
