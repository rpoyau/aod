"""Keep input and isolation controls independent of historical execution reports."""
import csv
from fractions import Fraction as Q
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_native_source_separation():
    assert not (ROOT / "dec").exists()
    assert not (ROOT / "crates").exists()
    assert not (ROOT / "manual/engine").exists()
    assert not (ROOT / "manual/scripts").exists()
    assert not [p for p in ROOT.rglob("*.rs") if not {".git", "_build"}.intersection(p.parts)]
    historical = (ROOT / "manual/data/temporal_anchor/source", ROOT / "manual/data/historical_metrology")
    assert not [p for p in (ROOT / "manual").rglob("*.py") if not any(p.is_relative_to(d) for d in historical)]


@pytest.mark.parametrize("file,rows,cols", [
    ("heavy_metals_qext_observations.csv", (0, 0), (3, 4)),  # value and unit
    ("heavy_metals_qext_observations.csv", (2, 3), (3,)),    # Yb-171 doublet
    ("hydrogen_shell_radii_live.csv", (2, 3), (2,)),
    ("solar_o0_display_live.csv", (1, 2), (3, 5)),
    ("tetratrion_decay_and_hdt_shells.csv", (4, 5), ()),
])
def test_csv_swaps_rejected_by_native_inventory(tmp_path, file, rows, cols):
    spec = importlib.util.spec_from_file_location("fixture_parity", ROOT / "scripts/verify_typst_parity.py")
    parity = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = parity
    spec.loader.exec_module(parity)
    for directory in ("manual/data", "typst/manual"):
        for path in (ROOT / directory).rglob("*.csv"):
            target = tmp_path / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
    assert parity._manual10_csv(tmp_path) == 86
    path = tmp_path / "manual/data/boundary_sadar" / file
    # Swap just the targeted cells or whole rows, retaining the original line endings.
    lines = path.read_bytes().splitlines(keepends=True)
    i, j = rows
    if not cols:
        lines[i], lines[j] = lines[j], lines[i]
    else:
        fields = [line.split(b",") for line in lines]
        if i == j:
            a, b = cols
            assert (fields[i][a], fields[i][b]) == (b"measured_value", b"unit")
            fields[i][a], fields[i][b] = fields[i][b], fields[i][a]
        else:
            for k in cols:
                fields[i][k], fields[j][k] = fields[j][k], fields[i][k]
        lines = [b",".join(row) for row in fields]
    path.write_bytes(b"".join(lines))
    with pytest.raises(ValueError, match="Manual CSV inventory or payload changed"):
        parity._manual10_csv(tmp_path)


def _check_signed_shedding(rows):
    """Verify the 90 retained printed rows with exact fractions, independently of file hashes."""
    assert len(rows) == 90
    previous = 0
    tol = Q(1, 10**12)
    for i, row in enumerate(rows):
        assert len(row) == 10 and row[0] == str(i) and row[9] == "open"
        lead, lag, span, comp, burden, excess, out, local = map(Q, row[1:9])
        assert min(span, comp, burden, excess, out, local) >= 0
        assert Q(34, 100) < lead < Q(63, 100) and Q(29, 100) < lag < Q(63, 100)
        sign = -1 if i == 0 or 47 <= i <= 59 or 79 <= i <= 83 else 1
        signed = sign * (lead - lag)
        if signed <= 0:
            raise ValueError(f"Reversed lead and lag at tick {i}")
        assert abs(span - signed) <= tol
        before = Q(41, 50) * previous + Q(11, 20) * signed
        expected = max(0, before - comp)
        assert abs(burden - (before - expected)) <= tol and burden <= comp + tol
        assert abs(excess - expected) <= tol and abs(out + local - expected) <= tol
        assert abs(out - Q(31, 50) * expected) <= tol
        assert abs(local - Q(19, 50) * expected) <= tol
        previous = burden
    assert [sum(Q(row[k]) for row in rows) for k in (1, 2, 4)] == [
        Q(844754615689424757, 2 * 10**16), Q(348249812354146313, 10**16), Q(4708108221818335311, 10**17)
    ]


def test_shedding_swap_rejected_even_if_digest_is_rebound():
    name = "wavelet_shedding_simulation.csv"
    frozen = json.loads((ROOT / "contracts/scientific/CANONICAL_BINDINGS.json").read_bytes())["frozen_sha256"]
    data = (ROOT / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == frozen[name]
    header, *rows = csv.reader(data.decode().splitlines())
    assert header == ["tick", "lead", "lag", "span", "compatibility", "padar_burden",
                      "shed_excess", "outward_shedding", "local_reclosure", "state"]
    _check_signed_shedding(rows)
    lines = data.splitlines(keepends=True)
    for i in range(1, len(lines)):
        fields = lines[i].split(b",")
        fields[1], fields[2] = fields[2], fields[1]
        lines[i] = b",".join(fields)
    swapped = b"".join(lines)
    assert hashlib.sha256(swapped).hexdigest() != frozen[name]
    # Simulate a forged binding. The signed recurrence still rejects these bytes.
    frozen[name] = hashlib.sha256(swapped).hexdigest()
    assert hashlib.sha256(swapped).hexdigest() == frozen[name]
    with pytest.raises(ValueError, match="Reversed lead and lag"):
        _check_signed_shedding(list(csv.reader(swapped.decode().splitlines()))[1:])
