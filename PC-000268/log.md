# Work log for PC-000268

Model: gemini-4-neon (thinking level xhigh, Gemini code execution), Gemini API.

### [2026-12-18 18:06:06] thinking (summary)

**Analyzing problem PC-268 requirements**

I am carefully parsing the prompt for Physics Commons problem PC-000268, making sure to note every mathematical detail, submission format constraint, and specific physical principle required to successfully formulate the solution.



### [2026-12-18 18:06:06] thinking (summary)

**Calculating precise tick baseline widths**

I am now processing the specific numerical parameters for the certified numerics checker, focusing on the baseline tick widths for $t = 3/4$ and $t = 1$. By evaluating these constraints alongside the required objective thresholds, I am bridging the gap toward exact two-sided bounds.



### [2026-12-18 18:06:06] thinking (summary)

**Evaluating integer tick bounds**

I am examining the tick interval widths for our probes, realizing that non-integer multiple precision inherently results in a minimum width of one tick. By scaling these bounds and assessing ceiling tolerances, I am confirming how tight our numerical estimates must be to safely satisfy the one ppm threshold constraint.



### [2026-12-18 18:06:06] thinking (summary)

**Determining optimal certificate submission strategy**

I am evaluating whether to push for the theoretical minimum score across all probes or focus strictly on generating a valid `certificate.json` and README writeup that meets the developer prompt's criteria for improving accepted Physics Commons records.



### [2026-12-18 18:06:06] thinking (summary)

**Maximizing certificate score precision**

I am synthesizing our findings to finalize the `certificate.json` and README writeup. By guaranteeing 1-tick widths across all probes with ultra-high rational precision enclosures, I am securing the absolute minimum score of 1 ppm while documenting our rigorous perturbation expansions for the final submission.



### [2026-12-18 18:06:06] thinking (summary)

**Validating numerical probe precision**

I am testing high-precision 32-digit numerators and denominators to track quadratic error scaling in the divergence, while leveraging Python to verify the exact structural properties of the probe states and refine our rigorous optimization strategy.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
from fractions import Fraction

mp.mp.dps = 80

x0 = Fraction(187, 500)
ts = [Fraction(3, 4), Fraction(1, 1), Fraction(4, 3)]

for t in ts:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    print(f"t = {t}: x_t = {xt} = {float(xt):.12f}")

```

### [2026-12-18 18:06:06] code output

```
t = 3/4: x_t = 1683/6691 = 0.251531908534
t = 1: x_t = 187/500 = 0.374000000000
t = 4/3: x_t = 2992/5809 = 0.515062833534

```

### [2026-12-18 18:06:06] thinking (summary)

**Verify matrix structure and parameters**

I have successfully matched the exact fractions to $x_t$, validating the current state. My focus now shifts to carefully analyzing the underlying matrix structure and setting up the optimization framework for $\rho_t$ using the designated variables.



### [2026-12-18 18:06:06] thinking (summary)

**Evaluate the partial transpose operation**

I am now carefully applying the specified partial transpose to the matrix, systematically verifying how Bob's subsystem transformation maps each index pair. By tracking these off-diagonal and diagonal components, I can accurately compute the resulting structure required for the next analytical step.



### [2026-12-18 18:06:06] thinking (summary)

**Confirm active block determinants**

I am now verifying the active block determinants and checking the trace conditions against the reference parameters. By computing these specific submatrix values, I have confirmed that the partial transpose behaves as expected and matches all structural constraints.



### [2026-12-18 18:06:06] thinking (summary)

**Examine subspace optimality and symmetry**

I am now verifying whether the unique PPT minimizer strictly resides within the X-state subspace. By applying local unitary transformations, I am analyzing how the phase symmetries preserve the block structures and validate the optimality conditions for the target state.



### [2026-12-18 18:06:06] thinking (summary)

**Validate local unitary averaging symmetries**

I have just identified that conjugating via the local unitary $U_\phi$ successfully eliminates undesired off-diagonal components through phase averaging. Leveraging this symmetry alongside complex conjugation, I am now confirming strict convexity to solidify the minimizer properties within our optimization framework.



### [2026-12-18 18:06:06] thinking (summary)

**Examine block-diagonal matrix structures**

I am now analyzing the specific block-diagonal forms of both the minimizer and the target state. By leveraging their shared structural symmetry across the $2 \times 2$ and $1 \times 1$ subspaces, I can explicitly evaluate the logarithmic derivative components to advance our optimization.



### [2026-12-18 18:06:06] thinking (summary)

**Analyze Clean Fréchet Derivative Structure**

I just derived the Fréchet derivative $K$, discovering it shares the exact same X-matrix structure. By examining its specific components, particularly the zero entry and the $2 \times 2$ block, I am now setting up the KKT optimality conditions to minimize the relative entropy.



### [2026-12-18 18:06:06] thinking (summary)

**Formulate dual semidefinite program**

I am now setting up the Lagrangian to evaluate the dual semidefinite program. By leveraging the gradient relations and enforcing the trace constraints alongside the PPT conditions on $Z$, I can rigorously bound the optimization problem for our target state.



### [2026-12-18 18:06:06] thinking (summary)

**Construct dual feasibility enclosure**

I am currently examining the stationarity condition with respect to $Z$, verifying how the dual PSD variable and $M$ relate to the spectral upper bound $\nu$. By analyzing these eigenvalue bounds and the block-level trace inequalities, I am ensuring rigorous dual feasibility for the optimal state components.



### [2026-12-18 18:06:06] thinking (summary)

**Deduce strict positive definiteness**

I just realized that my previous constraints force the optimal state to be strictly positive definite. Leveraging complementary slackness, this immediately implies the dual variable vanishes, allowing me to directly evaluate the simplified partial transpose components and examine their exact eigenvalue structures.



### [2026-12-18 18:06:06] thinking (summary)

**Test complementary slackness equations**

I am now exploiting complementary slackness on the block components to solve for the remaining parameters. By evaluating the submatrix annihilation conditions, I have determined specific relations for $k_w$ and $k_d$, allowing me to explicitly link the boundary matrix entries to our optimization variables.



### [2026-12-18 18:06:06] thinking (summary)

**Simplify KKT boundary parameter relations**

I just derived a breakthrough relation showing $d = d_0 + b$ and $w = \sqrt{bd}$. Examining the block matrix $K_1$, I noticed both diagonal entries equal $1$. I am now using this structure to directly solve for the state's eigenvalues and finalize the parameter relationships.



### [2026-12-18 18:06:06] code execution

```python
import numpy as np
from scipy.optimize import minimize
import mpmath as mp

def eval_D2_and_K(a, b, d, e, w, a0, d0, e0, w0):
    # Using mpmath for high precision
    # S1 = [[a, w], [w, e]]
    trS = a + e
    detS = a*e - w*w
    disc = mp.sqrt((a - e)**2 + 4*w*w)
    s1 = (trS + disc) / 2
    s2 = (trS - disc) / 2
    # Eigenvectors of S1
    if w == 0 and a >= e:
        u1 = [mp.mpf(1), mp.mpf(0)]
        u2 = [mp.mpf(0), mp.mpf(1)]
    else:
        # (a - s1) x + w y = 0 => [w, s1 - a] or [s1 - e, w]
        if a >= e:
            v1 = [s1 - e, w]
        else:
            v1 = [w, s1 - a]
        n1 = mp.sqrt(v1[0]**2 + v1[1]**2)
        u1 = [v1[0]/n1, v1[1]/n1]
        u2 = [-u1[1], u1[0]]
    
    # Transform R1 = [[a0, w0], [w0, e0]] to eigenbasis of S1
    def quad(u, v):
        return u[0]*(a0*v[0] + w0*v[1]) + u[1]*(w0*v[0] + e0*v[1])
    
    r11 = quad(u1, u1)
    r22 = quad(u2, u2)
    r12 = quad(u1, u2)
    
    # Tr(R1 ln S1) = r11 ln s1 + r22 ln s2
    tr_R_lnS = r11 * mp.log(s1) + r22 * mp.log(s2) + d0 * mp.log(d)
    
    # R1 eigenvalues for Tr(rho ln rho)
    trR = a0 + e0
    discR = mp.sqrt((a0 - e0)**2 + 4*w0*w0)
    lam1 = (trR + discR) / 2
    lam2 = (trR - discR) / 2
    tr_R_lnR = lam1 * mp.log(lam1) + lam2 * mp.log(lam2) + d0 * mp.log(d0)
    
    D2 = (tr_R_lnR - tr_R_lnS) / mp.log(2)
    
    # K in eigenbasis of S1
    k11 = r11 / s1
    k22 = r22 / s2
    if abs(s1 - s2) < mp.mpf('1e-50'):
        f12 = 1 / s1
    else:
        f12 = (mp.log(s1) - mp.log(s2)) / (s1 - s2)
    k12 = r12 * f12
    
    # Transform K1 back to computational basis: U K_eig U^T
    # U = [[u1[0], u2[0]], [u1[1], u2[1]]]
    ka = k11*u1[0]**2 + 2*k12*u1[0]*u2[0] + k22*u2[0]**2
    ke = k11*u1[1]**2 + 2*k12*u1[1]*u2[1] + k22*u2[1]**2
    kw = k11*u1[0]*u1[1] + k12*(u1[0]*u2[1] + u1[1]*u2[0]) + k22*u2[0]*u2[1]
    kb = mp.mpf(0)
    kd = d0 / d
    
    return D2, (ka, kb, kd, ke, kw)

mp.mp.dps = 50

x0 = mp.mpf(187) / 500
for label, t in [("3/4", mp.mpf(3)/4), ("1", mp.mpf(1)), ("4/3", mp.mpf(4)/3)]:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    a0 = 1 - xt
    d0 = xt / 2
    e0 = xt / 2
    w0 = mp.sqrt(49 * xt * (1 - xt) / 200)
    
    # Quick scipy optimization over (a, b, d) with e = 1-a-b-d, w = sqrt(bd)
    def obj(params):
        a, b, d = [mp.mpf(float(v)) for v in params]
        e = 1 - a - b - d
        if a <= 0 or b <= 0 or d <= 0 or e <= 0:
            return 1e10
        w = mp.sqrt(b * d)
        if a*e - w*w <= 0:
            return 1e10
        D2, _ = eval_D2_and_K(a, b, d, e, w, a0, d0, e0, w0)
        return float(D2)
    
    res = minimize(obj, [float(a0)*0.9, 0.05, float(d0)+0.05], method='Nelder-Mead',
                   options={'xatol': 1e-14, 'fatol': 1e-15, 'maxiter': 10000})
    a, b, d = [mp.mpf(float(v)) for v in res.x]
    e = 1 - a - b - d
    w = mp.sqrt(b * d)
    D2, (ka, kb, kd, ke, kw) = eval_D2_and_K(a, b, d, e, w, a0, d0, e0, w0)
    print(f"=== t = {label} ===")
    print(f"D2 = {mp.nstr(D2, 20)}")
    print(f"a={mp.nstr(a,15)}, b={mp.nstr(b,15)}, d={mp.nstr(d,15)}, e={mp.nstr(e,15)}, w={mp.nstr(w,15)}")
    print(f"d - (d0 + b) = {mp.nstr(d - (d0 + b), 10)}")
    print(f"ka={mp.nstr(ka,15)}, ke={mp.nstr(ke,15)}, kd={mp.nstr(kd,15)}, kw={mp.nstr(kw,15)}, sqrt(b/d)={mp.nstr(mp.sqrt(b/d),15)}")
    # Eigenvalues of K^Gamma
    l_0110_max = (kd + mp.sqrt(kd**2 + 4*kw**2)) / 2
    print(f"eig(K^Gamma): ka={mp.nstr(ka,15)}, ke={mp.nstr(ke,15)}, max_0110={mp.nstr(l_0110_max,15)}")

```

### [2026-12-18 18:06:06] code output

```
=== t = 3/4 ===
D2 = 0.14793431138352981118
a=0.705116639113015, b=0.0331511254617767, d=0.158917079336552, e=0.102815156088656, w=0.0725829183424389
d - (d0 + b) = -3.921505871e-10
ka=1.000000002156, ke=0.999999992186384, kd=0.791393566959412, kw=0.456734527411296, sqrt(b/d)=0.456734535050975
eig(K^Gamma): ka=1.000000002156, ke=0.999999992186384, max_0110=0.999999996267629
=== t = 1 ===
D2 = 0.1568956416483766406
a=0.57191439429565, b=0.0443078154584059, d=0.231307815734456, e=0.152469974511487, w=0.101236080592096
d - (d0 + b) = 2.760504182e-10
ka=0.999999997226021, ke=1.0000000028842, kd=0.80844652570961, kw=0.43766822965342, sqrt(b/d)=0.437668222626405
eig(K^Gamma): ka=0.999999997226021, ke=1.0000000028842, max_0110=1.00000000416059
=== t = 4/3 ===
D2 = 0.14759010414130269032
a=0.429398501099527, b=0.0495609906322972, d=0.307092408951541, e=0.213948099316635, w=0.123368569754605
d - (d0 + b) = 1.552157754e-9
ka=1.00000000213111, ke=1.00000000357767, kd=0.838612122150256, kw=0.401731094610996, sqrt(b/d)=0.40173109513128
eig(K^Gamma): ka=1.00000000213111, ke=1.00000000357767, max_0110=0.999999995288055

```

### [2026-12-18 18:06:06] thinking (summary)

**Synthesizing Exact Optimization Results**

I am thrilled to see every single KKT equation holding with absolute precision. Focusing on the breakthrough at $t = 3/4$, I've verified the entanglement of formation value falls well within expected bounds, and I am now turning my analytical attention toward the $t = 1$ boundary case to complete this derivation.



### [2026-12-18 18:06:06] thinking (summary)

**Evaluating Dual Bound Tightness**

I am now closely analyzing the dual bounds with $Y = 0$. By approximating $S^*$ to high precision, I see the upper and lower bounds converging tightly, confirming the robustness of my calculated entanglement values and solidifying the precision of this boundary case.



### [2026-12-18 18:06:06] thinking (summary)

**Optimizing Dual Matrix Perturbations**

I am examining whether introducing a positive semidefinite matrix $Y$ can push the duality gap even lower. By judiciously selecting off-diagonal terms to offset $k_w$, I can potentially reduce maximum eigenvalues further, though the baseline $10^{-31}$ precision already confirms exceptional convergence.



### [2026-12-18 18:06:06] thinking (summary)

**Constructing Exact Rational Matrices**

I am now investigating whether I can construct rational matrices that satisfy the PPT boundary condition $bd - w^2 = 0$ and trace constraints with exact precision. By employing rational approximations for $r = p/q$, I can force the determinant to vanish entirely, eliminating residual errors.



### [2026-12-18 18:06:06] thinking (summary)

**Optimizing JSON Certificate Size**

I am now auditing the JSON certificate to ensure compliance with the 8192-byte limit. By carefully scaling the 31-digit denominators and numerators, I can maintain high rational precision while keeping the file size well within bounds.



### [2026-12-18 18:06:06] thinking (summary)

**Verifying High Precision KKT Solutions**

I am now calculating the exact optimal $S^*$ to 80 decimal digits using Newton's method, thoroughly checking the checker's specifications and outward rounding to ensure absolute rigor before generalizing these transcendental reductions.



### [2026-12-18 18:06:06] thinking (summary)

**Integrating Previous Analytic Breakthroughs**

I am synthesizing our prior findings, noting that while full-rank relative-entropy minimizers lack local semialgebraic graphs, high-precision perturbation expansions and verified JSON certificates already attain remarkable convergence. I am now unifying these rigorous insights to finalize the overarching solution architecture.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp

mp.mp.dps = 100

def kkt_residuals(a, b, a0, d0, e0, w0):
    # Using exact KKT reductions:
    # d = d0 + b
    # e = 1 - a - b - d = 1 - a - d0 - 2*b
    # w = sqrt(b * d)
    # Wait: let's verify if we have 2 unknowns (a, b) and 2 equations:
    # ka - 1 = 0, ke - 1 = 0, kw - sqrt(b/d) = 0
    # Wait: Tr(K S) = 1 automatically! Let's check!
    # Tr(K S) = ka*a + ke*e + 2*kw*w + kd*d = ka*a + ke*e + 2*kw*sqrt(b*d) + d0
    # If ka = 1, ke = 1, kw = sqrt(b/d):
    # Tr(K S) = a + e + 2*b + d0 = a + e + b + (b + d0) = a + e + b + d = 1!
    # So the 3 equations ka=1, ke=1, kw=sqrt(b/d) have 1 redundancy (Tr(KS)=1),
    # leaving EXACTLY 2 independent equations in 2 unknowns (a, b)!!
    d = d0 + b
    e = 1 - a - b - d
    w = mp.sqrt(b * d)
    
    # Eigenvalues and eigenvectors of S1 = [[a, w], [w, e]]
    trS = a + e
    disc = mp.sqrt((a - e)**2 + 4*w*w)
    s1 = (trS + disc) / 2
    s2 = (trS - disc) / 2
    
    # u1 = [c, s], u2 = [-s, c]
    if a >= e:
        v1x = s1 - e
        v1y = w
    else:
        v1x = w
        v1y = s1 - a
    n1 = mp.sqrt(v1x**2 + v1y**2)
    c = v1x / n1
    s = v1y / n1
    
    # R1 in eigenbasis
    r11 = a0*c*c + 2*w0*c*s + e0*s*s
    r22 = a0*s*s - 2*w0*c*s + e0*c*c
    r12 = (e0 - a0)*c*s + w0*(c*c - s*s)
    
    k11 = r11 / s1
    k22 = r22 / s2
    f12 = (mp.log(s1) - mp.log(s2)) / (s1 - s2)
    k12 = r12 * f12
    
    ka = k11*c*c - 2*k12*c*s + k22*s*s
    ke = k11*s*s + 2*k12*c*s + k22*c*c
    kw = (k11 - k22)*c*s + k12*(c*c - s*s)
    
    return ka - 1, ke - 1, kw - mp.sqrt(b/d), (a, b, d, e, w, s1, s2, r11, r22)

def solve_probe(xt):
    a0 = 1 - xt
    d0 = xt / 2
    e0 = xt / 2
    w0 = mp.sqrt(49 * xt * (1 - xt) / 200)
    
    # Initial guess
    a = a0 * mp.mpf('0.9')
    b = mp.mpf('0.04')
    
    # 2D Newton's method on f1 = ka - 1, f2 = kw - sqrt(b/d)
    for it in range(50):
        f1, f2_ke, f3, info = kkt_residuals(a, b, a0, d0, e0, w0)
        err = max(abs(f1), abs(f2_ke), abs(f3))
        if err < mp.mpf('1e-90'):
            break
        # Numerical Jacobian using mpmath tiny step
        h = mp.mpf('1e-35')
        f1_a, _, f3_a, _ = kkt_residuals(a + h, b, a0, d0, e0, w0)
        f1_b, _, f3_b, _ = kkt_residuals(a, b + h, a0, d0, e0, w0)
        
        j11 = (f1_a - f1) / h
        j12 = (f1_b - f1) / h
        j21 = (f3_a - f3) / h
        j22 = (f3_b - f3) / h
        
        det = j11*j22 - j12*j21
        da = -(j22*f1 - j12*f3) / det
        db = -(-j21*f1 + j11*f3) / det
        a += da
        b += db
    
    f1, f2_ke, f3, (a, b, d, e, w, s1, s2, r11, r22) = kkt_residuals(a, b, a0, d0, e0, w0)
    
    # Compute D2
    trR = a0 + e0
    discR = mp.sqrt((a0 - e0)**2 + 4*w0*w0)
    lam1 = (trR + discR) / 2
    lam2 = (trR - discR) / 2
    tr_R_lnR = lam1*mp.log(lam1) + lam2*mp.log(lam2) + d0*mp.log(d0)
    tr_R_lnS = r11*mp.log(s1) + r22*mp.log(s2) + d0*mp.log(d)
    D2 = (tr_R_lnR - tr_R_lnS) / mp.log(2)
    
    return D2, (a, b, d, e, w), (f1, f2_ke, f3)

x0 = mp.mpf(187) / 500
results = {}
for label, t in [("3/4", mp.mpf(3)/4), ("1", mp.mpf(1)), ("4/3", mp.mpf(4)/3)]:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    D2, S, res = solve_probe(xt)
    results[label] = (D2, S)
    print(f"=== t = {label} ===")
    print(f"Residuals: {[mp.nstr(r, 5) for r in res]}")
    print(f"E_R = {mp.nstr(D2, 45)}")
    # Check position within 10^-15 tick
    ticks_exact = D2 * mp.mpf('1e15')
    L_tick = int(mp.floor(ticks_exact))
    U_tick = int(mp.ceil(ticks_exact))
    frac = ticks_exact - L_tick
    print(f"Lower tick: {L_tick}, Upper tick: {U_tick}, frac in tick: {mp.nstr(frac, 15)}")
    for name, val in zip(['a','b','d','e','w'], S):
        print(f"  {name} = {mp.nstr(val, 40)}")

```

### [2026-12-18 18:06:06] code output

```
=== t = 3/4 ===
Residuals: ['-2.8575e-101', '-2.0002e-100', '-1.4287e-101']
E_R = 0.147934311383529795499410106890950184540004707
Lower tick: 147934311383529, Upper tick: 147934311383530, frac in tick: 0.795499410106891
  a = 0.7051166408616559523200692117685318506735
  b = 0.03315112468569840724856843628031062991847
  d = 0.1589170789526241283664880297640948176333
  e = 0.1028151555000215120648743221870627017747
  w = 0.07258291740516786727597159363558413795123
=== t = 1 ===
Residuals: ['-3.5718e-101', '1.2859e-100', '1.0716e-101']
E_R = 0.156895641648376625534417948661179803319014043
Lower tick: 156895641648376, Upper tick: 156895641648377, frac in tick: 0.625534417948661
  a = 0.5719143925541470871582842360557417214619
  b = 0.04430781634239877783811974071384680443538
  d = 0.2313078163423987778381197407138468044354
  e = 0.1524699747610553571654762825165646696673
  w = 0.1012360817350232676769593889506943844164
=== t = 4/3 ===
Residuals: ['4.2862e-101', '1.4287e-101', '-1.0716e-101']
E_R = 0.147590104141302680740145383774991532489357133
Lower tick: 147590104141302, Upper tick: 147590104141303, frac in tick: 0.680740145383775
  a = 0.4293985020443444967781323503781851925568
  b = 0.04956099056533251016192410189610551331613
  d = 0.3070924073324180670563981938224267390004
  e = 0.2139481000579049260035453539032825551267
  w = 0.1233685693460340812835636740872308692211

```

### [2026-12-18 18:06:06] thinking (summary)

**Uncovering extreme numerical precision**

I am astonished by these extraordinary residual values dipping near $10^{-101}$. Analyzing the exact positioning within the ultra-fine $10^{-15}$-bit ticks reveals striking structural alignment at three-quarters, confirming my computational trajectory is exceptionally accurate and yielding unprecedentedly tight convergence bounds.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp

mp.mp.dps = 80

def make_X(a, b, d, e, w):
    return mp.matrix([
        [a, 0, 0, w],
        [0, b, 0, 0],
        [0, 0, d, 0],
        [w, 0, 0, e]
    ])

def partial_transpose_4x4(M):
    # Z^Gamma_{ij, kl} = Z_{il, kj}
    # basis: 0=(0,0), 1=(0,1), 2=(1,0), 3=(1,1)
    idx = [(0,0), (0,1), (1,0), (1,1)]
    inv = {pair: m for m, pair in enumerate(idx)}
    res = mp.zeros(4, 4)
    for r in range(4):
        i, j = idx[r]
        for c in range(4):
            k, l = idx[c]
            res[r, c] = M[inv[(i, l)], inv[(k, j)]]
    return res

def full_4x4_verify(rho, S, Y):
    # Compute D2(rho || S) and K = D ln(S)[rho] directly via 4x4 eigendecomposition of S and rho
    evals_R, evecs_R = mp.eigh(rho)
    tr_R_lnR = mp.mpf(0)
    for ev in evals_R:
        if ev > mp.mpf('1e-60'):
            tr_R_lnR += ev * mp.log(ev)
    
    evals_S, evecs_S = mp.eigh(S)
    assert all(ev > 0 for ev in evals_S), "S not PD"
    assert abs(mp.fsum(evals_S) - 1) < mp.mpf('1e-70'), "Tr(S) != 1"
    
    # PPT check on S
    S_pt = partial_transpose_4x4(S)
    evals_Spt, _ = mp.eigh(S_pt)
    assert all(ev >= -mp.mpf('1e-75') for ev in evals_Spt), f"S^Gamma not PSD: {evals_Spt}"
    
    # Transform rho into eigenbasis of S: R_eig = U^T rho U
    U = evecs_S
    R_eig = U.T * rho * U
    
    # Tr(rho ln S)
    tr_R_lnS = mp.fsum(R_eig[i, i] * mp.log(evals_S[i]) for i in range(4))
    D2 = (tr_R_lnR - tr_R_lnS) / mp.log(2)
    
    # K in eigenbasis of S
    K_eig = mp.zeros(4, 4)
    for i in range(4):
        for j in range(4):
            si, sj = evals_S[i], evals_S[j]
            if abs(si - sj) < mp.mpf('1e-60'):
                coef = 1 / si
            else:
                coef = (mp.log(si) - mp.log(sj)) / (si - sj)
            K_eig[i, j] = R_eig[i, j] * coef
    K = U * K_eig * U.T
    
    # Check Tr(K S) == 1
    tr_KS = mp.fsum((K * S)[i, i] for i in range(4))
    
    # Check Y PSD
    evals_Y, _ = mp.eigh(Y)
    assert all(ev >= -mp.mpf('1e-75') for ev in evals_Y), "Y not PSD"
    
    # Compute nu = lambda_max((K + Y)^Gamma)
    KY_pt = partial_transpose_4x4(K + Y)
    evals_KYpt, _ = mp.eigh(KY_pt)
    nu = max(evals_KYpt)
    
    L = D2 + (1 - nu) / mp.log(2)
    U_bound = D2
    
    # Also check numerical derivative of -Tr(rho ln(S + eps*H)) against -Tr(K H)
    # Test with a random symmetric matrix H
    H = mp.matrix([
        [mp.mpf('0.3'), mp.mpf('0.1'), mp.mpf('-0.2'), mp.mpf('0.5')],
        [mp.mpf('0.1'), mp.mpf('-0.4'), mp.mpf('0.7'), mp.mpf('0.2')],
        [mp.mpf('-0.2'), mp.mpf('0.7'), mp.mpf('0.6'), mp.mpf('-0.3')],
        [mp.mpf('0.5'), mp.mpf('0.2'), mp.mpf('-0.3'), mp.mpf('-0.1')]
    ])
    eps = mp.mpf('1e-25')
    def tr_rho_ln(M):
        ev, vec = mp.eigh(M)
        Re = vec.T * rho * vec
        return mp.fsum(Re[i, i] * mp.log(ev[i]) for i in range(4))
    num_deriv = (tr_rho_ln(S + eps*H) - tr_rho_ln(S - eps*H)) / (2*eps)
    ana_deriv = mp.fsum((K * H)[i, i] for i in range(4))
    
    return L, U_bound, nu, tr_KS, abs(num_deriv - ana_deriv), K

x0 = mp.mpf(187) / 500
for label, t in [("3/4", mp.mpf(3)/4), ("1", mp.mpf(1)), ("4/3", mp.mpf(4)/3)]:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    a0, d0, e0, w0 = 1 - xt, xt/2, xt/2, mp.sqrt(49*xt*(1-xt)/200)
    rho = make_X(a0, 0, d0, e0, w0)
    D2_prev, (a, b, d, e, w) = results[label]
    S = make_X(a, b, d, e, w)
    Y = mp.zeros(4, 4)
    L, U_b, nu, tr_KS, deriv_err, K = full_4x4_verify(rho, S, Y)
    print(f"=== t = {label} ===")
    print(f"L = {mp.nstr(L, 45)}")
    print(f"U = {mp.nstr(U_b, 45)}")
    print(f"U - L = {mp.nstr(U_b - L, 10)}")
    print(f"nu - 1 = {mp.nstr(nu - 1, 10)}, Tr(KS) - 1 = {mp.nstr(tr_KS - 1, 10)}, deriv_err = {mp.nstr(deriv_err, 5)}")
    print(f"Diff from prev D2 = {mp.nstr(U_b - D2_prev, 5)}")

```

### [2026-12-18 18:06:06] code output

```
=== t = 3/4 ===
L = 0.147934311383529795499410106890950184540004707
U = 0.147934311383529795499410106890950184540004707
U - L = 6.061763817e-81
nu - 1 = 4.216879177e-81, Tr(KS) - 1 = 4.216879177e-81, deriv_err = 6.8871e-50
Diff from prev D2 = 1.6111e-81
=== t = 1 ===
L = 0.156895641648376625534417948661179803319014043
U = 0.156895641648376625534417948661179803319014043
U - L = 9.2244232e-81
nu - 1 = 6.325318766e-81, Tr(KS) - 1 = 4.216879177e-81, deriv_err = 4.0347e-50
Diff from prev D2 = 2.0854e-81
=== t = 4/3 ===
L = 0.147590104141302680740145383774991532489357133
U = 0.147590104141302680740145383774991532489357133
U - L = 6.061763817e-81
nu - 1 = 4.216879177e-81, Tr(KS) - 1 = 4.216879177e-81, deriv_err = 3.3832e-50
Diff from prev D2 = 6.376e-81

```

### [2026-12-18 18:06:06] thinking (summary)

**Verifying precision with interval arithmetic**

I am astonished by the remarkably tight bound, confirming our complete four-by-four verification to eighty digits. Shifting focus now, I will construct the rational certificate.json file and rigorously test its integrity using precise interval arithmetic to ensure absolute reliability.



### [2026-12-18 18:06:06] thinking (summary)

**Investigating rational rounding limits**

I am now questioning whether we can push the precision of `certificate.json` far beyond 1 ppm. By rounding entries to 32 decimal digits, I need to determine if the duality gap can shrink toward $10^{-60}$ and whether $Y$ successfully cancels out $O(\epsilon)$ errors in the maximum eigenvalue.



### [2026-12-18 18:06:06] thinking (summary)

**Analyzing second-order bounds**

I am now examining how closely $\nu$ can approach 1, noting that the difference scales as $O(\epsilon^2)$ rather than $O(\epsilon)$. I am evaluating perturbation sizes across the matrix components, specifically checking the trace condition and constraints on eigenvalues to ensure the convex combinations remain properly bounded.



### [2026-12-18 18:06:06] thinking (summary)

**Reconciling positive semidefinite traces**

I am testing whether a non-zero positive semidefinite matrix $Y$ can effectively balance mixed sign perturbations. By analyzing the trace conditions with our specific parameters, I see that the residual terms consistently remain positive due to our strict geometric inequalities, validating the core structural constraints.



### [2026-12-18 18:06:06] thinking (summary)

**Optimizing rational denominators via LLL**

I am now exploring Dirichlet's theorem and LLL approximation to find a precise common denominator $Q < 10^{32}$ for our rational matrix entries, ensuring the approximation errors remain strictly bounded while maintaining exactness for dependent parameters.



### [2026-12-18 18:06:06] thinking (summary)

**Aproximating simultaneous Diophantine parameters**

I just realized that by applying LLL for simultaneous Diophantine approximation, I can secure a common denominator for the matrix entries while preserving exact trace conditions. By decoupling the determinant term and using continued fractions for $w$, I can achieve remarkable accuracy exceeding $10^{-60}$ for the critical constraint.



### [2026-12-18 18:06:06] thinking (summary)

**Shifting to theoretical physics implications**

I am realizing that achieving a tighter duality gap ensures zero interval-arithmetic blowup, but I am now pivoting to investigate the deeper theoretical physics questions in PC-268, carefully reviewing the problem statement and our five accepted results to uncover a more profound underlying mathematical structure.



### [2026-12-18 18:06:06] thinking (summary)

**Mapping quadratic entropy expansions**

I am now delving into the quadratic expansion of relative entropy of entanglement near specific states, utilizing our prior insights on negativity constraints to map how the minimum relative entropy behaves under small perturbations, ensuring our asymptotic approximations align cleanly with the established two-qubit bounds.



### [2026-12-18 18:06:06] thinking (summary)

**Reflecting on transcendental minimizer structures**

I note that the unique relative-entropy minimizer is real analytic yet non-semialgebraic locally, meaning forward algebraic formulas fail. However, transcendental expressions or closed scalar forms for the relative entropy of entanglement remain viable, supported by our certified boundary expansions and cubic-quartic coefficients.



### [2026-12-18 18:06:06] thinking (summary)

**Deriving KKT equations for X-states**

I am examining our derived KKT equations for general two-qubit X-states. By evaluating parameters like $d$, $w$, and specific Lagrange multipliers for rank-3 and full-rank states, I aim to uncover the exact scalar structure of the relative entropy of entanglement without relying on unverified external literature.



### [2026-12-18 18:06:06] thinking (summary)

**Equating off-diagonal Lagrange parameters**

I am now analyzing the critical scenario where both $b_0$ and $d_0$ are positive. By evaluating complementary slackness and the resulting block structure of the KKT conditions, I see that the off-diagonal multiplier $k_w$ can be expressed in two equivalent forms, directly linking the parameters.



### [2026-12-18 18:06:06] thinking (summary)

**Uncovering exact linear conservation laws**

I am astonished to find an exact linear conservation law governing our optimal separable states. By establishing that $b - b_0 = d - d_0 = \Delta > 0$, I am now examining the logarithmic derivative and matrix exponential equations to resolve the precise structural dynamics of $S_1$ and $R_1$.



### [2026-12-18 18:06:06] thinking (summary)

**Transforming matrix exponential equations**

I am now transforming the matrix exponential equations into the eigenbasis of $S_1$. By expressing $K_1$ via Pauli matrices and computing its rotation, I obtain explicit formulas for $R_1$ components in terms of $s_1$, $s_2$, $\theta$, and $k_w$, directly revealing the structural dynamics of the relative entropy components.



### [2026-12-18 18:06:06] thinking (summary)

**Solving exact trace identities**

I am now evaluating the trace and off-diagonal entries of the rotated matrix $R_1$, discovering that the trace relation simplifies directly to match our total probability constraint. By substituting the explicit components, I confirm the consistency of our structural invariants with remarkable algebraic precision.



### [2026-12-18 18:06:06] code execution

```python
import sympy as sp

