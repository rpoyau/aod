from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_workflow_writes_tests_artifact_before_release_builder():
    workflow = (ROOT / ".github" / "workflows" / "build.yml").read_text()
    assert "pytest -q --durations=30 --junitxml=_build/pytest_junit.xml | tee tests.txt" in workflow
    assert "audit_pack" not in workflow
    assert "verifier.log" not in workflow
    assert "scripts/build_publication.py --outdir _build/pub --check-registry" in workflow
    assert "./dec/bootstrap.sh /tmp/dec-seed-linux-x86_64 _build/bin/dec" in workflow
    assert "_build/bin/dec build dec/engine/cli.dec -o _build/bin/dec-engine" in workflow
    assert "--verify-all --verify-vectors --check-zero-float" in workflow
    assert "dec/tools/dec_manual_verify.dec" in workflow
    assert "dec/tools/dec_audit_pdf.dec" in workflow
    assert "cancel-in-progress: ${{ github.event_name == 'pull_request' }}" in workflow
    for forbidden in (
        "--with-latex",
        "--check-latex",
        "--check-generated-latex",
        "--build-root latex",
        "latexmk",
        "texlive-",
        "typ2tex",
        "export_typst_figures",
        "dist/latex",
        "manual.engine",
        "crates/aod-core",
    ):
        assert forbidden not in workflow
    assert "scripts/build_release_bundle.py --outdir dist --tests tests.txt --main main.pdf --manual manual.pdf --dec dec.pdf" in workflow


def test_executed_science_gate_precedes_release_packaging():
    workflow = (ROOT / ".github/workflows/build.yml").read_text()
    gate = "python3 scripts/audit_scientific_sources.py ."
    assert "--build-root latex" not in workflow
    assert "--check-generated-latex" not in workflow
    assert workflow.index("cp _build/pub/manual.pdf manual.pdf") < workflow.index(gate)
    assert workflow.index(gate) < workflow.index("package-release:")
    pkg_block = workflow.split("package-release:", 1)[1]
    for dep in ("publication-and-audit", "dec-reference-engine", "test-suite"):
        assert f"- {dep}" in pkg_block
    assert workflow.index("package-release:") < workflow.index("scripts/build_release_bundle.py --outdir")


def test_optional_latex_workflow_is_manual_dispatch_only():
    import re
    latex_workflow_path = ROOT / ".github" / "workflows" / "latex.yml"
    typst_workflow_path = ROOT / ".github" / "workflows" / "typst.yml"
    assert latex_workflow_path.is_file()
    assert not typst_workflow_path.exists()
    workflow = latex_workflow_path.read_text(encoding="utf-8")
    lines = workflow.splitlines()
    on_idx = None
    inline_on = ""
    for idx, raw in enumerate(lines):
        stripped = raw.split("#", 1)[0].rstrip()
        if not stripped:
            continue
        match = re.match(r"^on\s*:(.*)$", stripped)
        if match:
            on_idx = idx
            inline_on = match.group(1).strip()
            break
    assert on_idx is not None, "missing top-level on: block in latex.yml"
    if inline_on:
        tokens = [tok.strip(" []'\"") for tok in inline_on.split(",") if tok.strip(" []'\"")]
        assert tokens == ["workflow_dispatch"]
    else:
        block_lines = []
        for raw in lines[on_idx + 1:]:
            code = raw.split("#", 1)[0].rstrip()
            if not code.strip():
                continue
            if not raw[0].isspace():
                break
            block_lines.append(code)
        assert block_lines, "empty on: block in latex.yml"
        trigger_indent = min(len(line) - len(line.lstrip(" ")) for line in block_lines)
        triggers = []
        for line in block_lines:
            indent = len(line) - len(line.lstrip(" "))
            if indent == trigger_indent:
                m = re.match(r"^([A-Za-z0-9_-]+)\s*:", line.lstrip(" "))
                assert m is not None, f"unrecognized trigger line: {line!r}"
                triggers.append(m.group(1))
        assert triggers == ["workflow_dispatch"]
    assert "workflow_dispatch:" in workflow
    assert not re.search(r"^\s{0,2}(?:push|pull_request)\s*:", workflow, re.M)
    assert "--with-latex" in workflow
    assert "--check-latex" in workflow
    assert "--check-generated-latex" in workflow
    assert "-m latex_export" in workflow
    assert "--build-root latex" in workflow
    assert "verify_typst_parity.py" in workflow


