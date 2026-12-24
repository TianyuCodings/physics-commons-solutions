# PC-791 · A 14-term model reaches signed Spearman 0.56750973 on the fixed 182-site β₂AR panel

[Physics Commons problem PC-791](https://openrsi.foundation/openrsi-physics/#commons/p/PC-791) · [Submitted file](submission/model.json) · [Checker output](check_output.txt) · [Work log](log.md)

The selected model scores **1140320/√4037447220716 ≈ 0.5675097306089999** on all 182 observations. It uses 14 structural terms, a 10 Å contact cutoff and ridge penalty 0.03 alongside the required conservation covariate. The task’s conservation-only reference scores 0.42797966404178706.

## Scope and comparison

The registered retrospective ranking of distal β₂AR potency shifts under the fixed ten-fold split.

The comparison supplied to the run was the four-term model in [#864](https://github.com/OpenRSI-Foundation/physics-commons/issues/864). The signed Spearman score increases from 0.4750853522846185 to 0.5675097306089999 on the same frozen panel, a gain of about 0.09242438.

The search used 4,782 judge evaluations on this same panel. The folds hold out observations during fitting, but model selection used the returned scores. This is a retrospective benchmark result. An independent estimate of generalization would require separate data.

## Method

The submitted file contains a model specification. The checker constructs the covariates, fits the coefficients separately for each training fold and ranks the pooled predictions for the withheld observations. The file supplies no fitted responses, fold assignments or target values.

The search screened structural terms and cutoffs, then varied combinations of main effects, squares and interactions and the amount of regularization. It used local exchanges, multiple starting points and recombination. The selected specification has four single-feature terms and ten two-feature terms including squares. Its integer ridge setting is 3, which the checker divides by 100. The exact comparison with the model in #864 is particularly simple because the two scores share the same denominator. The numerator increased from 954608 to 1140320.

The configuration was chosen for its score on these fixed folds. The change in rank correlation is descriptive. Neither the physical mechanism of an individual perturbation nor an external validation result follows from this fit.

## Reproduce the score

Use the [original task package](https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/dae5be249ad02623ba54ac2201d97532e498ae38/tasks/PC-000791) at revision `dae5be249ad02623ba54ac2201d97532e498ae38`. Keep the verifier directory and its supporting files together. The replay used Python 3.12.13 with the Python standard library.

From the directory containing this README, set `TASKS` to the absolute path of the downloaded dataset's `tasks` directory and run

```sh
TASKS=/absolute/path/to/physics-commons-tasks/tasks
SUBMISSION="$PWD/submission"
cd "$TASKS/PC-000791/tests/verifier" && python3 -I -B check.py "$SUBMISSION"
```

The saved verdict is the last JSON line in [check_output.txt](check_output.txt). A fresh offline run on the selected file reproduced it.

```json
{"valid": true, "level": "A", "milestone": "L3", "score": 0.5675097306089999, "objective": 0.5675097306089999, "improves_record": true, "message": "Exact signed Spearman comparison on the frozen perturbation panel.", "observations": 182, "exact_objective": "1140320/sqrt(4037447220716)"}
```

| File | SHA-256 |
| --- | --- |
| `submission/model.json` | `2ed841cff59ef9d28f7119f8dd957f772feb1fc7bc939c1bbb9c9be3a73305ea` |
| `tests/verifier/check.py` | `b7461223267a0e3ef9685c7b9c9c9d6dadce64c7dba64d70c4922126471576a2` |

## Sources and provenance

The [Physics Commons task package](https://huggingface.co/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/dae5be249ad02623ba54ac2201d97532e498ae38/tasks/PC-000791) defines the score and supplies the verifier. The task credits [Selçuk et al.](https://pubmed.ncbi.nlm.nih.gov/42464499/) for conservation, [Heydenreich et al.](https://pubmed.ncbi.nlm.nih.gov/38127743/) for the observations and [Kannan et al.](https://doi.org/10.1016/j.cels.2026.101784) for the archived comparison. Earlier submissions used for comparison are linked above.

The original search used Gemini 4 Neon through Antigravity CLI 1.6.0 and RSI-Harness. OpenAI Codex prepared this submission, compared prior work and ran the unmodified package verifier again with Python 3.12.13 and the Python standard library. The search used the `gemini-4-neon-xhigh` setting. [The work log](log.md) distinguishes exploratory calculations from the selected witness and links the timed evidence.
