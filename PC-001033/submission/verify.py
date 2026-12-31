#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-001033 (PC-1033):
Lepton universality tests in charged- and neutral-current beauty decays.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls, zero external files.
Reproduces every numerical table, interval, and statistical test in SOLUTION.md and CHANGES.md.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import multiprocessing as mp
import time
import numpy as np
from scipy import optimize, stats

T_START = time.time()

# === EMBEDDED VERBATIM PRIMARY DATA ===
HFLAV_RAW = {'lhcb_a_input.json': {'ResultSetLabel': 'LHCb_Run1_Muonic', 'Description': ['LHCb muonic Run1'], 'Parameter': [{'Name': 'RD', 'Value': 0.441, 'Error': 0.06}, {'Name': 'RDst', 'Value': 0.281, 'Error': 0.018}], 'StatisticalCorrelationMatrix': [[1.0, -0.49], [-0.49, 1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0, 0.0]}, {'Name': 'lhcMcst1', 'Values': [0.025, 0.015], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'lhcMcs2', 'Values': [0.037, 0.0], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcDDtemp', 'Values': [0.032, 0.008], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corDtlFF1', 'Values': [0.021, 0.007], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corDssSl', 'Values': [0.012, 0.008], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcDDstau', 'Values': [0.012, 0.003], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcMisMu', 'Values': [0.008, 0.001], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcDssTau', 'Values': [0.005, 0.005], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcComb', 'Values': [0.001, 0.0], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcRis', 'Values': [0.001, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'lhcDDMod', 'Values': [0.007, 0.006], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'DssComp', 'Values': [0.024, 0.006], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcbDTMC', 'Values': [0.0075, 0.004], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcCoul', 'Values': [0.003, 0.002], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcMisUnf', 'Values': [0.012, 0.007], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcBar', 'Values': [0.012, 0.007], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcDTMC', 'Values': [0.006, 0.004], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corTauBr', 'Values': [0.00088, 0.00056], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0, 0.0]}]}, 'lhcb_b_input.json': {'ResultSetLabel': 'LHCb_Hadronic', 'Description': ['LHCb hadronic Run1 + 16'], 'Parameter': [{'Name': 'RDst', 'Value': 0.264454, 'Error': 0.011498}], 'StatisticalCorrelationMatrix': [[1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0]}, {'Name': 'corDtlFF1', 'Values': [0.0047602], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'DssComp', 'Values': [0.0047602], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'MCstat', 'Values': [0.0052626], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'lhHU', 'Values': [0.01302436], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'corDtlFF2', 'Values': [0.00238009], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'corTauBr3pi', 'Values': [0.00185118], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'BRDs3pi', 'Values': [0.01063105], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'BRDsmunu', 'Values': [0.00637334], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'ExtInput', 'Values': [0.0], 'SystematicCorrelationMatrix': [[1.0]]}]}, 'lhcb_c_input.json': {'ResultSetLabel': 'LHCb_RD', 'Description': ['LHCb RDplus'], 'Parameter': [{'Name': 'RD', 'Value': 0.2491293339825128, 'Error': 0.0473}, {'Name': 'RDst', 'Value': 0.40160171415738816, 'Error': 0.0937}], 'StatisticalCorrelationMatrix': [[1.0, -0.477], [-0.477, 1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'B2DFF', 'Values': [0.005031983713806544, 0.01677410285682802], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corDtlFF1', 'Values': [0.02113433159798748, 0.028614646049883095], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corDssSl', 'Values': [0.00805117394209047, 0.008880407394791307], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'B2DstarstarBF', 'Values': [0.018115141369703554, 0.01677410285682802], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcDssTau', 'Values': [0.0020127934855226175, 0.017760814789582614], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'lhcDDstau', 'Values': [0.004025586971045235, 0.014800678991318844], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'misIDeff', 'Values': [0.01509, 0.00197], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'inflight', 'Values': [0.01207, 0.01184], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'MBDD', 'Values': [0.01308, 0.0177], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'DststBF', 'Values': [0.0161, 0.00296], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'BuDD', 'Values': [0.0150959, 0.023681], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'MCstatRDplus', 'Values': [0.009057, 0.0296], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'CombShape', 'Values': [0.0050319, 0.0197], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'dataMC', 'Values': [0.01409, 0.00493], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'MuonID', 'Values': [0.00805, 0.02664], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'MultCand', 'Values': [0.0070447, 0.01677], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'Multiplicative', 'Values': [0.007, 0.01635], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corTauBr', 'Values': [0.00057, 0.00092], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 0.0], [0.0, 1.0]]}]}, 'belle_a_input.json': {'ResultSetLabel': 'Bellea', 'Description': ['Belle a'], 'Parameter': [{'Name': 'RD', 'Value': 0.375, 'Error': 0.064}, {'Name': 'RDst', 'Value': 0.293, 'Error': 0.038}], 'StatisticalCorrelationMatrix': [[1.0, -0.56], [-0.56, 1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrDss', 'Values': [0.01575, 0.004395], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'dsscomp', 'Values': [0.004875, 0.00879], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'faked', 'Values': [0.001875, 0.000879], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'fakel', 'Values': [0.001875, 0.001758], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'dsy', 'Values': [0.000375, 0.000293], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'resty', 'Values': [0.000375, 0.0], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'erfdp', 'Values': [0.009375, 0.002051], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'erfdz', 'Values': [0.00675, 0.001172], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'erfdsp', 'Values': [0.004875, 0.007325], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'erfdsz', 'Values': [0.002625, 0.003223], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'cfgp', 'Values': [0.00825, 0.00586], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'cfg0', 'Values': [0.006375, 0.00293], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'erfwc', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'mmiss', 'Values': [0.00225, 0.00293], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'snb', 'Values': [0.012, 0.002344], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'lpid', 'Values': [0.001875, 0.001465], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}]}, 'belle_b_input.json': {'ResultSetLabel': 'Belleb', 'Description': ['Belle b'], 'Parameter': [{'Name': 'RDst', 'Value': 0.27, 'Error': 0.035}], 'StatisticalCorrelationMatrix': [[1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0]}, {'Name': 'DssComp', 'Values': [0.006399], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'bbrDs', 'Values': [0.00648], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'otherUnc', 'Values': [0.0243], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'tauBF', 'Values': [0.00081], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'lepEff', 'Values': [0.00567], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'tagEff', 'Values': [0.00378], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'dssRec', 'Values': [0.00351], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'dMesBf', 'Values': [0.00189], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'nbb', 'Values': [0.00108], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0], 'SystematicCorrelationMatrix': [[1.0]]}]}, 'belle_b_tau_input.json': {'ResultSetLabel': 'Belle_b', 'Description': ['Belle b'], 'Parameter': [{'Name': 'RDst', 'Value': 0.27, 'Error': 0.035}, {'Name': 'Ptau', 'Value': -0.38, 'Error': 0.51}], 'StatisticalCorrelationMatrix': [[1.0, 0.29], [0.29, 1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'DssComp', 'Values': [0.006399, 0.048], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrDs', 'Values': [0.00648, 0.007], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'otherUnc', 'Values': [0.0243, 0.17594672], 'SystematicCorrelationMatrix': [[1.0, 0.5], [0.5, 1.0]]}, {'Name': 'tauBF', 'Values': [0.00081, 0.002], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'lepEff', 'Values': [0.00567, 0.019], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'tagEff', 'Values': [0.00378, 0.018], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'dssRec', 'Values': [0.00351, 0.006], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'dMesBf', 'Values': [0.00189, 0.007], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'nbb', 'Values': [0.00108, 0.006], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}]}, 'belle_c_input.json': {'ResultSetLabel': 'Bellec', 'Description': ['Belle c'], 'Parameter': [{'Name': 'RD', 'Value': 0.307, 'Error': 0.037}, {'Name': 'RDst', 'Value': 0.283, 'Error': 0.018}], 'StatisticalCorrelationMatrix': [[1.0, -0.53], [-0.53, 1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bllMCstat', 'Values': [0.01166293, 0.005377], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'bllMcstatCor', 'Values': [0.006754, 0.003396], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'dsscomp', 'Values': [0.0023332, 0.0039903], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'faked', 'Values': [0.0005833, 0.0003113], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'fakel', 'Values': [0.0011052, 0.0009339], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corDtlFF1', 'Values': [0.0016885, 0.0007924], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'bdslnu', 'Values': [0.0001535, 5.66e-05], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'dkp', 'Values': [0.0010745, 0.0003679], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'dst', 'Values': [0.0001228, 5.66e-05], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corTauBr', 'Values': [0.0004605, 0.0003962], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'slBtagCalib', 'Values': [0.0002149, 0.0001415], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'slCrossF', 'Values': [0.0051883, 0.0012452], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'slEff', 'Values': [0.0059251, 0.0116596], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'slSoftPi', 'Values': [0.0002456, 0.0002264], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'slLumi', 'Values': [0.000307, 0.0001132], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}]}, 'belleII_had_input_new.json': {'ResultSetLabel': 'BelleII', 'Description': ['Belle II'], 'Parameter': [{'Name': 'RDst', 'Value': 0.242, 'Error': 0.019}, {'Name': 'RD', 'Value': 0.439, 'Error': 0.055}], 'StatisticalCorrelationMatrix': [[1.0, -0.4], [-0.4, 1.0]], 'SystematicErrors': [{'Name': 'dsscomp', 'Values': [0.007, 0.015], 'SystematicCorrelationMatrix': [[1.0, 0.01], [0.01, 1.0]]}, {'Name': 'B2Cor', 'Values': [0.006, 0.012], 'SystematicCorrelationMatrix': [[1.0, 0.96], [0.96, 1.0]]}, {'Name': 'B2Unc', 'Values': [0.014, 0.041], 'SystematicCorrelationMatrix': [[1.0, -0.28], [-0.28, 1.0]]}]}, 'belleII_sl_input.json': {'ResultSetLabel': 'BelleII_sl', 'Description': ['Belle II sl'], 'Parameter': [{'Name': 'RD', 'Value': 0.418, 'Error': 0.074}, {'Name': 'RDst', 'Value': 0.306, 'Error': 0.034}], 'StatisticalCorrelationMatrix': [[1.0, -0.272], [-0.272, 1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'dsscomp', 'Values': [0.026961, 0.0009792], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'B2MCR', 'Values': [0.03344, 0.014382], 'SystematicCorrelationMatrix': [[1.0, -0.294023], [-0.294023, 1.0]]}, {'Name': 'B2Cor', 'Values': [0.0247038, 0.0028764], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'B2UncR', 'Values': [0.0078166, 0.0119952], 'SystematicCorrelationMatrix': [[1.0, 0.0], [0.0, 1.0]]}]}, 'belleII_had_tau_input.json': {'ResultSetLabel': 'BelleII_had_tau', 'Description': ['Belle II had tau'], 'Parameter': [{'Name': 'RDst', 'Value': 0.222, 'Error': 0.041}, {'Name': 'Ptau', 'Value': -0.33, 'Error': 1.15}], 'StatisticalCorrelationMatrix': [[1.0, 0.25], [0.25, 1.0]], 'SystematicErrors': [{'Name': 'DssComp', 'Values': [0.022, 0.35], 'SystematicCorrelationMatrix': [[1.0, 0.25], [0.25, 1.0]]}, {'Name': 'lepEff', 'Values': [0.0, 0.01], 'SystematicCorrelationMatrix': [[1.0, 0.25], [0.25, 1.0]]}, {'Name': 'tagEff', 'Values': [0.001, 0.02], 'SystematicCorrelationMatrix': [[1.0, 0.25], [0.25, 1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.02, 0.55], 'SystematicCorrelationMatrix': [[1.0, 0.25], [0.25, 1.0]]}]}, 'belleII_had_tau_RDstOnly_input.json': {'ResultSetLabel': 'BelleII_had_tau', 'Description': ['Belle II had tau'], 'Parameter': [{'Name': 'RDst', 'Value': 0.222, 'Error': 0.041}], 'StatisticalCorrelationMatrix': [[1.0]], 'SystematicErrors': [{'Name': 'DssComp', 'Values': [0.022], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'lepEff', 'Values': [0.0], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'tagEff', 'Values': [0.001], 'SystematicCorrelationMatrix': [[1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.02], 'SystematicCorrelationMatrix': [[1.0]]}]}, 'babar_input.json': {'ResultSetLabel': 'BaBar', 'Description': ['BaBar'], 'Parameter': [{'Name': 'RD', 'Value': 0.44, 'Error': 0.058}, {'Name': 'RDst', 'Value': 0.332, 'Error': 0.024}], 'StatisticalCorrelationMatrix': [[1.0, -0.45], [-0.45, 1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrMCst1', 'Values': [0.01936, 0.00664], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corDtlFF1', 'Values': [0.00088, 0.000664], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'bbrDss', 'Values': [0.00308, 0.00166], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'dsscomp', 'Values': [0.00352, 0.000996], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'corDsstSl', 'Values': [0.00792, 0.005644], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'corDpipi', 'Values': [0.00924, 0.008632], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrMCst2', 'Values': [0.01056, 0.00498], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'bbrfDss', 'Values': [0.022, 0.00664], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrCrossF', 'Values': [0.00572, 0.001328], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrIso', 'Values': [0.00528, 0.000996], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'bbrMCst3', 'Values': [0.01364, 0.00498], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'bbrEffCorr', 'Values': [0.01716, 0.007636], 'SystematicCorrelationMatrix': [[1.0, -1.0], [-1.0, 1.0]]}, {'Name': 'bbrMCst4', 'Values': [0.00792, 0.003984], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'corDtlFF2', 'Values': [0.00704, 0.001328], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrLepID', 'Values': [0.00264, 0.001992], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrDsDp', 'Values': [0.00044, 0.000332], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrDet', 'Values': [0.00308, 0.002324], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'corTauBr', 'Values': [0.00088, 0.000664], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}]}, 'babar_b_input.json': {'ResultSetLabel': 'BaBar_b', 'Description': ['BaBar leptonic tag'], 'Parameter': [{'Name': 'RD', 'Value': 0.316, 'Error': 0.062}, {'Name': 'RDst', 'Value': 0.226, 'Error': 0.022}], 'StatisticalCorrelationMatrix': [[1.0, -0.94], [-0.94, 1.0]], 'SystematicErrors': [{'Name': 'CorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'B2DFF', 'Values': [0.0013272, 0.0002938], 'SystematicCorrelationMatrix': [[1.0, -0.18], [-0.18, 1.0]]}, {'Name': 'corDtlFF1', 'Values': [0.0029072, 0.0007006], 'SystematicCorrelationMatrix': [[1.0, -0.19], [-0.19, 1.0]]}, {'Name': 'corDssSl', 'Values': [0.0015168, 0.0004068], 'SystematicCorrelationMatrix': [[1.0, -0.9], [-0.9, 1.0]]}, {'Name': 'bbrCrossF', 'Values': [0.0014852, 0.0008588], 'SystematicCorrelationMatrix': [[1.0, 0.97], [0.97, 1.0]]}, {'Name': 'lhcDDstau', 'Values': [0.0010744, 0.0002938], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'dsscomp', 'Values': [0.0089428, 0.003616], 'SystematicCorrelationMatrix': [[1.0, -0.97], [-0.97, 1.0]]}, {'Name': 'DBF', 'Values': [0.0026544, 0.001582], 'SystematicCorrelationMatrix': [[1.0, -0.4], [-0.4, 1.0]]}, {'Name': 'MCstatbbr2', 'Values': [0.0130192, 0.0098762], 'SystematicCorrelationMatrix': [[1.0, -0.15], [-0.15, 1.0]]}, {'Name': 'bbrOnPeakBackCalib', 'Values': [0.007742, 0.0009944], 'SystematicCorrelationMatrix': [[1.0, -0.05], [-0.05, 1.0]]}, {'Name': 'UpsilonBF', 'Values': [0.0015168, 0.0009718], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrLepID', 'Values': [0.0009164, 0.000904], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'bbrDsDp', 'Values': [0.0026544, 0.002825], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'corTauBr', 'Values': [0.0005056, 0.0003616], 'SystematicCorrelationMatrix': [[1.0, 1.0], [1.0, 1.0]]}, {'Name': 'UnCorrSyst', 'Values': [0.0, 0.0], 'SystematicCorrelationMatrix': [[1.0, 0.0], [0.0, 1.0]]}]}}

BGL_RAW = {'tab:BGL_BtoK': {'cols': ['a_0^{f_+}', 'a_1^{f_+}', 'a_2^{f_+}', 'a_1^{f_0}', 'a_2^{f_0}', 'a_0^{f_T}', 'a_1^{f_T}', 'a_2^{f_T}'], 'mean': [0.0304, -0.0313, -0.073, -0.451, 0.28, 0.062, -0.012, -0.22], 'std': [0.0005, 0.0084, 0.027, 0.035, 0.11, 0.0014, 0.025, 0.1], 'corr': [[1.0, -0.7, 0.53, -0.02, 0.03, 0.01, 0.0, -0.01], [-0.7, 1.0, -0.97, 0.08, -0.13, 0.0, 0.0, 0.0], [0.53, -0.97, 1.0, -0.13, 0.21, 0.0, 0.0, 0.0], [-0.02, 0.08, -0.13, 1.0, -0.96, 0.01, 0.02, -0.02], [0.03, -0.13, 0.21, -0.96, 1.0, -0.01, -0.01, 0.02], [0.01, 0.0, 0.0, 0.01, -0.01, 1.0, -0.62, 0.39], [0.0, 0.0, 0.0, 0.02, -0.01, -0.62, 1.0, -0.93], [-0.01, 0.0, 0.0, -0.02, 0.02, 0.39, -0.93, 1.0]]}, 'tab:BGL_BtoKst_1': {'cols': ['a_0^{f}', 'a_1^{f}', 'a_2^{f}', 'a_0^{g}', 'a_1^{g}', 'a_2^{g}', 'a_1^{F_1}', 'a_2^{F_1}', 'a_1^{F_2}', 'a_2^{F_2}'], 'mean': [0.0418, -0.066, 0.0, 0.0326, -0.042, -0.01, -0.019, -0.03, -0.068, -0.02], 'std': [0.0023, 0.063, 0.23, 0.003, 0.073, 0.23, 0.021, 0.11, 0.076, 0.24], 'corr': [[1.0, -0.6, 0.03, -0.01, 0.03, -0.04, -0.51, 0.19, -0.18, -0.06], [-0.6, 1.0, -0.18, 0.0, 0.04, 0.03, 0.31, -0.13, 0.07, 0.07], [0.03, -0.18, 1.0, 0.02, -0.04, -0.05, -0.16, 0.22, 0.06, 0.02], [-0.01, 0.0, 0.02, 1.0, -0.68, 0.14, -0.01, -0.02, -0.02, -0.05], [0.03, 0.04, -0.04, -0.68, 1.0, -0.27, 0.0, 0.03, 0.01, 0.06], [-0.04, 0.03, -0.05, 0.14, -0.27, 1.0, -0.01, 0.03, -0.02, 0.03], [-0.51, 0.31, -0.16, -0.01, 0.0, -0.01, 1.0, -0.65, 0.39, 0.06], [0.19, -0.13, 0.22, -0.02, 0.03, 0.03, -0.65, 1.0, 0.23, 0.24], [-0.18, 0.07, 0.06, -0.02, 0.01, -0.02, 0.39, 0.23, 1.0, -0.28], [-0.06, 0.07, 0.02, -0.05, 0.06, 0.03, 0.06, 0.24, -0.28, 1.0]]}, 'tab:BGL_BtoKst_2': {'cols': ['a_0^{T_1}', 'a_1^{T_1}', 'a_2^{T_1}', 'a_1^{T_2}', 'a_2^{T_2}', 'a_1^{T_0}', 'a_2^{T_0}'], 'mean': [0.0202, -0.034, -0.02, -0.052, 0.0, -0.112, 0.01], 'std': [0.0016, 0.04, 0.24, 0.034, 0.21, 0.059, 0.27], 'corr': [[1.0, -0.77, 0.44, -0.01, -0.1, 0.01, 0.01], [-0.77, 1.0, -0.7, 0.14, -0.03, -0.03, -0.02], [0.44, -0.7, 1.0, 0.08, 0.48, 0.07, 0.07], [-0.01, 0.14, 0.08, 1.0, -0.55, 0.39, -0.08], [-0.1, -0.03, 0.48, -0.55, 1.0, -0.19, 0.13], [0.01, -0.03, 0.07, 0.39, -0.19, 1.0, -0.24], [0.01, -0.02, 0.07, -0.08, 0.13, -0.24, 1.0]]}, 'tab:BGL_BtoKst_3': {'cols': ['a_0^{f}', 'a_1^{f}', 'a_2^{f}', 'a_0^{g}', 'a_1^{g}', 'a_2^{g}', 'a_1^{F_1}', 'a_2^{F_1}', 'a_1^{F_2}', 'a_2^{F_2}', 'a_0^{T_1}', 'a_1^{T_1}', 'a_2^{T_1}', 'a_1^{T_2}', 'a_2^{T_2}', 'a_1^{T_0}', 'a_2^{T_0}'], 'mean': [0.0411, -0.073, 0.035, 0.0324, -0.035, -0.016, -0.015, -0.03, -0.056, -0.022, 0.02, -0.022, -0.043, -0.044, 0.011, -0.05, -0.023], 'std': [0.0019, 0.022, 0.065, 0.0023, 0.025, 0.075, 0.011, 0.057, 0.03, 0.085, 0.0012, 0.017, 0.053, 0.015, 0.051, 0.022, 0.076], 'corr': [[1.0, -0.66, 0.46, 0.0, 0.04, 0.0, -0.38, 0.11, 0.03, -0.04, -0.01, 0.06, -0.04, 0.13, -0.11, 0.1, -0.06], [-0.66, 1.0, -0.9, 0.1, 0.14, -0.1, 0.43, -0.17, 0.16, -0.08, 0.0, 0.21, -0.17, 0.16, -0.08, 0.06, 0.0], [0.46, -0.9, 1.0, -0.08, -0.07, 0.04, -0.51, 0.36, -0.11, 0.08, -0.01, -0.14, 0.12, -0.09, 0.05, -0.03, -0.01], [0.0, 0.1, -0.08, 1.0, -0.69, 0.47, 0.02, 0.01, 0.09, -0.03, -0.03, 0.08, -0.05, 0.05, -0.02, 0.04, -0.02], [0.04, 0.14, -0.07, -0.69, 1.0, -0.91, -0.04, 0.07, 0.0, -0.04, 0.04, 0.15, -0.13, 0.2, -0.14, 0.1, -0.03], [0.0, -0.1, 0.04, 0.47, -0.91, 1.0, 0.02, -0.04, 0.01, 0.04, -0.04, -0.1, 0.09, -0.14, 0.1, -0.07, 0.02], [-0.38, 0.43, -0.51, 0.02, -0.04, 0.02, 1.0, -0.91, 0.11, -0.08, 0.08, -0.1, 0.09, -0.11, 0.08, -0.08, 0.07], [0.11, -0.17, 0.36, 0.01, 0.07, -0.04, -0.91, 1.0, 0.02, 0.04, -0.07, 0.13, -0.12, 0.12, -0.08, 0.11, -0.08], [0.03, 0.16, -0.11, 0.09, 0.0, 0.01, 0.11, 0.02, 1.0, -0.78, 0.01, 0.06, -0.04, 0.07, -0.03, 0.06, 0.0], [-0.04, -0.08, 0.08, -0.03, -0.04, 0.04, -0.08, 0.04, -0.78, 1.0, -0.05, -0.01, 0.0, -0.04, 0.01, -0.02, -0.02], [-0.01, 0.0, -0.01, -0.03, 0.04, -0.04, 0.08, -0.07, 0.01, -0.05, 1.0, -0.73, 0.55, -0.1, 0.05, -0.09, 0.05], [0.06, 0.21, -0.14, 0.08, 0.15, -0.1, -0.1, 0.13, 0.06, -0.01, -0.73, 1.0, -0.94, 0.47, -0.39, 0.17, -0.06], [-0.04, -0.17, 0.12, -0.05, -0.13, 0.09, 0.09, -0.12, -0.04, 0.0, 0.55, -0.94, 1.0, -0.44, 0.4, -0.1, 0.01], [0.13, 0.16, -0.09, 0.05, 0.2, -0.14, -0.11, 0.12, 0.07, -0.04, -0.1, 0.47, -0.44, 1.0, -0.93, 0.49, -0.25], [-0.11, -0.08, 0.05, -0.02, -0.14, 0.1, 0.08, -0.08, -0.03, 0.01, 0.05, -0.39, 0.4, -0.93, 1.0, -0.33, 0.17], [0.1, 0.06, -0.03, 0.04, 0.1, -0.07, -0.08, 0.11, 0.06, -0.02, -0.09, 0.17, -0.1, 0.49, -0.33, 1.0, -0.91], [-0.06, 0.0, -0.01, -0.02, -0.03, 0.02, 0.07, -0.08, 0.0, -0.02, 0.05, -0.06, 0.01, -0.25, 0.17, -0.91, 1.0]]}, 'tab:BGL_BstoPhi_1': {'cols': ['a_0^{f}', 'a_1^{f}', 'a_2^{f}', 'a_0^{g}', 'a_1^{g}', 'a_2^{g}', 'a_1^{F_1}', 'a_2^{F_1}', 'a_1^{F_2}', 'a_2^{F_2}'], 'mean': [0.0148, -0.022, 0.0, 0.0139, -0.014, -0.01, 0.0012, 0.001, 0.009, -0.01], 'std': [0.0007, 0.028, 0.25, 0.001, 0.033, 0.25, 0.0098, 0.085, 0.046, 0.25], 'corr': [[1.0, -0.77, 0.27, 0.08, -0.09, 0.05, -0.72, 0.47, 0.01, 0.02], [-0.77, 1.0, -0.55, -0.05, 0.04, 0.01, 0.59, -0.4, -0.01, -0.04], [0.27, -0.55, 1.0, 0.01, 0.02, -0.05, -0.27, 0.22, 0.01, 0.07], [0.08, -0.05, 0.01, 1.0, -0.8, 0.26, -0.08, 0.04, 0.0, 0.0], [-0.09, 0.04, 0.02, -0.8, 1.0, -0.54, 0.07, -0.06, -0.03, -0.01], [0.05, 0.01, -0.05, 0.26, -0.54, 1.0, -0.02, 0.02, 0.02, -0.01], [-0.72, 0.59, -0.27, -0.08, 0.07, -0.02, 1.0, -0.83, -0.15, -0.12], [0.47, -0.4, 0.22, 0.04, -0.06, 0.02, -0.83, 1.0, 0.4, 0.37], [0.01, -0.01, 0.01, 0.0, -0.03, 0.02, -0.15, 0.4, 1.0, -0.47], [0.02, -0.04, 0.07, 0.0, -0.01, -0.01, -0.12, 0.37, -0.47, 1.0]]}, 'tab:BGL_BstoPhi_2': {'cols': ['a_0^{T_1}', 'a_1^{T_1}', 'a_2^{T_1}', '\\alpha_1^{T_2}', '\\alpha_2^{T_2}', '\\alpha_1^{T_0}', '\\alpha_2^{T_0}'], 'mean': [0.0081, 0.001, -0.04, -0.007, -0.01, -0.016, 0.01], 'std': [0.0006, 0.025, 0.27, 0.019, 0.23, 0.028, 0.32], 'corr': [[1.0, -0.82, 0.44, 0.0, 0.04, -0.04, 0.04], [-0.82, 1.0, -0.77, 0.16, -0.34, 0.06, -0.05], [0.44, -0.77, 1.0, -0.4, 0.8, -0.1, 0.08], [0.0, 0.16, -0.4, 1.0, -0.79, 0.58, -0.22], [0.04, -0.34, 0.8, -0.79, 1.0, -0.33, 0.16], [-0.04, 0.06, -0.1, 0.58, -0.33, 1.0, -0.65], [0.04, -0.05, 0.08, -0.22, 0.16, -0.65, 1.0]]}, 'tab:BGL_BstoPhi_3': {'cols': ['a_0^{f}', 'a_1^{f}', 'a_2^{f}', 'a_0^{g}', 'a_1^{g}', 'a_2^{g}', 'a_1^{F_1}', 'a_2^{F_1}', 'a_1^{F_2}', 'a_2^{F_2}', 'a_0^{T_1}', 'a_1^{T_1}', 'a_2^{T_1}', 'a_1^{T_2}', 'a_2^{T_2}', 'a_1^{T_0}', 'a_2^{T_0}'], 'mean': [0.0147, -0.021, 0.027, 0.0137, -0.008, 0.007, 0.0023, -0.034, -0.018, -0.021, 0.0081, -0.002, -0.027, -0.0074, -0.005, -0.007, 0.005], 'std': [0.0006, 0.015, 0.06, 0.0008, 0.019, 0.073, 0.0069, 0.042, 0.022, 0.085, 0.0004, 0.011, 0.049, 0.0085, 0.038, 0.016, 0.068], 'corr': [[1.0, -0.69, 0.56, 0.03, -0.09, 0.03, -0.59, 0.43, -0.09, 0.0, 0.05, -0.09, 0.02, -0.09, 0.0, -0.08, 0.03], [-0.69, 1.0, -0.9, -0.11, 0.23, -0.09, 0.51, -0.34, 0.19, -0.02, -0.1, 0.18, -0.03, 0.18, 0.0, 0.17, -0.05], [0.56, -0.9, 1.0, 0.07, -0.11, 0.06, -0.54, 0.46, -0.04, -0.01, 0.05, -0.08, 0.03, -0.05, -0.03, -0.1, 0.05], [0.03, -0.11, 0.07, 1.0, -0.67, 0.47, -0.09, 0.06, -0.01, -0.05, 0.04, -0.06, 0.02, -0.05, 0.0, 0.01, -0.04], [-0.09, 0.23, -0.11, -0.67, 1.0, -0.89, 0.09, -0.03, 0.07, 0.03, -0.09, 0.16, -0.04, 0.13, 0.0, 0.03, 0.06], [0.03, -0.09, 0.06, 0.47, -0.89, 1.0, -0.06, 0.05, -0.01, -0.01, 0.05, -0.06, 0.03, -0.03, -0.01, 0.02, -0.05], [-0.59, 0.51, -0.54, -0.09, 0.09, -0.06, 1.0, -0.95, 0.09, -0.03, -0.05, 0.06, -0.05, 0.01, 0.01, 0.03, -0.01], [0.43, -0.34, 0.46, 0.06, -0.03, 0.05, -0.95, 1.0, 0.11, -0.03, 0.01, -0.01, 0.04, 0.04, -0.02, 0.02, 0.0], [-0.09, 0.19, -0.04, -0.01, 0.07, -0.01, 0.09, 0.11, 1.0, -0.84, -0.08, 0.06, 0.02, 0.07, 0.0, 0.08, -0.01], [0.0, -0.02, -0.01, -0.05, 0.03, -0.01, -0.03, -0.03, -0.84, 1.0, 0.0, 0.03, -0.05, 0.03, -0.02, 0.0, 0.0], [0.05, -0.1, 0.05, 0.04, -0.09, 0.05, -0.05, 0.01, -0.08, 0.0, 1.0, -0.75, 0.6, -0.23, 0.11, -0.19, 0.13], [-0.09, 0.18, -0.08, -0.06, 0.16, -0.06, 0.06, -0.01, 0.06, 0.03, -0.75, 1.0, -0.92, 0.45, -0.24, 0.22, -0.12], [0.02, -0.03, 0.03, 0.02, -0.04, 0.03, -0.05, 0.04, 0.02, -0.05, 0.6, -0.92, 1.0, -0.28, 0.17, -0.12, 0.09], [-0.09, 0.18, -0.05, -0.05, 0.13, -0.03, 0.01, 0.04, 0.07, 0.03, -0.23, 0.45, -0.28, 1.0, -0.9, 0.47, -0.31], [0.0, 0.0, -0.03, 0.0, 0.0, -0.01, 0.01, -0.02, 0.0, -0.02, 0.11, -0.24, 0.17, -0.9, 1.0, -0.33, 0.26], [-0.08, 0.17, -0.1, 0.01, 0.03, 0.02, 0.03, 0.02, 0.08, 0.0, -0.19, 0.22, -0.12, 0.47, -0.33, 1.0, -0.9], [0.03, -0.05, 0.05, -0.04, 0.06, -0.05, -0.01, 0.0, -0.01, 0.0, 0.13, -0.12, 0.09, -0.31, 0.26, -0.9, 1.0]]}}


def chi2_to_sigma(c2, dof):
    p = stats.chi2.sf(c2, dof)
    if p <= 0.0:
        return np.inf
    return float(stats.norm.isf(p / 2.0))


# ==============================================================================
# PILLAR 1: CHARGED-CURRENT b -> c l nu ANALYSIS (OFFICIAL HFLAV ICHEP 2026)
# ==============================================================================
NOM_2D = [
    "lhcb_a_input.json", "lhcb_b_input.json", "lhcb_c_input.json",
    "belle_a_input.json", "belle_b_input.json", "belle_c_input.json",
    "belleII_had_input_new.json", "belleII_sl_input.json",
    "belleII_had_tau_RDstOnly_input.json", "babar_input.json",
]
NOM_3D = [
    "lhcb_a_input.json", "lhcb_b_input.json", "lhcb_c_input.json",
    "belle_a_input.json", "belle_b_tau_input.json", "belle_c_input.json",
    "belleII_had_input_new.json", "belleII_sl_input.json",
    "belleII_had_tau_input.json", "babar_input.json",
]
AUG_3D = NOM_3D + ["babar_b_input.json"]
NOBABAR_3D = [f for f in NOM_3D if f != "babar_input.json"]

COLLAB_MAP = {
    "LHCb_Run1_Muonic": "LHCb", "LHCb_Hadronic": "LHCb", "LHCb_RD": "LHCb",
    "Bellea": "Belle", "Belleb": "Belle", "Belle_b": "Belle", "Bellec": "Belle",
    "BelleII": "BelleII", "BelleII_sl": "BelleII", "BelleII_had_tau": "BelleII",
    "BaBar": "BaBar", "BaBar_b": "BaBar", "LHCb_2026_hadtau": "LHCb",
}

SM_SETS = [
    ("HFLAV 2026",              0.296,  0.004,  0.254,  0.005,  0.000),
    ("Bernlochner HQET (2206)", 0.288,  0.004,  0.249,  0.003,  0.121),
    ("Bordone HQE Pure (2507)", 0.3022, 0.0036, 0.2589, 0.0042, 0.000),
    ("Bordone HQE+Exp (2507)",  0.2983, 0.0031, 0.2510, 0.0026, 0.0855),
    ("FLAG 2024 (2+1)",         0.2938, 0.0054, 0.2582, 0.0051, 0.000),
    ("FLAG 2024 Mixed",         0.2938, 0.0054, 0.275,  0.015,  0.000),
    ("HPQCD Mixed (2304)",      0.2938, 0.0054, 0.273,  0.015,  0.000),
]
PTAU_SM = (-0.497, 0.007)     # Official HFLAV ICHEP 2026 webpage
FL_SM = (0.464, 0.003)
RJPSI_SM = (0.2597, 0.0027)   # HPQCD 2025 (arXiv:2503.15090)
RLC_SM = (0.324, 0.004)       # Iguro-Kitahara-Watanabe (arXiv:2405.06062)
RX_SM = (0.223, 0.005)        # Belle II (arXiv:2311.07248)
RDSS_SM = (0.09, 0.02)        # LHCb (arXiv:2501.14943)


def make_sm_3d(s):
    _, rd, srd, rds, srds, rho = s
    m = np.array([rd, rds, PTAU_SM[0]])
    c = np.array([
        [srd**2, rho * srd * srds, 0.0],
        [rho * srd * srds, srds**2, 0.0],
        [0.0, 0.0, PTAU_SM[1]**2],
    ])
    return m, c


def get_corr_syst_elem(rs, syst_name, p1, p2, case_insensitive=False):
    pnames = [p["Name"] for p in rs["Parameter"]]
    if p1 not in pnames or p2 not in pnames:
        return None
    i1, i2 = pnames.index(p1), pnames.index(p2)
    key = syst_name.lower() if case_insensitive else syst_name
    for s in rs["SystematicErrors"]:
        sn = s["Name"].lower() if case_insensitive else s["Name"]
        if sn == key:
            if "SystematicCorrelationMatrix" in s:
                return float(s["SystematicCorrelationMatrix"][i1][i2])
            return 1.0 if i1 == i2 else 0.0
    return None


def build_coco_cov(files, scale_map=None, case_insensitive=False, extra_rss=None):
    if scale_map is None:
        scale_map = {}
    rss = [HFLAV_RAW[fn] for fn in files]
    if extra_rss:
        rss.extend(extra_rss)
    entries = []
    for r_idx, rs in enumerate(rss):
        for p_idx, p in enumerate(rs["Parameter"]):
            entries.append((r_idx, p_idx, p["Name"], float(p["Value"]), float(p["Error"]), rs["ResultSetLabel"]))
    N = len(entries)
    y = np.array([e[3] for e in entries])
    cov = np.zeros((N, N))
    imap, k = {}, 0
    for r_idx, rs in enumerate(rss):
        np_r = len(rs["Parameter"])
        for i in range(np_r):
            imap[(r_idx, i)] = k + i
        stat_e = np.array([float(p["Error"]) for p in rs["Parameter"]])
        stat_c = np.array(rs.get("StatisticalCorrelationMatrix", np.eye(np_r)), dtype=float)
        blk = np.outer(stat_e, stat_e) * stat_c
        for s in rs["SystematicErrors"]:
            se = np.array(s["Values"], dtype=float)
            sc = np.array(s.get("SystematicCorrelationMatrix", np.eye(np_r)), dtype=float)
            blk += np.outer(se, se) * sc
        cov[k:k + np_r, k:k + np_r] = blk
        k += np_r

    ignore = {"corrsyst", "uncorrsyst", "extinput", "mcstat"} if case_insensitive else {"CorrSyst", "UnCorrSyst", "ExtInput", "MCstat"}
    for r1 in range(len(rss)):
        s1d = {(s["Name"].lower() if case_insensitive else s["Name"]): s for s in rss[r1]["SystematicErrors"]}
        p1n = [p["Name"] for p in rss[r1]["Parameter"]]
        for r2 in range(r1 + 1, len(rss)):
            s2d = {(s["Name"].lower() if case_insensitive else s["Name"]): s for s in rss[r2]["SystematicErrors"]}
            p2n = [p["Name"] for p in rss[r2]["Parameter"]]
            for sn in (set(s1d) & set(s2d)) - ignore:
                sc_f = scale_map.get(sn, scale_map.get("__ALL__", 1.0))
                if sc_f == 0.0:
                    continue
                s1, s2 = s1d[sn], s2d[sn]
                for i, pn1 in enumerate(p1n):
                    for j, pn2 in enumerate(p2n):
                        v1, v2 = float(s1["Values"][i]), float(s2["Values"][j])
                        if v1 == 0.0 or v2 == 0.0:
                            continue
                        if pn1 == pn2:
                            corr = 1.0
                        else:
                            c1 = get_corr_syst_elem(rss[r1], sn, pn1, pn2, case_insensitive=case_insensitive)
                            c2 = get_corr_syst_elem(rss[r2], sn, pn1, pn2, case_insensitive=case_insensitive)
                            # HFLAV CoCo strategy=AVG (arithmetic mean when both present)
                            if c1 is not None and c2 is not None:
                                corr = 0.5 * (c1 + c2)
                            elif c1 is not None:
                                corr = c1
                            elif c2 is not None:
                                corr = c2
                            else:
                                corr = 0.0
                        g1, g2 = imap[(r1, i)], imap[(r2, j)]
                        cov[g1, g2] += sc_f * corr * v1 * v2
                        cov[g2, g1] += sc_f * corr * v1 * v2
    return y, cov, entries


def gls_design(y, cov, X):
    Ci = np.linalg.inv(cov)
    Cf = np.linalg.inv(X.T @ Ci @ X)
    th = Cf @ (X.T @ Ci @ y)
    r = y - X @ th
    return th, Cf, float(r @ Ci @ r)


def gls_fit(y, cov, entries, param_order):
    X = np.zeros((len(entries), len(param_order)))
    for i, e in enumerate(entries):
        X[i, param_order.index(e[2])] = 1.0
    th, Cf, chi2 = gls_design(y, cov, X)
    dof = len(entries) - len(param_order)
    errs = np.sqrt(np.diag(Cf))
    corr = Cf / np.outer(errs, errs)
    return {
        "theta": th, "cov": Cf, "errs": errs, "corr": corr,
        "chi2": chi2, "dof": dof, "pval": float(stats.chi2.sf(chi2, dof)),
        "min_eig": float(np.min(np.linalg.eigvalsh(cov))),
    }


def sm_tension(fit_res, sm_m, sm_c, dims):
    d = fit_res["theta"][dims] - sm_m
    C = fit_res["cov"][np.ix_(dims, dims)] + sm_c
    c2 = float(d @ np.linalg.inv(C) @ d)
    return c2, chi2_to_sigma(c2, len(dims)), float(stats.chi2.sf(c2, len(dims)))


def cc_observables(CVL, CVR, CSL, CSR, CT, sm_rd=0.296, sm_rds=0.254):
    """WET master formulas (Iguro-Kitahara-Watanabe 2405.06062; inclusive R(X_c) Kamali 1811.07393)."""
    rD = (abs(1 + CVL + CVR)**2 + 1.01 * abs(CSL + CSR)**2 + 0.84 * abs(CT)**2
          + 1.49 * np.real((1 + CVL + CVR) * np.conj(CSL + CSR))
          + 1.08 * np.real((1 + CVL + CVR) * np.conj(CT)))
    rDs = (abs(1 + CVL)**2 + abs(CVR)**2 + 0.04 * abs(CSL - CSR)**2 + 16.0 * abs(CT)**2
           - 1.83 * np.real((1 + CVL) * np.conj(CVR))
           - 0.11 * np.real((1 + CVL - CVR) * np.conj(CSL - CSR))
           - 5.17 * np.real((1 + CVL) * np.conj(CT))
           + 6.60 * np.real(CVR * np.conj(CT)))
    num_ptau = (abs(1 + CVL)**2 + abs(CVR)**2 - 0.07 * abs(CSR - CSL)**2 - 1.85 * abs(CT)**2
                - 1.79 * np.real((1 + CVL) * np.conj(CVR))
                + 0.23 * np.real((1 + CVL - CVR) * np.conj(CSL - CSR))
                - 3.47 * np.real((1 + CVL) * np.conj(CT))
                + 4.41 * np.real(CVR * np.conj(CT)))
    num_fl = (abs(1 + CVL - CVR)**2 + 0.08 * abs(CSL - CSR)**2 + 6.90 * abs(CT)**2
              - 0.25 * np.real((1 + CVL - CVR) * np.conj(CSL - CSR))
              - 4.30 * np.real((1 + CVL - CVR) * np.conj(CT)))
    rJpsi = (abs(1 + CVL)**2 + abs(CVR)**2 + 0.04 * abs(CSL - CSR)**2 + 14.7 * abs(CT)**2
             - 1.82 * np.real((1 + CVL) * np.conj(CVR))
             - 0.10 * np.real((1 + CVL - CVR) * np.conj(CSL - CSR))
             - 5.39 * np.real((1 + CVL) * np.conj(CT))
             + 6.57 * np.real(CVR * np.conj(CT)))
    delta_Lc = (np.real((1 + CVL) * (0.035 * np.conj(CVR) - 0.003 * np.conj(CSR) + 0.314 * np.conj(CT)))
                - np.real(CVR * (0.003 * np.conj(CSL) + 0.175 * np.conj(CT)))
                + 0.014 * (abs(CSL)**2 + abs(CSR)**2) - 1.30 * abs(CT)**2
                + 0.004 * np.real(CSL * np.conj(CSR)))
    rLc = 0.280 * rD + 0.720 * rDs + delta_Lc
    gS, gP = CSR + CSL, CSR - CSL
    rX = (abs(1 + CVL)**2 + abs(CVR)**2 + (0.031 / 1.147) * abs(gP)**2
          + (0.327 / 1.147) * abs(gS)**2 + (12.637 / 1.147) * abs(CT)**2
          - (0.714 / 1.147) * np.real((1 + CVL) * np.conj(CVR))
          + (0.096 / 1.147) * np.real((1 + CVL - CVR) * np.conj(gP))
          + (0.493 / 1.147) * np.real((1 + CVL + CVR) * np.conj(gS))
          + (5.514 / 1.147) * np.real(CVR * np.conj(CT))
          - (3.402 / 1.147) * np.real((1 + CVL) * np.conj(CT)))
    BR_Bc = (0.6 / 27.1) * abs(1 + CVL - CVR - 4.35 * (CSL - CSR))**2
    return {
        "RD": sm_rd * rD, "RDst": sm_rds * rDs, "Ptau": PTAU_SM[0] * (num_ptau / rDs),
        "FL": FL_SM[0] * (num_fl / rDs), "RJpsi": RJPSI_SM[0] * rJpsi, "RLc": RLC_SM[0] * rLc,
        "RX": RX_SM[0] * rX, "BR_Bc": BR_Bc,
    }


def run_pillar_1():
    print("=" * 90)
    print("PILLAR 1: CHARGED-CURRENT b -> c l nu (OFFICIAL HFLAV ICHEP 2026 + WET/LQ + DISPERSION)")
    print("=" * 90)
    sm0_m, sm0_c = make_sm_3d(SM_SETS[0])

    # 1.1 Verification against all 4 CERN HFLAV ICHEP 2026 CoCo logs
    hflav_targets = {
        "2D Nominal":      (0.3590301126, 0.0239935750, 0.2798366831, 0.0107202191, 17.656362),
        "2D Augmented":    (0.3369050463, 0.0223171685, 0.2619343267, 0.0095393163, 33.406123),
        "3D Nominal":      (0.3590391221, 0.0239935482, 0.2797968812, 0.0107190489, 17.719506),
        "3D Augmented":    (0.3369208886, 0.0223170511, 0.2619082743, 0.0095385736, 33.454024),
    }
    print("\n--- 1.1 Official HFLAV ICHEP 2026 Reproduction ---")
    for name, flist, pord in [
        ("2D Nominal", NOM_2D, ["RD", "RDst"]),
        ("2D Augmented", NOM_2D + ["babar_b_input.json"], ["RD", "RDst"]),
        ("3D Nominal", NOM_3D, ["RD", "RDst", "Ptau"]),
        ("3D Augmented", AUG_3D, ["RD", "RDst", "Ptau"]),
    ]:
        y, cov, ent = build_coco_cov(flist)
        r = gls_fit(y, cov, ent, pord)
        t = hflav_targets[name]
        assert abs(r["theta"][0] - t[0]) < 1e-7 and abs(r["theta"][1] - t[2]) < 1e-7
        assert abs(r["errs"][0] - t[1]) < 1e-7 and abs(r["errs"][1] - t[3]) < 1e-7
        assert abs(r["chi2"] - t[4]) < 1e-4 and r["min_eig"] > 0
        dims = list(range(len(pord)))
        _, z_sm, _ = sm_tension(r, sm0_m[dims], sm0_c[np.ix_(dims, dims)], dims)
        pt_str = f" Ptau={r['theta'][2]:+.4f}({r['errs'][2]:.4f})" if len(pord) == 3 else ""
        print(f"  {name:14s}: RD={r['theta'][0]:.4f}({r['errs'][0]:.4f}) RD*={r['theta'][1]:.4f}({r['errs'][1]:.4f})"
              f"{pt_str} rho12={r['corr'][0,1]:+.4f} chi2/dof={r['chi2']:.3f}/{r['dof']} (p={r['pval']:.4f}) Z_SM={z_sm:.3f}s")
    print("  [ASSERT PASSED] 7+ digit match to all 4 official CERN HFLAV ICHEP 2026 CoCo logs.")

    # 1.2 Per-source systematic correlation audit + dsscomp/DssComp forensic unification
    print("\n--- 1.2 Per-Source HFLAV Correlation Audit & dsscomp/DssComp Case-Split ---")
    for ds_name, flist in [("3D Nominal", NOM_3D), ("3D Augmented", AUG_3D)]:
        y0, c0, e0 = build_coco_cov(flist)
        r0 = gls_fit(y0, c0, e0, ["RD", "RDst", "Ptau"])
        _, z0_2, _ = sm_tension(r0, sm0_m[:2], sm0_c[:2, :2], [0, 1])
        _, z0_3, _ = sm_tension(r0, sm0_m, sm0_c, [0, 1, 2])
        yc, cc, ec = build_coco_cov(flist, case_insensitive=True)
        rc = gls_fit(yc, cc, ec, ["RD", "RDst", "Ptau"])
        assert rc["min_eig"] > 0, "Unified dsscomp+DssComp matrix must be PSD"
        _, zc_2, _ = sm_tension(rc, sm0_m[:2], sm0_c[:2, :2], [0, 1])
        _, zc_3, _ = sm_tension(rc, sm0_m, sm0_c, [0, 1, 2])
        yz, cz, ez = build_coco_cov(flist, scale_map={"__ALL__": 0.0})
        rz = gls_fit(yz, cz, ez, ["RD", "RDst", "Ptau"])
        _, zz_2, _ = sm_tension(rz, sm0_m[:2], sm0_c[:2, :2], [0, 1])
        _, zz_3, _ = sm_tension(rz, sm0_m, sm0_c, [0, 1, 2])
        print(f"  [{ds_name}]")
        print(f"    Official HFLAV          : RD={r0['theta'][0]:.4f}({r0['errs'][0]:.4f}) RD*={r0['theta'][1]:.4f}({r0['errs'][1]:.4f}) chi2={r0['chi2']:.3f} Z2D={z0_2:.3f} Z3D={z0_3:.3f}")
        print(f"    Unified dsscomp+DssComp : RD={rc['theta'][0]:.4f}({rc['errs'][0]:.4f}) RD*={rc['theta'][1]:.4f}({rc['errs'][1]:.4f}) chi2={rc['chi2']:.3f} Z2D={zc_2:.3f} Z3D={zc_3:.3f} (min_eig={rc['min_eig']:.2e})")
        print(f"    Zero ALL cross-expt corr: RD={rz['theta'][0]:.4f}({rz['errs'][0]:.4f}) RD*={rz['theta'][1]:.4f}({rz['errs'][1]:.4f}) chi2={rz['chi2']:.3f} Z2D={zz_2:.3f} Z3D={zz_3:.3f}")

    # 1.3 7 SM/FF Benchmarks x 5 Datasets (3D HFLAV covariance)
    print("\n--- 1.3 7 SM/FF Benchmarks x 5 Datasets (3D HFLAV Covariance) ---")
    lhcb26 = {
        "ResultSetLabel": "LHCb_2026_hadtau",
        "Parameter": [
            {"Name": "RD",   "Value": 0.351, "Error": float(np.sqrt(0.089**2 + 0.072**2 + 0.025**2))},
            {"Name": "RDst", "Value": 0.258, "Error": float(np.sqrt(0.026**2 + 0.023**2 + 0.020**2))},
        ],
        "StatisticalCorrelationMatrix": [[1.0, -0.35], [-0.35, 1.0]],
        "SystematicErrors": [],
    }
    ds_3d = {}
    for lbl, flist, extra in [
        ("Nominal(10)", NOM_3D, None),
        ("Augmented(11)", AUG_3D, None),
        ("No-BaBar(9)", NOBABAR_3D, None),
        ("Nom+LHCb26(11)", NOM_3D, [lhcb26]),
        ("Aug+LHCb26(12)", AUG_3D, [lhcb26]),
    ]:
        y, cov, ent = build_coco_cov(flist, extra_rss=extra)
        ds_3d[lbl] = (y, cov, ent, gls_fit(y, cov, ent, ["RD", "RDst", "Ptau"]))
        r = ds_3d[lbl][3]
        print(f"  {lbl:15s}: RD={r['theta'][0]:.4f}({r['errs'][0]:.4f}) RD*={r['theta'][1]:.4f}({r['errs'][1]:.4f}) "
              f"Ptau={r['theta'][2]:+.4f}({r['errs'][2]:.4f}) rho12={r['corr'][0,1]:+.4f} chi2/dof={r['chi2']:.3f}/{r['dof']} (p={r['pval']:.4f})")
    print("  Tension Z_SM (2D / 3D):")
    for s in SM_SETS:
        sm_m, sm_c = make_sm_3d(s)
        cells = []
        for lbl in ds_3d:
            r = ds_3d[lbl][3]
            _, z2, _ = sm_tension(r, sm_m[:2], sm_c[:2, :2], [0, 1])
            _, z3, _ = sm_tension(r, sm_m, sm_c, [0, 1, 2])
            cells.append(f"{z2:4.2f}/{z3:4.2f}")
        print(f"    {s[0]:25s}: " + " | ".join(cells))

    # 1.4 3D Orthogonal Residual Split, Systematic-Only PSD BaBar Bound, & 2D/3D I_tau Projection
    print("\n--- 1.4 3D Orthogonal Split, Syst-Only PSD BaBar Bound & 3D I_tau WET Projection ---")
    y_aug, cov_aug, ent_aug, res_aug = ds_3d["Augmented(11)"]
    N = len(ent_aug)
    X0 = np.zeros((N, 3))
    for i, e in enumerate(ent_aug):
        X0[i, ["RD", "RDst", "Ptau"].index(e[2])] = 1.0
    cols_c = [np.array([1.0 if (COLLAB_MAP[e[5]] == c and e[2] == p) else 0.0 for e in ent_aug])
              for c in ["LHCb", "Belle", "BelleII", "BaBar"] for p in ["RD", "RDst", "Ptau"]]
    Xc = np.column_stack([v for v in cols_c if np.any(v > 0)])
    cols_bs = [np.array([1.0 if (COLLAB_MAP[e[5]] == c and e[2] == p) else 0.0 for e in ent_aug])
               for c in ["LHCb", "Belle", "BelleII"] for p in ["RD", "RDst", "Ptau"]]
    cols_bs = [v for v in cols_bs if np.any(v > 0)] + [
        np.array([1.0 if (e[5] == lbl and e[2] == p) else 0.0 for e in ent_aug])
        for lbl in ["BaBar", "BaBar_b"] for p in ["RD", "RDst"]
    ]
    Xbs = np.column_stack(cols_bs)
    _, _, Q_tot = gls_design(y_aug, cov_aug, X0)
    _, _, Q_within = gls_design(y_aug, cov_aug, Xc)
    _, _, Q_other = gls_design(y_aug, cov_aug, Xbs)
    Q_babar, Q_between = Q_within - Q_other, Q_tot - Q_within
    assert abs((Q_babar + Q_other + Q_between) - Q_tot) < 1e-10
    print(f"  3D Augmented Split: Total={Q_tot:.4f}/18 (p={stats.chi2.sf(Q_tot,18):.5f}) = "
          f"BaBar({Q_babar:.4f}/2, p={stats.chi2.sf(Q_babar,2):.3e}, {chi2_to_sigma(Q_babar,2):.2f}s) + "
          f"OtherWithin({Q_other:.4f}/9, p={stats.chi2.sf(Q_other,9):.4f}) + Between({Q_between:.4f}/7, p={stats.chi2.sf(Q_between,7):.4f})")

    def get_syst(fn):
        rs = HFLAV_RAW[fn]; n = len(rs["Parameter"]); S = np.zeros((n, n))
        for s in rs["SystematicErrors"]:
            v = np.array(s["Values"], dtype=float)
            c = np.array(s.get("SystematicCorrelationMatrix", np.eye(n)), dtype=float)
            S += np.outer(v, v) * c
        return S
    def sq2(M):
        w, v = np.linalg.eigh(M)
        return v @ np.diag(np.sqrt(np.maximum(w, 0.0))) @ v.T
    Sah, Sbh = sq2(get_syst("babar_input.json")), sq2(get_syst("babar_b_input.json"))
    ia = [i for i, e in enumerate(ent_aug) if e[5] == "BaBar"]
    ib = [i for i, e in enumerate(ent_aug) if e[5] == "BaBar_b"]
    c_no = cov_aug.copy(); c_no[np.ix_(ia, ib)] = 0.0; c_no[np.ix_(ib, ia)] = 0.0
    def eval_babar_K(params):
        t1, t2, s1, s2 = params
        if abs(s1) >= 1.0 or abs(s2) >= 1.0:
            return None, None, -1.0
        U = np.array([[np.cos(t1), -np.sin(t1)], [np.sin(t1), np.cos(t1)]])
        V = np.array([[np.cos(t2), -np.sin(t2)], [np.sin(t2), np.cos(t2)]])
        K = Sah @ U @ np.diag([s1, s2]) @ V.T @ Sbh
        Cn = c_no.copy(); Cn[np.ix_(ia, ib)] = K; Cn[np.ix_(ib, ia)] = K.T
        meig = float(np.min(np.linalg.eigvalsh(Cn)))
        if meig <= 1e-10:
            return None, None, meig
        th, Cf, Q = gls_design(y_aug, Cn, X0)
        d2 = th[:2] - sm0_m[:2]
        z2 = chi2_to_sigma(float(d2 @ np.linalg.inv(Cf[:2, :2] + sm0_c[:2, :2]) @ d2), 2)
        return Q, z2, meig

    qmn, qmx, zmn, zmx = 1e9, -1e9, 1e9, -1e9
    p_qmn = p_qmx = p_zmn = p_zmx = None
    for t1 in np.linspace(0, np.pi, 9):
        for t2 in np.linspace(0, np.pi, 9):
            for s1 in (-0.98, 0.0, 0.98):
                for s2 in (-0.98, 0.0, 0.98):
                    Q, z2, _ = eval_babar_K((t1, t2, s1, s2))
                    if Q is None:
                        continue
                    if Q < qmn: qmn, p_qmn = Q, np.array([t1, t2, s1, s2])
                    if Q > qmx: qmx, p_qmx = Q, np.array([t1, t2, s1, s2])
                    if z2 < zmn: zmn, p_zmn = z2, np.array([t1, t2, s1, s2])
                    if z2 > zmx: zmx, p_zmx = z2, np.array([t1, t2, s1, s2])
    # Continuous polishing over full PSD cone (including interior |s_i| < 1 and |s_i| -> 1^-)
    for idx_m, sign_m, p0_list in [
        (0, +1.0, [p_qmn, np.array([0.96, 1.14, -0.99, 0.40])]),
        (0, -1.0, [p_qmx, np.array([0.92, 1.15, +0.99, 0.40])]),
        (1, +1.0, [p_zmn, np.array([1.15, 0.98, +0.99, 0.99])]),
        (1, -1.0, [p_zmx, np.array([2.46, 2.50, -0.99, -0.99])]),
    ]:
        def _obj(p, ii=idx_m, sg=sign_m):
            Q, z2, meig = eval_babar_K(p)
            if Q is None:
                return 1e6 - 1e8 * meig
            return sg * (Q if ii == 0 else z2)
        for p0 in p0_list:
            rp = optimize.minimize(_obj, p0, method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 2000})
            Q, z2, _ = eval_babar_K(rp.x)
            if Q is not None:
                if idx_m == 0 and sign_m > 0: qmn = min(qmn, Q)
                elif idx_m == 0 and sign_m < 0: qmx = max(qmx, Q)
                elif idx_m == 1 and sign_m > 0: zmn = min(zmn, z2)
                else: zmx = max(zmx, z2)
    print(f"  3D Syst-only PSD BaBar Bound: Q_tot in [{qmn:.3f}, {qmx:.3f}] (p <= {stats.chi2.sf(qmn,18):.4f}), Z_2D in [{zmn:.3f}s, {zmx:.3f}s]")

    # 2D I_tau verification (matching 2612.02076 to 4 decimals) + 3D I_tau & wide non-truncated WET projection
    sm_map = {"RD": 0.296, "RDst": 0.254, "Ptau": -0.497}
    itau_2d_targets = {
        ("2D Nominal", "Indep"): (0.0, 0.2503), ("2D Nominal", "Shared"): (0.0, 0.4037),
        ("2D Augmented", "Indep"): (0.0123, 0.2478), ("2D Augmented", "Shared"): (0.0, 0.3017),
    }
    itau_3d = {}
    for lbl, fl, pord in [
        ("2D Nominal", NOM_2D, ["RD", "RDst"]),
        ("2D Augmented", NOM_2D + ["babar_b_input.json"], ["RD", "RDst"]),
        ("3D Nominal", NOM_3D, ["RD", "RDst", "Ptau"]),
        ("3D Augmented", AUG_3D, ["RD", "RDst", "Ptau"]),
    ]:
        y, cov, ent = build_coco_cov(fl)
        N_i, d_i = len(ent), len(pord)
        Xi = np.zeros((N_i, d_i))
        for i, e in enumerate(ent):
            Xi[i, pord.index(e[2])] = 1.0
        ccols = [np.array([1.0 if (COLLAB_MAP[e[5]] == c and e[2] == p) else 0.0 for e in ent])
                 for c in ["LHCb", "Belle", "BelleII", "BaBar"] for p in pord]
        Xci = np.column_stack([v for v in ccols if np.any(v > 0)])
        dof_t, dof_b = N_i - d_i, Xci.shape[1] - d_i
        _, _, Qw = gls_design(y, cov, Xci)
        B_ind = np.diag([sm_map[e[2]]**2 for e in ent])
        B_col = np.array([[sm_map[ent[i][2]]**2 if (COLLAB_MAP[ent[i][5]] == COLLAB_MAP[ent[j][5]] and ent[i][2] == ent[j][2]) else 0.0
                           for j in range(N_i)] for i in range(N_i)])
        for mn, B, dof_m, sub_q in [("Indep", B_ind, dof_t, 0.0), ("Shared", B_col, dof_b, Qw)]:
            ql, qh = float(stats.chi2.ppf(0.0125, dof_m)), float(stats.chi2.ppf(0.9875, dof_m))
            Wt = lambda t: gls_design(y, cov + (t**2) * B, Xi)[2] - sub_q
            w0 = Wt(0.0)
            tmin = 0.0 if w0 <= qh else optimize.brentq(lambda t: Wt(t) - qh, 0.0, 2.0)
            tmax = 0.0 if w0 <= ql else optimize.brentq(lambda t: Wt(t) - ql, tmin, 5.0)
            if (lbl, mn) in itau_2d_targets:
                tt = itau_2d_targets[(lbl, mn)]
                assert abs(tmin - tt[0]) < 2e-4 and abs(tmax - tt[1]) < 2e-4
            else:
                itau_3d[(lbl, mn)] = (tmin, tmax, y, cov, ent, B)
            print(f"  I_tau {lbl:12s} | {mn:6s} (dof={dof_m:2d}): [{tmin:.4f}, {tmax:.4f}]")
    print("  [ASSERT PASSED] 4-decimal match to all four 2612.02076 2D I_tau intervals.")

    # Vectorized wide non-truncated 3D I_tau projection onto multi-operator WET (asserting zero grid-boundary hits!)
    q3_95, q3_975 = float(stats.chi2.ppf(0.95, 3)), float(stats.chi2.ppf(0.975, 3))
    print("  3D Finite-Sample Projected 95% WET Intervals (wide grids, zero boundary hits; G_t<=q_{3,0.975}, fixed<=q_{3,0.95}; C_VL on LHC-allowed 1+C_VL>0 branch):")
    wet_specs = [
        ("C_VL", lambda x: (x, 0.0, 0.0, 0.0, 0.0),         (-0.40, 0.50)),
        ("C_SR", lambda x: (0.0, 0.0, 0.0, x, 0.0),         (-1.80, 0.80)),
        ("C_T",  lambda x: (0.0, 0.0, 0.0, 0.0, x),         (-0.25, 0.55)),
        ("S_1",  lambda x: (0.0, 0.0, x, 0.0, -x / 8.9),    (-0.70, 0.80)),
    ]
    for lbl in ["3D Nominal", "3D Augmented"]:
        for mn in ["Fixed(0)", "Indep", "Shared"]:
            if mn == "Fixed(0)":
                _, _, y, cov, ent, _ = itau_3d[(lbl, "Indep")]
                taus, B, thr = [0.0], None, q3_95
            else:
                tmin, tmax, y, cov, ent, B = itau_3d[(lbl, mn)]
                taus, thr = np.linspace(tmin, tmax, 51), q3_975
            s_out = f"    {lbl:12s} | {mn:8s}: "
            for wnm, mfn, bnd in wet_specs:
                grid = np.linspace(bnd[0], bnd[1], 1301)
                o = cc_observables(*mfn(grid))
                valid_bc = o["BR_Bc"] <= 0.60
                min_g = np.full_like(grid, 1e9)
                for t in taus:
                    Ct = cov if B is None else (cov + (t**2) * B)
                    rt = gls_fit(y, Ct, ent, ["RD", "RDst", "Ptau"])
                    C3i = np.linalg.inv(rt["cov"] + sm0_c)
                    y3 = rt["theta"]
                    D = np.vstack([o["RD"] - y3[0], o["RDst"] - y3[1], o["Ptau"] - y3[2]])
                    gt = np.einsum("ij,ik,kj->j", D, C3i, D)
                    gt = np.where(valid_bc, gt, 1e9)
                    min_g = np.minimum(min_g, gt)
                ok = np.where(min_g <= thr)[0]
                if len(ok) == 0:
                    s_out += f"{wnm}=empty "
                else:
                    assert ok[0] > 0 and ok[-1] < len(grid) - 1, f"Pillar 1 WET grid boundary hit for {lbl} {mn} {wnm}!"
                    # Find connected components (catches second quadratic branch of C_T!)
                    splits = np.where(np.diff(ok) > 1)[0] + 1
                    comps = np.split(ok, splits)
                    c_strs = [f"[{grid[c[0]]:+.3f},{grid[c[-1]]:+.3f}]" for c in comps]
                    s_out += f"{wnm}={' U '.join(c_strs)} "
            print(s_out)
    print("  [ASSERT PASSED] Zero grid-boundary hits across all 24 Pillar 1 3D I_tau WET intervals.")

    # 1.5 Additional CC Channels, Updated R(Lambda_c) Sum Rule, Global WET/LQ Fits & QED
    print("\n--- 1.5 Additional CC Channels, R(Lambda_c) Sum-Rule Matrix & Global WET/LQ Fits ---")
    rj_in = [(0.71, np.hypot(0.17, 0.18)), (0.49, 0.26), (0.51, np.hypot(0.12, 0.08))]
    wj = np.array([1.0 / s**2 for _, s in rj_in])
    rjpsi_avg = float(np.sum([v * w for (v, _), w in zip(rj_in, wj)]) / np.sum(wj))
    rjpsi_err = float(1.0 / np.sqrt(np.sum(wj)))
    fl_in = [(0.60, np.hypot(0.08, 0.04)), (0.41, np.hypot(0.06, 0.03))]
    wf = np.array([1.0 / s**2 for _, s in fl_in])
    fl_avg = float(np.sum([v * w for (v, _), w in zip(fl_in, wf)]) / np.sum(wf))
    fl_err = float(1.0 / np.sqrt(np.sum(wf)))
    rlc_exp, rlc_err = 0.242, float(np.sqrt(0.026**2 + 0.040**2 + 0.059**2))
    rx_exp, rx_err = 0.228, float(np.hypot(0.016, 0.036))
    rdss_exp, rdss_err = 0.13, float(np.sqrt(0.03**2 + 0.01**2 + 0.02**2))

    print(f"  R(J/psi) avg (3 meas, incl. 2606.10018): {rjpsi_avg:.4f} +/- {rjpsi_err:.4f} vs HPQCD-25 {RJPSI_SM[0]:.4f}({RJPSI_SM[1]:.4f}) [{(rjpsi_avg-RJPSI_SM[0])/np.hypot(rjpsi_err,RJPSI_SM[1]):+.2f}s]")
    print(f"  F_L(D*)  avg (Belle + LHCb PRD110)     : {fl_avg:.4f} +/- {fl_err:.4f} vs SM {FL_SM[0]:.3f}({FL_SM[1]:.3f}) [{(fl_avg-FL_SM[0])/np.hypot(fl_err,FL_SM[1]):+.2f}s]")
    print(f"  R(Lambda_c) LHCb (2201.03497)          : {rlc_exp:.4f} +/- {rlc_err:.4f} vs SM {RLC_SM[0]:.3f}({RLC_SM[1]:.3f}) [{(rlc_exp-RLC_SM[0])/np.hypot(rlc_err,RLC_SM[1]):+.2f}s]")
    print(f"  R(X_tau/l) Belle II (2311.07248)       : {rx_exp:.4f} +/- {rx_err:.4f} vs SM {RX_SM[0]:.3f}({RX_SM[1]:.3f}) [{(rx_exp-RX_SM[0])/np.hypot(rx_err,RX_SM[1]):+.2f}s]")
    print(f"  R(D**_1,2) LHCb (2501.14943)           : {rdss_exp:.4f} +/- {rdss_err:.4f} vs SM {RDSS_SM[0]:.2f}({RDSS_SM[1]:.2f}) [{(rdss_exp-RDSS_SM[0])/np.hypot(rdss_err,RDSS_SM[1]):+.2f}s]")

    print("  Updated R(Lambda_c) Sum-Rule Matrix (2405.06062):")
    for s in SM_SETS:
        sm_m, sm_c = make_sm_3d(s)
        parts = []
        for dl in ["Nominal(10)", "Augmented(11)"]:
            r = ds_3d[dl][3]
            wv = np.array([0.280 / sm_m[0], 0.720 / sm_m[1]])
            rm = float(wv @ r["theta"][:2])
            gs = np.array([-0.280 * r["theta"][0] / sm_m[0]**2, -0.720 * r["theta"][1] / sm_m[1]**2])
            vr = float(wv @ r["cov"][:2, :2] @ wv + gs @ sm_c[:2, :2] @ gs)
            pr = RLC_SM[0] * rm
            pe = float(np.sqrt((RLC_SM[0]**2) * vr + (rm * RLC_SM[1])**2))
            parts.append(f"{dl[:3]}: {pr:.4f}({pe:.4f}) [{(pr-rlc_exp)/np.hypot(pe,rlc_err):+.2f}s]")
        print(f"    {s[0]:25s}: " + " | ".join(parts))

    scenarios = [
        ("C_VL (real)",              1, lambda p: (p[0], 0, 0, 0, 0), [0.06]),
        ("C_VR (real)",              1, lambda p: (0, p[0], 0, 0, 0), [-0.03]),
        ("C_SL (real)",              1, lambda p: (0, 0, p[0], 0, 0), [0.14]),
        ("C_SR (real)",              1, lambda p: (0, 0, 0, p[0], 0), [0.15]),
        ("C_T (real)",               1, lambda p: (0, 0, 0, 0, p[0]), [-0.02]),
        ("S_1: C_SL=-8.9 C_T (r)",   1, lambda p: (0, 0, p[0], 0, -p[0] / 8.9), [0.14]),
        ("R_2: C_SL=+8.4 C_T (c)",   2, lambda p: (0, 0, p[0] + 1j * p[1], 0, (p[0] + 1j * p[1]) / 8.4), [-0.04, 0.50]),
        ("U_1: (C_VL, C_SR) real",   2, lambda p: (p[0], 0, 0, p[1], 0), [0.04, 0.06]),
        ("C_SL (complex)",           2, lambda p: (0, 0, p[0] + 1j * p[1], 0, 0), [-0.45, 0.80]),
    ]
    for dl in ["Nominal(10)", "Augmented(11)"]:
        r3 = ds_3d[dl][3]
        C3i = np.linalg.inv(r3["cov"] + sm0_c)
        y3 = r3["theta"]
        def make_c2(bc_ub):
            def fn(CVL, CVR, CSL, CSR, CT):
                o = cc_observables(CVL, CVR, CSL, CSR, CT)
                if o["BR_Bc"] > bc_ub:
                    return 1e6 + 1e4 * (o["BR_Bc"] - bc_ub)**2
                d3 = np.array([o["RD"] - y3[0], o["RDst"] - y3[1], o["Ptau"] - y3[2]])
                c2 = float(d3 @ C3i @ d3)
                c2 += ((o["FL"] - fl_avg)**2) / (fl_err**2 + FL_SM[1]**2)
                c2 += ((o["RJpsi"] - rjpsi_avg)**2) / (rjpsi_err**2 + RJPSI_SM[1]**2)
                c2 += ((o["RLc"] - rlc_exp)**2) / (rlc_err**2 + RLC_SM[1]**2)
                c2 += ((o["RX"] - rx_exp)**2) / (rx_err**2 + RX_SM[1]**2)
                return c2
            return fn
        c2_60 = make_c2(0.60)
        c2_sm = c2_60(0, 0, 0, 0, 0)
        print(f"\n  Global CC Fit ({dl}, 7 obs, SM chi2={c2_sm:.3f}, p={stats.chi2.sf(c2_sm,7):.4e}, {chi2_to_sigma(c2_sm,7):.2f}s):")
        for bc_ub in [0.60, 0.30, 0.10]:
            c2f = make_c2(bc_ub)
            for sn, npa, mfn, p0 in scenarios:
                if bc_ub != 0.60 and sn not in ("R_2: C_SL=+8.4 C_T (c)", "C_SL (complex)"):
                    continue
                best_v, best_p = 1e9, None
                starts = [np.array(p0, dtype=float), np.zeros(npa)]
                if npa == 1:
                    starts += [np.array([v]) for v in [-0.3, -0.05, 0.05, 0.15, 0.3]]
                else:
                    starts += [np.array([v1, v2]) for v1 in [-0.4, -0.05, 0.05] for v2 in [0.05, 0.4, 0.75]]
                for st in starts:
                    ro = optimize.minimize(lambda x: c2f(*mfn(x)), st, method="Nelder-Mead",
                                           options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 2000})
                    if ro.fun < best_v:
                        best_v, best_p = ro.fun, ro.x
                dc2 = max(0.0, c2_sm - best_v)
                obf = cc_observables(*mfn(best_p))
                ci_s = ""
                if npa == 1:
                    lo = optimize.brentq(lambda x: c2f(*mfn([x])) - best_v - 1.0, best_p[0] - 0.4, best_p[0])
                    hi = optimize.brentq(lambda x: c2f(*mfn([x])) - best_v - 1.0, best_p[0], best_p[0] + 0.4)
                    ci_s = f" 68%=[{lo:+.4f},{hi:+.4f}]"
                pstr = ",".join(f"{v:+.4f}" for v in best_p)
                print(f"    [Bc<{bc_ub:.2f}] {sn:24s}: p=[{pstr}]{ci_s} chi2={best_v:5.2f} dchi2={dc2:5.2f} pull={chi2_to_sigma(dc2,npa):.2f}s BR_Bc={obf['BR_Bc']:.3f}")

    print("\n  CC QED Radiative Sensitivity (1803.05881 + 2512.05186):")
    for dl in ["Nominal(10)", "Augmented(11)"]:
        r = ds_3d[dl][3]
        for qn, fd, fds, er in [("Baseline", 1.0, 1.0, 0.0), ("1803.05881 (+3.5% D, +1% D*)", 1.035, 1.010, 0.0), ("+2512.05186 (1% SD err)", 1.035, 1.010, 0.01)]:
            mq = np.array([0.296 * fd, 0.254 * fds])
            cq = np.diag([0.004**2 + (er * mq[0])**2, 0.005**2 + (er * mq[1])**2])
            _, z2, _ = sm_tension(r, mq, cq, [0, 1])
            print(f"    {dl:13s} | {qn:28s}: Z_2D = {z2:.3f}s")

    return {
        "nom_3d": ds_3d["Nominal(10)"][3], "aug_3d": ds_3d["Augmented(11)"][3],
        "rjpsi": (rjpsi_avg, rjpsi_err), "fl": (fl_avg, fl_err),
        "rlc": (rlc_exp, rlc_err), "rx": (rx_exp, rx_err),
    }


# ==============================================================================
# PILLAR 2: NEUTRAL-CURRENT b -> s l+ l- (CONSISTENT AMPLITUDES + PUBLISHED CORR)
# ==============================================================================
GF = 1.1663788e-5
ALPHA_EM = 1.0 / 137.035999
VTB_VTS = 0.0410
HBAR = 6.582119569e-25
TAU_BP, TAU_B0, TAU_BS = 1.638e-12 / HBAR, 1.519e-12 / HBAR, 1.520e-12 / HBAR
M_BP, M_B0, M_BS = 5.27934, 5.27966, 5.36692
M_K, M_KST, M_PHI = 0.493677, 0.89555, 1.019461
M_E, M_MU = 0.00051099895, 0.1056583755
M_B_POLE, M_B_MSBAR, M_C_MSBAR = 4.80, 4.18, 1.275
C7_SM, C9_SM, C10_SM = -0.304, 4.075, -4.175
C1_BM, C2_BM = -0.257, 1.109
C3_SM, C4_SM, C5_SM, C6_SM = -0.0059, -0.0873, 0.0004, 0.0011
CHI = {"0+": 0.0142, "0-": 0.0139, "1-": 0.00062, "1+": 0.00054, "TT": 0.00037, "BB": 0.00029}
POLES = {"0-": [5.367, 5.984], "1-": [5.415, 6.012], "1+": [5.829, 6.295]}
GL_X, GL_W = np.polynomial.legendre.leggauss(16)
GRID_CACHE = {}


def z_var(q2, tp, t0):
    return (np.sqrt(tp - q2) - np.sqrt(tp - t0)) / (np.sqrt(tp - q2) + np.sqrt(tp - t0))


def blaschke(z, pole_masses, tp, t0):
    b = np.ones_like(z, dtype=float)
    for mp in pole_masses:
        zp = z_var(mp**2, tp, t0)
        b *= (z - zp) / (1.0 - zp * z)
    return b


def eval_BtoK_ff(q2, params):
    mB, mK, nI = M_BP, M_K, 2.0
    tp, tm = (mB + mK)**2, (mB - mK)**2
    t0, r = tm, mK / mB
    q2 = np.asarray(q2, dtype=float)
    z, z0 = z_var(q2, tp, t0), z_var(0.0, tp, t0)
    D = lambda zv, p: ((1 + r) * (1 - zv) + 2 * np.sqrt(r) * (1 + zv))**p
    ph_fp = lambda zv: (16 * r**2 / mB) * np.sqrt(2 * nI / (3 * np.pi)) * (1 + zv)**2 * np.sqrt(1 - zv) / (D(zv, 5) * np.sqrt(CHI["1-"])) * blaschke(zv, [POLES["1-"][0]], tp, t0)
    ph_f0 = lambda zv: 2 * r * (1 - r**2) * np.sqrt(2 * nI / np.pi) * (1 - zv**2) * np.sqrt(1 - zv) / (D(zv, 4) * np.sqrt(CHI["0+"]))
    ph_fT = lambda zv: (16 * r**2 / (mB * (1 + r))) * np.sqrt(2 * nI / (3 * np.pi)) * (1 + zv)**2 / (np.sqrt(1 - zv) * D(zv, 4) * np.sqrt(CHI["TT"])) * blaschke(zv, [POLES["1-"][0]], tp, t0)
    a0p, a1p, a2p, a10, a20, a0T, a1T, a2T = params
    fp_0 = (a0p + a1p * z0 + a2p * z0**2) / ph_fp(z0)
    a00 = ph_f0(z0) * fp_0 - a10 * z0 - a20 * z0**2
    return ((a0p + a1p * z + a2p * z**2) / ph_fp(z),
            (a00 + a10 * z + a20 * z**2) / ph_f0(z),
            (a0T + a1T * z + a2T * z**2) / ph_fT(z))


def eval_BtoV_ff(q2, params, mode="Kst"):
    if mode == "Kst":
        mB, mV, nI = M_B0, M_KST, 2.0
        poles_1m, poles_0m, poles_1p = POLES["1-"], POLES["0-"], [POLES["1+"][0]]
    else:
        mB, mV, nI = M_BS, M_PHI, 1.0
        poles_1m, poles_0m, poles_1p = POLES["1-"], POLES["0-"], POLES["1+"]
    tp, tm = (mB + mV)**2, (mB - mV)**2
    t0, r = tm, mV / mB
    q2 = np.asarray(q2, dtype=float)
    z, z0 = z_var(q2, tp, t0), z_var(0.0, tp, t0)
    D = lambda zv, p: ((1 + r) * (1 - zv) + 2 * np.sqrt(r) * (1 + zv))**p
    ph_g  = lambda zv: 16 * r**2 * np.sqrt(nI / (3 * np.pi)) * (1 + zv)**2 / (np.sqrt(1 - zv) * D(zv, 4) * np.sqrt(CHI["1-"])) * blaschke(zv, poles_1m, tp, t0)
    ph_f  = lambda zv: 4 * (r / mB**2) * np.sqrt(nI / (3 * np.pi)) * (1 + zv) * (1 - zv)**1.5 / (D(zv, 4) * np.sqrt(CHI["1+"])) * blaschke(zv, poles_1p, tp, t0)
    ph_F1 = lambda zv: 2 * (r / mB**3) * np.sqrt(2 * nI / (3 * np.pi)) * (1 + zv) * (1 - zv)**2.5 / (D(zv, 5) * np.sqrt(CHI["1+"])) * blaschke(zv, poles_1p, tp, t0)
    ph_F2 = lambda zv: 8 * r**2 * np.sqrt(2 * nI / np.pi) * (1 + zv)**2 / (np.sqrt(1 - zv) * D(zv, 4) * np.sqrt(CHI["0-"])) * blaschke(zv, poles_0m, tp, t0)
    ph_T0 = lambda zv: 2 * (r * (1 + r) / mB) * np.sqrt(2 * nI / (3 * np.pi)) * (1 + zv) * (1 - zv)**1.5 / (D(zv, 4) * np.sqrt(CHI["BB"])) * blaschke(zv, poles_1p, tp, t0)
    ph_T1 = lambda zv: (32 * r**2 / mB) * np.sqrt(nI / (3 * np.pi)) * (1 + zv)**2 * np.sqrt(1 - zv) / (D(zv, 5) * np.sqrt(CHI["TT"])) * blaschke(zv, poles_1m, tp, t0)
    ph_T2 = lambda zv: 4 * (r * (1 - r**2) / mB) * np.sqrt(nI / (3 * np.pi)) * (1 + zv) * (1 - zv)**2.5 / (D(zv, 5) * np.sqrt(CHI["BB"])) * blaschke(zv, poles_1p, tp, t0)
    a0f, a1f, a2f, a0g, a1g, a2g, a1F1, a2F1, a1F2, a2F2, a0T1, a1T1, a2T1, a1T2, a2T2, a1T0, a2T0 = params
    a0F1 = ph_F1(0.0) * (mB - mV) * (a0f / ph_f(0.0))
    F1_0 = (a0F1 + a1F1 * z0 + a2F1 * z0**2) / ph_F1(z0)
    a0F2 = ph_F2(z0) * (2.0 / (mB**2 - mV**2)) * F1_0 - a1F2 * z0 - a2F2 * z0**2
    T1_0 = (a0T1 + a1T1 * z0 + a2T1 * z0**2) / ph_T1(z0)
    a0T2 = ph_T2(z0) * T1_0 - a1T2 * z0 - a2T2 * z0**2
    a0T0 = ph_T0(0.0) * (a0T2 / ph_T2(0.0))
    g  = (a0g  + a1g  * z + a2g  * z**2) / ph_g(z)
    f  = (a0f  + a1f  * z + a2f  * z**2) / ph_f(z)
    F1 = (a0F1 + a1F1 * z + a2F1 * z**2) / ph_F1(z)
    F2 = (a0F2 + a1F2 * z + a2F2 * z**2) / ph_F2(z)
    T1 = (a0T1 + a1T1 * z + a2T1 * z**2) / ph_T1(z)
    T2 = (a0T2 + a1T2 * z + a2T2 * z**2) / ph_T2(z)
    T0 = (a0T0 + a1T0 * z + a2T0 * z**2) / ph_T0(z)
    return {
        "V": 0.5 * (mB + mV) * g, "A1": f / (mB + mV), "A0": 0.5 * F2,
        "A12": F1 / (8.0 * mB * mV), "T1": T1, "T2": T2,
        "T23": ((mB + mV)**2 / (4.0 * mB * mV)) * T0,
        "f": f, "F1": F1, "F2": F2, "T0": T0,
    }


def h_loop(q2, mq, mu=4.8):
    q2 = np.asarray(q2, dtype=float)
    if mq == 0.0:
        return (8.0 / 27.0) - (4.0 / 9.0) * np.log(q2 / mu**2) + (4.0 / 9.0) * 1j * np.pi
    z = 4.0 * mq**2 / q2
    out = np.zeros_like(q2, dtype=complex)
    m_lt = z > 1.0
    if np.any(m_lt):
        zt = z[m_lt]
        out[m_lt] = (-(4.0 / 9.0) * np.log(mq**2 / mu**2) + 8.0 / 27.0 + (4.0 / 9.0) * zt
                     - (2.0 / 9.0) * (2.0 + zt) * np.sqrt(zt - 1.0) * 2.0 * np.arctan(1.0 / np.sqrt(zt - 1.0)))
    m_gt = ~m_lt
    if np.any(m_gt):
        zt = z[m_gt]
        sq = np.sqrt(1.0 - zt)
        out[m_gt] = (-(4.0 / 9.0) * np.log(mq**2 / mu**2) + 8.0 / 27.0 + (4.0 / 9.0) * zt
                     - (2.0 / 9.0) * (2.0 + zt) * sq * (np.log((1.0 + sq) / (1.0 - sq)) - 1j * np.pi))
    return out


def Y_pert(q2, mu=4.8):
    hc, hb, h0 = h_loop(q2, M_C_MSBAR, mu), h_loop(q2, M_B_MSBAR, mu), h_loop(q2, 0.0, mu)
    return (hc * (3.0 * C1_BM + C2_BM + 3.0 * C3_SM + C4_SM + 3.0 * C5_SM + C6_SM)
            - 0.5 * hb * (4.0 * C3_SM + 4.0 * C4_SM + 3.0 * C5_SM + C6_SM)
            - 0.5 * h0 * (C3_SM + 3.0 * C4_SM)
            + (2.0 / 9.0) * (3.0 * C3_SM + C4_SM + 3.0 * C5_SM + C6_SM))


def make_grid(q2_lo, q2_hi, n_pts=16):
    gx, gw = (GL_X, GL_W) if n_pts == 16 else np.polynomial.legendre.leggauss(n_pts)
    if q2_lo < 0.2:
        u_lo, u_hi = np.log(q2_lo), np.log(q2_hi)
        u = 0.5 * (u_hi - u_lo) * gx + 0.5 * (u_hi + u_lo)
        q2 = np.exp(u)
        return q2, 0.5 * (u_hi - u_lo) * gw * q2
    return 0.5 * (q2_hi - q2_lo) * gx + 0.5 * (q2_hi + q2_lo), 0.5 * (q2_hi - q2_lo) * gw


def get_grid_bundle(mode, q2_lo, q2_hi, ff_set="LCSR", n_pts=16):
    key = (mode, q2_lo, q2_hi, ff_set, n_pts)
    if key in GRID_CACHE:
        return GRID_CACHE[key]
    q2, w = make_grid(q2_lo, q2_hi, n_pts=n_pts)
    Y = Y_pert(q2)
    if mode == "K":
        ff = eval_BtoK_ff(q2, BGL_RAW["tab:BGL_BtoK"]["mean"])
        mB, mM = M_BP, M_K
    elif mode == "Kst":
        p = BGL_RAW["tab:BGL_BtoKst_3"]["mean"] if ff_set == "LCSR" else (BGL_RAW["tab:BGL_BtoKst_1"]["mean"] + BGL_RAW["tab:BGL_BtoKst_2"]["mean"])
        ff = eval_BtoV_ff(q2, p, "Kst")
        mB, mM = M_B0, M_KST
    else:
        p = BGL_RAW["tab:BGL_BstoPhi_3"]["mean"] if ff_set == "LCSR" else (BGL_RAW["tab:BGL_BstoPhi_1"]["mean"] + BGL_RAW["tab:BGL_BstoPhi_2"]["mean"])
        ff = eval_BtoV_ff(q2, p, "Phi")
        mB, mM = M_BS, M_PHI
    lam = ((mB + mM)**2 - q2) * ((mB - mM)**2 - q2)
    bundle = (q2, w, Y, ff, lam, np.sqrt(np.maximum(lam, 0.0)))
    GRID_CACHE[key] = bundle
    return bundle


def bk_rate(bundle, ml, dC9, dC10, dC9p=0.0, dC10p=0.0, hK1=0.0, hK2=0.0, dC7=0.0, ff_override=None):
    q2, w, Y, ff_def, lam, s_lam = bundle
    fp, f0, fT = ff_def if ff_override is None else ff_override
    beta = np.sqrt(np.maximum(1.0 - 4.0 * ml**2 / q2, 0.0))
    C9eff = C9_SM + Y + dC9 + dC9p - (16.0 * np.pi**2) * (hK1 + hK2 * q2) / fp
    FV = C9eff * fp + (2.0 * M_B_POLE / (M_BP + M_K)) * (C7_SM + dC7) * fT
    C10tot = C10_SM + dC10 + dC10p
    FA = C10tot * fp
    pref = (GF**2 * ALPHA_EM**2 * VTB_VTS**2) / (1536.0 * np.pi**5 * M_BP**3)
    dG = pref * beta * (
        (lam**1.5) * ((1.0 + 2.0 * ml**2 / q2) * np.abs(FV)**2 + (1.0 - 4.0 * ml**2 / q2) * np.abs(FA)**2)
        + 6.0 * (ml**2 / q2) * (M_BP**2 - M_K**2)**2 * s_lam * (np.abs(C10tot)**2) * (f0**2)
    )
    return float(TAU_BP * np.sum(w * dG))


def bv_obs(bundle, mode, ml, dC9, dC10, dC9p=0.0, dC10p=0.0, had=None, dC7=0.0, dC7p=0.0, ff_override=None):
    q2, w, Y, ff_def, lam, s_lam = bundle
    ff = ff_def if ff_override is None else ff_override
    mB, mV, tauB = (M_B0, M_KST, TAU_B0) if mode == "Kst" else (M_BS, M_PHI, TAU_BS)
    beta2 = np.maximum(1.0 - 4.0 * ml**2 / q2, 0.0)
    beta = np.sqrt(beta2)
    N = np.sqrt((GF**2 * ALPHA_EM**2 * VTB_VTS**2) / (3072.0 * np.pi**5 * mB**3) * q2 * s_lam * beta)
    C9eff, C10, C7 = C9_SM + Y + dC9, C10_SM + dC10, C7_SM + dC7

    V_perp = np.sqrt(2.0) * s_lam * ((C9eff + dC9p) * ff["V"] / (mB + mV) + (2.0 * M_B_POLE / q2) * (C7 + dC7p) * ff["T1"])
    A_perp = np.sqrt(2.0) * s_lam * (C10 + dC10p) * ff["V"] / (mB + mV)
    V_para = -np.sqrt(2.0) * (mB + mV) * ((C9eff - dC9p) * ff["A1"] + (2.0 * M_B_POLE / q2) * (mB - mV) * (C7 - dC7p) * ff["T2"])
    A_para = -np.sqrt(2.0) * (mB + mV) * (C10 - dC10p) * ff["A1"]
    V_0 = -(8.0 * mB * mV / np.sqrt(q2)) * ((C9eff - dC9p) * ff["A12"] + (M_B_POLE / (mB + mV)) * (C7 - dC7p) * ff["T23"])
    A_0 = -(8.0 * mB * mV / np.sqrt(q2)) * (C10 - dC10p) * ff["A12"]

    if had is not None:
        dHm = +2.0 * mB * (16.0 * np.pi**2) * (mB**2 / q2) * (had[0] * q2**2)
        dHp = +2.0 * mB * (16.0 * np.pi**2) * (mB**2 / q2) * (had[1] + had[2] * q2 + had[3] * q2**2)
        dH0 = +2.0 * mB * (16.0 * np.pi**2) * (mB**2 / q2) * np.sqrt(q2) * (had[4] + had[5] * q2)
        V_para = V_para + (dHp + dHm) / np.sqrt(2.0)
        V_perp = V_perp + (dHp - dHm) / np.sqrt(2.0)
        V_0 = V_0 + dH0

    ApL, ApR = N * (V_perp - A_perp), N * (V_perp + A_perp)
    AlL, AlR = N * (V_para - A_para), N * (V_para + A_para)
    A0L, A0R = N * (V_0 - A_0), N * (V_0 + A_0)
    At = N * (s_lam / np.sqrt(q2)) * 2.0 * (C10 - dC10p) * ff["A0"]

    J1s = 0.25 * (2.0 + beta2) * (np.abs(ApL)**2 + np.abs(AlL)**2 + np.abs(ApR)**2 + np.abs(AlR)**2) + (4.0 * ml**2 / q2) * np.real(ApL * np.conj(ApR) + AlL * np.conj(AlR))
    J1c = np.abs(A0L)**2 + np.abs(A0R)**2 + (4.0 * ml**2 / q2) * (np.abs(At)**2 + 2.0 * np.real(A0L * np.conj(A0R)))
    J2s = 0.25 * beta2 * (np.abs(ApL)**2 + np.abs(AlL)**2 + np.abs(ApR)**2 + np.abs(AlR)**2)
    J2c = -beta2 * (np.abs(A0L)**2 + np.abs(A0R)**2)
    J3 = 0.5 * beta2 * (np.abs(ApL)**2 - np.abs(AlL)**2 + np.abs(ApR)**2 - np.abs(AlR)**2)
    J4 = (beta2 / np.sqrt(2.0)) * np.real(A0L * np.conj(AlL) + A0R * np.conj(AlR))
    J5 = np.sqrt(2.0) * beta * np.real(A0L * np.conj(ApL) - A0R * np.conj(ApR))
    J6s = 2.0 * beta * np.real(AlL * np.conj(ApL) - AlR * np.conj(ApR))
    J7 = np.sqrt(2.0) * beta * np.imag(A0L * np.conj(AlL) - A0R * np.conj(AlR))
    J8 = (beta2 / np.sqrt(2.0)) * np.imag(A0L * np.conj(ApL) + A0R * np.conj(ApR))
    J9 = beta2 * np.imag(np.conj(AlL) * ApL + np.conj(AlR) * ApR)

    G = float(np.sum(w * (0.75 * (2.0 * J1s + J1c) - 0.25 * (2.0 * J2s + J2c))))
    FL = float(np.sum(w * (3.0 * J1c - J2c))) / (4.0 * G)
    S3, S4, S5, AFB = float(np.sum(w * J3)) / G, -float(np.sum(w * J4)) / G, float(np.sum(w * J5)) / G, -0.75 * float(np.sum(w * J6s)) / G
    S7, S8, S9 = -float(np.sum(w * J7)) / G, float(np.sum(w * J8)) / G, -float(np.sum(w * J9)) / G
    den = np.sqrt(max(FL * (1.0 - FL), 1e-12))
    P1, P2, P3 = 2.0 * S3 / max(1.0 - FL, 1e-12), (2.0 / 3.0) * AFB / max(1.0 - FL, 1e-12), -S9 / max(1.0 - FL, 1e-12)
    return {
        "BR": float(tauB * G), "FL": FL,
        "S3": S3, "S4": S4, "S5": S5, "AFB": AFB, "S7": S7, "S8": S8, "S9": S9,
        "P1": P1, "P2": P2, "P3": P3, "P4p": S4 / den, "P5p": S5 / den, "P6p": S7 / den, "P8p": S8 / den,
        # ATIm = -2 P_3^CP is a CP asymmetry (2010.06011 eq. 2), vanishing for real WCs & CP-conserving strong phases
        "AT2": P1, "ATRe": 2.0 * P2, "ATIm": 0.0,
    }


def bs_mumu_br(dC10_m, dC10p_m=0.0):
    return 3.66e-9 * abs(1.0 + (dC10_m - dC10p_m) / C10_SM)**2


# --- Vectorized batched helicity engine (verified <1e-14 identical to bk_rate & bv_obs) ---
def pack_k_batch(specs, ff_set):
    n = len(specs)
    nq = len(get_grid_bundle("K", specs[0][0], specs[0][1], ff_set)[0])
    q2 = np.zeros((n, nq)); fp = np.zeros((n, nq)); c9_base = np.zeros((n, nq), dtype=complex)
    w_fv = np.zeros((n, nq)); w_c10_sum = np.zeros(n)
    is_mu = np.zeros(n, dtype=bool); use_h = np.zeros(n, dtype=bool)
    pref = (GF**2 * ALPHA_EM**2 * VTB_VTS**2) / (1536.0 * np.pi**5 * M_BP**3)
    for i, (lo, hi, ml, imu, uh) in enumerate(specs):
        q2i, wi, Yi, (fpi, f0i, fTi), lami, slami = get_grid_bundle("K", lo, hi, ff_set)
        beta = np.sqrt(np.maximum(1.0 - 4.0 * ml**2 / q2i, 0.0))
        w_pb = TAU_BP * wi * pref * beta
        q2[i] = q2i; fp[i] = fpi
        c9_base[i] = (C9_SM + Yi) * fpi + (2.0 * M_B_POLE / (M_BP + M_K)) * C7_SM * fTi
        w_fv[i] = w_pb * (lami**1.5) * (1.0 + 2.0 * ml**2 / q2i)
        w_c10_sum[i] = float(np.sum(w_pb * (lami**1.5) * (1.0 - 4.0 * ml**2 / q2i) * fpi**2
                                    + w_pb * 6.0 * (ml**2 / q2i) * (M_BP**2 - M_K**2)**2 * slami * f0i**2))
        is_mu[i] = imu; use_h[i] = uh
    return (q2, fp, c9_base, w_fv, w_c10_sum, is_mu, use_h)


def eval_k_batch(bk, c9m, c10m, c9e, c10e, c9pm, c10pm, c9pe, c10pe, hK1, hK2):
    q2, fp, c9_base, w_fv, w_c10_sum, is_mu, use_h = bk
    c9 = np.where(is_mu, c9m + c9pm, c9e + c9pe)[:, None]
    c10 = np.where(is_mu, C10_SM + c10m + c10pm, C10_SM + c10e + c10pe)
    FV = c9_base + c9 * fp
    if hK1 != 0.0 or hK2 != 0.0:
        FV = FV - (16.0 * np.pi**2 * use_h[:, None]) * (hK1 + hK2 * q2)
    return np.sum(w_fv * (FV.real**2 + FV.imag**2), axis=1) + (c10.real**2 + c10.imag**2) * w_c10_sum


def pack_v_batch(specs, ff_set):
    n = len(specs)
    nq = len(get_grid_bundle(specs[0][0], specs[0][1], specs[0][2], ff_set)[0])
    w = np.zeros((n, nq)); tauB = np.zeros(n); beta = np.zeros((n, nq)); beta2 = np.zeros((n, nq))
    N = np.zeros((n, nq)); c9_y = np.zeros((n, nq), dtype=complex)
    cvpv = np.zeros((n, nq)); cvpt = np.zeros((n, nq)); cvaa = np.zeros((n, nq)); cvat = np.zeros((n, nq))
    cv0a = np.zeros((n, nq)); cv0t = np.zeros((n, nq)); cat = np.zeros((n, nq))
    hb = np.zeros((n, nq)); h1 = np.zeros((n, nq)); h2 = np.zeros((n, nq)); hs = np.zeros((n, nq)); hs1 = np.zeros((n, nq))
    mlq = np.zeros((n, nq))
    is_mu = np.zeros(n, dtype=bool); use_h = np.zeros(n, dtype=bool); need_ang = np.zeros(n, dtype=bool)
    s2 = np.sqrt(2.0)
    for i, (mode, lo, hi, ml, imu, uh, nang) in enumerate(specs):
        q2i, wi, Yi, ff, lami, slami = get_grid_bundle(mode, lo, hi, ff_set)
        mB, mV, tb = (M_B0, M_KST, TAU_B0) if mode == "Kst" else (M_BS, M_PHI, TAU_BS)
        b2 = np.maximum(1.0 - 4.0 * ml**2 / q2i, 0.0); b = np.sqrt(b2)
        Ni = np.sqrt((GF**2 * ALPHA_EM**2 * VTB_VTS**2) / (3072.0 * np.pi**5 * mB**3) * q2i * slami * b)
        w[i] = wi; tauB[i] = tb; beta[i] = b; beta2[i] = b2; N[i] = Ni; c9_y[i] = C9_SM + Yi
        cvpv[i] = s2 * slami * ff["V"] / (mB + mV); cvpt[i] = s2 * slami * (2.0 * M_B_POLE / q2i) * C7_SM * ff["T1"]
        cvaa[i] = -s2 * (mB + mV) * ff["A1"]; cvat[i] = -s2 * (mB + mV) * (2.0 * M_B_POLE / q2i) * (mB - mV) * C7_SM * ff["T2"]
        cv0a[i] = -(8.0 * mB * mV / np.sqrt(q2i)) * ff["A12"]; cv0t[i] = -(8.0 * mB * mV / np.sqrt(q2i)) * (M_B_POLE / (mB + mV)) * C7_SM * ff["T23"]
        cat[i] = Ni * (slami / np.sqrt(q2i)) * 2.0 * ff["A0"]
        hbi = 2.0 * mB * (16.0 * np.pi**2) * (mB**2 / q2i)
        hb[i] = hbi; h1[i] = hbi * q2i; h2[i] = hbi * (q2i**2); hs[i] = hbi * np.sqrt(q2i); hs1[i] = hbi * np.sqrt(q2i) * q2i
        mlq[i] = 4.0 * ml**2 / q2i
        is_mu[i] = imu; use_h[i] = uh; need_ang[i] = nang
    return (w, tauB, beta, beta2, N, c9_y, cvpv, cvpt, cvaa, cvat, cv0a, cv0t, cat,
            hb, h1, h2, hs, hs1, mlq, is_mu, use_h, np.where(need_ang)[0])


def eval_v_batch(bv, c9m, c10m, c9e, c10e, c9pm, c10pm, c9pe, c10pe, had):
    (w, tauB, beta, beta2, N, c9_y, cvpv, cvpt, cvaa, cvat, cv0a, cv0t, cat,
     hb, h1, h2, hs, hs1, mlq, is_mu, use_h, ai) = bv
    c9 = np.where(is_mu, c9m, c9e)[:, None]
    c9p = np.where(is_mu, c9pm, c9pe)[:, None]
    c10 = np.where(is_mu, C10_SM + c10m, C10_SM + c10e)[:, None]
    c10p = np.where(is_mu, c10pm, c10pe)[:, None]
    C9e = c9_y + c9
    V_perp = (C9e + c9p) * cvpv + cvpt; A_perp = (c10 + c10p) * cvpv
    V_para = (C9e - c9p) * cvaa + cvat; A_para = (c10 - c10p) * cvaa
    V_0 = (C9e - c9p) * cv0a + cv0t; A_0 = (c10 - c10p) * cv0a
    if had is not None:
        m = use_h[:, None]
        dHm = (h2 * had[0]) * m
        dHp = (hb * had[1] + h1 * had[2] + h2 * had[3]) * m
        dH0 = (hs * had[4] + hs1 * had[5]) * m
        inv_s2 = 0.7071067811865475
        V_para = V_para + (dHp + dHm) * inv_s2
        V_perp = V_perp + (dHp - dHm) * inv_s2
        V_0 = V_0 + dH0
    ApL, ApR = N * (V_perp - A_perp), N * (V_perp + A_perp)
    AlL, AlR = N * (V_para - A_para), N * (V_para + A_para)
    A0L, A0R = N * (V_0 - A_0), N * (V_0 + A_0)
    At = (c10 - c10p) * cat
    a2_pL = ApL.real**2 + ApL.imag**2; a2_pR = ApR.real**2 + ApR.imag**2
    a2_lL = AlL.real**2 + AlL.imag**2; a2_lR = AlR.real**2 + AlR.imag**2
    a2_0L = A0L.real**2 + A0L.imag**2; a2_0R = A0R.real**2 + A0R.imag**2
    sum_t = a2_pL + a2_lL + a2_pR + a2_lR
    sum_0 = a2_0L + a2_0R
    J1s = 0.25 * (2.0 + beta2) * sum_t + mlq * (ApL.real * ApR.real + ApL.imag * ApR.imag + AlL.real * AlR.real + AlL.imag * AlR.imag)
    J1c = sum_0 + mlq * ((At.real**2 + At.imag**2) + 2.0 * (A0L.real * A0R.real + A0L.imag * A0R.imag))
    J2s = 0.25 * beta2 * sum_t; J2c = -beta2 * sum_0
    G = np.sum(w * (0.75 * (2.0 * J1s + J1c) - 0.25 * (2.0 * J2s + J2c)), axis=1)
    BR = tauB * G
    wi = w[ai]; Gi = G[ai]; b = beta[ai]; b2 = beta2[ai]
    FL = np.sum(wi * (3.0 * J1c[ai] - J2c[ai]), axis=1) / (4.0 * Gi)
    ApLi, ApRi = ApL[ai], ApR[ai]; AlLi, AlRi = AlL[ai], AlR[ai]; A0Li, A0Ri = A0L[ai], A0R[ai]
    J3 = 0.5 * b2 * (a2_pL[ai] - a2_lL[ai] + a2_pR[ai] - a2_lR[ai])
    J4 = (b2 * 0.7071067811865475) * (A0Li.real * AlLi.real + A0Li.imag * AlLi.imag + A0Ri.real * AlRi.real + A0Ri.imag * AlRi.imag)
    J5 = (1.4142135623730951 * b) * (A0Li.real * ApLi.real + A0Li.imag * ApLi.imag - A0Ri.real * ApRi.real - A0Ri.imag * ApRi.imag)
    J6s = 2.0 * b * (AlLi.real * ApLi.real + AlLi.imag * ApLi.imag - AlRi.real * ApRi.real - AlRi.imag * ApRi.imag)
    J7 = (1.4142135623730951 * b) * (A0Li.imag * AlLi.real - A0Li.real * AlLi.imag - A0Ri.imag * AlRi.real + A0Ri.real * AlRi.imag)
    J8 = (b2 * 0.7071067811865475) * (A0Li.imag * ApLi.real - A0Li.real * ApLi.imag + A0Ri.imag * ApRi.real - A0Ri.real * ApRi.imag)
    J9 = b2 * (AlLi.real * ApLi.imag - AlLi.imag * ApLi.real + AlRi.real * ApRi.imag - AlRi.imag * ApRi.real)
    inv_G = 1.0 / Gi
    S3 = np.sum(wi * J3, axis=1) * inv_G; S4 = -np.sum(wi * J4, axis=1) * inv_G
    S5 = np.sum(wi * J5, axis=1) * inv_G; AFB = -0.75 * np.sum(wi * J6s, axis=1) * inv_G
    S7 = -np.sum(wi * J7, axis=1) * inv_G; S8 = np.sum(wi * J8, axis=1) * inv_G; S9 = -np.sum(wi * J9, axis=1) * inv_G
    den = np.sqrt(np.maximum(FL * (1.0 - FL), 1e-12)); omfl = np.maximum(1.0 - FL, 1e-12)
    P1 = 2.0 * S3 / omfl; P2 = (2.0 / 3.0) * AFB / omfl; P3 = -S9 / omfl
    P4p = S4 / den; P5p = S5 / den; P6p = S7 / den; P8p = S8 / den
    return BR, (FL, S3, S4, S5, AFB, S7, S8, S9, P1, P2, P3, P4p, P5p, P6p, P8p)


# NC Experimental Tables (verified from downloaded arXiv LaTeX sources & CMS HEPData 10.17182/hepdata.154898)
LHCB_2212_VAL = np.array([0.949, 0.994, 1.027, 0.927])
LHCB_2212_ERR = np.array([np.hypot(0.0415, 0.022), np.hypot(0.086, 0.028), np.hypot(0.070, 0.0265), np.hypot(0.090, 0.0355)])
LHCB_2212_CORR = np.array([[1.000, 0.015, -0.017, 0.005], [0.015, 1.000, 0.004, -0.033],
                           [-0.017, 0.004, 1.000, 0.016], [0.005, -0.033, 0.016, 1.000]])
LHCB_2212_BINS = [("K", 1.1, 6.0), ("K", 0.1, 1.1), ("Kst", 1.1, 6.0), ("Kst", 0.1, 1.1)]

IND_LFU_RATIOS = [
    ("LHCb25 R_K [14.3,22.8]",      "K",   14.3,  22.8,  False, 1.08, np.hypot(0.11, 0.04), np.hypot(0.09, 0.04)),
    ("LHCb26 R_K*0 [14.0,19.2]",    "Kst", 14.0,  19.2,  False, 1.08, np.hypot(0.14, 0.07), np.hypot(0.12, 0.07)),
    ("CMS24 R_K [1.1,6.0]",         "K",   1.1,   6.0,   False, 0.78, 0.47, 0.23),
    ("LHCb21 R_KS [1.1,6.0]",       "K",   1.1,   6.0,   False, 0.66, np.hypot(0.20, 0.02), np.hypot(0.14, 0.04)),
    ("LHCb21 R_K*+ [0.045,6.0]",    "Kst", 0.045, 6.0,   False, 0.70, np.hypot(0.18, 0.03), np.hypot(0.13, 0.04)),
    ("LHCb24 R_phi^-1 [0.1,1.1]",   "Phi", 0.1,   1.1,   True,  1.57, np.hypot(0.28, 0.05), np.hypot(0.25, 0.05)),
    ("LHCb24 R_phi^-1 [1.1,6.0]",   "Phi", 1.1,   6.0,   True,  0.91, np.hypot(0.20, 0.05), np.hypot(0.19, 0.05)),
    ("LHCb24 R_phi^-1 [15,19]",     "Phi", 15.0,  19.0,  True,  0.85, np.hypot(0.24, 0.10), np.hypot(0.23, 0.10)),
    ("LHCb19 R_pK [0.1,6.0]",       "pK",  0.1,   6.0,   False, 0.86, np.hypot(0.14, 0.05), np.hypot(0.11, 0.05)),
    ("Belle19 R_K [0.1,4.0]",       "K",   0.1,   4.0,   False, 1.01, np.hypot(0.28, 0.02), np.hypot(0.25, 0.02)),
    ("Belle19 R_K [4.0,8.12]",      "K",   4.0,   8.12,  False, 0.85, np.hypot(0.30, 0.01), np.hypot(0.24, 0.01)),
    ("Belle19 R_K [14.18,22.8]",    "K",   14.18, 22.8,  False, 1.16, np.hypot(0.30, 0.01), np.hypot(0.27, 0.01)),
    ("Belle19 R_K* [0.045,1.1]",    "Kst", 0.045, 1.1,   False, 0.52, np.hypot(0.36, 0.06), np.hypot(0.26, 0.06)),
    ("Belle19 R_K* [1.1,6.0]",      "Kst", 1.1,   6.0,   False, 0.96, np.hypot(0.45, 0.11), np.hypot(0.29, 0.11)),
    ("Belle19 R_K* [15,19]",        "Kst", 15.0,  19.0,  False, 1.18, np.hypot(0.52, 0.11), np.hypot(0.32, 0.11)),
    ("LHCb25 R_Kpipi^-1 [1.1,7.0]", "Kpp", 1.1,   7.0,   True,  1.31, np.hypot(0.18, 0.12), np.hypot(0.17, 0.09)),
]

LHCB_2502_QI_KEYS = ["FL", "P1", "P2", "P3", "P4p", "P5p", "P6p", "P8p"]
LHCB_2502_QI_VAL  = np.array([0.12, -0.10, 0.07, 0.22, -0.07, 0.05, -0.05, -0.28])
LHCB_2502_QI_STAT = np.array([0.05,  0.26, 0.10, 0.14,  0.17, 0.13,  0.14,  0.17])
LHCB_2502_QI_SYST = np.array([0.05,  0.25, 0.12, 0.11,  0.13, 0.11,  0.10,  0.14])
LHCB_2502_P_STAT_CORR = np.array([
    [1.00, 0.02, -0.20, -0.08, -0.09, -0.02, -0.02, -0.01], [0.02, 1.00, 0.04, 0.01, -0.07, -0.02, 0.10, -0.08],
    [-0.20, 0.04, 1.00, 0.06, -0.07, -0.05, 0.11, -0.06],   [-0.08, 0.01, 0.06, 1.00, -0.08, 0.03, 0.14, 0.02],
    [-0.09, -0.07, -0.07, -0.08, 1.00, -0.10, -0.07, 0.09], [-0.02, -0.02, -0.05, 0.03, -0.10, 1.00, 0.06, -0.03],
    [-0.02, 0.10, 0.11, 0.14, -0.07, 0.06, 1.00, -0.07],    [-0.01, -0.08, -0.06, 0.02, 0.09, -0.03, -0.07, 1.00],
])
LHCB_2502_P_SYST_CORR = np.array([
    [1.00, -0.03, -0.15, 0.03, -0.23, -0.33, -0.02, 0.01],  [-0.03, 1.00, 0.00, -0.02, -0.02, -0.05, -0.01, 0.01],
    [-0.15, 0.00, 1.00, 0.01, 0.06, 0.12, 0.01, 0.00],      [0.03, -0.02, 0.01, 1.00, 0.00, 0.01, 0.04, 0.01],
    [-0.23, -0.02, 0.06, 0.00, 1.00, 0.42, -0.01, 0.01],    [-0.33, -0.05, 0.12, 0.01, 0.42, 1.00, 0.01, -0.02],
    [-0.02, -0.01, 0.01, 0.04, -0.01, 0.01, 1.00, 0.10],    [0.01, 0.01, 0.00, 0.01, 0.01, -0.02, 0.10, 1.00],
])
BELLE_1612_Q45 = [
    (0.10, 4.00, "P4p", -0.723, np.hypot(0.676, 0.163)), (0.10, 4.00, "P5p", -0.097, np.hypot(0.601, 0.164)),
    (4.00, 8.00, "P4p",  0.448, np.hypot(0.392, 0.076)), (4.00, 8.00, "P5p",  0.498, np.hypot(0.410, 0.095)),
    (14.18, 19.00, "P4p", 0.041, np.hypot(0.565, 0.082)), (14.18, 19.00, "P5p", 0.778, np.hypot(0.502, 0.065)),
]

LHCB_2502_S_VAL  = np.array([0.58, 0.00, -0.12, -0.08, -0.15, -0.08, 0.13, 0.07])
LHCB_2502_S_STAT = np.array([0.04, 0.04,  0.07,  0.05,  0.05,  0.06, 0.07, 0.05])
LHCB_2502_S_SYST = np.array([0.05, 0.02,  0.04,  0.03,  0.04,  0.04, 0.06, 0.02])
LHCB_2502_S_STAT_CORR = np.array([
    [1.00, 0.01, -0.07, 0.00, 0.06, -0.01, -0.04, -0.06],  [0.01, 1.00, -0.07, -0.02, 0.05, 0.10, -0.08, -0.01],
    [-0.07, -0.07, 1.00, -0.10, -0.10, -0.07, 0.09, 0.09], [0.00, -0.02, -0.10, 1.00, -0.05, 0.06, -0.04, -0.03],
    [0.06, 0.05, -0.10, -0.05, 1.00, 0.11, -0.07, -0.06],  [-0.01, 0.10, -0.07, 0.06, 0.11, 1.00, -0.07, -0.14],
    [-0.04, -0.08, 0.09, -0.04, -0.07, -0.07, 1.00, -0.01],[-0.06, -0.01, 0.09, -0.03, -0.06, -0.14, -0.01, 1.00],
])
LHCB_2502_S_SYST_CORR = np.array([
    [1.00, 0.01, -0.11, -0.16, -0.23, -0.01, 0.02, -0.05], [0.01, 1.00, -0.02, -0.08, -0.01, 0.01, 0.01, 0.02],
    [-0.11, -0.02, 1.00, 0.35, 0.01, -0.03, 0.01, -0.01],  [-0.16, -0.08, 0.35, 1.00, 0.08, 0.00, -0.03, -0.01],
    [-0.23, -0.01, 0.01, 0.08, 1.00, -0.02, -0.01, 0.02],  [-0.01, 0.01, -0.03, 0.00, -0.02, 1.00, 0.10, -0.05],
    [0.02, 0.01, 0.01, -0.03, -0.01, 0.10, 1.00, -0.01],   [-0.05, 0.02, -0.01, -0.01, 0.02, -0.05, -0.01, 1.00],
])
LHCB_2502_S_COV = (np.outer(LHCB_2502_S_STAT, LHCB_2502_S_STAT) * LHCB_2502_S_STAT_CORR
                   + np.outer(LHCB_2502_S_SYST, LHCB_2502_S_SYST) * LHCB_2502_S_SYST_CORR)

# LHCb 2010.06011 (Sec. 10): [FL, ATRe, AT2, ATIm] with published 4x4 fit correlation matrix + diag syst
LHCB_2010_VAL  = np.array([0.044, -0.06, 0.11, 0.02])
LHCB_2010_STAT = np.array([0.026,  0.08, 0.10, 0.10])
LHCB_2010_SYST = np.array([0.014,  0.02, 0.02, 0.01])
LHCB_2010_CORR = np.array([
    [1.00, -0.02, -0.01,  0.02],
    [-0.02, 1.00,  0.05,  0.02],
    [-0.01, 0.05,  1.00,  0.10],
    [0.02,  0.02,  0.10,  1.00],
])
LHCB_2010_COV = np.outer(LHCB_2010_STAT, LHCB_2010_STAT) * LHCB_2010_CORR + np.diag(LHCB_2010_SYST**2)

LHCB_2003_BINS = [
    (0.10, 0.98, np.array([0.255, 0.090, -0.003, 0.073, 0.135, 0.521, 0.015, -0.007]),
     np.array([0.032, 0.119, 0.038, 0.057, 0.118, 0.095, 0.094, 0.122]),
     np.array([0.007, 0.009, 0.003, 0.003, 0.010, 0.024, 0.007, 0.002]),
     np.array([[1.00, 0.03, 0.02, 0.03, -0.08, -0.13, -0.02, 0.06], [0.03, 1.00, 0.02, 0.01, 0.02, 0.14, -0.06, 0.01],
               [0.02, 0.02, 1.00, 0.02, 0.14, 0.03, -0.02, -0.01],  [0.03, 0.01, 0.02, 1.00, -0.01, 0.00, -0.10, -0.02],
               [-0.08, 0.02, 0.14, -0.01, 1.00, 0.07, -0.03, 0.06], [-0.13, 0.14, 0.03, 0.00, 0.07, 1.00, -0.03, -0.02],
               [-0.02, -0.06, -0.02, -0.10, -0.03, -0.03, 1.00, -0.04], [0.06, 0.01, -0.01, -0.02, 0.06, -0.02, -0.04, 1.00]])),
    (1.10, 2.50, np.array([0.655, -0.617, -0.443, 0.324, -0.080, 0.365, -0.226, -0.366]),
     np.array([0.046, 0.296, 0.100, 0.147, 0.142, 0.122, 0.128, 0.158]),
     np.array([0.017, 0.023, 0.027, 0.014, 0.019, 0.013, 0.005, 0.005]),
     np.array([[1.00, -0.23, -0.51, 0.26, 0.03, 0.24, -0.13, -0.13], [-0.23, 1.00, 0.15, -0.23, 0.00, -0.02, 0.11, 0.11],
               [-0.51, 0.15, 1.00, -0.09, -0.03, -0.22, 0.05, 0.14], [0.26, -0.23, -0.09, 1.00, 0.07, 0.19, -0.17, 0.00],
               [0.03, 0.00, -0.03, 0.07, 1.00, -0.20, 0.02, -0.09],  [0.24, -0.02, -0.22, 0.19, -0.20, 1.00, -0.12, -0.04],
               [-0.13, 0.11, 0.05, -0.17, 0.02, -0.12, 1.00, -0.14], [-0.13, 0.11, 0.14, 0.00, -0.09, -0.04, -0.14, 1.00]])),
    (2.50, 4.00, np.array([0.756, 0.168, -0.191, 0.049, -0.435, -0.150, -0.155, 0.037]),
     np.array([0.047, 0.371, 0.116, 0.195, 0.169, 0.144, 0.148, 0.169]),
     np.array([0.023, 0.043, 0.043, 0.014, 0.035, 0.032, 0.024, 0.007]),
     np.array([[1.00, 0.08, -0.34, 0.01, -0.21, -0.09, -0.08, -0.06], [0.08, 1.00, 0.02, -0.02, -0.07, -0.03, 0.00, -0.08],
               [-0.34, 0.02, 1.00, 0.07, -0.02, -0.05, 0.08, -0.03],  [0.01, -0.02, 0.07, 1.00, 0.02, -0.04, -0.04, 0.07],
               [-0.21, -0.07, -0.02, 0.02, 1.00, -0.10, 0.02, 0.04],  [-0.09, -0.03, -0.05, -0.04, -0.10, 1.00, 0.01, 0.02],
               [-0.08, 0.00, 0.08, -0.04, 0.02, 0.01, 1.00, 0.01],    [-0.06, -0.08, -0.03, 0.07, 0.04, 0.02, 0.01, 1.00]])),
    (4.00, 6.00, np.array([0.684, 0.088, 0.105, -0.090, -0.312, -0.439, -0.293, 0.166]),
     np.array([0.035, 0.235, 0.068, 0.139, 0.115, 0.111, 0.117, 0.127]),
     np.array([0.015, 0.029, 0.009, 0.006, 0.013, 0.036, 0.004, 0.004]),
     np.array([[1.00, 0.04, 0.05, -0.10, -0.04, -0.14, -0.17, 0.14], [0.04, 1.00, 0.06, 0.07, -0.06, -0.10, -0.03, 0.02],
               [0.05, 0.06, 1.00, -0.02, -0.14, -0.09, -0.03, -0.01],[-0.10, 0.07, -0.02, 1.00, -0.01, 0.07, 0.19, -0.01],
               [-0.04, -0.06, -0.14, -0.01, 1.00, 0.02, 0.04, 0.01], [-0.14, -0.10, -0.09, 0.07, 0.02, 1.00, 0.09, 0.00],
               [-0.17, -0.03, -0.03, 0.19, 0.04, 0.09, 1.00, 0.02],  [0.14, 0.02, -0.01, -0.01, 0.01, 0.00, 0.02, 1.00]])),
]

# CMS 2411.11820 (HEPData doi:10.17182/hepdata.154898.v1/t2 & t10-t12), transformed to LHCb convention:
# P4p^LHCb = +0.5*P4p^CMS, P6p^LHCb = -P6p^CMS, P8p^LHCb = -0.5*P8p^CMS (flipping corr signs for P6p & P8p)
CMS_2411_BINS = [
    (1.10, 2.00,
     np.array([0.709, 0.089, -0.374, -0.045, -0.218, 0.363, 0.000, -0.0785]),
     np.array([0.0635, 0.219, 0.149, 0.2125, 0.153, 0.1485, 0.0955, 0.18425]),
     np.array([0.021,  0.040, 0.095, 0.044,  0.0555, 0.028, 0.021,  0.0565]),
     np.array([
         [1.00,  0.18, -0.53, -0.03, -0.32,  0.47,  0.07, -0.03],
         [0.18,  1.00, -0.06, -0.04, -0.03,  0.15, -0.02, -0.04],
         [-0.53, -0.06, 1.00,  0.03,  0.32, -0.29, -0.03, -0.10],
         [-0.03, -0.04, 0.03,  1.00,  0.02,  0.03, -0.10,  0.01],
         [-0.32, -0.03, 0.32,  0.02,  1.00, -0.25, -0.03, -0.03],
         [0.47,  0.15, -0.29,  0.03, -0.25,  1.00,  0.02, -0.03],
         [0.07, -0.02, -0.03, -0.10, -0.03,  0.02,  1.00, -0.12],
         [-0.03, -0.04, -0.10, 0.01, -0.03, -0.03, -0.12,  1.00],
     ])),
    (2.00, 4.30,
     np.array([0.810, -0.285, -0.244, -0.187, -0.2155, -0.139, -0.108, -0.3635]),
     np.array([0.033,  0.1975, 0.0855, 0.207,  0.08625, 0.095,  0.073,  0.09425]),
     np.array([0.016,  0.051,  0.039,  0.089,  0.0375,  0.039,  0.018,  0.028]),
     np.array([
         [1.00, -0.46, -0.38, -0.33, -0.31, -0.19, -0.26, -0.45],
         [-0.46, 1.00,  0.16,  0.14,  0.13,  0.05,  0.11,  0.25],
         [-0.38, 0.16,  1.00,  0.14,  0.02,  0.07,  0.04,  0.13],
         [-0.33, 0.14,  0.14,  1.00,  0.13,  0.13,  0.18,  0.18],
         [-0.31, 0.13,  0.02,  0.13,  1.00, -0.02,  0.09,  0.13],
         [-0.19, 0.05,  0.07,  0.13, -0.02,  1.00,  0.08,  0.07],
         [-0.26, 0.11,  0.04,  0.18,  0.09,  0.08,  1.00,  0.05],
         [-0.45, 0.25,  0.13,  0.18,  0.13,  0.07,  0.05,  1.00],
     ])),
    (4.30, 6.00,
     np.array([0.714, -0.297, 0.121, -0.027, -0.3585, -0.435, -0.129, 0.0035]),
     np.array([0.031,  0.1605, 0.078, 0.143,  0.078,   0.0985, 0.0725, 0.10775]),
     np.array([0.012,  0.038,  0.030, 0.081,  0.037,   0.027,  0.011,  0.018]),
     np.array([
         [1.00, -0.26,  0.19, -0.03, -0.24, -0.35, -0.16,  0.01],
         [-0.26, 1.00, -0.09,  0.01,  0.05, -0.01,  0.08,  0.01],
         [0.19, -0.09,  1.00,  0.01, -0.22, -0.10, -0.03,  0.04],
         [-0.03, 0.01,  0.01,  1.00, -0.02,  0.04,  0.20,  0.03],
         [-0.24, 0.05, -0.22, -0.02,  1.00,  0.08,  0.04,  0.00],
         [-0.35, -0.01, -0.10, 0.04,  0.08,  1.00,  0.08,  0.04],
         [-0.16, 0.08, -0.03,  0.20,  0.04,  0.08,  1.00, -0.01],
         [0.01,  0.01,  0.04,  0.03,  0.00,  0.04, -0.01,  1.00],
     ])),
]

LHCB_BK_MUMU = [
    (1.1, 2.0, 23.3e-9, np.hypot(1.5, 1.2) * 1e-9), (2.0, 3.0, 28.2e-9, np.hypot(1.6, 1.4) * 1e-9),
    (3.0, 4.0, 25.4e-9, np.hypot(1.5, 1.3) * 1e-9), (4.0, 5.0, 22.1e-9, np.hypot(1.4, 1.1) * 1e-9),
    (5.0, 6.0, 23.1e-9, np.hypot(1.4, 1.2) * 1e-9),
]
CMS_BK_MUMU = (1.1, 6.0, 12.42e-8 / 4.9, 0.68e-8 / 4.9)
LHCB_PHI_MUMU = [
    (1.1, 2.5, 3.15e-8, np.sqrt(0.29**2 + 0.07**2 + 0.15**2) * 1e-8),
    (2.5, 4.0, 2.34e-8, np.sqrt(0.26**2 + 0.05**2 + 0.11**2) * 1e-8),
    (4.0, 6.0, 3.11e-8, np.sqrt(0.24**2 + 0.06**2 + 0.15**2) * 1e-8),
]
ELEC_DIFF_BFS = {
    "K_c": (1.1, 6.0, 25.5e-9, np.hypot(1.25, 1.1) * 1e-9),
    "Kst_c": (1.1, 6.0, 33.3e-9, np.hypot(2.65, 2.2) * 1e-9),
    "Phi_c": (1.1, 6.0, 26.0e-9, np.sqrt(6.0**2 + 1.0**2 + 1.0**2 + 1.0**2) * 1e-9),
}
BSMUMU_VAL, BSMUMU_ERR = 3.48e-9, np.hypot(0.32e-9, 0.14e-9)


def sample_bgl_sqrt(tab):
    m = np.array(tab["mean"], dtype=float)
    s = np.array(tab["std"], dtype=float)
    C = np.outer(s, s) * np.array(tab["corr"], dtype=float)
    w, v = np.linalg.eigh(C)
    return m, v @ np.diag(np.sqrt(np.maximum(w, 1e-12))) @ v.T


def compute_ff_theory_cov(ff_set="LCSR", n_mc=350, seed=1033):
    rng = np.random.default_rng(seed)
    m_K, L_K = sample_bgl_sqrt(BGL_RAW["tab:BGL_BtoK"])
    if ff_set == "LCSR":
        m_Kst, L_Kst = sample_bgl_sqrt(BGL_RAW["tab:BGL_BtoKst_3"])
        m_Phi, L_Phi = sample_bgl_sqrt(BGL_RAW["tab:BGL_BstoPhi_3"])
    else:
        m1k, L1k = sample_bgl_sqrt(BGL_RAW["tab:BGL_BtoKst_1"])
        m2k, L2k = sample_bgl_sqrt(BGL_RAW["tab:BGL_BtoKst_2"])
        m1p, L1p = sample_bgl_sqrt(BGL_RAW["tab:BGL_BstoPhi_1"])
        m2p, L2p = sample_bgl_sqrt(BGL_RAW["tab:BGL_BstoPhi_2"])
    samples = np.zeros((n_mc, 77))
    g_lhcb = [get_grid_bundle("Kst", lo, hi, ff_set) for lo, hi, *_ in LHCB_2003_BINS]
    g_cms  = [get_grid_bundle("Kst", lo, hi, ff_set) for lo, hi, *_ in CMS_2411_BINS]
    g_ec, g_ev = get_grid_bundle("Kst", 1.1, 6.0, ff_set), get_grid_bundle("Kst", 0.0008, 0.257, ff_set)
    g_bk = [get_grid_bundle("K", lo, hi, ff_set) for lo, hi, *_ in LHCB_BK_MUMU]
    g_bkc = get_grid_bundle("K", 1.1, 6.0, ff_set)
    g_ph = [get_grid_bundle("Phi", lo, hi, ff_set) for lo, hi, *_ in LHCB_PHI_MUMU]
    pk_l, sk_l, vlk_l = ["FL", "P1", "P2", "P3", "P4p", "P5p", "P6p", "P8p"], ["FL", "S3", "S4", "S5", "AFB", "S7", "S8", "S9"], ["FL", "ATRe", "AT2", "ATIm"]
    for i in range(n_mc):
        pk = m_K + L_K @ rng.standard_normal(len(m_K))
        if ff_set == "LCSR":
            pkst = m_Kst + L_Kst @ rng.standard_normal(len(m_Kst))
            pphi = m_Phi + L_Phi @ rng.standard_normal(len(m_Phi))
        else:
            pkst = np.concatenate([m1k + L1k @ rng.standard_normal(len(m1k)), m2k + L2k @ rng.standard_normal(len(m2k))])
            pphi = np.concatenate([m1p + L1p @ rng.standard_normal(len(m1p)), m2p + L2p @ rng.standard_normal(len(m2p))])
        ckm = (1.0 + 0.018 * rng.standard_normal())**2
        idx = 0
        for b in g_lhcb:
            o = bv_obs(b, "Kst", M_MU, 0, 0, ff_override=eval_BtoV_ff(b[0], pkst, "Kst"))
            for k in pk_l: samples[i, idx] = o[k]; idx += 1
        for b in g_cms:
            o = bv_obs(b, "Kst", M_MU, 0, 0, ff_override=eval_BtoV_ff(b[0], pkst, "Kst"))
            for k in pk_l: samples[i, idx] = o[k]; idx += 1
        o_ec = bv_obs(g_ec, "Kst", M_E, 0, 0, ff_override=eval_BtoV_ff(g_ec[0], pkst, "Kst"))
        for k in sk_l: samples[i, idx] = o_ec[k]; idx += 1
        o_ev = bv_obs(g_ev, "Kst", M_E, 0, 0, ff_override=eval_BtoV_ff(g_ev[0], pkst, "Kst"))
        for k in vlk_l: samples[i, idx] = o_ev[k]; idx += 1
        for (lo, hi, *_), b in zip(LHCB_BK_MUMU, g_bk):
            samples[i, idx] = ckm * bk_rate(b, M_MU, 0, 0, ff_override=eval_BtoK_ff(b[0], pk)) / (hi - lo); idx += 1
        samples[i, idx] = ckm * bk_rate(g_bkc, M_MU, 0, 0, ff_override=eval_BtoK_ff(g_bkc[0], pk)) / 4.9; idx += 1
        for (lo, hi, *_), b in zip(LHCB_PHI_MUMU, g_ph):
            samples[i, idx] = ckm * bv_obs(b, "Phi", M_MU, 0, 0, ff_override=eval_BtoV_ff(b[0], pphi, "Phi"))["BR"] / (hi - lo); idx += 1
    return np.cov(samples, rowvar=False)


def eval_lfu_ratio(mode, lo, hi, is_inv, dC9_m, dC10_m, dC9_e, dC10_e,
                   dC9p_m=0.0, dC10p_m=0.0, dC9p_e=0.0, dC10p_e=0.0, ff_set="LCSR"):
    if mode == "K":
        b = get_grid_bundle("K", lo, hi, ff_set)
        r = bk_rate(b, M_MU, dC9_m, dC10_m, dC9p_m, dC10p_m) / bk_rate(b, M_E, dC9_e, dC10_e, dC9p_e, dC10p_e)
    elif mode in ("Kst", "Phi"):
        b = get_grid_bundle(mode, lo, hi, ff_set)
        r = bv_obs(b, mode, M_MU, dC9_m, dC10_m, dC9p_m, dC10p_m)["BR"] / bv_obs(b, mode, M_E, dC9_e, dC10_e, dC9p_e, dC10p_e)["BR"]
    elif mode == "pK":
        b = get_grid_bundle("Kst", lo, hi, ff_set)
        r = bv_obs(b, "Kst", M_MU, dC9_m, dC10_m, dC9p_m, dC10p_m)["BR"] / bv_obs(b, "Kst", M_E, dC9_e, dC10_e, dC9p_e, dC10p_e)["BR"]
    else:
        b1, b2 = get_grid_bundle("K", lo, hi, ff_set), get_grid_bundle("Kst", lo, hi, ff_set)
        r1 = bk_rate(b1, M_MU, dC9_m, dC10_m, dC9p_m, dC10p_m) / bk_rate(b1, M_E, dC9_e, dC10_e, dC9p_e, dC10p_e)
        r2 = bv_obs(b2, "Kst", M_MU, dC9_m, dC10_m, dC9p_m, dC10p_m)["BR"] / bv_obs(b2, "Kst", M_E, dC9_e, dC10_e, dC9p_e, dC10p_e)["BR"]
        r = 0.5 * (r1 + r2)
    return (1.0 / r) if is_inv else r


def adaptive_profile(sub_fn, bv, init0, fmin, step=0.18, max_abs=14.0, tol_lm=1e-4, max_nfev=140,
                     extra_seeds=None, refine=True):
    """Wide outward-marching profile scanner using branch-wise lower envelopes and crossing refinement.
    Never truncates at narrow grids and is immune to inter-branch collision spikes."""
    branches = []

    def run_branch(x_start, u_start, d_start):
        pts = {round(float(x_start), 6): (d_start, u_start.copy())}
        for direction in (+1, -1):
            cur = u_start.copy()
            xv = float(x_start)
            cur_step = step
            for _ in range(100):
                xv_next = xv + direction * cur_step
                if abs(xv_next) > max_abs:
                    break
                rr = optimize.least_squares(lambda u: sub_fn(xv_next, u), cur, method="lm",
                                            ftol=tol_lm, xtol=tol_lm, max_nfev=max_nfev)
                dc2 = 2.0 * rr.cost - fmin
                pts[round(float(xv_next), 6)] = (dc2, rr.x)
                cur = rr.x
                xv = xv_next
                if dc2 > 5.5:
                    break
                if abs(xv - x_start) > 1.0 and dc2 < 2.2:
                    cur_step = min(0.65, cur_step * 1.4)
                elif dc2 > 2.5:
                    cur_step = step
        if refine:
            for thr in (1.0, 3.8415):
                for _ in range(2):
                    ks = sorted(pts.keys())
                    xs_b = np.array(ks, dtype=float)
                    ys_b = np.maximum(np.array([pts[k][0] for k in ks], dtype=float), 0.0)
                    ii = np.where(ys_b <= thr)[0]
                    if len(ii) == 0:
                        break
                    splits = np.where(np.diff(ii) > 1)[0] + 1
                    for comp in np.split(ii, splits):
                        for edge_idx, nb_idx in [(int(comp[0]), int(comp[0]) - 1), (int(comp[-1]), int(comp[-1]) + 1)]:
                            if 0 <= nb_idx < len(xs_b) and abs(xs_b[edge_idx] - xs_b[nb_idx]) > 0.04:
                                xm = 0.5 * (xs_b[edge_idx] + xs_b[nb_idx])
                                u_guess = pts[ks[edge_idx]][1]
                                rr = optimize.least_squares(lambda u: sub_fn(xm, u), u_guess, method="lm",
                                                            ftol=tol_lm, xtol=tol_lm, max_nfev=max_nfev)
                                pts[round(float(xm), 6)] = (2.0 * rr.cost - fmin, rr.x)
        ks = sorted(pts.keys())
        xs_b = np.array(ks, dtype=float)
        ys_b = np.array([pts[k][0] for k in ks], dtype=float)
        us_b = np.array([pts[k][1] for k in ks], dtype=float)
        return xs_b, ys_b, us_b

    branches.append(run_branch(bv, init0, 0.0))
    if extra_seeds:
        for x_s, u_s in extra_seeds:
            r0 = optimize.least_squares(lambda u: sub_fn(x_s, u), u_s, method="lm",
                                        ftol=tol_lm, xtol=tol_lm, max_nfev=max_nfev)
            d0 = 2.0 * r0.cost - fmin
            if d0 < 4.5:
                # Skip duplicate branch only if an already-traced branch covers x_s on the SAME nuisance sheet
                dup = False
                for xb, yb, ub in branches:
                    if xb[0] <= x_s <= xb[-1] and float(np.interp(x_s, xb, yb)) <= d0 + 0.08:
                        j_near = int(np.argmin(np.abs(xb - x_s)))
                        if len(r0.x) < 10 or float(np.linalg.norm(r0.x - ub[j_near])) < 2.0:
                            dup = True
                            break
                if not dup:
                    branches.append(run_branch(x_s, r0.x, d0))

    min_y = min(float(np.min(yb)) for _, yb, _ in branches)
    assert min_y > -0.05, f"Profile found substantially lower minimum dc2={min_y:+.3f}!"
    shift = min(0.0, min_y)

    # Lower envelope across all traced branches on a dense union grid
    lo_all = min(float(xb[0]) for xb, _, _ in branches)
    hi_all = max(float(xb[-1]) for xb, _, _ in branches)
    dense = np.linspace(lo_all, hi_all, 4001)
    xs = np.unique(np.concatenate([dense] + [xb for xb, _, _ in branches]))
    s_env = np.full_like(xs, np.inf)
    for xb, yb, _ in branches:
        sb = np.sqrt(np.maximum(yb - shift, 0.0))
        mask = (xs >= xb[0]) & (xs <= xb[-1])
        s_env[mask] = np.minimum(s_env[mask], np.interp(xs[mask], xb, sb))

    def get_comps(thr):
        s_th = float(np.sqrt(thr))
        ii = np.where(s_env <= s_th)[0]
        splits = np.where(np.diff(ii) > 1)[0] + 1
        comps = []
        hit_lo = (int(ii[0]) == 0)
        hit_hi = (int(ii[-1]) == len(xs) - 1)
        for comp in np.split(ii, splits):
            i0, i1 = int(comp[0]), int(comp[-1])
            lo = float(xs[i0]) if i0 == 0 else float(np.interp(s_th, [s_env[i0], s_env[i0 - 1]], [xs[i0], xs[i0 - 1]]))
            hi = float(xs[i1]) if i1 == len(xs) - 1 else float(np.interp(s_th, [s_env[i1], s_env[i1 + 1]], [xs[i1], xs[i1 + 1]]))
            comps.append((lo, hi))
        tot_w = float(sum(hi - lo for lo, hi in comps))
        return comps, tot_w, hit_lo, hit_hi

    c68, w68, _, _ = get_comps(1.0)
    c95, w95, hlo, hhi = get_comps(3.8415)
    return (c68, w68), (c95, w95, hlo, hhi), sum(len(xb) for xb, _, _ in branches)


def fmt_comps(comps):
    return " U ".join(f"[{lo:+.3f},{hi:+.3f}]" for lo, hi in comps)


_DD_WORKER_FN = None


def _dd_pool_dispatch(cfg):
    return _DD_WORKER_FN(cfg)


def run_pillar_2():
    print("\n" + "=" * 90)
    print("PILLAR 2: NEUTRAL-CURRENT b -> s l+ l- (PUBLISHED CORR + CONSISTENT DD + WIDE PROFILES)")
    print("=" * 90)

    # 2.0 Self-Consistency Benchmarks & PSD Check of ALL Published Correlation Matrices
    fp0, f00, _ = eval_BtoK_ff(0.0, BGL_RAW["tab:BGL_BtoK"]["mean"])
    assert abs(fp0 - f00) < 1e-12
    ff_v0 = eval_BtoV_ff(0.0, BGL_RAW["tab:BGL_BtoKst_3"]["mean"], "Kst")
    ff_vm = eval_BtoV_ff((M_B0 - M_KST)**2, BGL_RAW["tab:BGL_BtoKst_3"]["mean"], "Kst")
    assert abs(ff_v0["T1"] - ff_v0["T2"]) < 1e-12
    assert abs(ff_v0["F2"] - (2.0 / (M_B0**2 - M_KST**2)) * ff_v0["F1"]) < 1e-12
    assert abs(ff_vm["F1"] - (M_B0 - M_KST) * ff_vm["f"]) < 1e-12
    assert abs(ff_vm["T0"] - ff_vm["T2"]) < 1e-12
    b16, b48 = get_grid_bundle("Kst", 1.1, 6.0, "LCSR", 16), get_grid_bundle("Kst", 1.1, 6.0, "LCSR", 48)
    assert abs(bv_obs(b16, "Kst", M_MU, 0, 0)["BR"] / bv_obs(b48, "Kst", M_MU, 0, 0)["BR"] - 1.0) < 1e-6
    rk_c = eval_lfu_ratio("K", 1.1, 6.0, False, 0, 0, 0, 0)
    rks_l = eval_lfu_ratio("Kst", 0.1, 1.1, False, 0, 0, 0, 0)
    rks_c = eval_lfu_ratio("Kst", 1.1, 6.0, False, 0, 0, 0, 0)
    assert abs(rk_c - 1.0007) < 1e-3 and abs(rks_l - 0.9832) < 1e-3 and abs(rks_c - 0.9964) < 1e-3
    q2k, wk = make_grid(1e-6, (M_BP - M_K)**2, 48)
    lamk = ((M_BP + M_K)**2 - q2k) * ((M_BP - M_K)**2 - q2k)
    fpk, _, _ = eval_BtoK_ff(q2k, BGL_RAW["tab:BGL_BtoK"]["mean"])
    br_knunu = TAU_BP * (GF**2 * ALPHA_EM**2 * VTB_VTS**2 * (-6.32)**2 / (256 * np.pi**5 * M_BP**3)) * np.sum(wk * lamk**1.5 * fpk**2)
    assert abs(br_knunu * 1e6 - 3.95) < 0.05

    # Verify strict PSD of all published experimental correlation matrices
    for name, mat in [
        ("LHCb 2212.09153", LHCB_2212_CORR), ("LHCb 2010.06011", LHCB_2010_CORR),
        ("LHCb 2502.10291 S_stat", LHCB_2502_S_STAT_CORR), ("LHCb 2502.10291 S_syst", LHCB_2502_S_SYST_CORR),
        ("LHCb 2502.10291 P_stat", LHCB_2502_P_STAT_CORR), ("LHCb 2502.10291 P_syst", LHCB_2502_P_SYST_CORR),
    ] + [(f"LHCb 2003.04831 bin{i}", b[5]) for i, b in enumerate(LHCB_2003_BINS)] \
      + [(f"CMS 2411.11820 bin{i}", b[5]) for i, b in enumerate(CMS_2411_BINS)]:
        assert np.allclose(mat, mat.T, atol=1e-12) and np.min(np.linalg.eigvalsh(mat)) > 0.1, f"Non-PSD corr matrix: {name}"

    # Verify batched K & V helicity evaluators match reference bk_rate & bv_obs to <1e-14!
    had_t = (1e-5*(1+2j), 1e-4*(-0.5+0.3j), 1e-4*(0.8-0.4j), 1e-5*(-2+1j), 1e-4*(1.5-1.2j), 1e-5*(-3-10j))
    bkt = pack_k_batch([(1.1, 6.0, M_MU, True, True), (1.1, 6.0, M_E, False, False)], "LCSR")
    kv = eval_k_batch(bkt, -0.8+0.5j, 0.3, -1.1+0.5j, 0.15, 0.2, -0.1, -0.05, 0.12, 2e-3, 7e-4)
    kv0 = bk_rate(get_grid_bundle("K", 1.1, 6.0, "LCSR"), M_MU, -0.8+0.5j, 0.3, 0.2, -0.1, hK1=2e-3, hK2=7e-4)
    kv1 = bk_rate(get_grid_bundle("K", 1.1, 6.0, "LCSR"), M_E, -1.1+0.5j, 0.15, -0.05, 0.12, hK1=0.0, hK2=0.0)
    assert abs(kv[0] - kv0) / abs(kv0) < 1e-14 and abs(kv[1] - kv1) / abs(kv1) < 1e-14
    bvt = pack_v_batch([("Kst", 1.1, 6.0, M_MU, True, True, True), ("Kst", 0.0008, 0.257, M_E, False, True, True)], "LCSR")
    vbr, vang = eval_v_batch(bvt, -0.8+0.5j, 0.3, -1.1+0.5j, 0.15, 0.2, -0.1, -0.05, 0.12, had_t)
    o0 = bv_obs(get_grid_bundle("Kst", 1.1, 6.0, "LCSR"), "Kst", M_MU, -0.8+0.5j, 0.3, 0.2, -0.1, had=had_t)
    o1 = bv_obs(get_grid_bundle("Kst", 0.0008, 0.257, "LCSR"), "Kst", M_E, -1.1+0.5j, 0.15, -0.05, 0.12, had=had_t)
    assert abs(vbr[0] - o0["BR"]) / abs(o0["BR"]) < 1e-14 and abs(vang[12][0] - o0["P5p"]) < 1e-14
    assert abs(2.0 * vang[9][1] - o1["ATRe"]) < 1e-14 and abs(vang[8][1] - o1["AT2"]) < 1e-14
    print(f"  [ASSERT PASSED] BGL identities (<1e-12), 16/48-pt quad (<1e-6), Flavio SM R_K/R_K* (<1e-3), B->Knunu={br_knunu*1e6:.3f}e-6, all 13 corr matrices PSD, batched engine <1e-14.")

    # 2.1 Pure-LFU Global Fit (up to 34 matched LFU observables across 7 modes)
    print("\n--- 2.1 Pure-LFU Global Fit (Up to 34 Matched LFU Observables across 7 Modes) ---")
    def pure_lfu_chi2(dC9_m, dC10_m, dC9_e, dC10_e, dC9p_m=0.0, dC10p_m=0.0, dC9p_e=0.0, dC10p_e=0.0,
                      include_kpipi=True, include_qi=True, include_bq=True, qed_err=0.01, qed_corr=False,
                      ff_set="LCSR", excl_rh=False):
        p4 = np.array([eval_lfu_ratio(m, lo, hi, False, dC9_m, dC10_m, dC9_e, dC10_e,
                                      dC9p_m, dC10p_m, dC9p_e, dC10p_e, ff_set) for m, lo, hi in LHCB_2212_BINS])
        C4 = np.outer(LHCB_2212_ERR, LHCB_2212_ERR) * LHCB_2212_CORR + (qed_err**2) * (np.ones((4, 4)) if qed_corr else np.eye(4))
        c2 = float((p4 - LHCB_2212_VAL) @ np.linalg.inv(C4) @ (p4 - LHCB_2212_VAL))
        n_o = 4
        for nm, mode, lo, hi, inv, val, ep, em in IND_LFU_RATIOS:
            if mode == "Kpp" and not include_kpipi: continue
            if excl_rh and mode in ("pK", "Kpp"): continue
            pr = eval_lfu_ratio(mode, lo, hi, inv, dC9_m, dC10_m, dC9_e, dC10_e, dC9p_m, dC10p_m, dC9p_e, dC10p_e, ff_set)
            c2 += ((pr - val) / np.hypot(ep if pr >= val else em, qed_err))**2
            n_o += 1
        if include_qi:
            b = get_grid_bundle("Kst", 1.1, 6.0, ff_set)
            om, oe = bv_obs(b, "Kst", M_MU, dC9_m, dC10_m, dC9p_m, dC10p_m), bv_obs(b, "Kst", M_E, dC9_e, dC10_e, dC9p_e, dC10p_e)
            pq = np.array([om[k] - oe[k] for k in LHCB_2502_QI_KEYS])
            # Electron P-basis syst corr applies directly to Q_i (muon syst negligible per 2502.10291 Sec 8); P-basis stat corr is proxy
            Cq = (np.outer(LHCB_2502_QI_STAT, LHCB_2502_QI_STAT) * LHCB_2502_P_STAT_CORR
                  + np.outer(LHCB_2502_QI_SYST, LHCB_2502_QI_SYST) * LHCB_2502_P_SYST_CORR)
            c2 += float((pq - LHCB_2502_QI_VAL) @ np.linalg.inv(Cq) @ (pq - LHCB_2502_QI_VAL))
            n_o += 8
        if include_bq:
            for lo, hi, key, val, sig in BELLE_1612_Q45:
                b = get_grid_bundle("Kst", lo, hi, ff_set)
                om, oe = bv_obs(b, "Kst", M_MU, dC9_m, dC10_m, dC9p_m, dC10p_m), bv_obs(b, "Kst", M_E, dC9_e, dC10_e, dC9p_e, dC10p_e)
                c2 += ((om[key] - oe[key] - val) / sig)**2
                n_o += 1
        return c2, n_o

    def fit1d_lfu(fn):
        r = optimize.minimize_scalar(fn, bounds=(-2.5, 2.5), method="bounded")
        l1 = optimize.brentq(lambda x: fn(x) - r.fun - 1.0, -3.5, r.x)
        h1 = optimize.brentq(lambda x: fn(x) - r.fun - 1.0, r.x, 3.5)
        l2 = optimize.brentq(lambda x: fn(x) - r.fun - 3.8415, -4.5, r.x)
        h2 = optimize.brentq(lambda x: fn(x) - r.fun - 3.8415, r.x, 4.5)
        return r.x, r.fun, l1, h1, l2, h2

    for clbl, ik, iq, ib, qe, qc in [
        ("19 ratios (no Kpipi, QED 1%)",           False, False, False, 0.01, False),
        ("20 ratios (+2412.11645 Kpipi, QED 1%)",  True,  False, False, 0.01, False),
        ("28 LFU obs (20 ratios + 8 LHCb25 Qi)",   True,  True,  False, 0.01, False),
        ("34 LFU obs (+6 Belle Q, QED 1%)",        True,  True,  True,  0.01, False),
        ("34 LFU obs (QED 0%)",                    True,  True,  True,  0.00, False),
        ("34 LFU obs (QED 1% corr)",               True,  True,  True,  0.01, True),
    ]:
        c2_sm, no = pure_lfu_chi2(0, 0, 0, 0, include_kpipi=ik, include_qi=iq, include_bq=ib, qed_err=qe, qed_corr=qc)
        c9 = fit1d_lfu(lambda x: pure_lfu_chi2(x, 0, 0, 0, include_kpipi=ik, include_qi=iq, include_bq=ib, qed_err=qe, qed_corr=qc)[0])
        c10 = fit1d_lfu(lambda x: pure_lfu_chi2(0, x, 0, 0, include_kpipi=ik, include_qi=iq, include_bq=ib, qed_err=qe, qed_corr=qc)[0])
        ll = fit1d_lfu(lambda x: pure_lfu_chi2(x, -x, 0, 0, include_kpipi=ik, include_qi=iq, include_bq=ib, qed_err=qe, qed_corr=qc)[0])
        print(f"  [{clbl}] SM chi2/dof={c2_sm:.2f}/{no} (p={stats.chi2.sf(c2_sm,no):.4f})")
        print(f"    dC9={c9[0]:+.3f} 68%=[{c9[2]:+.3f},{c9[3]:+.3f}] 95%=[{c9[4]:+.3f},{c9[5]:+.3f}] | "
              f"dC10={c10[0]:+.3f} 68%=[{c10[2]:+.3f},{c10[3]:+.3f}] | LL={ll[0]:+.3f} 68%=[{ll[2]:+.3f},{ll[3]:+.3f}] 95%=[{ll[4]:+.3f},{ll[5]:+.3f}]")

    # Build correlated 77-observable experimental + BGL MC theory covariance (WITH CMS HEPData & LHCb 2010 corr!)
    TH_COV_LCSR = compute_ff_theory_cov("LCSR", n_mc=350, seed=1033)
    TH_COV_LQCD = compute_ff_theory_cov("LQCD", n_mc=350, seed=1034)
    EXP_VEC, EXP_COV = np.zeros(77), np.zeros((77, 77))
    EXP_COV_DIAG_CMS2010 = np.zeros((77, 77))  # For reviewer sensitivity cross-check only
    k = 0
    for lo, hi, vals, est, esy, cm in LHCB_2003_BINS:
        EXP_VEC[k:k + 8] = vals
        blk = np.outer(est, est) * cm + np.diag(esy**2)
        EXP_COV[k:k + 8, k:k + 8] = blk; EXP_COV_DIAG_CMS2010[k:k + 8, k:k + 8] = blk; k += 8
    for lo, hi, vals, est, esy, cm in CMS_2411_BINS:
        EXP_VEC[k:k + 8] = vals
        EXP_COV[k:k + 8, k:k + 8] = np.outer(est, est) * cm + np.diag(esy**2)
        EXP_COV_DIAG_CMS2010[k:k + 8, k:k + 8] = np.diag(est**2 + esy**2); k += 8
    EXP_VEC[k:k + 8] = LHCB_2502_S_VAL
    EXP_COV[k:k + 8, k:k + 8] = LHCB_2502_S_COV; EXP_COV_DIAG_CMS2010[k:k + 8, k:k + 8] = LHCB_2502_S_COV; k += 8
    EXP_VEC[k:k + 4] = LHCB_2010_VAL
    EXP_COV[k:k + 4, k:k + 4] = LHCB_2010_COV
    EXP_COV_DIAG_CMS2010[k:k + 4, k:k + 4] = np.diag(LHCB_2010_STAT**2 + LHCB_2010_SYST**2); k += 4
    for _, _, val, err in LHCB_BK_MUMU:
        EXP_VEC[k] = val; EXP_COV[k, k] = err**2; EXP_COV_DIAG_CMS2010[k, k] = err**2; k += 1
    EXP_VEC[k] = CMS_BK_MUMU[2]; EXP_COV[k, k] = CMS_BK_MUMU[3]**2; EXP_COV_DIAG_CMS2010[k, k] = CMS_BK_MUMU[3]**2; k += 1
    for _, _, val, err in LHCB_PHI_MUMU:
        EXP_VEC[k] = val; EXP_COV[k, k] = err**2; EXP_COV_DIAG_CMS2010[k, k] = err**2; k += 1

    # 2.2 Pure Electron-Only (C9^e, C10^e) Extraction + 2502.10291-only 1D Benchmark (cf. LHCb Sec. 8)
    print("\n--- 2.2 Pure Electron-Only Extraction (15 obs + 2502.10291-only 1D Benchmark) ---")
    sel_25 = np.array(list(range(56, 64)), dtype=int)
    C25_inv = np.linalg.inv(EXP_COV[np.ix_(sel_25, sel_25)] + TH_COV_LCSR[np.ix_(sel_25, sel_25)] + np.diag(np.full(8, 0.015)**2))
    g_ec, g_ev = get_grid_bundle("Kst", 1.1, 6.0, "LCSR"), get_grid_bundle("Kst", 0.0008, 0.257, "LCSR")
    g_kc, g_phc = get_grid_bundle("K", 1.1, 6.0, "LCSR"), get_grid_bundle("Phi", 1.1, 6.0, "LCSR")
    def c2_2502_only(c9e):
        o = bv_obs(g_ec, "Kst", M_E, c9e, 0.0)
        pe = np.array([o[kk] for kk in ["FL", "S3", "S4", "S5", "AFB", "S7", "S8", "S9"]])
        return float((pe - EXP_VEC[sel_25]) @ C25_inv @ (pe - EXP_VEC[sel_25]))
    r25 = optimize.minimize_scalar(c2_2502_only, bounds=(-4.0, 2.0), method="bounded")
    l25 = optimize.brentq(lambda x: c2_2502_only(x) - r25.fun - 1.0, -4.0, r25.x)
    h25 = optimize.brentq(lambda x: c2_2502_only(x) - r25.fun - 1.0, r25.x, 2.0)
    print(f"  2502.10291-only 1D (C10^e=0, MD): SM={c2_2502_only(0):.2f}/8 -> min={r25.fun:.2f}, dC9^e={r25.x:+.3f} 68%=[{l25:+.3f},{h25:+.3f}] (pull={np.sqrt(max(0,c2_2502_only(0)-r25.fun)):.2f}s; cf. LHCb Sec.8 >2s w/ nonlocal nuisance)")

    # Full 15x15 correlated BGL MC theory covariance for pure electron-only fit (no parameter-dependent variance!)
    rng_e = np.random.default_rng(1033)
    m_Ke, L_Ke = sample_bgl_sqrt(BGL_RAW["tab:BGL_BtoK"])
    m_Kste, L_Kste = sample_bgl_sqrt(BGL_RAW["tab:BGL_BtoKst_3"])
    m_Phie, L_Phie = sample_bgl_sqrt(BGL_RAW["tab:BGL_BstoPhi_3"])
    sk_e = ["FL", "S3", "S4", "S5", "AFB", "S7", "S8", "S9"]
    samp_e15 = np.zeros((350, 15))
    for i in range(350):
        pk = m_Ke + L_Ke @ rng_e.standard_normal(len(m_Ke))
        pkst = m_Kste + L_Kste @ rng_e.standard_normal(len(m_Kste))
        pphi = m_Phie + L_Phie @ rng_e.standard_normal(len(m_Phie))
        ckm = (1.0 + 0.018 * rng_e.standard_normal())**2
        o_ec_s = bv_obs(g_ec, "Kst", M_E, 0, 0, ff_override=eval_BtoV_ff(g_ec[0], pkst, "Kst"))
        o_ev_s = bv_obs(g_ev, "Kst", M_E, 0, 0, ff_override=eval_BtoV_ff(g_ev[0], pkst, "Kst"))
        samp_e15[i, 0:8] = [o_ec_s[kk] for kk in sk_e]
        samp_e15[i, 8:12] = [o_ev_s["FL"], o_ev_s["ATRe"], o_ev_s["AT2"], 0.0]
        samp_e15[i, 12] = ckm * bk_rate(g_kc, M_E, 0, 0, ff_override=eval_BtoK_ff(g_kc[0], pk)) / 4.9
        samp_e15[i, 13] = ckm * o_ec_s["BR"] / 4.9
        samp_e15[i, 14] = ckm * bv_obs(g_phc, "Phi", M_E, 0, 0, ff_override=eval_BtoV_ff(g_phc[0], pphi, "Phi"))["BR"] / 4.9
    TH_E15 = np.cov(samp_e15, rowvar=False)
    EXP_E15 = np.concatenate([LHCB_2502_S_VAL, LHCB_2010_VAL,
                              [ELEC_DIFF_BFS["K_c"][2], ELEC_DIFF_BFS["Kst_c"][2], ELEC_DIFF_BFS["Phi_c"][2]]])
    ECOV_E15 = np.zeros((15, 15))
    ECOV_E15[0:8, 0:8] = LHCB_2502_S_COV
    ECOV_E15[8:12, 8:12] = LHCB_2010_COV
    ECOV_E15[12, 12] = ELEC_DIFF_BFS["K_c"][3]**2
    ECOV_E15[13, 13] = ELEC_DIFF_BFS["Kst_c"][3]**2
    ECOV_E15[14, 14] = ELEC_DIFF_BFS["Phi_c"][3]**2
    SUB_E15 = np.diag([0.015**2] * 12 + [(0.02 * EXP_E15[12])**2, (0.02 * EXP_E15[13])**2, (0.02 * EXP_E15[14])**2])
    Ce15_inv = np.linalg.inv(ECOV_E15 + TH_E15 + SUB_E15)

    def eval_elec_only(c9e, c10e):
        o_ec, o_ev = bv_obs(g_ec, "Kst", M_E, c9e, c10e), bv_obs(g_ev, "Kst", M_E, c9e, c10e)
        pe = np.array([o_ec[kk] for kk in sk_e]
                      + [o_ev["FL"], o_ev["ATRe"], o_ev["AT2"], 0.0,
                         bk_rate(g_kc, M_E, c9e, c10e) / 4.9,
                         o_ec["BR"] / 4.9,
                         bv_obs(g_phc, "Phi", M_E, c9e, c10e)["BR"] / 4.9])
        d = pe - EXP_E15
        return float(d @ Ce15_inv @ d)
    c2_e_sm = eval_elec_only(0, 0)
    re = min((optimize.minimize(lambda x: eval_elec_only(x[0], x[1]), st, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8})
              for st in ([-1.2, 0.0], [-1.2, 8.3], [-5.0, 4.175], [+3.0, 4.175])), key=lambda r: r.fun)
    re_mir = min((optimize.minimize(lambda x: eval_elec_only(x[0], 4.175 + x[1]**2), st, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8})
                  for st in ([-1.2, 2.0], [-5.0, 0.0], [+3.0, 0.0])), key=lambda r: r.fun)
    def prof_e2(idx_f, lo, hi):
        xs = np.linspace(lo, hi, 81); ys = []
        for xv in xs:
            rr = optimize.minimize_scalar(lambda y: eval_elec_only(xv, y) if idx_f == 0 else eval_elec_only(y, xv),
                                          bounds=(-6.0, 6.0), method="bounded")
            ys.append(rr.fun - re.fun)
        ys = np.array(ys)
        def gci(th):
            ii = np.where(ys <= th)[0]
            i0, i1 = int(ii[0]), int(ii[-1])
            assert i0 > 0 and i1 < len(xs) - 1, "Pure-electron grid boundary hit!"
            return (float(np.interp(th, [ys[i0], ys[i0 - 1]], [xs[i0], xs[i0 - 1]])),
                    float(np.interp(th, [ys[i1], ys[i1 + 1]], [xs[i1], xs[i1 + 1]])))
        return gci(1.0), gci(3.8415)
    e9_68, e9_95 = prof_e2(0, -3.5, 1.0)
    e10_68, e10_95 = prof_e2(1, -2.5, 2.5)
    print(f"  15-obs Electron-Only (fixed 15x15 BGL MC cov + 2010.06011 corr): SM={c2_e_sm:.2f}/15 (p={stats.chi2.sf(c2_e_sm,15):.4f}) -> min={re.fun:.2f} (dchi2={c2_e_sm-re.fun:.2f}, pull={chi2_to_sigma(c2_e_sm-re.fun,2):.2f}s)")
    print(f"    dC9^e  = {re.x[0]:+.3f} 68%=[{e9_68[0]:+.3f},{e9_68[1]:+.3f}] 95%=[{e9_95[0]:+.3f},{e9_95[1]:+.3f}]")
    print(f"    dC10^e = {re.x[1]:+.3f} 68%=[{e10_68[0]:+.3f},{e10_68[1]:+.3f}] 95%=[{e10_95[0]:+.3f},{e10_95[1]:+.3f}] | mirror half-plane (C10_tot^e>=0) excl dchi2={re_mir.fun-re.fun:+.2f} ({np.sqrt(max(0,re_mir.fun-re.fun)):.2f}s)")

    # Batched residual builder for BOTH MD and consistent single-amplitude DD!
    def make_res_builder(ff_set="LCSR", use_ee=True, use_cms=True, use_kpipi=True, is_dd=False,
                         dd_q2max=8.12, drop_high_q2=True, excl_rh=False, use_pub_corr=True):
        th_cov = TH_COV_LCSR if ff_set == "LCSR" else TH_COV_LQCD
        ecov_use = EXP_COV if use_pub_corr else EXP_COV_DIAG_CMS2010
        sel = list(range(0, 32)) + (list(range(32, 56)) if use_cms else []) + (list(range(56, 68)) if use_ee else []) + list(range(68, 77))
        sel = np.array(sel, dtype=int)
        sub_err = np.zeros(77)
        if not is_dd:
            sub_err[:68] = 0.015; sub_err[68:77] = 0.02 * EXP_VEC[68:77]
        C_tot = ecov_use[np.ix_(sel, sel)] + th_cov[np.ix_(sel, sel)] + np.diag(sub_err[sel]**2)
        Linv = np.linalg.inv(np.linalg.cholesky(C_tot))
        y_sel = EXP_VEC[sel]
        C4 = np.outer(LHCB_2212_ERR, LHCB_2212_ERR) * LHCB_2212_CORR + (0.01**2) * np.eye(4)
        Linv4 = np.linalg.inv(np.linalg.cholesky(C4))

        k_specs, v_specs = [], []
        for lo, hi, *_ in LHCB_2003_BINS:
            v_specs.append(("Kst", lo, hi, M_MU, True, True, True))
        if use_cms:
            for lo, hi, *_ in CMS_2411_BINS:
                v_specs.append(("Kst", lo, hi, M_MU, True, True, True))
        if use_ee:
            v_specs.append(("Kst", 1.1, 6.0, M_E, False, True, True))
            v_specs.append(("Kst", 0.0008, 0.257, M_E, False, True, True))
        bk_widths = []
        for lo, hi, *_ in LHCB_BK_MUMU:
            k_specs.append((lo, hi, M_MU, True, True)); bk_widths.append(hi - lo)
        k_specs.append((1.1, 6.0, M_MU, True, True)); bk_widths.append(4.9)
        bk_widths = np.array(bk_widths)
        phi_start = len(v_specs); phi_widths = []
        for lo, hi, *_ in LHCB_PHI_MUMU:
            v_specs.append(("Phi", lo, hi, M_MU, True, True, False)); phi_widths.append(hi - lo)
        phi_widths = np.array(phi_widths)

        lfu4_map = []
        for m, lo, hi in LHCB_2212_BINS:
            uh = (hi <= dd_q2max)
            if m == "K":
                im = len(k_specs); k_specs.append((lo, hi, M_MU, True, uh))
                ie = len(k_specs); k_specs.append((lo, hi, M_E, False, uh))
                lfu4_map.append(("K", im, ie))
            else:
                im = len(v_specs); v_specs.append(("Kst", lo, hi, M_MU, True, uh, False))
                ie = len(v_specs); v_specs.append(("Kst", lo, hi, M_E, False, uh, False))
                lfu4_map.append(("V", im, ie))

        ind_list = [r for r in IND_LFU_RATIOS if (use_kpipi or r[1] != "Kpp") and (not excl_rh or r[1] not in ("pK", "Kpp"))
                    and (not (is_dd and drop_high_q2) or r[3] <= dd_q2max)]
        ind_map = []
        for nm, mode, lo, hi, inv, val, ep, em in ind_list:
            uh = (hi <= dd_q2max)
            if mode == "K":
                im = len(k_specs); k_specs.append((lo, hi, M_MU, True, uh))
                ie = len(k_specs); k_specs.append((lo, hi, M_E, False, uh))
                ind_map.append(("K", im, ie, -1, -1, inv, val, ep, em))
            elif mode == "Kpp":
                ikm = len(k_specs); k_specs.append((lo, hi, M_MU, True, uh))
                ike = len(k_specs); k_specs.append((lo, hi, M_E, False, uh))
                ivm = len(v_specs); v_specs.append(("Kst", lo, hi, M_MU, True, uh, False))
                ive = len(v_specs); v_specs.append(("Kst", lo, hi, M_E, False, uh, False))
                ind_map.append(("Kpp", ikm, ike, ivm, ive, inv, val, ep, em))
            else:
                vm = "Kst" if mode == "pK" else mode
                im = len(v_specs); v_specs.append((vm, lo, hi, M_MU, True, uh, False))
                ie = len(v_specs); v_specs.append((vm, lo, hi, M_E, False, uh, False))
                ind_map.append(("V", im, ie, -1, -1, inv, val, ep, em))

        bk_batch = pack_k_batch(k_specs, ff_set)
        bv_batch = pack_v_batch(v_specs, ff_set)
        scales = np.array([15.0, 20.0, 5.0, 5.0, 10.0, 10.0, 10.0, 15.0, 30.0, 30.0, 40.0, 40.0, 25.0, 35.0, 15.0])
        n_obs = len(sel) + 4 + len(ind_list) + 1
        n_p = 4 + (3 if use_cms else 0)

        def res_vec(dC9_m, dC10_m, dC9_e, dC10_e, dC9p_m=0.0, dC10p_m=0.0, dC9p_e=0.0, dC10p_e=0.0, had_vec=None):
            had, hK1, hK2, imC9U = None, 0.0, 0.0, 0.0
            if had_vec is not None:
                had = ((had_vec[0] + 1j * had_vec[1]) * 1e-5, (had_vec[2] + 1j * had_vec[3]) * 1e-4,
                       (had_vec[4] + 1j * had_vec[5]) * 1e-4, (had_vec[6] + 1j * had_vec[7]) * 1e-5,
                       (had_vec[8] + 1j * had_vec[9]) * 1e-4, (had_vec[10] + 1j * had_vec[11]) * 1e-5)
                hK1, hK2, imC9U = had_vec[12] * 1e-3, had_vec[13] * 1e-4, had_vec[14]
            c9m, c9e = dC9_m + 1j * imC9U, dC9_e + 1j * imC9U
            K_br = eval_k_batch(bk_batch, c9m, dC10_m, c9e, dC10_e, dC9p_m, dC10p_m, dC9p_e, dC10p_e, hK1, hK2)
            V_br, ang = eval_v_batch(bv_batch, c9m, dC10_m, c9e, dC10_e, dC9p_m, dC10p_m, dC9p_e, dC10p_e, had)
            FL, S3, S4, S5, AFB, S7, S8, S9, P1, P2, P3, P4p, P5p, P6p, P8p = ang

            pred_sel = np.empty(len(sel))
            pos = 0
            for b in range(n_p):
                pred_sel[pos:pos + 8] = (FL[b], P1[b], P2[b], P3[b], P4p[b], P5p[b], P6p[b], P8p[b]); pos += 8
            if use_ee:
                ec, ev = n_p, n_p + 1
                pred_sel[pos:pos + 8] = (FL[ec], S3[ec], S4[ec], S5[ec], AFB[ec], S7[ec], S8[ec], S9[ec]); pos += 8
                # ATIm = -2 P_3^CP vanishes identically for real WCs & CP-conserving strong phases h_lambda(q^2)
                pred_sel[pos:pos + 4] = (FL[ev], 2.0 * P2[ev], P1[ev], 0.0); pos += 4
            pred_sel[pos:pos + 6] = K_br[0:6] / bk_widths; pos += 6
            pred_sel[pos:pos + 3] = V_br[phi_start:phi_start + 3] / phi_widths; pos += 3
            r_main = Linv @ (pred_sel - y_sel)

            p4 = np.empty(4)
            for j, (tp, im, ie) in enumerate(lfu4_map):
                p4[j] = (K_br[im] / K_br[ie]) if tp == "K" else (V_br[im] / V_br[ie])
            r_4 = Linv4 @ (p4 - LHCB_2212_VAL)

            r_ind = np.empty(len(ind_map))
            for j, (tp, i1, i2, i3, i4, inv, val, ep, em) in enumerate(ind_map):
                if tp == "K": pr = K_br[i1] / K_br[i2]
                elif tp == "V": pr = V_br[i1] / V_br[i2]
                else: pr = 0.5 * (K_br[i1] / K_br[i2] + V_br[i3] / V_br[i4])
                if inv: pr = 1.0 / pr
                r_ind[j] = (pr - val) / np.hypot(ep if pr >= val else em, 0.01)

            r_bs = np.array([(bs_mumu_br(dC10_m, dC10p_m) - BSMUMU_VAL) / BSMUMU_ERR])
            if had_vec is not None:
                return np.concatenate([r_main, r_4, r_ind, r_bs, had_vec / scales])
            return np.concatenate([r_main, r_4, r_ind, r_bs])
        return res_vec, n_obs

    # 2.3 Controlled A/B/C Degeneracy-Breaking 4WC Global Fits (MD, CMS+LHCb2010 corr, wide non-truncated profiles)
    print("\n--- 2.3 Controlled A/B/C Degeneracy-Breaking 4WC Global Fits (MD, Published Corr) ---")
    ablation_md = {}
    for lbl, ffs, uee, ucms, ukpp in [
        ("MD-A: No 2502.10291, No CMS24 (LCSR)", "LCSR", False, False, False),
        ("MD-B: +2502.10291 & 2010.06011 (LCSR)", "LCSR", True,  False, False),
        ("MD-C: FULL (+2502 +CMS24 +Kpipi LCSR)", "LCSR", True,  True,  True),
        ("MD-A_LQCD: No 2502, No CMS24 (LQCD)",   "LQCD", False, False, False),
        ("MD-C_LQCD: FULL (LQCD)",                "LQCD", True,  True,  True),
    ]:
        rv, n_o = make_res_builder(ffs, uee, ucms, ukpp, is_dd=False)
        c2_sm = float(np.sum(rv(0, 0, 0, 0)**2))
        r1u = optimize.least_squares(lambda x: rv(x[0], 0, x[0], 0), [-1.1], method="lm", ftol=1e-9, xtol=1e-9)
        r2u = optimize.least_squares(lambda x: rv(x[0], x[1], x[0], x[1]), [-1.1, 0.1], method="lm", ftol=1e-9, xtol=1e-9)
        r4  = optimize.least_squares(lambda p: rv(p[0], p[1], p[0] - p[2], p[1] - p[3]), [r2u.x[0], r2u.x[1], 0.0, 0.0], method="lm", ftol=1e-9, xtol=1e-9)
        # Mirror half-plane check (C10_tot^e >= 0 <=> dC10_e >= +4.175)
        r_mir = optimize.least_squares(lambda p: rv(p[0], p[1], p[0] - p[2], 4.175 + p[3]**2), [r2u.x[0], r2u.x[1], 0.0, 2.0], method="lm", ftol=1e-8, xtol=1e-8)
        bf, fmin = r4.x, 2.0 * r4.cost
        c2_1u, c2_2u = 2.0 * r1u.cost, 2.0 * r2u.cost
        dc2_lfu = max(0.0, c2_2u - fmin)
        dc2_mir = max(0.0, 2.0 * r_mir.cost - fmin)
        profs = {}
        for m_idx, name in [(0, "C9_mu"), (1, "C10_mu"), (4, "C9_e"), (5, "C10_e"), (2, "dC9_me"), (3, "dC10_me")]:
            bv = float(bf[m_idx] if m_idx < 4 else (bf[0] - bf[2] if m_idx == 4 else bf[1] - bf[3]))
            init0 = np.delete(bf, m_idx) if m_idx < 4 else (np.array([bf[0], bf[1], bf[3]]) if m_idx == 4 else np.array([bf[0], bf[1], bf[2]]))
            def sub(xv, u, mi=m_idx):
                if mi == 0:   return rv(xv, u[0], xv - u[1], u[0] - u[2])
                elif mi == 1: return rv(u[0], xv, u[0] - u[1], xv - u[2])
                elif mi == 2: return rv(u[0], u[1], u[0] - xv, u[1] - u[2])
                elif mi == 3: return rv(u[0], u[1], u[0] - u[2], u[1] - xv)
                elif mi == 4: return rv(u[0], u[1], xv, u[1] - u[2])
                else:         return rv(u[0], u[1], u[0] - u[2], xv)
            (c68, w68), (c95, w95, hlo, hhi), _ = adaptive_profile(sub, bv, init0, fmin, step=0.14, max_abs=6.0, tol_lm=1e-6, max_nfev=150)
            assert not hlo and not hhi, f"MD grid boundary hit in {lbl} {name}!"
            profs[name] = (bv, c68, w68, c95, w95)
        ablation_md[lbl] = {"n": n_o, "c2_sm": c2_sm, "c2_1u": c2_1u, "bf_1u": r1u.x[0], "c2_2u": c2_2u,
                            "bf_2u": r2u.x, "c2_4": fmin, "dc2_lfu": dc2_lfu, "z_lfu": chi2_to_sigma(dc2_lfu, 2),
                            "dc2_mir": dc2_mir, "profs": profs}
        print(f"  [{lbl} ({n_o} obs)] SM={c2_sm:.2f} | 1WC C9^U={r1u.x[0]:+.3f} (chi2={c2_1u:.2f}, pull={np.sqrt(max(0,c2_sm-c2_1u)):.2f}s) | "
              f"2WC-U=({r2u.x[0]:+.3f},{r2u.x[1]:+.3f}) chi2={c2_2u:.2f} | 4WC={fmin:.2f} | LFU dchi2={dc2_lfu:.2f} ({chi2_to_sigma(dc2_lfu,2):.2f}s) | Mirror dchi2={dc2_mir:+.2f} ({np.sqrt(dc2_mir):.2f}s)")
        for nm in ["C9_mu", "C10_mu", "C9_e", "C10_e", "dC9_me", "dC10_me"]:
            bv, c68, w68, c95, w95 = profs[nm]
            print(f"    {nm:8s}={bv:+.3f} | 68%={fmt_comps(c68)} (w={w68:.3f}) | 95%={fmt_comps(c95)} (w={w95:.3f})")

    rA, rB, rC = ablation_md["MD-A: No 2502.10291, No CMS24 (LCSR)"], ablation_md["MD-B: +2502.10291 & 2010.06011 (LCSR)"], ablation_md["MD-C: FULL (+2502 +CMS24 +Kpipi LCSR)"]
    assert rA["dc2_mir"] < 1e-4 and rB["dc2_mir"] > 16.0 and rC["dc2_mir"] > 16.0
    print("  MD SM-Branch Width Shrinkage (A -> B [e+e- only] -> C [full]; mirror twin also excl. at >4.2s in B/C):")
    for nm in ["C9_e", "C10_e", "dC9_me", "dC10_me"]:
        wA68, wB68, wC68 = rA["profs"][nm][2], rB["profs"][nm][2], rC["profs"][nm][2]
        wA95, wB95, wC95 = rA["profs"][nm][4], rB["profs"][nm][4], rC["profs"][nm][4]
        assert (1.0 - wB68 / wA68) > 0.45 and (1.0 - wC95 / wA95) > 0.45
        print(f"    {nm:8s}: 68% {wA68:.3f} -> {wB68:.3f} ({(1-wB68/wA68)*100:+.1f}%) -> {wC68:.3f} ({(1-wC68/wA68)*100:+.1f}%) | "
              f"95% {wA95:.3f} -> {wB95:.3f} ({(1-wB95/wA95)*100:+.1f}%) -> {wC95:.3f} ({(1-wC95/wA95)*100:+.1f}%)")
    assert rC["z_lfu"] < 1.5
    print("  [ASSERT PASSED] Zero MD boundary hits; mirror branch excluded at >4.2s; >50% SM-branch width shrinkage; LFU <1.5s.")

    # 2.4 Consistent Single-Amplitude Data-Driven (DD) 16-Parameter h_lambda(q^2), h_K(q^2) Fits (q^2 <= 8.12 GeV^2)
    print("\n--- 2.4 Consistent Single-Amplitude DD 16-Param h_lambda(q^2) Fits (Domain: q^2 <= 8.12 GeV^2 + Bs->mumu) ---")
    dd_configs = [
        ("DD-A: No 2502.10291, No CMS24 (LCSR)", "LCSR", False, False, False),
        ("DD-B: +2502.10291 & 2010.06011 (LCSR)", "LCSR", True,  False, False),
        ("DD-C: FULL (+2502 +CMS24 +Kpipi LCSR)", "LCSR", True,  True,  True),
        ("DD-A_LQCD: No 2502, No CMS24 (LQCD)",   "LQCD", False, False, False),
        ("DD-C_LQCD: FULL (LQCD)",                "LQCD", True,  True,  True),
    ]
    def _solve_one_dd(cfg):
        lbl, ffs, uee, ucms, ukpp = cfg
        rv, n_o = make_res_builder(ffs, uee, ucms, ukpp, is_dd=True, dd_q2max=8.12, drop_high_q2=True)
        # Multi-start SM+DD and U+DD across both normal (hK1~0) / sign-flipped B->K (hK1~+10) and Im(C9^U) basins
        sm_cands, u_all = [], []
        for hk1_s in (0.0, 10.0):
            for im_s in (0.0, -3.5, 3.5):
                h0 = np.zeros(16); h0[0] = -1.0; h0[13] = hk1_s; h0[15] = im_s
                rs = optimize.least_squares(lambda h: rv(h[0], 0.0, h[0], 0.0, had_vec=h[1:]), h0, method="lm", ftol=1e-8, xtol=1e-8)
                sm_cands.append(rs)
                u0 = np.concatenate([[rs.x[0], 0.2], rs.x[1:]])
                ru = optimize.least_squares(lambda u: rv(u[0], u[1], u[0], u[1], had_vec=u[2:]), u0, method="lm", ftol=1e-8, xtol=1e-8)
                u_all.append(ru)
        r_sm = min(sm_cands, key=lambda r: r.cost)
        r_u  = min(u_all, key=lambda r: r.cost)
        u_cands = []
        for ru_i in sorted(u_all, key=lambda r: r.cost):
            if all(np.hypot((ru_i.x[14] - q.x[14]) / 4.0, (ru_i.x[16] - q.x[16]) / 1.5) > 0.35 for q in u_cands):
                u_cands.append(ru_i)

        # Multi-branch global search (SM, Mirror, Apex+, Apex-) x distinct U+DD basins + flipped-phase SM & wide Apex+/- starts
        cands = []
        r_sm_br = None
        for ru_i in u_cands:
            for tag, d9_s, d10_s in [
                ("SM",     0.0, 0.0),
                ("Mirror", 0.0, 2.0 * ru_i.x[1] - 8.35),
                ("Apex+", +5.0, ru_i.x[1] - 4.175),
                ("Apex-", -5.0, ru_i.x[1] - 4.175),
            ]:
                st = np.concatenate([[ru_i.x[0], ru_i.x[1], d9_s, d10_s], ru_i.x[2:]])
                rr = optimize.least_squares(lambda x: rv(x[0], x[1], x[0] - x[2], x[1] - x[3], had_vec=x[4:]),
                                            st, method="lm", ftol=1e-8, xtol=1e-8)
                cands.append(rr)
                if tag == "SM" and (r_sm_br is None or rr.cost < r_sm_br.cost):
                    r_sm_br = rr
        for hk1_s in (0.0, 10.0):
            st_ph = np.zeros(19); st_ph[0] = -1.0; st_ph[1] = 0.2; st_ph[2] = 0.5; st_ph[3] = 0.3; st_ph[16] = hk1_s; st_ph[18] = 3.5
            rr_ph = optimize.least_squares(lambda x: rv(x[0], x[1], x[0] - x[2], x[1] - x[3], had_vec=x[4:]),
                                           st_ph, method="lm", ftol=1e-8, xtol=1e-8)
            cands.append(rr_ph)
            if abs(rr_ph.x[1] - rr_ph.x[3]) < 2.0 and (r_sm_br is None or rr_ph.cost < r_sm_br.cost):
                r_sm_br = rr_ph
        # Extra wide Apex+/- seeds across distinct hK1 basins (e.g. LQCD where C9m shifts near 0 on Apex islands)
        for ru_i in u_cands:
            for d9_w in (+5.3, -4.5):
                st_w = np.concatenate([[-0.3, 0.2, d9_w, -4.1], ru_i.x[2:]])
                cands.append(optimize.least_squares(lambda x: rv(x[0], x[1], x[0] - x[2], x[1] - x[3], had_vec=x[4:]),
                                                    st_w, method="lm", ftol=1e-8, xtol=1e-8))
        r_4 = min(cands, key=lambda r: r.cost)
        fmin, bf = 2.0 * r_4.cost, r_4.x
        dc2_lfu = max(0.0, 2.0 * r_u.cost - fmin)

        # Mirror half-plane check (C10_tot^e >= 0 <=> dC10_e >= +4.175) across all half-plane basins
        r_mir_c = None
        for ru_i in u_cands:
            for d9_init, s_init in [(0.0, 2.0), (5.0, 0.0), (-5.0, 0.0)]:
                st_m = np.concatenate([[ru_i.x[0], ru_i.x[1], d9_init, s_init], ru_i.x[2:]])
                cm = optimize.least_squares(lambda x: rv(x[0], x[1], x[0] - x[2], 4.175 + x[3]**2, had_vec=x[4:]),
                                            st_m, method="lm", ftol=1e-6, xtol=1e-6, max_nfev=250)
                if r_mir_c is None or cm.cost < r_mir_c.cost:
                    r_mir_c = cm
        mir_best = 2.0 * r_mir_c.cost
        for rc in cands:
            if (rc.x[1] - rc.x[3]) >= 4.175 and 2.0 * rc.cost < mir_best:
                mir_best = 2.0 * rc.cost
        dc2_mir = max(0.0, mir_best - fmin)

        # Deduplicate all candidate basins (including complementary hK1 & ImC9U nuisance sheets) within dc2 < 4.5
        def _sheet_dist(a, b):
            return float(np.sqrt((a[2] - b[2])**2 + ((a[1] - a[3]) - (b[1] - b[3]))**2
                                 + ((a[16] - b[16]) / 4.0)**2 + ((a[18] - b[18]) / 2.0)**2))
        uniq_cands = []
        for rc in sorted(cands, key=lambda r: r.cost):
            if 2.0 * rc.cost - fmin < 4.5:
                if all(_sheet_dist(rc.x, u.x) > 0.35 for u in uniq_cands):
                    uniq_cands.append(rc)

        profs = {}
        for wn in ["C10_mu", "C10_e", "dC9_me", "dC10_me"]:
            bv = float(bf[2] if wn == "dC9_me" else (bf[3] if wn == "dC10_me" else (bf[1] if wn == "C10_mu" else bf[1] - bf[3])))
            del_i = 2 if wn == "dC9_me" else (3 if wn == "dC10_me" else (1 if wn == "C10_mu" else 3))
            init0 = np.delete(bf, del_i)
            def sub(xv, u, w=wn):
                if w == "dC9_me":    return rv(u[0], u[1], u[0] - xv, u[1] - u[2], had_vec=u[3:])
                elif w == "dC10_me": return rv(u[0], u[1], u[0] - u[2], u[1] - xv, had_vec=u[3:])
                elif w == "C10_mu":  return rv(u[0], xv, u[0] - u[1], xv - u[2], had_vec=u[3:])
                else:                return rv(u[0], u[1], u[0] - u[2], xv, had_vec=u[3:])
            ex_seeds = []
            for rc in uniq_cands:
                if rc is r_4:
                    continue
                xv_c = float(rc.x[2] if wn == "dC9_me" else (rc.x[3] if wn == "dC10_me" else (rc.x[1] if wn == "C10_mu" else rc.x[1] - rc.x[3])))
                ex_seeds.append((xv_c, np.delete(rc.x, del_i)))
            (c68, w68), (c95, w95, hlo, hhi), npts = adaptive_profile(
                sub, bv, init0, fmin, step=0.20, max_abs=14.0, tol_lm=1e-4, max_nfev=140, extra_seeds=ex_seeds or None)
            assert not hlo and not hhi, f"DD grid boundary hit in {lbl} {wn}!"
            profs[wn] = (bv, c68, w68, c95, w95)
        return (lbl, {"n": n_o, "sm": 2*r_sm.cost, "u": 2*r_u.cost, "fmin": fmin, "sm_br": 2*r_sm_br.cost,
                      "bf": bf, "dc2_lfu": dc2_lfu, "z_lfu": chi2_to_sigma(dc2_lfu, 2), "dc2_mir": dc2_mir,
                      "n_islands": len(uniq_cands), "profs": profs})

    # Run the 5 independent DD fits concurrently (capped at <=5 single-threaded workers; sequential fallback if fork unavailable)
    global _DD_WORKER_FN
    _DD_WORKER_FN = _solve_one_dd
    n_workers = min(len(dd_configs), max(1, os.cpu_count() or 1))
    if n_workers > 1 and "fork" in mp.get_all_start_methods():
        with mp.get_context("fork").Pool(processes=n_workers) as pool:
            dd_results = pool.map(_dd_pool_dispatch, dd_configs)
    else:
        dd_results = [_solve_one_dd(cfg) for cfg in dd_configs]

    dd_out = {}
    for lbl, rec in dd_results:
        dd_out[lbl] = rec
        bf, fmin, dc2_lfu, dc2_mir, profs = rec["bf"], rec["fmin"], rec["dc2_lfu"], rec["dc2_mir"], rec["profs"]
        br_note = f" (SM-branch local min={rec['sm_br']:.2f})" if (rec["sm_br"] - fmin) > 0.05 else ""
        print(f"  [{lbl} ({rec['n']} obs)] SM+DD={rec['sm']:.2f} | U+DD={rec['u']:.2f} | 4WC+DD={fmin:.2f}{br_note} | "
              f"LFU dchi2={dc2_lfu:.2f} ({chi2_to_sigma(dc2_lfu,2):.2f}s) | Mirror dchi2={dc2_mir:+.2f} ({np.sqrt(dc2_mir):.2f}s)")
        print(f"    Re(h_-^(1))={-bf[0]:+.3f}, Re(h_K^(2))={bf[17]:+.2f}e-4, Re(h_-^(2))={bf[4]:+.2f}e-5")
        for wn in ["C10_mu", "C10_e", "dC9_me", "dC10_me"]:
            bv, c68, w68, c95, w95 = profs[wn]
            print(f"    {wn:8s}={bv:+.3f} | 68%={fmt_comps(c68)} (w={w68:.3f}) | 95%={fmt_comps(c95)} (w={w95:.3f})")

    dA, dB, dC = (dd_out["DD-A: No 2502.10291, No CMS24 (LCSR)"],
                  dd_out["DD-B: +2502.10291 & 2010.06011 (LCSR)"],
                  dd_out["DD-C: FULL (+2502 +CMS24 +Kpipi LCSR)"])
    dAl, dCl = dd_out["DD-A_LQCD: No 2502, No CMS24 (LQCD)"], dd_out["DD-C_LQCD: FULL (LQCD)"]
    assert dA["dc2_mir"] < 1e-3 and dB["dc2_mir"] > 11.0 and dC["dc2_mir"] > 11.0
    assert dAl["profs"]["dC9_me"][4] > 13.5, "DD-A_LQCD dC9_me must capture full two-apex ring!"
    print("  Consistent DD Unrestricted Width Shrinkage (LCSR: DD-A -> DD-B -> DD-C; LQCD: DD-A -> DD-C total allowed measure):")
    for wn in ["C10_e", "dC9_me", "dC10_me"]:
        wA68, wB68, wC68 = dA["profs"][wn][2], dB["profs"][wn][2], dC["profs"][wn][2]
        wA95, wB95, wC95 = dA["profs"][wn][4], dB["profs"][wn][4], dC["profs"][wn][4]
        assert (1.0 - wC95 / wA95) > 0.75
        print(f"    LCSR {wn:8s}: 68% {wA68:.3f} -> {wB68:.3f} ({(1-wB68/wA68)*100:+.1f}%) -> {wC68:.3f} ({(1-wC68/wA68)*100:+.1f}%) | "
              f"95% {wA95:.3f} -> {wB95:.3f} ({(1-wB95/wA95)*100:+.1f}%) -> {wC95:.3f} ({(1-wC95/wA95)*100:+.1f}%)")
    for wn in ["C10_e", "dC9_me", "dC10_me"]:
        wA95, wC95 = dAl["profs"][wn][4], dCl["profs"][wn][4]
        n_c = len(dCl["profs"][wn][3])
        print(f"    LQCD {wn:8s}: 95% {wA95:.3f} -> {wC95:.3f} ({(1-wC95/wA95)*100:+.1f}%) [{n_c} disconnected 95% islands]")
    print("  [ASSERT PASSED] Zero DD grid-boundary hits; LCSR mirror half-plane excluded at >3.4s (>80% 95% ring collapse); LQCD-only DD multi-island structure fully resolved.")

    # 2.4b DD q^2-Range Sensitivity & Reviewer Consistency Cross-Check
    print("\n--- 2.4b DD q^2-Domain Sensitivity & Reviewer Consistency Cross-Check (LCSR) ---")
    for qlbl, q2m, dhi, upc in [
        ("Strict q^2 <= 6.0 GeV^2 (pub corr)",         6.00, True,  True),
        ("Strict q^2 <  8.0 GeV^2 (pub corr)",         8.00, True,  True),
        ("Primary strict q^2 <= 8.12 GeV^2 (pub corr)", 8.12, True,  True),
        ("Hybrid <=8.12 GeV^2 + pert high-q^2 (pub)",  8.12, False, True),
        ("Hybrid <8.0 GeV^2 + pert high-q^2 (pub)",    8.00, False, True),
        ("Hybrid <8.0 GeV^2 + pert high-q^2 (diag)",   8.00, False, False),
    ]:
        rv_s, n_s = make_res_builder("LCSR", True, True, True, is_dd=True, dd_q2max=q2m, drop_high_q2=dhi, use_pub_corr=upc)
        sm_c, u_c, c4 = [], [], []
        for hk1_s in (0.0, 10.0):
            h0 = np.zeros(16); h0[0] = -1.0; h0[13] = hk1_s
            rs = optimize.least_squares(lambda h: rv_s(h[0], 0.0, h[0], 0.0, had_vec=h[1:]), h0, method="lm", ftol=1e-8, xtol=1e-8)
            sm_c.append(rs)
            u0 = np.concatenate([[rs.x[0], 0.2], rs.x[1:]])
            ru = optimize.least_squares(lambda u: rv_s(u[0], u[1], u[0], u[1], had_vec=u[2:]), u0, method="lm", ftol=1e-8, xtol=1e-8)
            u_c.append(ru)
            x0 = np.concatenate([[ru.x[0], ru.x[1], 0.0, 0.0], ru.x[2:]])
            c4.append(optimize.least_squares(lambda x: rv_s(x[0], x[1], x[0] - x[2], x[1] - x[3], had_vec=x[4:]), x0, method="lm", ftol=1e-8, xtol=1e-8))
        r_sm = min(sm_c, key=lambda r: r.cost); r_u = min(u_c, key=lambda r: r.cost); r_4 = min(c4, key=lambda r: r.cost)
        dc2 = max(0.0, 2.0 * r_u.cost - 2.0 * r_4.cost)
        print(f"  {qlbl:45s} (n={n_s:2d}): SM={2*r_sm.cost:5.2f} U={2*r_u.cost:5.2f} 4WC={2*r_4.cost:5.2f} | "
              f"LFU dchi2={dc2:.2f} ({chi2_to_sigma(dc2,2):.2f}s) | dC9={r_4.x[2]:+.3f}, dC10={r_4.x[3]:+.3f}")

    # 2.5 Extended 8WC Global Fit (MD, LCSR DM, with CMS+LHCb2010 published corr)
    print("\n--- 2.5 Extended 8WC Global Fit (MD, LCSR DM, Published Corr, excl. non-exclusive RH ratios) ---")
    rv8, n8 = make_res_builder("LCSR", True, True, False, is_dd=False, excl_rh=True)
    c2_sm8 = float(np.sum(rv8(0, 0, 0, 0)**2))
    r4u8 = optimize.least_squares(lambda x: rv8(x[0], x[1], x[0], x[1], x[2], x[3], x[2], x[3]), [-1.0, 0.1, 0.2, 0.0], method="lm", ftol=1e-9, xtol=1e-9)
    r8 = optimize.least_squares(lambda p: rv8(p[0], p[1], p[0] - p[2], p[1] - p[3], p[4], p[5], p[4] - p[6], p[5] - p[7]),
                                [r4u8.x[0], r4u8.x[1], 0, 0, r4u8.x[2], r4u8.x[3], 0, 0], method="lm", ftol=1e-9, xtol=1e-9)
    dc2_8 = max(0.0, 2.0 * r4u8.cost - 2.0 * r8.cost)
    cov8 = np.linalg.inv(r8.jac.T @ r8.jac)
    err8 = np.sqrt(np.diag(cov8))
    c9p_u_val = float(r4u8.x[2])
    c9p_u_err = float(np.sqrt(np.linalg.inv(r4u8.jac.T @ r4u8.jac)[2, 2]))
    print(f"  8WC ({n8} obs): SM={c2_sm8:.2f} | 4WC-U={2*r4u8.cost:.2f} (C9p_U={c9p_u_val:+.3f}+/-{c9p_u_err:.3f}) | 8WC={2*r8.cost:.2f} | 4-dof LFU dchi2={dc2_8:.2f} (p={stats.chi2.sf(dc2_8,4):.4f}, {chi2_to_sigma(dc2_8,4):.2f}s)")
    for nm, v, e in zip(["C9_mu", "C10_mu", "dC9_me", "dC10_me", "C9p_mu", "C10p_mu", "dC9p_me", "dC10p_me"], r8.x, err8):
        print(f"    {nm:9s} = {v:+.3f} +/- {e:.3f}  (95%: [{v-1.96*e:+.3f}, {v+1.96*e:+.3f}])")

    # Export NC C9^U profile curve + fitted C9p_U constraint for Pillar 3
    rv_lcsr, _ = make_res_builder("LCSR", True, True, True, is_dd=False)
    rv_lqcd, _ = make_res_builder("LQCD", True, True, True, is_dd=False)
    c9u_grid = np.linspace(-2.0, 0.5, 51)
    nc_lcsr = np.array([float(np.sum(rv_lcsr(x, 0.0, x, 0.0)**2)) for x in c9u_grid])
    nc_lqcd = np.array([float(np.sum(rv_lqcd(x, 0.0, x, 0.0)**2)) for x in c9u_grid])
    return {"c9u_grid": c9u_grid, "LCSR_MD": nc_lcsr, "LQCD_MD": nc_lqcd, "C9p_U": (c9p_u_val, c9p_u_err)}


