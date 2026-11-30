# BND-P7-02 Execution Plan (`02_plan.md`)

**Decision on `tests/test_ci_release_builder.py` (Option B selected by Lead):** Keep SHA-256 frozen `tests/test_ci_release_builder.py` strictly read-only and unmodified (zero churn to `CANONICAL_BINDINGS.json` / `representation_change_ledger.json`), and place the explicit `.uow/` exclusion roundtrip assertion in `tests/test_typst_parity.py` instead.

---

## 1. Blocker B6 — `scripts/verify_typst_parity.py` Gate C & Gate D `has_baselines=True` Support

Add explicit post-baseline Gate C constants near lines 5888–5924 (`POST_BASELINE_MAIN_EQ_SHIFT_START = 168`, `POST_BASELINE_MAIN_EQ_SHIFT_DELTA = 3`, `POST_BASELINE_CANDIDATE_GLYPH_COUNTS`, `POST_BASELINE_GLYPH_COMPACTION_SLACK = {"main": {"\u2194": 5}, "manual": {}}`, `POST_BASELINE_GOTOR_ADDED_NON_AMS`, `POST_BASELINE_GOTOR_ADDED_AMS_TAGS = frozenset({"(RG9)"})`, `POST_BASELINE_MAIN_OUTLINE_REMOVED`, `POST_BASELINE_MAIN_OUTLINE_ADDED`, `POST_BASELINE_MAIN_CITE_ADDED = "[7, 8]"`), and extract 6 pure, XeLaTeX-free testable Gate C helpers:
1. **`_verify_baseline_float_number_sets`**: `set(b_nums) <= set(cand_nums)`, `len(cand_nums) == len(b_nums) + expected_delta` (`0/0` Main, `17/19` Manual from `POST_BASELINE_*_LABELS`), contiguous `1..N`, and strict `cand_nums == peer_cand_nums` (`t_nums == g_nums`).
2. **`_extract_tex_baseline_anchor_numbers` + `_verify_resolved_anchor_presence`**: Verify all `460` Main / `283` Manual anchors in candidate Typst & generated LaTeX `cand_flat`; when `base_flat is not None`, skip `POST_BASELINE_*_LABELS` and verify every pre-baseline label's `98ddfa0` baseline number in `base_flat`.
3. **`_verify_rendered_glyph_parity`**: Enforce exact `tcount == POST_BASELINE_CANDIDATE_GLYPH_COUNTS[surf][g]` with `"Rendered glyph {g!r} count differs in {surf}.pdf: ..."` (preserving Control 12b's exact diagnostic!), enforce `bcount <= tcount + slack`, and when `g_body_s is not None` enforce exact `g_body_s.count(g) == tcount`.
4. **`_verify_rendered_citation_sequence`**: Normalize comma spacing in `\[\d+(?:,\s*\d+)*\]`, require `b_cites` ordered subsequence of `cand_cites`, require Main `+1` insertion equals `"[7, 8]"`, and enforce strict `cand_cites == peer_cites` when both Typst & generated LaTeX are present.
5. **`_verify_manual_mainref_displays`**: Check all 172 pre-baseline Manual→Main displays (accounting for `+3` shift on `eq:m3-*`) in `base_manual_flat`, and all 188 displays in `cand_manual_flat` and `gen_manual_flat`.
6. **`_verify_outline_hierarchy_against_baseline` + `_normalize_outline_for_parity`**: Use dynamic `min_depth` (`base_top == gen_top`), filter `POST_BASELINE_MAIN_OUTLINE_REMOVED`/`ADDED` for Main (`base_filtered == gen_filtered`), enforce `base_rel` subsequence for Manual, and enforce strict `norm_typ_seq == norm_gen_seq` when `typ_seq` is supplied.
7. **`_verify_gotor_peer_destinations`**: Shift baseline non-AMS destinations (`equation.0.<n>` → `equation.0.<n+3>` for `n >= 168`), enforce `shifted_base_non_ams <= gen_non_ams` with `(gen_non_ams - shifted_base_non_ams) <= POST_BASELINE_GOTOR_ADDED_NON_AMS`, and match `AMS.*` `(RG\d+)` tags allowing only `POST_BASELINE_GOTOR_ADDED_AMS_TAGS` extras.
8. **`check_clauses_for`, OOV/4-grams & Gate E verdict**: Pass `cap_repeated_headers=True` at line 6607, track `post_baseline_verified` separately from `typst_rendering_verified_only` (while preserving Control 9, 11b, 12b, 16b rejection!), and include active source `W`/`CODE`/post-baseline table words & 4-grams in `oov_vocab` / `src_grams` (never templates/preambles).

---

## 2. Blocker B8 — Gate B Wildcard Removal & Compacted Main Pins (`scripts/verify_typst_parity.py`)

1. Replace the unchecked wildcard `continue` at lines 4992–4993 (`yg_toks[j1] in b_tex_math_set`) with an exact 3-triple allowlist `GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS` covering strictly the 3 verified benign `AOmega`/`delta_3` text-wrapping AST pairs (`manual/sections/00_scope.tex`, `manual/sections/01_rest_energy_prediction.tex`, `manual/sections/06_field_dynamics_applications.tex`), removing dead `b_tex_toks`/`b_tex_math_set`.
2. Add `POST_BASELINE_COMPACTED_MAIN_MATH_SEQ_SHA256` and `POST_BASELINE_COMPACTED_MAIN_QUALIFIER_COUNTS` for the 3 compacted Main units (`05_curl_closure_duon_current.typ`, `06_wave_state_relational_time.typ`, `06_field.typ`) and enforce exact extra-math equality, math AST sequence SHA-256, and `SCIENTIFIC_QUALIFIERS` counts in `elif typ_rel in POST_BASELINE_COMPACTED_MAIN_UNITS:`.

---

## 3. Moderate #4a — `aod_awareness_octaves_reos.py`, `awareness_octave_reos_cases.jsonl`, `registry.py`, `tier1_adapters.py`, `test_s2_reference_engine.py`

1. **`manual/scripts/aod_awareness_octaves_reos.py`** (zero floats, zero bare `assert`s):
   - Introduce `@dataclass(frozen=True) class _OctavePyramidCache` holding strictly immutable fields + `@functools.lru_cache(maxsize=1) def _cached_octave_pyramid()` so `--check-data` executes ~6x faster while staying 100% deterministic & side-effect-free.
   - Reject unknown `mutation` strings in `octave_ladder` / `density_reos` and unexpected `args` in `run_case` (`live_vs_playback`, `lineage_slot_reuse_guard`) with `AdmissionError`.
   - Enforce `set(derived.keys()) == set(expected_by_scale.keys())` in `audit_exposed_hierarchy()`.
   - Reject JSON floats/`NaN`/`Infinity` (`parse_float`/`parse_constant`), verify per-row `source_sha256 == live_script_sha` in `main()`, and enforce recursive strict type-safe equality `_strict_json_equal` in `execute_row()`.
2. **Refresh `source_sha256`** across all 10 rows of `manual/data/awareness/awareness_octave_reos_cases.jsonl` and `_AWARENESS_OCTAVES_REOS_SCRIPT_SHA256` in `manual/engine/sectors/tier1_adapters.py`.
3. **`manual/engine/registry.py` (line 181)**: Update `awareness.bound_source_operation` to `"manual/scripts/aod_awareness.py --check-data (nested: manual/scripts/aod_awareness_octaves_reos.py --check-data)"`.
4. **`manual/engine/sectors/tier1_adapters.py`**: Import `time` (policy-compliant!), compute integer `deadline_ns = time.monotonic_ns() + effective_timeout * 1_000_000_000` in `run_tier1_sector()`, pass `deadline_ns` to `_validate_awareness()`, enforce remaining integer seconds `(remaining_ns + 999_999_999) // 1_000_000_000` (raising `subprocess.TimeoutExpired` without spawning subprocess #2 if exhausted).
5. **`tests/test_s2_reference_engine.py`**: Update line 347 to check `recorded[0][2] == 123` and `type(recorded[1][2]) is int and 1 <= recorded[1][2] <= 123`, plus add fast monkeypatched `time.monotonic_ns` shared-budget & timeout-exhaustion tests.

---

## 4. Moderate #4b — Rust S4 Hardening (`manual_dec_ops.rs`, `sadar_sim.rs`, `integration_vectors.rs`)

1. **`crates/aod-core/src/manual_dec_ops.rs`**: Add `pub const RC035_MAX_TESSERACT_N: i64 = 64;` and `checked_{add,sub,mul,abs}_i64` returning `CoreError::ValueError`; enforce `1..=RC035_MAX_TESSERACT_N` in `tesseract_4d_counts_route_a/b` and `op_dec_cell_measures_staircase_fold`; replace unchecked `i64` ops in RC-033, RC-034, RC-035, RC-036, RC-038, RC-039, RC-042.
2. **`crates/aod-core/src/sadar_sim.rs`**: Replace unchecked `i64` ops (`run_deterministic_q4_cavity_trace`, `op_frg_dimonhexon_double_slit_ring`, `op_hydrogen_shell_series_exact`) with `checked_*_i64`; change `allow_exponent` from `true` → `false` in `op_sadar_rest_energy_qext` (2 calls) and `op_sparc_pooled_primary_exact` (5 calls) to match Python `boundary_sadar.py`.
3. **`crates/aod-core/tests/integration_vectors.rs`**: Add `test_p7_rc035_bounds_checked_i64_overflow_and_no_exponent` verifying RC-035 bound (`n=65`), checked overflow rejections across RC-033/034/036/038/039/042 & `sadar_sim.rs`, and scientific-notation rejection.

---

## 5. Minor Polish & Targeted Tests

- **`manual/engine/vectors/rational_core.jsonl` (line 31)**: Fix `RC-031` `overflow_note` Balmer ratios (`1/1, 27/20, 189/125, 8/5` and limit `9/5`).
- **`manual/engine/README.md` (line 12)**: `124` → `137` regular files.
- **`crates/aod-core/README.md` (line 30)**: `40` → `53` S4 golden vectors.
- **`tests/test_typst_parity.py`**: Add `test_p7_gate_b_rejects_one_token_tex_corruption_and_pins_compacted_main`, `test_p7_gate_c_baseline_pdf_post_baseline_helpers`, and explicit `.uow/` exclusion roundtrip assertion against `build_release_bundle.py`.
- **`tests/test_awareness_octaves_reos.py`**: Add negative controls for unknown mutations/unexpected args, extra scale, JSON floats/`NaN`/`Infinity`, bad `source_sha256`, `1 == True` / `1 == 1.0`, and frozen pyramid cache immutability.
