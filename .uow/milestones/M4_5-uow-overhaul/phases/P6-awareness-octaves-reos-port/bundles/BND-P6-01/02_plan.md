# Execution Plan — `BND-P6-01` (Forward-Port PR #55 Awareness Octaves & REOS onto Canonical Typst Authority)

Source commit for PR #55 reference artifacts: `origin/awareness-octaves-density-reos` @ `08e02412797a538e8610209cd298231fdbfe4875` (read-only copies also materialized under `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/4d9716c0-ddc7-4283-8d2a-05194b4bbd24/scratch/pr55_ref/`).

## Step 1 — Port `manual/scripts/aod_awareness_octaves_reos.py`
- Copy from `origin/awareness-octaves-density-reos:manual/scripts/aod_awareness_octaves_reos.py` with ONLY the 2 semantic data-path updates:
  1. Line 7 docstring: `` `manual/data/m2/awareness_octave_reos_cases.jsonl`. `` → `` `manual/data/awareness/awareness_octave_reos_cases.jsonl`. ``
  2. Line 831 `main()`: `"data/m2/awareness_octave_reos_cases.jsonl"` → `"data/awareness/awareness_octave_reos_cases.jsonl"`.
- Zero floats, zero bare `assert` statements; record `NEW_SHA = sha256(manual/scripts/aod_awareness_octaves_reos.py)`.

## Step 2 — Port `manual/data/awareness/awareness_octave_reos_cases.jsonl`
- Copy all 10 JSONL rows (`M2-OCT-001`..`M2-OCT-010`) from `origin/awareness-octaves-density-reos:manual/data/m2/awareness_octave_reos_cases.jsonl`, updating ONLY `"source_sha256"` on all 10 rows from `6f47000fb8b15037f1cc37a0f518a78d7181d0ff49aa7c7b82a6a023ffd600a6` to `<NEW_SHA>`, preserving compact JSON formatting, key order, and trailing newline byte-for-byte.

## Step 3 — Port `tests/test_awareness_octaves_reos.py`
- Copy from `origin/awareness-octaves-density-reos:tests/test_awareness_octaves_reos.py` with ONLY the 3 canonical-path updates:
  1. Line 19: `manual/data/m2/awareness_octave_reos_cases.jsonl` → `manual/data/awareness/awareness_octave_reos_cases.jsonl`
  2. Line 61: `manual/sections/00_awareness_fixtures.tex` → `typst/manual/sections/00_awareness_fixtures.typ`
  3. Line 62: `manual/sections/00_awareness_fixtures.tex` → `typst/manual/sections/00_awareness_fixtures.typ`

## Step 4 — Port Main §6.6–6.7 into `typst/sections/08_awareness_learning_mindfulness.typ`
- Keep existing lines 1–196 (8,961 bytes) **100% byte-identical** as a strict prefix.
- Append `== Iterated octave carriage and top-down exposure <subsec:awareness-octaves>` (`<eq:awareness-iterated-carriage>`) and `== Finite cell densities and boundary-control response <subsec:awareness-density-reos>` (`<eq:awareness-cell-density>`, `<eq:awareness-reos-response>`) strictly after line 196 using Gate A2-clean, `typ2tex.py`-compatible Typst:
  - Use `ceil.l ... ceil.r` (NOT `ceil(...)`), `bb(Z)_(gt.eq 0)`, `R^lr((1))`/`R^lr((2))`/`R^lr((a))`/`W^lr((r + 1))`, `R^(arrow.t (r + 1))`, `op("Expose")^(arrow.b)_(upright("top"))`, `op("Expose")^(arrow.b) " acts on " brace.l ... brace.r`, `N_(Qfour)(k)`, `rho_(Qfour)(k)`, `$Qfour$`, `Delta op("bip")_t`, `rho_(upright("trans"))^(Delta J)`, `rho_(upright("trans"))^(upright("ch"))`, inline `slash`, Unicode `–`, `#aod-cite("reginald2025af,afc")`, and `<eq:...>` on the same line as closing ` $`.

## Step 5 — Port Manual Subsections into `typst/manual/sections/00_awareness_fixtures.typ`
- Keep existing lines 1–444 (including line 12 Control 9/15/16/21 preimage `"with no physical uncertainty model."`) and lines 458–519 (`<manual:m2:dec-operativity-walk>`, `<fig:manual-awareness-matched-feynman>`, `<tab:manual-awareness-dec-ledger>` live `#aod-csv-table`) 100% untouched.
- Insert `== Iterated octave carriage, rational densities and discrete REOS fixtures <sec:m2-octaves-reos>` and `=== Worked single-lineage chain and open observational boundaries <sec:m2-single-lineage-chain>` strictly between line 444 (`historical rerun rows.`) and line 446 (`#aod-provenance[...]`), referencing `#raw("manual/data/awareness/awareness_octave_reos_cases.jsonl")`, using plain ASCII spaces (zero bare `~`), escaped `\;` after `#call(...)`, Gate A2-clean uncaptioned `8.5pt` tables (`columns: (15.00fr, 10.00fr, 33.00fr, 42.00fr)` and `(8.00fr, 34.00fr, 58.00fr)`, `inset: (x: 3.5pt, y: 3.0pt)`), and `mono("00")_8 arrow.r mono("06")_8`.
- Update `#aod-provenance[...]` to include `#mainequation("main:eq:awareness-iterated-carriage")`, `#mainequation("main:eq:awareness-cell-density")`, `#mainequation("main:eq:awareness-reos-response")`, `#mainequation("main:eq:frg-return-relation")`, `#mainequation("main:eq:frg-identity-two-gate")`, `#mainequation("main:eq:shedding-excess")`, and `#mainequation("main:eq:exoshedding-lift")`.

## Step 6 — Refresh `typst/lib/main_registry.json`
- Run `SOURCE_DATE_EPOCH=0 PATH="$HOME/.local/bin:$PATH" python3 -B scripts/build_publication.py --outdir _build/pub` so `typst/lib/main_registry.json` updates to `entry_count == 460` (`+5`: 2 subsections + 3 numbered equations) and live `main_sources_sha256`.

## Step 7 — Full Validation & Hygiene
- Run all 6 validation commands from `00_bundle.toml` (including normal & `-O` `--check-data`, pytest, `--check-registry`, `typ2tex.py` dry-run into `_build/latex_p6_check`, Gate A2 check `GATE_A2_P6_01_CLEAN`), spot-check generated LaTeX output + 8,961-byte prefix + zero bare `assert`/float in runner, and remove `_build/` before reporting completion.