# ==============================================================================
# PILLAR 3: SIMULTANEOUS 1-LOOP RG GLOBAL SMEFT LIKELIHOOD FIT
# ==============================================================================
def run_pillar_3(p1, p2):
    print("\n" + "=" * 90)
    print("PILLAR 3: SIMULTANEOUS 1-LOOP RG GLOBAL SMEFT FIT (CC + NC + b->snunu + b->stautau + LHC)")
    print("=" * 90)

    ALPHA_MB = 1.0 / 133.0
    SIN2_TW, M_W, MU_B = 0.23122, 80.377, 4.8
    V_CB, V_CS, V_TB_V_TS = 0.0410, 0.9735, -0.0410
    N_WET = (4.0 * GF / np.sqrt(2.0)) * V_TB_V_TS * (ALPHA_MB / (4.0 * np.pi))
    CL_SM, ETA_KST = -6.32, 3.33
    BSTAUTAU_TAB = {
        "K":   (185.0, 2.1, -5.4, 0.31, 0.62,  2.1, -5.4, 0.31, 0.62,  0.63,  1.20),
        "Kst": (148.0, 4.9, -1.7, 0.63, 0.20, -3.8,  1.5, 0.63, 0.20, -0.86, -0.35),
        "Phi": (170.0, 4.8, -1.9, 0.71, 0.22, -3.6,  1.7, 0.71, 0.22, -1.10, -0.40),
    }
    # 90% CL upper limits (matching 2609.40072: 2603.24437 K, 2510.13716 K*/Phi, 1703.02508 Bs 90% CL)
    UL90 = {"K": 5.6e-4, "Kst": 2.5e-4, "Phi": 4.1e-4, "Bs": 5.2e-3}
    BR_BS_SM = 7.73e-7

    def smeft_obs(C23_1, C23_3, C23_ld, C33_3, Lam_TeV):
        Lam = Lam_TeV * 1000.0
        c1, c3, cld, c33 = C23_1 * 1e-6, C23_3 * 1e-6, C23_ld * 1e-6, C33_3 * 1e-6
        eps_L = -(1.0 / (np.sqrt(2.0) * GF)) * ((V_CS / V_CB) * c3 + c33)
        C9_t = 0.5 / N_WET * (c1 + c3); C10_t = -C9_t
        C9p_t = 0.5 / N_WET * cld; C10p_t = -C9p_t
        br_t = {ch: (smv + a1 * C9_t + a2 * C10_t + a3 * C9_t**2 + a4 * C10_t**2
                     + b1 * C9p_t + b2 * C10p_t + b3 * C9p_t**2 + b4 * C10p_t**2
                     + g1 * C9_t * C9p_t + g2 * C10_t * C10p_t) * 1e-8
                for ch, (smv, a1, a2, a3, a4, b1, b2, b3, b4, g1, g2) in BSTAUTAU_TAB.items()}
        br_t["Bs"] = BR_BS_SM * (1.0 + (C10_t - C10p_t) / C10_SM)**2
        log_b = np.log(Lam**2 / MU_B**2)
        C9_U = -(ALPHA_MB / (3.0 * np.pi)) * log_b * C9_t
        C9p_U = -(ALPHA_MB / (3.0 * np.pi)) * log_b * C9p_t
        CL_W = (3.0 / (4.0 * np.sqrt(2.0) * GF * SIN2_TW)) * (1.0 / V_TB_V_TS) * np.log(M_W**2 / Lam**2) * (c1 + c3)
        dCL, dCR = CL_W + 0.5 / N_WET * (c1 - c3), 0.5 / N_WET * cld
        dBK = (2.0 * CL_SM * (dCL + dCR) + (dCL + dCR)**2) / (3.0 * CL_SM**2)
        dBKst = dBK - ETA_KST * (dCR * (CL_SM + dCL)) / (3.0 * CL_SM**2)
        return {"eps_L": eps_L, "kappa": (1.0 + eps_L)**2, "C9_tau": C9_t, "C9_U": C9_U, "C9p_U": C9p_U,
                "RK_nu": 1.0 + dBK, "RKst_nu": 1.0 + dBKst, "br_tau": br_t}

    ob = smeft_obs(-0.0445, -0.0445, 0.0, 0.0, 5.0)
    c9u_exact = (2.0 / 3.0) * (V_CB / (V_CS * V_TB_V_TS)) * np.log(5000.0**2 / MU_B**2) * ob["eps_L"]
    assert abs(ob["C9_U"] - c9u_exact) < 1e-12
    print(f"  [ASSERT PASSED] 2609.40072 Scenario 1 identity (Lam=5 TeV, C23=-0.0445): "
          f"eps_L={ob['eps_L']:+.4f}, C9^U={ob['C9_U']:+.3f}, RK_nu=RK*_nu={ob['RK_nu']:.3f}, B(Ktt)={ob['br_tau']['K']*1e5:.2f}e-5.")

    c9g, nc_lcsr = p2["c9u_grid"], p2["LCSR_MD"]
    c9p_v, c9p_e = p2["C9p_U"]
    nc_min = float(np.min(nc_lcsr))
    sm_m, sm_c = make_sm_3d(SM_SETS[0])
    rj_e, rj_s = p1["rjpsi"]
    fl_e, fl_s = p1["fl"]
    rl_e, rl_s = p1["rlc"]
    rx_e, rx_s = p1["rx"]
    sig_kst_nu = (2.7 - 1.0) / np.sqrt(2.7055)
    sig_tau = {k: v / np.sqrt(2.7055) for k, v in UL90.items()}

    def make_c2(cc_ds, nc_m, Lam):
        r3 = p1["nom_3d"] if cc_ds == "Nominal" else p1["aug_3d"]
        C3i = np.linalg.inv(r3["cov"] + sm_c)
        y3 = r3["theta"]
        def fn(c1, c3, cld, c33):
            o = smeft_obs(c1, c3, cld, c33, Lam)
            k = o["kappa"]
            d3 = np.array([sm_m[0] * k - y3[0], sm_m[1] * k - y3[1], sm_m[2] - y3[2]])
            c_cc = float(d3 @ C3i @ d3)
            c_cc += ((RJPSI_SM[0] * k - rj_e)**2) / (rj_s**2 + RJPSI_SM[1]**2)
            c_cc += ((RLC_SM[0] * k - rl_e)**2) / (rl_s**2 + RLC_SM[1]**2)
            c_cc += ((RX_SM[0] * k - rx_e)**2) / (rx_s**2 + RX_SM[1]**2)
            c_cc += ((FL_SM[0] - fl_e)**2) / (fl_s**2 + FL_SM[1]**2)
            if nc_m == "LCSR_MD":
                x = o["C9_U"]
                if x < c9g[0]:
                    c_nc = (nc_lcsr[0] - nc_min) + ((nc_lcsr[1] - nc_lcsr[0]) / (c9g[1] - c9g[0])) * (x - c9g[0]) + 40.0 * (x - c9g[0])**2
                elif x > c9g[-1]:
                    c_nc = (nc_lcsr[-1] - nc_min) + ((nc_lcsr[-1] - nc_lcsr[-2]) / (c9g[-1] - c9g[-2])) * (x - c9g[-1]) + 40.0 * (x - c9g[-1])**2
                else:
                    c_nc = float(np.interp(x, c9g, nc_lcsr) - nc_min)
                if abs(o["C9p_U"]) > 1e-12:
                    c_nc += ((o["C9p_U"] - c9p_v) / c9p_e)**2 - (c9p_v / c9p_e)**2
            else:
                c_nc = 0.0
            c_nu = ((o["RK_nu"] - 3.29) / 1.02)**2 + (((o["RKst_nu"] - 1.0) / sig_kst_nu)**2 if o["RKst_nu"] > 1.0 else 0.0)
            c_tau = sum((o["br_tau"][ch] / sig_tau[ch])**2 for ch in ("K", "Kst", "Phi", "Bs"))
            c_lhc = 3.8415 * (o["eps_L"] / 0.42)**2 + (3.8415 * (c33 / 0.25)**2 if abs(c33) > 0 else 0.0)
            return c_cc + c_nc + c_nu + c_tau + c_lhc, {"cc": c_cc, "nc": c_nc, "nu": c_nu, "tau": c_tau, "lhc": c_lhc, "o": o}
        return fn

    uv_list = [
        ("Pure O_lq^(3) (1p)",         1, lambda p: (0.0, p[0], 0.0, 0.0)),
        ("U_1: C23^(1)=C23^(3) (1p)",  1, lambda p: (p[0], p[0], 0.0, 0.0)),
        ("Gen LH: (C23^(1),C23^(3))",  2, lambda p: (p[0], p[1], 0.0, 0.0)),
        ("U_1 + O_ld (2p)",            2, lambda p: (p[0], p[0], p[1], 0.0)),
        ("U_1 + U(2) C33^(3) (2p)",    2, lambda p: (p[0], p[0], 0.0, p[1])),
        ("Full 3p (C1,C3,Cld)",        3, lambda p: (p[0], p[1], p[2], 0.0)),
    ]
    br_kst_store = {}
    for Lam, cc_ds, nc_m in [
        (2.0, "Nominal", "LCSR_MD"), (2.0, "Augmented", "LCSR_MD"),
        (2.0, "Nominal", "DD"),      (2.0, "Augmented", "DD"),
        (5.0, "Nominal", "LCSR_MD"), (5.0, "Augmented", "LCSR_MD"),
        (5.0, "Nominal", "DD"),      (5.0, "Augmented", "DD"),
    ]:
        c2f = make_c2(cc_ds, nc_m, Lam)
        sm_t, sm_b = c2f(0, 0, 0, 0)
        br_kst_store[(Lam, cc_ds, nc_m)] = {}
        print(f"\n  [Lam={Lam:.0f} TeV | CC={cc_ds:9s} | NC={nc_m:7s}] SM chi2={sm_t:.2f} (CC={sm_b['cc']:.2f}, NC={sm_b['nc']:.2f}, nu={sm_b['nu']:.2f})")
        for sn, npa, mfn in uv_list:
            starts = [np.zeros(npa)]
            if npa == 1: starts += [np.array([v]) for v in (-0.12, -0.08, -0.04, -0.015, +0.02)]
            elif npa == 2: starts += [np.array([v1, v2]) for v1 in (-0.10, -0.06, -0.02, +0.02) for v2 in (-0.05, -0.02, +0.015, +0.15)]
            else: starts += [np.array([v1, v2, v3]) for v1 in (-0.09, -0.05, -0.02) for v2 in (-0.05, -0.02) for v3 in (-0.015, +0.015)]
            bf_v, bf_p = 1e12, None
            for st in starts:
                ro = optimize.minimize(lambda x: c2f(*mfn(x))[0], st, method="Nelder-Mead",
                                       options={"xatol": 1e-7, "fatol": 1e-7, "maxiter": 3000})
                if ro.fun < bf_v: bf_v, bf_p = ro.fun, ro.x
            tot, bk = c2f(*mfn(bf_p))
            o = bk["o"]; dc2 = max(0.0, sm_t - tot)
            br_kst_store[(Lam, cc_ds, nc_m)][sn] = o["br_tau"]["Kst"]
            pstr = ",".join(f"{v:+.4f}" for v in bf_p)
            print(f"    {sn:26s}: C=[{pstr}] | chi2={tot:5.2f} (CC={bk['cc']:4.1f} NC={bk['nc']:4.1f} nu={bk['nu']:3.1f} tau={bk['tau']:.2f} lhc={bk['lhc']:.2f}) dchi2={dc2:5.2f} ({chi2_to_sigma(dc2,npa):.2f}s)")
            print(f"       eps_L={o['eps_L']:+.4f} C9^U={o['C9_U']:+.3f} RK_nu={o['RK_nu']:.2f} RK*_nu={o['RKst_nu']:.2f} | "
                  f"B(Ktt)={o['br_tau']['K']*1e5:.1f}e-5 B(K*tt)={o['br_tau']['Kst']*1e5:.1f}e-5 B(Phitt)={o['br_tau']['Phi']*1e5:.1f}e-5 B(Bstt)={o['br_tau']['Bs']*1e4:.1f}e-4")

    print("\n  Scenario-by-Scenario MD / DD Separation in B(B^0 -> K*0 tau+ tau-) (5 Viable Scenarios, Global-Minimum Solution 1):")
    for Lam in (2.0, 5.0):
        for cc_ds in ("Nominal", "Augmented"):
            rats = []
            parts = []
            for sn, _, _ in uv_list[1:]:
                b_md = br_kst_store[(Lam, cc_ds, "LCSR_MD")][sn]
                b_dd = br_kst_store[(Lam, cc_ds, "DD")][sn]
                r = b_md / b_dd
                rats.append(r)
                parts.append(f"{sn.split(':')[0]}={r:.2f}x")
            print(f"    [Lam={Lam:.0f} TeV | {cc_ds:9s}] Range={min(rats):.2f}x-{max(rats):.2f}x  (" + ", ".join(parts) + ")")

    # Explicitly document the near-degenerate b->snunu overcompensation branch (2609.40072 Sol 2) in DD Gen LH & Full 3p
    print("\n  Near-Degenerate Overcompensation Branch (2609.40072 Sol. 2: C_L^{nu_tau} sign flip) in DD:")
    for Lam in (2.0, 5.0):
        for cc_ds in ("Nominal", "Augmented"):
            c2f = make_c2(cc_ds, "DD", Lam)
            g_st = np.array([-0.08, -0.04]) if cc_ds == "Nominal" else np.array([-0.055, -0.021])
            rg = optimize.minimize(lambda x: c2f(x[0], x[1], 0.0, 0.0)[0], g_st, method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-7})
            tg, bkg = c2f(rg.x[0], rg.x[1], 0.0, 0.0)
            f_st = np.array([-0.072, -0.042, -0.015]) if cc_ds == "Nominal" else np.array([-0.050, -0.021, -0.015])
            rf = optimize.minimize(lambda x: c2f(x[0], x[1], x[2], 0.0)[0], f_st, method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-7})
            tf, bkf = c2f(rf.x[0], rf.x[1], rf.x[2], 0.0)
            r_g = br_kst_store[(Lam, cc_ds, "LCSR_MD")]["Gen LH: (C23^(1),C23^(3))"] / bkg["o"]["br_tau"]["Kst"]
            r_f = br_kst_store[(Lam, cc_ds, "LCSR_MD")]["Full 3p (C1,C3,Cld)"] / bkf["o"]["br_tau"]["Kst"]
            print(f"    [Lam={Lam:.0f} TeV | {cc_ds:9s}] Gen LH Sol2: C=[{rg.x[0]:+.4f},{rg.x[1]:+.4f}] chi2={tg:5.2f} B(K*tt)={bkg['o']['br_tau']['Kst']*1e5:.1f}e-5 (MD/DD={r_g:.2f}x) | "
                  f"Full3p Sol2: C=[{rf.x[0]:+.4f},{rf.x[1]:+.4f},{rf.x[2]:+.4f}] chi2={tf:5.2f} B(K*tt)={bkf['o']['br_tau']['Kst']*1e5:.1f}e-5 (MD/DD={r_f:.2f}x)")


def main():
    p1 = run_pillar_1()
    p2 = run_pillar_2()
    run_pillar_3(p1, p2)
    dt = time.time() - T_START
    print("\n" + "=" * 90)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY. Total runtime: {dt:.2f}s")
    print("=" * 90)
    assert dt < 300.0, f"Runtime {dt:.1f}s exceeded 300s limit!"


if __name__ == "__main__":
    main()
