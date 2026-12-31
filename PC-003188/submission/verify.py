#!/usr/bin/env python3
"""
Standalone verification script for PC-003188 (PC-3188, Issue #14925 revision):
Faint-end luminosity function, completeness-corrected rate bounds,
Paper III <-> Paper I catalog cross-match and SN 2023usp (k=0 vs k=1) sensitivity,
turnover/cutoff hypothesis tests, gap-transient rate crossover & strictly
like-for-like H-alpha emission FWHM separability, and ECSN progenitor
mass-window constraints for local core-collapse supernovae.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. Zero external files, zero network.
"""

import math
import time
import numpy as np
from scipy import optimize, stats

# Extracted directly from Das et al. (2025, Paper I, arXiv:2502.19493, Zenodo DOI:10.5281/zenodo.14538857)
# Exact ZTF names for all 330 SNe in zenodo_metasample.csv (row-aligned with ZTF_CLU_330)
ZTF_CLU_330_NAMES = [
    'ZTF18aaegvyd', 'ZTF18aaqkywr', 'ZTF18aaqpowv', 'ZTF18aaszvfn', 'ZTF18aawgrxz', 'ZTF18aaxzlmy',
    'ZTF18abbpxik', 'ZTF18abbpyvk', 'ZTF18abcpmwh', 'ZTF18abdbysy', 'ZTF18abdfwcy', 'ZTF18abdjmfh',
    'ZTF18abjkryl', 'ZTF18abjndhh', 'ZTF18abjovdz', 'ZTF18abklbam', 'ZTF18abmdpwe', 'ZTF18abnxfve',
    'ZTF18abokyfk', 'ZTF18abrpkdw', 'ZTF18abrzbtb', 'ZTF18abvmlow', 'ZTF18abvvmdf', 'ZTF18abwisaz',
    'ZTF18abxbmcl', 'ZTF18abzrgim', 'ZTF18acbvhit', 'ZTF18aceqrcy', 'ZTF18acrflch', 'ZTF18acrkaks',
    'ZTF18acrtvmm', 'ZTF18acsxkov', 'ZTF18acurdnh', 'ZTF18acurqaw', 'ZTF18acyybvg', 'ZTF18adachwf',
    'ZTF18adazblo', 'ZTF18adbclkd', 'ZTF19aaabzpt', 'ZTF19aadnxnl', 'ZTF19aadnxog', 'ZTF19aailepg',
    'ZTF19aajwkbb', 'ZTF19aaklqoi', 'ZTF19aakpxfm', 'ZTF19aalycsv', 'ZTF19aamftfu', 'ZTF19aamwhat',
    'ZTF19aanfnvl', 'ZTF19aanhhal', 'ZTF19aaniore', 'ZTF19aanqzle', 'ZTF19aanrrqu', 'ZTF19aapafit',
    'ZTF19aapafqd', 'ZTF19aaqxosb', 'ZTF19aarjfqe', 'ZTF19aarykkb', 'ZTF19aatmadu', 'ZTF19aauishy',
    'ZTF19aavrcew', 'ZTF19aavtcjs', 'ZTF19aawgxdn', 'ZTF19aaykqsk', 'ZTF19aayrosj', 'ZTF19aazudta',
    'ZTF19aazyvub', 'ZTF19abaamsd', 'ZTF19abajxet', 'ZTF19abalqkq', 'ZTF19abbnamr', 'ZTF19abbwfgp',
    'ZTF19abctzkc', 'ZTF19abejaiy', 'ZTF19abjrjdw', 'ZTF19abjsmmv', 'ZTF19ablfoqa', 'ZTF19abllxfy',
    'ZTF19abpyqog', 'ZTF19abqhobb', 'ZTF19abqrhvt', 'ZTF19abqrhvy', 'ZTF19abrnjwi', 'ZTF19abwztsb',
    'ZTF19abzmoov', 'ZTF19acalxgp', 'ZTF19acblhxc', 'ZTF19acbpqlh', 'ZTF19acbwejj', 'ZTF19acewuwn',
    'ZTF19acftfav', 'ZTF19acgbkzr', 'ZTF19acgzwbm', 'ZTF19aclobbu', 'ZTF19acnphay', 'ZTF19acrcxri',
    'ZTF19acryurj', 'ZTF19actnwtn', 'ZTF19actnyae', 'ZTF19acvtrxj', 'ZTF19acwrrvg', 'ZTF19acxgwvo',
    'ZTF19acyjjni', 'ZTF19acykzsk', 'ZTF19acytcsg', 'ZTF19adakmbh', 'ZTF20aarenrz', 'ZTF21aaabwem',
    'ZTF21aaagypx', 'ZTF21aabfwwl', 'ZTF21aabygea', 'ZTF21aaeoqxf', 'ZTF21aaeqwov', 'ZTF21aafepon',
    'ZTF21aafkwtk', 'ZTF21aagtqna', 'ZTF21aahgspm', 'ZTF21aaipypa', 'ZTF21aakvroo', 'ZTF21aaluqkp',
    'ZTF21aalxurx', 'ZTF21aanjvng', 'ZTF21aantsla', 'ZTF21aanzcuj', 'ZTF21aaobkmg', 'ZTF21aapkcmr',
    'ZTF21aapliyn', 'ZTF21aaqgmjt', 'ZTF21aaqjmps', 'ZTF21aaqldsj', 'ZTF21aaqugxm', 'ZTF21aaqyifh',
    'ZTF21aaqyuun', 'ZTF21aardvtn', 'ZTF21aasksnl', 'ZTF21aavhnpk', 'ZTF21aaxtzzj', 'ZTF21aazhegf',
    'ZTF21abbomrf', 'ZTF21abcacpa', 'ZTF21abcmzvk', 'ZTF21abcpbqd', 'ZTF21abfiuqf', 'ZTF21abfjaxa',
    'ZTF21abfjdev', 'ZTF21abfoytp', 'ZTF21abgilzj', 'ZTF21abglcxm', 'ZTF21abhhrpj', 'ZTF21abiblpl',
    'ZTF21abioeyq', 'ZTF21abjcjmc', 'ZTF21abjcliz', 'ZTF21abkajar', 'ZTF21ablvzhp', 'ZTF21abnlhxs',
    'ZTF21abnudtb', 'ZTF21abouuat', 'ZTF21abrluay', 'ZTF21abtephz', 'ZTF21abvcxel', 'ZTF21abvcxid',
    'ZTF21acafqtj', 'ZTF21accdiqz', 'ZTF21acceboj', 'ZTF21accwcrh', 'ZTF21acdcxaf', 'ZTF21acdezwk',
    'ZTF21acdoyqt', 'ZTF21acelnth', 'ZTF21acfajbc', 'ZTF21acgpjbx', 'ZTF21acgqhru', 'ZTF21acgrrnl',
    'ZTF21acgunkr', 'ZTF21achkqhi', 'ZTF21achpqlr', 'ZTF21aciiaio', 'ZTF21acissla', 'ZTF21acjglei',
    'ZTF21ackrkqq', 'ZTF21aclmgzk', 'ZTF21acpqqgu', 'ZTF21acqxomi', 'ZTF22aaacxkp', 'ZTF22aaahubo',
    'ZTF22aaaowlo', 'ZTF22aaevwec', 'ZTF22aafsqud', 'ZTF22aagvgwl', 'ZTF22aahhgjh', 'ZTF22aahyqkz',
    'ZTF22aaijrci', 'ZTF22aajipum', 'ZTF22aajutqu', 'ZTF22aajuufc', 'ZTF22aakdbia', 'ZTF22aakdqqg',
    'ZTF22aanrqje', 'ZTF22aaolwsd', 'ZTF22aapargp', 'ZTF22aarskhm', 'ZTF22aarycqo', 'ZTF22aaslyzf',
    'ZTF22aasojye', 'ZTF22aativsd', 'ZTF22aatpwfw', 'ZTF22aattfmb', 'ZTF22aaudjgc', 'ZTF22aavbfhz',
    'ZTF22aavobvq', 'ZTF22aaxzzoc', 'ZTF22aaywnyg', 'ZTF22aazmrpx', 'ZTF22abadzpo', 'ZTF22abbecow',
    'ZTF22abfavpu', 'ZTF22abfwxtr', 'ZTF22abfxkdm', 'ZTF22abgwgsv', 'ZTF22abhsxph', 'ZTF22abitour',
    'ZTF22abkbjsb', 'ZTF22abkhrkd', 'ZTF22ablnrcv', 'ZTF22abmsaxp', 'ZTF22abnujbv', 'ZTF22abpxxil',
    'ZTF22abrexqa', 'ZTF22absqhkw', 'ZTF22abssiet', 'ZTF22abtcsyd', 'ZTF22abtspsw', 'ZTF22abulusd',
    'ZTF22abvaetz', 'ZTF22abxomzd', 'ZTF22abyivoq', 'ZTF22abyivxh', 'ZTF22abyohff', 'ZTF22abyokkf',
    'ZTF22abzdzek', 'ZTF22abzqwmp', 'ZTF22acahbko', 'ZTF23aaaatjn', 'ZTF23aaaigqy', 'ZTF23aaarmtb',
    'ZTF23aaavxye', 'ZTF23aaazdla', 'ZTF23aabngtm', 'ZTF23aabtmzm', 'ZTF23aacdlsh', 'ZTF23aacjetk',
    'ZTF23aackdba', 'ZTF23aackjhs', 'ZTF23aaflnok', 'ZTF23aafumlg', 'ZTF23aagkajy', 'ZTF23aagkutf',
    'ZTF23aagqyym', 'ZTF23aahqvtz', 'ZTF23aaiecnn', 'ZTF23aailjjs', 'ZTF23aaitpjv', 'ZTF23aajrmfh',
    'ZTF23aajsjon', 'ZTF23aakirso', 'ZTF23aamfqxc', 'ZTF23aamqycj', 'ZTF23aamzlzc', 'ZTF23aanymcl',
    'ZTF23aanzmoz', 'ZTF23aaomzth', 'ZTF23aaphnyz', 'ZTF23aaqknaw', 'ZTF23aaqtckr', 'ZTF23aaqwpio',
    'ZTF23aasbvab', 'ZTF23aasrcyv', 'ZTF23aasyvbf', 'ZTF23aaxadel', 'ZTF23aazprcc', 'ZTF23abadrow',
    'ZTF23abascqa', 'ZTF23abaxtlq', 'ZTF23abbsxzs', 'ZTF23abbtkrv', 'ZTF23aberpzw', 'ZTF23abhruov',
    'ZTF23abhyroo', 'ZTF23abhzfww', 'ZTF23abiewbt', 'ZTF23abjwgre', 'ZTF23abkhajf', 'ZTF23abmoxlu',
    'ZTF23abndgbw', 'ZTF23abnogui', 'ZTF23abonlit', 'ZTF23abphqjk', 'ZTF23abqwald', 'ZTF23absdcgi',
    'ZTF23abvommm', 'ZTF24aaabbse', 'ZTF24aaarlvj', 'ZTF24aaasazz', 'ZTF24aabppgn', 'ZTF24aabpzuz',
    'ZTF24aabsmvc', 'ZTF24aadkwni', 'ZTF24aaejehf', 'ZTF24aaejjps', 'ZTF24aaejvcx', 'ZTF24aaemydm',
    'ZTF24aafqzur', 'ZTF24aagiwoi', 'ZTF24aagupsf', 'ZTF24aahalmb', 'ZTF24aahewml', 'ZTF24aahgmyj',
    'ZTF24aahmgck', 'ZTF24aahwfsa', 'ZTF24aajxppf', 'ZTF24aakzive', 'ZTF24aalceob', 'ZTF24aamzqsv',
    'ZTF24aaozxhx', 'ZTF24aaplfjd', 'ZTF24aarajmv', 'ZTF24aarvbxj', 'ZTF24aasktmr', 'ZTF24aatifzm',
]