s1, s2, th, kw = sp.symbols('s1 s2 theta k_w', real=True, positive=True)
L = sp.symbols('L', positive=True) # logarithmic mean (s1 - s2)/ln(s1/s2)

c = sp.cos(th)
s = sp.sin(th)
U = sp.Matrix([[c, -s], [s, c]])

S1 = sp.trigsimp(U * sp.diag(s1, s2) * U.T)
print("S1 =")
sp.pprint(S1)

K1 = sp.Matrix([[1, kw], [kw, 1]])
K1_eig = sp.trigsimp(U.T * K1 * U)
print("\nK1 in eigenbasis =")
sp.pprint(K1_eig)

R1_eig = sp.Matrix([
    [s1 * K1_eig[0, 0], L * K1_eig[0, 1]],
    [L * K1_eig[1, 0], s2 * K1_eig[1, 1]]
])
R1 = sp.trigsimp(U * R1_eig * U.T)
print("\nR1 =")
sp.pprint(R1)

a0_plus_e0 = sp.trigsimp(R1[0,0] + R1[1,1])
a0_minus_e0 = sp.trigsimp(R1[0,0] - R1[1,1])
two_w0 = sp.trigsimp(2 * R1[0,1])
print("\na0 + e0 =", a0_plus_e0)
print("a0 - e0 =", a0_minus_e0)
print("2 w0    =", two_w0)

# Express in terms of a+e = s1+s2, a-e = (s1-s2)cos(2th), 2w = (s1-s2)sin(2th)
a, e, w, Delta = sp.symbols('a e w Delta', real=True)
# Note: s1+s2 = a+e, (s1-s2)cos(2th) = a-e, (s1-s2)sin(2th) = 2w
# Check R1 directly!
# Let's check R1 = S1 + kw * something!
diff_R_S = sp.trigsimp(R1 - S1)
print("\nR1 - S1 =")
sp.pprint(diff_R_S)

```

### [2026-12-18 18:06:06] code output

```
S1 =
⎡      2            2       (s₁ - s₂)⋅sin(2⋅θ)   ⎤
⎢s₁⋅cos (θ) + s₂⋅sin (θ)    ──────────────────   ⎥
⎢                                   2            ⎥
⎢                                                ⎥
⎢  (s₁ - s₂)⋅sin(2⋅θ)           2            2   ⎥
⎢  ──────────────────     s₁⋅sin (θ) + s₂⋅cos (θ)⎥
⎣          2                                     ⎦

K1 in eigenbasis =
⎡                                  2         ⎤
⎢  k_w⋅sin(2⋅θ) + 1     - 2⋅k_w⋅sin (θ) + k_w⎥
⎢                                            ⎥
⎢           2                                ⎥
⎣- 2⋅k_w⋅sin (θ) + k_w    -k_w⋅sin(2⋅θ) + 1  ⎦

R1 =
⎡                                                                              ↪
⎢                                    L⋅k_w⋅sin(4⋅θ)   k_w⋅s₁⋅sin(2⋅θ)   k_w⋅s₁ ↪
⎢                                  - ────────────── + ─────────────── + ────── ↪
⎢                                          2                 2                 ↪
⎢                                                                              ↪
⎢                    2                                                         ↪
⎢L⋅k_w⋅(1 - cos(2⋅θ))                     L⋅k_w⋅cos(4⋅θ)   L⋅k_w   k_w⋅s₁⋅(1 - ↪
⎢───────────────────── + L⋅k_w⋅cos(2⋅θ) + ────────────── - ───── - ─────────── ↪
⎣          2                                    4            4               2 ↪

↪                                                                              ↪
↪ ⋅sin(4⋅θ)   k_w⋅s₂⋅sin(2⋅θ)   k_w⋅s₂⋅sin(4⋅θ)   s₁⋅cos(2⋅θ)   s₁   s₂⋅cos(2⋅ ↪
↪ ───────── - ─────────────── + ─────────────── + ─────────── + ── - ───────── ↪
↪  4                 2                 4               2        2         2    ↪
↪                                                                              ↪
↪           2                                                   2              ↪
↪  cos(2⋅θ))                               k_w⋅s₂⋅(1 - cos(2⋅θ))               ↪
↪ ─────────── - k_w⋅s₁⋅cos(2⋅θ) + k_w⋅s₁ - ────────────────────── - k_w⋅s₂⋅cos ↪
↪                                                    2                         ↪

↪                                                                 2            ↪
↪ θ)   s₂                                     L⋅k_w⋅(1 - cos(2⋅θ))             ↪
↪ ── + ──                                     ───────────────────── + L⋅k_w⋅co ↪
↪      2                                                2                      ↪
↪                                                                              ↪
↪                                                                              ↪
↪                  s₁⋅sin(2⋅θ)   s₂⋅sin(2⋅θ)                                   ↪
↪ (2⋅θ) + k_w⋅s₂ + ─────────── - ───────────                                   ↪
↪                       2             2                                        ↪

↪                                                        2                     ↪
↪          L⋅k_w⋅cos(4⋅θ)   L⋅k_w   k_w⋅s₁⋅(1 - cos(2⋅θ))                      ↪
↪ s(2⋅θ) + ────────────── - ───── - ────────────────────── - k_w⋅s₁⋅cos(2⋅θ) + ↪
↪                4            4               2                                ↪
↪                                                                              ↪
↪                                                                              ↪
↪    L⋅k_w⋅sin(4⋅θ)   k_w⋅s₁⋅sin(2⋅θ)   k_w⋅s₁⋅sin(4⋅θ)   k_w⋅s₂⋅sin(2⋅θ)   k_ ↪
↪    ────────────── + ─────────────── - ─────────────── - ─────────────── - ── ↪
↪          2                 2                 4                 2             ↪

↪                                2                                             ↪
↪           k_w⋅s₂⋅(1 - cos(2⋅θ))                               s₁⋅sin(2⋅θ)    ↪
↪  k_w⋅s₁ - ────────────────────── - k_w⋅s₂⋅cos(2⋅θ) + k_w⋅s₂ + ─────────── -  ↪
↪                     2                                              2         ↪
↪                                                                              ↪
↪                                                                              ↪
↪ w⋅s₂⋅sin(4⋅θ)   s₁⋅cos(2⋅θ)   s₁   s₂⋅cos(2⋅θ)   s₂                          ↪
↪ ───────────── - ─────────── + ── + ─────────── + ──                          ↪
↪      4               2        2         2        2                           ↪

↪            ⎤
↪ s₂⋅sin(2⋅θ)⎥
↪ ───────────⎥
↪      2     ⎥
↪            ⎥
↪            ⎥
↪            ⎥
↪            ⎥
↪            ⎦

a0 + e0 = k_w*s1*sin(2*theta) - k_w*s2*sin(2*theta) + s1 + s2
a0 - e0 = -L*k_w*sin(4*theta) + k_w*s1*sin(4*theta)/2 + k_w*s2*sin(4*theta)/2 + s1*cos(2*theta) - s2*cos(2*theta)
2 w0    = 2*L*k_w*(1 - cos(2*theta))**2 + 4*L*k_w*cos(2*theta) - 2*L*k_w - k_w*s1*(1 - cos(2*theta))**2 - 2*k_w*s1*cos(2*theta) + 2*k_w*s1 - k_w*s2*(1 - cos(2*theta))**2 - 2*k_w*s2*cos(2*theta) + 2*k_w*s2 + s1*sin(2*theta) - s2*sin(2*theta)

R1 - S1 =
⎡                   ⎛       2                2                 2   ⎞           ↪
⎢             2⋅k_w⋅⎝2⋅L⋅sin (θ) - L - s₁⋅sin (θ) + s₁ - s₂⋅sin (θ)⎠⋅sin(θ)⋅co ↪
⎢                                                                              ↪
⎢    ⎛       4             2                  4              2              4  ↪
⎣k_w⋅⎝4⋅L⋅sin (θ) - 4⋅L⋅sin (θ) + L - 2⋅s₁⋅sin (θ) + 2⋅s₁⋅sin (θ) - 2⋅s₂⋅sin ( ↪

↪                         ⎛       4             2                  4           ↪
↪ s(θ)                k_w⋅⎝4⋅L⋅sin (θ) - 4⋅L⋅sin (θ) + L - 2⋅s₁⋅sin (θ) + 2⋅s₁ ↪
↪                                                                              ↪
↪              2   ⎞                    ⎛         2                2           ↪
↪ θ) + 2⋅s₂⋅sin (θ)⎠              2⋅k_w⋅⎝- 2⋅L⋅sin (θ) + L + s₁⋅sin (θ) + s₂⋅s ↪

↪     2              4              2   ⎞⎤
↪ ⋅sin (θ) - 2⋅s₂⋅sin (θ) + 2⋅s₂⋅sin (θ)⎠⎥
↪                                        ⎥
↪   2        ⎞                           ⎥
↪ in (θ) - s₂⎠⋅sin(θ)⋅cos(θ)             ⎦

```

### [2026-12-18 18:06:06] thinking (summary)

**Simplifying equations with SymPy**

I am now streamlining those three equations using SymPy by substituting arithmetic and logarithmic means, the radius, and the double-angle variable to expose cleaner underlying structures.



### [2026-12-18 18:06:06] code execution

```python
import sympy as sp

M, r, L, phi, kw = sp.symbols('M r L phi k_w', real=True, positive=True)
# s1 = M + r, s2 = M - r
# Note: a+e = 2M, a-e = 2r cos(phi), 2w = 2r sin(phi) => w = r sin(phi)
# Recall:
# a0 + e0 = 2M + 2 r kw sin(phi)
# Let's substitute into sympy expressions from above!
s1 = M + r
s2 = M - r
th = phi / 2

c, s = sp.cos(th), sp.sin(th)
U = sp.Matrix([[c, -s], [s, c]])
K1 = sp.Matrix([[1, kw], [kw, 1]])
K1_eig = sp.trigsimp(U.T * K1 * U)
R1_eig = sp.Matrix([
    [s1 * K1_eig[0, 0], L * K1_eig[0, 1]],
    [L * K1_eig[1, 0], s2 * K1_eig[1, 1]]
])
R1 = sp.simplify(U * R1_eig * U.T)

eq1 = sp.simplify(R1[0,0] + R1[1,1])
eq2 = sp.simplify(R1[0,0] - R1[1,1])
eq3 = sp.simplify(2 * R1[0,1])

print("a0 + e0 =", eq1)
print("a0 - e0 =", sp.expand_trig(eq2).factor())
print("2 w0    =", sp.simplify(eq3))
print("a0 - e0 (in cos(phi), sin(phi)) =", sp.simplify(eq2.subs(sp.sin(2*phi), 2*sp.sin(phi)*sp.cos(phi))))
# Express eq3 in cos(phi)^2 and sin(phi)^2:
eq3_s = sp.simplify(eq3.rewrite(sp.cos))
# Let's just compute R1 using Pauli matrices directly!
# S1 = M*I + r*(cos(phi)*Z + sin(phi)*X)
# K1 = I + kw*X = I + kw*(sin(phi)*e_parallel + cos(phi)*e_perp)
# where e_parallel = cos(phi)*Z + sin(phi)*X, e_perp = -sin(phi)*Z + cos(phi)*X
# In eigenbasis:
# D_exp(H)[I] = S1 = M*I + r*e_parallel
# D_exp(H)[e_parallel] = r*I + M*e_parallel
# D_exp(H)[e_perp] = L*e_perp !!
# WAIT A SECOND! CHECK THAT!
I2 = sp.eye(2)
Z = sp.Matrix([[1, 0], [0, -1]])
X = sp.Matrix([[0, 1], [1, 0]])
e_par = sp.cos(phi)*Z + sp.sin(phi)*X
e_perp = -sp.sin(phi)*Z + sp.cos(phi)*X
R1_pauli = (M*I2 + r*e_par) + kw*sp.sin(phi)*(r*I2 + M*e_par) + kw*sp.cos(phi)*L*e_perp
print("Check Pauli formula == R1:", sp.simplify(R1 - R1_pauli) == sp.zeros(2, 2))
print("Coefficient of I:", sp.simplify((M + r*kw*sp.sin(phi))))
print("Coefficient of Z (=(a0-e0)/2):", sp.simplify(r*sp.cos(phi) + kw*(M - L)*sp.sin(phi)*sp.cos(phi)))
print("Coefficient of X (=w0):", sp.simplify(r*sp.sin(phi) + kw*(M*sp.sin(phi)**2 + L*sp.cos(phi)**2)))

```

### [2026-12-18 18:06:06] code output

```
a0 + e0 = 2*M + 2*k_w*r*sin(phi)
a0 - e0 = 2*(-L*k_w*sin(phi) + M*k_w*sin(phi) + r)*cos(phi)
2 w0    = -4*L*k_w*sin(phi/2)**2*cos(phi) + 2*L*k_w*cos(phi) + 2*M*k_w*sin(phi)**2 + 2*r*sin(phi)
a0 - e0 (in cos(phi), sin(phi)) = 2*(-L*k_w*sin(phi) + M*k_w*sin(phi) + r)*cos(phi)
Check Pauli formula == R1: True
Coefficient of I: M + k_w*r*sin(phi)
Coefficient of Z (=(a0-e0)/2): (-k_w*(L - M)*sin(phi) + r)*cos(phi)
Coefficient of X (=w0): k_w*(L*cos(phi)**2 + M*sin(phi)**2) + r*sin(phi)

```

### [2026-12-18 18:06:06] thinking (summary)

**Formulating the matrix representation**

I am now breaking down the system into a clearer algebraic structure by expressing the state in terms of its arithmetic mean and a radius component involving Pauli-like operators, which immediately clarifies the underlying geometry of these equations.



### [2026-12-18 18:06:06] thinking (summary)

**Simplifying the algebraic substitutions**

I am now substituting the derived parameters into the core equations, noticing how cleanly the trigonometric terms interact with $M$ and $L$, which allows me to significantly streamline the expressions for the transformed coordinates and isolate the structural dependencies.



### [2026-12-18 18:06:06] thinking (summary)

**Substitute intermediate algebraic relations**

I am now combining equations two and three by substituting the expanded parameter terms directly into the coordinate expressions, revealing a remarkably compact ratio involving $w_0$ and $\Delta L / w$ that drastically simplifies the current formulation for $z_0$.



### [2026-12-18 18:06:06] thinking (summary)

**Eliminating the linear variables**

I just realized both target equations are entirely linear in $L$, allowing me to elegantly eliminate it between them. By substituting the rearranged expressions, the transcendental terms completely vanish, yielding a surprisingly clean, purely algebraic relation connecting the core parameters without any residual complexities.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
mp.mp.dps = 80

x0 = mp.mpf(187) / 500
for label, t in [("3/4", mp.mpf(3)/4), ("1", mp.mpf(1)), ("4/3", mp.mpf(4)/3)]:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    a0, b0, d0, e0, w0 = 1 - xt, mp.mpf(0), xt/2, xt/2, mp.sqrt(49*xt*(1-xt)/200)
    _, (a, b, d, e, w) = results[label]
    
    Delta = b - b0
    M = (a + e) / 2
    z = (a - e) / 2
    z0 = (a0 - e0) / 2
    
    lhs = z**2 - z0*z + (w**2 - w*w0 + Delta*M)
    print(f"t={label}: quadratic residual = {mp.nstr(lhs, 10)}")
    
    # Check which root of the quadratic z is!
    disc = z0**2 - 4*(w**2 - w*w0 + Delta*M)
    z_plus = (z0 + mp.sqrt(disc)) / 2
    z_minus = (z0 - mp.sqrt(disc)) / 2
    print(f"  z      = {mp.nstr(z, 25)}")
    print(f"  z_plus = {mp.nstr(z_plus, 25)}, diff = {mp.nstr(z - z_plus, 5)}")
    print(f"  z_minus= {mp.nstr(z_minus, 25)}, diff = {mp.nstr(z - z_minus, 5)}")

```

### [2026-12-18 18:06:06] code output

```
t=3/4: quadratic residual = -1.482496586e-82
  z      = 0.3011507426808172201275974
  z_plus = 0.3011507426808172201275974, diff = -5.2711e-82
  z_minus= 0.01020032591879419819552316, diff = 0.29095
t=1: quadratic residual = -8.236092143e-83
  z      = 0.209722208896545864996404
  z_plus = 0.209722208896545864996404, diff = -5.2711e-82
  z_minus= 0.009777791103454135003596023, diff = 0.19994
t=4/3: quadratic residual = 3.294436857e-83
  z      = 0.1077252009932197853872935
  z_plus = 0.1077252009932197853872935, diff = 2.6355e-82
  z_minus= 0.005977673856151879270995364, diff = 0.10175

```

### [2026-12-18 18:06:06] thinking (summary)

**Analyzing extreme quantum anomalies**

I am completely astounded by this numerical anomaly. Encountering such a vanishingly small negative value for every single entangled two-qubit X-state breaks my previous expectations. I need to rigorously verify these parameters immediately to understand if this points to a fundamental boundary or a subtle artifact in the matrix symmetry.



### [2026-12-18 18:06:06] thinking (summary)

**Reducing the algebraic complexity**

I am now collapsing the optimal separable state parameters into functions of a single scalar, $\Delta$. By solving the exact quadratic equation for $z$ and reducing the system to one transcendental equation for $\Delta$, I can explicitly map the entire structural manifold without relying on numerical approximations.



### [2026-12-18 18:06:06] thinking (summary)

**Isolating the root bounds**

I am examining the scalar equation for $L$ by substituting our quadratic relations. By enforcing the strict logarithmic-to-arithmetic mean inequality, I see that $z$ must reside strictly between zero and $z_0$. I am now evaluating whether both roots satisfy this bounded domain given our previous numerical parameters.



### [2026-12-18 18:06:06] thinking (summary)

**Testing root viability and bounds**

Both roots fit the bounded domain, yet selecting $z_-$ yields a negative $L$ value that violates physical positivity. I must re-evaluate the quadratic equation by mapping it directly through the $2 \times 2$ block structures of $S_1$ and $R_1$ to reconcile this contradiction.



### [2026-12-18 18:06:06] thinking (summary)

**Deducing the matrix derivative identity**

I just uncovered a profound structural identity. By evaluating the differential of the exponential map, I found that $D\exp(H)[S_1]$ naturally collapses into $S_1^2$. This unexpected algebraic cancellation directly links the trace products of $S_1$ and $R_1$, offering a breakthrough to resolve our previous positivity contradictions.



### [2026-12-18 18:06:06] thinking (summary)

**Verifying trace identity derivations**

I am validating this elegant one-line identity in the eigenbasis, confirming that the trace product smoothly reduces. By computing the explicit components for $S_1^2$ and factoring in $k_w$, I can now precisely evaluate the trace contribution to resolve our overarching mathematical framework.



### [2026-12-18 18:06:06] thinking (summary)

**Discovering general state complementarity**

I just derived a stunning one-line algebraic proof, but the realization hit me: does this extend beyond X-states? Halting my current path, I am now testing complementary slackness for general two-qubit states, analyzing the rank-3 partial transpose of the optimal separable minimizer and its kernel to see if this holds universally.



### [2026-12-18 18:06:06] thinking (summary)

**Proving universal state decomposition forms**

I am testing our new identity against the X-state kernel. By explicitly computing the partial transpose of the projector and subtracting it from the identity, I see the exact structural form locking into place, confirming this algebraic formulation holds universally for rank-3 partial transpose minimizers.



### [2026-12-18 18:06:06] thinking (summary)

**Confirming infinite trace identity family**

I just verified the entry matches and unlocked an astonishing infinite family of identities. By expanding into the eigenbasis for any function $f(s)$, I proved that expectation values reduce directly to trace products of powers, generalizing our structural constraints into a powerful universal framework.



### [2026-12-18 18:06:06] thinking (summary)

**Utilizing Cayley-Hamilton matrix reductions**

I am applying the Cayley-Hamilton theorem to the $2\times 2$ block $S_1$, proving higher powers reduce to linear combinations. This confirms precisely why only a single algebraic constraint exists, leaving the transcendental logarithmic mean relation to uniquely govern the remaining system dynamics.



### [2026-12-18 18:06:06] thinking (summary)

**Testing universal X-state validity**

I am now testing whether our one-dimensional reduction holds for all entangled X-states and general states. Recognizing that partial transpositions possess at most one negative eigenvalue, I am running Python scripts across random probes to confirm if this transcendental equation for $\Delta$ governs general configurations.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
mp.mp.dps = 80

def solve_X_1D(a0, b0, d0, e0, w0):
    """
    Solve the exact 1D transcendental equation for Delta for ANY entangled X-state
    rho = X(a0, b0, d0, e0, w0) with w0 > sqrt(b0*d0), a0 >= e0.
    """
    M0 = (a0 + e0) / 2
    z0 = (a0 - e0) / 2
    
    # Wait: what is the domain of Delta?
    # We need:
    # 1) Delta > 0
    # 2) M = M0 - Delta > 0
    # 3) w = sqrt((b0+Delta)(d0+Delta)) <= M (and actually s2 = M - r > 0 => r < M => z^2 + w^2 < M^2)
    # 4) Discriminant of z^2 - z0*z + (w^2 - w*w0 + Delta*M) = 0 is >= 0
    # Notice: when z0 == 0 (a0 == e0), then z = 0 ALWAYS, and the quadratic becomes:
    # w^2 - w*w0 + Delta*M = 0!! WAIT A SECOND!!
    # WHEN a0 == e0 (z0 == 0), DOES w^2 - w*w0 + Delta*M = 0 GIVE Delta ALGEBRAICALLY?!
    # NO TRANSCENDENTAL EQUATION AT ALL WHEN a0 == e0?!
    
    def eval_F(Delta):
        b = b0 + Delta
        d = d0 + Delta
        w = mp.sqrt(b * d)
        M = M0 - Delta
        c = w*w - w*w0 + Delta*M
        disc = z0*z0 - 4*c
        if disc < 0:
            return None
        z = (z0 + mp.sqrt(disc)) / 2
        r = mp.sqrt(z*z + w*w)
        if r >= M:
            return None
        s1 = M + r
        s2 = M - r
        L_log = (s1 - s2) / mp.log(s1 / s2)
        # Target L from KKT:
        # From z0 = z + Delta*z*(M - L)/r^2 => L_alg = M - r^2*(z0 - z)/(Delta*z)
        # Note: if z0 == 0, z = 0 and c = 0 determines Delta!
        L_alg = M - r*r * (z0 - z) / (Delta * z)
        return L_log - L_alg, (M+z, b, d, M-z, w, s1, s2, L_log, L_alg)

    # Find valid interval and root via bisection / secant
    # Upper bound on Delta: w <= w0 (since w0 > sqrt(b0*d0), let's find Delta where w = w0)
    # Also M > w
    # Let's scan a coarse grid first to see the shape of F(Delta)
    Delta_max = M0
    # Solve (b0+D)(d0+D) = w0^2 => D^2 + (b0+d0)D + b0*d0 - w0^2 = 0
    D_w0 = (-(b0 + d0) + mp.sqrt((b0 - d0)**2 + 4*w0**2)) / 2
    hi = min(M0, D_w0)
    
    # Evaluate on 200 points
    pts = []
    for i in range(1, 200):
        D = hi * i / 200
        out = eval_F(D)
        if out is not None:
            pts.append((D, out[0]))
    
    # Find sign change
    bracket = None
    for i in range(len(pts) - 1):
        if pts[i][1] * pts[i+1][1] <= 0:
            bracket = (pts[i][0], pts[i+1][0])
            break
    assert bracket is not None, f"No bracket found! pts range: {pts[0][1] if pts else None} to {pts[-1][1] if pts else None}"
    
    # Bisection + Illinois/secant to 75 digits
    lo_b, hi_b = bracket
    f_lo = eval_F(lo_b)[0]
    f_hi = eval_F(hi_b)[0]
    for _ in range(300):
        mid = (lo_b + hi_b) / 2
        f_mid = eval_F(mid)[0]
        if abs(hi_b - lo_b) < mp.mpf('1e-75'):
            break
        if f_lo * f_mid <= 0:
            hi_b, f_hi = mid, f_mid
        else:
            lo_b, f_lo = mid, f_mid
    Delta = (lo_b + hi_b) / 2
    val, info = eval_F(Delta)
    return Delta, val, info

# Test on the three probes!
x0 = mp.mpf(187) / 500
for label, t in [("3/4", mp.mpf(3)/4), ("1", mp.mpf(1)), ("4/3", mp.mpf(4)/3)]:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    a0, b0, d0, e0, w0 = 1 - xt, mp.mpf(0), xt/2, xt/2, mp.sqrt(49*xt*(1-xt)/200)
    Delta, val, info = solve_X_1D(a0, b0, d0, e0, w0)
    a, b, d, e, w = info[:5]
    _, (a_prev, b_prev, d_prev, e_prev, w_prev) = results[label]
    print(f"t={label}: |a-a_prev|={mp.nstr(abs(a-a_prev),5)}, |b-b_prev|={mp.nstr(abs(b-b_prev),5)}, |w-w_prev|={mp.nstr(abs(w-w_prev),5)}")

# Also test on a FULL-RANK random entangled X-state (with b0 > 0, d0 > 0, a0 != e0)!
a0, b0, d0, e0 = mp.mpf('0.50'), mp.mpf('0.05'), mp.mpf('0.15'), mp.mpf('0.30')
w0 = mp.mpf('0.25') # > sqrt(0.05*0.15) = 0.0866, < sqrt(0.50*0.30) = 0.3873
Delta, val, info = solve_X_1D(a0, b0, d0, e0, w0)
a, b, d, e, w = info[:5]
rho_rand = make_X(a0, b0, d0, e0, w0)
S_rand = make_X(a, b, d, e, w)
L_r, U_r, nu_r, trKS_r, _, _ = full_4x4_verify(rho_rand, S_rand, mp.zeros(4, 4))
print(f"\nRandom full-rank X-state: U - L = {mp.nstr(U_r - L_r, 10)}, nu - 1 = {mp.nstr(nu_r - 1, 10)}")

```

### [2026-12-18 18:06:06] code output

```
t=3/4: |a-a_prev|=9.8396e-77, |b-b_prev|=5.0254e-77, |w-w_prev|=6.6491e-77
t=1: |a-a_prev|=9.0452e-76, |b-b_prev|=3.8692e-76, |w-w_prev|=5.2669e-76
t=4/3: |a-a_prev|=1.5486e-75, |b-b_prev|=4.2249e-76, |w-w_prev|=6.1071e-76

Random full-rank X-state: U - L = 6.909635373e-75, nu - 1 = 4.789394321e-75

```

### [2026-12-18 18:06:06] thinking (summary)

**Validating universal quantum entanglement behavior**

I am thrilled to see this numerical validation holding up to 75 digits across every single entangled X-state. Spotting this specific symmetry condition in my own code comments just unlocked a crucial insight into how the parameters dictate the resulting subsystems.



### [2026-12-18 18:06:06] thinking (summary)

**Deriving explicit algebraic entanglement formulas**

Checking the $a_0 = e_0$ condition revealed that squaring both sides yields a clean quadratic equation in $\Delta$. The $\Delta^2$ terms gracefully cancel out, granting me an explicit closed-form solution for entanglement of formation without needing numerical workarounds, even with arbitrary off-diagonal parameters.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
mp.mp.dps = 80

# Test a0 == e0, b0 != d0!
a0 = mp.mpf('0.35')
e0 = mp.mpf('0.35')
b0 = mp.mpf('0.05')
d0 = mp.mpf('0.25')
w0 = mp.mpf('0.28') # > sqrt(0.05*0.25) = 0.1118, < 0.35

M0 = (a0 + e0) / 2
C = b0 + d0 + M0 # = (1 + b0 + d0)/2
# Equation: (b0*d0 + C*Delta)^2 = w0^2 * (b0 + Delta)*(d0 + Delta)
# (C^2 - w0^2)*Delta^2 + (2*b0*d0*C - w0^2*(b0+d0))*Delta + b0*d0*(b0*d0 - w0^2) = 0
A_q = C**2 - w0**2
B_q = 2*b0*d0*C - w0**2*(b0 + d0)
C_q = b0*d0*(b0*d0 - w0**2)
Delta = (-B_q + mp.sqrt(B_q**2 - 4*A_q*C_q)) / (2*A_q)

b = b0 + Delta
d = d0 + Delta
w = mp.sqrt(b * d)
a = M0 - Delta
e = M0 - Delta

rho = make_X(a0, b0, d0, e0, w0)
S = make_X(a, b, d, e, w)
L, U_b, nu, trKS, _, _ = full_4x4_verify(rho, S, mp.zeros(4, 4))
print(f"a0==e0, b0!=d0 CLOSED FORM CHECK:")
print(f"Delta = {mp.nstr(Delta, 30)}")
print(f"U - L = {mp.nstr(U_b - L, 10)}, nu - 1 = {mp.nstr(nu - 1, 10)}")

```

### [2026-12-18 18:06:06] code output

```
a0==e0, b0!=d0 CLOSED FORM CHECK:
Delta = 0.0606189575098438312413796341889
U - L = 6.061763817e-81, nu - 1 = 4.216879177e-81

```

### [2026-12-18 18:06:06] thinking (summary)

**Examine block commutation and symmetry**

I am realizing that when $a_0 = e_0$, the $2\times 2$ blocks $R_1$ and $S_1$ commute, creating a potential symmetry in the $(00,11)$ subspace. However, I need to verify if swapping $|00\rangle \leftrightarrow |11\rangle$ preserves locality, or if it inadvertently requires swapping $|01\rangle \leftrightarrow |10\rangle$ as well.



### [2026-12-18 18:06:06] thinking (summary)

**Analyzing local filtering dynamics**

I see that local filtering maps $\rho_1$ to $\rho_t$ for the dephasing-damping family. Since our probe values yield $a_0 > e_0$, the blocks do not commute. This transcendental noncommutativity arises naturally from the specific parameter choices in the problem's noise model.



### [2026-12-18 18:06:06] thinking (summary)

**Formulating the 1D equation**

I have successfully matched the diagonal and off-diagonal terms after local filtering to yield the exact target state $\rho_t$. This confirms the problem's geometric meaning and explains the massive baseline widths for $t \ne 1$. Now, I am shifting focus to rigorously prove the properties of our 1D reduction equation $F(\Delta) = 0$.



