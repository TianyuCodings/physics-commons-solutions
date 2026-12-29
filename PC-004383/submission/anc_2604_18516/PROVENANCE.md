# Provenance of Ancillary Files from arXiv:2604.18516

The twelve `.m` files in this directory are unmodified copies of the ancillary Mathematica result files accompanying:

- **Authors:** Tanmoy Pati, Narayan Rana, and Alessandro Vicini
- **Title:** *Three loop QCD corrections to electroweak radiative parameters*
- **arXiv identifier:** `arXiv:2604.18516` (`https://arxiv.org/abs/2604.18516`)
- **Source archive:** `https://arxiv.org/src/2604.18516`
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0, `https://creativecommons.org/licenses/by/4.0/`)
- **Original paths inside the arXiv source tarball:** `anc/src/result/<filename>`

## Files Included

1. **Three-loop $\mathcal{O}(\alpha\alpha_s^2)$ (`N3LO`) files used to derive `CW12_UD_TERMS`, `CW12_TB_TERMS`, and $\Delta r_q^{(1,2)}$:**
   - `deltagW-ud-mu-N3LO.m`
   - `deltar-ud-mu-N3LO.m`
   - `deltagW-tb-mu-N3LO.m`
   - `deltar-tb-mu-N3LO.m`
2. **One-loop (`NLO`) and two-loop (`NNLO`) counterparts used to cross-check `anc/master.nb` (`Out[46]..Out[48]`, `Out[52]..Out[54]`) and Tables 2 and 4 of `arXiv:2604.18516`:**
   - `deltagW-ud-mu-NLO.m`, `deltar-ud-mu-NLO.m`, `deltagW-tb-mu-NLO.m`, `deltar-tb-mu-NLO.m`
   - `deltagW-ud-mu-NNLO.m`, `deltar-ud-mu-NNLO.m`, `deltagW-tb-mu-NNLO.m`, `deltar-tb-mu-NNLO.m`

## Independent Verification from arXiv

To re-fetch directly from arXiv and verify byte-for-byte identity against `SHA256SUMS.txt`:

```bash
mkdir -p /tmp/check_2604_18516
curl -L -o /tmp/check_2604_18516/2604.18516.tar.gz https://arxiv.org/src/2604.18516
tar -xzf /tmp/check_2604_18516/2604.18516.tar.gz -C /tmp/check_2604_18516
(cd /tmp/check_2604_18516/anc/src/result && sha256sum -c /path/to/anc_2604_18516/SHA256SUMS.txt)
python3 derive_cw12_from_anc.py --anc-dir /tmp/check_2604_18516/anc/src/result
```