# 330 ZTF CLU Type IIP SNe: (peakr [M_raw], peakrhost [M_int], peakr_app [m_obs], peakrmjd)
ZTF_CLU_330 = [
    (-17.03, -17.03, 18.0954, 58617.23), (-16.77, -16.77, 18.9818, 59686.36), (-17.42, -17.42, 18.4171, 60458.22),
    (-16.77, -16.77, 18.6543, 59319.35), (-16.49, -16.85, 18.9169, 59410.3), (-15.77, -16.62, 19.4806, 58296.3),
    (-17.47, -18.08, 18.3644, 58301.23), (-18.23, -18.29, 16.7677, 58318.28), (-17.56, -17.56, 16.6387, 58306.24),
    (-15.32, -17.08, 18.1896, 58311.25), (-17.27, -17.27, 16.7151, 58307.24), (-17.63, -18.72, 18.0361, 58319.32),
    (-15.88, -16.3, 17.3679, 58315.38), (-15.88, -17.03, 17.9627, 58324.17), (-17.09, -18.36, 18.0819, 58316.4),
    (-18.0, -18.0, 17.739, 58342.16), (-18.06, -18.06, 16.4774, 58350.17), (-15.94, -15.94, 19.3186, 58414.31),
    (-17.12, -17.12, 17.3148, 58363.37), (-16.49, -16.49, 19.2781, 58374.23), (-15.66, -15.66, 18.9614, 59198.51),
    (-18.02, -18.02, 16.38, 58487.12), (-17.23, -18.02, 18.4056, 58386.16), (-17.45, -17.45, 18.0631, 60487.41),
    (-17.43, -19.19, 17.3162, 58399.51), (-17.49, -17.49, 17.367, 58471.27), (-16.62, -16.8, 17.3415, 58422.36),
    (-16.92, -17.77, 18.9212, 58449.52), (-17.38, -17.38, 18.1801, 58457.27), (-16.51, -16.51, 19.148, 58465.4),
    (-17.55, -17.55, 17.5707, 58450.34), (-16.68, -16.68, 19.0104, 58522.17), (-16.38, -16.38, 19.2413, 58464.54),
    (-14.14, -17.05, 18.8774, 58509.42), (-16.69, -16.69, 19.1195, 58493.54), (-16.82, -16.94, 18.7747, 58493.5),
    (-16.67, -16.67, 18.7394, 58496.44), (-17.28, -17.28, 17.1942, 58495.32), (-15.2, -15.81, 17.8702, 58536.26),
    (-16.87, -16.87, 16.0983, 58572.56), (-18.04, -18.04, 16.7448, 58525.48), (-17.11, -17.11, 18.542, 58526.49),
    (-16.75, -16.75, 18.6825, 58584.38), (-16.24, -17.27, 19.4795, 59541.5), (-17.94, -17.94, 17.3257, 58546.4),
    (-15.27, -15.27, 19.7818, 58604.31), (-17.3, -17.3, 17.9399, 58558.16), (-15.77, -15.83, 16.99, 58606.42),
    (-17.77, -17.77, 18.0165, 58585.23), (-17.23, -17.23, 18.1164, 58578.36), (-17.31, -17.31, 18.3561, 58588.53),
    (-16.03, -16.03, 19.067, 58587.3), (-18.02, -18.02, 17.1306, 58579.29), (-17.05, -17.05, 17.5596, 58597.41),
    (-17.65, -17.65, 18.1664, 58621.44), (-16.64, -16.64, 18.0521, 58596.24), (-16.93, -16.93, 17.9866, 58616.27),
    (-18.17, -18.17, 17.0019, 58621.48), (-16.0, -16.0, 19.4342, 58678.39), (-16.45, -16.45, 18.5891, 58633.25),
    (-17.78, -17.78, 16.9258, 58643.21), (-16.01, -17.89, 18.9996, 58638.32), (-17.39, -17.39, 18.3245, 58645.25),
    (-17.02, -17.02, 18.3119, 58663.24), (-16.18, -17.64, 17.9653, 58658.46), (-16.98, -16.98, 18.1817, 58668.32),
    (-17.13, -17.13, 17.9353, 58671.44), (-17.33, -17.33, 17.8483, 58677.37), (-17.77, -17.77, 16.3282, 58669.26),
    (-14.36, -15.76, 19.555, 58650.31), (-17.4, -17.4, 16.5694, 58682.45), (-18.16, -18.16, 17.1821, 58674.32),
    (-15.49, -15.67, 19.1279, 58652.46), (-15.45, -15.45, 18.9668, 58687.2), (-17.56, -17.56, 17.4595, 58713.17),
    (-17.13, -17.13, 17.561, 58707.17), (-15.93, -15.93, 19.8795, 58695.47), (-15.36, -15.36, 19.4073, 58810.35),
    (-17.22, -17.22, 18.519, 58723.18), (-17.59, -17.59, 16.9657, 58724.18), (-18.09, -18.09, 16.7912, 58727.42),
    (-18.18, -18.18, 17.6302, 58731.42), (-17.2, -17.2, 18.3344, 58741.43), (-16.23, -16.23, 16.3627, 58754.16),
    (-16.68, -16.68, 18.5662, 58758.17), (-15.86, -15.86, 19.7613, 58812.33), (-17.03, -17.21, 17.3765, 58762.39),
    (-16.28, -16.28, 19.0689, 58774.23), (-17.8, -17.8, 16.2378, 58790.1), (-16.96, -16.96, 18.4725, 58797.2),
    (-16.51, -16.51, 17.3774, 58791.2), (-16.73, -16.73, 18.5768, 58793.3), (-16.34, -16.34, 18.4173, 58806.47),
    (-17.63, -17.63, 16.8454, 58798.27), (-14.51, -16.57, 19.5278, 58772.54), (-18.42, -18.42, 17.0451, 58811.11),
    (-18.1, -18.1, 16.8827, 58813.29), (-16.86, -17.35, 18.4022, 58826.55), (-16.88, -16.88, 18.8945, 58859.55),
    (-17.52, -17.58, 17.743, 58812.55), (-18.66, -18.66, 16.7725, 58826.26), (-16.9, -17.2, 17.1757, 58828.13),
    (-16.58, -16.94, 18.8964, 58848.49), (-16.25, -16.31, 18.5846, 58912.24), (-17.6, -17.6, 18.2025, 58855.44),
    (-16.5, -17.9, 18.0362, 58887.07), (-16.55, -16.55, 16.4698, 59443.28), (-16.79, -16.79, 19.0021, 59225.54),
    (-17.43, -17.43, 18.0107, 59228.41), (-15.55, -15.55, 18.3763, 59233.43), (-17.28, -17.28, 17.4132, 59238.44),
    (-17.61, -17.61, 17.3986, 59242.5), (-16.39, -16.39, 18.2314, 59195.47), (-16.18, -16.24, 17.4284, 59249.15),
    (-16.98, -16.98, 18.4435, 59254.49), (-16.84, -16.84, 18.2844, 59307.54), (-17.43, -17.43, 16.9147, 59265.18),
    (-18.34, -18.34, 16.9634, 59270.35), (-17.11, -17.11, 18.6772, 59289.49), (-16.99, -16.99, 18.2819, 59270.39),
    (-16.33, -16.33, 19.1254, 59334.36), (-16.65, -16.65, 19.0198, 59381.26), (-16.44, -16.44, 18.4085, 59290.33),
    (-16.69, -16.69, 18.4438, 59347.41), (-15.34, -15.34, 18.8643, 59330.49), (-17.55, -17.91, 18.1184, 59294.39),
    (-17.11, -17.11, 18.4071, 59306.37), (-15.02, -15.02, 15.5664, 59381.24), (-18.1, -18.1, 17.1256, 59308.29),
    (-16.95, -16.95, 18.8337, 59318.41), (-18.12, -18.12, 16.5155, 59312.19), (-16.25, -16.86, 18.3501, 59377.28),
    (-16.38, -16.38, 18.3337, 59323.26), (-16.42, -16.42, 18.2014, 59197.47), (-15.72, -16.08, 19.8183, 59375.41),
    (-17.33, -17.33, 18.1871, 59329.44), (-16.51, -17.72, 19.0763, 59339.26), (-17.75, -17.75, 18.1266, 59355.24),
    (-15.72, -15.72, 18.4457, 59412.3), (-16.45, -16.45, 18.9825, 59364.45), (-17.62, -17.62, 18.0506, 59369.27),
    (-17.3, -17.72, 18.0267, 59370.25), (-16.82, -17.0, 18.3185, 59385.3), (-15.67, -17.43, 19.4107, 59390.23),
    (-16.99, -16.99, 18.7908, 59402.23), (-16.26, -16.68, 19.5096, 59451.3), (-18.12, -18.12, 17.4709, 59316.42),
    (-15.29, -15.65, 18.2157, 59446.25), (-17.88, -17.88, 17.7262, 59392.4), (-17.3, -17.3, 18.1619, 59407.32),
    (-17.74, -17.74, 17.2903, 59409.22), (-18.02, -18.02, 17.6268, 59409.22), (-17.16, -18.31, 18.6117, 59464.32),
    (-17.01, -17.01, 17.3782, 59429.2), (-18.12, -18.12, 17.0408, 59424.44), (-17.85, -17.85, 15.9709, 59469.45),
    (-18.1, -18.1, 17.2836, 59429.39), (-17.56, -17.56, 16.8735, 59444.4), (-17.01, -17.01, 18.2522, 59484.36),
    (-16.74, -16.86, 18.3157, 59501.18), (-16.36, -16.36, 16.8747, 59456.47), (-17.11, -17.11, 18.6694, 59474.47),
    (-17.11, -17.11, 17.0119, 59482.46), (-16.15, -17.49, 18.6283, 59491.43), (-16.51, -16.51, 17.0666, 59485.46),
    (-17.5, -17.5, 18.2808, 59488.47), (-17.09, -17.09, 18.6259, 59554.43), (-18.24, -18.24, 17.593, 59490.23),
    (-15.51, -15.51, 18.3626, 59493.18), (-17.31, -17.31, 17.9951, 59506.41), (-18.21, -18.21, 17.021, 59499.47),
    (-17.39, -17.39, 18.1577, 59505.28), (-16.63, -16.63, 17.5414, 59570.32), (-16.31, -16.31, 18.2638, 59571.45),
    (-17.77, -17.77, 17.5824, 59505.47), (-17.6, -17.6, 18.1461, 59522.39), (-16.84, -16.84, 17.643, 59517.17),
    (-16.07, -16.37, 17.8141, 59551.53), (-16.4, -17.49, 18.8488, 59539.29), (-16.55, -16.61, 18.0081, 59529.35),
    (-16.38, -16.38, 18.2296, 59521.29), (-16.01, -16.92, 18.4679, 59539.25), (-16.45, -16.63, 18.39, 59549.49),
    (-16.69, -16.69, 18.6081, 59550.4), (-16.55, -16.55, 16.2018, 59622.37), (-15.89, -15.89, 19.1782, 59647.32),
    (-16.8, -16.8, 18.3893, 59669.42), (-17.43, -17.67, 18.324, 59686.39), (-17.0, -17.0, 18.1197, 59698.38),
    (-17.97, -17.97, 17.301, 59699.36), (-17.59, -17.59, 18.0695, 59703.26), (-16.83, -17.62, 18.6831, 59689.43),
    (-16.92, -17.04, 18.7535, 59700.43), (-16.42, -16.54, 18.9161, 59733.27), (-17.56, -17.56, 17.8186, 59731.21),
    (-16.98, -16.98, 18.4525, 59733.21), (-14.42, -14.91, 17.0457, 59790.2), (-17.82, -17.82, 16.9395, 59735.44),
    (-14.27, -15.0, 17.1808, 59772.18), (-18.1, -18.1, 15.8914, 59766.43), (-17.25, -17.25, 18.6192, 59768.32),
    (-16.83, -17.07, 18.7838, 59780.4), (-18.21, -19.18, 16.4302, 59779.4), (-17.05, -17.05, 18.7567, 59804.21),
    (-16.89, -16.89, 18.1879, 59774.45), (-18.15, -18.15, 16.4214, 59786.36), (-16.93, -16.93, 18.8154, 59793.4),
    (-16.63, -16.87, 18.4944, 59808.29), (-17.97, -18.03, 17.4781, 59794.36), (-16.6, -16.6, 18.9937, 59782.42),
    (-18.26, -18.26, 15.8912, 59806.26), (-16.92, -17.28, 18.1064, 59807.23), (-15.42, -15.42, 15.6048, 59804.18),
    (-15.2, -15.2, 18.4653, 59811.45), (-18.65, -18.65, 16.9879, 59833.22), (-16.2, -16.2, 19.3648, 59834.18),
    (-17.1, -17.1, 17.5143, 59843.47), (-16.96, -16.96, 18.0197, 59853.26), (-16.57, -16.57, 17.7465, 59843.28),
    (-17.8, -17.8, 17.1797, 59853.17), (-17.01, -17.01, 18.3643, 59862.45), (-16.34, -16.34, 18.4073, 59869.46),
    (-16.3, -16.48, 17.7667, 59855.5), (-16.02, -16.02, 18.4817, 59915.3), (-16.6, -16.96, 18.4459, 59859.54),
    (-17.15, -17.15, 16.739, 59886.35), (-16.42, -16.42, 16.5358, 59882.42), (-16.74, -17.16, 18.8433, 59893.33),
    (-17.52, -17.52, 16.3126, 59917.18), (-17.4, -17.4, 18.39, 59903.4), (-15.66, -15.72, 18.4006, 59925.47),
    (-17.25, -17.25, 18.0989, 59921.31), (-17.09, -17.09, 14.9127, 59907.39), (-16.85, -17.27, 17.5, 59904.51),
    (-15.44, -15.44, 18.7982, 59965.48), (-16.08, -18.75, 18.5938, 59927.24), (-15.83, -15.83, 16.0161, 59942.27),
    (-17.22, -17.22, 18.4675, 59932.2), (-16.32, -16.32, 18.1301, 59943.5), (-17.22, -17.22, 17.7314, 60002.52),
    (-16.8, -16.8, 18.6325, 59948.23), (-16.84, -16.84, 18.8701, 59951.39), (-16.61, -16.61, 19.2639, 59984.44),
    (-18.51, -18.51, 15.9654, 59958.28), (-17.97, -17.97, 16.3667, 59977.18), (-15.89, -15.89, 19.2634, 60019.39),
    (-17.63, -17.63, 18.1677, 59969.48), (-16.79, -16.79, 17.2857, 59978.43), (-17.27, -17.27, 13.4104, 59999.27),
    (-15.8, -18.35, 19.1443, 59979.22), (-16.69, -16.69, 18.0349, 60005.52), (-17.87, -17.87, 17.6901, 60003.18),
    (-16.27, -16.51, 18.3865, 60009.21), (-14.82, -14.88, 16.9661, 60035.32), (-17.22, -17.22, 18.4006, 60069.17),
    (-17.85, -17.85, 17.4664, 60066.29), (-14.81, -15.42, 19.1594, 60063.29), (-17.24, -17.24, 18.1974, 60067.24),
    (-17.08, -17.08, 18.6082, 60072.22), (-17.07, -17.07, 17.7582, 60078.29), (-16.51, -16.51, 19.1038, 60095.17),
    (-17.91, -17.91, 17.7965, 60074.47), (-12.16, -16.53, 17.7377, 60065.24), (-15.39, -15.39, 15.4818, 60096.96),
    (-17.05, -17.05, 18.6528, 60094.46), (-16.12, -16.12, 19.3125, 60083.49), (-18.57, -18.81, 15.5855, 60099.41),
    (-17.03, -17.03, 18.2375, 60120.26), (-15.81, -15.81, 19.7408, 60178.28), (-17.24, -17.24, 18.2731, 60110.32),
    (-17.0, -17.0, 18.6565, 60126.34), (-16.56, -16.56, 17.3967, 60120.18), (-18.07, -18.07, 17.6575, 60128.31),
    (-16.64, -17.37, 17.8974, 60133.41), (-16.62, -16.62, 19.0313, 60139.27), (-15.61, -15.61, 19.4965, 60145.28),
    (-16.8, -16.8, 18.0771, 60154.44), (-16.78, -16.78, 18.0245, 60189.44), (-15.93, -15.93, 18.8395, 60159.39),
    (-16.88, -16.88, 18.3375, 60190.45), (-17.02, -17.2, 17.9876, 60218.14), (-16.65, -16.65, 18.8781, 60267.44),
    (-17.96, -17.96, 16.7951, 60205.44), (-16.37, -16.37, 17.5304, 60205.43), (-17.07, -17.56, 16.7525, 60199.49),
    (-17.05, -17.05, 18.2307, 60275.51), (-16.66, -16.66, 18.437, 60228.23), (-15.44, -17.08, 19.0592, 60215.43),
    (-17.25, -17.25, 18.6042, 60232.48), (-17.62, -17.62, 18.0439, 60225.5), (-17.36, -17.36, 18.499, 60242.11),
    (-16.7, -16.7, 18.3391, 60297.32), (-17.32, -17.38, 17.9607, 60329.51), (-17.59, -17.59, 16.5186, 60250.51),
    (-16.68, -16.68, 17.9082, 60253.22), (-15.58, -15.58, 16.0426, 60257.49), (-16.79, -16.79, 18.9482, 60261.49),
    (-17.42, -17.42, 18.3182, 60269.27), (-16.72, -16.9, 19.1478, 60289.52), (-16.73, -16.73, 15.4452, 60304.31),
    (-15.57, -15.57, 18.7733, 60307.25), (-17.79, -17.79, 17.307, 60330.28), (-16.49, -16.49, 19.2324, 60354.5),
    (-16.03, -16.03, 19.0286, 60370.57), (-15.52, -15.52, 18.4431, 60384.47), (-16.7, -16.7, 16.5479, 60369.28),
    (-16.15, -16.15, 17.5153, 60332.43), (-17.53, -17.77, 17.3979, 60339.31), (-17.97, -17.97, 17.8897, 60369.48),
    (-16.04, -16.04, 18.8673, 60408.48), (-16.54, -16.54, 16.6254, 60360.4), (-18.01, -18.01, 15.744, 60360.21),
    (-16.72, -16.72, 19.034, 60424.47), (-16.65, -16.65, 18.7866, 60368.3), (-17.47, -17.47, 18.3165, 60388.41),
    (-16.52, -16.52, 18.6054, 60398.45), (-16.6, -16.6, 18.3797, 60410.5), (-16.22, -16.77, 18.9684, 60426.23),
    (-15.76, -16.85, 19.1369, 60406.36), (-15.8, -15.8, 19.5515, 60397.41), (-18.01, -18.01, 16.9087, 60429.37),
    (-17.53, -17.53, 18.0899, 60450.45), (-16.09, -16.09, 19.6348, 60446.4), (-16.29, -16.29, 19.2075, 60489.18),
    (-16.99, -16.99, 15.1127, 60483.34), (-16.0, -16.0, 18.2453, 60503.47), (-16.26, -16.26, 18.9984, 60481.4),
    (-17.56, -17.56, 17.1646, 60483.4), (-17.19, -17.19, 17.9794, 60497.35), (-16.83, -16.83, 18.9133, 60506.33),
]