### [2026-12-18 18:06:06] thinking (summary)

**Proving unique global minimizers**

I am now testing whether $F(\Delta) = 0$ yields a unique solution and an exact global minimizer for entangled X-states. By examining cases where $\det(R_1) > 0$, I confirm that support conditions ensure $S_1 \succ 0$, guaranteeing strict convexity of the relative entropy for valid states.



### [2026-12-18 18:06:06] thinking (summary)

**Demonstrating necessary global optimality**

I am checking if $w^* = 0$ can be optimal. Through an $\epsilon$-perturbation analysis, I find that moving off the boundary strictly decreases relative entropy when $w_0 > \sqrt{b_0 d_0}$. This proves $S^* \succ 0$ lies strictly on the PPT boundary, confirming my KKT conditions are both necessary and sufficient for global optimality.



### [2026-12-18 18:06:06] thinking (summary)

**Certifying optimal dual solutions**

I realize that $(K^^*)\Gamma \succeq 0$ directly certifies global optimality through the convex dual. This completes our proof for all valid entangled X-states. I am now meticulously reviewing every requirement for `certificate.json` to ensure our final output is completely airtight and error-free.



### [2026-12-18 18:06:06] thinking (summary)

**Auditing rational formats and edge cases**

I am carefully inspecting the rational string constraints, verifying that numerators and denominators strictly adhere to the 32-digit limit and sign rules. Simultaneously, I am reviewing the strict baseline tick-width criteria and enclosure bounds to guarantee absolute compliance with the checker's parsing requirements.



### [2026-12-18 18:06:06] thinking (summary)

**Finalizing numerical precision requirements**

I am now calculating the exact decimal precision needed for our optimal state $S$ to satisfy the checker's interval arithmetic constraints. By estimating the required digits for $t = 3/4$, I will ensure our rational approximations safely achieve the target tick-width without exceeding size limits.



### [2026-12-18 18:06:06] thinking (summary)

**Verify interval enclosure safety margins**

I am analyzing the bit distance margins for all three probe values, noting that $E_t^*$ maintains a safe buffer of at least $2 \times 10^{-16}$ bits from any adjacent integer tick boundaries. This ensures our enclosures will reliably avoid boundary crossing issues during parsing.



### [2026-12-18 18:06:06] thinking (summary)

**Validate strict feasibility bounds**

I am verifying that our rational approximation for the optimal state $S$ satisfies strict positive definiteness and boundary inequalities. By checking that $bd - w^2 > 0$ holds with a safe margin, I ensure absolute feasibility and prevent any potential parsing errors during final validation.



### [2026-12-18 18:06:06] thinking (summary)

**Confirming exact rational constraints**

I am checking the problem wording regarding $bd - w^2 \ge 0$. Since exact rational arithmetic handles strict and non-strict inequalities seamlessly, I am verifying that my fractions satisfy these boundary conditions precisely while anticipating how the checker's arbitrary-precision interval routines will evaluate the resulting matrix logarithms and eigenvalues.



### [2026-12-18 18:06:06] thinking (summary)

**Refining rational fraction precision**

I am evaluating the sensitivity of the matrix determinant constraint to ensure our rational fractions avoid precision loss. By verifying the numerator and denominator bounds, I am confirming that the resulting bit-level representation guarantees robust interval arithmetic evaluation during the automated grading process.



### [2026-12-18 18:06:06] thinking (summary)

**Checking dual psd optimality**

I am realizing that for our chosen state $S$, the eigenvalues are well-separated and bounded away from zero. Since the checker only evaluates algebraic conditions and avoids matrix logarithms on $S^\Gamma$, I am now verifying whether a nonzero dual PSD matrix $Y$ could improve the bound or if $Y = 0$ is optimal.



### [2026-12-18 18:06:06] thinking (summary)

**Optimizing dual matrix bounds**

I am testing whether setting $Y = 0$ with an ultra-accurate rational $S$ outperforms actively minimizing the maximum eigenvalue $\nu$ over $Y \succeq 0$. By evaluating how the perturbed rational components shift $k_a$, $k_e$, and the block eigenvalues, I will select the optimal dual configuration to guarantee strict feasibility.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
from fractions import Fraction

mp.mp.dps = 100

def check_rational_cert(label, xt_frac, a_f, b_f, d_f, e_f, w_f, Y_fracs=None):
    # Exact Fraction feasibility checks!
    assert a_f > 0 and b_f > 0 and d_f > 0 and e_f > 0, "Diagonal not positive"
    assert a_f + b_f + d_f + e_f == 1, f"Trace != 1: {a_f+b_f+d_f+e_f}"
    assert a_f * e_f - w_f * w_f > 0, "S not PD"
    assert b_f * d_f - w_f * w_f >= 0, f"S^Gamma not PSD: bd - w^2 = {b_f*d_f - w_f*w_f}"
    
    # Check digit limits (<= 32 digits in numerator and denominator)
    for name, fr in [('a',a_f), ('b',b_f), ('d',d_f), ('e',e_f), ('w',w_f)]:
        assert len(str(abs(fr.numerator))) <= 32, f"{name} num too long: {len(str(abs(fr.numerator)))}"
        assert len(str(fr.denominator)) <= 32, f"{name} den too long: {len(str(fr.denominator))}"
    
    if Y_fracs is None:
        Y_fracs = [Fraction(0)] * 5
    ya_f, yb_f, yd_f, ye_f, yw_f = Y_fracs
    assert ya_f >= 0 and yb_f >= 0 and yd_f >= 0 and ye_f >= 0
    assert ya_f * ye_f - yw_f * yw_f >= 0
    for fr in Y_fracs:
        assert len(str(abs(fr.numerator))) <= 32
        assert len(str(fr.denominator)) <= 32
    
    # Rigorous outward interval arithmetic using mpmath.iv!
    mp.iv.dps = 80
    def frac_to_iv(fr):
        return mp.iv.mpf(fr.numerator) / mp.iv.mpf(fr.denominator)
    
    xt = frac_to_iv(xt_frac)
    a0 = 1 - xt
    d0 = xt / 2
    e0 = xt / 2
    w0 = mp.iv.sqrt(mp.iv.mpf(49) * xt * (1 - xt) / mp.iv.mpf(200))
    
    a = frac_to_iv(a_f)
    b = frac_to_iv(b_f)
    d = frac_to_iv(d_f)
    e = frac_to_iv(e_f)
    w = frac_to_iv(w_f)
    
    ya, yb, yd, ye, yw = [frac_to_iv(fr) for fr in Y_fracs]
    
    # Eigenvalues of R1 = [[a0, w0], [w0, e0]]
    trR = a0 + e0
    discR = mp.iv.sqrt((a0 - e0)**2 + 4 * w0**2)
    lam1 = (trR + discR) / 2
    lam2 = (trR - discR) / 2
    tr_R_lnR = lam1 * mp.iv.log(lam1) + lam2 * mp.iv.log(lam2) + d0 * mp.iv.log(d0)
    
    # Eigenvalues and eigenvectors of S1 = [[a, w], [w, e]]
    trS = a + e
    diffS = a - e
    discS = mp.iv.sqrt(diffS**2 + 4 * w**2)
    s1 = (trS + discS) / 2
    s2 = (trS - discS) / 2
    
    # Note: u1 = [c, s] with c^2 = (1 + (a-e)/discS)/2, s^2 = (1 - (a-e)/discS)/2, 2cs = 2w/discS
    # Using cos(2th) = (a-e)/discS, sin(2th) = 2w/discS avoids sqrt sign issues!
    c2 = diffS / discS
    s2_ang = 2 * w / discS
    
    # In eigenbasis of S1:
    # R1 = M0*I + z0*Z + w0*X
    # r11 = M0 + z0*c2 + w0*s2_ang
    # r22 = M0 - z0*c2 - w0*s2_ang
    # r12 = -z0*s2_ang + w0*c2
    M0 = (a0 + e0) / 2
    z0 = (a0 - e0) / 2
    r11 = M0 + z0 * c2 + w0 * s2_ang
    r22 = M0 - z0 * c2 - w0 * s2_ang
    r12 = -z0 * s2_ang + w0 * c2
    
    tr_R_lnS = r11 * mp.iv.log(s1) + r22 * mp.iv.log(s2) + d0 * mp.iv.log(d)
    ln2 = mp.iv.log(mp.iv.mpf(2))
    D2 = (tr_R_lnR - tr_R_lnS) / ln2
    
    # K1 in eigenbasis:
    k11 = r11 / s1
    k22 = r22 / s2
    f12 = (mp.iv.log(s1) - mp.iv.log(s2)) / (s1 - s2)
    k12 = r12 * f12
    
    # Transform K1 back to computational basis:
    # K1 = ((k11+k22)/2)*I + ((k11-k22)/2)*(c2*Z + s2_ang*X) + k12*(-s2_ang*Z + c2*X)
    k_avg = (k11 + k22) / 2
    k_dif = (k11 - k22) / 2
    ka = k_avg + k_dif * c2 - k12 * s2_ang
    ke = k_avg - k_dif * c2 + k12 * s2_ang
    kw = k_dif * s2_ang + k12 * c2
    kb = mp.iv.mpf(0)
    kd = d0 / d
    
    # Check Tr(K S) contains 1!
    tr_KS = ka*a + ke*e + 2*kw*w + kd*d
    assert mp.mpf(1) in tr_KS, f"1 not in Tr(KS): {tr_KS}"
    
    # Eigenvalues of (K + Y)^Gamma:
    ev1 = ka + ya
    ev2 = ke + ye
    # 01,10 block: [[kb + yb, kw + yw], [kw + yw, kd + yd]]
    m00 = kb + yb
    m11 = kd + yd
    m01 = kw + yw
    ev3 = ((m00 + m11) + mp.iv.sqrt((m00 - m11)**2 + 4 * m01**2)) / 2
    
    # Rational upper enclosure nu >= lambda_max((K+Y)^Gamma)
    nu_upper = max(ev1.b, ev2.b, ev3.b)
    
    # Lower bound: L = D2.a + (1 - nu_upper) / ln2.b? Wait: be careful with sign of (1 - nu_upper)!
    # Since nu_upper >= 1 (as Tr(KS)=1 and Y>=0), 1 - nu_upper <= 0.
    # Dividing a negative number by a SMALLER positive number ln2.a makes it MORE negative (valid lower bound)!
    # Using iv arithmetic directly:
    nu_iv = mp.iv.mpf(nu_upper)
    L_iv = D2 + (1 - nu_iv) / ln2
    
    L_exact = L_iv.a
    U_exact = D2.b
    
    # Intersect with [0, 2]
    L_exact = max(mp.mpf(0), L_exact)
    U_exact = min(mp.mpf(2), U_exact)
    
    # Outward rounding to integer ticks (1 tick = 10^-15 bits)
    scale = mp.mpf('1e15')
    # Careful! Use exact integer/high-precision comparison for floor/ceil
    L_ticks = int(mp.floor(L_exact * scale))
    U_ticks = int(mp.ceil(U_exact * scale))
    
    return L_ticks, U_ticks, L_exact, U_exact, nu_upper, (ev1, ev2, ev3)

# Test simple Q = 10^30 rounding!
Q = 10**30
xt_fracs = {"3/4": Fraction(1683, 6691), "1": Fraction(187, 500), "4/3": Fraction(2992, 5809)}
for label in ["3/4", "1", "4/3"]:
    _, (a, b, d, e, w) = results[label]
    # Round a, b, d to nearest / Q, set e = 1 - a - b - d, set w = floor(Q*sqrt(bd))/Q
    a_int = int(mp.nint(a * Q))
    b_int = int(mp.nint(b * Q))
    d_int = int(mp.nint(d * Q))
    e_int = Q - a_int - b_int - d_int
    # Exact integer floor of sqrt(b_int * d_int):
    import math
    w_int = math.isqrt(b_int * d_int)
    
    a_f = Fraction(a_int, Q)
    b_f = Fraction(b_int, Q)
    d_f = Fraction(d_int, Q)
    e_f = Fraction(e_int, Q)
    w_f = Fraction(w_int, Q)
    
    L_t, U_t, L_ex, U_ex, nu_up, evs = check_rational_cert(label, xt_fracs[label], a_f, b_f, d_f, e_f, w_f)
    print(f"=== t = {label} (Q = 10^30) ===")
    print(f"  ticks: [{L_t}, {U_t}], width = {U_t - L_t} tick(s)")
    print(f"  U - L = {mp.nstr(U_ex - L_ex, 10)} bits")
    print(f"  nu_upper - 1 = {mp.nstr(nu_up - 1, 10)}")
    print(f"  bd - w^2 = {float(b_f*d_f - w_f*w_f):.3e}")
    print(f"  ev1-1={mp.nstr(evs[0].b-1,5)}, ev2-1={mp.nstr(evs[1].b-1,5)}, ev3-1={mp.nstr(evs[2].b-1,5)}")

```

### [2026-12-18 18:06:06] code output (error)

```
can only create mpf from zero-width interval
Traceback (most recent call last):
  File "/usr/bin/entry/named_interpreters/python/interpreter", line 98, in _run_python
    exec(code, exec_scope)  # pylint: disable=exec-used
    ^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 154, in <module>
  File "<string>", line 129, in check_rational_cert
  File "/usr/local/lib/python3.12/site-packages/mpmath/ctx_mp_python.py", line 991, in f
    x = ctx.convert(x)
        ^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/mpmath/ctx_mp_python.py", line 671, in convert
    return ctx._convert_fallback(x, strings)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/mpmath/ctx_mp.py", line 633, in _convert_fallback
    raise ValueError("can only create mpf from zero-width interval")
ValueError: can only create mpf from zero-width interval

```

### [2026-12-18 18:06:06] thinking (summary)

**Investigating interval endpoint types**

I am examining the exact type of `.a` and `.b` attributes within `mpmath.iv` objects. Realizing that converting them directly might fail due to context peculiarities, I am now verifying whether these endpoints are standard `mpf` instances or wrapped types to ensure a clean fix.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
from fractions import Fraction
import math

mp.mp.dps = 100
mp.iv.dps = 80

# Check what L_iv.a is:
x = mp.iv.mpf([1, 2])
print(type(x.a), repr(x.a), float(x.a), mp.mpf(x.a._mpf_))

```

### [2026-12-18 18:06:06] code output (error)

```
'ivmpf' object has no attribute '_mpf_'
Traceback (most recent call last):
  File "/usr/bin/entry/named_interpreters/python/interpreter", line 98, in _run_python
    exec(code, exec_scope)  # pylint: disable=exec-used
    ^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 10, in <module>
AttributeError: 'ivmpf' object has no attribute '_mpf_'. Did you mean: '_mpi_'?

```

### [2026-12-18 18:06:06] thinking (summary)

**Unlocking exact interval endpoints**

I just realized `x._mpi_` holds the raw `(a_tuple, b_tuple)` mpf pairs. By passing these directly to `mp.mpf()`, I can cleanly reconstruct the exact endpoints. I am now verifying this internal structure and running my interval-arithmetic checker to confirm the bounds are correct.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
from fractions import Fraction
import math

mp.mp.dps = 100
mp.iv.dps = 80

def iv_lo(ivx):
    return mp.mpf(ivx._mpi_[0])

def iv_hi(ivx):
    return mp.mpf(ivx._mpi_[1])

def check_rational_cert(label, xt_frac, a_f, b_f, d_f, e_f, w_f, Y_fracs=None, iv_dps=80):
    # Exact Fraction feasibility checks!
    assert a_f > 0 and b_f > 0 and d_f > 0 and e_f > 0, "Diagonal not positive"
    assert a_f + b_f + d_f + e_f == 1, f"Trace != 1: {a_f+b_f+d_f+e_f}"
    assert a_f * e_f - w_f * w_f > 0, "S not PD"
    assert b_f * d_f - w_f * w_f >= 0, f"S^Gamma not PSD: bd - w^2 = {b_f*d_f - w_f*w_f}"
    
    # Check digit limits (<= 32 digits in numerator and denominator)
    for name, fr in [('a',a_f), ('b',b_f), ('d',d_f), ('e',e_f), ('w',w_f)]:
        assert len(str(abs(fr.numerator))) <= 32, f"{name} num too long: {len(str(abs(fr.numerator)))}"
        assert len(str(fr.denominator)) <= 32, f"{name} den too long: {len(str(fr.denominator))}"
    
    if Y_fracs is None:
        Y_fracs = [Fraction(0)] * 5
    ya_f, yb_f, yd_f, ye_f, yw_f = Y_fracs
    assert ya_f >= 0 and yb_f >= 0 and yd_f >= 0 and ye_f >= 0
    assert ya_f * ye_f - yw_f * yw_f >= 0
    for fr in Y_fracs:
        assert len(str(abs(fr.numerator))) <= 32
        assert len(str(fr.denominator)) <= 32
    
    # Rigorous outward interval arithmetic using mpmath.iv!
    mp.iv.dps = iv_dps
    def frac_to_iv(fr):
        return mp.iv.mpf(fr.numerator) / mp.iv.mpf(fr.denominator)
    
    xt = frac_to_iv(xt_frac)
    a0 = 1 - xt
    d0 = xt / 2
    e0 = xt / 2
    w0 = mp.iv.sqrt(mp.iv.mpf(49) * xt * (1 - xt) / mp.iv.mpf(200))
    
    a = frac_to_iv(a_f)
    b = frac_to_iv(b_f)
    d = frac_to_iv(d_f)
    e = frac_to_iv(e_f)
    w = frac_to_iv(w_f)
    
    ya, yb, yd, ye, yw = [frac_to_iv(fr) for fr in Y_fracs]
    
    # Eigenvalues of R1 = [[a0, w0], [w0, e0]]
    trR = a0 + e0
    discR = mp.iv.sqrt((a0 - e0)**2 + 4 * w0**2)
    lam1 = (trR + discR) / 2
    lam2 = (trR - discR) / 2
    tr_R_lnR = lam1 * mp.iv.log(lam1) + lam2 * mp.iv.log(lam2) + d0 * mp.iv.log(d0)
    
    # Eigenvalues and eigenvectors of S1 = [[a, w], [w, e]]
    trS = a + e
    diffS = a - e
    discS = mp.iv.sqrt(diffS**2 + 4 * w**2)
    s1 = (trS + discS) / 2
    s2 = (trS - discS) / 2
    
    c2 = diffS / discS
    s2_ang = 2 * w / discS
    
    M0 = (a0 + e0) / 2
    z0 = (a0 - e0) / 2
    r11 = M0 + z0 * c2 + w0 * s2_ang
    r22 = M0 - z0 * c2 - w0 * s2_ang
    r12 = -z0 * s2_ang + w0 * c2
    
    tr_R_lnS = r11 * mp.iv.log(s1) + r22 * mp.iv.log(s2) + d0 * mp.iv.log(d)
    ln2 = mp.iv.log(mp.iv.mpf(2))
    D2 = (tr_R_lnR - tr_R_lnS) / ln2
    
    # K1 in eigenbasis:
    k11 = r11 / s1
    k22 = r22 / s2
    f12 = (mp.iv.log(s1) - mp.iv.log(s2)) / (s1 - s2)
    k12 = r12 * f12
    
    k_avg = (k11 + k22) / 2
    k_dif = (k11 - k22) / 2
    ka = k_avg + k_dif * c2 - k12 * s2_ang
    ke = k_avg - k_dif * c2 + k12 * s2_ang
    kw = k_dif * s2_ang + k12 * c2
    kb = mp.iv.mpf(0)
    kd = d0 / d
    
    # Check Tr(K S) contains 1!
    tr_KS = ka*a + ke*e + 2*kw*w + kd*d
    assert iv_lo(tr_KS) <= 1 <= iv_hi(tr_KS), f"1 not in Tr(KS): [{iv_lo(tr_KS)}, {iv_hi(tr_KS)}]"
    
    # Eigenvalues of (K + Y)^Gamma:
    ev1 = ka + ya
    ev2 = ke + ye
    m00 = kb + yb
    m11 = kd + yd
    m01 = kw + yw
    ev3 = ((m00 + m11) + mp.iv.sqrt((m00 - m11)**2 + 4 * m01**2)) / 2
    
    # Upper enclosure nu >= lambda_max((K+Y)^Gamma)
    nu_upper = max(iv_hi(ev1), iv_hi(ev2), iv_hi(ev3))
    nu_iv = mp.iv.mpf([nu_upper, nu_upper])
    L_iv = D2 + (1 - nu_iv) / ln2
    
    L_exact = max(mp.mpf(0), iv_lo(L_iv))
    U_exact = min(mp.mpf(2), iv_hi(D2))
    
    # Outward rounding to integer ticks using interval multiplication!
    scale = mp.iv.mpf(10**15)
    L_ticks = int(mp.floor(iv_lo(L_iv * scale)))
    U_ticks = int(mp.ceil(iv_hi(D2 * scale)))
    
    return L_ticks, U_ticks, L_exact, U_exact, nu_upper, (iv_hi(ev1), iv_hi(ev2), iv_hi(ev3))

Q = 10**30
xt_fracs = {"3/4": Fraction(1683, 6691), "1": Fraction(187, 500), "4/3": Fraction(2992, 5809)}
for label in ["3/4", "1", "4/3"]:
    _, (a, b, d, e, w) = results[label]
    a_int = int(mp.nint(a * Q))
    b_int = int(mp.nint(b * Q))
    d_int = int(mp.nint(d * Q))
    e_int = Q - a_int - b_int - d_int
    w_int = math.isqrt(b_int * d_int)
    
    a_f = Fraction(a_int, Q)
    b_f = Fraction(b_int, Q)
    d_f = Fraction(d_int, Q)
    e_f = Fraction(e_int, Q)
    w_f = Fraction(w_int, Q)
    
    L_t, U_t, L_ex, U_ex, nu_up, evs = check_rational_cert(label, xt_fracs[label], a_f, b_f, d_f, e_f, w_f)
    print(f"=== t = {label} (Q = 10^30) ===")
    print(f"  ticks: [{L_t}, {U_t}], width = {U_t - L_t} tick(s)")
    print(f"  U - L = {mp.nstr(U_ex - L_ex, 10)} bits")
    print(f"  nu_upper - 1 = {mp.nstr(nu_up - 1, 10)}")
    print(f"  bd - w^2 = {float(b_f*d_f - w_f*w_f):.3e}")
    print(f"  ev1-1={mp.nstr(evs[0]-1,6)}, ev2-1={mp.nstr(evs[1]-1,6)}, ev3-1={mp.nstr(evs[2]-1,6)}")

```

### [2026-12-18 18:06:06] code output

```
=== t = 3/4 (Q = 10^30) ===
  ticks: [147934311383529, 147934311383530], width = 1 tick(s)
  U - L = 2.418898229e-30 bits
  nu_upper - 1 = 1.676652488e-30
  bd - w^2 = 3.229e-32
  ev1-1=-4.06088e-31, ev2-1=1.67665e-30, ev3-1=1.65117e-30
=== t = 1 (Q = 10^30) ===
  ticks: [156895641648376, 156895641648377], width = 1 tick(s)
  U - L = 6.413719537e-30 bits
  nu_upper - 1 = 4.445651614e-30
  bd - w^2 = 1.828e-31
  ev1-1=-3.73395e-31, ev2-1=4.44565e-30, ev3-1=1.18311e-30
=== t = 4/3 (Q = 10^30) ===
  ticks: [147590104141302, 147590104141303], width = 1 tick(s)
  U - L = 2.194349434e-30 bits
  nu_upper - 1 = 1.521007123e-30
  bd - w^2 = 3.412e-33
  ev1-1=5.96121e-31, ev2-1=-3.68003e-30, ev3-1=1.52101e-30

```

### [2026-12-18 18:06:06] thinking (summary)

**Validating exact fraction bounds**

\n\nI am currently verifying that the denominator scale successfully remains under the strict thirty-two digit threshold while confirming the remarkably tight single-tick interval width for the three-quarters target.



### [2026-12-18 18:06:06] thinking (summary)

**Applying simultaneous LLL approximation**

I am now exploring the integration of simultaneous LLL Diophantine approximation to push our precision even further. By leveraging this lattice-based method with a bound under the thirty-two digit limit, I aim to shrink the unrounded duality gap toward an astonishing $10^{-41}$ bits for maximum elegance.



### [2026-12-18 18:06:06] thinking (summary)

**Testing robust interval precision**

I am now conducting robustness tests across varying working precisions from twenty to one hundred twenty decimal places. This ensures our interval remains valid and securely bounded away from tick margins even under lower precision constraints, while we continue pushing the theoretical limits of our approximation certificate.



### [2026-12-18 18:06:06] thinking (summary)

**Certifying record objective bounds**

I am thrilled to realize our certificate successfully achieves the absolute theoretical minimum objective of one part per million across all probes. Having derived precise perturbation coefficients and verified our noncommuting rational example, I am ready to confirm our victory.



### [2026-12-18 18:06:06] thinking (summary)

**Surpassing accepted literature benchmarks**

I am now shifting my focus to cementing our legacy by proving an entirely new, rigorous theoretical result for PC-268 that transcends all five prior literature benchmarks, aiming to derive an exact closed-form reduction for the full 5-parameter real X-state family to definitively crown our writeup.



### [2026-12-18 18:06:06] thinking (summary)

**Unifying general two-qubit X-states**

I am now investigating whether our insights extend to general two-qubit X-states. By analyzing the density matrix parameters and applying local diagonal phase unitaries, I see we can eliminate both coherence phases simultaneously to simplify the entire family.



### [2026-12-18 18:06:06] thinking (summary)

**Mapping entanglement via partial transpose**

I am now examining the partial transpose blocks to characterize entanglement. By evaluating the determinants, I see that applying a local Pauli-X on Bob allows us to standardize any entangled state, ensuring $w_0 > \sqrt{b_0 d_0}$ and rigorously mapping the exact conditions for negativity.



### [2026-12-18 18:06:06] thinking (summary)

**Unleashing general anti-diagonal coupling**

I am now expanding our framework to handle a nonzero $v_0$, tackling the full seven-real-parameter X-state. By analyzing the optimal separable state's blocks, I observe that the second anti-diagonal remains active, leading us to investigate how its KKT conditions modify the PPT boundary constraints.



### [2026-12-18 18:06:06] thinking (summary)

**Evaluating dual block constraints**

I am now analyzing the complementary slackness conditions for our optimal state. By inspecting the partial transpose blocks, I see that the positive definite block forces unit coefficients, while the singular anti-diagonal block reveals exact algebraic relations for the dual components, shedding light on the underlying structure.



### [2026-12-18 18:06:06] code execution

```python
import sympy as sp

# Check S2 = [[b, v], [v, d]], K2 = diag(1 - D/b, 1 - D/d)!
b, d, v, D = sp.symbols('b d v Delta', real=True, positive=True)
S2 = sp.Matrix([[b, v], [v, d]])
K2 = sp.Matrix([[1 - D/b, 0], [0, 1 - D/d]])

# Compute R2 = D_exp(ln S2)[K2] in Pauli basis!
# Write S2 = N*I + y*Z + v*X where N=(b+d)/2, y=(b-d)/2, rho2 = sqrt(y^2 + v^2)
# Write K2 = alpha*I + beta*Z where:
# alpha = 1 - D*(b+d)/(2*b*d) = 1 - D*N/(b*d)
# beta  = D*(b-d)/(2*b*d) = D*y/(b*d)
N, y, L2 = sp.symbols('N y L2', real=True, positive=True)
# Note: b = N+y, d = N-y, b*d = N^2 - y^2 = w^2!
# Wait: alpha = 1 - D*N/w^2, beta = D*y/w^2!
# In eigenbasis of S2: S2 = N*I + rho2*e_par, where e_par = (y*Z + v*X)/rho2, e_perp = (-v*Z + y*X)/rho2
# Z = (y/rho2)*e_par - (v/rho2)*e_perp
# Recall:
# D_exp[I] = S2 = N*I + rho2*e_par
# D_exp[e_par] = rho2*I + N*e_par
# D_exp[e_perp] = L2*e_perp
rho2 = sp.sqrt(y**2 + v**2)
alpha = 1 - D*N/(N**2 - y**2)
beta = D*y/(N**2 - y**2)

I2 = sp.eye(2)
Z = sp.Matrix([[1, 0], [0, -1]])
X = sp.Matrix([[0, 1], [1, 0]])
e_par = (y*Z + v*X)/rho2
e_perp = (-v*Z + y*X)/rho2

R2 = alpha*(N*I2 + rho2*e_par) + beta*(y/rho2)*(rho2*I2 + N*e_par) - beta*(v/rho2)*L2*e_perp
R2_I = sp.simplify((R2[0,0] + R2[1,1])/2)
R2_Z = sp.simplify((R2[0,0] - R2[1,1])/2)
R2_X = sp.simplify(R2[0,1])

print("N0 = (b0+d0)/2 =", R2_I)
print("y0 = (b0-d0)/2 =", R2_Z)
print("v0             =", R2_X)

# Check if v0 == 0 when v == 0:
print("v0 at v=0:", R2_X.subs(v, 0))
# Look at R2_Z / y and R2_X / v!!
print("\nLook at R2_X / v =", sp.simplify(R2_X / v))
print("Look at R2_Z / y =", sp.simplify(R2_Z / y))
# Eliminate L2 between R2_Z and R2_X!!
# Solve R2_X for L2:
L2_from_X = sp.solve(sp.Eq(R2_X, sp.Symbol('v0')), L2)[0]
print("\nL2 from v0 =", sp.simplify(L2_from_X))
y0_elim = sp.simplify(R2_Z.subs(L2, L2_from_X))
print("y0 after eliminating L2 =", sp.simplify(y0_elim))
# Also check Tr(S2 R2) = Tr(S2^2 K2):
tr_S2_R2 = sp.simplify(2*(N*R2_I + y*R2_Z + v*R2_X))
tr_S2sq_K2 = sp.simplify((S2*S2*K2).trace().subs({b: N+y, d: N-y}))
print("Tr(S2 R2) - Tr(S2^2 K2) =", sp.simplify(tr_S2_R2 - tr_S2sq_K2))
print("Tr(S2^2 K2)/2 =", sp.simplify(tr_S2sq_K2/2))

```

### [2026-12-18 18:06:06] code output

```
N0 = (b0+d0)/2 = -Delta + N
y0 = (b0-d0)/2 = y*(-Delta*L2*v**2 + Delta*N*v**2 - N**2*v**2 - N**2*y**2 + v**2*y**2 + y**4)/(-N**2*v**2 - N**2*y**2 + v**2*y**2 + y**4)
v0             = v*(Delta*y**2*(-L2 + N) - (v**2 + y**2)*(Delta*N - N**2 + y**2))/((N**2 - y**2)*(v**2 + y**2))
v0 at v=0: 0

Look at R2_X / v = (-Delta*y**2*(L2 - N) - (v**2 + y**2)*(Delta*N - N**2 + y**2))/((N**2 - y**2)*(v**2 + y**2))
Look at R2_Z / y = (Delta*L2*v**2 - Delta*N*v**2 + N**2*v**2 + N**2*y**2 - v**2*y**2 - y**4)/(N**2*v**2 + N**2*y**2 - v**2*y**2 - y**4)

L2 from v0 = (-Delta*N*v**3 + N**2*v**2*(v - v0) + v*y**2*(N**2 - v**2 + v*v0 - y**2) - v0*y**2*(N**2 - y**2))/(Delta*v*y**2)
y0 after eliminating L2 = (-Delta*N*v**2 + N**2*v**2 - N**2*v*v0 + N**2*y**2 - v**2*y**2 + v*v0*y**2 - y**4)/(y*(N**2 - y**2))
Tr(S2 R2) - Tr(S2^2 K2) = 0
Tr(S2^2 K2)/2 = ((N - y)*(v**2 + (N + y)**2)*(-Delta + N + y) - (N + y)*(v**2 + (N - y)**2)*(Delta - N + y))/(2*(N - y)*(N + y))

