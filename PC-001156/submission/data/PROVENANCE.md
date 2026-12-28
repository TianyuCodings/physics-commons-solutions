# Data Provenance for PC-001156

All files in `/workspace/submission/PC-001156/data/` are compact, lossless or 10-pixel bin-averaged extracts from publicly archived primary experimental datasets and published gap-gene circuits, packaged for fully offline, deterministic execution of `verify.py`.

## 1. `nikolic_2024_empirical.npz`
- **SHA-256:** `3045b6bd762519ab18c87d3b609e181925c3f0a75cee9a1082405dc9dbb38047`
- **Primary publication:** M. Nikolić, V. Antonetti, F. Liu, G. Muhaxheri, M. D. Petkova, M. Scheeler, E. M. Smith, W. Bialek & T. Gregor, *Scale invariance in early embryonic development*, PNAS **121**(46), e2403265121 (2024), DOI: `10.1073/pnas.2403265121`, arXiv: `2312.17684` (incorporating live Bcd and cephalic furrow data from Liu, Morrison & Gregor, PNAS 2013, and fixed gap/pair-rule data from Petkova et al., Cell 2019).
- **Source repository:** `https://github.com/mnikolic7/Scale-invariance-in-early-embryonic-development` (main branch).
- **Files extracted & preprocessing:**
  - `Fig5_rawProfiles_Bcd.mat` $\to$ `L_bcd` ($N=582$, float64), `P_bcd` ($582 \times 90$, float32), `xs_bcd` ($90$, float64, $x_s \in [0.06, 0.95]$). Unmodified except transpose to `(N, Nx)`.
  - `gapGenes_timeCorrected_N301.mat` $\to$ `L_gap301` ($301$), `age_gap301` ($301$), `G301` ($301 \times 90 \times 4$, order `[Hb, Gt, Kni, Kr]`), 10-pixel bin-averaged from 900 pixels to 90 bins ($\Delta x_s = 0.01$, matching Nikolić et al.'s `Fig4_deltaI.m`).
  - `rawProfiles_gapGenes_Hb_Gt_Kni_Kr.mat` $\to$ `L_gap609` ($609$), `age_gap609` ($609$), `sess_gap609` ($609$, `ExpSession_idx`), `G609` ($609 \times 90 \times 4$, 10-pixel bin-averaged), `xs_gap` ($90$).
  - `Fig1_cephalicFurrow.mat` $\to$ `CF` ($262$), `L_CF` ($262$), unmodified.
  - `rawProfiles_eve.mat` (`age >= 30`, $N=108$), `rawProfiles_prd.mat` (`age >= 39`, $N=64$), `rawProfiles_run.mat` (`age >= 30`, $N=68$) $\to$ full 1000-pixel dorsal profiles (`float32`), `age`, and `L`.

## 2. `petkova_2019_cube.npz`
- **SHA-256:** `328586c614b45719e288c21518bdee695de02681e133eb1bba15b57de10b43ef`
- **Primary publication:** M. D. Petkova, G. Tkačik, W. Bialek, E. F. Wieschaus & T. Gregor, *Optimal decoding of cellular identities in a genetic network*, Cell **176**(4), 844–855 (2019), DOI: `10.1016/j.cell.2019.01.007`.
- **Source archive:** `https://github.com/juliettelavoie/gapgenes_autoencoder/tree/master/DataPetkova/Data/Gap` (unmodified supplementary `.mat` files from Petkova et al. 2019).
- **Files extracted & preprocessing:** All 9 `.mat` files (`gap_data_raw_dorsal_wt.mat`, `wt_etsl`, `wt_osk`, `wt_bcd_only_germline_clones`, `wt_bcdE1`, `wt_bcd_tsl`, `wt_bcd_osk`, `wt_bcd_nos_tsl`, and `wt_time_series`), 10-pixel bin-averaged from 1000 pixels to 100 bins (`xs100` $\in [0.005, 0.995]$, order `[Hb, Gt, Kni, Kr]`), **explicitly preserving `.genotype` (`1` = co-stained same-slide wild-type control, `2` = pure mutant) and `.age` for every single embryo**.

## 3. `circuits_and_flyex.json`
- **SHA-256:** `c4cfb2367753507975d486aad38ebf79e3e3cc2cf70989b8f652d28ae3e1a700`
- **Sources:**
  - `A_fly`, `tt_fly`: FlyEx 58-nucleus (35–92% EL) $\times$ 9-timepoint (C14 T0–T8) $\times$ 7-gene dataset (`figr_fly_xntg.txt`, Manu Lab / FlyEx; archived in `#9890` commit `eaa4a9cab53a089f2f292fe0a324e0f36e1c3b2c`).
  - `pol23` & `scR1b`: 23 FlyEx-polished Manu et al. (2009) (`PMC2653557`) circuits and 5 scale-invariant circuits from Physics Commons submission `#9890` (`https://github.com/Schuture/physics-commons-solutions/tree/eaa4a9cab53a089f2f292fe0a324e0f36e1c3b2c/swarm/PC-001156`), included verbatim to perform an exact apples-to-apples non-confounded audit of `#9890` and its review comments.
  - `dm_hkgn53`: Independent 53-nucleus (35–87% EL) FlyEx gap-gene circuit with time-varying `bcd, cad, tll, hkb` external inputs (`dm_hkgn53_sss`, Crombach/Jaeger FlyOpt / `#9890` supplement).
  - `verd2017`: Exact 4-decimal non-autonomous gap-gene circuit parameters transcribed directly from Table S1 of B. Verd, A. Crombach & J. Jaeger, *PLOS Comput. Biol.* **13**(2), e1005285 (2017), DOI: `10.1371/journal.pcbi.1005285` (`s001`), with external input columns ordered `[bcd, cad, tll, hkb]` to match FlyEx `ext_wt`.