# Complete Paper III ZTF sample (Das et al. 2026, arXiv:2605.18960, Tables 1, 6, 8)
# Cross-matched against Paper I 330-SN catalog, Paper II Zenodo, ZTF BTS Explorer, ALeRCE, NED, AstroNotes.
# Fields: (ztf_id, iau_name, p3_group, p3_Mr, has_plat_dur_t8, disc_date, ztf1st_date, alerce_r_n, alerce_r_min, excl_reason)
PAPER3_ZTF_CROSSMATCH = [
    # 19 ZTF LLIIP SNe (Paper III Table 1 / ZTF_LLIIP_table.tex)
    ("ZTF22aakdbia", "SN 2022jzc",  "LLIIP",  None,   False, "2022-05-16", "2022-05-16", 20, 17.31, "IN_PAPER_I (M_int=-14.91; omitted from P3 Table 8)"),
    ("ZTF22abssiet", "SN 2022zmb",  "LLIIP", -15.72,  True,  "2022-11-04", "2022-11-04", 16, 18.29, "IN_PAPER_I (M_int=-15.72)"),
    ("ZTF22abtjefa", "SN 2022aaad", "LLIIP", -15.06,  True,  "2022-11-12", "2022-11-12", 56, 15.21, "EXCL_NON_CLU_HOST (anonymous host, z~0.01; commented out in P1 Table B1)"),
    ("ZTF22abvaetz", "SN 2022aang", "LLIIP", -15.44,  False, "2022-11-18", "2022-11-18", 14, 18.78, "IN_PAPER_I (M_int=-15.44)"),
    ("ZTF22abyivoq", "SN 2022acko", "LLIIP", -15.83,  True,  "2022-12-09", "2022-12-09", 43, 16.06, "IN_PAPER_I (M_int=-15.83)"),
    ("ZTF23aabksje", "SN 2023azx",  "LLIIP", -15.56,  False, "2023-01-28", "2023-03-13", 19, 18.05, "EXCL_STEP3_RISE_AND_HOST (ZTF 1st det +44d post-ATLAS, 0 pre-nondets; no named host)"),
    ("ZTF23aackjhs", "SN 2023bvj",  "LLIIP", -14.88,  True,  "2023-02-17", "2023-02-17", 19, 16.97, "IN_PAPER_I (M_int=-14.88; faintest in P1; mislabeled SN 1995al in P1 Table 2)"),
    ("ZTF23aanxrjm", "SN 2023kmk",  "LLIIP", -15.02,  False, "2023-06-13", "2023-06-15", 43, 17.59, "EXCL_NON_CLU_HOST_AND_GAP (no named host, z~0.01; 138d seasonal gap; no P3 plateau)"),
    ("ZTF23aaquhaz", "SN 2023mpz",  "LLIIP", -17.53,  False, "2023-07-09", "2023-07-09", 48, 17.38, "EXCL_NON_CLU_HOST_AND_LUM (anonymous GALEXASC host; P3 Table 8 lists bright Mr=-17.53)"),
    ("ZTF23abgmhgw", "SN 2023vci",  "LLIIP", -15.69,  False, "2023-09-24", "2023-09-24", 10, 20.03, "EXCL_STEP2_MAG (m_r,min=20.03 > 20 mag; disc 20.2; no P3 plateau or named host)"),
    ("ZTF23abnogui", "SN 2023wcr",  "LLIIP", -15.58,  True,  "2023-11-01", "2023-11-01", 46, 16.07, "IN_PAPER_I (M_int=-15.58)"),
    ("ZTF23abpbuha", "SN 2023usp",  "LLIIP", -14.26,  False, "2023-10-03", "2023-11-03",  3, 18.26, "EXCL_STEP3_CONJUNCTION (solar conjunction, AstroNote 2023-270; ZTF +31d post-Gaia, 3 r alerts; no P3 plateau; k=1 sensitivity tested)"),
    ("ZTF23absscow", "SN 2023ywa",  "LLIIP", -15.91,  False, "2023-12-03", "2023-12-11", 17, 18.05, "EXCL_NON_CLU_HOST_AND_GAP (anonymous host; sparse early plateau; no P3 plateau)"),
    ("ZTF24aaasazz", "SN 2024ov",   "LLIIP", -16.03,  False, "2024-01-07", "2024-01-07", 13, 19.05, "IN_PAPER_I (M_int=-16.03; brighter than -16.0)"),
    ("ZTF24aabppgn", "SN 2024wp",   "LLIIP", -15.52,  True,  "2024-01-16", "2024-01-16",  9, 18.52, "IN_PAPER_I (M_int=-15.52)"),
    ("ZTF24aaejecr", "SN 2024btj",  "LLIIP", -16.02,  True,  "2024-02-05", "2024-02-12",  0, None,  "EXCL_NO_R_ALERTS_AND_LUM (0 public ZTF r alerts, 38 g-only; Mr=-16.02 < -16.0)"),
    ("ZTF24aaezido", "SN 2024cro",  "LLIIP", -14.98,  False, "2024-01-16", "2024-04-03",  3, 20.04, "EXCL_STEP2_STEP3_DATE (PS1 disc 20.5; ZTF 1st alert Apr 3 > Apr 1 at r=20.04, 3 r alerts)"),
    ("ZTF24aaplfjd", "SN 2024jxm",  "LLIIP", -16.00,  True,  "2024-05-30", "2024-05-30", 35, 18.41, "IN_PAPER_I (M_int=-16.00; 1st det 2024-05-30)"),
    ("ZTF24abtczty", "SN 2024abfl", "LLIIP", -14.13,  True,  "2024-11-15", "2024-11-14",  0, None,  "EXCL_POST_WINDOW (ZTF forced-phot 1st det Nov 14 2024, 7.5 mo after P1 stated Apr 2024 cutoff)"),
    # 6 Brighter ZTF Type IIP SNe (Paper III Table 6 / ZTF_bright_table.tex)
    ("ZTF19abqhobb", "SN 2019nvm",  "Bright", -17.59, False, "2019-08-19", "2019-08-19", 30, 16.97, "IN_PAPER_I (M_int=-17.59)"),
    ("ZTF20aaynrrh", "SN 2020jfo",  "Bright", -17.48, False, "2020-05-06", "2020-05-06", 50, 14.44, "EXCL_2020_WINDOW (2020 excluded by Paper I; CLU inactive)"),
    ("ZTF20abotkfn", "SN 2020qmp",  "Bright", -17.10, False, "2020-10-31", "2020-10-31", 80, 14.17, "EXCL_2020_WINDOW (2020 excluded by Paper I; CLU inactive)"),
    ("ZTF21abouuat", "SN 2021ucg",  "Bright", -17.56, True,  "2021-07-26", "2021-07-26", 30, 16.87, "IN_PAPER_I (M_int=-17.56)"),
    ("ZTF23absdcgi", "SN 2023zcu",  "Bright", -16.73, False, "2023-12-08", "2023-12-08", 30, 15.45, "IN_PAPER_I (M_int=-16.73)"),
    ("ZTF23abvgvab", "SN 2023abim", "Bright", -17.12, False, "2023-12-25", "2023-12-27", 18, 17.61, "EXCL_NON_CLU_HOST_AND_PLAT (anonymous host z~0.01; BTS dur >29.2d; no P3 plateau)"),
]

# Extracted directly from Das et al. (2026, Paper III, arXiv:2605.18960, ECSN diagnostic & model score tables)
# Each row: (SN_name, phase_days, (HeI7065, MgI4571, CI8727, OI7774, OI8447, CaII_OI, NiII_FeII), published_ECSN_score)
# Coding: +1 = ecsnAgree, -1 = ecsnDisagree, 0 = ecsnMaybe
PAPER3_ZTF_ECSN = [
    ('SN 2023bvj', 296, (1, 0, 0, 1, 1, 0, 0), 0.48),
    ('SN 2024btj', 291, (0, 1, 0, 1, 0, 0, -1), 0.22),
    ('SN 2024btj', 348, (1, 1, 0, 1, 0, 0, -1), 0.43),
    ('SN 2022zmb', 175, (1, 0, 0, -1, -1, 0, 1), 0.0),
    ('SN 2022zmb', 222, (1, 0, 0, 0, -1, 0, 1), 0.22),
    ('SN 2022jzc', 346, (0, 0, 0, 0, 0, 0, 1), 0.04),
    ('SN 2023mpz', 310, (0, 0, 0, 0, 0, 0, 1), 0.04),
    ('SN 2024cro', 180, (0, 0, 0, 0, -1, 0, 0), -0.04),
    ('SN 2024ov', 147, (0, 0, 0, 0, 0, 0, -1), -0.04),
    ('SN 2023wcr', 148, (0, 0, 0, 0, -1, 0, -1), -0.09),
    ('SN 2023wcr', 172, (0, 0, 0, 0, -1, 0, -1), -0.09),
    ('SN 2023wcr', 190, (0, 0, 0, 0, -1, 0, -1), -0.09),
    ('SN 2023wcr', 262, (0, 0, 0, 0, -1, 0, -1), -0.09),
    ('SN 2023ywa', 250, (-1, 0, 0, 1, 0, -1, -1), -0.26),
    ('SN 2023ywa', 342, (-1, 0, 0, 1, -1, 0, 0), -0.04),
    ('SN 2022aaad', 136, (-1, 0, 0, 0, 0, 0, 0), -0.22),
    ('SN 2022aaad', 158, (-1, 0, 0, 0, 0, 0, 0), -0.22),
    ('SN 2022aaad', 169, (-1, -1, 0, 0, -1, 0, 0), -0.3),
    ('SN 2022aaad', 215, (-1, 0, 0, 0, 1, 0, 0), -0.17),
    ('SN 2022aaad', 282, (-1, -1, 0, 0, 1, 0, 1), -0.17),
    ('SN 2022aaad', 332, (-1, 0, 0, 0, 1, 0, 1), -0.13),
    ('SN 2022aaad', 366, (-1, -1, 0, 0, 1, 0, 0), -0.22),
    ('SN 2022aaad', 393, (-1, -1, 0, 0, 1, 0, 0), -0.22),
    ('SN 2022aaad', 463, (-1, -1, 0, 0, 1, 0, 0), -0.22),
    ('SN 2022aaad', 508, (0, 0, 0, 0, 1, -1, 0), -0.17),
    ('SN 2022acko', 258, (-1, -1, -1, 1, -1, 0, 0), -0.3),
    ('SN 2022acko', 287, (-1, -1, -1, 0, -1, 0, -1), -0.57),
    ('SN 2022acko', 340, (-1, -1, 1, 0, 0, 0, 0), -0.04),
    ('SN 2022acko', 369, (-1, -1, -1, 1, -1, 0, 0), -0.3),
    ('SN 2022acko', 439, (-1, -1, 1, 1, 0, 0, 0), 0.17),
    ('SN 2022aang', 391, (-1, 0, 0, 0, 0, 0, 0), -0.22),
    ('SN 2023azx', 387, (-1, 0, 0, 0, 1, 0, -1), -0.22),
    ('SN 2023azx', 432, (-1, 0, 0, 0, 1, 0, -1), -0.22),
    ('SN 2024wp', 180, (-1, 0, 0, 0, 0, 0, -1), -0.26),
    ('SN 2023vci', 165, (-1, 0, 0, 0, -1, 0, -1), -0.3),
    ('SN 2023vci', 210, (-1, 0, 0, 0, -1, 0, -1), -0.3),
    ('SN 2023kmk', 231, (-1, 0, 1, -1, 1, -1, -1), -0.43),
    ('SN 2023kmk', 264, (-1, 0, 0, 0, 1, 0, -1), -0.22),
    ('SN 2023kmk', 309, (-1, 0, 0, 0, 1, 0, -1), -0.22),
    ('SN 2023kmk', 347, (-1, 0, 0, 0, 1, -1, -1), -0.43),
    ('SN 2024abfl', 149, (-1, 0, -1, 0, 1, -1, 1), -0.57),
    ('SN 2024abfl', 334, (-1, -1, -1, 1, 1, 0, 0), -0.22),
    ('SN 2024abfl', 393, (-1, 0, -1, 1, 0, 0, -1), -0.26),
    ('SN 2023usp', 115, (-1, 0, -1, 0, 1, 0, 1), -0.35),
    ('SN 2024jxm', 132, (-1, 0, -1, -1, -1, 0, -1), -0.74),
    ('SN 2024jxm', 241, (-1, 0, 0, 0, -1, 0, -1), -0.3),
    ('SN 2024jxm', 394, (0, 0, 0, 0, 0, 0, -1), -0.04),
]
PAPER3_MODEL_ECSN = [
    ('9 Msun sAGB', 300, (1, 0, 1, 1, 1, 0, 1), 0.74),
    ('9 Msun sAGB', 400, (1, 0, 1, 1, 1, 0, 0), 0.7),
    ('9 Msun sAGB', 500, (1, 1, 1, 1, 0, 0, 1), 0.74),
    ('9 Msun sAGB', 600, (1, 1, 1, 1, -1, 0, 1), 0.7),
    ('9 Msun RSG', 200, (-1, -1, 0, -1, -1, 0, -1), -0.56),
    ('9 Msun RSG', 300, (-1, -1, -1, -1, -1, 0, -1), -0.78),
    ('9 Msun RSG', 400, (-1, -1, -1, -1, -1, 0, 0), -0.74),
    ('9 Msun RSG', 500, (-1, -1, -1, 0, -1, 0, 1), -0.48),
    ('9 Msun RSG', 600, (0, -1, -1, 0, -1, 0, 1), -0.26),
]

