# Execution Plan — `BND-P6-03` (Restore All 19 Frozen-Test Prose/Caption Assertions in 2 Manual Typst Files)

Exact 7-file `scope.write_set` (zero scope gaps; zero edits to frozen tests, `figure_inventory.json`, `main_registry.json`, or `contracts/`):
1. `typst/manual/sections/00_dec_ledger.typ`
2. `typst/manual/sections/01_rest_energy_prediction.typ`
3. `latex/manual/sections/00_dec_ledger.tex`
4. `latex/manual/sections/01_rest_energy_prediction.tex`
5. `latex/GENERATION_MANIFEST.json`
6. `typst/manifest.json`
7. `scripts/verify_typst_parity.py`

## Step 1 — Surgical Edits to `typst/manual/sections/00_dec_ledger.typ` (16 Frozen Assertions)
Preserve 100% of M4.5 upgrades (`RC-025`, `RC-026`, `RC-045`, 2-bit ternary lane codec `00`/`01`/`10`/`11`, $0_D$ vs $0_H$, live CSV table, both vector figure captions untouched) while restoring exact unwrapped lines:
- **Edit 1A (lines 24–30)**: Restore unwrapped `'AFC runs raw. The trace records the run. A$Omega$D names detected motifs.'`, `'duration-clipping'` + `'collision-support trace status'`, `'D.E.C. means Declared Edge Computation ledger'` (no `*...*` wrapping), and `'manual ledger format used to expose one declared AFC edge computation'`.
- **Edit 1B (lines 148–151)**: Keep `'Blocking is zero admissibility.'` and restore `'renormalized over branch-oriented continuations'`.
- **Edit 1C (lines 187–193)**: Restore `'prior hinge-state row $(e_3 ,0)$ attempts same-resolution dwell'`, `$op("adm")(e_3 ,0;B) = 0$`, `'not the edge slot $e_3$ itself'`, and `'may re-enter only as an admitted branch state'` alongside preserved `RC-045` / `00` / `0_D` / `11` / `0_H` / `01` / `10`.
- **Edit 1D (lines 245–307, `manual:dec-ledger:field-tunnelling` ONLY)**: Replace all 8 occurrences of `B bar.v k` with `B bar.v t` (lines 245, 248, 252, 257, 263, 266, 270, 307), and prepend unwrapped `'The tunnel contribution is the window-clipped pressure carried by the slide-compatible outgoing successor.'` at line 290 (do NOT touch `k + 1` in `manual:dec-ledger:chiral-flips`).
- **Edit 1E (lines 425–426)**: Restore unwrapped `'Fixture-comparator rows record exact $delta_3$ residuals. Boundary-route rows record boundary values and route audits.'`.
- **Edit 1F (lines 441 & 458)**: Restore `'Zero admissibility gives zero probability'` (line 441) and `'decimal shown only as a display coordinate'` (line 458).

## Step 2 — Surgical Edits to `typst/manual/sections/01_rest_energy_prediction.typ` (3 Frozen Assertions)
Preserve 100% of M4.5 upgrades (50-microslot Tau rotor, `raw 28`, live CSV table, all 6 image figure captions in `figure_inventory.json` untouched, `== A$Omega$ field-map table` heading untouched):
- **Edit 2A (line 32)**: Restore `'Rest-energy records are exact internal A$Omega$ field records (class D0) or O0 external-map comparisons, ...'` so `'Rest-energy records are exact internal'` is contiguous while keeping `D0` and `O0`.
- **Edit 2B (line 406)**: Set `<tab:manual-measured-comparison-analysis>` (`kind: table`, NOT in `figure_inventory.json`) caption to `[Measured rest-energy target records.]` (confirm zero `'formula'` inside table body and `E_{x,\mathrm{ext}}` retained).
- **Edit 2C (lines 425–426)**: Unwrap onto one single line: `'Tritrioseptyro is the $3":"3":"7_(upright("yro"))$ Higgs-support prediction candidate selected by the internal AFC trace.'`.

## Step 3 — Deterministic LaTeX Regeneration & Diff Guard
- Run `SOURCE_DATE_EPOCH=0 PATH="$HOME/.local/bin:$PATH" python3 -B scripts/typ2tex.py --root . --outdir latex` and confirm `--check` exits 0 (`status: PASS`, ONLY `00_dec_ledger.tex`, `01_rest_energy_prediction.tex`, and `GENERATION_MANIFEST.json` changed under `latex/`).

## Step 4 — Refresh 2 Digests in `typst/manifest.json`
- Update ONLY `typst_sha256` for `typst/manual/sections/00_dec_ledger.typ` and `typst/manual/sections/01_rest_energy_prediction.typ` (exact 2 lines changed).

## Step 5 — Refresh 2-File Pins in `scripts/verify_typst_parity.py` & Align `tests/qa_phase4_manual_sadar.py`
- Compute exact updated `POST_BASELINE_COMPACTED_MANUAL_INLINE_MATH`, `POST_BASELINE_COMPACTED_MANUAL_MATH_SEQ_SHA256`, and `POST_BASELINE_COMPACTED_MANUAL_QUALIFIER_COUNTS` for ONLY `typst/manual/sections/00_dec_ledger.typ` and `typst/manual/sections/01_rest_energy_prediction.typ` using `verify_typst_parity`'s own extractors (`CLI_UNCHANGED: True` for both, zero bare `assert`, zero gate logic changes).
- In `tests/qa_phase4_manual_sadar.py` (lines 491–498): replace the forbidden `B bar.v t` check with an assertion verifying `B bar.v t` appears in the frozen field-tunnelling fixture (matching SHA-256 frozen `tests/test_manual_field_tunnelling.py:25-28` and `field_tunnelling_hinge_slide_window_clip.csv` `scope_B == 'B|t'`), keeping all other §4 checks (`RC-025`/`RC-026`/`RC-045`, `RC-028`/`RC-029` absent, zero bare `assert`, zero floats).

## Step 6 — Full Validation & Cleanup
- Run `audit_scientific_sources.py`, `typ2tex.py --check`, `build_publication.py --check-registry`, all 5 frozen tests (`test_manual_dec_ledger.py`, `test_manual_field_tunnelling.py`, `test_manual_table_grammar_release_polish.py`, `test_release_naming_hygiene.py`, `test_yro_tritrioseptyro.py`), `test_main_manual_references.py`, `test_main_manual_concept_ownership.py`, `test_s1b_vector_figures.py`, `qa_phase1..5` (normal & `-O`), and `verify_typst_parity.py --skip-negative-controls` (normal & `-O` + `cmp`).
- Remove `_build/`, `.pytest_cache/`, `__pycache__/` and verify `git status --short` lists strictly the 8 `scope.write_set` files.

## Addendum — `02_hydrogen_facing_shell_tests.typ` (Masked Loop Item #2 in `test_release_naming_hygiene.py:355`)
- Line 25: restore exact phrase `Hydrogen shell tests instantiate D0 exact shell-ratio fixtures` while keeping `RC-031`, `RC-039`, `D0`, and `O0` intact; regenerate `latex/manual/sections/02_hydrogen_facing_shell_tests.tex`; refresh its 1 `typst_sha256` entry in `typst/manifest.json` and any `POST_BASELINE_COMPACTED_MANUAL_*` pin in `scripts/verify_typst_parity.py` (10 files total in `scope.write_set`).
