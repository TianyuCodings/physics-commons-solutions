# Checker of YM-A10 (Yang–Mills roadmap of PC-141)

Type: V1 Lean statement. `verifier/check.py` is the Physics Commons V1 checker (standard-library Python; Lean 4.35.0 + Mathlib + Physlib via `lake comparator`), unchanged except for its THEOREMS and MILESTONES lines. Score = sum of the weights of the accepted theorems.

Run it locally: `python3 -I verifier/check.py /path/to/submission` (last JSON line = verdict). In Harbor, `test.sh` runs it on a fresh copy and writes `/logs/verifier/reward.json`.
