# Data Provenance (`data/`)

All four CSV tables in this directory are derived directly from open primary datasets accompanying the cited publications:

1. `nieto2024_str1_str7.csv` (18,023 cell cycles across `Str1`–`Str7`): Extracted from `Data.csv` in Nieto et al. (2024), *npj Systems Biology and Applications* **10**, 61, Zenodo archive `https://doi.org/10.5281/zenodo.3951080` (`Str1`–`Str6` originate from Si et al. 2019; `Str7` originates from Wallden et al. 2016).
2. `si2019_causal_lineages.csv` (7,992 cell cycles across `Str1`–`Str6` with ancestor-aligned causal initiation size `si_causal`, lag `k_lag`, growth rate `mu_min`, width, and division ratio `r_sep`): Derived from Si et al. (2019), *Current Biology* **29**, 1760–1770, open Data S1 (`2019FSGLT.xlsx`, `https://raw.githubusercontent.com/junlabucsd/DoubleAdderArticle/frontiers/Response/data/2019FSGLT.xlsx`).
3. `witz2019_lineages.csv` (2,868 cell cycles across `glycerol`, `glucose`, `glucose8a`): Derived from Witz et al. (2019), *eLife* **8**, e48063, open export (`Fig1_2_3.csv`, `https://raw.githubusercontent.com/guiwitz/DoubleAdderArticle/master/Data_export/Fig1_2_3.csv`).
4. `letreut2021_uracil.csv` (593 cell cycles across three MG1655 MOPS + uracil media): Derived from Le Treut et al. (2021), *Frontiers in Microbiology* **12**, 721899, open Data S1 (`2020GLTFSDL.xlsx`, `https://raw.githubusercontent.com/junlabucsd/DoubleAdderArticle/frontiers/Response/data/2020GLTFSDL.xlsx`).