# STRICTLY LIKE-FOR-LIKE H-alpha EMISSION FWHM datasets (all in emission FWHM [km/s]):
# NOTE: Paper II photospheric P-Cygni absorption-minimum velocities are NOT emission FWHM
# and are intentionally excluded from ROC AUC comparisons against gap-transient emission FWHM.
C_KMS = 299792.458
LAM_HA = 6562.8

# Paper III Table 8 (master_obs_ZAMS_plateau_table.tex): nebular H I 6563 emission FWHM [Angstrom]
# Format: (ztf_id, iau_name, M_r_peak, clean_flag, [epoch_fwhm_Angstrom])
# clean_flag=False for ZTF23aaquhaz (Table 8 lists bright Mr=-17.53) and ZTF24aaezido (99.98 A without err, fit cap)
PAPER3_NEB_HA_FWHM_A = [
    ("ZTF22abssiet", "SN 2022zmb",  -15.72, True,  [55.71, 52.70]),
    ("ZTF22abtjefa", "SN 2022aaad", -15.06, True,  [65.21, 62.72, 61.42, 56.43, 50.70, 47.08, 47.30, 44.48]),
    ("ZTF22abvaetz", "SN 2022aang", -15.44, True,  [39.50]),
    ("ZTF22abyivoq", "SN 2022acko", -15.83, True,  [56.56, 54.80, 51.76, 49.25, 48.18]),
    ("ZTF23aabksje", "SN 2023azx",  -15.56, True,  [50.05, 35.45]),
    ("ZTF23aackjhs", "SN 2023bvj",  -14.88, True,  [26.17]),
    ("ZTF23aanxrjm", "SN 2023kmk",  -15.02, True,  [50.98, 56.54, 43.36, 36.01]),
    ("ZTF23aaquhaz", "SN 2023mpz",  -17.53, False, [113.78, 109.72]),
    ("ZTF23abgmhgw", "SN 2023vci",  -15.69, True,  [39.21, 37.07]),
    ("ZTF23abnogui", "SN 2023wcr",  -15.58, True,  [76.82, 77.43, 70.72, 66.70, 63.03]),
    ("ZTF23abpbuha", "SN 2023usp",  -14.26, True,  [35.32]),
    ("ZTF23absscow", "SN 2023ywa",  -15.91, True,  [56.28]),
    ("ZTF24aaasazz", "SN 2024ov",   -16.03, True,  [52.38, 40.24]),
    ("ZTF24aabppgn", "SN 2024wp",   -15.52, True,  [35.14]),
    ("ZTF24aaejecr", "SN 2024btj",  -16.02, True,  [57.39, 50.32, 48.12]),
    ("ZTF24aaezido", "SN 2024cro",  -14.98, False, [99.98]),
    ("ZTF24aaplfjd", "SN 2024jxm",  -16.00, True,  [56.30, 50.79, 47.74]),
    ("ZTF24abtczty", "SN 2024abfl", -14.13, True,  [35.33, 21.06, 20.36]),
]

# Karambelkar et al. (2023, arXiv:2211.05141) Table 4 (unrounded multi-epoch H-alpha emission FWHM [km/s])
# plus ZTF20aawdwch (130 km/s) and 3 LBVs (1700, 2600, 3300 km/s) from Table 1 / Appendix A
KARAM_LRN_EPOCHS = [
    ("ZTF18acbwfza", [510.0, 450.0, 350.0]),
    ("ZTF18abwxrhi", [280.0]),
    ("ZTF21aaekeqd", [650.0, 340.0, 300.0]),
    ("ZTF21aagppzg", [490.0, 420.0, 500.0]),
    ("ZTF21aancgbm", [460.0]),        # +360d resolved (also <350 at +60d)
    ("ZTF21acpkzcc", [470.0]),        # +4.6d resolved (also <340, <300)
    ("ZTF20aawdwch", [130.0]),        # Table 1
]
KARAM_ILRT_EPOCHS = [
    ("ZTF18acdyopn", [300.0]),
    ("ZTF19aadyppr", [330.0, 640.0, 470.0, 530.0, 710.0, 400.0, 330.0]),
    ("ZTF19acoaiub", [1250.0]),
    ("ZTF19acdrkbh", [590.0]),
    ("ZTF19aagqkrq", [670.0]),        # -12.4d resolved (also <850)
    ("ZTF21aclzzex", [670.0, 500.0, 550.0]),
    ("ZTF21abtduah", [1170.0, 1290.0, 870.0, 770.0]),
    ("ZTF21abfxjld", [290.0]),        # upper limits <290, <270 (Table 1: <300)
]
KARAM_LRN_T1_MAX  = [130.0, 300.0, 500.0, 500.0, 500.0, 500.0, 700.0]
KARAM_ILRT_T1_MAX = [300.0, 300.0, 600.0, 700.0, 700.0, 700.0, 1250.0, 1300.0]
KARAM_LBV_T1_MAX  = [1700.0, 2600.0, 3300.0]
# Late-time (>100 d) phase-matched ILRT H-alpha emission FWHM [km/s]:
# Karambelkar+23 Table 4 (ZTF21aclzzex +110.3d: 550, ZTF21abtduah +118.5d: 770)
# + Valerin+25b (arXiv:2407.21733: AT 2019ahd +287d: 365, NGC 300 OT +514d: 217)
LATE_ILRT_FWHM = [217.0, 365.0, 550.0, 770.0]

# Conservative (dashed) cumulative spectroscopic completeness of ZTF CLU
# digitized from Figure 4 (CLU_completeness.png) of Das et al. (2025, arXiv:2502.19493)
CLU_COMP_M = np.array([14.0, 14.75, 15.25, 15.75, 16.25, 16.75, 17.25, 17.75, 18.25, 18.75, 19.25, 19.75, 20.0])
CLU_COMP_C = np.array([1.000, 1.000, 0.986, 0.992, 0.957, 0.944, 0.927, 0.896, 0.880, 0.867, 0.852, 0.846, 0.846])

# Paper I constants (Das et al. 2025, arXiv:2502.19493)
D_CLU = 150.0            # Mpc
M_LIM = 20.0             # mag
T_CLU = 4.5              # yr (2018-10-01 to 2024-04-01 excl. 2020)
PIPE_B, PIPE_D = 2.28, 20.57
R_P1_IIP = 39043.0       # Gpc^-3 yr^-1 (exact Fig. 9 cumulative rate; text quotes (3.9+/-0.4)e4)
R_P1_LLIIP = 7300.0      # Gpc^-3 yr^-1 (Fig. 9: 7260; text quotes (7.3+/-0.6)e3)
R_8_12_SALP = 67000.0    # Gpc^-3 yr^-1 (Paper I Sec. 7.2 expected 8-12 Msun rate)
R_MISSING_8_12 = R_8_12_SALP - R_P1_LLIIP  # 59700 Gpc^-3 yr^-1

# SN 2023usp (ZTF23abpbuha) sensitivity parameters (Paper III Table 8 + NED NGC 2848 z=0.006791)
SN2023USP_M = -14.26     # peak M_r (Paper III Table 8)
SN2023USP_D = 30.23      # Mpc (Planck18 D_L at z=0.006791)
SN2023USP_m = 18.14      # MW-extinction-corrected peak r-band apparent mag (mu=32.40)

# Karambelkar et al. (2023, arXiv:2211.05141) ZTF CLU gap-transient rates (3.72 yr)
R_LRN_16_11 = 7.8e4      # Gpc^-3 yr^-1 for -16 <= M_r <= -11, dN/dL ~ L^-2.5 => Phi(M) ~ 10^{+0.6 M}
R_ILRT_135  = 2.6e3      # Gpc^-3 yr^-1 for -16 <= M_r <= -13.5, dN/dL ~ L^-2.5 => Phi(M) ~ 10^{+0.6 M}
T_KARAM = 3.72           # yr (2018-06-01 to 2022-02-20)


def S_paper1(m, d):
    pm = 1.0 / (1.0 + np.exp(PIPE_B * (m - PIPE_D)))
    fc = np.interp(m, CLU_COMP_M, CLU_COMP_C)
    return np.where(m < M_LIM, pm * fc, 0.0)


def section(title):
    print("\n" + "=" * 78)
    print("  " + title)
    print("=" * 78)