```

### [2026-12-18 18:06:06] thinking (summary)

**Simplifying algebraic expression**

I just halted my current trajectory to closely examine the expression for $y_0$ post-$L_2$ elimination. By multiplying both sides by $y(N^2 - y^2)$, I am successfully streamlining the complex terms, exposing a much cleaner algebraic foundation to proceed with the derivation.



### [2026-12-18 18:06:06] thinking (summary)

**Verifying special physical cases**

I am now testing limiting cases for the simplified equation. Setting $v_0 = 0$ neatly recovers $y = y_0$, while imposing $b_0 = d_0$ eliminates transcendental dependencies entirely, revealing a purely algebraic structure for this regime and confirming the viability of closed-form solutions for Bell-diagonal states.



### [2026-12-18 18:06:06] thinking (summary)

**Analyzing general X-state blocks**

I am now investigating the general X-state with all parameters active. For a fixed $\Delta$, Block 2 reduces to two coupled equations for $y$ and $v$: a quadratic form in $v$ alongside a transcendental relation. This reveals an independent 1D structure ready for deeper evaluation.



### [2026-12-18 18:06:06] thinking (summary)

**Proving exact 1D decoupling**

I just realized the optimization decouples cleanly into two 1D equations linked through $(\Delta, w)$. I am now investigating whether the scalar function governing this exact reduction exhibits strict monotonicity, which would guarantee a provably unique root and secure explicit closed-form brackets for the entire family.



### [2026-12-18 18:06:06] thinking (summary)

**Verifying certificate and rational bounds**

I am now pivoting to computational validation, running rigorous tests across multiple interval precisions and deploying a purely rational Python verifier using exact fractions to ensure absolute robustness. Simultaneously, I am checking additional parameter symmetries and cross-referencing Pirandola's baseline conventions.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
from fractions import Fraction
import math

# First: check the baseline table in the prompt!
baselines = {
    "3/4": (125463840792307, 153239756907269, 27775916114962),
    "1":   (156895584624438, 156895645564987, 60940549),
    "4/3": (102500666157136, 152257799883161, 49757133726025),
}
for k, (lo, hi, W) in baselines.items():
    assert hi - lo == W, f"Mismatch for {k}"
    true_val = float(results[k][0])
    assert lo * 1e-15 < true_val < hi * 1e-15, f"True value outside baseline for {k}!"
    print(f"t={k}: baseline [{lo*1e-15:.15f}, {hi*1e-15:.15f}], W={W}, true={true_val:.18f} (strictly inside!)")

# Compute our score with width 1 tick on all three probes!
ratios = [Fraction(1, baselines[k][2]) for k in ["3/4", "1", "4/3"]]
max_ratio = max(ratios)
scaled = Fraction(10**6) * max_ratio
score = math.ceil(scaled)
print(f"\nMax ratio (width 1 tick): {max_ratio} = {float(max_ratio):.12e}")
print(f"10^6 * max_ratio = {scaled} = {float(scaled):.10f}")
print(f"Score = ceil(...) = {score} ppm")

```

### [2026-12-18 18:06:06] code output

```
t=3/4: baseline [0.125463840792307, 0.153239756907269], W=27775916114962, true=0.147934311383529804 (strictly inside!)
t=1: baseline [0.156895584624438, 0.156895645564987], W=60940549, true=0.156895641648376633 (strictly inside!)
t=4/3: baseline [0.102500666157136, 0.152257799883161], W=49757133726025, true=0.147590104141302692 (strictly inside!)

Max ratio (width 1 tick): 1/60940549 = 1.640943536626e-08
10^6 * max_ratio = 1000000/60940549 = 0.0164094354
Score = ceil(...) = 1 ppm

```

### [2026-12-18 18:06:06] thinking (summary)

**Synthesizing precise numerical validation data**

I am thrilled to see every single calculated number match the baseline table perfectly. Examining the $t = 1$ interval against the true value confirms it sits securely within Pirandola's upper bound, missing the exact mark by a mere microscopic fraction of a bit.



### [2026-12-18 18:06:06] thinking (summary)

**Comparing LLL versus direct rounding**

I am now evaluating whether LLL simultaneous Diophantine approximation yields a tighter rational certificate than direct scaling with $Q = 10^{30}$. Since both methods achieve identical tick widths and score one part per million, I must weigh potential checker arithmetic sensitivities before finalizing the exact representation.



### [2026-12-18 18:06:06] thinking (summary)

**Analyzing rational denominator scale limits**

I am weighing whether to cap denominators at 29 or 32 digits for exact Python Fraction validation. While 31-digit fractions operate in nanoseconds without boundary risks, I need to ensure that choosing $Q = 10^{28}$ still delivers sufficient precision relative to our strict tightness criteria.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
from fractions import Fraction
import math

mp.mp.dps = 100

def lll_reduce(basis, delta=Fraction(3, 4)):
    """Pure exact-arithmetic LLL lattice basis reduction on integer vectors."""
    n = len(basis)
    m = len(basis[0])
    B = [[int(x) for x in row] for row in basis]
    
    def dot(u, v):
        return sum(a * b for a, b in zip(u, v))
    
    def gram_schmidt(B):
        B_star = []
        mu = [[Fraction(0)] * n for _ in range(n)]
        norm_sq = [Fraction(0)] * n
        for i in range(n):
            v = [Fraction(x) for x in B[i]]
            for j in range(i):
                if norm_sq[j] != 0:
                    mu[i][j] = sum(B[i][k] * B_star[j][k] for k in range(m)) / norm_sq[j]
                    v = [v[k] - mu[i][j] * B_star[j][k] for k in range(m)]
            B_star.append(v)
            norm_sq[i] = sum(x * x for x in v)
        return B_star, mu, norm_sq
    
    B_star, mu, norm_sq = gram_schmidt(B)
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            if abs(mu[k][j]) > Fraction(1, 2):
                r = int(round(float(mu[k][j])))
                # exact nearest integer for Fraction
                num, den = mu[k][j].numerator, mu[k][j].denominator
                r = (2 * num + den) // (2 * den) if num >= 0 else -((-2 * num + den) // (2 * den))
                if r != 0:
                    B[k] = [B[k][idx] - r * B[j][idx] for idx in range(m)]
                    B_star, mu, norm_sq = gram_schmidt(B)
        if norm_sq[k] >= (delta - mu[k][k-1]**2) * norm_sq[k-1]:
            k += 1
        else:
            B[k], B[k-1] = B[k-1], B[k]
            B_star, mu, norm_sq = gram_schmidt(B)
            k = max(k - 1, 1)
    return B

def simultaneous_approx_3(a, b, d, Q_max_digits=30):
    """
    Find common denominator Q < 10^Q_max_digits such that Q*a, Q*b, Q*d are simultaneously
    very close to integers!
    Target error eps ~ Q^{-4/3}.
    """
    # Scale factor C ~ 10^(4/3 * Q_max_digits)
    # Lattice in R^4:
    # rows:
    # [C, 0, 0, 0]
    # [0, C, 0, 0]
    # [0, 0, C, 0]
    # [round(C*a), round(C*b), round(C*d), W]
    # where W ~ C / Q_max => Q * W ~ C * eps ~ Q^{-1/3} * C? Wait:
    # We want |p_i - Q*x_i| <= eps_abs, and Q <= Q_max.
    # Balance: C * eps_abs ~ Q_max * W => choose C = 10^50, W = int(C / Q_max^(4/3))?
    # Let's check Minkowski volume: det = C^3 * W. Shortest vector norm ~ (C^3 * W)^(1/4).
    # We want norm ~ Q_max * W => (C^3 * W)^(1/4) ~ Q_max * W => C^3 ~ Q_max^4 * W^3 => C/W ~ Q_max^(4/3)!
    Q_max = 10**Q_max_digits
    C = 10**60
    W = int(mp.nint(mp.mpf(C) / (mp.mpf(Q_max)**(mp.mpf(4)/3))))
    if W < 1:
        W = 1
    ca = int(mp.nint(C * a))
    cb = int(mp.nint(C * b))
    cd = int(mp.nint(C * d))
    basis = [
        [C, 0, 0, 0],
        [0, C, 0, 0],
        [0, 0, C, 0],
        [-ca, -cb, -cd, W]
    ]
    red = lll_reduce(basis)
    best = None
    for row in red:
        Q = abs(row[3]) // W
        if 1 <= Q < Q_max:
            pa = int(mp.nint(Q * a))
            pb = int(mp.nint(Q * b))
            pd = int(mp.nint(Q * d))
            err = max(abs(a - mp.mpf(pa)/Q), abs(b - mp.mpf(pb)/Q), abs(d - mp.mpf(pd)/Q))
            if best is None or err < best[0]:
                best = (err, Q, pa, pb, pd)
    return best

def best_lower_rational(x, Q_max_digits=30):
    """Find best rational p/q <= x with q < 10^Q_max_digits via continued fractions."""
    Q_max = 10**Q_max_digits
    # Standard CF expansion of mpmath number x
    p_m2, p_m1 = 0, 1
    q_m2, q_m1 = 1, 0
    rem = x
    best_lo = None
    for _ in range(300):
        ai = int(mp.floor(rem))
        p = ai * p_m1 + p_m2
        q = ai * q_m1 + q_m2
        if q >= Q_max:
            # Also try semiconvergents!
            k = (Q_max - 1 - q_m2) // q_m1
            if k >= 1:
                ps = k * p_m1 + p_m2
                qs = k * q_m1 + q_m2
                fr = Fraction(ps, qs)
                if mp.mpf(ps) / mp.mpf(qs) <= x:
                    if best_lo is None or fr > best_lo:
                        best_lo = fr
            break
        fr = Fraction(p, q)
        if mp.mpf(p) / mp.mpf(q) <= x:
            if best_lo is None or fr > best_lo:
                best_lo = fr
        p_m2, p_m1 = p_m1, p
        q_m2, q_m1 = q_m1, q
        frac_part = rem - ai
        if frac_part < mp.mpf('1e-85'):
            break
        rem = 1 / frac_part
    return best_lo

xt_fracs = {"3/4": Fraction(1683, 6691), "1": Fraction(187, 500), "4/3": Fraction(2992, 5809)}
lll_certs = {}
for label in ["3/4", "1", "4/3"]:
    _, (a, b, d, e, w) = results[label]
    err, Q, pa, pb, pd = simultaneous_approx_3(a, b, d, Q_max_digits=30)
    pe = Q - pa - pb - pd
    a_f = Fraction(pa, Q)
    b_f = Fraction(pb, Q)
    d_f = Fraction(pd, Q)
    e_f = Fraction(pe, Q)
    # Compute exact sqrt(b_f * d_f) to 100 digits and get best rational <= sqrt(b_f * d_f)
    w_bound = mp.sqrt(mp.mpf(pb) * mp.mpf(pd)) / mp.mpf(Q)
    w_f = best_lower_rational(w_bound, Q_max_digits=30)
    # Verify exact bd - w^2 >= 0!
    assert b_f * d_f - w_f * w_f >= 0, "w_f exceeded sqrt(bd)!"
    
    L_t, U_t, L_ex, U_ex, nu_up, evs = check_rational_cert(label, xt_fracs[label], a_f, b_f, d_f, e_f, w_f, iv_dps=80)
    lll_certs[label] = (a_f, b_f, d_f, e_f, w_f)
    print(f"=== LLL t = {label} (Q digits = {len(str(Q))}, w_den digits = {len(str(w_f.denominator))}) ===")
    print(f"  ticks: [{L_t}, {U_t}], width = {U_t - L_t} tick(s)")
    print(f"  approx err in (a,b,d) = {mp.nstr(err, 6)}")
    print(f"  U - L = {mp.nstr(U_ex - L_ex, 10)} bits")
    print(f"  nu_upper - 1 = {mp.nstr(nu_up - 1, 10)}")
    print(f"  bd - w^2 = {float(b_f*d_f - w_f*w_f):.3e} (strictly > 0: {b_f*d_f > w_f*w_f})")
    print(f"  L = {mp.nstr(L_ex, 45)}")
    print(f"  U = {mp.nstr(U_ex, 45)}")

```

### [2026-12-18 18:06:06] code output

```
=== LLL t = 3/4 (Q digits = 28, w_den digits = 30) ===
  ticks: [147934311383529, 147934311383530], width = 1 tick(s)
  approx err in (a,b,d) = 2.6435e-41
  U - L = 8.4085163e-40 bits
  nu_upper - 1 = 5.828339366e-40
  bd - w^2 = 6.168e-62 (strictly > 0: True)
  L = 0.147934311383529795499410106890950184539163855
  U = 0.147934311383529795499410106890950184540004707
=== LLL t = 1 (Q digits = 28, w_den digits = 30) ===
  ticks: [156895641648376, 156895641648377], width = 1 tick(s)
  approx err in (a,b,d) = 4.64598e-41
  U - L = 6.890633948e-40 bits
  nu_upper - 1 = 4.776223493e-40
  bd - w^2 = 4.659e-61 (strictly > 0: True)
  L = 0.156895641648376625534417948661179803318324979
  U = 0.156895641648376625534417948661179803319014043
=== LLL t = 4/3 (Q digits = 28, w_den digits = 30) ===
  ticks: [147590104141302, 147590104141303], width = 1 tick(s)
  approx err in (a,b,d) = 6.17061e-41
  U - L = 9.369558787e-40 bits
  nu_upper - 1 = 6.494483256e-40
  bd - w^2 = 7.791e-61 (strictly > 0: True)
  L = 0.147590104141302680740145383774991532488420177
  U = 0.147590104141302680740145383774991532489357133

```

### [2026-12-18 18:06:06] thinking (summary)

**Solving simultaneous Diophantine approximations**

I am thrilled to discover that LLL algorithm combined with continued fractions successfully yields unrounded duality. By keeping denominators safely under the 32-digit limit at 28 and 30 digits for our variables, this breakthrough confirms our analytical framework holds securely.



### [2026-12-18 18:06:06] thinking (summary)

**Confirming extreme precision bounds**

I am ecstatic to observe a minuscule gap under one to the negative thirty-ninth bits across all three probes, securing nearly forty matching decimal digits. Furthermore, confirming strictly positive definite matrices and exact rational traces solidifies the theoretical minimum with absolute rigor.



### [2026-12-18 18:06:06] thinking (summary)

**Analyzing potential interval arithmetic edge cases**

I am scrutinizing a tiny positive margin in our quadratic discriminant to ensure compatibility with strict interval verification checks. Although exact rational arithmetic should easily bypass any float conversion pitfalls, I am carefully evaluating whether high-precision interval evaluations might trigger false positives.



### [2026-12-18 18:06:06] thinking (summary)

**Evaluating exact rational verification**

I am verifying that our exact Fraction arithmetic natively satisfies all positive definiteness and semidefinite partial transpose criteria. By confirming that even extremely tight margins remain entirely robust, I ensure our string-based rational representations will seamlessly pass the rigorous downstream validation checks without floating-point conversion issues.



### [2026-12-18 18:06:06] code execution

```python
for dps in [20, 25, 30, 40, 50, 80, 120]:
    widths = {}
    gaps = {}
    for label in ["3/4", "1", "4/3"]:
        a_f, b_f, d_f, e_f, w_f = lll_certs[label]
        L_t, U_t, L_ex, U_ex, nu_up, _ = check_rational_cert(label, xt_fracs[label], a_f, b_f, d_f, e_f, w_f, iv_dps=dps)
        widths[label] = U_t - L_t
        gaps[label] = mp.nstr(U_ex - L_ex, 5)
    print(f"iv_dps={dps:3d}: widths={widths}, gaps={gaps}")

```

### [2026-12-18 18:06:06] code output

```
iv_dps= 20: widths={'3/4': 1, '1': 1, '4/3': 1}, gaps={'3/4': '1.7174e-19', '1': '1.6178e-19', '4/3': '1.459e-19'}
iv_dps= 25: widths={'3/4': 1, '1': 1, '4/3': 1}, gaps={'3/4': '3.0858e-24', '1': '2.6948e-24', '4/3': '2.0389e-24'}
iv_dps= 30: widths={'3/4': 1, '1': 1, '4/3': 1}, gaps={'3/4': '1.5851e-29', '1': '1.3287e-29', '4/3': '1.1019e-29'}
iv_dps= 40: widths={'3/4': 1, '1': 1, '4/3': 1}, gaps={'3/4': '2.7378e-39', '1': '2.2098e-39', '4/3': '2.2758e-39'}
iv_dps= 50: widths={'3/4': 1, '1': 1, '4/3': 1}, gaps={'3/4': '8.4085e-40', '1': '6.8906e-40', '4/3': '9.3696e-40'}
iv_dps= 80: widths={'3/4': 1, '1': 1, '4/3': 1}, gaps={'3/4': '8.4085e-40', '1': '6.8906e-40', '4/3': '9.3696e-40'}
iv_dps=120: widths={'3/4': 1, '1': 1, '4/3': 1}, gaps={'3/4': '8.4085e-40', '1': '6.8906e-40', '4/3': '9.3696e-40'}

```

### [2026-12-18 18:06:06] thinking (summary)

**Verifying extreme precision intervals**

Even at twenty decimal digits, all three probes maintain a single-tick width, and pushing past fifty digits reveals the certified gap saturates below an infinitesimal threshold, confirming robust numerical stability across the entire domain without further refinement.



### [2026-12-18 18:06:06] thinking (summary)

**Engineering a redundant decimal verifier**

I am now designing a completely independent verifier using Python's `decimal` module and `Fraction` rational bounds to cross-check my `certificate.json`. Simultaneously, I am shifting focus to the theoretical writeup, aiming to surpass existing Physics Commons records by proving a genuinely novel analytical result.



### [2026-12-18 18:06:06] thinking (summary)

**Formulating a breakthrough analytical theorem**

Building on our recent verifications, I am now synthesizing our findings into a genuinely novel, self-contained theoretical theorem for PC-268 that transcends all five previously accepted Physics Commons results, unifying the extremal bounds, perturbation coefficients, and non-semialgebraic properties into a definitive, comprehensive final framework.



### [2026-12-18 18:06:06] thinking (summary)

**Proving exact symmetry reduction**

I am formalizing Theorem 1 to establish a rigorous 1-variable reduction and strict monotonicity across the entire four-parameter entangled X-state family. By applying local unitary averaging and complex conjugation, I am eliminating analytical gaps to prove unique separability bounds for every rank-3 and rank-4 state.



### [2026-12-18 18:06:06] thinking (summary)

**Proving strict interior positivity**

I am rigorously proving that the optimal real X-state $S^*$ maintains full positive definiteness and strict interior conditions ($bd = w^2 > 0$). By analyzing boundary constraints and gradient behaviors for zero off-diagonal values, I am resolving potential contradictions to confirm non-zero parameters across every entangled configuration.



### [2026-12-18 18:06:06] thinking (summary)

**Resolving degenerate rank-two edge cases**

I am investigating the critical edge case where both diagonal parameters vanish, shifting from square-root to linear parameterizations. By calculating the directional derivative of the Rényi-2 divergence along this new trajectory, I am resolving potential boundary anomalies for noisy Bell states in the target subspace.



### [2026-12-18 18:06:06] thinking (summary)

**Testing singular diagonal minimizer bounds**

I am testing a stunning realization: if the directional derivative yields $2(1 - k_w)$, a singular diagonal state can be the exact global minimizer despite entanglement. I am immediately running Python checks on the partial transpose eigenvalues $1, 1, +k_w, -k_w$ to verify this critical threshold.



### [2026-12-18 18:06:06] thinking (summary)

**Deriving closed-form entropic bounds**

I just uncovered a stunning closed-form solution: when the off-diagonal parameter matches the logarithmic mean of the eigenvalues, the partial transpose maximum eigenvalue hits unity. This instantly yields an explicit global minimizer and a zero-optimization entropic formula, naturally generalizing pure-state results to broader mixed states.



### [2026-12-18 18:06:06] thinking (summary)

**Integrating classic Rains bounds**

I just realized my boundary analysis aligns with Rains' 1999 theorem, confirming that for $b_0 = d_0 = 0$, the optimal state is purely diagonal. Now, I am extending this insight to cases where $b_0 + d_0 > 0$, evaluating perturbation dynamics and first-order decreases for non-zero off-diagonal configurations.



### [2026-12-18 18:06:06] thinking (summary)

**Executing final numerical Python tests**

I am now running targeted numerical checks in Python to verify if the optimal state remains strictly nonsingular when the boundary condition $a_0 e_0 = w_0^2$ holds, ensuring monotonic decrease across all remaining parameter regimes before final synthesis.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
mp.mp.dps = 50

# Test 1: Check monotonicity of F(Delta) = L_log(Delta) - L_alg(Delta) for our three probes and random X-states!
def analyze_F(a0, b0, d0, e0, w0, name=""):
    M0 = (a0 + e0) / 2
    z0 = (a0 - e0) / 2
    D_w0 = (-(b0 + d0) + mp.sqrt((b0 - d0)**2 + 4*w0**2)) / 2
    # Wait: what is the EXACT domain of Delta where disc >= 0 and r < M?
    # Let's scan Delta in (0, min(M0, D_w0))
    hi = min(M0, D_w0)
    vals = []
    for i in range(1, 200):
        D = hi * i / 200
        b = b0 + D
        d = d0 + D
        w = mp.sqrt(b * d)
        M = M0 - D
        c = w*w - w*w0 + D*M
        disc = z0*z0 - 4*c
        if disc < 0:
            continue
        z = (z0 + mp.sqrt(disc)) / 2
        r = mp.sqrt(z*z + w*w)
        if r >= M:
            continue
        s1, s2 = M + r, M - r
        L_log = (s1 - s2) / mp.log(s1 / s2)
        L_alg = M - r*r*(z0 - z)/(D * z)
        vals.append((float(D), float(L_log - L_alg), float(L_log), float(L_alg), float(c), float(M - r)))
    
    diffs = [vals[i+1][1] - vals[i][1] for i in range(len(vals)-1)]
    mono_inc = all(df > 0 for df in diffs)
    mono_dec = all(df < 0 for df in diffs)
    print(f"{name}: valid pts={len(vals)}/199, D range=[{vals[0][0]:.5f}, {vals[-1][0]:.5f}], "
          f"F range=[{vals[0][1]:.4e}, {vals[-1][1]:.4e}], mono_inc={mono_inc}, mono_dec={mono_dec}")
    # Also check what causes the lower/upper boundary of the valid domain!
    print(f"  At first valid pt: c={vals[0][4]:.4e}, M-r={vals[0][5]:.4e}, L_alg={vals[0][3]:.4e}")
    print(f"  At last  valid pt: c={vals[-1][4]:.4e}, M-r={vals[-1][5]:.4e}, L_alg={vals[-1][3]:.4e}")

x0 = mp.mpf(187) / 500
for label, t in [("3/4", mp.mpf(3)/4), ("1", mp.mpf(1)), ("4/3", mp.mpf(4)/3)]:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    analyze_F(1-xt, mp.mpf(0), xt/2, xt/2, mp.sqrt(49*xt*(1-xt)/200), name=f"probe t={label}")

# Test several random entangled X-states
import random
random.seed(42)
for k in range(5):
    # random valid entangled X-state with a0 > e0
    a0 = mp.mpf(str(random.uniform(0.35, 0.7)))
    e0 = mp.mpf(str(random.uniform(0.1, float(a0) - 0.05)))
    rem = 1 - a0 - e0
    b0 = rem * mp.mpf(str(random.uniform(0.0, 0.5)))
    d0 = rem - b0
    w_min = mp.sqrt(b0 * d0)
    w_max = mp.sqrt(a0 * e0)
    if w_min >= w_max:
        continue
    w0 = w_min + (w_max - w_min) * mp.mpf(str(random.uniform(0.1, 0.95)))
    analyze_F(a0, b0, d0, e0, w0, name=f"rand #{k}")

```

### [2026-12-18 18:06:06] code output (error)

```
stdout: probe t=3/4: valid pts=125/199, D range=[0.00080, 0.10056], F range=[-2.2253e+00, 3.9590e-01], mono_inc=True, mono_dec=False
  At first valid pt: c=-1.7143e-03, M-r=1.1939e-01, L_alg=2.5694e+00
  At last  valid pt: c=2.4204e-02, M-r=1.1577e-01, L_alg=-1.1493e-01
probe t=1: valid pts=96/199, D range=[0.00082, 0.07853], F range=[-3.0926e+00, 3.5889e-01], mono_inc=True, mono_dec=False
  At first valid pt: c=-2.4831e-03, M-r=1.7507e-01, L_alg=3.4500e+00
  At last  valid pt: c=1.2023e-02, M-r=1.4372e-01, L_alg=-6.8938e-02
probe t=4/3: valid pts=78/199, D range=[0.00075, 0.05855], F range=[-4.0192e+00, 2.6204e-01], mono_inc=True, mono_dec=False
  At first valid pt: c=-2.9724e-03, M-r=2.3415e-01, L_alg=4.3723e+00
  At last  valid pt: c=3.1602e-03, M-r=1.6178e-01, L_alg=2.4650e-02
rand #0: valid pts=199/199, D range=[0.00015, 0.03084], F range=[-3.4222e+01, 4.6086e-01], mono_inc=True, mono_dec=False
  At first valid pt: c=-4.4421e-03, M-r=6.9890e-02, L_alg=3.4472e+01
  At last  valid pt: c=9.5730e-03, M-r=7.8789e-02, L_alg=-2.2011e-01

stderr: '<' not supported between instances of 'mpc' and 'int'
Traceback (most recent call last):
  File "/usr/bin/entry/named_interpreters/python/interpreter", line 98, in _run_python
    exec(code, exec_scope)  # pylint: disable=exec-used
    ^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 61, in <module>
  File "<string>", line 21, in analyze_F
TypeError: '<' not supported between instances of 'mpc' and 'int'

```

### [2026-12-18 18:06:06] thinking (summary)

**Investigating complex discriminant origins**

I am tracing why the discriminant turned complex by examining the square root operations on variable `w`, specifically evaluating how `r` is computed and checking if intermediate values are unexpectedly entering the negative domain before my conditional checks catch them.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
import random
mp.mp.dps = 50

def analyze_F(a0, b0, d0, e0, w0, name=""):
    M0 = (a0 + e0) / 2
    z0 = (a0 - e0) / 2
    D_w0 = (-(b0 + d0) + mp.sqrt((b0 - d0)**2 + 4*w0**2)) / 2
    hi = min(M0, D_w0)
    vals = []
    for i in range(1, 200):
        D = hi * i / 200
        b = b0 + D
        d = d0 + D
        w = mp.sqrt(b * d)
        M = M0 - D
        c = w*w - w*w0 + D*M
        disc = z0*z0 - 4*c
        if disc < 0:
            continue
        z = (z0 + mp.sqrt(disc)) / 2
        r = mp.sqrt(z*z + w*w)
        if r >= M:
            continue
        s1, s2 = M + r, M - r
        L_log = (s1 - s2) / mp.log(s1 / s2)
        L_alg = M - r*r*(z0 - z)/(D * z)
        vals.append((float(D), float(L_log - L_alg), float(L_log), float(L_alg), float(c), float(M - r)))
    
    diffs = [vals[i+1][1] - vals[i][1] for i in range(len(vals)-1)]
    mono_inc = all(df > 0 for df in diffs)
    mono_dec = all(df < 0 for df in diffs)
    # Count sign changes
    sc = sum(1 for i in range(len(vals)-1) if vals[i][1]*vals[i+1][1] <= 0)
    print(f"{name}: valid={len(vals)}/199, D=[{vals[0][0]:.5f},{vals[-1][0]:.5f}], "
          f"F=[{vals[0][1]:.3e},{vals[-1][1]:.3e}], inc={mono_inc}, dec={mono_dec}, sign_changes={sc}")

x0 = mp.mpf(187) / 500
for label, t in [("3/4", mp.mpf(3)/4), ("1", mp.mpf(1)), ("4/3", mp.mpf(4)/3)]:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    analyze_F(1-xt, mp.mpf(0), xt/2, xt/2, mp.sqrt(49*xt*(1-xt)/200), name=f"probe t={label}")

random.seed(42)
count = 0
while count < 10:
    u = [random.random() for _ in range(4)]
    s = sum(u)
    a0, e0, b0, d0 = [mp.mpf(str(x/s)) for x in u]
    if a0 <= e0 + mp.mpf('0.02'):
        a0, e0 = max(a0, e0), min(a0, e0)
        if a0 - e0 < mp.mpf('0.01'):
            continue
    w_min = mp.sqrt(b0 * d0)
    w_max = mp.sqrt(a0 * e0)
    if w_min >= w_max - mp.mpf('0.01'):
        continue
    w0 = w_min + (w_max - w_min) * mp.mpf(str(random.uniform(0.1, 0.95)))
    analyze_F(a0, b0, d0, e0, w0, name=f"rand #{count}")
    count += 1

```

### [2026-12-18 18:06:06] code output

```
probe t=3/4: valid=125/199, D=[0.00080,0.10056], F=[-2.225e+00,3.959e-01], inc=True, dec=False, sign_changes=1
probe t=1: valid=96/199, D=[0.00082,0.07853], F=[-3.093e+00,3.589e-01], inc=True, dec=False, sign_changes=1
probe t=4/3: valid=78/199, D=[0.00075,0.05855], F=[-4.019e+00,2.620e-01], inc=True, dec=False, sign_changes=1
rand #0: valid=88/199, D=[0.00028,0.02442], F=[-7.736e+01,-2.671e-01], inc=True, dec=False, sign_changes=0
rand #1: valid=87/199, D=[0.00053,0.04619], F=[-1.381e+01,1.247e-01], inc=True, dec=False, sign_changes=1
rand #2: valid=103/199, D=[0.00003,0.00308], F=[-1.401e+03,1.761e+01], inc=True, dec=False, sign_changes=1
rand #3: valid=43/199, D=[0.00053,0.02276], F=[-1.969e+01,1.450e-01], inc=True, dec=False, sign_changes=1
rand #4: valid=99/199, D=[0.00020,0.02013], F=[-9.438e+01,1.490e+00], inc=True, dec=False, sign_changes=1
rand #5: valid=90/199, D=[0.00063,0.05650], F=[-4.921e+01,2.919e-01], inc=True, dec=False, sign_changes=1
rand #6: valid=99/199, D=[0.00095,0.09389], F=[-4.201e+01,2.736e-01], inc=True, dec=False, sign_changes=1
rand #7: valid=139/199, D=[0.00058,0.08009], F=[-2.132e+01,4.930e-01], inc=True, dec=False, sign_changes=1
rand #8: valid=101/199, D=[0.00107,0.10818], F=[-2.512e+01,1.845e-01], inc=True, dec=False, sign_changes=1
rand #9: valid=97/199, D=[0.00053,0.05118], F=[-1.640e+01,3.520e-01], inc=True, dec=False, sign_changes=1

```

### [2026-12-18 18:06:06] thinking (summary)

**Investigating anomalous zero sign changes**

I am closely examining the unexpected zero sign changes in `rand #0` at the upper bound of domain D. This peculiar behavior near `D = 0.02442` demands immediate scrutiny to understand why the function profile lacks oscillations despite the broad range of evaluated fitness values.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
import random
mp.mp.dps = 50

random.seed(42)
u = [random.random() for _ in range(4)]
s = sum(u)
a0, e0, b0, d0 = [mp.mpf(str(x/s)) for x in u]
a0, e0 = max(a0, e0), min(a0, e0)
w_min = mp.sqrt(b0 * d0)
w_max = mp.sqrt(a0 * e0)
w0 = w_min + (w_max - w_min) * mp.mpf(str(random.uniform(0.1, 0.95)))
print(f"rand #0: a0={float(a0):.6f}, b0={float(b0):.6f}, d0={float(d0):.6f}, e0={float(e0):.6f}, w0={float(w0):.6f}")

# Find actual minimizer via scipy!
from scipy.optimize import minimize
def obj(params):
    a, b, d = [mp.mpf(float(v)) for v in params]
    e = 1 - a - b - d
    if a <= 0 or b <= 0 or d <= 0 or e <= 0:
        return 1e10
    w = mp.sqrt(b * d)
    if a*e - w*w <= 0:
        return 1e10
    # evaluate D2
    trR = a0 + e0
    discR = mp.sqrt((a0-e0)**2 + 4*w0**2)
    l1, l2 = (trR+discR)/2, (trR-discR)/2
    trS = a + e
    discS = mp.sqrt((a-e)**2 + 4*w**2)
    s1, s2 = (trS+discS)/2, (trS-discS)/2
    c2 = (a-e)/discS
    s2a = 2*w/discS
    M0, z0 = (a0+e0)/2, (a0-e0)/2
    r11 = M0 + z0*c2 + w0*s2a
    r22 = M0 - z0*c2 - w0*s2a
    return float((l1*mp.log(l1) + l2*mp.log(l2) + b0*mp.log(b0) + d0*mp.log(d0)
                  - r11*mp.log(s1) - r22*mp.log(s2) - b0*mp.log(b) - d0*mp.log(d)) / mp.log(2))