def test_release_builder_requires_tests_txt_artifact():
    script = (ROOT / "scripts" / "build_release_bundle.py").read_text()
    assert "def resolve_required_artifact" not in script
    assert "verifier.log" not in script
    assert "audit_pack" not in script
    assert "tests_txt = (ROOT / args.tests).resolve()" in script
    assert "required artifact missing" in script


def test_ci_build_file_names_are_version_free():
    assert (ROOT / ".github" / "workflows" / "build.yml").exists()
    assert (ROOT / "scripts" / "build_release_bundle.py").exists()
    assert not any("v39" in p.name for p in (ROOT / "scripts").glob("*.py"))


# This expected inventory is a reader-facing source contract maintained here,
# independently of the release builder's Git command, allowlist and exclusions.
# It works in both the checkout and the published source archive.
SOURCE_ROOT_FILES = {
    ".zenodo.json", ".zenodo_doi", "BUILD.md", "CHANGELOG.md",
    "CANONICAL_VERSION.txt", "LICENSE", "README.md",
    "cycle_shedding_summary.tex", "refs.bib", "requirements-ci.txt",
    "wavelet_shedding_simulation.csv", "wavelet_shedding_summary.tex",
}
SOURCE_DIRECTORY_TYPES = {
    ".github": {".yml", ".yaml"},
    "archive": {".tex", ".json"},
    "cicode": {".ci", ".json", ".md"},
    "contracts": {".json", ".md", ".csv"},
    "dec": {".bib", ".dec", ".expect_error", ".json", ".jsonl", ".md", ".sh", ".stdout", ".typ"},
    "figures_jpg": {".png", ".jpg"},
    "latex": {".tex", ".bib", ".png", ".jpg", ".json"},
    "manual": {".tex", ".bib", ".ci", ".csv", ".dat", ".dec", ".jsonl", ".png", ".jpg", ".md", ".stdout"},
    "markov": {".py", ".md", ".rs", ".toml", ".lock"},
    "scripts": {".py"},
    "tests": {".py"},
    "typst": {".typ", ".json"},
}
GENERATED_FIGURE_MANIFEST_DIRS = (
    "latex/figures/generated",
    "latex/manual/figures/generated",
)


def declared_generated_figure_pdfs(root):
    import json
    if not (root / "latex").is_dir():
        return ()
    pdfs = []
    for rel_dir in GENERATED_FIGURE_MANIFEST_DIRS:
        mf = root / rel_dir / "FIGURE_MANIFEST.json"
        if mf.is_file():
            data = json.loads(mf.read_text(encoding="utf-8"))
            assert data.get("schema") == "aod.typst.figure-export.v1"
            for item in data.get("figures", []):
                out_name = item["output_filename"]
                assert out_name.endswith(".pdf") and "/" not in out_name
                pdfs.append(f"{rel_dir}/{out_name}")
    assert len(pdfs) >= 4
    return tuple(pdfs)


