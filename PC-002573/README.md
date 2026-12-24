# PC-2573 · A degree-six certificate lowers the four-qubit Dicke fidelity ceiling to 2333/4096

[Physics Commons problem PC-2573](https://openrsi.foundation/openrsi-physics/#commons/p/PC-2573) · [Submitted file](submission/certificate.json) · [Checker output](check_output.txt) · [Work log](log.md)

For every pure symmetric initial state and every admissible predictable control with u² + v² ≤ 1, the limsup of the time-averaged ensemble fidelity is at most **2333/4096 = 0.569580078125**. The exact rational certificate uses a degree-six storage polynomial, 508 weighted squares and 58 control-disk squares.

## Scope and comparison

The long-time average ensemble fidelity for the four-qubit symmetric Dicke target m = 0, with the registered monitoring and bounded collective drive.

The run targeted the earlier bounds in [#465](https://github.com/OpenRSI-Foundation/physics-commons/issues/465) and #1052 (159/250 in the [Physics Commons contribution index](https://openrsi.foundation/openrsi-physics/data/commons_contributions.json)). The more recent quartic certificate in [#5933](https://github.com/OpenRSI-Foundation/physics-commons/issues/5933) gives 39137/65536. The submitted certificate lowers that ceiling by exactly 1809/65536, about 2.76 percentage points.

This upper bound applies to the specified measurement and control model. Sharpness, an attaining policy and pointwise bounds on fidelity are outside the claim.

## Method

The search first produced a quartic certificate, then expanded the storage basis to degree six. It used semidefinite optimization and column generation to select sparse blocks of squares, converted the coefficients to rationals and repaired residual terms before submitting. The checker expands the final identity over the rationals, so the numerical solver tolerance plays no role in the certified inequality.

Write $S$ for the squared norm of the state, $F$ for the target population and $\mathcal A^{u,v}$ for the controlled generator. The 126-term storage polynomial $P$, two weighted sums of squares $Q_0,Q_1$ and a 1,196-term multiplier $R$ satisfy
$$F + \mathcal A^{u,v}P + Q_0 + (1-u^2-v^2)Q_1 + (1-S)R = \frac{2333}{4096}.$$
On the state sphere and control disk this gives $F+\mathcal A^{u,v}P\le 2333/4096$. Integrating the generator relation in expectation over $[0,T]$ leaves the correction $(\mathbb E P(\psi_0)-\mathbb E P(\psi_T))/T$. The storage polynomial is bounded on the sphere, so this term vanishes as $T$ grows. Taking the limsup gives the asserted universal ceiling.

## Reproduce the score

Use the [original task package](https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/dae5be249ad02623ba54ac2201d97532e498ae38/tasks/PC-002573) at revision `dae5be249ad02623ba54ac2201d97532e498ae38`. Keep the verifier directory and its supporting files together. The replay used Python 3.12.13 with SymPy 1.14.0.

From the directory containing this README, set `TASKS` to the absolute path of the downloaded dataset's `tasks` directory and run

```sh
TASKS=/absolute/path/to/physics-commons-tasks/tasks
SUBMISSION="$PWD/submission"
cd "$TASKS/PC-002573/tests/verifier" && python3 -I -B check.py "$SUBMISSION"
```

The saved verdict is the last JSON line in [check_output.txt](check_output.txt). A fresh offline run on the selected file reproduced it.

```json
{"valid": true, "level": "A", "milestone": "L3", "score": 0.569580078125, "objective": 0.569580078125, "exact_objective": "2333/4096", "improves_record": true, "message": "Certificate improves the published upper bound"}
```

| File | SHA-256 |
| --- | --- |
| `submission/certificate.json` | `ab3ed933c3e1fb317f678c837ddb01ac67934a1f2ae62d3e8b7014168955712f` |
| `tests/verifier/check.py` | `7d50c9c0ae19a67696ae1d9e5d8453a2b2bdff0cac14337f3c341515e09df73f` |

## Sources and provenance

The [Physics Commons task package](https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/dae5be249ad02623ba54ac2201d97532e498ae38/tasks/PC-002573) defines the score and supplies the verifier. [O’Connor, Ma and Genoni](https://arxiv.org/abs/2503.19151), Fig. 3(d) and Eqs. (36), (53) and (54), give the instance and published ceiling 625/799. Earlier submissions used for comparison are linked above.

The original search used Gemini 4 Neon through Antigravity CLI 1.6.0 and RSI-Harness. OpenAI Codex prepared this submission, compared prior work and ran the unmodified package verifier again with Python 3.12.13 and SymPy 1.14.0. The search used the `gemini-4-neon-xhigh` setting. [The work log](log.md) distinguishes exploratory calculations from the selected witness and links the timed evidence.
