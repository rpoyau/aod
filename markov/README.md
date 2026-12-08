# `markov` — Standalone Rust & Independent Python/SymPy Stochastic Reference

`markov/` is a sibling directory of `dec/` in `rpoyau/aod` providing two independent, zero-`dec/`-dependency stochastic evaluators:

1. **Standalone Zero-Dependency Rust Reference (`markov_ref`):**
   - Located in `markov/Cargo.toml`, `markov/src/lib.rs`, and `markov/src/main.rs` (`#![forbid(unsafe_code)]`, zero external crates, zero floating-point types, exact arbitrary-precision `BigInt` and reduced `BigRational` arithmetic).
   - Builds offline via Cargo (`CARGO_TARGET_DIR=/tmp/markov_target cargo build --manifest-path markov/Cargo.toml --release --offline`) or directly via `rustc --edition 2021 markov/src/main.rs -O -o markov_ref`.
2. **Independent Python 3 / SymPy Reference (`python3 -m markov`):**
   - Preserved as an independent symbolic `QQ` / `Matrix` cross-check with zero imports or file reads of `dec/` or native outputs.

## 1. Exact Finite-Law Interface (`exact`)

### Standalone Rust CLI

```sh
markov_ref exact \
  --contract aod.markov.fixture.v1 \
  --setup path/to/shared_setup.json \
  --output path/to/reference.json
```

Include complete 64-state `(vertex, incoming_axis)` Q₄ endpoint distributions before projecting to the 5 Hamming shells:

```sh
markov_ref exact \
  --setup path/to/shared_setup.json \
  --include-full-states \
  --output path/to/full_state_reference.json
```

### Independent Python/SymPy CLI & API

```sh
python3 -m markov exact \
  --contract aod.markov.fixture.v1 \
  --setup path/to/shared_setup.json \
  --output path/to/reference.json
```

```python
import markov

payload = markov.exact(setup_bytes, contract="aod.markov.fixture.v1")
full_payload = markov.exact(setup_bytes, include_full_states=True)
```

- Hashes raw `setup` bytes (`SHA-256`) prior to UTF-8 decoding or JSON parsing.
- Accepts any permutation of JSON object keys while rejecting duplicate keys, invalid UTF-8/BOM, floating-point tokens, `NaN`/`Infinity`, booleans in integer positions, and unsupported declarations.
- Cross-verifies explicit path enumeration against 64-directed-edge (`16 vertices × 4 incoming axes`) row-stochastic matrices over `QQ` (including adjacent-step total-variation distances at horizons `t = 4, 10`) and evaluates cyclic-ring post-formation contact currents (`1H`, `2H`, `3H`).
- Writes outputs atomically; on any error, leaves pre-existing `--output` files untouched.

## 2. Full-State Producer Comparison (`compare`)

```sh
markov_ref compare \
  --left path/to/left_full.json \
  --right path/to/right_full.json \
  --require-full-states \
  --output path/to/comparison_report.json
```

- Verifies matching `setup_sha256` and compares complete 64-state `(vertex, incoming_axis)` distributions **before** shell projection, catching within-shell mass swaps that leave all 5 Hamming shell totals unchanged.

## 3. Type-Preserving Disjoint Empirical Kernel Estimation (`estimate` & `validate-empirical`)

```sh
markov_ref estimate --input path/to/histories.json --output path/to/empirical.json
markov_ref validate-empirical path/to/empirical.json
python3 -m markov estimate --setup path/to/histories.json --output path/to/empirical.json
python3 -m markov validate-empirical path/to/empirical.json
```

- Uses collision-free canonical JSON state keys so `int` `1`, `str` `"1"`, `bool` `True`, and composite states (`["a,b", "c"]` vs `["a", "b,c"]`) never alias.
- Enforces `history_id`, `lineage_id`, and `run_id` disjointness across training and held-out histories.
- Validates full support membership, non-negative integer counts summing to `exposure_count`, empty `{}` masses on zero-exposure undefined rows, and exact `Rational(count, exposure_count)` agreement in `[0, 1]` summing to `1` on both production and reread.

## 4. Exact Finite First-Passage Solver (`first-passage`)

```sh
markov_ref first-passage --input path/to/chain.json --output path/to/first_passage.json
```

- Solves `(I - Q) h = 1` for expected hitting times and `(I - Q) U = R` for per-target hitting probabilities via exact Gaussian elimination over `BigRational`, verifying zero exact residuals and cleanly rejecting singular or non-absorbing target sets.

## 5. Q₄ Ternary Boundary & Machian Symmetry Controls (`ternary-boundary`)

```sh
markov_ref ternary-boundary [--trace-file path/to/trace.txt] --output path/to/ternary.json
```

- Evaluates the `seed-7` 4-cut Q₄ trajectory (`[0, 1, 9, 13, 12]`, boundary trits `[1, 0, 0, -1]`, counts `[1, 2, 1]`) or a verified native trace file, exact 108-history cut-2 conditioning (`[27, 27, 27, 27]/108` vs `[0, 9, 9, 9]/27`), vertex-0 vs bit-0-symmetrized boundary crossings (`[24, 324, 84]/432` vs `[108, 648, 108]/864`), cut-4 shell total variation (`37/288`), and the two-state uniform kernel swap edge-flux falsifier (`(1, 0)` flux `1/2 -> -1/2` vs `(1/2, 1/2)` flux `0`).
