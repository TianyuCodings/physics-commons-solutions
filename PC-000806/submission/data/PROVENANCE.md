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
  - **PDB `8XJV`** (12-mer nucleosome array with linker histone H5, 30-bp linker / 177-bp NRL; cited in Schlick et al., *Nucleic Acids Res.* 2026, `PMC13720507`, Table 1): downloaded from `https://files.rcsb.org/download/8XJV.cif` (SHA-256 `34877839a6611314952a5dc14b49ab287b163d4808f0ad6f4dee6798e54a7d04`). Extracted DNA backbone phosphorus (`P`) coordinates in nm (`dna_P_chainA_nm` `2116x3`, `dna_P_chainB_nm` `2112x3`), nucleotide AT flags (`is_at_chainA`, `is_at_chainB`), the 12 consecutive 147-bp nucleosome DNA-core centers (`nuc_centers_8xjv_nm` `12x3`) and superhelical axes (`nuc_axes_8xjv` `12x3`), and the aligned single-nucleosome 147-bp DNA `P`-atom template (`single_nuc_dna_P_nm` `294x3`).
  - **`motl_EMD2601.em`** (12 nucleosome centers of the Song et al. 2014 / `EMD-2601` 30-nm fiber used as the synthetic 30-nm fiber reference in Kreysing et al., *Nat. Commun.* 2026, `PMC13332202`, Fig. 2d): downloaded from `https://raw.githubusercontent.com/sergiocruzleon/DNA_Linker_prediction/main/example/inputs/motl_EMD2601_dropped_01.em` (SHA-256 `df99dfcb9a916a213c28e41fbbc3cc2530d2ed4f8b29221e8fab416919dda7c4`). Converted from Å to nm (`emd2601_centers_nm` `12x3`).
