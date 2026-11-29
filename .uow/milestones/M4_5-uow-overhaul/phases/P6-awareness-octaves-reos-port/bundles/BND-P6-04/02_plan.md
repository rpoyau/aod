# Execution Plan — BND-P6-04

**Objective:** Bind PR #55 `manual/data/awareness/awareness_octave_reos_cases.jsonl` (137th `manual/data/` file) and `manual/scripts/aod_awareness_octaves_reos.py` into the Stage 2 zero-float reference engine (`registry.py`, `schema.py`, `tier1_adapters.py`) and `tests/test_s2_reference_engine.py` with full normal and `-O` parity, zero floats, zero bare `assert`s, and zero edits outside `scope.write_set`.

---

## 1. Exact Line-Anchored Edits (`scope.write_set`)

### 1.1 `manual/engine/registry.py`
- **Line 5 (module docstring):** Change `(124 files)` to `(137 files)`.
- **Line 38 (`EXPECTED_MANUAL_DATA_FILE_COUNT`):** Change `136` to `137`.
- **Lines 183–190 (`SECTOR_SPECS`, `sector_id="awareness"`, `input_paths`):** Insert the two new paths in strict ASCII sorted order (8 paths total; `aod_awareness.py` precedes `aod_awareness_octaves_reos.py`):
  - `"manual/data/awareness/awareness_octave_reos_cases.jsonl"`
  - `"manual/scripts/aod_awareness_octaves_reos.py"`
- **Line 192 (`awareness` `required_outputs`):** Add `("octave_reos_fixtures_total", 10)` and `("octave_reos_fixtures_passed", 10)` while preserving `("fixtures_total", 47)` and `("fixtures_passed", 47)`.
- **Line 694 (`verify_data_coverage` docstring):** Change `(18 subdirs, 124 files)` to `(18 subdirs, 137 files)`.
- **Invariants preserved:** Keep `SECTOR_SPECS` at exactly 17 sectors (9 Tier 1 + 7 Tier 2 + 1 Tier 3), keep `awareness.invocation = ("manual/scripts/aod_awareness.py", "--check-data")` and `awareness.bound_source_operation` unchanged.

### 1.2 `manual/engine/schema.py`
- **Line 196 (`validate_report`, `data_coverage_audit` PASS branch):** Update `136` -> `137` (`"expected 137 manual/data files"`).

### 1.3 `manual/engine/sectors/tier1_adapters.py`
- **After line 27 (`_AWARENESS_SCRIPT_SHA256`):** Pin `_AWARENESS_OCTAVES_REOS_SCRIPT_SHA256 = "3125237978a306b75fc01627ead4d5f2fc407578ded8e41a5ec34c4530b12844"`.
- **Lines 133–179 (`_validate_awareness`):**
  1. Accept optional keyword-only `timeout_seconds: int | None = None` (preserving 3-arg compatibility) and bind `root = Path(repo_root).resolve()`.
  2. Preserve all existing R04 checks (`R04-NEW-001..047`, 47/47, exact `source_sha256`, PASS/REJECT).
  3. Validate pre-digests for `manual/scripts/aod_awareness_octaves_reos.py` (`== _AWARENESS_OCTAVES_REOS_SCRIPT_SHA256`) and `manual/data/awareness/awareness_octave_reos_cases.jsonl` **before** launching subprocess #2.
  4. Execute `manual/scripts/aod_awareness_octaves_reos.py --check-data` via isolated read-only `subprocess.run` propagating `-B`, `-O`, `PYTHONDONTWRITEBYTECODE=1`, and `timeout = _DEFAULT_TIMEOUT_SECONDS if timeout_seconds is None else timeout_seconds`.
  5. Reject nonzero exit code and non-empty stderr using `_extract_error_line` + `require(False, ...)`. Do NOT write into `diagnostics_dir`.
  6. Enforce post-subprocess SHA-256 immutability via `_hash_inputs(root, tuple(pre_digests.keys())) == pre_digests`.
  7. Parse `oct_proc.stdout` strictly via `loads_zero_float` + `require_no_floats`, verifying keys `{"source_sha256", "results"}`, exact `source_sha256` match against `oct_script_sha == _AWARENESS_OCTAVES_REOS_SCRIPT_SHA256`, exact 10 results with unique `M2-OCT-001..010`, `expected_matched is True`, valid verdicts in `("PASS", "REJECT")`, and both `oct_positive_pass > 0` and `oct_hostile_reject > 0`.
  8. Return merged exact-int `verified_counts` adding `octave_reos_fixtures_total: 10`, `octave_reos_fixtures_passed: 10`, `octave_reos_positive_pass`, and `octave_reos_hostile_reject` while preserving all existing R04 keys untouched.
- **Line 699 (`run_tier1_sector`):** Forward `timeout_seconds=effective_timeout` when `spec.sector_id == "awareness"`.

### 1.4 `tests/test_s2_reference_engine.py`
- Update comments on lines 111 & 1214 (`124` -> `137`) and the four `136` assertions (lines 139, 157, 163, 1218) to `137`.
- In `test_g2_15_fast_sectors_execute_with_orthogonal_status_and_diagnostics`, assert `by_id["awareness"]` carries all 8 `input_digests` (including `awareness_octave_reos_cases.jsonl` and pinned `aod_awareness_octaves_reos.py`), `fixtures_total == 47`, `fixtures_passed == 47`, `octave_reos_fixtures_total == 10`, `octave_reos_fixtures_passed == 10`, `octave_reos_positive_pass == 5`, `octave_reos_hostile_reject == 5`, and `awareness.stdout.txt` diagnostic file.
- Add `test_g2_awareness_octaves_reos_subprocess_and_negative_controls(monkeypatch, tmp_path: Path)` (zero bare `assert`s, zero float literals) verifying:
  1. Live pass + `-B`/`-O`/`PYTHONDONTWRITEBYTECODE=1` spy across both subprocess calls.
  2. Explicit `python3 -B -O -c` child probe verifying `-O` propagation to both subprocesses.
  3. Normal vs `-O` byte-identical canonical report for `--sector awareness`.
  4. Missing `awareness_octave_reos_cases.jsonl` fails closed.
  5. Mutated row verdict (`exited with code 1`) and truncated 9-row JSONL (`expected 10 awareness octaves/REOS results`) both fail closed.
  6. Pre-execution tampered `aod_awareness_octaves_reos.py` fails closed before launching subprocess #2 (spy count == 1).
  7. Mid-flight mutation during subprocess #2 fails closed (`mutated bound read-only inputs`).
  8. Non-empty stderr, JSON float literal in stdout, and mismatched `source_sha256` on subprocess #2 all fail closed.

---

## 2. Subprocess Isolation & Policy Invariants

- Zero floats, zero complex literals, zero bare `assert`s, zero `/` integer true-division, zero `manual.scripts.*` direct imports, zero forbidden experimental namespace tokens.
- `_validate_awareness` never writes into `diagnostics_dir` and always enforces pre- and post-execution SHA-256 immutability across all 8 awareness `input_paths`.
- Non-Git extracted `source.zip` inventory remains byte-identical before and after execution (`-B` + `PYTHONDONTWRITEBYTECODE=1`).
