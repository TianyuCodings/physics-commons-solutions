# Data Provenance for PC-000806 Offline Verification Bundle

All files in this directory (`data/*.npz`) are compact, lossless numerical extracts of publicly released research archives, bundled solely so that `../verify.py` executes completely offline with zero network dependencies.

## 1. Xie et al. (2026) 3D MINFLUX Datasets & Saved MATLAB Outputs
- **Paper:** Xie, H. et al. (2026), *MINFLUX dissects nucleosome and compacting chromatin structures in living cells*, National Science Review, DOI: `10.1093/nsr/nwaf451`, PMCID: `PMC12875114` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC12875114/`).
- **Upstream repository:** `https://github.com/Xiehong-usst/DNA-code` (branch `main`, archive `https://github.com/Xiehong-usst/DNA-code/archive/refs/heads/main.tar.gz`).
- **Extracted files:**
  1. `minflux_Fig1E.npz` (`98,117 B`, SHA-256 `939c5d84e2c5f2c63c1e073a04276332bd6077d115fe8203511ed6787b81e1cf`):
     - `vox_xyz` (`224x3`, int16) from `3_Chromatin fiber_Segmentation_Fig1E/3d_cluster_area10Substack54.mat` (SHA-256 `91cdd3273c0a966b25e37af4645bff2e5880a6d8aa3614e1b91dc0f4f2e31718`), voxel size = 3 nm (`data * 3` per `loadDataAndProcess2.m`).
     - `matlab_gradient_magnitude` (`27x45x103`, float64) from `3_Chromatin fiber_Segmentation_Fig1E/saved_variables/3d_cluster_area10Substack54_edge_d3_h10_q5.mat` (SHA-256 `ee5dbe15541226a3e1e92d2afd90fbcfda2e1c61e20923203eaba5b32e698d85`).
  2. `minflux_Fig2A.npz` (`33,817 B`, SHA-256 `23edc947f323b2abae45dcdde38d875a14953627964b7a447b6c246291fa02b0`):
     - `area1_loc_ori` (`10380x3`, int16), `area1_loc` (`7189x3`, int16), `idx640` (`7189`, int16) from `2_Chromatin Length and Diameter Measurement_Fixed cell_Fig2A/3d_cluster_area1_loc.mat` (SHA-256 `59600126799d51bbd2e066beca2f9f62d0970c6499efbbc8ec43783f46e3946c`).
     - `cyl_bestA` (`35x3`), `cyl_bestB` (`35x3`), `cyl_bestRadius` (`35`), `cyl_lengths` (`35`), `cyl_radii` (`35`) from `1_Free Energy Map_density_Calculation_Fig2A/saved_variables/3d_cluster_area1_loc_multi_fit_single.mat` (SHA-256 `0178b8c0c73a5bb09bcef218c17e46a49b5292aa993c408547edcaa3a78ae0fd`).
  3. `minflux_all_datasets.npz` (`54,438 B`, SHA-256 `52eb3ed6af7ef83e224adade04c2f6e297dadcf93d23fccfab8868f559020afb`):
     - Non-zero voxel coordinates (`[Y, X, z]` 1-indexed matching `Step1_readfile_tif_hu.m`; multiply by 3 nm for physical coordinates) and voxel intensity counts decoded directly from the uncompressed multi-page TIFF stacks inside `DNA code_xie.zip` (SHA-256 `f851d9216bbda7e0c66ace6bd47b4e4f1a0df784dceaec8e0082c8749f6fa667`):
       - `S16C_xyz` (`1121x3`, in vitro reconstituted 30-nm fiber control): `S16C20250720area14_1.tif`
       - `Fig4A_ctrl_xyz` (`10883x3`, PFA-fixed U2OS control): `Figure4A20230915area1.tif`
       - `Fig4A_tsa_xyz` (`1826x3`, PFA-fixed U2OS + TSA): `Fig4A_tsa2023area2.tif`
       - `Live_S17A_xyz` (`645x3`, live U2OS cell): `1124minflux-area1.tif` (identical voxel stack to `S17A1124minflux-area1.tif` and `FigS17Aarea1.tif`)
       - `Live_S17B_tsa_xyz` (`1241x3`, live U2OS cell + TSA): `S17B_tsa2023512area5.tif`
       - `Fig1E_tif_xyz` (`221x3`, PFA-fixed Fig. 1E fiber): `Fig1Earea10Substack54.tif`

