# Build and release

This source tree is version-neutral. Release artifact filenames are stable (`main.pdf`, `manual.pdf`, `dec.pdf`, `source.zip`, `bundle.zip`, `tests.txt`). The source archive is flat: unzipping `source.zip` into a repository checkout writes files directly into that checkout so Zenodo latest-file links keep working across revisions. The release version is read from `CANONICAL_VERSION.txt` and recorded in metadata and manifests.

## Dependencies and source preparation

Main and Manual I support Typst **>= 0.13.1**. We check reproducibility on **0.13.1** and forward compatibility on **0.15.1**. Use the same compiler binary, fonts (Latin Modern and DejaVu Serif) and creation timestamp for byte-identical repeats within each version. With the committed Main registry, run both commands from the repository root.

```bash
typst compile --root . --creation-timestamp 0 typst/main.typ main.pdf
typst compile --root . --creation-timestamp 0 typst/manual/main.typ manual.pdf
```

After editing Main, run `python3 scripts/build_typst.py` with 0.15.1 to regenerate the cross-reference registry before verifying it with `--check-registry`.

The default local and CI publication build is pure **Typst → PDF** and requires no TeXLive installation. Install pinned **Typst 0.15.1** (with Latin Modern fonts), `poppler-utils`, Python 3, and the test dependencies. On Ubuntu, the default build workflow uses:

```bash
sudo apt-get install fonts-lmodern poppler-utils python3 python3-pip python3-venv
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-ci.txt pytest pandas matplotlib pypdf
```

Only the optional LaTeX compatibility compilation (`--with-latex`) and historical `98ddfa0` baseline parity verification require TeXLive (`sudo apt-get install latexmk texlive-xetex texlive-bibtex-extra texlive-latex-extra`).

Extract `source.zip` into a new empty directory. Git, credentials, and external project records are not required to run the publications, scientific checks or fallback release packaging. Keep `contracts/scientific/`, `tests/`, `typst/`, `archive/latex_baseline_98ddfa0/`, `dec/`, and datasets with the manuscripts (`latex/` is optional compatibility output and is not required for default canonical Typst builds or scientific checks). Current contracts state mathematical obligations and are checked against independent integrity bindings.

## Publication build (Typst primary + optional manual LaTeX export)

Editable manuscript sources live under `typst/` (`typst/main.typ`, `typst/sections/`, `typst/appendices/`, `typst/manual/`, and shared native diagrams under `typst/lib/diagrams/`). The optional generated LaTeX compatibility tree lives under `latex/` and is produced deterministically from `typst/` by `scripts/typ2tex.py` only when explicitly requested (do not hand-edit files under `latex/`). The immutable historical scientific LaTeX baseline (`98ddfa0ebb38`) is preserved under `archive/latex_baseline_98ddfa0/` with `BASELINE_MANIFEST.json`.

Default local build (pure Typst → PDF, matching `.github/workflows/build.yml`; no TeXLive, no `typ2tex`, and no generated `latex/` required):

```bash
# Build canonical Typst primary PDFs (_build/pub/main.pdf, _build/pub/manual.pdf) and self-hosted dec manual (dec.pdf):
python3 scripts/build_publication.py --outdir _build/pub --check-registry
cp _build/pub/main.pdf main.pdf
cp _build/pub/manual.pdf manual.pdf
typst compile --root . --creation-timestamp 0 dec/docs/manual/main.typ dec.pdf

# Audit canonical Typst authority and scientific contracts (without requiring latex/):
python3 scripts/audit_scientific_sources.py .
set -o pipefail
python3 -m pytest -q --durations=30 | tee tests.txt
python3 scripts/build_release_bundle.py --outdir dist --main main.pdf --manual manual.pdf --dec dec.pdf --tests tests.txt
```

Optional LaTeX export, compatibility tests, and XeLaTeX build (explicit manual opt-in; requires TeXLive; in CI, run only on demand via `.github/workflows/latex.yml` using `workflow_dispatch`):

