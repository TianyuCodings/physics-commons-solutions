# Data Provenance Manifest (`submission/PC-000794/data/`)

All files in this directory are verbatim numeric extractions (converted to plain CSV/Newick for offline Python `stdlib + numpy + scipy` reproducibility with zero binary-office or network dependencies) from open, peer-reviewed published datasets:

1. **`mcnab2008.csv`** ($N = 636$ mammal species, excluding *Orcinus orca*; 447 with $T_b$):
   - Primary source: McNab (2008), *Comp. Biochem. Physiol. A* 151: 5–28 (`doi:10.1016/j.cbpa.2008.05.008`), as annotated with body temperatures and supertree taxon names by Kolokotrones, Savage, Deeds & Fontana (2010), *Nature* 464: 753–756 (`doi:10.1038/nature08920`), archived in `uyedaj/bmr` (`koko.xls`, sheet `McNab_2008_Edited.csv`).
   - Reproduces Kolokotrones et al. (2010) Table 1 ($\hat{\beta}_0=-1.5078, \hat{\beta}_1=0.5400, \hat{\beta}_2=0.0322$; and with $T_b$: $\hat{\beta}_1=0.5371, \hat{\beta}_2=0.0294, \hat{\beta}_T=-4798.8$) to 4 decimal places.

2. **`sieg2009.csv`** ($N = 695$ mammal species; 535 with $T_b$):
   - Primary source: Sieg et al. (2009), *Am. Nat.* 174: 720–733 (`doi:10.1086/606023`), Appendix A (`SiegAmNat2009_AppendixA.xls`, Dryad `doi:10.5061/dryad.712` / Zenodo record `4962701`).
   - Reproduces Kolokotrones et al. (2010) SI §1.2 ($\hat{\beta}_0=0.8010, \hat{\beta}_1=0.5262, \hat{\beta}_2=0.0340$; and with $T_b$: $\hat{\beta}_2=0.0226 \to 0.0279, \hat{\beta}_T=-4648.4$) to 4 decimal places.

3. **`genoud2018.csv`** ($N = 817$ mammal species: 730 Eutheria, 84 Marsupialia, 3 Monotremata):
   - Primary source: Genoud, Isler & Martin (2018), *Biol. Rev.* 93: 404–438 (`doi:10.1111/brv.12350`), published as Supplementary Material 1 of Gavrilov, Golubeva & Bushuev (2023), *ZooKeys* 1148: 1–27 (`doi:10.3897/zookeys.1148.93458.suppl1`, Zenodo record `7645628`).
   - Reproduces Gavrilov et al. (2023) Table 1 OLS slopes (Mammalia $0.735$, Marsupialia $0.753$, Eutheria $0.736$).

4. **`clarke2010.csv`** ($N = 634$ mammal species; 505 with $T_b$):
   - Primary source: Clarke, Rothery & Isaac (2010), *J. Anim. Ecol.* 79: 610–619 (`doi:10.1111/j.1365-2656.2009.01655.x`), archived in `uyedaj/Tb_ALEA` (`Clarke.csv`).

5. **`londono2015.csv`** ($N = 526$ bird records, 514 unique species; 416 matched to `bird.tre`):
   - Primary source: Londoño, Chappell, Castañeda, Jankowski & Robinson (2015), *Funct. Ecol.* 29: 338–346 (`doi:10.1111/1365-2435.12348`), Table 2 (incorporating McKechnie & Wolf 2004, White et al. 2007, Wiersma et al. 2007, and UCR records), Dryad `doi:10.5061/dryad.vg313` / Zenodo record `5010789`.

6. **`fristoe2015.csv`** ($N = 211$ bird species, all with $T_b, T_{lc}, C_{\min}$, and BMR):
   - Primary source: Fristoe et al. (2015), *PNAS* 112: 15934–15939 (`doi:10.1073/pnas.1521662112`), archived in `uyedaj/Tb_ALEA` (`fristoe.csv`).

7. **`FritzTree.tre`** (5,020 mammalian species supertree, Nexus format):
   - Primary source: Fritz, Bininda-Emonds & Purvis (2009), *Ecol. Lett.* 12: 538–549 (`doi:10.1111/j.1461-0248.2009.01307.x`) / Bininda-Emonds et al. (2007), *Nature* 446: 507–512, archived in `uyedaj/bmr`.

8. **`bird.tre`** (9,993 avian species phylogeny, Newick format):
   - Primary source: Jetz, Thomas, Joy, Hartmann & Mooers (2012), *Nature* 491: 444–448 (`doi:10.1038/nature11631`), archived in `uyedaj/Tb_ALEA`.