def expected_source_inventory(root):
    import hashlib
    import json
    paths = {root / name for name in SOURCE_ROOT_FILES}
    paths.update(root / name for name in declared_generated_figure_pdfs(root))
    # Published scientific records are explicitly selected; task archives are absent.
    paths.update(root / 'manual/data' / name for name in (
        'cell_measures/cells_geometry.json', 'mapping_error/mapping_error.json',
        'temporal_observation/temporal.json', 'experimental_comparison/experimental_input_comparison.json',
        'historical_metrology/source_bindings.json', 'temporal_anchor/source_members.json',
        'temporal_anchor/inputs.json', 'temporal_anchor/report.json',
        'temporal_anchor/cases/baseline.json.gz', 'temporal_anchor/cases/second_support_pair.json.gz',
        'temporal_anchor/cases/compared_population.json.gz', 'temporal_anchor/cases/reference_exposure.json.gz',
        'markov/setups/r05_q4_3d_cubic.json'))
    historical = root / 'manual/data/historical_metrology'
    paths.update(historical / name for name in json.loads((historical / 'source_bindings.json').read_text())['files'])
    anchor = root / 'manual/data/temporal_anchor'
    paths.update(anchor / 'source' / name for name in json.loads((anchor / 'source_members.json').read_text())['members'])
    paths.update(root / 'manual/data/temporal_metrology' / name for name in (
        'report.json', 'exact_fixtures.json', 'hydrogen/protocol.json',
        'hydrogen/reported_uncertainty.json', 'cesium/protocol.json',
        'hydrogen/source/hellwig1970.pdf', 'hydrogen/source/source_receipt.json',
        'cesium/source/heavner2014.pdf', 'cesium/source/source_receipt.json'))
    for name, suffixes in SOURCE_DIRECTORY_TYPES.items():
        if name in {"latex", "cicode"} and not (root / name).is_dir():
            continue
        for path in (root / name).rglob("*"):
            rel = path.relative_to(root / name)
            if any(part.startswith(".") or part in {"__pycache__", "build", "dist", "release", "_build", "_render", "_renders", "node_modules", "target"}
                   for part in rel.parts[:-1]):
                continue
            if path.is_file() and path.suffix in suffixes:
                paths.add(path)
    assert any(path.parts[-3:-1] == ("contracts", "scientific") for path in paths), "scientific contracts are required"
    return {path.relative_to(root).as_posix():
            (hashlib.sha256(path.read_bytes()).hexdigest(), path.stat().st_mode & 0o777)
            for path in paths}


def release_builder():
    import importlib.util
    spec = importlib.util.spec_from_file_location("release_builder", ROOT / "scripts/build_release_bundle.py")
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    return builder


def archive_inventory(path):
    import hashlib
    import zipfile
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
        members = archive.infolist()
        names = [item.filename for item in members]
        assert len(names) == len(set(names))
        assert all(not Path(name).is_absolute() and ".." not in Path(name).parts for name in names)
        return {item.filename: (hashlib.sha256(archive.read(item)).hexdigest(),
                                (item.external_attr >> 16) & 0o777)
                for item in members if not item.is_dir()}


def test_source_archive_exactly_preserves_detached_candidate(tmp_path):
    builder = release_builder()
    source = builder.build_source_tree(tmp_path)
    archive = tmp_path / "source.zip"
    builder.zip_dir(source, archive)
    wanted = expected_source_inventory(ROOT)
    actual = archive_inventory(archive)
    assert actual == wanted
    required_members = [
        ".zenodo_doi", "requirements-ci.txt", "wavelet_shedding_simulation.csv",
        "wavelet_shedding_summary.tex", "CHANGELOG.md",
        "typst/main.typ", "typst/manual/main.typ", "typst/lib/aod_schema.typ",
        "typst/lib/aod_plots.typ", "typst/figure_inventory.json",
        "typst/lib/main_registry.json", "typst/manifest.json",
        "archive/latex_baseline_98ddfa0/BASELINE_MANIFEST.json",
        "dec/BOOTSTRAP_SEED.json", "dec/bootstrap.sh",
        "dec/src/dec.dec", "dec/engine/cli.dec", "dec/engine/sectors.dec",
        "dec/vectors/rational_core.jsonl", "dec/vectors/symbolic_and_display.jsonl",
    ]
    if (ROOT / "latex").is_dir():
        required_members.extend([
            "latex/main.tex", "latex/manual/main.tex", "latex/GENERATION_MANIFEST.json",
            "latex/figures/generated/null-four-edge-x-witness.pdf",
            "latex/manual/figures/generated/hydrogen-shell-setup.pdf",
        ])
    for name in required_members:
        assert name in actual
    assert all(not name.startswith(("evidence/", "projects/", "skills/", "manual/plans/")) for name in actual)


