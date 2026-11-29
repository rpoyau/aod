# BND-P7-01 Execution Plan (`02_plan.md`)

**Bundle:** `BND-P7-01` (`P7-pr56-review-remediation` / `M4_5-uow-overhaul`)  
**Objective:** Remediate PR #56 review blockers B1–B5 and moderates #1–#3 across 14 source files, refresh `contracts/scientific/CANONICAL_BINDINGS.json` for the 2 regenerated CSVs, regenerate `latex/` (`FIGURE_MANIFEST.json`, `GENERATION_MANIFEST.json`), refresh `typst/` manifests/registries/inventories, and update affected compacted-Manual pins in `scripts/verify_typst_parity.py` while keeping exact label/reference counts (`460` Main / `283` Manual / `201` Main numbered equations / `188` Manual→Main refs) and byte-identical 8,961-byte prefix in Main §6.

---

## 1. Exact Line-Anchored Source Edits (14 Source Files)

### A. Python & Rust Engines (3 files)
1. **`manual/engine/sectors/boundary_sadar.py`**:
   - Lines 778–783 (Blocker B1): Set `open_duon_pair = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_HINGE)` and require `seated_duad_pair.has_hinge and open_duon_pair.has_hinge and seated_duad_pair.lo_lane == TRIT_ALPHA and open_duon_pair.lo_lane == TRIT_DWELL and seated_duad_pair.net_charge == 1 and open_duon_pair.net_charge == 0`.
   - Line 1328 (Moderate #1a): Change `route, chi_lbl, note = "hinge", "0_H_seated", "structural_hinge"` -> `route, chi_lbl, note = "dwell", "0_D_optional", "optional_dwell_before_block"`.
2. **`crates/aod-core/src/sadar_sim.rs`**:
   - Lines 991–997 (Blocker B1): Mirror exact `open_duon_pair = ChiralPair4::from_lanes(TRIT_DWELL, TRIT_HINGE)?` and assert both `has_hinge()`, `lo_lane()` (`TRIT_ALPHA` vs `TRIT_DWELL`), and `net_charge()` (`1` vs `0`).
3. **`manual/engine/sectors/manual_dec_examples.py`**:
   - Line 463 (Blocker B4): Change Cut 33 (`matched_boundary_p1`) `"current_J": "1/1 vs 0/1"` -> `"current_J": "0/1 vs 0/1"`.

### B. Engine-Generated CSVs (2 files)
4. **`manual/data/boundary_sadar/awareness_operativity_dec_walk.csv`**: Regenerate byte-identically from `build_boundary_sadar_tables(Path("."))` (line 5 changes `1/1 vs 0/1` -> `0/1 vs 0/1`).
5. **`manual/data/boundary_sadar/dec_chiral_flip_continuous_walk.csv`**: Regenerate byte-identically from `build_boundary_sadar_tables(Path("."))` (line 4 changes `hinge,0_H_seated,structural_hinge` -> `dwell,0_D_optional,optional_dwell_before_block`).

### C. Canonical Typst Vector Figures (3 files)
6. **`typst/lib/figures/manual/awareness_matched_operativity_feynman.typ`** (Blocker B4, lines 85–87): Update `$t = 34 > k = 24$` -> `$k' = 34 > k = 24$` and `$op("Op")_e^(O, H)(S_(24)) = 1$` -> `$op("Op")_e^(O, H)(S_(33)) = 1$`.
7. **`typst/lib/figures/manual/dec_hinge_slide_chiral_vertex.typ`** (Moderate #1b, lines 33, 91, 106–108): Align exterior chiral flip to cut 2 (`B_flip|2`) and Disoma Stokes check to cut 3 (`B_disoma|3`), preserving all `test_s1b_vector_figures.py` tokens and clean box fit.
8. **`typst/lib/figures/manual/registry_engine_coverage_atlas.typ`** (Moderate #1g, lines 33–38): Fix `$18$ verified sectors` -> `$17$ verified sectors \ $18$ manual/data/ subdirs` at `6.4pt`.

### D. Canonical Typst Manuscript Sections (6 files)
9. **`typst/sections/08_awareness_learning_mindfulness.typ`** (Blockers B2, B3, B5 — **strictly after byte 8,961 / line 196**):
   - Preserve bytes `0..8961` (`SHA-256 = 5e9ea82291bf2c60e4aef0e7078bad010d4eb51334ff7bedeca283697f9c51e9`) byte-for-byte.
   - In `subsec:awareness-octaves` (lines 203–248): Replace `#eqref("eq:link-closure-ladder")` -> `#eqref("eq:higher-scope-fusion")`; declare base case `R^(arrow.t (0)) := R^(upright("inner"))`, `cal(I)_(upright("inner"))`, `r_c`, `cal(V)_k != emptyset` guard on `r_max(cal(V)_k)`, and bind `X_(upright("shedding"))(k) := X_(upright("shedding"))(partial F_k , omega_k)` to `#eqref("eq:shedding-excess")`. Use `:=` (never `colon.eq`).
   - In `subsec:awareness-density-reos` (lines 252–329): Preserve `$N_(Qfour)(k) = ceil.l N_(upright("cell"))(k) slash 16 ceil.r$`; replace boundary-control `R^(1)/R^(2)/R^(a)` with `kappa^lr((1))`, `kappa^lr((1))_(B_0)`, `kappa^lr((2)) = bar.v omega bar.v`, `kappa^lr((a))_1, kappa^lr((a))_2 in bb(Q)` with `kappa^lr((a))_2 - kappa^lr((a))_1 in bb(Q) without brace.l 0 brace.r`; replace `tau_t` with `u_t^(upright("ch")) = sum_(j in cal(A)_t) bar.v c_(t,j) bar.v` declaring `cal(A)_t := cal(A)_t^(O, H)` from `#eqref("eq:awareness-operative-set")`; declare `Delta op("bip")_(i,t)`, `delta_t, c_(t,j) in bb(Q)`, `X_t in bb(Q)_(gt.eq 0)`; move passive observation declaration into Setup; prove rationality in Derivation via exact `bb(Q)`-field closure; remove `"retained bytes"`, `"external world state"`, `"closed-loop sensory return"`, `"open-loop recorded playback trace"` in favor of mathematical state `S_k^(+)`, committed trace `Gamma`, and common-prefix identical-vs-perturbed return records under `#eqref("eq:awareness-active")`.
10. **`typst/manual/sections/01_rest_energy_prediction.typ`** (Blocker B1 + Moderate): Line 199 `"eight non-null"` -> `"seven non-null"` (+ open/null lineage `0` on line 205); line 294 replace `"structural 0_H absent"` with mandatory `0_H` preserved in both `E_2^(+-)` (seated polar lane `alpha` with `0_H`) and `E_2^0` (unseated dwell lane `0_D` with `0_H`).
11. **`typst/manual/sections/00_dec_ledger.typ`** (Moderate #1c): Locally declare discrete cut-frame index `t in bb(Z)_(>=0)` before `B bar.v t` on line 246 (preserving all 6 frozen assertions verbatim!); rename line 346 heading `Continuous Q_4` -> `Multi-cut Q_4` keeping `<manual:dec-ledger:chiral-flips>`.
12. **`typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ`** (Moderate #1d, lines 280–282): Declare unnormalized DFT sum `N hat(x) = (0, 2, 0, 2)` alongside `1/N`-normalized `hat(x) = (0, 1/2, 0, 1/2)` at `N = 4` (zero added `#mainequation`).
13. **`typst/manual/sections/00_awareness_fixtures.typ`** (Moderate #1e): Align control subscripts (`kappa^lr((1))`, `kappa^lr((2))`, fixing `lambda_bip` -> `lambda_(kappa^lr((2)))(rho_(upright("bip")))`); explicitly state in `sec:m2-single-lineage-chain` that `AOD-Net`'s `kernel/sadar_chain_trace.dec` (`de1a7f35...`) is a carried external-repo provenance record not replayed locally by `aod_awareness_octaves_reos.py --check-data`; preserve Control 9/15/16/21 preimage and all 283 Manual labels & 188 MainRefs.
14. **`typst/manual/sections/00_scope.typ`** (Moderate #1f, lines 305–320): Align App. A (`B_split`) & App. C (`B_lattice -> B_(Delta x) -> B_(Q mod 5) -> B_(delta_3) -> B_ext`) five-boundary stacks and chapter vectors with §15.

---

## 2. Deterministic Regeneration, Seal & Validation Sequence

1. Apply the 12 code/Typst edits and regenerate the 2 CSVs from `build_boundary_sadar_tables(Path("."))`.
2. Refresh ONLY the 2 CSV SHA-256 entries in `contracts/scientific/CANONICAL_BINDINGS.json` (`frozen_sha256`) and mirror them + `CANONICAL_BINDINGS.json`'s `new_sha256` in `typst/representation_change_ledger.json`.
3. Run `SOURCE_DATE_EPOCH=0 PATH="$HOME/.local/bin:$PATH" python3 -B scripts/typ2tex.py --root . --outdir latex` (confirm ONLY the 6 `.tex`, 3 figure PDFs, `FIGURE_MANIFEST.json`, and `GENERATION_MANIFEST.json` change).
4. Run `PATH="$HOME/.local/bin:$PATH" python3 -B scripts/build_publication.py --outdir _build/pub && rm -rf _build/pub` to refresh `typst/lib/main_registry.json` (`460` entries, `201` equations).
5. Refresh the 3 figure entries (+ 2 CSV `data_sources` hashes) in `typst/figure_inventory.json`, and refresh the 6 section hashes + 3 figure hashes + `figure_inventory_sha256` in `typst/manifest.json`.
6. Refresh ONLY the 4 modified compacted-Manual entries (`00_awareness_fixtures.typ`, `00_dec_ledger.typ`, `00_native_closure_wave_temporal_fixtures.typ`, `01_rest_energy_prediction.typ`) in `scripts/verify_typst_parity.py` (zero bare `assert`, zero floats, zero weakened gates).
7. Execute all 7 commands in `BND-P7-01/00_bundle.toml` `[validation].commands` and verify zero leftover `_build/` or cache files.