```bash
# Check committed latex/ freshness (omit --check-latex to regenerate latex/)
# and compile XeLaTeX compatibility PDFs (dist_latex/latex/main.pdf, dist_latex/latex/manual.pdf):
python3 scripts/build_publication.py --outdir dist_latex --check-registry --with-latex --check-latex
python3 scripts/audit_scientific_sources.py . --check-generated-latex --build-root latex
python3 -m pytest -q -m latex_export --durations=30

# Regenerate or verify generated LaTeX and exported vector diagrams directly:
python3 scripts/export_typst_figures.py --root . --outdir latex/manual/figures/generated
python3 scripts/typ2tex.py --root . --outdir latex --check
```

The generated release files use stable names; source-internal paths also remain version-neutral.

Always build Main before Manual in both representations:

- **Canonical Typst (`dist/main.pdf`, `dist/manual.pdf`, `dist/dec.pdf`):** `scripts/build_typst.py` compiles deterministic PDFs (`--creation-timestamp`, honoring `SOURCE_DATE_EPOCH` and defaulting to `0`), exports `typst/lib/main_registry.json` with `main_sources_sha256` and `main_pdf_filename: "main.pdf"`, and passes `--input expected_main_digest=...` and `--input expected_main_pdf_filename=main.pdf` when compiling `typst/manual/main.typ`. `dec/docs/manual/main.typ` imports the same live `/typst/lib/aod_schema.typ` and `/typst/lib/main_registry.json` to emit `dec.pdf`. Stale registries, companion filename mismatches, unknown labels, and wrong reference types fail closed.
- **Optional generated LaTeX (`dist_latex/latex/main.pdf`, `dist_latex/latex/manual.pdf`):** `latex/manual/preamble.tex` imports generated Main's published equation, section, appendix and table numbers from `../main.aux`, using `../main.fls` to reject missing or stale Main inputs, and targets sibling `main.pdf`. Copy `latex/manual/main.pdf` to `dist_latex/latex/manual.pdf` alongside `dist_latex/latex/main.pdf` so sibling links resolve within the generated pair.
- **Native diagrams (`latex/manual/figures/generated/*.pdf`):** `scripts/export_typst_figures.py` compiles the shared native diagrams and vector figures under `typst/lib/` into tightly bounded 1-page vector PDFs (zero raster XObjects, extractable text; optional `--format png --ppi 300|600` fallback) when exporting optional LaTeX compatibility trees, while captions and labels remain real LaTeX. Existing PNG/JPEG rasters are staged unchanged without resampling.

Before packaging publication artifacts, `.github/workflows/build.yml` runs parallel jobs for canonical Typst publication + `scripts/audit_scientific_sources.py .`, the self-hosted `dec` compiler & canonical reference engine (`dec/bootstrap.sh` 3-stage fixed point `stage2 == stage3`, `dec-engine --verify-all --verify-vectors --check-zero-float`, `dec_manual_verify`, and deterministic zero-raster `dec.pdf` verification), and the canonical `pytest` suite (`@pytest.mark.latex_export` tests are deselected by default and run only when explicitly requested via `--with-latex` or `-m latex_export`). The release tests artifact is `tests.txt`, produced by the canonical pytest suite.

## Optional parity verification against the preserved 98ddfa0 baseline

Historical `98ddfa0` cross-format baseline parity verification is strictly optional and triggered manually in CI via `.github/workflows/latex.yml` (`workflow_dispatch` with `run_baseline_parity=true`). It is not an ordinary default publication gate. Locally, materialize the immutable historical baseline without Git (requires TeXLive) and verify both canonical Typst and generated LaTeX outputs in normal and optimized Python (or pass `--canonical-only` to verify canonical Typst alone without `latex/` or `typ2tex`):