## 2. Atomic & Cryo-EM 30-nm Chromatin Fiber Reference Coordinates
- **File:** `pdb_8XJV_and_EMD2601.npz` (`63,079 B`, SHA-256 `5ba9c4aad593cdafa4f24b8236bf0e33da36bca80ac850cb3c7dc5f3e4c76eac`):
  - **PDB `8XJV`** (12-mer nucleosome array with linker histone H5, 30-bp linker / 177-bp NRL; cited in Portillo-Ledesma, Schlick et al., *Nucleic Acids Res.* 2026, `PMC13720507`, Table 1): downloaded from `https://files.rcsb.org/download/8XJV.cif` (SHA-256 `34877839a6611314952a5dc14b49ab287b163d4808f0ad6f4dee6798e54a7d04`). Extracted DNA backbone phosphorus (`P`) coordinates in nm (`dna_P_chainA_nm` `2116x3`, `dna_P_chainB_nm` `2112x3`), nucleotide AT flags (`is_at_chainA`, `is_at_chainB`), the 12 consecutive 147-bp nucleosome DNA-core centers (`nuc_centers_8xjv_nm` `12x3`) and superhelical axes (`nuc_axes_8xjv` `12x3`), and the aligned single-nucleosome 147-bp DNA `P`-atom template (`single_nuc_dna_P_nm` `294x3`).
  - **`motl_EMD2601.em`** (12 nucleosome centers of the Song et al. 2014 / `EMD-2601` 30-nm fiber used as the synthetic 30-nm fiber reference in Kreysing et al., *Nat. Commun.* 2026, `PMC13332202`, Fig. 2d): downloaded from `https://raw.githubusercontent.com/sergiocruzleon/DNA_Linker_prediction/main/example/inputs/motl_EMD2601_dropped_01.em` (SHA-256 `df99dfcb9a916a213c28e41fbbc3cc2530d2ed4f8b29221e8fab416919dda7c4`). Converted from Å to nm (`emd2601_centers_nm` `12x3`).

## 3. Kreysing et al. (2026) Official Source Data (Cryo-ET $g(r)$, Densities & Oligonucleosome Geometry)
- **Paper:** Kreysing, J. P., Cruz-León, S., et al. (2026), *Molecular architecture of heterochromatin at the nuclear periphery of primary human cells*, Nature Communications, DOI: `10.1038/s41467-026-75087-5`, PMCID: `PMC13332202`.
- **Upstream archive:** Official Europe PMC supplementary-files REST API (`https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13332202/supplementaryFiles`), containing `41467_2026_75087_MOESM8_ESM.zip` (`1,574,116 B`, SHA-256 `80f99aea656030d97d7dbf9ac3c6d73522ed32e5db722bec43ea2ef312d9c9f2`).
- **Extracted file:** `kreysing_2026_source_data.npz` (`172,715 B`, SHA-256 `abe15c9a57502fdd110a8d83c0ce2bb9afe47d89215c8fd8d69e1106ac966301`):
  - `fig2b_rho_det_um3` (`14`, float64) from `source_data/Figure2b.txt` (`242 B`, SHA-256 `d954fdaa4873da44a77f6675405830aaf1ed252571b3d2f904ad52781f5cadda`): detected nucleosomes per $\mu\text{m}^3$ in each of the 14 tomograms.
  - `fig2c_free_vol_frac` (`14`, float64) from `source_data/Figure2c.txt` (`197 B`, SHA-256 `74c4c43112e2d8f2517971fb4a5232fc9bfc59a4d9ac733a0077aefbd25752b4`): chromatin-free nuclear volume fraction per tomogram.
  - `fig2d_r_exp_nm` (`80`, float64), `fig2d_g_tomograms` (`14x80`, float64), `fig2d_g_mean` (`80`, float64), `fig2d_r_syn_nm` (`70`, float64), `fig2d_g_syn_emd2601` (`70`, float64) from `source_data/Figure2d.txt` (`46,722 B`, SHA-256 `bcff354e3d0113a7c55ee6d1fe035ab4eff41e1f125705b313d2b9e5e1b5fe35`): all 14 individual tomogram $g(r)$ curves ($\Delta r = 0.9856\text{ nm}$), ensemble mean, and synthetic `EMD-2601` 30-nm fiber reference curve.
  - `fig4c_linker_bp` (`7163`, float64), `fig4c_nrl_bp` (`7163`, float64) from `source_data/Figure4c.txt` (`207,801 B`, SHA-256 `627246e1f19180aaa8bd7ab00a90b20f136a1ce1bab712a0b4a02c9ed7a0ffef`): predicted DNA linker lengths and NRLs.
  - `fig4d_r_i_i1_nm` (`7160`, float64) from `source_data/Figure4d.txt` (`255,971 B`, SHA-256 `e8a75cce888dd4eb498e4db245601ab6861b3c7fd02033ae6870a7c77aec1d24`): first-neighbor distances $r_{i,i+1}$.
  - `fig4g_tomo_id`, `fig4g_cluster`, `fig4g_p1`, `fig4g_p2`, `fig4g_p3` (`1611`, int32), `fig4g_r_i_i2_nm` (`1611`, float64), `fig4g_theta_deg` (`1611`, float64) from `source_data/Figure4g.txt` (`105,299 B`, SHA-256 `9e08e767a8aeb92d56f984e1ad6a8babcb460254a2941283556621f936060e30`, `resting_t_cells` rows): all 1,611 connected trinucleosome triplets with particle IDs enabling exact empirical $(p_s, q_{11})$ consecutive-triplet transition measurement.
