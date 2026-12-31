"""Isolated source-package exclusion tests for development orchestration state.

Verifies that ``scripts/build_release_bundle.py`` excludes ``.uow/`` metadata in
both tracked-Git and extracted non-Git packaging modes using temporary synthetic
fixtures, with zero prerequisite that a real ``.uow/`` workspace exist in the
scientific checkout.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def _load_release_builder():
    spec = importlib.util.spec_from_file_location(
        "aod_release_builder_exclusions", ROOT / "scripts/build_release_bundle.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_source_archive_excludes_synthetic_uow_in_git_and_nongit_modes(tmp_path, monkeypatch):
    rb = _load_release_builder()
    assert ".uow" in rb.EXCLUDE_DIR_NAMES

    # 1. Tracked-Git mode: synthetic Git checkout tracking both a canonical file and .uow/state.json.
    fixture_root = tmp_path / "tracked_uow_fixture"
    (fixture_root / ".uow").mkdir(parents=True)
    source_payload = b"Synthetic canonical source-package fixture.\n"
    (fixture_root / "BUILD.md").write_bytes(source_payload)
    (fixture_root / ".uow/state.json").write_text('{"internal": true}\n', encoding="utf-8")
    subprocess.run(["git", "init", "--quiet", str(fixture_root)], check=True)
    subprocess.run(
        ["git", "add", "--force", "BUILD.md", ".uow/state.json"],
        cwd=fixture_root,
        check=True,
    )
    tracked = subprocess.check_output(["git", "ls-files"], cwd=fixture_root).decode().splitlines()
    assert tracked == [".uow/state.json", "BUILD.md"]

    monkeypatch.setattr(rb, "ROOT", fixture_root)
    first_src = rb.build_source_tree(tmp_path / "uow_stage_1")
    first_zip = tmp_path / "source_1.zip"
    rb.zip_dir(first_src, first_zip)
    with zipfile.ZipFile(first_zip) as zf1:
        names1 = zf1.namelist()
        assert names1 == ["BUILD.md"]
        assert zf1.read("BUILD.md") == source_payload
    assert not any(n == ".uow" or n.startswith(".uow/") for n in names1)

    # 2. Extracted non-Git mode: unpack source.zip, inject synthetic .uow/ files, and repackage.
    extracted = tmp_path / "uow_unpacked"
    with zipfile.ZipFile(first_zip) as zf1:
        zf1.extractall(extracted)
    assert not (extracted / ".git").exists()
    probe_uow = extracted / ".uow/milestones/M4_5/probe.toml"
    probe_uow.parent.mkdir(parents=True, exist_ok=True)
    probe_uow.write_text('probe = "must not be packaged"\n', encoding="utf-8")
    (extracted / ".uow/state.json").write_text('{"internal": true}\n', encoding="utf-8")

    monkeypatch.setattr(rb, "ROOT", extracted)
    second_src = rb.build_source_tree(tmp_path / "uow_stage_2")
    second_zip = tmp_path / "source_2.zip"
    rb.zip_dir(second_src, second_zip)
    with zipfile.ZipFile(second_zip) as zf2:
        names2 = zf2.namelist()
        assert zf2.read("BUILD.md") == source_payload
    assert names2 == names1
    assert not any(n == ".uow" or n.startswith(".uow/") for n in names2)