def main():
    t0 = time.time()
    arr_data = np.array(ZTF_CLU_330, dtype=float)
    M_raw = arr_data[:, 0]
    M_int = arr_data[:, 1]
    m_obs = arr_data[:, 2]
    mjd_pk = arr_data[:, 3]
    N = len(M_raw)
    Ar_host = M_raw - M_int
    mu_cat = m_obs - M_raw
    D_cat = 10.0 ** ((mu_cat - 25.0) / 5.0)

    assert len(ZTF_CLU_330_NAMES) == N == 330
    assert len(set(ZTF_CLU_330_NAMES)) == 330
    assert int(np.sum(M_int > -16.0)) == 36
    assert int(np.sum(M_raw > -16.0)) == 48
    assert abs(float(np.max(M_int)) - (-14.88)) < 1e-3
    assert int(np.sum(M_int > -14.88)) == 0
    assert int(np.sum(M_int > -14.5)) == 0
    assert int(np.sum(M_int > -14.0)) == 0

    # =========================================================================
    # SECTION 1: LF-INDEPENDENT CONDITIONAL RADIAL SELECTION AUDIT
    # =========================================================================
    section("1. LF-INDEPENDENT CONDITIONAL RADIAL SELECTION & PIT AUDIT")

    D_g = np.linspace(0.25, D_CLU, 600)
    mu_g = 5.0 * np.log10(D_g) + 25.0
    D2_g = D_g ** 2
    m_mat = M_raw[:, None] + mu_g[None, :]

    Sp1_i = S_paper1(m_obs, D_cat)
    Sp1_mat = S_paper1(m_mat, D_g[None, :])
    ll_step = float(np.sum(np.log(D_cat ** 2) - np.log(np.trapezoid(D2_g[None, :] * (m_mat < M_LIM), D_g, axis=1))))
    ll_p1 = float(np.sum(np.log(D_cat ** 2 * Sp1_i) - np.log(np.trapezoid(D2_g[None, :] * Sp1_mat, D_g, axis=1))))

    def nll_rad(p):
        g = p[0]
        Si = Sp1_i * np.exp(-g * D_cat / D_CLU)
        Sm = Sp1_mat * np.exp(-g * D_g[None, :] / D_CLU)
        return -float(np.sum(np.log(D_cat ** 2 * Si + 1e-300) - np.log(np.trapezoid(D2_g[None, :] * Sm, D_g, axis=1) + 1e-300)))

    def nll_B1(p):
        k, m50 = p
        if k < 0.2 or k > 25 or m50 < 16 or m50 > 22:
            return 1e12
        Si = 1.0 / (1.0 + np.exp(np.clip(k * (m_obs - m50), -50, 50)))
        Sm = np.where(m_mat < M_LIM, 1.0 / (1.0 + np.exp(np.clip(k * (m_mat - m50), -50, 50))), 0.0)
        return -float(np.sum(np.log(D_cat ** 2 * Si + 1e-300) - np.log(np.trapezoid(D2_g[None, :] * Sm, D_g, axis=1) + 1e-300)))

    def nll_B2_data(p, mr, mo, dc):
        k, m50, g = p
        if k < 0.2 or k > 25 or m50 < 16 or m50 > 22 or g < -2 or g > 5:
            return 1e12
        mm = mr[:, None] + mu_g[None, :]
        Si = (1.0 / (1.0 + np.exp(np.clip(k * (mo - m50), -50, 50)))) * np.exp(-g * dc / D_CLU)
        Sm = np.where(mm < M_LIM, 1.0 / (1.0 + np.exp(np.clip(k * (mm - m50), -50, 50))), 0.0) * np.exp(-g * D_g[None, :] / D_CLU)
        return -float(np.sum(np.log(dc ** 2 * Si + 1e-300) - np.log(np.trapezoid(D2_g[None, :] * Sm, D_g, axis=1) + 1e-300)))

    nll_B2 = lambda p: nll_B2_data(p, M_raw, m_obs, D_cat)

    r_rad = optimize.minimize(nll_rad, [0.5], method="Nelder-Mead")
    r_B1 = optimize.minimize(nll_B1, [2.8, 19.0], method="BFGS")
    r_B2 = optimize.minimize(nll_B2, [3.0, 19.1, 0.3], method="BFGS")
    ll_rad, ll_B1, ll_B2 = -r_rad.fun, -r_B1.fun, -r_B2.fun
    k1, m50_1 = r_B1.x
    k2, m50_2, g2 = r_B2.x

    # Verify N=331 (+SN 2023usp) leaves radial selection fit virtually unchanged
    r_B2_331 = optimize.minimize(
        nll_B2_data, [3.0, 19.1, 0.3],
        args=(np.append(M_raw, SN2023USP_M), np.append(m_obs, SN2023USP_m), np.append(D_cat, SN2023USP_D)),
        method="BFGS"
    )

    ts_B1_vs_P1 = 2.0 * (ll_B1 - ll_p1)
    p_B1_vs_P1 = float(stats.chi2.sf(ts_B1_vs_P1, df=2))
    z_B1_vs_P1 = float(stats.norm.isf(p_B1_vs_P1 / 2.0))
    ts_B2_vs_rad = 2.0 * (ll_B2 - ll_rad)
    p_B2_vs_rad = float(stats.chi2.sf(ts_B2_vs_rad, df=2))
    z_B2_vs_rad = float(stats.norm.isf(p_B2_vs_rad / 2.0))

    def hess_se(fn, x0, eps=1e-3):
        x0 = np.asarray(x0, dtype=float)
        d = len(x0)
        H = np.zeros((d, d))
        f0 = fn(x0)
        for i in range(d):
            ei = np.zeros(d); ei[i] = eps
            H[i, i] = (fn(x0 + ei) - 2.0 * f0 + fn(x0 - ei)) / (eps ** 2)
            for j in range(i + 1, d):
                ej = np.zeros(d); ej[j] = eps
                H[i, j] = H[j, i] = (fn(x0 + ei + ej) - fn(x0 + ei - ej) - fn(x0 - ei + ej) + fn(x0 - ei - ej)) / (4.0 * eps ** 2)
        return np.sqrt(np.diag(np.linalg.inv(H)))

    se_B1 = hess_se(nll_B1, r_B1.x)
    se_B2 = hess_se(nll_B2, r_B2.x)

    print(f"Catalog check: N={N}, LLIIP(M_int>-16)={int(np.sum(M_int>-16))}, M_raw>-16={int(np.sum(M_raw>-16))}, A_r>0={int(np.sum(Ar_host>0))}, faintest M_int={float(np.max(M_int)):.2f}")
    print(f"Step m<20 lnL = {ll_step:.2f} | Paper I nominal lnL = {ll_p1:.2f} | Radial-only lnL = {ll_rad:.2f} (gD={r_rad.x[0]:.3f})")
    print(f"Model B1 (logistic S(m)): k={k1:.3f}+/-{se_B1[0]:.3f}, m50={m50_1:.3f}+/-{se_B1[1]:.3f}, lnL={ll_B1:.2f} | 2dlnL vs P1 = {ts_B1_vs_P1:.2f} (p={p_B1_vs_P1:.2e}, {z_B1_vs_P1:.1f} sigma)")
    print(f"Model B2 (logistic+RCF) : k={k2:.3f}+/-{se_B2[0]:.3f}, m50={m50_2:.3f}+/-{se_B2[1]:.3f}, gD={g2:.3f}+/-{se_B2[2]:.3f}, lnL={ll_B2:.2f} | 2dlnL vs rad-only = {ts_B2_vs_rad:.2f} (p={p_B2_vs_rad:.2e}, {z_B2_vs_rad:.1f} sigma)")
    print(f"Model B2 sensitivity (N=331, +SN 2023usp): k={r_B2_331.x[0]:.3f}, m50={r_B2_331.x[1]:.3f}, gD={r_B2_331.x[2]:.3f}")

    assert ts_B1_vs_P1 > 45.0
    assert ts_B2_vs_rad > 25.0
    assert 18.8 < m50_1 < 19.2 and 18.9 < m50_2 < 19.3
    assert abs(r_B2_331.x[1] - m50_2) < 0.05

    # Interior 30-140 Mpc shell null test
    in_sh = (D_cat >= 30.0) & (D_cat <= 140.0)
    D_sh = np.linspace(30.0, 140.0, 400)
    mu_sh = 5.0 * np.log10(D_sh) + 25.0
    m_mat_sh = M_raw[in_sh, None] + mu_sh[None, :]
    Sp1_sh_i = S_paper1(m_obs[in_sh], D_cat[in_sh])
    Sp1_sh_m = S_paper1(m_mat_sh, D_sh[None, :])
    ll_p1_sh = float(np.sum(np.log(D_cat[in_sh]**2 * Sp1_sh_i) - np.log(np.trapezoid(D_sh[None,:]**2 * Sp1_sh_m, D_sh, axis=1))))
    r_rad_sh = optimize.minimize(lambda p: -float(np.sum(np.log(D_cat[in_sh]**2 * Sp1_sh_i * np.exp(-p[0]*D_cat[in_sh]/D_CLU) + 1e-300) - np.log(np.trapezoid(D_sh[None,:]**2 * Sp1_sh_m * np.exp(-p[0]*D_sh[None,:]/D_CLU), D_sh, axis=1) + 1e-300))), [0.5], method="Nelder-Mead")
    r_B2_sh = optimize.minimize(lambda p: 1e12 if (p[0]<0.2 or p[0]>25 or p[1]<16 or p[1]>22 or p[2]<-3 or p[2]>5) else -float(np.sum(np.log(D_cat[in_sh]**2 * (1/(1+np.exp(np.clip(p[0]*(m_obs[in_sh]-p[1]),-50,50))))*np.exp(-p[2]*D_cat[in_sh]/D_CLU) + 1e-300) - np.log(np.trapezoid(D_sh[None,:]**2 * np.where(m_mat_sh<M_LIM, 1/(1+np.exp(np.clip(p[0]*(m_mat_sh-p[1]),-50,50))), 0.0)*np.exp(-p[2]*D_sh[None,:]/D_CLU), D_sh, axis=1) + 1e-300))), [2.9, 19.2, 0.3], method="Nelder-Mead")
    ts_sh_vs_rad = 2.0 * (-r_B2_sh.fun - (-r_rad_sh.fun))
    print(f"Interior 30-140 Mpc shell (n={int(np.sum(in_sh))}): 2dlnL(B2 vs P1)={2*(-r_B2_sh.fun-ll_p1_sh):.2f}, 2dlnL(B2 vs rad-only)={ts_sh_vs_rad:.2f} (m50={r_B2_sh.x[1]:.2f})")
    assert ts_sh_vs_rad > 14.0

    # PIT uniformity check (generalized V/Vmax)
    S_B1 = lambda m, d: np.where(m < M_LIM, 1.0 / (1.0 + np.exp(np.clip(k1 * (m - m50_1), -50, 50))), 0.0)
    S_B2 = lambda m, d: np.where(m < M_LIM, (1.0 / (1.0 + np.exp(np.clip(k2 * (m - m50_2), -50, 50)))) * np.exp(-g2 * d / D_CLU), 0.0)

    def pit_stats(S_fn):
        dg = np.linspace(0.05, D_CLU, 400)
        mg_all = M_raw[:, None] + (5.0 * np.log10(dg) + 25.0)[None, :]
        sg = S_fn(mg_all, dg[None, :])
        w = dg[None, :] ** 2 * sg
        den = np.trapezoid(w, dg, axis=1)
        us = np.array([np.trapezoid(w[i, dg <= D_cat[i]], dg[dg <= D_cat[i]]) / den[i] for i in range(N)])
        return float(np.mean(us)), float(stats.kstest(us, "uniform").pvalue), float(np.mean(us[M_raw > -16.0]))

    uA, pA, uAf = pit_stats(S_paper1)
    uB1, pB1, uB1f = pit_stats(S_B1)
    uB2, pB2, uB2f = pit_stats(S_B2)
    print(f"PIT Uniformity: Model A <U>={uA:.4f} (KS p={pA:.2e}, faint={uAf:.4f}) | B1 <U>={uB1:.4f} (KS p={pB1:.3f}, faint={uB1f:.4f}) | B2 <U>={uB2:.4f} (KS p={pB2:.3f}, faint={uB2f:.4f})")
    assert pA < 1e-4 and pB1 > 0.5 and pB2 > 0.5

    # Extinction Malmquist bias check
    rho_av, p_av = stats.spearmanr(D_cat, Ar_host)
    print(f"Extinction Malmquist bias: Spearman(D, A_r,host) = {rho_av:+.4f} (p={p_av:.4f})")
    assert rho_av < -0.10 and p_av < 0.02

    # =========================================================================
    # SECTION 2: EFFECTIVE VOLUMES, EXTINCTION MLE, RATES & PAPER III CROSS-MATCH
    # =========================================================================
    section("2. EFFECTIVE VOLUMES, EXTINCTION MLE, RATES & PAPER III CROSS-MATCH")

    D_int = np.linspace(0.05, D_CLU, 1200)
    mu_int = 5.0 * np.log10(D_int) + 25.0
    M_tab = np.linspace(-22.0, -9.0, 1301)

    def make_Vrel(S_fn):
        mm = M_tab[:, None] + mu_int[None, :]
        return np.trapezoid(3.0 * (D_int[None, :] ** 2 / D_CLU ** 3) * S_fn(mm, D_int[None, :]), D_int, axis=1)

    V_A_tab = make_Vrel(S_paper1)
    V_B1_tab = make_Vrel(S_B1)
    V_B2_tab = make_Vrel(S_B2)
    V_interp = lambda M, vt: np.interp(M, M_tab, vt)

    # Parametric hurdle-exponential P(A_r) MLE
    Ar_grid = np.linspace(0.0, 8.0, 321)

    def fit_ext_mle(vtab, excl_outlier=True):
        msk = np.ones(N, dtype=bool)
        if excl_outlier:
            msk[int(np.argmax(Ar_host))] = False
        Mi, Mr, Ar = M_int[msk], M_raw[msk], Ar_host[msk]
        Vm = V_interp(Mi[:, None] + Ar_grid[None, :], vtab)
        V0 = V_interp(Mi, vtab)
        Vobs = V_interp(Mr, vtab)
        iz = Ar == 0.0

        def nll(p):
            pd = 1.0 / (1.0 + np.exp(-p[0]))
            tau = np.exp(p[1])
            if tau < 0.05 or tau > 5.0:
                return 1e12
            epdf = (1.0 / tau) * np.exp(-Ar_grid / tau)
            Z = (1.0 - pd) * V0 + pd * np.trapezoid(Vm * epdf[None, :], Ar_grid, axis=1)
            return -float(np.sum(np.log((1.0 - pd) * V0[iz] / Z[iz])) +
                          np.sum(np.log(pd * (1.0 / tau) * np.exp(-Ar[~iz] / tau) * Vobs[~iz] / Z[~iz])))

        res = optimize.minimize(nll, [0.0, np.log(0.8)], method="BFGS")
        pd = float(1.0 / (1.0 + np.exp(-res.x[0])))
        tau = float(np.exp(res.x[1]))
        epdf = (1.0 / tau) * np.exp(-Ar_grid / tau)
        V_ext = np.array([(1.0 - pd) * V_interp(mv, vtab) + pd * np.trapezoid(V_interp(mv + Ar_grid, vtab) * epdf, Ar_grid) for mv in M_tab])
        return pd, tau, V_ext

    pd_B2, tau_B2, V_B2e_tab = fit_ext_mle(V_B2_tab, excl_outlier=True)
    pd_B2_all, tau_B2_all, V_B2e_all_tab = fit_ext_mle(V_B2_tab, excl_outlier=False)
    print(f"Host-extinction MLE (B2, excl Av=5.09): p_dust={pd_B2:.3f}, tau_r={tau_B2:.3f} mag (mean A_r={pd_B2*tau_B2:.3f} mag)")
    print(f"Host-extinction MLE (B2, all 330)     : p_dust={pd_B2_all:.3f}, tau_r={tau_B2_all:.3f} mag (mean A_r={pd_B2_all*tau_B2_all:.3f} mag)")

    # Bright-core calibration anchored to Paper I (R_IIP = 39043 Gpc^-3 yr^-1)
    wA = 1.0 / V_interp(M_int, V_A_tab)
    VT0_A = float(np.sum(wA) / R_P1_IIP)
    R_br17_anchor = float(np.sum(wA[M_int <= -17.0]) / VT0_A)
    print(f"Bright-core anchor (M_int <= -17.0): R_anchor = {R_br17_anchor:.0f} Gpc^-3 yr^-1")

    cal = {}
    for key, vtab in [("A", V_A_tab), ("B1", V_B1_tab), ("B2", V_B2_tab), ("B2e", V_B2e_tab), ("B2e_all", V_B2e_all_tab)]:
        w = 1.0 / V_interp(M_int, vtab)
        VT0 = float(np.sum(w[M_int <= -17.0]) / R_br17_anchor)
        R_tot = float(np.sum(w) / VT0)
        R_ll = float(np.sum(w[M_int > -16.0]) / VT0)
        f_ll = R_ll / R_tot
        # Augmented N=331 sensitivity (+SN 2023usp at M_r = -14.26; same bright-core VT0)
        dR_usp = float(1.0 / (VT0 * V_interp(SN2023USP_M, vtab)))
        R_tot_331 = R_tot + dR_usp
        R_ll_331 = R_ll + dR_usp
        f_ll_331 = R_ll_331 / R_tot_331
        cal[key] = dict(vtab=vtab, VT0=VT0, R_tot=R_tot, R_ll=R_ll, f_ll=f_ll,
                        dR_usp=dR_usp, R_tot_331=R_tot_331, R_ll_331=R_ll_331, f_ll_331=f_ll_331)
        print(f"  Model {key:7s}: VT0={VT0*1e3:6.3f}e-3 | N=330: R_IIP={R_tot:6.0f}, R_LL={R_ll:5.0f} ({100*f_ll:4.1f}%, {R_8_12_SALP/R_ll:.2f}x) | +2023usp(dR={dR_usp:4.0f}): R_IIP={R_tot_331:6.0f}, R_LL={R_ll_331:5.0f} ({100*f_ll_331:4.1f}%, {R_8_12_SALP/R_ll_331:.2f}x)")

    assert abs(cal["A"]["f_ll"] - 0.191) < 0.005
    assert 0.30 < cal["B2e"]["f_ll"] < 0.35

    # Programmatic Paper III <-> Paper I 330-SN catalog cross-match
    p1_set = set(ZTF_CLU_330_NAMES)
    p1_idx = {name: i for i, name in enumerate(ZTF_CLU_330_NAMES)}
    p3_ll = [r for r in PAPER3_ZTF_CROSSMATCH if r[2] == "LLIIP"]
    p3_br = [r for r in PAPER3_ZTF_CROSSMATCH if r[2] == "Bright"]
    ll_in  = [r for r in p3_ll if r[0] in p1_set]
    ll_out = [r for r in p3_ll if r[0] not in p1_set]
    br_in  = [r for r in p3_br if r[0] in p1_set]
    br_out = [r for r in p3_br if r[0] not in p1_set]

    print(f"\nPaper III <-> Paper I 330-SN Cross-Match:")
    print(f"  Paper III ZTF LLIIP  (n={len(p3_ll)}): {len(ll_in)} IN Paper I, {len(ll_out)} NOT in Paper I")
    print(f"  Paper III ZTF Bright (n={len(p3_br)}): {len(br_in)} IN Paper I, {len(br_out)} NOT in Paper I")
    assert len(p3_ll) == 19 and len(ll_in) == 9 and len(ll_out) == 10
    assert len(p3_br) == 6  and len(br_in) == 3 and len(br_out) == 3
    for r in ll_in:
        assert r[9].startswith("IN_PAPER_I")
        # Verify M_int in Paper I matches Paper III Table 8 when both present
        if r[3] is not None:
            assert abs(M_int[p1_idx[r[0]]] - r[3]) < 0.02
    for r in ll_out:
        assert r[9].startswith("EXCL_")
        print(f"    OUT [LLIIP ]: {r[0]} ({r[1]:11s}) Mr={str(r[3]):>6s} | {r[9]}")
    # Confirm SN 2023usp is the ONLY Paper III event with Mr > -14.5 inside Paper I's time window
    faint_in_window = [r for r in ll_out if r[3] is not None and r[3] > -14.5 and not r[9].startswith("EXCL_POST_WINDOW")]
    assert len(faint_in_window) == 1 and faint_in_window[0][0] == "ZTF23abpbuha"
    assert all(r[3] <= -14.98 for r in ll_out if r[0] not in ("ZTF23abpbuha", "ZTF24abtczty"))
    print(f"  Verified: SN 2023usp (ZTF23abpbuha, Mr=-14.26) is the sole M_r > -14.5 Paper III event inside Paper I's date window (all other 8 excluded in-window LLIIPs have M_r <= -14.98).")

    # =========================================================================
    # SECTION 3: POISSON 95% CL UPPER BOUNDS (STRICT k=0 & SENSITIVITY k=1) & M_hide
    # =========================================================================
    section("3. POISSON 95% CL UPPER BOUNDS (STRICT k=0 & SN 2023usp k=1) & M_hide")

    bins = [(-15.5, -15.0), (-15.0, -14.5), (-14.5, -14.0), (-14.0, -13.5), (-13.5, -13.0), (-13.0, -12.5), (-12.5, -12.0)]
    print("Strict Paper I catalog (N=330, k=0 in [-14.5,-14.0)):")
    print(f"{'Bin [M1,M2)':14s} {'k':>3s} | {'A Phi95':>9s} {'(%IIP)':>7s} | {'B1 Phi95':>9s} {'(%IIP)':>7s} | {'B2e Phi95':>10s} {'(%IIP)':>7s}")
    bin_results = {}
    for m1, m2 in bins:
        k_obs = int(np.sum((M_int >= m1) & (M_int < m2)))
        lam95 = float(0.5 * stats.chi2.ppf(0.95, 2 * (k_obs + 1)))
        mg = np.linspace(m1, m2, 200)
        row_r = {}
        for key in ["A", "B1", "B2e"]:
            c = cal[key]
            int_E = float(c["VT0"] * np.trapezoid(V_interp(mg, c["vtab"]), mg))
            phi95 = lam95 / int_E
            frac95 = (phi95 * (m2 - m1)) / c["R_tot"]
            row_r[key] = (phi95, frac95, int_E)
        bin_results[(m1, m2)] = row_r
        print(f"[{m1:5.1f},{m2:5.1f}) {k_obs:3d} | {row_r['A'][0]:9.0f} {100*row_r['A'][1]:6.2f}% | {row_r['B1'][0]:9.0f} {100*row_r['B1'][1]:6.2f}% | {row_r['B2e'][0]:10.0f} {100*row_r['B2e'][1]:6.2f}%")

    # Sensitivity ratio relative to Paper I's GP-smoothed 1.5% figure (shows ZTF CLU cannot establish <1.5% model-independently)
    ratio_A_0 = bin_results[(-14.5, -14.0)]["A"][1] / 0.015
    ratio_B2e_0 = bin_results[(-14.5, -14.0)]["B2e"][1] / 0.015
    ratio_B1_0 = bin_results[(-14.5, -14.0)]["B1"][1] / 0.015
    print(f"Single-bin [-14.5,-14.0) 95% CL limit / 1.5% (k=0, strict): A={ratio_A_0:.1f}x, B2e={ratio_B2e_0:.1f}x, B1={ratio_B1_0:.1f}x (data do not establish <1.5% model-independently)")
    assert bin_results[(-14.5, -14.0)]["A"][1] > 0.08
    assert bin_results[(-14.5, -14.0)]["B2e"][1] > 0.13

    # Sensitivity case: k=1 in [-14.5, -14.0) if SN 2023usp (M_r=-14.26) is included (N=331)
    lam95_0 = float(0.5 * stats.chi2.ppf(0.95, 2))    # 2.99573
    lam95_1 = float(0.5 * stats.chi2.ppf(0.95, 4))    # 4.74386
    lam_lo1 = float(0.5 * stats.chi2.ppf(0.025, 2))   # 0.02532
    lam_hi1 = float(0.5 * stats.chi2.ppf(0.975, 4))   # 5.57164
    print(f"\nSensitivity case including SN 2023usp (N=331, k=1 in [-14.5,-14.0); lam95(1)/lam95(0)={lam95_1/lam95_0:.3f}x):")
    for key in ["A", "B1", "B2e"]:
        c = cal[key]
        int_E = bin_results[(-14.5, -14.0)][key][2]
        phi95_1 = lam95_1 / int_E
        f95_1_331 = (phi95_1 * 0.5) / c["R_tot_331"]
        phi_pt = 1.0 / int_E
        f_pt = (phi_pt * 0.5) / c["R_tot_331"]
        phi_lo, phi_hi = lam_lo1 / int_E, lam_hi1 / int_E
        f_lo, f_hi = (phi_lo * 0.5) / c["R_tot_331"], (phi_hi * 0.5) / c["R_tot_331"]
        print(f"  Model {key:3s}: Phi95(k=1)={phi95_1:6.0f} ({100*f95_1_331:5.2f}% of R_IIP,331) | pt={phi_pt:5.0f} ({100*f_pt:4.2f}%), 95% two-sided CI=[{phi_lo:3.0f}, {phi_hi:5.0f}] ([{100*f_lo:.2f}%, {100*f_hi:.2f}%])")
        assert f_lo < 0.015 < f95_1_331  # Two-sided 95% CI remains compatible with <1.5%!

    # Localized population R_95(M_0) and critical M_hide (unaffected by SN 2023usp for M_0 > -14.0)
    print("\nLocalized-population 95% CL upper bound R_95(M_0) = 2.9957 / E(M_0) [Gpc^-3 yr^-1]:")
    for m0 in [-14.5, -14.0, -13.5, -13.0, -12.5, -12.0]:
        vals = []
        for key in ["A", "B1", "B2e"]:
            c = cal[key]
            vr = float(V_interp(m0, c["vtab"]))
            Deff = D_CLU * (vr ** (1.0 / 3.0))
            R95 = lam95_0 / (c["VT0"] * vr)
            vals.append((Deff, R95))
        print(f"  M_0={m0:5.1f}: A={vals[0][1]:7.0f} (D_eff={vals[0][0]:4.1f} Mpc) | B1={vals[1][1]:7.0f} (D_eff={vals[1][0]:4.1f}) | B2e={vals[2][1]:7.0f} (D_eff={vals[2][0]:4.1f})")

    M_hide = {}
    for key in ["A", "B1", "B2e"]:
        c = cal[key]
        m_h = optimize.brentq(lambda m: lam95_0 / (c["VT0"] * float(V_interp(m, c["vtab"]))) - R_MISSING_8_12, -15.0, -10.0)
        M_hide[key] = float(m_h)
    print(f"Critical hiding magnitude M_hide (R_95 = 5.97e4 Gpc^-3 yr^-1): A={M_hide['A']:.2f}, B1={M_hide['B1']:.2f}, B2e={M_hide['B2e']:.2f}")
    assert -12.3 < M_hide["A"] < -12.1 and -12.9 < M_hide["B2e"] < -12.6

    # Cumulative power-law window bounds (k=0 for all windows, plus k=1 sensitivity on [-14.5,-14.0])
    print("\nCumulative 95% CL upper bounds R_95(M_1 < M_r < M_2) [Gpc^-3 yr^-1] (% of Type IIP):")
    for m1, m2, k_win in [(-14.5, -14.0, 0), (-14.5, -14.0, 1), (-14.0, -13.0, 0), (-14.0, -12.0, 0)]:
        mg = np.linspace(m1, m2, 400)
        lam_k = lam95_0 if k_win == 0 else lam95_1
        for glbl, gam in [("Falling (g=-0.4)", -0.4), ("Flat (g=0.0)", 0.0), ("Rising ILRT (g=+0.6)", 0.6)]:
            wm = 10.0 ** (gam * (mg - m1))
            iw = float(np.trapezoid(wm, mg))
            out = []
            for key in ["A", "B1", "B2e"]:
                c = cal[key]
                R_den = c["R_tot"] if k_win == 0 else c["R_tot_331"]
                iwe = float(c["VT0"] * np.trapezoid(wm * V_interp(mg, c["vtab"]), mg))
                r95 = lam_k * iw / iwe
                out.append(f"{r95:6.0f} ({100*r95/R_den:5.1f}%)")
            print(f"  [{m1:5.1f},{m2:5.1f}] k={k_win} {glbl:20s}: A={out[0]} | B1={out[1]} | B2e={out[2]}")

    # =========================================================================
    # SECTION 4: UNBINNED POISSON LF FITS, BOOTSTRAP & BAYES FACTORS (N=330 & N=331)
    # =========================================================================
    section("4. UNBINNED POISSON LF FITS, PARAMETRIC BOOTSTRAP & BAYES FACTORS")

    M_lf = np.linspace(-21.5, -10.0, 1151)
    M_int_331 = np.append(M_int, SN2023USP_M)

    def logf_g(M, p):
        mu, ls = p
        s = np.exp(ls)
        return -0.5 * ((M - mu) / s) ** 2 - ls

    def logf_sg(M, p):
        m0, lsb, lsf = p
        s = np.where(M <= m0, np.exp(lsb), np.exp(lsf))
        return -0.5 * ((M - m0) / s) ** 2

    def logf_sc(M, p):
        Ms, al = p
        return -0.4 * (al + 1.0) * (M - Ms) * np.log(10.0) - 10.0 ** (-0.4 * (M - Ms))

    def eval_ll(M_d, E_g, cE, lfn, p, Mcut=None):
        if Mcut is not None and np.any(M_d > Mcut):
            return -1e12, None, None
        lg_g = lfn(M_lf, p)
        lg_d = lfn(M_d, p)
        mk = (M_lf <= Mcut) if Mcut is not None else np.ones_like(M_lf, dtype=bool)
        if np.any(~np.isfinite(lg_d)) or np.any(~np.isfinite(lg_g[mk])):
            return -1e12, None, None
        C = float(np.max(lg_g[mk]))
        fg = np.where(mk, np.exp(np.clip(lg_g - C, -700, 0)), 0.0)
        Ie = float(np.trapezoid(fg * E_g, M_lf))
        if Ie <= 0 or not np.isfinite(Ie):
            return -1e12, None, None
        n = len(M_d)
        ll = float(np.sum(lg_d - C) + cE - n * np.log(Ie) + n * np.log(n) - n)
        return ll, Ie, fg

    lf_fits = {}
    for tag, M_d, vtab in [
        ("A (M_int, 330)",   M_int,     V_A_tab),
        ("B2e (M_int, 330)", M_int,     V_B2e_tab),
        ("B2 (M_raw, 330)",  M_raw,     V_B2_tab),
        ("A (M_int, 331)",   M_int_331, V_A_tab),
        ("B2e (M_int, 331)", M_int_331, V_B2e_tab),
    ]:
        E_g = V_interp(M_lf, vtab)
        cE = float(np.sum(np.log(V_interp(M_d, vtab))))
        Mmax = float(np.max(M_d))

        rg = optimize.minimize(lambda p: -eval_ll(M_d, E_g, cE, logf_g, p)[0], [-16.7, np.log(0.9)], method="Nelder-Mead")
        ll_g, _, fg_g = eval_ll(M_d, E_g, cE, logf_g, rg.x)

        rsg = optimize.minimize(lambda p: -eval_ll(M_d, E_g, cE, logf_sg, p)[0], [-17.0, np.log(0.75), np.log(1.2)], method="Nelder-Mead")
        ll_sg, _, fg_sg = eval_ll(M_d, E_g, cE, logf_sg, rsg.x)

        rsc = optimize.minimize(lambda p: -eval_ll(M_d, E_g, cE, logf_sc, p)[0], [-16.8, 0.1], method="Nelder-Mead")
        ll_sc, _, fg_sc = eval_ll(M_d, E_g, cE, logf_sc, rsc.x)

        rsc_nt = optimize.minimize(lambda p: -eval_ll(M_d, E_g, cE, logf_sc, p)[0], [-17.6, -1.0],
                                   method="L-BFGS-B", bounds=[(-20.5, -15.0), (-3.0, -1.0)])
        ll_sc_nt = -rsc_nt.fun

        rg_c = optimize.minimize(lambda p: -eval_ll(M_d, E_g, cE, logf_g, p, Mmax)[0], rg.x, method="Nelder-Mead")
        ll_gc = -rg_c.fun
        rsc_c = optimize.minimize(lambda p: -eval_ll(M_d, E_g, cE, logf_sc, p, Mmax)[0], rsc.x, method="Nelder-Mead")
        ll_scc = -rsc_c.fun

        # Parametric model-extrapolated fraction fainter than -14.5 mag
        f145_g  = float(np.trapezoid(fg_g[M_lf >= -14.5],  M_lf[M_lf >= -14.5])  / np.trapezoid(fg_g,  M_lf))
        f145_sg = float(np.trapezoid(fg_sg[M_lf >= -14.5], M_lf[M_lf >= -14.5]) / np.trapezoid(fg_sg, M_lf))
        f145_sc = float(np.trapezoid(fg_sc[M_lf >= -14.5], M_lf[M_lf >= -14.5]) / np.trapezoid(fg_sc, M_lf))

        ts_turn = 2.0 * (ll_sc - ll_sc_nt)
        ts_gcut = 2.0 * (ll_gc - ll_g)
        ts_scut = 2.0 * (ll_scc - ll_sc)
        lf_fits[tag] = dict(g=(float(rg.x[0]), float(np.exp(rg.x[1])), ll_g),
                            sg=(float(rsg.x[0]), float(np.exp(rsg.x[1])), float(np.exp(rsg.x[2])), ll_sg),
                            sc=(float(rsc.x[0]), float(rsc.x[1]), ll_sc),
                            f145=(f145_g, f145_sg, f145_sc),
                            ts_turn=ts_turn, ts_gcut=ts_gcut, ts_scut=ts_scut)
        print(f"\n[{tag}] (M_max={Mmax:.2f})")
        print(f"  Gaussian   : mu={rg.x[0]:.3f}, sig={np.exp(rg.x[1]):.3f}, lnL={ll_g:.2f} | extrap f(M>-14.5)={100*f145_g:.2f}%")
        print(f"  SplitGauss : m0={rsg.x[0]:.3f}, sb={np.exp(rsg.x[1]):.3f}, sf={np.exp(rsg.x[2]):.3f}, lnL={ll_sg:.2f} | extrap f(M>-14.5)={100*f145_sg:.2f}%")
        print(f"  Schechter  : M*={rsc.x[0]:.3f}, alpha={rsc.x[1]:+.3f}, lnL={ll_sc:.2f} | extrap f(M>-14.5)={100*f145_sc:.2f}%")
        print(f"  LRT Turnover (free vs alpha<=-1): 2dlnL = {ts_turn:.2f} (p = {0.5*stats.chi2.sf(max(0,ts_turn),1):.2e})")
        print(f"  LRT HardCut  (Gauss+Cut vs G)   : 2dlnL = {ts_gcut:.2f} | (Schech+Cut vs S): 2dlnL = {ts_scut:.2f}")

    assert lf_fits["A (M_int, 330)"]["ts_turn"] > 110.0
    assert lf_fits["B2e (M_int, 330)"]["ts_turn"] > 40.0
    assert lf_fits["B2 (M_raw, 330)"]["ts_turn"] > 25.0
    assert lf_fits["A (M_int, 331)"]["ts_turn"] > 105.0
    assert lf_fits["B2e (M_int, 331)"]["ts_turn"] > 40.0
    assert lf_fits["A (M_int, 330)"]["ts_gcut"] < 2.0 and lf_fits["B2e (M_int, 330)"]["ts_gcut"] < 3.0
    assert lf_fits["B2e (M_int, 330)"]["ts_scut"] > 8.0
    assert lf_fits["B2e (M_int, 331)"]["ts_scut"] < 3.0  # Including SN 2023usp removes Schechter-cut tension!

    # Numerical Bayes Factors for strict N=330 and sensitivity N=331
    # Identical prior M_cut ~ Uniform(-15.5, -12.0) (width 3.5 mag; likelihood=0 for M_cut < M_max)
    # and Paper-III-constrained prior M_cut ~ Uniform(-14.13, -12.0) (width 2.13 mag)
    print("\nNumerical Bayes Factors (marginalized on uniform grids; prior M_cut ~ U[-15.5, -12.0]):")
    mu_gr = np.linspace(-17.8, -16.0, 37)
    sg_gr = np.linspace(0.55, 1.35, 33)
    Ms_gr = np.linspace(-19.0, -16.0, 49)
    al_gr = np.linspace(-2.5, 2.0, 73)
    Ms_c = np.linspace(-17.8, -16.2, 25)
    al_c = np.linspace(-1.0, 1.2, 33)

    for n_lbl, M_d, mc_lo in [("N=330", M_int, -14.88), ("N=331 (+2023usp)", M_int_331, -14.26)]:
        mc_gr = np.linspace(mc_lo, -12.0, 25)
        n_d = len(M_d)
        const_n = n_d * math.log(n_d) - n_d
        for lbl, vtab in [("A", V_A_tab), ("B2e", V_B2e_tab)]:
            E_g = V_interp(M_lf, vtab)
            cE = float(np.sum(np.log(V_interp(M_d, vtab))))
            # Vectorized/cached Gaussian log-likelihood over (mu, sig) and M_cut
            lmg = np.empty((len(mu_gr), len(sg_gr)))
            lmg_mc = np.empty((len(mc_gr), len(mu_gr), len(sg_gr)))
            mc_masks = [M_lf <= mc for mc in mc_gr]
            for i_m, m in enumerate(mu_gr):
                for i_s, s in enumerate(sg_gr):
                    ls = math.log(s)
                    lg_g = -0.5 * ((M_lf - m) / s) ** 2 - ls
                    sum_d = float(np.sum(-0.5 * ((M_d - m) / s) ** 2 - ls))
                    C0 = float(np.max(lg_g))
                    fgE = np.exp(np.clip(lg_g - C0, -700, 0)) * E_g
                    Ie0 = float(np.trapezoid(fgE, M_lf))
                    lmg[i_m, i_s] = (sum_d - n_d * C0) + cE - n_d * math.log(Ie0) + const_n
                    for k_c, mk in enumerate(mc_masks):
                        Iec = float(np.trapezoid(np.where(mk, fgE, 0.0), M_lf))
                        lmg_mc[k_c, i_m, i_s] = (sum_d - n_d * C0) + cE - n_d * math.log(Iec) + const_n
            mx = float(np.max(lmg))
            lZg = mx + math.log(float(np.trapezoid(np.trapezoid(np.exp(lmg - mx), sg_gr, axis=1), mu_gr)) / (3.0 * 2.2))
            lZgc_arr = np.empty(len(mc_gr))
            for k_c in range(len(mc_gr)):
                mxx = float(np.max(lmg_mc[k_c]))
                lZgc_arr[k_c] = mxx + math.log(float(np.trapezoid(np.trapezoid(np.exp(lmg_mc[k_c] - mxx), sg_gr, axis=1), mu_gr)) / (3.0 * 2.2))
            mxc = float(np.max(lZgc_arr))
            lZgc = mxc + math.log(float(np.trapezoid(np.exp(lZgc_arr - mxc), mc_gr)) / 3.5)

            # Schechter turnover vs no-turnover
            lms = np.array([[eval_ll(M_d, E_g, cE, logf_sc, (ms, al))[0] for al in al_gr] for ms in Ms_gr])
            mxs = float(np.max(lms))
            lZs = mxs + math.log(float(np.trapezoid(np.trapezoid(np.exp(lms - mxs), al_gr, axis=1), Ms_gr)) / (3.0 * 4.5))
            int_nt = al_gr <= -1.0
            int_tr = al_gr >= -1.0
            mx_nt = float(np.max(lms[:, int_nt]))
            lZnt = mx_nt + math.log(float(np.trapezoid(np.trapezoid(np.exp(lms[:, int_nt] - mx_nt), al_gr[int_nt], axis=1), Ms_gr)) / (3.0 * 1.5))
            mx_tr = float(np.max(lms[:, int_tr]))
            lZtr = mx_tr + math.log(float(np.trapezoid(np.trapezoid(np.exp(lms[:, int_tr] - mx_tr), al_gr[int_tr], axis=1), Ms_gr)) / (3.0 * 3.0))

            # Cached Schechter + Cut over (Ms, al) and M_cut
            lmsc_mc = np.empty((len(mc_gr), len(Ms_c), len(al_c)))
            for i_m, ms in enumerate(Ms_c):
                pow_g = 10.0 ** (-0.4 * (M_lf - ms))
                pow_d = 10.0 ** (-0.4 * (M_d - ms))
                dm_g = M_lf - ms
                dm_d = M_d - ms
                for i_a, al in enumerate(al_c):
                    c1 = -0.4 * (al + 1.0) * math.log(10.0)
                    lg_g = c1 * dm_g - pow_g
                    sum_d = float(np.sum(c1 * dm_d - pow_d))
                    for k_c, mk in enumerate(mc_masks):
                        Ck = float(np.max(lg_g[mk]))
                        Iec = float(np.trapezoid(np.where(mk, np.exp(np.clip(lg_g - Ck, -700, 0)), 0.0) * E_g, M_lf))
                        lmsc_mc[k_c, i_m, i_a] = (sum_d - n_d * Ck) + cE - n_d * math.log(Iec) + const_n
            lZsc_arr = np.empty(len(mc_gr))
            for k_c in range(len(mc_gr)):
                mxx = float(np.max(lmsc_mc[k_c]))
                lZsc_arr[k_c] = mxx + math.log(float(np.trapezoid(np.trapezoid(np.exp(lmsc_mc[k_c] - mxx), al_c, axis=1), Ms_c)) / (3.0 * 4.5))
            mxsc = float(np.max(lZsc_arr))
            lZsc = mxsc + math.log(float(np.trapezoid(np.exp(lZsc_arr - mxsc), mc_gr)) / 3.5)
            ip3 = mc_gr >= -14.13
            mxp3 = float(np.max(lZsc_arr[ip3]))
            lZsc_p3 = mxp3 + math.log(float(np.trapezoid(np.exp(lZsc_arr[ip3] - mxp3), mc_gr[ip3])) / (14.13 - 12.0))

            lnbf_turn = lZtr - lZnt
            bf_gcut = math.exp(lZgc - lZg)
            bf_scut = math.exp(lZsc - lZs)
            bf_scut_p3 = math.exp(lZsc_p3 - lZs)
            print(f"  {n_lbl:16s} Model {lbl:3s}: lnBF(turn)={lnbf_turn:+6.2f} | BF(G+Cut/G)={bf_gcut:.3f} | BF(S+Cut/S)={bf_scut:.3f} | BF(S+Cut>=-14.13/S)={bf_scut_p3:.3f}")
            assert lnbf_turn > 20.0
            assert bf_gcut < 1.2
            assert bf_scut_p3 < 1.5

    # Parametric bootstrap for hard-cutoff LRT (200 deterministic simulations each for N=330 and N=331)
    rng_b = np.random.default_rng(123)
    print("\nParametric bootstrap for hard-cutoff LRT (n_boot=200):")
    for n_sim, lbl, vtab, fkey in [
        (330, "A (330)",   V_A_tab,   "A (M_int, 330)"),
        (330, "B2e (330)", V_B2e_tab, "B2e (M_int, 330)"),
        (331, "A (331)",   V_A_tab,   "A (M_int, 331)"),
        (331, "B2e (331)", V_B2e_tab, "B2e (M_int, 331)"),
    ]:
        E_g = V_interp(M_lf, vtab)
        cE = 0.0
        mu0, sig0, _ = lf_fits[fkey]["g"]
        Ms0, al0, _ = lf_fits[fkey]["sc"]
        ts_g_obs = lf_fits[fkey]["ts_gcut"]
        ts_s_obs = lf_fits[fkey]["ts_scut"]

        pdf_g = np.exp(-0.5 * ((M_lf - mu0) / sig0) ** 2) * E_g
        cdf_g = np.cumsum(pdf_g); cdf_g /= cdf_g[-1]
        lgs = -0.4 * (al0 + 1.0) * (M_lf - Ms0) * np.log(10.0) - 10.0 ** (-0.4 * (M_lf - Ms0))
        pdf_s = np.exp(lgs - np.max(lgs)) * E_g
        cdf_s = np.cumsum(pdf_s); cdf_s /= cdf_s[-1]

        ts_gb, ts_sb = [], []
        for _ in range(200):
            Mg = np.interp(rng_b.random(n_sim), cdf_g, M_lf)
            l0 = -optimize.minimize(lambda p: -eval_ll(Mg, E_g, cE, logf_g, p)[0], [mu0, math.log(sig0)], method="Nelder-Mead").fun
            lc = -optimize.minimize(lambda p: -eval_ll(Mg, E_g, cE, logf_g, p, float(np.max(Mg)))[0], [mu0, math.log(sig0)], method="Nelder-Mead").fun
            ts_gb.append(2.0 * (lc - l0))

            Ms_d = np.interp(rng_b.random(n_sim), cdf_s, M_lf)
            ls0 = -optimize.minimize(lambda p: -eval_ll(Ms_d, E_g, cE, logf_sc, p)[0], [Ms0, al0], method="Nelder-Mead").fun
            lsc = -optimize.minimize(lambda p: -eval_ll(Ms_d, E_g, cE, logf_sc, p, float(np.max(Ms_d)))[0], [Ms0, al0], method="Nelder-Mead").fun
            ts_sb.append(2.0 * (lsc - ls0))

        pg = float(np.mean(np.array(ts_gb) >= ts_g_obs))
        ps = float(np.mean(np.array(ts_sb) >= ts_s_obs))
        print(f"  Model {lbl:9s}: Gauss cutoff TS={ts_g_obs:.2f} (p_boot={pg:.3f}) | Schechter cutoff TS={ts_s_obs:.2f} (p_boot={ps:.3f})")
        assert pg > 0.15
        if lbl == "B2e (330)":
            assert ps < 0.03
        if lbl == "B2e (331)":
            assert ps > 0.10

    # =========================================================================
    # SECTION 5: RATE CROSSOVER & STRICTLY LIKE-FOR-LIKE H-alpha EMISSION FWHM ROC
    # =========================================================================
    section("5. ZTF CLU RATE CROSSOVER & LIKE-FOR-LIKE H-alpha EMISSION FWHM AUDIT")

    def norm_pl(R_cum, mlo, mhi, gam=0.6):
        integ = (10.0 ** (gam * mhi) - 10.0 ** (gam * mlo)) / (gam * math.log(10.0))
        A = R_cum / integ
        return lambda M: A * 10.0 ** (gam * M)

    phi_LRN = norm_pl(R_LRN_16_11, -16.0, -11.0, 0.6)
    phi_ILRT = norm_pl(R_ILRT_135, -16.0, -13.5, 0.6)

    def print_crossovers(tag_suffix, fkA, fkB, RA, RB):
        muA, sigA, _ = lf_fits[fkA]["g"]
        m0A, sbA, sfA, _ = lf_fits[fkA]["sg"]
        muB, sigB, _ = lf_fits[fkB]["g"]
        m0B, sbB, sfB, _ = lf_fits[fkB]["sg"]
        iip_fns = [
            ("A-Gauss",      lambda m: RA * math.exp(-0.5 * ((m - muA) / sigA) ** 2) / (sigA * math.sqrt(2 * math.pi))),
            ("A-SplitGauss", lambda m: RA * math.exp(-0.5 * ((m - m0A) / (sbA if m <= m0A else sfA)) ** 2) / (math.sqrt(math.pi / 2) * (sbA + sfA))),
            ("B2e-Gauss",    lambda m: RB * math.exp(-0.5 * ((m - muB) / sigB) ** 2) / (sigB * math.sqrt(2 * math.pi))),
            ("B2e-SplitG",   lambda m: RB * math.exp(-0.5 * ((m - m0B) / (sbB if m <= m0B else sfB)) ** 2) / (math.sqrt(math.pi / 2) * (sbB + sfB))),
        ]
        print(f"Rate crossovers ({tag_suffix}):")
        for lbl, fn in iip_fns:
            mx_il = optimize.brentq(lambda m: fn(m) - phi_ILRT(m), -16.5, -12.0)
            mx_lr = optimize.brentq(lambda m: fn(m) - phi_LRN(m), -16.5, -12.0)
            r13 = phi_LRN(-13.0) / fn(-13.0)
            fpr90 = 1.0 / (9.0 * r13)
            print(f"  {lbl:14s}: M_x(ILRT=IIP)={mx_il:.2f}, M_x(LRN=IIP)={mx_lr:.2f} | LRN/IIP at -13.0 = {r13:.1f}x (max FPR for 90% purity = {fpr90:.2e})")
            assert -14.8 < mx_lr < -13.6 and r13 > 10.0

    print_crossovers("strict N=330", "A (M_int, 330)", "B2e (M_int, 330)", cal["A"]["R_tot"], cal["B2e"]["R_tot"])
    print_crossovers("sensitivity N=331 (+SN 2023usp)", "A (M_int, 331)", "B2e (M_int, 331)", cal["A"]["R_tot_331"], cal["B2e"]["R_tot_331"])

    # STRICTLY LIKE-FOR-LIKE H-alpha EMISSION FWHM ROC AUCs (Mann-Whitney U)
    def auc_mw(a, b):
        u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        return float(u / (len(a) * len(b))), float(p)

    ll_all_med = [float(np.median([x / LAM_HA * C_KMS for x in eps])) for _, _, _, _, eps in PAPER3_NEB_HA_FWHM_A]
    ll_all_max = [float(np.max([x / LAM_HA * C_KMS for x in eps]))    for _, _, _, _, eps in PAPER3_NEB_HA_FWHM_A]
    ll_cln_med = [float(np.median([x / LAM_HA * C_KMS for x in eps])) for _, _, _, cln, eps in PAPER3_NEB_HA_FWHM_A if cln]
    ll_cln_max = [float(np.max([x / LAM_HA * C_KMS for x in eps]))    for _, _, _, cln, eps in PAPER3_NEB_HA_FWHM_A if cln]
    lrn_t4_med = [float(np.median(v)) for _, v in KARAM_LRN_EPOCHS]
    lrn_t4_max = [float(np.max(v))    for _, v in KARAM_LRN_EPOCHS]
    ilrt_t4_med = [float(np.median(v)) for _, v in KARAM_ILRT_EPOCHS]
    ilrt_t4_max = [float(np.max(v))    for _, v in KARAM_ILRT_EPOCHS]

    assert len(ll_all_med) == 18 and len(ll_cln_med) == 16
    assert len(lrn_t4_med) == 7 and len(ilrt_t4_med) == 8 and len(KARAM_LBV_T1_MAX) == 3

    print("\nStrictly Like-for-Like H-alpha Emission FWHM ROC AUCs (NO photospheric P-Cygni absorption):")
    for lbl, lla, lrna, ilrta in [
        ("Per-SN MEDIAN (n=18 LLIIP vs K23 Table 4 median)", ll_all_med, lrn_t4_med, ilrt_t4_med),
        ("Per-SN MAX    (n=18 LLIIP vs K23 Table 4 max)   ", ll_all_max, lrn_t4_max, ilrt_t4_max),
        ("Per-SN MAX    (n=18 LLIIP vs K23 Table 1 max)   ", ll_all_max, KARAM_LRN_T1_MAX, KARAM_ILRT_T1_MAX),
        ("Per-SN MEDIAN (n=16 clean LLIIP vs K23 T4 med)  ", ll_cln_med, lrn_t4_med, ilrt_t4_med),
        ("Per-SN MAX    (n=16 clean LLIIP vs K23 T4 max)  ", ll_cln_max, lrn_t4_max, ilrt_t4_max),
    ]:
        a_lrn, p_lrn = auc_mw(lla, lrna)
        a_ilr, p_ilr = auc_mw(lla, ilrta)
        a_lbv, p_lbv = auc_mw(lla, KARAM_LBV_T1_MAX)
        a_il,  p_il  = auc_mw(ilrta, lrna)
        print(f"  {lbl}:")
        print(f"    LLIIP vs LRN={a_lrn:.3f} (p={p_lrn:.2e}) | vs ILRT={a_ilr:.3f} (p={p_ilr:.2e}) | vs LBV={a_lbv:.3f} (p={p_lbv:.3f}) | ILRT vs LRN={a_il:.3f} (p={p_il:.4f})")
        assert a_lrn == 1.0 and a_ilr > 0.97 and a_lbv < 0.50

    a_late_il, p_late_il = auc_mw(ll_cln_med, LATE_ILRT_FWHM)
    print(f"  Late-time (>100 d) phase-matched check (n=16 clean LLIIP vs n=4 late ILRT [K23+Valerin25b]): AUC={a_late_il:.3f} (p={p_late_il:.2e})")
    assert a_late_il == 1.0

    # Classification-loss single-event rate perturbations for the 3 Karambelkar+23 borderline M_r > -14 events
    print("\nClassification-loss single-event rate perturbations (scaled to Karambelkar+23 3.72 yr):")
    for ztf, mr in [("ZTF20abwilhb", -13.87), ("ZTF20acivtfy", -13.72), ("ZTF21aapngrj", -12.75)]:
        dRA = 1.0 / (cal["A"]["VT0"] * (T_KARAM / T_CLU) * float(V_interp(mr, V_A_tab)))
        dRB = 1.0 / (cal["B2e"]["VT0"] * (T_KARAM / T_CLU) * float(V_interp(mr, V_B2e_tab)))
        print(f"  {ztf} (M_r={mr:.2f}): dR_A = {dRA:6.0f} | dR_B2e = {dRB:6.0f} Gpc^-3 yr^-1")

    # =========================================================================
    # SECTION 6: PAPER III ECSN DIAGNOSTIC AUDIT & RIGOROUS RATE / dM_sAGB BOUNDS
    # =========================================================================
    section("6. PAPER III ECSN DIAGNOSTIC AUDIT & RIGOROUS RATE / dM_sAGB BOUNDS")

    weights = np.array([1.0, 0.2, 1.0, 1.0, 0.2, 1.0, 0.2])
    for sn, ph, st, sc_pub in PAPER3_ZTF_ECSN + PAPER3_MODEL_ECSN:
        sc_calc = float(np.dot(weights, st) / np.sum(weights))
        assert abs(round(sc_calc, 2) - sc_pub) <= 0.011, f"Score mismatch for {sn}: {sc_calc:.3f} vs {sc_pub}"

    ca_oi_maybe_obs = sum(1 for _, _, st, _ in PAPER3_ZTF_ECSN if st[5] == 0)
    ca_oi_maybe_mod = sum(1 for _, _, st, _ in PAPER3_MODEL_ECSN if st[5] == 0)
    assert ca_oi_maybe_obs == 42 and len(PAPER3_ZTF_ECSN) == 47
    assert ca_oi_maybe_mod == 9 and len(PAPER3_MODEL_ECSN) == 9

    by_sn = {}
    for sn, ph, st, sc in PAPER3_ZTF_ECSN:
        by_sn.setdefault(sn, []).append((ph, st, sc))

    unit_idx = [0, 2, 3, 5]  # He I 7065, [C I] 8727, O I 7774, [Ca II]/[O I]
    resolved_sns = [sn for sn, lst in by_sn.items() if any(st[j] != 0 for _, st, _ in lst for j in unit_idx)]
    unresolved_sns = sorted(set(by_sn.keys()) - set(resolved_sns))
    he_dis_sns = [sn for sn in resolved_sns if any(st[0] == -1 for _, st, _ in by_sn[sn])]
    he_absent_sns = sorted(set(resolved_sns) - set(he_dis_sns))
    print(f"[Ca II]/[O I] maybe rate: {ca_oi_maybe_obs}/{len(PAPER3_ZTF_ECSN)} ({100*ca_oi_maybe_obs/47:.1f}%) obs, {ca_oi_maybe_mod}/9 (100%) 9Msun models")
    print(f"Resolved unit-weight ZTF LLIIP sample: n_eff = {len(resolved_sns)}/19 (unresolved={len(unresolved_sns)}: {unresolved_sns})")
    print(f"  He I 7065 detected (Fe-CCSN favored): {len(he_dis_sns)}/14 | He-absent/no-CI candidates: {len(he_absent_sns)}/14 ({he_absent_sns})")
    assert len(resolved_sns) == 14 and len(unresolved_sns) == 5 and len(he_dis_sns) == 11 and len(he_absent_sns) == 3

    def cp95(k, n):
        return 1.0 if k >= n else float(stats.beta.ppf(0.95, k + 1, n - k))

    def jf95(k, n):
        return float(stats.beta.ppf(0.95, k + 0.5, n - k + 0.5))

    def salpeter_dM(f, Mmin=8.5, Mmax=120.0, alpha=2.35):
        g = alpha - 1.0
        I = (Mmin ** (-g) - Mmax ** (-g)) / g
        rhs = Mmin ** (-g) - g * f * I
        return float(rhs ** (-1.0 / g) - Mmin) if rhs > 0 else float("nan")

    p3_r_28, p3_r_19 = R_P1_LLIIP * (2 / 28), R_P1_LLIIP * (2 / 19)
    p3_dm_28, p3_dm_19 = salpeter_dM(0.08 * (2 / 28), 8.5, 120.0), salpeter_dM(0.08 * (2 / 19), 8.5, 120.0)
    print(f"Paper III point estimates (2/28, 2/19): R = {p3_r_28:.0f}, {p3_r_19:.0f} Gpc^-3 yr^-1 | dM_sAGB(120) = {p3_dm_28:.3f}, {p3_dm_19:.3f} Msun")
    assert abs(p3_dm_28 - 0.0351) < 0.001
    assert abs(p3_dm_19 - 0.0519) < 0.001

    print("\nClopper-Pearson & Jeffreys 95% upper bounds on f_{ECSN|LLIIP}, R_ECSN, and dM_sAGB:")
    for lbl, k, n in [
        ("Strict k=0/19 (MAR)", 0, 19),
        ("Strict k=0/14 (resolved)", 0, 14),
        ("Score k<=2/19 (MAR)", 2, 19),
        ("Score k<=2/14 (resolved)", 2, 14),
        ("He-absent k<=3/14", 3, 14),
    ]:
        c, j = cp95(k, n), jf95(k, n)
        r_p1 = c * R_P1_LLIIP
        r_b2 = c * cal["B2e"]["R_ll"]
        dm_p1_120 = salpeter_dM(c * 0.08, 8.5, 120.0)
        dm_p1_20  = salpeter_dM(c * 0.08, 8.5, 20.0)
        dm_b2_120 = salpeter_dM(c * 0.135, 8.5, 120.0)
        dm_b2_20  = salpeter_dM(c * 0.135, 8.5, 20.0)
        print(f"  {lbl:26s}: CP95={c:.3f} (J95={j:.3f}) | P1: R95={r_p1:4.0f}, dM(120/20)={dm_p1_120:.3f}/{dm_p1_20:.3f} | B2e: R95={r_b2:4.0f}, dM(120/20)={dm_b2_120:.3f}/{dm_b2_20:.3f}")

    # Hierarchical Monte Carlo propagation including multi-channel LLIIP + ILRT (M_r <= -13.5)
    rng = np.random.default_rng(2026)
    Nmc = 100000
    u1 = rng.normal(0, 1, Nmc)
    f_ll_P1 = np.clip(0.08 + np.where(u1 >= 0, 0.01 * u1, 0.02 * u1), 0.02, 0.20)
    f_ll_B2 = np.clip(rng.normal(0.135, 0.025, Nmc), 0.05, 0.30)
    R_ll_P1 = np.maximum(100.0, rng.normal(7300.0, 600.0, Nmc))
    R_ll_B2 = np.maximum(100.0, rng.normal(cal["B2e"]["R_ll"], 2500.0, Nmc))
    u2 = rng.normal(0, 1, Nmc)
    R_ilrt = np.maximum(0.0, 2600.0 + np.where(u2 >= 0, 1800.0 * u2, 1400.0 * u2))
    f_ilrt = R_ilrt / 1.01e5

    print("\nHierarchical 95% credible upper bounds (Jeffreys Beta x rate/fraction uncertainty):")
    for lbl, k, n, R_ll, f_ll, add_ilrt in [
        ("P1 LLIIP strict (k=0/19)",           0, 19, R_ll_P1, f_ll_P1, False),
        ("P1 LLIIP score (k<=2/19)",           2, 19, R_ll_P1, f_ll_P1, False),
        ("P1 LLIIP resolved (k<=2/14)",        2, 14, R_ll_P1, f_ll_P1, False),
        ("B2e LLIIP strict (k=0/14)",          0, 14, R_ll_B2, f_ll_B2, False),
        ("B2e LLIIP score (k<=2/19)",          2, 19, R_ll_B2, f_ll_B2, False),
        ("B2e LLIIP resolved (k<=2/14)",       2, 14, R_ll_B2, f_ll_B2, False),
        ("P1 LLIIP(2/19) + ILRT(M<=-13.5)",    2, 19, R_ll_P1, f_ll_P1, True),
        ("B2e LLIIP(2/19) + ILRT(M<=-13.5)",   2, 19, R_ll_B2, f_ll_B2, True),
    ]:
        p_dr = rng.beta(k + 0.5, n - k + 0.5, Nmc)
        R_dr = p_dr * R_ll + (R_ilrt if add_ilrt else 0.0)
        f_dr = p_dr * f_ll + (f_ilrt if add_ilrt else 0.0)
        R95 = float(np.percentile(R_dr, 95))
        f95 = float(np.percentile(f_dr, 95))
        dm120 = salpeter_dM(f95, 8.5, 120.0)
        dm20  = salpeter_dM(f95, 8.5, 20.0)
        print(f"  {lbl:34s}: R95={R95:5.0f} Gpc^-3 yr^-1 | f_CC,95={100*f95:5.2f}% | dM95(120)={dm120:.3f} | dM95(20)={dm20:.3f} Msun")

    elapsed = time.time() - t0
    print(f"\nALL CHECKS PASSED in {elapsed:.1f} s.")


if __name__ == "__main__":
    main()
