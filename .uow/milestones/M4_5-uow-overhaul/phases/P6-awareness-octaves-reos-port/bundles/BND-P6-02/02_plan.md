# Execution Plan — `BND-P6-02` (PR #55 Parity, `latex/`, Manifest, & Test Seal)

Exact 9-file `scope.write_set` (zero scope gaps):
1. `latex/sections/08_awareness_learning_mindfulness.tex`
2. `latex/manual/sections/00_awareness_fixtures.tex`
3. `latex/GENERATION_MANIFEST.json`
4. `typst/manifest.json`
5. `scripts/verify_typst_parity.py`
6. `tests/test_main_manual_references.py`
7. `tests/test_typst_parity.py`
8. `tests/qa_phase3_relational_time.py`
9. `tests/qa_phase5_figures_and_seal.py`

## Step 1 — Deterministic `latex/` Regeneration
- Run `SOURCE_DATE_EPOCH=0 PATH="$HOME/.local/bin:$PATH" python3 -B scripts/typ2tex.py --root . --outdir latex` and confirm `scripts/typ2tex.py --root . --outdir latex --check` exits 0 (`status: PASS`, `removed_outputs: []`, zero diffs in any of the 66 exported PDFs under `latex/{,manual/}figures/generated/`).

## Step 2 — Update `typst/manifest.json`
- Refresh ONLY the two `typst_sha256` values in `active_source_map` for `typst/sections/08_awareness_learning_mindfulness.typ` and `typst/manual/sections/00_awareness_fixtures.typ` (preserving `tex_sha256`, all 211 `baseline_protected_sha256`, `vector_figure_components`, `figure_inventory_sha256`, `plots_library_sha256`, and `json.dumps(..., indent=2, sort_keys=True) + "\n"` formatting).

## Step 3 — Compute Exact `00_awareness_fixtures.typ` Pins
- Run `verify_typst_parity`'s own extractors (`extract_tex_ordered`, `_inline_typst_diagram_includes`, `extract_typst_ordered`, `_math_ast_sha256`, `SCIENTIFIC_QUALIFIERS`) against the materialized `98ddfa0` baseline to compute exact refreshed `POST_BASELINE_COMPACTED_MANUAL_INLINE_MATH`, `POST_BASELINE_COMPACTED_MANUAL_MATH_SEQ_SHA256`, `POST_BASELINE_COMPACTED_MANUAL_CLI_TOKENS` (exact 5-tuple), and `POST_BASELINE_COMPACTED_MANUAL_QUALIFIER_COUNTS` for `typst/manual/sections/00_awareness_fixtures.typ` (`t_unsup == []`, `y_unsup == []`).

## Step 4 — Seal `scripts/verify_typst_parity.py` (Zero Bare `assert`; Use `require(...)`)
- Add `POST_BASELINE_MAIN_EXTENSION_UNITS = frozenset({"typst/sections/08_awareness_learning_mindfulness.typ"})`, `POST_BASELINE_MAIN_EQUATION_LABELS = frozenset({"eq:awareness-iterated-carriage", "eq:awareness-cell-density", "eq:awareness-reos-response"})`, and `POST_BASELINE_MAIN_LABELS = frozenset({"eq:awareness-cell-density", "eq:awareness-iterated-carriage", "eq:awareness-reos-response", "subsec:awareness-density-reos", "subsec:awareness-octaves"})`.
- Append `"sec:m2-octaves-reos"` and `"sec:m2-single-lineage-chain"` to `POST_BASELINE_MANUAL_LABELS`, and update the 4 `00_awareness_fixtures.typ` entries in `POST_BASELINE_COMPACTED_MANUAL_*`.
- **Gate B Step 2 & Step 5 (Labeled Equations)**: Verify all 198 baseline Main equations (and 20 Manual equations) structurally against `98ddfa0`, parse the 3 `POST_BASELINE_MAIN_EQUATION_LABELS` ASTs from canonical Typst, and verify all 201 Main + 20 Manual equations structurally against generated `latex/` (`labeled_equations_verified_structurally == {"main": 201, "manual": 20}`).
- **Gate B Step 3 & Step 5 (Tokens, Clauses, Labels, 1:1 Generated LaTeX)**: Include `POST_BASELINE_MAIN_EXTENSION_UNITS` in the strict ordered-subsequence check against `98ddfa0`, prose-clause sourcing from live `latex/`, generated `latex/` label comparison (`base_main_labels | POST_BASELINE_MAIN_LABELS`), and direct 1:1 Typst-vs-generated-LaTeX token/Math-AST parity.
- **Gate C (`_verify_evaluated_and_rendered_impl`)**: Substitute generated `latex/<rel>` for `POST_BASELINE_MAIN_EXTENSION_UNITS` when computing expected Main equation numbers (`exp_main_numbered == base_main_numbered + len(POST_BASELINE_MAIN_EQUATION_LABELS) == 190`, `set(tex_main_eq_nums) == set(base_main_eq_nums) | POST_BASELINE_MAIN_EQUATION_LABELS`) and enforce `set(typ_main_map) == tex_main_labels | POST_BASELINE_MAIN_LABELS` (`460`) and `set(typ_manual_map) == tex_manual_labels | POST_BASELINE_MANUAL_LABELS` (`283`).

## Step 5 — Update Test Suite Assertions
1. `tests/test_main_manual_references.py`: Add the 6 net-new `('mainequation', ...)` imports (`eq:awareness-cell-density`, `eq:awareness-iterated-carriage`, `eq:awareness-reos-response`, `eq:exoshedding-lift`, `eq:frg-identity-two-gate`, `eq:frg-return-relation`).
2. `tests/test_typst_parity.py`: Update `labeled_equations_verified_structurally == {"main": 201, "manual": 20}`, `main_labels_verified == 460`, `manual_labels_verified == 283`, `numbered_block_equations == 190`, `manual_mainrefs_verified == 188`, `peer_pdf_links >= 188`, `all_target_page_anchors_verified == 188`.
3. `tests/qa_phase3_relational_time.py`: Update `main_registry` `entry_count` / `len(entries)` (`455 -> 460`) and Main equation count (`198 -> 201`), preserving zero bare `assert`.
4. `tests/qa_phase5_figures_and_seal.py`: Update `main_registry` `entry_count` / `len(entries)` (`455 -> 460`), preserving zero bare `assert`, zero `float`, and zero `/` operators.

## Step 6 — Full Validation & Cleanup
- Run `audit_scientific_sources.py`, `materialize_latex_baseline.py --verify-only`, `typ2tex.py --check`, `build_publication.py --check-registry`, `verify_typst_parity.py` (normal + `-O` byte-identical, all 44 runnable Gate D controls rejected), and pytest in normal & `-O` Python across all affected suites (`test_active_scientific_sources`, `test_awareness`, `test_awareness_octaves_reos`, `test_mathematical_bindings`, `test_m3_wavelet_compaction`, `test_main_manual_references`, `test_main_manual_concept_ownership`, `test_s1b_vector_figures`, `test_ci_release_builder`, `test_release_naming_hygiene`, `test_typst_parity` nodes 1–16, `qa_phase1..5`).
- Clean `_build/` before reporting so `git status --short` lists strictly the 9 `scope.write_set` files.