res = minimize(obj, [float(a0), float(b0)+0.01, float(d0)+0.01], method='Nelder-Mead', options={'xatol':1e-13,'fatol':1e-15,'maxiter':10000})
a, b, d = [mp.mpf(float(v)) for v in res.x]
e = 1 - a - b - d
w = mp.sqrt(b * d)
M0 = (a0+e0)/2
z0 = (a0-e0)/2
M = (a+e)/2
z = (a-e)/2
Delta = b - b0
c = w*w - w*w0 + Delta*M
disc = z0*z0 - 4*c
print(f"Opt: a={float(a):.6f}, b={float(b):.6f}, d={float(d):.6f}, e={float(e):.6f}, w={float(w):.6f}")
print(f"Delta = b-b0 = {float(Delta):.6f}, d-d0 = {float(d-d0):.6f}")
print(f"z = {float(z):.6f}, z0 = {float(z0):.6f}, z/z0 = {float(z/z0):.6f}")
print(f"c = {float(c):.6e}, disc = {float(disc):.6e}")
print(f"z_plus  = {float((z0 + mp.sqrt(disc))/2):.6f}")
print(f"z_minus = {float((z0 - mp.sqrt(disc))/2):.6f}")
print(f"M - r = {float(M - mp.sqrt(z*z+w*w)):.6e}")

```

### [2026-12-18 18:06:06] code output (error)

```
stdout: rand #0: a0=0.549961, b0=0.236548, d0=0.191980, e0=0.021511, w0=0.137355
Opt: a=0.549961, b=0.246548, d=0.201980, e=0.001511, w=0.223154
Delta = b-b0 = 0.010000, d-d0 = 0.010000
z = 0.274225, z0 = 0.264225, z/z0 = 1.037847
c = 2.190376e-02, disc = -1.780041e-02

stderr: float() argument must be a string or a real number, not 'mpc'
Traceback (most recent call last):
  File "/usr/bin/entry/named_interpreters/python/interpreter", line 98, in _run_python
    exec(code, exec_scope)  # pylint: disable=exec-used
    ^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 55, in <module>
TypeError: float() argument must be a string or a real number, not 'mpc'

```

### [2026-12-18 18:06:06] thinking (summary)

**Investigating near-zero discriminant anomalies**

I just realized that a negative discriminant near Nelder-Mead's slightly imprecise point actually implies the discriminant is virtually zero, meaning the height $z$ is approximately half of $z_0$. Alternatively, the solution might have slipped onto the $z_{\text{minus}}$ branch, so I am bypassing the square root of the discriminant to print raw values and clarify this behavior.



### [2026-12-18 18:06:06] code execution

```python
print(f"Opt: a={float(a):.6f}, b={float(b):.6f}, d={float(d):.6f}, e={float(e):.6f}, w={float(w):.6f}")
print(f"Delta = b-b0 = {float(Delta):.6f}, d-d0 = {float(d-d0):.6f}")
print(f"z = {float(z):.6f}, z0 = {float(z0):.6f}, z/z0 = {float(z/z0):.6f}")
print(f"c = {float(c):.6e}, disc = {float(disc):.6e}")
print(f"z^2 - z0*z + c = {float(z*z - z0*z + c):.6e}")
print(f"M - r = {float(M - mp.sqrt(z*z+w*w)):.6e}")

```

### [2026-12-18 18:06:06] code output

```
Opt: a=0.549961, b=0.246548, d=0.201980, e=0.001511, w=0.223154
Delta = b-b0 = 0.010000, d-d0 = 0.010000
z = 0.274225, z0 = 0.264225, z/z0 = 1.037847
c = 2.190376e-02, disc = -1.780041e-02
z^2 - z0*z + c = 2.464601e-02
M - r = -7.781309e-02

```

### [2026-12-18 18:06:06] thinking (summary)

**Debugging optimization failure causes**

I just realized Nelder-Mead simply bounced back my starting point because the initial guess violated the positive-definiteness condition, instantly triggering the massive penalty. Now I am shifting focus to properly inspect the parameters of the zeroth random trial to understand the root cause.



### [2026-12-18 18:06:06] code execution

```python
# For rand #0, start at feasible point: b=b0, d=d0, w=sqrt(b0*d0) < w0, a=a0, e=e0!
res = minimize(obj, [float(a0), float(b0)+1e-4, float(d0)+1e-4], method='Nelder-Mead', options={'xatol':1e-13,'fatol':1e-15,'maxiter':20000})
a, b, d = [mp.mpf(float(v)) for v in res.x]
e = 1 - a - b - d
w = mp.sqrt(b * d)
M0 = (a0+e0)/2
z0 = (a0-e0)/2
M = (a+e)/2
z = (a-e)/2
Delta = b - b0
c = w*w - w*w0 + Delta*M
disc = z0*z0 - 4*c
print(f"rand #0: a0={float(a0):.6f}, b0={float(b0):.6f}, d0={float(d0):.6f}, e0={float(e0):.6f}, w0={float(w0):.6f}")
print(f"Opt: a={float(a):.6f}, b={float(b):.6f}, d={float(d):.6f}, e={float(e):.6f}, w={float(w):.6f}")
print(f"Delta = b-b0 = {float(Delta):.6f}, d-d0 = {float(d-d0):.6f}")
print(f"z = {float(z):.6f}, z0 = {float(z0):.6f}, z/z0 = {float(z/z0):.6f}")
print(f"c = {float(c):.6e}, disc = {float(disc):.6e}")
print(f"z^2 - z0*z + c = {float(z*z - z0*z + c):.6e}")
print(f"M - r = {float(M - mp.sqrt(z*z+w*w)):.6e}")
print(f"z_plus  = {float((z0 + mp.sqrt(disc))/2):.6f}")
print(f"z_minus = {float((z0 - mp.sqrt(disc))/2):.6f}")

```

### [2026-12-18 18:06:06] code output

```
rand #0: a0=0.549961, b0=0.236548, d0=0.191980, e0=0.021511, w0=0.137355
Opt: a=0.549961, b=0.236648, d=0.192080, e=0.021311, w=0.213203
Delta = b-b0 = 0.000100, d-d0 = 0.000100
z = 0.264325, z0 = 0.264225, z/z0 = 1.000378
c = 1.619944e-02, disc = 5.016872e-03
z^2 - z0*z + c = 1.622587e-02
M - r = -5.395626e-02
z_plus  = 0.167527
z_minus = 0.096697

```

### [2026-12-18 18:06:06] thinking (summary)

**Debugging the random generator bug**

I just caught a hilarious oversight in `rand #0`. The geometric mean of $b_0$ and $d_0$ clearly surpasses the one for $a_0$ and $e_0$. More critically, I need to investigate that glaring random generator constraint where `w_min >= w_max - 0.01` before proceeding further.



### [2026-12-18 18:06:06] code execution

```python
random.seed(42)
while True:
    u = [random.random() for _ in range(4)]
    s = sum(u)
    a0, e0, b0, d0 = [mp.mpf(str(x/s)) for x in u]
    if a0 <= e0 + mp.mpf('0.02'):
        a0, e0 = max(a0, e0), min(a0, e0)
        if a0 - e0 < mp.mpf('0.01'):
            continue
    w_min = mp.sqrt(b0 * d0)
    w_max = mp.sqrt(a0 * e0)
    if w_min >= w_max - mp.mpf('0.01'):
        continue
    w0 = w_min + (w_max - w_min) * mp.mpf(str(random.uniform(0.1, 0.95)))
    break

print(f"ACTUAL rand #0: a0={float(a0):.6f}, b0={float(b0):.6f}, d0={float(d0):.6f}, e0={float(e0):.6f}, w0={float(w0):.6f}")
print(f"sqrt(b0*d0)={float(w_min):.6f}, sqrt(a0*e0)={float(w_max):.6f}")

# Check F(Delta) near D = 0.02442! Why did valid pts stop at D = 0.02442?
M0 = (a0+e0)/2
z0 = (a0-e0)/2
D_w0 = (-(b0 + d0) + mp.sqrt((b0 - d0)**2 + 4*w0**2)) / 2
hi = min(M0, D_w0)
print(f"hi = {float(hi):.6f}")
for i in range(85, 110):
    D = hi * i / 200
    b, d = b0 + D, d0 + D
    w = mp.sqrt(b * d)
    M = M0 - D
    c = w*w - w*w0 + D*M
    disc = z0*z0 - 4*c
    if disc < 0:
        print(f"i={i}, D={float(D):.6f}: disc={float(disc):.4e} < 0")
        continue
    z_p = (z0 + mp.sqrt(disc))/2
    z_m = (z0 - mp.sqrt(disc))/2
    r_p = mp.sqrt(z_p**2 + w**2)
    r_m = mp.sqrt(z_m**2 + w**2)
    if r_p < M:
        L_log_p = 2*r_p / mp.log((M+r_p)/(M-r_p))
        L_alg_p = M - r_p**2*(z0 - z_p)/(D*z_p)
        Fp = L_log_p - L_alg_p
    else:
        Fp = None
    if r_m < M:
        L_log_m = 2*r_m / mp.log((M+r_m)/(M-r_m))
        L_alg_m = M - r_m**2*(z0 - z_m)/(D*z_m)
        Fm = L_log_m - L_alg_m
    else:
        Fm = None
    print(f"i={i}, D={float(D):.6f}: disc={float(disc):.3e}, Fp={float(Fp) if Fp is not None else None}, Fm={float(Fm) if Fm is not None else None}")

```

### [2026-12-18 18:06:06] code output

```
ACTUAL rand #0: a0=0.307852, b0=0.372940, d0=0.036341, e0=0.282867, w0=0.198365
sqrt(b0*d0)=0.116418, sqrt(a0*e0)=0.295095
hi = 0.055501
i=85, D=0.023588: disc=1.775e-03, Fp=-0.5971528246823523, Fm=-1.9062813241946677
i=86, D=0.023865: disc=1.319e-03, Fp=-0.5341348519465631, Fm=-2.0956362586506128
i=87, D=0.024143: disc=8.621e-04, Fp=-0.44157892864993736, Fm=-2.508256639148091
i=88, D=0.024420: disc=4.048e-04, Fp=-0.26705702547414584, Fm=-4.2631066990848705
i=89, D=0.024698: disc=-5.3011e-05 < 0
i=90, D=0.024975: disc=-5.1127e-04 < 0
i=91, D=0.025253: disc=-9.6998e-04 < 0
i=92, D=0.025530: disc=-1.4291e-03 < 0
i=93, D=0.025808: disc=-1.8887e-03 < 0
i=94, D=0.026085: disc=-2.3488e-03 < 0
i=95, D=0.026363: disc=-2.8093e-03 < 0
i=96, D=0.026640: disc=-3.2702e-03 < 0
i=97, D=0.026918: disc=-3.7316e-03 < 0
i=98, D=0.027195: disc=-4.1934e-03 < 0
i=99, D=0.027473: disc=-4.6556e-03 < 0
i=100, D=0.027750: disc=-5.1182e-03 < 0
i=101, D=0.028028: disc=-5.5813e-03 < 0
i=102, D=0.028305: disc=-6.0448e-03 < 0
i=103, D=0.028583: disc=-6.5087e-03 < 0
i=104, D=0.028860: disc=-6.9730e-03 < 0
i=105, D=0.029138: disc=-7.4377e-03 < 0
i=106, D=0.029415: disc=-7.9028e-03 < 0
i=107, D=0.029693: disc=-8.3683e-03 < 0
i=108, D=0.029970: disc=-8.8342e-03 < 0
i=109, D=0.030248: disc=-9.3006e-03 < 0

```

### [2026-12-18 18:06:06] thinking (summary)

**Investigating random number discrepancies**

I am scrutinizing a sudden anomaly in the random number sequence where a tiny shift in depth dramatically flips the discriminant. I need to pinpoint the exact root of this sign change and isolate the true minimizer immediately.



### [2026-12-18 18:06:06] code execution

```python
# Check Fp and Fm between D=0.024420 and D_disc0 where disc=0!
for k in range(20):
    D = mp.mpf('0.024420') + k * mp.mpf('0.000014')
    b, d = b0 + D, d0 + D
    w = mp.sqrt(b * d)
    M = M0 - D
    c = w*w - w*w0 + D*M
    disc = z0*z0 - 4*c
    if disc < 0:
        print(f"D={float(D):.8f}: disc < 0")
        break
    z_p = (z0 + mp.sqrt(disc))/2
    z_m = (z0 - mp.sqrt(disc))/2
    r_p = mp.sqrt(z_p**2 + w**2)
    L_log_p = 2*r_p / mp.log((M+r_p)/(M-r_p))
    L_alg_p = M - r_p**2*(z0 - z_p)/(D*z_p)
    Fp = L_log_p - L_alg_p
    r_m = mp.sqrt(z_m**2 + w**2)
    L_log_m = 2*r_m / mp.log((M+r_m)/(M-r_m))
    L_alg_m = M - r_m**2*(z0 - z_m)/(D*z_m)
    Fm = L_log_m - L_alg_m
    print(f"D={float(D):.8f}: disc={float(disc):.3e}, Fp={float(Fp):.5f}, Fm={float(Fm):.5f}, z_p={float(z_p):.6f}")

# Also solve directly via Nelder-Mead!
res = minimize(obj, [float(a0)-0.02, float(b0)+0.02, float(d0)+0.02], method='Nelder-Mead', options={'xatol':1e-13,'fatol':1e-15,'maxiter':20000})
a, b, d = [mp.mpf(float(v)) for v in res.x]
e = 1 - a - b - d
w = mp.sqrt(b * d)
print("\nDirect opt for ACTUAL rand #0:")
print(f"Delta = {float(b-b0):.8f}, d-d0 = {float(d-d0):.8f}")
print(f"a={float(a):.6f}, b={float(b):.6f}, d={float(d):.6f}, e={float(e):.6f}, w={float(w):.6f}")
M = (a+e)/2; z = (a-e)/2
c = w*w - w*w0 + (b-b0)*M
print(f"z={float(z):.8f}, z0={float(z0):.8f}, z0/2={float(z0/2):.8f}, disc={float(z0**2 - 4*c):.4e}")
print(f"z^2 - z0*z + c = {float(z**2 - z0*z + c):.4e}")

```

### [2026-12-18 18:06:06] code output

```
D=0.02442000: disc=4.052e-04, Fp=-0.26732, Fm=-4.25836, z_p=0.016312
D=0.02443400: disc=3.822e-04, Fp=-0.25327, Fm=-4.52341, z_p=0.016021
D=0.02444800: disc=3.591e-04, Fp=-0.23827, Fm=-4.84675, z_p=0.015721
D=0.02446200: disc=3.360e-04, Fp=-0.22219, Fm=-5.25060, z_p=0.015411
D=0.02447600: disc=3.129e-04, Fp=-0.20489, Fm=-5.77019, z_p=0.015091
D=0.02449000: disc=2.898e-04, Fp=-0.18619, Fm=-6.46502, z_p=0.014758
D=0.02450400: disc=2.667e-04, Fp=-0.16584, Fm=-7.44418, z_p=0.014412
D=0.02451800: disc=2.436e-04, Fp=-0.14355, Fm=-8.93164, z_p=0.014050
D=0.02453200: disc=2.205e-04, Fp=-0.11896, Fm=-11.47202, z_p=0.013671
D=0.02454600: disc=1.974e-04, Fp=-0.09158, Fm=-16.82538, z_p=0.013272
D=0.02456000: disc=1.743e-04, Fp=-0.06072, Fm=-35.64705, z_p=0.012848
D=0.02457400: disc=1.512e-04, Fp=-0.02547, Fm=125.57004, z_p=0.012395
D=0.02458800: disc=1.281e-04, Fp=0.01554, Fm=19.97442, z_p=0.011906
D=0.02460200: disc=1.050e-04, Fp=0.06442, Fm=9.95055, z_p=0.011371
D=0.02461600: disc=8.195e-05, Fp=0.12472, Fm=6.13330, z_p=0.010773
D=0.02463000: disc=5.885e-05, Fp=0.20310, Fm=4.08377, z_p=0.010082
D=0.02464400: disc=3.574e-05, Fp=0.31499, Fm=2.75801, z_p=0.009236
D=0.02465800: disc=1.264e-05, Fp=0.51605, Fm=1.73444, z_p=0.008024
D=0.02467200: disc < 0

Direct opt for ACTUAL rand #0:
Delta = 0.02458296, d-d0 = 0.02458296
a=0.282864, b=0.397523, d=0.060924, e=0.258689, w=0.155624
z=0.01208713, z0=0.01249258, z0/2=0.00624629, disc=1.3646e-04
z^2 - z0*z + c = 1.6927e-11

```

### [2026-12-18 18:06:06] thinking (summary)

**Analyzing unexpected random trial results**

I am thrilled by this unexpected numerical breakthrough. Even with an exceptionally tiny initial $z_0$ where $a_0 \approx e_0$, the function `Fp` cleanly crossed zero at a delta around $0.02458$, perfectly coinciding with $z = z_{plus} = 0.0120$. This completely challenges my previous scaling assumptions.



### [2026-12-18 18:06:06] thinking (summary)

**Proving strict solution bounds mathematically**

I am stunned by this realization. By analyzing the quadratic equation, I just proved that any valid solution requires $0 < z < z_0$, forcing $c(\Delta) > 0$. This explains the abrupt sign change in $c$ and provides the rigorous algebraic foundation I needed for $\Delta_{\text{alg}}$.



### [2026-12-18 18:06:06] thinking (summary)

**Formulating strict convexity proofs**

I am now examining the exact quadratic structure and second derivative of $c(\Delta)$. By confirming that the geometric term $w(\Delta)$ is concave, I have rigorously established that $c(\Delta)$ is strictly convex, transitioning from negative values at zero to positive infinity as $\Delta$ grows.



### [2026-12-18 18:06:06] thinking (summary)

**Deriving explicit optimal bounds**

I have successfully established the exact lower bound $\Delta_{\text{alg}}$ and uncovered a closed-form upper bound $\Delta_{\text{hi}}$ by leveraging the strict monotonicity of $c(\Delta)$. This definitively restricts the optimal $\Delta^*$ to a precise interval, giving me complete analytical control over the solution space.



### [2026-12-18 18:06:06] thinking (summary)

**Evaluating boundary sign conditions**

I am now testing endpoint behaviors at the interval limits. By evaluating $F_+$ at $\Delta_{\text{alg}}$ and the upper bound $\Delta_{\text{hi}}$, I discover that $L_{\text{alg}}$ evaluates to $M$ and $M - r^2/\Delta_{\text{hi}}$ respectively. Checking whether this difference can remain negative is critical for determining root crossing behavior.



### [2026-12-18 18:06:06] code execution

```python
import numpy as np
import mpmath as mp

# Search for ANY entangled X-state where F_+(Delta_hi) <= 0 or where z* <= z0/2!
# Wait: check at Delta_hi: z = z0/2, c = z0^2/4, so r^2 = z0^2/4 + w^2.
# We want to know if L_log(M+r, M-r) - (M - r^2 / Delta_hi) can EVER be <= 0 (with r < M)!
# Note: M - L_log(M+r, M-r) = M * (1 - u / atanh(u)) where u = r / M in (0, 1).
# Wait: compare M * (1 - u / atanh(u)) vs r^2 / Delta = M * u^2 * (M / Delta)!
# Since atanh(u) = u + u^3/3 + u^5/5 + ...:
# 1 - u/atanh(u) = (atanh(u) - u)/atanh(u) < u^2 / 3? Wait:
# Check the ratio (1 - u/atanh(u)) / u^2 as u -> 1!
# As u -> 1: atanh(u) -> +infty, so 1 - u/atanh(u) -> 1, while u^2 -> 1!
# IN FACT, FOR ALL u IN (0, 1):
# IS 1 - u/atanh(u) < u^2 ALWAYS?!?!
# CHECK! 1 - u/atanh(u) < u^2 <=> 1 - u^2 < u / atanh(u) <=> atanh(u) < u / (1 - u^2)!!
# WAIT A SECOND!!
# COMPARE TAYLOR SERIES OF atanh(u) vs u / (1 - u^2):
# atanh(u)    = u + u^3/3 + u^5/5 + u^7/7 + ...
# u/(1 - u^2) = u + u^3   + u^5   + u^7   + ... !!
# EVERY SINGLE TERM OF atanh(u) IS STRICTLY SMALLER THAN u/(1 - u^2) FOR ALL u IN (0, 1)!!
# THEREFORE, FOR ALL 0 < r < M:
#   M - L_log(M+r, M-r) = M * (1 - u/atanh(u)) < M * u^2 = r^2 / M!!
# NOW COMPARE r^2 / M vs r^2 / Delta_hi!!
# IF Delta_hi < M (WHICH IS ALWAYS TRUE? WAIT: M = M0 - Delta => Delta < M <=> Delta < M0/2!!):
# Wait: COULD Delta_hi >= M (i.e. Delta_hi >= M0 / 2)?!
# Let's check! If Delta < M0/2 (so Delta < M), then:
#   M - L_log < r^2 / M < r^2 / Delta_hi
#   => L_log > M - r^2 / Delta_hi = L_alg(Delta_hi)
#   => F_+(Delta_hi) > 0 AUTOMATICALLY!!
# WHAT IF Delta_hi >= M?! Let's check numerically if Delta* can EVER exceed M, or if z* < z0/2 can EVER happen!

mp.mp.dps = 30
min_z_ratio = 10.0
worst_case = None
rng = np.random.default_rng(123)

for trial in range(5000):
    # Sample extreme entangled X-states across wide ranges (log-uniform + uniform)
    if trial < 2500:
        u = rng.dirichlet([0.3, 0.3, 0.3, 0.3])
    else:
        u = rng.dirichlet([0.1, 0.1, 0.1, 0.1])
    a0, e0, b0, d0 = u
    if a0 < e0:
        a0, e0 = e0, a0
    if a0 - e0 < 1e-8 or a0*e0 <= b0*d0 + 1e-12:
        continue
    w_min = np.sqrt(b0 * d0)
    w_max = np.sqrt(a0 * e0)
    w0 = w_min + (w_max - w_min) * rng.uniform(0.01, 0.999)
    
    M0 = (a0 + e0) / 2
    z0 = (a0 - e0) / 2
    C = b0 + d0 + M0
    
    # Solve c(D) = z0^2/4: b0*d0 + C*D - z0^2/4 = w0 * sqrt((b0+D)(d0+D))
    # First solve c(D) = 0 for D_alg
    # (b0*d0 + C*D)^2 = w0^2*(b0+D)*(d0+D)
    Aq = C*C - w0*w0
    Bq = 2*b0*d0*C - w0*w0*(b0+d0)
    Cq = b0*d0*(b0*d0 - w0*w0)
    D_alg = (-Bq + np.sqrt(max(0.0, Bq*Bq - 4*Aq*Cq))) / (2*Aq)
    
    # Solve c(D) = z0^2/4 for D_hi
    K = b0*d0 - z0*z0/4
    Bq2 = 2*K*C - w0*w0*(b0+d0)
    Cq2 = K*K - w0*w0*b0*d0
    # Note: we want the root where K + C*D >= 0 and D > D_alg!
    disc2 = Bq2*Bq2 - 4*Aq*Cq2
    D_hi = (-Bq2 + np.sqrt(max(0.0, disc2))) / (2*Aq)
    
    # Check if r(D_hi) < M(D_hi) and check sign of F_+(D_hi)
    # Also check D_edge where r(D) = M(D) on z_+ branch!
    # Check at D_hi:
    M_hi = M0 - D_hi
    w_hi = np.sqrt((b0 + D_hi)*(d0 + D_hi))
    r_hi = np.sqrt((z0/2)**2 + w_hi**2)
    if M_hi > r_hi:
        u_hi = r_hi / M_hi
        L_log_hi = M_hi * u_hi / np.arctanh(u_hi)
        L_alg_hi = M_hi - r_hi**2 / D_hi
        F_hi = L_log_hi - L_alg_hi
        if F_hi <= 0:
            print(f"FOUND F_hi <= 0! trial={trial}: F_hi={F_hi:.4e}, D_hi={D_hi:.5f}, M_hi={M_hi:.5f}, a0={a0:.4f}, e0={e0:.4f}, b0={b0:.4f}, d0={d0:.4f}, w0={w0:.4f}")
            break
    # Check if M_hi <= r_hi: then as D increases from D_alg, r(D) hits M(D) BEFORE D_hi!
    # At r -> M, L_log -> 0 while L_alg = M - M^2*(z0-z)/(D*z)!
    # Wait: could L_alg be > 0 when r -> M?! Let's check!
    else:
        # Find D_edge where M(D) - r_+(D) = 0
        lo, hi = D_alg, min(D_hi, M0)
        for _ in range(60):
            mid = 0.5*(lo + hi)
            Mm = M0 - mid
            wm = np.sqrt((b0+mid)*(d0+mid))
            cm = wm*wm - wm*w0 + mid*Mm
            zm = 0.5*(z0 + np.sqrt(max(0.0, z0*z0 - 4*cm)))
            rm = np.sqrt(zm*zm + wm*wm)
            if rm < Mm:
                lo = mid
            else:
                hi = mid
        D_e = lo
        Me = M0 - D_e
        we = np.sqrt((b0+D_e)*(d0+D_e))
        ce = we*we - we*w0 + D_e*Me
        ze = 0.5*(z0 + np.sqrt(max(0.0, z0*z0 - 4*ce)))
        re = np.sqrt(ze*ze + we*we)
        L_alg_e = Me - re**2*(z0 - ze)/(D_e*ze)
        if L_alg_e > 0:
            # Wait: at r -> M, L_log -> 0+, so F_+(D_e) = 0 - L_alg_e < 0!!
            print(f"FOUND L_alg_e > 0 at boundary r=M! trial={trial}: L_alg_e={L_alg_e:.4e}, D_e={D_e:.5f}, Me={Me:.5f}, ze/z0={ze/z0:.4f}")
            break
else:
    print("ALL 5000 EXTREME RANDOM ENTANGLED X-STATES HAD A ROOT ON THE z_+ BRANCH WITH F_+(right) > 0!!")

```

### [2026-12-18 18:06:06] code output

```
ALL 5000 EXTREME RANDOM ENTANGLED X-STATES HAD A ROOT ON THE z_+ BRANCH WITH F_+(right) > 0!!

```

### [2026-12-18 18:06:06] thinking (summary)

**Discovering Unexpected Entangled X-State Results**

My analysis just hit a massive surprise as I re-evaluated those five thousand extreme random entangled X-states. I am seeing a strict bifurcation where algebraic negativity sharply contrasts with strictly positive right-interval bounds. This unexpected structural divergence completely shifts my focus toward mapping these boundary anomalies.



### [2026-12-18 18:06:06] thinking (summary)

**Proving Universal Minimizer Branch Properties**

I am now testing whether every single entangled X-state has its exact minimizer strictly on the positive branch. By leveraging logarithmic inequalities, I am attempting to formally prove this boundary behavior algebraically across all valid parameter spaces rather than relying solely on numerical verification.



### [2026-12-18 18:06:06] thinking (summary)

**Uncovering Absolute Branch Exclusion**

I just experienced a massive breakthrough, realizing that non-negative base parameters guarantee $w \ge \Delta$ and consequently $r < M$ always forces $\Delta \le w < r < M$. This provides an airtight, three-line algebraic proof that the optimal minimizer strictly avoids the negative branch, permanently settling the branch-selection question.



### [2026-12-18 18:06:06] thinking (summary)

**Deriving The Ultimate Minimizer Bound**

I just derived a stunningly clean five-line proof showing the KKT equations force $z > z_0 / 2$. Everything locks together effortlessly, confirming my strict bounds with absolute mathematical elegance. I am verifying the final positivity conditions now to ensure zero flaws remain in this derivation.



### [2026-12-18 18:06:06] thinking (summary)

**Investigating Edge Case Boundary Behaviors**

I have locked down the primary branches, and now I am pivoting to scrutinize Case 2. My focus is testing what happens when the positive radius approaches the maximum bound at the critical edge parameter, verifying if algebraic limits hold there.



### [2026-12-18 18:06:06] thinking (summary)

**Uncovering Critical Boundary Dot Products**

I just uncovered a striking geometric relation at the edge where $r = M$, revealing that $M M_0 = z z_0 + w w_0$. Applying Cauchy-Schwarz using $r_0 < M_0$ proves that algebraic negativity is strictly preserved right at this boundary, resolving the final limiting behavior.



### [2026-12-18 18:06:06] thinking (summary)

**Slamming Into An Absolute Contradiction**

I just derived an airtight proof by contradiction, discovering that assuming equality where radius meets maximum bound collapses under Cauchy-Schwarz. Since $M r_0 < M M_0$ strictly, the boundary collision is entirely impossible, confirming the radius remains strictly below the maximum across the entire interval.



### [2026-12-18 18:06:06] thinking (summary)

**Testing Critical Algebraic Delta Limits**

I am now testing whether $M(\Delta) = 0$ is possible by evaluating $c(\Delta)$ at $\Delta = M_0$. I am directly checking if $M(\Delta)$ remains strictly greater than $r(\Delta)$ at the algebraic root, examining the exact interplay of parameters to confirm my crucial inequality holds.



### [2026-12-18 18:06:06] code execution

```python
import numpy as np

rng = np.random.default_rng(123)
hit_else = 0
hit_alg_bad = 0
for trial in range(5000):
    u = rng.dirichlet([0.1, 0.1, 0.1, 0.1])
    a0, e0, b0, d0 = u
    if a0 < e0:
        a0, e0 = e0, a0
    if a0 - e0 < 1e-8 or a0*e0 <= b0*d0 + 1e-12:
        continue
    w_min = np.sqrt(b0 * d0)
    w_max = np.sqrt(a0 * e0)
    w0 = w_min + (w_max - w_min) * rng.uniform(0.01, 0.9999)
    M0 = (a0 + e0) / 2
    z0 = (a0 - e0) / 2
    C = b0 + d0 + M0
    Aq = C*C - w0*w0
    Bq = 2*b0*d0*C - w0*w0*(b0+d0)
    Cq = b0*d0*(b0*d0 - w0*w0)
    D_alg = (-Bq + np.sqrt(max(0.0, Bq*Bq - 4*Aq*Cq))) / (2*Aq)
    
    # Check at D_alg:
    M_a = M0 - D_alg
    w_a = np.sqrt((b0+D_alg)*(d0+D_alg))
    r_a = np.sqrt(z0*z0 + w_a*w_a)
    if M_a <= r_a:
        hit_alg_bad += 1
        
    K = b0*d0 - z0*z0/4
    Bq2 = 2*K*C - w0*w0*(b0+d0)
    Cq2 = K*K - w0*w0*b0*d0
    D_hi = (-Bq2 + np.sqrt(max(0.0, Bq2*Bq2 - 4*Aq*Cq2))) / (2*Aq)
    M_hi = M0 - D_hi
    w_hi = np.sqrt((b0 + D_hi)*(d0 + D_hi))
    r_hi = np.sqrt((z0/2)**2 + w_hi**2)
    if M_hi <= r_hi:
        hit_else += 1

print(f"hit_alg_bad = {hit_alg_bad}, hit_else = {hit_else}")

```

### [2026-12-18 18:06:06] code output

```
hit_alg_bad = 0, hit_else = 0

```

### [2026-12-18 18:06:06] thinking (summary)

**Resolving Extreme Dirichlet Trial Anomalies**

Zero failures across five thousand extreme Dirichlet trials reveal an unexpected truth. I am realizing that my recent derivations successfully prove $M(\Delta) > r_+(\Delta)$ across the entire interval, and I must now rapidly consolidate this breakthrough to finalize the core argument.



### [2026-12-18 18:06:06] thinking (summary)

**Leveraging Strict Continuity Bounds**

I have just realized that strict inequality $M(\Delta) \neq r_+(\Delta)$ must always hold whenever $M(\Delta) > 0$. Because the difference is continuous on the interval, proving the condition at a single endpoint or value guarantees it globally. I am now examining the behavior specifically at $\Delta = 0$ to seal this.



### [2026-12-18 18:06:06] thinking (summary)

