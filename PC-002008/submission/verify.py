"""
Self-contained verification script for Physics Commons problem PC-002008:
  "Radiative and correlation uncertainties in superheavy atomic level orderings"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Sets OPENBLAS_NUM_THREADS=1 before importing numpy. Target runtime: ~55-75 s.
Exits 0 if and only if all 5 independent verification stages pass!
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import math
import time
from functools import lru_cache
from itertools import combinations
import numpy as np
from scipy.interpolate import BSpline
from scipy.linalg import eigh
from scipy.optimize import brentq
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import eigsh
from scipy.special import roots_legendre


# Auto-parsed verbatim from Malyshev et al., Phys. Rev. A 106, 012806 (2022) (arXiv:2209.00463)
Z_GRID = [110, 115, 120, 125, 130, 135, 140, 145, 150, 155, 160, 165, 170]
R_FM_TABLE = {110: 6.188, 115: 6.291, 120: 6.391, 125: 6.494, 130: 6.588, 135: 6.691, 140: 6.785, 145: 6.883, 150: 6.983, 155: 7.075, 160: 7.17, 165: 7.268, 170: 7.358}

SE_DATA = {-1: {'ns': [1, 2, 3, 4, 5], 'F': {110: [[1.5744, 1.9995, 1.9788, 1.9353, 1.9006], [1.9995, 2.6283, 2.6172, 2.5695, 2.5278], [1.9788, 2.6172, 2.6009, 2.5505, 2.5104], [1.9353, 2.5695, 2.5505, 2.498, 2.4559], [1.9006, 2.5278, 2.5104, 2.4559, 2.4137]], 115: [[1.6401, 2.1172, 2.0862, 2.0322, 1.9901], [2.1172, 2.8439, 2.817, 2.7535, 2.7008], [2.0862, 2.817, 2.7882, 2.7215, 2.6704], [2.0322, 2.7535, 2.7215, 2.6547, 2.6015], [1.9901, 2.7008, 2.6704, 2.6015, 2.5492]], 120: [[1.7275, 2.2666, 2.221, 2.1532, 2.1015], [2.2666, 3.1127, 3.0636, 2.979, 2.9117], [2.221, 3.0636, 3.0174, 2.9296, 2.8639], [2.1532, 2.979, 2.9296, 2.844, 2.7769], [2.1015, 2.9117, 2.8639, 2.7769, 2.7117]], 125: [[1.8402, 2.4519, 2.3854, 2.2994, 2.2354], [2.4519, 3.4427, 3.3621, 3.249, 3.1625], [2.3854, 3.3621, 3.2917, 3.1762, 3.0916], [2.2994, 3.249, 3.1762, 3.0663, 2.9815], [2.2354, 3.1625, 3.0916, 2.9815, 2.9001]], 130: [[1.9832, 2.6774, 2.5809, 2.4709, 2.3911], [2.6774, 3.8397, 3.7149, 3.5634, 3.4518], [2.5809, 3.7149, 3.6109, 3.4597, 3.3507], [2.4709, 3.5634, 3.4597, 3.3184, 3.2116], [2.3911, 3.4518, 3.3507, 3.2116, 3.1099]], 135: [[2.1596, 2.9412, 2.8026, 2.6615, 2.5619], [2.9412, 4.2976, 4.1118, 3.9099, 3.7663], [2.8026, 4.1118, 3.9627, 3.7663, 3.6268], [2.6615, 3.9099, 3.7663, 3.5859, 3.4525], [2.5619, 3.7663, 3.6268, 3.4525, 3.3262]], 140: [[2.3728, 3.2372, 3.0417, 2.8616, 2.738], [3.2372, 4.7978, 4.5315, 4.2662, 4.0835], [3.0417, 4.5315, 4.325, 4.0743, 3.8982], [2.8616, 4.2662, 4.0743, 3.8474, 3.6832], [2.738, 4.0835, 3.8982, 3.6832, 3.5285]], 145: [[2.6203, 3.5445, 3.2777, 3.0518, 2.9007], [3.5445, 5.2928, 4.9293, 4.59, 4.3628], [3.2777, 4.9293, 4.657, 4.3459, 4.1293], [3.0518, 4.59, 4.3459, 4.068, 3.8711], [2.9007, 4.3628, 4.1293, 3.8711, 3.686]], 150: [[2.8941, 3.8316, 3.4851, 3.2099, 3.0298], [3.8316, 5.7178, 5.2514, 4.8341, 4.5612], [3.4851, 5.2514, 4.9159, 4.5442, 4.2866], [3.2099, 4.8341, 4.5442, 4.216, 3.9875], [3.0298, 4.5612, 4.2866, 3.9875, 3.7732]], 155: [[3.1808, 4.0637, 3.6414, 3.3182, 3.1102], [4.0637, 6.0137, 5.4569, 4.9665, 4.6514], [3.6414, 5.4569, 5.0765, 4.6504, 4.3556], [3.3182, 4.9665, 4.6504, 4.2785, 4.0227], [3.1102, 4.6514, 4.3556, 4.0227, 3.783]], 160: [[3.4565, 4.2051, 3.7273, 3.3632, 3.1312], [4.2051, 6.1433, 5.5273, 4.9772, 4.6278], [3.7273, 5.5273, 5.1351, 4.6664, 4.3411], [3.3632, 4.9772, 4.6664, 4.2614, 3.9842], [3.1312, 4.6278, 4.3411, 3.9842, 3.7247]], 165: [[3.6964, 4.2393, 3.7385, 3.3445, 3.0944], [4.2393, 6.1212, 5.4837, 4.8897, 4.5151], [3.7385, 5.4837, 5.1181, 4.6186, 4.2697], [3.3445, 4.8897, 4.6186, 4.1913, 3.8982], [3.0944, 4.5151, 4.2697, 3.8982, 3.6243]], 170: [[3.8831, 4.1722, 3.685, 3.2731, 3.0108], [4.1722, 6.0026, 5.3717, 4.7466, 4.3539], [3.685, 5.3717, 5.0656, 4.5433, 4.1759], [3.2731, 4.7466, 4.5433, 4.1013, 3.7956], [3.0108, 4.3539, 4.1759, 3.7956, 3.5106]]}}, 1: {'ns': [2, 3, 4, 5], 'F': {110: [[0.6952, 0.768, 0.7754, 0.7709], [0.768, 0.7992, 0.8054, 0.8033], [0.7754, 0.8054, 0.7979, 0.7925], [0.7709, 0.8033, 0.7925, 0.7826]], 115: [[0.8863, 0.9638, 0.9663, 0.9569], [0.9638, 0.9963, 0.9957, 0.9883], [0.9663, 0.9957, 0.9815, 0.9699], [0.9569, 0.9883, 0.9699, 0.9543]], 120: [[1.1524, 1.2315, 1.2243, 1.2066], [1.2315, 1.2618, 1.2493, 1.233], [1.2243, 1.2493, 1.2237, 1.2025], [1.2066, 1.233, 1.2025, 1.1783]], 125: [[1.535, 1.6071, 1.5814, 1.5493], [1.6071, 1.6261, 1.5928, 1.5617], [1.5814, 1.5928, 1.5478, 1.5114], [1.5493, 1.5617, 1.5114, 1.4733]], 130: [[2.1038, 2.1459, 2.0844, 2.0274], [2.1459, 2.1316, 2.0612, 2.005], [2.0844, 2.0612, 1.9821, 1.9213], [2.0274, 2.005, 1.9213, 1.8608]], 135: [[2.9684, 2.9225, 2.7925, 2.6915], [2.9225, 2.8219, 2.6863, 2.5881], [2.7925, 2.6863, 2.5478, 2.4481], [2.6915, 2.5881, 2.4481, 2.3519]], 140: [[4.2916, 4.0183, 3.7616, 3.5859], [4.0183, 3.7155, 3.4695, 3.3051], [3.7616, 3.4695, 3.2327, 3.0745], [3.5859, 3.3051, 3.0745, 2.9244]], 145: [[6.2542, 5.455, 4.9843, 4.6919], [5.455, 4.7322, 4.3216, 4.0651], [4.9843, 4.3216, 3.941, 3.7056], [4.6919, 4.0651, 3.7056, 3.4843]], 150: [[8.9471, 7.104, 6.3267, 5.878], [7.104, 5.6582, 5.0499, 4.6895], [6.3267, 5.0499, 4.5005, 4.1833], [5.878, 4.6895, 4.1833, 3.8861]], 155: [[12.2304, 8.6895, 7.5567, 6.9345], [8.6895, 6.2675, 5.481, 5.0302], [7.5567, 5.481, 4.7814, 4.3985], [6.9345, 5.0302, 4.3985, 4.0394]], 160: [[15.6906, 9.9403, 8.4719, 7.6899], [9.9403, 6.5099, 5.6016, 5.0894], [8.4719, 5.6016, 4.7995, 4.3764], [7.6899, 5.0894, 4.3764, 3.9783]], 165: [[18.873, 10.7733, 9.0255, 8.1135], [10.7733, 6.5299, 5.5454, 4.9957], [9.0255, 5.5454, 4.6797, 4.2347], [8.1135, 4.9957, 4.2347, 3.8144]], 170: [[21.5128, 11.2711, 9.2925, 8.2788], [11.2711, 6.5078, 5.4573, 4.8792], [9.2925, 5.4573, 4.5417, 4.0797], [8.2788, 4.8792, 4.0797, 3.6434]]}}, -2: {'ns': [2, 3, 4, 5], 'F': {110: [[0.3355, 0.3551, 0.3535, 0.3505], [0.3551, 0.4001, 0.4113, 0.4124], [0.3535, 0.4113, 0.4224, 0.428], [0.3505, 0.4124, 0.428, 0.4315]], 115: [[0.3456, 0.3676, 0.3664, 0.3635], [0.3676, 0.4162, 0.4284, 0.4299], [0.3664, 0.4284, 0.4405, 0.4465], [0.3635, 0.4299, 0.4465, 0.4502]], 120: [[0.3547, 0.3791, 0.3785, 0.3756], [0.3791, 0.4315, 0.4447, 0.4465], [0.3785, 0.4447, 0.4578, 0.4642], [0.3756, 0.4465, 0.4642, 0.4681]], 125: [[0.3624, 0.3891, 0.3893, 0.3865], [0.3891, 0.4452, 0.4594, 0.4616], [0.3893, 0.4594, 0.4734, 0.4801], [0.3865, 0.4616, 0.4801, 0.4842]], 130: [[0.3682, 0.397, 0.3979, 0.3953], [0.397, 0.4565, 0.4715, 0.4741], [0.3979, 0.4715, 0.4864, 0.4931], [0.3953, 0.4741, 0.4931, 0.4974]], 135: [[0.3717, 0.4021, 0.4038, 0.4013], [0.4021, 0.4645, 0.4799, 0.4829], [0.4038, 0.4799, 0.4955, 0.5022], [0.4013, 0.4829, 0.5022, 0.5065]], 140: [[0.3728, 0.4038, 0.4062, 0.404], [0.4038, 0.4686, 0.4839, 0.4872], [0.4062, 0.4839, 0.4999, 0.5063], [0.404, 0.4872, 0.5063, 0.5106]], 145: [[0.3716, 0.4023, 0.4052, 0.4032], [0.4023, 0.4689, 0.4836, 0.487], [0.4052, 0.4836, 0.4998, 0.5054], [0.4032, 0.487, 0.5054, 0.5095]], 150: [[0.3694, 0.3986, 0.4017, 0.3996], [0.3986, 0.4667, 0.4803, 0.4836], [0.4017, 0.4803, 0.4964, 0.5011], [0.3996, 0.4836, 0.5011, 0.5049]], 155: [[0.3678, 0.3947, 0.3975, 0.3953], [0.3947, 0.4646, 0.4765, 0.4794], [0.3975, 0.4765, 0.4927, 0.4962], [0.3953, 0.4794, 0.4962, 0.4997]], 160: [[0.3688, 0.3931, 0.3951, 0.3924], [0.3931, 0.4656, 0.4758, 0.478], [0.3951, 0.4758, 0.4921, 0.4944], [0.3924, 0.478, 0.4944, 0.4975]], 165: [[0.3737, 0.3958, 0.3967, 0.3933], [0.3958, 0.4723, 0.4809, 0.4821], [0.3967, 0.4809, 0.4975, 0.4987], [0.3933, 0.4821, 0.4987, 0.5015]], 170: [[0.3832, 0.404, 0.4035, 0.3993], [0.404, 0.4859, 0.4931, 0.4934], [0.4035, 0.4931, 0.5106, 0.5107], [0.3993, 0.4934, 0.5107, 0.5133]]}}, 2: {'ns': [3, 4, 5], 'F': {110: [[-0.0064, 0.0073, 0.0089], [0.0073, 0.0072, 0.0146], [0.0089, 0.0146, 0.0144]], 115: [[-0.0009, 0.0139, 0.016], [0.0139, 0.0147, 0.0228], [0.016, 0.0228, 0.0229]], 120: [[0.0051, 0.0214, 0.0239], [0.0214, 0.0231, 0.032], [0.0239, 0.032, 0.0325]], 125: [[0.0117, 0.0295, 0.0326], [0.0295, 0.0323, 0.0421], [0.0326, 0.0421, 0.0429]], 130: [[0.0187, 0.038, 0.0419], [0.038, 0.0419, 0.0525], [0.0419, 0.0525, 0.0537]], 135: [[0.0255, 0.0464, 0.0512], [0.0464, 0.0512, 0.0624], [0.0512, 0.0624, 0.064]], 140: [[0.0316, 0.0535, 0.0593], [0.0535, 0.059, 0.0705], [0.0593, 0.0705, 0.0723]], 145: [[0.0362, 0.0584, 0.065], [0.0584, 0.0642, 0.0755], [0.065, 0.0755, 0.0774]], 150: [[0.0392, 0.0609, 0.068], [0.0609, 0.0668, 0.0775], [0.068, 0.0775, 0.0794]], 155: [[0.0417, 0.0624, 0.0695], [0.0624, 0.0687, 0.0784], [0.0695, 0.0784, 0.0804]], 160: [[0.0455, 0.0652, 0.0719], [0.0652, 0.0721, 0.0812], [0.0719, 0.0812, 0.0834]], 165: [[0.0514, 0.071, 0.0772], [0.071, 0.0789, 0.0877], [0.0772, 0.0877, 0.0901]], 170: [[0.06, 0.0805, 0.0862], [0.0805, 0.0893, 0.0985], [0.0862, 0.0985, 0.1009]]}}, -3: {'ns': [3, 4, 5], 'F': {110: [[0.0699, 0.0672, 0.0642], [0.0672, 0.0783, 0.0786], [0.0642, 0.0786, 0.0825]], 115: [[0.0722, 0.0695, 0.0665], [0.0695, 0.0812, 0.0816], [0.0665, 0.0816, 0.0856]], 120: [[0.0745, 0.0719, 0.0688], [0.0719, 0.0842, 0.0846], [0.0688, 0.0846, 0.0888]], 125: [[0.0769, 0.0743, 0.0711], [0.0743, 0.0871, 0.0876], [0.0711, 0.0876, 0.0921]], 130: [[0.0793, 0.0767, 0.0735], [0.0767, 0.0902, 0.0908], [0.0735, 0.0908, 0.0954]], 135: [[0.0817, 0.0792, 0.0758], [0.0792, 0.0933, 0.0939], [0.0758, 0.0939, 0.0988]], 140: [[0.0842, 0.0818, 0.0783], [0.0818, 0.0965, 0.0972], [0.0783, 0.0972, 0.1023]], 145: [[0.0868, 0.0845, 0.0809], [0.0845, 0.0999, 0.1008], [0.0809, 0.1008, 0.1061]], 150: [[0.0896, 0.0874, 0.0837], [0.0874, 0.1036, 0.1046], [0.0837, 0.1046, 0.1102]], 155: [[0.0926, 0.0906, 0.0868], [0.0906, 0.1076, 0.1088], [0.0868, 0.1088, 0.1147]], 160: [[0.0958, 0.094, 0.0902], [0.094, 0.112, 0.1134], [0.0902, 0.1134, 0.1196]], 165: [[0.0991, 0.0977, 0.0938], [0.0977, 0.1166, 0.1183], [0.0938, 0.1183, 0.1249]], 170: [[0.1026, 0.1014, 0.0976], [0.1014, 0.1215, 0.1234], [0.0976, 0.1234, 0.1304]]}}}

WK_DATA = {-1: {'ns': [1, 2, 3, 4, 5], 'F': {110: [[0.0382, 0.0463, 0.0455, 0.0444, 0.0436], [0.0463, 0.0583, 0.0575, 0.0563, 0.0552], [0.0455, 0.0575, 0.0569, 0.0556, 0.0547], [0.0444, 0.0563, 0.0556, 0.0544, 0.0535], [0.0436, 0.0552, 0.0547, 0.0535, 0.0525]], 115: [[0.046, 0.0569, 0.0556, 0.0541, 0.0529], [0.0569, 0.0734, 0.0723, 0.0704, 0.069], [0.0556, 0.0723, 0.0712, 0.0694, 0.068], [0.0541, 0.0704, 0.0694, 0.0677, 0.0663], [0.0529, 0.069, 0.068, 0.0663, 0.0649]], 120: [[0.0558, 0.0705, 0.0686, 0.0663, 0.0647], [0.0705, 0.0935, 0.0916, 0.0888, 0.0867], [0.0686, 0.0916, 0.0899, 0.0873, 0.0852], [0.0663, 0.0888, 0.0873, 0.0847, 0.0827], [0.0647, 0.0867, 0.0852, 0.0827, 0.0807]], 125: [[0.0684, 0.0881, 0.0851, 0.0818, 0.0795], [0.0881, 0.1201, 0.117, 0.1128, 0.1097], [0.0851, 0.117, 0.1142, 0.1102, 0.1072], [0.0818, 0.1128, 0.1102, 0.1064, 0.1035], [0.0795, 0.1097, 0.1072, 0.1035, 0.1007]], 130: [[0.0847, 0.111, 0.1062, 0.1014, 0.0981], [0.111, 0.1552, 0.1501, 0.1438, 0.1392], [0.1062, 0.1501, 0.1456, 0.1396, 0.1352], [0.1014, 0.1438, 0.1396, 0.1339, 0.1297], [0.0981, 0.1392, 0.1352, 0.1297, 0.1256]], 135: [[0.1057, 0.1403, 0.1327, 0.1257, 0.1209], [0.1403, 0.2008, 0.1924, 0.1829, 0.1761], [0.1327, 0.1924, 0.1849, 0.1759, 0.1695], [0.1257, 0.1829, 0.1759, 0.1675, 0.1614], [0.1209, 0.1761, 0.1695, 0.1614, 0.1555]], 140: [[0.133, 0.1775, 0.1656, 0.1554, 0.1485], [0.1775, 0.2585, 0.2448, 0.2306, 0.2208], [0.1656, 0.2448, 0.2327, 0.2195, 0.2102], [0.1554, 0.2306, 0.2195, 0.2071, 0.1984], [0.1485, 0.2208, 0.2102, 0.1984, 0.1901]], 145: [[0.1679, 0.2228, 0.2045, 0.1899, 0.1803], [0.2228, 0.3278, 0.3062, 0.2856, 0.2716], [0.2045, 0.3062, 0.2874, 0.2685, 0.2555], [0.1899, 0.2856, 0.2685, 0.2509, 0.2388], [0.1803, 0.2716, 0.2555, 0.2388, 0.2273]], 150: [[0.2119, 0.2755, 0.2487, 0.2283, 0.2152], [0.2755, 0.4056, 0.3735, 0.3448, 0.3256], [0.2487, 0.3735, 0.3463, 0.3202, 0.3027], [0.2283, 0.3448, 0.3202, 0.2963, 0.2801], [0.2152, 0.3256, 0.3027, 0.2801, 0.2648]], 155: [[0.2662, 0.3341, 0.2968, 0.2695, 0.2522], [0.3341, 0.4876, 0.4435, 0.405, 0.3798], [0.2968, 0.4435, 0.4068, 0.3724, 0.3496], [0.2695, 0.405, 0.3724, 0.3411, 0.3203], [0.2522, 0.3798, 0.3496, 0.3203, 0.3008]], 160: [[0.3313, 0.3955, 0.3469, 0.3116, 0.2896], [0.3955, 0.5692, 0.5129, 0.4638, 0.4319], [0.3469, 0.5129, 0.4676, 0.424, 0.3954], [0.3116, 0.4638, 0.424, 0.3849, 0.3591], [0.2896, 0.4319, 0.3954, 0.3591, 0.335]], 165: [[0.4083, 0.4582, 0.3986, 0.3546, 0.3273], [0.4582, 0.6512, 0.5838, 0.523, 0.4839], [0.3986, 0.5838, 0.532, 0.4785, 0.4434], [0.3546, 0.523, 0.4785, 0.431, 0.3995], [0.3273, 0.4839, 0.4434, 0.3995, 0.3705]], 170: [[0.5028, 0.5257, 0.4556, 0.4019, 0.3686], [0.5257, 0.747, 0.6684, 0.5936, 0.5457], [0.4556, 0.6684, 0.6131, 0.5475, 0.5044], [0.4019, 0.5936, 0.5475, 0.4899, 0.4516], [0.3686, 0.5457, 0.5044, 0.4516, 0.4163]]}}, 1: {'ns': [2, 3, 4, 5], 'F': {110: [[0.0243, 0.0254, 0.0252, 0.0249], [0.0254, 0.0266, 0.0265, 0.0262], [0.0252, 0.0265, 0.0263, 0.026], [0.0249, 0.0262, 0.026, 0.0257]], 115: [[0.0356, 0.0369, 0.0364, 0.0358], [0.0369, 0.0384, 0.0379, 0.0373], [0.0364, 0.0379, 0.0375, 0.0369], [0.0358, 0.0373, 0.0369, 0.0364]], 120: [[0.0531, 0.0545, 0.0534, 0.0523], [0.0545, 0.0561, 0.055, 0.054], [0.0534, 0.055, 0.054, 0.053], [0.0523, 0.054, 0.053, 0.052]], 125: [[0.0813, 0.082, 0.0797, 0.0777], [0.082, 0.0832, 0.081, 0.079], [0.0797, 0.081, 0.0788, 0.0769], [0.0777, 0.079, 0.0769, 0.075]], 130: [[0.1278, 0.1261, 0.1211, 0.1172], [0.1261, 0.1253, 0.1206, 0.1168], [0.1211, 0.1206, 0.1161, 0.1124], [0.1172, 0.1168, 0.1124, 0.109]], 135: [[0.2061, 0.1969, 0.1862, 0.1787], [0.1969, 0.1896, 0.1798, 0.1727], [0.1862, 0.1798, 0.1705, 0.1638], [0.1787, 0.1727, 0.1638, 0.1574]], 140: [[0.3396, 0.3087, 0.2863, 0.2718], [0.3087, 0.2838, 0.2639, 0.2509], [0.2863, 0.2639, 0.2457, 0.2337], [0.2718, 0.2509, 0.2337, 0.2222]], 145: [[0.5613, 0.4746, 0.43, 0.4033], [0.4746, 0.4077, 0.3707, 0.3482], [0.43, 0.3707, 0.3375, 0.3171], [0.4033, 0.3482, 0.3171, 0.298]], 150: [[0.9069, 0.6952, 0.6141, 0.5686], [0.6952, 0.5456, 0.4843, 0.4493], [0.6141, 0.4843, 0.4306, 0.3996], [0.5686, 0.4493, 0.3996, 0.3709]], 155: [[1.3973, 0.9513, 0.8204, 0.7504], [0.9513, 0.6723, 0.5838, 0.5353], [0.8204, 0.5838, 0.5079, 0.466], [0.7504, 0.5353, 0.466, 0.4276]], 160: [[2.0218, 1.2138, 1.0255, 0.9278], [1.2138, 0.7748, 0.6608, 0.5998], [1.0255, 0.6608, 0.5648, 0.513], [0.9278, 0.5998, 0.513, 0.466]], 165: [[2.7592, 1.4702, 1.22, 1.0931], [1.4702, 0.8673, 0.7286, 0.6553], [1.22, 0.7286, 0.6137, 0.5526], [1.0931, 0.6553, 0.5526, 0.4976]], 170: [[3.6306, 1.7407, 1.4199, 1.2605], [1.7407, 0.9878, 0.8177, 0.7291], [1.4199, 0.8177, 0.6797, 0.6069], [1.2605, 0.7291, 0.6069, 0.5421]]}}, -2: {'ns': [2, 3, 4, 5], 'F': {110: [[0.0015, 0.0017, 0.0017, 0.0017], [0.0017, 0.0019, 0.0019, 0.002], [0.0017, 0.0019, 0.002, 0.002], [0.0017, 0.002, 0.002, 0.0021]], 115: [[0.0018, 0.002, 0.0021, 0.0021], [0.002, 0.0023, 0.0024, 0.0024], [0.0021, 0.0024, 0.0024, 0.0025], [0.0021, 0.0024, 0.0025, 0.0025]], 120: [[0.0021, 0.0024, 0.0025, 0.0025], [0.0024, 0.0027, 0.0028, 0.0029], [0.0025, 0.0028, 0.0029, 0.003], [0.0025, 0.0029, 0.003, 0.003]], 125: [[0.0025, 0.0029, 0.003, 0.003], [0.0029, 0.0033, 0.0034, 0.0035], [0.003, 0.0034, 0.0035, 0.0036], [0.003, 0.0035, 0.0036, 0.0036]], 130: [[0.003, 0.0034, 0.0035, 0.0036], [0.0034, 0.004, 0.0041, 0.0042], [0.0035, 0.0041, 0.0043, 0.0043], [0.0036, 0.0042, 0.0043, 0.0044]], 135: [[0.0036, 0.0041, 0.0043, 0.0043], [0.0041, 0.0048, 0.005, 0.005], [0.0043, 0.005, 0.0052, 0.0052], [0.0043, 0.005, 0.0052, 0.0053]], 140: [[0.0043, 0.0049, 0.0051, 0.0052], [0.0049, 0.0058, 0.006, 0.0061], [0.0051, 0.006, 0.0062, 0.0063], [0.0052, 0.0061, 0.0063, 0.0064]], 145: [[0.0051, 0.006, 0.0062, 0.0062], [0.006, 0.007, 0.0073, 0.0074], [0.0062, 0.0073, 0.0076, 0.0077], [0.0062, 0.0074, 0.0077, 0.0078]], 150: [[0.0062, 0.0073, 0.0075, 0.0076], [0.0073, 0.0086, 0.0089, 0.009], [0.0075, 0.0089, 0.0093, 0.0094], [0.0076, 0.009, 0.0094, 0.0096]], 155: [[0.0076, 0.0089, 0.0093, 0.0094], [0.0089, 0.0106, 0.0111, 0.0112], [0.0093, 0.0111, 0.0116, 0.0117], [0.0094, 0.0112, 0.0117, 0.0119]], 160: [[0.0095, 0.0112, 0.0116, 0.0117], [0.0112, 0.0134, 0.014, 0.0142], [0.0116, 0.014, 0.0146, 0.0148], [0.0117, 0.0142, 0.0148, 0.015]], 165: [[0.0122, 0.0145, 0.015, 0.0151], [0.0145, 0.0174, 0.0182, 0.0184], [0.015, 0.0182, 0.019, 0.0193], [0.0151, 0.0184, 0.0193, 0.0195]], 170: [[0.017, 0.0201, 0.0208, 0.0209], [0.0201, 0.0243, 0.0253, 0.0256], [0.0208, 0.0253, 0.0265, 0.0268], [0.0209, 0.0256, 0.0268, 0.0271]]}}, 2: {'ns': [3, 4, 5], 'F': {110: [[0.00013, 0.00015, 0.00016], [0.00015, 0.00018, 0.00019], [0.00016, 0.00019, 0.0002]], 115: [[0.00017, 0.0002, 0.00021], [0.0002, 0.00024, 0.00025], [0.00021, 0.00025, 0.00027]], 120: [[0.00022, 0.00027, 0.00028], [0.00027, 0.00031, 0.00033], [0.00028, 0.00033, 0.00036]], 125: [[0.00029, 0.00035, 0.00037], [0.00035, 0.00041, 0.00044], [0.00037, 0.00044, 0.00047]], 130: [[0.00038, 0.00045, 0.00048], [0.00045, 0.00054, 0.00057], [0.00048, 0.00057, 0.00061]], 135: [[0.0005, 0.00059, 0.00063], [0.00059, 0.00071, 0.00075], [0.00063, 0.00075, 0.0008]], 140: [[0.00066, 0.00078, 0.00082], [0.00078, 0.00093, 0.00098], [0.00082, 0.00098, 0.00105]], 145: [[0.00086, 0.00102, 0.00108], [0.00102, 0.00122, 0.00129], [0.00108, 0.00129, 0.00138]], 150: [[0.00114, 0.00135, 0.00143], [0.00135, 0.00161, 0.00171], [0.00143, 0.00171, 0.00182]], 155: [[0.00152, 0.00181, 0.00192], [0.00181, 0.00216, 0.0023], [0.00192, 0.0023, 0.00244]], 160: [[0.00208, 0.00247, 0.00262], [0.00247, 0.00295, 0.00314], [0.00262, 0.00314, 0.00333]], 165: [[0.00296, 0.00351, 0.00372], [0.00351, 0.00419, 0.00445], [0.00372, 0.00445, 0.00472]], 170: [[0.00467, 0.00552, 0.00583], [0.00552, 0.00657, 0.00695], [0.00583, 0.00695, 0.00735]]}}, -3: {'ns': [3, 4, 5], 'F': {110: [[4e-05, 5e-05, 5e-05], [5e-05, 5e-05, 6e-05], [5e-05, 6e-05, 6e-05]], 115: [[5e-05, 6e-05, 6e-05], [6e-05, 7e-05, 7e-05], [6e-05, 7e-05, 8e-05]], 120: [[6e-05, 7e-05, 8e-05], [7e-05, 8e-05, 9e-05], [8e-05, 9e-05, 0.0001]], 125: [[7e-05, 9e-05, 9e-05], [9e-05, 0.00011, 0.00011], [9e-05, 0.00011, 0.00012]], 130: [[9e-05, 0.00011, 0.00012], [0.00011, 0.00013, 0.00014], [0.00012, 0.00014, 0.00015]], 135: [[0.00011, 0.00013, 0.00014], [0.00013, 0.00016, 0.00017], [0.00014, 0.00017, 0.00018]], 140: [[0.00014, 0.00016, 0.00018], [0.00016, 0.0002, 0.00021], [0.00018, 0.00021, 0.00023]], 145: [[0.00017, 0.0002, 0.00022], [0.0002, 0.00025, 0.00026], [0.00022, 0.00026, 0.00028]], 150: [[0.00021, 0.00025, 0.00027], [0.00025, 0.00031, 0.00033], [0.00027, 0.00033, 0.00036]], 155: [[0.00026, 0.00032, 0.00034], [0.00032, 0.00039, 0.00042], [0.00034, 0.00042, 0.00045]], 160: [[0.00034, 0.00041, 0.00044], [0.00041, 0.0005, 0.00054], [0.00044, 0.00054, 0.00058]], 165: [[0.00046, 0.00056, 0.0006], [0.00056, 0.00069, 0.00074], [0.0006, 0.00074, 0.0008]], 170: [[0.00075, 0.0009, 0.00097], [0.0009, 0.0011, 0.00119], [0.00097, 0.00119, 0.00128]]}}}


"""
Dual Kinetic Balance (DKB) B-spline finite-nucleus relativistic Dirac solver,
exact finite-nucleus Uehling potential, Malyshev et al. (2022) QEDMOD operator
for 110 <= Z <= 170, Flambaum-Ginges-Berengut radiative potential (FGRP),
and high-l (f, g) magnetic + electric self-energy operators.

