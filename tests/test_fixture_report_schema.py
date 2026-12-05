"""Fresh fixture reports via self-hosted dec-engine remain separate from scientific contracts."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('validate_fixture_report', ROOT / 'scripts/validate_fixture_report.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


@pytest.fixture(scope='module')
def fresh_report():
    return validator.run_report(ROOT)


def test_fresh_awareness_run_report_matches_canonical_inputs_and_runner(fresh_report):
    result = validator.validate_report(fresh_report, ROOT)
    assert result['status'] == 'PASS' and result['results'] == 47


@pytest.mark.parametrize('mutation, diagnostic', [
    ('stale-hash', 'Run report engine hash is stale'),
    ('altered-outcome', 'Self-hosted dec-engine awareness sector did not PASS'),
    ('altered-sector', 'Self-hosted dec-engine report missing PASS for sector awareness'),
    ('altered-checks', 'Run report differs from fresh dec-engine output'),
    ('wrong-schema', 'Run report schema mismatch'),
    ('wrong-runner', 'Run report runner path mismatch'),
])
def test_run_report_rejects_changed_execution(fresh_report, mutation, diagnostic):
    assert validator.validate_report(fresh_report, ROOT)['status'] == 'PASS'
    report = deepcopy(fresh_report)
    eng = report['runner_output']['engine_report']
    if mutation == 'stale-hash':
        report['runner_output']['source_sha256'] = '0' * 64
    elif mutation == 'altered-outcome':
        eng['outcomes_summary']['FAIL'] = 1
    elif mutation == 'altered-sector':
        eng['sectors'][0]['check_outcome'] = 'FAIL'
    elif mutation == 'altered-checks':
        eng['sectors'][0]['checks_passed'] = 999
    elif mutation == 'wrong-schema':
        report['schema'] = 'aod.scientific.unknown.v1'
    else:
        report['runner'] = 'dec/engine/cli.dec'
    with pytest.raises(ValueError, match=diagnostic):
        validator.validate_report(report, ROOT)


def test_cli_report_validation_rejects_tampered_actual_under_optimized_python(fresh_report, tmp_path):
    path = tmp_path / 'run-report.json'
    path.write_text(json.dumps(fresh_report))
    command = [sys.executable, '-O', str(ROOT / 'scripts/validate_fixture_report.py'),
               '--root', str(ROOT), '--report', str(path)]
    positive = subprocess.run(command, capture_output=True, text=True, timeout=60)
    assert positive.returncode == 0, positive.stdout + positive.stderr
    assert json.loads(positive.stdout)['results'] == 47
    hostile = deepcopy(fresh_report)
    hostile['runner_output']['engine_report']['sectors'][0]['checks_passed'] = 999
    path.write_text(json.dumps(hostile))
    negative = subprocess.run(command, capture_output=True, text=True, timeout=60)
    assert negative.returncode != 0
    assert json.loads(negative.stdout)['status'] == 'FAIL'
