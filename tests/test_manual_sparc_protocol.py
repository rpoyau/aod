from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]


def test_fractal_origin_anchor_is_octal():
    text = (ROOT / "typst" / "appendices" / "A_fractal_address_bip_biz.typ").read_text()
    assert 'mono("00")_8' in text
    assert "Addresses below" in text and "out of scope and unbound" in text
    assert 'mono("00") tack.r' not in text


def test_sparc_five_galaxy_registry_status_is_scored():
    text = (ROOT / "typst" / "manual" / "sections" / "09_prediction_test_fixture_registry.typ").read_text()
    lines = text.splitlines()
    five_gal_rows = [line for line in lines if "[SPARC five-galaxy square-speed diagnostic]" in line]
    assert len(five_gal_rows) == 1
    assert "[SPARC five-galaxy square-speed diagnostic], [G0], [SPARC radial rows]" in five_gal_rows[0]
    assert "benchmark dataset pending" not in five_gal_rows[0]
    for line in lines:
        if "SPARC radical-free square-speed benchmark protocol" in line:
            assert "benchmark dataset pending" not in line
    ext_rows = [line for line in lines if "[SPARC full-sample / extended benchmark]" in line]
    assert len(ext_rows) == 1
    assert "[SPARC full-sample / extended benchmark], [G0/G1], [target data manifest]" in ext_rows[0]
    assert "benchmark dataset pending" not in ext_rows[0]


def test_sparc_field_dynamics_formula_columns_are_active():
    path = ROOT / "manual" / "data" / "derived" / "sparc_five_galaxy_per_bin.csv"
    with path.open(newline="") as f:
        row = next(csv.DictReader(f))
    required = {"lambda_ret", "C_cap", "D_BF", "U_bar", "U_AO"}
    assert required.issubset(row.keys())
    lam = float(row["lambda_ret"])
    assert lam == 1.0
    u_bar = float(row["U_bar"])
    d_bf = float(row["D_BF"])
    u_ao = float(row["U_AO"])
    assert abs(u_ao - (u_bar + 8.0 * d_bf)) < 1e-9