def test_source_archive_round_trip_without_git_ignores_generated_files(tmp_path, monkeypatch):
    import zipfile
    builder = release_builder()
    wanted = expected_source_inventory(ROOT)
    source = builder.build_source_tree(tmp_path / "first")
    archive = tmp_path / "source.zip"
    builder.zip_dir(source, archive)
    assert archive_inventory(archive) == wanted
    extracted = tmp_path / "extracted"
    with zipfile.ZipFile(archive) as zipped:
        for info in zipped.infolist():
            target = extracted / info.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zipped.read(info))
            target.chmod((info.external_attr >> 16) & 0o777)
    assert not (extracted / ".git").exists()
    generated = ["main.pdf", "main.aux", "main.fls", "main.fdb_latexmk", "tests.txt",
                 "manual/main.pdf", "manual/main.log", "manual/main.synctex.gz",
                 "latex/main.pdf", "latex/main.aux", "latex/main.fls",
                 "latex/figures/generated/unbound.pdf",
                 "latex/manual/main.pdf", "latex/manual/main.log",
                 "latex/manual/figures/generated/unbound.pdf",
                 "manual/data/temporal_metrology/hydrogen/source/unbound.pdf",
                 "manual/main.run.xml", "manual/main.bcf", "manual/main.lof",
                 "scripts/__pycache__/generated.py", "tests/.pytest_cache/README.md",
                 "manual/build/temporary.tex", "dist/source.zip",
                 "crates/aod-core/target/debug/aod-core",
                 "crates/aod-core/target/debug/deps/libaod_core.rlib",
                 "crates/aod-core/target/release/aod-core.d",
                 "crates/aod-core/stray.rmeta",
                 "evidence/history.json", "projects/private-plan.md",
                 "RELEASE_READINESS.txt", "STALE_TEST_DISPOSITION.md"]
    for name in generated:
        path = extracted / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("generated or administrative content must not be packaged")
    monkeypatch.setattr(builder, "ROOT", extracted)
    second = builder.build_source_tree(tmp_path / "second")
    builder.zip_dir(second, tmp_path / "second.zip")
    assert archive_inventory(tmp_path / "second.zip") == wanted


def test_detached_source_packaging_does_not_consult_parent_git(tmp_path, monkeypatch):
    import hashlib
    root = tmp_path / "build" / "release" / "source"
    fixture = {"CHANGELOG.md": ("reader changes", 0o644),
               "contracts/scientific/current.json": ('{"scope":"current"}', 0o644),
               "scripts/runner.py": ("#!/usr/bin/env python3\n", 0o755),
               "manual/data/input.dat": ("1 2 3\n", 0o644)}
    wanted = {}
    for name, (body, mode) in fixture.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body)
        target.chmod(mode)
        wanted[name] = (hashlib.sha256(body.encode()).hexdigest(), mode)
    (root.parent / ".git").mkdir()
    builder = release_builder()
    monkeypatch.setattr(builder, "ROOT", root)
    def reject_git(*args, **kwargs):
        raise AssertionError("detached packaging must not consult an unrelated parent checkout")
    monkeypatch.setattr(builder.subprocess, "run", reject_git)
    source = builder.build_source_tree(tmp_path / "stage")
    builder.zip_dir(source, tmp_path / "source.zip")
    assert archive_inventory(tmp_path / "source.zip") == wanted


def test_detached_source_packaging_rejects_symlink_dependency(tmp_path, monkeypatch):
    import pytest
    root = tmp_path / "source"
    (root / "contracts").mkdir(parents=True)
    private = tmp_path / "private.json"
    private.write_text("private project records")
    (root / "contracts/current.json").symlink_to(private)
    builder = release_builder()
    monkeypatch.setattr(builder, "ROOT", root)
    with pytest.raises(ValueError, match="symlink"):
        builder.build_source_tree(tmp_path / "stage")
