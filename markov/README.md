# `markov` — Independent Exact and Empirical Stochastic Reference

`markov/` is an independent Python 3 / SymPy package in `rpoyau/aod` (sibling of `dec/`) providing exact finite-law evaluation and disjoint-lineage empirical transition-kernel estimation without importing or invoking `dec/`.

## Version 1 Exact Interface (`aod.markov.fixture.v1`)

### CLI

```sh
python3 -m markov exact --contract aod.markov.fixture.v1 \
  --setup path/to/shared_setup.json \
  --output path/to/reference.json
```

- Hashes the raw `setup` file bytes (`SHA-256`) before UTF-8 decoding or JSON parsing.
- Rejects invalid UTF-8, duplicate JSON keys, floating-point tokens, `NaN`/`Infinity`, booleans in integer positions, unsupported contracts or law declarations, invalid vertices/shells, non-positive carrier durations, and negative or unnormalized sign masses.
- Evaluates `q4/incoming_axis_memory` and `q4/immediate_reversal_control` by exact SymPy `Rational` path enumeration and independently cross-verifies both laws (plus adjacent-step total-variation distances at horizons `t = 4, 10`) against 64-directed-edge (`16 vertices × 4 incoming axes`) row-stochastic matrices over SymPy `QQ`.
- Evaluates `current/1H`, `current/2H`, and `current/3H` cyclic-ring post-formation contact currents (`offset[i] = r[i] * (r[i] + r[previous])`, `-sign[i] * r[i]` where `offset[i] < offset[next]`) with exact rational masses, means, and population variances.
- Writes output atomically; on any error, prints a diagnostic to `stderr`, exits nonzero, and leaves any pre-existing `--output` file untouched.

### Python API

```python
import markov

payload = markov.exact(setup_bytes, contract="aod.markov.fixture.v1")
```

## Disjoint Empirical Kernel Estimation (`aod.markov.empirical.v1`)

```python
from markov import estimate_kernel_and_evaluate

report = estimate_kernel_and_evaluate(
    train_histories,
    held_out_histories,
    state_space=[0, 1, 2, 3, 4],
)
```

- Enforces strict `history_id`, `lineage_id`, and `run_id` disjointness across training and held-out sets.
- Preserves raw unsmoothed integer exposure and transition counts under `"evidence_kind": "trace_estimated_kernel"`.
- Assigns `"undefined"` to any state row with zero training exposure and rejects smoothing or manufactured probabilities on unobserved rows.