```bash
python3 scripts/materialize_latex_baseline.py --root . --outdir /tmp/aod_baseline_98ddfa0
(cd /tmp/aod_baseline_98ddfa0 && latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex)
(cd /tmp/aod_baseline_98ddfa0 && latexmk -cd -xelatex -interaction=nonstopmode -halt-on-error manual/main.tex)
cp /tmp/aod_baseline_98ddfa0/manual/main.pdf /tmp/aod_baseline_98ddfa0/manual.pdf
python3 scripts/verify_typst_parity.py --outdir _build/typst_parity \
  --baseline-root /tmp/aod_baseline_98ddfa0 \
  --baseline-main-pdf /tmp/aod_baseline_98ddfa0/main.pdf \
  --baseline-manual-pdf /tmp/aod_baseline_98ddfa0/manual.pdf \
  --generated-latex-main-pdf dist_latex/latex/main.pdf \
  --generated-latex-manual-pdf dist_latex/latex/manual.pdf
python3 -O scripts/verify_typst_parity.py --outdir _build/typst_parity_opt \
  --baseline-root /tmp/aod_baseline_98ddfa0 \
  --baseline-main-pdf /tmp/aod_baseline_98ddfa0/main.pdf \
  --baseline-manual-pdf /tmp/aod_baseline_98ddfa0/manual.pdf \
  --generated-latex-main-pdf dist_latex/latex/main.pdf \
  --generated-latex-manual-pdf dist_latex/latex/manual.pdf
cmp _build/typst_parity/parity_report.json _build/typst_parity_opt/parity_report.json
```

`scripts/verify_typst_parity.py` checks:
- **Gate A** — all 211 historical baseline entries match `archive/latex_baseline_98ddfa0/BASELINE_MANIFEST.json`.
- **Gate A2** — evaluation policy over all Typst units, template/driver digest pins, shared diagram components, and mode-aware content allowlist.
- **Gate B** — ordered source parity (prose, punctuation, literal commands, full math AST, all four shared flowcharts, seven immutable tables, and raster bindings) for canonical `typst/` and (unless `--canonical-only` is passed) generated `latex/`.
- **Gate C** — rendered PDF verification (labels, equation numbers/tags, peer links, external URIs, citations, bibliography, source prose clauses, insertion detection, symbol glyph parity, decimals, and opaque black text-paint scan) for canonical Typst PDFs and (when supplied) historical baseline / generated LaTeX compatibility PDFs.
- **Gate D** — negative controls (including wrong peer filename `wrong_main.pdf`, stale registry, flowchart mutation/bounds, and—when not `--canonical-only`—`typ2tex` provenance/propagation checks).

**CI policy:** Default automatic CI (`.github/workflows/build.yml`) validates canonical Typst publications, scientific contracts, native figures, the self-hosted `dec` compiler and canonical reference engine (`dec/`), canonical pytest, and release packaging without requiring generated `latex/` outputs, `typ2tex`, or TeXLive. Optional LaTeX generation, freshness checks, `-m latex_export` tests, XeLaTeX compilation, and historical baseline parity run exclusively when manually dispatched via `.github/workflows/latex.yml` (`workflow_dispatch`, which becomes executable on GitHub Actions once `.github/workflows/latex.yml` lands on `main`).

## Artifact order

For Zenodo or other repositories with a default preview/display file, use the main note PDF as the primary artifact and upload/place it first:

```text
main.pdf
```

The manual PDF, self-hosted `dec` manual PDF (`dec.pdf`), source ZIP, bundle ZIP, tests, patch summary, and SHA-256 manifests accompany the main PDF. The bundle itself uses stable internal filenames and preserves `main.pdf` as the first member.


## Root `.zenodo.json` policy

`.zenodo.json` is committed at the repository root because GitHub-Zenodo synchronization reads metadata from the repository root when a GitHub release is published. The release builder validates this root file and includes it in `source.zip` for archival reproducibility; it does not generate `.zenodo.json` as the only authoritative copy.

Keep the visible Zenodo files version-neutral: `main.pdf`, `manual.pdf`, `dec.pdf`, `source.zip`, `bundle.zip`, `tests.txt`, `patch_summary.txt`, `BUNDLE_CONTENTS_SHA256.txt`, and `SHA256.txt`.

## Zenodo reference synchronization

Zenodo metadata references are generated from `refs.bib` and `manual/refs.bib`.
Check synchronization before building release artifacts:

```bash
python3 scripts/sync_zenodo_references.py --check
```

To refresh `.zenodo.json` after editing bibliography files, run:

```bash
python3 scripts/sync_zenodo_references.py
```

## Reproducibility checks (Self-Hosted `dec` Reference Engine)

`dec/` contains the pure self-hosted `dec` compiler (`dec/src/dec.dec`), eleven pure-`num` standard library modules (`dec/stdlib/*.dec`), and the sole canonical executable reference engine (`dec/engine/*.dec`), with zero Rust and zero active Python inside `dec/` or `manual/` (outside preserved read-only historical baseline archives under `manual/data/{historical_metrology,temporal_anchor/source}/`). Bootstrap `dec` from the external Stage-0 seed pinned in `dec/BOOTSTRAP_SEED.json` (`rpoyau/aod-dec`), proving the self-hosted fixed point `SHA256(stage2) == SHA256(stage3)`, then verify all `18` Manual I sectors (`163` data/trace files) and all `60` golden vectors (`RC-001..RC-052` and `SD-001..SD-008`):

```bash
./dec/bootstrap.sh /path/to/dec-seed-linux-x86_64 _build/bin/dec
_build/bin/dec build dec/engine/cli.dec -o _build/bin/dec-engine
_build/bin/dec-engine --sector native_closure_wave --check-zero-float
_build/bin/dec-engine --sector awareness --check-zero-float
_build/bin/dec-engine --sector cell_measures --check-zero-float
_build/bin/dec-engine --sector mapping_error --check-zero-float
_build/bin/dec-engine --sector temporal_observation --check-zero-float
_build/bin/dec-engine --sector temporal_anchor --check-zero-float
_build/bin/dec-engine --sector temporal_metrology --check-zero-float
_build/bin/dec-engine --verify-all --verify-vectors --check-zero-float --report _build/dec/engine_report.json
_build/bin/dec run dec/tools/dec_manual_verify.dec -- _build/bin/dec _build/dec/mv_work
python3 scripts/sync_zenodo_references.py --check
```

Generated fixture results are run reports. They are validated against the unchanged runner and canonical inputs; they are not scientific specifications. The registered current scientific contracts remain in `contracts/scientific/`.

The source packager uses the complete tracked source in a Git checkout and the documented source surfaces in an unpacked archive. Both paths include `dec/`, the tests, and the scientific contracts, preserve executable file modes, and omit generated build products and temporary output. Place detached logs and release bundles outside the source tree when comparing independent builds.

The mapping report includes authenticated original MAP-21/22 finite laws.
Its exact probe, historical scientific dependencies and expected output are
retained as a pinned scientific subset. Anchor replay uses original scientific
sources and histories through a separately bound admission adapter, preserving
the numerical diagnostics and four population/exposure cases. Source releases
include these subsets; detached task archives are not execution dependencies.

The complete original archives remain separately auditable when supplied
explicitly from project history:

```bash
python3 scripts/audit_historical_archive.py metrology /path/to/original_replay_r01.zip
python3 scripts/audit_historical_archive.py anchor /path/to/original_anchor_r02.zip
```

The second command executes the unmodified historical audit and compares all
five original outputs. This archival operation is distinct from normal
scientific replay and is not required by the scientific source release.

Temporal predictions use `ObservationContext`; evaluation requires the independent
`original_context`. The active temporal report is schema 3, governed by
`contracts/scientific/TEMPORAL_OBSERVATION.json`. Generic map and error-budget
contracts remain version 2. Recreate callers from their original complete histories
and preparation; a scalar-count record cannot be migrated into native admission.

The additive metrology companion uses `contracts/scientific/TEMPORAL_METROLOGY.json`
and frozen profiles in `manual/data/temporal_metrology/`. Phase fixtures,
historical input reductions and source-reported uncertainties retain distinct
evidence classes; their replay is not a physical frequency or lifetime
prediction. Downstream consumers pinned to an earlier producer identity require
an explicit source rebind before their strict integration command can accept
this candidate.
