from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_rest_energy_target_table_is_data_only():
    text = (ROOT / "typst/manual/sections/01_rest_energy_prediction.typ").read_text()
    target_table = text.split("caption: [Measured rest-energy target records.]", 1)[0].rsplit("#figure(", 1)[1]
    assert "formula" not in target_table
    assert 'E_(x,upright("ext"))' in text


def test_higgs_candidate_table_is_ranking_only():
    text = (ROOT / "typst/manual/sections/01_rest_energy_prediction.typ").read_text()
    assert "internal selection rule" in text
    assert "rho^D_(omega)" in text or "rho^D_omega" in text  # retained in selected-candidate trace card


def test_license_file_present_for_mit_zenodo_metadata():
    assert (ROOT / "LICENSE").exists()
    license_text = (ROOT / "LICENSE").read_text()
    zenodo = (ROOT / ".zenodo.json").read_text()
    assert "MIT License" in license_text
    assert '"license": "mit"' in zenodo