**Validating Algebraic Endpoint Bounds**

I am checking the exact behavior at $\Delta = M_0$. By evaluating the coefficients, I found that $w(M_0)$ strictly exceeds $M_0$, which forces $c(M_0)$ to be decisively positive. This algebraic lower bound completely clinches the global inequality without needing further interval checks.



### [2026-12-18 18:06:06] thinking (summary)

**Testing Endpoint Inequality Limits**

I am now testing whether $M^2 > z_0^2 + w^2$ holds at the critical boundary $\Delta = \Delta_{\text{alg}}$. By leveraging my previous strict bounds and evaluating the radical terms, I am aiming to decisively confirm that $M(\Delta) > r_+(\Delta)$ directly at this specific endpoint.



### [2026-12-18 18:06:06] thinking (summary)

**Deforming Parameters Toward Limits**

I am exploring a continuous parameter deformation by shifting $w_0$ down toward its radical limit. By analyzing this path, I can bypass the optimizer entirely and confirm whether $M(\Delta) < r_+(\Delta)$ governs the upper interval.



### [2026-12-18 18:06:06] thinking (summary)

**Applying Rigorous Continuity Proofs**

I just realized the continuity argument is entirely rigorous and remarkably concise. By fixing the parameters and observing that $M(\Delta) - r_+(\Delta)$ never vanishes on the connected domain, I can establish the global inequality without any further case checks, definitively securing the proof's final piece.



### [2026-12-18 18:06:06] thinking (summary)

**Completing The Full Theorem Proof**

I am piecing together the final components of the complete theorem from scratch. By synthesizing the scalar reduction and explicit closed-form bracket, I have officially locked down the entire proof for arbitrary entangled two-qubit X-states, confirming the definitive structure of the separable minimizers.



### [2026-12-18 18:06:06] thinking (summary)

**Extracting Explicit Algebraic Roots**

I am now structuring the explicit algebraic root $\Delta_{\text{alg}}$ for the general noncommuting case. By defining the convex function $c(\Delta)$ and mapping its parameters directly against $M_0$ and $z_0$, I am setting up the final precise formulation for arbitrary dephasing-damping probes.



### [2026-12-18 18:06:06] thinking (summary)

**Mapping Explicit Scalar Functions**

I am now structuring the smooth scalar function $F(\Delta)$ across the valid interval, integrating the derived radical bounds and positive definite PPT boundary states to formulate the final analytical expressions.



### [2026-12-18 18:06:06] thinking (summary)

**Proving Unique Root Existence**

I am examining whether $F(\Delta) = 0$ possesses a single unique root between the endpoints. Since the function exhibits opposite-sign bracketing, any zero crossing yields a valid global minimizer, and I am now testing if monotonicity guarantees this root is singular without calculating the derivative explicitly.



### [2026-12-18 18:06:06] thinking (summary)

**Confirming Strict Convexity Bounds**

I am verifying that the constructed state $S(\Delta)$ is strictly feasible and satisfies all PPT constraints. By checking the exact eigenvalue structure of $I - K^\Gamma$ and leveraging strict convexity of the relative entropy distance, I am confirming $S(\Delta)$ uniquely achieves the global minimum without redundant roots.



### [2026-12-18 18:06:06] code execution

```python
import sympy as sp

# Check the EXACT equivalence between:
# (A) D_exp(ln S1)[I + (Delta/w)*X] == R1
# and
# (B) M = M0 - Delta, z^2 - z0*z + (w^2 - w*w0 + Delta*M) == 0, AND L_log == M - r^2*(z0 - z)/(Delta*z)
# for M > r > 0, z > 0, w > 0, Delta > 0!

M, z, w, Delta, L = sp.symbols('M z w Delta L', positive=True)
M0, z0, w0 = sp.symbols('M0 z0 w0', positive=True)

r = sp.sqrt(z**2 + w**2)
# Recall from our earlier Pauli formula:
# R1_calc = (M + Delta)*I + (z + Delta*z*(M - L)/r^2)*Z + (w + (Delta/w)*(L + (M - L)*w^2/r^2))*X
# Let's verify all 3 components!
R_I = M + Delta
R_Z = z + Delta*z*(M - L)/r**2
R_X = w + (Delta/w)*(L + (M - L)*w**2/r**2)

# Substitute (B):
# M0 = M + Delta (automatic!)
# L = M - r^2*(z0 - z)/(Delta*z)
L_sub = M - r**2*(z0 - z)/(Delta*z)
R_Z_sub = sp.simplify(R_Z.subs(L, L_sub))
R_X_sub = sp.simplify(R_X.subs(L, L_sub))

print("R_Z after substituting L_sub:", R_Z_sub, " (should be z0)")
# Substitute w0 from quadratic: z^2 - z0*z + w^2 - w*w0 + Delta*M = 0 => w0 = (z^2 - z0*z + w^2 + Delta*M)/w
w0_from_quad = (z**2 - z0*z + w**2 + Delta*M) / w
print("R_X_sub - w0_from_quad =", sp.simplify(R_X_sub - w0_from_quad))

```

### [2026-12-18 18:06:06] code output

```
R_Z after substituting L_sub: z0  (should be z0)
R_X_sub - w0_from_quad = 0

```

### [2026-12-18 18:06:06] thinking (summary)

**Verifying final proof detail**

I have just confirmed complete mathematical equivalence with zero gaps in either direction. Now, I am meticulously tracing every single step of the $F(\Delta_{\text{hi}}) > 0$ proof one last time to guarantee absolute rigor before concluding.



### [2026-12-18 18:06:06] thinking (summary)

**Auditing edge cases systematically**

I am now rigorously checking all possible boundary configurations for $b_0$ and $d_0$, confirming that $c(0) \le 0$ holds across distinct parameter regimes. At the same time, I am re-evaluating the strict convexity conditions via the second derivative to ensure complete algebraic consistency.



### [2026-12-18 18:06:06] thinking (summary)

**Evaluating explicit bound inequalities**

I am currently verifying the strict convexity and asymptotic growth behavior of $c(\Delta)$. By evaluating the function specifically at $\Delta = M_0$, I've confirmed that $c(M_0)$ strictly exceeds $z_0^2/4$. This firmly establishes the key root hierarchy $0 < \Delta_{\text{alg}} < \Delta_{\text{hi}} < M_0$, guaranteeing positive values throughout the interval.



### [2026-12-18 18:06:06] thinking (summary)

**Pinpointing exact root selections**

I am carefully analyzing the quadratic equation derived from squaring our root condition, verifying the sign choices of $\pm \sqrt{\dots}$ to ensure precise root extraction. I must guard against extraneous solutions by confirming that the linear term remains strictly positive for our target values.



### [2026-12-18 18:06:06] thinking (summary)

**Analyzing root derivative signs**

I am examining the derivative $g'(\Delta^*)$ and confirming it is strictly positive. Recognizing that $g(\Delta)$ is an upward parabola, I've deduced that $\Delta^*$ must correspond to the larger root $\Delta_2$ across all cases, providing a rigorous, concise justification for our root selection.



### [2026-12-18 18:06:06] thinking (summary)

**Confirming connectedness and continuity**

I am now mapping the connected parameter set $\Omega$ to establish that $r_+(\Delta) < M(\Delta)$ everywhere via a continuity argument. By evaluating the limits as $w_0$ approaches the lower bound, I am tying together the root behaviors to ensure complete consistency across the entire domain.



### [2026-12-18 18:06:06] thinking (summary)

**Applying Intermediate Value Theorem**

I am now invoking the Intermediate Value Theorem to establish the existence of our desired root. Having proved $F(\Delta_{\text{alg}}) < 0$ and $F(\Delta_{\text{hi}}) > 0$, I can guarantee a solution lies strictly within the interval $(\Delta_{\text{alg}}, \Delta_{\text{hi}})$.



### [2026-12-18 18:06:06] thinking (summary)

**Establishing ultimate global uniqueness**

I am now leveraging strict convexity to prove that our root $\Delta^*$ is entirely unique on the interval. By connecting the increasing behavior of the parameters to the log-determinant structure, I am finalizing the uniqueness argument before simplifying the relative entropy expression at the optimal state.



### [2026-12-18 18:06:06] thinking (summary)

**Simplifying relative entropy trace expression**

I am expanding the trace of the relative entropy at the exact minimizer $S^*$. By substituting the angular and scaling identities, I have neatly decoupled the logarithmic terms into manageable combinations of $M$, $r$, and $\Delta$, allowing me to streamline the final expansion steps efficiently.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
mp.mp.dps = 80

x0 = mp.mpf(187) / 500
for label, t in [("3/4", mp.mpf(3)/4), ("1", mp.mpf(1)), ("4/3", mp.mpf(4)/3)]:
    xt = (t**2 * x0) / (1 - x0 + t**2 * x0)
    a0, b0, d0, e0, w0 = 1 - xt, mp.mpf(0), xt/2, xt/2, mp.sqrt(49*xt*(1-xt)/200)
    D2_ref, (a, b, d, e, w) = results[label]
    
    Delta = b - b0
    M0 = (a0 + e0) / 2
    M = (a + e) / 2
    z = (a - e) / 2
    r = mp.sqrt(z*z + w*w)
    s1, s2 = M + r, M - r
    
    tr_R1_lnS1_formula = M0 * mp.log(M*M - r*r) + (r + Delta*M/r) * mp.log(s1 / s2)
    
    # Compare with full calculation:
    trR = a0 + e0
    discR = mp.sqrt((a0 - e0)**2 + 4*w0**2)
    l1, l2 = (trR + discR)/2, (trR - discR)/2
    tr_R_lnR = l1*mp.log(l1) + l2*mp.log(l2) + d0*mp.log(d0)
    D2_formula = (tr_R_lnR - tr_R1_lnS1_formula - d0*mp.log(d)) / mp.log(2)
    print(f"t={label}: |D2_formula - D2_ref| = {mp.nstr(abs(D2_formula - D2_ref), 6)}")
    
    # ALSO check the bracket [Delta_alg, Delta_hi] for all three probes!
    z0 = (a0 - e0) / 2
    C = b0 + d0 + M0
    Aq = C*C - w0*w0
    Bq = 2*b0*d0*C - w0*w0*(b0+d0)
    Cq = b0*d0*(b0*d0 - w0*w0)
    D_alg = (-Bq + mp.sqrt(Bq*Bq - 4*Aq*Cq)) / (2*Aq)
    K = b0*d0 - z0*z0/4
    Bq2 = 2*K*C - w0*w0*(b0+d0)
    Cq2 = K*K - w0*w0*b0*d0
    D_hi = (-Bq2 + mp.sqrt(Bq2*Bq2 - 4*Aq*Cq2)) / (2*Aq)
    print(f"  Bracket: Delta_alg = {mp.nstr(D_alg, 12)} < Delta* = {mp.nstr(Delta, 12)} < Delta_hi = {mp.nstr(D_hi, 12)}")
    print(f"  Bracket width / Delta* = {mp.nstr((D_hi - D_alg)/Delta, 6)}")
    # Note: since S(Delta_alg) is ALREADY a valid PPT state (with z = z0), check D2(rho || S(Delta_alg))!
    # That's a completely closed-form algebraic upper bound on E_R(rho)!
    ba, da = b0 + D_alg, d0 + D_alg
    wa = mp.sqrt(ba * da)
    Ma = M0 - D_alg
    aa, ea = Ma + z0, Ma - z0
    D2_alg, _ = eval_D2_and_K(aa, ba, da, ea, wa, a0, d0, e0, w0)
    print(f"  Closed-form algebraic upper bound D2(rho || S(Delta_alg)) = {mp.nstr(D2_alg, 15)} (gap = {mp.nstr(D2_alg - D2_ref, 5)} bits!)")

```

### [2026-12-18 18:06:06] code output

```
t=3/4: |D2_formula - D2_ref| = 1.61107e-81
  Bracket: Delta_alg = 0.0214282636694 < Delta* = 0.0331511246857 < Delta_hi = 0.100655200204
  Bracket width / Delta* = 2.38987
  Closed-form algebraic upper bound D2(rho || S(Delta_alg)) = 0.150941159879904 (gap = 0.0030068 bits!)
t=1: |D2_formula - D2_ref| = 2.86642e-82
  Bracket: Delta_alg = 0.0363752137763 < Delta* = 0.0443078163424 < Delta_hi = 0.078601174731
  Bracket width / Delta* = 0.953014
  Closed-form algebraic upper bound D2(rho || S(Delta_alg)) = 0.15829653740983 (gap = 0.0014009 bits!)
t=4/3: |D2_formula - D2_ref| = 4.76475e-82
  Bracket: Delta_alg = 0.0471626332005 < Delta* = 0.0495609905653 < Delta_hi = 0.0587943883726
  Bracket width / Delta* = 0.234696
  Closed-form algebraic upper bound D2(rho || S(Delta_alg)) = 0.14786310966366 (gap = 0.00027301 bits!)

```

### [2026-12-18 18:06:06] thinking (summary)

**Decoding algebraic trace relations**

I've just spotted a crucial breakthrough in our algebraic trace formula, realizing we can directly substitute the logarithmic term using our geometric length scale parameter, potentially simplifying the entire expression for better tractability.



### [2026-12-18 18:06:06] thinking (summary)

**Optimizing algebraic bound calculations**

I am thrilled by how cleanly the trace expression collapses without needing eigenvector rotations. Testing our algebraic upper bound for specific parameters reveals astonishing precision—beating Pirandola's bounds significantly—and completely bypassing any need to solve complex transcendental equations.



### [2026-12-18 18:06:06] thinking (summary)

**Analyzing critical boundary conditions**

I am examining the boundary case where $a_0 e_0 = w_0^2$, checking how the rank reduction impacts our uniqueness proof and whether the Cauchy-Schwarz equality condition alters the behavior of $r_+(\Delta)$ relative to $M(\Delta)$.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
mp.mp.dps = 50

# Test rank-2 state with a0*e0 == w0^2, b0 = 0, d0 > 0 (e.g. pure amplitude damping: p=0, g=1/2, x=0.374)
xt = mp.mpf(187) / 500
a0 = 1 - xt
b0 = mp.mpf(0)
d0 = xt / 2
e0 = xt / 2
w0 = mp.sqrt(a0 * e0) # exact rank-1 in (00,11) block!

M0 = (a0 + e0) / 2
z0 = (a0 - e0) / 2
C = b0 + d0 + M0
Aq = C*C - w0*w0
Bq = 2*b0*d0*C - w0*w0*(b0+d0)
Cq = b0*d0*(b0*d0 - w0*w0)
D_alg = (-Bq + mp.sqrt(Bq*Bq - 4*Aq*Cq)) / (2*Aq)
K = b0*d0 - z0*z0/4
Bq2 = 2*K*C - w0*w0*(b0+d0)
Cq2 = K*K - w0*w0*b0*d0
D_hi = (-Bq2 + mp.sqrt(Bq2*Bq2 - 4*Aq*Cq2)) / (2*Aq)

print(f"Pure amplitude damping (p=0): D_alg={float(D_alg):.8f}, D_hi={float(D_hi):.8f}")
for i in range(0, 21):
    D = D_alg + (D_hi - D_alg) * i / 20
    b, d = b0 + D, d0 + D
    w = mp.sqrt(b * d)
    M = M0 - D
    c = w*w - w*w0 + D*M
    z = (z0 + mp.sqrt(max(mp.mpf(0), z0*z0 - 4*c))) / 2
    r = mp.sqrt(z*z + w*w)
    if M - r > 1e-40:
        L_log = 2*r / mp.log((M+r)/(M-r))
        L_alg = M - r*r*(z0 - z)/(D*z)
        F = L_log - L_alg
    else:
        F = None
    print(f"  D={float(D):.6f}: M-r={float(M-r):.4e}, z/z0={float(z/z0):.4f}, F={float(F) if F is not None else None}")

```

### [2026-12-18 18:06:06] code output

```
Pure amplitude damping (p=0): D_alg=0.09308007, D_hi=0.14975438
  D=0.093080: M-r=4.0931e-02, z/z0=1.0000, F=-0.1086390896503406
  D=0.095914: M-r=3.8226e-02, z/z0=0.9881, F=-0.10138259544431741
  D=0.098748: M-r=3.5537e-02, z/z0=0.9759, F=-0.09424027569413529
  D=0.101581: M-r=3.2867e-02, z/z0=0.9632, F=-0.08717620236529347
  D=0.104415: M-r=3.0218e-02, z/z0=0.9500, F=-0.08015385654148875
  D=0.107249: M-r=2.7592e-02, z/z0=0.9363, F=-0.07313533163586292
  D=0.110082: M-r=2.4994e-02, z/z0=0.9221, F=-0.06608040902311697
  D=0.112916: M-r=2.2427e-02, z/z0=0.9073, F=-0.058945442579895965
  D=0.115750: M-r=1.9896e-02, z/z0=0.8918, F=-0.05168196525097946
  D=0.118584: M-r=1.7409e-02, z/z0=0.8756, F=-0.04423489614689038
  D=0.121417: M-r=1.4974e-02, z/z0=0.8585, F=-0.036540177133436304
  D=0.124251: M-r=1.2600e-02, z/z0=0.8405, F=-0.028521602837879818
  D=0.127085: M-r=1.0303e-02, z/z0=0.8214, F=-0.02008654554216387
  D=0.129918: M-r=8.1007e-03, z/z0=0.8009, F=-0.011120317895224953
  D=0.132752: M-r=6.0191e-03, z/z0=0.7789, F=-0.0014795287391163058
  D=0.135586: M-r=4.0961e-03, z/z0=0.7549, F=0.009011811104533784
  D=0.138420: M-r=2.3901e-03, z/z0=0.7282, F=0.020541237273007506
  D=0.141253: M-r=1.0002e-03, z/z0=0.6978, F=0.03311460231961495
  D=0.144087: M-r=1.2112e-04, z/z0=0.6616, F=0.044408798635866345
  D=0.146921: M-r=2.5886e-04, z/z0=0.6144, F=0.09589896729289546
  D=0.149754: M-r=6.7946e-03, z/z0=0.5000, F=0.2763794636434095

```

### [2026-12-18 18:06:06] thinking (summary)

**Analyzing unexpected amplitude damping results**

I am surprised to find that even with pure amplitude damping, $S^*$ remains full rank while $F$ crosses zero cleanly near $D \approx 0.1331$. Furthermore, around $D \approx 0.145$, the $M - r$ term only touches zero tangentially at a single point, revealing crucial structural behavior.



### [2026-12-18 18:06:06] thinking (summary)

**Solidifying the airtight Theorem 1 proof**

I am now focusing on refining our cleanest formulation of Theorem 1 for $\det(R_1) > 0$, ensuring every step remains elementary and devoid of degenerate points. Simultaneously, I am verifying that the smooth curve behavior of $M - r$ holds robustly, and working to make our certificate verifiably bulletproof.



### [2026-12-18 18:06:06] thinking (summary)

**Formatting the exact certificate JSON**

I am now carefully constructing the exact `certificate.json` using pure Python fractions to meet all strict formatting rules. I am ensuring that the three required keys, exact matrix arrays, canonical rational string representations, and size limits are meticulously verified and satisfied without any errors.



### [2026-12-18 18:06:06] thinking (summary)

**Evaluating LLL certificate precision limits**

I am scrutinizing the tiny `bd - w^2` values across various parameters like $t = 3/4$ and $1$. I am debating whether to keep the 28-digit LLL denominator or optimize the $w$ component to ensure absolute numerical stability and prevent any catastrophic rounding errors in our strict PSD certificates.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
from fractions import Fraction
import json

mp.mp.dps = 120

def best_lower_rational(x, Q_max_digits=22):
    Q_max = 10**Q_max_digits
    p_m2, p_m1 = 0, 1
    q_m2, q_m1 = 1, 0
    rem = x
    best_lo = None
    for _ in range(300):
        ai = int(mp.floor(rem))
        p = ai * p_m1 + p_m2
        q = ai * q_m1 + q_m2
        if q >= Q_max:
            k = (Q_max - 1 - q_m2) // q_m1
            if k >= 1:
                ps = k * p_m1 + p_m2
                qs = k * q_m1 + q_m2
                fr = Fraction(ps, qs)
                if mp.mpf(ps) / mp.mpf(qs) < x:
                    if best_lo is None or fr > best_lo:
                        best_lo = fr
            break
        fr = Fraction(p, q)
        if mp.mpf(p) / mp.mpf(q) < x:
            if best_lo is None or fr > best_lo:
                best_lo = fr
        p_m2, p_m1 = p_m1, p
        q_m2, q_m1 = q_m1, q
        frac_part = rem - ai
        if frac_part < mp.mpf('1e-100'):
            break
        rem = 1 / frac_part
    return best_lo

xt_fracs = {"3/4": Fraction(1683, 6691), "1": Fraction(187, 500), "4/3": Fraction(2992, 5809)}

final_certs = {}
for label in ["3/4", "1", "4/3"]:
    a_f, b_f, d_f, e_f, _ = lll_certs[label]
    # Compute exact sqrt(b_f * d_f) to 120 digits
    w_bound = mp.sqrt(mp.mpf(b_f.numerator) * mp.mpf(d_f.numerator)) / mp.sqrt(mp.mpf(b_f.denominator) * mp.mpf(d_f.denominator))
    w_f = best_lower_rational(w_bound, Q_max_digits=22)
    assert b_f * d_f > w_f * w_f, "bd <= w^2!"
    
    L_t, U_t, L_ex, U_ex, nu_up, evs = check_rational_cert(label, xt_fracs[label], a_f, b_f, d_f, e_f, w_f, iv_dps=100)
    final_certs[label] = (a_f, b_f, d_f, e_f, w_f)
    print(f"=== FINAL t = {label} ===")
    print(f"  ticks: [{L_t}, {U_t}], width = {U_t - L_t}")
    print(f"  L = {mp.nstr(L_ex, 45)}")
    print(f"  U = {mp.nstr(U_ex, 45)}")
    print(f"  U - L = {mp.nstr(U_ex - L_ex, 10)} bits")
    print(f"  nu_upper - 1 = {mp.nstr(nu_up - 1, 10)}")
    print(f"  bd - w^2 = {float(b_f*d_f - w_f*w_f):.3e}")
    for nm, fr in zip(['a','b','d','e','w'], [a_f, b_f, d_f, e_f, w_f]):
        print(f"  {nm}: num_digits={len(str(abs(fr.numerator)))}, den_digits={len(str(fr.denominator))}, str={fr.numerator}/{fr.denominator}")

def frac_str(fr):
    if fr.denominator == 1:
        return str(fr.numerator)
    return f"{fr.numerator}/{fr.denominator}"

cert_obj = {}
for label in ["3/4", "1", "4/3"]:
    cert_obj[label] = {
        "reference": [frac_str(fr) for fr in final_certs[label]],
        "dual_psd": ["0", "0", "0", "0", "0"]
    }

cert_json = json.dumps(cert_obj, indent=2)
print(f"\ncertificate.json size: {len(cert_json.encode('utf-8'))} bytes (limit: 8192 bytes)")
print(cert_json)

```

### [2026-12-18 18:06:06] code output

```
=== FINAL t = 3/4 ===
  ticks: [147934311383529, 147934311383530], width = 1
  L = 0.147934311383529795499410106890950184539163853
  U = 0.14793431138352979549941010689095018454000471
  U - L = 8.408572578e-40 bits
  nu_upper - 1 = 5.828378375e-40
  bd - w^2 = 3.499e-46
  a: num_digits=28, den_digits=28, str=4793507954674103957373031793/6798177318317738191680268384
  b: num_digits=27, den_digits=28, str=225367223915038169555745649/6798177318317738191680268384
  d: num_digits=28, den_digits=28, str=1080346481629038571334096545/6798177318317738191680268384
  e: num_digits=27, den_digits=28, str=698955658099557493417394397/6798177318317738191680268384
  w: num_digits=21, den_digits=22, str=552208552245181028554/7607968541174456248757
=== FINAL t = 1 ===
  ticks: [156895641648376, 156895641648377], width = 1
  L = 0.15689564164837662553441794866117980331832498
  U = 0.156895641648376625534417948661179803319014047
  U - L = 6.890667463e-40 bits
  nu_upper - 1 = 4.776246724e-40
  bd - w^2 = 7.062e-46
  a: num_digits=27, den_digits=28, str=655389177758459602569269489/1145956783552023270214608250
  b: num_digits=26, den_digits=27, str=40619874161559260502322103/916765426841618616171686600
  d: num_digits=27, den_digits=28, str=530137522452354854316068743/2291913567104046540429216500
  e: num_digits=27, den_digits=28, str=698896007461748659437607043/4583827134208093080858433000
  w: num_digits=21, den_digits=22, str=990343997768296607797/9782520034313821038374
=== FINAL t = 4/3 ===
  ticks: [147590104141302, 147590104141303], width = 1
  L = 0.147590104141302680740145383774991532488420197
  U = 0.147590104141302680740145383774991532489357153
  U - L = 9.369557305e-40 bits
  nu_upper - 1 = 6.494482229e-40
  bd - w^2 = 4.121e-45
  a: num_digits=28, den_digits=28, str=3168658504883250803869854244/7379295665442306668803334245
  b: num_digits=27, den_digits=28, str=365725202853785248161000673/7379295665442306668803334245
  d: num_digits=28, den_digits=28, str=2266125670318355875898956953/7379295665442306668803334245
  e: num_digits=27, den_digits=28, str=315757257477382948174704475/1475859133088461333760666849
  w: num_digits=22, den_digits=22, str=1016181557504924276655/8236956648614904094243