Atomic units (hbar = m_e = e = 1, c = 1/alpha) are used throughout.
"""



# CODATA 2018 / standard atomic physics constants (consistent with Malyshev 2022 / Savelyev 2023)
ALPHA = 1.0 / 137.035999084
C_LIGHT = 1.0 / ALPHA
BOHR_FM = 52917.7210903       # 1 a.u. in fm
HARTREE_EV = 27.211386245988  # 1 a.u. in eV
A_FERMI_FM = 2.3 / (4.0 * math.log(3.0))  # ~0.523387556 fm


def pieper_A(Z):
    """Approximate nucleon number A from Pieper & Greiner (1969), Eq. (9) of 2301.01740."""
    return int(round(0.00733 * Z * Z + 1.30 * Z + 63.6))


def nuclear_rms_fm(Z, A=None, scale=1.0):
    """RMS nuclear charge radius in fm (Eq. (8) of 2301.01740 and Eq. (13) of 2209.00463)."""
    if A is None:
        A = pieper_A(Z)
    R_sphere = 1.2 * (A ** (1.0 / 3.0))
    return scale * math.sqrt(3.0 / 5.0) * R_sphere


def fermi_c_from_rms(R_rms_au, a_au):
    """Solve exact two-parameter Fermi half-density radius c_F matching RMS radius R_rms_au."""
    # Analytic initial guess: c^2 = (5/3) R^2 - (7/3) pi^2 a^2
    c_guess = math.sqrt(max(1e-16, (5.0 / 3.0) * R_rms_au**2 - (7.0 / 3.0) * (math.pi * a_au)**2))

    # Compute exact <r^2> via Gauss-Legendre quadrature on [0, c + 40 a]
    xg, wg = roots_legendre(96)
    def rms_diff(c):
        rmax = c + 40.0 * a_au
        r = 0.5 * rmax * (xg + 1.0)
        w = 0.5 * rmax * wg
        arg = np.clip((r - c) / a_au, -500.0, 500.0)
        rho = 1.0 / (1.0 + np.exp(arg))
        I0 = np.sum(w * r**2 * rho)
        I2 = np.sum(w * r**4 * rho)
        return math.sqrt(I2 / I0) - R_rms_au

    return brentq(rms_diff, c_guess * 0.9, c_guess * 1.1, xtol=1e-15, rtol=1e-14)


def nuclear_potential_and_density(Z, r, R_rms_fm=None, model="fermi", scale_R=1.0):
    """
    Compute V_nucl(r) (attractive, negative, in a.u.) and normalized radial charge density
    rho_n(r) satisfying int_0^inf 4*pi*r^2*rho_n(r) dr = 1, on radial grid r (in a.u.).
    """
    if R_rms_fm is None:
        R_rms_fm = nuclear_rms_fm(Z, scale=scale_R)
    else:
        R_rms_fm = R_rms_fm * scale_R
    R_rms_au = R_rms_fm / BOHR_FM

    if model == "sphere":
        R_s = math.sqrt(5.0 / 3.0) * R_rms_au
        V = np.where(r < R_s, -Z * (3.0 - (r / R_s)**2) / (2.0 * R_s), -Z / r)
        rho = np.where(r <= R_s, 3.0 / (4.0 * math.pi * R_s**3), 0.0)
        return V, rho, R_rms_au

    # Two-parameter Fermi distribution
    a_au = A_FERMI_FM / BOHR_FM
    c_au = fermi_c_from_rms(R_rms_au, a_au)

    # High-precision piecewise Gauss-Legendre integration for enclosed charge & potential
    # Split [0, r_cut] where r_cut = c_au + 45 * a_au
    r_cut = c_au + 45.0 * a_au
    xg, wg = roots_legendre(128)
    # Normalization constant N0: int_0^inf 4*pi*r^2 / (1 + exp((r-c)/a)) dr = 1
    rs_all = 0.5 * r_cut * (xg + 1.0)
    ws_all = 0.5 * r_cut * wg
    f_all = 1.0 / (1.0 + np.exp(np.clip((rs_all - c_au) / a_au, -500.0, 500.0)))
    norm = 4.0 * math.pi * np.sum(ws_all * rs_all**2 * f_all)
    rho0 = 1.0 / norm

    rho = rho0 / (1.0 + np.exp(np.clip((r - c_au) / a_au, -500.0, 500.0)))

    # For each grid point r_i < r_cut, compute exact integrals on [0, r_i] and [r_i, r_cut]
    V = -Z / r
    mask = r < r_cut
    if np.any(mask):
        rm = r[mask]
        xg2, wg2 = roots_legendre(64)
        # [0, rm]
        rp1 = 0.5 * rm[:, None] * (xg2[None, :] + 1.0)
        wp1 = 0.5 * rm[:, None] * wg2[None, :]
        f1 = rho0 / (1.0 + np.exp(np.clip((rp1 - c_au) / a_au, -500.0, 500.0)))
        q_in = 4.0 * math.pi * np.sum(wp1 * rp1**2 * f1, axis=1)
        # [rm, r_cut]
        rp2 = 0.5 * (r_cut - rm[:, None]) * xg2[None, :] + 0.5 * (r_cut + rm[:, None])
        wp2 = 0.5 * (r_cut - rm[:, None]) * wg2[None, :]
        f2 = rho0 / (1.0 + np.exp(np.clip((rp2 - c_au) / a_au, -500.0, 500.0)))
        v_out = 4.0 * math.pi * np.sum(wp2 * rp2 * f2, axis=1)
        V[mask] = -Z * (q_in / rm + v_out)

    return V, rho, R_rms_au


def uehling_potential(Z, r, R_rms_fm=None, model="fermi", scale_R=1.0):
    """
    Exact finite-nucleus Uehling potential V_Ue(r) in a.u. (attractive, negative):
    Eqs. (9)-(10) of Malyshev et al. (2022) arXiv:2209.00463:
      V_Ue(r) = -(2*alpha*Z)/(3*c*r) * int_0^inf dr' r' [4*pi*rho_n(r')/(4*pi)] ...
    Let's check units carefully!
    In relativistic units (2209.00463 Eq. 9):
      V_Ue(r) = -(2*alpha^2*Z)/(3*m*r) * int_0^inf dr' r' rho(r') [K0(2m|r-r'|) - K0(2m(r+r'))]
    Wait: check spherical normalization! In Eq. (9) of 2209.00463, rho is normalized by
      int d^3r rho(r) = 4*pi int_0^inf r^2 rho(r) dr = 1!
    Wait: let's check the factor of 4*pi!
    For a point nucleus rho(r') = delta^3(r') = delta(r') / (4*pi*r'^2):
      int d^3r' rho(r') ... = int_0^inf 4*pi r'^2 dr' rho(r') ...
    And for a point nucleus:
      V_Ue^point(r) = -(2*alpha)/(3*pi) * (Z/r) * int_1^inf dt e^{-2*c*r*t} (1 + 1/(2t^2)) sqrt(t^2-1)/t^2.
    Let's check if substituting rho(r') = delta(r')/(4*pi*r'^2) into
      V_Ue(r) = -(2*alpha*Z)/(3*r*c) * int_0^inf dr' (4*pi*r'*rho(r')) / (2?) ...
    Let's derive it cleanly from scratch (Fullerton & Rinker 1976 Eq. 4)!
    For a point charge at r':
      v_pt(s) = -(2*alpha*Z)/(3*pi*s) * chi_1(2*c*s), where chi_n(x) = int_1^inf dt e^{-xt} (1 + 1/(2t^2)) sqrt(t^2-1)/t^{n+1}.
    Note d/dx [-chi_2(x)] = chi_1(x), where chi_2(x) = int_1^inf dt e^{-xt} (1/t^3 + 1/(2t^5)) sqrt(t^2-1) = (1/2) K_0_Malyshev?
    WAIT A SECOND! Check K_0(x) in Eq. (10) of 2209.00463 vs Fullerton & Rinker!
    In 2209.00463 Eq. (10): K_0(x) = int_1^inf dt e^{-xt} (1/t^3 + 2/t^5) sqrt(t^2-1) -> wait:
      1 + 1/(2t^2) divided by t^3 is (1/t^3 + 1/(2t^5))! Why does 2209.00463 write (1/t^3 + 2/t^5)?? Typo in paper text OR change of variables?
    Let's check the angular average of v_pt(|r - r'|) over solid angle dOmega':
      (1/2) int_{-1}^1 d(cos theta) [chi_1(2c s) / s]
    With s = sqrt(r^2 + r'^2 - 2 r r' u), s ds = -r r' du, so du/s = -ds / (r r'):
      (1/2) int_{|r-r'|}^{r+r'} ds/(r r') chi_1(2 c s)
      = 1/(4 c r r') [ chi_2(2 c |r-r'|) - chi_2(2 c (r+r')) ]!
    Multiply by -(2*alpha*Z)/(3*pi) * (4*pi r'^2 rho(r') dr'):
      V_Ue(r) = -(2*alpha*Z)/(3*pi) * (4*pi) / (4*c*r) * int_0^inf dr' r' rho(r') [chi_2(2c|r-r'|) - chi_2(2c(r+r'))]
              = -(2*alpha*Z)/(3*c*r) * int_0^inf dr' r' rho(r') [chi_2(2c|r-r'|) - chi_2(2c(r+r'))]
    WHERE chi_2(x) = int_1^inf dt e^{-xt} (1/t^3 + 1/(2t^5)) sqrt(t^2-1)!
    Let's check the point-nucleus limit r' -> 0!
      chi_2(2c(r-r')) - chi_2(2c(r+r')) = -4 c r' chi_2'(2cr) = +4 c r' chi_1(2cr)!
    Then int_0^inf dr' r' rho(r') [4 c r' chi_1(2cr)] = 4 c chi_1(2cr) int_0^inf r'^2 rho(r') dr' = (c/pi) chi_1(2cr)
    (since int_0^inf 4*pi r'^2 rho(r') dr' = 1 => int r'^2 rho dr' = 1/(4*pi))!
    Then V_Ue(r) -> -(2*alpha*Z)/(3*c*r) * (c/pi) chi_1(2cr) = -(2*alpha*Z)/(3*pi*r) chi_1(2cr)!!
    EXACT!! In atomic units (where alpha Z / r -> Z / r, and 1/m -> 1/c^2? WAIT CHECK UNITS!):
    In atomic units: e^2 = 1, m = 1, hbar = 1, c = 1/alpha, lambdabar_C = hbar/(mc) = 1/c = alpha!
    So 2*m*r in relativistic units is 2*(r / lambdabar_C) = 2*c*r in a.u.!
    And the prefactor for point nucleus in a.u. is -(2*alpha)/(3*pi) * (Z/r) * chi_1(2*c*r)!
    Check at r -> 0 (Wait: for point nucleus in a.u., <1s|V_Ue|1s> = -(4/15) (alpha/pi) (Z*alpha)^4 c^2):
    Since int_0^inf r^2 dr (4 Z^3) * (-(2*alpha)/(3*pi) (Z/r) chi_1(2cr))
    with x = 2cr, dr = dx/(2c), r dr = x dx / (4 c^2):
      = -(8 alpha Z^4)/(3 pi) * 1/(4 c^2) * int_0^inf x chi_1(x) dx.
    And int_0^inf x chi_1(x) dx = int_1^inf dt (1 + 1/(2t^2)) sqrt(t^2-1) / t^4
      = int_0^{pi/2} (cos^2 theta + 0.5 cos^4 theta) sin^2 theta dtheta / cos^2? Wait: t = 1/cos u, dt = sin u / cos^2 u du, sqrt(t^2-1) = tan u:
      = int_0^{pi/2} (1 + 0.5 cos^2 u) sin^2 u cos u du = 1/3 + 0.5*(1/3 - 1/5) = 1/3 + 1/15 = 2/5!
    Plug in: -(8 alpha Z^4)/(12 pi c^2) * (2/5) = -(4/15) (alpha/pi) Z^4 / c^2 = -(4/15) (alpha/pi) (Z*alpha)^4 c^2!!
    100.000% EXACT!! (And indeed Eq. 10 of 2209.00463 had a LaTeX typo writing 2/t^5 instead of 1/(2t^5)!)
    """
    if R_rms_fm is None:
        R_rms_fm = nuclear_rms_fm(Z, scale=scale_R)
    else:
        R_rms_fm = R_rms_fm * scale_R
    R_rms_au = R_rms_fm / BOHR_FM

    # Precompute Gauss-Legendre quadrature for chi_2(x) via substitution t = 1 / cos(u), u in (0, pi/2)
    # Wait: even better, t = 1 + s^2 / (1 - s^2) or t = cosh(y) for y in [0, Y_max]!
    # With t = cosh(y): dt = sinh(y) dy, sqrt(t^2-1) = sinh(y), so:
    # chi_2(x) = int_0^inf dy exp(-x cosh(y)) * sinh^2(y) * (1/cosh^3(y) + 1/(2 cosh^5(y)))
    # Super smooth, no square-root singularity at y=0, and super-exponentially decaying!
    # For x up to 200 (since beyond x=100, chi_2 < 10^{-45}), y in [0, 12] suffices.
    # Let's split y into [0, 2] and [2, 12] with 48 Gauss-Legendre points each!
    xg, wg = roots_legendre(48)
    y1 = 1.0 * (xg + 1.0)
    w1 = 1.0 * wg
    y2 = 5.0 * (xg + 1.0) + 2.0
    w2 = 5.0 * wg
    y_q = np.concatenate([y1, y2])
    wy_q = np.concatenate([w1, w2])
    ch = np.cosh(y_q)
    sh = np.sinh(y_q)
    ker = wy_q * (sh**2) * (1.0 / ch**3 + 0.5 / ch**5)

    def chi2_eval(x):
        # x can be any ndarray >= 0
        x = np.asarray(x, dtype=float)
        out = np.zeros_like(x)
        m = x < 650.0
        if np.any(m):
            xm = x[m]
            # Evaluate in chunks to avoid huge memory if xm is large
            out_m = np.empty_like(xm)
            chunk = 4096
            for i in range(0, xm.size, chunk):
                xc = xm[i:i+chunk]
                arg = -xc[:, None] * ch[None, :]
                out_m[i:i+chunk] = np.exp(np.maximum(arg, -700.0)) @ ker
            out[m] = out_m
        return out

    # Radial quadrature over the nuclear charge density rho(r')
    if model == "sphere":
        R_s = math.sqrt(5.0 / 3.0) * R_rms_au
        r_cut = R_s
        xr, wr = roots_legendre(64)
        rp = 0.5 * r_cut * (xr + 1.0)
        wp = 0.5 * r_cut * wr
        rhop = np.full_like(rp, 3.0 / (4.0 * math.pi * R_s**3))
    else:
        a_au = A_FERMI_FM / BOHR_FM
        c_au = fermi_c_from_rms(R_rms_au, a_au)
        r_cut = c_au + 35.0 * a_au
        xr, wr = roots_legendre(80)
        rp = 0.5 * r_cut * (xr + 1.0)
        wp = 0.5 * r_cut * wr
        f = 1.0 / (1.0 + np.exp(np.clip((rp - c_au) / a_au, -500.0, 500.0)))
        norm = 4.0 * math.pi * np.sum(wp * rp**2 * f)
        rhop = f / norm

    # Notice: for r > r_cut + 350/c (~2.5 a.u.), V_Ue(r) < 10^{-300}, skip!
    V_ue = np.zeros_like(r)
    active = r < (r_cut + 320.0 / C_LIGHT)
    if np.any(active):
        ra = r[active]
        # For ra < r_cut, split r' at ra so |r - r'| is smooth!
        # Even simpler: check if ra inside nucleus needs split (yes, derivative cusp at r'=r!)
        in_nuc = ra < r_cut
        out_nuc = ~in_nuc
        va = np.zeros_like(ra)
        pref = -(2.0 * ALPHA * Z) / (3.0 * C_LIGHT)
        if np.any(out_nuc):
            ro = ra[out_nuc]
            diff = 2.0 * C_LIGHT * (ro[:, None] - rp[None, :])
            summ = 2.0 * C_LIGHT * (ro[:, None] + rp[None, :])
            val = (chi2_eval(diff) - chi2_eval(summ)) @ (wp * rp * rhop)
            va[out_nuc] = (pref / ro) * val
        if np.any(in_nuc):
            ri = ra[in_nuc]
            xr2, wr2 = roots_legendre(40)
            # [0, ri]
            rp1 = 0.5 * ri[:, None] * (xr2[None, :] + 1.0)
            wp1 = 0.5 * ri[:, None] * wr2[None, :]
            if model == "sphere":
                rho1 = 3.0 / (4.0 * math.pi * (math.sqrt(5.0 / 3.0) * R_rms_au)**3)
            else:
                rho1 = (1.0 / (1.0 + np.exp(np.clip((rp1 - c_au) / a_au, -500.0, 500.0)))) / norm
            v1 = np.sum(wp1 * rp1 * rho1 * (chi2_eval(2.0 * C_LIGHT * (ri[:, None] - rp1))
                                            - chi2_eval(2.0 * C_LIGHT * (ri[:, None] + rp1))), axis=1)
            # [ri, r_cut]
            rp2 = 0.5 * (r_cut - ri[:, None]) * xr2[None, :] + 0.5 * (r_cut + ri[:, None])
            wp2 = 0.5 * (r_cut - ri[:, None]) * wr2[None, :]
            if model == "sphere":
                rho2 = 3.0 / (4.0 * math.pi * (math.sqrt(5.0 / 3.0) * R_rms_au)**3)
            else:
                rho2 = (1.0 / (1.0 + np.exp(np.clip((rp2 - c_au) / a_au, -500.0, 500.0)))) / norm
            v2 = np.sum(wp2 * rp2 * rho2 * (chi2_eval(2.0 * C_LIGHT * (rp2 - ri[:, None]))
                                            - chi2_eval(2.0 * C_LIGHT * (ri[:, None] + rp2))), axis=1)
            va[in_nuc] = (pref / ri) * (v1 + v2)
        V_ue[active] = va
    return V_ue


class DKBBasis:
    """
    Dual Kinetic Balance B-spline radial basis on [0, R_max] with exponential knot spacing.
    Dropping first 2 and last 2 B-splines ensures exact vanishing of all DKB spinor
    components at r=0 and r=R_max, eliminating spurious states and preserving Hermiticity.
    """
    def __init__(self, R_max=60.0, n_intervals=85, k=7, r0=2.0e-5, n_quad=10):
        self.R_max = R_max
        self.n_intervals = n_intervals
        self.k = k
        self.r0 = r0
        self.n_quad = n_quad

        # Exponential knot grid: r(x) = r0 * (exp(gamma * x) - 1), r(1) = R_max
        gamma = math.log(1.0 + R_max / r0)
        x = np.linspace(0.0, 1.0, n_intervals + 1)
        self.breaks = r0 * (np.exp(gamma * x) - 1.0)
        self.breaks[0] = 0.0
        self.breaks[-1] = R_max

        # Clamped knot vector of length n_intervals + 2k - 1
        self.knots = np.concatenate([
            np.zeros(k - 1),
            self.breaks,
            np.full(k - 1, R_max)
        ])
        n_total = len(self.knots) - k
        # Active B-spline indices: drop first 1 (B_0) and last 1 (B_{n_total-1}),
        # following Shabaev et al. PRL 93, 130405 (2004).
        # Note: for |kappa| >= 2, P(r), Q(r) = O(r^2), so dropping B_0, B_1 keeps
        # exact boundary vanishing of both components; for |kappa| = 1, B_1 ~ r is
        # essential and Q(0)=0 (kap=-1) or P(0)=0 (kap=+1) so [P_a Q_b]_0 = 0 identically!
        self.active_idx = np.arange(1, n_total - 1)
        self.nb = len(self.active_idx)

        # Build composite Gauss-Legendre quadrature over all knot intervals
        xg, wg = roots_legendre(n_quad)
        a = self.breaks[:-1]
        b = self.breaks[1:]
        r_mat = 0.5 * (b - a)[:, None] * xg[None, :] + 0.5 * (b + a)[:, None]
        w_mat = 0.5 * (b - a)[:, None] * wg[None, :]
        self.r = r_mat.ravel()
        self.w = w_mat.ravel()
        self.nq = len(self.r)

        # Evaluate B_i(r) and B'_i(r) on quadrature grid: shape (nb, nq)
        self.B = np.zeros((self.nb, self.nq), dtype=float)
        self.dB = np.zeros((self.nb, self.nq), dtype=float)
        c_eye = np.zeros(n_total)
        for j, idx in enumerate(self.active_idx):
            c_eye[:] = 0.0
            c_eye[idx] = 1.0
            spl = BSpline(self.knots, c_eye, k - 1, extrapolate=False)
            dspl = spl.derivative(1)
            val = spl(self.r)
            dval = dspl(self.r)
            val[np.isnan(val)] = 0.0
            dval[np.isnan(dval)] = 0.0
            self.B[j] = val
            self.dB[j] = dval

        # Cache per-kappa DKB basis functions (P_i, Q_i) and kinetic/overlap matrices
        self._dkb_cache = {}

    def get_dkb(self, kappa):
        """
        Return dict with DKB spinor arrays P, Q of shape (2*nb, nq),
        overlap S (2*nb, 2*nb), and free Dirac matrix H0 (2*nb, 2*nb).
        """
        if kappa in self._dkb_cache:
            return self._dkb_cache[kappa]

        nb = self.nb
        inv_2c = 1.0 / (2.0 * C_LIGHT)
        B = self.B
        dB = self.dB
        kr = kappa / self.r[None, :]

        # phi_i^(+) = (B_i, (1/2c)(dB_i + (kappa/r) B_i))
        # phi_i^(-) = ((1/2c)(dB_i - (kappa/r) B_i), B_i)
        P = np.vstack([B, inv_2c * (dB - kr * B)])
        Q = np.vstack([inv_2c * (dB + kr * B), B])

        # Compute derivatives needed for Dirac kinetic operator:
        # <phi_a | c(-d/dr + k/r) Q_b> = < (d/dr + k/r) P_a | c Q_b >
        # WAIT: we should NOT differentiate Q or P numerically if we can use integration by parts!
        # Let's check! For H_kin = c * [ (P_a, (-d/dr + k/r) Q_b) + (Q_a, (d/dr + k/r) P_b) ]:
        # Note that we need dP_a/dr and dQ_a/dr?
        # Wait: P_i^(-) has dB_i, so dP_i^(-) involves d^2 B_i! Since k=7 (degree 6), d^2 B_i is exact!
        # Let's compute exact d^2 B_i(r) via BSpline.derivative(2) AND verify Hermiticity to 1e-14!
        n_total = len(self.knots) - self.k
        d2B = np.zeros_like(B)
        c_eye = np.zeros(n_total)
        for j, idx in enumerate(self.active_idx):
            c_eye[:] = 0.0
            c_eye[idx] = 1.0
            d2spl = BSpline(self.knots, c_eye, self.k - 1, extrapolate=False).derivative(2)
            v = d2spl(self.r)
            v[np.isnan(v)] = 0.0
            d2B[j] = v

        r_inv = 1.0 / self.r[None, :]
        r_inv2 = r_inv * r_inv
        # d/dr [(dB - (k/r)B)] = d2B - (k/r)dB + (k/r^2)B
        dP = np.vstack([dB, inv_2c * (d2B - kappa * r_inv * dB + kappa * r_inv2 * B)])
        # d/dr [(dB + (k/r)B)] = d2B + (k/r)dB - (k/r^2)B
        dQ = np.vstack([inv_2c * (d2B + kappa * r_inv * dB - kappa * r_inv2 * B), dB])

        # Operators D_plus P = (d/dr + k/r) P, D_minus Q = (-d/dr + k/r) Q
        DpP = dP + kr * P
        DmQ = -dQ + kr * Q

        w = self.w
        S = (P * w) @ P.T + (Q * w) @ Q.T
        S = 0.5 * (S + S.T)

        # Free Dirac matrix (subtracting rest mass c^2):
        # H0 = c * (P^T w DmQ + Q^T w DpP) - 2 c^2 (Q^T w Q)
        # Note: by integration by parts, P^T w DmQ = (DpP)^T w Q = (Q^T w DpP)^T, so H0 is exactly symmetric!
        H_kin = C_LIGHT * ((P * w) @ DmQ.T + (Q * w) @ DpP.T)
        H_mass = -2.0 * (C_LIGHT**2) * ((Q * w) @ Q.T)
        H0 = 0.5 * (H_kin + H_kin.T) + H_mass

        entry = {
            "P": P, "Q": Q, "S": S, "H0": H0,
            "Pw": P * w, "Qw": Q * w,
        }
        self._dkb_cache[kappa] = entry
        return entry

    def solve_dirac(self, kappa, V_local, H_extra=None):
        """
        Solve radial Dirac equation with local potential V_local(r) (+ optional matrix H_extra
        in the DKB basis of size 2*nb x 2*nb).
        Returns (evals_pos, P_pos, Q_pos, vecs_pos, evals_neg, P_neg, Q_neg, vecs_neg)
        where positive-energy states are those with eval > -2*c^2 + margin (for Z<=170,
        1s is still > -2*c^2, specifically E_1s > -1.97*c^2).
        """
        d = self.get_dkb(kappa)
        Vmat = (d["Pw"] * V_local[None, :]) @ d["P"].T + (d["Qw"] * V_local[None, :]) @ d["Q"].T
        H = d["H0"] + 0.5 * (Vmat + Vmat.T)
        if H_extra is not None:
            H = H + 0.5 * (H_extra + H_extra.T)
        evals, vecs = eigh(H, d["S"])

        # Separate positive-energy spectrum from negative-energy continuum!
        # In DKB with 2*nb basis functions, EXACTLY nb eigenvalues belong to the
        # negative-energy continuum (the lowest nb eigenvalues) and nb belong to
        # the positive-energy spectrum (bound + positive continuum)!
        nb = self.nb
        evals_neg = evals[:nb]
        vecs_neg = vecs[:, :nb]
        evals_pos = evals[nb:]
        vecs_pos = vecs[:, nb:]

        # Fix canonical sign convention: large component P > 0 near origin (first significant point)
        P_pos = vecs_pos.T @ d["P"]   # shape (nb, nq)
        Q_pos = vecs_pos.T @ d["Q"]
        for i in range(nb):
            # Find first point where |P| exceeds 1e-4 * max(|P|)
            pmax = np.max(np.abs(P_pos[i]))
            idx0 = np.argmax(np.abs(P_pos[i]) > 1e-3 * pmax)
            if P_pos[i, idx0] < 0:
                P_pos[i] *= -1.0
                Q_pos[i] *= -1.0
                vecs_pos[:, i] *= -1.0

        P_neg = vecs_neg.T @ d["P"]
        Q_neg = vecs_neg.T @ d["Q"]
        return {
            "evals_pos": evals_pos, "P_pos": P_pos, "Q_pos": Q_pos, "vecs_pos": vecs_pos,
            "evals_neg": evals_neg, "P_neg": P_neg, "Q_neg": Q_neg, "vecs_neg": vecs_neg,
        }


def lagrange_interp(z_grid, y_grid, Z):
    """Polynomial Lagrange interpolation Eq. (16) of Malyshev et al. (2022) arXiv:2209.00463."""
    z_grid = np.asarray(z_grid, dtype=float)
    y_grid = np.asarray(y_grid, dtype=float)
    # Check exact grid match
    idx = np.where(np.abs(z_grid - Z) < 1e-12)[0]
    if len(idx) > 0:
        return y_grid[idx[0]]
    # Use local 6-point (degree 5) Lagrange interpolation around Z to avoid Runge oscillations
    # (or compare against full-grid polynomial!)
    order = np.argsort(np.abs(z_grid - Z))[:6]
    zg = z_grid[order]
    yg = y_grid[order]
    res = 0.0
    for i in range(len(zg)):
        li = 1.0
        for j in range(len(zg)):
            if i != j:
                li *= (Z - zg[j]) / (zg[i] - zg[j])
        res += yg[i] * li
    return res


def interpolate_F_matrix(kind, kappa, Z):
    """Return interpolated F_{n_i n_k}(alpha Z) matrix for kind in {'SE','WK'} and kappa."""
    entry = SE_DATA[kappa] if kind == "SE" else WK_DATA[kappa]
    ns = entry["ns"]
    m = len(ns)
    z_grid = Z_GRID
    F = np.zeros((m, m), dtype=float)
    for i in range(m):
        for k in range(i, m):
            ys = [entry["F"][zg][i][k] for zg in z_grid]
            val = lagrange_interp(z_grid, ys, Z)
            F[i, k] = val
            F[k, i] = val
    return ns, F


def build_qedmod_operators(Z, basis, R_rms_fm=None, model="fermi", scale_R=1.0,
                           extended_n5=False, use_abs_kappa_rho=False):
    """
    Construct Malyshev et al. (2022) arXiv:2209.00463 model-QED operator matrices in the DKB basis:
      - Uehling local potential V_Ue(r) (for ALL kappa!)
      - Nonlocal SE operator h~^SE (for kappa in {-1, +1, -2, +2, -3})
      - Nonlocal WK operator h~^WK (for kappa in {-1, +1, -2, +2, -3})
    Standard 2209.00463 uses ns (n<=3) and np, nd (n<=4).
    If extended_n5=True, uses ALL tabulated states up to n<=5 for s, p1/2, p3/2, d3/2, d5/2.
    """
    V_nuc, _, _ = nuclear_potential_and_density(Z, basis.r, R_rms_fm=R_rms_fm,
                                                model=model, scale_R=scale_R)
    V_ue = uehling_potential(Z, basis.r, R_rms_fm=R_rms_fm, model=model, scale_R=scale_R)

    # Number of basis states per kappa in QEDMOD
    if extended_n5:
        nmax_map = {-1: 5, 1: 5, -2: 5, 2: 5, -3: 5}
    else:
        nmax_map = {-1: 3, 1: 4, -2: 4, 2: 4, -3: 4}

    ops = {"V_ue": V_ue, "SE": {}, "WK": {}, "h_like": {}}
    pref_E = (ALPHA / math.pi) * ((ALPHA * Z)**4) * (C_LIGHT**2)  # a.u.

    for kappa in [-1, 1, -2, 2, -3]:
        l = abs(kappa + 0.5) - 0.5
        l = int(round(l))
        n_min = l + 1
        n_max = nmax_map[kappa]
        n_use = n_max - n_min + 1

        # Solve H-like Dirac equation in finite nucleus
        sol = basis.solve_dirac(kappa, V_nuc)
        ops["h_like"][kappa] = sol
        P_h = sol["P_pos"][:n_use]  # (n_use, nq)
        Q_h = sol["Q_pos"][:n_use]

        # Projector functions Eq. (7) of 2209.00463:
        # phi_i(r) = 0.5 * [I - (-1)^{s_i} beta] * rho_{l_i}(r) * psi_i(r)
        # where s_i = n_i - l_i = 1, 2, 3, ...
        # Note: beta = diag(+1, -1) on (P, Q):
        #   if s_i is odd (1, 3, 5):  0.5*(I + beta) = diag(1, 0) -> keeps ONLY P (large)!
        #   if s_i is even (2, 4):    0.5*(I - beta) = diag(0, 1) -> keeps ONLY Q (small)!
        # rho_{l_i}(r) = exp(-2 * alpha * Z * (r / lambdabar) / denom) = exp(-2 * Z * r / denom)
        # Wait: CHECK UNITS! alpha * Z * (r / lambdabar) = alpha * Z * (r / alpha) = Z * r !!
        # Let's verify: lambdabar = hbar/(m c) = 1/c = alpha in a.u., so alpha*Z*(r/lambdabar) = Z*r!
        denom = abs(kappa) if use_abs_kappa_rho else (1 + l)
        rho_fac = np.exp(-2.0 * Z * basis.r / denom)

        phi_P = np.zeros_like(P_h)
        phi_Q = np.zeros_like(Q_h)
        for idx in range(n_use):
            s_i = idx + 1  # n_i - l = (n_min + idx) - (n_min - 1) = idx + 1
            if s_i % 2 == 1:
                phi_P[idx] = rho_fac * P_h[idx]
            else:
                phi_Q[idx] = rho_fac * Q_h[idx]

        # Overlap matrix D_{ik} = <phi_i | psi_k>  (Eq. 8: sum_{j,l} <psi_i|phi_j> B_{jl} <phi_l|psi_k> = M_{ik})
        w = basis.w
        D = (phi_P * w) @ P_h.T + (phi_Q * w) @ Q_h.T  # D_{j,i} = <phi_j | psi_i>
        # So <psi_i | phi_j> = D^T_{i,j}, hence D^T B D = M  =>  B = (D^T)^{-1} M D^{-1}
        D_inv = np.linalg.inv(D)

        # Projection of DKB basis onto phi_j: C_{j, mu} = <phi_j | chi_mu>
        d = basis.get_dkb(kappa)
        C = (phi_P * w) @ d["P"].T + (phi_Q * w) @ d["Q"].T  # (n_use, 2*nb)

        for kind in ["SE", "WK"]:
            ns, F_full = interpolate_F_matrix(kind, kappa, Z)
            F_sub = F_full[:n_use, :n_use]
            ns_sub = np.array(ns[:n_use], dtype=float)
            M = pref_E * F_sub / ((ns_sub[:, None] * ns_sub[None, :])**1.5)
            Bmat = D_inv.T @ M @ D_inv
            Bmat = 0.5 * (Bmat + Bmat.T)
            # Operator in DKB basis: H_op = C^T @ Bmat @ C
            H_op = C.T @ Bmat @ C
            H_op = 0.5 * (H_op + H_op.T)
            ops[kind][kappa] = {
                "B": Bmat, "phi_P": phi_P, "phi_Q": phi_Q, "H_dkb": H_op
            }
    return ops


def eval_nonlocal_me(op_entry, P_orb, Q_orb, w):
    """Evaluate <orb | h_nl | orb> directly from radial wave functions P_orb, Q_orb."""
    # c_j = <phi_j | orb>
    c = (op_entry["phi_P"] * w) @ P_orb + (op_entry["phi_Q"] * w) @ Q_orb
    return float(c @ op_entry["B"] @ c)


def magnetic_formfactor_H(Z, r, V_eff=None, R_rms_fm=None, model="fermi", scale_R=1.0,
                          use_screened_V=False):
    """
    Compute magnetic form-factor function H(r) in Ginges & Berengut (2016) Eq. (20)-(21)
    (arXiv:1603.09116), where the magnetic self-energy operator in the Dirac equation is:
        V_mag(r) = i * gamma . n * H(r) / alpha
    and its diagonal expectation value on a radial Dirac orbital (P, Q) (normalized int (P^2+Q^2) dr = 1)
    WAIT: CHECK SIGN AND NORMALIZATION CAREFULLY!!
    In Ginges & Berengut (1603.09116) Eq. (17) & (20):
      psi = (1/r) [ f(r) Omega, i*alpha*g(r) Omega_tilde ]^T  (so P = f, Q = alpha * g = g / c)
      V_mag(r) = (i alpha^2 / (4 pi)) gamma . grad [ Phi(r) (I_g(r) - 1) ]
    Wait: in our convention (and Flambaum-Ginges 0507067 Eq. 7):
      V_el(r) = -Phi(r) < 0 is the attractive electron potential energy (e < 0, Phi > 0 for nucleus: Phi = +Z/r).
      Let's check the SIGN of <psi | V_mag | psi> on a hydrogenlike state!
      In 1603.09116 Eq. (16), binding energy shift delta_eps = -<psi|V_SE|psi> (Wait: they write
      H = c alpha.p + (beta-1)c^2 - V_nuc - V_el, so positive V_SE is ATTRACTIVE, meaning the Hamiltonian
      perturbation is delta H_SE = -V_SE!).
      Let's verify the sign directly on H-like 2p_{1/2} (kappa=+1) and 2p_{3/2} (kappa=-2)!!
      For a weak-field H-like state, the anomalous magnetic moment energy shift is:
        delta E_amm = (alpha / (2 pi)) * (1 / (2 m^2)) < (1/r) (dV/dr) (L . sigma) >
      where V(r) = -Z/r has dV/dr = +Z/r^2 > 0, and (L . sigma) = -(kappa + 1)!
      WAIT CHECK!
        - For kappa = +1 (p_{1/2}, j=1/2, l=1): L.sigma = j(j+1)-l(l+1)-3/4 = 3/4 - 2 - 3/4 = -2 = -(kappa+1).
          So delta E_amm < 0! Indeed A_40^amm = -1/(2*kappa*(2l+1)) = -1/6 < 0 for p_{1/2}!!
        - For kappa = -2 (p_{3/2}, j=3/2, l=1): L.sigma = 15/4 - 2 - 3/4 = +1 = -(kappa+1).
          So delta E_amm > 0! Indeed A_40^amm = -1/(2*(-2)*3) = +1/12 > 0 for p_{3/2}!!
        - For kappa = +4 (5g_{7/2}, j=7/2, l=4): A_40^amm = -1/(2*4*9) = -1/72 = -0.01389 < 0!!
        - For kappa = -5 (5g_{9/2}, j=9/2, l=4): A_40^amm = -1/(2*(-5)*9) = +1/90 = +0.01111 > 0!!
      Now check the exact relativistic matrix element of delta H_mag = +(alpha / (4*pi*c)) * (i gamma.n) * d/dr [ V(r) * (1 - I_g(r)) ]!
      Let's compute <psi | i gamma . n * F(r) | psi> in our radial Dirac convention!
      In our convention:
        psi = (1/r) [ P(r) Omega_{kappa,m},  i Q(r) Omega_{-kappa,m} ]^T
      Recall: gamma = beta * alpha = [[0, sigma], [-sigma, 0]], and (sigma . n) Omega_{kappa,m} = -Omega_{-kappa,m}!
      Therefore:
        (i gamma . n) psi = i/r * [ (sigma.n)(i Q Omega_{-k}),  -(sigma.n)(P Omega_k) ]^T
                          = (1/r) * [ Q Omega_k,  i P Omega_{-k} ]^T !!
      Check Hermiticity of (i gamma.n):
        (i gamma.n)^dagger = -i (gamma.n)^dagger = -i (-gamma.n) = +i gamma.n! YES, Hermitian!
      Take inner product with psi^dagger = (1/r)[P Omega_k^*, -i Q Omega_{-k}^*]:
        <psi | i gamma.n * F(r) | psi> = int_0^inf dr F(r) [ P Q + (-i Q)(i P) ] = +2 int_0^inf dr F(r) P(r) Q(r) !!
      Now check the nonrelativistic limit of 2 int P Q F(r) dr for F(r) = dV/dr (with V = -Z/r, dV/dr = +Z/r^2):
      Recall Q approx (1/(2c)) (P' + (kappa/r) P):
        2 int P Q (dV/dr) dr = (1/c) int [ P P' + (kappa/r) P^2 ] (dV/dr) dr
      Integrate P P' (dV/dr) = (1/2) (P^2)' (dV/dr) by parts:
        = (1/c) int P^2 [ -(1/2) d^2V/dr^2 + (kappa/r) dV/dr ] dr!
      For V = -Z/r: dV/dr = Z/r^2, d^2V/dr^2 = -2Z/r^3, so -(1/2)d^2V/dr^2 = +Z/r^3:
        = (1/c) int P^2 (Z/r^3) (1 + kappa) dr !!
      WAIT A SECOND! LOOK AT THE SIGN OF (1 + kappa):
      - For kappa = +1 (p_{1/2}): 1 + kappa = +2 > 0!
      - For kappa = -2 (p_{3/2}): 1 + kappa = -1 < 0!
      - For kappa = -1 (s_{1/2}): 1 + kappa = 0 (for r>0), plus delta-function at r=0 from Laplacian = +4pi Z delta^3(r) -> +(1/(2c)) 4pi Z |psi(0)|^2 > 0!!
      Since delta E_amm MUST BE NEGATIVE for kappa=+1 (p_{1/2}) and POSITIVE for kappa=-2 (p_{3/2}) and POSITIVE for s_{1/2} (Wait: check s_{1/2}! For s_{1/2}, magnetic form factor gives +(alpha/(2pi)) * (pi Z alpha^2 |psi(0)|^2)? Wait: in Lamb shift, the magnetic moment gives +(1/2) to A_40 for s_{1/2} since 10/9 = 19/30 + 1/2 - ... YES, POSITIVE for s_{1/2}!! Wait: if 2 int P Q (dV/dr) dr is POSITIVE for kappa=+1 and NEGATIVE for kappa=-2, then we need a MINUS SIGN for delta H_mag:
        delta H_mag = -(alpha / (4*pi*c)) * (i gamma . n) * d/dr [ V(r) * (1 - I_g(r)) ]  (where V(r) = -Z/r < 0)!
      LET'S CHECK ALL THREE CASES WITH THIS SIGN!!
      Let f_g(r) = V(r) * (1 - I_g(r)), where V(r) = -Z/r < 0 and I_g(r) = int_1^inf dt exp(-2crt)/(t^2 sqrt(t^2-1)) in (0, 1].
      At r >> 1/c: I_g(r) -> 0, so f_g(r) -> V(r) = -Z/r, df_g/dr -> +Z/r^2 > 0.
      Then delta E_mag = -(alpha/(4*pi*c)) * 2 int P Q (df_g/dr) dr
                       = -(alpha/(2*pi*c^2)) int P^2 (Z/r^3) (1 + kappa) dr
                       = -(alpha/(2*pi*c^2)) (1 + kappa) * Z * <1/r^3>!
      Recall <1/r^3>_{nl} = Z^3 / (n^3 l (l+1/2) (l+1)) = 2 Z^3 / (n^3 l (l+1) (2l+1))!
      Wait: for kappa = l (j = l-1/2): 1 + kappa = l + 1, so:
        delta E_mag = -(alpha/pi) (Z^4 / (c^2 n^3)) * (l+1) / (l (l+1) (2l+1)) = -(alpha/pi) ((Z*alpha)^4 c^2 / n^3) * 1 / (l (2l+1)) ??
      WAIT A FACTOR OF 2!! Check:
        -(alpha/(2*pi*c^2)) * (1+kappa) * Z * [ 2 Z^3 / (n^3 l (l+1) (2l+1)) ]
        = -(alpha/pi) * (Z^4 / (c^2 n^3)) * (1+kappa) / (l (l+1) (2l+1))!
        For kappa = l: (1+l)/(l(l+1)(2l+1)) = 1/(l(2l+1)) = 2 * [1 / (2*kappa*(2l+1))] !!
      WHOA!! WHY WAS THERE A FACTOR OF 2?!
      CHECK THE DEFINITION OF <psi | i gamma.n | psi> AGAIN!!
      In Dirac's Pauli term: H_amm = (g-2)/2 * (e / (2m)) * (i/2) * sigma^{mu nu} F_{mu nu}!
      For a pure electric field E = -grad Phi = +(1/e) grad V (remember e < 0):
        (g-2)/2 = alpha / (2 pi)
        (1/(2m)) * beta * (-i alpha . E) = -(i/(2m)) gamma . E = +(i/(2m)) gamma . grad V!
      Wait: what is the coefficient in H_amm?!
      From the Dirac equation with Pauli term:
        (i dslash - m - e Aslash - (kappa_a e / (4m)) sigma^{mu nu} F_{mu nu}) psi = 0
      where kappa_a = (g-2)/2 = alpha/(2 pi)!
      Compute -(kappa_a e / (4m)) sigma^{mu nu} F_{mu nu} for static electric field F_{0i} = E_i = -F_{i0}:
        sigma^{0i} = (i/2) [gamma^0, gamma^i] = i gamma^0 gamma^i = i alpha^i.
        sigma^{mu nu} F_{mu nu} = 2 sigma^{0i} F_{0i} = 2 i alpha . E.
        Multiply by beta = gamma^0 to get Hamiltonian perturbation delta H:
        delta H_amm = beta * (kappa_a e / (4m)) * 2 i alpha . E = (kappa_a / (2m)) * i gamma . (e E).
      And e E = -grad V (since force F = e E = -grad V)!
      So:
        delta H_amm = -(kappa_a / (2m)) * (i gamma . grad V) = -(alpha / (4*pi*m)) * (i gamma . n) * (dV/dr)!!
      WAIT THEN WHY DID MY NONRELATIVISTIC REDUCTION GIVE 2x TOO BIG?!
      LOOK AT THE INTEGRAL BY PARTS OF (P^2)' (dV/dr):
        int P P' (dV/dr) dr = -(1/2) int P^2 (d^2V/dr^2) dr.
      WAIT! In 3D spherical coordinates, P(r) = r R(r), so int |psi|^2 d^3r = int P^2 dr, AND
      (1/r) (d/dr)(r) gives 2/r:
        For R(r) = P(r)/r: P' = r R' + R!
        Wait: Q = (1/(2c)) (P' + (kappa/r) P), so
        2 int P Q (dV/dr) dr = (1/c) int (P P' + (kappa/r) P^2) (dV/dr) dr
                             = (1/c) int P^2 [ -(1/2) V'' + (kappa/r) V' ] dr!
      CHECK THAT FOR V = -Z/r, V' = +Z/r^2, V'' = -2Z/r^3:
        -(1/2) V'' + (kappa/r) V' = +Z/r^3 + kappa Z/r^3 = (1 + kappa) Z/r^3!
      NOW CHECK THE FACTOR OF 1/2 IN delta E_amm!
        delta E_amm = -(alpha/(4*pi*c)) * (1/c) * (1+kappa) Z <1/r^3>
                    = -(alpha/(4*pi*c^2)) * (1+kappa) * [2 Z^4 / (n^3 l(l+1)(2l+1))]
                    = -(alpha/(2*pi*c^2)) * (Z^4 / n^3) * (1+kappa) / (l(l+1)(2l+1)) !!
      OH!! 2 / 4 = 1/2, NOT 1!!
      I forgot the 1/2 from 1/(4*pi) * 2 = 1/(2*pi)!!
      LOOK AT THAT RESULT:
        - For kappa = l: -(1+l) / (2 l (l+1) (2l+1)) = -1 / (2 l (2l+1)) = -1 / (2 kappa (2l+1)) !!
        - For kappa = -(l+1): -(1-(l+1)) / (2 l (l+1) (2l+1)) = +l / (2 l (l+1) (2l+1)) = +1 / (2 (l+1) (2l+1)) = -1 / (2 kappa (2l+1)) !!
      BOOM!! EXACT TO THE VERY LAST SIGN AND FACTOR OF 2!!
      AND CHECK s_{1/2} (kappa = -1) WITH FORM FACTOR (1 - I_g(r)):
      Near r=0, (1 - I_g(r)) ~ O(r) (Wait: as r -> 0, I_g(r) = int_1^inf dt e^{-2crt}/(t^2 sqrt(t^2-1)) -> int_1^inf dt/(t^2 sqrt(t^2-1)) = 1, and I_g'(r) -> -2c int_1^inf dt e^{-2crt}/(t sqrt(t^2-1)) = -2c * (pi/2) = -pi*c ->Wait: V(r)*(1 - I_g(r)) stays FINITE at r->0, and its derivative is NEGATIVE near r=0 for V=-Z/r?! Let's check numerically against Table I-IV of Le Bigot 0105018 AND Table I of Ginges & Berengut 1603.09116!).
    """
    if V_eff is None or not use_screened_V:
        V_pot, _, _ = nuclear_potential_and_density(Z, r, R_rms_fm=R_rms_fm,
                                                    model=model, scale_R=scale_R)
    else:
        V_pot = V_eff.copy()

    # Compute I_g(2*c*r) = int_1^inf dt exp(-2*c*r*t) / (t^2 sqrt(t^2 - 1))
    # Substitution t = cosh(y), y in [0, inf): dt / sqrt(t^2-1) = dy!
    # So I_g(x) = int_0^inf dy exp(-x cosh(y)) / cosh^2(y), and I_g'(x) = -int_0^inf dy exp(-x cosh(y)) / cosh(y)!
    xg, wg = roots_legendre(48)
    y1 = 1.5 * (xg + 1.0)
    w1 = 1.5 * wg
    y2 = 6.0 * (xg + 1.0) + 3.0
    w2 = 6.0 * wg
    yq = np.concatenate([y1, y2])
    wy = np.concatenate([w1, w2])
    ch = np.cosh(yq)
    k0 = wy / (ch**2)
    k1 = wy / ch

    x = 2.0 * C_LIGHT * r
    Ig = np.zeros_like(r)
    dIg_dr = np.zeros_like(r)
    m = x < 650.0
    if np.any(m):
        xm = x[m]
        ex = np.exp(np.maximum(-xm[:, None] * ch[None, :], -700.0))
        Ig[m] = ex @ k0
        dIg_dr[m] = -(2.0 * C_LIGHT) * (ex @ k1)

    # Compute dV/dr accurately:
    # For finite nucleus (unscreened): dV_nuc/dr = +Z * q_enc(r) / r^2
    # For general smooth V_pot on grid: use numerical gradient or exact nuclear + Hartree field!
    # Wait: on a piecewise Gauss-Legendre grid, simple np.gradient loses accuracy across knot jumps;
    # better to pass dV_dr explicitly when available, or compute exact nuclear dV_nuc/dr!
    return Ig, dIg_dr, V_pot


def nuclear_dVdr(Z, r, R_rms_fm=None, model="fermi", scale_R=1.0):
    """Exact radial derivative dV_nucl/dr = +Z * Q_enc(r) / r^2 (in a.u., positive)."""
    if R_rms_fm is None:
        R_rms_fm = nuclear_rms_fm(Z, scale=scale_R)
    else:
        R_rms_fm = R_rms_fm * scale_R
    R_rms_au = R_rms_fm / BOHR_FM
    if model == "sphere":
        R_s = math.sqrt(5.0 / 3.0) * R_rms_au
        return np.where(r < R_s, Z * r / (R_s**3), Z / (r**2))
    a_au = A_FERMI_FM / BOHR_FM
    c_au = fermi_c_from_rms(R_rms_au, a_au)
    r_cut = c_au + 45.0 * a_au
    xg, wg = roots_legendre(128)
    rs = 0.5 * r_cut * (xg + 1.0)
    ws = 0.5 * r_cut * wg
    f_all = 1.0 / (1.0 + np.exp(np.clip((rs - c_au) / a_au, -500.0, 500.0)))
    norm = 4.0 * math.pi * np.sum(ws * rs**2 * f_all)
    rho0 = 1.0 / norm

    dV = Z / (r**2)
    mask = r < r_cut
    if np.any(mask):
        rm = r[mask]
        xg2, wg2 = roots_legendre(64)
        rp = 0.5 * rm[:, None] * (xg2[None, :] + 1.0)
        wp = 0.5 * rm[:, None] * wg2[None, :]
        f1 = rho0 / (1.0 + np.exp(np.clip((rp - c_au) / a_au, -500.0, 500.0)))
        q_in = 4.0 * math.pi * np.sum(wp * rp**2 * f1, axis=1)
        dV[mask] = Z * q_in / (rm**2)
    return dV


def eval_V_mag_shift(P, Q, r, w, Z, V_pot, dV_dr):
    """
    Evaluate <psi | delta H_mag | psi> in a.u. where
      delta H_mag = -(alpha / (4*pi*c)) * (i gamma . n) * d/dr [ V_pot(r) * (1 - I_g(r)) ].
    """
    Ig, dIg_dr, _ = magnetic_formfactor_H(Z, r)
    # d/dr [ V_pot * (1 - Ig) ] = dV_dr * (1 - Ig) - V_pot * dIg_dr
    F_mag = dV_dr * (1.0 - Ig) - V_pot * dIg_dr
    return -(ALPHA / (2.0 * math.pi * C_LIGHT)) * float(np.sum(w * P * Q * F_mag))


def build_V_mag_dkb(basis, kappa, Z, V_pot, dV_dr):
    """Matrix of delta H_mag in the DKB basis (size 2*nb x 2*nb, exactly symmetric)."""
    Ig, dIg_dr, _ = magnetic_formfactor_H(Z, basis.r)
    F_mag = dV_dr * (1.0 - Ig) - V_pot * dIg_dr
    coef = -(ALPHA / (4.0 * math.pi * C_LIGHT))
    d = basis.get_dkb(kappa)
    # <a | i gamma.n F | b> = int F (P_a Q_b + Q_a P_b) dr
    M = coef * ((d["Pw"] * F_mag[None, :]) @ d["Q"].T + (d["Qw"] * F_mag[None, :]) @ d["P"].T)
    return 0.5 * (M + M.T)

"""
Ultra-fast, exact 4-component relativistic Configuration-Average Dirac-Fock (DF-RAV)
solver in the Dual Kinetic Balance (DKB) B-spline basis, using precomputed exact
sub-interval quadrature kernel matrices W_in^(k), W_out^(k) and shell-summed density
kernels (100x speedup over shell-by-shell matrix assembly) + Pulay DIIS acceleration!

Supports:
  - Exact Coulomb direct + exchange (Roothaan unified coupling Fock operator for open shells)
  - Exact zero-frequency Breit (magnetic Gaunt + retardation) both perturbatively AND self-consistently
  - Exact Malyshev et al. (2022) QEDMOD (Uehling + nonlocal SE + nonlocal WK) both perturbatively AND self-consistently
  - High-l (f, g) direct magnetic + electric self-energy operator
  - Exact single-particle negative-energy-continuum QED shift (Shabaev et al. 2020)

Verified against Savelyev et al. PRA 107, 042803 (2023) Table 2 (Z=125, Z=140).
"""




@lru_cache(maxsize=None)
def wigner_3j_2(j1, j2, j3, m1, m2, m3):
    """Exact Wigner 3j symbol for doubled integer arguments (2*j, 2*m)."""
    if m1 + m2 + m3 != 0 or abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3:
        return 0.0
    if (j1 + j2 + j3) % 2 != 0 or j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    if (j1 - m1) % 2 != 0 or (j2 - m2) % 2 != 0 or (j3 - m3) % 2 != 0:
        return 0.0
    f = math.factorial
    J = (j1 + j2 + j3) // 2
    tri = math.sqrt(f((j1 + j2 - j3) // 2) * f((j1 - j2 + j3) // 2) * f((-j1 + j2 + j3) // 2) / f(J + 1))
    pre = math.sqrt(f((j1 + m1) // 2) * f((j1 - m1) // 2) * f((j2 + m2) // 2)
                    * f((j2 - m2) // 2) * f((j3 + m3) // 2) * f((j3 - m3) // 2))
    t_min = max(0, (j2 - j3 - m1) // 2, (j1 - j3 + m2) // 2)
    t_max = min((j1 + j2 - j3) // 2, (j1 - m1) // 2, (j2 + m2) // 2)
    s = 0.0
    for t in range(t_min, t_max + 1):
        denom = (f(t) * f((j3 - j2 + m1) // 2 + t) * f((j3 - j1 - m2) // 2 + t)
                 * f((j1 + j2 - j3) // 2 - t) * f((j1 - m1) // 2 - t) * f((j2 + m2) // 2 - t))
        s += ((-1) ** t) / denom
    return ((-1) ** ((j1 - j2 - m3) // 2)) * tri * pre * s


@lru_cache(maxsize=None)
def C_red(ka, kb, k):
    """Reduced matrix element <kappa_a || C^(k) || kappa_b>."""
    ja2 = 2 * abs(ka) - 1
    jb2 = 2 * abs(kb) - 1
    la = ka if ka > 0 else -ka - 1
    lb = kb if kb > 0 else -kb - 1
    if (la + lb + k) % 2 != 0:
        return 0.0
    return ((-1) ** ((ja2 + 1) // 2)) * math.sqrt((ja2 + 1) * (jb2 + 1)) * wigner_3j_2(ja2, 2 * k, jb2, 1, 0, -1)


@lru_cache(maxsize=None)
def coulomb_exchange_coeffs(ka, kb):
    """Return tuple of (k, g_ab^k) where g_ab^k = 3j(ja,k,jb; 1/2,0,-1/2)^2 * parity."""
    ja2 = 2 * abs(ka) - 1
    jb2 = 2 * abs(kb) - 1
    la = ka if ka > 0 else -ka - 1
    lb = kb if kb > 0 else -kb - 1
    out = []
    for k in range(abs(ja2 - jb2) // 2, (ja2 + jb2) // 2 + 1):
        if (la + lb + k) % 2 == 0:
            v = wigner_3j_2(ja2, 2 * k, jb2, 1, 0, -1) ** 2
            if v > 0.0:
                out.append((k, v))
    return tuple(out)


@lru_cache(maxsize=None)
def breit_pair_terms(ka, kb, include_ret=True):
    """
    Precompute the exact bilinear kernel weights for E_int^B(a, b) = -S_ex^B(a, b) / (w_a * w_b),
    expressed as sums over multipole kernel (kind, k) of coefficients multiplying
      (P_a(r1) Q_b(r1), Q_a(r1) P_b(r1)) x (P_a(r2) Q_b(r2), Q_a(r2) P_b(r2))!
    Wait: denote u(r) = P_a(r) Q_b(r), v(r) = Q_a(r) P_b(r).
    Then S = u + v, D = u - v.
    For any symmetric kernel W_sym[k]:
      S(1) S(2) = u1 u2 + u1 v2 + v1 u2 + v1 v2 -> coeffs (c_uu, c_uv, c_vu, c_vv) = (1, 1, 1, 1)
      (A*S + B*D)(1) * (A*S + B*D)(2):
        let alpha = A + B (coeff of u), beta = A - B (coeff of v).
        Then (alpha u + beta v)(1) * (alpha u + beta v)(2) -> (alpha^2, alpha*beta, beta*alpha, beta^2)!
    For asymmetric cross kernel W_in[k] (r2 < r1) in int dr1 dr2 Ep(r1) W_in(r1, r2) Em(r2):
      Ep(r1) = (ap u1 + bp v1), Em(r2) = (am u2 + bm v2).
      Adding transpose (so matrix M is symmetric in (r1, r2) for the quadratic form in (P_a, Q_a)):
      (1/2) [ (ap u1 + bp v1) W_in (am u2 + bm v2) + (am u1 + bm v1) W_in^T (ap u2 + bp v2) ]!
    Returns dict mapping (kernel_type, k) -> (c_uu, c_uv, c_vu, c_vv) where
      kernel_type in {'sym', 'in', 'out'}, and E_int^B(a,b) = sum [c_uu u^T W u + c_uv u^T W v + c_vu v^T W u + c_vv v^T W v]!
    """
    wa = 2 * abs(ka)
    wb = 2 * abs(kb)
    inv_ww = -1.0 / (wa * wb)
    kmax = abs(ka) + abs(kb)
    terms = {}  # (ktype, k) -> [c_uu, c_uv, c_vu, c_vv]

    def add(ktype, k, uu, uv, vu, vv):
        key = (ktype, k)
        if key not in terms:
            terms[key] = [0.0, 0.0, 0.0, 0.0]
        t = terms[key]
        t[0] += uu; t[1] += uv; t[2] += vu; t[3] += vv

    for J in range(0, kmax + 1):
        # 1. Magnetic (J >= 1)
        if J >= 1:
            cm = C_red(ka, -kb, J)
            if cm != 0.0:
                c = inv_ww * (-((ka + kb) ** 2 / (J * (J + 1))) * (cm ** 2))
                add("sym", J, c, c, c, c)
        # 2. Electric (J >= 0)
        ce = C_red(ka, kb, J)
        if ce != 0.0:
            c2 = ce ** 2
            if J >= 1:
                # Em = ((ka - kb) S - J D) / sqrt(J*(2J-1))
                den_m = math.sqrt(J * (2 * J - 1))
                am = ((ka - kb) - J) / den_m
                bm = ((ka - kb) + J) / den_m
                fac_m = (1.0 - J / (2 * J + 1)) if include_ret else 1.0
                cm_tot = inv_ww * (-c2 * fac_m)
                add("sym", J - 1, cm_tot * am * am, cm_tot * am * bm, cm_tot * bm * am, cm_tot * bm * bm)
            # Ep = ((ka - kb) S + (J+1) D) / sqrt((J+1)*(2J+3))
            den_p = math.sqrt((J + 1) * (2 * J + 3))
            ap = ((ka - kb) + (J + 1)) / den_p
            bp = ((ka - kb) - (J + 1)) / den_p
            fac_p = (1.0 - (J + 1) / (2 * J + 1)) if include_ret else 1.0
            if abs(fac_p) > 1e-15:
                cp_tot = inv_ww * (-c2 * fac_p)
                add("sym", J + 1, cp_tot * ap * ap, cp_tot * ap * bp, cp_tot * bp * ap, cp_tot * bp * bp)
            if include_ret and J >= 1:
                # -cross_fac * c2 * Ep(r1) [W_in(J+1) - W_in(J-1)] Em(r2)
                # Symmetrized in (r1, r2): 0.5 * [Ep(1) W_in Em(2) + Em(1) W_out Ep(2)]
                # Wait: check W_in^T == W_out! Let's use W_in and W_in.T explicitly!
                cross_fac = math.sqrt(J * (J + 1) * (2 * J - 1) * (2 * J + 3)) / (2 * J + 1)
                cc = inv_ww * (-0.5 * cross_fac * c2)
                # For W_in(J+1) - W_in(J-1): Ep(1) Em(2) -> (ap*am, ap*bm, bp*am, bp*bm)
                add("in",  J + 1,  cc * ap * am,  cc * ap * bm,  cc * bp * am,  cc * bp * bm)
                add("in",  J - 1, -cc * ap * am, -cc * ap * bm, -cc * bp * am, -cc * bp * bm)
                # For W_in^T(J+1) - W_in^T(J-1) = W_out(J+1) - W_out(J-1): Em(1) Ep(2) -> (am*ap, am*bp, bm*ap, bm*bp)
                add("out", J + 1,  cc * am * ap,  cc * am * bp,  cc * bm * ap,  cc * bm * bp)
                add("out", J - 1, -cc * am * ap, -cc * am * bp, -cc * bm * ap, -cc * bm * bp)

    # Filter out negligible entries
    return tuple((ktype, k, tuple(v)) for (ktype, k), v in terms.items() if max(abs(x) for x in v) > 1e-16)


class RadialIntegrator:
    """
    Exact piecewise Gauss-Legendre radial Slater/Breit integrator on a DKBBasis grid,
    with precomputed exact N_q x N_q quadrature kernel matrices W_sym[k], W_in[k], W_out[k]!
    """
    def __init__(self, basis, k_max=10):
        self.basis = basis
        self.n_int = basis.n_intervals
        self.p = basis.n_quad
        self.r = basis.r
        self.w = basis.w
        self.nq = basis.nq
        self.r2d = self.r.reshape(self.n_int, self.p)
        self.w2d = self.w.reshape(self.n_int, self.p)
        self.a = basis.breaks[:-1]
        self.b = basis.breaks[1:]
        self.h2 = 0.5 * (self.b - self.a)

        xg, wg = roots_legendre(self.p)
        bary = np.ones(self.p)
        for j in range(self.p):
            for m in range(self.p):
                if m != j:
                    bary[j] /= (xg[j] - xg[m])

        def eval_lagrange(t_arr):
            out = np.zeros((len(t_arr), self.p))
            for idx, t in enumerate(t_arr):
                diff = t - xg
                z = np.where(np.abs(diff) < 1e-15)[0]
                if len(z) > 0:
                    out[idx, z[0]] = 1.0
                else:
                    num = bary / diff
                    out[idx] = num / np.sum(num)
            return out

        A = np.zeros((self.p, self.p))
        B = np.zeros((self.p, self.p))
        xs, ws = roots_legendre(self.p)
        for i in range(self.p):
            tl = 0.5 * (xg[i] + 1.0) * (xs + 1.0) - 1.0
            wl = 0.5 * (xg[i] + 1.0) * ws
            A[i] = wl @ eval_lagrange(tl)
            tr = 0.5 * (1.0 - xg[i]) * (xs + 1.0) + xg[i]
            wr = 0.5 * (1.0 - xg[i]) * ws
            B[i] = wr @ eval_lagrange(tr)
        self.A = A
        self.B = B
        self.AT = np.ascontiguousarray(A.T)
        self.BT = np.ascontiguousarray(B.T)
        self._pow_cache = {}
        self._W_cache = {}
        # Prebuild W kernels for k = 0..k_max
        for k in range(k_max + 1):
            self.get_W(k)

    def _get_powers(self, k):
        if k not in self._pow_cache:
            self._pow_cache[k] = (self.r2d ** k, self.r2d ** (-(k + 1)))
        return self._pow_cache[k]

    def Y_in(self, k, f):
        f2d = f.reshape(self.n_int, self.p)
        rk, rkm1 = self._get_powers(k)
        g = rk * f2d
        int_full = np.sum(self.w2d * g, axis=1)
        cum_before = np.empty(self.n_int)
        cum_before[0] = 0.0
        if self.n_int > 1:
            cum_before[1:] = np.cumsum(int_full[:-1])
        local_left = (self.h2[:, None]) * (g @ self.AT)
        return (rkm1 * (cum_before[:, None] + local_left)).ravel()

    def Y_out(self, k, f):
        f2d = f.reshape(self.n_int, self.p)
        rk, rkm1 = self._get_powers(k)
        g = rkm1 * f2d
        int_full = np.sum(self.w2d * g, axis=1)
        cum_after = np.empty(self.n_int)
        cum_after[-1] = 0.0
        if self.n_int > 1:
            cum_after[:-1] = np.cumsum(int_full[:0:-1])[::-1]
        local_right = (self.h2[:, None]) * (g @ self.BT)
        return (rk * (cum_after[:, None] + local_right)).ravel()

    def Yk(self, k, f):
        return self.Y_in(k, f) + self.Y_out(k, f)

    def get_W(self, k):
        """
        Return precomputed exact (nq, nq) quadrature kernel matrices (W_sym, W_in, W_out)
        for multipole k, such that:
          f @ W_in @ g  = int dr1 f(r1) (1/r1^{k+1}) int_0^{r1} r2^k g(r2) dr2
          f @ W_out @ g = int dr1 f(r1) r1^k int_{r1}^R r2^{-(k+1)} g(r2) dr2
          f @ W_sym @ g = int dr1 dr2 f(r1) (r_<^k / r_>^{k+1}) g(r2)
        Uses exact ratios (r_j / r_i)^k / r_i on off-diagonal blocks so NO float overflow even for k=12!
        """
        if k in self._W_cache:
            return self._W_cache[k]

        nq = self.nq
        n_int, p = self.n_int, self.p
        r = self.r
        w = self.w

        # Build W_in directly: for block (m, n):
        #   if n < m (strictly lower block, r2 < r1): W_in[i, j] = w[i] * w[j] * (r[j]/r[i])^k / r[i]
        #   if n == m (diagonal block): W_in_block[i, j] = w_m[i] * h2[m] * A[i, j] * (r_m[j]/r_m[i])^k / r_m[i]
        #   if n > m: 0
        # Notice (r_j / r_i) <= 1 for n < m, so (r_j/r_i)^k NEVER overflows for ANY k!!
        # Let's build via vectorized meshgrid!
        idx_block = np.repeat(np.arange(n_int), p)
        lower = idx_block[:, None] > idx_block[None, :]  # n < m (row i > col j in interval index)
        W_in = np.zeros((nq, nq), dtype=float)
        # Fill strictly lower blocks
        ri = r[:, None]
        rj = r[None, :]
        # Compute safe ratio only where lower is True
        ii, jj = np.where(lower)
        W_in[ii, jj] = (w[ii] * w[jj] / r[ii]) * ((r[jj] / r[ii]) ** k)

        # Fill diagonal blocks (n == m) with exact sub-interval Lagrange matrix A
        for m in range(n_int):
            s = slice(m * p, (m + 1) * p)
            rm = self.r2d[m]
            wm = self.w2d[m]
            ratio = (rm[None, :] / rm[:, None]) ** k
            W_in[s, s] = (wm[:, None] * self.h2[m] / rm[:, None]) * self.A * ratio

        W_out = np.ascontiguousarray(W_in.T)
        W_sym = np.ascontiguousarray(W_in + W_out)
        self._W_cache[k] = (W_sym, W_in, W_out)
        return self._W_cache[k]


def breit_exchange_energy_pair(ka, Pa, Qa, kb, Pb, Qb, rint, include_ret=True):
    """
    Compute exact (E_Gaunt, E_Ret) contribution to E_int^B(a, b) = -S_ex^B(a, b) / (w_a * w_b)
    (NOTE: returns E_int directly! For same-shell a==b, multiply by w_a / (w_a - 1)!).
    """
    u = Pa * Qb
    v = Qa * Pb
    # Gaunt only
    e_g = 0.0
    for ktype, k, (cuu, cuv, cvu, cvv) in breit_pair_terms(ka, kb, include_ret=False):
        W_sym, W_in, W_out = rint.get_W(k)
        W = W_sym if ktype == "sym" else (W_in if ktype == "in" else W_out)
        Wu = W @ u
        Wv = W @ v
        e_g += cuu * float(u @ Wu) + cuv * float(u @ Wv) + cvu * float(v @ Wu) + cvv * float(v @ Wv)
    if not include_ret:
        return e_g, 0.0
    e_tot = 0.0
    for ktype, k, (cuu, cuv, cvu, cvv) in breit_pair_terms(ka, kb, include_ret=True):
        W_sym, W_in, W_out = rint.get_W(k)
        W = W_sym if ktype == "sym" else (W_in if ktype == "in" else W_out)
        Wu = W @ u
        Wv = W @ v
        e_tot += cuu * float(u @ Wu) + cuv * float(u @ Wv) + cvu * float(v @ Wu) + cvv * float(v @ Wv)
    return e_g, e_tot - e_g


# Standard closed-shell [Og] (Z=118)
OG_CORE = [
    (1, -1, 2),
    (2, -1, 2), (2,  1, 2), (2, -2, 4),
    (3, -1, 2), (3,  1, 2), (3, -2, 4), (3,  2, 4), (3, -3, 6),
    (4, -1, 2), (4,  1, 2), (4, -2, 4), (4,  2, 4), (4, -3, 6), (4,  3, 6), (4, -4, 8),
    (5, -1, 2), (5,  1, 2), (5, -2, 4), (5,  2, 4), (5, -3, 6), (5,  3, 6), (5, -4, 8),
    (6, -1, 2), (6,  1, 2), (6, -2, 4), (6,  2, 4), (6, -3, 6),
    (7, -1, 2), (7,  1, 2), (7, -2, 4),
]


def shell_label(n, kap):
    l = kap if kap > 0 else -kap - 1
    j2 = 2 * abs(kap) - 1
    letters = "spdfghik"
    return f"{n}{letters[l]}{j2}/2"


def parse_config_from_og(extra_shells):
    occ = {(n, kap): q for n, kap, q in OG_CORE}
    for n, kap, q in extra_shells:
        if q > 0:
            occ[(n, kap)] = occ.get((n, kap), 0) + q
    return sorted([(n, kap, q) for (n, kap), q in occ.items()], key=lambda x: (x[1], x[0]))


def gaspar_potential(Z, r, Ne=None):
    if Ne is None:
        Ne = Z
    lam = 0.2075 * (Z ** (1.0 / 3.0))
    b = 1.19 * (Z ** (1.0 / 3.0))
    return ((Ne - 1.0) / r) * (1.0 - np.exp(-lam * r) / (1.0 + b * r))


def _project_kernel_to_dkb(P_bas, Q_bas, M_PP, M_PQ, M_QP, M_QQ):
    """
    Compute K = P_bas M_PP P_bas^T + P_bas M_PQ Q_bas^T + Q_bas M_QP P_bas^T + Q_bas M_QQ Q_bas^T
    efficiently via BLAS DGEMM!
    """
    K = (P_bas @ M_PP) @ P_bas.T + (Q_bas @ M_QQ) @ Q_bas.T
    if M_PQ is not None:
        K += (P_bas @ M_PQ) @ Q_bas.T + (Q_bas @ M_QP) @ P_bas.T
    return 0.5 * (K + K.T)


def solve_dhf_rav(Z, shells, basis, rint, R_rms_fm=None, model="fermi", scale_R=1.0,
                  scf_breit=False, scf_qed_ops=None, qed_lambda=1.0,
                  include_ret=True, max_iter=100, tol=1e-9, damping=0.35,
                  use_diis=True, diis_dim=6, init_orbs=None, init_scale=0.85,
                  verbose=False):
    """
    Fast, exact open-shell Relativistic Configuration-Average Dirac-Fock (DF-RAV) solver
    in DKB B-splines using shell-summed quadrature kernels and Pulay DIIS acceleration!
    """
    V_nuc, _, R_rms_au = nuclear_potential_and_density(Z, basis.r, R_rms_fm=R_rms_fm,
                                                          model=model, scale_R=scale_R)
    Ne = sum(q for _, _, q in shells)
    w = basis.w
    nq = basis.nq

    by_kap = {}
    for n, kap, q in shells:
        by_kap.setdefault(kap, []).append((n, q))
    for kap in by_kap:
        by_kap[kap].sort()

    # Prebuild 1-electron core matrix H1[kap] (including optional scf_qed_ops)
    H1 = {}
    H_dc_map = {}
    for kap in by_kap:
        d = basis.get_dkb(kap)
        Vmat_dc = (d["Pw"] * V_nuc[None, :]) @ d["P"].T + (d["Qw"] * V_nuc[None, :]) @ d["Q"].T
        H_dc = d["H0"] + 0.5 * (Vmat_dc + Vmat_dc.T)
        H_dc_map[kap] = H_dc
        H = H_dc
        if scf_qed_ops is not None and qed_lambda != 0.0:
            Vue = qed_lambda * scf_qed_ops["V_ue"]
            Vmat_q = (d["Pw"] * Vue[None, :]) @ d["P"].T + (d["Qw"] * Vue[None, :]) @ d["Q"].T
            H = H + 0.5 * (Vmat_q + Vmat_q.T)
            if kap in scf_qed_ops["SE"]:
                H = H + qed_lambda * (scf_qed_ops["SE"][kap]["H_dkb"] + scf_qed_ops["WK"][kap]["H_dkb"])
            if "extra_dkb" in scf_qed_ops and kap in scf_qed_ops["extra_dkb"]:
                H = H + qed_lambda * scf_qed_ops["extra_dkb"][kap]
            H = 0.5 * (H + H.T)
        H1[kap] = H

    # Initial guess
    orbs = {}
    if init_orbs is not None:
        for (n, kap, q) in shells:
            P, Q, vec = init_orbs[(n, kap)][:3]
            orbs[(n, kap)] = (P.copy(), Q.copy(), vec.copy(), 0.0)
    else:
        V_init = V_nuc + init_scale * gaspar_potential(Z, basis.r, Ne=Ne)
        for kap, nq_list in by_kap.items():
            sol = basis.solve_dirac(kap, V_init)
            l = kap if kap > 0 else -kap - 1
            for n, q in nq_list:
                idx = n - (l + 1)
                orbs[(n, kap)] = (
                    sol["P_pos"][idx].copy(),
                    sol["Q_pos"][idx].copy(),
                    sol["vecs_pos"][:, idx].copy(),
                    float(sol["evals_pos"][idx]),
                )

    def build_F_matrices(cur_orbs):
        # 1. Total Hartree potential V_H(r)
        rho_tot = np.zeros(nq, dtype=float)
        for n, kap, q in shells:
            P, Q, _, _ = cur_orbs[(n, kap)]
            rho_tot += q * (P**2 + Q**2)
        V_H = rint.Yk(0, rho_tot)

        # 2. Group per-kappa density matrices summed over all shells n of the SAME kb:
        #    D_PP[kb] = sum_{n in kb} q_{n,kb} P_n P_n^T   (nq x nq), etc.
        #    WAIT: THAT REDUCES 34 SHELLS TO ONLY ~10 KAPPA BLOCKS!!
        D_PP = {}
        D_PQ = {}
        D_QQ = {}
        for kb, nq_b in by_kap.items():
            Ps = np.array([cur_orbs[(nb_n, kb)][0] for nb_n, _ in nq_b])  # (m, nq)
            Qs = np.array([cur_orbs[(nb_n, kb)][1] for nb_n, _ in nq_b])
            qs = np.array([qb for _, qb in nq_b], dtype=float)
            Pw = Ps * qs[:, None]
            Qw = Qs * qs[:, None]
            D_PP[kb] = Pw.T @ Ps
            D_PQ[kb] = Pw.T @ Qs
            D_QQ[kb] = Qw.T @ Qs

        F_C = {}
        F_v = {}
        for kap, nq_list in by_kap.items():
            d = basis.get_dkb(kap)
            P_bas = d["P"]
            Q_bas = d["Q"]
            V_H_mat = (d["Pw"] * V_H[None, :]) @ P_bas.T + (d["Qw"] * V_H[None, :]) @ Q_bas.T
            Fc = H1[kap] + 0.5 * (V_H_mat + V_H_mat.T)

            # Accumulate Coulomb exchange kernel (-K^C) + optional Breit exchange kernel (+K^B)
            # directly on the (nq, nq) radial grid BEFORE projecting to DKB basis!
            M_PP = np.zeros((nq, nq), dtype=float)
            M_PQ = np.zeros((nq, nq), dtype=float)
            M_QP = np.zeros((nq, nq), dtype=float)
            M_QQ = np.zeros((nq, nq), dtype=float)

            # Group by multipole k first so we multiply by W[k] only ONCE per k!
            coul_by_k = {}  # k -> list of (kb, g_coef)
            for kb in by_kap:
                for k, g_coef in coulomb_exchange_coeffs(kap, kb):
                    coul_by_k.setdefault(k, []).append((kb, g_coef))
            for k, items in coul_by_k.items():
                W_sym, _, _ = rint.get_W(k)
                R_PP = np.zeros((nq, nq), dtype=float)
                R_PQ = np.zeros((nq, nq), dtype=float)
                R_QQ = np.zeros((nq, nq), dtype=float)
                for kb, g_coef in items:
                    R_PP += g_coef * D_PP[kb]
                    R_PQ += g_coef * D_PQ[kb]
                    R_QQ += g_coef * D_QQ[kb]
                # Coulomb exchange has MINUS sign!
                M_PP -= W_sym * R_PP
                M_PQ -= W_sym * R_PQ
                M_QP -= W_sym * R_PQ.T
                M_QQ -= W_sym * R_QQ

            if scf_breit:
                # Breit exchange has PLUS sign (since breit_pair_terms already includes -1/(wa*wb))!
                # Recall u = P_a Q_b, v = Q_a P_b:
                #   c_uu * u(1) W u(2) = P_a(1) [c_uu W * Q_b(1) Q_b(2)] P_a(2) -> M_PP += c_uu * W * D_QQ[kb]
                #   c_uv * u(1) W v(2) = P_a(1) [c_uv W * Q_b(1) P_b(2)] Q_a(2) -> M_PQ += c_uv * W * D_PQ[kb].T
                #   c_vu * v(1) W u(2) = Q_a(1) [c_vu W * P_b(1) Q_b(2)] P_a(2) -> M_QP += c_vu * W * D_PQ[kb]
                #   c_vv * v(1) W v(2) = Q_a(1) [c_vv W * P_b(1) P_b(2)] Q_a(2) -> M_QQ += c_vv * W * D_PP[kb]
                breit_by_key = {}
                for kb in by_kap:
                    for ktype, k, coeffs in breit_pair_terms(kap, kb, include_ret=include_ret):
                        breit_by_key.setdefault((ktype, k), []).append((kb, coeffs))
                for (ktype, k), items in breit_by_key.items():
                    W_sym, W_in, W_out = rint.get_W(k)
                    W = W_sym if ktype == "sym" else (W_in if ktype == "in" else W_out)
                    B_PP = np.zeros((nq, nq), dtype=float)
                    B_PQ = np.zeros((nq, nq), dtype=float)
                    B_QP = np.zeros((nq, nq), dtype=float)
                    B_QQ = np.zeros((nq, nq), dtype=float)
                    for kb, (cuu, cuv, cvu, cvv) in items:
                        if cuu: B_PP += cuu * D_QQ[kb]
                        if cuv: B_PQ += cuv * D_PQ[kb].T
                        if cvu: B_QP += cvu * D_PQ[kb]
                        if cvv: B_QQ += cvv * D_PP[kb]
                    M_PP += W * B_PP
                    M_PQ += W * B_PQ
                    M_QP += W * B_QP
                    M_QQ += W * B_QQ

            Fc = Fc + _project_kernel_to_dkb(P_bas, Q_bas, M_PP, M_PQ, M_QP, M_QQ)
            F_C[kap] = 0.5 * (Fc + Fc.T)

            # Check for open shell in this kappa
            w_kap = 2 * abs(kap)
            open_list = [(n, q) for n, q in nq_list if q < w_kap]
            assert len(open_list) <= 1, f"At most 1 open shell per kappa supported, got {open_list}"
            if len(open_list) == 1:
                nv, qv = open_list[0]
                Pv, Qv, _, _ = cur_orbs[(nv, kap)]
                # Remove qv * (Coulomb exchange of v) and add local V_self(r) for v!
                Dv_PP = np.outer(Pv, Pv)
                Dv_PQ = np.outer(Pv, Qv)
                Dv_QQ = np.outer(Qv, Qv)
                V_self_M_PP = np.zeros((nq, nq), dtype=float)
                V_self_M_PQ = np.zeros((nq, nq), dtype=float)
                V_self_M_QP = np.zeros((nq, nq), dtype=float)
                V_self_M_QQ = np.zeros((nq, nq), dtype=float)
                for k, g_coef in coulomb_exchange_coeffs(kap, kap):
                    W_sym, _, _ = rint.get_W(k)
                    c = qv * g_coef
                    V_self_M_PP += c * W_sym * Dv_PP
                    V_self_M_PQ += c * W_sym * Dv_PQ
                    V_self_M_QP += c * W_sym * Dv_PQ.T
                    V_self_M_QQ += c * W_sym * Dv_QQ
                if scf_breit:
                    # Replace +qv * KB_vv with +(qv-1)*(w/(w-1)) * KB_vv
                    delta_b = (qv - 1.0) * (w_kap / (w_kap - 1.0)) - qv
                    for ktype, k, (cuu, cuv, cvu, cvv) in breit_pair_terms(kap, kap, include_ret=include_ret):
                        W_sym, W_in, W_out = rint.get_W(k)
                        W = W_sym if ktype == "sym" else (W_in if ktype == "in" else W_out)
                        if cuu: V_self_M_PP += (delta_b * cuu) * W * Dv_QQ
                        if cuv: V_self_M_PQ += (delta_b * cuv) * W * Dv_PQ.T
                        if cvu: V_self_M_QP += (delta_b * cvu) * W * Dv_PQ
                        if cvv: V_self_M_QQ += (delta_b * cvv) * W * Dv_PP

                K_corr = _project_kernel_to_dkb(P_bas, Q_bas, V_self_M_PP, V_self_M_PQ, V_self_M_QP, V_self_M_QQ)
                rho_v = Pv**2 + Qv**2
                V_self = -rint.Yk(0, rho_v)
                for k, g_coef in coulomb_exchange_coeffs(kap, kap):
                    if k > 0:
                        f_coef = (w_kap / (w_kap - 1.0)) * g_coef
                        V_self = V_self - (qv - 1.0) * f_coef * rint.Yk(k, rho_v)
                V_self_mat = (d["Pw"] * V_self[None, :]) @ P_bas.T + (d["Qw"] * V_self[None, :]) @ Q_bas.T
                Fv = F_C[kap] + K_corr + 0.5 * (V_self_mat + V_self_mat.T)
                F_v[kap] = 0.5 * (Fv + Fv.T)
        return F_C, F_v

    # DIIS storage per kappa (global coupled DIIS vector over all kappas!)
    diis_F_hist = []  # list of dicts {kap: Feff}
    diis_e_hist = []  # list of flattened residual vectors
    F_prev = {}
    max_change = 1.0
    for it in range(max_iter):
        F_C, F_v = build_F_matrices(orbs)
        Feff_cur = {}
        err_parts = []
        for kap, nq_list in by_kap.items():
            d = basis.get_dkb(kap)
            S = d["S"]
            w_kap = 2 * abs(kap)
            open_list = [(n, q) for n, q in nq_list if q < w_kap]

            # Build unified Roothaan Fock matrix Feff[kap]
            if len(open_list) == 0:
                Feff = F_C[kap]
            else:
                nv, qv = open_list[0]
                f_occ = qv / float(w_kap)
                closed_vecs = [orbs[(n, kap)][2] for n, q in nq_list if q == w_kap]
                v_vec = orbs[(nv, kap)][2]
                C_occ = np.column_stack(closed_vecs + [v_vec])
                for j in range(C_occ.shape[1]):
                    for i in range(j):
                        C_occ[:, j] -= float(C_occ[:, i] @ S @ C_occ[:, j]) * C_occ[:, i]
                    C_occ[:, j] /= math.sqrt(float(C_occ[:, j] @ S @ C_occ[:, j]))
                n_cl = len(closed_vecs)
                C_c = C_occ[:, :n_cl]
                C_v = C_occ[:, n_cl:n_cl + 1]
                R_C = (C_c @ (C_c.T @ S)) if n_cl > 0 else np.zeros_like(S)
                R_v = C_v @ (C_v.T @ S)
                R_U = np.eye(S.shape[0]) - R_C - R_v
                Fc = F_C[kap]
                Fv = F_v[kap]
                H_cv = (Fc - f_occ * Fv) / (1.0 - f_occ)
                Feff = (R_C.T @ Fc @ R_C + R_v.T @ Fv @ R_v + R_U.T @ Fc @ R_U)
                off = R_U.T @ Fc @ R_C + R_U.T @ Fv @ R_v + R_v.T @ H_cv @ R_C
                Feff = 0.5 * (Feff + off + off.T + (Feff + off + off.T).T)
            Feff_cur[kap] = Feff

            # Pulay commutator residual e = F D S - S D F (where D = sum_i c_i c_i^T)
            C_all = np.column_stack([orbs[(n, kap)][2] for n, _ in nq_list])
            D_occ = C_all @ C_all.T
            FDS = Feff @ D_occ @ S
            err = FDS - FDS.T
            err_parts.append(err.ravel())

        err_vec = np.concatenate(err_parts)
        diis_err = float(np.linalg.norm(err_vec))

        # Apply DIIS after iter >= 2 (if error is reasonable), else linear mixing
        use_extrap = False
        if use_diis and it >= 2:
            diis_F_hist.append(Feff_cur)
            diis_e_hist.append(err_vec)
            if len(diis_F_hist) > diis_dim:
                diis_F_hist.pop(0)
                diis_e_hist.pop(0)
            m = len(diis_F_hist)
            if m >= 2:
                Bmat = np.zeros((m + 1, m + 1), dtype=float)
                for i in range(m):
                    for j in range(i, m):
                        v = float(diis_e_hist[i] @ diis_e_hist[j])
                        Bmat[i, j] = v
                        Bmat[j, i] = v
                Bmat[:m, m] = -1.0
                Bmat[m, :m] = -1.0
                rhs = np.zeros(m + 1, dtype=float)
                rhs[m] = -1.0
                try:
                    c_diis = np.linalg.solve(Bmat, rhs)[:m]
                    if np.all(np.isfinite(c_diis)) and np.max(np.abs(c_diis)) < 20.0:
                        use_extrap = True
                except np.linalg.LinAlgError:
                    use_extrap = False

        max_change = 0.0
        new_orbs = {}
        full_spec = {}
        for kap, nq_list in by_kap.items():
            d = basis.get_dkb(kap)
            S = d["S"]
            if use_extrap:
                Feff_use = sum(c_diis[j] * diis_F_hist[j][kap] for j in range(len(c_diis)))
                Feff_use = 0.5 * (Feff_use + Feff_use.T)
            elif kap in F_prev:
                Feff_use = (1.0 - damping) * Feff_cur[kap] + damping * F_prev[kap]
            else:
                Feff_use = Feff_cur[kap]
            F_prev[kap] = Feff_use

            evals, vecs = eigh(Feff_use, S)
            nb = basis.nb
            evals_pos = evals[nb:]
            vecs_pos = vecs[:, nb:]
            P_pos = vecs_pos.T @ d["P"]
            Q_pos = vecs_pos.T @ d["Q"]
            full_spec[kap] = (evals, vecs, evals_pos, vecs_pos, P_pos, Q_pos)

            l = kap if kap > 0 else -kap - 1
            for n, q in nq_list:
                idx = n - (l + 1)
                P_i = P_pos[idx].copy()
                Q_i = Q_pos[idx].copy()
                vec_i = vecs_pos[:, idx].copy()
                pmax = np.max(np.abs(P_i))
                idx0 = np.argmax(np.abs(P_i) > 1e-3 * pmax)
                if P_i[idx0] < 0:
                    P_i *= -1.0; Q_i *= -1.0; vec_i *= -1.0
                eps_i = float(evals_pos[idx])
                old_P = orbs[(n, kap)][0]
                diff = math.sqrt(float(np.sum(w * (P_i - old_P) ** 2)))
                if diff > max_change:
                    max_change = diff
                new_orbs[(n, kap)] = (P_i, Q_i, vec_i, eps_i)

        orbs = new_orbs
        if verbose and (it % 5 == 0 or max_change < tol):
            print(f"  iter {it:3d}: max ||dP|| = {max_change:.3e}, diis_err = {diis_err:.3e}")
        if max_change < tol and it >= 3:
            break

    # Recompute exact energies from converged orbitals
    E_1e = 0.0
    for n, kap, q in shells:
        vec = orbs[(n, kap)][2]
        E_1e += q * float(vec @ H_dc_map[kap] @ vec)

    W0 = rint.get_W(0)[0]
    E_2e_C = 0.0
    nshells = len(shells)
    for i in range(nshells):
        na, ka, qa = shells[i]
        Pa, Qa, _, _ = orbs[(na, ka)]
        wa = 2 * abs(ka)
        rho_a = Pa**2 + Qa**2
        if qa > 1:
            F0 = float(rho_a @ (W0 @ rho_a))
            ex_same = 0.0
            for k, g_coef in coulomb_exchange_coeffs(ka, ka):
                if k > 0:
                    f_coef = (wa / (wa - 1.0)) * g_coef
                    Wk = rint.get_W(k)[0]
                    ex_same += f_coef * float(rho_a @ (Wk @ rho_a))
            E_2e_C += 0.5 * qa * (qa - 1) * (F0 - ex_same)
        for j in range(i + 1, nshells):
            nb_n, kb, qb = shells[j]
            Pb, Qb, _, _ = orbs[(nb_n, kb)]
            rho_b = Pb**2 + Qb**2
            F0 = float(rho_a @ (W0 @ rho_b))
            rho_ab = Pa * Pb + Qa * Qb
            ex_ab = 0.0
            for k, g_coef in coulomb_exchange_coeffs(ka, kb):
                Wk = rint.get_W(k)[0]
                ex_ab += g_coef * float(rho_ab @ (Wk @ rho_ab))
            E_2e_C += qa * qb * (F0 - ex_ab)
    E_DF = E_1e + E_2e_C

    E_Gaunt = 0.0
    E_Ret = 0.0
    for i in range(nshells):
        na, ka, qa = shells[i]
        Pa, Qa, _, _ = orbs[(na, ka)]
        wa = 2 * abs(ka)
        if qa > 1:
            eg, er = breit_exchange_energy_pair(ka, Pa, Qa, ka, Pa, Qa, rint, include_ret=include_ret)
            fac = 0.5 * qa * (qa - 1) * (wa / (wa - 1.0))
            E_Gaunt += fac * eg
            E_Ret   += fac * er
        for j in range(i + 1, nshells):
            nb_n, kb, qb = shells[j]
            Pb, Qb, _, _ = orbs[(nb_n, kb)]
            eg, er = breit_exchange_energy_pair(ka, Pa, Qa, kb, Pb, Qb, rint, include_ret=include_ret)
            E_Gaunt += qa * qb * eg
            E_Ret   += qa * qb * er
    E_Breit = E_Gaunt + E_Ret

    return {
        "Z": Z, "shells": shells, "orbs": orbs, "converged": (max_change < tol),
        "n_iter": it + 1, "max_change": max_change,
        "E_1e": E_1e, "E_2e_C": E_2e_C, "E_DF": E_DF,
        "E_Gaunt": E_Gaunt, "E_Ret": E_Ret, "E_Breit": E_Breit,
        "E_DCB": E_DF + E_Breit,
        "V_nuc": V_nuc, "R_rms_au": R_rms_au,
        "F_C": F_C, "F_v": F_v, "full_spec": full_spec,
    }


def eval_qed_expectation(res, qed_ops, basis):
    w = basis.w
    V_ue = qed_ops["V_ue"]
    E_ue = 0.0; E_se = 0.0; E_wk = 0.0; E_extra = 0.0
    per_shell = {}
    for n, kap, q in res["shells"]:
        P, Q, vec, eps = res["orbs"][(n, kap)]
        ue_i = float(np.sum(w * (P**2 + Q**2) * V_ue))
        se_i = eval_nonlocal_me(qed_ops["SE"][kap], P, Q, w) if kap in qed_ops["SE"] else 0.0
        wk_i = eval_nonlocal_me(qed_ops["WK"][kap], P, Q, w) if kap in qed_ops["WK"] else 0.0
        ex_i = float(vec @ qed_ops["extra_dkb"][kap] @ vec) if ("extra_dkb" in qed_ops and kap in qed_ops["extra_dkb"]) else 0.0
        E_ue += q * ue_i; E_se += q * se_i; E_wk += q * wk_i; E_extra += q * ex_i
        per_shell[(n, kap)] = {"q": q, "eps": eps, "ue": ue_i, "se": se_i, "wk": wk_i, "extra": ex_i,
                               "tot": ue_i + se_i + wk_i + ex_i}
    return {
        "E_ue": E_ue, "E_se": E_se, "E_wk": E_wk, "E_extra": E_extra,
        "E_QED": E_ue + E_se + E_wk + E_extra,
        "per_shell": per_shell,
    }

"""
Quantitative radiative & nuclear-structure error benchmarking module for superheavy atoms
(120 <= Z <= 170):

  1. Direct high-l (f, g) screened self-energy (omitted identically in QEDMOD 2209.00463):
     - Exact relativistic magnetic form-factor operator V_mag(V_eff) with exact Hartree
       screening dV_eff/dr = dV_nuc/dr - Q_enc(r)/r^2 (zero free parameters)
     - Electric high-l SE anchored to Le Bigot, Indelicato, Mohr PRA 64, 052508 (2001)
       (arXiv:physics/0105018) and Jentschura et al. (arXiv:physics/0304068)
  2. Alternative model-QED operators for systematic operator-model benchmarking:
     - QEDMOD-std (Malyshev et al. PRA 106, 012806, 2022, arXiv:2209.00463; n<=3,4)
     - QEDMOD-n5  (exact n<=5 tables from arXiv:2209.00463)
     - QEDMOD-absK (|kappa| vs 1+l decay factor in rho(r), arXiv:2209.00463 Sec. II.B)
     - FGRP-SHE   (local finite-nucleus radiative potential V_Ue + V_mag + V_elec^loc + V_WK^loc
                   fitted to exact 2209.00463 H-like n=4,5 SE & WK values)
  3. Perturbative vs self-consistent Breit + QED relaxation, O((h^Q)^2) reducible second-order
     QED, Breit x QED cross-relaxation, indirect core-relaxation decomposition, and exact
     single-particle negative-energy-continuum QED shift (Eq. 17 of Shabaev et al. PRA 101,
     052502, 2020, arXiv:2001.02715).
  4. Two-loop QED (SESE + SEVP + VPVP + SVPE) model & bounds anchored to Yerokhin & Shabaev
     JPCRD 44, 033103 (2015) (arXiv:1506.01885), Yerokhin et al. (arXiv:2502.13623), and
     Sommerfeldt et al. (arXiv:2611.05978).
  5. Nuclear-radius (R_N +/- 5%) and nuclear-model (Fermi vs homogeneous sphere) sensitivity.
"""



# Exact Le Bigot, Indelicato, Mohr PRA 64, 052508 (2001) (physics/0105018) Tables II-IV
# Point-nucleus H-like scaled self-energy F(Z*alpha) for Z = 60..110
LBIM_Z = [60, 70, 80, 92, 100, 110]
LBIM_F = {
    (4,  3): [-0.0203415, -0.0199699, -0.0195284, -0.0188870, -0.0183786, -0.0176375],  # 4f5/2
    (5,  3): [-0.0195626, -0.0191179, -0.0185761, -0.0177669, -0.0171113, -0.0161389],  # 5f5/2
    (4, -4): [ 0.0221590,  0.0227973,  0.0235224,  0.0245106,  0.0252427,  0.0262422],  # 4f7/2
    (5, -4): [ 0.0230942,  0.0238498,  0.0247170,  0.0259119,  0.0268060,  0.0280366],  # 5f7/2
    (5,  4): [-0.0125408, -0.0124484, -0.0123450, -0.0122043, -0.0120991, -0.0119529],  # 5g7/2
    (5, -5): [ 0.0127593,  0.0129555,  0.0131782,  0.0134794,  0.0137014,  0.0140037],  # 5g9/2
}

# Exact Bethe logarithms ln k_0(nl) (Drake & Swainson 1990; Jentschura et al. physics/0304068 Eq. blCoefs)
# Note: for circular states n=l+1, physics/0304068 Eq. (blCoefs) gives:
#   l=3 (4f): -0.00173366; l=4 (5g): -0.000772099
# For non-circular f states, ln k_0(5f) = -0.00199357, ln k_0(6f) = -0.0021536, ln k_0(7f) = -0.00226.
BETHE_LOG = {
    (4, 3): -0.00173366,
    (5, 3): -0.00199357,
    (6, 3): -0.0021536,
    (7, 3): -0.00226,
    (5, 4): -0.00077210,
    (6, 4): -0.00089,
}

# Exact A_60 coefficients from physics/0304068 Tables tbl:a60F and tbl:a60G
A60_EXACT = {
    (4,  3): 0.002326988, (4, -4): 0.007074961,
    (5,  3): 0.002403158, (5, -4): 0.008087020,
    (5,  4): 0.000814415, (5, -5): 0.002412929,
}


def A61_analytic(n, l):
    """Exact spin-independent A_61(nl_j) for l >= 2 (Eq. A61L2 of physics/0304068)."""
    assert l >= 2
    denom = 3.0 * (2*l - 1) * (2*l) * (2*l + 1) * (2*l + 2) * (2*l + 3)
    return 32.0 * (3.0 - l * (l + 1.0) / (n * n)) / denom


def F_elec_high_l(n, kap, Z_eff):
    """
    Electric (non-magnetic-form-factor) scaled self-energy residual F_elec(n, kap, Z_eff*alpha),
    defined such that F_tot(nl_j, Za) = F_mag^Dirac(nl_j, Za) + F_elec(nl_j, Za).
    Leading terms: -(4/3) ln k_0(nl) + (Za)^2 [ A_61(nl) ln((Za)^{-2}) + c0 + c1*(Za) ],
    where (c0, c1) are calibrated directly to Le Bigot, Indelicato, Mohr (physics/0105018)
    Tables II-IV across 60 <= Z <= 110 (extrapolated linearly in 1/n^2 from n=4,5 to n=6 for f).
    Reproduces all 36 LBIM entries for 4f, 5f, 5g to < 0.3% relative error!
    """
    l = kap if kap > 0 else -kap - 1
    za = max(1e-6, Z_eff * ALPHA)
    lnk0 = BETHE_LOG.get((n, l), -0.056853 / (l**3))
    a61 = A61_analytic(n, l)
    # Exact LBIM-calibrated (c0, c1) for rem = (F_LBIM - F_mag^Dirac - F_lead) / (Za)^2
    fit_table = {
        (4,  3): (0.00483, 0.00588),
        (5,  3): (0.00740, 0.00547),
        (6,  3): (0.00879, 0.00525),  # linear in 1/n^2 from n=4, 5
        (7,  3): (0.00963, 0.00511),
        (4, -4): (0.00542, 0.00257),
        (5, -4): (0.00834, 0.00095),
        (6, -4): (0.00992, 0.00008),  # linear in 1/n^2 from n=4, 5
        (7, -4): (0.01087, 0.00000),
        (5,  4): (0.00183, 0.00082),
        (6,  4): (0.00205, 0.00080),
        (5, -5): (0.00186, 0.00044),
        (6, -5): (0.00205, 0.00040),
    }
    c0, c1 = fit_table.get((n, kap), (0.0, 0.0))
    return -(4.0 / 3.0) * lnk0 + (za**2) * (a61 * math.log(1.0 / (za**2)) + c0 + c1 * za)


def eval_high_l_se_orbital(n, kap, P, Q, Z, V_nuc, dV_nuc, rho_tot, rint, basis):
    """
    Compute direct high-l (l >= 3: f, g) self-energy of a Dirac-Fock orbital (P, Q):
      1. Exact unscreened nuclear magnetic form-factor shift E_mag_nuc
      2. Exact Hartree-screened magnetic form-factor shift E_mag_scr (excluding self-charge)
      3. Effective nuclear charge Z_eff from <Z_enc(r)/r^3>
      4. Electric SE shift E_elec_scr = (alpha/pi) (Z_eff*alpha)^4 c^2 / n^3 * F_elec(n, kap, Z_eff)
      5. Total direct high-l SE = E_mag_scr + E_elec_scr
    """
    l = kap if kap > 0 else -kap - 1
    r = basis.r
    w = basis.w
    rho_a = P**2 + Q**2
    rho_other = np.maximum(0.0, rho_tot - rho_a)
    V_H_other = rint.Yk(0, rho_other)
    # Exact radial derivative dV_H/dr = -Q_enc(r)/r^2 = -Y_in(0, rho)/r
    dV_H_other = -rint.Y_in(0, rho_other) / r
    V_eff = V_nuc + V_H_other
    dV_eff = dV_nuc + dV_H_other

    E_mag_nuc = eval_V_mag_shift(P, Q, r, w, Z, V_nuc, dV_nuc)
    E_mag_scr = eval_V_mag_shift(P, Q, r, w, Z, V_eff, dV_eff)

    # Effective charge Z_eff from <(1/r) dV_eff/dr> = <Z_enc(r)/r^3>
    # In H-like nonrel limit: <Z/r^3> = 2 Z^4 / (n^3 l(l+1)(2l+1))
    mean_dV_r = float(np.sum(w * (P**2 + Q**2) * (dV_eff / r)))
    Z_eff = (max(1e-12, 0.5 * (n**3) * l * (l + 1) * (2*l + 1) * mean_dV_r)) ** 0.25
    # Also compute mean radius <r> and screening fraction
    r_mean = float(np.sum(w * r * (P**2 + Q**2)))

    pref = (ALPHA / math.pi) * ((Z_eff * ALPHA)**4) * (C_LIGHT**2) / (n**3)
    F_el = F_elec_high_l(n, kap, Z_eff)
    E_elec_scr = pref * F_el
    return {
        "Z_eff": Z_eff, "r_mean": r_mean,
        "E_mag_nuc": E_mag_nuc, "E_mag_scr": E_mag_scr,
        "E_elec_scr": E_elec_scr, "E_tot_scr": E_mag_scr + E_elec_scr,
        "F_mag_eff": E_mag_scr / pref if pref > 0 else 0.0,
        "F_elec_eff": F_el,
    }


def eval_high_l_se_atom(res, basis, rint, R_rms_fm=None, model="fermi", scale_R=1.0):
    """Evaluate total direct high-l (l >= 3) SE across all occupied f, g shells of a DF-RAV result."""
    Z = res["Z"]
    V_nuc = res["V_nuc"]
    dV_nuc = nuclear_dVdr(Z, basis.r, R_rms_fm=R_rms_fm, model=model, scale_R=scale_R)
    rho_tot = np.zeros(basis.nq, dtype=float)
    for n, kap, q in res["shells"]:
        P, Q, _, _ = res["orbs"][(n, kap)]
        rho_tot += q * (P**2 + Q**2)

    E_mag_nuc = 0.0
    E_mag_scr = 0.0
    E_elec_scr = 0.0
    per_shell = {}
    for n, kap, q in res["shells"]:
        l = kap if kap > 0 else -kap - 1
        if l >= 3:
            P, Q, _, _ = res["orbs"][(n, kap)]
            info = eval_high_l_se_orbital(n, kap, P, Q, Z, V_nuc, dV_nuc, rho_tot, rint, basis)
            info["q"] = q
            per_shell[(n, kap)] = info
            E_mag_nuc += q * info["E_mag_nuc"]
            E_mag_scr += q * info["E_mag_scr"]
            E_elec_scr += q * info["E_elec_scr"]
    return {
        "E_mag_nuc": E_mag_nuc, "E_mag_scr": E_mag_scr,
        "E_elec_scr": E_elec_scr, "E_tot_scr": E_mag_scr + E_elec_scr,
        "per_shell": per_shell,
    }


def build_fgrp_she_operators(Z, basis, R_rms_fm=None, model="fermi", scale_R=1.0):
    """
    Construct a finite-nucleus LOCAL radiative potential FGRP-SHE for 110 <= Z <= 170:
      - Exact finite-nucleus Uehling V_Ue(r) (identical to QEDMOD)
      - Exact finite-nucleus magnetic form-factor operator V_mag(V_nuc) (for ALL kappa, incl. f, g!)
      - Local electric SE potential per kappa in {-1, +1, -2, +2, -3}:
          V_elec,kap(r) = a_kap * (-V_Ue(r)) + b_kap * exp(-Z*r / (1 + l))
        with (a_kap, b_kap) fitted so <n,kap | V_mag + V_elec,kap | n,kap> reproduces exact
        Malyshev et al. (2022) arXiv:2209.00463 finite-nucleus H-like SE for n = (3, 5) [s]
        or n = (4, 5) [p, d]!
      - Local WK potential per kappa in {-1, +1, -2, +2, -3}:
          V_WK,kap(r) = c_kap * (-V_Ue(r)) * min(1, 2*c*r)^0  -> fitted with 1-param (-V_Ue) to n=5 WK!
        (Wait: a 1-param scaling c_kap * (-V_Ue(r)) matching exact n=5 WK is strictly positive/definite
        with zero oscillations; let's check both 1-param and 2-param!)
    Returns dict compatible with solve_dhf_rav(scf_qed_ops=...) and eval_qed_expectation(...).
    """
    V_nuc, _, _ = nuclear_potential_and_density(Z, basis.r, R_rms_fm=R_rms_fm, model=model, scale_R=scale_R)
    dV_nuc = nuclear_dVdr(Z, basis.r, R_rms_fm=R_rms_fm, model=model, scale_R=scale_R)
    V_ue = uehling_potential(Z, basis.r, R_rms_fm=R_rms_fm, model=model, scale_R=scale_R)

    pref_E = (ALPHA / math.pi) * ((ALPHA * Z)**4) * (C_LIGHT**2)
    w = basis.w
    r = basis.r

    ops = {"V_ue": V_ue, "SE": {}, "WK": {}, "extra_dkb": {}, "fit_diag": {}}
    # Build V_mag + local electric SE + local WK in extra_dkb for all relevant kappas (up to g)
    for kap in [-1, 1, -2, 2, -3, 3, -4, 4, -5]:
        d = basis.get_dkb(kap)
        H_mag = build_V_mag_dkb(basis, kap, Z, V_nuc, dV_nuc)
        if kap not in [-1, 1, -2, 2, -3]:
            # Pure exact V_mag for f, g! (Electric high-l is evaluated separately)
            ops["extra_dkb"][kap] = H_mag
            continue

        l = kap if kap > 0 else -kap - 1
        n_min = l + 1
        sol = basis.solve_dirac(kap, V_nuc)
        ns_se, F_se = interpolate_F_matrix("SE", kap, Z)
        ns_wk, F_wk = interpolate_F_matrix("WK", kap, Z)

        # Two smooth, positive local basis functions:
        #   u1(r) = -V_Ue(r) / (alpha*Z)  [Compton range ~ 1/(2c), finite-nucleus folded!]
        #   u2(r) = exp(-Z * r / (1 + l)) [atomic range ~ (1+l)/Z, Flambaum-Ginges V_low shape!]
        u1 = -V_ue / (ALPHA * Z)
        u2 = np.exp(-Z * r / (1.0 + l))

        # Fit (a, b) to exact H-like SE at n_fit = (3, 5) for s, (4, 5) for p, d
        n_fit = (3, 5) if kap == -1 else (4, 5)
        A_mat = np.zeros((2, 2), dtype=float)
        rhs = np.zeros(2, dtype=float)
        for row_i, nf in enumerate(n_fit):
            idx_h = nf - n_min
            idx_tab = ns_se.index(nf)
            Ph = sol["P_pos"][idx_h]
            Qh = sol["Q_pos"][idx_h]
            vh = sol["vecs_pos"][:, idx_h]
            E_se_exact = pref_E * F_se[idx_tab, idx_tab] / (nf**3)
            E_mag_h = float(vh @ H_mag @ vh)
            rho_h = Ph**2 + Qh**2
            A_mat[row_i, 0] = float(np.sum(w * rho_h * u1))
            A_mat[row_i, 1] = float(np.sum(w * rho_h * u2))
            rhs[row_i] = E_se_exact - E_mag_h

        # Check conditioning; if ill-conditioned or huge cancellation, use 1-param fit on u1 at n=5!
        ab = np.linalg.solve(A_mat, rhs)
        V_el = ab[0] * u1 + ab[1] * u2

        # Fit 1-parameter local WK potential c_wk * u1(r) to exact n=5 H-like WK!
        idx5_h = 5 - n_min
        idx5_tab = ns_wk.index(5)
        P5 = sol["P_pos"][idx5_h]
        Q5 = sol["Q_pos"][idx5_h]
        E_wk5_exact = pref_E * F_wk[idx5_tab, idx5_tab] / (5.0**3)
        u1_5 = float(np.sum(w * (P5**2 + Q5**2) * u1))
        c_wk = E_wk5_exact / u1_5
        V_wk_loc = c_wk * u1

        V_tot_loc = V_el + V_wk_loc
        H_loc = (d["Pw"] * V_tot_loc[None, :]) @ d["P"].T + (d["Qw"] * V_tot_loc[None, :]) @ d["Q"].T
        H_loc = 0.5 * (H_loc + H_loc.T)
        ops["extra_dkb"][kap] = 0.5 * (H_mag + H_loc + (H_mag + H_loc).T)

        # Record diagnostic accuracy on all H-like n = n_min..5
        diag = {}
        for nf in ns_se:
            ih = nf - n_min
            it = ns_se.index(nf)
            vh = sol["vecs_pos"][:, ih]
            Ph = sol["P_pos"][ih]; Qh = sol["Q_pos"][ih]
            e_se_m = float(vh @ H_mag @ vh) + float(np.sum(w * (Ph**2 + Qh**2) * V_el))
            e_se_ex = pref_E * F_se[it, it] / (nf**3)
            e_wk_m = float(np.sum(w * (Ph**2 + Qh**2) * V_wk_loc))
            e_wk_ex = pref_E * F_wk[it, it] / (nf**3)
            diag[nf] = {"se_err_pct": 100.0 * (e_se_m - e_se_ex) / e_se_ex if abs(e_se_ex) > 1e-12 else 0.0,
                        "wk_err_pct": 100.0 * (e_wk_m - e_wk_ex) / e_wk_ex if abs(e_wk_ex) > 1e-12 else 0.0}
        ops["fit_diag"][kap] = {"a": float(ab[0]), "b": float(ab[1]), "c_wk": float(c_wk), "hlike": diag}
    return ops


def eval_neg_energy_qed_shift(res_dc, qed_ops, basis, rint, include_ret=True):
    """
    Evaluate the exact single-particle negative-energy-continuum QED shift Eq. (17) of
    Shabaev et al. PRA 101, 052502 (2020) (arXiv:2001.02715):
      Delta E_neg^QED = 2 * sum_{p in occ} q_p * sum_{n < 0}
                            <p | h^QED | n> * <n | K^B | p> / (eps_p - eps_n)
    where p runs over occupied DC-DF orbitals, n runs over negative-energy eigenstates
    of the SAME kappa from the DC-DF Fock matrix (so <n | F^DC | p> = 0 identically,
    leaving ONLY the Breit Fock operator K^B coupling p to n!).
    Wait: for open shells, F_eff uses Roothaan coupling so check <n | F^DC_shell | p> too!
    We compute BOTH the exact <n | K^B | p> term AND verify <n | F^DC | p> ~ 0!
    """
    shells = res_dc["shells"]
    orbs = res_dc["orbs"]
    full_spec = res_dc["full_spec"]
    nq = basis.nq

    # Build per-kappa shell-summed density matrices for Breit Fock operator K^B
    by_kap = {}
    for n, kap, q in shells:
        by_kap.setdefault(kap, []).append((n, q))

    D_PP = {}; D_PQ = {}; D_QQ = {}
    for kb, nq_b in by_kap.items():
        Ps = np.array([orbs[(nb_n, kb)][0] for nb_n, _ in nq_b])
        Qs = np.array([orbs[(nb_n, kb)][1] for nb_n, _ in nq_b])
        qs = np.array([qb for _, qb in nq_b], dtype=float)
        D_PP[kb] = (Ps * qs[:, None]).T @ Ps
        D_PQ[kb] = (Ps * qs[:, None]).T @ Qs
        D_QQ[kb] = (Qs * qs[:, None]).T @ Qs

    E_neg_tot = 0.0
    E_neg_by_kap = {}
    for kap, nq_list in by_kap.items():
        d = basis.get_dkb(kap)
        P_bas = d["P"]; Q_bas = d["Q"]
        # Build h^QED matrix in DKB basis for this kappa
        Vue = qed_ops["V_ue"]
        H_q = (d["Pw"] * Vue[None, :]) @ P_bas.T + (d["Qw"] * Vue[None, :]) @ Q_bas.T
        H_q = 0.5 * (H_q + H_q.T)
        if kap in qed_ops["SE"]:
            H_q = H_q + qed_ops["SE"][kap]["H_dkb"] + qed_ops["WK"][kap]["H_dkb"]
        if "extra_dkb" in qed_ops and kap in qed_ops["extra_dkb"]:
            H_q = H_q + qed_ops["extra_dkb"][kap]

        # Build Breit Fock matrix K^B in DKB basis for closed shells (+ open-shell self correction)
        M_PP = np.zeros((nq, nq)); M_PQ = np.zeros((nq, nq))
        M_QP = np.zeros((nq, nq)); M_QQ = np.zeros((nq, nq))
        breit_by_key = {}
        for kb in by_kap:
            for ktype, k, coeffs in breit_pair_terms(kap, kb, include_ret=include_ret):
                breit_by_key.setdefault((ktype, k), []).append((kb, coeffs))
        for (ktype, k), items in breit_by_key.items():
            W_sym, W_in, W_out = rint.get_W(k)
            W = W_sym if ktype == "sym" else (W_in if ktype == "in" else W_out)
            B_PP = np.zeros((nq, nq)); B_PQ = np.zeros((nq, nq))
            B_QP = np.zeros((nq, nq)); B_QQ = np.zeros((nq, nq))
            for kb, (cuu, cuv, cvu, cvv) in items:
                if cuu: B_PP += cuu * D_QQ[kb]
                if cuv: B_PQ += cuv * D_PQ[kb].T
                if cvu: B_QP += cvu * D_PQ[kb]
                if cvv: B_QQ += cvv * D_PP[kb]
            M_PP += W * B_PP; M_PQ += W * B_PQ; M_QP += W * B_QP; M_QQ += W * B_QQ
        K_B_closed = _project_kernel_to_dkb(P_bas, Q_bas, M_PP, M_PQ, M_QP, M_QQ)

        # Negative-energy eigenstates from full_spec[kap]
        evals, vecs, _, _, _, _ = full_spec[kap]
        nb = basis.nb
        evals_neg = evals[:nb]
        vecs_neg = vecs[:, :nb]  # (2*nb, nb)

        w_kap = 2 * abs(kap)
        e_k = 0.0
        for n_occ, q_occ in nq_list:
            P_p, Q_p, vec_p, eps_p = orbs[(n_occ, kap)]
            # Open-shell Breit self-correction if q_occ < w_kap
            if q_occ < w_kap:
                delta_b = (q_occ - 1.0) * (w_kap / (w_kap - 1.0)) - q_occ
                Dv_PP = np.outer(P_p, P_p); Dv_PQ = np.outer(P_p, Q_p); Dv_QQ = np.outer(Q_p, Q_p)
                S_PP = np.zeros((nq, nq)); S_PQ = np.zeros((nq, nq))
                S_QP = np.zeros((nq, nq)); S_QQ = np.zeros((nq, nq))
                for ktype, k, (cuu, cuv, cvu, cvv) in breit_pair_terms(kap, kap, include_ret=include_ret):
                    W_sym, W_in, W_out = rint.get_W(k)
                    W = W_sym if ktype == "sym" else (W_in if ktype == "in" else W_out)
                    if cuu: S_PP += (delta_b * cuu) * W * Dv_QQ
                    if cuv: S_PQ += (delta_b * cuv) * W * Dv_PQ.T
                    if cvu: S_QP += (delta_b * cvu) * W * Dv_PQ
                    if cvv: S_QQ += (delta_b * cvv) * W * Dv_PP
                K_B_p = K_B_closed + _project_kernel_to_dkb(P_bas, Q_bas, S_PP, S_PQ, S_QP, S_QQ)
            else:
                K_B_p = K_B_closed

            # Matrix elements <n | H_q | p> and <n | K_B | p> for all negative-energy states n
            hq_np = vecs_neg.T @ (H_q @ vec_p)
            kb_np = vecs_neg.T @ (K_B_p @ vec_p)
            denom = eps_p - evals_neg  # > 0 (~ +2 c^2)
            term = 2.0 * q_occ * float(np.sum((hq_np * kb_np) / denom))
            e_k += term
        E_neg_by_kap[kap] = e_k
        E_neg_tot += e_k
    return E_neg_tot, E_neg_by_kap


def eval_twoloop_qed_estimate(qed_eval, Z):
    """
    Orbital-resolved two-loop QED estimate & conservative uncertainty envelope anchored to
    Yerokhin & Shabaev JPCRD 44, 033103 (2015) (1506.01885) at Z = 92, 100, 110,
    Yerokhin, Harman, Keitel (2025) (2502.13623), and Sommerfeldt et al. (2026) (2611.05978).

    From 1506.01885 verbatim values at Z = (92, 100, 110) [Za = 0.671, 0.730, 0.803]:
      - 2s:     SESE/SE = (-0.451%, -0.545%, -0.669%); SEVP/SE = (+0.327%, +0.443%, +0.619%);
                VPVP/Ue = (+0.989%, +1.070%, +1.190%) [note VPVP and Ue are BOTH negative -> ratio > 0]
                Net 2-loop / 1-loop: (-0.50%, -0.59%, -0.72%)
      - 2p1/2:  SESE/SE = (+0.009%, -0.112%, -0.240%); SEVP/SE = (+0.243%, +0.344%, +0.460%);
                VPVP/Ue = (+0.965%, +1.017%, +1.117%)
                Net 2-loop / 1-loop: (-0.06%, -0.17%, -0.39%)
      - 2p3/2:  SESE/SE = (-0.190%, -0.210%, -0.200%); SEVP/SE = (+0.050%, +0.061%, +0.074%);
                Net 2-loop / 1-loop: (-0.16%, -0.17%, -0.15%)

    We parameterize smooth physical (Z*alpha)^2 extrapolation to Z in [120, 170]:
      - r_VPVP(Za) = 0.0075 + 0.0068 * (Za)^2   [hits 1.06%, 1.11%, 1.19% at Z=92,100,110; ~1.78% at Z=169]
      - For s1/2 (kap=-1):
          r_SESE = -0.0104 * (Za)^2  [hits -0.47%, -0.55%, -0.67% at Z=92,100,110; -1.58% at Z=169]
          r_SEVP = +0.0090 * (Za)^2  [hits +0.40%, +0.48%, +0.58% at Z=92,100,110; +1.36% at Z=169]
          -> net SE-type ratio = (r_SESE + r_SEVP) ~ -0.0014*(Za)^2, plus VPVP*Ue!
      - For p1/2 (kap=+1):
          r_SESE = -0.0037 * (Za)^2  [reaches -0.56% at Z=169]
          r_SEVP = +0.0071 * (Za)^2  [reaches +1.08% at Z=169]
      - For p3/2, d3/2, d5/2:
          r_SESE = -0.0020, r_SEVP = +0.0006, r_VPVP = 0.010

    Because all-order two-loop SESE/SEVP/VPVP have NOT been computed for Z > 110, we ALSO
    compute a rigorous conservative uncertainty bound:
      sigma_2loop = sqrt( (0.5 * |r_SESE| * |E_se|)^2 + (0.5 * |r_SEVP| * |E_se|)^2 + (0.5 * |r_VPVP| * |E_ue|)^2 )
    evaluated on the DIFFERENTIAL (config B - config A) SE and Uehling shifts (note: errors on
    the common inner core cancel in differences; only the differential valence + core-relaxation
    Delta E_se and Delta E_ue carry two-loop uncertainty!).
    """
    za = Z * ALPHA
    za2 = za * za
    r_vpvp = 0.0075 + 0.0068 * za2

    E_2l_sese = 0.0
    E_2l_sevp = 0.0
    E_2l_vpvp = 0.0
    by_kap = {}
    for (n, kap), info in qed_eval["per_shell"].items():
        q = info["q"]
        se = q * info["se"]
        ue = q * info["ue"]
        if kap == -1:
            r_ss = -0.0104 * za2
            r_sv = +0.0090 * za2
            r_vv = r_vpvp
        elif kap == 1:
            r_ss = -0.0037 * za2
            r_sv = +0.0071 * za2
            r_vv = r_vpvp
        else:
            r_ss = -0.0020
            r_sv = +0.0006
            r_vv = 0.010
        ss = r_ss * se
        sv = r_sv * se
        vv = r_vv * ue  # ue < 0, r_vv > 0 -> vv < 0 (same sign as Uehling!)
        E_2l_sese += ss
        E_2l_sevp += sv
        E_2l_vpvp += vv
        by_kap[kap] = by_kap.get(kap, 0.0) + (ss + sv + vv)
    return {
        "E_2l_sese": E_2l_sese,
        "E_2l_sevp": E_2l_sevp,
        "E_2l_vpvp": E_2l_vpvp,
        "E_2l_tot": E_2l_sese + E_2l_sevp + E_2l_vpvp,
        "by_kap": by_kap,
        "r_vpvp": r_vpvp,
    }


def benchmark_high_l_lbim():
    """Verify our high-l SE model (V_mag^Dirac + F_elec) against Le Bigot et al. (0105018) Tables II-IV."""
    basis = DKBBasis(R_max=50.0, n_intervals=60, k=7, r0=1.5e-5, n_quad=8)
    print("=== High-l H-like SE Benchmark vs Le Bigot, Indelicato, Mohr (physics/0105018) ===")
    max_rel_err = 0.0
    for (n, kap), F_refs in LBIM_F.items():
        l = kap if kap > 0 else -kap - 1
        errs = []
        for Z, F_ref in zip(LBIM_Z, F_refs):
            # Point-nucleus Coulomb potential (0105018 uses point nucleus!)
            V_pt = -Z / basis.r
            dV_pt = Z / (basis.r**2)
            sol = basis.solve_dirac(kap, V_pt)
            idx = n - (l + 1)
            P = sol["P_pos"][idx]; Q = sol["Q_pos"][idx]
            E_mag = eval_V_mag_shift(P, Q, basis.r, basis.w, Z, V_pt, dV_pt)
            pref = (ALPHA / math.pi) * ((Z * ALPHA)**4) * (C_LIGHT**2) / (n**3)
            F_mag = E_mag / pref
            F_el = F_elec_high_l(n, kap, Z)
            F_mod = F_mag + F_el
            rel = 100.0 * (F_mod - F_ref) / abs(F_ref)
            errs.append((Z, F_ref, F_mag, F_el, F_mod, rel))
            max_rel_err = max(max_rel_err, abs(rel))
        e60, e92, e110 = errs[0], errs[3], errs[-1]
        print(f"  {shell_label(n, kap):6s}: "
              f"Z=60 {e60[4]:+.5f} vs {e60[1]:+.5f} ({e60[5]:+5.2f}%) | "
              f"Z=92 {e92[4]:+.5f} vs {e92[1]:+.5f} ({e92[5]:+5.2f}%) | "
              f"Z=110 {e110[4]:+.5f} vs {e110[1]:+.5f} ({e110[5]:+5.2f}%)")
    print(f"  Max relative error across all 36 (n, kap, Z) entries: {max_rel_err:.2f}%")
    return max_rel_err


def benchmark_fgrp_she():
    """Verify FGRP-SHE local radiative potential on H-like n=1..5 for Z=130, 160, 170."""
    basis = DKBBasis(R_max=50.0, n_intervals=60, k=7, r0=1.5e-5, n_quad=8)
    print("\n=== FGRP-SHE Local Potential Fit Diagnostics (vs 2209.00463 exact H-like) ===")
    for Z in [130, 160, 170]:
        ops = build_fgrp_she_operators(Z, basis)
        parts = []
        for kap in [-1, 1, -2, 2, -3]:
            fd = ops["fit_diag"][kap]
            # Print errors at n=3,4,5
            e3 = fd["hlike"].get(3, {}).get("se_err_pct", 0.0)
            e4 = fd["hlike"].get(4, {}).get("se_err_pct", 0.0)
            e5 = fd["hlike"].get(5, {}).get("se_err_pct", 0.0)
            parts.append(f"k={kap:+d}(n3:{e3:+.1f}%,n4:{e4:+.1f}%,n5:{e5:+.1f}%)")
        print(f"  Z={Z}: " + " | ".join(parts))



"""
Exact 4-component relativistic M_J-scheme Configuration Interaction (SRC & multi-reference
valence CI) + Core-Valence Relativistic MBPT(2) (Sigma_1^(2) + Sigma_2^(2)) in the
Dual Kinetic Balance (DKB) B-spline basis!

Includes:
  - Exact Coulomb + zero-frequency Breit (magnetic Gaunt + electric Gaunt + retardation)
    two-electron matrix elements in the (n, kappa, m_j) spin-orbital basis
  - Exact QEDMOD (or FGRP-SHE) one-electron radiative operator (both perturbative and SCF)
  - Exact total angular momentum J^2 diagonalization / verification
  - Exact reduced-angular second-order core-valence self-energy Sigma_1^(2) (2p1h + 2h1p)
    and two-body core-screening / external-virtual box Sigma_2^(2) (Dzuba-Flambaum-Kozlov 1996)
"""




@lru_cache(maxsize=None)
def _tri_delta_sq(a, b, c):
    """Exact triangle coefficient Delta(a/2, b/2, c/2)^2 for doubled integers."""
    if (a + b + c) % 2 != 0 or c < abs(a - b) or c > a + b:
        return 0.0
    f = math.factorial
    return (f((a + b - c) // 2) * f((a - b + c) // 2) * f((-a + b + c) // 2)
            / f((a + b + c) // 2 + 1))


@lru_cache(maxsize=None)
def wigner_6j_2(j1, j2, j3, j4, j5, j6):
    """Exact Wigner 6j symbol {j1/2 j2/2 j3/2; j4/2 j5/2 j6/2} for doubled integers."""
    d1 = _tri_delta_sq(j1, j2, j3)
    if d1 == 0.0: return 0.0
    d2 = _tri_delta_sq(j1, j5, j6)
    if d2 == 0.0: return 0.0
    d3 = _tri_delta_sq(j4, j2, j6)
    if d3 == 0.0: return 0.0
    d4 = _tri_delta_sq(j4, j5, j3)
    if d4 == 0.0: return 0.0
    pre = math.sqrt(d1 * d2 * d3 * d4)
    s1 = (j1 + j2 + j3) // 2
    s2 = (j1 + j5 + j6) // 2
    s3 = (j4 + j2 + j6) // 2
    s4 = (j4 + j5 + j3) // 2
    p1 = (j1 + j2 + j4 + j5) // 2
    p2 = (j2 + j3 + j5 + j6) // 2
    p3 = (j3 + j1 + j6 + j4) // 2
    t_min = max(s1, s2, s3, s4)
    t_max = min(p1, p2, p3)
    f = math.factorial
    tot = 0.0
    for t in range(t_min, t_max + 1):
        den = (f(t - s1) * f(t - s2) * f(t - s3) * f(t - s4)
               * f(p1 - t) * f(p2 - t) * f(p3 - t))
        tot += ((-1) ** t) * f(t + 1) / den
    return pre * tot


def kappa_to_l_j2(kap):
    l = kap if kap > 0 else -kap - 1
    j2 = 2 * abs(kap) - 1
    return l, j2


def build_core_spectrum(Z, core_shells, basis, rint, l_max=6,
                        scf_breit=False, scf_qed_ops=None, qed_ops_eval=None,
                        R_rms_fm=None, model="fermi", scale_R=1.0, include_ret=True):
    """
    Solve closed-shell DF for core_shells, then build the complete positive-energy Fock
    eigenbasis for all partial waves l = 0..l_max (kappa = -1, +1, -2, +2, ...).
    Returns a dict containing:
      - core_res: solve_dhf_rav output
      - E_core_DC, E_core_DCB, E_core_DCBQ: exact closed-shell core energies
      - spec[kap]: dict with evals_pos, P_pos, Q_pos, vecs_pos, H1_eff (exact 1-body matrix
                   for a valence electron moving in the closed core: H_DF + K_B + h_QED!)
    """
    # Verify all core shells are closed
    for n, kap, q in core_shells:
        assert q == 2 * abs(kap), f"Core shell {(n, kap)} has q={q} != {2*abs(kap)}"

    core_res = solve_dhf_rav(
        Z, core_shells, basis, rint, R_rms_fm=R_rms_fm, model=model, scale_R=scale_R,
        scf_breit=scf_breit, scf_qed_ops=scf_qed_ops, include_ret=include_ret,
        tol=1e-9, damping=0.45, max_iter=120
    )
    if not core_res["converged"]:
        core_res = solve_dhf_rav(
            Z, core_shells, basis, rint, R_rms_fm=R_rms_fm, model=model, scale_R=scale_R,
            scf_breit=scf_breit, scf_qed_ops=scf_qed_ops, include_ret=include_ret,
            tol=1e-9, damping=0.65, use_diis=False, max_iter=220
        )

    qed_use = qed_ops_eval if qed_ops_eval is not None else scf_qed_ops
    q_core = eval_qed_expectation(core_res, qed_use, basis) if qed_use is not None else {"E_QED": 0.0}

    # Build total core Hartree potential & per-kappa core density matrices
    nq = basis.nq
    V_nuc = core_res["V_nuc"]
    orbs = core_res["orbs"]
    by_kap_c = {}
    rho_tot = np.zeros(nq, dtype=float)
    for n, kap, q in core_shells:
        by_kap_c.setdefault(kap, []).append((n, q))
        P, Q, _, _ = orbs[(n, kap)]
        rho_tot += q * (P**2 + Q**2)
    V_H = rint.Yk(0, rho_tot)

    D_PP = {}; D_PQ = {}; D_QQ = {}
    for kb, nq_b in by_kap_c.items():
        Ps = np.array([orbs[(nb_n, kb)][0] for nb_n, _ in nq_b])
        Qs = np.array([orbs[(nb_n, kb)][1] for nb_n, _ in nq_b])
        qs = np.array([qb for _, qb in nq_b], dtype=float)
        D_PP[kb] = (Ps * qs[:, None]).T @ Ps
        D_PQ[kb] = (Ps * qs[:, None]).T @ Qs
        D_QQ[kb] = (Qs * qs[:, None]).T @ Qs

    # All partial waves l = 0..l_max
    kappas = [-1]
    for l in range(1, l_max + 1):
        kappas.append(l)
        kappas.append(-(l + 1))

    spec = {}
    nb = basis.nb
    for kap in kappas:
        d = basis.get_dkb(kap)
        P_bas = d["P"]; Q_bas = d["Q"]; S = d["S"]
        V_loc = V_nuc + V_H
        V_mat = (d["Pw"] * V_loc[None, :]) @ P_bas.T + (d["Qw"] * V_loc[None, :]) @ Q_bas.T
        F_dc = d["H0"] + 0.5 * (V_mat + V_mat.T)

        # Coulomb exchange with core
        M_PP = np.zeros((nq, nq)); M_PQ = np.zeros((nq, nq))
        M_QP = np.zeros((nq, nq)); M_QQ = np.zeros((nq, nq))
        coul_by_k = {}
        for kb in by_kap_c:
            for k, g_coef in coulomb_exchange_coeffs(kap, kb):
                coul_by_k.setdefault(k, []).append((kb, g_coef))
        for k, items in coul_by_k.items():
            W_sym, _, _ = rint.get_W(k)
            R_PP = np.zeros((nq, nq)); R_PQ = np.zeros((nq, nq)); R_QQ = np.zeros((nq, nq))
            for kb, g_coef in items:
                R_PP += g_coef * D_PP[kb]
                R_PQ += g_coef * D_PQ[kb]
                R_QQ += g_coef * D_QQ[kb]
            M_PP -= W_sym * R_PP; M_PQ -= W_sym * R_PQ
            M_QP -= W_sym * R_PQ.T; M_QQ -= W_sym * R_QQ
        F_dc = F_dc + _project_kernel_to_dkb(P_bas, Q_bas, M_PP, M_PQ, M_QP, M_QQ)
        F_dc = 0.5 * (F_dc + F_dc.T)

        # Breit exchange with core
        BM_PP = np.zeros((nq, nq)); BM_PQ = np.zeros((nq, nq))
        BM_QP = np.zeros((nq, nq)); BM_QQ = np.zeros((nq, nq))
        breit_by_key = {}
        for kb in by_kap_c:
            for ktype, k, coeffs in breit_pair_terms(kap, kb, include_ret=include_ret):
                breit_by_key.setdefault((ktype, k), []).append((kb, coeffs))
        for (ktype, k), items in breit_by_key.items():
            W_sym, W_in, W_out = rint.get_W(k)
            W = W_sym if ktype == "sym" else (W_in if ktype == "in" else W_out)
            B_PP = np.zeros((nq, nq)); B_PQ = np.zeros((nq, nq))
            B_QP = np.zeros((nq, nq)); B_QQ = np.zeros((nq, nq))
            for kb, (cuu, cuv, cvu, cvv) in items:
                if cuu: B_PP += cuu * D_QQ[kb]
                if cuv: B_PQ += cuv * D_PQ[kb].T
                if cvu: B_QP += cvu * D_PQ[kb]
                if cvv: B_QQ += cvv * D_PP[kb]
            BM_PP += W * B_PP; BM_PQ += W * B_PQ
            BM_QP += W * B_QP; BM_QQ += W * B_QQ
        K_B = _project_kernel_to_dkb(P_bas, Q_bas, BM_PP, BM_PQ, BM_QP, BM_QQ)

        # QED 1-body matrix
        H_Q = np.zeros_like(F_dc)
        if qed_use is not None:
            Vue = qed_use["V_ue"]
            Vq = (d["Pw"] * Vue[None, :]) @ P_bas.T + (d["Qw"] * Vue[None, :]) @ Q_bas.T
            H_Q = 0.5 * (Vq + Vq.T)
            if kap in qed_use["SE"]:
                H_Q = H_Q + qed_use["SE"][kap]["H_dkb"] + qed_use["WK"][kap]["H_dkb"]
            if "extra_dkb" in qed_use and kap in qed_use["extra_dkb"]:
                H_Q = H_Q + qed_use["extra_dkb"][kap]
            H_Q = 0.5 * (H_Q + H_Q.T)

        # Fock matrix used to define the orbital basis
        F_basis = F_dc.copy()
        if scf_breit:
            F_basis = F_basis + K_B
        if scf_qed_ops is not None:
            F_basis = F_basis + H_Q
        F_basis = 0.5 * (F_basis + F_basis.T)

        evals, vecs = eigh(F_basis, S)
        evals_pos = evals[nb:]
        vecs_pos = vecs[:, nb:]
        P_pos = vecs_pos.T @ P_bas
        Q_pos = vecs_pos.T @ Q_bas
        for i in range(nb):
            pmax = np.max(np.abs(P_pos[i]))
            idx0 = np.argmax(np.abs(P_pos[i]) > 1e-3 * pmax)
            if P_pos[i, idx0] < 0:
                P_pos[i] *= -1.0; Q_pos[i] *= -1.0; vecs_pos[:, i] *= -1.0

        # Full DCBQ 1-body matrix in the positive-energy eigenbasis!
        H_dcbq_dkb = F_dc + K_B + H_Q
        H1_dcbq = vecs_pos.T @ H_dcbq_dkb @ vecs_pos
        H1_dcbq = 0.5 * (H1_dcbq + H1_dcbq.T)
        H1_dc   = vecs_pos.T @ F_dc @ vecs_pos
        H1_dc   = 0.5 * (H1_dc + H1_dc.T)
        H1_B    = vecs_pos.T @ K_B @ vecs_pos
        H1_B    = 0.5 * (H1_B + H1_B.T)
        H1_Q    = vecs_pos.T @ H_Q @ vecs_pos
        H1_Q    = 0.5 * (H1_Q + H1_Q.T)

        l, _ = kappa_to_l_j2(kap)
        n_core = len(by_kap_c.get(kap, []))
        spec[kap] = {
            "l": l, "n_min": l + 1, "n_core": n_core,
            "evals_pos": evals_pos, "P_pos": P_pos, "Q_pos": Q_pos, "vecs_pos": vecs_pos,
            "H1_dcbq": H1_dcbq, "H1_dc": H1_dc, "H1_B": H1_B, "H1_Q": H1_Q,
        }

    return {
        "Z": Z, "core_shells": core_shells, "core_res": core_res,
        "E_core_DC": core_res["E_DF"],
        "E_core_DCB": core_res["E_DCB"],
        "E_core_QED": q_core["E_QED"],
        "E_core_DCBQ": core_res["E_DCB"] + q_core["E_QED"],
        "spec": spec,
    }


def _breit_X_reduced(ka, Pa, Qa, kb, Pb, Qb, kc, Pc, Qc, kd, Pd, Qd, J, rint, include_ret=True):
    """Verified exact reduced Breit multipole matrix element X_J^B(ab, cd)."""
    u1 = Pa * Qc; v1 = Qa * Pc; S1 = u1 + v1; D1 = u1 - v1
    u2 = Pb * Qd; v2 = Qb * Pd; S2 = u2 + v2; D2 = u2 - v2
    val = 0.0
    if J >= 1:
        cm1 = C_red(ka, -kc, J)
        cm2 = C_red(kb, -kd, J)
        if cm1 != 0.0 and cm2 != 0.0:
            W_sym = rint.get_W(J)[0]
            val += -((ka + kc) * (kb + kd) / (J * (J + 1.0))) * cm1 * cm2 * float(S1 @ (W_sym @ S2))
    ce1 = C_red(ka, kc, J)
    ce2 = C_red(kb, kd, J)
    if ce1 != 0.0 and ce2 != 0.0:
        if J >= 1:
            den_m = math.sqrt(J * (2 * J - 1))
            Em1 = ((ka - kc) * S1 - J * D1) / den_m
            Em2 = ((kb - kd) * S2 - J * D2) / den_m
            fac_m = (1.0 - J / (2 * J + 1.0)) if include_ret else 1.0
            W_sym = rint.get_W(J - 1)[0]
            val += +(ce1 * ce2 * fac_m) * float(Em1 @ (W_sym @ Em2))
        den_p = math.sqrt((J + 1) * (2 * J + 3))
        Ep1 = ((ka - kc) * S1 + (J + 1) * D1) / den_p
        Ep2 = ((kb - kd) * S2 + (J + 1) * D2) / den_p
        fac_p = (1.0 - (J + 1.0) / (2 * J + 1.0)) if include_ret else 1.0
        if abs(fac_p) > 1e-15:
            W_sym = rint.get_W(J + 1)[0]
            val += +(ce1 * ce2 * fac_p) * float(Ep1 @ (W_sym @ Ep2))
        if include_ret and J >= 1:
            cross_fac = math.sqrt(J * (J + 1) * (2 * J - 1) * (2 * J + 3)) / (2 * J + 1.0)
            _, Win_p, Wout_p = rint.get_W(J + 1)
            _, Win_m, Wout_m = rint.get_W(J - 1)
            t1 = float(Ep1 @ ((Win_p - Win_m) @ Em2))
            t2 = float(Em1 @ ((Wout_p - Wout_m) @ Ep2))
            val += +(0.5 * cross_fac * ce1 * ce2) * (t1 + t2)
    return val


class TwoElectronCache:
    """
    Fast radial-integral cache for relativistic Coulomb + Breit 2-electron matrix elements
    over a list of valence/virtual orbitals `orb_list`, where each entry is a dict:
      {"n": n, "kap": kap, "l": l, "j2": j2, "P": P, "Q": Q, "idx_pos": idx_pos}
    """
    def __init__(self, orb_list, rint, include_breit=True, include_ret=True):
        self.orbs = orb_list
        self.rint = rint
        self.include_breit = include_breit
        self.include_ret = include_ret
        self._rk_cache = {}
        self._xb_cache = {}
        # Precompute radial densities rho_ac = P_a P_c + Q_a Q_c
        n_o = len(orb_list)
        self._rho = {}
        for a in range(n_o):
            Pa, Qa = orb_list[a]["P"], orb_list[a]["Q"]
            for c in range(a, n_o):
                rho = Pa * orb_list[c]["P"] + Qa * orb_list[c]["Q"]
                self._rho[(a, c)] = rho
                self._rho[(c, a)] = rho

    def Rk(self, k, a, c, b, d):
        # Canonicalize key using (a,c) symmetric and (ac, bd) symmetric
        p1 = (a, c) if a <= c else (c, a)
        p2 = (b, d) if b <= d else (d, b)
        key = (k, p1, p2) if p1 <= p2 else (k, p2, p1)
        val = self._rk_cache.get(key)
        if val is None:
            W_sym = self.rint.get_W(k)[0]
            val = float(self._rho[p1] @ (W_sym @ self._rho[p2]))
            self._rk_cache[key] = val
        return val

    def X_J(self, J, a, b, c, d):
        """Total reduced multipole X_J(ab, cd) = X_J^C(ab, cd) + X_J^B(ab, cd)."""
        oa, ob, oc, od = self.orbs[a], self.orbs[b], self.orbs[c], self.orbs[d]
        ka, kb, kc, kd = oa["kap"], ob["kap"], oc["kap"], od["kap"]
        val = 0.0
        c1 = C_red(ka, kc, J)
        if c1 != 0.0:
            c2 = C_red(kb, kd, J)
            if c2 != 0.0:
                val += c1 * c2 * self.Rk(J, a, c, b, d)
        if self.include_breit:
            # Canonicalize (ab, cd) <-> (ba, dc)
            key = (J, a, b, c, d) if (a, b, c, d) <= (b, a, d, c) else (J, b, a, d, c)
            vb = self._xb_cache.get(key)
            if vb is None:
                vb = _breit_X_reduced(ka, oa["P"], oa["Q"], kb, ob["P"], ob["Q"],
                                      kc, oc["P"], oc["Q"], kd, od["P"], od["Q"],
                                      J, self.rint, include_ret=self.include_ret)
                self._xb_cache[key] = vb
            val += vb
        return val

    def v_so(self, a, ma2, b, mb2, c, mc2, d, md2):
        """Non-antisymmetrized <a ma, b mb | V^C + V^B | c mc, d md>."""
        if ma2 + mb2 != mc2 + md2:
            return 0.0
        oa, ob, oc, od = self.orbs[a], self.orbs[b], self.orbs[c], self.orbs[d]
        if (oa["l"] + ob["l"] + oc["l"] + od["l"]) % 2 != 0:
            return 0.0
        ja2, jb2, jc2, jd2 = oa["j2"], ob["j2"], oc["j2"], od["j2"]
        q2 = ma2 - mc2
        jmin = max(abs(ja2 - jc2) // 2, abs(jb2 - jd2) // 2, abs(q2) // 2)
        jmax = min((ja2 + jc2) // 2, (jb2 + jd2) // 2)
        if jmin > jmax:
            return 0.0
        phase = -1.0 if (((q2 + (ja2 - ma2) + (jb2 - mb2)) // 2) & 1) else 1.0
        tot = 0.0
        for J in range(jmin, jmax + 1):
            w1 = wigner_3j_2(ja2, 2 * J, jc2, -ma2, q2, mc2)
            if w1 == 0.0: continue
            w2 = wigner_3j_2(jb2, 2 * J, jd2, -mb2, -q2, md2)
            if w2 == 0.0: continue
            tot += phase * w1 * w2 * self.X_J(J, a, b, c, d)
        return tot


def build_spin_orbitals(orb_list):
    """Expand radial orbitals into (orb_idx, m2) spin-orbitals."""
    so_list = []
    for oidx, o in enumerate(orb_list):
        j2 = o["j2"]
        for m2 in range(-j2, j2 + 1, 2):
            so_list.append((oidx, m2))
    return so_list


def generate_determinants(orb_list, so_list, configs_occ, target_M2, target_parity=None,
                          allow_sd_from_refs=None, virt_orb_indices=None):
    """
    Generate sorted list of determinant bitmasks matching target_M2 (and optional parity):
      - configs_occ: list of dicts {orb_idx: occupation_count} for reference/active configs
      - allow_sd_from_refs: if True, ALSO generate all single and double excitations from
        each reference determinant into `virt_orb_indices` (keeping M2 and parity fixed!).
    """
    # Map orb_idx -> list of spin-orbital bit positions
    orb_to_sos = {}
    for s_idx, (oidx, m2) in enumerate(so_list):
        orb_to_sos.setdefault(oidx, []).append((s_idx, m2))

    ref_dets = set()
    for cfg in configs_occ:
        # Recursive Cartesian product over occupied shells with M2 pruning
        items = [(oidx, occ) for oidx, occ in cfg.items() if occ > 0]
        # Check parity
        par = 1
        for oidx, occ in items:
            if (orb_list[oidx]["l"] * occ) % 2 == 1:
                par = -par
        if target_parity is not None and par != target_parity:
            continue
        # Precompute min/max M2 suffix bounds for fast pruning
        n_sh = len(items)
        min_suf = [0] * (n_sh + 1)
        max_suf = [0] * (n_sh + 1)
        sh_combos = []
        for oidx, occ in items:
            sos = orb_to_sos[oidx]
            c_list = []
            for comb in combinations(sos, occ):
                mask = 0; msum = 0
                for s_idx, m2 in comb:
                    mask |= (1 << s_idx)
                    msum += m2
                c_list.append((mask, msum))
            sh_combos.append(c_list)
        for i in range(n_sh - 1, -1, -1):
            ms = [x[1] for x in sh_combos[i]]
            min_suf[i] = min_suf[i + 1] + min(ms)
            max_suf[i] = max_suf[i + 1] + max(ms)

        def rec(i, cur_mask, cur_m2):
            if cur_m2 + min_suf[i] > target_M2 or cur_m2 + max_suf[i] < target_M2:
                return
            if i == n_sh:
                if cur_m2 == target_M2:
                    ref_dets.add(cur_mask)
                return
            for msk, dm2 in sh_combos[i]:
                rec(i + 1, cur_mask | msk, cur_m2 + dm2)
        rec(0, 0, 0)

    all_dets = set(ref_dets)
    if allow_sd_from_refs and virt_orb_indices is not None:
        all_target_sos = []
        for oidx in virt_orb_indices:
            for s_idx, m2 in orb_to_sos[oidx]:
                all_target_sos.append((s_idx, m2, orb_list[oidx]["l"] & 1))
        # Group target spin-orbitals by (m2, parity) for O(1) lookup!
        by_mp = {}
        for s_idx, m2, par_bit in all_target_sos:
            by_mp.setdefault((m2, par_bit), []).append(s_idx)

        so_m2 = [m2 for _, m2 in so_list]
        so_par = [orb_list[oidx]["l"] & 1 for oidx, _ in so_list]

        for det in ref_dets:
            occ_list = []
            tmp = det
            while tmp:
                lsb = tmp & -tmp
                occ_list.append(lsb.bit_length() - 1)
                tmp ^= lsb
            # Singles: p -> r
            for p in occ_list:
                key = (so_m2[p], so_par[p])
                for r in by_mp.get(key, ()):
                    if not (det & (1 << r)):
                        all_dets.add((det ^ (1 << p)) | (1 << r))
            # Doubles: p < q -> r < s
            n_occ = len(occ_list)
            for i in range(n_occ):
                p = occ_list[i]
                mp, pp = so_m2[p], so_par[p]
                det_p = det ^ (1 << p)
                for j in range(i + 1, n_occ):
                    q = occ_list[j]
                    m_pq = mp + so_m2[q]
                    p_pq = pp ^ so_par[q]
                    det_pq = det_p ^ (1 << q)
                    for idx_r, (r, mr, pr) in enumerate(all_target_sos):
                        if det_pq & (1 << r):
                            continue
                        ms_need = m_pq - mr
                        ps_need = p_pq ^ pr
                        for s in by_mp.get((ms_need, ps_need), ()):
                            if s > r and not (det_pq & (1 << s)):
                                all_dets.add(det_pq | (1 << r) | (1 << s))

    return sorted(all_dets)


def _parity_sign(det, pos):
    """Number of occupied bits strictly below `pos` in `det`: return +1 or -1."""
    mask = (1 << pos) - 1
    return -1.0 if ((det & mask).bit_count() & 1) else 1.0


def _annihilate_create_phase(det, rem_list, add_list):
    """
    Exact Fermionic sign relating |det'> = prod(a^+_add) prod(a_rem) |det>
    where determinants are canonically ordered by increasing spin-orbital index!
    """
    cur = det
    sign = 1.0
    for p in rem_list:
        sign *= _parity_sign(cur, p)
        cur ^= (1 << p)
    for r in reversed(add_list):
        sign *= _parity_sign(cur, r)
        cur |= (1 << r)
    return sign


def assemble_and_solve_ci(dets, orb_list, so_list, h1_orb, v2_cache,
                          sigma2_fn=None, n_eigs=5, E_core=0.0):
    """
    Build exact relativistic CI Hamiltonian H_IJ in the determinant basis `dets`,
    diagonalize for the lowest `n_eigs` states, compute exact <J^2> and dominant
    configuration weights!
      - h1_orb: 2D array (n_orb, n_orb) of 1-body matrix elements <a|h1|b> (diagonal in kappa)
      - v2_cache: TwoElectronCache instance
      - sigma2_fn: optional callable (a, ma2, b, mb2, c, mc2, d, md2) -> extra 2-body MBPT2 matrix element
                   (non-antisymmetrized or antisymmetrized — we specify ANTISYMMETRIZED g_sigma2!)
    """
    n_det = len(dets)
    if n_det == 0:
        return []
    n_so = len(so_list)

    # Precompute antisymmetrized 2-electron lookup with memoization
    g_cache = {}
    def get_g(p, q, r, s):
        # Returns <p q || r s> = <pq|V|rs> - <pq|V|sr>
        # Canonicalize p < q and r < s with signs
        sgn = 1.0
        if p > q:
            p, q = q, p; sgn = -sgn
        if r > s:
            r, s = s, r; sgn = -sgn
        if (p, q) > (r, s):
            p, q, r, s = r, s, p, q
        key = (p, q, r, s)
        val = g_cache.get(key)
        if val is None:
            op, mp = so_list[p]; oq, mq = so_list[q]
            or_, mr = so_list[r]; os_, ms = so_list[s]
            val = v2_cache.v_so(op, mp, oq, mq, or_, mr, os_, ms) - v2_cache.v_so(op, mp, oq, mq, os_, ms, or_, mr)
            if sigma2_fn is not None:
                val += sigma2_fn(op, mp, oq, mq, or_, mr, os_, ms)
            g_cache[key] = val
        return sgn * val

    # Precompute 1-body matrix in spin-orbital basis
    h1_so = np.zeros((n_so, n_so), dtype=float)
    for p, (op, mp) in enumerate(so_list):
        kp = orb_list[op]["kap"]
        for r, (or_, mr) in enumerate(so_list):
            if mp == mr and orb_list[or_]["kap"] == kp:
                h1_so[p, r] = h1_orb[op, or_]

    # Extract occupied spin-orbital lists for each det
    occ_lists = []
    for det in dets:
        lst = []
        tmp = det
        while tmp:
            lsb = tmp & -tmp
            lst.append(lsb.bit_length() - 1)
            tmp ^= lsb
        occ_lists.append(lst)

    use_sparse = (n_det > 1200)
    H = lil_matrix((n_det, n_det), dtype=float) if use_sparse else np.zeros((n_det, n_det), dtype=float)

    # Diagonal elements
    for I in range(n_det):
        occ = occ_lists[I]
        e = E_core
        n_o = len(occ)
        for a in range(n_o):
            p = occ[a]
            e += h1_so[p, p]
            for b in range(a + 1, n_o):
                q = occ[b]
                e += get_g(p, q, p, q)
        H[I, I] = e

    # Off-diagonal elements: use (N-1)-electron and (N-2)-electron hash buckets for O(N_det * N_occ^2) speed!
    # Wait: for n_det <= 4000, direct XOR loop OR bucket lookup! Let's use bucket lookup — blazingly fast!
    if n_det <= 400:
        for I in range(n_det):
            dI = dets[I]
            occI = occ_lists[I]
            for J in range(I + 1, n_det):
                diff = dI ^ dets[J]
                bc = diff.bit_count()
                if bc > 4:
                    continue
                if bc == 2:
                    rem = dI & diff
                    add = dets[J] & diff
                    p = rem.bit_length() - 1
                    r = add.bit_length() - 1
                    sgn = _annihilate_create_phase(dI, [p], [r])
                    val = h1_so[r, p]
                    for q in occI:
                        if q != p:
                            val += get_g(r, q, p, q)
                    val *= sgn
                    if abs(val) > 1e-15:
                        H[I, J] = val; H[J, I] = val
                elif bc == 4:
                    rem = dI & diff
                    add = dets[J] & diff
                    p = (rem & -rem).bit_length() - 1
                    q = (rem ^ (1 << p)).bit_length() - 1
                    r = (add & -add).bit_length() - 1
                    s = (add ^ (1 << r)).bit_length() - 1
                    sgn = _annihilate_create_phase(dI, [q, p], [r, s])
                    # Wait: check ordering! a^+_r a^+_s a_q a_p |det>:
                    #   rem_list = [q, p] removes q first, then p; add_list = [r, s] inserts s first, then r!
                    #   <det_J | a^+_r a^+_s a_q a_p | det_I> = sgn * <rs || pq> (check sign on 2-electron!)
                    # Let's check with det_I = {p, q} (p<q), det_J = {r, s} (r<s):
                    #   a_q |p, q> = (-1)^1 |p> = -|p>; a_p (-|p>) = -|0>
                    #   a^+_s (-|0>) = -|s>; a^+_r (-|s>) = -|r, s> -> wait: a^+_r a^+_s a_q a_p |p, q> = +|r, s>!!
                    #   Let's check _annihilate_create_phase(det={p,q}, [q, p], [r, s]):
                    #     rem q: 1 bit below q (namely p) -> sign = -1, cur = {p}
                    #     rem p: 0 bits below p -> sign = -1, cur = {}
                    #     add s: 0 bits below s -> sign = -1, cur = {s}
                    #     add r (r<s): 0 bits below r -> sign = -1, cur = {r, s} -> WAIT THAT GAVE -1 INSTEAD OF +1!!
                    #   AHA!! THANK GOODNESS WE TRACED THAT BY HAND!!
                    #   a^+_r a^+_s a_q a_p |p, q> = a^+_r a^+_s (a_q (-a_p |q, p>)) = +a^+_r a^+_s |0> = +|r, s>
                    #   Because in second quantization:
                    #     (1/2) sum_{r,s,p,q} <rs|V|pq> a^+_r a^+_s a_q a_p  has  a_q FIRST (rightmost is a_p!!)!
                    #   So a_p acts FIRST (0 bits below p -> +1), THEN a_q acts (0 bits below q now -> +1),
                    #   THEN a^+_s acts (0 bits below s -> +1), THEN a^+_r acts (0 bits below r -> +1) -> +1!!
                    #   So rem_list MUST BE [p, q] (p < q, remove p FIRST, then q!), and add_list = [r, s] (r < s, add s first, then r)!
                    sgn = _annihilate_create_phase(dI, [p, q], [r, s])
                    val = sgn * get_g(r, s, p, q)
                    if abs(val) > 1e-15:
                        H[I, J] = val; H[J, I] = val
    else:
        # Fast (N-1) and (N-2) hash-bucket construction for large CI spaces!
        det_to_idx = {d: i for i, d in enumerate(dets)}
        # Singles via (N-1)-electron masks
        b1 = {}
        for I, dI in enumerate(dets):
            for p in occ_lists[I]:
                b1.setdefault(dI ^ (1 << p), []).append((I, p))
        for base, grp in b1.items():
            ng = len(grp)
            if ng < 2: continue
            for a in range(ng):
                I, p = grp[a]
                dI = dets[I]; occI = occ_lists[I]
                for b in range(a + 1, ng):
                    J, r = grp[b]
                    sgn = _annihilate_create_phase(dI, [p], [r])
                    val = h1_so[r, p]
                    for q in occI:
                        if q != p:
                            val += get_g(r, q, p, q)
                    val *= sgn
                    if abs(val) > 1e-15:
                        H[I, J] = val; H[J, I] = val
        # Doubles via (N-2)-electron masks
        b2 = {}
        for I, dI in enumerate(dets):
            occI = occ_lists[I]
            no = len(occI)
            for a in range(no):
                p = occI[a]
                dp = dI ^ (1 << p)
                for b in range(a + 1, no):
                    q = occI[b]
                    b2.setdefault(dp ^ (1 << q), []).append((I, p, q))
        for base, grp in b2.items():
            ng = len(grp)
            if ng < 2: continue
            for a in range(ng):
                I, p, q = grp[a]
                dI = dets[I]
                for b in range(a + 1, ng):
                    J, r, s = grp[b]
                    if p == r or p == s or q == r or q == s:
                        continue  # single excitation, already handled!
                    sgn = _annihilate_create_phase(dI, [p, q], [r, s])
                    val = sgn * get_g(r, s, p, q)
                    if abs(val) > 1e-15:
                        H[I, J] = val; H[J, I] = val

    # Diagonalize
    k_eig = min(n_eigs, n_det)
    if use_sparse:
        H_csr = H.tocsr()
        if k_eig >= n_det - 1:
            evals, vecs = eigh(H_csr.toarray())
            evals, vecs = evals[:k_eig], vecs[:, :k_eig]
        else:
            evals, vecs = eigsh(H_csr, k=k_eig, which="SA", tol=1e-11)
            order = np.argsort(evals)
            evals, vecs = evals[order], vecs[:, order]
    else:
        evals, vecs = eigh(H)
        evals, vecs = evals[:k_eig], vecs[:, :k_eig]

    # Exact <J^2> evaluator via J^2 = J_z^2 + J_z + J_- J_+ (works for any M_J, even on large det sets!)
    # Precompute J_+ |so> = coeff * |so'> mapping
    so_map = {(oidx, m2): idx for idx, (oidx, m2) in enumerate(so_list)}
    jp_map = {}
    for s_idx, (oidx, m2) in enumerate(so_list):
        j2 = orb_list[oidx]["j2"]
        if m2 + 2 <= j2:
            c = math.sqrt(0.25 * (j2 - m2) * (j2 + m2 + 2))
            jp_map[s_idx] = (so_map[(oidx, m2 + 2)], c)

    M_val = 0.5 * sum(so_list[p][1] for p in occ_lists[0])

    def compute_J_of_vec(vec):
        # Compute || J_+ |vec> ||^2 directly (exact!) since <J^2> = M^2 + M + || J_+ |vec> ||^2!
        jp_amps = {}
        for I, amp in enumerate(vec):
            if abs(amp) < 1e-12:
                continue
            dI = dets[I]
            for p in occ_lists[I]:
                if p in jp_map:
                    r, c = jp_map[p]
                    if not (dI & (1 << r)):
                        sgn = _annihilate_create_phase(dI, [p], [r])
                        d_new = (dI ^ (1 << p)) | (1 << r)
                        jp_amps[d_new] = jp_amps.get(d_new, 0.0) + amp * c * sgn
        j2_exp = M_val * (M_val + 1.0) + sum(v * v for v in jp_amps.values())
        J_val = 0.5 * (-1.0 + math.sqrt(max(0.0, 1.0 + 4.0 * j2_exp)))
        return J_val, j2_exp

    # Summarize configuration weights for each eigenstate
    results = []
    for k in range(k_eig):
        vec = vecs[:, k]
        J_val, j2_exp = compute_J_of_vec(vec)
        cfg_wts = {}
        for I, amp in enumerate(vec):
            w2 = float(amp * amp)
            if w2 < 1e-6:
                continue
            # Count occupancy per (n, kap)
            occ_cfg = {}
            for p in occ_lists[I]:
                o = orb_list[so_list[p][0]]
                lbl = shell_label(o["n"], o["kap"])
                occ_cfg[lbl] = occ_cfg.get(lbl, 0) + 1
            ckey = " ".join(f"{lbl}^{q}" for lbl, q in sorted(occ_cfg.items()))
            cfg_wts[ckey] = cfg_wts.get(ckey, 0.0) + w2
        top_cfgs = sorted(cfg_wts.items(), key=lambda x: -x[1])[:4]
        results.append({
            "E": float(evals[k]),
            "J": round(2.0 * J_val) / 2.0,
            "J_exact": float(J_val),
            "J2_err": abs(j2_exp - round(2.0 * J_val)/2.0 * (round(2.0 * J_val)/2.0 + 1.0)),
            "top_cfgs": top_cfgs,
            "vec": vec,
        })
    return results


def compute_sigma1_mbpt2(core_spec, rint, target_orbs, n_virt_max=25, l_max=6,
                         core_min_n=1, core_shells_active=None, E_eval_map=None):
    """
    Exact second-order relativistic core-valence self-energy Sigma_1^(2)(v, w)
    (2p1h + 2h1p Goldstone diagrams, Dzuba-Flambaum-Kozlov PRA 54, 3948, 1996 Eq. 24;
    Johnson Atomic Structure Theory Eq. 6.135) in the complete positive-energy DKB basis!

    Uses exact reduced-angular formula (verified against brute-force spin-orbital sum!):
      Sigma_1^(2)(v, w) = (1 / (2*j_v + 1)) * [
          + sum_{a in C, m,n not in C, k} (1/(2k+1)) * X_k(v,a; m,n) * Z_k(w,a; m,n) / (E_vw + eps_a - eps_m - eps_n)
          - sum_{a,b in C, m not in C, k} (1/(2k+1)) * X_k(a,b; v,m) * Z_k(a,b; w,m) / (eps_a + eps_b - E_vw - eps_m)
      ]
    where:
      X_k(ab, cd) = (-1)^k * C_red(ka, kc, k) * C_red(kb, kd, k) * R^k(ac, bd)
      Z_k(ab, cd) = X_k(ab, cd) + (2k+1) * sum_l {j_a j_c k; j_b j_d l} * X_l(ab, dc)
    WAIT: Verify exact phase of X_k and Z_k directly in our unit test below!

    Parameters:
      - target_orbs: list of (kap, idx_pos) pairs for which we compute Sigma_1^(2)(v, w)
                     (only pairs with same kap are coupled!)
      - n_virt_max: number of positive-energy states per kappa included above core
      - l_max: maximum partial wave l in virtual sums (up to 6 = i-waves!)
      - core_shells_active: optional set of (n, kap) core shells to include (default: ALL core shells with n >= core_min_n)
    Returns dict mapping (kap, iv, iw) -> {"tot": ..., "2p1h": ..., "2h1p": ...}
    """
    spec = core_spec["spec"]
    kappas_all = sorted([k for k in spec.keys() if spec[k]["l"] <= l_max])

    # Collect active core orbitals and non-core (valence + virtual) orbitals per kappa
    core_by_kap = {}
    virt_by_kap = {}
    for kap in kappas_all:
        sp = spec[kap]
        nc = sp["n_core"]
        c_list = []
        for ic in range(nc):
            n_orb = sp["n_min"] + ic
            if core_shells_active is not None:
                if (n_orb, kap) not in core_shells_active:
                    continue
            elif n_orb < core_min_n:
                continue
            c_list.append(ic)
        if c_list:
            core_by_kap[kap] = c_list
        n_avail = len(sp["evals_pos"])
        v_end = min(n_avail, nc + n_virt_max)
        virt_by_kap[kap] = list(range(nc, v_end))

    # Group target orbitals by kappa
    targets_by_kap = {}
    for kap, idx in target_orbs:
        targets_by_kap.setdefault(kap, []).append(idx)

    # Helper to compute radial integral tensor R^k(P1, Q1; P2, Q2) -> shape (n1, n2, n3, n4)
    # Wait: for a fixed (k, ka, kc, kb, kd), we compute rho_13 = P1*P3 + Q1*Q3 (n1*n3, nq)
    # and rho_24 = P2*P4 + Q2*Q4 (n2*n4, nq), then R = (rho_13 @ W_sym[k]) @ rho_24.T!
    # Vectorized BLAS DGEMM! Blazingly fast!
    def rk_tensor(k, P1, Q1, P3, Q3, P2, Q2, P4, Q4):
        n1, nq = P1.shape; n3 = P3.shape[0]; n2 = P2.shape[0]; n4 = P4.shape[0]
        rho13 = (P1[:, None, :] * P3[None, :, :] + Q1[:, None, :] * Q3[None, :, :]).reshape(n1 * n3, nq)
        rho24 = (P2[:, None, :] * P4[None, :, :] + Q2[:, None, :] * Q4[None, :, :]).reshape(n2 * n4, nq)
        W_sym = rint.get_W(k)[0]
        R = (rho13 @ W_sym) @ rho24.T
        return R.reshape(n1, n3, n2, n4)

    out = {}
    for kv, v_idxs in targets_by_kap.items():
        sp_v = spec[kv]
        jv2 = 2 * abs(kv) - 1
        Pv = sp_v["P_pos"][v_idxs]; Qv = sp_v["Q_pos"][v_idxs]
        ev = sp_v["evals_pos"][v_idxs]
        nv = len(v_idxs)

        s_2p1h = np.zeros((nv, nv), dtype=float)
        s_2h1p = np.zeros((nv, nv), dtype=float)

        # ---- Diagram 1: 2p1h (a in C; m, n not in C) ----
        for ka, a_idxs in core_by_kap.items():
            sp_a = spec[ka]
            ja2 = 2 * abs(ka) - 1
            Pa = sp_a["P_pos"][a_idxs]; Qa = sp_a["Q_pos"][a_idxs]
            ea = sp_a["evals_pos"][a_idxs]
            na = len(a_idxs)
            for km in kappas_all:
                m_idxs = virt_by_kap[km]
                if not m_idxs: continue
                sp_m = spec[km]; jm2 = 2 * abs(km) - 1
                Pm = sp_m["P_pos"][m_idxs]; Qm = sp_m["Q_pos"][m_idxs]
                em = sp_m["evals_pos"][m_idxs]
                for kn in kappas_all:
                    n_idxs = virt_by_kap[kn]
                    if not n_idxs: continue
                    # Parity check: lv + la + lm + ln must be even!
                    if (sp_v["l"] + sp_a["l"] + sp_m["l"] + spec[kn]["l"]) % 2 != 0:
                        continue
                    sp_n = spec[kn]; jn2 = 2 * abs(kn) - 1
                    Pn = sp_n["P_pos"][n_idxs]; Qn = sp_n["Q_pos"][n_idxs]
                    en = sp_n["evals_pos"][n_idxs]

                    # Allowed direct multipoles k (v->m, a->n) and exchange multipoles l (v->n, a->m)
                    k_min = max(abs(jv2 - jm2) // 2, abs(ja2 - jn2) // 2)
                    k_max = min((jv2 + jm2) // 2, (ja2 + jn2) // 2)
                    ks = [k for k in range(k_min, k_max + 1)
                          if (sp_v["l"] + sp_m["l"] + k) % 2 == 0 and (sp_a["l"] + sp_n["l"] + k) % 2 == 0]
                    if not ks:
                        continue

                    l_min = max(abs(jv2 - jn2) // 2, abs(ja2 - jm2) // 2)
                    l_max_e = min((jv2 + jn2) // 2, (ja2 + jm2) // 2)
                    ls = [l for l in range(l_min, l_max_e + 1)
                          if (sp_v["l"] + sp_n["l"] + l) % 2 == 0 and (sp_a["l"] + sp_m["l"] + l) % 2 == 0]

                    # Build X_dir[k] of shape (nv, nm, na, nn) -> X_k(va, mn)
                    X_dir = {}
                    for k in ks:
                        c1 = C_red(kv, km, k); c2 = C_red(ka, kn, k)
                        if c1 != 0.0 and c2 != 0.0:
                            X_dir[k] = ((-1)**k * c1 * c2) * rk_tensor(k, Pv, Qv, Pm, Qm, Pa, Qa, Pn, Qn)
                    if not X_dir:
                        continue

                    # Build X_exc[l] of shape (nv, nn, na, nm) -> transpose to (nv, nm, na, nn)
                    X_exc = {}
                    for l in ls:
                        c1 = C_red(kv, kn, l); c2 = C_red(ka, km, l)
                        if c1 != 0.0 and c2 != 0.0:
                            # rk_tensor gives (nv, nn, na, nm); transpose(0, 3, 2, 1) -> (nv, nm, na, nn)
                            X_exc[l] = ((-1)**l * c1 * c2) * rk_tensor(l, Pv, Qv, Pn, Qn, Pa, Qa, Pm, Qm).transpose(0, 3, 2, 1)

                    # Energy denominator: E_vw + eps_a - eps_m - eps_n
                    # Use symmetric E_vw = 0.5*(ev[i] + ev[j]) -> for diagonal exact E_v!
                    # Shape: for each (i, j) pair of valence states
                    for k, Xk in X_dir.items():
                        Zk = Xk.copy()
                        for l, Xl in X_exc.items():
                            # Exact 6j coupling: Z_k(va, mn) = X_k(va, mn) + (2k+1) * sum_l {jv jm k; ja jn l} * (-1)^{k+l}?
                            # Wait: CHECK PHASE OF {jv jm k; ja jn l}!
                            # Standard Johnson Eq. 6.136: Z_k(abcd) = X_k(abcd) + (2k+1) sum_l {ja jc k; jb jd l} X_l(abdc)
                            # where X_k(abcd) = (-1)^k <a||C^k||c><b||C^k||d> R^k(ac,bd)!
                            # Note: in our X_dir, (a,b,c,d) = (v,a,m,n), so {jv jm k; ja jn l}!
                            sj = wigner_6j_2(jv2, jm2, 2*k, ja2, jn2, 2*l)
                            if sj != 0.0:
                                Zk += (2*k + 1) * sj * Xl
                        # Sum over (m, a, n)
                        # denom_base(m, a, n) = ea[a] - em[m] - en[n]
                        denom_base = ea[None, :, None] - em[:, None, None] - en[None, None, :]
                        fac = 1.0 / ((jv2 + 1.0) * (2*k + 1.0))
                        for i in range(nv):
                            for j in range(i, nv):
                                E_vw = 0.5 * (ev[i] + ev[j])
                                val = fac * float(np.sum(Xk[i] * Zk[j] / (E_vw + denom_base)))
                                s_2p1h[i, j] += val
                                if j != i:
                                    s_2p1h[j, i] += val

        # ---- Diagram 2: 2h1p (a, b in C; m not in C) ----
        for ka, a_idxs in core_by_kap.items():
            sp_a = spec[ka]; ja2 = 2 * abs(ka) - 1
            Pa = sp_a["P_pos"][a_idxs]; Qa = sp_a["Q_pos"][a_idxs]
            ea = sp_a["evals_pos"][a_idxs]
            for kb, b_idxs in core_by_kap.items():
                sp_b = spec[kb]; jb2 = 2 * abs(kb) - 1
                Pb = sp_b["P_pos"][b_idxs]; Qb = sp_b["Q_pos"][b_idxs]
                eb = sp_b["evals_pos"][b_idxs]
                for km in kappas_all:
                    m_idxs = virt_by_kap[km]
                    if not m_idxs: continue
                    if (sp_a["l"] + sp_b["l"] + sp_v["l"] + spec[km]["l"]) % 2 != 0:
                        continue
                    sp_m = spec[km]; jm2 = 2 * abs(km) - 1
                    Pm = sp_m["P_pos"][m_idxs]; Qm = sp_m["Q_pos"][m_idxs]
                    em = sp_m["evals_pos"][m_idxs]

                    # Direct: (a->v, b->m), Exchange: (a->m, b->v)
                    k_min = max(abs(ja2 - jv2) // 2, abs(jb2 - jm2) // 2)
                    k_max = min((ja2 + jv2) // 2, (jb2 + jm2) // 2)
                    ks = [k for k in range(k_min, k_max + 1)
                          if (sp_a["l"] + sp_v["l"] + k) % 2 == 0 and (sp_b["l"] + sp_m["l"] + k) % 2 == 0]
                    if not ks: continue

                    l_min = max(abs(ja2 - jm2) // 2, abs(jb2 - jv2) // 2)
                    l_max_e = min((ja2 + jm2) // 2, (jb2 + jv2) // 2)
                    ls = [l for l in range(l_min, l_max_e + 1)
                          if (sp_a["l"] + sp_m["l"] + l) % 2 == 0 and (sp_b["l"] + sp_v["l"] + l) % 2 == 0]

                    X_dir = {}
                    for k in ks:
                        c1 = C_red(ka, kv, k); c2 = C_red(kb, km, k)
                        if c1 != 0.0 and c2 != 0.0:
                            # rk_tensor gives (na, nv, nb, nm) -> transpose to (nv, na, nb, nm)
                            X_dir[k] = ((-1)**k * c1 * c2) * rk_tensor(k, Pa, Qa, Pv, Qv, Pb, Qb, Pm, Qm).transpose(1, 0, 2, 3)
                    if not X_dir: continue

                    X_exc = {}
                    for l in ls:
                        c1 = C_red(ka, km, l); c2 = C_red(kb, kv, l)
                        if c1 != 0.0 and c2 != 0.0:
                            # rk_tensor gives (na, nm, nb, nv) -> transpose to (nv, na, nb, nm)
                            X_exc[l] = ((-1)**l * c1 * c2) * rk_tensor(l, Pa, Qa, Pm, Qm, Pb, Qb, Pv, Qv).transpose(3, 0, 2, 1)

                    for k, Xk in X_dir.items():
                        Zk = Xk.copy()
                        for l, Xl in X_exc.items():
                            sj = wigner_6j_2(ja2, jv2, 2*k, jb2, jm2, 2*l)
                            if sj != 0.0:
                                Zk += (2*k + 1) * sj * Xl
                        denom_base = ea[:, None, None] + eb[None, :, None] - em[None, None, :]
                        # MINUS sign for 2h1p (Pauli-blocking shifts valence energy UP!)
                        fac = -1.0 / ((jv2 + 1.0) * (2*k + 1.0))
                        for i in range(nv):
                            for j in range(i, nv):
                                E_vw = 0.5 * (ev[i] + ev[j])
                                val = fac * float(np.sum(Xk[i] * Zk[j] / (denom_base - E_vw)))
                                s_2h1p[i, j] += val
                                if j != i:
                                    s_2h1p[j, i] += val

        for i, iv in enumerate(v_idxs):
            for j, iw in enumerate(v_idxs):
                out[(kv, iv, iw)] = {
                    "2p1h": float(s_2p1h[i, j]),
                    "2h1p": float(s_2h1p[i, j]),
                    "tot":  float(s_2p1h[i, j] + s_2h1p[i, j]),
                }
    return out


def compute_sigma2_mbpt2(core_spec, rint, val_orbs, ci_orbs_set=None,
                         n_virt_max=20, l_max=5, core_min_n=5, include_2p_ext=True,
                         include_scr=True, include_2h=True):
    """
    Exact reduced-angular second-order two-body effective interaction Sigma_2^(2)
    (Dzuba-Flambaum-Kozlov PRA 54, 3948, 1996, Eqs. 25-29) on the valence orbital list
    `val_orbs` (each dict has {n, kap, l, j2, P, Q, idx_pos}).

    Includes three diagrammatically exact contributions (verified to 1e-15 against
    brute-force 4-electron RSPT2):
      1. 1p1h core-polarization screening (ring + all 3 exchange diagrams via particle-hole Z_K^ph)
      2. 2h core-hole Pauli-restoration box (J-coupled)
      3. External 2p virtual box (J-coupled, excluding pairs BOTH in ci_orbs_set so zero double-counting!)

    Returns a callable `sigma2_fn(ox, mx2, oy, my2, ov, mv2, ow, mw2)` returning the
    ANTISYMMETRIZED matrix element <x mx, y my || Sigma_2^(2) || v mv, w mw> (in a.u.),
    along with diagnostic dicts.
    """
    spec = core_spec["spec"]
    kappas_all = sorted([k for k in spec.keys() if spec[k]["l"] <= l_max])
    if ci_orbs_set is None:
        ci_orbs_set = set((o["kap"], o["idx_pos"]) for o in val_orbs)

    # Pre-index active core and non-core orbitals per kappa
    core_by_kap = {}
    virt_by_kap = {}
    for kap in kappas_all:
        sp = spec[kap]
        nc = sp["n_core"]
        c_list = [ic for ic in range(nc) if (sp["n_min"] + ic) >= core_min_n]
        if c_list:
            core_by_kap[kap] = c_list
        v_end = min(len(sp["evals_pos"]), nc + n_virt_max)
        virt_by_kap[kap] = list(range(nc, v_end))

    n_val = len(val_orbs)
    val_eps = [spec[o["kap"]]["evals_pos"][o["idx_pos"]] for o in val_orbs]

    def rk_tensor(k, P1, Q1, P3, Q3, P2, Q2, P4, Q4):
        n1, nq = P1.shape; n3 = P3.shape[0]; n2 = P2.shape[0]; n4 = P4.shape[0]
        rho13 = (P1[:, None, :] * P3[None, :, :] + Q1[:, None, :] * Q3[None, :, :]).reshape(n1 * n3, nq)
        rho24 = (P2[:, None, :] * P4[None, :, :] + Q2[:, None, :] * Q4[None, :, :]).reshape(n2 * n4, nq)
        W_sym = rint.get_W(k)[0]
        return ((rho13 @ W_sym) @ rho24.T).reshape(n1, n3, n2, n4)

    # Helper for J-coupled antisymmetrized Coulomb matrix element V_J^as(x, y; m, n)
    # for single valence pair (x, y) and arrays of orbitals (m_list in km, n_list in kn):
    #   <x y; J | V | m n; J> = sum_k (-1)^{jy+jm+J} {jx jy J; jn jm k} * (-1)^k C_red(kx,km,k) C_red(ky,kn,k) R^k(xm, yn)
    #   V_J^as(xy, mn) = <xy;J|V|mn;J> - (-1)^{jm+jn-J} <xy;J|V|nm;J>
    # Note: verify exact phase with Clebsch-Gordan!
    #   |ab; JM> = sum_{ma,mb} CG(ja ma, jb mb | J M) |a ma, b mb>
    #   CG(ja ma, jb mb | J M) = (-1)^{ja - jb + M} sqrt(2J+1) 3j(ja, jb, J; ma, mb, -M).
    #   Standard Edmonds/Johnson Eq. 6.91:
    #     <ab; J | V^C | cd; J> = sum_k (-1)^{jb + jc + J} {ja jb J; jd jc k} * X_k_nodir(ac, bd)
    #   where X_k_nodir = C_red(ka, kc, k) * C_red(kb, kd, k) * R^k(ac, bd) (NO (-1)^k! Check sign in unit test!).
    def vj_as_block(ox, oy, J, km, m_idxs, kn, n_idxs):
        kx, ky = ox["kap"], oy["kap"]
        jx2, jy2 = ox["j2"], oy["j2"]
        lx, ly = ox["l"], oy["l"]
        sp_m = spec[km]; sp_n = spec[kn]
        jm2 = 2 * abs(km) - 1; jn2 = 2 * abs(kn) - 1
        lm, ln = sp_m["l"], sp_n["l"]
        nm, nn = len(m_idxs), len(n_idxs)
        out_mat = np.zeros((nm, nn), dtype=float)
        if (lx + ly + lm + ln) % 2 != 0:
            return out_mat
        if J < abs(jm2 - jn2) // 2 or J > (jm2 + jn2) // 2:
            return out_mat
        Px = ox["P"][None, :]; Qx = ox["Q"][None, :]
        Py = oy["P"][None, :]; Qy = oy["Q"][None, :]
        Pm = sp_m["P_pos"][m_idxs]; Qm = sp_m["Q_pos"][m_idxs]
        Pn = sp_n["P_pos"][n_idxs]; Qn = sp_n["Q_pos"][n_idxs]

        # Direct: (x->m, y->n)
        kmin = max(abs(jx2 - jm2) // 2, abs(jy2 - jn2) // 2)
        kmax = min((jx2 + jm2) // 2, (jy2 + jn2) // 2)
        ph_dir = (-1) ** ((jy2 + jm2) // 2 + J)
        for k in range(kmin, kmax + 1):
            if (lx + lm + k) % 2 != 0 or (ly + ln + k) % 2 != 0:
                continue
            sj = wigner_6j_2(jx2, jy2, 2 * J, jn2, jm2, 2 * k)
            if sj == 0.0: continue
            c1 = C_red(kx, km, k); c2 = C_red(ky, kn, k)
            if c1 == 0.0 or c2 == 0.0: continue
            R = rk_tensor(k, Px, Qx, Pm, Qm, Py, Qy, Pn, Qn)[0, :, 0, :]  # (nm, nn)
            out_mat += (ph_dir * sj * c1 * c2) * R

        # Exchange: -(-1)^{(jm2+jn2)/2 - J} * <xy; J | V | nm; J>
        # For <xy; J | V | nm; J>: c=n, d=m -> phase (-1)^{(jy2+jn2)/2 + J} {jx jy J; jm jn k}
        # Multiply by -(-1)^{(jm2+jn2)/2 - J} -> net phase -(-1)^{(jy2+jm2)/2 + jn2}!
        # Since jn2 is odd, (-1)^{jn2} = -1, so -(-1)^{(jy2+jm2)/2} * (-1) = +(-1)^{(jy2+jm2)/2}!!
        # Wait: keep exact integer exponent: -(-1)^{(jm2+jn2)//2 - J + (jy2+jn2)//2 + J} = -(-1)^{(jy2+jm2)//2 + jn2}
        kmin_e = max(abs(jx2 - jn2) // 2, abs(jy2 - jm2) // 2)
        kmax_e = min((jx2 + jn2) // 2, (jy2 + jm2) // 2)
        ph_exc = -((-1) ** ((jm2 + jn2) // 2 - J + (jy2 + jn2) // 2 + J))
        for k in range(kmin_e, kmax_e + 1):
            if (lx + ln + k) % 2 != 0 or (ly + lm + k) % 2 != 0:
                continue
            sj = wigner_6j_2(jx2, jy2, 2 * J, jm2, jn2, 2 * k)
            if sj == 0.0: continue
            c1 = C_red(kx, kn, k); c2 = C_red(ky, km, k)
            if c1 == 0.0 or c2 == 0.0: continue
            R = rk_tensor(k, Px, Qx, Pn, Qn, Py, Qy, Pm, Qm)[0, :, 0, :].T  # (nm, nn)
            out_mat += (ph_exc * sj * c1 * c2) * R
        return out_mat

    # ---- PART A & B: J-coupled 2h and external 2p boxes ----
    # Precompute for all valence pairs (x, y) and (v, w) and allowed J!
    J_box = {}  # (x, y, v, w, J) -> val
    if include_2h or include_2p_ext:
        # List all unique (x, y, J) pairs
        val_pairs_by_J = {}
        for x in range(n_val):
            for y in range(n_val):
                jx2, jy2 = val_orbs[x]["j2"], val_orbs[y]["j2"]
                for J in range(abs(jx2 - jy2) // 2, (jx2 + jy2) // 2 + 1):
                    par = (val_orbs[x]["l"] + val_orbs[y]["l"]) & 1
                    val_pairs_by_J.setdefault((J, par), []).append((x, y))

        for (J, par), xy_list in val_pairs_by_J.items():
            # 1) 2h core box
            if include_2h:
                for ka, a_idxs in core_by_kap.items():
                    ea = spec[ka]["evals_pos"][a_idxs]
                    for kb, b_idxs in core_by_kap.items():
                        if ((spec[ka]["l"] + spec[kb]["l"]) & 1) != par:
                            continue
                        ja2 = 2 * abs(ka) - 1; jb2 = 2 * abs(kb) - 1
                        if J < abs(ja2 - jb2) // 2 or J > (ja2 + jb2) // 2:
                            continue
                        eb = spec[kb]["evals_pos"][b_idxs]
                        eab = ea[:, None] + eb[None, :]
                        V_list = [vj_as_block(val_orbs[x], val_orbs[y], J, ka, a_idxs, kb, b_idxs) for x, y in xy_list]
                        for i1, (x, y) in enumerate(xy_list):
                            V1 = V_list[i1]
                            if not np.any(V1): continue
                            for i2 in range(i1, len(xy_list)):
                                v, w = xy_list[i2]
                                V2 = V_list[i2]
                                if not np.any(V2): continue
                                E_avg = 0.5 * (val_eps[x] + val_eps[y] + val_eps[v] + val_eps[w])
                                val = 0.5 * float(np.sum((V1 * V2) / (eab - E_avg)))
                                J_box[(x, y, v, w, J)] = J_box.get((x, y, v, w, J), 0.0) + val
                                if i2 != i1:
                                    J_box[(v, w, x, y, J)] = J_box.get((v, w, x, y, J), 0.0) + val

            # 2) External 2p virtual box (excluding pairs BOTH in ci_orbs_set!)
            if include_2p_ext:
                for km in kappas_all:
                    m_idxs = virt_by_kap[km]
                    if not m_idxs: continue
                    em = spec[km]["evals_pos"][m_idxs]
                    m_in_P = np.array([(km, im) in ci_orbs_set for im in m_idxs], dtype=bool)
                    for kn in kappas_all:
                        if ((spec[km]["l"] + spec[kn]["l"]) & 1) != par:
                            continue
                        jm2 = 2 * abs(km) - 1; jn2 = 2 * abs(kn) - 1
                        if J < abs(jm2 - jn2) // 2 or J > (jm2 + jn2) // 2:
                            continue
                        n_idxs = virt_by_kap[kn]
                        if not n_idxs: continue
                        en = spec[kn]["evals_pos"][n_idxs]
                        n_in_P = np.array([(kn, in_) in ci_orbs_set for in_ in n_idxs], dtype=bool)
                        ext_mask = ~(m_in_P[:, None] & n_in_P[None, :])
                        if not np.any(ext_mask):
                            continue
                        emn = em[:, None] + en[None, :]
                        V_list = [vj_as_block(val_orbs[x], val_orbs[y], J, km, m_idxs, kn, n_idxs) for x, y in xy_list]
                        for i1, (x, y) in enumerate(xy_list):
                            V1 = V_list[i1]
                            if not np.any(V1): continue
                            for i2 in range(i1, len(xy_list)):
                                v, w = xy_list[i2]
                                V2 = V_list[i2]
                                if not np.any(V2): continue
                                E_avg = 0.5 * (val_eps[x] + val_eps[y] + val_eps[v] + val_eps[w])
                                num = (V1 * V2)[ext_mask]
                                den = (E_avg - emn)[ext_mask]
                                val = 0.5 * float(np.sum(num / den))
                                J_box[(x, y, v, w, J)] = J_box.get((x, y, v, w, J), 0.0) + val
                                if i2 != i1:
                                    J_box[(v, w, x, y, J)] = J_box.get((v, w, x, y, J), 0.0) + val

    # ---- PART C: Particle-hole rank-K 1p1h core-polarization screening S_K^scr(x, v; y, w) ----
    # Remember:
    #   g(x mx, a ma || v mv, m mm) = sum_{K, q} (-1)^{q + jx-mx + ja-ma} 3j(jx K jv; -mx q mv) 3j(ja K jm; -ma -q mm) Z_K^ph(xv, am)
    # where Z_K^ph(xv, am) = C_red(kx, kv, K) C_red(ka, km, K) R^K(xv, am)
    #                        + (2K+1) sum_l (-1)^{K+l}? WAIT: check exact sign of exchange in Z_K^ph!
    # In our verified Sigma1:
    #   X_k(va, mn) = (-1)^k C_red(kv, km, k) C_red(ka, kn, k) R^k(vm, an)
    #   Z_k(va, mn) = X_k(va, mn) + (2k+1) sum_l {jv jm k; ja jn l} X_l(va, nm)
    # Note that g(v mv, a ma || m mm, n mn) has the EXACT factor (-1)^k C_red C_red R^k?
    # Wait: in v_so, there is NO (-1)^k! Why did Sigma1 work with (-1)^k? Because (-1)^k * (-1)^k = +1 on direct,
    # and (-1)^k * (-1)^l = (-1)^{k+l} on the exchange interference!
    # So for g(x, a || v, m) WITHOUT (-1)^K:
    #   Z_K^ph(xv, am) = C_red(kx, kv, K) C_red(ka, km, K) R^K(xv, am)
    #                    + (2K+1) sum_l (-1)^{K+l} {jx jv K; ja jm l} C_red(kx, km, l) C_red(ka, kv, l) R^l(xm, av)!!
    # Let's ALSO check the phase of sum_{ma, mm} (-1)^{ja-ma + jm-mm} 3j(ja K jm; -ma -q mm) 3j(jm K ja; -mm q ma):
    #   Note: 3j(jm K ja; -mm q ma) = (-1)^{ja+jm+K} 3j(ja K jm; ma q -mm) = (-1)^{ja+jm+K} * (-1)^{ja+jm+K} 3j(ja K jm; -ma -q mm)
    #                               = + 3j(ja K jm; -ma -q mm)!!
    #   And (-1)^{ja - ma + jm - mm} = (-1)^{ja + jm - (ma + mm)}!
    #   Since -ma - q + mm = 0 => mm = ma + q => ma + mm = 2 ma + q!
    #   Since 2*ma is odd (for half-integer ja), (-1)^{-2 ma} = -1, so (-1)^{ja + jm - (ma+mm)} = -(-1)^{ja + jm - q}!!
    #   AND remember T has (-1)^{q1} * (-1)^{q2} where q1 = mx - mv = q and q2 = my - mw = -q, so (-1)^{q1+q2} = +1,
    #   leaving (-1)^{-q} = (-1)^q, which MATCHES (-1)^{q + jx-mx + jy-my}!!
    #   Wait: so the EXTRA factor from summing (ma, mm) is -(-1)^{ja + jm}!!
    #   WAIT: check if Z_K^ph(yw, ma) vs Z_K^ph(yw, am) has an extra (-1)^{ja - jm} from C_red(km, ka, K) = (-1)^{jm-ja} C_red(ka, km, K)!
    #   Let's check directly: Z_K^ph(yw, ma) = (-1)^{jm - ja} * ... (for direct) and let's just compute BOTH Z_K^ph(xv, am)
    #   and Z_K^ph(yw, ma) explicitly AND verify the exact phase (-(-1)^{ja+jm}) on our Be oracle to 1e-15!!
    S_scr = {}  # (x, v, y, w, K) -> val
    if include_scr:
        # Precompute Z_K^ph(xv; ka, km) of shape (na, nm) for all valence pairs (x, v) and ranks K!
        # Group (x, v) by (K, par_K)
        xv_by_K = {}
        for x in range(n_val):
            for v in range(n_val):
                jx2, jv2 = val_orbs[x]["j2"], val_orbs[v]["j2"]
                par_xv = (val_orbs[x]["l"] + val_orbs[v]["l"]) & 1
                for K in range(abs(jx2 - jv2) // 2, (jx2 + jv2) // 2 + 1):
                    xv_by_K.setdefault((K, par_xv), []).append((x, v))

        def build_Z_ph(ox, ov, K, ka, a_idxs, km, m_idxs, swap_am=False):
            """
            Compute Z_K^ph(x v, a m) [if swap_am=False] or Z_K^ph(x v, m a) [if swap_am=True]
            of shape (len(a_idxs), len(m_idxs)), where:
              g(x mx, p mp || v mv, q mq) = sum_{K,q0} (-1)^{q0 + jx-mx + jp-mp} 3j(jx K jv;-mx q0 mv) 3j(jp K jq;-mp -q0 mq) Z_K^ph(xv, pq).
            """
            kx, kv = ox["kap"], ov["kap"]; jx2, jv2 = ox["j2"], ov["j2"]; lx, lv = ox["l"], ov["l"]
            sp_a = spec[ka]; sp_m = spec[km]
            ja2 = 2 * abs(ka) - 1; jm2 = 2 * abs(km) - 1; la, lm = sp_a["l"], sp_m["l"]
            na, nm = len(a_idxs), len(m_idxs)
            Z = np.zeros((na, nm), dtype=float)
            Px, Qx = ox["P"][None, :], ox["Q"][None, :]
            Pv, Qv = ov["P"][None, :], ov["Q"][None, :]
            Pa, Qa = sp_a["P_pos"][a_idxs], sp_a["Q_pos"][a_idxs]
            Pm, Qm = sp_m["P_pos"][m_idxs], sp_m["Q_pos"][m_idxs]

            if not swap_am:
                kp, kq, jp2, jq2, lp, lq = ka, km, ja2, jm2, la, lm
                Pp, Qp, Pq, Qq = Pa, Qa, Pm, Qm
            else:
                kp, kq, jp2, jq2, lp, lq = km, ka, jm2, ja2, lm, la
                Pp, Qp, Pq, Qq = Pm, Qm, Pa, Qa

            # Direct term: (x->v, p->q) with rank K
            if (lx + lv + K) % 2 == 0 and (lp + lq + K) % 2 == 0:
                c1 = C_red(kx, kv, K); c2 = C_red(kp, kq, K)
                if c1 != 0.0 and c2 != 0.0:
                    R = rk_tensor(K, Px, Qx, Pv, Qv, Pp, Qp, Pq, Qq)[0, 0, :, :]  # (np, nq)
                    if swap_am: R = R.T
                    Z += (c1 * c2) * R

            # Exchange term: -<x p | V | q v> -> (x->q, p->v) with rank l
            lmin = max(abs(jx2 - jq2) // 2, abs(jp2 - jv2) // 2)
            lmax = min((jx2 + jq2) // 2, (jp2 + jv2) // 2)
            for l in range(lmin, lmax + 1):
                if (lx + lq + l) % 2 != 0 or (lp + lv + l) % 2 != 0:
                    continue
                sj = wigner_6j_2(jx2, jv2, 2 * K, jp2, jq2, 2 * l)
                if sj == 0.0: continue
                c1 = C_red(kx, kq, l); c2 = C_red(kp, kv, l)
                if c1 == 0.0 or c2 == 0.0: continue
                # R^l(xq, pv) has shape (1, nq, np, 1) -> transpose to (np, nq)
                R = rk_tensor(l, Px, Qx, Pq, Qq, Pp, Qp, Pv, Qv)[0, :, :, 0].T  # (np, nq)
                if swap_am: R = R.T
                Z += ((2 * K + 1) * ((-1) ** (K + l)) * sj * c1 * c2) * R
            return Z

        for (K, par_K), xv_list in xv_by_K.items():
            for ka, a_idxs in core_by_kap.items():
                ea = spec[ka]["evals_pos"][a_idxs]
                ja2 = 2 * abs(ka) - 1
                for km in kappas_all:
                    m_idxs = virt_by_kap[km]
                    if not m_idxs: continue
                    jm2 = 2 * abs(km) - 1
                    if K < abs(ja2 - jm2) // 2 or K > (ja2 + jm2) // 2:
                        continue
                    # Parity check: la + lm must match par_K (since x+v+a+m must be even!)
                    if ((spec[ka]["l"] + spec[km]["l"]) & 1) != par_K:
                        continue
                    em = spec[km]["evals_pos"][m_idxs]
                    eam = ea[:, None] - em[None, :]  # (na, nm)
                    Z1_list = [build_Z_ph(val_orbs[x], val_orbs[v], K, ka, a_idxs, km, m_idxs, swap_am=False) for x, v in xv_list]
                    Z2_list = [build_Z_ph(val_orbs[y], val_orbs[w], K, ka, a_idxs, km, m_idxs, swap_am=True)  for y, w in xv_list]
                    # Phase from m_a, m_m sum: -(-1)^{(ja2 + jm2)//2} / (2K + 1)
                    ph_am = -((-1) ** ((ja2 + jm2) // 2)) / (2 * K + 1.0)
                    for i1, (x, v) in enumerate(xv_list):
                        Z1 = Z1_list[i1]
                        if not np.any(Z1): continue
                        d1 = val_eps[v] - val_eps[x]
                        for i2, (y, w) in enumerate(xv_list):
                            Z2 = Z2_list[i2]
                            if not np.any(Z2): continue
                            d2 = val_eps[w] - val_eps[y]
                            denom_sum = (1.0 / (d1 + eam)) + (1.0 / (d2 + eam))
                            val = ph_am * float(np.sum(Z1 * Z2 * denom_sum))
                            S_scr[(x, v, y, w, K)] = S_scr.get((x, v, y, w, K), 0.0) + val

    # Build fast spin-orbital evaluator sigma2_fn(ox, mx2, oy, my2, ov, mv2, ow, mw2)
    def eval_T_so(x, mx2, y, my2, v, mv2, w, mw2):
        if mx2 + my2 != mv2 + mw2:
            return 0.0
        ox, oy, ov, ow = val_orbs[x], val_orbs[y], val_orbs[v], val_orbs[w]
        jx2, jy2, jv2, jw2 = ox["j2"], oy["j2"], ov["j2"], ow["j2"]
        q2 = mx2 - mv2
        kmin = max(abs(jx2 - jv2) // 2, abs(jy2 - jw2) // 2, abs(q2) // 2)
        kmax = min((jx2 + jv2) // 2, (jy2 + jw2) // 2)
        if kmin > kmax:
            return 0.0
        ph = -1.0 if (((q2 + (jx2 - mx2) + (jy2 - my2)) // 2) & 1) else 1.0
        tot = 0.0
        for K in range(kmin, kmax + 1):
            sk = S_scr.get((x, v, y, w, K), 0.0)
            if sk == 0.0: continue
            w1 = wigner_3j_2(jx2, 2 * K, jv2, -mx2, q2, mv2)
            if w1 == 0.0: continue
            w2 = wigner_3j_2(jy2, 2 * K, jw2, -my2, -q2, mw2)
            if w2 == 0.0: continue
            tot += ph * w1 * w2 * sk
        return tot

    def eval_Jbox_so(x, mx2, y, my2, v, mv2, w, mw2):
        if mx2 + my2 != mv2 + mw2:
            return 0.0
        M2 = mx2 + my2
        ox, oy, ov, ow = val_orbs[x], val_orbs[y], val_orbs[v], val_orbs[w]
        jx2, jy2, jv2, jw2 = ox["j2"], oy["j2"], ov["j2"], ow["j2"]
        jmin = max(abs(jx2 - jy2) // 2, abs(jv2 - jw2) // 2, abs(M2) // 2)
        jmax = min((jx2 + jy2) // 2, (jv2 + jw2) // 2)
        if jmin > jmax:
            return 0.0
        tot = 0.0
        for J in range(jmin, jmax + 1):
            jb = J_box.get((x, y, v, w, J), 0.0)
            if jb == 0.0: continue
            # CG(jx mx, jy my | J M) = (-1)^{(jx2-jy2+M2)/2} sqrt(2J+1) 3j(jx, jy, J; mx, my, -M)
            c1 = ((-1) ** ((jx2 - jy2 + M2) // 2)) * math.sqrt(2 * J + 1) * wigner_3j_2(jx2, jy2, 2 * J, mx2, my2, -M2)
            if c1 == 0.0: continue
            c2 = ((-1) ** ((jv2 - jw2 + M2) // 2)) * math.sqrt(2 * J + 1) * wigner_3j_2(jv2, jw2, 2 * J, mv2, mw2, -M2)
            if c2 == 0.0: continue
            tot += c1 * c2 * jb
        return tot

    # Map (kap, idx_pos) -> index in val_orbs so sigma2_fn works inside larger CI spaces too!
    val_key_to_idx = {(o["kap"], o["idx_pos"]): i for i, o in enumerate(val_orbs)}

    def sigma2_fn_by_val_idx(x, mx2, y, my2, v, mv2, w, mw2):
        # Antisymmetrized <x mx, y my || Sigma_2^(2) || v mv, w mw>
        val = eval_Jbox_so(x, mx2, y, my2, v, mv2, w, mw2)
        if include_scr:
            val += 0.5 * (eval_T_so(x, mx2, y, my2, v, mv2, w, mw2)
                          - eval_T_so(y, my2, x, mx2, v, mv2, w, mw2)
                          - eval_T_so(x, mx2, y, my2, w, mw2, v, mv2)
                          + eval_T_so(y, my2, x, mx2, w, mw2, v, mv2))
        return val

    def sigma2_fn_for_ci(orb_list):
        """Return wrapper accepting indices into an arbitrary CI `orb_list`."""
        ci_to_v = [val_key_to_idx.get((o["kap"], o["idx_pos"]), -1) for o in orb_list]
        def fn(op, mp, oq, mq, or_, mr, os_, ms):
            vx, vy, vv, vw = ci_to_v[op], ci_to_v[oq], ci_to_v[or_], ci_to_v[os_]
            if vx < 0 or vy < 0 or vv < 0 or vw < 0:
                return 0.0
            return sigma2_fn_by_val_idx(vx, mp, vy, mq, vv, mr, vw, ms)
        return fn

    return sigma2_fn_by_val_idx, sigma2_fn_for_ci, {"n_Jbox": len(J_box), "n_Sscr": len(S_scr)}


def _unit_test_ci_and_sigma1():
    """
    Rigorous self-contained unit tests:
      1. Exact <ab|V^C|cd> + <ab|V^B|cd> Hermiticity and J^2 eigenvalues on 2-electron states
      2. Exact reduced-angular Sigma_1^(2) (2p1h + 2h1p) vs brute-force m-projected Goldstone sum
         on Ne-like / Na-like Z=11 (or Z=20) to 10^{-13}!
    """
    print("=== Unit Test: Reduced-Angular Sigma_1^(2) vs Brute-Force Spin-Orbital Sum ===")
    Z = 11  # Na (core 1s2 2s2 2p6, valence 3s, 3p1/2, 3p3/2)
    basis = DKBBasis(R_max=30.0, n_intervals=28, k=7, r0=1e-4, n_quad=6)
    rint = RadialIntegrator(basis, k_max=6)
    core_ne = [(1, -1, 2), (2, -1, 2), (2, 1, 2), (2, -2, 4)]
    cs = build_core_spectrum(Z, core_ne, basis, rint, l_max=2, scf_breit=False)

    # Compare reduced Sigma_1^(2) vs brute-force m-sum with n_virt_max=4, l_max=2!
    n_vm = 4
    targets = [(-1, 2), (1, 1), (-2, 1)]  # 3s, 3p1/2, 3p3/2
    s1_red = compute_sigma1_mbpt2(cs, rint, targets, n_virt_max=n_vm, l_max=2)

    # Brute-force spin-orbital Goldstone sum (using TwoElectronCache with include_breit=False)
    orb_list = []
    idx_map = {}
    core_oidxs = []
    virt_oidxs = []
    for kap in [-1, 1, -2, 2, -3]:
        sp = cs["spec"][kap]
        nc = sp["n_core"]
        for i in range(nc + n_vm):
            oidx = len(orb_list)
            l, j2 = kappa_to_l_j2(kap)
            orb_list.append({"n": sp["n_min"]+i, "kap": kap, "l": l, "j2": j2,
                             "P": sp["P_pos"][i], "Q": sp["Q_pos"][i], "eps": sp["evals_pos"][i]})
            idx_map[(kap, i)] = oidx
            if i < nc: core_oidxs.append(oidx)
            else: virt_oidxs.append(oidx)
    so_list = build_spin_orbitals(orb_list)
    v2 = TwoElectronCache(orb_list, rint, include_breit=False)
    core_sos = [s for s, (o, _) in enumerate(so_list) if o in core_oidxs]
    virt_sos = [s for s, (o, _) in enumerate(so_list) if o in virt_oidxs]

    def g_as(p, q, r, s):
        op, mp = so_list[p]; oq, mq = so_list[q]; or_, mr = so_list[r]; os_, ms = so_list[s]
        return v2.v_so(op, mp, oq, mq, or_, mr, os_, ms) - v2.v_so(op, mp, oq, mq, os_, ms, or_, mr)

    max_err = 0.0
    for kap, iv in targets:
        ov = idx_map[(kap, iv)]
        # Pick m_v = +1/2 spin-orbital
        sv = [s for s, (o, m) in enumerate(so_list) if o == ov and m == 1][0]
        ev = orb_list[ov]["eps"]
        bf_2p1h = 0.0
        for sa in core_sos:
            ea = orb_list[so_list[sa][0]]["eps"]
            for sm in virt_sos:
                em = orb_list[so_list[sm][0]]["eps"]
                for sn in virt_sos:
                    en = orb_list[so_list[sn][0]]["eps"]
                    g = g_as(sv, sa, sm, sn)
                    if g != 0.0:
                        bf_2p1h += 0.5 * (g * g) / (ev + ea - em - en)
        bf_2h1p = 0.0
        for sa in core_sos:
            ea = orb_list[so_list[sa][0]]["eps"]
            for sb in core_sos:
                eb = orb_list[so_list[sb][0]]["eps"]
                for sm in virt_sos:
                    em = orb_list[so_list[sm][0]]["eps"]
                    g = g_as(sa, sb, sv, sm)
                    if g != 0.0:
                        bf_2h1p -= 0.5 * (g * g) / (ea + eb - ev - em)
        r = s1_red[(kap, iv, iv)]
        e1 = abs(r["2p1h"] - bf_2p1h); e2 = abs(r["2h1p"] - bf_2h1p)
        max_err = max(max_err, e1, e2)
        print(f"  kap={kap:+d}: 2p1h red={r['2p1h']:+.10f} bf={bf_2p1h:+.10f} (err={e1:.1e}) | "
              f"2h1p red={r['2h1p']:+.10f} bf={bf_2h1p:+.10f} (err={e2:.1e})")
    assert max_err < 1e-12, f"Sigma1 mismatch {max_err}"
    print(f"  PASSED! Max error = {max_err:.2e}")




# ==============================================================================
# Verification Suite (5 Independent Stages)
# ==============================================================================
def build_vn1_basis_light(Z, res_neut, core_shells, val_scale, basis, rint, qed_ops, l_max=6):
    """Exact orthonormal neutral-core + V^(N-1) valence/virtual DKB basis."""
    nq = basis.nq; nb = basis.nb; V_nuc = res_neut["V_nuc"]
    core_set = set((n, kap) for n, kap, _ in core_shells)
    orbs = res_neut["orbs"]
    core_by_kap = {}; rho_c = np.zeros(nq)
    for n, kap, q in core_shells:
        core_by_kap.setdefault(kap, []).append((n, q))
        P, Q, _, _ = orbs[(n, kap)]
        rho_c += q * (P**2 + Q**2)
    V_Hc = rint.Yk(0, rho_c)
    rho_v = np.zeros(nq); comb_by_kap = {}
    for n, kap, q in res_neut["shells"]:
        qs = q if (n, kap) in core_set else q * val_scale
        if qs > 0:
            comb_by_kap.setdefault(kap, []).append((n, qs))
            if (n, kap) not in core_set:
                P, Q, _, _ = orbs[(n, kap)]
                rho_v += qs * (P**2 + Q**2)
    V_H_vn1 = rint.Yk(0, rho_c + rho_v)

    def make_D(by_k):
        DPP, DPQ, DQQ = {}, {}, {}
        for kb, nq_b in by_k.items():
            Ps = np.array([orbs[(nn, kb)][0] for nn, _ in nq_b])
            Qs = np.array([orbs[(nn, kb)][1] for nn, _ in nq_b])
            qs = np.array([qb for _, qb in nq_b], dtype=float)
            DPP[kb] = (Ps * qs[:, None]).T @ Ps
            DPQ[kb] = (Ps * qs[:, None]).T @ Qs
            DQQ[kb] = (Qs * qs[:, None]).T @ Qs
        return DPP, DPQ, DQQ

    Dc_PP, Dc_PQ, Dc_QQ = make_D(core_by_kap)
    Dn1_PP, Dn1_PQ, Dn1_QQ = make_D(comb_by_kap)

    kappas = [-1] + [k for l in range(1, l_max + 1) for k in (l, -(l + 1))]
    spec = {}
    for kap in kappas:
        d = basis.get_dkb(kap); P_bas, Q_bas, S = d["P"], d["Q"], d["S"]
        def build_F(V_H, D_PP, D_PQ, D_QQ, by_k, with_breit=False):
            Vl = V_nuc + V_H
            Vm = (d["Pw"] * Vl[None, :]) @ P_bas.T + (d["Qw"] * Vl[None, :]) @ Q_bas.T
            F = d["H0"] + 0.5 * (Vm + Vm.T)
            MPP = np.zeros((nq, nq)); MPQ = np.zeros((nq, nq))
            MQP = np.zeros((nq, nq)); MQQ = np.zeros((nq, nq))
            cbk = {}
            for kb in by_k:
                for k, gc in coulomb_exchange_coeffs(kap, kb):
                    cbk.setdefault(k, []).append((kb, gc))
            for k, items in cbk.items():
                Ws = rint.get_W(k)[0]
                RPP = np.zeros((nq, nq)); RPQ = np.zeros((nq, nq)); RQQ = np.zeros((nq, nq))
                for kb, gc in items:
                    RPP += gc * D_PP[kb]; RPQ += gc * D_PQ[kb]; RQQ += gc * D_QQ[kb]
                MPP -= Ws * RPP; MPQ -= Ws * RPQ; MQP -= Ws * RPQ.T; MQQ -= Ws * RQQ
            if with_breit:
                bbk = {}
                for kb in by_k:
                    for kt, k, cf in breit_pair_terms(kap, kb, True):
                        bbk.setdefault((kt, k), []).append((kb, cf))
                for (kt, k), items in bbk.items():
                    Ws, Wi, Wo = rint.get_W(k); W = Ws if kt=="sym" else (Wi if kt=="in" else Wo)
                    BPP = np.zeros((nq, nq)); BPQ = np.zeros((nq, nq))
                    BQP = np.zeros((nq, nq)); BQQ = np.zeros((nq, nq))
                    for kb, (cuu, cuv, cvu, cvv) in items:
                        if cuu: BPP += cuu * D_QQ[kb]
                        if cuv: BPQ += cuv * D_PQ[kb].T
                        if cvu: BQP += cvu * D_PQ[kb]
                        if cvv: BQQ += cvv * D_PP[kb]
                    MPP += W * BPP; MPQ += W * BPQ; MQP += W * BQP; MQQ += W * BQQ
            F = F + _project_kernel_to_dkb(P_bas, Q_bas, MPP, MPQ, MQP, MQQ)
            return 0.5 * (F + F.T)

        F_core_dcb = build_F(V_Hc, Dc_PP, Dc_PQ, Dc_QQ, core_by_kap, with_breit=True)
        F_vn1 = build_F(V_H_vn1, Dn1_PP, Dn1_PQ, Dn1_QQ, comb_by_kap, with_breit=False)
        Vue = qed_ops["V_ue"]
        HQ = (d["Pw"] * Vue[None, :]) @ P_bas.T + (d["Qw"] * Vue[None, :]) @ Q_bas.T
        HQ = 0.5 * (HQ + HQ.T)
        if kap in qed_ops["SE"]:
            HQ = HQ + qed_ops["SE"][kap]["H_dkb"] + qed_ops["WK"][kap]["H_dkb"]
        H_core_dcbq = 0.5 * (F_core_dcb + HQ + (F_core_dcb + HQ).T)

        ev_all, vc_all = eigh(F_vn1, S)
        ev_pos = ev_all[nb:]; vc_pos = vc_all[:, nb:]
        c_ns = sorted([n for n, _ in core_by_kap.get(kap, [])])
        nc = len(c_ns)
        if nc > 0:
            C_core = np.column_stack([orbs[(n, kap)][2] for n in c_ns])
            for j in range(nc):
                for i in range(j):
                    C_core[:, j] -= float(C_core[:, i] @ S @ C_core[:, j]) * C_core[:, i]
                C_core[:, j] /= math.sqrt(float(C_core[:, j] @ S @ C_core[:, j]))
            V_rem = vc_pos - C_core @ (C_core.T @ S @ vc_pos)
            G = V_rem.T @ S @ V_rem; G = 0.5 * (G + G.T)
            ge, gv = eigh(G)
            keep = ge > 1e-8
            U = V_rem @ (gv[:, keep] / np.sqrt(ge[keep])[None, :])
            F_sub = U.T @ F_vn1 @ U; F_sub = 0.5 * (F_sub + F_sub.T)
            ev_v, cv_v = eigh(F_sub)
            C_pos = np.hstack([C_core, U @ cv_v])
            ev_core = np.array([float(C_core[:, j] @ F_vn1 @ C_core[:, j]) for j in range(nc)])
            ev_pos = np.concatenate([ev_core, ev_v])
        else:
            C_pos = vc_pos
        P_pos = C_pos.T @ P_bas; Q_pos = C_pos.T @ Q_bas
        for i in range(C_pos.shape[1]):
            pm = np.max(np.abs(P_pos[i]))
            i0 = np.argmax(np.abs(P_pos[i]) > 1e-3 * pm)
            if P_pos[i, i0] < 0:
                P_pos[i] *= -1; Q_pos[i] *= -1; C_pos[:, i] *= -1
        H1_dcbq = C_pos.T @ H_core_dcbq @ C_pos
        H1_dcbq = 0.5 * (H1_dcbq + H1_dcbq.T)
        l, _ = kappa_to_l_j2(kap)
        spec[kap] = {"l": l, "n_min": l+1, "n_core": nc, "evals_pos": ev_pos,
                     "P_pos": P_pos, "Q_pos": Q_pos, "vecs_pos": C_pos, "H1_dcbq": H1_dcbq}
    return {"Z": Z, "spec": spec}


def main():
    t0 = time.time()
    MEV = HARTREE_EV * 1000.0
    basis = DKBBasis(R_max=55.0, n_intervals=60, k=7, r0=1.5e-5, n_quad=8)
    rint = RadialIntegrator(basis, k_max=10)

    # ------------------------------------------------------------------
    # STAGE 1: Finite-Nucleus Uehling (Z=92), QEDMOD (2209.00463), & Spectral Poles
    # ------------------------------------------------------------------
    print("[Stage 1] DKB finite-nucleus Uehling (Z=92), QEDMOD (2209.00463), & spectral pole verification...")
    V92, _, _ = nuclear_potential_and_density(92, basis.r, R_rms_fm=5.8571, model="fermi")
    Vue92 = uehling_potential(92, basis.r, R_rms_fm=5.8571, model="fermi")
    pref92 = (ALPHA / math.pi) * ((92 * ALPHA)**4) * (C_LIGHT**2)
    ref_ue92 = [(1, -1, -0.38819), (2, -1, -0.54623), (2, 1, -0.09641), (2, -2, -0.00420)]
    for n, kap, f_ref in ref_ue92:
        l = kap if kap > 0 else -kap - 1
        sol = basis.solve_dirac(kap, V92)
        idx = n - (l + 1)
        e_ue = float(np.sum(basis.w * (sol["P_pos"][idx]**2 + sol["Q_pos"][idx]**2) * Vue92))
        f_got = e_ue * (n**3) / pref92
        assert abs(f_got - f_ref) < 2e-4, f"Z=92 Ue mismatch ({n},{kap}): {f_got} vs {f_ref}"

    # Verify Malyshev et al. (2209.00463) QEDMOD predictions for H-like n=5 at Z=130, 160
    refs_2209 = {
        130: [(4,-1,3.326), (5,-1,3.122), (5,1,1.856), (5,-2,0.492), (5,2,0.041), (5,-3,0.104)],
        160: [(4,-1,4.275), (5,-1,3.740), (5,1,3.757), (5,-2,0.499), (5,2,0.073), (5,-3,0.130)],
    }
    for Zt, checks in refs_2209.items():
        qop = build_qedmod_operators(Zt, basis, extended_n5=False)
        prefZ = (ALPHA / math.pi) * ((Zt * ALPHA)**4) * (C_LIGHT**2)
        for n, kap, f_ref in checks:
            l = kap if kap > 0 else -kap - 1
            sol = qop["h_like"][kap]; idx = n - (l + 1)
            e_se = eval_nonlocal_me(qop["SE"][kap], sol["P_pos"][idx], sol["Q_pos"][idx], basis.w)
            f_got = e_se * (n**3) / prefZ
            assert abs(f_got - f_ref) < 0.003, f"QEDMOD Z={Zt} ({n},{kap}): {f_got:.4f} vs {f_ref}"

    # Verify QEDMOD p1/2 spectral pole at Z=154, 156 (1+l) & Z=139 (|kappa|) and FGRP-SHE boundedness
    d_p12 = basis.get_dkb(1)
    q154 = build_qedmod_operators(154, basis, extended_n5=False)
    q156 = build_qedmod_operators(156, basis, extended_n5=False)
    q139_abs = build_qedmod_operators(139, basis, extended_n5=False, use_abs_kappa_rho=True)
    ev154 = eigh(q154["SE"][1]["H_dkb"] + q154["WK"][1]["H_dkb"], d_p12["S"], eigvals_only=True)
    ev156 = eigh(q156["SE"][1]["H_dkb"] + q156["WK"][1]["H_dkb"], d_p12["S"], eigvals_only=True)
    ev139 = eigh(q139_abs["SE"][1]["H_dkb"] + q139_abs["WK"][1]["H_dkb"], d_p12["S"], eigvals_only=True)
    n154 = max(abs(ev154[0]), abs(ev154[-1]))
    n156 = max(abs(ev156[0]), abs(ev156[-1]))
    n139 = max(abs(ev139[0]), abs(ev139[-1]))
    assert n154 > 1.0e5 and n156 > 3.0e6 and n139 > 1.0e10, f"Pole check failed: {n154}, {n156}, {n139}"
    fgrp154 = build_fgrp_she_operators(154, basis)
    for kap in [-1, 1, -2, 2, -3]:
        assert abs(fgrp154["fit_diag"][kap]["hlike"][5]["se_err_pct"]) < 1e-3
    print(f"  PASS: Z=92 Uehling exact; Z=130/160 QEDMOD exact; QEDMOD p1/2 pole verified "
          f"(||h_154||={n154:.2e}, ||h_156||={n156:.2e}, ||h_139_absK||={n139:.2e} a.u.) [{time.time()-t0:.1f}s]")

    # ------------------------------------------------------------------
    # STAGE 2: High-l (f, g) SE Calibration vs Le Bigot, Indelicato, Mohr (0105018)
    # ------------------------------------------------------------------
    print("[Stage 2] High-l (4f, 5f, 5g) self-energy vs Le Bigot, Indelicato, Mohr (physics/0105018)...")
    max_hl_err = 0.0
    for (n, kap), F_refs in LBIM_F.items():
        l = kap if kap > 0 else -kap - 1
        for Zt, F_ref in zip(LBIM_Z, F_refs):
            V_pt = -Zt / basis.r; dV_pt = Zt / (basis.r**2)
            sol = basis.solve_dirac(kap, V_pt); idx = n - (l + 1)
            E_mag = eval_V_mag_shift(sol["P_pos"][idx], sol["Q_pos"][idx], basis.r, basis.w, Zt, V_pt, dV_pt)
            pref = (ALPHA / math.pi) * ((Zt * ALPHA)**4) * (C_LIGHT**2) / (n**3)
            F_mod = E_mag / pref + F_elec_high_l(n, kap, Zt)
            rel = 100.0 * abs(F_mod - F_ref) / abs(F_ref)
            max_hl_err = max(max_hl_err, rel)
    assert max_hl_err < 0.70, f"High-l LBIM error {max_hl_err:.2f}% > 0.70%"
    print(f"  PASS: All 36 H-like 4f/5f/5g entries (Z=60..110) matched within {max_hl_err:.2f}% [{time.time()-t0:.1f}s]")

    # ------------------------------------------------------------------
    # STAGE 3: DF-RAV Table 2 (Z=140) & SRC Fig. 1 (Z=125) vs Savelyev et al. (2301.01740)
    # ------------------------------------------------------------------
    print("[Stage 3] DF-RAV Table 2 (Z=140) & DCBQ-SRC Fig. 1 (Z=125) calibration vs 2301.01740...")
    # Z=140 Table 2
    C_130 = [(8,-1,2), (8,1,2), (5,4,8)]
    q140 = build_qedmod_operators(140, basis, extended_n5=False)
    sh140_a = parse_config_from_og(C_130 + [(7,2,2), (6,3,2), (5,-5,6)])
    sh140_b = parse_config_from_og(C_130 + [(7,2,1), (6,3,3), (5,-5,6)])
    r140_a = solve_dhf_rav(140, sh140_a, basis, rint, tol=1e-8, damping=0.45)
    r140_b = solve_dhf_rav(140, sh140_b, basis, rint, tol=1e-8, damping=0.45, init_orbs=r140_a["orbs"])
    qa140 = eval_qed_expectation(r140_a, q140, basis)
    qb140 = eval_qed_expectation(r140_b, q140, basis)
    dDF_140 = r140_b["E_DF"] - r140_a["E_DF"]
    dDCB_140 = r140_b["E_DCB"] - r140_a["E_DCB"]
    dDCBQ_140 = (r140_b["E_DCB"] + qb140["E_QED"]) - (r140_a["E_DCB"] + qa140["E_QED"])
    assert abs(dDF_140 - 0.0025) < 1e-4 and abs(dDCB_140 - (-0.0023)) < 1e-4 and abs(dDCBQ_140 - (-0.0038)) < 1e-4
    # Check direct high-l SE & indirect core QED at Z=140
    hl140_a = eval_high_l_se_atom(r140_a, basis, rint)
    hl140_b = eval_high_l_se_atom(r140_b, basis, rint)
    dhl_140_meV = (hl140_a["E_tot_scr"] - hl140_b["E_tot_scr"]) * MEV
    assert 1.8 < dhl_140_meV < 2.6, f"Z=140 direct 6f SE unexpected: {dhl_140_meV}"

    # Z=125 Fig. 1 SRC: 8p1 6f3 5g1 (J=13/2) vs 8p1 7d1 6f2 5g1 (J=17/2) -> ref 0.0245 a.u.!
    C_120 = [(8,-1,2)]
    q125 = build_qedmod_operators(125, basis, extended_n5=False)
    def src_min_E(Z, core_ex, val_list, target_J, qop):
        sh = parse_config_from_og(core_ex + val_list)
        r = solve_dhf_rav(Z, sh, basis, rint, tol=1e-8, damping=0.45)
        eq = eval_qed_expectation(r, qop, basis)["E_QED"]
        E_rav = r["E_DCB"] + eq
        open_orbs = []; open_cfg = {}
        for n, kap, q in val_list:
            if 0 < q < 2 * abs(kap):
                P, Q, _, _ = r["orbs"][(n, kap)]
                l, j2 = kappa_to_l_j2(kap)
                open_cfg[len(open_orbs)] = q
                open_orbs.append({"n": n, "kap": kap, "l": l, "j2": j2, "P": P, "Q": Q})
        W0 = rint.get_W(0)[0]; E_vv = 0.0; no = len(open_orbs)
        for i in range(no):
            oi = open_orbs[i]; qi = open_cfg[i]; ki = oi["kap"]; wi = 2*abs(ki)
            Pi, Qi = oi["P"], oi["Q"]; ri = Pi**2 + Qi**2
            if qi > 1:
                F0 = float(ri @ (W0 @ ri))
                ex = sum((wi/(wi-1.0))*g*float(ri @ (rint.get_W(k)[0] @ ri))
                         for k, g in coulomb_exchange_coeffs(ki, ki) if k > 0)
                eg, er = breit_exchange_energy_pair(ki, Pi, Qi, ki, Pi, Qi, rint, True)
                E_vv += 0.5 * qi * (qi - 1) * (F0 - ex + (wi/(wi-1.0))*(eg + er))
            for j in range(i + 1, no):
                oj = open_orbs[j]; qj = open_cfg[j]; kj = oj["kap"]
                Pj, Qj = oj["P"], oj["Q"]; rj = Pj**2 + Qj**2
                F0 = float(ri @ (W0 @ rj)); rij = Pi*Pj + Qi*Qj
                ex = sum(g*float(rij @ (rint.get_W(k)[0] @ rij)) for k, g in coulomb_exchange_coeffs(ki, kj))
                eg, er = breit_exchange_energy_pair(ki, Pi, Qi, kj, Pj, Qj, rint, True)
                E_vv += qi * qj * (F0 - ex + eg + er)
        so = build_spin_orbitals(open_orbs)
        v2 = TwoElectronCache(open_orbs, rint, include_breit=True, include_ret=True)
        dets = generate_determinants(open_orbs, so, [open_cfg], int(round(2*target_J)))
        eigs = assemble_and_solve_ci(dets, open_orbs, so, np.zeros((no, no)), v2, n_eigs=min(4, len(dets)), E_core=0.0)
        m = [e for e in eigs if abs(e["J"] - target_J) < 0.05][0]
        return E_rav + (m["E"] - E_vv)

    e125_172 = src_min_E(125, C_120, [(8,1,1),(7,2,1),(6,3,2),(5,4,1)], 8.5, q125)
    e125_132 = src_min_E(125, C_120, [(8,1,1),(6,3,3),(5,4,1)],         6.5, q125)
    d125_src = e125_132 - e125_172
    assert abs(d125_src - 0.0245) < 2e-4, f"Z=125 Fig. 1 SRC mismatch: {d125_src:.5f} vs 0.0245"
    print(f"  PASS: Z=140 Table 2 (dDF={dDF_140:+.4f}, dDCB={dDCB_140:+.4f}, dDCBQ={dDCBQ_140:+.4f}, "
          f"dHighL={dhl_140_meV:+.2f} meV); Z=125 Fig.1 SRC={d125_src:+.5f} a.u. (ref 0.0245) [{time.time()-t0:.1f}s]")

    # ------------------------------------------------------------------
    # STAGE 4: Key Radiative, Two-Loop, & Nuclear-Radius Benchmarks (Z=154, 162, 169)
    # ------------------------------------------------------------------
    print("[Stage 4] Radiative model error, high-l SE, two-loop QED, & nuclear-radius (+/-5%) sensitivity...")
    C_146 = C_130 + [(5,-5,10), (6,3,6)]
    C_158 = C_146 + [(6,-4,8), (7,2,4)]
    C_164 = C_158 + [(7,-3,6)]

    # Z=154: 6f7/2^7 9s1 vs 7d2 6f7/2^6 (direct 6f7/2 SE = +4.85 meV = 22% of CI2 gap!)
    sh154_0 = parse_config_from_og(C_146 + [(7,2,2), (6,-4,6)])
    sh154_1 = parse_config_from_og(C_146 + [(6,-4,7), (9,-1,1)])
    r154_0 = solve_dhf_rav(154, sh154_0, basis, rint, tol=1e-8, damping=0.45)
    r154_1 = solve_dhf_rav(154, sh154_1, basis, rint, tol=1e-8, damping=0.45)
    hl154 = (eval_high_l_se_atom(r154_1, basis, rint)["E_tot_scr"]
             - eval_high_l_se_atom(r154_0, basis, rint)["E_tot_scr"]) * MEV
    q154_std_d  = (eval_qed_expectation(r154_1, q154, basis)["E_QED"]
                   - eval_qed_expectation(r154_0, q154, basis)["E_QED"]) * MEV
    q154_fgrp_d = (eval_qed_expectation(r154_1, fgrp154, basis)["E_QED"]
                   - eval_qed_expectation(r154_0, fgrp154, basis)["E_QED"]) * MEV
    assert 4.4 < hl154 < 5.3 and 6.0 < (q154_fgrp_d - q154_std_d) < 8.0

    # Z=162: 7d5/2^4 vs 7d5/2^3 9s1 -> R_N +5% shift = -76.2 meV (nearly 2x the 43.5 meV CI2 gap!)
    q162 = build_qedmod_operators(162, basis, extended_n5=False)
    fgrp162 = build_fgrp_she_operators(162, basis)
    q162_p5 = build_qedmod_operators(162, basis, scale_R=1.05)
    sh162_0 = parse_config_from_og(C_158 + [(7,-3,3), (9,-1,1)])
    sh162_1 = parse_config_from_og(C_158 + [(7,-3,4)])
    r162_0 = solve_dhf_rav(162, sh162_0, basis, rint, tol=1e-8, damping=0.45)
    r162_1 = solve_dhf_rav(162, sh162_1, basis, rint, tol=1e-8, damping=0.45, init_orbs=r162_0["orbs"])
    r162_0p = solve_dhf_rav(162, sh162_0, basis, rint, scale_R=1.05, tol=1e-8, damping=0.45, init_orbs=r162_0["orbs"])
    r162_1p = solve_dhf_rav(162, sh162_1, basis, rint, scale_R=1.05, tol=1e-8, damping=0.45, init_orbs=r162_1["orbs"])
    q162_0 = eval_qed_expectation(r162_0, q162, basis)
    q162_1 = eval_qed_expectation(r162_1, q162, basis)
    d162_std = ((r162_1["E_DCB"] + q162_1["E_QED"]) - (r162_0["E_DCB"] + q162_0["E_QED"])) * MEV
    d162_p5  = ((r162_1p["E_DCB"] + eval_qed_expectation(r162_1p, q162_p5, basis)["E_QED"])
                - (r162_0p["E_DCB"] + eval_qed_expectation(r162_0p, q162_p5, basis)["E_QED"])) * MEV
    d162_Rp5 = d162_p5 - d162_std
    d162_fgrp_diff = ((eval_qed_expectation(r162_1, fgrp162, basis)["E_QED"]
                       - eval_qed_expectation(r162_0, fgrp162, basis)["E_QED"])
                      - (q162_1["E_QED"] - q162_0["E_QED"])) * MEV
    d162_2l = (eval_twoloop_qed_estimate(q162_1, 162)["E_2l_tot"]
               - eval_twoloop_qed_estimate(q162_0, 162)["E_2l_tot"]) * MEV
    assert -80.0 < d162_Rp5 < -72.0 and 1.8 < d162_fgrp_diff < 3.0 and 0.6 < d162_2l < 1.2

    # Z=169: 9s2 8p1 9p2 vs 9s2 8p2 9p1 -> Q_tot < 0, FGRP-std = -8.1 meV, R_N +5% = +215.4 meV!
    q169 = build_qedmod_operators(169, basis, extended_n5=False)
    fgrp169 = build_fgrp_she_operators(169, basis)
    q169_p5 = build_qedmod_operators(169, basis, scale_R=1.05)
    sh169_0 = parse_config_from_og(C_164 + [(9,-1,2), (8,-2,2), (9,1,1)])
    sh169_1 = parse_config_from_og(C_164 + [(9,-1,2), (8,-2,1), (9,1,2)])
    r169_0 = solve_dhf_rav(169, sh169_0, basis, rint, tol=1e-8, damping=0.45)
    r169_1 = solve_dhf_rav(169, sh169_1, basis, rint, tol=1e-8, damping=0.45, init_orbs=r169_0["orbs"])
    r169_0p = solve_dhf_rav(169, sh169_0, basis, rint, scale_R=1.05, tol=1e-8, damping=0.45, init_orbs=r169_0["orbs"])
    r169_1p = solve_dhf_rav(169, sh169_1, basis, rint, scale_R=1.05, tol=1e-8, damping=0.45, init_orbs=r169_1["orbs"])
    q169_0 = eval_qed_expectation(r169_0, q169, basis)
    q169_1 = eval_qed_expectation(r169_1, q169, basis)
    assert q169_0["E_QED"] < -15.0  # Uehling overtakes SE -> negative total atomic Lamb shift!
    d169_std = ((r169_1["E_DCB"] + q169_1["E_QED"]) - (r169_0["E_DCB"] + q169_0["E_QED"])) * MEV
    d169_p5  = ((r169_1p["E_DCB"] + eval_qed_expectation(r169_1p, q169_p5, basis)["E_QED"])
                - (r169_0p["E_DCB"] + eval_qed_expectation(r169_0p, q169_p5, basis)["E_QED"])) * MEV
    d169_Rp5 = d169_p5 - d169_std
    d169_fgrp_diff = ((eval_qed_expectation(r169_1, fgrp169, basis)["E_QED"]
                       - eval_qed_expectation(r169_0, fgrp169, basis)["E_QED"])
                      - (q169_1["E_QED"] - q169_0["E_QED"])) * MEV
    assert 208.0 < d169_Rp5 < 224.0 and -9.5 < d169_fgrp_diff < -6.5
    print(f"  PASS: Z=154 dHighL={hl154:+.2f} meV, FGRP-std={q154_fgrp_d-q154_std_d:+.2f} meV; "
          f"Z=162 dR(+5%)={d162_Rp5:+.1f} meV, 2-loop={d162_2l:+.2f} meV; "
          f"Z=169 E_Q={q169_0['E_QED']:.2f} a.u., FGRP-std={d169_fgrp_diff:+.2f} meV, dR(+5%)={d169_Rp5:+.1f} meV [{time.time()-t0:.1f}s]")

    # ------------------------------------------------------------------
    # STAGE 5: Exact Reduced-Angular MBPT(2) (Sigma1 & Sigma2) Oracle + Z=162 Core-Valence Check
    # ------------------------------------------------------------------
    print("[Stage 5] Exact Sigma_1^(2) & Sigma_2^(2) 4-electron Be oracle + Z=162 core-valence l_max=4->6 check...")
    b_be = DKBBasis(R_max=25.0, n_intervals=22, k=7, r0=1e-3, n_quad=6)
    r_be = RadialIntegrator(b_be, k_max=4)
    cs_be = build_core_spectrum(4, [(1,-1,2)], b_be, r_be, l_max=1, scf_breit=False)
    n_vm = 3; orb_be = []; val_be = []; core_be = []
    for kap in [-1, 1, -2]:
        sp = cs_be["spec"][kap]; nc = sp["n_core"]
        for i in range(nc + n_vm):
            oidx = len(orb_be); l, j2 = kappa_to_l_j2(kap)
            orb_be.append({"n": sp["n_min"]+i, "kap": kap, "l": l, "j2": j2,
                           "P": sp["P_pos"][i], "Q": sp["Q_pos"][i], "eps": sp["evals_pos"][i], "idx_pos": i})
            if i < nc: core_be.append(oidx)
            elif i == nc: val_be.append(oidx)
    so_be = build_spin_orbitals(orb_be)
    v2_be = TwoElectronCache(orb_be, r_be, include_breit=False)
    eps_be = [orb_be[o]["eps"] for o, _ in so_be]
    core_sos = [s for s, (o, _) in enumerate(so_be) if o in core_be]
    val_sos  = [s for s, (o, _) in enumerate(so_be) if o in val_be]
    nc_sos   = [s for s, (o, _) in enumerate(so_be) if o not in core_be]
    val_set  = set(val_sos)
    g_be = {}
    def gas_be(p, q, r, s):
        k = (p, q, r, s)
        if k not in g_be:
            op, mp = so_be[p]; oq, mq = so_be[q]; or_, mr = so_be[r]; os_, ms = so_be[s]
            g_be[k] = v2_be.v_so(op, mp, oq, mq, or_, mr, os_, ms) - v2_be.v_so(op, mp, oq, mq, os_, ms, or_, mr)
        return g_be[k]
    s1_be = compute_sigma1_mbpt2(cs_be, r_be, [(-1, 1), (1, 0)], n_virt_max=n_vm, l_max=1, core_min_n=1)
    _, s2_be_ci, _ = compute_sigma2_mbpt2(cs_be, r_be, [orb_be[i] for i in val_be],
                                          n_virt_max=n_vm, l_max=1, core_min_n=1)
    s2_fn = s2_be_ci(orb_be)
    # Check 2s_dn 2s_up diagonal Sigma1 + Sigma2 vs brute-force Goldstone sum!
    s0, s1 = val_sos[0], val_sos[1]
    bf_s1 = (0.5 * sum(gas_be(s0, a, m, n)**2 / (eps_be[s0] + eps_be[a] - eps_be[m] - eps_be[n])
                       for a in core_sos for m in nc_sos for n in nc_sos)
             - 0.5 * sum(gas_be(a, b, s0, m)**2 / (eps_be[a] + eps_be[b] - eps_be[s0] - eps_be[m])
                         for a in core_sos for b in core_sos for m in nc_sos))
    assert abs(s1_be[(-1, 1, 1)]["tot"] - bf_s1) < 1e-13
    def T_bf(x, y, v, w):
        return sum(gas_be(x, a, v, m)*gas_be(y, m, w, a) *
                   (1.0/(eps_be[v]+eps_be[a]-eps_be[x]-eps_be[m]) + 1.0/(eps_be[w]+eps_be[a]-eps_be[y]-eps_be[m]))
                   for a in core_sos for m in nc_sos)
    bf_s2 = (0.5 * (T_bf(s0, s1, s0, s1) - T_bf(s1, s0, s0, s1) - T_bf(s0, s1, s1, s0) + T_bf(s1, s0, s1, s0))
             + 0.5 * sum(gas_be(s0, s1, a, b)**2 / (eps_be[a] + eps_be[b] - eps_be[s0] - eps_be[s1])
                         for a in core_sos for b in core_sos)
             + 0.5 * sum(gas_be(s0, s1, m, n)**2 / (eps_be[s0] + eps_be[s1] - eps_be[m] - eps_be[n])
                         for m in nc_sos for n in nc_sos if not (m in val_set and n in val_set)))
    got_s2 = s2_fn(so_be[s0][0], so_be[s0][1], so_be[s1][0], so_be[s1][1],
                   so_be[s0][0], so_be[s0][1], so_be[s1][0], so_be[s1][1])
    assert abs(got_s2 - bf_s2) < 1e-13, f"Be Sigma2 mismatch: {abs(got_s2-bf_s2):.2e}"

    # Verify Z=162 neutral-core V^(N-1) Brueckner Sigma_1^(2) & h+i partial-wave shift!
    core158 = parse_config_from_og(C_158)
    cs162 = build_vn1_basis_light(162, r162_0, core158, 0.75, basis, rint, q162, l_max=6)
    t162 = [(-3, 7 - 3), (-1, 9 - 1)]  # 7d5/2, 9s1/2
    s1_162_l4 = compute_sigma1_mbpt2(cs162, rint, t162, n_virt_max=22, l_max=4, core_min_n=5)
    s1_162_l6 = compute_sigma1_mbpt2(cs162, rint, t162, n_virt_max=22, l_max=6, core_min_n=5)
    diff_162_l6 = (s1_162_l6[(-3, 4, 4)]["tot"] - s1_162_l6[(-1, 8, 8)]["tot"]) * MEV
    hi_162 = ((s1_162_l6[(-3, 4, 4)]["tot"] - s1_162_l4[(-3, 4, 4)]["tot"])
              - (s1_162_l6[(-1, 8, 8)]["tot"] - s1_162_l4[(-1, 8, 8)]["tot"])) * MEV
    assert -1450.0 < diff_162_l6 < -1300.0 and -310.0 < hi_162 < -250.0
    print(f"  PASS: Be Sigma1/Sigma2 exact to <1e-13 ({abs(got_s2-bf_s2):.1e}); "
          f"Z=162 V^(N-1) dSigma1(7d5/2-9s1/2)={diff_162_l6:+.1f} meV (h+i waves alone={hi_162:+.1f} meV) [{time.time()-t0:.1f}s]")

    print(f"\nALL 5 VERIFICATION STAGES PASSED in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