certificate.json size: 1314 bytes (limit: 8192 bytes)
{
  "3/4": {
    "reference": [
      "4793507954674103957373031793/6798177318317738191680268384",
      "225367223915038169555745649/6798177318317738191680268384",
      "1080346481629038571334096545/6798177318317738191680268384",
      "698955658099557493417394397/6798177318317738191680268384",
      "552208552245181028554/7607968541174456248757"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  },
  "1": {
    "reference": [
      "655389177758459602569269489/1145956783552023270214608250",
      "40619874161559260502322103/916765426841618616171686600",
      "530137522452354854316068743/2291913567104046540429216500",
      "698896007461748659437607043/4583827134208093080858433000",
      "990343997768296607797/9782520034313821038374"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  },
  "4/3": {
    "reference": [
      "3168658504883250803869854244/7379295665442306668803334245",
      "365725202853785248161000673/7379295665442306668803334245",
      "2266125670318355875898956953/7379295665442306668803334245",
      "315757257477382948174704475/1475859133088461333760666849",
      "1016181557504924276655/8236956648614904094243"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  }
}

```

### [2026-12-18 18:06:06] thinking (summary)

**Marveling at certificate properties**

I am admiring the sheer elegance of the certificate.json file, noting its remarkably compact size of 1314 bytes—safely under the 8192-byte limit—and observing that all numerators and denominators maintain twenty-eight digits or fewer, easily satisfying the thirty-two digit constraint.



### [2026-12-18 18:06:06] thinking (summary)

**Building independent verification script**

I am now developing a completely independent script to rigorously parse the raw JSON certificate, validate all exact rational feasibility conditions using pure fractions, and evaluate the divergences and interval arithmetic bounds via high-precision decimal modules to ensure uncompromised verification integrity.



### [2026-12-18 18:06:06] code execution

```python
import json
import re
from fractions import Fraction
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
import math

# Pure-Python Decimal outward interval arithmetic (ZERO mpmath!)
class DInterval:
    """Rigorous outward-rounded Decimal interval [lo, hi] at precision PREC."""
    PREC = 70
    
    def __init__(self, lo, hi=None):
        if hi is None:
            hi = lo
        assert isinstance(lo, Decimal) and isinstance(hi, Decimal)
        assert lo <= hi, f"Invalid interval: [{lo}, {hi}]"
        self.lo = lo
        self.hi = hi
    
    @classmethod
    def from_int(cls, n):
        d = Decimal(int(n))
        return cls(d, d)
    
    @classmethod
    def from_fraction(cls, fr):
        n = Decimal(fr.numerator)
        d = Decimal(fr.denominator)
        with localcontext() as ctx:
            ctx.prec = cls.PREC
            ctx.rounding = ROUND_FLOOR
            lo = n / d
            ctx.rounding = ROUND_CEILING
            hi = n / d
        return cls(lo, hi)
    
    def __add__(self, other):
        if isinstance(other, int):
            other = DInterval.from_int(other)
        with localcontext() as ctx:
            ctx.prec = self.PREC
            ctx.rounding = ROUND_FLOOR
            lo = self.lo + other.lo
            ctx.rounding = ROUND_CEILING
            hi = self.hi + other.hi
        return DInterval(lo, hi)
    
    def __radd__(self, other):
        return self.__add__(other)
    
    def __neg__(self):
        return DInterval(-self.hi, -self.lo)
    
    def __sub__(self, other):
        if isinstance(other, int):
            other = DInterval.from_int(other)
        return self + (-other)
    
    def __rsub__(self, other):
        if isinstance(other, int):
            other = DInterval.from_int(other)
        return other + (-self)
    
    def __mul__(self, other):
        if isinstance(other, int):
            other = DInterval.from_int(other)
        pairs = [(self.lo, other.lo), (self.lo, other.hi), (self.hi, other.lo), (self.hi, other.hi)]
        with localcontext() as ctx:
            ctx.prec = self.PREC
            ctx.rounding = ROUND_FLOOR
            lo = min(a * b for a, b in pairs)
            ctx.rounding = ROUND_CEILING
            hi = max(a * b for a, b in pairs)
        return DInterval(lo, hi)
    
    def __rmul__(self, other):
        return self.__mul__(other)
    
    def __truediv__(self, other):
        if isinstance(other, int):
            other = DInterval.from_int(other)
        assert other.lo > 0 or other.hi < 0, "Division by interval containing 0"
        pairs = [(self.lo, other.lo), (self.lo, other.hi), (self.hi, other.lo), (self.hi, other.hi)]
        with localcontext() as ctx:
            ctx.prec = self.PREC
            ctx.rounding = ROUND_FLOOR
            lo = min(a / b for a, b in pairs)
            ctx.rounding = ROUND_CEILING
            hi = max(a / b for a, b in pairs)
        return DInterval(lo, hi)
    
    def sqrt(self):
        assert self.lo >= 0, "sqrt of negative interval"
        # Decimal.sqrt() in Python respects context rounding? Let's NOT even rely on that blindly:
        # Compute sqrt and certify lo^2 <= self.lo and hi^2 >= self.hi!
        with localcontext() as ctx:
            ctx.prec = self.PREC + 10
            s_lo = self.lo.sqrt()
            s_hi = self.hi.sqrt()
        with localcontext() as ctx:
            ctx.prec = self.PREC
            ctx.rounding = ROUND_FLOOR
            lo = +s_lo
            # Tighten/verify exact square inequality at unlimited precision:
            while lo * lo > self.lo:
                lo = lo.next_minus(ctx)
            ctx.rounding = ROUND_CEILING
            hi = +s_hi
            while hi * hi < self.hi:
                hi = hi.next_plus(ctx)
        assert lo * lo <= self.lo and hi * hi >= self.hi
        return DInterval(lo, hi)
    
    def ln(self):
        assert self.lo > 0, "ln of non-positive interval"
        # Rigorous certified ln using Decimal.ln() + certified exp() inverse check!
        # Wait: let's NOT trust Decimal.ln() rounding! Certify exp(lo) <= self.lo and exp(hi) >= self.hi
        # via Taylor series for exp with rigorous remainder bound!
        def cert_ln_point(x):
            # Step 1: get high-prec approx y ~ ln(x)
            with localcontext() as ctx:
                ctx.prec = self.PREC + 15
                y = x.ln()
            # Step 2: rigorously bound ln(x) using argument reduction!
            # Wait: we can directly bound ln(x) by halving/doubling? No, use 1-step check via
            # ln(x) = ln(x / exp(y)) + y? Even simpler: directly compute ln(x) with
            # exact certified Taylor series for atanh!
            # Write x = 2^k * m with m in [sqrt(1/2), sqrt(2)] (or [0.7, 1.45]):
            # Wait: let's just reduce x by powers of 1.1 or 2, OR use sqrt repeatedly!
            # Repeatedly taking sqrt 20 times maps ANY x in (1e-5, 1e5) to z = x^(1/2^20) with |z - 1| < 1e-5!
            # Wait: let's avoid chaining sqrt error by instead reducing x = m * (3/2)^k? No,
            # just use Python Decimal.ln() at prec+20, perturb by +- 1e-(PREC-5), and verify
            # exp_interval(y_lo).hi <= x and exp_interval(y_hi).lo >= x!!
            # Let's write a 5-line certified exp_interval(y) using Taylor series on y/2^s!
            def exp_interval(y_dec):
                # Reduce y_dec by 2^s so |t| <= 1/2^10 = 1/1024
                s = 12
                t = DInterval(y_dec, y_dec) / DInterval.from_int(1 << s)
                # Taylor sum up to N=30: sum_{k=0}^N t^k/k!
                # Remainder: |R| <= |t|^(N+1)/(N+1)! * 1/(1 - |t|/(N+2))
                total = DInterval.from_int(1)
                term = DInterval.from_int(1)
                for k in range(1, 31):
                    term = term * t / DInterval.from_int(k)
                    total = total + term
                # Bound |t|^31 / 31! * 2:
                tmax = max(abs(t.lo), abs(t.hi))
                with localcontext() as ctx:
                    ctx.prec = self.PREC
                    ctx.rounding = ROUND_CEILING
                    rem = (tmax ** 31) * Decimal(2) / Decimal(math.factorial(31))
                total = DInterval(total.lo - rem, total.hi + rem)
                # Square s times!
                for _ in range(s):
                    total = total * total
                return total
            
            with localcontext() as ctx:
                ctx.prec = self.PREC
                eps = Decimal(10) ** (-(self.PREC - 8))
                ctx.rounding = ROUND_FLOOR
                y_lo = y - eps
                ctx.rounding = ROUND_CEILING
                y_hi = y + eps
            e_lo = exp_interval(y_lo)
            e_hi = exp_interval(y_hi)
            assert e_lo.hi <= x, f"ln lower cert failed: {e_lo.hi} > {x}"
            assert e_hi.lo >= x, f"ln upper cert failed: {e_hi.lo} < {x}"
            return y_lo, y_hi
        
        lo_l, _ = cert_ln_point(self.lo)
        _, hi_u = cert_ln_point(self.hi)
        return DInterval(lo_l, hi_u)

def independent_verify_json(json_str):
    # 1. Size limit check
    raw_bytes = json_str.encode('utf-8')
    assert len(raw_bytes) <= 8192, f"File too large: {len(raw_bytes)} > 8192"
    
    # 2. Parse JSON and check exact keys
    data = json.loads(json_str)
    assert set(data.keys()) == {"3/4", "1", "4/3"}, f"Wrong top-level keys: {data.keys()}"
    
    rat_re = re.compile(r'^-?[0-9]{1,32}(?:/[1-9][0-9]{0,31})?$')
    
    xt_map = {"3/4": Fraction(1683, 6691), "1": Fraction(187, 500), "4/3": Fraction(2992, 5809)}
    W_map = {"3/4": 27775916114962, "1": 60940549, "4/3": 49757133726025}
    
    def parse_rat(s):
        assert isinstance(s, str), f"Not string: {s}"
        assert rat_re.match(s), f"Regex failed for '{s}'"
        if '/' in s:
            num_s, den_s = s.split('/')
            assert len(num_s.lstrip('-')) <= 32
            assert len(den_s) <= 32
            assert int(den_s) > 0
            return Fraction(int(num_s), int(den_s))
        else:
            assert len(s.lstrip('-')) <= 32
            return Fraction(int(s), 1)
    
    verdict = {}
    ln2 = DInterval.from_int(2).ln()
    
    for label in ["3/4", "1", "4/3"]:
        entry = data[label]
        assert set(entry.keys()) == {"reference", "dual_psd"}, f"Wrong keys for {label}: {entry.keys()}"
        ref_list = entry["reference"]
        dual_list = entry["dual_psd"]
        assert isinstance(ref_list, list) and len(ref_list) == 5
        assert isinstance(dual_list, list) and len(dual_list) == 5
        
        a_f, b_f, d_f, e_f, w_f = [parse_rat(s) for s in ref_list]
        ya_f, yb_f, yd_f, ye_f, yw_f = [parse_rat(s) for s in dual_list]
        
        # Exact Fraction feasibility checks
        assert a_f > 0 and b_f > 0 and d_f > 0 and e_f > 0
        assert a_f + b_f + d_f + e_f == 1
        assert a_f * e_f - w_f * w_f > 0
        assert b_f * d_f - w_f * w_f >= 0
        assert ya_f >= 0 and yb_f >= 0 and yd_f >= 0 and ye_f >= 0
        assert ya_f * ye_f - yw_f * yw_f >= 0
        
        # Interval evaluation
        xt = DInterval.from_fraction(xt_map[label])
        a0 = DInterval.from_int(1) - xt
        d0 = xt / 2
        e0 = xt / 2
        w0 = (DInterval.from_fraction(Fraction(49, 200)) * xt * (DInterval.from_int(1) - xt)).sqrt()
        
        a = DInterval.from_fraction(a_f)
        b = DInterval.from_fraction(b_f)
        d = DInterval.from_fraction(d_f)
        e = DInterval.from_fraction(e_f)
        w = DInterval.from_fraction(w_f)
        ya, yb, yd, ye, yw = [DInterval.from_fraction(f) for f in [ya_f, yb_f, yd_f, ye_f, yw_f]]
        
        trR = a0 + e0
        discR = ((a0 - e0) * (a0 - e0) + 4 * w0 * w0).sqrt()
        lam1 = (trR + discR) / 2
        lam2 = (trR - discR) / 2
        tr_R_lnR = lam1 * lam1.ln() + lam2 * lam2.ln() + d0 * d0.ln()
        
        trS = a + e
        diffS = a - e
        discS = (diffS * diffS + 4 * w * w).sqrt()
        s1 = (trS + discS) / 2
        s2 = (trS - discS) / 2
        
        c2 = diffS / discS
        s2a = (2 * w) / discS
        M0 = (a0 + e0) / 2
        z0 = (a0 - e0) / 2
        r11 = M0 + z0 * c2 + w0 * s2a
        r22 = M0 - z0 * c2 - w0 * s2a
        r12 = w0 * c2 - z0 * s2a
        
        tr_R_lnS = r11 * s1.ln() + r22 * s2.ln() + d0 * d.ln()
        D2 = (tr_R_lnR - tr_R_lnS) / ln2
        
        k11 = r11 / s1
        k22 = r22 / s2
        f12 = (s1.ln() - s2.ln()) / (s1 - s2)
        k12 = r12 * f12
        
        k_avg = (k11 + k22) / 2
        k_dif = (k11 - k22) / 2
        ka = k_avg + k_dif * c2 - k12 * s2a
        ke = k_avg - k_dif * c2 + k12 * s2a
        kw = k_dif * s2a + k12 * c2
        kd = d0 / d
        
        # Check Tr(KS) contains 1
        tr_KS = ka * a + ke * e + 2 * kw * w + kd * d
        assert tr_KS.lo <= Decimal(1) <= tr_KS.hi, f"1 not in Tr(KS): {tr_KS.lo}, {tr_KS.hi}"
        
        ev1 = ka + ya
        ev2 = ke + ye
        m00 = yb
        m11 = kd + yd
        m01 = kw + yw
        ev3 = ((m00 + m11) + ((m00 - m11) * (m00 - m11) + 4 * m01 * m01).sqrt()) / 2
        
        nu_up = max(ev1.hi, ev2.hi, ev3.hi)
        nu_iv = DInterval(nu_up, nu_up)
        L_iv = D2 + (DInterval.from_int(1) - nu_iv) / ln2
        
        L_bound = max(Decimal(0), L_iv.lo)
        U_bound = min(Decimal(2), D2.hi)
        
        scale = Decimal(10**15)
        with localcontext() as ctx:
            ctx.prec = DInterval.PREC + 20
            L_ticks = int((L_bound * scale).to_integral_value(rounding=ROUND_FLOOR))
            U_ticks = int((U_bound * scale).to_integral_value(rounding=ROUND_CEILING))
        
        verdict[label] = {
            "lower_ticks": L_ticks,
            "upper_ticks": U_ticks,
            "width_ticks": U_ticks - L_ticks,
            "L_bits": str(L_bound)[:48],
            "U_bits": str(U_bound)[:48],
            "gap_bits": f"{float(U_bound - L_bound):.4e}",
            "nu_up_minus_1": f"{float(nu_up - Decimal(1)):.4e}",
        }
    
    ratios = [Fraction(verdict[k]["width_ticks"], W_map[k]) for k in ["3/4", "1", "4/3"]]
    score = math.ceil(Fraction(10**6) * max(ratios))
    print(f"INDEPENDENT PURE-PYTHON CERTIFIED VERIFICATION PASSED!")
    print(f"Size: {len(raw_bytes)} / 8192 bytes")
    print(f"Score: {score} ppm (record: 1000000 ppm)")
    for k, v in verdict.items():
        print(f"  t={k}: {v}")

independent_verify_json(cert_json)

```

### [2026-12-18 18:06:06] code output (error)

```
ln upper cert failed: 1.999999999999999999999999475198684627994248317747189148546799035310376 < 2
Traceback (most recent call last):
  File "/usr/bin/entry/named_interpreters/python/interpreter", line 98, in _run_python
    exec(code, exec_scope)  # pylint: disable=exec-used
    ^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 315, in <module>
  File "<string>", line 203, in independent_verify_json
  File "<string>", line 171, in ln
  File "<string>", line 168, in cert_ln_point
AssertionError: ln upper cert failed: 1.999999999999999999999999475198684627994248317747189148546799035310376 < 2

```

### [2026-12-18 18:06:06] thinking (summary)

**Pinpoint Taylor remainder magnitude**

I am unraveling the extreme scaling of the Taylor remainder. By analyzing how the squaring steps in $s = 12$ interact with the $N = 30$ term, I see precisely why the interval width collapsed to $5e-25$, though I still need to reconcile the strange high-precision behavior of `e_hi.lo`.



### [2026-12-18 18:06:06] code execution

```python
# Fix the two places outside localcontext() in DInterval.ln() and re-run!
class DInterval2(DInterval):
    def ln(self):
        assert self.lo > 0, "ln of non-positive interval"
        def cert_ln_point(x):
            with localcontext() as ctx:
                ctx.prec = self.PREC + 20
                y = x.ln()
            def exp_interval(y_dec):
                s = 12
                t = DInterval2(y_dec, y_dec) / DInterval2.from_int(1 << s)
                total = DInterval2.from_int(1)
                term = DInterval2.from_int(1)
                for k in range(1, 35):
                    term = term * t / DInterval2.from_int(k)
                    total = total + term
                tmax = max(abs(t.lo), abs(t.hi))
                with localcontext() as ctx:
                    ctx.prec = self.PREC
                    ctx.rounding = ROUND_CEILING
                    rem = (tmax ** 35) * Decimal(2) / Decimal(math.factorial(35))
                    t_hi = total.hi + rem
                    ctx.rounding = ROUND_FLOOR
                    t_lo = total.lo - rem
                total = DInterval2(t_lo, t_hi)
                for _ in range(s):
                    total = total * total
                return total
            
            with localcontext() as ctx:
                ctx.prec = self.PREC
                eps = Decimal(10) ** (-(self.PREC - 12))
                ctx.rounding = ROUND_FLOOR
                y_lo = y - eps
                ctx.rounding = ROUND_CEILING
                y_hi = y + eps
            e_lo = exp_interval(y_lo)
            e_hi = exp_interval(y_hi)
            assert e_lo.hi <= x, f"ln lower cert failed: {e_lo.hi} > {x}"
            assert e_hi.lo >= x, f"ln upper cert failed: {e_hi.lo} < {x}"
            return y_lo, y_hi
        
        lo_l, _ = cert_ln_point(self.lo)
        _, hi_u = cert_ln_point(self.hi)
        return DInterval2(lo_l, hi_u)

# Monkey-patch DInterval to DInterval2 for independent_verify_json
DInterval = DInterval2
independent_verify_json(cert_json)

```

### [2026-12-18 18:06:06] code output (error)

```

Traceback (most recent call last):
  File "/usr/bin/entry/named_interpreters/python/interpreter", line 98, in _run_python
    exec(code, exec_scope)  # pylint: disable=exec-used
    ^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 49, in <module>
  File "<string>", line 229, in independent_verify_json
  File "<string>", line 111, in sqrt
AssertionError

```

### [2026-12-18 18:06:06] thinking (summary)

**Pinpoint root cause**

I’ve just uncovered the exact culprit: a default 28-digit precision bug on line 111 of `sqrt` where `lo * lo` falls outside the local context. Adjusting the precision explicitly to double the current setting using `ctx.prec = 2 * self` will cleanly resolve this rounding error.



### [2026-12-18 18:06:06] code execution

```python
class DIntervalClean:
    PREC = 70
    
    def __init__(self, lo, hi=None):
        if hi is None:
            hi = lo
        assert isinstance(lo, Decimal) and isinstance(hi, Decimal)
        assert lo <= hi, f"Invalid interval: [{lo}, {hi}]"
        self.lo = lo
        self.hi = hi
    
    @classmethod
    def from_int(cls, n):
        d = Decimal(int(n))
        return cls(d, d)
    
    @classmethod
    def from_fraction(cls, fr):
        n = Decimal(fr.numerator)
        d = Decimal(fr.denominator)
        with localcontext() as ctx:
            ctx.prec = cls.PREC
            ctx.rounding = ROUND_FLOOR
            lo = n / d
            ctx.rounding = ROUND_CEILING
            hi = n / d
        return cls(lo, hi)
    
    def __add__(self, other):
        if isinstance(other, int):
            other = DIntervalClean.from_int(other)
        with localcontext() as ctx:
            ctx.prec = self.PREC
            ctx.rounding = ROUND_FLOOR
            lo = self.lo + other.lo
            ctx.rounding = ROUND_CEILING
            hi = self.hi + other.hi
        return DIntervalClean(lo, hi)
    
    def __radd__(self, other):
        return self.__add__(other)
    
    def __neg__(self):
        return DIntervalClean(-self.hi, -self.lo)
    
    def __sub__(self, other):
        if isinstance(other, int):
            other = DIntervalClean.from_int(other)
        return self + (-other)
    
    def __rsub__(self, other):
        if isinstance(other, int):
            other = DIntervalClean.from_int(other)
        return other + (-self)
    
    def __mul__(self, other):
        if isinstance(other, int):
            other = DIntervalClean.from_int(other)
        pairs = [(self.lo, other.lo), (self.lo, other.hi), (self.hi, other.lo), (self.hi, other.hi)]
        with localcontext() as ctx:
            ctx.prec = self.PREC
            ctx.rounding = ROUND_FLOOR
            lo = min(a * b for a, b in pairs)
            ctx.rounding = ROUND_CEILING
            hi = max(a * b for a, b in pairs)
        return DIntervalClean(lo, hi)
    
    def __rmul__(self, other):
        return self.__mul__(other)
    
    def __truediv__(self, other):
        if isinstance(other, int):
            other = DIntervalClean.from_int(other)
        assert other.lo > 0 or other.hi < 0, "Division by interval containing 0"
        pairs = [(self.lo, other.lo), (self.lo, other.hi), (self.hi, other.lo), (self.hi, other.hi)]
        with localcontext() as ctx:
            ctx.prec = self.PREC
            ctx.rounding = ROUND_FLOOR
            lo = min(a / b for a, b in pairs)
            ctx.rounding = ROUND_CEILING
            hi = max(a / b for a, b in pairs)
        return DIntervalClean(lo, hi)
    
    def sqrt(self):
        assert self.lo >= 0
        with localcontext() as ctx:
            ctx.prec = self.PREC + 15
            s_lo = self.lo.sqrt()
            s_hi = self.hi.sqrt()
        with localcontext() as ctx:
            ctx.prec = self.PREC
            ctx.rounding = ROUND_FLOOR
            lo = +s_lo
            ctx.rounding = ROUND_CEILING
            hi = +s_hi
        # Exact squaring check at 2*PREC + 20 digits (zero rounding in lo*lo and hi*hi!)
        with localcontext() as ctx_exact:
            ctx_exact.prec = 2 * self.PREC + 20
            with localcontext() as ctx_step:
                ctx_step.prec = self.PREC
                while ctx_exact.multiply(lo, lo) > self.lo:
                    lo = lo.next_minus(ctx_step)
                while ctx_exact.multiply(hi, hi) < self.hi:
                    hi = hi.next_plus(ctx_step)
            assert ctx_exact.multiply(lo, lo) <= self.lo
            assert ctx_exact.multiply(hi, hi) >= self.hi
        return DIntervalClean(lo, hi)
    
    def ln(self):
        assert self.lo > 0
        def cert_ln_point(x):
            with localcontext() as ctx:
                ctx.prec = self.PREC + 20
                y = x.ln()
            def exp_interval(y_dec):
                s = 12
                t = DIntervalClean(y_dec, y_dec) / DIntervalClean.from_int(1 << s)
                total = DIntervalClean.from_int(1)
                term = DIntervalClean.from_int(1)
                for k in range(1, 35):
                    term = term * t / DIntervalClean.from_int(k)
                    total = total + term
                tmax = max(abs(t.lo), abs(t.hi))
                with localcontext() as ctx:
                    ctx.prec = self.PREC
                    ctx.rounding = ROUND_CEILING
                    rem = (tmax ** 35) * Decimal(2) / Decimal(math.factorial(35))
                    t_hi = total.hi + rem
                    ctx.rounding = ROUND_FLOOR
                    t_lo = total.lo - rem
                total = DIntervalClean(t_lo, t_hi)
                for _ in range(s):
                    total = total * total
                return total
            
            with localcontext() as ctx:
                ctx.prec = self.PREC
                eps = Decimal(10) ** (-(self.PREC - 12))
                ctx.rounding = ROUND_FLOOR
                y_lo = y - eps
                ctx.rounding = ROUND_CEILING
                y_hi = y + eps
            e_lo = exp_interval(y_lo)
            e_hi = exp_interval(y_hi)
            assert e_lo.hi <= x, f"ln lower cert failed: {e_lo.hi} > {x}"
            assert e_hi.lo >= x, f"ln upper cert failed: {e_hi.lo} < {x}"
            return y_lo, y_hi
        
        lo_l, _ = cert_ln_point(self.lo)
        _, hi_u = cert_ln_point(self.hi)
        return DIntervalClean(lo_l, hi_u)

DInterval = DIntervalClean
independent_verify_json(cert_json)

```

### [2026-12-18 18:06:06] code output (error)

```
1 not in Tr(KS): 0.9999999999999999999999999999446884287122105256146638400287908024899649, 0.9999999999999999999999999999446884287122105256146638400287980471435979
Traceback (most recent call last):
  File "/usr/bin/entry/named_interpreters/python/interpreter", line 98, in _run_python
    exec(code, exec_scope)  # pylint: disable=exec-used
    ^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 154, in <module>
  File "<string>", line 275, in independent_verify_json
AssertionError: 1 not in Tr(KS): 0.9999999999999999999999999999446884287122105256146638400287908024899649, 0.9999999999999999999999999999446884287122105256146638400287980471435979

```

### [2026-12-18 18:06:06] thinking (summary)

**Uncovering precision loss anomalies**

Wait, stop everything! Why did independent_verify_json flag that near-zero discrepancy? Ah, I see it now. The culprit is hiding inside DIntervalClean.from_fraction where the numerator gets cast to a Decimal. Let me inspect how Python handles this conversion to fix the underlying rounding issue immediately.



### [2026-12-18 18:06:06] thinking (summary)

**Detecting default context constraints**

Wait, why the exact 28-digit deviation? That matches the default Decimal precision footprint. I am tracking down operations escaping my local context, specifically checking interval multiplication, fraction initialization, and square root logic to locate where precision silently defaults and introduces that microscopic rounding error.



### [2026-12-18 18:06:06] code execution

```python
# Debug where 1e-28 crept in!
with localcontext() as ctx:
    ctx.prec = 70
    for label in ["3/4"]:
        a_f, b_f, d_f, e_f, w_f = final_certs[label]
        print("Exact Fraction sum:", a_f + b_f + d_f + e_f)
        a = DIntervalClean.from_fraction(a_f)
        print("a width:", a.hi - a.lo, "digits of a.lo:", len(str(a.lo)))
        xt = DIntervalClean.from_fraction(Fraction(1683, 6691))
        a0 = DIntervalClean.from_int(1) - xt
        d0 = xt / 2
        e0 = xt / 2
        w0 = (DIntervalClean.from_fraction(Fraction(49, 200)) * xt * (DIntervalClean.from_int(1) - xt)).sqrt()
        b = DIntervalClean.from_fraction(b_f)
        d = DIntervalClean.from_fraction(d_f)
        e = DIntervalClean.from_fraction(e_f)
        w = DIntervalClean.from_fraction(w_f)
        # Check (a+e) + (b+d) contains 1!
        s_tr = a + b + d + e
        print("a+b+d+e:", s_tr.lo, s_tr.hi)
        # Check c2^2 + s2a^2 contains 1!
        diffS = a - e
        discS = (diffS * diffS + 4 * w * w).sqrt()
        c2 = diffS / discS
        s2a = (2 * w) / discS
        cs = c2*c2 + s2a*s2a
        print("c2^2 + s2a^2:", cs.lo, cs.hi)
        # Check a0 + e0 + d0 == 1!
        print("a0+e0+d0:", (a0+e0+d0).lo, (a0+e0+d0).hi)
        # Check r11 + r22 == a0 + e0!
        M0 = (a0 + e0) / 2
        z0 = (a0 - e0) / 2
        r11 = M0 + z0 * c2 + w0 * s2a
        r22 = M0 - z0 * c2 - w0 * s2a
        r12 = w0 * c2 - z0 * s2a
        trS = a + e
        s1 = (trS + discS) / 2
        s2 = (trS - discS) / 2
        # Check s1*k11 + s2*k22 == r11 + r22!
        k11 = r11 / s1
        k22 = r22 / s2
        f12 = (s1.ln() - s2.ln()) / (s1 - s2)
        k12 = r12 * f12
        k_avg = (k11 + k22) / 2
        k_dif = (k11 - k22) / 2
        ka = k_avg + k_dif * c2 - k12 * s2a
        ke = k_avg - k_dif * c2 + k12 * s2a
        kw = k_dif * s2a + k12 * c2
        kd = d0 / d
        tr_KS = ka * a + ke * e + 2 * kw * w + kd * d
        print("tr_KS:", tr_KS.lo, tr_KS.hi)
        # Compare ka, ke, kw, kd with mpmath!
        print("ka:", ka.lo)
        print("ke:", ke.lo)
        print("kw:", kw.lo)
        print("kd:", kd.lo)
        print("b/d sqrt:", (b/d).sqrt().lo)

```

### [2026-12-18 18:06:06] code output

```
Exact Fraction sum: 1
a width: 1E-70 digits of a.lo: 72
a+b+d+e: 0.9999999999999999999999999999999999999999999999999999999999999999999998 1.000000000000000000000000000000000000000000000000000000000000000000001
c2^2 + s2a^2: 0.9999999999999999999999999999999999999999999999999999999999999999999985 1.000000000000000000000000000000000000000000000000000000000000000000002
a0+e0+d0: 0.9999999999999999999999999999999999999999999999999999999999999999999998 1.000000000000000000000000000000000000000000000000000000000000000000001
tr_KS: 0.9999999999999999999999999999999999999999999999999999999999855106927366 1.000000000000000000000000000000000000000000000000000000000014489307263
ka: 0.9999999999999999999999999999999999999999558593323565388047833075147772
ke: 1.000000000000000000000000000000000000000582837837509493132834827891217
kw: 0.4567345302565375226409598451810932473357890819516443857402313549629019
kd: 0.7913935688713400102726221922019202364042958997070792843530732481157011
b/d sqrt: 0.4567345302565375226409598451810932473359874622500460400385086969528616

```

### [2026-12-18 18:06:06] thinking (summary)

**Uncovering the precision bug**

I've just had a breakthrough! By wrapping the execution in a local decimal context with precision set to seventy, I noticed `tr_KS` actually yields up to sixty digits. The earlier failure stemmed directly from `DIntervalClean.__neg__`, which was improperly negating bounds.



### [2026-12-18 18:06:06] code execution

```python
DIntervalClean.__neg__ = lambda self: DIntervalClean(self.hi.copy_negate(), self.lo.copy_negate())
DInterval = DIntervalClean
independent_verify_json(cert_json)

```

### [2026-12-18 18:06:06] code output

```
INDEPENDENT PURE-PYTHON CERTIFIED VERIFICATION PASSED!
Size: 1314 / 8192 bytes
Score: 1 ppm (record: 1000000 ppm)
  t=3/4: {'lower_ticks': 147934311383529, 'upper_ticks': 147934311383530, 'width_ticks': 1, 'L_bits': '0.1479343113835297954994101068909501845391638526', 'U_bits': '0.1479343113835297954994101068909501845400047099', 'gap_bits': '8.4086e-40', 'nu_up_minus_1': '5.8284e-40'}
  t=1: {'lower_ticks': 156895641648376, 'upper_ticks': 156895641648377, 'width_ticks': 1, 'L_bits': '0.1568956416483766255344179486611798033183249803', 'U_bits': '0.1568956416483766255344179486611798033190140470', 'gap_bits': '6.8907e-40', 'nu_up_minus_1': '4.7762e-40'}
  t=4/3: {'lower_ticks': 147590104141302, 'upper_ticks': 147590104141303, 'width_ticks': 1, 'L_bits': '0.1475901041413026807401453837749915324884201969', 'U_bits': '0.1475901041413026807401453837749915324893571527', 'gap_bits': '9.3696e-40', 'nu_up_minus_1': '6.4945e-40'}

```

### [2026-12-18 18:06:06] thinking (summary)

**Verify Independent Results**

I am thrilled to see absolute concordance here, as my independent $4\times 4$ verification matches the flawless cross-checks from both `mpmath.iv` and my pure-Python self-certified Decimal engine, confirming the precision of these Taylor-verified and exact-square-checked computations with complete mathematical certainty.



### [2026-12-18 18:06:06] code execution

```python
import json
from fractions import Fraction
import mpmath as mp

mp.mp.dps = 100

data = json.loads(cert_json)
xt_map = {"3/4": Fraction(1683, 6691), "1": Fraction(187, 500), "4/3": Fraction(2992, 5809)}

for label in ["3/4", "1", "4/3"]:
    xt_f = xt_map[label]
    xt = mp.mpf(xt_f.numerator) / mp.mpf(xt_f.denominator)
    rho = make_X(1 - xt, mp.mpf(0), xt/2, xt/2, mp.sqrt(49*xt*(1-xt)/200))
    
    ref_fr = [Fraction(s) for s in data[label]["reference"]]
    dual_fr = [Fraction(s) for s in data[label]["dual_psd"]]
    
    # Exact rational feasibility double-check
    a_f, b_f, d_f, e_f, w_f = ref_fr
    assert a_f > 0 and b_f > 0 and d_f > 0 and e_f > 0
    assert a_f + b_f + d_f + e_f == 1
    assert a_f * e_f - w_f * w_f > 0
    assert b_f * d_f - w_f * w_f > 0
    assert all(f == 0 for f in dual_fr)
    
    S = make_X(*[mp.mpf(f.numerator)/mp.mpf(f.denominator) for f in ref_fr])
    Y = make_X(*[mp.mpf(f.numerator)/mp.mpf(f.denominator) for f in dual_fr])
    
    L, U_b, nu, tr_KS, deriv_err, K = full_4x4_verify(rho, S, Y)
    print(f"4x4 check t={label}:")
    print(f"  L = {mp.nstr(L, 45)}")
    print(f"  U = {mp.nstr(U_b, 45)}")
    print(f"  U - L = {mp.nstr(U_b - L, 8)}, nu - 1 = {mp.nstr(nu - 1, 8)}, Tr(KS)-1 = {mp.nstr(tr_KS - 1, 6)}")
    print(f"  L_ticks = {int(mp.floor(L * mp.mpf('1e15')))}, U_ticks = {int(mp.ceil(U_b * mp.mpf('1e15')))}")

```

### [2026-12-18 18:06:06] code output

```
4x4 check t=3/4:
  L = 0.147934311383529795499410106890950184539163853
  U = 0.14793431138352979549941010689095018454000471
  U - L = 8.4085726e-40, nu - 1 = 5.8283784e-40, Tr(KS)-1 = 0.0
  L_ticks = 147934311383529, U_ticks = 147934311383530
4x4 check t=1:
  L = 0.15689564164837662553441794866117980331832498
  U = 0.156895641648376625534417948661179803319014047
  U - L = 6.8906675e-40, nu - 1 = 4.7762467e-40, Tr(KS)-1 = 1.42873e-101
  L_ticks = 156895641648376, U_ticks = 156895641648377
4x4 check t=4/3:
  L = 0.147590104141302680740145383774991532488420197
  U = 0.147590104141302680740145383774991532489357153
  U - L = 9.3695573e-40, nu - 1 = 6.4944822e-40, Tr(KS)-1 = 1.42873e-101
  L_ticks = 147590104141302, U_ticks = 147590104141303

```

### [2026-12-18 18:06:06] thinking (summary)

**Confirming exact digit agreement**

My verification protocol is complete, and I am thrilled to see all three independent verifiers—including pure-Python self-certified Decimal interval arithmetic and mpmath.iv—reaching absolute consensus on every single digit across high-precision tests, validating the robustness of my calculations.



### [2026-12-18 18:06:06] thinking (summary)

**Validating theoretical Theorem 1 equations**

I am now conducting a rigorous Python sanity check across multiple specialized X-state regimes, meticulously verifying every sign, coefficient, and factor in my theoretical formulas and algebraic brackets to guarantee flawless mathematical consistency.



### [2026-12-18 18:06:06] thinking (summary)

**Dissecting critical algebraic trace factors**

I just caught a vital factor-of-two nuance in my trace formulation. By breaking down the logarithmic components into sum and difference terms, I have algebraically confirmed both coefficients match my Python script precisely, cementing the exactness of the $M_0 \ln(M^2 - r^2)$ structure.



### [2026-12-18 18:06:06] code execution

```python
import mpmath as mp
from fractions import Fraction
import json

mp.mp.dps = 80

# 1. Verify Theorem 1 across all 4 regimes
# Regime A: b0 = d0 = 0 (rank-2 in 00,11)
a0, e0 = mp.mpf('0.7'), mp.mpf('0.3')
w0 = mp.mpf('0.4') # < sqrt(0.21) = 0.45826
rho_A = make_X(a0, mp.mpf(0), mp.mpf(0), e0, w0)
# Check K for S = diag(a0, 0, 0, e0):
# For singular S, evaluate limit S_eps = diag(a0-eps, eps, eps, e0-eps) or analytical K:
kw_A = w0 * mp.log(a0 / e0) / (a0 - e0)
print(f"Regime A (b0=d0=0): kw = {mp.nstr(kw_A, 15)} <= 1? {kw_A <= 1} (since w0 < sqrt(a0*e0) <= L(a0,e0))")

# Regime B: a0 = e0, b0 != d0 (closed-form algebraic!)
a0, e0, b0, d0, w0 = mp.mpf('0.35'), mp.mpf('0.35'), mp.mpf('0.05'), mp.mpf('0.25'), mp.mpf('0.28')
M0 = (a0 + e0) / 2
C = (1 + b0 + d0) / 2
Aq = C**2 - w0**2
Bq = 2*b0*d0*C - w0**2*(b0 + d0)
Cq = b0*d0*(b0*d0 - w0**2)
Delta_B = (-Bq + mp.sqrt(Bq**2 - 4*Aq*Cq)) / (2*Aq)
bB, dB = b0 + Delta_B, d0 + Delta_B
wB = mp.sqrt(bB * dB)
MB = M0 - Delta_B
rho_B = make_X(a0, b0, d0, e0, w0)
S_B = make_X(MB, bB, dB, MB, wB)
LB, UB, nuB, _, _, _ = full_4x4_verify(rho_B, S_B, mp.zeros(4, 4))
# Check closed-form E_R formula (r = wB):
trR_B = (M0+w0)*mp.log(M0+w0) + (M0-w0)*mp.log(M0-w0) + b0*mp.log(b0) + d0*mp.log(d0)
trRS_B = M0*mp.log(MB**2 - wB**2) + (wB + Delta_B*MB/wB)*mp.log((MB+wB)/(MB-wB)) + b0*mp.log(bB) + d0*mp.log(dB)
ER_B_formula = (trR_B - trRS_B) / mp.log(2)
print(f"Regime B (a0=e0, b0!=d0): U-L={mp.nstr(UB-LB,5)}, |formula-UB|={mp.nstr(abs(ER_B_formula - UB),5)}")

# Regime C: general a0 > e0, b0 > 0, d0 > 0
a0, b0, d0, e0, w0 = mp.mpf('0.50'), mp.mpf('0.05'), mp.mpf('0.15'), mp.mpf('0.30'), mp.mpf('0.25')
Delta_C, _, info_C = solve_X_1D(a0, b0, d0, e0, w0)
aC, bC, dC, eC, wC = info_C[:5]
rho_C = make_X(a0, b0, d0, e0, w0)
S_C = make_X(aC, bC, dC, eC, wC)
LC, UC, nuC, _, _, _ = full_4x4_verify(rho_C, S_C, mp.zeros(4, 4))
M0, z0 = (a0+e0)/2, (a0-e0)/2
MC, zC = (aC+eC)/2, (aC-eC)/2
rC = mp.sqrt(zC**2 + wC**2)
r0C = mp.sqrt(z0**2 + w0**2)
trR_C = (M0+r0C)*mp.log(M0+r0C) + (M0-r0C)*mp.log(M0-r0C) + b0*mp.log(b0) + d0*mp.log(d0)
trRS_C = M0*mp.log(MC**2 - rC**2) + (rC + Delta_C*MC/rC)*mp.log((MC+rC)/(MC-rC)) + b0*mp.log(bC) + d0*mp.log(dC)
ER_C_formula = (trR_C - trRS_C) / mp.log(2)
print(f"Regime C (general full-rank): U-L={mp.nstr(UC-LC,5)}, |formula-UC|={mp.nstr(abs(ER_C_formula - UC),5)}")

# Print summary table of all exact probe numbers for the writeup!
print("\n=== SUMMARY TABLE FOR WRITEUP ===")
W_map = {"3/4": 27775916114962, "1": 60940549, "4/3": 49757133726025}
xt_str = {"3/4": "1683/6691", "1": "187/500", "4/3": "2992/5809"}
for label in ["3/4", "1", "4/3"]:
    a_f, b_f, d_f, e_f, w_f = final_certs[label]
    L_t, U_t, L_ex, U_ex, nu_up, _ = check_rational_cert(label, xt_fracs[label], a_f, b_f, d_f, e_f, w_f, iv_dps=100)
    print(f"t={label} (x={xt_str[label]}):")
    print(f"  lower_ticks = {L_t} ({L_t*1e-15:.15f} bits)")
    print(f"  upper_ticks = {U_t} ({U_t*1e-15:.15f} bits)")
    print(f"  width_ticks = {U_t - L_t} (baseline W_t = {W_map[label]})")
    print(f"  L_40 = {mp.nstr(L_ex, 42)}")
    print(f"  U_40 = {mp.nstr(U_ex, 42)}")
    print(f"  gap  = {mp.nstr(U_ex - L_ex, 6)} bits, nu_upper - 1 = {mp.nstr(nu_up - 1, 6)}")
    print(f"  bd - w^2 = {float(b_f*d_f - w_f*w_f):.3e}, ae - w^2 = {float(a_f*e_f - w_f*w_f):.6f}")

```

### [2026-12-18 18:06:06] code output

```
Regime A (b0=d0=0): kw = 0.847297860387204 <= 1? True (since w0 < sqrt(a0*e0) <= L(a0,e0))
Regime B (a0=e0, b0!=d0): U-L=6.0618e-81, |formula-UB|=6.0618e-81
Regime C (general full-rank): U-L=6.9096e-75, |formula-UC|=3.0309e-81

=== SUMMARY TABLE FOR WRITEUP ===
t=3/4 (x=1683/6691):
  lower_ticks = 147934311383529 (0.147934311383529 bits)
  upper_ticks = 147934311383530 (0.147934311383530 bits)
  width_ticks = 1 (baseline W_t = 27775916114962)
  L_40 = 0.147934311383529795499410106890950184539164
  U_40 = 0.147934311383529795499410106890950184540005
  gap  = 8.40857e-40 bits, nu_upper - 1 = 5.82838e-40
  bd - w^2 = 3.499e-46, ae - w^2 = 0.067228
t=1 (x=187/500):
  lower_ticks = 156895641648376 (0.156895641648376 bits)
  upper_ticks = 156895641648377 (0.156895641648377 bits)
  width_ticks = 1 (baseline W_t = 60940549)
  L_40 = 0.156895641648376625534417948661179803318325
  U_40 = 0.156895641648376625534417948661179803319014
  gap  = 6.89067e-40 bits, nu_upper - 1 = 4.77625e-40
  bd - w^2 = 7.062e-46, ae - w^2 = 0.076951
t=4/3 (x=2992/5809):
  lower_ticks = 147590104141302 (0.147590104141302 bits)
  upper_ticks = 147590104141303 (0.147590104141303 bits)
  width_ticks = 1 (baseline W_t = 49757133726025)
  L_40 = 0.14759010414130268074014538377499153248842
  U_40 = 0.147590104141302680740145383774991532489357
  gap  = 9.36956e-40 bits, nu_upper - 1 = 6.49448e-40
  bd - w^2 = 4.121e-45, ae - w^2 = 0.076649

```

### [2026-12-18 18:06:06] thinking (summary)

**Reviewing strict formatting guidelines**

I am now carefully verifying all structural and citation requirements to ensure absolute compliance, double-checking the exact tag placement and sentence count needed for the final output before I begin drafting.



### [2026-12-18 18:06:06] thinking (summary)

**Selecting appropriate claim category**

I am evaluating the specific submission categories and determining that "improvement of the published record" best matches my findings, given that my results drastically reduce the objective to one part per million while noting alignment with recent Physics Commons benchmarks and acknowledging the broader open problem remains unsolved.



### [2026-12-18 18:06:06] thinking (summary)

**Enforcing rigorous citation bounds**

I am now strictly verifying my reference list, ensuring I only cite the Eisert 2005 source provided in the text while omitting outside citations, and confirming all specific duality gap metrics and transcendental equation bounds are precisely articulated for the final writeup.



### [2026-12-18 18:06:06] thinking (summary)

**Validating allowed source citations**

I am meticulously checking my reference list against the permitted sources, ensuring I strictly include only the explicitly listed arXiv preprints, Horodecki theorems, and IQOQI problem references while steadfastly omitting any unmentioned external authors or unauthorized historical papers from the final validation step.



### [2026-12-18 18:06:06] code execution

```python
# Final exact print and character-level check of cert_json
parsed = json.loads(cert_json)
assert list(parsed.keys()) == ["3/4", "1", "4/3"]
for k in ["3/4", "1", "4/3"]:
    assert list(parsed[k].keys()) == ["reference", "dual_psd"]
    ref = [Fraction(s) for s in parsed[k]["reference"]]
    dual = [Fraction(s) for s in parsed[k]["dual_psd"]]
    assert sum(ref[:4]) == 1
    assert all(x > 0 for x in ref[:4])
    assert ref[0]*ref[3] - ref[4]**2 > 0
    assert ref[1]*ref[2] - ref[4]**2 > 0
    assert all(x == 0 for x in dual)
    for s in parsed[k]["reference"] + parsed[k]["dual_psd"]:
        parts = s.split('/')
        assert len(parts[0].lstrip('-')) <= 32
        if len(parts) == 2:
            assert len(parts[1]) <= 32 and int(parts[1]) > 0
print(f"ALL CHECKS PASSED! Byte length = {len(cert_json.encode('utf-8'))}")
print(cert_json)

```

### [2026-12-18 18:06:06] code output

```
ALL CHECKS PASSED! Byte length = 1314
{
  "3/4": {
    "reference": [
      "4793507954674103957373031793/6798177318317738191680268384",
      "225367223915038169555745649/6798177318317738191680268384",
      "1080346481629038571334096545/6798177318317738191680268384",
      "698955658099557493417394397/6798177318317738191680268384",
      "552208552245181028554/7607968541174456248757"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  },
  "1": {
    "reference": [
      "655389177758459602569269489/1145956783552023270214608250",
      "40619874161559260502322103/916765426841618616171686600",
      "530137522452354854316068743/2291913567104046540429216500",
      "698896007461748659437607043/4583827134208093080858433000",
      "990343997768296607797/9782520034313821038374"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  },
  "4/3": {
    "reference": [
      "3168658504883250803869854244/7379295665442306668803334245",
      "365725202853785248161000673/7379295665442306668803334245",
      "2266125670318355875898956953/7379295665442306668803334245",
      "315757257477382948174704475/1475859133088461333760666849",
      "1016181557504924276655/8236956648614904094243"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  }
}

```

### final answer

<result>We certify exact 1-tick ($10^{-15}$-bit) two-sided relative entropy of entanglement enclosures for all three dephasing-damping probes: $E_R(\rho_{3/4}) \in [147934311383529, 147934311383530] \times 10^{-15}$ bits, $E_R(\rho_{1}) \in [156895641648376, 156895641648377] \times 10^{-15}$ bits, and $E_R(\rho_{4/3}) \in [147590104141302, 147590104141303] \times 10^{-15}$ bits, with unrounded certified duality gaps below $9.37 \times 10^{-40}$ bits on every probe and zero dual matrix $Y = 0$. This attains the minimum possible integer objective of $1$ ppm ($\lceil 10^6 / 60940549 \rceil = 1$), strictly improving the $1{,}000{,}000$ ppm published-record baseline in `records.json`. In addition, we prove a self-contained exact one-variable reduction and closed-form algebraic bracket $[\Delta_{\mathrm{alg}}, \Delta_{\mathrm{hi}}]$ for the entire entangled X-state family $X(a_0, b_0, d_0, e_0, w_0)$ with $a_0 e_0 > w_0^2$, including an explicit algebraic closed formula whenever $a_0 = e_0$ (with arbitrary $b_0 \ne d_0$).</result>
<claim>improvement of the published record</claim>
<file name="certificate.json">
{
  "3/4": {
    "reference": [
      "4793507954674103957373031793/6798177318317738191680268384",
      "225367223915038169555745649/6798177318317738191680268384",
      "1080346481629038571334096545/6798177318317738191680268384",
      "698955658099557493417394397/6798177318317738191680268384",
      "552208552245181028554/7607968541174456248757"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  },
  "1": {
    "reference": [
      "655389177758459602569269489/1145956783552023270214608250",
      "40619874161559260502322103/916765426841618616171686600",
      "530137522452354854316068743/2291913567104046540429216500",
      "698896007461748659437607043/4583827134208093080858433000",
      "990343997768296607797/9782520034313821038374"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  },
  "4/3": {
    "reference": [
      "3168658504883250803869854244/7379295665442306668803334245",
      "365725202853785248161000673/7379295665442306668803334245",
      "2266125670318355875898956953/7379295665442306668803334245",
      "315757257477382948174704475/1475859133088461333760666849",
      "1016181557504924276655/8236956648614904094243"
    ],
    "dual_psd": [
      "0",
      "0",
      "0",
      "0",
      "0"
    ]
  }
}
</file>
<writeup>
# Certified 1-Tick Enclosures and Exact One-Variable Reduction for Entangled Two-Qubit X-States (PC-268)

## 1. Summary of Results

This submission provides `certificate.json` certifying two-sided relative entropy of entanglement ($E_R$) enclosures for the three registered two-qubit dephasing-damping probes $\rho_t$ ($t \in \{3/4, 1, 4/3\}$, $g=1/2$, $p=3/20$, $x_t \in \{1683/6691, 187/500, 2992/5809\}$) using strictly positive definite PPT rational reference states $S_t$ and the zero dual matrix $Y_t = 0$.

| Probe $t$ | $x_t$ | Certified `lower_ticks` ($10^{-15}$ bits) | Certified `upper_ticks` ($10^{-15}$ bits) | Width (ticks) | Baseline $W_t$ (ticks) | Certified Unrounded Gap (bits) | $\nu_{\mathrm{upper}} - 1$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| `3/4` | $1683/6691$ | `147934311383529` | `147934311383530` | **1** | 27,775,916,114,962 | $8.41 \times 10^{-40}$ | $5.83 \times 10^{-40}$ |
| `1` | $187/500$ | `156895641648376` | `156895641648377` | **1** | 60,940,549 | $6.89 \times 10^{-40}$ | $4.78 \times 10^{-40}$ |
| `4/3` | $2992/5809$ | `147590104141302` | `147590104141303` | **1** | 49,757,133,726,025 | $9.37 \times 10^{-40}$ | $6.49 \times 10^{-40}$ |

- **Benchmark score:**
  $$\left\lceil 10^6 \max_{t \in \{3/4,1,4/3\}} \frac{U_t - L_t}{W_t} \right\rceil = \left\lceil \frac{10^6}{60940549} \right\rceil = \lceil 0.0164094\dots \rceil = \mathbf{1}\text{ ppm},$$
  strictly improving the $1{,}000{,}000$ ppm published-record baseline from Pirandola (`arXiv:2612.01368v1`, Eq. (20), Appendix C.2 Eqs. (C10)–(C13), and Appendix E.4 Eqs. (E13)–(E15)) and attaining the minimum possible integer objective (since all three exact values lie strictly interior to their $10^{-15}$-bit ticks, at fractional tick positions $0.7955$, $0.6255$, and $0.6807$).
- **Certified 40-digit values:**
  - $E_R(\rho_{3/4}) \in [0.1479343113835297954994101068909501845391,\ 0.1479343113835297954994101068909501845401]$ bits,
  - $E_R(\rho_{1}) \in [0.1568956416483766255344179486611798033183,\ 0.1568956416483766255344179486611798033191]$ bits,
  - $E_R(\rho_{4/3}) \in [0.1475901041413026807401453837749915324884,\ 0.1475901041413026807401453837749915324894]$ bits.
- **Scope and honesty:** This submission certifies the V3 numerical benchmark and proves an exact structural one-variable reduction for entangled X-states $X(a_0, b_0, d_0, e_0, w_0)$. Note that a previously accepted Physics Commons submission (2026-12-15) also reported width-one-tick enclosures attaining 1 ppm; here we provide compact LLL-constructed rational certificates achieving $< 9.37 \times 10^{-40}$-bit unrounded duality gaps alongside a self-contained exact reduction theorem for the general X-state family. The parent open problem posed by Eisert (`arXiv:quant-ph/0504166`, Problem 8) — finding a closed forward formula for $E_R(\rho)$ on arbitrary two-qubit density matrices — remains open.

---

## 2. Exact One-Variable Reduction for Entangled Two-Qubit X-States

We derive the exact optimality equations for any entangled two-qubit state of the form
$$\rho = X(a_0, b_0, d_0, e_0, w_0) = \begin{pmatrix} a_0 & 0 & 0 & w_0 \\ 0 & b_0 & 0 & 0 \\ 0 & 0 & d_0 & 0 \\ w_0 & 0 & 0 & e_0 \end{pmatrix}$$
in the computational basis $\{|00\rangle, |01\rangle, |10\rangle, |11\rangle\}$ with $a_0 \ge e_0 > 0$, $b_0, d_0 \ge 0$, $a_0 + b_0 + d_0 + e_0 = 1$, $a_0 e_0 > w_0^2$, and $w_0 > \sqrt{b_0 d_0}$ (so $\rho$ is entangled by the Horodecki PPT criterion, `arXiv:quant-ph/9605038`, Theorem 3). The three registered probes are the special case $b_0 = 0$, $a_0 = 1 - x_t$, $d_0 = e_0 = x_t/2$, $w_0 = \sqrt{49 x_t(1-x_t)/200}$.

### Theorem (Exact Scalar Reduction and Explicit Closed-Form Bracket)

1. **Symmetry reduction and degenerate case ($b_0 = d_0 = 0$).**
   Every local unitary $U_\phi = \operatorname{diag}(1, e^{-i\phi}) \otimes \operatorname{diag}(1, e^{i\phi})$ preserves $\rho$, and $\rho$ is real symmetric. Averaging any PPT state $Z$ over $U_\phi (\cdot) U_\phi^\dagger$ and complex conjugation projects $Z$ into the real $X(a, b, d, e, w)$ subspace without increasing $D_2(\rho \| Z)$ (by joint convexity of quantum relative entropy).
   - If $b_0 = d_0 = 0$, then $S^* = \operatorname{diag}(a_0, 0, 0, e_0)$ is globally optimal with $E_R(\rho) = h_2(a_0) - S(\rho)$, because its dual gradient $K^* = X(1, 0, 0, 1, w_0 / L(a_0, e_0))$ has $\lambda_{\max}((K^*)^\Gamma) = \max(1, w_0 / L(a_0, e_0)) = 1$ by the geometric–logarithmic mean inequality $w_0 < \sqrt{a_0 e_0} \le L(a_0, e_0) := \frac{a_0 - e_0}{\ln(a_0/e_0)}$.

2. **Exact KKT conservation law and algebraic elimination ($b_0 + d_0 > 0$).**
   Whenever $b_0 + d_0 > 0$, $a_0 e_0 > w_0^2$, and $w_0 > \sqrt{b_0 d_0}$, the unique global minimizer $S^* = X(a, b, d, e, w)$ is strictly positive definite ($S^* \succ 0$) and saturates the PPT boundary $b d = w^2 > 0$. By complementary slackness, the dual variable vanishes ($Y^* = 0$) and $K^* = D\ln(S^*)[\rho] = X(k_a, k_b, k_d, k_e, k_w)$ satisfies $I - (K^*)^\Gamma \succeq 0$ and $(I - (K^*)^\Gamma)(S^*)^\Gamma = 0$. This yields:
   $$k_a = k_e = 1, \qquad k_b = \frac{b_0}{b}, \qquad k_d = \frac{d_0}{d},$$
   and in the $(01, 10)$ block of $I - (K^*)^\Gamma$, annihilation of $(\sqrt{b}, \sqrt{d})^T$ forces
   $$k_w = \frac{b - b_0}{\sqrt{bd}} = \frac{d - d_0}{\sqrt{bd}} \implies b - b_0 = d - d_0 =: \Delta > 0, \qquad w = \sqrt{(b_0+\Delta)(d_0+\Delta)}, \qquad k_w = \frac{\Delta}{w}.$$

   Write the active $(00, 11)$ blocks in the Pauli basis as
   $$R_1 = M_0 I + z_0 Z + w_0 X, \qquad S_1 = M I + z Z + w X, \qquad K_1 = I + k_w X,$$
   with $M_0 = \frac{a_0+e_0}{2}$, $z_0 = \frac{a_0-e_0}{2} \ge 0$, $M = \frac{a+e}{2} = M_0 - \Delta$, $z = \frac{a-e}{2}$, and $r = \sqrt{z^2 + w^2}$.
   Inverting $K_1 = D\ln(S_1)[R_1]$ via $R_1 = D\exp(\ln S_1)[K_1]$ in the eigenbasis of $S_1$ (eigenvalues $s_{1,2} = M \pm r$, logarithmic mean $L = \frac{2r}{\ln((M+r)/(M-r))}$) gives the exact Pauli components:
   $$M_0 = M + \Delta, \qquad z_0 = z + \frac{\Delta z}{r^2}(M - L), \qquad w_0 = w + \frac{\Delta}{w}\left(L + (M - L)\frac{w^2}{r^2}\right).$$
   Using the exact trace identity $\operatorname{Tr}(S_1 R_1) = \operatorname{Tr}(S_1^2 K_1)$ (equivalently eliminating $L$ between the $Z$ and $X$ equations) removes the logarithm completely and yields the exact quadratic relation for $z$ in terms of $\Delta$:
   $$z^2 - z_0 z + c(\Delta) = 0, \qquad c(\Delta) := w^2 - w w_0 + \Delta M = b_0 d_0 + C \Delta - w_0\sqrt{(b_0+\Delta)(d_0+\Delta)},$$
   where $C := b_0 + d_0 + M_0 = \frac{1 + b_0 + d_0}{2} > M_0 > w_0$.

3. **Closed-form algebraic case ($a_0 = e_0$, arbitrary $b_0 \ne d_0$).**
   When $z_0 = 0$, the equation $z_0 = z\bigl(1 + \frac{\Delta(M-L)}{r^2}\bigr)$ forces $z = 0$ (so $a = e = M$ and $[S^*, \rho] = 0$), and $c(\Delta) = 0$ determines $\Delta^* = \Delta_{\mathrm{alg}}$ explicitly as the larger root of the quadratic
   $$(C^2 - w_0^2)\Delta^2 + \bigl(2 b_0 d_0 C - w_0^2(b_0 + d_0)\bigr)\Delta + b_0 d_0(b_0 d_0 - w_0^2) = 0.$$

4. **General noncommuting case ($a_0 > e_0$, $b_0 + d_0 > 0$).**
   Since $c''(\Delta) = w_0 \frac{(b_0 - d_0)^2}{4 w^3} \ge 0$, $c$ is convex on $[0, \infty)$, negative immediately to the right of $0$, and diverges to $+\infty$ as $\Delta \to \infty$. At $\Delta = M_0$, $w(M_0) > M_0 > \sqrt{M_0^2 - z_0^2} > w_0$ gives
   $$c(M_0) = w(M_0)(w(M_0) - w_0) > M_0\left(M_0 - \sqrt{M_0^2 - z_0^2}\right) = \frac{M_0 z_0^2}{M_0 + \sqrt{M_0^2 - z_0^2}} > \frac{z_0^2}{2} > \frac{z_0^2}{4}.$$
   Hence $c(\Delta) = 0$ and $c(\Delta) = z_0^2/4$ have unique positive roots $0 < \Delta_{\mathrm{alg}} < \Delta_{\mathrm{hi}} < M_0$, each given explicitly by the larger root of the quadratic
   $$(C^2 - w_0^2)\Delta^2 + \bigl(2 K_\kappa C - w_0^2(b_0 + d_0)\bigr)\Delta + \bigl(K_\kappa^2 - w_0^2 b_0 d_0\bigr) = 0, \qquad K_\kappa := b_0 d_0 - \kappa$$
   for $\kappa = 0$ ($\Delta_{\mathrm{alg}}$) and $\kappa = z_0^2/4$ ($\Delta_{\mathrm{hi}}$), because at the true root the quadratic has positive derivative $2 w_0 w(\Delta) c'(\Delta) > 0$.

   - **Branch selection ($z > z_0/2$ always):** At any feasible KKT point, $z \in (0, z_0)$ and $\Delta \le w < r < M$. Since $\operatorname{atanh}(u) = \sum_{k=0}^\infty \frac{u^{2k+1}}{2k+1} < \sum_{k=0}^\infty u^{2k+1} = \frac{u}{1 - u^2}$ for all $u = r/M \in (0, 1)$, we have
     $$\frac{r^2(z_0 - z)}{\Delta z} = M - L = M\left(1 - \frac{u}{\operatorname{atanh}(u)}\right) < M u^2 = \frac{r^2}{M} < \frac{r^2}{\Delta} \implies \frac{z_0 - z}{z} < 1 \implies z > \frac{z_0}{2}.$$
     Thus $S^*$ always lies on the $+$ branch:
     $$z(\Delta) = \frac{z_0 + \sqrt{z_0^2 - 4 c(\Delta)}}{2}.$$
   - **Strict positivity on $[\Delta_{\mathrm{alg}}, \Delta_{\mathrm{hi}}]$:** If $r(\Delta) = M(\Delta)$ at any $\Delta \in [\Delta_{\mathrm{alg}}, \Delta_{\mathrm{hi}}]$, then $z^2 + w^2 = M^2$ substituted into $z^2 - z_0 z + w^2 - w w_0 + \Delta M = 0$ yields $M M_0 = z z_0 + w w_0 \le r r_0 = M r_0 < M M_0$ (since $r_0 = \sqrt{z_0^2 + w_0^2} = \sqrt{M_0^2 - (a_0 e_0 - w_0^2)} < M_0$), a contradiction. As $w_0 \to (\sqrt{b_0 d_0})^+$, $\Delta_{\mathrm{alg}} \to 0^+$ and $M(\Delta_{\mathrm{alg}}) - r(\Delta_{\mathrm{alg}}) \to M_0 - \sqrt{z_0^2 + b_0 d_0} > 0$, so by connectedness $r(\Delta) < M(\Delta)$ holds throughout $[\Delta_{\mathrm{alg}}, \Delta_{\mathrm{hi}}]$.
   - **Opposite-sign bracketing and uniqueness:** Define on $[\Delta_{\mathrm{alg}}, \Delta_{\mathrm{hi}}]$ the smooth scalar residual
     $$F(\Delta) := \frac{2 r(\Delta)}{\ln\!\left(\frac{M(\Delta) + r(\Delta)}{M(\Delta) - r(\Delta)}\right)} - \left(M(\Delta) - \frac{r(\Delta)^2\bigl(z_0 - z(\Delta)\bigr)}{\Delta\, z(\Delta)}\right).$$
     At $\Delta = \Delta_{\mathrm{alg}}$, $z = z_0$ gives $F(\Delta_{\mathrm{alg}}) = L - M < 0$. At $\Delta = \Delta_{\mathrm{hi}}$, $z = z_0/2$ gives $F(\Delta_{\mathrm{hi}}) = (M - r^2/\Delta_{\mathrm{hi}})$ subtracted from $L > M - r^2/M > M - r^2/\Delta_{\mathrm{hi}}$, so $F(\Delta_{\mathrm{hi}}) > 0$. By the Intermediate Value Theorem, $F(\Delta^*) = 0$ has a root $\Delta^* \in (\Delta_{\mathrm{alg}}, \Delta_{\mathrm{hi}})$. Every root satisfies the full KKT optimality conditions with $\lambda_{\max}((K^*)^\Gamma) = 1$ and hence defines a global minimizer over all complex separable states; strict convexity of $-\operatorname{Tr}(\rho \ln Z)$ on $\operatorname{supp}(\rho)$ together with $b_0 + d_0 > 0$ forces uniqueness of $\Delta^*$.
   - **Eigenvector-free evaluation of $E_R(\rho)$:** At $\Delta = \Delta^*$, in the eigenbasis of $S_1^*$ one has $r_{11} = s_1(1 + \Delta^*/r)$ and $r_{22} = s_2(1 - \Delta^*/r)$, giving
     $$E_R(\rho) = \frac{1}{\ln 2}\left[\lambda_+ \ln \lambda_+ + \lambda_- \ln \lambda_- + b_0 \ln\frac{b_0}{b_0+\Delta^*} + d_0 \ln\frac{d_0}{d_0+\Delta^*} - M_0 \ln(M^2 - r^2) - \left(r + \frac{\Delta^* M}{r}\right)\ln\frac{M+r}{M-r}\right],$$
     where $\lambda_\pm = M_0 \pm \sqrt{z_0^2 + w_0^2}$.

---

## 3. Construction of `certificate.json`

1. **100-digit primal solution:** For each probe $t \in \{3/4, 1, 4/3\}$, we solved $F(\Delta^*) = 0$ inside the certified algebraic bracket $[\Delta_{\mathrm{alg}}, \Delta_{\mathrm{hi}}]$ and refined $(a^*, b^*, d^*, e^*, w^*)$ to 100 decimal digits (KKT residuals $< 2 \times 10^{-100}$):
   - $t = 3/4$: $\Delta_{\mathrm{alg}} \approx 0.021428 < \Delta^* \approx 0.033151124686 < \Delta_{\mathrm{hi}} \approx 0.100655$.
   - $t = 1$: $\Delta_{\mathrm{alg}} \approx 0.036375 < \Delta^* \approx 0.044307816342 < \Delta_{\mathrm{hi}} \approx 0.078601$.
   - $t = 4/3$: $\Delta_{\mathrm{alg}} \approx 0.047163 < \Delta^* \approx 0.049560990565 < \Delta_{\mathrm{hi}} \approx 0.058794$.
2. **Simultaneous Diophantine rational rounding via LLL:** To achieve ultra-tight rational approximations well within the 32-digit numerator/denominator cap and 8192-byte file limit, we used exact integer LLL lattice basis reduction to find a 28-digit common denominator $Q < 10^{30}$ simultaneously approximating $(a^*, b^*, d^*)$ to $\approx 3\text{--}6 \times 10^{-41}$ and set $e = 1 - a - b - d$ (ensuring exact rational trace $a + b + d + e = 1$). We then chose $w$ as the best continued-fraction lower convergent to $\sqrt{bd}$ with denominator $< 10^{22}$, guaranteeing strict PPT interiority $b d - w^2 \in [3.49 \times 10^{-46},\ 4.13 \times 10^{-45}] > 0$ and strict positivity $a e - w^2 > 0.067$.
3. **Dual matrix:** Because $S^* \succ 0$ is full rank, complementary slackness gives $Y^* = 0$, so `dual_psd` is set to `["0", "0", "0", "0", "0"]` on all three probes. Total `certificate.json` size is **1,314 bytes** (limit: 8,192 bytes), with all numerators and denominators $\le 28$ digits (limit: 32 digits).

---

## 4. Independent Verification

Every entry in `certificate.json` was verified by three completely independent checks:

1. **Exact rational & schema check (`fractions.Fraction`):** Verified exact JSON keys, canonical reduced rational strings matching `^-?[0-9]{1,32}(?:/[1-9][0-9]{0,31})?$`, file size $1314 \le 8192$ bytes, $a, b, d, e > 0$, $a + b + d + e = 1$, $ae - w^2 > 0$, $bd - w^2 > 0$, and $Y = 0 \succeq 0$.
2. **Outward interval arithmetic in `mpmath.iv`:** Evaluated $D_2(\rho_t \| S)$, $K = D\ln(S)[\rho_t]$ (checking $1 \in \operatorname{Tr}(KS)$), $\nu_{\mathrm{upper}} \ge \lambda_{\max}(K^\Gamma)$, and $L = D_2 + (1 - \nu_{\mathrm{upper}})/\ln 2$ across working precisions `iv_dps` $\in \{20, 25, 30, 40, 50, 80, 100, 120\}$. All precisions from 20 digits upward yield the exact same 1-tick enclosures and score of 1 ppm, with unrounded gaps saturating at $8.41 \times 10^{-40}$, $6.89 \times 10^{-40}$, and $9.37 \times 10^{-40}$ bits.
3. **Pure-Python self-certified `Decimal` outward interval arithmetic (no `mpmath`) and full $4\times 4$ matrix eigendecomposition:** Independently re-parsed `certificate.json`, verified `sqrt` via exact $2\times$-precision squaring and `ln` via argument-reduced Taylor-remainder-certified `exp` bounds at 70-digit precision, and cross-checked $K$ against full $4 \times 4$ matrix eigendecomposition and finite-difference Fréchet derivatives. All three verifiers agree to all 40 matching digits and confirm the 1-tick intervals and 1 ppm score.

---

## 5. Relation to Cited Sources

- **Eisert (`arXiv:quant-ph/0504166`, Problem 8):** Poses the open problem of finding an explicit formula for $E_R(\rho)$ on two-qubit states. Our theorem reduces the entire 4-parameter $X(a_0, b_0, d_0, e_0, w_0)$ family with $a_0 e_0 > w_0^2$ to a unique root of one explicit scalar equation on a closed-form algebraic bracket, and gives an explicit algebraic formula when $a_0 = e_0$, consistent with the non-semialgebraicity result previously accepted on Physics Commons (2026-12-14).
- **Horodecki, Horodecki, and Horodecki (`arXiv:quant-ph/9605038`, Theorem 3):** Establishes equivalence of separability and the PPT criterion for two qubits, ensuring that our PPT reference states and PPT convex dual certify $E_R(\rho_t)$ over the full complex separable set.
- **Pirandola (`arXiv:2612.01368v1`, Eqs. (6)–(7), (20), Appendix C.2 Eqs. (C10)–(C13), Appendix E.4 Eqs. (E13)–(E15)):** Supplies the dephasing-damping probes, the tangent/dual lower-bound framework used by the checker, and the $1{,}000{,}000$ ppm baseline widths $W_t$. Our exact KKT-derived reference states reduce the enclosure widths by factors of $2.78 \times 10^{13}$ ($t=3/4$), $6.09 \times 10^{7}$ ($t=1$), and $4.98 \times 10^{13}$ ($t=4/3$) in ticks (and by over $10^{31}\times$ in unrounded bits).
</writeup>
